"""Sample from a checkpoint into runs/<run>/samples/ (docs/ARCHITECTURE.md "Generations", eval/PREREGISTRATION.md).

    # arm A (blind): header "X:1" only, temperature 1.0, no truncation, lowest-val-loss checkpoint
    mt-sample --run runs/R --checkpoint best --arm A --n-total 2000 --temperature 1.0
    # arm B / B0: eval's prompt list, prompts cycled so the count is exact
    mt-sample --run runs/R --checkpoint best --arm B --prompts eval/prompts/B_main1909.jsonl --n-total 2000
    # arm C pool: temperature ladder with min-p 0.05, 2,500 per temperature
    mt-sample --run runs/R --checkpoint best --arm C --n-total 2500 --min-p 0.05 \
        --temperature 0.8 --temperature 1.0 --temperature 1.2 --temperature 1.5

Writes <sample_id>.abc (or .txt for text-mode prompts) and appends one row per sample to samples/index.jsonl:
{"sample_id", "checkpoint", "arm", "prompt_id", "temperature", "seed"} (ARCHITECTURE.md) plus "train_seed",
"prompt_bars", "prompt_category", "prompt_source_id" (null for unconditional; eval PREREGISTRATION section 3) and
provenance: checkpoint_name, checkpoint_step, checkpoint_sha256, checkpoint_select_metric, checkpoint_best_val, mode,
top_k, top_p, min_p, max_total_tokens, n_prompt_tokens, n_new_tokens, stopped_at_eos. --unseen adds "unseen": true to
every row (eval v2 prereg: the pilot pool and arm E generations 0-3 are never analysed, rendered or shown) and writes
the line "%unseen v2-prereg-0.6 <run id>" (UNSEEN_MARK + the run dir's name) as the first line of every sample file,
so the mark travels with any copy (an ABC comment: eval's parser skips it); resuming a dir with the other setting is
refused.

Prompts file (jsonl), either format:
  eval lane: {"prompt_id", "source_id", "prompt_bars", "category", "abc"}      (mode abc)
  general:   {"prompt_id", "mode": "abc"|"text", "text"}
ABC prompts must be canonical ABC (corpus.check_canonical_abc: no words, chord symbols or decorations). Without
--prompts the unconditional prompt is the header "X:1" (arm A), prompt_id null. Prompt content is not judged here:
prompt sets pass the leakage-auditor before use (docs/INTENT.md rule 3).

Length: prompt + continuation <= --max-total-tokens (default 2048, the pre-registered maximum); samples that stop
without <eos> are kept and flagged. Re-running the same command skips sample_ids already in index.jsonl (resume).

Randomness: Gumbel-max sampling with noise that is a hash of (sample seed, step, token), so a sample is reproducible
from (checkpoint, prompt, temperature, top_k, top_p, min_p, seed) whatever batch it runs in; bf16 batched matmuls can
still differ in the last bits across batch sizes.
"""

from __future__ import annotations

from . import gpu  # noqa: F401

import argparse
import json
import re
from contextlib import nullcontext
from pathlib import Path

import torch

from .corpus import check_canonical_abc, check_path, file_sha256
from .model import GPT, GPTConfig
from .tokenizer import MusicTokenizer

UNCOND = {"prompt_id": None, "mode": "abc", "text": "X:1\n"}


def load_checkpoint(path: Path, device: str) -> tuple[GPT, dict]:
    ck = torch.load(path, map_location="cpu", weights_only=False)
    model = GPT(GPTConfig(**{**ck["model_config"], "dropout": 0.0}))
    model.load_state_dict(ck["model"])
    model.to(device).eval()
    return model, ck


def resolve_checkpoint(run: str | Path, checkpoint: str) -> Path:
    return Path(checkpoint) if checkpoint.endswith(".pt") else Path(run) / "ckpt" / f"{checkpoint}.pt"


def load_for_inference(ckpt_path: Path, device: str, tokenizer: str | None = None):
    """Model, tokenizer (sha256 checked against the checkpoint) and provenance for index/score rows."""
    model, ck = load_checkpoint(ckpt_path, device)
    tok = MusicTokenizer.load(tokenizer or ck["tokenizer"]["path"])
    if file_sha256(tok.path) != ck["tokenizer"]["sha256"]:
        raise SystemExit(f"tokenizer {tok.path} does not match the checkpoint's tokenizer sha256")
    prov = {"checkpoint": str(ckpt_path), "checkpoint_name": ckpt_path.stem, "checkpoint_step": ck["step"],
            "checkpoint_sha256": file_sha256(ckpt_path), "train_seed": ck["config"]["seed"],
            "checkpoint_select_metric": ck.get("select_metric"), "checkpoint_best_val": ck.get("best_val")}
    return model, tok, prov


def filter_logits(logits: torch.Tensor, top_k: int, top_p: float, min_p: float = 0.0) -> torch.Tensor:
    """Applied after temperature. min_p keeps tokens with p >= min_p * max p."""
    if top_k > 0:
        kth = torch.topk(logits, min(top_k, logits.size(-1)), dim=-1).values[..., -1:]
        logits = logits.masked_fill(logits < kth, float("-inf"))
    if top_p < 1.0:
        sorted_logits, order = torch.sort(logits, descending=True, dim=-1)
        cum = torch.softmax(sorted_logits, dim=-1).cumsum(dim=-1)
        remove = cum - torch.softmax(sorted_logits, dim=-1) > top_p  # keep the token that crosses top_p
        sorted_logits = sorted_logits.masked_fill(remove, float("-inf"))
        logits = torch.full_like(logits, float("-inf")).scatter(-1, order, sorted_logits)
    if min_p > 0.0:
        probs = torch.softmax(logits, dim=-1)
        logits = logits.masked_fill(probs < min_p * probs.max(dim=-1, keepdim=True).values, float("-inf"))
    return logits


M32 = 0xFFFFFFFF


def _mix32(x: torch.Tensor) -> torch.Tensor:
    """32-bit integer hash (xor-shift-multiply) on int64 tensors holding values < 2^32; products stay < 2^63."""
    x = ((x ^ (x >> 16)) * 0x45D9F3B) & M32
    x = ((x ^ (x >> 16)) * 0x45D9F3B) & M32
    return x ^ (x >> 16)


def gumbel_noise(seeds: torch.Tensor, step: int, vocab_hash: torch.Tensor) -> torch.Tensor:
    """Gumbel(0,1) noise for each (sample seed, step, token), a pure function of those three numbers: a sample's
    randomness does not depend on which other samples share its batch."""
    row = _mix32(_mix32(seeds & M32) ^ ((step * 0x27D4EB2F) & M32))
    h = _mix32(row[:, None] ^ vocab_hash[None, :])
    u = (h.double() + 0.5) / 2**32
    return -torch.log(-torch.log(u))


@torch.no_grad()
def generate(model: GPT, prompt: list[int], seeds: list[int], temperature: float, top_k: int, top_p: float,
             max_new_tokens: int, eos_id: int, device: str, min_p: float = 0.0) -> list[tuple[list[int], bool]]:
    """Lockstep batch generation with a preallocated KV cache, sampling by Gumbel-max over the filtered
    distribution (same law as multinomial). Returns (new tokens up to and incl. <eos>, stopped_at_eos)."""
    B, block, V = len(seeds), model.cfg.block_size, model.cfg.vocab_size
    seed_t = torch.tensor(seeds, dtype=torch.int64, device=device)
    vocab_hash = _mix32(torch.arange(V, dtype=torch.int64, device=device))
    prompt_t = torch.tensor(prompt, dtype=torch.long, device=device)[None, :].expand(B, -1)
    out = torch.empty((B, max_new_tokens), dtype=torch.long, device=device)
    done = torch.zeros(B, dtype=torch.bool, device=device)
    autocast = torch.autocast("cuda", dtype=torch.bfloat16) if device.startswith("cuda") else nullcontext()

    def prefill(ctx: torch.Tensor):
        caches = [dict() for _ in model.blocks]
        with autocast:
            logits, _ = model(ctx, kv_caches=caches, pos=0)
        return logits, caches, ctx.shape[1]

    logits, caches, pos = prefill(prompt_t[:, -block:])
    t = -1
    for t in range(max_new_tokens):
        last = logits[:, -1, :].float()
        if temperature <= 0:
            nxt = last.argmax(dim=-1)
        else:
            lg = filter_logits(last / temperature, top_k, top_p, min_p)
            nxt = (lg.double() + gumbel_noise(seed_t, t, vocab_hash)).argmax(dim=-1)
        out[:, t] = nxt
        done |= nxt == eos_id
        if t + 1 == max_new_tokens or ((t + 1) % 32 == 0 and bool(done.all())):
            break
        if pos >= block:  # window full: slide by re-encoding the last half of the context
            logits, caches, pos = prefill(torch.cat([prompt_t, out[:, : t + 1]], dim=1)[:, -(block // 2):])
        else:
            with autocast:
                logits, _ = model(nxt[:, None], kv_caches=caches, pos=pos)
            pos += 1
    rows = out[:, : t + 1].tolist()
    result = []
    for r in rows:
        if eos_id in r:
            result.append((r[: r.index(eos_id) + 1], True))
        else:
            result.append((r, False))
    return result


def safe(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", s)


def normalize_prompt(p: dict) -> dict:
    """Accept the eval lane's prompt rows and the general format; ABC prompts must be canonical."""
    if "abc" in p:
        q = {"prompt_id": p["prompt_id"], "mode": "abc", "text": p["abc"], "prompt_bars": p.get("prompt_bars"),
             "category": p.get("category"), "source_id": p.get("source_id")}
    else:
        q = {"prompt_id": p.get("prompt_id"), "mode": p.get("mode", "abc"), "text": p["text"],
             "prompt_bars": p.get("prompt_bars"), "category": p.get("category"), "source_id": p.get("source_id")}
    if q["mode"] == "abc":
        check_canonical_abc(q["text"], f"prompt {q['prompt_id']!r}")
    return q


def plan_samples(prompts: list[dict], temperatures: list[float], n: int | None, n_total: int | None,
                 seed: int) -> list[tuple[dict, float, int]]:
    """(prompt, temperature, seed) per sample. --n: n per prompt and temperature (seed + k). --n-total: exactly
    n_total per temperature, prompt i % len(prompts) for sample i, seed + i (eval lane's cycling rule)."""
    jobs = []
    for temp in temperatures:
        if n_total is not None:
            jobs += [(prompts[i % len(prompts)], temp, seed + i) for i in range(n_total)]
        else:
            jobs += [(p, temp, seed + k) for p in prompts for k in range(n)]
    return jobs


UNSEEN_MARK = "%unseen v2-prereg-0.6"  # v2 prereg 0.6: first line of every sample file of an unseen pool (as model's corpus.py)


def unseen_mark_line(run_id: str) -> str:
    """The in-file mark --unseen writes as each sample file's first line (the studio refuses any file containing it)."""
    if not run_id or any(c in run_id for c in "\r\n"):
        raise ValueError(f"bad run id {run_id!r}")
    return f"{UNSEEN_MARK} {run_id}\n"


class YieldToV2(RuntimeError):
    """A v2 GPU job appeared: stop between batches (expc vendor patch, 2026-11-26; CLI exit gpu.YIELD_EXIT)."""


def strip_unseen_mark(text: str) -> str:
    """The sample without its unseen mark line (for the NLL scorer); unchanged otherwise. expc vendor patch
    (2026-11-25), as main's model/src/mtmodel/corpus.py strip_unseen_mark."""
    if text.startswith(UNSEEN_MARK + " "):
        nl = text.find("\n")
        return "" if nl < 0 else text[nl + 1 :]
    return text


def sample(run: str, checkpoint: str = "latest", prompts: str | None = None, n: int | None = 4,
           temperatures: list[float] | None = None, top_k: int = 0, top_p: float = 1.0,
           max_new_tokens: int | None = None, seed: int = 0, arm: str = "main1909", batch: int = 128,
           tokenizer: str | None = None, device: str = "cuda", mem_budget_gib: float = 20.0, min_p: float = 0.0,
           n_total: int | None = None, max_total_tokens: int = 2048, unseen: bool = False,
           yield_check=None) -> list[dict]:
    """`yield_check() -> reason` runs before each batch (expc vendor patch, 2026-11-26): a reason raises YieldToV2
    with every finished sample already on disk (a rerun resumes); on CUDA it defaults to gpu.v2_on_card."""
    run_dir = Path(run)
    if yield_check is None and device.startswith("cuda"):
        yield_check = gpu.v2_on_card
    ckpt_path = resolve_checkpoint(run_dir, checkpoint)
    if device.startswith("cuda"):
        gpu.setup_cuda(mem_budget_gib)
    model, tok, prov = load_for_inference(ckpt_path, device, tokenizer)
    prompt_list = [normalize_prompt(json.loads(line)) for line in open(check_path(prompts)) if line.strip()] \
        if prompts \
        else [dict(UNCOND, prompt_bars=None, category=None, source_id=None)]
    out_dir = run_dir / "samples"
    out_dir.mkdir(parents=True, exist_ok=True)
    index = out_dir / "index.jsonl"
    old_rows = [json.loads(x) for x in open(index) if x.strip()] if index.exists() else []
    mixed = [r["sample_id"] for r in old_rows if bool(r.get("unseen")) != unseen]
    if mixed:
        raise SystemExit(f"{index} has rows with unseen={not unseen} (e.g. {mixed[0]}); a pool is either unseen or "
                         f"not, never both")
    done_ids = {r["sample_id"] for r in old_rows}
    jobs = plan_samples(prompt_list, temperatures or [1.0], n, n_total, seed)

    def sid_of(p: dict, temp: float, s: int) -> str:
        # train seed in the id: checkpoints of different training seeds share step numbers, and a samples/ dir that
        # collects several of them must neither collide nor skip one seed's samples as already done on resume
        return safe(f"{arm}-ts{prov['train_seed']}-step{prov['checkpoint_step']}-{p['prompt_id'] or 'uncond'}"
                    f"-t{temp:g}-k{top_k}-p{top_p:g}-m{min_p:g}-s{s}")

    groups: dict[tuple[int, float], list[int]] = {}  # same prompt and temperature generate in lockstep
    for j, (p, temp, s) in enumerate(jobs):
        if sid_of(p, temp, s) not in done_ids:
            groups.setdefault((id(p), temp), []).append(j)
    rows = []
    for (_, temp), js in groups.items():
        p = jobs[js[0]][0]
        prompt_ids = [tok.mode_ids[p["mode"]], *tok.encode(p["text"])]
        budget = max_total_tokens - len(prompt_ids)
        new_cap = budget if max_new_tokens is None else min(budget, max_new_tokens)
        if new_cap < 1:
            raise SystemExit(f"prompt {p['prompt_id']!r} uses {len(prompt_ids)} tokens, no room under "
                             f"--max-total-tokens {max_total_tokens}")
        for b in range(0, len(js), batch):
            why = yield_check() if yield_check is not None else None  # expc vendor patch: C yields to v2
            if why:
                raise YieldToV2(f"yield to v2 ({why}); {len(rows)} new samples written, rerun to resume")
            chunk = [jobs[j][2] for j in js[b : b + batch]]
            results = generate(model, prompt_ids, chunk, temp, top_k, top_p, new_cap, tok.eos_id, device, min_p)
            for s, (new, stopped) in zip(chunk, results, strict=True):
                sid = sid_of(p, temp, s)
                ext = "abc" if p["mode"] == "abc" else "txt"
                tmp = out_dir / f"{sid}.{ext}.tmp"
                mark = unseen_mark_line(Path(run).resolve().name) if unseen else ""
                tmp.write_text(mark + p["text"] + tok.decode(new), encoding="utf-8")
                tmp.replace(out_dir / f"{sid}.{ext}")
                row = {"sample_id": sid, "checkpoint": prov["checkpoint"], "arm": arm, "prompt_id": p["prompt_id"],
                       "temperature": temp, "seed": s, "train_seed": prov["train_seed"],
                       "prompt_bars": p["prompt_bars"], "prompt_category": p["category"],
                       "prompt_source_id": p["source_id"],
                       **{k: prov[k] for k in ("checkpoint_name", "checkpoint_step", "checkpoint_sha256",
                                               "checkpoint_select_metric", "checkpoint_best_val")},
                       "mode": p["mode"], "top_k": top_k, "top_p": top_p, "min_p": min_p,
                       "max_total_tokens": max_total_tokens, "n_prompt_tokens": len(prompt_ids),
                       "n_new_tokens": len(new), "stopped_at_eos": stopped}
                if unseen:
                    row["unseen"] = True
                with open(index, "a") as f:
                    f.write(json.dumps(row) + "\n")
                rows.append(row)
    return rows


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True)
    ap.add_argument("--checkpoint", default="latest",
                    help="latest (default) | best (lowest val loss: evaluation runs) | frac_0.10 | step_0001000 | "
                         "path/to/file.pt; recorded in index.jsonl")
    ap.add_argument("--prompts")
    count = ap.add_mutually_exclusive_group()
    count.add_argument("--n", type=int, default=None, help="samples per prompt and temperature (default 4)")
    count.add_argument("--n-total", type=int, default=None,
                       help="exactly this many per temperature, prompts cycled (pre-registered counts)")
    ap.add_argument("--temperature", type=float, action="append")
    ap.add_argument("--top-k", type=int, default=0)
    ap.add_argument("--top-p", type=float, default=1.0)
    ap.add_argument("--min-p", type=float, default=0.0)
    ap.add_argument("--max-total-tokens", type=int, default=2048, help="prompt + continuation (pre-registered 2048)")
    ap.add_argument("--max-new-tokens", type=int, default=None, help="optional extra cap on the continuation")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--arm", default="main1909")
    ap.add_argument("--batch", type=int, default=128, help="samples in lockstep (100M: ~9.6 GiB at 128)")
    ap.add_argument("--tokenizer", help="defaults to the path recorded in the checkpoint")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--mem-budget-gib", type=float, default=20.0)
    ap.add_argument("--unseen", action="store_true",
                    help='write "unseen": true on every row (v2 pilot pool, arm E generations before the last): eval '
                         "feature extraction and studio pages refuse such pools until the v2 reports are final")
    a = ap.parse_args(argv)
    n = a.n if (a.n is not None or a.n_total is not None) else 4
    try:
        rows = sample(a.run, a.checkpoint, a.prompts, n, a.temperature, a.top_k, a.top_p, a.max_new_tokens, a.seed,
                      a.arm, a.batch, a.tokenizer, a.device, a.mem_budget_gib, a.min_p, a.n_total, a.max_total_tokens,
                      a.unseen)
    except YieldToV2 as e:  # expc vendor patch: the C launcher waits until v2 leaves the card, then reruns
        print(str(e))
        raise SystemExit(gpu.YIELD_EXIT)
    print(f"wrote {len(rows)} samples to {Path(a.run) / 'samples'}")


if __name__ == "__main__":
    main()

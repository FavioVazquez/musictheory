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
the line "%unseen v2-prereg-0.6 <run id>" (corpus.UNSEEN_MARK + the run dir's name) as the first line of every sample
file, so the mark travels with any copy (an ABC comment: eval's parser skips it; mt-score and arm E strip it); resuming
a dir with the other setting is refused.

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
import torch.nn.functional as F

from .corpus import check_canonical_abc, check_path, file_sha256, unseen_mark_line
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
            "checkpoint_select_metric": ck.get("select_metric"), "checkpoint_best_val": ck.get("best_val"),
            "data": ck["config"].get("data")}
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



def _rope_rows(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
    """apply_rope with one position per row: x (B, H, 1, D), cos/sin (B, D/2)."""
    d = x.shape[-1] // 2
    x1, x2 = x[..., :d], x[..., d:]
    cos, sin = cos[:, None, None, :].to(x.dtype), sin[:, None, None, :].to(x.dtype)
    return torch.cat((x1 * cos - x2 * sin, x1 * sin + x2 * cos), dim=-1)


def _decode_rows(model: GPT, nxt: torch.Tensor, caches: list[dict], pos: torch.Tensor) -> torch.Tensor:
    """One decode step with a position per row: feed nxt[b] at position pos[b] of row b's cache, attend to cache
    positions <= pos[b]. The same arithmetic as GPT.forward's single-token decode (eval mode, no dropout).
    Returns last-token logits (B, V), float32."""
    B, C = nxt.shape[0], model.cfg.n_embd
    rows = torch.arange(B, device=nxt.device)
    cos, sin = model.rope_cos[pos], model.rope_sin[pos]
    L = int(pos.max()) + 1                     # attend over the cache prefix the furthest row needs, not the block
    mask = (torch.arange(L, device=nxt.device)[None, :] <= pos[:, None])[:, None, None, :]
    x = model.wte(nxt[:, None])
    for block, cache in zip(model.blocks, caches, strict=True):
        a = block.attn
        q, k, v = a.qkv(block.norm1(x)).split(C, dim=2)
        q = q.view(B, 1, a.n_head, a.head_dim).transpose(1, 2)
        k = k.view(B, 1, a.n_head, a.head_dim).transpose(1, 2)
        v = v.view(B, 1, a.n_head, a.head_dim).transpose(1, 2)
        q, k = _rope_rows(a.q_norm(q), cos, sin), _rope_rows(a.k_norm(k), cos, sin)
        cache["k"][rows, :, pos] = k[:, :, 0]
        cache["v"][rows, :, pos] = v[:, :, 0]
        y = F.scaled_dot_product_attention(q, cache["k"][:, :, :L], cache["v"][:, :, :L], attn_mask=mask)
        x = x + a.proj(y.transpose(1, 2).reshape(B, 1, C))
        x = x + block.mlp(block.norm2(x))
    return model.lm_head(model.norm_f(x)).float()[:, -1, :]


@torch.no_grad()  # mt-sample --refill calls this outside any no_grad (sample() has none): without it autograd keeps
# every decode step's graph and a 500-sample pool runs out of memory (stage 0.5 grid, 2026-12-03)
def generate_rows(model: GPT, jobs: list[tuple[list[int], int, int]], slots: int, temperature: float, top_k: int,
                  top_p: float, eos_id: int, device: str, min_p: float = 0.0,
                  refill: bool = True) -> list[tuple[list[int], bool]]:
    """Generation with a prompt per row (v3 M6). jobs: (prompt ids, seed, max new tokens), each its own sample.
    `slots` rows run at once, each at its own position. A row that stops (<eos> or its cap) is retired; with
    refill its slot takes the next job at once, otherwise a new wave starts when every row of the wave is done.
    A sample is the same as generate(model, prompt, [seed], ...) gives for it alone in float32 (tested): the noise
    is a function of (seed, step, token), the window slides the same way (re-encode the last half of the context
    when full), and each row's prefill and decode do the same arithmetic. Under bf16 autocast on the GPU no batch
    layout is batch-invariant, v2's lockstep generate included: on a finished 30M model, 18 of 64 lockstep samples
    and 14 of 64 generate_rows samples equal the batch-1 ones, diverging after a median ~150 tokens (rounding picks
    a different near-tie token). A rerun with the same layout (slots, job order, code, card) reproduces every
    sample exactly (64/64; scripts/v3_rows_gpu_check.py, 2026-12-03), which is what freezing a pool relies on. Returns (new tokens incl. <eos>, stopped_at_eos) per job,
    in job order."""
    block, V = model.cfg.block_size, model.cfg.vocab_size
    vocab_hash = _mix32(torch.arange(V, dtype=torch.int64, device=device))
    autocast = torch.autocast("cuda", dtype=torch.bfloat16) if device.startswith("cuda") else nullcontext()
    B = max(1, min(slots, len(jobs)))
    caches: list[dict] = [dict() for _ in model.blocks]
    results: list[tuple[list[int], bool] | None] = [None] * len(jobs)
    job_of = [-1] * B                      # job index per slot, -1 = idle
    toks: list[list[int]] = [[] for _ in range(B)]
    prompt_of: list[list[int]] = [[] for _ in range(B)]
    pos = torch.zeros(B, dtype=torch.long, device=device)
    step = torch.zeros(B, dtype=torch.int64, device=device)
    seeds = torch.zeros(B, dtype=torch.int64, device=device)
    logits = torch.zeros(B, V, dtype=torch.float32, device=device)
    queue = iter(range(len(jobs)))

    def load(slot: int, ctx: list[int]) -> None:  # prefill one row alone and copy its cache into the slot
        row_caches = [dict() for _ in model.blocks]
        ctx_t = torch.tensor(ctx, dtype=torch.long, device=device)[None, :]
        with autocast:
            lg, _ = model(ctx_t, kv_caches=row_caches, pos=0)
        for big, small in zip(caches, row_caches, strict=True):
            if "k" not in big:
                big["k"] = small["k"].new_zeros((B, *small["k"].shape[1:]))
                big["v"] = small["v"].new_zeros((B, *small["v"].shape[1:]))
            n = ctx_t.shape[1]
            big["k"][slot, :, :n] = small["k"][0, :, :n]
            big["v"][slot, :, :n] = small["v"][0, :, :n]
        logits[slot] = lg[0, -1]
        pos[slot] = ctx_t.shape[1]

    def start(slot: int) -> bool:
        j = next(queue, None)
        if j is None:
            job_of[slot] = -1
            return False
        prompt, seed, cap = jobs[j]
        if cap < 1:
            raise ValueError(f"job {j}: max new tokens {cap} < 1")
        job_of[slot], toks[slot], prompt_of[slot] = j, [], list(prompt)
        seeds[slot], step[slot] = seed, 0
        load(slot, prompt_of[slot][-block:])
        return True

    for s in range(B):
        start(s)
    while any(j >= 0 for j in job_of):
        last = logits
        if temperature <= 0:
            nxt = last.argmax(dim=-1)
        else:
            lg = filter_logits(last / temperature, top_k, top_p, min_p)
            nxt = (lg.double() + gumbel_noise(seeds, step, vocab_hash)).argmax(dim=-1)
        nxt_l = nxt.tolist()
        feed = []                                         # slots that continue with a plain decode step
        for s in range(B):
            j = job_of[s]
            if j < 0:
                continue
            toks[s].append(nxt_l[s])
            cap = jobs[j][2]
            if nxt_l[s] == eos_id or len(toks[s]) == cap:
                results[j] = (toks[s], nxt_l[s] == eos_id)
                job_of[s] = -2                            # finished; refilled below
                continue
            step[s] += 1
            if int(pos[s]) >= block:                       # window full: as generate, re-encode the last half
                load(s, (prompt_of[s] + toks[s])[-(block // 2):])
            else:
                feed.append(s)
        finished = [s for s in range(B) if job_of[s] == -2]
        if refill:
            for s in finished:
                start(s)
        elif finished and all(j < 0 for j in job_of):     # a wave ends when its last row is done
            for s in range(B):
                start(s)
        else:
            for s in finished:
                job_of[s] = -1
        if feed:
            # Every row steps (no cache copies); only fed rows keep the result. An unfed row (idle, or just loaded by
            # a prefill) writes junk at its own pos, clamped to block - 1: a loaded row overwrites that position with
            # its real token before it attends there, and a row at pos == block slides (re-encodes) next.
            fed = torch.zeros(B, dtype=torch.bool, device=device)
            fed[torch.tensor(feed, dtype=torch.long, device=device)] = True
            with autocast:
                out = _decode_rows(model, nxt, caches, pos.clamp(max=block - 1))
            logits[fed] = out[fed]
            pos[fed] += 1
    return [r for r in results]  # type: ignore[misc]

def safe(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", s)


def normalize_prompt(p: dict) -> dict:
    """Accept the eval lane's prompt rows and the general format; ABC prompts must be canonical."""
    if "abc" in p:
        q = {"prompt_id": p["prompt_id"], "mode": "abc", "text": p["abc"], "prompt_bars": p.get("prompt_bars"),
             "category": p.get("category"), "source_id": p.get("source_id"), "v3h_draw": p.get("v3h_draw")}
    else:
        q = {"prompt_id": p.get("prompt_id"), "mode": p.get("mode", "abc"), "text": p["text"],
             "prompt_bars": p.get("prompt_bars"), "category": p.get("category"), "source_id": p.get("source_id"),
             "v3h_draw": p.get("v3h_draw")}
    if q["mode"] == "abc":
        check_canonical_abc(q["text"], f"prompt {q['prompt_id']!r}")
    return q


def piece_tokens(tok: MusicTokenizer, prompt_text: str, new: list[int]) -> int:
    """The whole piece's length in c_train's format (stage 0.5 KS, director 2026-12-03): len(encode(prompt text +
    new text)), no mode token and no <eos>, the same encoding as mtmodel.stage05 tokens gives c_train records, so no
    BPE merge across the prompt/new boundary can make the two differ."""
    return len(tok.encode(prompt_text + tok.decode(new)))


def v3h_training_split(data_dir: str | None) -> tuple[Path, str, str]:
    """(abc training split, its sha256, experiment) of the data a checkpoint trained on: the one train input in its
    meta.json whose file still re-hashes to the recorded sha256. SystemExit if there is none (fail closed)."""
    if not data_dir or not (Path(data_dir) / "meta.json").is_file():
        raise SystemExit(f"cannot find the checkpoint's data meta.json ({data_dir!r}) to re-derive %v3h headers")
    meta = json.loads((Path(data_dir) / "meta.json").read_text())
    if (meta.get("v3h") or {}).get("stripped"):
        raise SystemExit(f"{data_dir}: this model was trained without headers (mt-prepare --strip-v3h); its prompts "
                         "are X:1 only, never a %v3h line (prereg 3.2)")
    for inp in meta["inputs"].get("train", []):
        f = Path(inp["path"])
        if f.is_file() and file_sha256(f) == inp.get("sha256"):
            return f, inp["sha256"], meta["experiment"]
    raise SystemExit(f"{data_dir}/meta.json: no training input is readable with its recorded sha256; cannot re-derive "
                     "the %v3h headers, refusing to sample them")


def check_v3h_draws(jobs: list[tuple[dict, float, int]], data_dir: str | None = None) -> None:
    """S9 (v3 leakage audit, 2026-12-03): a %v3h header in a prompt is drawn, never chosen. Every sample whose prompt
    has the line needs the prompt's v3h_draw provenance (mtmodel.v3prompts), drawn with this sample's own seed, and
    the header is re-derived here from the checkpoint's own training split (mtmodel.v3prompts.check_prompts): a
    hand-written, reused or edited header, or one drawn from another file, is refused before anything is sampled."""
    headed = []
    for p, _, s in jobs:
        if p["mode"] != "abc" or "%v3h" not in p["text"]:
            continue
        d = p.get("v3h_draw") or {}
        if not d.get("distribution_sha256") or d.get("seed") != s:
            raise SystemExit(f"prompt {p['prompt_id']!r}: a %v3h header must be drawn for its own sample by "
                             f"mtmodel.v3prompts (v3h_draw seed {d.get('seed')!r} for sample seed {s}); headers are "
                             "never chosen (S9)")
        headed.append(p)
    if not headed:
        return
    from .v3prompts import check_prompts
    train, sha, experiment = v3h_training_split(data_dir)
    for p in headed:
        if p["v3h_draw"].get("train_sha256") != sha:
            raise SystemExit(f"prompt {p['prompt_id']!r}: drawn from another training split (train_sha256 "
                             f"{p['v3h_draw'].get('train_sha256')!r}, this checkpoint's is {sha}); refusing (S9)")
    try:
        check_prompts(list({id(p): p for p in headed}.values()), train, experiment)
    except ValueError as e:
        raise SystemExit(f"%v3h prompts do not re-derive from {train}: {e} (S9)") from None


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


def sample(run: str, checkpoint: str = "latest", prompts: str | None = None, n: int | None = 4,
           temperatures: list[float] | None = None, top_k: int = 0, top_p: float = 1.0,
           max_new_tokens: int | None = None, seed: int = 0, arm: str = "main1909", batch: int = 128,
           tokenizer: str | None = None, device: str = "cuda", mem_budget_gib: float = 20.0, min_p: float = 0.0,
           n_total: int | None = None, max_total_tokens: int = 2048, unseen: bool = False,
           refill: bool = False) -> list[dict]:
    run_dir = Path(run)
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
    # bf16 on the GPU is not batch-invariant (scripts/v3_rows_gpu_check.py), so a pool's layout is part of what
    # its seeds mean: a resume must keep the same --batch and --refill (audit of ec9dbf2, finding 6)
    layouts = {(r.get("batch"), r.get("refill")) for r in old_rows if "batch" in r}
    if layouts and layouts != {(batch, refill)}:
        raise SystemExit(f"{index} was sampled with (batch, refill) {sorted(layouts)}; resuming with "
                         f"({batch}, {refill}) would change its samples under bf16")
    # rows with a layout from this very checkpoint: a v3 pool of it, sampled in one invocation (audit of cb42a90,
    # finding 2); another checkpoint's samples may still join the dir (a pool per training seed, as v2)
    v3_pool = any("batch" in r and r.get("checkpoint_sha256") == prov["checkpoint_sha256"] for r in old_rows)
    mixed = [r["sample_id"] for r in old_rows if bool(r.get("unseen")) != unseen]
    if mixed:
        raise SystemExit(f"{index} has rows with unseen={not unseen} (e.g. {mixed[0]}); a pool is either unseen or "
                         f"not, never both")
    done_ids = {r["sample_id"] for r in old_rows}
    jobs = plan_samples(prompt_list, temperatures or [1.0], n, n_total, seed)
    check_v3h_draws(jobs, prov.get("data"))

    def sid_of(p: dict, temp: float, s: int) -> str:
        # train seed in the id: checkpoints of different training seeds share step numbers, and a samples/ dir that
        # collects several of them must neither collide nor skip one seed's samples as already done on resume
        return safe(f"{arm}-ts{prov['train_seed']}-step{prov['checkpoint_step']}-{p['prompt_id'] or 'uncond'}"
                    f"-t{temp:g}-k{top_k}-p{top_p:g}-m{min_p:g}-s{s}")

    if v3_pool and any(sid_of(p, temp, s) not in done_ids for p, temp, s in jobs):
        raise SystemExit(f"{index}: a v3 pool is sampled in one invocation; resuming re-packs the remaining jobs into "
                         "other slots, so under bf16 it could not be reproduced. Start the pool over in an empty dir")
    groups: dict[tuple[int, float], list[int]] = {}  # same prompt and temperature generate in lockstep
    for j, (p, temp, s) in enumerate(jobs):
        if sid_of(p, temp, s) not in done_ids:
            groups.setdefault((id(p), temp), []).append(j)
    rows = []

    def encoded(p: dict) -> tuple[list[int], int]:
        prompt_ids = [tok.mode_ids[p["mode"]], *tok.encode(p["text"])]
        budget = max_total_tokens - len(prompt_ids)
        new_cap = budget if max_new_tokens is None else min(budget, max_new_tokens)
        if new_cap < 1:
            raise SystemExit(f"prompt {p['prompt_id']!r} uses {len(prompt_ids)} tokens, no room under "
                             f"--max-total-tokens {max_total_tokens}")
        return prompt_ids, new_cap

    def batches():  # (temp, [(prompt, prompt_ids, seed)], results) in the order samples are written
        if refill:  # v3 M6: every prompt of a temperature in one run, a prompt per row, finished rows refilled
            by_temp: dict[float, list[int]] = {}
            for (_, temp), js in groups.items():
                by_temp.setdefault(temp, []).extend(js)
            for temp, js in by_temp.items():
                metas = [(jobs[j][0], *encoded(jobs[j][0]), jobs[j][2]) for j in js]
                results = generate_rows(model, [(ids, s, cap) for _, ids, cap, s in metas], batch, temp, top_k,
                                        top_p, tok.eos_id, device, min_p)
                yield temp, [(p, ids, s) for p, ids, _, s in metas], results
            return
        for (_, temp), js in groups.items():
            p = jobs[js[0]][0]
            prompt_ids, new_cap = encoded(p)
            for b in range(0, len(js), batch):
                chunk = [jobs[j][2] for j in js[b : b + batch]]
                results = generate(model, prompt_ids, chunk, temp, top_k, top_p, new_cap, tok.eos_id, device, min_p)
                yield temp, [(p, prompt_ids, s) for s in chunk], results

    for temp, metas, results in batches():
            for (p, prompt_ids, s), (new, stopped) in zip(metas, results, strict=True):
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
                       "n_new_tokens": len(new), "stopped_at_eos": stopped,
                       "n_piece_tokens": piece_tokens(tok, p["text"], new), "batch": batch, "refill": refill}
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
    ap.add_argument("--refill", action="store_true",
                    help="v3 M6: a prompt per row, finished rows refilled (same samples as without it in float32; on "
                         "the GPU in bf16, reproducible for the same --batch and prompts, as lockstep is)")
    ap.add_argument("--unseen", action="store_true",
                    help='write "unseen": true on every row (v2 pilot pool, arm E generations before the last): eval '
                         "feature extraction and studio pages refuse such pools until the v2 reports are final")
    a = ap.parse_args(argv)
    n = a.n if (a.n is not None or a.n_total is not None) else 4
    rows = sample(a.run, a.checkpoint, a.prompts, n, a.temperature, a.top_k, a.top_p, a.max_new_tokens, a.seed,
                  a.arm, a.batch, a.tokenizer, a.device, a.mem_budget_gib, a.min_p, a.n_total, a.max_total_tokens,
                  a.unseen, a.refill)
    print(f"wrote {len(rows)} samples to {Path(a.run) / 'samples'}")


if __name__ == "__main__":
    main()

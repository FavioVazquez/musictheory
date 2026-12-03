"""v3 context-length feasibility benchmark (owner via director 2026-12-02; exploratory infrastructure, not a protocol
step). No music is generated from the data, nothing is evaluated, no checkpoint is written, and no training loss is
recorded (only whether it stayed finite).

    python -m mtmodel.ctxbench tokens --train TRAIN_JSONL --tokenizer TOK_JSON --out OUT/tokens.json
    python -m mtmodel.ctxbench train --data DATA_DIR --config configs/v2-100m.json --ctx 8192 [--ckpt] --out OUT/train.jsonl
    python -m mtmodel.ctxbench gen --preset 100m --ctx 16384 --batches 1,4,16,32 --out OUT/gen.jsonl
    python -m mtmodel.ctxbench report OUT --md reports/v3-context-benchmark.md

tokens (CPU): every main1909 train record through the corpus guards (iter_records), encoded with v2's BPE exactly as
mt-prepare writes one document (<abc> body <eos>, unchunked, original key). Per-work token counts, their distribution,
the share of works and of notes (the record's `notes` field) in works that fit whole in 2k / 4k / 8k / 16k tokens,
and means for long-work families picked mechanically by source or tag (FAMILIES below).

train (GPU, one setting per process): the v2 model and optimizer (model.build_model, train.make_optimizers, the v2
config's lr / betas / weight decay / dropout / clip and its 262,144 tokens per optimizer step), real training batches
from the v2 data dir (data.Mixture, the config's mix, train_rng as mt-train), bf16 autocast, torch.compile, SDPA
(FlashAttention) at context --ctx, optionally activation checkpointing per transformer block. Tokens per micro-batch
stay the config's (micro_batch x block_size = 8 x 2048), so micro = that / ctx and accumulation makes up the step. Warmup steps (compile)
are untimed; then --steps timed optimizer steps. Reported: step time (median, p90), tokens/s, MFU, peak allocated /
reserved GiB, our nvidia-smi MiB, and wall time projected for 20 tokens per parameter (v2's reference budget R).

gen (GPU): a randomly initialized model (never trained, no weights loaded) at block size --ctx; one random-token prompt
(--prompt-len ids drawn uniformly from the non-special vocabulary) is extended with sample.generate (preallocated KV
cache, min-p 0.05, v2's sampler) until the cache is full. The sampled ids are discarded. Reported: seconds, new
tokens/s, peak GiB per batch size; stops at the first OOM.
"""

from __future__ import annotations

from . import gpu  # noqa: I001  (sets allocator and compile-cache env before torch loads)

import argparse
import json
import math
import statistics
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.utils.checkpoint

CONTEXTS = (2048, 4096, 8192, 16384)
VOCAB = 16384
N_SPECIAL = 4  # <pad> <eos> <text> <abc> are ids 0-3 in every v2 tokenizer
TPP = 20  # tokens per parameter of the projected budget (v2 reference budget R, PREREGISTRATION 3.3)

# Long-work families, chosen mechanically by source repository or corpus tag (no listening, no title reading).
FAMILIES: dict[str, dict] = {
    "string quartets (OpenScore)": {"sources": ["OpenScore/StringQuartets"]},
    "string quartets (all quartet sources)": {"sources": [
        "OpenScore/StringQuartets", "musedata/humdrum-haydn-quartets", "musedata/humdrum-mozart-quartets",
        "craigsapp/beethoven-string-quartets"]},
    "piano/keyboard sonatas": {"sources": [
        "craigsapp/mozart-piano-sonatas", "craigsapp/beethoven-piano-sonatas", "craigsapp/haydn-piano-sonatas",
        "craigsapp/scarlatti-keyboard-sonatas"]},
    "Joplin (craigsapp/joplin)": {"sources": ["craigsapp/joplin"]},
    "tag rag": {"tags": ["rag"]},
    "Haydn symphonies": {"sources": ["musedata/humdrum-haydn-symphonies"]},
    "Brandenburg concertos": {"sources": ["musedata/humdrum-bach-brandenburg"]},
}
HIST_EDGES = (512, 1024, 2048, 4096, 8192, 16384, 32768, 65536)


def _in_family(rec: dict, fam: dict) -> bool:
    return rec["source"] in fam.get("sources", ()) or bool(set(rec.get("tags") or ()) & set(fam.get("tags", ())))


def _pct(sorted_vals: list[int], q: float) -> float:
    """Linear-interpolated percentile of a sorted list (q in [0, 100])."""
    if not sorted_vals:
        return float("nan")
    k = (len(sorted_vals) - 1) * q / 100
    lo, hi = math.floor(k), math.ceil(k)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def summarize_counts(works: list[dict], contexts=CONTEXTS) -> dict:
    """works: [{"id", "source", "tags", "notes", "tokens"}]. Pure arithmetic (tested on made-up rows)."""
    toks = sorted(w["tokens"] for w in works)
    n_works, n_notes = len(works), sum(w["notes"] for w in works)
    n_tokens = sum(toks)
    fits = {}
    for c in contexts:
        inside = [w for w in works if w["tokens"] <= c]
        fits[str(c)] = {"works": len(inside), "works_share": len(inside) / n_works if n_works else None,
                        "notes": sum(w["notes"] for w in inside),
                        "notes_share": sum(w["notes"] for w in inside) / n_notes if n_notes else None}
    hist, lo = [], 0
    for hi in (*HIST_EDGES, None):
        b = [w for w in works if w["tokens"] > lo and (hi is None or w["tokens"] <= hi)]
        hist.append({"from": lo + 1, "to": hi, "works": len(b), "notes": sum(w["notes"] for w in b),
                     "tokens": sum(w["tokens"] for w in b)})
        lo = hi
    fams = {}
    for name, fam in FAMILIES.items():
        f = [w for w in works if _in_family(w, fam)]
        if not f:
            fams[name] = {"works": 0}
            continue
        ft = sorted(w["tokens"] for w in f)
        fams[name] = {"works": len(f), "mean_tokens": sum(ft) / len(f), "median_tokens": _pct(ft, 50),
                      "max_tokens": ft[-1], "mean_notes": sum(w["notes"] for w in f) / len(f),
                      "tokens_per_note": sum(ft) / max(1, sum(w["notes"] for w in f)),
                      "fit_share": {str(c): sum(t <= c for t in ft) / len(f) for c in contexts}}
    return {
        "works": n_works, "notes": n_notes, "tokens": n_tokens,
        "tokens_per_note": n_tokens / n_notes if n_notes else None,
        "mean_tokens": n_tokens / n_works if n_works else None,
        "note_weighted_mean_tokens": sum(w["tokens"] * w["notes"] for w in works) / n_notes if n_notes else None,
        "percentiles": {str(q): _pct(toks, q) for q in (10, 25, 50, 75, 90, 95, 99)},
        "max_tokens": toks[-1] if toks else None,
        "fits": fits, "histogram": hist, "families": fams,
    }


def count_tokens(train: str, tokenizer: str, experiment: str = "main1909") -> dict:
    from .corpus import file_sha256, iter_records, record_mode_and_body
    from .tokenizer import MusicTokenizer

    tok = MusicTokenizer.load(tokenizer)
    recs = [r for r in iter_records([train], experiment) if record_mode_and_body(r)[0] == "abc"]
    encs = tok.tok.encode_batch_fast([r["abc"] for r in recs], add_special_tokens=False)
    works = [{"id": r["id"], "source": r["source"], "tags": r.get("tags") or [], "notes": int(r.get("notes") or 0),
              "tokens": len(e.ids) + 2} for r, e in zip(recs, encs, strict=True)]  # + <abc> and <eos>
    out = summarize_counts(works)
    out["inputs"] = {"train_sha256": file_sha256(Path(train)), "tokenizer_sha256": file_sha256(Path(tokenizer)),
                     "vocab_size": tok.vocab_size, "experiment": experiment}
    out["note"] = ("one document per record as mt-prepare writes it (<abc> body <eos>), before its 2,048-token chunking, "
                   "in the original key (the 8 transposed train variants differ by < 0.1% in total tokens)")
    out["records_missing_notes"] = sum(1 for r in recs if not r.get("notes"))
    return out


class CheckpointedBlock(nn.Module):
    """Recompute one transformer block in backward (torch.utils.checkpoint, non-reentrant, RNG state preserved, so
    dropout matches). Inference and KV-cache calls run the block as is."""

    def __init__(self, block: nn.Module):
        super().__init__()
        self.block = block

    def forward(self, x, cos, sin, kv_cache=None, block_mask=None, pos: int = 0):
        if self.training and kv_cache is None and torch.is_grad_enabled():
            return torch.utils.checkpoint.checkpoint(self.block, x, cos, sin, None, block_mask, pos,
                                                     use_reentrant=False)
        return self.block(x, cos, sin, kv_cache, block_mask, pos)


def enable_activation_checkpointing(model) -> None:
    for i, b in enumerate(model.blocks):
        model.blocks[i] = CheckpointedBlock(b)


def setting_shape(cfg: dict, ctx: int) -> tuple[int, int, int]:
    """(micro, accum, tokens_per_step) at context ctx, holding the config's tokens per micro-batch and per step."""
    per_micro = cfg["micro_batch"] * cfg["block_size"]  # v2: 8 x 2048
    per_step = per_micro * cfg["grad_accum"]
    if per_micro % ctx and ctx % per_micro:
        raise ValueError(f"ctx {ctx} does not divide the {per_micro} tokens per micro-batch")
    micro = max(1, per_micro // ctx)
    accum = per_step // (micro * ctx)
    if accum < 1 or micro * ctx * accum != per_step:
        raise ValueError(f"ctx {ctx}: cannot keep {per_step} tokens per step")
    return micro, accum, per_step


def train_one(a) -> dict:
    from .data import Mixture, load_meta, train_rng
    from .model import build_model
    from .train import L40S_BF16_DENSE_TFLOPS, TrainConfig, make_optimizers

    cfg = json.loads(Path(a.config).read_text())
    micro, accum, per_step = setting_shape(cfg, a.ctx)
    rec = {"kind": "train", "config": Path(a.config).name, "preset": cfg["preset"], "ctx": a.ctx, "micro_batch": micro,
           "grad_accum": accum, "tokens_per_step": per_step, "activation_checkpointing": a.ckpt, "compile": a.compile,
           "budget_gib": a.budget, "warmup_steps": a.warmup, "dropout": cfg.get("dropout", 0.0),
           "mix": cfg.get("mix", "natural"), "git": gpu.git_info(Path(__file__).parent), "t_start_utc": _utc()}
    on_cuda = a.device == "cuda"
    if on_cuda:
        gpu.setup_cuda(a.budget)
        rec["gpu_before"] = _snap()
    try:
        meta = load_meta(a.data)
        vocab = meta["tokenizer"]["vocab_size"]
        rec["vocab_size"] = vocab
        if vocab != VOCAB and not a.tiny:
            raise SystemExit(f"{a.data}: vocab {meta['tokenizer']['vocab_size']} != {VOCAB}")
        rec["data_meta_sha256"] = _sha(Path(a.data) / "meta.json")
        mix = Mixture(a.data, meta, "train", cfg.get("mix", "natural"), block_size=a.ctx)
        torch.manual_seed(cfg.get("seed", 1337))
        model = build_model(cfg["preset"], vocab_size=vocab, block_size=a.ctx,
                            dropout=cfg.get("dropout", 0.0), **({"n_layer": 2, "n_head": 2, "n_embd": 32}
                                                                  if a.tiny else {})).to(a.device)
        rec["params"] = model.num_params()
        tc = TrainConfig(optimizer=cfg.get("optimizer", "adamw"), lr=cfg["lr"], weight_decay=cfg.get("weight_decay", 0.1),
                         beta1=cfg.get("beta1", 0.9), beta2=cfg.get("beta2", 0.95), device=a.device)
        opts = make_optimizers(model, tc)
        if a.ckpt:
            enable_activation_checkpointing(model)
        model.train()
        cmodel = torch.compile(model) if a.compile else model
        amp = torch.autocast("cuda", dtype=torch.bfloat16) if on_cuda else torch.autocast("cpu", enabled=False)
        clip = cfg.get("grad_clip", 1.0)
        seed = cfg.get("seed", 1337)
        tokens = 0.0
        finite = True
        times: list[float] = []
        over = None

        def opt_step(step: int) -> torch.Tensor:
            nonlocal tokens
            acc = torch.zeros((), device=a.device)
            for m in range(accum):
                x, y = mix.batch(train_rng(seed, step, m), micro, a.ctx, a.device, tokens)
                with amp:
                    _, loss = cmodel(x, y)
                (loss / accum).backward()
                acc += loss.detach()
            if clip > 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), clip)
            for o in opts:
                o.step()
            for o in opts:
                o.zero_grad(set_to_none=True)
            tokens += per_step
            return acc

        t0 = time.time()
        for s in range(a.warmup):
            finite &= bool(torch.isfinite(opt_step(s)))
        if on_cuda:
            torch.cuda.synchronize()
            torch.cuda.reset_peak_memory_stats()
        rec["warmup_s"] = time.time() - t0
        t_all = time.time()
        for s in range(a.warmup, a.warmup + a.steps):
            ts = time.time()
            acc = opt_step(s)
            if on_cuda:
                torch.cuda.synchronize()
            times.append(time.time() - ts)
            if s % 25 == 0:
                finite &= bool(torch.isfinite(acc))
                if on_cuda and (over := gpu.over_budget()):
                    break
        dt = time.time() - t_all
        rec["timed_steps"] = len(times)
        rec["loss_finite"] = finite  # the loss value itself is never recorded (no evaluation)
        rec["step_s_median"] = statistics.median(times) if times else None
        rec["step_s_p90"] = _q(times, 0.9)
        rec["step_s_mean"] = dt / len(times) if times else None
        rec["tok_per_s"] = per_step * len(times) / dt if times else None
        fpt = model.flops_per_token(a.ctx)
        rec["gflop_per_token"] = fpt / 1e9
        if rec["tok_per_s"]:
            rec["mfu_vs_362tflops"] = rec["tok_per_s"] * fpt / (L40S_BF16_DENSE_TFLOPS * 1e12)
            budget_tokens = TPP * rec["params"]
            rec["budget_tokens_20tpp"] = budget_tokens
            rec["projected_hours_20tpp"] = budget_tokens / rec["tok_per_s"] / 3600
        if on_cuda:
            rec["peak_alloc_gib"] = torch.cuda.max_memory_allocated() / gpu.GIB
            rec["peak_reserved_gib"] = torch.cuda.max_memory_reserved() / gpu.GIB
            rec["gpu_after"] = _snap()
        rec["status"] = "ok" if not over and len(times) == a.steps else f"stopped (GPU rule: {over})"
    except torch.OutOfMemoryError as e:
        rec["status"] = "OOM"
        rec["error"] = str(e).splitlines()[0][:300]
        if on_cuda:
            rec["peak_reserved_gib"] = torch.cuda.max_memory_reserved() / gpu.GIB
    rec["t_end_utc"] = _utc()
    return rec


def gen_one(a) -> list[dict]:
    from .model import build_model
    from .sample import generate

    on_cuda = a.device == "cuda"
    if on_cuda:
        gpu.setup_cuda(a.budget)
    torch.manual_seed(0)
    kw = {"n_layer": 2, "n_head": 2, "n_embd": 32} if a.tiny else {}
    model = build_model(a.preset, vocab_size=VOCAB, block_size=a.ctx, **kw).to(a.device).eval()
    g = torch.Generator().manual_seed(a.ctx)
    prompt = torch.randint(N_SPECIAL, VOCAB, (a.prompt_len,), generator=g).tolist()  # random ids, never data
    new = a.ctx - a.prompt_len
    out = []
    for b in (int(x) for x in a.batches.split(",")):
        rec = {"kind": "gen", "preset": a.preset, "ctx": a.ctx, "batch": b, "prompt_len": a.prompt_len,
               "new_tokens": new, "min_p": a.min_p, "params": model.num_params(), "budget_gib": a.budget,
               "git": gpu.git_info(Path(__file__).parent), "t_start_utc": _utc()}
        try:
            if on_cuda:
                torch.cuda.empty_cache()
                torch.cuda.reset_peak_memory_stats()
                torch.cuda.synchronize()
                rec["gpu_before"] = _snap()
            t0 = time.time()
            with torch.no_grad():
                r = generate(model, prompt, list(range(b)), 1.0, 0, 1.0, new, -1, a.device, a.min_p)
            if on_cuda:
                torch.cuda.synchronize()
            dt = time.time() - t0
            assert all(len(x[0]) == new for x in r)
            del r  # sampled ids are discarded, never written
            rec.update({"seconds": dt, "new_tok_per_s": b * new / dt, "s_per_sample_at_batch": dt / b,
                        "status": "ok"})
            if on_cuda:
                rec["peak_alloc_gib"] = torch.cuda.max_memory_allocated() / gpu.GIB
                rec["peak_reserved_gib"] = torch.cuda.max_memory_reserved() / gpu.GIB
                rec["gpu_after"] = _snap()
        except torch.OutOfMemoryError as e:
            rec["status"] = "OOM"
            rec["error"] = str(e).splitlines()[0][:300]
        rec["t_end_utc"] = _utc()
        out.append(rec)
        print(json.dumps(rec), flush=True)
        if rec["status"] != "ok":
            break
    return out



def length_caps(tokens_json: str | None, n: int, cap_max: int, seed: int) -> list[int]:
    """n sample-length caps for the refill timing (v3 M9). From a tokens.json (this module's `tokens` output):
    inverse CDF through its percentiles (p10..p99, max; 2 tokens at p0), linear between points, each capped at
    cap_max, so rows retire as real works of that length would at <eos>. Without one: every cap is cap_max."""
    if not tokens_json:
        return [cap_max] * n
    t = json.loads(Path(tokens_json).read_text())
    pts = [(0.0, 2.0)] + sorted((int(k) / 100, float(v)) for k, v in t["percentiles"].items()) + \
        [(1.0, float(t["max_tokens"]))]
    g = torch.Generator().manual_seed(seed)
    out = []
    for u in torch.rand(n, generator=g, dtype=torch.float64).tolist():
        for (q0, v0), (q1, v1) in zip(pts, pts[1:]):
            if u <= q1:
                out.append(max(1, min(cap_max, int(round(v0 + (v1 - v0) * (u - q0) / (q1 - q0))))))
                break
    return out


def genrows_one(a) -> list[dict]:
    """Refill timing (v3 M9): sample.generate_rows on a random-init model, one random prompt per job, caps from
    length_caps; for each slot count, the same jobs with refill on and off. Ids are discarded, never written."""
    from .model import build_model
    from .sample import generate_rows

    on_cuda = a.device == "cuda"
    if on_cuda:
        gpu.setup_cuda(a.budget)
    torch.manual_seed(0)
    eos, ckpt_info = -1, None
    if a.checkpoint:  # a finished model (director 2026-12-03): real <eos> stops; counts and timings only, no text
        from .sample import load_for_inference
        model, tok, prov = load_for_inference(Path(a.checkpoint), a.device, a.tokenizer)
        a.ctx, a.preset, eos = model.cfg.block_size, "checkpoint", tok.eos_id
        uncond = [tok.mode_ids["abc"], *tok.encode("X:1\n")]
        a.prompt_len = len(uncond)
        ckpt_info = {k: prov.get(k) for k in ("checkpoint_name", "checkpoint_step", "checkpoint_sha256")}
    else:
        kw = {"n_layer": 2, "n_head": 2, "n_embd": 32} if a.tiny else {}
        model = build_model(a.preset, vocab_size=VOCAB, block_size=a.ctx, **kw).to(a.device).eval()
    out = []
    for slots in (int(x) for x in a.slots.split(",")):
        n_jobs = slots * a.jobs_per_slot
        g = torch.Generator().manual_seed(a.ctx * 1000 + slots)
        if a.checkpoint:  # the unconditional prompt X:1 (as v2's arm A) and the full context as every cap
            caps = [a.ctx - a.prompt_len] * n_jobs
            jobs = [(list(uncond), 10_000 + i, c) for i, c in enumerate(caps)]
        else:
            caps = length_caps(a.lengths, n_jobs, a.ctx - a.prompt_len, a.ctx + slots)
            jobs = [(torch.randint(N_SPECIAL, VOCAB, (a.prompt_len,), generator=g).tolist(), 10_000 + i, c)
                    for i, c in enumerate(caps)]  # random ids, never data
        for refill in (True, False):
            rec = {"kind": "genrows", "preset": a.preset, "ctx": a.ctx, "slots": slots, "refill": refill,
                   "jobs": n_jobs, "prompt_len": a.prompt_len, "lengths": "tokens.json percentiles" if a.lengths
                   else "full", "cap_mean": sum(caps) / n_jobs, "cap_max": max(caps), "new_tokens": sum(caps),
                   "min_p": a.min_p, "params": model.num_params(), "budget_gib": a.budget,
                   "checkpoint": ckpt_info, "git": gpu.git_info(Path(__file__).parent), "t_start_utc": _utc()}
            try:
                if on_cuda:
                    torch.cuda.empty_cache()
                    torch.cuda.reset_peak_memory_stats()
                    torch.cuda.synchronize()
                    rec["gpu_before"] = _snap()
                t0 = time.time()
                with torch.no_grad():
                    r = generate_rows(model, jobs, slots, 1.0, 0, 1.0, eos, a.device, a.min_p, refill=refill)
                if on_cuda:
                    torch.cuda.synchronize()
                dt = time.time() - t0
                lens = sorted(len(x[0]) for x in r)
                n_eos = sum(bool(x[1]) for x in r)
                if not a.checkpoint:
                    assert lens == sorted(caps)
                del r  # sampled ids are discarded, never written or read: only counts are kept
                rec.update({"seconds": dt, "new_tokens": sum(lens), "new_tok_per_s": sum(lens) / dt,
                            "samples_per_s": n_jobs / dt, "eos_stops": n_eos, "cap_hits": n_jobs - n_eos,
                            "len_p50": lens[len(lens) // 2], "len_p90": lens[int(0.9 * (len(lens) - 1))],
                            "status": "ok"})
                if on_cuda:
                    rec["peak_alloc_gib"] = torch.cuda.max_memory_allocated() / gpu.GIB
                    rec["peak_reserved_gib"] = torch.cuda.max_memory_reserved() / gpu.GIB
                    rec["gpu_after"] = _snap()
            except torch.OutOfMemoryError as e:
                rec["status"] = "OOM"
                rec["error"] = str(e).splitlines()[0][:300]
            rec["t_end_utc"] = _utc()
            out.append(rec)
            print(json.dumps(rec), flush=True)
            if rec["status"] != "ok":
                return out
    return out

def _snap() -> dict:
    s = gpu.nvidia_smi_snapshot()
    return {k: s.get(k) for k in ("gpu_mem_used_mib", "gpu_util_pct", "ours_used_mib", "foreign_used_mib")} | \
        {"foreign_procs": len(s.get("foreign_pids") or [])}


def _q(xs: list[float], q: float) -> float | None:
    if not xs:
        return None
    s = sorted(xs)
    return s[min(len(s) - 1, int(round(q * (len(s) - 1))))]


def _utc() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def _sha(p: Path) -> str:
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _append(path: str, recs: list[dict]) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")


# ---------------------------------------------------------------- report


def _f(x, nd=2, pct=False):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    if pct:
        return f"{100 * x:.1f}%"
    if isinstance(x, int) or (isinstance(x, float) and x.is_integer() and abs(x) >= 100):
        return f"{int(x):,}"
    return f"{x:,.{nd}f}"


def render(out_dir: Path) -> str:
    """Markdown tables from OUT/tokens.json, OUT/train.jsonl, OUT/gen.jsonl (missing parts say so)."""
    L: list[str] = []
    tp = out_dir / "tokens.json"
    L.append("### 1. Token counts per work (v2 BPE, main1909 train split)\n")
    if tp.is_file():
        t = json.loads(tp.read_text())
        L.append(f"{t['works']:,} works, {t['notes']:,} notes, {t['tokens']:,} tokens; "
                 f"{_f(t['tokens_per_note'])} tokens per note; mean {_f(t['mean_tokens'], 0)} tokens per work, "
                 f"note-weighted mean {_f(t['note_weighted_mean_tokens'], 0)}; max {t['max_tokens']:,}. "
                 f"Tokenizer sha256 `{t['inputs']['tokenizer_sha256'][:16]}…`, train.jsonl "
                 f"`{t['inputs']['train_sha256'][:16]}…`. Records without a note count: {t['records_missing_notes']}.\n")
        L.append("| Percentile | " + " | ".join(f"p{q}" for q in t["percentiles"]) + " |")
        L.append("|---|" + "---|" * len(t["percentiles"]))
        L.append("| tokens per work | " + " | ".join(_f(v, 0) for v in t["percentiles"].values()) + " |\n")
        L.append("| Context | Works that fit whole | Share of works | Notes in those works | Share of notes |")
        L.append("|---|---|---|---|---|")
        for c, v in t["fits"].items():
            L.append(f"| {int(c):,} | {v['works']:,} | {_f(v['works_share'], pct=True)} | {v['notes']:,} | "
                     f"{_f(v['notes_share'], pct=True)} |")
        L.append("\n| Tokens per work | Works | Notes | Tokens |")
        L.append("|---|---|---|---|")
        for h in t["histogram"]:
            rng = f"{h['from']:,}–{h['to']:,}" if h["to"] else f"> {h['from'] - 1:,}"
            L.append(f"| {rng} | {h['works']:,} | {h['notes']:,} | {h['tokens']:,} |")
        L.append("\n| Family (by source or tag) | Works | Mean tokens | Median | Max | Mean notes | Tokens/note | "
                 "Fit 2k | Fit 4k | Fit 8k | Fit 16k |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for name, f in t["families"].items():
            if not f["works"]:
                L.append(f"| {name} | 0 | | | | | | | | | |")
                continue
            fs = f["fit_share"]
            L.append(f"| {name} | {f['works']} | {_f(f['mean_tokens'], 0)} | {_f(f['median_tokens'], 0)} | "
                     f"{f['max_tokens']:,} | {_f(f['mean_notes'], 0)} | {_f(f['tokens_per_note'])} | "
                     + " | ".join(_f(fs[str(c)], pct=True) for c in CONTEXTS) + " |")
    else:
        L.append("_Not run yet._")
    L.append("\n### 2. Training memory and throughput (real v2 batches, 262,144 tokens per optimizer step)\n")
    rows = _jsonl(out_dir / "train.jsonl")
    if rows:
        L.append("| Size | Params | Ctx | Micro × accum | Act. ckpt | Status | Timed steps | Step s (median) | "
                 "Step s (p90) | Tokens/s | MFU | Peak alloc GiB | Peak reserved GiB | Fits 20 GiB | Budget GiB | "
                 "Hours for 20 tok/param | Foreign GPU MiB (before) | GPU util before |")
        L.append("|" + "---|" * 18)
        for r in sorted(rows, key=lambda r: (r.get("params") or 0, r["ctx"], r["activation_checkpointing"])):
            res = r.get("peak_reserved_gib")
            fits = "–" if res is None or r["status"] != "ok" else ("yes" if res <= 20 else "no")
            gb = r.get("gpu_before") or {}
            L.append(f"| {r['preset']} | {_f((r.get('params') or 0) / 1e6, 1)}M | {r['ctx']:,} | "
                     f"{r['micro_batch']} × {r['grad_accum']} | {'on' if r['activation_checkpointing'] else 'off'} | "
                     f"{r['status']} | {r.get('timed_steps', '–')} | {_f(r.get('step_s_median'))} | "
                     f"{_f(r.get('step_s_p90'))} | {_f(r.get('tok_per_s'), 0)} | "
                     f"{_f(r.get('mfu_vs_362tflops'), pct=True)} | {_f(r.get('peak_alloc_gib'))} | {_f(res)} | {fits} | "
                     f"{_f(r.get('budget_gib'), 0)} | {_f(r.get('projected_hours_20tpp'), 1)} | "
                     f"{_f(gb.get('foreign_used_mib'), 0)} | {_f(gb.get('gpu_util_pct'), 0)} |")
    else:
        L.append("_Not run yet._")
    L.append("\n### 3. Generation memory and speed (random-init model, random-token prompt, KV cache to full context)\n")
    rows = _jsonl(out_dir / "gen.jsonl")
    if rows:
        L.append("| Size | Ctx | Batch | Status | New tokens per sample | Seconds | New tokens/s | Seconds per sample | "
                 "Peak alloc GiB | Peak reserved GiB | Foreign GPU MiB (before) |")
        L.append("|" + "---|" * 11)
        for r in sorted(rows, key=lambda r: (r["params"], r["ctx"], r["batch"])):
            gb = r.get("gpu_before") or {}
            L.append(f"| {r['preset']} | {r['ctx']:,} | {r['batch']} | {r['status']} | {r['new_tokens']:,} | "
                     f"{_f(r.get('seconds'), 1)} | {_f(r.get('new_tok_per_s'), 0)} | "
                     f"{_f(r.get('s_per_sample_at_batch'), 2)} | {_f(r.get('peak_alloc_gib'))} | "
                     f"{_f(r.get('peak_reserved_gib'))} | {_f(gb.get('foreign_used_mib'), 0)} |")
    else:
        L.append("_Not run yet._")
    return "\n".join(L) + "\n"


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.is_file() else []


BEGIN, END = "<!-- ctxbench:begin -->", "<!-- ctxbench:end -->"


def report(out_dir: str, md: str) -> None:
    """Replace the block between BEGIN and END in the report with fresh tables (the prose around it is kept)."""
    p = Path(md)
    text = p.read_text(encoding="utf-8")
    head, b, rest = text.partition(BEGIN)
    _, e, tail = rest.partition(END)
    if not (b and e):
        raise SystemExit(f"{md}: no {BEGIN} ... {END} block")
    body = render(Path(out_dir))
    for w in ("/ho" + "me/", "work" + "trees", "lane" + "-"):
        if w in body:
            raise SystemExit("report tables would contain a machine path")
    tmp = p.with_suffix(".tmp")
    tmp.write_text(head + BEGIN + "\n" + body + END + tail, encoding="utf-8")
    tmp.replace(p)
    print(f"wrote tables into {md}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tokens")
    t.add_argument("--train", required=True)
    t.add_argument("--tokenizer", required=True)
    t.add_argument("--experiment", default="main1909")
    t.add_argument("--out", required=True)
    tr = sub.add_parser("train")
    tr.add_argument("--data", required=True)
    tr.add_argument("--config", required=True)
    tr.add_argument("--ctx", type=int, required=True)
    tr.add_argument("--ckpt", action=argparse.BooleanOptionalAction, default=False, help="activation checkpointing")
    tr.add_argument("--steps", type=int, default=100, help="timed optimizer steps")
    tr.add_argument("--warmup", type=int, default=10, help="untimed optimizer steps first (compile)")
    tr.add_argument("--budget", type=float, default=20.0, help="GiB cap for this process")
    tr.add_argument("--compile", action=argparse.BooleanOptionalAction, default=True)
    tr.add_argument("--device", default="cuda")
    tr.add_argument("--tiny", action="store_true", help=argparse.SUPPRESS)  # CPU tests only
    tr.add_argument("--out", required=True)
    g = sub.add_parser("gen")
    g.add_argument("--preset", required=True)
    g.add_argument("--ctx", type=int, required=True)
    g.add_argument("--batches", default="1,4,16,32")
    g.add_argument("--prompt-len", type=int, default=256)
    g.add_argument("--min-p", type=float, default=0.05)
    g.add_argument("--budget", type=float, default=20.0)
    g.add_argument("--device", default="cuda")
    g.add_argument("--tiny", action="store_true", help=argparse.SUPPRESS)
    g.add_argument("--out", required=True)
    gr = sub.add_parser("genrows")
    gr.add_argument("--preset", required=True)
    gr.add_argument("--ctx", type=int, required=True)
    gr.add_argument("--slots", default="32,64,128,256")
    gr.add_argument("--jobs-per-slot", type=int, default=2)
    gr.add_argument("--lengths", help="tokens.json whose percentiles give the length caps (default: full context)")
    gr.add_argument("--checkpoint", help="a finished model instead of random init: rows stop at its <eos>; prompt X:1, "
                    "cap = its context; only token counts, end-token counts and timings are kept")
    gr.add_argument("--tokenizer", help="with --checkpoint: defaults to the path recorded in the checkpoint")
    gr.add_argument("--prompt-len", type=int, default=256)
    gr.add_argument("--min-p", type=float, default=0.05)
    gr.add_argument("--budget", type=float, default=20.0)
    gr.add_argument("--device", default="cuda")
    gr.add_argument("--tiny", action="store_true", help=argparse.SUPPRESS)
    gr.add_argument("--out", required=True)
    r = sub.add_parser("report")
    r.add_argument("out_dir")
    r.add_argument("--md", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "tokens":
        res = count_tokens(a.train, a.tokenizer, a.experiment)
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
        print(f"tokens: {res['works']} works -> {a.out}")
    elif a.cmd == "train":
        rec = train_one(a)
        _append(a.out, [rec])
        print(json.dumps({k: v for k, v in rec.items() if k not in ("git",)}), flush=True)
    elif a.cmd == "gen":
        _append(a.out, gen_one(a))
    elif a.cmd == "genrows":
        _append(a.out, genrows_one(a))
    else:
        report(a.out_dir, a.md)


if __name__ == "__main__":
    main()

"""v3 M12 (docs/v3/F1.md): the pool size per mechanism round (prereg 12.2, frozen at F2) and the D4 dry run that
times one C' round. Timings and lengths only: no sample text is read here, judged or shown.

    python -m mtmodel.poolsize rule   --context 8192 --length L          # N from the 12.2 formula
    python -m mtmodel.poolsize length --samples <gate>/<pick>/samples    # L: the pick's mean over its 500 gate rows
    python -m mtmodel.poolsize time   --pick-run runs/<pick> --n N --seed-base S --out-dir runs/v3-m12/<pick> \
        (--train c_train.jsonl | --no-header) [--g-tokens G --h-tokens H] [--filter-seconds F] [--device cuda]

rule: N_B = (H*3600 - rounds*cap*slots/T) * T / (rounds*L), with H = 24 GPU-h of B tuning's sampling, rounds = 90
(3 windows x 6 settings x R = 5), cap = the pick's context, and T, slots = the M9 refill-sampler figures inside the
20 GiB shared budget (8,757 tokens/s at 128 slots for 8k, also used for a 2k pick; 4,502 at 64 slots for 16k).
N = min(10,000, N_B) rounded down to a multiple of 500, never below the floor of 2,000; when the floor binds, the
excess hours over H are stated (the dates move by them; the pool is never cut to keep a date).

length: L = the mean of n_new_tokens (what the sampler generates and the cost model counts) over the pick's gate
pool, which must be the full gate pool (500 rows, layout (batch 128, refill)); the mean piece length
(n_piece_tokens) is reported beside it. Only the index's length fields are read, as the 3.2 gate already does.

time: one C' round's model-side steps, each through its real CLI and timed: mtmodel.v3prompts (N prompts, the pick's
header rule), ONE mt-sample --refill --unseen invocation of N samples at the pick's context (A0 decoding: temperature
1.0, no truncation), and mt-score of the pool (C_0's NLL; H_k scores the same pool with the same architecture, so it
is counted twice). The fine-tunes are estimated from the pick's own training throughput (tokens / session seconds in
its sessions.jsonl) for the token counts given (F2 values; absent, the round total is left open). The eval lane's
filter time is added when given. The dry-run pool stays in OUT_DIR marked unseen; nothing reads it but mt-score.
Its seeds must not overlap the pick's gate seeds (train seed x 1e6 + 0..499).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HOURS_B = 24.0      # 12.2: GPU-h of sampling for B tuning (its D5-D6 slot)
ROUNDS_B = 90       # 3 windows x 6 settings x R = 5
ROUNDS_ARMS = 45    # 3 arms x 3 seeds x R = 5
N_MAX, FLOOR, STEP = 10_000, 2_000, 500
SAMPLER = {2048: (8_757.0, 128), 8192: (8_757.0, 128), 16384: (4_502.0, 64)}  # context -> (T new tokens/s, slots), M9
GATE_N, GATE_LAYOUT = 500, (128, True)


def sampler_figures(context: int) -> tuple[float, int]:
    if context not in SAMPLER:
        raise ValueError(f"no M9 sampler figure for context {context} (have {sorted(SAMPLER)})")
    return SAMPLER[context]


def pool_seconds(n: int, length: float, context: int, t: float | None = None, slots: int | None = None) -> float:
    """The 12.2 cost model of one pool: N*L/T plus one cap-length tail (cap*slots/T)."""
    t0, s0 = sampler_figures(context) if t is None or slots is None else (t, slots)
    return n * length / t0 + context * s0 / t0


def rule(length: float, context: int, hours: float = HOURS_B, rounds: int = ROUNDS_B) -> dict:
    """N per round from the 12.2 formula, with the hours B tuning's sampling then takes and any excess over H."""
    if length <= 0:
        raise ValueError("mean sample length must be > 0")
    t, slots = sampler_figures(context)
    tail = rounds * context * slots / t
    n_b = (hours * 3600 - tail) * t / (rounds * length)
    n = int(min(N_MAX, max(n_b, 0)) // STEP * STEP)
    floor_binds = n < FLOOR
    n = max(n, FLOOR)
    b_hours = rounds * pool_seconds(n, length, context) / 3600
    return {"context": context, "length": length, "T": t, "slots": slots, "hours": hours, "rounds": rounds,
            "n_b": n_b, "n": n, "floor_binds": floor_binds, "b_sampling_hours": b_hours,
            "excess_hours": max(0.0, b_hours - hours)}


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def gate_length(samples: Path, n_expected: int = GATE_N, layout: tuple = GATE_LAYOUT) -> dict:
    """L from the pick's gate index: lengths only, and only of a complete gate pool of one layout."""
    index = Path(samples) / "index.jsonl"
    rows = [json.loads(x) for x in open(index) if x.strip()]
    if len(rows) != n_expected:
        raise ValueError(f"{index}: {len(rows)} rows, the gate pool has {n_expected}")
    layouts = {(r.get("batch"), r.get("refill")) for r in rows}
    if layouts != {tuple(layout)}:
        raise ValueError(f"{index}: layout {sorted(layouts, key=str)}, the gate pool's is {tuple(layout)}")
    if len({r.get("checkpoint_sha256") for r in rows}) != 1:
        raise ValueError(f"{index}: rows from more than one checkpoint")
    for k in ("n_new_tokens", "n_piece_tokens"):
        if any(not isinstance(r.get(k), int) for r in rows):
            raise ValueError(f"{index}: a row lacks {k}")
    n = len(rows)
    return {"index": str(index), "index_sha256": _sha(index), "n": n,
            "checkpoint_sha256": rows[0]["checkpoint_sha256"],
            "length": sum(r["n_new_tokens"] for r in rows) / n,
            "piece_length": sum(r["n_piece_tokens"] for r in rows) / n,
            "cap_hits": sum(not r["stopped_at_eos"] for r in rows)}


def train_rate(run: Path) -> dict:
    """Training tokens/s of a finished run: its final token count over the summed seconds of its sessions (a resumed
    run redoes the steps after its last checkpoint, so this is a slight underestimate: conservative)."""
    ends = [e for e in (json.loads(x) for x in open(Path(run) / "sessions.jsonl") if x.strip()) if e["event"] == "end"]
    if not ends or ends[-1].get("status") != "complete":
        raise ValueError(f"{run}: the run has not ended complete")
    secs = sum(e["session_s"] for e in ends)
    return {"tokens": ends[-1]["tokens"], "seconds": secs, "tokens_per_s": ends[-1]["tokens"] / secs,
            "sessions": len(ends)}


def _timed(cmd: list[str]) -> float:
    t0 = time.monotonic()
    subprocess.run(cmd, check=True)
    return time.monotonic() - t0


def _repo_commit() -> str | None:
    r = subprocess.run(["git", "-C", str(Path(__file__).resolve().parent), "rev-parse", "HEAD"], capture_output=True,
                       text=True)
    return r.stdout.strip() or None


def time_round(pick_run: Path, n: int, seed_base: int, out_dir: Path, train: str | None, experiment: str = "c1750",
               g_tokens: int | None = None, h_tokens: int | None = None, filter_seconds: float | None = None,
               slots: int | None = None, device: str = "cuda", mem_budget_gib: float = 20.0,
               concurrency: int = 3) -> dict:
    pick_run, out_dir = Path(pick_run), Path(out_dir)
    cfg = json.loads((pick_run / "config.json").read_text())["config"]
    context, train_seed = int(cfg["block_size"]), int(cfg["seed"])
    gate = (train_seed * 1_000_000, train_seed * 1_000_000 + GATE_N)
    if seed_base < gate[1] and seed_base + n > gate[0]:
        raise ValueError(f"seeds {seed_base}..{seed_base + n - 1} overlap the gate pool's {gate[0]}..{gate[1] - 1}")
    if out_dir.exists() and any(out_dir.iterdir()):
        raise ValueError(f"{out_dir} is not empty: a dry run starts in a new dir (a v3 pool is never resumed)")
    if slots is None:
        slots = sampler_figures(context)[1]
    ckpt = pick_run / "ckpt" / "best.pt"
    out_dir.mkdir(parents=True, exist_ok=True)
    py = [sys.executable, "-m"]
    prompts = out_dir / "prompts.jsonl"
    hdr = ["--train", train, "--experiment", experiment] if train else ["--no-header"]
    steps = {"prompts": _timed([*py, "mtmodel.v3prompts", *hdr, "--n", str(n), "--seed-base", str(seed_base),
                                "--out", str(prompts)])}
    steps["pool"] = _timed([*py, "mtmodel.sample", "--run", str(out_dir / "pool"), "--checkpoint", str(ckpt),
                            "--prompts", str(prompts), "--n-total", str(n), "--seed", str(seed_base),
                            "--temperature", "1.0", "--top-k", "0", "--top-p", "1.0", "--min-p", "0.0",
                            "--max-total-tokens", str(context), "--arm", "v3m12", "--batch", str(slots), "--refill",
                            "--unseen", "--device", device, "--mem-budget-gib", str(mem_budget_gib)])
    steps["nll"] = _timed([*py, "mtmodel.score", "--checkpoint", str(ckpt), "--input", str(out_dir / "pool"),
                           "--out", str(out_dir / "c0_nll.jsonl"), "--device", device,
                           "--mem-budget-gib", str(mem_budget_gib)])
    index = out_dir / "pool" / "samples" / "index.jsonl"
    rows = [json.loads(x) for x in open(index) if x.strip()]
    if len(rows) != n:
        raise ValueError(f"{index}: {len(rows)} samples, expected {n}")
    new_tokens = sum(r["n_new_tokens"] for r in rows)
    length = new_tokens / n
    t_measured = new_tokens / steps["pool"]
    rate = train_rate(pick_run)
    g_s = g_tokens / rate["tokens_per_s"] if g_tokens is not None else None
    h_s = h_tokens / rate["tokens_per_s"] if h_tokens is not None else None
    parts = [steps["prompts"], steps["pool"], 2 * steps["nll"], g_s, h_s]
    round_s = sum(parts) + (filter_seconds or 0.0) if None not in parts else None
    rec = {"code_commit": _repo_commit(), "pick_run": pick_run.name, "checkpoint_sha256": _sha(ckpt),
           "context": context, "slots": slots, "n": n, "seed_base": seed_base, "headers": bool(train),
           "device": device, "steps_s": steps, "pool": {"index_sha256": _sha(index), "new_tokens": new_tokens,
           "mean_new_tokens": length, "cap_hits": sum(not r["stopped_at_eos"] for r in rows),
           "tokens_per_s": t_measured},
           "train_rate": rate, "finetune": {"g_tokens": g_tokens, "h_tokens": h_tokens, "g_s": g_s, "h_s": h_s},
           "filter_s": filter_seconds, "round_s": round_s}
    if context in SAMPLER:
        rec["cost_model_pool_s"] = pool_seconds(n, length, context)
        rec["cost_model_ratio"] = steps["pool"] / rec["cost_model_pool_s"]
    if round_s is not None:
        rec["projection"] = {
            "concurrency": concurrency,
            "b_tuning": {"rounds": ROUNDS_B, "gpu_hours": ROUNDS_B * round_s / 3600,
                         "wall_hours_if_no_slowdown": ROUNDS_B * round_s / 3600 / concurrency},
            "arms": {"rounds": ROUNDS_ARMS, "gpu_hours": ROUNDS_ARMS * round_s / 3600,
                     "wall_hours_if_no_slowdown": ROUNDS_ARMS * round_s / 3600 / concurrency}}
    return rec


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rule")
    r.add_argument("--context", type=int, required=True)
    r.add_argument("--length", type=float, required=True)
    g = sub.add_parser("length")
    g.add_argument("--samples", required=True)
    t = sub.add_parser("time")
    t.add_argument("--pick-run", required=True)
    t.add_argument("--n", type=int, required=True)
    t.add_argument("--seed-base", type=int, required=True)
    t.add_argument("--out-dir", required=True)
    h = t.add_mutually_exclusive_group(required=True)
    h.add_argument("--train")
    h.add_argument("--no-header", action="store_true")
    t.add_argument("--experiment", default="c1750")
    t.add_argument("--g-tokens", type=int)
    t.add_argument("--h-tokens", type=int)
    t.add_argument("--filter-seconds", type=float)
    t.add_argument("--slots", type=int)
    t.add_argument("--device", default="cuda")
    t.add_argument("--mem-budget-gib", type=float, default=20.0)
    t.add_argument("--out", help="timing JSON (default OUT_DIR/timing.json)")
    a = ap.parse_args(argv)
    if a.cmd == "rule":
        print(json.dumps(rule(a.length, a.context), indent=1))
    elif a.cmd == "length":
        print(json.dumps(gate_length(Path(a.samples)), indent=1))
    else:
        rec = time_round(Path(a.pick_run), a.n, a.seed_base, Path(a.out_dir), a.train, a.experiment, a.g_tokens,
                         a.h_tokens, a.filter_seconds, a.slots, a.device, a.mem_budget_gib)
        out = Path(a.out) if a.out else Path(a.out_dir) / "timing.json"
        out.write_text(json.dumps(rec, indent=1) + "\n")
        print(json.dumps({k: rec[k] for k in ("steps_s", "round_s")}))


if __name__ == "__main__":
    main()

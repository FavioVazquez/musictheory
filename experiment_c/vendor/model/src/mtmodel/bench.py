"""M0 benchmark: tokens/s and peak memory per model size and micro-batch, plus an AdamW vs Muon smoke test.

    mt-bench throughput --out runs/bench-2026-11-21 --presets 30m,100m,250m --micro-batches 4,8,16,32
    mt-bench optim --out runs/bench-2026-11-21 --preset 30m --steps 300
    mt-bench parallel --out runs/bench-v2 --preset 30m --micro 16 --n 2 --seconds 120 --budget 41

Parallel (v2 re-benchmark): N `_one` processes of the same config side by side, each under budget/N GiB; all compile
and warm up, then time steps for --seconds from one shared start time, so the timed windows overlap. Reported: each
process's tok/s and the sum (compare with N=1 to see whether side-by-side beats sequential).

Throughput: each (preset, micro-batch) runs in its own subprocess under the hard memory cap, on uniform random
tokens (vocab 16384, ctx 2048): fwd + bwd + fused AdamW step, bf16 autocast, torch.compile, SDPA (flash backend).
Reported: tokens/s over the timed steps, peak allocated and reserved memory, our process's nvidia-smi usage, and
what other processes used before and after.

Optim: the same model trained from the same init on a learnable synthetic stream (order-1 Markov chain, 16 Zipf
successors per token, so the loss floor is known) with AdamW and with Muon at equal steps.
"""

from __future__ import annotations

from . import gpu

import argparse
import json
import math
import subprocess
import sys
import time
from dataclasses import replace
from pathlib import Path

from contextlib import nullcontext

import torch
from torch.nn.attention import SDPBackend, sdpa_kernel

from .model import PRESETS, build_model, doc_block_mask
from .train import L40S_BF16_DENSE_TFLOPS, TrainConfig, lr_mult, make_optimizers

VOCAB = 16384


def one_throughput(preset: str, micro: int, block: int, steps: int, warmup: int, budget: float,
                   compile_: bool, attn: str = "causal", doc_len: int = 400, bf16: bool = True,
                   compile_mode: str = "default", seconds: float = 0.0, start_at: float = 0.0) -> dict:
    """seconds > 0: time steps for that long instead of `steps`; start_at > 0: after warmup, wait until that epoch time
    before timing (side-by-side runs), and record how late this process was if its warmup ended after it."""
    gpu.setup_cuda(budget)
    rec = {"preset": preset, "micro_batch": micro, "block_size": block, "compile": compile_, "budget_gib": budget,
           "attn": attn, "doc_len": doc_len if attn == "doc" else None, "bf16": bf16,
           "compile_mode": compile_mode if compile_ else None}
    EOS = 1
    try:
        torch.manual_seed(0)
        model = build_model(preset, vocab_size=VOCAB, block_size=block).cuda()
        rec["params_m"] = model.num_params() / 1e6
        rec["params_non_emb_m"] = model.num_params(non_embedding=True) / 1e6
        # Check the flash kernel accepts our attention shapes (eager, forced backend: raises if unavailable).
        hd = model.cfg.n_embd // model.cfg.n_head
        q = torch.randn(1, model.cfg.n_head, block, hd, device="cuda", dtype=torch.bfloat16)
        with sdpa_kernel(SDPBackend.FLASH_ATTENTION):
            torch.nn.functional.scaled_dot_product_attention(q, q, q, is_causal=True)
        rec["flash_attention_ok"] = True
        del q
        cfg = TrainConfig(optimizer="adamw", device="cuda")
        (opt,) = make_optimizers(model, cfg)
        cmodel = (torch.compile(model) if compile_mode == "default" else torch.compile(model, mode=compile_mode)) \
            if compile_ else model
        amp = torch.autocast("cuda", dtype=torch.bfloat16) if bf16 else nullcontext()
        g = torch.Generator(device="cuda").manual_seed(0)

        def step():
            x = torch.randint(2, VOCAB, (micro, block), device="cuda", generator=g)
            y = torch.randint(2, VOCAB, (micro, block), device="cuda", generator=g)
            bm = None
            if attn == "doc":  # documents of random length around doc_len, as in packed ABC
                ends = torch.rand(micro, block, device="cuda", generator=g) < 1.0 / doc_len
                x = torch.where(ends, torch.full_like(x, EOS), x)
                bm = doc_block_mask(x, EOS)
            with amp:
                _, loss = cmodel(x, y, block_mask=bm)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            opt.zero_grad(set_to_none=True)
            return loss

        t0 = time.time()
        for _ in range(warmup):
            step()
        torch.cuda.synchronize()
        rec["warmup_s"] = time.time() - t0
        torch.cuda.reset_peak_memory_stats()
        if start_at:
            rec["late_s"] = max(0.0, time.time() - start_at)
            time.sleep(max(0.0, start_at - time.time()))
        t0 = time.time()
        n = 0
        while (time.time() - t0 < seconds) if seconds else (n < steps):
            loss = step()
            n += 1
            if seconds and n % 10 == 0:
                torch.cuda.synchronize()  # keep the wall clock honest (the CPU runs ahead of the GPU otherwise)
        loss.item()
        torch.cuda.synchronize()
        dt = time.time() - t0
        steps = n
        rec["timed_steps"], rec["t_start"], rec["t_end"] = n, t0, t0 + dt
        rec["step_s"] = dt / steps
        rec["tok_per_s"] = micro * block * steps / dt
        rec["peak_alloc_gib"] = torch.cuda.max_memory_allocated() / gpu.GIB
        rec["peak_reserved_gib"] = torch.cuda.max_memory_reserved() / gpu.GIB
        snap = gpu.nvidia_smi_snapshot()
        rec["nvsmi_ours_mib"] = snap.get("ours_used_mib")
        rec["nvsmi_others_mib"] = snap.get("others_used_mib")
        rec["gpu_util_pct_end"] = snap.get("gpu_util_pct")
        fpt = model.flops_per_token(block)
        rec["gflop_per_token"] = fpt / 1e9
        rec["mfu_vs_362tflops"] = rec["tok_per_s"] * fpt / (L40S_BF16_DENSE_TFLOPS * 1e12)
        rec["status"] = "ok"
    except torch.OutOfMemoryError as e:
        rec["status"] = "OOM"
        rec["error"] = str(e).splitlines()[0][:300]
    return rec


def throughput(args) -> list[dict]:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for preset in args.presets.split(","):
        oom = False
        for micro in (int(m) for m in args.micro_batches.split(",")):
            if oom:  # larger micro-batches will not fit either
                results.append({"preset": preset, "micro_batch": micro, "status": "skipped (smaller OOM)"})
                continue
            before = gpu.nvidia_smi_snapshot()
            cmd = [sys.executable, "-m", "mtmodel.bench", "_one", "--preset", preset, "--micro", str(micro),
                   "--block", str(args.block), "--steps", str(args.steps), "--warmup", str(args.warmup),
                   "--budget", str(args.budget), "--attn", args.attn, "--doc-len", str(args.doc_len),
                   "--compile-mode", args.compile_mode] \
                + ([] if args.compile else ["--no-compile"]) + ([] if args.bf16 else ["--no-bf16"])
            t0 = time.time()
            p = subprocess.run(cmd, capture_output=True, text=True)
            lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
            rec = json.loads(lines[-1]) if lines else {"preset": preset, "micro_batch": micro, "status": "crashed",
                                                       "error": p.stderr[-2000:]}
            rec["wall_s"] = time.time() - t0
            rec["others_before_mib"] = before.get("others_used_mib")
            rec["gpu_util_pct_before"] = before.get("gpu_util_pct")
            results.append(rec)
            oom = rec["status"] != "ok"
            print(json.dumps(rec), flush=True)
            with open(out / "throughput.jsonl", "a") as f:
                f.write(json.dumps(rec) + "\n")
    return results


def parallel(args) -> dict:
    """N identical `_one` runs side by side; their timed windows start together (see the module docstring)."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    before = gpu.nvidia_smi_snapshot()
    start_at = time.time() + args.lead
    cmd = [sys.executable, "-m", "mtmodel.bench", "_one", "--preset", args.preset, "--micro", str(args.micro),
           "--block", str(args.block), "--warmup", str(args.warmup), "--budget", str(args.budget / args.n),
           "--seconds", str(args.seconds), "--start-at", str(start_at)] + ([] if args.compile else ["--no-compile"])
    procs = [subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(args.n)]
    recs = []
    for p in procs:
        so, se = p.communicate()
        lines = [ln for ln in so.splitlines() if ln.startswith("{")]
        recs.append(json.loads(lines[-1]) if lines else {"status": "crashed", "error": se[-2000:]})
    ok = [r for r in recs if r.get("status") == "ok"]
    overlap = (min(r["t_end"] for r in ok) - max(r["t_start"] for r in ok)) if len(ok) == args.n else None
    rep = {"preset": args.preset, "micro_batch": args.micro, "n": args.n, "seconds": args.seconds,
           "budget_each_gib": args.budget / args.n, "status": "ok" if len(ok) == args.n else "failed",
           "tok_per_s_each": [r.get("tok_per_s") for r in recs], "tok_per_s_sum": sum(r["tok_per_s"] for r in ok),
           "overlap_s": overlap, "late_s": [r.get("late_s") for r in recs],
           "peak_reserved_gib_each": [r.get("peak_reserved_gib") for r in recs],
           "others_before_mib": before.get("others_used_mib"), "runs": recs}
    print(json.dumps({k: v for k, v in rep.items() if k != "runs"}), flush=True)
    with open(out / "parallel.jsonl", "a") as f:
        f.write(json.dumps(rep) + "\n")
    return rep


def markov_pool(rows: int, length: int, succ: int, seed: int) -> tuple[torch.Tensor, float]:
    g = torch.Generator(device="cuda").manual_seed(seed)
    table = torch.randint(0, VOCAB, (VOCAB, succ), device="cuda", generator=g)
    p = 1.0 / torch.arange(1, succ + 1, device="cuda", dtype=torch.float32)
    p = p / p.sum()
    entropy = float(-(p * p.log()).sum())
    pool = torch.empty(rows, length, dtype=torch.long, device="cuda")
    pool[:, 0] = torch.randint(0, VOCAB, (rows,), device="cuda", generator=g)
    for t in range(1, length):
        j = torch.multinomial(p.expand(rows, succ), 1, generator=g).squeeze(1)
        pool[:, t] = table[pool[:, t - 1], j]
    return pool, entropy


def optim_ab(args) -> dict:
    gpu.setup_cuda(args.budget)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    block, micro = args.block, args.micro
    pool, floor = markov_pool(micro * args.steps + micro * 8, block + 1, 16, seed=1)
    report = {"preset": args.preset, "steps": args.steps, "micro_batch": micro, "block_size": block,
              "tokens_per_step": micro * block, "loss_floor_nats": floor, "unigram_nats": math.log(VOCAB),
              "gpu_before": gpu.nvidia_smi_snapshot(), "runs": {}}
    base = TrainConfig(device="cuda", max_steps=args.steps, warmup_steps=max(1, args.steps // 10), decay_frac=0.2,
                       micro_batch=micro, grad_accum=1, dropout=0.0)
    for name in ("adamw", "muon"):
        cfg = replace(base, optimizer=name)
        torch.manual_seed(0)
        model = build_model(args.preset, vocab_size=VOCAB, block_size=block).cuda()
        opts = make_optimizers(model, cfg)
        cmodel = torch.compile(model)
        curve = []
        torch.cuda.reset_peak_memory_stats()
        t_steps = 0.0
        for s in range(args.steps):
            mult = lr_mult(s, cfg)
            for o in opts:
                for gr in o.param_groups:
                    gr["lr"] = gr["base_lr"] * mult
            batch = pool[s * micro : (s + 1) * micro]
            torch.cuda.synchronize()
            t0 = time.time()
            with torch.autocast("cuda", dtype=torch.bfloat16):
                _, loss = cmodel(batch[:, :-1], batch[:, 1:])
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            for o in opts:
                o.step()
            for o in opts:
                o.zero_grad(set_to_none=True)
            torch.cuda.synchronize()
            if s >= 10:  # skip compile steps
                t_steps += time.time() - t0
            curve.append(loss.item())
        model.eval()
        with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16):
            held = pool[micro * args.steps :]
            vl = torch.stack([cmodel(held[i : i + micro, :-1], held[i : i + micro, 1:])[1]
                              for i in range(0, held.shape[0], micro)]).mean().item()
        rec = {"lr": cfg.lr, "muon_lr": cfg.muon_lr if name == "muon" else None,
               "final_train_loss_avg10": sum(curve[-10:]) / 10, "heldout_loss": vl,
               "loss_at": {str(k): curve[k - 1] for k in (25, 50, 100, 200, 300, 500, 1000) if k <= len(curve)},
               "step_s": t_steps / max(1, args.steps - 10), "peak_alloc_gib": torch.cuda.max_memory_allocated() / gpu.GIB}
        report["runs"][name] = rec
        print(name, json.dumps(rec), flush=True)
        del model, opts, cmodel
        torch.cuda.empty_cache()
        torch._dynamo.reset()
    report["gpu_after"] = gpu.nvidia_smi_snapshot()
    (out / f"optim_ab_{args.preset}.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def sample_speed(args) -> list[dict]:
    """Generation throughput (KV cache, per-sample generators, min-p) with a random-init model at full context."""
    from .sample import generate

    gpu.setup_cuda(args.budget)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(0)
    model = build_model(args.preset, vocab_size=VOCAB, block_size=2048).cuda().eval()
    res = []
    for b in (int(x) for x in args.batches.split(",")):
        torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()
        t0 = time.time()
        r = generate(model, [3], list(range(b)), 1.0, 0, 1.0, args.new_tokens, -1, "cuda", args.min_p)
        torch.cuda.synchronize()
        dt = time.time() - t0
        rec = {"preset": args.preset, "batch": b, "new_tokens": args.new_tokens, "min_p": args.min_p,
               "seconds": dt, "tok_per_s": b * args.new_tokens / dt, "samples_per_hour": b / dt * 3600,
               "peak_alloc_gib": torch.cuda.max_memory_allocated() / gpu.GIB,
               "others_mib": gpu.nvidia_smi_snapshot().get("others_used_mib")}
        assert all(len(x[0]) == args.new_tokens for x in r)
        print(json.dumps(rec), flush=True)
        with open(out / "sample_speed.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
        res.append(rec)
    return res


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("throughput")
    t.add_argument("--out", required=True)
    t.add_argument("--presets", default="30m,100m,250m")
    t.add_argument("--micro-batches", default="4,8,16,32")
    t.add_argument("--block", type=int, default=2048)
    t.add_argument("--steps", type=int, default=20)
    t.add_argument("--warmup", type=int, default=5)
    t.add_argument("--budget", type=float, default=20.0)
    t.add_argument("--compile", action=argparse.BooleanOptionalAction, default=True)
    t.add_argument("--attn", choices=["causal", "doc"], default="causal")
    t.add_argument("--doc-len", type=int, default=400)
    t.add_argument("--bf16", action=argparse.BooleanOptionalAction, default=True, help="--no-bf16: fp32 (TF32 matmuls)")
    t.add_argument("--compile-mode", default="default", help="torch.compile mode, e.g. max-autotune-no-cudagraphs")
    pa = sub.add_parser("parallel")
    pa.add_argument("--out", required=True)
    pa.add_argument("--preset", required=True)
    pa.add_argument("--micro", type=int, required=True)
    pa.add_argument("--n", type=int, default=2)
    pa.add_argument("--block", type=int, default=2048)
    pa.add_argument("--warmup", type=int, default=5)
    pa.add_argument("--seconds", type=float, default=120.0)
    pa.add_argument("--lead", type=float, default=240.0, help="seconds from launch to the shared start (covers compile)")
    pa.add_argument("--budget", type=float, default=20.0, help="total GiB, split evenly")
    pa.add_argument("--compile", action=argparse.BooleanOptionalAction, default=True)
    o = sub.add_parser("optim")
    o.add_argument("--out", required=True)
    o.add_argument("--preset", default="30m", choices=list(PRESETS))
    o.add_argument("--steps", type=int, default=300)
    o.add_argument("--micro", type=int, default=8)
    o.add_argument("--block", type=int, default=2048)
    o.add_argument("--budget", type=float, default=20.0)
    sp = sub.add_parser("sample")
    sp.add_argument("--out", required=True)
    sp.add_argument("--preset", default="100m", choices=list(PRESETS))
    sp.add_argument("--batches", default="32,64,128")
    sp.add_argument("--new-tokens", type=int, default=2047)
    sp.add_argument("--min-p", type=float, default=0.05)
    sp.add_argument("--budget", type=float, default=20.0)
    one = sub.add_parser("_one")
    one.add_argument("--preset", required=True)
    one.add_argument("--micro", type=int, required=True)
    one.add_argument("--block", type=int, default=2048)
    one.add_argument("--steps", type=int, default=20)
    one.add_argument("--warmup", type=int, default=5)
    one.add_argument("--budget", type=float, default=20.0)
    one.add_argument("--compile", action=argparse.BooleanOptionalAction, default=True)
    one.add_argument("--attn", choices=["causal", "doc"], default="causal")
    one.add_argument("--doc-len", type=int, default=400)
    one.add_argument("--bf16", action=argparse.BooleanOptionalAction, default=True)
    one.add_argument("--compile-mode", default="default")
    one.add_argument("--seconds", type=float, default=0.0)
    one.add_argument("--start-at", type=float, default=0.0)
    a = ap.parse_args(argv)
    if a.cmd == "throughput":
        throughput(a)
    elif a.cmd == "optim":
        optim_ab(a)
    elif a.cmd == "sample":
        sample_speed(a)
    elif a.cmd == "parallel":
        parallel(a)
    else:
        print(json.dumps(one_throughput(a.preset, a.micro, a.block, a.steps, a.warmup, a.budget, a.compile, a.attn,
                                        a.doc_len, a.bf16, a.compile_mode, a.seconds, a.start_at)))


if __name__ == "__main__":
    main()

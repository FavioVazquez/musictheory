"""Summarize the v2 re-benchmark (speed only) into a markdown table.

    python3 -I model/scripts/bench_v2_report.py runs/bench-v2-2026-11-23 > runs/bench-v2-2026-11-23/REPORT.md

Synthetic rows: mt-bench throughput (uniform random tokens, fwd+bwd+AdamW, 30 timed steps) from throughput.jsonl and
the nocompile/fp32/autotune subdirs; side-by-side rows from parallel.jsonl (N processes, overlapping 120 s windows);
real-data rows from train-*/metrics.jsonl (mt-train on v1.4.2 main1909, no eval): median tok/s over log rows after the
first 120 s (compile and warm-up excluded). No val loss is read. Pure stdlib (-I).
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path


def rows(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def main(argv: list[str]) -> int:
    out = Path(argv[0])
    print(f"# v2 re-benchmark (speed only), {out.name}\n")
    print("Synthetic (mt-bench throughput; bf16 autocast + torch.compile unless noted; free card, 41 GiB cap)\n")
    print("| size | micro-batch | variant | tok/s | MFU | peak reserved GiB | status |")
    print("|---|---|---|---|---|---|---|")
    for sub, label in (("", "compile+bf16"), ("nocompile", "no compile"), ("fp32", "fp32 (TF32)"),
                       ("autotune", "max-autotune-no-cudagraphs")):
        for r in rows(out / sub / "throughput.jsonl" if sub else out / "throughput.jsonl"):
            tps = r.get("tok_per_s")
            print(f"| {r['preset']} | {r['micro_batch']} | {label} | {f'{tps:,.0f}' if tps else '-'} | "
                  f"{r.get('mfu_vs_362tflops', 0):.1%} | {r.get('peak_reserved_gib', 0):.1f} | {r['status']} |")
    print("\nSide by side (N identical synthetic processes, budget split evenly, timed windows overlapping)\n")
    print("| size | micro-batch | N | tok/s each | sum | overlap s | status |")
    print("|---|---|---|---|---|---|---|")
    for r in rows(out / "parallel.jsonl"):
        each = ", ".join(f"{x:,.0f}" for x in r["tok_per_s_each"] if x)
        print(f"| {r['preset']} | {r['micro_batch']} | {r['n']} | {each} | {r['tok_per_s_sum']:,.0f} | "
              f"{(r['overlap_s'] or 0):.0f} | {r['status']} |")
    print("\nReal data (mt-train, v1.4.2 main1909, ladder configs, 262,144 tokens/step, no eval; median after 120 s)\n")
    print("| run | tok/s (median) | log rows | peak allocated GiB |")
    print("|---|---|---|---|")
    for d in sorted(out.glob("train-*")):
        if not d.is_dir():
            continue
        m = [r for r in rows(d / "metrics.jsonl") if "tok_per_s" in r]
        if not m:
            print(f"| {d.name} | - | 0 | - |")
            continue
        t0 = m[0]["elapsed_s"]
        late = [r["tok_per_s"] for r in m if r["elapsed_s"] - t0 >= 120] or [r["tok_per_s"] for r in m]
        print(f"| {d.name} | {statistics.median(late):,.0f} | {len(late)} | {max(r['peak_mem_gib'] for r in m):.1f} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

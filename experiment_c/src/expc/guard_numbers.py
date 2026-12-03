"""Compute the frozen population numbers (PREREGISTRATION.md sections 4.3-4.4) and report what they remove.

  bar_validity_floor  10th percentile of c_val bar validity (numpy default 'linear', as validate.py)
  guard_maxrun        the MAXIMUM of c_train's longest identical-bar run (more looped than any real training piece)
  guard_distinct      the MINIMUM of c_train's distinct-bar share
  (draft-1 used p99/p1; on real pieces that removed 9.4% of the 1760-1800 targets against 6.0% of c_train, i.e. it
  penalised the later style's legitimate repetition, so the guard is set at the corpus extremes: it catches only loops
  beyond anything in the training corpus.) Per-piece values go to results/guard/guard_values.csv.gz.
Writes results/guard/guard_numbers.json. Real pieces only. Run: python3 -I src/expc/guard_numbers.py --workers 4
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from expc.coherence import bar_validity, degeneracy  # noqa: E402
from mteval.piece import parse_abc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FILES = {"c_train": "data/build/c1750-v1/c1750/train.jsonl", "c_val": "data/build/c1750-v1/c1750/val.jsonl", "c_test": "data/build/c1750-v1/c1750/test.jsonl",
         "target": "data/build/c1750-v1/eval_only/target_1760_1800.jsonl"}


def _one(args):
    side, line = args
    r = json.loads(line)
    p = parse_abc(r["abc"])
    run, dist = degeneracy(p)
    return side, r["id"], bar_validity(p), run, dist


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    jobs = [(s, l) for s, rel in FILES.items() for l in open(ROOT / rel)]
    with mp.Pool(a.workers) as pool:
        rows = pool.map(_one, jobs, chunksize=16)
    by = {s: [r for r in rows if r[0] == s] for s in FILES}
    nums = {
        "bar_validity_floor": float(np.percentile([r[2] for r in by["c_val"]], 10)),
        "guard_maxrun": int(max(r[3] for r in by["c_train"])),
        "guard_distinct": float(min(r[4] for r in by["c_train"] if r[3] > 0)),
    }
    removed = {}
    for s, rs in by.items():
        n = len(rs)
        f_bv = sum(r[2] < nums["bar_validity_floor"] for r in rs)
        f_run = sum(r[3] > nums["guard_maxrun"] for r in rs)
        f_dist = sum(r[4] < nums["guard_distinct"] for r in rs)
        f_any = sum(r[2] < nums["bar_validity_floor"] or r[3] > nums["guard_maxrun"] or r[4] < nums["guard_distinct"]
                    for r in rs)
        removed[s] = {"n": n, "bar_validity": f_bv, "maxrun": f_run, "distinct": f_dist, "any": f_any,
                      "share_removed": f_any / n,
                      "maxrun_p50_p90_p99": [float(np.percentile([r[3] for r in rs], q)) for q in (50, 90, 99)],
                      "distinct_p1_p10_p50": [float(np.percentile([r[4] for r in rs], q)) for q in (1, 10, 50)]}
    out = ROOT / "results" / "guard"
    out.mkdir(parents=True, exist_ok=True)
    import pandas as pd
    pd.DataFrame(rows, columns=["side", "id", "bar_validity", "maxrun", "distinct"]).to_csv(
        out / "guard_values.csv.gz", index=False)
    (out / "guard_numbers.json").write_text(json.dumps({"numbers": nums, "removed": removed}, indent=1) + "\n")
    print(json.dumps({"numbers": nums, "removed": {s: (v["any"], v["n"], round(v["share_removed"], 3)) for s, v in removed.items()}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

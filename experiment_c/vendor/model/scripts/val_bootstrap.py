"""Piece-level bootstrap of abc val bits per byte (v2 pre-registration section 3.3, "Bootstrap noise").

    python3 -I model/scripts/val_bootstrap.py runs/gen-v1.4.2-nll/main1909-s{0,1,2}-val.jsonl

Each input is mt-score output on the v1.4.2 main1909 val.jsonl (691 untransposed pieces): rows {id, nll_sum,
n_bytes, ...}. Point estimate BPB = sum(nll_sum) / (ln 2 x sum(n_bytes)) over all pieces (every token of every piece,
<eos> not scored). Bootstrap: 2,000 replicates resampling pieces with replacement, numpy default_rng(20261121); 95% CI
= 2.5th and 97.5th percentiles; noise = CI half-width as a share of the point BPB. Descriptive only (the 1% rule
decides). Needs numpy (model venv), no network, no GPU.
"""

from __future__ import annotations

import json
import math
import sys

import numpy as np

SEED, REPS = 20261121, 2000


def bootstrap(path: str, reps: int = REPS, seed: int = SEED) -> dict:
    rows = [json.loads(x) for x in open(path) if x.strip()]
    rows = [r for r in rows if r.get("nll_sum") is not None and r.get("n_bytes")]
    nll = np.array([r["nll_sum"] for r in rows], dtype=np.float64)
    nb = np.array([r["n_bytes"] for r in rows], dtype=np.float64)
    point = nll.sum() / (math.log(2) * nb.sum())
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(rows), size=(reps, len(rows)))
    bpb = nll[idx].sum(1) / (math.log(2) * nb[idx].sum(1))
    lo, hi = np.percentile(bpb, [2.5, 97.5])
    return {"file": path, "pieces": len(rows), "checkpoint": rows[0].get("checkpoint") if rows else None,
            "bpb": point, "ci95": [float(lo), float(hi)], "half_width": float((hi - lo) / 2),
            "half_width_share": float((hi - lo) / 2 / point), "sd": float(bpb.std(ddof=1)), "reps": reps,
            "seed": seed}


def main(argv: list[str]) -> int:
    for p in argv:
        print(json.dumps(bootstrap(p)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

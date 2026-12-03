"""Paired piece-level bootstrap of the relative abc val BPB gain between models scored on the same pieces
(v2 Amendment 2; checks the model lane's numbers independently).

    cd eval && uv run python -I scripts/val_bootstrap_paired.py <dir with main1909-s{0,1,2}-val.jsonl>

Inputs: mt-score rows {id, nll_sum, n_bytes} on the v1.4.2 main1909 val.jsonl (691 untransposed pieces). BPB =
sum(nll_sum) / (ln 2 x sum(n_bytes)). 2,000 replicates resampling pieces with replacement, numpy
default_rng(20261121), the same resampled pieces for both models; gain of b over a = (BPB_a - BPB_b) / BPB_a; 95% CI =
2.5th and 97.5th percentiles.
"""

import json
import math
import sys

import numpy as np


def load(path):
    rows = {}
    for x in open(path):
        r = json.loads(x)
        if r.get("nll_sum") is not None and r.get("n_bytes"):
            rows[r["id"]] = (r["nll_sum"], r["n_bytes"])
    return rows


def main(d):
    runs = {s: load(f"{d}/main1909-s{s}-val.jsonl") for s in (0, 1, 2)}
    ids = sorted(set.intersection(*(set(r) for r in runs.values())))
    assert all(runs[0][i][1] == runs[s][i][1] for s in runs for i in ids), "byte counts differ between files"
    nll = {s: np.array([runs[s][i][0] for i in ids]) for s in runs}
    nb = np.array([runs[0][i][1] for i in ids], float)
    idx = np.random.default_rng(20261121).integers(0, len(ids), size=(2000, len(ids)))
    bpb = {s: nll[s][idx].sum(1) / (math.log(2) * nb[idx].sum(1)) for s in runs}
    pt = {s: nll[s].sum() / (math.log(2) * nb.sum()) for s in runs}
    print("pieces", len(ids))
    for a, b in ((0, 1), (0, 2), (1, 2)):
        g = (bpb[a] - bpb[b]) / bpb[a]
        lo, hi = np.percentile(g, [2.5, 97.5])
        print(f"s{a} vs s{b}: gain {100 * (pt[a] - pt[b]) / pt[a]:+.2f}% [{100 * lo:+.2f}, {100 * hi:+.2f}] "
              f"half-width {100 * (hi - lo) / 2:.2f}%")


if __name__ == "__main__":
    main(sys.argv[1])

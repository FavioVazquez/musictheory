"""Precompute the per-run feature and copy caches `eval report` reads (eval/out/runs/), so a report run that waits on
another input (e.g. a classifier still training) spends no time there. Computes nothing the report does not; changes no
result. Usage (heavy, 4-core scope): uv run python scripts/warm_caches.py out/v1.4.2/index_<exp>.npz RUN_DIR...
"""
import sys
import time

from mteval.copying import CopyIndex
from mteval.report import run_copies, run_features

idx_path, runs = sys.argv[1], sys.argv[2:]
index = CopyIndex.load(idx_path)
for rd in runs:
    t = time.time()
    n = len(run_features(rd))
    run_copies(rd, index, idx_path) if n else None
    print(f"{rd}: {n} pieces, {time.time() - t:.0f} s", flush=True)

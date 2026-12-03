"""Run the model lane's canary (model/src/mtmodel/modern_canary.py on main, copied read-only to work/loader/ by
scripts/release.sh) over a build's text files, per experiment, and count every hit (its own CLI stops at 20).

    uv run python -I scripts/canary_check.py --version v1.4 [--workers 14]

main1909 files (text_train/text_val) are checked with cutoff 1909, calib1890/ files with 1890. Exit 1 on any hit.
Report: work/audit/<version>/canary_report.json (outside the build, so the manifest stays unchanged).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
from collections import Counter
from multiprocessing import Pool

DATA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_C = None


CANARY = os.path.join(DATA, "work", "loader", "modern_canary.py")


def _load():
    spec = importlib.util.spec_from_file_location("mt_modern_canary", CANARY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _init():
    global _C
    _C = _load()


def _batch(args):
    lines, cutoff = args
    hits, n = [], 0
    for ln in lines:
        r = json.loads(ln)
        n += 1
        hits += _C.record_hits(r, limit=50, cutoff=cutoff)
    return hits, n


def batches(path, cutoff, size=16 << 20):
    buf, s = [], 0
    with open(path) as fh:
        for ln in fh:
            buf.append(ln)
            s += len(ln)
            if s >= size:
                yield buf, cutoff
                buf, s = [], 0
    if buf:
        yield buf, cutoff


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--canary", help="another copy of modern_canary.py (default work/loader/, main's)")
    ap.add_argument("--tag", default="", help="suffix for the report name")
    a = ap.parse_args()
    global CANARY
    if a.canary:
        CANARY = os.path.abspath(a.canary)
    b = os.path.join(DATA, "build", a.version)
    jobs = [("main1909", 1909, os.path.join(b, f)) for f in ("text_train.jsonl", "text_val.jsonl")]
    jobs += [("calib1890", 1890, os.path.join(b, "calib1890", f)) for f in ("text_train.jsonl", "text_val.jsonl")]
    report = {"canary": CANARY, "files": {}}
    bad = False
    with Pool(a.workers, initializer=_init) as pool:
        for exp, cutoff, path in jobs:
            hits, n = [], 0
            for h, k in pool.imap_unordered(_batch, batches(path, cutoff)):
                hits += h
                n += k
            kinds = Counter(("year" if tok.startswith("year>") else "modern") for _, tok, _ in hits)
            rel = os.path.relpath(path, b)
            report["files"][rel] = {"experiment": exp, "records": n, "hits": len(hits),
                                    "records_with_hits": len({h[0] for h in hits}), "by_kind": dict(kinds),
                                    "examples": [{"id": i, "token": t, "ctx": c} for i, t, c in hits[:40]]}
            bad |= bool(hits)
            print(f"{rel} [{exp}]: {n} records, {len(hits)} hits", dict(kinds), file=sys.stderr, flush=True)
    out = os.path.join(DATA, "work", "audit", a.version)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, f"canary_report{a.tag}.json"), "w") as fh:
        json.dump(report, fh, indent=1, ensure_ascii=False)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

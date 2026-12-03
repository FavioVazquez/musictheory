"""Fill analysis.py's per-run feature cache for frozen runs ahead of the final analysis (2026-12-01, to keep the
analysis step off the critical path). It runs the same code as analysis.py (features_for_run: check_frozen first, then
the cache under runs/analysis/cache/<code key>/, keyed by the frozen manifest), so the final `analysis.py --plan`
reads these files instead of recomputing them. Prints only the run name, row count and seconds, never a feature or
target value. Refuses unfrozen runs, like analysis.py without --dev.

    python3 -I scripts/precompute_features.py --workers N RUN_DIR [RUN_DIR ...]
"""
import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from expc import analysis  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("runs", nargs="+")
    a = ap.parse_args(argv)
    train = analysis.BUILD / "c1750/train.jsonl"
    corpus_text = {it.id: it.abc for it in analysis.iter_jsonl(str(train), "c1750") if it.abc}
    analysis._CTX["index"] = analysis.CopyIndex.build((i, analysis.parse_abc(t)) for i, t in sorted(corpus_text.items()))
    analysis._CTX["corpus_text"] = corpus_text
    for d in a.runs:
        t0 = time.time()
        df = analysis.features_for_run(d, a.workers, False)
        print(f"{Path(d).name} rows {len(df)} in {time.time() - t0:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

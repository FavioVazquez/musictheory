"""Per-dir counts and syntactic health of generated pools, for the freeze report (no eval detector, no NLL).

    model/.venv/bin/python -I model/scripts/pool_stats.py runs/gen-v1.4.2-* runs/pools-v1.4.2-control-*

Per dir and per (train_seed, temperature): samples, share that ended with <eos>, share whose whole text passes the
model lane's canonical-ABC check (corpus.check_canonical_abc, the same subset the training data uses), mean new tokens.
This is a syntax proxy for "parses", not eval's parser or its NLL floor (those come after the freeze). Read-only.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

from mtmodel.corpus import LeakageError, check_canonical_abc


def stats(run: Path) -> list[dict]:
    sdir = run / "samples"
    groups: dict[tuple, list] = defaultdict(list)
    for line in (sdir / "index.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        text = (sdir / f"{r['sample_id']}.abc").read_text(encoding="utf-8", errors="replace")
        try:
            check_canonical_abc(text, r["sample_id"])
            ok = True
        except LeakageError:
            ok = False
        groups[(r.get("train_seed"), r.get("temperature"), r.get("arm"))].append((ok, r.get("stopped_at_eos"), r.get("n_new_tokens", 0)))
    out = []
    for (ts, temp, arm), v in sorted(groups.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
        n = len(v)
        out.append({"dir": run.name, "arm": arm, "train_seed": ts, "temperature": temp, "n": n,
                    "eos": round(sum(1 for _, e, _ in v if e) / n, 4), "canonical_abc": round(sum(ok for ok, _, _ in v) / n, 4),
                    "mean_new_tokens": round(sum(t for _, _, t in v) / n)})
    return out


def main(argv: list[str]) -> int:
    for a in argv:
        p = Path(a)
        if not (p / "samples" / "index.jsonl").exists():
            print(f"{p.name}: no samples/index.jsonl")
            continue
        for row in stats(p):
            print(json.dumps(row))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Each chapter has 3 to 6 guided tracks (content/SCHEMA.md; director, 2026-11-27: six allowed since chapter 9).

The context chapter (what-came-after) has none by design: it plays the other chapters' records, so 0 is allowed there
and nowhere else. Fails (exit 1) on any other chapter with fewer than 3 or more than 6 tracks.

    .venv/bin/python scripts/check-tracks.py [--content DIR] [slug ...]      (default: every chapter in course.json)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
MIN, MAX = 3, 6
CONTEXT = {"what-came-after"}   # no guided tracks of its own, by design


def main(argv):
    content = COURSE / "content"
    if "--content" in argv:
        i = argv.index("--content")
        content = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    slugs = argv or [c["slug"] for c in json.loads((COURSE / "content" / "course.json").read_text())["chapters"]]
    bad = 0
    for s in slugs:
        f = content / s / "chapter.json"
        if not f.exists():
            print(f"skip  {s}: no chapter.json")
            continue
        n = len(json.loads(f.read_text()).get("tracks", []))
        ok = (MIN <= n <= MAX) or (n == 0 and s in CONTEXT)
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'}  {s}: {n} guided tracks" + ("" if ok else f" (allowed {MIN} to {MAX})"))
    print(f"check-tracks: {bad} failing" if bad else "check-tracks: all chapters within 3 to 6 tracks")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

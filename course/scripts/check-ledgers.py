"""Q-LEDGERS (design CH10-A, gate on 6d4a1e4, 2026-11-27): no guide score keeps a staff far off its lines for bars on end.
The synced Gymnopedie switched its upper staff to the bass clef at bar 19 (the course's prepared copy kept the
accompaniment's \\change Staff=bass inside the treble staff's voices), so the tune and chords sat 2-6 ledger lines above
it through bars 20-31 and again in the second pass; the pitch check passed, the pitches being right under the clef drawn.

For each built guide score (OUT/<chapter>/media/*-score.svg.js, the studio's engraving), per measure and staff, the
number of ledger lines (distinct lines in the staff's "ledgerLines above/below" groups). Reports any run of RUN or more
consecutive measures in which one staff needs MIN or more ledger lines (above or below) in every measure.
Usage: check-ledgers.py OUT [slug ...]. Exit 1 on any run.
"""
import re
import sys
from pathlib import Path

# a staff whose source itself writes that far out (checked in the .ly), by score file and staff number
ALLOW = {("opera-orchestra-nations", "mountain-king-score.svg.js", 2):
         "the left hand's written low B0 (mountain-king.ly, b,,, from bar 2), as engraved in the source"}
RUN, MIN = 4, 5   # 3-4 lines are ordinary piano writing (Pathetique, the Nocturne, Maple Leaf); the Gymnopedie reached 7


def measures(svg):
    """[(measure index, [(staff index, max ledger lines above, below)])] in document order."""
    out = []
    parts = re.split(r'(?=<g [^>]*data-class="measure")', svg)
    for k, p in enumerate(parts[1:]):
        staffs = re.split(r'(?=<g [^>]*data-class="staff")', p)[1:]
        row = []
        for si, st in enumerate(staffs):
            best = {"above": 0, "below": 0}
            for side, body in re.findall(r'class="ledgerLines (above|below)">(.*?)</g></g>', st, flags=re.S):
                ys = set(re.findall(r'<path d="M\d+ (\d+) L', body))
                best[side] = max(best[side], len(ys))
            row.append((si, best["above"], best["below"]))
        out.append((k + 1, row))
    return out


def main():
    out = Path(sys.argv[1])
    slugs = sys.argv[2:] or sorted(p.parent.name for p in out.glob("*/index.html") if not p.parent.name.startswith("zz-"))
    bad = 0
    for slug in slugs:
        for f in sorted((out / slug / "media").glob("*-score.svg.js")):
            raw = f.read_text(errors="replace")
            ms = measures(raw.replace('\\"', '"').replace("\\/", "/"))   # the SVG sits in a JS string
            nst = max((len(r) for _, r in ms), default=0)
            runs = []
            for si in range(nst):
                cur = []
                for k, row in ms + [(None, [])]:
                    v = next(((a, b) for s, a, b in row if s == si), (0, 0))
                    if k is not None and max(v) >= MIN:
                        cur.append((k, v))
                    else:
                        if len(cur) >= RUN:
                            runs.append((si, cur))
                        cur = []
            runs = [(si, cur) for si, cur in runs if (slug, f.name, si + 1) not in ALLOW]
            for si, cur in runs:
                print(f"FAIL {slug}/{f.name}: staff {si + 1}, measures {cur[0][0]}-{cur[-1][0]} need {MIN}+ ledger lines in every "
                      f"bar (max above {max(a for _, (a, b) in cur)}, below {max(b for _, (a, b) in cur)})")
            print(f"{'ok  ' if not runs else 'FAIL'} {slug}/{f.name}: {len(ms)} measures, {len(runs)} runs")
            bad += len(runs)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

"""STROKE-TIER (design's gate of a71a4d7, 2026-11-28: at 390 the WebGL tier's stems, beams and staff lines in world II read
about 15 grey levels darker than the 2D tier's, 123 against 138, because the filled heads' darker rim acted on the whole cut).
The darker rim belongs to the heads alone (director: a GL-only fix, rims only, strokes back to 8028bfc's weight), so the
WebGL tier's thin strokes must match 8028bfc's, the build before the rims: for each state, the mean grey of the ink outside
every notehead (the heads' boxes from tools/line-check.js, dbg.notesAhead and notesBehind, grown 4 px) inside the strip's
band, on the text-hidden shot. Fails when it differs from the reference by more than 6. (A GL-against-2D comparison was
tried first and dropped: the tiers already differ by 6-20 on 8028bfc under this measure.)
  python3 -I tools/stroke-check.py <GL shots dir> <reference GL shots dir (8028bfc)> [job ...]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

GL, D2 = Path(sys.argv[1]), Path(sys.argv[2])   # this build, the reference
TOL = 6.0

def lc_of(d):
    out = {}
    for j in json.loads((d / 'report.json').read_text()):
        try: out[j['job']] = json.loads(j['title'])
        except Exception: pass
    return out

def stroke_mean(png, lc):
    L = np.asarray(Image.open(png).convert('L'), dtype=np.float32)
    d = lc.get('dpr', 1) or 1
    g = lc.get('dbg') or {}
    heads = [b for b in (g.get('notesAhead', []) + g.get('notesBehind', []))]
    if len(heads) < 3: return None, 0
    x0 = int(min(b[0] for b in heads) * d); x1 = int(max(b[2] for b in heads) * d)
    y0 = int((min(b[1] for b in heads) - 24) * d); y1 = int((max(b[3] for b in heads) + 24) * d)
    y0, x0 = max(0, y0), max(0, x0); band = L[y0:y1, x0:x1]
    mask = np.ones(band.shape, bool)
    for b in heads:
        a0, c0 = int((b[0] - 4) * d) - x0, int((b[1] - 4) * d) - y0
        a1, c1 = int((b[2] + 4) * d) - x0, int((b[3] + 4) * d) - y0
        mask[max(0, c0):max(0, c1), max(0, a0):max(0, a1)] = False
    paper = float(np.percentile(band, 90))
    ink = mask & (band < 0.8 * paper)
    return (float(band[ink].mean()) if ink.sum() > 50 else None), int(ink.sum())

lg, l2 = lc_of(GL), lc_of(D2)
jobs = sys.argv[3:] or sorted(set(lg) & set(l2))
fails = 0
for job in jobs:
    if job not in lg or job not in l2: print(f'{job}: not shot in both builds'); fails += 1; continue
    mg, ng = stroke_mean(GL / f'{job}-hid.png', lg[job]); m2, n2 = stroke_mean(D2 / f'{job}-hid.png', l2[job])
    if mg is None or m2 is None: print(f'{job}: no world II heads to mask (GL {ng} px, 2D {n2} px)'); continue
    bad = abs(mg - m2) > TOL; fails += bad
    print(f"{job}: thin strokes GL {mg:.1f} / reference {m2:.1f} (n {ng} / {n2})" + (f'  STROKE-TIER differs by {abs(mg - m2):.1f} (more than {TOL:.0f})' if bad else '  ok'))
print(f'stroke-check: {fails} fail(s)')
sys.exit(1 if fails else 0)

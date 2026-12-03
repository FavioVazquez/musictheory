"""Ribbon contrast per column (design lane, 2026-11-25; the hero's GL-tier hits: ribbon ink on the navy at the bar).

Usage: python3 -I hero-ribbon-contrast.py TIERS_DIR [--min 3.0]
Reads TIERS_DIR/index.json (hero-tier-shots.mjs) and, for every shot with a ribbon box, takes the box (CSS px times the
device pixel ratio) and, per pixel column, the WCAG contrast of the track line (the row that differs most from the box's ground) against the
ground 4 CSS px below it. The track runs the whole box, so a run of weak columns is where the line cannot be seen. Prints per shot: the tier the page
took, the share of columns under 1.5:1 and under --min, and the x ranges (CSS px) of the runs under --min.
Writes TIERS_DIR/ribbon-contrast.json.
"""
import json
import sys

import numpy as np
from PIL import Image

d = sys.argv[1]
MIN = float(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 3.0


def lum(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


out = []
for s in json.load(open(f'{d}/index.json')):
    if not s.get('ribbon'):
        out.append({**s, 'note': 'no ribbon on screen'})
        print(f"{s['want']:3} {s['name']:24} tier={s.get('tier')} no ribbon on screen")
        continue
    k = s.get('dpr') or 1
    x, y, w, h = [round(v * k) for v in s['ribbon']]
    im = np.asarray(Image.open(s['file']).convert('RGB')).astype(float)
    x0, y0 = max(0, x), max(0, y)
    box = im[y0:min(im.shape[0], y + h), x0:min(im.shape[1], x + w)]
    if box.size == 0:
        out.append({**s, 'note': 'ribbon box off the shot'})
        continue
    L = lum(box)
    # the track line: the row that differs most from the box's own ground over the whole width; its contrast per
    # column is taken against the ground a few rows below it (the fill bars sit above the line, the year labels lower)
    ground_row = np.median(L, axis=0)
    dev = np.abs(L - ground_row[None, :]).mean(axis=1)
    lr = int(np.argmax(dev)); gr = min(L.shape[0] - 1, lr + int(round(4 * k)))
    a, g = L[lr], L[gr]
    c = (np.maximum(a, g) + 0.05) / (np.minimum(a, g) + 0.05)
    weak = c < MIN
    runs, start = [], None
    for i, v in enumerate(list(weak) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= 3 * k:
                runs.append([round((x0 + start) / k), round((x0 + i) / k), round(float(c[start:i].min()), 2)])
            start = None
    r = {'name': s['name'], 'want': s['want'], 'tier': s.get('tier'), 'cols': int(c.size), 'line_row_css': round((y0 + lr) / k, 1),
         'under_1_5': round(float((c < 1.5).mean()), 3), 'under_min': round(float(weak.mean()), 3), 'runs': runs[:12]}
    out.append(r)
    print(f"{s['want']:3} {s['name']:24} tier={s.get('tier'):6} under 1.5: {r['under_1_5']:.3f}  under {MIN}: "
          f"{r['under_min']:.3f}  runs (css x0, x1, min): {runs[:6]}")
json.dump(out, open(f'{d}/ribbon-contrast.json', 'w'), indent=1)

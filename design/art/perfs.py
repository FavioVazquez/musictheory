"""Real perforations from a backlit 88-note roll scan, as a sprite sheet for the hero lane's punch shader.

Takes single, isolated holes only (one punch each, no chains), so the sheet shows the shape of a hole and the paper
fibre at its rim, never a musical pattern. Writes design/out/materials/5/perforations/{perfs.png, perfs.json}:
an 8x2 grid of 64 px cells, each a hole centred, value = transmitted light (1 = open hole), plus each hole's
measured diameter in scan px and the scan's px per mm (88-note rolls are 11 1/4 in wide).
  python3 -I design/art/perfs.py
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
SRC = HERE / 'raw' / 'bne' / 'RP_5194_rollo.jpg'
OUT = HERE.parent / 'out' / 'materials' / '5' / 'perforations'

a = np.asarray(Image.open(SRC).convert('L'), dtype=np.float32)
W = a.shape[1]
paper = ndimage.median_filter(a[::4, ::4], 15)
paper = np.kron(paper, np.ones((4, 4)))[: a.shape[0], : a.shape[1]]
bright = a > paper + 28
lab, n = ndimage.label(bright)
objs = ndimage.find_objects(lab)
sizes = ndimage.sum(bright, lab, range(1, n + 1))
cells, info = [], []
rng = np.random.default_rng(3)
order = rng.permutation(n)
for i in order:
    sl = objs[i]
    h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
    if not (6 <= h <= 16 and 6 <= w <= 16 and 0.75 < h / w < 1.33 and sizes[i] > 0.6 * h * w * 0.785):
        continue
    cy, cx = (sl[0].start + sl[0].stop) // 2, (sl[1].start + sl[1].stop) // 2
    y0, x0 = cy - 16, cx - 16
    if y0 < 0 or x0 < 0 or y0 + 32 > a.shape[0] or x0 + 32 > W:
        continue
    win = lab[y0:y0 + 32, x0:x0 + 32]
    if len(set(np.unique(win)) - {0, i + 1}):      # isolated: no other hole within the 32 px window
        continue
    p = a[y0:y0 + 32, x0:x0 + 32]
    base = np.median(paper[y0:y0 + 32, x0:x0 + 32])
    t = np.clip((p - base) / max(float(p.max() - base), 1.0), 0, 1)
    cells.append(np.asarray(Image.fromarray((t * 255).astype(np.uint8)).resize((64, 64), Image.LANCZOS)))
    info.append({'diameter_px': round((h + w) / 2, 1), 'scan_xy': [int(cx), int(cy)]})
    if len(cells) == 16:
        break
OUT.mkdir(parents=True, exist_ok=True)
sheet = np.zeros((128, 512), np.uint8)
for k, c in enumerate(cells):
    sheet[(k // 8) * 64:(k // 8 + 1) * 64, (k % 8) * 64:(k % 8 + 1) * 64] = c
Image.fromarray(sheet, 'L').save(OUT / 'perfs.png', optimize=True)
# the same holes at native scan resolution (32 px cells, no resampling), and their mean radial profile: transmitted
# light against distance from the hole's centre in hole radii, for a clean procedural edge at any size
nat = np.zeros((64, 256), np.uint8); prof = np.zeros(24); cnt = np.zeros(24)
for k, c in enumerate(info):
    cx, cy = c['scan_xy']; p = a[cy - 16:cy + 16, cx - 16:cx + 16]
    base = np.median(paper[cy - 16:cy + 16, cx - 16:cx + 16]); t = np.clip((p - base) / max(float(p.max() - base), 1.0), 0, 1)
    nat[(k // 8) * 32:(k // 8 + 1) * 32, (k % 8) * 32:(k % 8 + 1) * 32] = (t * 255).astype(np.uint8)
    yy, xx = np.mgrid[0:32, 0:32]; r = np.hypot(xx - 15.5, yy - 15.5) / (c['diameter_px'] / 2)
    for i in range(24):
        sel = (r >= i * 0.1) & (r < (i + 1) * 0.1)
        if sel.any(): prof[i] += t[sel].mean(); cnt[i] += 1
Image.fromarray(nat, 'L').save(OUT / 'perfs-native.png', optimize=True)
ok = cnt > 0                                                         # bins the pixel grid never hit: interpolate
radial = [round(float(v), 3) for v in np.interp(np.arange(24), np.flatnonzero(ok), (prof / np.maximum(cnt, 1))[ok])]
px_per_mm = W / (11.25 * 25.4)
(OUT / 'perfs.json').write_text(json.dumps({'cells': info, 'cell_px': 64, 'native_cell_px': 32, 'scan_px_per_mm': round(px_per_mm, 3),
    'radial_profile_step_radii': 0.1, 'radial_profile': radial,
    'note': 'scan width taken as the 11 1/4 in roll width; holes are from RP5194 (archive.org, Public Domain Mark), single isolated punches only'}, indent=1))
print(len(cells), 'holes; mean diameter', round(float(np.mean([c['diameter_px'] for c in info])) / px_per_mm, 2), 'mm')

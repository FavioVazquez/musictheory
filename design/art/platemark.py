"""A plate-mark mask measured from a real intaglio sheet (Zumbach, Leiden 1743; Rijksmuseum RP-P-1938-1383, CC0).

The plate's edge is found where plate tone begins: median luminance across the sheet's middle third, smoothed, and
the first sustained drop below the paper margin's level from each side. Writes
design/out/materials/2/plate-mark/{mask.png, platemark.json}:
  mask.png        the whole sheet at 1024 px wide: 0 = margin, 1 = inside the plate, with a short ramp at the edge
                  (the bevel is not measurable from a flat scan; the ramp width is a starting value, tune by eye)
  platemark.json  the plate rectangle as fractions of the sheet, the margin-to-plate tone ratio, and the method
  python3 -I design/art/platemark.py
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
SRC = HERE / 'raw' / 'rijks' / 'RP-P-1938-1383.jpg'
OUT = HERE.parent / 'out' / 'materials' / '2' / 'plate-mark'
a = np.asarray(Image.open(SRC).convert('L'), dtype=np.float32)
H, W = a.shape
col = ndimage.gaussian_filter1d(np.median(a[H // 3: 2 * H // 3, :], 0), 4)
row = ndimage.gaussian_filter1d(np.median(a[:, W // 3: 2 * W // 3], 1), 4)


def edge(p, margin_from, step):
    """Scan inward from one side: margin level is the median of the outer 2-9 percent (clear of the plate); the edge is the first index
    where the profile stays 2.5 levels below it for 40 px."""
    n = len(p)
    idx = range(n) if step > 0 else range(n - 1, -1, -1)
    lo, hi = int(n * 0.02), int(n * 0.09)
    margin = float(np.median(p[lo:hi] if step > 0 else p[n - hi:n - lo]))
    run = 0
    for i in idx:
        if (step > 0 and i < lo) or (step < 0 and i > n - lo):
            continue
        run = run + 1 if p[i] < margin - 2.5 else 0
        if run >= 40:
            return i - step * 39, margin
    raise SystemExit('no plate edge found')


(x0, mL), (x1, mR) = edge(col, 0, 1), edge(col, 0, -1)
(y0, mT), (y1, mB) = edge(row, 0, 1), edge(row, 0, -1)
inside = float(np.median(a[y0 + 200:y1 - 200, x0 + 60:x0 + 160]))   # the plate-tone strip between edge and border
margin = float(np.median([mL, mR, mT, mB]))
OUT.mkdir(parents=True, exist_ok=True)
w = 1024; h = round(w * H / W); s = w / W
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
ramp = 2.5                                                          # px at 1024 wide; a starting value
d = np.minimum.reduce([xx - x0 * s, x1 * s - xx, yy - y0 * s, y1 * s - yy])
mask = np.clip(0.5 + d / ramp, 0, 1)
Image.fromarray((mask * 255 + 0.5).astype(np.uint8), 'L').save(OUT / 'mask.png', optimize=True)
spec = {
    'source': 'Rijksmuseum RP-P-1938-1383 (Zumbach, Institutiones musicae, Tab. I, Leiden 1743), CC0',
    'sheet_px': [W, H],
    'plate_px': [int(x0), int(y0), int(x1), int(y1)],
    'plate_frac': [round(x0 / W, 4), round(y0 / H, 4), round(x1 / W, 4), round(y1 / H, 4)],
    'margin_luma': round(margin, 1), 'plate_tone_luma': round(inside, 1), 'tone_ratio': round(inside / margin, 4),
    'method': 'median luminance profiles across the middle third, first 40 px run 2.5 levels under the margin',
    'not_measured': 'emboss depth and bevel width (a flat scan cannot show them); mask ramp is 2.5 px at 1024 wide',
}
(OUT / 'platemark.json').write_text(json.dumps(spec, indent=1))
print(spec['plate_frac'], 'tone ratio', spec['tone_ratio'])

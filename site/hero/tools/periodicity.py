"""Block and lattice check for paper textures and captures: the mean horizontal and vertical gradient at each phase
mod 8. An 8x8 JPEG block edge shows as one high phase; a resampling lattice as a repeating pattern. min/max near 1
means no grid.
  python3 -I tools/periodicity.py <image> [x0 y0 x1 y1] [--channel R|G|B|L]"""
import sys

import numpy as np
from PIL import Image

args = [a for a in sys.argv[1:] if not a.startswith("--")]
ch = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--channel=")), "L")
im = Image.open(args[0]).convert("RGB")
if len(args) == 5:
    im = im.crop(tuple(int(v) for v in args[1:5]))
a = np.asarray(im.convert("L") if ch == "L" else im.getchannel(ch), dtype=np.float32)
for axis, name in ((1, "x"), (0, "y")):
    g = np.abs(np.diff(a, axis=axis)).mean(axis=1 - axis)
    idx = np.arange(len(g))
    ph = [float(g[idx % 8 == k].mean()) for k in range(8)]
    print(f"{name}: min/max {min(ph) / max(ph):.2f}  " + " ".join(f"{p:.2f}" for p in ph))

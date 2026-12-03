"""Shift-proof diff (design lane, 2026-11-25): a page that grows pushes every later stop, so a plain pixel diff marks them
all. Here each pixel row of a changed new capture is looked up among all rows of the old build's captures at the same
mode and width; rows found nowhere are new pixels. Rows are compared as ink masks (far from the row median), not colours. Prints bands (y0-y1, image px) of new rows of >= 3 rows.
Usage: python3 -I rowdiff.py OLD_CH NEW_CH PIXDIFF.json OUT.json"""
import json, sys, os, hashlib, glob
import numpy as np
from PIL import Image
old, new, pd, outp = sys.argv[1:5]
d = json.load(open(pd)); res = {}
cache = {}
def rows(p):
    a = np.asarray(Image.open(p).convert('RGB'))
    g = a.astype(int).sum(axis=2)
    a = np.packbits(np.abs(g - np.median(g, axis=1, keepdims=True)) > 120, axis=1)   # ink only: the paper's grain is page-fixed and moves with every shift
    n = a.shape[1] // 8   # eight column strips, each matched on its own (sticky side panels share rows with the page)
    return [tuple(hashlib.md5(r[j * n:(j + 1) * n].tobytes()).digest() for j in range(8)) for r in a]
for k, v in sorted(d.items()):
    if isinstance(v, float) and v <= 0.002: continue
    if v == 'old-only': continue
    mode, w = k.split('/')[:2]
    if (mode, w) not in cache:
        s = set()
        for p in glob.glob(f'{old}/{mode}/{w}/*.png'):
            for r in rows(p): s.update((j, h) for j, h in enumerate(r))
        cache[(mode, w)] = s
    r = rows(f'{new}/{k}'); s = cache[(mode, w)]
    miss = [i for i, hs in enumerate(r) if any((j, h) not in s for j, h in enumerate(hs))]
    bands, st, pv = [], None, None
    for i in miss + [10**9]:
        if st is None: st = pv = i
        elif i == pv + 1: pv = i
        else:
            if pv - st >= 2: bands.append([st, pv])
            st = pv = i
    res[k] = {'new_rows': len(miss), 'bands': bands[:20]}
json.dump(res, open(outp, 'w'), indent=0)
n = sum(1 for x in res.values() if x['bands'])
print(len(res), 'checked;', n, 'with new bands;', sum(x['new_rows'] for x in res.values()), 'new rows')

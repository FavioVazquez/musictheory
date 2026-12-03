"""Pixel diff (scripts/qa-pixdiff.py) of course captures, new build vs old (design lane, 2026-11-25). Usage: python3 -I pixdiff.py OLD NEW OUT.json
Per png present in both trees (same relative path): share of pixels changed by more than 24 levels; size change noted."""
import json, sys, os
import numpy as np
from PIL import Image
old, new, outp = sys.argv[1:4]
res = {}
for root, _, files in os.walk(new, followlinks=True):
    for f in files:
        if not f.endswith('.png'): continue
        rel = os.path.relpath(os.path.join(root, f), new)
        o = os.path.join(old, rel)
        if not os.path.exists(o): res[rel] = 'new-only'; continue
        a = np.asarray(Image.open(o).convert('RGB')).astype(int); b = np.asarray(Image.open(os.path.join(new, rel)).convert('RGB')).astype(int)
        if a.shape != b.shape: res[rel] = f'size {a.shape[:2]}->{b.shape[:2]}'; continue
        res[rel] = round(float((np.abs(a - b).max(axis=2) > 24).mean()), 5)
for root, _, files in os.walk(old):
    for f in files:
        if f.endswith('.png'):
            rel = os.path.relpath(os.path.join(root, f), old)
            if rel not in res: res[rel] = 'old-only'
json.dump(res, open(outp, 'w'), indent=0)
num = [v for v in res.values() if isinstance(v, float)]
print(len(res), 'same', sum(v == 0 for v in num), 'changed>0', sum(v > 0 for v in num), 'changed>0.002', sum(v > 0.002 for v in num), 'other', len(res) - len(num))

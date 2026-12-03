"""The filled heads' rim at phone width (owner, 2026-11-27, "the filled rims darker is better I think"): per state, the
median head-to-paper ratio of world II's filled heads (the head's 10th-percentile ink against the 90th percentile of a box
10 px wider, on the text-hidden shot; the heads' boxes from tools/line-check.js). With tools/stroke-check.py it pins the
GL-only fix of design's a71a4d7 gate: the heads keep the darker rim, the strokes keep 8028bfc's weight.
  python3 -I tools/rim-weight.py <shots dir> [<shots dir> ...]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
for d in map(Path, sys.argv[1:]):
    for j in json.loads((d / 'report.json').read_text()):
        try: lc = json.loads(j['title'])
        except Exception: continue
        g = lc.get('dbg') or {}; k = lc.get('dpr', 1) or 1
        heads = [b for b in g.get('notesAhead', []) + g.get('notesBehind', []) if len(b) < 5 or not b[4]]
        L = np.asarray(Image.open(d / f"{j['job']}-hid.png").convert('L'), dtype=np.float32)
        rs = []
        for b in heads:
            x0, y0, x1, y1 = (int(v * k) for v in b[:4])
            c = L[max(0, y0):y1, max(0, x0):x1]; r = L[max(0, y0 - 10):y1 + 10, max(0, x0 - 10):x1 + 10]
            if c.size < 9: continue
            rs.append((np.percentile(r, 90) + 12.75) / (np.percentile(c, 10) + 12.75))
        print(f"{d.parent.name}/{d.name} {j['job']}: {len(rs)} filled heads, median {np.median(rs):.2f}:1" if rs else f"{d.name} {j['job']}: no filled heads")

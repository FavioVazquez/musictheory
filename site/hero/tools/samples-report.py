"""The model's samples on the line: reads a tools/samples-check.json capture. For each readable sample, counts the
pixels of the model's vermilion ink in the strip right of the tracker bar (band from window.__geo, plus 40 px each
way); fails under MIN_INK of the strip's area (a blank or smudged strip: owner, 2026-11-25, samples 8 and 9). For the
unreadable one, fails if its text is missing or starts left of the tracker bar plus 20 px.

  python3 -I tools/samples-report.py shots/samples-check [--report <report.json>]   exit 1 on any failure; with the
  report, sample N on the page must be the report's list (a) entry N
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

MIN_INK = 0.006   # share of the strip's pixels in the model's ink: the shortest sample (13 notes) gives 1.2%, the
                  # blank strips of 2026-11-25 gave 0.00-0.03%


LIST_A = []


def main():
    global LIST_A
    out = Path(sys.argv[1]); bad = 0
    if len(sys.argv) > 3 and sys.argv[2] == '--report':   # the page's samples, in order, must be the report's list (a)
        LIST_A = [e['sample_id'] for e in json.loads(Path(sys.argv[3]).read_text())['examples']['arms']['A']['first_by_id']]
    for j in json.loads((out / 'report.json').read_text()):
        try:
            g = json.loads(j['title'])
        except Exception:
            print(j['job'], 'no result', ' '.join(j.get('errors') or [])); bad += 1; continue
        n = int(j['job'].rsplit('-', 1)[1])
        if LIST_A and g.get('sampleId') != LIST_A[n - 1]:
            print(f"{j['job']}: FAIL the page shows {g.get('sampleId')}, the report's list (a) has {LIST_A[n - 1]} at {n}"); bad += 1; continue
        if g.get('sample') is not None and g['sample'] != n - 1:
            print(f"{j['job']}: FAIL the page shows sample {g['sample'] + 1}"); bad += 1; continue
        if g.get('text'):
            ok = g['text'][0] >= g['track'] + 20
            print(f"{j['job']}: unreadable sample, its text starts at x {g['text'][0]:.0f} (tracker bar {g['track']:.0f}) {'ok' if ok else 'FAIL'}")
            bad += not ok; continue
        im = np.asarray(Image.open(out / f"{j['job']}-a.png").convert('RGB'), dtype=np.int16)
        x0 = int(max(0, g['track'] + 20)); y0 = int(max(0, g['band'][0] - 40)); y1 = int(min(im.shape[0], g['band'][1] + 40))
        a = im[y0:y1, x0:]
        r, gg, b = a[..., 0], a[..., 1], a[..., 2]
        ink = (r > 140) & (r - gg > 70) & (r - b > 70)
        share = float(ink.mean()) if ink.size else 0.0
        ok = share >= MIN_INK
        print(f"{j['job']}: {g.get('label')}, model ink {100 * share:.2f}% of the strip right of the bar {'ok' if ok else 'FAIL'}")
        bad += not ok
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

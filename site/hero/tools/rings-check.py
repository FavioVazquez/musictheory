"""Open heads darker (owner, 2026-11-26): world II's cut draws open heads' shaded rim darker, and nothing else changes.
Compares a capture of the base build (1ec0f6d, before the change) with one of the new build, state by state, on the
head boxes tools/line-check.js records (dbg.notesAhead / notesBehind; the 5th field marks an open head, from the new
build). Fails if
  - an open head ahead of the light is under the regression guard (NOTE-INK's FLOOR, 1.75:1), or the state's open
    heads have no lighter rim than before (median not above the base's),
  - any other head box (filled heads ahead, every head behind the light, inked) differs from the base by one byte,
  - the two builds' boxes differ (the states did not land on the same frame).
  python3 -I tools/rings-check.py <base capture dir> <new capture dir> [--json out.json]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image

FLOOR = 1.75   # tools/lines-report.py, NOTE-INK's per-head regression guard (director's ruling, 2026-11-26)
base, new = Path(sys.argv[1]), Path(sys.argv[2])
out_json = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None

def jobs(d):
    return {j['job']: j for j in json.loads((d / 'report.json').read_text()) if isinstance(j, dict) and j.get('title')}
def lum(a):
    a = a[..., :3] / 255.; a = np.where(a <= 0.03928, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); return a @ [0.2126, 0.7152, 0.0722]
def px(b, d):
    return [int(round(v * d)) for v in b[:4]]
def head_ratio(L, b, d):   # as tools/lines-report.py's NOTE-INK: 90th pct of a ring 10 px out over the head's 10th pct, staff-line rows left out
    x0, y0, x1, y1 = px(b, d); c = L[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
    if c.shape[0] < 3 or c.shape[1] < 3: return None
    pad = int(10 * d); ring = L[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]; paper = float(np.percentile(ring, 90))
    wl = L[:, max(0, x0 - int(24 * d)):max(0, x0 - int(3 * d))]; wr = L[:, min(L.shape[1], x1 + int(3 * d)):min(L.shape[1], x1 + int(24 * d))]
    keep = [i for i in range(c.shape[0]) if not all(w.shape[1] >= 4 and float(np.mean(w[y0 + i] < 0.8 * paper)) >= 0.6 for w in (wl, wr))]
    if len(keep) < 2: return None
    return (paper + 0.05) / (float(np.percentile(c[keep], 10)) + 0.05)

B, N = jobs(base), jobs(new); fails, rows = [], {}
for name in sorted(N):
    if name not in B: fails.append(f'{name}: not in the base capture'); continue
    lb, ln = json.loads(B[name]['title']), json.loads(N[name]['title']); d = ln.get('dpr', 1)
    gb, gn = lb.get('dbg') or {}, ln.get('dbg') or {}
    ab, an, bb, bn = gb.get('notesAhead', []), gn.get('notesAhead', []), gb.get('notesBehind', []), gn.get('notesBehind', [])
    if [b[:4] for b in ab] != [b[:4] for b in an] or [b[:4] for b in bb] != [b[:4] for b in bn]:
        fails.append(f'{name}: the head boxes differ between the builds ({len(ab)}/{len(an)} ahead, {len(bb)}/{len(bn)} behind)'); continue
    if not an and not bn: rows[name] = {'heads': 0}; continue
    ib = np.asarray(Image.open(base / f'{name}-hid.png').convert('RGB'), dtype=np.int16); inn = np.asarray(Image.open(new / f'{name}-hid.png').convert('RGB'), dtype=np.int16)
    Lb, Ln = lum(ib.astype(float)), lum(inn.astype(float))
    opn = [b for b in an if len(b) > 4 and b[4] == 1]
    other = [b for b in an if not (len(b) > 4 and b[4] == 1)] + bn
    diffs = []
    for b in other:
        x0, y0, x1, y1 = px(b, d); diffs.append(int(np.abs(inn[max(0, y0):y1, max(0, x0):x1] - ib[max(0, y0):y1, max(0, x0):x1]).max(initial=0)))
    rb = [r for r in (head_ratio(Lb, b, d) for b in opn) if r is not None]; rn = [r for r in (head_ratio(Ln, b, d) for b in opn) if r is not None]
    row = {'ahead': len(an), 'behind': len(bn), 'open_ahead': len(opn), 'other_heads': len(other), 'other_max_byte_diff': max(diffs) if diffs else None,
           'open_base': [round(float(np.median(rb)), 2), round(min(rb), 2)] if rb else None, 'open_new': [round(float(np.median(rn)), 2), round(min(rn), 2)] if rn else None,
           'frame_px_changed': int((np.abs(inn - ib).max(axis=2) > 0).sum())}
    rows[name] = row
    if diffs and max(diffs) > 0: fails.append(f'{name}: {sum(x > 0 for x in diffs)} of {len(other)} other head boxes changed (max {max(diffs)})')
    if rn and min(rn) < FLOOR: fails.append(f'{name}: an open head ahead at {min(rn):.2f}:1, under the guard {FLOOR}:1')
    if rn and rb and np.median(rn) <= np.median(rb): fails.append(f'{name}: open heads not darker (median {np.median(rb):.2f} -> {np.median(rn):.2f})')
    if len(opn) != len(rn): fails.append(f'{name}: {len(opn) - len(rn)} open heads could not be measured')
for name, r in rows.items():
    if r.get('heads') == 0: print(f'{name}: no world II heads'); continue
    print(f"{name}: {r['ahead']} ahead ({r['open_ahead']} open), {r['behind']} behind; open (median, lowest) {r['open_base']} -> {r['open_new']}; "
          f"other {r['other_heads']} heads, max byte diff {r['other_max_byte_diff']}; frame px changed {r['frame_px_changed']}")
withopen = sum(1 for r in rows.values() if r.get('open_ahead'))
print(f'{len(rows)} states, {withopen} with open heads ahead, {len(fails)} fails')
for f in fails: print('FAIL', f)
if out_json: Path(out_json).write_text(json.dumps({'rows': rows, 'fails': fails}, indent=1))
sys.exit(1 if fails else 0)

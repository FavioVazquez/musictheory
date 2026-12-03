"""Design QA of b4e82a8, the five older 1440 majors, as checks (director, 2026-11-27):
  FRAME  a framed world's piece (eras 2-4: copper plates, neoclassical page, litho card) under the playhead, up to 1.1
         screens wide, is held whole on a desktop screen: its border (x0 - 20 .. x1 + 20) inside the viewport, at every #at=<its year> (1280x720, 1440x900, 1920x1080,
         2560x1440) and at every 1440 scroll stop (stop-000..027). Catches 1440 #at=1896 (off the right) and stop-022
         (off the left).
  BARS   no bar of a real piece but its last runs over 2.5 times its piece's median bar: an early edition's long rest
         read at face value made 1697's first bar four bars long (5 s of it silence: 1440 #at=1697).
  SPACE  no invisible space in a model sample's engraving: its silences are drawn as rests (1440 sample-02's empty bar).
  SAYS   the page says what the model wrote: a sample shown whole says so (sample 2), a sample whose voices write bars
         three times as long as the others' says so (samples 6 and 9), read from the samples card at #at=after-N.
  python3 -I tools/frames-check.py <dist> <shots dir>     (after tools/frames-check.sh has run the captures)"""
import json, re, statistics, sys
from pathlib import Path

dist, shots = Path(sys.argv[1]), Path(sys.argv[2])
fails, lines = [], []
PAD = 20   # the frame's border sits about 20 px outside the piece's x0..x1 (1440 #at=1896 on b4e82a8: x0 57, border at 37)
idx = json.loads((dist / 'data' / 'line.json').read_text())

for p in idx['pieces']:
    if p.get('kind') == 'generated': continue
    d = json.loads((dist / 'data' / 'line' / f"{p['n']}.json").read_text())
    ms = [m[1] for m in d['measures']] + [d['end_ms']]; L = [b - a for a, b in zip(ms, ms[1:])][:-1]
    if len(L) >= 2:
        r = max(L) / statistics.median(L)
        lines.append(f"BARS  {p['year']}: {len(L) + 1} bars, longest (but the last) {r:.2f}x the median")
        if r > 2.5: fails.append(f"BARS {p['year']} {p.get('title')}: a bar {r:.2f}x the median ({max(L)} ms)")

for S in idx.get('samples', []):
    d = json.loads((dist / 'data' / 'line' / f"{S['n']}.json").read_text())
    n = len(re.findall(r'class="space"', d['svg']))
    lines.append(f"SPACE sample {S['k'] + 1}: {n} invisible spaces")
    if n: fails.append(f"SPACE sample {S['k'] + 1}: {n} invisible spaces (silences not drawn as rests)")

rep = {j['job']: j for j in json.loads((shots / 'report.json').read_text()) if isinstance(j, dict)}
for name, j in sorted(rep.items()):
    try: t = json.loads(j.get('title') or '{}')
    except ValueError: t = {}
    if name.startswith('fr-'):
        if t.get('skip'): lines.append(f"FRAME {name}: past the end, skipped"); continue
        if 'pieces' not in t: fails.append(f"FRAME {name}: no reading ({(j.get('errors') or [''])[0][:120]})"); continue
        cur = [q for q in t['pieces'] if q['cur']]
        for q in cur:
            w = q['b'] - q['a']
            if w > 1.1 * t['W'] and q.get('era') != 2: lines.append(f"FRAME {name}: {q['year']} {w} px wide, more than 1.1 screens: it scrolls with the playhead, not checked"); continue
            ok = q['a'] - PAD >= 0 and q['b'] + PAD <= t['W']
            lines.append(f"FRAME {name}: {q['year']} at {q['a']}..{q['b']} (border {q['a'] - PAD}..{q['b'] + PAD}) of {t['W']} {'ok' if ok else 'OFF'}")
            if not ok: fails.append(f"FRAME {name}: the {q['year']} piece's border at {q['a'] - PAD}..{q['b'] + PAD}, the screen 0..{t['W']}")
        if not cur: lines.append(f"FRAME {name}: no framed piece under the playhead")
    elif name.startswith('sp-'):
        k = int(name.split('-')[1]); S = next((x for x in idx['samples'] if x['k'] == k - 1), None); note = t.get('note', '')
        want = []
        if S and S.get('whole') and not S.get('longBars'): want.append('this is the whole piece')
        if S and S.get('longBars'): want.append('times as long as the others')
        if k in (2,): want.append('this is the whole piece')
        if k in (6, 9): want.append('times as long as the others')
        for w in sorted(set(want)):
            ok = w in note
            lines.append(f"SAYS  sample {k}: '{w}' {'said' if ok else 'MISSING'}")
            if not ok: fails.append(f"SAYS sample {k}: the card does not say '{w}' (it says: {note[:160]!r})")

print('\n'.join(lines))
print(f"frames-check: {len(fails)} fail(s)")
for f in fails: print('FAIL', f)
sys.exit(1 if fails else 0)

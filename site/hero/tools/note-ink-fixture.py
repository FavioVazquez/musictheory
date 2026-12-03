"""NOTE-INK fixture (director's ruling, 2026-11-27: "fix the check so a head keeps its own rim on the top line, and prove
the old check drops it on a fixture"). Draws four capture states the way tools/lines.mjs saves them (report.json, each
job's -hid.png and -txt.png, the page's head boxes in dbg.notesAhead), runs a lines-report.py on them and checks what its
NOTE-INK rule says about each:

  fx-rim-on-line    heads as the "Paper, darker edges" look draws them (an opaque light disc, a dark shaded rim at its
                    lower left), each resting on a staff line so the rim's bottom rows are the line's rows: must PASS
  fx-rim-in-space   the same heads between the lines (the control): must PASS
  fx-ghost-clear    see-through paper discs with no rim, the line showing through: must FAIL
  fx-ghost-opaque   opaque paper discs with no rim, the line hidden: must FAIL

  python3 -I tools/note-ink-fixture.py tools/lines-report.py <scratch dir>     exit 0 if every case comes out as it must
060f954's report (git show 060f954:site/hero/tools/lines-report.py) fails fx-rim-on-line: it drops the line's rows whole,
rim and all."""
import json, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image

report, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
W, H = 1280, 720
PAPER, DISC, INK = (226, 219, 204), (237, 232, 221), (84, 72, 56)   # luminance about 0.72, 0.80 and 0.07, as 060f954's captures
TOP, GAP = 300, 9                                                    # five staff lines, 2 px, 9 px apart (1280 #at=1697: 2-3 rows)
HW, HH = 8, 7                                                        # a head's box (1280: 6.8-7.9 x 5.8-6.8 px)
RIM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.9              # the rim's width in px (its offset from the disc)


def state(kind):
    a = np.empty((H, W, 3), dtype=float); a[:] = PAPER
    for k in range(5):
        a[TOP + k * GAP:TOP + k * GAP + 2, 80:W - 80] = INK
    boxes = []
    for i in range(14):
        x0 = 240 + i * 56
        # on a line: the box's last two rows are the second line's two rows; in a space: centred between
        # the second and third lines
        y0 = TOP + GAP + 2 - HH if kind == 'rim-on-line' else TOP + GAP + (GAP - HH) // 2 + 1
        yy, xx = np.mgrid[0:HH, 0:HW]
        def inside(dx, dy):
            return ((xx + 0.5 - HW / 2 - dx) / (HW / 2)) ** 2 + ((yy + 0.5 - HH / 2 - dy) / (HH / 2)) ** 2 <= 1.0
        disc = inside(0, 0)
        sub = a[y0:y0 + HH, x0:x0 + HW]
        if kind == 'ghost-clear':
            sub[disc] = 0.85 * sub[disc] + 0.15 * np.array(PAPER)
        else:
            sub[disc] = PAPER if kind == 'ghost-opaque' else DISC
        if kind.startswith('rim'):
            sub[disc & ~inside(RIM, -RIM)] = INK   # the shaded rim: the disc less itself moved up and right (the light's side)
        boxes.append([x0, y0, x0 + HW, y0 + HH, 0])
    return Image.fromarray(a.round().astype(np.uint8)), boxes


want = {'rim-on-line': True, 'rim-in-space': True, 'ghost-clear': False, 'ghost-opaque': False}
rep = []
for kind in want:
    img, boxes = state(kind)
    img.save(out / f'fx-{kind}-hid.png'); img.save(out / f'fx-{kind}-txt.png')
    lc = {'W': W, 'H': H, 'dpr': 1, 'boxes': [], 'dbg': {'card': None, 'clefZone': None, 'notesAhead': boxes, 'notesBehind': []}}
    rep.append({'job': f'fx-{kind}', 'title': json.dumps(lc), 'errors': []})
(out / 'report.json').write_text(json.dumps(rep))
r = subprocess.run([sys.executable, '-I', str(report), str(out), '--json', str(out / 'lines.json')], capture_output=True, text=True)
said = {}
for line in r.stdout.splitlines():
    if line.startswith('fx-'):
        cur = line.split(':')[0][3:]; said[cur] = []
    elif line.strip().startswith('NOTE-INK'):
        said[cur].append(line.strip())
res = {x['job'][3:]: (x.get('noteInk') or {}).get('notesAhead') for x in json.loads((out / 'lines.json').read_text())}
bad = 0
for kind, ok in want.items():
    got = not said.get(kind)
    m = res.get(kind)
    print(f"{kind:13s} must {'pass' if ok else 'fail'}: {'passes' if got else 'fails'}  median {m[0]:.2f}:1, lowest {m[1]:.2f}:1 over {m[2]} heads" if m else f"{kind}: no reading")
    if not m or got != ok:
        bad += 1; print('FAIL', kind, (said.get(kind) or ['NOTE-INK silent'])[0])
print(f"note-ink-fixture: {bad} fail(s) ({report})")
sys.exit(1 if bad else 0)

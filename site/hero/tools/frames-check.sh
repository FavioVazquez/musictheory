#!/usr/bin/env bash
# The five older 1440 majors from design's gate of b4e82a8 as one check (tools/frames-check.py says what each catches):
# captures (WebGL tier) of every framed piece's #at=<year> at four desktop sizes, the 1440 scroll stops, and the samples
# card of samples 2, 6 and 9; then the data checks on <dist>. Sandbox off (Chromium).
#   bash tools/frames-check.sh <dist> <out dir>
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; dist="$1"; out="$2"; mkdir -p "$out"
python3 -I - "$dist" "$out/plan.json" <<'EOF'
import json, sys
from pathlib import Path
dist, plan = Path(sys.argv[1]), sys.argv[2]
idx = json.loads((dist / 'data' / 'line.json').read_text())
years = [p['year'] for p in idx['pieces'] if p.get('kind') != 'generated' and 2 <= p.get('era', 0) <= 4]
read = ("(() => { const L = window.__line, st = window.__st; if (window.__past) { document.title = JSON.stringify({ skip: true }); return; }"
        " if (!L || !st) { document.title = JSON.stringify({ err: 'no debug' }); return; } const W = innerWidth, cam = st.camX, out = [];"
        " for (const p of L.pieces) { const e = p.meta.era; if (e < 2 || e > 4 || p.meta.kind === 'generated') continue; const a = p.x0 - cam, b = p.x1 - cam;"
        " if (b < 0 || a > W) continue; out.push({ year: p.meta.year, era: e, a: Math.round(a), b: Math.round(b), cur: p.i === st.pi }); }"
        " document.title = JSON.stringify({ W, cam, pi: st.pi, pieces: out }); })()")
jobs = []
for w, h in ((1280, 720), (1440, 900), (1920, 1080), (2560, 1440)):
    for y in years:
        jobs.append({'name': f'fr-{w}-{y}', 'w': w, 'h': h, 'query': f'?debug#at={y}', 'steps': [{'wait': 8500}, {'wait': 800}, {'eval': read}, {'wait': 50, 'shot': 'v'}]})
for s in range(28):
    jobs.append({'name': f'fr-1440-stop-{s:03d}', 'w': 1440, 'h': 900, 'query': '?debug', 'steps': [{'wait': 6500},
        {'eval': f"(() => {{ const y = {s} * innerHeight / 2; window.__past = y > document.documentElement.scrollHeight - innerHeight + 1; if (!window.__past) scrollTo(0, y); }})()"},
        {'settle': 10000}, {'wait': 800}, {'eval': read}, {'wait': 50, 'shot': 'v'}]})
for k in (2, 6, 9):
    jobs.append({'name': f'sp-{k}', 'w': 1440, 'h': 900, 'query': f'?debug#at=after-{k}', 'steps': [{'wait': 9500}, {'wait': 800},
        {'eval': "(() => { const n = document.querySelector('.samples .sp-note'); document.title = JSON.stringify({ note: n ? n.textContent.replace(/\\s+/g, ' ').trim() : '' }); })()"},
        {'wait': 50, 'shot': 'v'}]})
json.dump(jobs, open(plan, 'w'))
print(len(jobs), 'jobs')
EOF
SHOOT_GPU=1 SHOOT_DIST="$dist" SHOOT_PORT="${FRAMES_PORT:-8973}" bash "$here/tools/shoot.sh" "$out" "$out/plan.json" > "$out/shoot.log" 2>&1 || echo "capture failed (log $out/shoot.log)"
python3 -I "$here/tools/frames-check.py" "$dist" "$out"

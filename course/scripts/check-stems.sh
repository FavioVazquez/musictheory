#!/usr/bin/env bash
# Q-STEMS (director 2026-11-29, after the reading lane found BWV 846's left hand with crossed stems for 34 bars): no
# engraved score a built tree ships has a two-voice staff whose first voice's stems go down or second voice's go up.
# Runs studio's own engrave.stem_problems on every */media/*-score.svg.js (the shipped wrapper) in the tree.
#   bash course/scripts/check-stems.sh OUT [STUDIO]      exit 1 on any crossed stem
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="$(cd "${1:?OUT}" && pwd)"
studio="${2:-${STUDIO:-$here/../studio}}"
[ -f "$studio/src/studio/engrave.py" ] || { echo "check-stems: studio not found at $studio (pass STUDIO)" >&2; exit 2; }
cd "$studio"
UV_PROJECT_ENVIRONMENT="$here/.venv-studio" OMP_NUM_THREADS=1 uv run --frozen python -I - "$out" <<'PY'
import json, re, sys
from pathlib import Path
from studio.engrave import stem_problems
out = Path(sys.argv[1]); bad = []; n = 0
# a score whose flagged stems are its source's own, per studio (stem_problems counts direction per layer and can't tell
# this from a swap): exempt only those measures, only up to that many stems, and only with no second-voice stem up
EXEMPT = {"waltz-score.svg.js": dict(measures={"b1wqk7rz", "a1bhntis", "jj9dimd", "m1re2rzc", "rclw107"}, most=11,
          why="waltz-op64-2: layer-1 stems down in bars 69, 73, 74, 86, 89 are the 1847 Brandus print's own (all left-hand "
              "stems down; voice 5 below voice 6's held note); no crossing (studio, 2026-11-29 10:35Z)")}
for f in sorted(out.glob("*/media/*-score.svg.js")):
    m = re.search(r'\)\((".*?"),(".*")\);\s*$', f.read_text(), re.S)
    if not m:
        bad.append(f"{f.relative_to(out)}: not a score wrapper"); continue
    svg = json.loads(m.group(2)); n += 1
    p = stem_problems(svg)
    ex = EXEMPT.get(f.name)
    if ex and p["layer2_up"] == 0 and p["layer1_down"] <= ex["most"] and all(w[0] in ex["measures"] for w in p["where"]):
        print(f"note {f.relative_to(out)}: {p['layer1_down']} first-voice stems down, exempt: {ex['why']}"); continue
    if p["layer1_down"] or p["layer2_up"]:
        bad.append(f"{f.relative_to(out)}: {p['layer1_down']} first-voice stems down, {p['layer2_up']} second-voice stems up (bars {p['where'][:4]})")
print(f"{'ok  ' if not bad else 'FAIL'} Q-STEMS: {n} score(s), {len(bad)} with crossed stems")
for b in bad[:40]:
    print("FAIL", b)
sys.exit(1 if bad else 0)
PY

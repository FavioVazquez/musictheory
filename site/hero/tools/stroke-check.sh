#!/usr/bin/env bash
# STROKE-TIER on one build: the 390 world-II states design measured (#at=1668, 1697, 1750, stop-010), shot in the WebGL tier
# on this build and on the reference (8028bfc's gate dist), then tools/stroke-check.py. Sandbox off (Chromium).
#   bash tools/stroke-check.sh <dist> <out dir> [<reference dist>]
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; dist=${1:?dist}; out=${2:?out dir}; ref=${3:-$here/.work/gate-8028bfc/dist}
export PATH="$HOME/.local/share/fnm/node-versions/v22.22.2/installation/bin:$PATH"
mkdir -p "$out"
node "$here/tools/lines.mjs" > /dev/null   # the full plan (tools/lines.json); this check shoots its own copy
python3 -I -c "import json,sys; json.dump([j for j in json.load(open(sys.argv[1])) if j['name'] in ('ln-390-1668','ln-390-1697','ln-390-1750','ln-390-stop-010')], open(sys.argv[2],'w'))" "$here/tools/lines.json" "$out/plan.json"
SHOOT_DIST="$dist" SHOOT_GPU=1 bash "$here/tools/shoot.sh" "$out/gl" "$out/plan.json" > "$out/gl.log" 2>&1
[ -f "$out/ref/report.json" ] || SHOOT_DIST="$ref" SHOOT_GPU=1 bash "$here/tools/shoot.sh" "$out/ref" "$out/plan.json" > "$out/ref.log" 2>&1
python3 -I "$here/tools/stroke-check.py" "$out/gl" "$out/ref"

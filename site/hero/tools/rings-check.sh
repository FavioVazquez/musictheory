#!/usr/bin/env bash
# Open heads darker (owner, 2026-11-26): every world II state of tools/lines.json (each width's #at=1656, 1668, 1697,
# 1750 and the phone's and 1440's first ten stops), captured from the base build and the new one, in both tiers
# (SHOOT_GPU=1 WebGL, 0 the 2D tier), one capture at a time, then tools/rings-check.py on each pair. Sandbox off.
#   bash tools/rings-check.sh <base dist> <new dist> <out dir>
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"; base="$1"; new="$2"; out="$3"; mkdir -p "$out"
export PATH="$HOME/.local/share/fnm/node-versions/v22.22.2/installation/bin:$PATH"
node "$here/tools/lines.mjs" >/dev/null   # the plan carries tools/line-check.js as it is now (its 5th box field)
# each job seeds Math.random (mulberry32, seed 1909): the 2D tier draws its paper grain and stars from it once per load,
# so without it two captures of one build differ by up to 9 levels over the whole frame (1ec0f6d against itself)
python3 -I -c "import json,re,sys; seed='(()=>{let a=1909;Math.random=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};})();'; json.dump([dict(j, init=seed) for j in json.load(open(sys.argv[1])) if re.search(sys.argv[3], j['name'])], open(sys.argv[2], 'w'))" "$here/tools/lines.json" "$out/plan.json" "${RINGS_ONLY:-^ln-[0-9]+-(1656|1668|1697|1750|stop-00[0-9])$}"
rc=0
for tier in 1 0; do
  for b in base new; do
    d=$base; [ $b = new ] && d=$new
    SHOOT_GPU=$tier SHOOT_DIST="$d" SHOOT_PORT="${RINGS_PORT:-8972}" bash "$here/tools/shoot.sh" "$out/$b-gpu$tier" "$out/plan.json" > "$out/$b-gpu$tier.log" 2>&1 || { echo "capture $b gpu$tier failed (log $out/$b-gpu$tier.log)"; rc=1; }
  done
  echo "== tier $([ $tier = 1 ] && echo WebGL || echo 2D)"
  python3 -I "$here/tools/rings-check.py" "$out/base-gpu$tier" "$out/new-gpu$tier" --json "$out/gpu$tier.json" > "$out/gpu$tier.txt" 2>&1 || rc=1
  grep -E '^(FAIL|[0-9]+ states)' "$out/gpu$tier.txt"
done
exit $rc

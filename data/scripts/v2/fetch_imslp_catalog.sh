#!/usr/bin/env bash
# v2 frame (b): save the full IMSLP work list (metadata only) via the IMSLP API. Sandbox off (imslp.org). Resumable.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=raw/imslp_catalog/2026-11-23
mkdir -p "$out"
start=0
while :; do
  f="$out/worklist.s$(printf %06d "$start").json"
  if [ ! -s "$f" ]; then
    for try in 1 2 3 4 5; do
      code=$(curl -sS --max-time 180 -A 'musictheory-research-client' -o "$f.part" -w '%{http_code}' \
        "https://imslp.org/imslpscripts/API.ISCR.php?account=worklist/disclaimer=accepted/sort=id/type=2/start=$start/retformat=json" || echo 000)
      [ "$code" = 200 ] && python3 -I -c 'import json,sys; json.load(open(sys.argv[1]))' "$f.part" 2>/dev/null && break
      echo "start=$start HTTP $code, retry $try" >&2; sleep $((try * 20)); code=000
    done
    [ "$code" = 200 ] || { echo "giving up at start=$start" >&2; exit 1; }
    mv "$f.part" "$f"; sleep 2
  fi
  more=$(python3 -I -c 'import json,sys; print(int(json.load(open(sys.argv[1]))["metadata"]["moreresultsavailable"]))' "$f")
  [ "$more" = 1 ] || break
  start=$((start + 1000))
  [ $((start % 20000)) = 0 ] && echo "start=$start"
done
(cd "$out" && sha256sum worklist.*.json > SHA256SUMS)
echo ALL DONE

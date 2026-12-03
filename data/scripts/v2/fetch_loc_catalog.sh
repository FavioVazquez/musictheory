#!/usr/bin/env bash
# v2 frame (b): save the LoC catalogue JSON pages of the general sheet-music collections (metadata only, no scans).
# Usage: bash scripts/v2/fetch_loc_catalog.sh  (sandbox off: loc.gov). Resumable: existing non-empty pages are kept.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=raw/loc_catalog/2026-11-23
mkdir -p "$out"
colls="american-sheet-music-1820-to-1860 american-sheet-music-1870-to-1885 american-sheet-music-after-1885
early-american-sheet-music historic-sheet-music musical-theater-sheet-music"
for c in $colls; do
  sp=1
  while :; do
    f="$out/$c.p$(printf %03d "$sp").json"
    if [ ! -s "$f" ]; then
      for try in 1 2 3 4 5; do
        code=$(curl -sS --max-time 180 -A 'musictheory-research-client' -o "$f.part" -w '%{http_code}' \
          "https://www.loc.gov/collections/$c/?fo=json&c=1000&sp=$sp&at=results,pagination" || echo 000)
        [ "$code" = 200 ] && break
        echo "$c p$sp HTTP $code, retry $try" >&2; sleep $((try * 20))
      done
      [ "$code" = 200 ] || { echo "giving up on $c p$sp" >&2; exit 1; }
      mv "$f.part" "$f"; sleep 3
    fi
    nxt=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["pagination"]["next"] or "")' "$f")
    echo "$c p$sp done"
    [ -n "$nxt" ] || break
    sp=$((sp + 1))
  done
done
(cd "$out" && sha256sum *.json > SHA256SUMS)
echo ALL DONE

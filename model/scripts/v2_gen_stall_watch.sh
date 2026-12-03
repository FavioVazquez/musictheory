#!/usr/bin/env bash
# Stall watch for the v2 generation chain (director 2026-11-29 20:43 UTC: "if the chain waits more than 10 minutes,
# message me, so the GPU doesn't sit idle unnoticed").
#
#   bash model/scripts/v2_gen_stall_watch.sh [LOG] [KNOWN_STALL_START]
#
# Reads only the chain's own log lines (runs/v2-gen.log; the score phase logs the same lines): "waiting for scope room" / "waiting for GPU budget" start a
# wait; "scope check:", "wrote N samples", "scored N pieces", "set done" or "V2 GEN/SCORE DONE" end it. Exits 0 with one line as soon as
#   STALL <start> (<n> min): <last wait line>   a wait older than STALL_MIN minutes (default 10) that is not KNOWN_STALL_START
#   RESUMED <time> after stall <start>          the known stall (argument 2) ended
#   DONE                                         V2 GEN DONE or V2 SCORE DONE was logged
# and exits 2 after MAX_H hours (default 8) with "watch timed out". The caller re-arms it with the reported start.
set -euo pipefail
LOG="${1:-runs/v2-gen.log}"
KNOWN="${2:-}"
STALL_MIN="${STALL_MIN:-10}"
MAX_H="${MAX_H:-8}"
end=$(( $(date +%s) + MAX_H * 3600 ))

while (( $(date +%s) < end )); do
  # Last line that ends a wait, and the first wait line after it.
  state="$(awk '
    / v2-gen: V2 (GEN|SCORE) DONE/ { done=1 }
    / v2-gen: scope check:| v2-gen: set done:|^(wrote [0-9]+ samples|scored [0-9]+ pieces)/ { start=""; last=""; if (match($0, /^[0-9-]+ [0-9:]+/)) ended=substr($0, RSTART, RLENGTH) }
    / v2-gen: waiting for / { if (start=="") start=$1" "$2; last=$0 }
    END { if (done) print "DONE"; else printf "%s\037%s\037%s\n", start, ended, last }
  ' "$LOG")"
  if [[ "$state" == DONE ]]; then echo "DONE"; exit 0; fi
  IFS=$'\037' read -r start ended last <<< "$state"
  if [[ -n "$KNOWN" && "$start" != "$KNOWN" ]]; then
    # The resume time is the timestamp of the last line that ended a wait ("wrote" lines carry none).
    echo "RESUMED ${ended:-$(date -u '+%F %T')} UTC after stall $KNOWN"; exit 0
  fi
  if [[ -n "$start" && "$start" != "$KNOWN" ]]; then
    age=$(( ( $(date +%s) - $(date -u -d "$start" +%s) ) / 60 ))
    if (( age >= STALL_MIN )); then echo "STALL $start ($age min): $last"; exit 0; fi
  fi
  sleep 60
done
echo "watch timed out"; exit 2

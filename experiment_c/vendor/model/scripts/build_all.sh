#!/usr/bin/env bash
# Build tokenizers + streams for main1909, calib1890 and the score-only control in parallel, under the RSS watchdog.
# Usage: BUILD=/path/to/data/build/vX bash model/scripts/build_all.sh [main1909] [calib1890] [scores]
# Host limits (CLAUDE.md "Heavy jobs"): the whole set runs in one `systemd-run --user --scope` (MemoryMax 48G, 8 cores,
# nice 10); this needs the Bash sandbox off (the user bus is blocked inside it). Each set gets CORES/3 threads.
set -uo pipefail
CORES="${CORES:-8}"
if [[ -z "${MT_SCOPED:-}" ]]; then
  exec systemd-run --user --scope -q -p MemoryMax="${MEM_MAX:-48G}" -p CPUQuota="$((CORES * 100))%" nice -n 10 \
    env MT_SCOPED=1 CORES="$CORES" bash "$0" "$@"
fi
cd "$(dirname "$0")/../.."
B="${BUILD:?set BUILD to the data build dir}"; V="$(basename "$B")"; mkdir -p runs/data/logs
run() { local name=$1; shift; local t0=$(date +%s)
  if python3 -I model/scripts/rss.py bash model/scripts/build_data.sh "$B" "$@" > runs/data/logs/$V-$name.log 2>&1; then s=ok; else s="FAILED($?)"; fi
  echo "$name $s $(( $(date +%s) - t0 ))s"; }
sets=("${@:-main1909 calib1890 scores}")
n_sets=$(wc -w <<< "${sets[*]}"); export THREADS=$(( CORES / n_sets > 1 ? CORES / n_sets : 1 ))
for s in ${sets[@]}; do
  case $s in main1909) run main1909 main1909 & ;; calib1890) run calib1890 calib1890 & ;;
             scores) run main1909-scores main1909 scores & ;; esac
done
wait

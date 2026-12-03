#!/usr/bin/env bash
# Chained Experiment C selections (2026-12-01): the R selections (verdict path) for each seed first, then N (C-N,
# exploratory). Each step waits for that seed's 15 NLL files, then for room (project 22 / 150 during Signpost's loan,
# box 30), and runs c1750_select.sh in its own 2-core, 24G scope. Run with the sandbox off.
#   bash experiment_c/scripts/c1750_select_chain.sh "1 R" "2 R" "0 N" "1 N" "2 N"
set -euo pipefail
EXPC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
M=$(git rev-parse --show-toplevel)
cd "$EXPC"
for job in "$@"; do
  read -r s pop <<<"$job"
  until [[ $(ls runs/nll | grep -c "^s$s-.*\.jsonl$") -ge 15 ]]; do echo "$(date '+%F %T') select s$s: waiting for its NLL files"; sleep 60; done
  until MT_PROJECT_CORES=22 MT_PROJECT_MEM_G=150 bash $M/release/project-room.sh 2 24 >/dev/null 2>&1 \
        && bash $M/release/scope-room.sh 2 30 >/dev/null 2>&1; do
    echo "$(date '+%F %T') select s$s $pop: room waiting"; sleep 60
  done
  POPS=$pop bash $M/model/scripts/scoped.sh 24G 2 bash scripts/c1750_select.sh "$s" \
    || { rc=$?; echo "$(date '+%F %T') select s$s $pop exited $rc"; exit "$rc"; }
done
echo "$(date '+%F %T') select chain done: $*"

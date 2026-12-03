#!/usr/bin/env bash
# Run size-ladder rungs one after another on the GPU (needs the sandbox off; long, so start it in tmux):
#   tmux new -d -s ladder-main1909 'bash model/scripts/ladder.sh main1909 v1'
#   bash model/scripts/ladder.sh calib1890 v1 30m 100m      # chosen rungs only
#   bash model/scripts/ladder.sh main1909 v1 control        # score-only control (data: v1-main1909-scores)
# Rungs: 30m 100m 250m (configs/ladder-<rung>.json) and control (configs/control-scores-30m.json).
# Runs go to runs/<PREFIX>-<version>-<experiment>-<rung>; PREFIX defaults to today's date. Re-running with the same
# PREFIX resumes each unfinished run from its ckpt/latest.pt and passes over finished ones.
# GPU budget (gpu-job skill; all of our processes together): up to 42 GiB while no foreign process is on the card
# (owner 2026-11-23, v2), else min(20, free - 4). `python -m mtmodel.gpu budget` gives a new launch's cap (the
# lane total minus what our running processes hold). Launches take runs/.gpu-launch.lock and hold it ~2 min so
# concurrent ladders (one per tmux session) see each other's memory. Waits up to WAIT_MIN (60) min for the rung's
# measured memory; mt-train exits 75 at a checkpoint when the rule tightens, and the rung is resumed under the new cap.
# Host limits (CLAUDE.md "Heavy jobs"): each run in `systemd-run --user --scope` with MemoryMax=32G, CPUQuota 400%,
# nice 10. Never touches other processes.
# EXTRA_ARGS (optional) is appended to every mt-train call, e.g. EXTRA_ARGS="--optimizer muon" for an A/B rung.
set -euo pipefail

EXP="${1:?usage: ladder.sh EXPERIMENT VERSION [RUNG...]}"
VERSION="${2:?usage: ladder.sh EXPERIMENT VERSION [RUNG...]}"
shift 2
RUNGS=("$@")
[[ ${#RUNGS[@]} -gt 0 ]] || RUNGS=(30m 100m 250m)
MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
PY="$MODEL_DIR/.venv/bin/python"
PREFIX="${PREFIX:-$(date +%F)}"
WAIT_MIN="${WAIT_MIN:-60}"

declare -A NEED_GIB=([30m]=7 [100m]=11 [250m]=12 [control]=7)  # nvidia-smi usage measured in M0, rounded up

budget_gib() { "$PY" -m mtmodel.gpu budget; }
LOCK="$REPO_DIR/runs/.gpu-launch.lock"
SCOPE=(systemd-run --user --scope -q -p MemoryMax="${MEM_MAX:-32G}" -p CPUQuota="${CPU_QUOTA:-400%}" nice -n 10)

for rung in "${RUNGS[@]}"; do
  case "$rung" in
    30m|100m|250m) cfg="$MODEL_DIR/configs/ladder-$rung.json"; data="$REPO_DIR/runs/data/$VERSION-$EXP" ;;
    control) cfg="$MODEL_DIR/configs/control-scores-30m.json"; data="$REPO_DIR/runs/data/$VERSION-$EXP-scores" ;;
    *) echo "unknown rung $rung" >&2; exit 2 ;;
  esac
  [[ -f "$data/meta.json" ]] || { echo "missing $data/meta.json (run scripts/build_data.sh first)" >&2; exit 1; }
  run="$REPO_DIR/runs/$PREFIX-$VERSION-$EXP-$rung"
  last=""
  [[ -f "$run/sessions.jsonl" ]] && last="$(tail -n 1 "$run/sessions.jsonl")"
  if [[ "$last" == *'"status": "complete"'* ]]; then
    echo "$(date '+%F %T') $rung: already complete ($run)"
    continue
  fi
  need=${NEED_GIB[$rung]}
  read -r -a extra <<< "${EXTRA_ARGS:-}"
  while true; do
    exec 9>"$LOCK"
    flock 9
    waited=0
    while (( $(budget_gib) < need )); do
      if (( waited >= WAIT_MIN )); then
        echo "$(date '+%F %T') $rung: GPU budget $(budget_gib) GiB < $need GiB for $WAIT_MIN min; stopping (ask the owner)" >&2
        exit 3
      fi
      echo "$(date '+%F %T') $rung: waiting for GPU budget ($(budget_gib) GiB, need $need GiB)"
      flock -u 9; sleep 60; flock 9
      waited=$(( waited + 1 ))
    done
    avail=$(budget_gib)
    budget=$(( need + 4 < avail ? need + 4 : avail ))   # this run's own cap: measured need + 4 GiB, within the lane total
    echo "$(date '+%F %T') $rung: start/resume $run (cap $budget GiB; lane budget left $avail GiB)"
    nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader || true
    "${SCOPE[@]}" "$PY" -m mtmodel.train --config "$cfg" --run "$run" --data "$data" --mem-budget-gib "$budget" \
      "${extra[@]}" 9>&- &
    pid=$!
    ( sleep 120; flock -u 9 ) & holder=$!   # let compile allocate before the next launch measures
    rc=0; wait "$pid" || rc=$?
    kill "$holder" 2>/dev/null || true; exec 9>&-
    if (( rc == 75 )); then echo "$(date '+%F %T') $rung: GPU rule tightened; resuming under the new cap"; continue; fi
    (( rc == 0 )) || { echo "$(date '+%F %T') $rung: mt-train exited $rc" >&2; exit "$rc"; }
    break
  done
done
echo "$(date '+%F %T') ladder $EXP $VERSION done: ${RUNGS[*]}"

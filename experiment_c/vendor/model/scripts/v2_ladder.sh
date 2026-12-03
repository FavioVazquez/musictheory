#!/usr/bin/env bash
# v2 size ladder rung (v2 plan section 2): one stable run, then a 20% WSD cooldown branched at each budget multiple.
#   tmux new -d -s v2-ladder 'bash model/scripts/v2_ladder.sh 30m runs/data/v1.4.2-main1909-fulltext 2>&1 | tee -a runs/v2-ladder.log'
#   bash model/scripts/v2_ladder.sh 30m DATA_DIR 100m 250m        # several rungs in order
# Config configs/v2-<SIZE>.json: token budget mode (budget_tpp 20 tokens/param = the reference budget R), seed 1337
# (plan: main1909, seed 1337), prereg_dir docs/v2 (mt-train refuses until the v2 protocol is frozen on main).
# Stable run  runs/v2ladder-<data>-<SIZE>-stable: --branch-mults MULTS (default 0.5,1,2): constant LR after warmup to
#             the largest multiple's cooldown start (0.8 x 2R), saving ckpt/step_N.pt at every multiple's cooldown start.
# Branches    runs/v2ladder-<data>-<SIZE>-cool<k>x: --budget-mult k --init-from <stable>/ckpt/step_N.pt, the cooldown
#             to k x R (bit-for-bit the run a straight --budget-mult k would be). Smallest budget first.
# Then: python3 -I model/scripts/v2_choice.py runs/v2ladder-<data>-*-cool*  (budget per size, size, NEEDS_500M).
# Fixed names: a rerun resumes unfinished runs and passes over finished ones. GPU rule, lock, scopes, exit-75 resume
# and WAIT_MIN as main_runs.sh. DRY_RUN=1 prints the commands (branches need the stable run's config.json);
# RUNS_ROOT overrides runs (tests).
set -euo pipefail
DATA="${2:?usage: v2_ladder.sh SIZE DATA_DIR [SIZE ...]}"
SIZES=("$1" "${@:3}")
MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
PY="$MODEL_DIR/.venv/bin/python"
DATA="$(cd "$DATA" && pwd)"
[[ -f "$DATA/meta.json" ]] || { echo "missing $DATA/meta.json" >&2; exit 1; }
DNAME="$(basename "$DATA")"
RUNS_ROOT="${RUNS_ROOT:-$REPO_DIR/runs}"
MULTS="${MULTS:-0.5,1,2}"
SEED="${SEED:-1337}"
WAIT_MIN="${WAIT_MIN:-60}"
# nvidia-smi GiB per size at the configs' micro-batch, v2 re-benchmark 2026-11-23 (rounded up); all fit the strict
# 20 GiB rule, so a run can always resume under it
declare -A NEED_GIB=([30m]=7 [100m]=11 [250m]=19 [500m]=19)
budget_gib() { "$PY" -m mtmodel.gpu budget; }
LOCK="$REPO_DIR/runs/.gpu-launch.lock"
SCOPE=(systemd-run --user --scope -q -p MemoryMax="${MEM_MAX:-32G}" -p CPUQuota="${CPU_QUOTA:-400%}" nice -n 10)

complete() { [[ -f "$1/sessions.jsonl" && "$(tail -n 1 "$1/sessions.jsonl")" == *'"status": "complete"'* ]]; }

train() {  # train <run dir> <need GiB> <mt-train args...>
  local run=$1 need=$2; shift 2
  if complete "$run"; then echo "$(date '+%F %T') already complete: $run"; return; fi
  if [[ -n "${DRY_RUN:-}" ]]; then echo "DRY_RUN mtmodel.train --run $run $*"; return; fi
  while true; do
    exec 9>"$LOCK"
    flock 9
    local waited=0
    while (( $(budget_gib) < need )); do
      if (( waited >= WAIT_MIN )); then
        echo "$(date '+%F %T') $run: GPU budget $(budget_gib) GiB < $need GiB for $WAIT_MIN min; stopping (ask the owner)" >&2
        exit 3
      fi
      flock -u 9; sleep 60; flock 9
      waited=$(( waited + 1 ))
    done
    local avail budget rc=0
    avail=$(budget_gib)
    budget=$(( need + 4 < avail ? need + 4 : avail ))
    echo "$(date '+%F %T') start/resume $run (cap $budget GiB; lane budget left $avail GiB)"
    "${SCOPE[@]}" "$PY" -m mtmodel.train --run "$run" --mem-budget-gib "$budget" "$@" 9>&- &
    local pid=$!
    ( sleep 120; flock -u 9 ) & local holder=$!
    wait "$pid" || rc=$?
    kill "$holder" 2>/dev/null || true; exec 9>&-
    if (( rc == 75 )); then echo "$(date '+%F %T') $run: GPU rule tightened; resuming under the new cap"; continue; fi
    (( rc == 0 )) || { echo "$(date '+%F %T') $run: mt-train exited $rc" >&2; exit "$rc"; }
    return
  done
}

for SIZE in "${SIZES[@]}"; do
  need=${NEED_GIB[$SIZE]:?unknown size $SIZE (30m, 100m, 250m, 500m)}
  cfg="$MODEL_DIR/configs/v2-$SIZE.json"
  [[ -f "$cfg" ]] || { echo "missing $cfg" >&2; exit 1; }
  stable="$RUNS_ROOT/v2ladder-$DNAME-$SIZE-stable"
  train "$stable" "$need" --config "$cfg" --data "$DATA" --seed "$SEED" --branch-mults "$MULTS"
  if [[ -n "${DRY_RUN:-}" && ! -f "$stable/config.json" ]]; then
    echo "DRY_RUN branches of $stable follow its config.json"; continue
  fi
  complete "$stable" || [[ -n "${DRY_RUN:-}" ]] || { echo "$stable is not complete" >&2; exit 1; }
  while read -r mult step; do
    init="$stable/ckpt/$(printf 'step_%07d.pt' "$step")"
    [[ -n "${DRY_RUN:-}" || -f "$init" ]] || { echo "missing branch point $init" >&2; exit 1; }
    train "$RUNS_ROOT/v2ladder-$DNAME-$SIZE-cool${mult}x" "$need" --config "$cfg" --data "$DATA" --seed "$SEED" \
      --budget-mult "$mult" --init-from "$init"
  done < <("$PY" -I -c 'import json,sys
for b in sorted(json.load(open(sys.argv[1]))["branches"], key=lambda b: b["mult"]):
    print("%g %d" % (b["mult"], b["branch_step"]))' "$stable/config.json")
done
echo "$(date '+%F %T') v2 ladder done: ${SIZES[*]} on $DNAME; next: python3 -I model/scripts/v2_choice.py $RUNS_ROOT/v2ladder-$DNAME-*-cool*"

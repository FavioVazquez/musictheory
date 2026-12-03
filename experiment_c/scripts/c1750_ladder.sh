#!/usr/bin/env bash
# Experiment C size ladder (docs/expc/PREREGISTRATION.md section 3, frozen on main a208dc7): the vendored v2 ladder
# (vendor/model/scripts/v2_ladder.sh at model lane 5e95ac4) with C's configs, run names and GPU-window rules.
#   tmux new -d -s expc-ladder 'bash experiment_c/scripts/c1750_ladder.sh 30m experiment_c/runs/data/c1750-v1-c1750-scores 100m 2>&1 | tee -a experiment_c/runs/logs/ladder.log'
# Differences from v2_ladder.sh (all marked "expc:"):
#   - configs experiment_c/configs/c1750-<SIZE>.json (mix abc=1, prereg_dir docs/expc); sizes 30m, 100m only
#   - runs experiment_c/runs/c1750ladder-<data>-<SIZE>-{stable,cool<k>x}; lock experiment_c/runs/.gpu-launch.lock
#   - GPU window (director, 2026-11-24): refuses to start before the model worktree's runs/v2-chain.log has a
#     "CHAIN DONE" line (read-only); before every (re)start it stops if experiment_c/runs/PAUSE exists (the v2 pilot
#     has priority: touch PAUSE, SIGTERM the running mt-train, which checkpoints; rm PAUSE and rerun to resume)
#   - scope room (owner split 2026-12-01; scripts/scope_room.sh): each start waits until our 16G / 2-core scope fits
#     under musictheory's 14 cores / 88 GB and the box's 30 / 200
#   - never next to a v2 job (director, 2026-11-26; scripts/v2_yield.sh): waits before every (re)start while a v2 GPU
#     process is on the card; a run that yields at an eval (exit 76) is resumed once the card is clear
# Then: vendor/model/.venv/bin/python -I vendor/model/scripts/v2_choice.py experiment_c/runs/c1750ladder-<data>-*-cool*
set -euo pipefail
DATA="${2:?usage: c1750_ladder.sh SIZE DATA_DIR [SIZE ...]}"
SIZES=("$1" "${@:3}")
EXPC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"   # expc: experiment_c/
MODEL_DIR="$EXPC/vendor/model"                               # expc: the vendored model lane code
REPO_DIR="$EXPC"                                             # expc: runs and lock under experiment_c/
CHAIN_LOG="${CHAIN_LOG:-$(git rev-parse --show-toplevel)/runs/v2-chain.log}"
PAUSE="${EXPC_PAUSE:-$EXPC/runs/PAUSE}"  # EXPC_PAUSE: tests only
PY="${PY:-$MODEL_DIR/.venv/bin/python}"
source "$EXPC/scripts/v2_yield.sh"  # expc: never next to a v2 job (director, 2026-11-26)
source "$EXPC/scripts/scope_room.sh"  # expc: project 14 cores / 88 GB, box 30 / 200 (owner split 2026-12-01)
DATA="$(cd "$DATA" && pwd)"
[[ -f "$DATA/meta.json" ]] || { echo "missing $DATA/meta.json" >&2; exit 1; }
DNAME="$(basename "$DATA")"
RUNS_ROOT="${RUNS_ROOT:-$REPO_DIR/runs}"
MULTS="${MULTS:-0.5,1,2}"
SEED="${SEED:-1337}"
WAIT_MIN="${WAIT_MIN:-60}"
# nvidia-smi GiB per size at the configs' micro-batch, v2 re-benchmark 2026-11-23 (rounded up); all fit the strict
# 20 GiB rule, so a run can always resume under it
# expc (2026-11-26): 100m raised to 13: a v2 100m run (same config and micro-batch) held 12.2 GiB on nvidia-smi
# (2026-11-26 ~14:00 UTC), so 11 could cap a C 100m below its use when the budget is tight. 30m unchanged.
declare -A NEED_GIB=([30m]=7 [100m]=13)  # expc: C ladder sizes only
budget_gib() { "$PY" -m mtmodel.gpu budget; }
LOCK="$REPO_DIR/runs/.gpu-launch.lock"
SCOPE=(systemd-run --user --scope -q -p MemoryMax="$EXPC_MEM_MAX" -p CPUQuota="$EXPC_CPU_QUOTA" nice -n 10)  # 16G / 2 cores (scope_room.sh)
[[ -z "${EXPC_TEST_NO_SCOPE:-}" ]] || SCOPE=()  # tests only (tests/test_v2_yield.py)

complete() { [[ -f "$1/sessions.jsonl" && "$(tail -n 1 "$1/sessions.jsonl")" == *'"status": "complete"'* ]]; }

train() {  # train <run dir> <need GiB> <mt-train args...>
  local run=$1 need=$2; shift 2
  if complete "$run"; then echo "$(date '+%F %T') already complete: $run"; return; fi
  if [[ -n "${DRY_RUN:-}" ]]; then echo "DRY_RUN mtmodel.train --run $run $*"; return; fi
  if [[ -e "$PAUSE" ]]; then echo "$(date '+%F %T') $run: $PAUSE exists (v2 pilot priority); stopping" >&2; exit 4; fi  # expc
  while true; do
    if [[ -e "$PAUSE" ]]; then echo "$(date '+%F %T') $run: $PAUSE exists (v2 pilot priority); stopping" >&2; exit 4; fi  # expc
    v2_clear_wait  # expc: never next to a v2 job (director, 2026-11-26)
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
    expc_room_wait  # owner split 2026-12-01: room under the project and box scope sums (scripts/scope_room.sh)
    v2_clear_wait  # again, in case v2 came back during the room wait (returns at once when clear)
    local avail budget rc=0
    avail=$(budget_gib)
    budget=$(( need + 4 < avail ? need + 4 : avail ))
    echo "$(date '+%F %T') start/resume $run (cap $budget GiB; lane budget left $avail GiB; $(gpu_rule))"
    "${SCOPE[@]}" "$PY" -m mtmodel.train --run "$run" --mem-budget-gib "$budget" "$@" 9>&- &
    local pid=$!
    ( sleep 120 9>&-; flock -u 9 ) & local holder=$!  # expc: the sleep never holds the lock, so a resume (exit 75/76) relocks at once
    wait "$pid" || rc=$?
    kill "$holder" 2>/dev/null || true; exec 9>&-
    if (( rc == 0 )) && ! complete "$run"; then  # expc: interrupted (SIGTERM for the v2 pilot): stop, resume later
      echo "$(date '+%F %T') $run: interrupted at a checkpoint; stopping (rerun to resume)" >&2; exit 4
    fi
    if (( rc == 75 )); then echo "$(date '+%F %T') $run: GPU rule tightened; resuming under the new cap"; continue; fi
    if (( rc == YIELD_RC )); then echo "$(date '+%F %T') $run: yielded to v2 at an eval checkpoint; waiting, then resuming"; continue; fi  # expc
    (( rc == 0 )) || { echo "$(date '+%F %T') $run: mt-train exited $rc" >&2; exit "$rc"; }
    return
  done
}

if [[ -z "${DRY_RUN:-}" ]] && ! grep -q 'CHAIN DONE' "$CHAIN_LOG" 2>/dev/null; then  # expc: GPU window
  echo "$(date '+%F %T') no CHAIN DONE in $CHAIN_LOG yet; the v2 chain has the GPU; refusing to start" >&2; exit 5
fi
for SIZE in "${SIZES[@]}"; do
  need=${NEED_GIB[$SIZE]:?unknown size $SIZE (30m, 100m)}
  cfg="$EXPC/configs/c1750-$SIZE.json"  # expc
  [[ -f "$cfg" ]] || { echo "missing $cfg" >&2; exit 1; }
  stable="$RUNS_ROOT/c1750ladder-$DNAME-$SIZE-stable"  # expc
  train "$stable" "$need" --config "$cfg" --data "$DATA" --seed "$SEED" --branch-mults "$MULTS"
  if [[ -n "${DRY_RUN:-}" && ! -f "$stable/config.json" ]]; then
    echo "DRY_RUN branches of $stable follow its config.json"; continue
  fi
  complete "$stable" || [[ -n "${DRY_RUN:-}" ]] || { echo "$stable is not complete" >&2; exit 1; }
  while read -r mult step; do
    init="$stable/ckpt/$(printf 'step_%07d.pt' "$step")"
    [[ -n "${DRY_RUN:-}" || -f "$init" ]] || { echo "missing branch point $init" >&2; exit 1; }
    train "$RUNS_ROOT/c1750ladder-$DNAME-$SIZE-cool${mult}x" "$need" --config "$cfg" --data "$DATA" --seed "$SEED" \
      --budget-mult "$mult" --init-from "$init"
  done < <("$PY" -I -c 'import json,sys
for b in sorted(json.load(open(sys.argv[1]))["branches"], key=lambda b: b["mult"]):
    print("%g %d" % (b["mult"], b["branch_step"]))' "$stable/config.json")
done
echo "$(date '+%F %T') C ladder done: ${SIZES[*]} on $DNAME; next: $PY -I $MODEL_DIR/scripts/v2_choice.py $RUNS_ROOT/c1750ladder-$DNAME-*-cool*"

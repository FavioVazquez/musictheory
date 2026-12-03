#!/usr/bin/env bash
# Experiment C main runs (docs/expc/PREREGISTRATION.md section 3): the chosen recipe x training seeds 0 1 2, one
# after another, with ckpt10/ckpt30 kept (configs' keep_fracs 0.1,0.3).
#   tmux new -d -s expc-main 'bash experiment_c/scripts/c1750_main.sh SIZE MULT 2>&1 | tee -a experiment_c/runs/logs/main.log'
# SIZE and MULT are the size and budget multiple chosen by v2_choice.py on the C ladder (section 3); the run is the
# straight WSD run to MULT x R (bit-for-bit the ladder's cool<MULT>x branch path for the same seed).
# Runs: experiment_c/runs/c1750main-<data>-<SIZE>-<MULT>x-s<seed>. Fixed names: a rerun resumes unfinished runs.
# GPU rules: scripts/expc_gpu.sh (CHAIN DONE, PAUSE, budget wait, scope). DRY_RUN=1 prints the commands.
set -euo pipefail
SIZE="${1:?usage: c1750_main.sh SIZE MULT [SEED ...]}"; MULT="${2:?usage: c1750_main.sh SIZE MULT [SEED ...]}"; shift 2
SEEDS=("$@"); [[ ${#SEEDS[@]} -gt 0 ]] || SEEDS=(0 1 2)
source "$(dirname "${BASH_SOURCE[0]}")/expc_gpu.sh"
[[ "$MULT" =~ ^[0-9]+(\.[0-9]+)?$ ]] || { echo "bad MULT $MULT" >&2; exit 2; }
declare -A NEED_GIB=([30m]=7 [100m]=13)  # as c1750_ladder.sh (100m: v2 100m held 12.2 GiB, 2026-11-26)
need=${NEED_GIB[$SIZE]:?unknown size $SIZE (30m, 100m)}
cfg="$EXPC/configs/c1750-$SIZE.json"
DATA="${DATA:-$EXPC/runs/data/c1750-v1-c1750-scores}"
[[ -f "$cfg" && -f "$DATA/meta.json" ]] || { echo "missing $cfg or $DATA/meta.json" >&2; exit 1; }
window_check
for seed in "${SEEDS[@]}"; do
  run="$RUNS/c1750main-$(basename "$DATA")-$SIZE-${MULT}x-s$seed"
  if complete "$run"; then echo "$(date '+%F %T') already complete: $run"; continue; fi
  args=(--config "$cfg" --run "$run" --data "$DATA" --seed "$seed" --budget-mult "$MULT")
  if [[ -n "${DRY_RUN:-}" ]]; then echo "DRY_RUN mtmodel.train ${args[*]}"; continue; fi
  pause_check
  while true; do
    pause_check
    v2_clear_wait  # director 2026-11-26: never next to a v2 job
    exec 9>"$LOCK"; flock 9
    gpu_wait "$need"
    avail=$("$PY" -m mtmodel.gpu budget); budget=$(( need + 4 < avail ? need + 4 : avail ))
    expc_room_wait  # owner split 2026-12-01: room under the project and box scope sums (scripts/scope_room.sh)
    v2_clear_wait  # again, in case v2 came back during the room wait
    echo "$(date '+%F %T') start/resume $run (cap $budget GiB; $(gpu_rule))"
    rc=0; "${SCOPE[@]}" "$PY" -m mtmodel.train "${args[@]}" --mem-budget-gib "$budget" 9>&- || rc=$?
    exec 9>&-
    if (( rc == 75 )); then echo "$(date '+%F %T') $run: GPU rule tightened; resuming under the new cap"; continue; fi
    if (( rc == YIELD_RC )); then echo "$(date '+%F %T') $run: yielded to v2 at an eval checkpoint; waiting, then resuming"; continue; fi
    (( rc == 0 )) || { echo "$(date '+%F %T') $run: mt-train exited $rc" >&2; exit "$rc"; }
    complete "$run" || { echo "$(date '+%F %T') $run: interrupted at a checkpoint; stopping (rerun to resume)" >&2; exit 4; }
    break
  done
done
echo "$(date '+%F %T') C main runs done: $SIZE ${MULT}x seeds ${SEEDS[*]}"

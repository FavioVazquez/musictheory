# Sourced by c1750_main.sh and c1750_gen.sh (not run on its own). Experiment C GPU-window rules
# (director, 2026-11-24; docs/expc/PREREGISTRATION.md section 3):
#   - nothing starts before the model worktree's runs/v2-chain.log has a "CHAIN DONE" line (read-only);
#   - nothing (re)starts while experiment_c/runs/PAUSE exists (the v2 pilot has priority);
#   - every GPU command waits up to WAIT_MIN minutes for `python -m mtmodel.gpu budget` GiB, then stops (owner);
#   - every GPU command runs in a systemd scope (sandbox off), 16G / 200% CPU (director 2026-11-29: C launches take at most 2 cores) / nice 10,
#     once that scope fits under musictheory's 14 cores / 88 GB and the box's 30 / 200 (owner split 2026-12-01; scripts/scope_room.sh).
#   - never next to a v2 job (director, 2026-11-26): scripts/v2_yield.sh waits before every command while a v2 GPU
#     process is on the card, and reruns a command that yielded (exit 76) once the card is clear.
EXPC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODEL_DIR="$EXPC/vendor/model"
PY="${PY:-$MODEL_DIR/.venv/bin/python}"
RUNS="${RUNS_ROOT:-$EXPC/runs}"
CHAIN_LOG="${CHAIN_LOG:-$(git rev-parse --show-toplevel)/runs/v2-chain.log}"
PAUSE="${EXPC_PAUSE:-$EXPC/runs/PAUSE}"  # EXPC_PAUSE: tests only
LOCK="$EXPC/runs/.gpu-launch.lock"
WAIT_MIN="${WAIT_MIN:-60}"
source "$(dirname "${BASH_SOURCE[0]}")/scope_room.sh"
SCOPE=(systemd-run --user --scope -q -p MemoryMax="$EXPC_MEM_MAX" -p CPUQuota="$EXPC_CPU_QUOTA" nice -n 10)
[[ -z "${EXPC_TEST_NO_SCOPE:-}" ]] || SCOPE=()  # tests only (tests/test_v2_yield.py)
export PYTHONPATH="$MODEL_DIR/src${PYTHONPATH:+:$PYTHONPATH}"   # the vendored mtmodel, never the model lane's
source "$(dirname "${BASH_SOURCE[0]}")/v2_yield.sh"

window_check() {
  [[ -n "${DRY_RUN:-}" ]] && return 0
  local log
  log="$(cat "$CHAIN_LOG" 2>/dev/null || true)"
  if ! grep -q 'CHAIN DONE' <<<"$log"; then
    echo "$(date '+%F %T') no CHAIN DONE in $CHAIN_LOG; the v2 chain has the GPU; refusing to start" >&2; exit 5
  fi
}

pause_check() {
  if [[ -e "$PAUSE" ]]; then echo "$(date '+%F %T') $PAUSE exists (v2 pilot priority); stopping" >&2; exit 4; fi
}

gpu_wait() {  # gpu_wait <GiB>
  local need=$1 waited=0
  while (( $("$PY" -m mtmodel.gpu budget) < need )); do
    (( waited >= WAIT_MIN )) && { echo "$(date '+%F %T') GPU budget below $need GiB for $WAIT_MIN min; stopping (ask the owner)" >&2; exit 3; }
    echo "$(date '+%F %T') waiting for GPU budget (need $need GiB)"; sleep 60; waited=$(( waited + 1 ))
  done
}

complete() { [[ -f "$1/sessions.jsonl" && "$(tail -n 1 "$1/sessions.jsonl")" == *'"status": "complete"'* ]]; }

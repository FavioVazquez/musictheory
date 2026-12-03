#!/usr/bin/env bash
# Pre-registered main runs, one after another on the GPU (needs the sandbox off; long, so start it in tmux):
#   tmux new -d -s main-runs 'bash model/scripts/main_runs.sh 100m v1.4.2 2>&1 | tee -a runs/main-runs.log'
#   bash model/scripts/main_runs.sh 100m v1.4.2 main1909:0        # chosen runs only (EXPERIMENT:SEED)
# SIZE is the rung chosen by Prereg Amendment 1 (main 26e3a0c); every run uses configs/ladder-<SIZE>.json unchanged.
# Order (director 2026-11-22, seed-interleaved): main1909 s0, calib1890 s0, control s0, then s1 of each, and so on;
# seeds are SEEDS (default "0 1 2 3 4": v2 plan section 2; phase one's docs/prereg.json training_seeds were [0, 1, 2],
# so on v1.4.2 the default passes over phase one's finished s0-s2 and trains s3-s4 identically) (--seed). The control (data runs/data/<VERSION>-main1909-scores)
# runs at the same size with --mix abc=1, i.e. the same score epochs, so it differs from main1909 only in data.
# Runs go to runs/main-<VERSION>-<experiment>-<SIZE>-s<seed> (fixed names: a rerun resumes each unfinished run from
# ckpt/latest.pt and passes over finished ones, on any day). mt-train itself refuses data that is not the build the
# frozen prereg pins (train.check_data_pinned) and records how in config.json.
# GPU rule, lock, scopes and exit-75 resume are the same as ladder.sh (kept separate so a running ladder is never
# edited under bash): cap = measured need + 4 GiB within `python -m mtmodel.gpu budget`; systemd scope 32G / 400% CPU /
# nice 10; waits up to WAIT_MIN (60) min for budget, then stops for the owner.
# v2 recipe: CONFIG=<file> replaces configs/ladder-<SIZE>.json and needs TAG (run dirs main-<VERSION>-<experiment>-
# <SIZE>-<TAG>-s<seed>, never a phase-one name); VARIANT=fulltext reads runs/data/<VERSION>-<experiment>-<VARIANT> for
# main1909/calib1890 (the control keeps <VERSION>-main1909-scores); NEED_GIB_OVERRIDE sets the size's measured memory.
# BUDGET_MULT=k (v2 budget-mode configs only) passes --budget-mult k: the straight WSD run to k x R tokens, its own
# 20% cooldown included (bit-for-bit the ladder's cool<k>x branch for the same seed).
# A run counts as done only if its last session ended "complete": an interrupted run (SIGTERM; mt-train exits 0) stops
# the script (exit 4) instead of passing on to the next run. GUARD_FILE (default runs/v2-chain/GUARD-FAILED, written by
# v2_guard.sh when a straight budget run does not follow the ladder's branch path) stops it before any launch (exit 4).
# RULINGS="<ids and where>" passes --rulings to every run (recorded in config.json; v2_main.sh: R1 on main).
# DRY_RUN=1 prints each mt-train command instead of running it (no GPU, no lock); DATA_ROOT and RUNS_ROOT override
# runs/data and runs, PY the interpreter, LOCK the launch lock, NO_SCOPE=1 drops the systemd scope (tests).
set -euo pipefail

SIZE="${1:?usage: main_runs.sh SIZE VERSION [EXPERIMENT:SEED ...]}"
VERSION="${2:?usage: main_runs.sh SIZE VERSION [EXPERIMENT:SEED ...]}"
shift 2
RUNS=("$@")
if [[ ${#RUNS[@]} -eq 0 ]]; then
  for s in ${SEEDS:-0 1 2 3 4}; do RUNS+=("main1909:$s" "calib1890:$s" "control:$s"); done
fi
MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
PY="${PY:-$MODEL_DIR/.venv/bin/python}"
WAIT_MIN="${WAIT_MIN:-60}"
DATA_ROOT="${DATA_ROOT:-$REPO_DIR/runs/data}"
RUNS_ROOT="${RUNS_ROOT:-$REPO_DIR/runs}"
declare -A NEED_GIB=([30m]=7 [100m]=11 [250m]=12)  # nvidia-smi usage measured in M0, rounded up
if [[ -n "${NEED_GIB_OVERRIDE:-}" ]]; then need="$NEED_GIB_OVERRIDE"
else need=${NEED_GIB[$SIZE]:?unknown size $SIZE (30m, 100m, 250m); set NEED_GIB_OVERRIDE}; fi
cfg="$MODEL_DIR/configs/ladder-$SIZE.json"
TAG="${TAG:-}"
if [[ -n "${CONFIG:-}" ]]; then
  [[ -n "$TAG" ]] || { echo "CONFIG needs TAG (run dirs main-<VERSION>-<experiment>-<SIZE>-<TAG>-s<seed>)" >&2; exit 2; }
  cfg="$(cd "$(dirname "$CONFIG")" && pwd)/$(basename "$CONFIG")"
fi
[[ -f "$cfg" ]] || { echo "missing config $cfg" >&2; exit 1; }
[[ -z "$TAG" || "$TAG" =~ ^[A-Za-z0-9._]+$ ]] || { echo "bad TAG $TAG" >&2; exit 2; }
VARIANT="${VARIANT:-}"
[[ -z "${BUDGET_MULT:-}" || "$BUDGET_MULT" =~ ^[0-9]+(\.[0-9]+)?$ ]] || { echo "bad BUDGET_MULT $BUDGET_MULT" >&2; exit 2; }
budget_gib() { "$PY" -m mtmodel.gpu budget; }
LOCK="${LOCK:-$REPO_DIR/runs/.gpu-launch.lock}"
SCOPE=(systemd-run --user --scope -q -p MemoryMax="${MEM_MAX:-32G}" -p CPUQuota="${CPU_QUOTA:-400%}" nice -n 10)
[[ -n "${NO_SCOPE:-}" ]] && SCOPE=()
GUARD_FILE="${GUARD_FILE:-$RUNS_ROOT/v2-chain/GUARD-FAILED}"

for item in "${RUNS[@]}"; do
  exp="${item%%:*}"; seed="${item##*:}"
  extra=(--seed "$seed")
  [[ -n "${BUDGET_MULT:-}" ]] && extra+=(--budget-mult "$BUDGET_MULT")
  [[ -n "${RULINGS:-}" ]] && extra+=(--rulings "$RULINGS")  # recorded in config.json (v2: docs/v2/RULINGS.md ids)
  case "$exp" in
    main1909|calib1890) data="$DATA_ROOT/$VERSION-$exp${VARIANT:+-$VARIANT}"; name="$exp" ;;
    control) data="$DATA_ROOT/$VERSION-main1909-scores"; name="main1909-scores"; extra+=(--mix "abc=1") ;;
    *) echo "unknown experiment $exp (main1909, calib1890, control)" >&2; exit 2 ;;
  esac
  [[ "$seed" =~ ^[0-9]+$ ]] || { echo "bad seed in $item" >&2; exit 2; }
  [[ -f "$data/meta.json" ]] || { echo "missing $data/meta.json" >&2; exit 1; }
  run="$RUNS_ROOT/main-$VERSION-$name-$SIZE${TAG:+-$TAG}-s$seed"
  last=""
  [[ -f "$run/sessions.jsonl" ]] && last="$(tail -n 1 "$run/sessions.jsonl")"
  if [[ "$last" == *'"status": "complete"'* ]]; then
    echo "$(date '+%F %T') $item: already complete ($run)"
    continue
  fi
  if [[ -z "${DRY_RUN:-}" && -f "$GUARD_FILE" ]]; then
    echo "$(date '+%F %T') $item: refusing to launch: $GUARD_FILE exists (a straight-run check failed; see it)" >&2
    exit 4
  fi
  if [[ -n "${DRY_RUN:-}" ]]; then
    echo "DRY_RUN mtmodel.train --config $cfg --run $run --data $data ${extra[*]}"
    continue
  fi
  while true; do
    exec 9>"$LOCK"
    flock 9
    waited=0
    while (( $(budget_gib) < need )); do
      if (( waited >= WAIT_MIN )); then
        echo "$(date '+%F %T') $item: GPU budget $(budget_gib) GiB < $need GiB for $WAIT_MIN min; stopping (ask the owner)" >&2
        exit 3
      fi
      echo "$(date '+%F %T') $item: waiting for GPU budget ($(budget_gib) GiB, need $need GiB)"
      flock -u 9; sleep 60; flock 9
      waited=$(( waited + 1 ))
    done
    avail=$(budget_gib)
    budget=$(( need + 4 < avail ? need + 4 : avail ))
    echo "$(date '+%F %T') $item: start/resume $run (size $SIZE, cap $budget GiB; lane budget left $avail GiB)"
    nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader || true
    "${SCOPE[@]}" "$PY" -m mtmodel.train --config "$cfg" --run "$run" --data "$data" --mem-budget-gib "$budget" \
      "${extra[@]}" 9>&- &
    pid=$!
    ( sleep 120; flock -u 9 ) & holder=$!
    rc=0; wait "$pid" || rc=$?
    kill "$holder" 2>/dev/null || true; exec 9>&-
    if (( rc == 75 )); then echo "$(date '+%F %T') $item: GPU rule tightened; resuming under the new cap"; continue; fi
    (( rc == 0 )) || { echo "$(date '+%F %T') $item: mt-train exited $rc" >&2; exit "$rc"; }
    last=""; [[ -f "$run/sessions.jsonl" ]] && last="$(tail -n 1 "$run/sessions.jsonl")"
    if [[ "$last" != *'"status": "complete"'* ]]; then
      echo "$(date '+%F %T') $item: mt-train exited 0 but the run is not complete (${last:-no sessions.jsonl}); stopping" >&2
      exit 4
    fi
    break
  done
done
echo "$(date '+%F %T') main runs $SIZE $VERSION done: ${RUNS[*]}"

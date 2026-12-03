#!/usr/bin/env bash
# Self-advancing v2 GPU chain (director 2026-11-23 ~18:40): after the running ladder, the budget/size choice, the
# conditional 500M rung and the v1.4.2 ablation cells run without an agent. Stops before the pilot (that needs the
# data v2 manifest amendment). Needs the sandbox off (tmux, GPU); start it in its own tmux session:
#   tmux new -d -s v2-chain 'cd <worktree> && bash model/scripts/v2_chain.sh 2>&1 | tee -a runs/v2-chain.log'
#   DRY_RUN=1 bash model/scripts/v2_chain.sh          # the stage list and each stage's commands, nothing runs
# Stages, in order; each writes runs/v2-chain/<stage>.done when it succeeds, so a rerun of the same command resumes
# at the first stage without a marker (the ladder and main-run scripts also pass over finished runs themselves):
#   wait      wait until tmux session v2-ladder and every v2_ladder.sh process have exited (polls each minute)
#   check     every rung (30m 100m 250m) has its stable run and cool0.5x/1x/2x branches complete; else stop
#   choice    v2_choice.py over the branches; output to runs/v2-chain/choice.txt; needs CHOSEN RECIPE and NEEDS_500M
#   500m      only if NEEDS_500M yes (prereg 3.3 makes it mandatory then): v2_ladder.sh 500m, check, v2_choice again
#             over all four sizes (runs/v2-chain/choice-500m.txt); the final recipe is that run's CHOSEN RECIPE
#   ablation  prereg 3.6 step 2 / section 16 cells on v1.4.2, main1909 only (section 16 measures main1909):
#             (v2 recipe, v1.4.2): main_runs.sh <size> v1.4.2 main1909:0..4 with CONFIG=configs/v2-<size>.json,
#               BUDGET_MULT=<k>, TAG=v2r<k>x, VARIANT=fulltext (the ladder's data), NEED_GIB as the ladder;
#             (phase-one recipe, v1.4.2) seeds 3-4: main_runs.sh 30m v1.4.2 main1909:3 main1909:4 (as phase one)
#   stop      log the end; the pilot is not run
# GPU rule: each training launch goes through v2_ladder.sh / main_runs.sh, which obey `python -m mtmodel.gpu budget`
# (42 GiB while the card is ours alone, else min(20, free-4)), resume after exit 75 and stop after 60 min without
# budget. Any failed stage stops the chain (non-zero exit, "CHAIN STOPPED" line); nothing later runs.
# Tests: LADDER_SH, MAIN_RUNS_SH, CHOICE_PY, RUNS_ROOT, STATE_DIR, LADDER_TMUX, LADDER_PGREP, POLL_S override the defaults.
set -euo pipefail

MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
RUNS_ROOT="${RUNS_ROOT:-$REPO_DIR/runs}"
STATE_DIR="${STATE_DIR:-$RUNS_ROOT/v2-chain}"
LADDER_SH="${LADDER_SH:-$MODEL_DIR/scripts/v2_ladder.sh}"
MAIN_RUNS_SH="${MAIN_RUNS_SH:-$MODEL_DIR/scripts/main_runs.sh}"
CHOICE_PY="${CHOICE_PY:-$MODEL_DIR/scripts/v2_choice.py}"
LADDER_TMUX="${LADDER_TMUX:-v2-ladder}"
LADDER_PGREP="${LADDER_PGREP:-model/scripts/v2_ladder\.sh}"
POLL_S="${POLL_S:-60}"
MAX_WAIT_H="${MAX_WAIT_H:-240}"
DATA="${DATA:-$RUNS_ROOT/data/v1.4.2-main1909-fulltext}"
DNAME="$(basename "$DATA")"
PREFIX="$RUNS_ROOT/v2ladder-$DNAME"
SIZES=(30m 100m 250m)
declare -A NEED_GIB=([30m]=7 [100m]=11 [250m]=19 [500m]=19)  # as v2_ladder.sh (v2 re-benchmark 2026-11-23)
SEEDS_V2="${SEEDS_V2:-0 1 2 3 4}"
SEEDS_P1="${SEEDS_P1:-3 4}"
mkdir -p "$STATE_DIR"

log() { echo "$(date -u '+%F %T') UTC v2-chain: $*"; }
stop() { log "CHAIN STOPPED at stage $STAGE: $*" >&2; exit 1; }
trap 'rc=$?; (( rc == 0 )) || log "CHAIN STOPPED at stage ${STAGE:-?} (exit $rc)" >&2' EXIT
done_mark() { [[ -f "$STATE_DIR/$1.done" ]]; }
mark() { date -u '+%F %T' > "$STATE_DIR/$1.done"; log "stage $1 done"; }
complete() { [[ -f "$1/sessions.jsonl" && "$(tail -n 1 "$1/sessions.jsonl")" == *'"status": "complete"'* ]]; }
rung_complete() {  # rung_complete SIZE: stable + the three branches all complete
  local r
  for r in stable cool0.5x cool1x cool2x; do
    complete "$PREFIX-$1-$r" || { echo "$PREFIX-$1-$r"; return 1; }
  done
}
recipe_of() {  # recipe_of FILE -> "SIZE MULT" from v2_choice's CHOSEN RECIPE line
  local line
  line="$(grep -E '^CHOSEN RECIPE' "$1" || true)"
  [[ "$line" =~ :\ ([0-9]+m)\ at\ ([0-9.]+)x\  ]] || return 1
  echo "${BASH_REMATCH[1]} ${BASH_REMATCH[2]}"
}
ladder_alive() {
  tmux has-session -t "$LADDER_TMUX" 2>/dev/null && return 0
  pgrep -f "$LADDER_PGREP" >/dev/null && return 0
  return 1
}

if [[ -n "${DRY_RUN:-}" ]]; then
  log "DRY RUN (nothing runs); state dir $STATE_DIR"
  for s in wait check choice 500m ablation stop; do
    if done_mark "$s"; then echo "  $s: done ($(cat "$STATE_DIR/$s.done"))"; else echo "  $s: pending"; fi
  done
  echo "  wait:     until tmux '$LADDER_TMUX' and v2_ladder.sh are gone (poll ${POLL_S}s, max ${MAX_WAIT_H} h)"
  echo "  check:    ${SIZES[*]} x {stable, cool0.5x, cool1x, cool2x} complete under $PREFIX-*"
  echo "  choice:   python3 -I $CHOICE_PY $PREFIX-{$(IFS=,; echo "${SIZES[*]}")}-cool{0.5x,1x,2x} > $STATE_DIR/choice.txt"
  echo "  500m:     if NEEDS_500M yes: bash $LADDER_SH 500m $DATA; then v2_choice over 4 sizes > $STATE_DIR/choice-500m.txt"
  read -r rs rk <<< "${DRY_RECIPE:-<size> <k>}"
  echo "  ablation: recipe ${rs} at ${rk}x (from the choice; DRY_RECIPE=\"$rs $rk\")"
  if [[ -n "${DRY_RECIPE:-}" ]]; then
    v2seeds=(); for s in $SEEDS_V2; do v2seeds+=("main1909:$s"); done
    p1seeds=(); for s in $SEEDS_P1; do p1seeds+=("main1909:$s"); done
    DRY_RUN=1 CONFIG="$MODEL_DIR/configs/v2-$rs.json" TAG="v2r${rk}x" BUDGET_MULT="$rk" VARIANT=fulltext \
      NEED_GIB_OVERRIDE="${NEED_GIB[$rs]}" RUNS_ROOT="$RUNS_ROOT" bash "$MAIN_RUNS_SH" "$rs" v1.4.2 "${v2seeds[@]}" \
      | sed 's/^/            /'
    DRY_RUN=1 RUNS_ROOT="$RUNS_ROOT" bash "$MAIN_RUNS_SH" 30m v1.4.2 "${p1seeds[@]}" | sed 's/^/            /'
  fi
  echo "  stop:     log the end; pilot not run (needs the data v2 manifest amendment)"
  trap - EXIT
  exit 0
fi

log "start (pid $$); state dir $STATE_DIR; data $DATA"

STAGE=wait
if ! done_mark wait; then
  waited=0
  while ladder_alive; do
    (( waited % 60 == 0 )) && log "waiting for the ladder (tmux $LADDER_TMUX) to exit"
    (( waited * POLL_S < MAX_WAIT_H * 3600 )) || stop "ladder still running after $MAX_WAIT_H h"
    sleep "$POLL_S"; waited=$(( waited + 1 ))
  done
  mark wait
fi

STAGE=check
if ! done_mark check; then
  for s in "${SIZES[@]}"; do
    miss="$(rung_complete "$s")" || stop "rung $s not complete: $miss (ladder log runs/v2-ladder.log)"
  done
  log "rungs ${SIZES[*]} complete (stable + 3 branches each)"
  mark check
fi

choose() {  # choose OUT SIZE...: run v2_choice over the branches of those sizes into OUT, echo it to the log
  local out=$1 rc=0; shift
  local dirs=() s
  for s in "$@"; do dirs+=("$PREFIX-$s-cool0.5x" "$PREFIX-$s-cool1x" "$PREFIX-$s-cool2x"); done
  python3 -I "$CHOICE_PY" "${dirs[@]}" > "$out.tmp" 2>&1 || rc=$?
  sed 's/^/  | /' "$out.tmp"
  (( rc == 0 )) || stop "v2_choice exited $rc"
  mv "$out.tmp" "$out"
  recipe_of "$out" >/dev/null || stop "no CHOSEN RECIPE line in $out"
}

STAGE=choice
if ! done_mark choice; then
  log "v2_choice over ${SIZES[*]}"
  choose "$STATE_DIR/choice.txt" "${SIZES[@]}"
  grep -qE '^NEEDS_500M (yes|no)' "$STATE_DIR/choice.txt" || stop "no NEEDS_500M line in choice.txt"
  mark choice
fi
final="$STATE_DIR/choice.txt"

STAGE=500m
if ! done_mark 500m; then
  if grep -qE '^NEEDS_500M yes' "$STATE_DIR/choice.txt"; then
    log "NEEDS_500M yes: 500m rung (prereg 3.3)"
    bash "$LADDER_SH" 500m "$DATA" || stop "v2_ladder.sh 500m exited $?"
    miss="$(rung_complete 500m)" || stop "rung 500m not complete: $miss"
    log "v2_choice over ${SIZES[*]} 500m"
    choose "$STATE_DIR/choice-500m.txt" "${SIZES[@]}" 500m
  else
    log "NEEDS_500M no: no 500m rung"
  fi
  mark 500m
fi
[[ -f "$STATE_DIR/choice-500m.txt" ]] && final="$STATE_DIR/choice-500m.txt"
read -r RSIZE RMULT <<< "$(recipe_of "$final")"
log "recipe from $(basename "$final"): $RSIZE at ${RMULT}x"

STAGE=ablation
if ! done_mark ablation; then
  v2seeds=(); for s in $SEEDS_V2; do v2seeds+=("main1909:$s"); done
  p1seeds=(); for s in $SEEDS_P1; do p1seeds+=("main1909:$s"); done
  log "ablation (v2 recipe, v1.4.2): $RSIZE ${RMULT}x, ${v2seeds[*]}"
  CONFIG="$MODEL_DIR/configs/v2-$RSIZE.json" TAG="v2r${RMULT}x" BUDGET_MULT="$RMULT" VARIANT=fulltext \
    NEED_GIB_OVERRIDE="${NEED_GIB[$RSIZE]}" RUNS_ROOT="$RUNS_ROOT" bash "$MAIN_RUNS_SH" "$RSIZE" v1.4.2 "${v2seeds[@]}" \
    || stop "main_runs.sh (v2 recipe) exited $?"
  log "ablation (phase-one recipe, v1.4.2): 30m, ${p1seeds[*]}"
  RUNS_ROOT="$RUNS_ROOT" bash "$MAIN_RUNS_SH" 30m v1.4.2 "${p1seeds[@]}" || stop "main_runs.sh (phase-one recipe) exited $?"
  mark ablation
fi

STAGE=stop
mark stop
log "CHAIN DONE: ladder, choice ($RSIZE at ${RMULT}x), ablation cells. Not run: the pilot (needs the data v2 manifest amendment)."

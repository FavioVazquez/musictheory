#!/usr/bin/env bash
# Straight-run guard beside the v2 chain (director 2026-11-23): once each straight v2-recipe ablation run
# (runs/main-v1.4.2-main1909-<size>-v2r<k>x-s<seed>) has its first eval, check with check_straight.py that its tokens per
# step, warmup and LR schedule match the ladder's branch path for that budget, and log the check. On a mismatch it
# writes runs/v2-chain/GUARD-FAILED (the check output), then SIGTERMs that run's mt-train (ours; it checkpoints and
# exits). main_runs.sh then stops (an interrupted run is not complete, and GUARD-FAILED refuses every later launch), so
# the chain stops at its ablation stage. Needs the sandbox off; start it in its own tmux session:
#   tmux new -d -s v2-guard 'cd <worktree> && bash model/scripts/v2_guard.sh 2>&1 | tee -a runs/v2-chain.log'
# Exits 0 when the chain has marked its ablation stage done, 1 after a failed check, 2 when tmux v2-chain is gone
# before that, 3 after MAX_DAYS. Rerunning it is safe: passed runs have runs/v2-chain/guard-<run>.ok and are not
# re-checked. Tests: RUNS_ROOT, STATE_DIR, CHECK_PY, CHAIN_TMUX, POLL_S override.
# v2 main runs (director 2026-11-27): WATCH (space-separated globs under RUNS_ROOT; default the ablation's
# main-v1.4.2-main1909-*-v2r*x-s*), DONE_MARKER (default ablation.done) and CHAIN_TMUX select the runs and the chain;
# a run whose name contains -main1909-scores- (the score-only control) is checked by CONTROL_CHECK_PY (check_control.py:
# the recipe's schedule settings at the main runs' score tokens) instead of check_straight.py. v2_main.sh starts it as
#   WATCH='main-v2-*-v2r1x-s*' STATE_DIR=runs/v2-main DONE_MARKER=main.done CHAIN_TMUX=v2-main bash model/scripts/v2_guard.sh
set -euo pipefail
MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
RUNS_ROOT="${RUNS_ROOT:-$REPO_DIR/runs}"
STATE_DIR="${STATE_DIR:-$RUNS_ROOT/v2-chain}"
PY="${PY:-$MODEL_DIR/.venv/bin/python}"
CHECK_PY="${CHECK_PY:-$MODEL_DIR/scripts/check_straight.py}"
CHAIN_TMUX="${CHAIN_TMUX:-v2-chain}"
POLL_S="${POLL_S:-30}"
MAX_DAYS="${MAX_DAYS:-60}"
LADDER_PREFIX="${LADDER_PREFIX:-$RUNS_ROOT/v2ladder-v1.4.2-main1909-fulltext}"
CONTROL_CHECK_PY="${CONTROL_CHECK_PY:-$MODEL_DIR/scripts/check_control.py}"
WATCH="${WATCH:-main-v1.4.2-main1909-*-v2r*x-s*}"
DONE_MARKER="${DONE_MARKER:-ablation.done}"
read -r -a WATCH_GLOBS <<< "$WATCH"
mkdir -p "$STATE_DIR"
log() { echo "$(date -u '+%F %T') UTC v2-guard: $*"; }
has_eval() { [[ -f "$1/metrics.jsonl" ]] && grep -q '"val_loss_stream"' "$1/metrics.jsonl"; }

log "start (pid $$); watching $RUNS_ROOT/{${WATCH// /,}}; done marker $STATE_DIR/$DONE_MARKER; chain tmux $CHAIN_TMUX"
polls=0
while true; do
  shopt -s nullglob
  runs=()
  for g in "${WATCH_GLOBS[@]}"; do runs+=("$RUNS_ROOT"/$g); done
  for run in "${runs[@]}"; do
    [[ -d "$run" ]] || continue
    name="$(basename "$run")"
    [[ -f "$STATE_DIR/guard-$name.ok" ]] && continue
    has_eval "$run" || continue
    check="$CHECK_PY"; what="tokens/step, warmup and LR schedule match the ladder's branch path"
    if [[ "$name" == *-main1909-scores-* ]]; then
      check="$CONTROL_CHECK_PY"; what="score-only control: the recipe's schedule at the main runs' score tokens"
    fi
    rc=0
    out="$("$PY" -I "$check" "$run" "$LADDER_PREFIX" 2>&1)" || rc=$?
    sed "s/^/  $name | /" <<< "$out"
    if (( rc == 0 )); then
      cp <(echo "$out") "$STATE_DIR/guard-$name.ok"
      log "PASS $name: $what"
      continue
    fi
    { echo "$(date -u '+%F %T') UTC $(basename "$check") $run $LADDER_PREFIX exited $rc"; echo "$out"; } > "$STATE_DIR/GUARD-FAILED"
    log "GUARD FAILED $name (exit $rc): wrote $STATE_DIR/GUARD-FAILED; stopping its mt-train; the chain stops"
    pids="$(pgrep -f -- "mtmodel\.train .*--run $run( |$)" || true)"
    for p in $pids; do log "SIGTERM mt-train pid $p"; kill -TERM "$p" || true; done
    exit 1
  done
  shopt -u nullglob
  if [[ -f "$STATE_DIR/$DONE_MARKER" ]]; then log "chain stage done ($DONE_MARKER); guard exits"; exit 0; fi
  if ! tmux has-session -t "$CHAIN_TMUX" 2>/dev/null; then log "tmux $CHAIN_TMUX is gone before $DONE_MARKER; guard exits"; exit 2; fi
  (( polls * POLL_S < MAX_DAYS * 86400 )) || { log "still waiting after $MAX_DAYS days; guard exits"; exit 3; }
  sleep "$POLL_S"; polls=$(( polls + 1 ))
done

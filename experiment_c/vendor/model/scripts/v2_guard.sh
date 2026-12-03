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
mkdir -p "$STATE_DIR"
log() { echo "$(date -u '+%F %T') UTC v2-guard: $*"; }
has_eval() { [[ -f "$1/metrics.jsonl" ]] && grep -q '"val_loss_stream"' "$1/metrics.jsonl"; }

log "start (pid $$); watching $RUNS_ROOT/main-v1.4.2-main1909-*-v2r*x-s*"
polls=0
while true; do
  shopt -s nullglob
  for run in "$RUNS_ROOT"/main-v1.4.2-main1909-*-v2r*x-s*; do
    [[ -d "$run" ]] || continue
    name="$(basename "$run")"
    [[ -f "$STATE_DIR/guard-$name.ok" ]] && continue
    has_eval "$run" || continue
    rc=0
    out="$("$PY" -I "$CHECK_PY" "$run" "$LADDER_PREFIX" 2>&1)" || rc=$?
    sed "s/^/  $name | /" <<< "$out"
    if (( rc == 0 )); then
      cp <(echo "$out") "$STATE_DIR/guard-$name.ok"
      log "PASS $name: tokens/step, warmup and LR schedule match the ladder's branch path"
      continue
    fi
    { echo "$(date -u '+%F %T') UTC check_straight.py $run $LADDER_PREFIX exited $rc"; echo "$out"; } > "$STATE_DIR/GUARD-FAILED"
    log "GUARD FAILED $name (exit $rc): wrote $STATE_DIR/GUARD-FAILED; stopping its mt-train; the chain stops at ablation"
    pids="$(pgrep -f -- "mtmodel\.train .*--run $run( |$)" || true)"
    for p in $pids; do log "SIGTERM mt-train pid $p"; kill -TERM "$p" || true; done
    exit 1
  done
  shopt -u nullglob
  if [[ -f "$STATE_DIR/ablation.done" ]]; then log "chain ablation stage done; guard exits"; exit 0; fi
  if ! tmux has-session -t "$CHAIN_TMUX" 2>/dev/null; then log "tmux $CHAIN_TMUX is gone before the ablation finished; guard exits"; exit 2; fi
  (( polls * POLL_S < MAX_DAYS * 86400 )) || { log "still waiting after $MAX_DAYS days; guard exits"; exit 3; }
  sleep "$POLL_S"; polls=$(( polls + 1 ))
done

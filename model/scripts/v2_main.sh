#!/usr/bin/env bash
# v2 main runs (prereg 3.4; director 2026-11-27): the final recipe x training seeds {0..4} x {main1909, calib1890,
# score-only control} on data v2 (build 10, manifest 9d5b5100), one GPU job at a time. A new script: v2_chain2.sh is
# finished and never edited. Needs the sandbox off; start this, then the guard (it exits when tmux v2-main is gone;
# this chain waits up to GUARD_WAIT_S, 600 s, for the guard before the first launch), each in its own tmux session:
#   tmux new -d -s v2-main 'cd <worktree> && bash model/scripts/v2_main.sh 2>&1 | tee -a runs/v2-main.log'
#   tmux new -d -s v2-main-guard 'cd <worktree> && WATCH="main-v2-*-v2r1x-s*" STATE_DIR=runs/v2-main DONE_MARKER=main.done CHAIN_TMUX=v2-main bash model/scripts/v2_guard.sh 2>&1 | tee -a runs/v2-main.log'
#   DRY_RUN=1 bash model/scripts/v2_main.sh    # the checks, the run list and the mt-train commands; nothing trains
# Stages (each writes runs/v2-main/<stage>.done; rerunning the same command resumes, finished runs are passed over):
#   recipe     reads runs/v2-chain/final-recipe.txt ("FINAL RECIPE: <size> at <k>x ...", written by v2_chain2.sh)
#   preflight  needs runs/v2-main/data-audit.CLEAN (the leakage-auditor's CLEAN on the calib1890 and control data,
#              written by the model lane) and the three data dirs runs/data/v2-main1909-fulltext,
#              v2-calib1890-fulltext, v2-main1909-scores; pilot_preflight.py --experiment <exp> must PASS for each
#              (experiment, frozen v2 tokenizer, protocol, v2 pin, plan; the control at --mix abc=1 on scores-only data)
#   runs       main_runs.sh <size> v2 with CONFIG=configs/v2-<size>.json TAG=v2r<k>x BUDGET_MULT=<k> VARIANT=fulltext,
#              seed-interleaved (main1909 s0, calib1890 s0, control s0, then s1 of each, ...): run dirs
#              runs/main-v2-{main1909,calib1890,main1909-scores}-<size>-v2r<k>x-s<seed>; GUARD_FILE=runs/v2-main/
#              GUARD-FAILED (v2_guard.sh writes it when a run's schedule is not the recipe's; main_runs.sh then refuses
#              every later launch). Waits up to GUARD_WAIT_S for tmux GUARD_TMUX (v2-main-guard), else stops.
#   rulings    docs/v2/RULINGS.md on main must hold R1 (director 2026-11-27: the control uses the frozen main1909
#              tokenizer); every run gets --rulings "R1 docs/v2/RULINGS.md @ main <sha of its latest commit>" (in config.json) and
#              the chain appends the recipe, the ruling, the data dirs (meta + tokenizer sha256) and the run list to
#              runs/v2-main/RUNLOG.md before the first launch (RULINGS overrides the string; tests)
#   stop       MAIN RUNS DONE (v2_guard.sh exits on runs/v2-main/main.done)
# GPU rule (in main_runs.sh): lock, `python -m mtmodel.gpu budget` (42 GiB while the card is ours alone, else
# min(20, free-4)), cap need + 4, exit-75 resume. Any failed stage logs "MAIN STOPPED at <stage>" and exits.
# Every line is stamped with `date -u`. Tests: RULINGS, MAIN_RUNS_SH, PREFLIGHT_PY, PY, RUNS_ROOT, DATA_ROOT, STATE_DIR,
# CHAIN_STATE, GUARD_TMUX, GUARD_PROBE (the command that must succeed for the guard to count as running; default
# `tmux has-session -t $GUARD_TMUX`) override the defaults.
set -euo pipefail
MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
PY="${PY:-$MODEL_DIR/.venv/bin/python}"
RUNS_ROOT="${RUNS_ROOT:-$REPO_DIR/runs}"
DATA_ROOT="${DATA_ROOT:-$RUNS_ROOT/data}"
STATE_DIR="${STATE_DIR:-$RUNS_ROOT/v2-main}"
CHAIN_STATE="${CHAIN_STATE:-$RUNS_ROOT/v2-chain}"
MAIN_RUNS_SH="${MAIN_RUNS_SH:-$MODEL_DIR/scripts/main_runs.sh}"
PREFLIGHT_PY="${PREFLIGHT_PY:-$MODEL_DIR/scripts/pilot_preflight.py}"
GUARD_TMUX="${GUARD_TMUX:-v2-main-guard}"
SEEDS="${SEEDS:-0 1 2 3 4}"
mkdir -p "$STATE_DIR"
log() { echo "$(date -u '+%F %T') UTC v2-main: $*"; }
stop() { log "MAIN STOPPED at $1"; exit 1; }
done_() { [[ -f "$STATE_DIR/$1.done" ]]; }
mark() { [[ -n "${DRY_RUN:-}" ]] || date -u '+%F %T UTC' > "$STATE_DIR/$1.done"; log "stage $1 done"; }

log "start (pid $$)${DRY_RUN:+ DRY_RUN}; state dir $STATE_DIR"

# recipe
rec="$(cat "$CHAIN_STATE/final-recipe.txt" 2>/dev/null || true)"
[[ "$rec" =~ ^FINAL\ RECIPE:\ ([0-9]+m)\ at\ ([0-9.]+)x ]] || { log "no FINAL RECIPE in $CHAIN_STATE/final-recipe.txt"; stop recipe; }
SIZE="${BASH_REMATCH[1]}"; K="${BASH_REMATCH[2]}"
CONFIG="$MODEL_DIR/configs/v2-$SIZE.json"
TAG="v2r${K}x"
[[ -f "$CONFIG" ]] || { log "missing $CONFIG"; stop recipe; }
log "recipe: $rec -> size $SIZE, budget ${K}x, config configs/v2-$SIZE.json, TAG $TAG"
done_ recipe || mark recipe

# rulings
if [[ -z "${RULINGS:-}" ]]; then
  rsha="$(git -C "$REPO_DIR" log -1 --format=%h --abbrev=12 main -- docs/v2/RULINGS.md 2>/dev/null || true)"  # its latest version on main
  git -C "$REPO_DIR" show main:docs/v2/RULINGS.md 2>/dev/null | grep -q '^## R1,' \
    || { log "docs/v2/RULINGS.md on main has no R1 (the control's tokenizer ruling)"; stop rulings; }
  RULINGS="R1 docs/v2/RULINGS.md @ main $rsha"
fi
log "rulings: $RULINGS"

# preflight
declare -A DATA=([main1909]="$DATA_ROOT/v2-main1909-fulltext" [calib1890]="$DATA_ROOT/v2-calib1890-fulltext"
                 [control]="$DATA_ROOT/v2-main1909-scores")
declare -A NAME=([main1909]=main1909 [calib1890]=calib1890 [control]=main1909-scores)  # main_runs.sh's run names
if ! done_ preflight; then
  [[ -f "$STATE_DIR/data-audit.CLEAN" ]] || { log "no $STATE_DIR/data-audit.CLEAN (leakage-auditor CLEAN on the new data)"; stop preflight; }
  for exp in main1909 calib1890 control; do
    d="${DATA[$exp]}"
    [[ -f "$d/meta.json" ]] || { log "missing $d/meta.json"; stop preflight; }
    out="$("$PY" -I "$PREFLIGHT_PY" --data "$d" --config "$CONFIG" --budget-mult "$K" --experiment "$exp" --seed 0 \
      --run "$RUNS_ROOT/main-v2-${NAME[$exp]}-$SIZE-$TAG-s0" 2>&1)" || { sed 's/^/  | /' <<< "$out"; log "preflight $exp FAILED"; stop preflight; }
    sed 's/^/  | /' <<< "$out"
    [[ "$out" == *"PILOT PREFLIGHT PASS"* ]] || { log "preflight $exp did not PASS"; stop preflight; }
    log "preflight $exp PASS ($d)"
  done
  mark preflight
fi

# runs
if ! done_ runs; then
  probe=(tmux has-session -t "$GUARD_TMUX"); [[ -n "${GUARD_PROBE:-}" ]] && read -r -a probe <<< "$GUARD_PROBE"
  if [[ -z "${DRY_RUN:-}" ]]; then  # the guard exits when tmux v2-main is gone, so it starts after this chain
    waited=0
    until "${probe[@]}" 2>/dev/null; do
      (( waited < ${GUARD_WAIT_S:-600} )) || { log "tmux $GUARD_TMUX (v2_guard.sh for the main runs) is not running after ${GUARD_WAIT_S:-600} s; start it"; stop runs; }
      (( waited % 60 == 0 )) && log "waiting for tmux $GUARD_TMUX (the guard)"
      sleep 5; waited=$(( waited + 5 ))
    done
    log "guard running (tmux $GUARD_TMUX)"
  fi
  runs=(); for s in $SEEDS; do runs+=("main1909:$s" "calib1890:$s" "control:$s"); done
  log "main runs ($SIZE ${K}x, ${#runs[@]}): ${runs[*]}"
  if [[ -z "${DRY_RUN:-}" ]]; then
    {
      echo "## $(date -u '+%F %T') UTC v2 main runs launch (model commit $(git -C "$REPO_DIR" rev-parse --short=12 HEAD 2>/dev/null || echo ?))"
      echo "- recipe: $rec"
      echo "- rulings: $RULINGS (the score-only control uses the frozen main1909 v2 tokenizer, --mix abc=1)"
      for exp in main1909 calib1890 control; do
        d="${DATA[$exp]}"
        echo "- data $exp: ${d#"$REPO_DIR"/} meta sha256 $(sha256sum "$d/meta.json" | cut -c1-16), tokenizer $("$PY" -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["tokenizer"]["sha256"][:16])' "$d/meta.json" 2>/dev/null || echo ?)"
      done
      for item in "${runs[@]}"; do e="${item%%:*}"; echo "- run ${item}: runs/main-v2-${NAME[$e]}-$SIZE-$TAG-s${item##*:}"; done
      echo
    } >> "$STATE_DIR/RUNLOG.md"
    log "wrote $STATE_DIR/RUNLOG.md"
  fi
  rc=0
  RULINGS="$RULINGS" CONFIG="$CONFIG" TAG="$TAG" BUDGET_MULT="$K" VARIANT=fulltext DATA_ROOT="$DATA_ROOT" RUNS_ROOT="$RUNS_ROOT" \
    GUARD_FILE="$STATE_DIR/GUARD-FAILED" bash "$MAIN_RUNS_SH" "$SIZE" v2 "${runs[@]}" || rc=$?
  (( rc == 0 )) || { log "main_runs.sh exited $rc"; stop runs; }
  mark runs
fi
mark main
log "MAIN RUNS DONE: $SIZE at ${K}x x seeds {$SEEDS} x {main1909, calib1890, control} on v2"

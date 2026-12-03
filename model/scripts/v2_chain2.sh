#!/usr/bin/env bash
# Self-advancing v2 GPU chain, second version (director 2026-11-25, prereg 3.6 "scheduling only"): the v2 pilot runs
# right after the FINAL recipe choice and before the ablation. Replaces v2_chain.sh (which is never edited: bash reads a
# running script by offset). It keeps v2_chain.sh's state dir (runs/v2-chain) and its tmux session name (v2-chain), so
# v2_guard.sh keeps watching the ablation runs and exits when runs/v2-chain/ablation.done appears. Needs the sandbox off:
#   tmux new -d -s v2-chain 'cd <worktree> && bash model/scripts/v2_chain2.sh 2>&1 | tee -a runs/v2-chain.log'
#   DRY_RUN=1 DRY_RECIPE="100m 1" bash model/scripts/v2_chain2.sh   # the stage list and commands, nothing runs
# Stages, in order; each writes runs/v2-chain/<stage>.done when it succeeds, so rerunning the same command resumes:
#   wait      until tmux session v2-ladder and every v2_ladder.sh process have exited (polls each minute)
#   check     every rung (30m 100m 250m) has its stable run and cool0.5x/1x/2x branches complete; else stop
#   choice    v2_choice.py over the branches -> choice.txt (CHOSEN RECIPE, NEEDS_500M)
#   500m      only if NEEDS_500M yes: v2_ladder.sh 500m, check, v2_choice over four sizes -> choice-500m.txt
#   pilot     prereg 3.5, on the recipe <size> at <k>x from the final choice:
#     needs runs/v2-chain/pilot-data-audit.CLEAN (the leakage-auditor's CLEAN on the pilot data; written by the model
#     lane before this chain starts), else stops;
#     pilot-<k>x-train   scripts/pilot_preflight.py must PASS; then main_runs.sh <size> v2 main1909:9 with
#                        CONFIG=configs/v2-<size>.json TAG=v2pilot<k>x BUDGET_MULT=<k> VARIANT=fulltext (data
#                        runs/data/v2-main1909-fulltext; run runs/main-v2-main1909-<size>-v2pilot<k>x-s9)
#     pilot-<k>x-sample  waits for runs/v2-chain/SAMPLE-GO (the director's go: the studio refuses unseen runs), then
#                        500 arm-A samples from that run's best.pt: header X:1, temperature 1.0, no truncation, 2,048
#                        tokens, --unseen, sampling seeds 9,100,000 + i (phase one's arm A base 100,000 + 1,000,000 x
#                        train_seed) into runs/v2pilot-pool-v2-main1909-<size>-<k>x-s9; checks 500 rows, all unseen
#     pilot-<k>x-gate    waits for runs/v2-chain/pilot-gate-<k>x.json, eval's pilot-gate output on the frozen pool
#                        (freeze and gate are outside this chain; the model lane copies the result in): {"passed": bool,
#                        "n": 500, "run": .../<pool>}. Passed: final budget k. Failed (first measurement only): the one
#                        remedy, the next budget step (0.5 -> 1 -> 2 -> 4), pilot retrained once and re-measured by the
#                        same three steps; the final budget is the remedied one whatever the second result
#     -> final-recipe.txt "FINAL RECIPE: <size> at <k>x ..."
#   ablation  section 16 cells on v1.4.2, main1909: (v2 recipe at the final budget) main_runs.sh <size> v1.4.2
#             main1909:0..4, TAG=v2r<k>x, VARIANT=fulltext; if the remedy fired, also at the original budget (section 16:
#             both versions are reported); (phase-one recipe) main_runs.sh 30m v1.4.2 main1909:3 main1909:4
#   stop      CHAIN DONE
# GPU rule: training goes through v2_ladder.sh / main_runs.sh (lock, `python -m mtmodel.gpu budget` = 42 GiB while the
# card is ours alone, else min(20, free-4); cap need + 4; exit-75 resume); sampling waits for SAMPLE_MEM GiB of budget
# and runs capped at that in a systemd scope. Any failed stage stops the chain ("CHAIN STOPPED"); nothing later runs.
# Every line is stamped with `date -u`.
# Tests: LADDER_SH, MAIN_RUNS_SH, CHOICE_PY, PREFLIGHT_PY, PY, RUNS_ROOT, STATE_DIR, LADDER_TMUX, LADDER_PGREP, POLL_S,
# NO_SCOPE override the defaults.
set -euo pipefail

MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
RUNS_ROOT="${RUNS_ROOT:-$REPO_DIR/runs}"
STATE_DIR="${STATE_DIR:-$RUNS_ROOT/v2-chain}"
LADDER_SH="${LADDER_SH:-$MODEL_DIR/scripts/v2_ladder.sh}"
MAIN_RUNS_SH="${MAIN_RUNS_SH:-$MODEL_DIR/scripts/main_runs.sh}"
CHOICE_PY="${CHOICE_PY:-$MODEL_DIR/scripts/v2_choice.py}"
PREFLIGHT_PY="${PREFLIGHT_PY:-$MODEL_DIR/scripts/pilot_preflight.py}"
PY="${PY:-$MODEL_DIR/.venv/bin/python}"
LADDER_TMUX="${LADDER_TMUX:-v2-ladder}"
LADDER_PGREP="${LADDER_PGREP:-model/scripts/v2_ladder\.sh}"
POLL_S="${POLL_S:-60}"
MAX_WAIT_H="${MAX_WAIT_H:-240}"
DATA="${DATA:-$RUNS_ROOT/data/v1.4.2-main1909-fulltext}"
PILOT_DATA="${PILOT_DATA:-$RUNS_ROOT/data/v2-main1909-fulltext}"
DNAME="$(basename "$DATA")"
PREFIX="$RUNS_ROOT/v2ladder-$DNAME"
SIZES=(30m 100m 250m)
declare -A NEED_GIB=([30m]=7 [100m]=11 [250m]=19 [500m]=19)  # as v2_ladder.sh (v2 re-benchmark 2026-11-23)
declare -A SAMPLE_BATCH=([30m]=256 [100m]=128 [250m]=64 [500m]=32)  # KV cache at 2,048 tokens fits SAMPLE_MEM
SAMPLE_MEM="${SAMPLE_MEM:-16}"
PILOT_SEED=9
PILOT_N=500
PILOT_SAMPLE_SEED=$(( 100000 + 1000000 * PILOT_SEED ))
SEEDS_V2="${SEEDS_V2:-0 1 2 3 4}"
SEEDS_P1="${SEEDS_P1:-3 4}"
SCOPE=(systemd-run --user --scope -q -p MemoryMax=32G -p CPUQuota=400% nice -n 10)
[[ -n "${NO_SCOPE:-}" ]] && SCOPE=()
mkdir -p "$STATE_DIR"

log() { echo "$(date -u '+%F %T') UTC v2-chain2: $*"; }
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
next_step() {  # the remedy's next budget step (prereg 3.5): 0.5 -> 1 -> 2 -> 4
  case "$1" in 0.5) echo 1 ;; 1) echo 2 ;; 2) echo 4 ;; *) return 1 ;; esac
}
wait_for() {  # wait_for FILE WHAT: poll until FILE exists (log hourly), at most MAX_WAIT_H
  local f=$1 what=$2 waited=0
  while [[ ! -f "$f" ]]; do
    (( waited * POLL_S % 3600 < POLL_S )) && log "waiting for $what ($f)"
    (( waited * POLL_S < MAX_WAIT_H * 3600 )) || stop "no $what after $MAX_WAIT_H h ($f)"
    sleep "$POLL_S"; waited=$(( waited + 1 ))
  done
}
pilot_run() { echo "$RUNS_ROOT/main-v2-main1909-$1-v2pilot${2}x-s$PILOT_SEED"; }
pilot_pool() { echo "$RUNS_ROOT/v2pilot-pool-v2-main1909-$1-${2}x-s$PILOT_SEED"; }
sample_cmd() {  # sample_cmd SIZE K: the pilot pool command (arm A, prereg 4.2)
  echo "$PY" -m mtmodel.sample --run "$(pilot_pool "$1" "$2")" --checkpoint "$(pilot_run "$1" "$2")/ckpt/best.pt" \
    --arm A --n-total "$PILOT_N" --temperature 1.0 --max-total-tokens 2048 --seed "$PILOT_SAMPLE_SEED" \
    --batch "${SAMPLE_BATCH[$1]}" --mem-budget-gib "$SAMPLE_MEM" --unseen
}
train_env() {  # train_env SIZE K TAG: the main_runs.sh environment for a v2-recipe run
  echo CONFIG="$MODEL_DIR/configs/v2-$1.json" TAG="$3" BUDGET_MULT="$2" VARIANT=fulltext NEED_GIB_OVERRIDE="${NEED_GIB[$1]}" \
    RUNS_ROOT="$RUNS_ROOT"
}

if [[ -n "${DRY_RUN:-}" ]]; then
  log "DRY RUN (nothing runs); state dir $STATE_DIR"
  for s in wait check choice 500m pilot ablation stop; do
    if done_mark "$s"; then echo "  $s: done ($(cat "$STATE_DIR/$s.done"))"; else echo "  $s: pending"; fi
  done
  read -r rs rk <<< "${DRY_RECIPE:-<size> <k>}"
  echo "  wait:     until tmux '$LADDER_TMUX' and v2_ladder.sh are gone (poll ${POLL_S}s, max ${MAX_WAIT_H} h)"
  echo "  check:    ${SIZES[*]} x {stable, cool0.5x, cool1x, cool2x} complete under $PREFIX-*"
  echo "  choice:   python3 -I $CHOICE_PY $PREFIX-{$(IFS=,; echo "${SIZES[*]}")}-cool{0.5x,1x,2x} > $STATE_DIR/choice.txt"
  echo "  500m:     if NEEDS_500M yes: bash $LADDER_SH 500m $DATA; then v2_choice over 4 sizes > $STATE_DIR/choice-500m.txt"
  echo "  pilot:    recipe $rs at ${rk}x (DRY_RECIPE); needs $STATE_DIR/pilot-data-audit.CLEAN"
  echo "            preflight: $PY -I $PREFLIGHT_PY --data $PILOT_DATA --config $MODEL_DIR/configs/v2-$rs.json --budget-mult $rk --run $(pilot_run "$rs" "$rk")"
  if [[ -n "${DRY_RECIPE:-}" ]]; then
    env $(train_env "$rs" "$rk" "v2pilot${rk}x") DRY_RUN=1 bash "$MAIN_RUNS_SH" "$rs" v2 "main1909:$PILOT_SEED" | sed 's/^/            /'
    echo "            after $STATE_DIR/SAMPLE-GO: $(sample_cmd "$rs" "$rk")"
    echo "            then waits for $STATE_DIR/pilot-gate-${rk}x.json; failed: remedy at $(next_step "$rk" || echo '?')x, once"
  fi
  echo "  ablation: (v2 recipe, v1.4.2) at the final budget [+ the original budget if the remedy fired]; (phase one) 30m s3-4"
  if [[ -n "${DRY_RECIPE:-}" ]]; then
    v2seeds=(); for s in $SEEDS_V2; do v2seeds+=("main1909:$s"); done
    p1seeds=(); for s in $SEEDS_P1; do p1seeds+=("main1909:$s"); done
    env $(train_env "$rs" "$rk" "v2r${rk}x") DRY_RUN=1 bash "$MAIN_RUNS_SH" "$rs" v1.4.2 "${v2seeds[@]}" | sed 's/^/            /'
    DRY_RUN=1 RUNS_ROOT="$RUNS_ROOT" bash "$MAIN_RUNS_SH" 30m v1.4.2 "${p1seeds[@]}" | sed 's/^/            /'
  fi
  echo "  stop:     CHAIN DONE"
  trap - EXIT
  exit 0
fi

log "start (pid $$); state dir $STATE_DIR; ladder data $DATA; pilot data $PILOT_DATA"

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

pilot_once() {  # pilot_once K: train, sample, gate at budget K; sets GATE_PASSED (true/false)
  local k=$1 run pool rc=0
  run="$(pilot_run "$RSIZE" "$k")"; pool="$(pilot_pool "$RSIZE" "$k")"
  STAGE="pilot-${k}x-train"
  if ! done_mark "$STAGE"; then
    log "pilot preflight: $RSIZE at ${k}x"
    "$PY" -I "$PREFLIGHT_PY" --data "$PILOT_DATA" --config "$MODEL_DIR/configs/v2-$RSIZE.json" --budget-mult "$k" \
      --run "$run" 2>&1 | sed 's/^/  | /' || rc=$?
    (( rc == 0 )) || stop "pilot preflight failed (exit $rc)"
    log "pilot training: $run"
    env $(train_env "$RSIZE" "$k" "v2pilot${k}x") bash "$MAIN_RUNS_SH" "$RSIZE" v2 "main1909:$PILOT_SEED" \
      || stop "main_runs.sh (pilot ${k}x) exited $?"
    complete "$run" || stop "pilot run $run is not complete"
    [[ -f "$run/ckpt/best.pt" ]] || stop "no $run/ckpt/best.pt"
    mark "$STAGE"
  fi
  STAGE="pilot-${k}x-sample"
  if ! done_mark "$STAGE"; then
    wait_for "$STATE_DIR/SAMPLE-GO" "the director's sampling go (studio refusal of unseen runs)"
    local waited=0
    while (( $("$PY" -m mtmodel.gpu budget) < SAMPLE_MEM )); do
      (( waited >= 60 )) && stop "GPU budget below $SAMPLE_MEM GiB for 60 min (ask the owner)"
      log "waiting for GPU budget ($SAMPLE_MEM GiB) to sample"; sleep 60; waited=$(( waited + 1 ))
    done
    mkdir -p "$pool"
    python3 -I - "$STATE_DIR/pilot-${k}x-meta.json" "$pool/pilot_meta.json" "$RSIZE" "$k" "$run" "$pool" "$PILOT_DATA" \
      "$PILOT_SEED" "$PILOT_N" "$PILOT_SAMPLE_SEED" "$(git -C "$MODEL_DIR" rev-parse HEAD 2>/dev/null || echo unknown)" \
      <<'PYMETA' || stop "could not write the pilot meta"
import hashlib, json, os, sys, time
st, pm, size, k, run, pool, data, tseed, n, base, commit = sys.argv[1:]
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
meta = {"what": "v2 pilot (prereg 3.5): never analysed, rendered or shown (prereg 0.6)", "recipe": f"{size} at {k}x",
        "train_seed": int(tseed), "run": run, "checkpoint": f"{run}/ckpt/best.pt",
        "checkpoint_sha256": sha(f"{run}/ckpt/best.pt"), "data": data, "data_meta_sha256": sha(f"{data}/meta.json"),
        "pool": pool, "arm": "A", "prompt": "X:1", "n": int(n), "temperature": 1.0, "truncation": "none",
        "max_total_tokens": 2048, "unseen": True,
        "sampling_seeds": {"base": int(base), "rule": "seed of sample i = base + i, i = 0..n-1 (mt-sample --n-total)",
                           "scheme": "phase one's arm A scheme: 100,000 + 1,000,000 x train_seed (director 2026-11-25)"},
        "model_commit": commit, "written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
for p in (st, pm):  # pool root, outside samples/: eval's freeze hashes only samples/
    open(p + ".tmp", "w").write(json.dumps(meta, indent=2) + "\n")
    os.replace(p + ".tmp", p)
PYMETA
    log "pilot sampling seeds: $PILOT_SAMPLE_SEED + i, i = 0..$(( PILOT_N - 1 )) (phase one's arm A scheme, 100,000 + 1,000,000 x train_seed $PILOT_SEED); meta $pool/pilot_meta.json"
    log "pilot sampling: $(sample_cmd "$RSIZE" "$k")"
    "${SCOPE[@]}" $(sample_cmd "$RSIZE" "$k") || stop "mt-sample exited $?"
    python3 -I - "$pool/samples/index.jsonl" "$PILOT_N" <<'EOF' || stop "pilot pool check failed"
import json, sys
rows = [json.loads(x) for x in open(sys.argv[1]) if x.strip()]
n = int(sys.argv[2])
bad = [r.get("sample_id") for r in rows if r.get("unseen") is not True or r.get("arm") != "A" or r.get("temperature") != 1.0]
ids = {r.get("sample_id") for r in rows}
print(f"  | {len(rows)} rows, {len(ids)} distinct ids, {len(bad)} not (unseen, arm A, T=1.0)")
sys.exit(0 if len(rows) == n and len(ids) == n and not bad else 1)
EOF
    mark "$STAGE"
    log "PILOT POOL READY ($pool): freeze it and run eval's pilot-gate; then copy the result to $STATE_DIR/pilot-gate-${k}x.json"
  fi
  STAGE="pilot-${k}x-gate"
  wait_for "$STATE_DIR/pilot-gate-${k}x.json" "eval's pilot-gate result at ${k}x"
  GATE_PASSED="$(python3 -I - "$STATE_DIR/pilot-gate-${k}x.json" "$pool" "$PILOT_N" <<'EOF'
import json, os, sys
g = json.load(open(sys.argv[1]))
if not isinstance(g.get("passed"), bool) or g.get("n") != int(sys.argv[3]) or \
        os.path.basename(str(g.get("run", "")).rstrip("/")) != os.path.basename(sys.argv[2]):
    sys.exit(f"bad gate file {sys.argv[1]}: needs passed (bool), n == {sys.argv[3]}, run = {sys.argv[2]}")
print("true" if g["passed"] else "false")
EOF
)" || stop "unreadable gate result $STATE_DIR/pilot-gate-${k}x.json"
  log "pilot gate at ${k}x: passed=$GATE_PASSED ($(python3 -I -c 'import json,sys; g=json.load(open(sys.argv[1])); print("share", g.get("share_coherent_not_copy"), "copy rate", g.get("copy_rate"))' "$STATE_DIR/pilot-gate-${k}x.json"))"
  done_mark "$STAGE" || mark "$STAGE"
}

STAGE=pilot
if ! done_mark pilot; then
  [[ -f "$STATE_DIR/pilot-data-audit.CLEAN" ]] || stop "no $STATE_DIR/pilot-data-audit.CLEAN (leakage-auditor on $PILOT_DATA first)"
  pilot_once "$RMULT"
  if [[ "$GATE_PASSED" == true ]]; then
    echo "FINAL RECIPE: $RSIZE at ${RMULT}x (pilot gate passed at ${RMULT}x; no remedy)" > "$STATE_DIR/final-recipe.txt"
  else
    K2="$(next_step "$RMULT")" || stop "no next budget step after ${RMULT}x"
    log "pilot gate failed at ${RMULT}x: the one remedy, budget ${K2}x (prereg 3.5)"
    pilot_once "$K2"
    echo "FINAL RECIPE: $RSIZE at ${K2}x (pilot gate failed at ${RMULT}x; remedy ${K2}x, re-measured passed=$GATE_PASSED; main runs use ${K2}x whatever the second result)" \
      > "$STATE_DIR/final-recipe.txt"
  fi
  STAGE=pilot
  mark pilot
fi
log "$(cat "$STATE_DIR/final-recipe.txt")"
[[ "$(cat "$STATE_DIR/final-recipe.txt")" =~ ^FINAL\ RECIPE:\ ([0-9]+m)\ at\ ([0-9.]+)x ]] || stop "bad final-recipe.txt"
FMULT="${BASH_REMATCH[2]}"

STAGE=ablation
if ! done_mark ablation; then
  v2seeds=(); for s in $SEEDS_V2; do v2seeds+=("main1909:$s"); done
  p1seeds=(); for s in $SEEDS_P1; do p1seeds+=("main1909:$s"); done
  mults=("$FMULT"); [[ "$FMULT" != "$RMULT" ]] && mults+=("$RMULT")  # remedy fired: both versions (section 16)
  for k in "${mults[@]}"; do
    log "ablation (v2 recipe, v1.4.2): $RSIZE ${k}x, ${v2seeds[*]}"
    env $(train_env "$RSIZE" "$k" "v2r${k}x") bash "$MAIN_RUNS_SH" "$RSIZE" v1.4.2 "${v2seeds[@]}" \
      || stop "main_runs.sh (v2 recipe ${k}x) exited $?"
  done
  log "ablation (phase-one recipe, v1.4.2): 30m, ${p1seeds[*]}"
  RUNS_ROOT="$RUNS_ROOT" bash "$MAIN_RUNS_SH" 30m v1.4.2 "${p1seeds[@]}" || stop "main_runs.sh (phase-one recipe) exited $?"
  mark ablation
fi

STAGE=stop
mark stop
log "CHAIN DONE: ladder, choice ($RSIZE at ${RMULT}x), pilot (final $RSIZE at ${FMULT}x), ablation cells."

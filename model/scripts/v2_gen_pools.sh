#!/usr/bin/env bash
# v2 generation pools (docs/v2/PREREGISTRATION.md sections 4.2, 5, 9; director 2026-11-29: "run the v2
# generation/sampling exactly as the frozen protocol and amendments specify, with pools hash-frozen and committed
# before any scoring. No one looks at outputs."). Phase one's gen_pools.sh, unchanged in arms, counts and seed bases,
# on the v2 main runs and the v2 prompt lists. A new script: gen_pools.sh stays phase one's record.
#   bash model/scripts/v2_gen_pools.sh generate            # every pool, seed-interleaved (long: tmux v2-gen, sandbox off)
#   bash model/scripts/v2_gen_pools.sh generate main1909:0 # chosen (experiment:seed) only
#   bash model/scripts/v2_gen_pools.sh check               # metadata check of every finished set (no GPU, no ABC read)
#   DRY_RUN=1 bash model/scripts/v2_gen_pools.sh generate  # print every command
#   bash model/scripts/v2_gen_pools.sh scopes              # the scope-sum check's numbers now (sandbox off)
#   bash model/scripts/v2_gen_pools.sh score               # NLL files (prereg 4.3 step 4), only of pools frozen on main
#   NULL_ONLY=1 bash model/scripts/v2_gen_pools.sh score   # eval's null pools only
# Models: runs/main-v2-<model>-<SIZE>-<TAG>-s<seed>/ckpt/best.pt (lowest abc val loss, the checkpoint rule);
# baselines ckpt10/ckpt30 = frac_0.10.pt / frac_0.30.pt of the same run (prereg 3.4). Per training seed 0-4 and
# experiment main1909 / calib1890, into runs/gen-v2-<exp>-<arm>-s<seed>/samples/{index.jsonl,<sample_id>.abc}:
#   A      2,000  header X:1, temperature 1.0, no top-k/top-p/min-p                      sampling seeds 100000+i
#   B      2,000  main:eval/prompts/v2/B_<exp>.jsonl cycled (i mod n), temperature 1.0    200000+i
#   B0     2,000  main:eval/prompts/v2/B0_<exp>.jsonl cycled, temperature 1.0             300000+i
#   C     10,000  as A, min-p 0.05, 2,500 at each temperature 0.8/1.0/1.2/1.5            410000/420000/430000/440000+i
#   ckpt10 2,000  as A from frac_0.10.pt;   ckpt10C 10,000 as C from frac_0.10.pt         510000 / 610000.. +i
#   ckpt30 2,000  as A from frac_0.30.pt;   ckpt30C 10,000 as C from frac_0.30.pt         520000 / 710000.. +i
#   control (score-only model, descriptive): arm A_scores_only 2,000 into runs/pools-v2-control-<SIZE>-s<seed>-armA
# Every base seed + train_seed x 1,000,000, calib1890 + 10,000,000 (phase one's rule): no two models, arms or
# temperatures share sampling noise, and none touches the pilot's 9,100,000+ or the bench/preview seeds 900000-911023.
# Main-run pools carry no "unseen" marker (prereg unseen_pools lists only the pilot pool and arm E generations 0-3).
# Prompt lists come from git `main:eval/prompts/v2/` and must hash to the sha256 that amendment A6-prompts pins
# (main:docs/v2/amendments.json; "the sampler refuses a prompt file whose sha256 differs", director 2026-11-24); the
# local copy is re-hashed before every prompted command.
# Each command runs in a systemd scope (32G, GEN_CPU cores, default 2, or runs/v2-gen/cpu-cores; nice 10; sandbox off) after waiting for (1) GPU budget
# (python -m mtmodel.gpu budget >= GEN_MEM_GIB, up to WAIT_MIN min) and (2) room under the CPU/memory scope caps
# (director 2026-11-29: check the scope sum before every launch): the active user scopes, minus those holding a GPU
# process (Experiment C yields the card to v2 with exit 76, and ours run one at a time), plus ours must stay within
# SCOPE_CPU_MAX cores (30) and SCOPE_MEM_MAX_G (200); waits up to SCOPE_WAIT_MIN (1440) min, logging each check.
# Reruns resume: mt-sample skips sample_ids already in index.jsonl.
# Experiment C marker (agreed with expc 2026-11-29): generate writes runs/V2_GPU_CHAIN (one line, this bash's pid)
# before the first GPU job and removes it on exit (EXIT trap; HUP/INT/TERM exit through it); it refuses to start while
# the file names a live pid. C waits while that file or tmux session v2-gen exists (and while a v2 process is on the
# card); C never deletes it. A kill -9 leaves it stale: C keeps waiting, so remove it by hand after checking the pid.
# check: for every (experiment, seed) whose dirs all exist, reads only index.jsonl metadata (sample_id, arm,
# temperature, seed, train_seed, min_p, max_total_tokens, checkpoint_sha256, prompt_id, unseen) and compares it with
# the plan and the checkpoint's sha256; writes runs/v2-gen/<exp>-s<seed>.ready (dirs, index sha256, checkpoint sha256)
# when it matches. It never opens a sample file and never prints losses or token counts.
# score (prereg 4.3 step 4 and the selection-aware null; phase one's score phase): per (experiment, seed) the seed's
# own best.pt scores its pools C ckpt10C ckpt30C A ckpt10 ckpt30, B and B0 (--strip-prompt), the v2 val and test
# splits, and eval's frozen null pools NULL_ROOT/null-v2-<exp>-{ngram3,ngram4,ngram5,shuffle_bars,shuffle_pitches,
# random,heldout_pool}-s<seed> into runs/gen-v2-nll/<exp>-s<seed>-<pool|val|test|null-KIND>.jsonl; the control's best.pt
# scores its arm-A pool and main1909's val into runs/pools-v2-control-nll/control-s<seed>-{armA,val}.jsonl. Gates
# ("pools hash-frozen and committed before any scoring", director 2026-11-29): a pool is scored only if
# main:eval/frozen/<dir>.json exists and the dir still matches it (v2_frozen_check.py with eval's own hash_manifest;
# a mismatch stops the chain); an unfrozen pool is skipped, listed, and the run exits 4 at the end. Each split must
# hash to its sha256 in main:data/build/v2/manifest.json. An existing non-empty NLL file is kept (resume; mt-score
# writes .tmp then renames). Same scopes, waits and V2_GPU_CHAIN marker as generate; never alongside it. The NLL files
# hold held numbers: nothing here prints them.
# Paths outside this checkout (score only) come from the environment or from runs/paths.env (git-ignored, KEY=VALUE
# lines, read as data, never sourced; the environment wins): NULL_ROOT (eval's runs dir with its frozen null pools),
# BUILD (the v2 data build dir, data/build/v2 of the data lane's checkout), EVAL_PY (eval's venv python; default
# NULL_ROOT/../eval/.venv/bin/python). score stops with a clear error when one is unset.
set -euo pipefail

PHASE="${1:?usage: v2_gen_pools.sh generate|check|score|scopes [EXP:SEED ...]}"; shift
ITEMS=("$@")
if [[ ${#ITEMS[@]} -eq 0 ]]; then
  for s in 0 1 2 3 4; do ITEMS+=("main1909:$s" "calib1890:$s" "control:$s"); done
fi
MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
RUNS="${RUNS_ROOT:-$REPO_DIR/runs}"
STATE="${STATE_DIR:-$RUNS/v2-gen}"
GIT_MAIN="${GIT_MAIN:-$REPO_DIR}"
PY="${PY:-$MODEL_DIR/.venv/bin/python}"
SIZE="${SIZE:-100m}"; TAG="${TAG:-v2r1x}"; V=v2
MEM="${GEN_MEM_GIB:-16}"; BATCH="${GEN_BATCH:-128}"; WAIT_MIN="${WAIT_MIN:-60}"
SCOPE_CPU_MAX="${SCOPE_CPU_MAX:-30}"; SCOPE_MEM_MAX_G="${SCOPE_MEM_MAX_G:-200}"; SCOPE_WAIT_MIN="${SCOPE_WAIT_MIN:-1440}"
OUR_CPU="${GEN_CPU:-2}"; OUR_MEM_G=32  # director 2026-11-29 16:25 UTC: sampling scopes at 2 cores through launch
cpu_now() {  # $STATE/cpu-cores (one integer), when present, overrides GEN_CPU at every launch without a restart
  local c; c="$(cat "$STATE/cpu-cores" 2>/dev/null || true)"
  [[ "$c" =~ ^[1-9][0-9]?$ ]] && OUR_CPU=$c
  SCOPE=(systemd-run --user --scope -q -p MemoryMax=${OUR_MEM_G}G -p CPUQuota=$(( OUR_CPU * 100 ))% nice -n 10)
}
PROMPTS="$STATE/prompts"
PATHS_ENV="${PATHS_ENV:-$RUNS/paths.env}"
if [[ -f "$PATHS_ENV" ]]; then  # KEY=VALUE data, not code; only these keys, and only where the environment is unset
  while IFS='=' read -r k v || [[ -n "${k:-}" ]]; do
    case "$k" in NULL_ROOT|BUILD|EVAL_PY) [[ -z "${!k:-}" ]] && printf -v "$k" '%s' "$v" ;; esac
  done < "$PATHS_ENV"
fi
NULL_ROOT="${NULL_ROOT:-}"; BUILD="${BUILD:-}"
NULL_KINDS=(ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random heldout_pool)
EVAL_PY="${EVAL_PY:-${NULL_ROOT:+$NULL_ROOT/../eval/.venv/bin/python}}"
NLL="$RUNS/gen-$V-nll"; CNLL="$RUNS/pools-$V-control-nll"
unfrozen=0
log() { echo "$(date -u '+%F %T') UTC v2-gen: $*"; }

scope_room() {  # prints "<cpu> <mem_g>" used by active user scopes that hold no GPU process
  local gpu u cg pids q m cpu=0 mem=0
  gpu=" $(nvidia-smi --query-compute-apps=pid --format=csv,noheader 2>/dev/null | tr '\n' ' ') "
  for u in $(systemctl --user list-units --type=scope --state=active --no-legend --plain 2>/dev/null | awk '/^run-/{print $1}'); do
    cg="$(systemctl --user show -p ControlGroup --value "$u" 2>/dev/null)" || continue
    pids="$(cat "/sys/fs/cgroup$cg/cgroup.procs" 2>/dev/null || true)"
    local holds=0 p; for p in $pids; do [[ "$gpu" == *" $p "* ]] && holds=1; done
    (( holds )) && continue
    q="$(systemctl --user show -p CPUQuotaPerSecUSec --value "$u" 2>/dev/null)"
    m="$(systemctl --user show -p MemoryMax --value "$u" 2>/dev/null)"
    cpu=$(awk -v a="$cpu" -v q="$q" 'BEGIN{ if (q=="infinity"||q=="") v=32; else if (q ~ /ms$/) v=q/1000; else v=q+0; printf "%.3f", a+v }')
    mem=$(awk -v a="$mem" -v m="$m" 'BEGIN{ if (m=="infinity"||m=="") v=250; else v=m/1073741824; printf "%.1f", a+v }')
  done
  echo "$cpu $mem"
}

nap() { sleep 60 & wait $!; }  # interruptible: a HUP/INT/TERM runs the traps now, not after the sleep

gpu_budget() {  # GiB the lane may use now; an unreadable answer counts as 0 (wait), never as room
  local b; b="$("$PY" -m mtmodel.gpu budget 2>/dev/null || true)"
  [[ "$b" =~ ^[0-9]+$ ]] && echo "$b" || echo 0
}

run() {  # run one GPU command (or print it under DRY_RUN)
  if [[ -n "${DRY_RUN:-}" ]]; then echo "$*"; return; fi
  local waited=0 cpu mem
  while (( $(gpu_budget) < MEM )); do
    (( waited >= WAIT_MIN )) && { log "GPU budget below $MEM GiB for $WAIT_MIN min; stopping (ask the owner)" >&2; exit 3; }
    log "waiting for GPU budget ($MEM GiB)"; nap; waited=$(( waited + 1 ))
  done
  waited=0
  cpu_now
  while :; do
    read -r cpu mem <<< "$(scope_room)"
    if awk -v c="$cpu" -v m="$mem" -v oc=$OUR_CPU -v om=$OUR_MEM_G -v C="$SCOPE_CPU_MAX" -v M="$SCOPE_MEM_MAX_G" \
         'BEGIN{ exit !((c+oc) <= C && (m+om) <= M) }'; then
      log "scope check: other CPU scopes $cpu cores / ${mem}G + ours $OUR_CPU / ${OUR_MEM_G}G within $SCOPE_CPU_MAX / ${SCOPE_MEM_MAX_G}G"
      break
    fi
    (( waited >= SCOPE_WAIT_MIN )) && { log "no room under the scope caps for $SCOPE_WAIT_MIN min; stopping" >&2; exit 3; }
    (( waited % 10 == 0 )) && log "waiting for scope room: other scopes $cpu cores / ${mem}G (+ ours $OUR_CPU / ${OUR_MEM_G}G > $SCOPE_CPU_MAX / ${SCOPE_MEM_MAX_G}G)"
    nap; waited=$(( waited + 1 ))
  done
  log "$*"
  "${SCOPE[@]}" "$@"
}

prompt_pin() {  # the list's sha256 pinned by amendment A6-prompts (main:docs/v2/amendments.json, prompts_v2.files)
  git -C "$GIT_MAIN" show main:docs/v2/amendments.json | "$PY" -I -c '
import json, sys
a = [x for x in json.load(sys.stdin) if x.get("id") == "A6-prompts"]
v = a[0]["value"][sys.argv[1]] if len(a) == 1 else {}
assert v.get("path") == f"eval/prompts/v2/{sys.argv[1]}.jsonl", v
print(v["sha256"])' "$1"
}

prompts() {  # main:eval/prompts/v2/<arm>_<exp>.jsonl; refused unless its sha256 equals the A6-prompts pin
  local f="$PROMPTS/$1_$2.jsonl" want
  if [[ -z "${DRY_RUN:-}" ]]; then
    want="$(prompt_pin "$1_$2")" || { log "no A6-prompts pin for $1_$2 in main:docs/v2/amendments.json" >&2; exit 1; }
    if [[ ! -f "$f" ]]; then
      mkdir -p "$PROMPTS"
      git -C "$GIT_MAIN" show "main:eval/prompts/v2/$1_$2.jsonl" > "$f.tmp"
      mv "$f.tmp" "$f"
    fi
    [[ "$(sha256sum "$f" | cut -d' ' -f1)" == "$want" ]] || { log "prompt list $f does not match its A6-prompts sha256 $want" >&2; exit 1; }
  fi
  echo "$f"
}

sample() {  # sample <out dir> <checkpoint> <arm> <n> <base seed> [extra args]; uses $s (train seed), $exp_offset
  local out=$1 ck=$2 arm=$3 n=$4 seed=$(( $5 + s * 1000000 + exp_offset )); shift 5
  run "$PY" -m mtmodel.sample --run "$out" --checkpoint "$ck" --arm "$arm" --n-total "$n" --seed "$seed" \
    --max-total-tokens 2048 --batch "$BATCH" --mem-budget-gib "$MEM" "$@"
}

claim_marker() {  # expc marker (agreed 2026-11-29): present while a v2 GPU chain runs; C waits on it
  [[ -n "${DRY_RUN:-}" ]] && return
  MARK="$RUNS/V2_GPU_CHAIN"
  if [[ -f "$MARK" ]] && other="$(cat "$MARK" 2>/dev/null)" && [[ "$other" =~ ^[0-9]+$ ]] && [[ -d "/proc/$other" ]]; then
    log "another v2 GPU chain holds $MARK (pid $other); stopping" >&2; exit 1
  fi
  echo "$$" > "$MARK"
  trap 'rm -f "$MARK"' EXIT
  trap 'exit 129' HUP; trap 'exit 130' INT; trap 'exit 143' TERM  # so the EXIT trap also runs on these signals
}

frozen() {  # frozen <pool dir>: 0 if main:eval/frozen/<name>.json exists and the dir matches it; 1 if not frozen yet
  [[ -n "${DRY_RUN:-}" ]] && return 0
  local name m; name="$(basename "$1")"; m="$STATE/frozen-main/$name.json"
  mkdir -p "$STATE/frozen-main"
  if ! git -C "$GIT_MAIN" show "main:eval/frozen/$name.json" > "$m.tmp" 2>/dev/null; then
    rm -f "$m.tmp"; log "NOT FROZEN on main: $name (skipped)" >&2; unfrozen=$(( unfrozen + 1 )); return 1
  fi
  mv "$m.tmp" "$m"
  local r; r="$("$EVAL_PY" -I "$MODEL_DIR/scripts/v2_frozen_check.py" "$m" "$1" 2>&1)" || {
    log "$r; stopping (a frozen pool changed: tell eval and the director)" >&2; exit 1; }
  log "$r"
}

split_ok() {  # split_ok <file> <key in main:data/build/v2/manifest.json files>: refuse a split that differs
  [[ -n "${DRY_RUN:-}" ]] && return 0
  local want; want="$(git -C "$GIT_MAIN" show main:data/build/v2/manifest.json | "$PY" -I -c '
import json, sys
print(json.load(sys.stdin)["files"][sys.argv[1]]["sha256"])' "$2")" || { log "no sha256 for $2 in main:data/build/v2/manifest.json" >&2; exit 1; }
  [[ "$(sha256sum "$1" | cut -d' ' -f1)" == "$want" ]] || { log "$1 does not match its manifest sha256 $want; stopping" >&2; exit 1; }
}

score() {  # score <out file> <checkpoint> <input> [--strip-prompt]; keeps an existing non-empty file
  local out=$1 ck=$2 inp=$3; shift 3
  if [[ -z "${DRY_RUN:-}" && -s "$out" ]]; then log "keep $(basename "$out")"; return; fi
  [[ -n "${DRY_RUN:-}" ]] || mkdir -p "$(dirname "$out")"
  run "$PY" -m mtmodel.score --checkpoint "$ck" --input "$inp" --out "$out" --mem-budget-gib "$MEM" "$@"
}

score_pool() {  # score_pool <out file> <checkpoint> <pool dir> [--strip-prompt]: only a pool frozen on main
  local out=$1 ck=$2 dir=$3; shift 3
  if [[ -z "${DRY_RUN:-}" && -s "$out" ]]; then log "keep $(basename "$out")"; return; fi
  frozen "$dir" || return 0
  score "$out" "$ck" "$dir" "$@"
}

TEMPS=(0.8 1.0 1.2 1.5)
cpu_now
if [[ "$PHASE" == scopes ]]; then  # the scope check's numbers (sandbox off): other scopes' cores and GiB, GPU holders excluded
  read -r cpu mem <<< "$(scope_room)"; log "other scopes (no GPU process): $cpu cores, ${mem}G; ours adds $OUR_CPU / ${OUR_MEM_G}G; caps $SCOPE_CPU_MAX / ${SCOPE_MEM_MAX_G}G"
  exit 0
fi
if [[ "$PHASE" == generate ]]; then  # fetch and verify every prompt list before any GPU work
  for item in "${ITEMS[@]}"; do
    case "${item%%:*}" in main1909|calib1890) prompts B "${item%%:*}" >/dev/null; prompts B0 "${item%%:*}" >/dev/null ;; esac
  done
  claim_marker
  log "start (pid $$)${DRY_RUN:+ DRY_RUN}: ${ITEMS[*]}"
elif [[ "$PHASE" == score ]]; then
  for k in NULL_ROOT BUILD EVAL_PY; do
    [[ -n "${!k}" ]] || { echo "score needs $k: set it in the environment or in $PATHS_ENV (KEY=VALUE; NULL_ROOT = eval's runs dir, BUILD = the v2 data build dir, EVAL_PY = eval's venv python)" >&2; exit 2; }
  done
  claim_marker
  log "score start (pid $$)${DRY_RUN:+ DRY_RUN}${NULL_ONLY:+ NULL_ONLY}: ${ITEMS[*]}"
elif [[ "$PHASE" != check ]]; then
  echo "phase must be generate, check, score or scopes" >&2; exit 2
fi
[[ -n "${DRY_RUN:-}" ]] || mkdir -p "$STATE"
for item in "${ITEMS[@]}"; do
  exp="${item%%:*}"; s="${item##*:}"
  [[ "$s" =~ ^[0-9]+$ ]] || { echo "bad seed in $item" >&2; exit 2; }
  case "$exp" in
    main1909) model="main1909"; exp_offset=0 ;;
    calib1890) model="calib1890"; exp_offset=10000000 ;;
    control) model="main1909-scores"; exp_offset=0 ;;  # its base 800000 is used by no other arm
    *) echo "unknown experiment $exp" >&2; exit 2 ;;
  esac
  ck="$RUNS/main-$V-$model-$SIZE-$TAG-s$s/ckpt"
  g="$RUNS/gen-$V-$exp"
  if [[ "$PHASE" == check ]]; then
    "$PY" -I "$MODEL_DIR/scripts/v2_gen_check.py" --runs "$RUNS" --state "$STATE" --exp "$exp" --seed "$s" \
      --size "$SIZE" --tag "$TAG" || true
    continue
  fi
  if [[ "$PHASE" == score ]]; then
    [[ -n "${DRY_RUN:-}" || -f "$ck/best.pt" ]] || { log "missing $ck/best.pt" >&2; exit 1; }
    case "$exp" in main1909) split="$BUILD"; key="" ;; calib1890) split="$BUILD/calib1890"; key="calib1890/" ;; esac
    if [[ "$exp" == control ]]; then
      score_pool "$CNLL/control-s$s-armA.jsonl" "$ck/best.pt" "$RUNS/pools-$V-control-$SIZE-s$s-armA"
      split_ok "$BUILD/val.jsonl" val.jsonl
      score "$CNLL/control-s$s-val.jsonl" "$ck/best.pt" "$BUILD/val.jsonl"
      log "set done: score $item"; continue
    fi
    n="$NLL/$exp-s$s"
    if [[ -z "${NULL_ONLY:-}" ]]; then
      for pool in C ckpt10C ckpt30C A ckpt10 ckpt30; do score_pool "$n-$pool.jsonl" "$ck/best.pt" "$g-$pool-s$s"; done
      for arm in B B0; do score_pool "$n-$arm.jsonl" "$ck/best.pt" "$g-$arm-s$s" --strip-prompt; done
      split_ok "$split/val.jsonl" "${key}val.jsonl"; score "$n-val.jsonl" "$ck/best.pt" "$split/val.jsonl"
      split_ok "$split/test.jsonl" "${key}test.jsonl"; score "$n-test.jsonl" "$ck/best.pt" "$split/test.jsonl"
    fi
    for kind in "${NULL_KINDS[@]}"; do
      score_pool "$n-null-$kind.jsonl" "$ck/best.pt" "$NULL_ROOT/null-$V-$exp-$kind-s$s"
    done
    log "set done: score $item"; continue
  fi
  for f in best frac_0.10 frac_0.30; do
    [[ -n "${DRY_RUN:-}" || -f "$ck/$f.pt" ]] || { log "missing $ck/$f.pt" >&2; exit 1; }
    [[ "$exp" == control ]] && break
  done
  if [[ "$exp" == control ]]; then  # own dirs (never part of any main1909 baseline set)
    sample "$RUNS/pools-$V-control-$SIZE-s$s-armA" "$ck/best.pt" A_scores_only 2000 800000 --temperature 1.0
    log "set done: $item"; continue
  fi
  sample "$g-A-s$s" "$ck/best.pt" A 2000 100000 --temperature 1.0
  sample "$g-B-s$s" "$ck/best.pt" B 2000 200000 --temperature 1.0 --prompts "$(prompts B "$exp")"
  sample "$g-B0-s$s" "$ck/best.pt" B0 2000 300000 --temperature 1.0 --prompts "$(prompts B0 "$exp")"
  for k in 0 1 2 3; do
    sample "$g-C-s$s" "$ck/best.pt" C 2500 $(( 410000 + k * 10000 )) --temperature "${TEMPS[$k]}" --min-p 0.05
  done
  sample "$g-ckpt10-s$s" "$ck/frac_0.10.pt" ckpt10 2000 510000 --temperature 1.0
  sample "$g-ckpt30-s$s" "$ck/frac_0.30.pt" ckpt30 2000 520000 --temperature 1.0
  for k in 0 1 2 3; do
    sample "$g-ckpt10C-s$s" "$ck/frac_0.10.pt" ckpt10 2500 $(( 610000 + k * 10000 )) --temperature "${TEMPS[$k]}" --min-p 0.05
    sample "$g-ckpt30C-s$s" "$ck/frac_0.30.pt" ckpt30 2500 $(( 710000 + k * 10000 )) --temperature "${TEMPS[$k]}" --min-p 0.05
  done
  log "set done: $item"
done
[[ "$PHASE" == generate ]] && log "V2 GEN DONE: ${ITEMS[*]}"
if [[ "$PHASE" == score ]]; then
  if (( unfrozen > 0 )); then log "score stopped short: $unfrozen pools not frozen on main (NOT FROZEN lines); rerun when they are" >&2; exit 4; fi
  log "V2 SCORE DONE: ${ITEMS[*]}"
fi
exit 0

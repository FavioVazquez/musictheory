#!/usr/bin/env bash
# Pre-registered generation pools (docs/PREREGISTRATION.md sections 3, 4, 8 + Amendments) and their NLL files.
#   bash model/scripts/gen_pools.sh generate v1.4.2 30m            # all pools, seed-interleaved (long: run in tmux)
#   bash model/scripts/gen_pools.sh score v1.4.2 30m               # NLL files, after eval has frozen the pools
#   DRY_RUN=1 bash model/scripts/gen_pools.sh generate v1.4.2 30m  # print every command (the plan file lists them)
#   bash model/scripts/gen_pools.sh generate v1.4.2 30m main1909:0 # chosen (experiment:seed) only
# Models: runs/main-<V>-<exp>-<SIZE>-s<seed>/ckpt/best.pt (checkpoint rule: lowest abc val loss), baselines ckpt10 and
# ckpt30 = frac_0.10.pt / frac_0.30.pt of the same run. One output dir per (experiment, arm, training seed):
# runs/gen-<V>-<exp>-<arm>-s<seed>/samples/{index.jsonl,<sample_id>.abc}. Per training seed and experiment:
#   A      2,000  header X:1, temperature 1.0, no top-k/top-p/min-p                      sampling seeds 100000+i
#   B      2,000  eval/prompts/B_<exp>.jsonl cycled (i mod n), temperature 1.0            200000+i
#   B0     2,000  eval/prompts/B0_<exp>.jsonl cycled, temperature 1.0                     300000+i
#   C     10,000  as A, min-p 0.05, 2,500 at each temperature 0.8/1.0/1.2/1.5            410000/420000/430000/440000+i
#   ckpt10 2,000  as A from frac_0.10.pt;   ckpt10C 10,000 as C from frac_0.10.pt         510000 / 610000.. +i
#   ckpt30 2,000  as A from frac_0.30.pt;   ckpt30C 10,000 as C from frac_0.30.pt         520000 / 710000.. +i
#   control (score-only model, descriptive report only): arm A_scores_only 2,000          800000+i
#     in its own dirs runs/pools-<V>-control-<SIZE>-s<seed>-armA (NLL: runs/pools-<V>-control-nll/), never a gen-* dir
# Distinct base seeds keep arms independent (a sample's noise is a hash of its seed, so arm A and C's T=1.0 slice
# would otherwise share noise); every base seed is offset by train_seed x 1,000,000 (director 2026-11-22) so the three
# models never share sampling noise either, and calib1890 adds 10,000,000 so it shares none with main1909. Every
# (model, arm, temperature) range is disjoint from every other and from the bench/preview seeds 900000-911023. Prompt lists come from git `main:eval/prompts/` and must hash to the sha256 in their
# .summary.json. score: every pool, val and test are scored by the same seed's best.pt (prompted arms with
# --strip-prompt) into runs/gen-<V>-nll/<exp>-s<seed>-<what>.jsonl; an existing non-empty file is kept (resume). It also
# scores eval's 42 frozen null pools (NULL_ROOT/null-<V>-<exp>-<kind>-s<seed>, 7 kinds incl. heldout_pool = the test
# split keyed by sample_id) into <exp>-s<seed>-null-<kind>.jsonl, and exits 4 if any of them is missing.
# NULL_ONLY=1 with `score` scores only those null pools (they are frozen before ours, so they can go first).
# Each command runs in a systemd scope (32G, 400% CPU, nice 10; sandbox off) with --mem-budget-gib 16 --batch 256,
# after waiting (up to WAIT_MIN=60 min) for that much GPU budget (python -m mtmodel.gpu budget). Reruns resume:
# mt-sample skips sample_ids already in index.jsonl.
set -euo pipefail

PHASE="${1:?usage: gen_pools.sh generate|score VERSION SIZE [EXP:SEED ...]}"
VERSION="${2:?usage}"; SIZE="${3:?usage}"; shift 3
ITEMS=("$@")
if [[ ${#ITEMS[@]} -eq 0 ]]; then
  for s in 0 1 2; do ITEMS+=("main1909:$s" "calib1890:$s" "control:$s"); done
fi
MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
RUNS="${RUNS_ROOT:-$REPO_DIR/runs}"
# BUILD (data/build/<VERSION> of the data lane's checkout) and NULL_ROOT (eval's runs dir) are needed by score only:
# set them in the environment (no machine path is committed; director 2026-11-30).
BUILD="${BUILD:-}"
GIT_MAIN="${GIT_MAIN:-$REPO_DIR}"
PY="$MODEL_DIR/.venv/bin/python"
MEM="${GEN_MEM_GIB:-16}"; BATCH="${GEN_BATCH:-256}"; WAIT_MIN="${WAIT_MIN:-60}"
SCOPE=(systemd-run --user --scope -q -p MemoryMax=32G -p CPUQuota=400% nice -n 10)
NULL_ROOT="${NULL_ROOT:-}"
NULL_KINDS=(ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random heldout_pool)
missing_null=0
PROMPTS="$RUNS/gen-$VERSION-prompts"
NLL="$RUNS/gen-$VERSION-nll"

run() {  # run one GPU command (or print it under DRY_RUN)
  if [[ -n "${DRY_RUN:-}" ]]; then echo "$*"; return; fi
  local waited=0
  while (( $("$PY" -m mtmodel.gpu budget) < MEM )); do
    (( waited >= WAIT_MIN )) && { echo "$(date '+%F %T') GPU budget below $MEM GiB for $WAIT_MIN min; stopping (ask the owner)" >&2; exit 3; }
    echo "$(date '+%F %T') waiting for GPU budget"; sleep 60; waited=$(( waited + 1 ))
  done
  echo "$(date '+%F %T') $*"
  "${SCOPE[@]}" "$@"
}

prompts() {  # main:eval/prompts/<arm>_<exp>.jsonl, checked against its summary sha256
  local f="$PROMPTS/$1_$2.jsonl"
  if [[ -z "${DRY_RUN:-}" && ! -f "$f" ]]; then
    mkdir -p "$PROMPTS"
    git -C "$GIT_MAIN" show "main:eval/prompts/$1_$2.jsonl" > "$f.tmp"
    local want; want=$(git -C "$GIT_MAIN" show "main:eval/prompts/$1_$2.summary.json" | "$PY" -I -c 'import json,sys; print(json.load(sys.stdin)["sha256"])')
    [[ "$(sha256sum "$f.tmp" | cut -d' ' -f1)" == "$want" ]] || { echo "prompt list $1_$2 does not match its summary sha256" >&2; exit 1; }
    mv "$f.tmp" "$f"
  fi
  echo "$f"
}

sample() {  # sample <out dir> <checkpoint> <arm> <n per temperature> <base seed> [extra args]; uses $s (train seed)
  local out=$1 ck=$2 arm=$3 n=$4 seed=$(( $5 + s * 1000000 + exp_offset )); shift 5
  run "$PY" -m mtmodel.sample --run "$out" --checkpoint "$ck" --arm "$arm" --n-total "$n" --seed "$seed" \
    --batch "$BATCH" --mem-budget-gib "$MEM" "$@"
}

score() {  # score <out file> <checkpoint> <input> [--strip-prompt]
  local out=$1 ck=$2 inp=$3; shift 3
  if [[ -z "${DRY_RUN:-}" && -s "$out" ]]; then echo "$(date '+%F %T') keep $out"; return; fi
  [[ -n "${DRY_RUN:-}" ]] || mkdir -p "$(dirname "$out")"
  run "$PY" -m mtmodel.score --checkpoint "$ck" --input "$inp" --out "$out" --mem-budget-gib "$MEM" "$@"
}

TEMPS=(0.8 1.0 1.2 1.5)
if [[ "$PHASE" == score && ( -z "$BUILD" || -z "$NULL_ROOT" ) ]]; then
  echo "score needs BUILD (data/build/$VERSION of the data checkout) and NULL_ROOT (eval's runs dir) in the environment" >&2; exit 2
fi
if [[ "$PHASE" == generate ]]; then  # fetch and verify every prompt list before any GPU work (fail here, not mid-run)
  for item in "${ITEMS[@]}"; do
    case "${item%%:*}" in main1909|calib1890) prompts B "${item%%:*}" >/dev/null; prompts B0 "${item%%:*}" >/dev/null ;; esac
  done
fi
for item in "${ITEMS[@]}"; do
  exp="${item%%:*}"; s="${item##*:}"
  [[ "$s" =~ ^[0-9]+$ ]] || { echo "bad seed in $item" >&2; exit 2; }
  case "$exp" in
    main1909) model="main1909"; split="$BUILD"; exp_offset=0 ;;
    calib1890) model="calib1890"; split="$BUILD/calib1890"; exp_offset=10000000 ;;
    control) model="main1909-scores"; exp_offset=0 ;;  # its base 800000 is used by no other arm
    *) echo "unknown experiment $exp" >&2; exit 2 ;;
  esac
  ck="$RUNS/main-$VERSION-$model-$SIZE-s$s/ckpt"
  [[ -n "${DRY_RUN:-}" || -f "$ck/best.pt" ]] || { echo "missing $ck/best.pt" >&2; exit 1; }
  g="$RUNS/gen-$VERSION-$exp"
  if [[ "$PHASE" == generate ]]; then
    if [[ "$exp" == control ]]; then  # own dirs (eval: never part of any main1909 baseline set)
      sample "$RUNS/pools-$VERSION-control-$SIZE-s$s-armA" "$ck/best.pt" A_scores_only 2000 800000 --temperature 1.0
      continue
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
  elif [[ "$PHASE" == score ]]; then
    n="$NLL/$exp-s$s"
    if [[ -n "${NULL_ONLY:-}" ]]; then  # eval's frozen null pools only (our own pools may not be frozen yet)
      [[ "$exp" == control ]] && continue
      for kind in "${NULL_KINDS[@]}"; do
        nd="$NULL_ROOT/null-$VERSION-$exp-$kind-s$s"
        if [[ -z "${DRY_RUN:-}" && ! -f "$nd/samples/index.jsonl" ]]; then
          echo "$(date '+%F %T') MISSING eval null pool $nd" >&2; missing_null=$(( missing_null + 1 )); continue
        fi
        score "$n-null-$kind.jsonl" "$ck/best.pt" "$nd"
      done
      continue
    fi
    if [[ "$exp" == control ]]; then
      cn="$RUNS/pools-$VERSION-control-nll/control-$SIZE-s$s"
      score "$cn-armA.jsonl" "$ck/best.pt" "$RUNS/pools-$VERSION-control-$SIZE-s$s-armA"
      score "$cn-val.jsonl" "$ck/best.pt" "$BUILD/val.jsonl"
      continue
    fi
    for pool in C ckpt10C ckpt30C A ckpt10 ckpt30; do score "$n-$pool.jsonl" "$ck/best.pt" "$g-$pool-s$s"; done
    for arm in B B0; do score "$n-$arm.jsonl" "$ck/best.pt" "$g-$arm-s$s" --strip-prompt; done
    score "$n-val.jsonl" "$ck/best.pt" "$split/val.jsonl"
    score "$n-test.jsonl" "$ck/best.pt" "$split/test.jsonl"  # keyed by id; heldout_sel uses null-*-heldout_pool below
    # eval's frozen null pools (10,000 each; baseline seed 101/102/103 = train seed 0/1/2), keyed by sample_id
    for kind in "${NULL_KINDS[@]}"; do
      nd="$NULL_ROOT/null-$VERSION-$exp-$kind-s$s"
      if [[ -z "${DRY_RUN:-}" && ! -f "$nd/samples/index.jsonl" && ! -f "$nd/index.jsonl" ]]; then
        echo "$(date '+%F %T') MISSING eval null pool $nd" >&2; missing_null=$(( missing_null + 1 )); continue
      fi
      score "$n-null-$kind.jsonl" "$ck/best.pt" "$nd"
    done
  else
    echo "phase must be generate or score" >&2; exit 2
  fi
done
if (( missing_null > 0 )); then echo "$missing_null eval null pools missing (see MISSING lines); rerun when eval has them" >&2; exit 4; fi
echo "$(date '+%F %T') gen_pools $PHASE $VERSION $SIZE done: ${ITEMS[*]}"

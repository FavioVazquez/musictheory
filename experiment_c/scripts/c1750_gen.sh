#!/usr/bin/env bash
# Experiment C generation pools and NLL files (docs/expc/PREREGISTRATION.md sections 5-6; frozen on main a208dc7).
#   bash experiment_c/scripts/c1750_gen.sh generate SIZE MULT [SEED ...]   # long: run in tmux expc-gen
#   bash experiment_c/scripts/c1750_gen.sh score SIZE MULT [SEED ...]      # only after every pool is frozen
# Models: runs/c1750main-<data>-<SIZE>-<MULT>x-s<s>/ckpt/{best.pt,frac_0.10.pt,frac_0.30.pt}. Per training seed s
# (sampling seeds offset by s x 1,000,000 + 20,000,000, disjoint from every main-experiment seed):
#   A        2,000  header X:1, temperature 1.0, no truncation                          base 100000
#   C       10,000  as A, min-p 0.05, 2,500 at each temperature 0.8/1.0/1.2/1.5           410000/420000/430000/440000
#   ckpt10   2,000  as A from frac_0.10.pt;  ckpt10C 10,000 as C from frac_0.10.pt        510000 / 610000..
#   ckpt30   2,000  as A from frac_0.30.pt;  ckpt30C 10,000 as C from frac_0.30.pt        520000 / 710000..
# into runs/gen/c1750-<arm>-s<s>/. score: every pool, c_val, c_test and the 7 frozen CPU null pools (runs/null/
# c1750-null-<kind>-s<s>, heldout_pool included) scored by seed s's best.pt into runs/nll/s<s>-<what>.jsonl.
# select_c.py needs one pool per seed and that seed's c_val NLL (runs/nll/s<s>-val.jsonl). Reruns resume: mt-sample
# skips sample_ids already present; an existing non-empty NLL file is kept. GPU rules: scripts/expc_gpu.sh.
# Every pool is sampled with --unseen (director, 2026-11-25): each file's first line is "%unseen v2-prereg-0.6 <pool>",
# so the studio refuses it until C's report is final. Operational guard only: the scorer (vendored score.py) and
# expc.pools strip that line, so NLL, selection and analysis see the same text as without it.
set -euo pipefail
PHASE="${1:?usage: c1750_gen.sh generate|score SIZE MULT [SEED ...]}"; SIZE="${2:?usage}"; MULT="${3:?usage}"; shift 3
SEEDS=("$@"); [[ ${#SEEDS[@]} -gt 0 ]] || SEEDS=(0 1 2)
source "$(dirname "${BASH_SOURCE[0]}")/expc_gpu.sh"
DATA="${DATA:-$EXPC/runs/data/c1750-v1-c1750-scores}"
SPLIT="$EXPC/data/build/c1750-v1/c1750"
MEM="${GEN_MEM_GIB:-16}"; BATCH="${GEN_BATCH:-256}"
G="$RUNS/gen"; NLL="$RUNS/nll"
TEMPS=(0.8 1.0 1.2 1.5)
NULL_KINDS=(ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random heldout_pool)

run() {  # reruns a command that yielded to v2 (exit 76) once the card is clear; mt-sample resumes by sample_id
  if [[ -n "${DRY_RUN:-}" ]]; then echo "$*"; return; fi
  local rc
  while true; do
    pause_check
    v2_clear_wait
    gpu_wait "$MEM"
    expc_room_wait  # owner split 2026-12-01: room under the project and box scope sums (scripts/scope_room.sh)
    v2_clear_wait  # again, in case v2 came back during the room wait
    echo "$(date '+%F %T') $* ($(gpu_rule))"
    rc=0; "${SCOPE[@]}" "$@" || rc=$?
    if (( rc == YIELD_RC )); then echo "$(date '+%F %T') yielded to v2; waiting, then resuming"; continue; fi
    return "$rc"
  done
}
sample() {  # sample <out> <checkpoint> <arm> <n> <base seed> [args]
  local out=$1 ck=$2 arm=$3 n=$4 seed=$(( $5 + s * 1000000 + 20000000 )); shift 5
  run "$PY" -m mtmodel.sample --run "$out" --checkpoint "$ck" --arm "$arm" --n-total "$n" --seed "$seed" \
    --batch "$BATCH" --mem-budget-gib "$MEM" --unseen "$@"
}
score() {  # score <out file> <checkpoint> <input>
  local out=$1 ck=$2 inp=$3
  if [[ -z "${DRY_RUN:-}" && -s "$out" ]]; then echo "$(date '+%F %T') keep $out"; return; fi
  [[ -n "${DRY_RUN:-}" ]] || mkdir -p "$(dirname "$out")"
  # SCORE_BATCH_TOKENS (2026-12-01): rows per batch x window <= this many tokens; smaller batches fit a smaller cap
  # (scoring next to generation, director 2026-12-01). Each row is scored on its own (padding masked), so the batch
  # size does not change a row's NLL beyond float rounding.
  run "$PY" -m mtmodel.score --checkpoint "$ck" --input "$inp" --out "$out" --mem-budget-gib "$MEM" \
    --batch-tokens "${SCORE_BATCH_TOKENS:-32768}"
}

window_check
for s in "${SEEDS[@]}"; do
  [[ "$s" =~ ^[0-9]+$ ]] || { echo "bad seed $s" >&2; exit 2; }
  ck="$RUNS/c1750main-$(basename "$DATA")-$SIZE-${MULT}x-s$s/ckpt"
  [[ -n "${DRY_RUN:-}" || -f "$ck/best.pt" ]] || { echo "missing $ck/best.pt" >&2; exit 1; }
  if [[ "$PHASE" == generate ]]; then
    sample "$G/c1750-A-s$s" "$ck/best.pt" A 2000 100000 --temperature 1.0
    for k in 0 1 2 3; do
      sample "$G/c1750-C-s$s" "$ck/best.pt" C 2500 $(( 410000 + k * 10000 )) --temperature "${TEMPS[$k]}" --min-p 0.05
    done
    sample "$G/c1750-ckpt10-s$s" "$ck/frac_0.10.pt" ckpt10 2000 510000 --temperature 1.0
    sample "$G/c1750-ckpt30-s$s" "$ck/frac_0.30.pt" ckpt30 2000 520000 --temperature 1.0
    for k in 0 1 2 3; do
      sample "$G/c1750-ckpt10C-s$s" "$ck/frac_0.10.pt" ckpt10 2500 $(( 610000 + k * 10000 )) --temperature "${TEMPS[$k]}" --min-p 0.05
      sample "$G/c1750-ckpt30C-s$s" "$ck/frac_0.30.pt" ckpt30 2500 $(( 710000 + k * 10000 )) --temperature "${TEMPS[$k]}" --min-p 0.05
    done
  elif [[ "$PHASE" == score ]]; then
    for pool in C ckpt10C ckpt30C A ckpt10 ckpt30; do score "$NLL/s$s-$pool.jsonl" "$ck/best.pt" "$G/c1750-$pool-s$s"; done
    score "$NLL/s$s-val.jsonl" "$ck/best.pt" "$SPLIT/val.jsonl"
    score "$NLL/s$s-test.jsonl" "$ck/best.pt" "$SPLIT/test.jsonl"
    for kind in "${NULL_KINDS[@]}"; do score "$NLL/s$s-null-$kind.jsonl" "$ck/best.pt" "$RUNS/null/c1750-null-$kind-s$s"; done
  else
    echo "phase must be generate or score" >&2; exit 2
  fi
done
echo "$(date '+%F %T') c1750_gen $PHASE $SIZE ${MULT}x done: seeds ${SEEDS[*]}"

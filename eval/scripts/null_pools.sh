#!/usr/bin/env bash
# Arm C selection-aware null pools (PREREGISTRATION.md section 3; layout agreed with director and model lane 2026-11-22).
# Per experiment, kind and training seed s (baseline seed 101+s): 10,000 pieces into
#   runs/null-<V>-<exp>-<kind>-s<s>/            kind in ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random
#   runs/null-<V>-<exp>-heldout_pool-s<s>/      the test split as a run dir (one copy per seed; selected per seed)
# Resumable: a dir whose index.jsonl already has the expected row count is skipped; a partial one is rebuilt.
# Heavy (4 jobs at once): launch with the sandbox off inside the eval budget:
#   bash model/scripts/scoped.sh 32G 4 bash eval/scripts/null_pools.sh v1.4.2 <build dir>
# v2 (prereg section 5: training seeds 0-4, baseline seeds 101-105):
#   SEEDS="0 1 2 3 4" bash model/scripts/scoped.sh 32G 4 bash eval/scripts/null_pools.sh v2 <build v2 dir>
set -euo pipefail
V="${1:?usage: null_pools.sh VERSION BUILD_DIR}"; BUILD="${2:?usage: null_pools.sh VERSION BUILD_DIR}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RUNS="$ROOT/runs"; EVAL="$ROOT/eval"; N=10000; P="${NULL_JOBS:-4}"
SEEDS="${SEEDS:-0 1 2}"  # training seeds s; baseline seed 101+s
mkdir -p "$RUNS"
jobs=()
for exp in main1909 calib1890; do
  for s in ${SEEDS}; do
    seed=$((101 + s))
    for kind in ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random; do
      case $kind in ngram*) args="ngram --order ${kind#ngram}";; *) args="$kind";; esac
      jobs+=("$RUNS/null-$V-$exp-$kind-s$s|$N|$args --corpus $BUILD/train.jsonl --experiment $exp --n $N --seed $seed")
    done
    want=$(python3 -I -c "import json,sys; print(sum(1 for l in open(sys.argv[1]) if l.strip() and sys.argv[2] in json.loads(l).get('experiments',[]) and json.loads(l).get('abc')))" "$BUILD/test.jsonl" "$exp")
    jobs+=("$RUNS/null-$V-$exp-heldout_pool-s$s|$want|heldout_pool --corpus $BUILD/test.jsonl --experiment $exp --seed $seed")
  done
done

one() {  # one "<out dir>|<expected rows>|<eval baseline args>"
  local out="${1%%|*}" rest="${1#*|}"; local want="${rest%%|*}" args="${rest#*|}"
  local idx="$out/samples/index.jsonl" have=0
  [[ -f "$idx" ]] && have=$(wc -l < "$idx")
  if [[ "$have" == "$want" ]]; then echo "skip $out ($have)"; return 0; fi
  case "$out" in "$RUNS"/null-*) rm -rf "$out" "$out.tmp";; *) echo "refusing to clear $out" >&2; return 1;; esac
  local t0=$SECONDS
  # shellcheck disable=SC2086
  (cd "$EVAL" && uv run eval baseline $args --out "$out.tmp") > "$RUNS/null-logs/$(basename "$out").log" 2>&1
  have=$(wc -l < "$out.tmp/samples/index.jsonl")
  [[ "$have" == "$want" ]] || { echo "FAIL $out: $have rows, want $want" >&2; return 1; }
  mv "$out.tmp" "$out"
  echo "done $out ($have rows, $((SECONDS - t0)) s)"
}
export -f one; export RUNS EVAL
mkdir -p "$RUNS/null-logs"
printf '%s\n' "${jobs[@]}" | xargs -P "$P" -I{} bash -c 'one "$1"' _ {}
echo "all ${#jobs[@]} null pools present"

#!/usr/bin/env bash
# Everything `eval report` reads besides the frozen arm pools, for one data build (README "Report" row):
#   out/<V>/index_<exp>.npz                       copy-detection index (section 6)
#   out/build_<V>/features_{train,val,test,reference_post1911}.parquet + results/baserates_<V>/  (eval baserates)
#   out/<V>/clf_{features,sequence}.joblib        style classifiers (section 12; trained after generations are frozen)
#   runs/base-<V>-<exp>-<kind>-s<s>               section 8 baselines, 2,000 per seed (seed 101+s): ngram3/4/5,
#                                                 shuffle_bars, shuffle_pitches, random; arm B: ngram3p/4p/5p
#   runs/base-<V>-<exp>-real_continuation         arm B real continuations (one per prompt)
# Each step is skipped when its output exists; baselines go to <dir>.tmp, then mv. Heavy: launch with the sandbox off:
#   bash model/scripts/scoped.sh 32G 4 bash eval/scripts/report_inputs.sh v1.4.2 <build dir>
# v2 (prereg section 5: baseline seeds 101-105; prompts pinned in amendments.json A6-prompts):
#   SEEDS="0 1 2 3 4" PROMPTS_DIR=eval/prompts/v2 STEPS=baselines bash model/scripts/scoped.sh 32G 4 \
#     bash eval/scripts/report_inputs.sh v2 <build v2 dir>
set -euo pipefail
V="${1:?usage: report_inputs.sh VERSION BUILD_DIR}"; BUILD="${2:?usage: report_inputs.sh VERSION BUILD_DIR}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RUNS="$ROOT/runs"; EVAL="$ROOT/eval"; N=2000; P="${BASE_JOBS:-4}"
STEPS=" ${STEPS:-index baserates classifiers baselines} "
SEEDS="${SEEDS:-0 1 2}"  # training seeds s; baseline seed 101+s
PROMPTS_DIR="$(cd "$ROOT" && cd "${PROMPTS_DIR:-eval/prompts}" && pwd)"  # e.g. STEPS=baselines while a classifier still trains
step() { [[ "$STEPS" == *" $1 "* ]]; }
cd "$EVAL"
mkdir -p "out/$V" "$RUNS/base-logs"
if step index; then for exp in main1909 calib1890; do
  [[ -f "out/$V/index_$exp.npz" ]] || uv run eval index --corpus "$BUILD/train.jsonl" --experiment "$exp" \
    --out "out/$V/index_$exp.npz"
done; echo "indexes done"; fi
step baserates && { [[ -f "results/baserates_$V/README.md" && -f "out/build_$V/features_reference_post1911.parquet" ]] || \
  uv run eval baserates --build "$BUILD" --copy-index "main1909=out/$V/index_main1909.npz" \
    --copy-index "calib1890=out/$V/index_calib1890.npz"; echo "baserates done"; }
F="out/build_$V"
if step classifiers; then
[[ -f "out/$V/clf_features.joblib" ]] || uv run eval classifier features --ref-features "$F/features_reference_post1911.parquet" \
  --neg-features "$F/features_train.parquet" --heldout-features "$F/features_val.parquet" --out "out/$V/clf_features.joblib"
[[ -f "out/$V/clf_sequence.joblib" ]] || uv run eval classifier sequence --ref-features "$F/features_reference_post1911.parquet" \
  --neg-features "$F/features_train.parquet" --heldout-features "$F/features_val.parquet" --ref-jsonl "$BUILD/eval_only/reference_post1911.jsonl" \
  --neg-jsonl "$BUILD/train.jsonl" --heldout-jsonl "$BUILD/val.jsonl" --out "out/$V/clf_sequence.joblib"
echo "classifiers done"; fi
step baselines || exit 0

jobs=()
for exp in main1909 calib1890; do
  for s in ${SEEDS}; do
    seed=$((101 + s))
    for kind in ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random; do
      case $kind in ngram*) args="ngram --order ${kind#ngram}";; *) args="$kind";; esac
      jobs+=("$RUNS/base-$V-$exp-$kind-s$s|$N|$args --corpus $BUILD/train.jsonl --experiment $exp --n $N --seed $seed")
    done
    for o in 3 4 5; do
      jobs+=("$RUNS/base-$V-$exp-ngram${o}p-s$s|$N|ngram --order $o --prompts $PROMPTS_DIR/B_$exp.jsonl --corpus $BUILD/train.jsonl --experiment $exp --n $N --seed $seed")
    done
  done
  want=$(grep -c . "$PROMPTS_DIR/B_$exp.jsonl")
  jobs+=("$RUNS/base-$V-$exp-real_continuation|$want|real_continuation --prompts $PROMPTS_DIR/B_$exp.jsonl --corpus $BUILD/test.jsonl --experiment $exp --seed 101")
done

one() {  # one "<out dir>|<expected rows>|<eval baseline args>"
  local out="${1%%|*}" rest="${1#*|}"; local want="${rest%%|*}" args="${rest#*|}"
  local idx="$out/samples/index.jsonl" have=0
  [[ -f "$idx" ]] && have=$(wc -l < "$idx")
  if [[ "$have" == "$want" ]]; then echo "skip $out ($have)"; return 0; fi
  case "$out" in "$RUNS"/base-*) rm -rf "$out" "$out.tmp";; *) echo "refusing to clear $out" >&2; return 1;; esac
  local t0=$SECONDS
  # shellcheck disable=SC2086
  uv run eval baseline $args --out "$out.tmp" > "$RUNS/base-logs/$(basename "$out").log" 2>&1
  have=$(wc -l < "$out.tmp/samples/index.jsonl")
  [[ "$have" == "$want" ]] || { echo "FAIL $out: $have rows, want $want" >&2; return 1; }
  mv "$out.tmp" "$out"
  echo "done $out ($have rows, $((SECONDS - t0)) s)"
}
export -f one; export RUNS
printf '%s\n' "${jobs[@]}" | xargs -P "$P" -I{} bash -c 'one "$1"' _ {}
echo "all ${#jobs[@]} baselines present"

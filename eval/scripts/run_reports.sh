#!/usr/bin/env bash
# The pre-registered reports for one data build, after every pool is frozen and committed (README "Report" row):
#   runs/report-<V>-main1909/   arms A, B, B0 (gen-*), C (sel-*-C-s*); calibration B is calib1890's report
#   runs/report-<V>-calib1890/  same arms, plus --rag-features for the calibration B direction check
#   runs/report-<V>-control/    the score-only control's arm A_scores_only, descriptive only (no baselines)
# Inputs per experiment: calib1890 reads its own splits ($BUILD/calib1890/{train,val,test}.jsonl and their feature
# tables out/build_<V>/calib1890/, made by `eval features ... --experiment calib1890`); main1909 and control the top level.
# Baseline scopes (section 8): A/B/E (default scope ABE) get the unconditional baselines and ckpt10/ckpt30, B adds
# ngram<n>p and real_continuation, C gets only the selected null pools and C:heldout_sel. Each baseline name is given
# once per training seed (baseline seed 101+s), which the report concatenates.
# Heavy: bash model/scripts/scoped.sh 32G 4 bash eval/scripts/run_reports.sh v1.4.2 <build dir> <model runs dir> [exp...]
set -euo pipefail
V="${1:?usage: run_reports.sh VERSION BUILD_DIR MODEL_RUNS [EXP...]}"; BUILD="${2:?}"; MR="${3:?}"; shift 3
EXPS=("$@"); [[ ${#EXPS[@]} -gt 0 ]] || EXPS=(main1909 calib1890 control)
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RUNS="$ROOT/runs"; EVAL="$ROOT/eval"; F="out/build_$V"
cd "$EVAL"
for exp in "${EXPS[@]}"; do
  # each experiment's own splits (PREREGISTRATION.md: training corpus = the experiment's train, held-out = its val and
  # test): calib1890 reads $BUILD/calib1890/ and its feature tables out/build_<V>/calib1890/ (eval features on those
  # files); main1909 and the control read the top-level build. The report also keeps only the experiment's rows.
  case "$exp" in calib1890) FX="$F/calib1890"; JX="$BUILD/calib1890";; *) FX="$F"; JX="$BUILD";; esac
  for t in "$FX"/features_{train,val,test}.parquet "$JX"/{train,test}.jsonl; do
    [[ -f "$t" ]] || { echo "missing $t" >&2; exit 1; }
  done
  common=(--build-dir "$BUILD" --corpus-features "$FX/features_train.parquet" --heldout-features "$FX/features_test.parquet"
          --floor-features "$FX/features_val.parquet" --corpus-jsonl "$JX/train.jsonl" --heldout-jsonl "$JX/test.jsonl"
          --classifier "out/$V/clf_features.joblib" --classifier "out/$V/clf_sequence.joblib"
          --training-facts training_facts.json)
  out="$RUNS/report-$V-$exp"
  if [[ -f "$out/report.json" ]]; then echo "skip $out"; continue; fi
  if [[ "$exp" == control ]]; then
    runs=("$MR"/pools-"$V"-control-30m-s{0,1,2}-armA)
    args=(--experiment main1909 --index "out/$V/index_main1909.npz")
  else
    runs=(); args=(--experiment "$exp" --index "out/$V/index_$exp.npz")
    for s in 0 1 2; do
      runs+=("$MR/gen-$V-$exp-A-s$s" "$MR/gen-$V-$exp-B-s$s" "$MR/gen-$V-$exp-B0-s$s" "$RUNS/sel-$V-$exp-C-s$s")
      for k in ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random; do
        args+=(--baseline "$k=$RUNS/base-$V-$exp-$k-s$s" --baseline "C:${k}_sel=$RUNS/sel-$V-$exp-$k-s$s")
      done
      for k in ckpt10 ckpt30; do
        args+=(--baseline "$k=$MR/gen-$V-$exp-$k-s$s" --baseline "C:${k}_sel=$RUNS/sel-$V-$exp-${k}C-s$s")
      done
      for o in 3 4 5; do args+=(--baseline "B:ngram${o}p=$RUNS/base-$V-$exp-ngram${o}p-s$s"); done
      args+=(--baseline "C:heldout_sel=$RUNS/sel-$V-$exp-heldout_pool-s$s")
    done
    args+=(--baseline "B:real_continuation=$RUNS/base-$V-$exp-real_continuation")
    # calibration B direction check: the main corpus's held-out (val + test) 1895-1909 rags (section 10.2; held-out =
    # val and test, section 2)
    if [[ "$exp" == calib1890 ]]; then args+=(--rag-features "$F/features_val.parquet" --rag-features "$F/features_test.parquet"); fi
  fi
  t0=$SECONDS
  case "$out" in "$RUNS"/report-*) rm -rf "$out";; *) echo "refusing to clear $out" >&2; exit 1;; esac
  uv run eval report "${runs[@]}" "${common[@]}" "${args[@]}" --out "$out" > "$RUNS/report-$V-$exp.log" 2>&1
  echo "done $out ($((SECONDS - t0)) s)"
done

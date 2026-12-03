#!/usr/bin/env bash
# The v2 stage-5 reports (PREREGISTRATION.md v2 sections 10-16), after every pool is frozen and on main:
#   runs/report-v2-<exp>[-<sensitivity>]/   exp = main1909 | calib1890 | control; sensitivity = strict_coherence |
#                                            no_omr | arm_C_phase_one_rule (none = the confirmatory report)
# Arms A, B, B0 (model lane's gen-v2-*), C (sel-v2-<exp>-C-s*, or sel-v2p1-* for arm_C_phase_one_rule); 5 training
# seeds (0-4), baseline seed 101+s. Baseline scopes as phase one (run_reports.sh): ABE get the unconditional baselines
# and ckpt10/ckpt30; B adds ngram<n>p and real_continuation; C gets only its selected null pools and C:heldout_sel.
# The control (score-only, arm A_scores_only) is its own descriptive report against main1909, with no baselines.
# Inputs from main, byte-exact (git show), into runs/v2-report-inputs/: the copy-free held-out lists (Amendment 6
# item 10; sha256 checked by the report) and nothing else. The protocol commit is main's latest docs/v2 commit.
# S6-auto scores, when collected: S6_SCORES_<exp>=<scores json>. Ladder: LADDER_SHA256=<sha of v2_ladder.json>.
# Usage (heavy; sandbox off, inside the eval budget):
#   bash model/scripts/scoped.sh 24G <cores> bash eval/scripts/run_reports_v2.sh <build v2 dir> <model runs dir> \
#     [SENSITIVITY|primary] [EXP...]
set -euo pipefail
BUILD="${1:?usage: run_reports_v2.sh BUILD_DIR MODEL_RUNS [SENSITIVITY|primary] [EXP...]}"; MR="${2:?}"
SENS="${3:-primary}"; shift 3 || shift $#
EXPS=("$@"); [[ ${#EXPS[@]} -gt 0 ]] || EXPS=(main1909 calib1890 control)
case "$SENS" in primary|strict_coherence|no_omr|arm_C_phase_one_rule) ;; *) echo "unknown sensitivity $SENS" >&2; exit 2;; esac
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RUNS="$ROOT/runs"; EVAL="$ROOT/eval"; F="out/build_v2"; V=v2; SEEDS=(0 1 2 3 4)
WORKERS="${WORKERS:-2}"
PROTO=$(git -C "$ROOT" log -1 --format=%H main -- docs/v2)
IN="$RUNS/v2-report-inputs"; mkdir -p "$IN"
for exp in main1909 calib1890; do
  f="$IN/heldout_train_spans_$exp.json"
  [[ -f "$f" ]] || { git -C "$ROOT" show "main:data/reports/v2/heldout_train_spans_$exp.json" > "$f.tmp"; mv "$f.tmp" "$f"; }
done
SEL="sel-$V"; [[ "$SENS" == arm_C_phase_one_rule ]] && SEL="sel-${V}p1"
# section 3.3 ladder (director 2026-12-01): LADDER_SHA256=<pinned sha> copies main:model/results/v2_ladder.json in
LADDER_ARGS=()
if [[ -n "${LADDER_SHA256:-}" ]]; then
  git -C "$ROOT" show "main:model/results/v2_ladder.json" > "$IN/v2_ladder.json.tmp" && mv "$IN/v2_ladder.json.tmp" "$IN/v2_ladder.json"
  LADDER_ARGS=(--ladder "$IN/v2_ladder.json" --ladder-sha256 "$LADDER_SHA256")
fi
cd "$EVAL"
for exp in "${EXPS[@]}"; do
  [[ "$exp" == control && "$SENS" == arm_C_phase_one_rule ]] && { echo "skip control (no arm C)"; continue; }
  case "$exp" in calib1890) FX="$F/calib1890"; JX="$BUILD/calib1890";; *) FX="$F"; JX="$BUILD";; esac
  for t in "$FX"/features_{train,val,test}.parquet "$JX"/{train,test}.jsonl out/$V/clf_{features,sequence}.joblib; do
    [[ -f "$t" ]] || { echo "missing $t" >&2; exit 1; }
  done
  common=(--build-dir "$BUILD" --protocol-commit "$PROTO" --corpus-features "$FX/features_train.parquet"
          --heldout-features "$FX/features_test.parquet" --floor-features "$FX/features_val.parquet"
          --corpus-jsonl "$JX/train.jsonl" --heldout-jsonl "$JX/test.jsonl" --workers "$WORKERS"
          --classifier "out/$V/clf_features.joblib" --classifier "out/$V/clf_sequence.joblib")
  [[ "$SENS" == primary ]] || common+=(--sensitivity "$SENS")
  [[ ${#LADDER_ARGS[@]} -gt 0 ]] && common+=("${LADDER_ARGS[@]}")
  if [[ "$SENS" == primary && -f "out/$V/clf_features_v142refs.joblib" && -f "out/$V/clf_sequence_v142refs.joblib" ]]; then
    common+=(--classifier-v142-refs "out/$V/clf_features_v142refs.joblib" --classifier-v142-refs "out/$V/clf_sequence_v142refs.joblib")
  fi
  out="$RUNS/report-$V-$exp"; [[ "$SENS" == primary ]] || out="$out-$SENS"
  if [[ -f "$out/report.json" ]]; then echo "skip $out"; continue; fi
  if [[ "$exp" == control ]]; then
    runs=(); for s in "${SEEDS[@]}"; do runs+=("$MR/pools-$V-control-100m-s$s-armA"); done
    args=(--experiment main1909 --index "out/$V/index_main1909.npz" --copy-free-list "$IN/heldout_train_spans_main1909.json")
  else
    runs=(); args=(--experiment "$exp" --index "out/$V/index_$exp.npz" --copy-free-list "$IN/heldout_train_spans_$exp.json"
                   --phase-one-report "results/phase1/$exp/report.json")
    for s in "${SEEDS[@]}"; do
      runs+=("$MR/gen-$V-$exp-A-s$s" "$MR/gen-$V-$exp-B-s$s" "$MR/gen-$V-$exp-B0-s$s" "$RUNS/$SEL-$exp-C-s$s")
      for k in ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random; do
        args+=(--baseline "$k=$RUNS/base-$V-$exp-$k-s$s" --baseline "C:${k}_sel=$RUNS/$SEL-$exp-$k-s$s")
      done
      for k in ckpt10 ckpt30; do
        args+=(--baseline "$k=$MR/gen-$V-$exp-$k-s$s" --baseline "C:${k}_sel=$RUNS/$SEL-$exp-${k}C-s$s")
      done
      for o in 3 4 5; do args+=(--baseline "B:ngram${o}p=$RUNS/base-$V-$exp-ngram${o}p-s$s"); done
      args+=(--baseline "C:heldout_sel=$RUNS/$SEL-$exp-heldout_pool-s$s")
    done
    args+=(--baseline "B:real_continuation=$RUNS/base-$V-$exp-real_continuation")
    if [[ "$exp" == calib1890 ]]; then args+=(--rag-features "$F/features_val.parquet" --rag-features "$F/features_test.parquet"); fi
    sv="S6_SCORES_$exp"; [[ -n "${!sv:-}" ]] && args+=(--s6-scores "${!sv}")
  fi
  t0=$SECONDS
  case "$out" in "$RUNS"/report-v2-*) rm -rf "$out";; *) echo "refusing to clear $out" >&2; exit 1;; esac
  uv run eval report-v2 "${runs[@]}" "${common[@]}" "${args[@]}" --out "$out" > "$out.log" 2>&1 \
    || { echo "FAIL $out (see $out.log)" >&2; exit 1; }
  echo "done $out ($((SECONDS - t0)) s)"
done

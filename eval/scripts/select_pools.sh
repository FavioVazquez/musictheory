#!/usr/bin/env bash
# Arm C selection (PREREGISTRATION.md section 3) on every frozen pool, per experiment and training seed s:
#   model pools  C, ckpt10C, ckpt30C   <MODEL_RUNS>/gen-<V>-<exp>-<pool>-s<s>
#   null pools   ngram3/4/5, shuffle_bars, shuffle_pitches, random, heldout_pool   runs/null-<V>-<exp>-<kind>-s<s>
# each with its NLL file <MODEL_RUNS>/gen-<V>-nll/<exp>-s<s>-[null-]<pool>.jsonl and seed s's val NLL
# (<exp>-s<s>-val.jsonl, same best.pt) -> runs/sel-<V>-<exp>-<pool>-s<s>/ (then `eval freeze` each and commit).
# Resumable: a dir with selection.json is skipped; work goes to <dir>.tmp, then mv.
# Heavy (4 jobs at once): launch with the sandbox off inside the eval budget:
#   bash model/scripts/scoped.sh 32G 4 bash eval/scripts/select_pools.sh v1.4.2 <build dir> <model runs dir>
# v2 (prereg section 4.3: training seeds 0-4; coherence floor and voice bound first, via select-c --v2-filter):
#   SEEDS="0 1 2 3 4" SELECT_JOBS=2 bash model/scripts/scoped.sh 32G 2 bash eval/scripts/select_pools.sh v2 \
#     <build v2 dir> <model runs dir>     (EXPS="main1909" limits the experiments; the reference set is the build's
#     train.jsonl filtered by experiment, as for the frozen numbers: its calib1890 ids equal calib1890/train.jsonl's)
set -euo pipefail
V="${1:?usage: select_pools.sh VERSION BUILD_DIR MODEL_RUNS}"; BUILD="${2:?}"; MR="${3:?}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RUNS="$ROOT/runs"; EVAL="$ROOT/eval"; NLL="$MR/gen-$V-nll"; P="${SELECT_JOBS:-4}"
SEEDS="${SEEDS:-0 1 2}"; EXPS="${EXPS:-main1909 calib1890}"
FILTER=""; [[ "$V" == v2 ]] && FILTER="--v2-filter"  # v2 section 4.3; phase one runs without it
# v2's exploratory sensitivity (section 4.3): RULE=phase_one selects the same frozen pools under the unchanged phase-one
# rule into runs/sel-<V>p1-<exp>-<pool>-s<s>/ (its own selected nulls and heldout_sel); RULE=v2 (default) as above
RULE="${RULE:-v2}"; SEL="sel-$V"
case "$RULE" in v2) ;; phase_one) [[ "$V" == v2 ]] || { echo "RULE=phase_one is a v2 sensitivity" >&2; exit 2; }
  FILTER=""; SEL="sel-${V}p1";; *) echo "RULE must be v2 or phase_one" >&2; exit 2;; esac
mkdir -p "$RUNS/select-logs"
jobs=()
for exp in ${EXPS}; do
  for s in ${SEEDS}; do
    for pool in C ckpt10C ckpt30C; do
      jobs+=("$RUNS/$SEL-$exp-$pool-s$s|$MR/gen-$V-$exp-$pool-s$s|$NLL/$exp-s$s-$pool.jsonl|$NLL/$exp-s$s-val.jsonl|$exp")
    done
    for kind in ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random heldout_pool; do
      jobs+=("$RUNS/$SEL-$exp-$kind-s$s|$RUNS/null-$V-$exp-$kind-s$s|$NLL/$exp-s$s-null-$kind.jsonl|$NLL/$exp-s$s-val.jsonl|$exp")
    done
  done
done

one() {  # one "<out>|<pool>|<nll>|<val nll>|<experiment>"
  local out pool nll val exp
  IFS='|' read -r out pool nll val exp <<< "$1"
  if [[ -f "$out/selection.json" ]]; then echo "skip $out"; return 0; fi
  case "$out" in "$RUNS"/sel-*) rm -rf "$out.tmp";; *) echo "refusing to clear $out" >&2; return 1;; esac
  local t0=$SECONDS
  (cd "$EVAL" && uv run select-c --pool "$pool" --nll "$nll" --val-nll "$val" --train "$BUILD/train.jsonl" \
     --experiment "$exp" $FILTER --out "$out.tmp") > "$RUNS/select-logs/$(basename "$out").log" 2>&1
  [[ -f "$out.tmp/selection.json" ]] || { echo "FAIL $out" >&2; return 1; }
  mv "$out.tmp" "$out"
  echo "done $out ($((SECONDS - t0)) s)"
}
export -f one; export RUNS EVAL BUILD FILTER
printf '%s\n' "${jobs[@]}" | xargs -P "$P" -I{} bash -c 'one "$1"' _ {}
echo "all ${#jobs[@]} selections present"

#!/usr/bin/env bash
# Experiment C baseline and null pools (docs/expc/PREREGISTRATION.md sections 5.2 and 6; frozen on main a208dc7).
# Per training seed s in 0 1 2 (baseline seed 101+s), from c_train only (eval lane's mteval.baselines, read-only):
#   runs/baselines/c1750-<kind>-s<s>/       2,000 pieces: arm A comparators       kind in ngram3 ngram4 ngram5 shuffle_bars
#   runs/null/c1750-null-<kind>-s<s>/   10,000 pieces: arm C selection-aware nulls        shuffle_pitches random
#   runs/null/c1750-null-heldout_pool-s<s>/  c_test as a run dir (one copy per seed; selected per seed as heldout_sel)
# Run names are unique (freeze manifests are named by the run dir basename). ckpt10/ckpt30 pools come from the main runs later. Resumable: a dir with the expected row count is skipped.
# CPU only. Launch scoped with the sandbox off: bash vendor/model/scripts/scoped.sh 16G 4 bash scripts/baselines.sh
set -euo pipefail
EXPC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO="$(cd "$EXPC/.." && pwd)"
BUILD="$EXPC/data/build/c1750-v1/c1750"
RUNS="$EXPC/runs"
P="${JOBS:-4}"
PY="${PY:-python3}"
mkdir -p "$RUNS/baselines" "$RUNS/null" "$RUNS/logs/baselines"
jobs=()
for s in 0 1 2; do
  seed=$((101 + s))
  for kind in ngram3 ngram4 ngram5 shuffle_bars shuffle_pitches random; do
    case $kind in ngram*) args="ngram --order ${kind#ngram}";; *) args="$kind";; esac
    jobs+=("$RUNS/baselines/c1750-$kind-s$s|2000|$args --corpus $BUILD/train.jsonl --experiment c1750 --n 2000 --seed $seed")
    jobs+=("$RUNS/null/c1750-null-$kind-s$s|10000|$args --corpus $BUILD/train.jsonl --experiment c1750 --n 10000 --seed $seed")
  done
  want=$("$PY" -I -c "import json,sys; print(sum(1 for l in open(sys.argv[1]) if l.strip() and json.loads(l).get('abc')))" "$BUILD/test.jsonl")
  jobs+=("$RUNS/null/c1750-null-heldout_pool-s$s|$want|heldout_pool --corpus $BUILD/test.jsonl --experiment c1750 --seed $seed")
done

one() {  # one "<out dir>|<expected rows>|<eval baseline args>"
  local out="${1%%|*}" rest="${1#*|}"; local want="${rest%%|*}" args="${rest#*|}"
  local idx="$out/samples/index.jsonl" have=0
  [[ -f "$idx" ]] && have=$(wc -l < "$idx")
  if [[ "$have" == "$want" ]]; then echo "skip $out ($have)"; return 0; fi
  case "$out" in "$RUNS"/baselines/*|"$RUNS"/null/*) rm -rf "$out" "$out.tmp";; *) echo "refusing to clear $out" >&2; return 1;; esac
  local t0=$SECONDS
  # shellcheck disable=SC2086
  "$PY" -I -c "import sys; sys.path.insert(0, sys.argv[1]); from mteval.cli import main; main(sys.argv[2:])" \
    "$REPO/eval/src" baseline $args --out "$out.tmp" > "$RUNS/logs/baselines/$(basename "$(dirname "$out")")-$(basename "$out").log" 2>&1
  have=$(wc -l < "$out.tmp/samples/index.jsonl")
  [[ "$have" == "$want" ]] || { echo "FAIL $out: $have rows, want $want" >&2; return 1; }
  mv "$out.tmp" "$out"
  echo "done $out ($have rows, $((SECONDS - t0)) s)"
}
export -f one; export RUNS REPO PY
printf '%s\n' "${jobs[@]}" | xargs -P "$P" -I{} bash -c 'one "$1"' _ {}
echo "all ${#jobs[@]} pools present"

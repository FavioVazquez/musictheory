#!/usr/bin/env bash
# Build tokenizer + token streams for one experiment from a verified data build. CPU only: runs in the sandbox.
#   bash model/scripts/build_data.sh data/build/v1 main1909            # scores + text
#   bash model/scripts/build_data.sh data/build/v1 calib1890
#   bash model/scripts/build_data.sh data/build/v1 main1909 scores     # score-only control: no text anywhere
#   bash model/scripts/build_data.sh data/build/v1.4.2 main1909 fulltext  # v2 ladder: every general-text token (no cap),
#       frozen tokenizer copied from runs/data/<version>-<experiment>/tok (TOKENIZER_FROM overrides), checked by sha256
#   TOKENIZER_FROM=model/tokenizers/v2/main1909 bash model/scripts/build_data.sh data/build/v2 main1909 fulltext
#       # v2 data (no text cap, prereg section 2): a committed frozen tokenizer, checked against ../SHA256SUMS and its
#       # tokenizer.meta.json (TOKENIZER_SHA256, when set, must match too)
#   TOKENIZER_FROM=model/tokenizers/v2/main1909 bash model/scripts/build_data.sh data/build/v2 main1909 scores
#       # v2 score-only control (director 2026-11-27): main1909's scores with the frozen main1909 tokenizer, same checks,
#       # no tokenizer trained (without TOKENIZER_FROM, scores trains its own scores-only tokenizer, as phase one)
# Inputs are checked against BUILD/manifest.json (sha256 + size) and recorded in tok/tokenizer.meta.json and meta.json.
# Output: runs/data/<version>-<experiment>[-scores|-fulltext]/{tok/tokenizer.json, meta.json, *.bin}
# Each experiment gets its own tokenizer, trained only on that experiment's training split (never val, never
# reference_post*; the corpus guards refuse records not marked for the experiment).
# Env: VOCAB (16384), AUG_EPOCHS (8 transposed score variants), BLOCK (2048), TOK_MIX (abc=0.5,text=0.5),
#      VAL_FRAC (0.02; used only when the build has no val files: the same hash split is held out of the tokenizer),
#      CAP (general=2e9: max training tokens per text stream, hash-sampled; scores are never capped),
#      THREADS (8: tokenizer threads and transposition processes), OUT_ROOT (runs/data), TOKENIZER_FROM (fulltext),
#      TOKENIZER_ONLY=1 (v2 section 3.1: train and freeze the tokenizer only; the canary scans only the tokenizer's
#      train inputs, never val/test; no streams; prints the tokenizer's sha256). Heavy: run it via build_all.sh (scoped).
set -euo pipefail
# Kernel-enforced host limits (CLAUDE.md "Heavy jobs"): re-run inside a systemd user scope unless already in one
# (build_all.sh starts one scope for all sets). Needs the Bash sandbox off; MT_SCOPED=1 skips (toy runs only).
if [[ -z "${MT_SCOPED:-}" ]]; then
  exec systemd-run --user --scope -q -p MemoryMax="${MEM_MAX:-48G}" -p CPUQuota="$(( ${THREADS:-8} * 100 ))%" \
    nice -n 10 env MT_SCOPED=1 bash "$0" "$@"
fi

BUILD="${1:?usage: build_data.sh BUILD_DIR EXPERIMENT [scores|fulltext]}"
EXP="${2:?usage: build_data.sh BUILD_DIR EXPERIMENT [scores|fulltext]}"
VARIANT="${3:-}"
MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
PY="$MODEL_DIR/.venv/bin/python"
BUILD="$(cd "$BUILD" && pwd)"
VERSION="$(basename "$BUILD")"
# a build may ship an experiment's own subset in BUILD/<experiment>/ (v1.1: calib1890/); use it when present
SRC="$BUILD"
if [[ -f "$BUILD/$EXP/train.jsonl" ]]; then SRC="$BUILD/$EXP"; echo "using $SRC (per-experiment subset)" >&2
elif [[ "$EXP" == calib1890 && -f "$BUILD/manifest.json" ]]; then
  # never derive calib1890 by filtering the shared main1909 files on `experiments` (corpus.OWN_SUBSET refuses it too)
  echo "refusing: $BUILD has no calib1890/ subset; calib1890 must come from BUILD/calib1890/" >&2; exit 1
fi
OUT_ROOT="${OUT_ROOT:-$REPO_DIR/runs/data}"   # tests override
OUT="$OUT_ROOT/$VERSION-$EXP${VARIANT:+-$VARIANT}"
VOCAB="${VOCAB:-16384}"
AUG_EPOCHS="${AUG_EPOCHS:-8}"
BLOCK="${BLOCK:-2048}"
TOK_MIX="${TOK_MIX:-abc=0.5,text=0.5}"
VAL_FRAC="${VAL_FRAC:-0.02}"
if [[ "$VARIANT" == fulltext ]]; then CAP="${CAP-}"; else CAP="${CAP:-general=2e9}"; fi  # fulltext: no train cap
THREADS="${THREADS:-8}"   # tokenizer threads and transposition processes (CLAUDE.md "Heavy jobs": at most 8 cores)
export RAYON_NUM_THREADS="$THREADS" RAYON_RS_NUM_CPUS="$THREADS" OMP_NUM_THREADS="$THREADS"

case "$EXP" in main1909|calib1890|c1750) ;; *) echo "experiment must be main1909, calib1890 or c1750" >&2; exit 2 ;; esac
case "$VARIANT" in ""|scores|fulltext) ;; *) echo "third argument must be empty, 'scores' or 'fulltext'" >&2; exit 2 ;; esac
FROZEN=""  # copy a frozen tokenizer instead of training one: always for fulltext; for scores when TOKENIZER_FROM is set
if [[ "$VARIANT" == fulltext || ( "$VARIANT" == scores && -n "${TOKENIZER_FROM:-}" ) ]]; then FROZEN=1; fi
[[ -z "${TOKENIZER_ONLY:-}" || -z "$FROZEN" ]] || { echo "TOKENIZER_ONLY with $VARIANT: the frozen tokenizer is copied, not trained" >&2; exit 2; }

if [[ -n "$FROZEN" ]]; then
  # same frozen tokenizer as the capped build of this version (never retrained), so only the amount of text differs;
  # checked before anything runs: its sha256 must equal the one that build's meta.json records
  TOK_SRC="${TOKENIZER_FROM:-$OUT_ROOT/$VERSION-$EXP/tok}"
  [[ -f "$TOK_SRC/tokenizer.json" && -f "$TOK_SRC/tokenizer.meta.json" ]] \
    || { echo "missing tokenizer.json or tokenizer.meta.json in $TOK_SRC" >&2; exit 1; }
  got="$(sha256sum "$TOK_SRC/tokenizer.json" | cut -d' ' -f1)"
  if [[ -f "$TOK_SRC/../meta.json" ]]; then  # a prepared data dir's tok/: the sha its meta.json records
    want="$("$PY" -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["tokenizer"]["sha256"])' "$TOK_SRC/../meta.json")"
    src="$TOK_SRC/../meta.json"
  elif [[ -f "$TOK_SRC/../SHA256SUMS" ]]; then  # a committed tokenizer (model/tokenizers/<v>/<exp>/): its SHA256SUMS line
    ( cd "$TOK_SRC/.." && sha256sum --quiet -c SHA256SUMS ) || { echo "$TOK_SRC/../SHA256SUMS does not verify" >&2; exit 1; }
    want="$(awk -v k="$(basename "$TOK_SRC")/tokenizer.json" '$2 == k {print $1}' "$TOK_SRC/../SHA256SUMS")"
    src="$TOK_SRC/../SHA256SUMS"
  else
    echo "no ../meta.json or ../SHA256SUMS next to $TOK_SRC: cannot prove the frozen tokenizer" >&2; exit 1
  fi
  [[ -n "$want" && "$want" == "$got" ]] || { echo "tokenizer sha256 $got != ${want:-nothing} recorded in $src" >&2; exit 1; }
  mwant="$("$PY" -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["sha256"])' "$TOK_SRC/tokenizer.meta.json")"
  [[ "$mwant" == "$got" ]] || { echo "tokenizer sha256 $got != $mwant in $TOK_SRC/tokenizer.meta.json" >&2; exit 1; }
  [[ -z "${TOKENIZER_SHA256:-}" || "$TOKENIZER_SHA256" == "$got" ]] \
    || { echo "tokenizer sha256 $got != TOKENIZER_SHA256 $TOKENIZER_SHA256" >&2; exit 1; }
fi
train_args=(--train "$SRC/train.jsonl")
val_args=()
if [[ -f "$SRC/val.jsonl" ]]; then val_args+=(--val "$SRC/val.jsonl"); fi
tok_inputs=(--input "$SRC/train.jsonl")
mix_args=()
prep_args=()
if [[ "$VARIANT" == scores ]]; then
  mix_args=(--mix abc=1)      # control tokenizer: scores only, even if train.jsonl also holds prose
  prep_args=(--scores-only)   # and no prose stream
fi
if [[ -z "$VARIANT" || "$VARIANT" == fulltext ]]; then
  if [[ -f "$SRC/text_train.jsonl" ]]; then
    train_args+=(--train "$SRC/text_train.jsonl")
    tok_inputs+=(--input "$SRC/text_train.jsonl")
    mix_args=(--mix "$TOK_MIX")
  else
    echo "note: no $SRC/text_train.jsonl; building scores only" >&2
  fi
  if [[ -f "$SRC/text_val.jsonl" ]]; then val_args+=(--val "$SRC/text_val.jsonl"); fi
fi

holdout=()
if [[ ${#val_args[@]} -eq 0 ]]; then holdout=(--exclude-val-frac "$VAL_FRAC"); fi
mkdir -p "$OUT/tok"
# Modern-token and post-cutoff-year canary over every input (parallel; files that scanned clean are marked and skipped later). A file with
# modern text (email, URLs, digitization notes, <DW##>, copyright/stamp years 1910-2029, ...) stops the build here and
# prints its first 20 hits.
canary_inputs=()
if [[ -n "${TOKENIZER_ONLY:-}" ]]; then
  for a in "${tok_inputs[@]}"; do [[ "$a" == --* ]] || canary_inputs+=("$a"); done
else
  for a in "${train_args[@]}" "${val_args[@]}"; do [[ "$a" == --* ]] || canary_inputs+=("$a"); done
fi
echo "canary -> ${canary_inputs[*]}"
"$PY" -I -m mtmodel.modern_canary --workers "$THREADS" --experiment "$EXP" "${canary_inputs[@]}"
if [[ -n "$FROZEN" ]]; then
  cp "$TOK_SRC/tokenizer.json" "$TOK_SRC/tokenizer.meta.json" "$OUT/tok/"
  echo "tokenizer <- $TOK_SRC (sha256 $got, frozen)" | tee "$OUT/tok/tokenizer.log"
else
  echo "tokenizer -> $OUT/tok/tokenizer.json"
  "$PY" -I -m mtmodel.tokenizer "${tok_inputs[@]}" --experiment "$EXP" --vocab-size "$VOCAB" "${mix_args[@]}" "${holdout[@]}" \
    --out "$OUT/tok/tokenizer.json" > "$OUT/tok/tokenizer.log"
fi
if [[ -n "${TOKENIZER_ONLY:-}" ]]; then
  echo "tokenizer only: $(sha256sum "$OUT/tok/tokenizer.json" | cut -d' ' -f1)  $OUT/tok/tokenizer.json"
  exit 0
fi
echo "streams -> $OUT"
"$PY" -I -m mtmodel.prepare "${train_args[@]}" "${val_args[@]}" --experiment "$EXP" \
  --tokenizer "$OUT/tok/tokenizer.json" --block-size "$BLOCK" --augment-epochs "$AUG_EPOCHS" \
  --val-frac "$VAL_FRAC" --cap "$CAP" --workers "$THREADS" "${prep_args[@]}" --out "$OUT"
echo "done: $OUT  (next: leakage-auditor on $OUT/tok/tokenizer.json and $OUT/meta.json before training)"

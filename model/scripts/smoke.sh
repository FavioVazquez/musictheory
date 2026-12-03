#!/usr/bin/env bash
# End-to-end smoke run on the toy ABC fixture: tokenizer -> prepare -> train -> SIGTERM -> resume -> sample.
#   bash model/scripts/smoke.sh prep   # CPU only: runs inside the sandbox
#   bash model/scripts/smoke.sh gpu    # train/resume/sample on the GPU: needs the sandbox off (sees /dev/nvidia*)
# RUN defaults to runs/<today>-smoke at the repo root. About 5 minutes in total. max-steps 15000 so the SIGTERM at 100 s lands mid-run on an empty card.
set -euo pipefail

MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
RUN="${RUN:-$REPO_DIR/runs/$(date +%F)-smoke}"
PY="$MODEL_DIR/.venv/bin/python"
TOY="$MODEL_DIR/fixtures/toy_corpus.jsonl"

case "${1:-}" in
  prep)
    mkdir -p "$RUN"
    "$PY" -m mtmodel.tokenizer --input "$TOY" --experiment main1909 --vocab-size 512 --exclude-val-frac 0.3 \
      --out "$RUN/tok/tokenizer.json" > "$RUN/tokenizer.log"
    "$PY" -m mtmodel.prepare --train "$TOY" --experiment main1909 --tokenizer "$RUN/tok/tokenizer.json" \
      --block-size 128 --val-frac 0.3 --augment-epochs 4 --out "$RUN/data"
    ;;
  gpu)
    nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader
    train=(bash "$MODEL_DIR/scripts/scoped.sh" 32G 4 "$PY" -m mtmodel.train --run "$RUN/train" --data "$RUN/data" --preset 30m --block-size 128
           --micro-batch 16 --grad-accum 1 --max-steps 15000 --warmup-steps 50 --lr 1e-3 --dropout 0.1
           --eval-interval 100 --eval-iters 4 --log-interval 50 --ckpt-interval-min 1 --keep-every 2000
           --mem-budget-gib 20)
    # Phase 1: train, then SIGTERM after 100 s (simulates preemption; the trainer checkpoints and exits).
    rc=0
    timeout -s TERM 100 "${train[@]}" || rc=$?
    echo "phase 1 exit code: $rc (124 = stopped by timeout)"
    [[ -f "$RUN/train/ckpt/latest.pt" ]] || { echo "no checkpoint after phase 1" >&2; exit 1; }
    # Phase 2: the same command resumes from ckpt/latest.pt and finishes.
    timeout 600 "${train[@]}"
    printf '%s\n' '{"prompt_id": "toy-c-major-head", "mode": "abc", "text": "X:1\nM:4/4\nL:1/4\nQ:1/4=100\nK:C\nV:1\n"}' \
      > "$RUN/prompts.jsonl"
    timeout 300 bash "$MODEL_DIR/scripts/scoped.sh" 32G 4 "$PY" -m mtmodel.sample --run "$RUN/train" --checkpoint latest --n 4 \
      --temperature 0.8 --temperature 1.0 --max-new-tokens 300 --arm smoke-toy
    timeout 300 bash "$MODEL_DIR/scripts/scoped.sh" 32G 4 "$PY" -m mtmodel.sample --run "$RUN/train" --checkpoint latest --prompts "$RUN/prompts.jsonl" \
      --n 4 --temperature 1.0 --max-new-tokens 300 --arm smoke-toy
    nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader
    ;;
  *)
    echo "usage: bash $0 prep|gpu" >&2
    exit 2
    ;;
esac

#!/usr/bin/env bash
# v2 re-benchmark, part 2 (director 2026-11-23; SPEED ONLY: no val loss is computed or recorded, checkpoints deleted).
# Part 1 (the micro-batch sweep) is `mt-bench throughput` per size; this runs the rest on the free card, sequentially:
#   torch.compile off, fp32 (TF32) instead of bf16, compile mode max-autotune-no-cudagraphs, N side-by-side processes,
#   and real-data mt-train (v1.4.2 main1909, ladder configs, eval_interval 1e9 so no eval ever runs) for MINUTES each.
#   tmux new -d -s bench-v2 'bash model/scripts/bench_v2.sh runs/bench-v2-2026-11-23 2>&1 | tee -a runs/bench-v2-2026-11-23/part2.log'
# Needs the sandbox off (GPU, systemd-run). Every process is in a systemd scope (32G, 400% CPU, nice 10) and under the
# lane's GPU rule (budget 41 GiB total while the card is ours alone; waits for it, stops after WAIT_MIN minutes).
set -euo pipefail
OUT="$(cd "${1:?usage: bench_v2.sh OUT_DIR}" && pwd)"
MODEL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO_DIR="$(cd "$MODEL_DIR/.." && pwd)"
PY="$MODEL_DIR/.venv/bin/python"
DATA="${DATA:-$REPO_DIR/runs/data/v1.4.2-main1909}"
MINUTES="${MINUTES:-6}"
WAIT_MIN="${WAIT_MIN:-30}"
SCOPE=(systemd-run --user --scope -q -p MemoryMax=32G -p CPUQuota=400% nice -n 10)
cd "$MODEL_DIR"

wait_budget() {  # $1 = GiB needed
  local waited=0
  while (( $("$PY" -m mtmodel.gpu budget) < $1 )); do
    (( waited >= WAIT_MIN )) && { echo "$(date '+%F %T') GPU budget below $1 GiB for $WAIT_MIN min; stopping" >&2; exit 3; }
    sleep 60; waited=$(( waited + 1 ))
  done
}

bench() {  # mt-bench throughput with extra flags; $1 = tag
  local tag=$1; shift
  wait_budget 41
  echo "$(date '+%F %T') bench $tag: $*"
  "${SCOPE[@]}" "$PY" -m mtmodel.bench throughput --out "$OUT/$tag" --steps 30 --warmup 5 --budget 41 "$@" || true
}

bench nocompile --presets 30m --micro-batches 8 --no-compile
bench nocompile --presets 100m --micro-batches 16 --no-compile
bench nocompile --presets 250m --micro-batches 8 --no-compile
bench fp32 --presets 30m --micro-batches 8 --no-bf16
bench fp32 --presets 100m --micro-batches 8 --no-bf16
bench autotune --presets 30m --micro-batches 8 --compile-mode max-autotune-no-cudagraphs
bench autotune --presets 100m --micro-batches 16 --compile-mode max-autotune-no-cudagraphs

for spec in "30m 8 1" "30m 8 2" "30m 8 3" "100m 8 1" "100m 8 2" "100m 8 3" "250m 8 2"; do
  read -r p m n <<< "$spec"
  wait_budget 41
  echo "$(date '+%F %T') parallel $p mb$m x$n"
  "${SCOPE[@]}" "$PY" -m mtmodel.bench parallel --out "$OUT" --preset "$p" --micro "$m" --n "$n" --seconds 120 \
    --budget 41 || true
done

train_speed() {  # $1 = size, $2 = micro, $3 = grad_accum, $4 = run name, $5 = cap GiB
  local run="$OUT/train-$4"
  "${SCOPE[@]}" "$PY" -m mtmodel.train --config "$MODEL_DIR/configs/ladder-$1.json" --run "$run" --data "$DATA" \
    --micro-batch "$2" --grad-accum "$3" --max-steps 10000000 --eval-interval 1000000000 --keep-every 0 \
    --keep-fracs "" --ckpt-interval-min 600 --max-minutes "$MINUTES" --mem-budget-gib "$5" --log-interval 10 \
    > "$run.out" 2>&1 || echo "$(date '+%F %T') train $4 exited $?" >&2
  rm -f "$run/ckpt/latest.pt" "$run/ckpt/best.pt"  # speed only: no checkpoint is kept
}
for spec in "30m 8 16" "100m 16 8" "250m 8 16"; do
  read -r p m g <<< "$spec"
  wait_budget 41
  echo "$(date '+%F %T') real-data mt-train $p mb$m ga$g for $MINUTES min"
  train_speed "$p" "$m" "$g" "$p-mb$m" 41
done
wait_budget 41
echo "$(date '+%F %T') real-data mt-train 2 x 30m side by side for $MINUTES min"
train_speed 30m 8 16 30m-par-a 20 &
train_speed 30m 8 16 30m-par-b 20 &
wait
echo "$(date '+%F %T') bench_v2 part 2 done: $OUT"

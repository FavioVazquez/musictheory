---
name: gpu-job
description: Launch, size, monitor and resume a GPU job (training, inference, benchmarking) on this box's NVIDIA L40S without hurting other processes. Use before running anything that touches CUDA/torch on the GPU, when picking batch size or model size for the memory available, when a run OOMs, or when a run must outlive the session.
---

# GPU jobs on the L40S

The card has 46 GB and is shared: other processes held 16-20 GB on 2026-11-21. Never kill or signal a process you
did not start. The Bash sandbox hides `/dev/nvidia*`, so only the GPU step itself runs with
`dangerouslyDisableSandbox: true` (auto mode's classifier approves it; no owner prompt). Everything else (data prep,
tokenizing, analysis, tests on CPU) stays sandboxed.

## 1. Measure before sizing

```bash
nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv,noheader
nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader
```

Budget (all of our processes together, not per process):
- **v2 allowance (owner, 2026-11-23 ~14:50 UTC: "Approved, use the whole card up to 42 GiB"; for the duration of the
  v2 experiment, handoff/plans/v2-plan.md):** if no foreign process is on the card, our total may be up to
  **42 GiB** of 46 (4 GiB headroom). Several runs may share it, but compute is shared too, so parallel runs each go
  slower. (Replaces the expired weekend allowance of 36 GiB, 2026-11-21 to 2026-11-23 06:00 UTC.)
- **Otherwise, or as soon as any process we did not start appears:** total = min(20 GiB, free - 4 GiB). New
  launches use this; running jobs finish their current checkpoint interval, then resume under the smaller cap.
- If free < 8 GiB, wait or ask the owner; do not squeeze.

## 2. Cap the process in code (first lines after importing torch)

```python
import torch
BUDGET_GIB = 20  # from step 1
total = torch.cuda.get_device_properties(0).total_memory
torch.cuda.set_per_process_memory_fraction(min(1.0, BUDGET_GIB * 2**30 / total), 0)
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True
```

The cap makes our process OOM instead of starving neighbours. On OOM: halve micro-batch and raise gradient
accumulation, enable activation checkpointing, shorten sequence length, then shrink the model, in that order.
Use bf16 autocast; L40S has no fp8 path worth the trouble at this scale.

## 3. Run layout (git-ignored `runs/`)

`runs/<YYYY-MM-DD>-<name>/` holds `config.json` (every hyperparameter + git sha + data manifest hash), `train.log`,
`metrics.jsonl` (one JSON per eval step), `ckpt/` (latest + best, written atomically: save to tmp then rename).
Save a checkpoint at least every 15 minutes and make the script resume from `ckpt/latest` by default, so any
interruption costs minutes, not hours.

## 4. Launch

- Up to the length of this session: Bash with `dangerouslyDisableSandbox: true` and `run_in_background: true`, e.g.
  `uv run python train.py --run runs/2026-11-22-base 2>&1 | tee -a runs/2026-11-22-base/train.log`.
  You are notified when it exits; do not poll. For progress checks, read the last lines of `metrics.jsonl`.
- Longer than the session (hours/days): background commands die with the session. Start it in the owner's Terminal
  panel inside tmux (`mcp__terminal__run_in_terminal`, e.g. `tmux new -d -s base 'cd <repo> && uv run python train.py --run runs/...'`),
  tell the owner the tmux session name, and record it in `handoff/SESSION-STATE.md` (or the lane file).

## 5. Report

State: wall-clock, tokens/s, peak memory (`torch.cuda.max_memory_allocated()`), final and best eval loss, checkpoint
path, and what other processes were using at start and end. A run that crashed or was stopped is reported as such,
with the last 20 log lines.

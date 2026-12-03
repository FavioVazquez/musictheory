#!/usr/bin/env bash
# Director, 2026-11-22: unblock the GPU while the model lane waits on a Terminal-panel approval.
# Runs the model lane's own tested scripts unchanged: corrected 30M rung (Prereg Amendment 4/5), size choice
# (Amendments 1/3), then the pre-registered main runs at the chosen size. Safe to re-run: every step resumes or skips
# finished work.
set -euo pipefail
cd "$(dirname "$0")/.."
LOG=runs/director-chain-2026-11-22.log
echo "$(date '+%F %T') chain start" | tee -a "$LOG"
PREFIX=2026-11-22-fix bash model/scripts/ladder.sh main1909 v1.4.2 30m 2>&1 | tee -a "$LOG"
python3 -I model/scripts/size_choice.py \
  runs/2026-11-22-fix-v1.4.2-main1909-30m runs/2026-11-22-v1.4.2-main1909-100m runs/2026-11-22-v1.4.2-main1909-250m \
  2>&1 | tee runs/size_choice-v1.4.2.txt | tee -a "$LOG"
chosen=$(grep '^CHOSEN' runs/size_choice-v1.4.2.txt | sed -E 's/.*-([0-9]+m)$/\1/')
case "$chosen" in 30m|100m|250m) ;; *) echo "$(date '+%F %T') no valid size chosen ('$chosen'); stopping" | tee -a "$LOG"; exit 1 ;; esac
echo "$(date '+%F %T') size chosen: $chosen; starting main runs" | tee -a "$LOG"
bash model/scripts/main_runs.sh "$chosen" v1.4.2 2>&1 | tee -a runs/main-runs.log | tee -a "$LOG"
echo "$(date '+%F %T') chain done" | tee -a "$LOG"

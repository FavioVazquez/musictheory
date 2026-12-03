"""Apply Prereg Amendments 1 and 3 (main 26e3a0c and the 00:40 UTC amendment) to finished size-ladder rungs.

    python3 -I model/scripts/size_choice.py runs/2026-11-22-v1.4.2-main1909-{30m,100m,250m}

Amendment 1 (00:30 UTC 2026-11-22, blind to results): per rung, best.pt is the eval with the lowest abc-stream val loss
(the pre-registered checkpoint rule); its abc val BPB on the main1909 val split decides; only val numbers decide (train
loss and wall time are reported, never used).
Amendment 3 (00:40 UTC, before any 100M metric): rungs in increasing size; a larger rung replaces the current pick only
if (pick - larger) / pick >= 0.01 in abc val BPB (exactly 1% means the larger wins); if a middle rung is worse, the
next larger rung is compared with the current pick. Rungs are given smallest first. Pure stdlib (-I).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

MIN_GAIN = 0.01


def rung(run: Path) -> dict:
    rows = [json.loads(line) for line in (run / "metrics.jsonl").read_text().splitlines() if line.strip()]
    evals = [r for r in rows if "val_loss_stream" in r]
    train = [r for r in rows if "train_loss" in r]
    sessions = [json.loads(line) for line in (run / "sessions.jsonl").read_text().splitlines() if line.strip()]
    cfg = json.loads((run / "config.json").read_text())
    if not evals:
        raise SystemExit(f"{run}: no eval rows")
    best = min(evals, key=lambda r: r["val_loss_stream"]["abc"])
    return {"run": str(run), "params": cfg["params"], "max_steps": cfg["max_steps"], "best_step": best["step"],
            "abc_val_loss": best["val_loss_stream"]["abc"], "val_bpb": best["val_bpb"],
            "final_train_loss": train[-1]["train_loss"] if train else None, "last_step": train[-1]["step"] if train else None,
            "status": sessions[-1].get("status"), "wall_s": train[-1].get("elapsed_s") if train else None,
            "data_pin": cfg.get("data_pin", {}).get("route"), "prereg": cfg.get("prereg_checked_in")}


def choose(rungs: list[dict]) -> int:
    pick = 0
    for i in range(1, len(rungs)):
        prev, cur = rungs[pick]["val_bpb"]["abc"], rungs[i]["val_bpb"]["abc"]
        if (prev - cur) / prev >= MIN_GAIN - 1e-12:  # a gain of less than 1% loses; exactly 1% wins
            pick = i
    return pick


def main(argv: list[str]) -> int:
    rungs = [rung(Path(a)) for a in argv]
    for r in rungs:
        b = r["val_bpb"]
        print(f"{Path(r['run']).name}: {r['params'] / 1e6:.1f}M params, status {r['status']}, steps {r['last_step']}/"
              f"{r['max_steps']}, best step {r['best_step']}, abc val BPB {b['abc']:.4f} (loss {r['abc_val_loss']:.4f}), "
              f"music_prose {b.get('music_prose', float('nan')):.4f}, general {b.get('general', float('nan')):.4f} BPB; "
              f"final train loss {r['final_train_loss']:.4f}; wall {r['wall_s'] / 60:.1f} min; data_pin {r['data_pin']}")
    if any(r["status"] != "complete" for r in rungs):
        print("not all rungs are complete: no choice made")
        return 1
    i = choose(rungs)
    print(f"CHOSEN (Amendments 1 and 3): {Path(rungs[i]['run']).name}")
    print(json.dumps({"chosen": rungs[i]["run"], "rungs": rungs}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

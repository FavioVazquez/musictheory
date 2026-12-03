"""Report one v2 ladder rung without choosing anything (v2 pre-registration section 3.3: every rung is reported).

    python3 -I model/scripts/rung_report.py runs/v2ladder-v1.4.2-main1909-fulltext 30m

Prints, for the stable run and each cooldown branch: status, steps, tokens, wall time (training elapsed, all sessions), final train
loss and, for the branches, the best eval by abc-stream val loss with its val BPB per stream. The budget and size
choice is model/scripts/v2_choice.py, run only after the director has seen every rung. Pure stdlib (-I).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def load(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def summary(run: Path) -> dict:
    cfg = json.loads((run / "config.json").read_text())
    rows = load(run / "metrics.jsonl")
    evals = [r for r in rows if "val_loss_stream" in r]
    train = [r for r in rows if "train_loss" in r]
    ends = [r for r in load(run / "sessions.jsonl") if r.get("event") == "end"]
    out = {"run": run.name, "status": ends[-1]["status"] if ends else "running", "max_steps": cfg["max_steps"],
           "step": train[-1]["step"] if train else 0, "tokens": train[-1]["tokens"] if train else 0,
           "wall_h": (train[-1].get("elapsed_s") or 0) / 3600 if train else 0.0,
           "final_train_loss": train[-1]["train_loss"] if train else None,
           "peak_mem_gib": max((e.get("peak_mem_gib", 0) for e in ends), default=0)}
    if evals:
        b = min(evals, key=lambda r: r["val_loss_stream"]["abc"])
        out.update(best_step=b["step"], abc_val_loss=b["val_loss_stream"]["abc"], val_bpb=b["val_bpb"],
                   last_eval_bpb=evals[-1]["val_bpb"], last_eval_step=evals[-1]["step"])
    return out


def main(argv: list[str]) -> int:
    prefix, size = argv[0], argv[1]
    for name in ("stable", "cool0.5x", "cool1x", "cool2x"):
        run = Path(f"{prefix}-{size}-{name}")
        if not (run / "config.json").exists():
            print(f"{run.name}: not started")
            continue
        s = summary(run)
        line = (f"{s['run']}: {s['status']}, step {s['step']}/{s['max_steps']}, {s['tokens'] / 1e9:.3f}B tokens, "
                f"wall {s['wall_h']:.2f} h, final train loss {s['final_train_loss']:.4f}, peak {s['peak_mem_gib']:.1f} GiB")
        if "val_bpb" in s and name != "stable":
            b = s["val_bpb"]
            line += (f"; best step {s['best_step']}: abc {b['abc']:.4f} / music_prose {b.get('music_prose', float('nan')):.4f}"
                     f" / general {b.get('general', float('nan')):.4f} val BPB")
        elif "last_eval_bpb" in s:
            b = s["last_eval_bpb"]
            line += f"; last eval (step {s['last_eval_step']}, constant LR) abc {b['abc']:.4f} val BPB (not a candidate)"
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

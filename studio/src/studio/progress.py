"""Collect training progress from model-lane run directories for the progress page.

Reads ``runs/<run>/config.json`` (model shape, parameter count, max_steps, data mix) and ``metrics.jsonl`` (model lane,
mtmodel/train.py): train rows ``{step, tokens, train_loss, lr_mult, tok_per_s, peak_mem_gib, elapsed_s, epochs}`` and
eval rows ``{step, tokens, val_loss, val_loss_stream: {stream: loss}, val_bpb: {stream: bpb}, select_metric,
best_val}``. Display only: the page draws what the run logged and ranks nothing.
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path


def _rows(path: Path) -> list[dict]:
    out = []
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:  # a line being written right now
            continue
    return out


def _thin(points: list, limit: int = 600) -> list:
    if len(points) <= limit:
        return points
    step = len(points) / limit
    keep = [points[int(i * step)] for i in range(limit)]
    if keep[-1] is not points[-1]:
        keep.append(points[-1])
    return keep


def collect_run(run: Path) -> dict:
    cfg = {}
    if (run / "config.json").exists():
        cfg = json.loads((run / "config.json").read_text())
    rows = _rows(run / "metrics.jsonl")
    train = [[r["step"], r.get("tokens"), round(float(r["train_loss"]), 5)] for r in rows if "train_loss" in r]
    val = [[r["step"], r.get("tokens"), {k: round(float(v), 5) for k, v in (r.get("val_loss_stream") or {}).items()}]
           for r in rows if "val_loss" in r]
    bpb = [[r["step"], r.get("tokens"), {k: round(float(v), 5) for k, v in (r.get("val_bpb") or {}).items()}]
           for r in rows if "val_bpb" in r]
    last_train = next((r for r in reversed(rows) if "train_loss" in r), {})
    last_val = next((r for r in reversed(rows) if "val_loss" in r), {})
    inner = cfg.get("config", {})
    model = cfg.get("model", {})
    mtime = (run / "metrics.jsonl").stat().st_mtime if (run / "metrics.jsonl").exists() else None
    return {
        "name": run.name,
        "preset": inner.get("preset"),
        "params": cfg.get("params"),
        "shape": f"{model.get('n_layer')}L/{model.get('n_embd')}" if model else None,
        "mix": inner.get("mix"),
        "max_steps": cfg.get("max_steps"),
        "tokens_total": cfg.get("tokens_total"),
        "select_metric": cfg.get("select_metric") or last_val.get("select_metric"),
        "step": last_train.get("step") or last_val.get("step") or 0,
        "tokens": last_train.get("tokens") or last_val.get("tokens"),
        "tok_per_s": last_train.get("tok_per_s"),
        "elapsed_s": last_train.get("elapsed_s"),
        "best_val": last_val.get("best_val"),
        "train": _thin(train),
        "val": val,
        "bpb": bpb,
        "updated": dt.datetime.fromtimestamp(mtime, dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC") if mtime else None,
    }


def collect(runs: list[Path]) -> dict:
    found = [collect_run(r) for r in runs if (r / "metrics.jsonl").exists() or (r / "config.json").exists()]
    if not found:
        raise SystemExit("no run with metrics.jsonl or config.json among: " + ", ".join(map(str, runs)))
    return {"runs": found, "built": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}

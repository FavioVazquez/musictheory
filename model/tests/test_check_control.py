"""check_control.py (director 2026-11-27): a score-only control at --mix abc=1 passes when it is the recipe's schedule
at the main runs' score tokens, and fails on a changed setting, a text mix or a wrong length."""

import dataclasses
import json
import subprocess
import sys
from pathlib import Path

from mtmodel.train import TrainConfig, budget_plan, lr_mult

CHECK = Path(__file__).parents[1] / "scripts" / "check_control.py"
CFG = {k: v for k, v in json.loads((Path(__file__).parents[1] / "configs" / "v2-100m.json").read_text()).items()
       if not k.startswith("_")}
N, TPS = 97_538_304, 262_144


def write(d: Path, cfg: dict, abc_w: float, mix: dict, streams: list[str], rows: int = 0, lr_bump: float = 0.0):
    names = {f.name for f in dataclasses.fields(TrainConfig)}
    t = TrainConfig(**{k: v for k, v in cfg.items() if k in names})
    plan = budget_plan(t, N, TPS, abc_w)
    t.max_steps, t.warmup_steps = plan["max_steps"], plan["warmup_steps"]
    d.mkdir(parents=True)
    (d / "config.json").write_text(json.dumps({
        "config": cfg, "budget_plan": plan, "max_steps": plan["max_steps"], "warmup_steps": plan["warmup_steps"],
        "mix_effective": mix, "data_meta": {"streams": {s: {} for s in streams}, "scores_only": streams == ["abc"]}}))
    lines = [{"step": s, "tokens": s * TPS, "lr_mult": lr_mult(s - 1, t) + lr_bump} for s in range(10, rows + 1, 10)]
    if rows:
        lines.append({"step": 250, "val_loss_stream": {"abc": 1.0}})
    (d / "metrics.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines))
    return plan


def ladder(tmp: Path):
    write(tmp / "lad-100m-stable", {**CFG, "branch_mults": "0.5,1,2"}, 0.3, {}, [])
    write(tmp / "lad-100m-cool1x", CFG, 0.3, {}, [])


def check(run: Path, tmp: Path):
    return subprocess.run([sys.executable, "-I", str(CHECK), str(run), str(tmp / "lad")], capture_output=True, text=True)


def test_control_passes(tmp_path):
    ladder(tmp_path)
    plan = write(tmp_path / "ctl", {**CFG, "mix": "abc=1", "seed": 0}, 1.0, {"abc": 1.0}, ["abc"], rows=400)
    r = check(tmp_path / "ctl", tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "CONTROL-RUN CHECK PASS" in r.stdout and plan["max_steps"] == 2232 and plan["warmup_steps"] == 45


def test_control_fails(tmp_path):
    ladder(tmp_path)
    write(tmp_path / "lr", {**CFG, "mix": "abc=1", "lr": 0.001}, 1.0, {"abc": 1.0}, ["abc"], rows=100)
    assert "FAIL config lr" in check(tmp_path / "lr", tmp_path).stdout
    write(tmp_path / "mix", CFG, 0.3, {"abc": 0.3, "general": 0.7}, ["abc", "general"], rows=100)
    out = check(tmp_path / "mix", tmp_path).stdout
    assert "FAIL mix abc only" in out and "FAIL scores-only data" in out and "FAIL plan abc_weight 1" in out
    write(tmp_path / "len", {**CFG, "mix": "abc=1", "budget_tpp": 40}, 1.0, {"abc": 1.0}, ["abc"], rows=100)
    assert "FAIL score tokens of the run" in check(tmp_path / "len", tmp_path).stdout
    write(tmp_path / "sched", {**CFG, "mix": "abc=1"}, 1.0, {"abc": 1.0}, ["abc"], rows=100, lr_bump=0.01)
    assert "FAIL logged lr_mult vs schedule" in check(tmp_path / "sched", tmp_path).stdout

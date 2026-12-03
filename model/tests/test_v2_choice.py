import importlib.util
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
spec = importlib.util.spec_from_file_location("v2_choice", Path(__file__).parents[1] / "scripts" / "v2_choice.py")
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)

PARAMS = {"30m": 33.6e6, "100m": 97.5e6, "250m": 243.3e6, "500m": 492.9e6}


def fake(root: Path, size: str, mult: float, bpbs: list[float], status="complete") -> Path:
    d = root / f"v2ladder-{size}-cool{mult:g}x"
    d.mkdir(parents=True)
    rows = [{"step": 0, "train_loss": 2.0, "elapsed_s": 60}] + [
        {"step": i * 10, "val_loss_stream": {"abc": b * 0.7}, "val_bpb": {"abc": b}} for i, b in enumerate(bpbs)]
    (d / "metrics.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    (d / "sessions.jsonl").write_text(json.dumps({"event": "end", "status": status}) + "\n")
    (d / "config.json").write_text(json.dumps({
        "params": PARAMS[size], "max_steps": 100, "tokens_total": int(mult * 20 * PARAMS[size]),
        "config": {"preset": size, "budget_mult": mult, "budget_tpp": 20, "init_from": "x/ckpt/step_1.pt"},
        "init_from": {"path": "x/ckpt/step_1.pt"}}))
    return d


def test_budget_and_size_choice(tmp_path, capsys):
    runs = [fake(tmp_path, "30m", 0.5, [1.0, 0.80]), fake(tmp_path, "30m", 1, [0.9, 0.795]),  # 0.6%: stays 0.5x
            fake(tmp_path, "30m", 2, [0.9, 0.79]),  # 1.25% over the 0.5x pick: 2x wins
            fake(tmp_path, "100m", 0.5, [0.75]), fake(tmp_path, "100m", 1, [0.74]), fake(tmp_path, "100m", 2, [0.72]),
            fake(tmp_path, "250m", 0.5, [0.719]), fake(tmp_path, "250m", 1, [0.716]), fake(tmp_path, "250m", 2, [0.715])]
    res = vc.decide([vc.branch(r) for r in runs])
    assert res["per_size"]["30m"]["pick"]["mult"] == 2.0
    assert res["per_size"]["100m"]["pick"]["mult"] == 2.0  # 0.75 -> 0.74 (1.33%) -> 0.72 (2.7%)
    assert res["per_size"]["250m"]["pick"]["mult"] == 0.5  # 0.719 -> 0.716 (0.4%), 0.715 (0.56%)
    assert res["size_pick"]["size"] == "100m"  # 0.79 -> 0.72 wins; 250m 0.719 is 0.14% better than 0.72
    assert res["needs_500m"] is False
    assert vc.main([str(r) for r in runs]) == 0
    assert "CHOSEN RECIPE (v2 plan section 2): 100m at 2x" in capsys.readouterr().out


def test_500m_trigger_and_incomplete(tmp_path):
    runs = [fake(tmp_path, "100m", 1, [0.75]), fake(tmp_path, "250m", 1, [0.7425])]  # exactly 1%: 500m runs
    assert vc.decide([vc.branch(r) for r in runs])["needs_500m"] is True
    late = fake(tmp_path, "30m", 1, [0.8], status="interrupted")
    res = vc.decide([vc.branch(late)])
    assert res["size_pick"] is None and res["per_size"]["30m"]["incomplete"]


def test_refuses_non_branch_and_duplicates(tmp_path):
    d = fake(tmp_path, "30m", 1, [0.8])
    cfg = json.loads((d / "config.json").read_text())
    cfg["config"]["init_from"] = ""
    (d / "config.json").write_text(json.dumps(cfg))
    with pytest.raises(SystemExit, match="not a cooldown branch"):
        vc.branch(d)
    a, b = fake(tmp_path / "a", "30m", 1, [0.8]), fake(tmp_path / "b", "30m", 1, [0.7])
    with pytest.raises(SystemExit, match="same budget multiple"):
        vc.decide([vc.branch(a), vc.branch(b)])

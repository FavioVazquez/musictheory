import json
import re
from pathlib import Path

import pytest

# training configs only: arme-*.json are arm E loop configs (mtmodel.arme LoopConfig), checked by test_arme
CONFIGS = sorted(p for p in (Path(__file__).parents[1] / "configs").glob("*.json") if not p.name.startswith("arme-"))


@pytest.mark.parametrize("path", CONFIGS, ids=lambda p: p.name)
def test_tokens_per_step_matches_comment(path):
    # Prereg Amendment 4: ladder-30m.json said 262,144 tokens/step but ran 8 x 32 x 2048 = 524,288
    c = json.loads(path.read_text())
    stated = re.findall(r"([\d,]+) tokens/step", c.get("_comment", ""))
    assert stated, f"{path.name}: _comment must state its tokens/step"
    actual = c["micro_batch"] * c["grad_accum"] * c.get("block_size", 2048)
    assert all(int(s.replace(",", "")) == actual for s in stated), (path.name, stated, actual)


def test_ladder_rungs_share_tokens_per_step():
    n = {p.name: (lambda c: c["micro_batch"] * c["grad_accum"] * c.get("block_size", 2048))(json.loads(p.read_text()))
         for p in CONFIGS if p.name.startswith("ladder-")}
    assert len(set(n.values())) == 1, n


V2 = [p for p in CONFIGS if p.name.startswith("v2-")]


@pytest.mark.parametrize("path", V2, ids=lambda p: p.name)
def test_v2_configs_are_budget_mode_under_the_v2_freeze(path):
    from dataclasses import fields

    from mtmodel.train import TrainConfig
    c = {k: v for k, v in json.loads(path.read_text()).items() if not k.startswith("_")}
    assert set(c) <= {f.name for f in fields(TrainConfig)}
    assert c["budget_tpp"] == 20 and c["prereg_dir"] == "docs/v2" and c["seed"] == 1337
    assert not {"epochs", "max_steps", "warmup_steps", "warmup_frac"} & set(c)  # the budget sets length and warmup
    assert c["micro_batch"] * c["grad_accum"] * c["block_size"] == 262_144


def test_v2_sizes_complete():
    assert sorted(p.name for p in V2) == ["v2-100m.json", "v2-250m.json", "v2-30m.json", "v2-500m.json"]

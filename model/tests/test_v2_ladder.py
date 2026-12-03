import json
import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "scripts" / "v2_ladder.sh"
VENV_PY = Path(__file__).parents[1] / ".venv" / "bin" / "python"


@pytest.mark.skipif(not VENV_PY.exists(), reason="v2_ladder.sh runs model/.venv/bin/python (uv sync in model/ makes it)")
def test_v2_ladder_stable_then_branches_smallest_first(tmp_path):
    data = tmp_path / "data" / "v9-main1909-fulltext"
    data.mkdir(parents=True)
    (data / "meta.json").write_text("{}")
    env = {**os.environ, "DRY_RUN": "1", "RUNS_ROOT": str(tmp_path / "runs")}
    out = subprocess.run(["bash", str(SCRIPT), "30m", str(data)], capture_output=True, text=True, env=env,
                         check=True).stdout
    lines = [l for l in out.splitlines() if l.startswith("DRY_RUN")]
    assert "/v2ladder-v9-main1909-fulltext-30m-stable " in lines[0] and "--branch-mults 0.5,1,2" in lines[0]
    assert "--seed 1337" in lines[0] and "configs/v2-30m.json" in lines[0]
    assert "follow its config.json" in lines[1]
    stable = tmp_path / "runs" / "v2ladder-v9-main1909-fulltext-30m-stable"
    stable.mkdir(parents=True)
    (stable / "config.json").write_text(json.dumps({"branches": [
        {"mult": 2.0, "branch_step": 4102}, {"mult": 0.5, "branch_step": 1025}, {"mult": 1.0, "branch_step": 2051}]}))
    (stable / "sessions.jsonl").write_text('{"status": "complete"}\n')
    out = subprocess.run(["bash", str(SCRIPT), "30m", str(data)], capture_output=True, text=True, env=env,
                         check=True).stdout
    assert "already complete" in out
    lines = [l for l in out.splitlines() if l.startswith("DRY_RUN")]
    assert [l.split("--budget-mult ")[1].split()[0] for l in lines] == ["0.5", "1", "2"]
    assert lines[0].endswith(f"--init-from {stable}/ckpt/step_0001025.pt")
    assert "/v2ladder-v9-main1909-fulltext-30m-cool0.5x " in lines[0]
    r = subprocess.run(["bash", str(SCRIPT), "70m", str(data)], capture_output=True, text=True, env=env)
    assert r.returncode != 0 and "unknown size" in r.stderr

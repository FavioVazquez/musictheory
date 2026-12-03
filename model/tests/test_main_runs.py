import os
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "main_runs.sh"


def test_main_runs_order_seeds_and_control_mix(tmp_path):
    for d in ("v9-main1909", "v9-calib1890", "v9-main1909-scores"):
        (tmp_path / "data" / d).mkdir(parents=True)
        (tmp_path / "data" / d / "meta.json").write_text("{}")
    env = {**os.environ, "DRY_RUN": "1", "DATA_ROOT": str(tmp_path / "data"), "RUNS_ROOT": str(tmp_path / "runs")}
    out = subprocess.run(["bash", str(SCRIPT), "100m", "v9"], capture_output=True, text=True, env=env, check=True).stdout
    lines = [l for l in out.splitlines() if l.startswith("DRY_RUN")]
    want = [(e, s) for s in (0, 1, 2, 3, 4) for e in ("main1909", "calib1890", "main1909-scores")]  # interleaved
    assert len(lines) == 15  # v2 plan: seeds 0-4
    for line, (exp, seed) in zip(lines, want):
        assert f"--seed {seed}" in line and line.count("--seed") == 1  # explicit, never the config default (1337)
        assert f"/main-v9-{exp}-100m-s{seed} " in line and f"/data/v9-{exp} " in line
        assert line.endswith("--mix abc=1") == (exp == "main1909-scores")
        assert "configs/ladder-100m.json" in line
    # a finished run is passed over
    done = tmp_path / "runs" / "main-v9-main1909-100m-s0"
    done.mkdir(parents=True)
    (done / "sessions.jsonl").write_text('{"status": "complete"}\n')
    out = subprocess.run(["bash", str(SCRIPT), "100m", "v9", "main1909:0", "control:2"], capture_output=True, text=True,
                         env=env, check=True).stdout
    assert "already complete" in out and sum(l.startswith("DRY_RUN") for l in out.splitlines()) == 1


def _data(tmp_path, names):
    for d in names:
        (tmp_path / "data" / d).mkdir(parents=True, exist_ok=True)
        (tmp_path / "data" / d / "meta.json").write_text("{}")
    return {**os.environ, "DRY_RUN": "1", "DATA_ROOT": str(tmp_path / "data"), "RUNS_ROOT": str(tmp_path / "runs")}


def test_main_runs_seeds_env_and_v2_recipe(tmp_path):
    env = _data(tmp_path, ("v9-main1909", "v9-calib1890", "v9-main1909-scores", "v9-main1909-fulltext",
                           "v9-calib1890-fulltext"))
    out = subprocess.run(["bash", str(SCRIPT), "30m", "v9"], capture_output=True, text=True,
                         env={**env, "SEEDS": "3 4"}, check=True).stdout
    lines = [l for l in out.splitlines() if l.startswith("DRY_RUN")]
    assert len(lines) == 6 and "--seed 3" in lines[0] and "--seed 4" in lines[-1]
    cfg = tmp_path / "v2-30m.json"
    cfg.write_text("{}")
    r = subprocess.run(["bash", str(SCRIPT), "30m", "v9"], capture_output=True, text=True, env={**env, "CONFIG": str(cfg)})
    assert r.returncode == 2 and "CONFIG needs TAG" in r.stderr
    out = subprocess.run(["bash", str(SCRIPT), "30m", "v9", "main1909:0", "control:1"], capture_output=True, text=True,
                         env={**env, "CONFIG": str(cfg), "TAG": "v2r", "VARIANT": "fulltext"}, check=True).stdout
    lines = [l for l in out.splitlines() if l.startswith("DRY_RUN")]
    assert f"--config {cfg} " in lines[0] and "/main-v9-main1909-30m-v2r-s0 " in lines[0]
    assert "/data/v9-main1909-fulltext " in lines[0]
    assert "/main-v9-main1909-scores-30m-v2r-s1 " in lines[1] and "/data/v9-main1909-scores " in lines[1]
    r = subprocess.run(["bash", str(SCRIPT), "500m", "v9", "main1909:0"], capture_output=True, text=True, env=env)
    assert r.returncode != 0 and "NEED_GIB_OVERRIDE" in r.stderr
    out = subprocess.run(["bash", str(SCRIPT), "500m", "v9", "main1909:0"], capture_output=True, text=True,
                         env={**env, "NEED_GIB_OVERRIDE": "30", "CONFIG": str(cfg), "TAG": "v2r"}, check=True).stdout
    assert "main-v9-main1909-500m-v2r-s0" in out

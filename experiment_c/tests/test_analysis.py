"""Guards of src/expc/analysis.py (fast; the full pipeline was dev-tested on baseline-derived pools)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def test_refuses_dev_knob_without_dev(tmp_path):
    plan = tmp_path / "p.json"
    plan.write_text(json.dumps({"arms": {}, "baselines": {}}))
    r = subprocess.run([sys.executable, "-I", str(ROOT / "src/expc/analysis.py"), "--plan", str(plan), "--out",
                        str(tmp_path / "o")], capture_output=True, text=True,
                       env={"EXPC_DEV_MIN_BASELINE_N": "10", "PATH": "/usr/bin:/bin"})
    assert r.returncode != 0 and "for --dev code tests only" in r.stderr


def test_refuses_unfrozen_run(tmp_path):
    from expc import analysis
    run = tmp_path / "run" / "samples"
    run.mkdir(parents=True)
    (run / "index.jsonl").write_text(json.dumps({"sample_id": "a", "train_seed": 0}) + "\n")
    (run / "a.abc").write_text("X:1\nM:4/4\nL:1/8\nK:C\nV:1 clef=treble\n[V:1]C D E F G A B c|\n")
    with pytest.raises(SystemExit, match="not frozen"):
        analysis.features_for_run(str(tmp_path / "run"), 1, dev=False)


def test_prereg_sha_checked(tmp_path, monkeypatch):
    from expc import analysis
    fake = tmp_path / "prereg.json"
    fake.write_text("{}")
    monkeypatch.setattr(analysis, "PREREG", fake)
    with pytest.raises(SystemExit):
        analysis.load_prereg()


def test_targets_and_verdicts_come_from_the_frozen_prereg():
    from expc import analysis
    p = analysis.load_prereg()
    assert len(p["targets"]["retained"]) == 8 and "c_period4" not in p["targets"]["retained"]
    assert p["verdicts"]["all"].startswith("moved toward the 1760-1800 style")


def test_s3c_population_from_amendments_overlay(tmp_path, monkeypatch):
    from expc import analysis
    assert analysis.s3c_population() == "R"
    bad = tmp_path / "amendments.json"
    bad.write_text('{"A2": {"S3c.population": "X"}}')
    monkeypatch.setattr(analysis, "AMENDMENTS", bad)
    with pytest.raises(SystemExit):
        analysis.s3c_population()
    monkeypatch.setattr(analysis, "AMENDMENTS", tmp_path / "missing.json")
    with pytest.raises(SystemExit):
        analysis.s3c_population()


@pytest.mark.parametrize("name", ["PREREGISTRATION.md", "prereg.json", "amendments.json"])
def test_lane_protocol_files_equal_main(name):
    """The lane's protocol files are byte-identical to the frozen ones on main:docs/expc/ (Amendment 2, af9e4d6)."""
    main = subprocess.run(["git", "-C", str(ROOT), "show", f"main:docs/expc/{name}"], capture_output=True, check=True)
    assert main.stdout == (ROOT / name).read_bytes()


def test_analysis_checks_overlay_against_main():
    from expc import analysis
    assert analysis.main_amendments_match()

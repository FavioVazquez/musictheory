"""The vendored trainer's data gates for experiment c1750 (experiment_c/vendor/model, patched; see PROVENANCE.md)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vendor" / "model" / "src"))

from mtmodel import corpus  # noqa: E402

BUILD = ROOT / "data" / "build" / "c1750-v1"
ABC = "X:1\nM:4/4\nL:1/8\nK:C\nV:1 clef=treble\n[V:1]C D E F G A B c|\n"


def rec(year, pub=None, exp="c1750"):
    return {"id": "t", "abc": ABC, "experiments": [exp], "year": year, "first_pub_year": pub}


def test_c1750_cutoff_registered():
    assert corpus.CUTOFFS["c1750"] == 1750
    assert "c1750" in corpus.OWN_SUBSET and "c1750" in corpus.LATEST_DATE_GATE


def test_c1750_gate_uses_the_later_date():
    corpus.check_record(rec(1740), "c1750", "t")
    corpus.check_record(rec(1740, 1750), "c1750", "t")
    with pytest.raises(corpus.LeakageError):
        corpus.check_record(rec(1740, 1765), "c1750", "t")  # composed 1740, first printed 1765: not available by 1750
    with pytest.raises(corpus.LeakageError):
        corpus.check_record(rec(1751), "c1750", "t")


def test_model_lane_experiments_keep_their_original_gate():
    corpus.check_record(rec(1900, 1912, "main1909"), "main1909", "t")  # unchanged: earliest date, as at 5e95ac4


def test_record_must_be_marked_for_c1750():
    with pytest.raises(corpus.LeakageError):
        corpus.check_record(rec(1740, None, "main1909"), "c1750", "t")


def test_targets_and_shared_files_refused():
    with pytest.raises(corpus.LeakageError):
        corpus.check_path(BUILD / "eval_only" / "target_1760_1800.jsonl")
    with pytest.raises(corpus.LeakageError):
        corpus.check_experiment_source("/x/data/build/v1.4.2/train.jsonl", "c1750")
    corpus.check_experiment_source(BUILD / "c1750" / "train.jsonl", "c1750")


@pytest.mark.skipif(not (BUILD / "c1750" / "train.jsonl").exists(), reason="derived build not written")
def test_every_derived_record_passes_the_gate_and_the_manifest():
    for split in ("train", "val", "test"):
        p = BUILD / "c1750" / f"{split}.jsonl"
        r = corpus.input_record(p, require_manifest=True)
        assert r["manifest_key"] == f"c1750/{split}.jsonl"
        for line in open(p):
            corpus.check_record(json.loads(line), "c1750", split)


def test_c1750_input_outside_data_build_refused(tmp_path):
    with pytest.raises(corpus.LeakageError):
        corpus.check_experiment_source(tmp_path / "train.jsonl", "c1750")  # audit draft-3 N1


def _git(repo, *args):
    import subprocess
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                   env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t", "HOME": str(repo), "PATH": "/usr/bin:/bin"})


def test_expc_freeze_gate_fails_closed_and_counts_only_main(tmp_path):
    from mtmodel.train import check_prereg_frozen

    # no data/build input at all -> refuse (audit draft-3 N1)
    with pytest.raises(SystemExit):
        check_prereg_frozen({"inputs": {"train": [{"path": str(tmp_path / "x.jsonl")}]}}, prereg_dir="docs/expc")

    repo = tmp_path / "repo"
    (repo / "exp" / "data" / "build" / "v" / "c1750").mkdir(parents=True)
    inp = repo / "exp" / "data" / "build" / "v" / "c1750" / "train.jsonl"
    inp.write_text("{}\n")
    _git(repo, "init", "-q", "-b", "main")
    (repo / "README").write_text("x\n")
    _git(repo, "add", "README")
    _git(repo, "commit", "-q", "-m", "init")
    meta = {"inputs": {"train": [{"path": str(inp)}]}}
    # a lane-local docs/expc next to the build root, even committed, does not count (audit draft-3 N2)
    (repo / "exp" / "docs" / "expc").mkdir(parents=True)
    for f in ("prereg.json", "PREREGISTRATION.md"):
        (repo / "exp" / "docs" / "expc" / f).write_text("{}\n")
    _git(repo, "add", "exp/docs")
    _git(repo, "commit", "-q", "-m", "lane copy")
    with pytest.raises(SystemExit):
        check_prereg_frozen(meta, prereg_dir="docs/expc")
    # frozen on main at the repo root -> accepted
    (repo / "docs" / "expc").mkdir(parents=True)
    for f in ("prereg.json", "PREREGISTRATION.md"):
        (repo / "docs" / "expc" / f).write_text("{}\n")
    _git(repo, "add", "docs")
    _git(repo, "commit", "-q", "-m", "freeze")
    assert check_prereg_frozen(meta, prereg_dir="docs/expc")


def test_no_lane_local_docs_expc():
    assert not (ROOT / "docs").exists()  # the freeze lives only on main:docs/expc/ (audit draft-3 N2)


def test_canary_cli_accepts_c1750_with_its_cutoff(tmp_path, monkeypatch):
    from mtmodel import modern_canary

    monkeypatch.setenv("MTMODEL_CANARY_CACHE", str(tmp_path / ".canary"))
    f = tmp_path / "data" / "build" / "v" / "c1750" / "x.jsonl"
    f.parent.mkdir(parents=True)
    # the canary's year pattern covers 1800-2029 only (PROVENANCE.md); an 1850 imprint is refused under c1750,
    # allowed under main1909, so the c1750 cutoff is the one applied
    f.write_text(json.dumps({"id": "a", "text": "Printed at Leipzig in the year 1850.", "experiments": ["c1750"]}) + "\n")
    with pytest.raises(SystemExit) as e:
        modern_canary.main([str(f), "--workers", "1", "--experiment", "c1750"])
    assert e.value.code == 1
    assert not modern_canary.year_hits("Printed at Leipzig in the year 1850.", 1909)

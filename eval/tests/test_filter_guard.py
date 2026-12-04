"""mtcoh.filter_guard and mtcoh.mecha_filter_arm: both filter modes refuse any uncommitted, untracked or ignored file
under the filter's trees (model lane's M4 audit, director 2026-12-04). Run on a throwaway git repo."""

import subprocess

import pytest

from mtcoh import filter_guard as fg
from mtcoh import mecha_filter as mf
from mtcoh import mecha_filter_arm as arm
from mtcoh import mecha_filter_b as mfb


def _git(repo, *a):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a], check=True,
                   capture_output=True)


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    for rel, text in (("eval/src/mtcoh/mecha_filter.py", "x = 1\n"), ("eval/v3/stage1/floors_selection.json", "{}\n"),
                      ("experiment_c/src/expc/coherence.py", "y = 1\n"), ("experiment_c/prereg.json", "{}\n"),
                      ("docs/notes.md", "n\n"), (".gitignore", "__pycache__/\n*.pyc\nlocal_*.py\n")):
        p = r / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    _git(r, "init", "-q")
    _git(r, "add", ".")
    _git(r, "commit", "-q", "-m", "base")
    return r


def test_clean_repo_passes_and_bytecode_and_outside_files_do_not_count(repo):
    fg.require_clean_trees(repo)
    (repo / "eval/src/mtcoh/__pycache__").mkdir()
    (repo / "eval/src/mtcoh/__pycache__/mecha_filter.cpython-312.pyc").write_bytes(b"\0")
    (repo / "docs/scratch.md").write_text("outside the trees\n")
    fg.require_clean_trees(repo)


@pytest.mark.parametrize("change", ["untracked_py", "modified", "staged", "deleted", "ignored_py", "untracked_json",
                                    "prereg", "expc"])
def test_any_change_under_the_trees_refuses(repo, change):
    if change == "untracked_py":  # the audit's case: a .py dropped into eval/src/mtcoh
        (repo / "eval/src/mtcoh/planted.py").write_text("import os\n")
    elif change == "modified":
        (repo / "eval/src/mtcoh/mecha_filter.py").write_text("x = 2\n")
    elif change == "staged":
        (repo / "eval/src/mtcoh/mecha_filter.py").write_text("x = 3\n")
        _git(repo, "add", "eval/src/mtcoh/mecha_filter.py")
    elif change == "deleted":
        (repo / "eval/src/mtcoh/mecha_filter.py").unlink()
    elif change == "ignored_py":  # git-ignored, so a plain `git status` would not show it
        (repo / "eval/src/mtcoh/local_hook.py").write_text("import os\n")
    elif change == "untracked_json":
        (repo / "eval/v3/stage1/extra.json").write_text("{}\n")
    elif change == "prereg":
        (repo / "experiment_c/prereg.json").write_text('{"a": 1}\n')
    else:
        (repo / "experiment_c/src/expc/planted.py").write_text("z = 1\n")
    with pytest.raises(mf.Refused, match="not clean"):
        fg.require_clean_trees(repo)


def test_outside_a_git_checkout_refuses(tmp_path):
    with pytest.raises(mf.Refused, match="git"):
        fg.require_clean_trees(tmp_path)


def test_arm_entry_guards_filter_then_runs_mecha_filter_main(monkeypatch):
    calls = []
    monkeypatch.setattr(mf, "main", lambda argv: calls.append(argv) or 0)

    def dirty():
        raise mf.Refused("the filter's trees are not clean")
    monkeypatch.setattr(arm, "require_clean_trees", dirty)
    with pytest.raises(mf.Refused, match="not clean"):
        arm.main(["filter", "--round-dir", "R"])
    assert calls == []
    assert arm.main(["pool-sha", "--pool", "P"]) == 0 and calls == [["pool-sha", "--pool", "P"]]  # not a filter run
    monkeypatch.setattr(arm, "require_clean_trees", lambda: None)
    assert arm.main(["filter", "--round-dir", "R"]) == 0 and calls[-1] == ["filter", "--round-dir", "R"]


def test_b_mode_calls_the_guard_when_checking_commits(monkeypatch, tmp_path):
    monkeypatch.setattr(mf, "committed", lambda paths: "head")

    def dirty():
        raise mf.Refused("the filter's trees are not clean")
    monkeypatch.setattr(mfb, "require_clean_trees", dirty)
    (tmp_path / "inputs.json").write_text("{}")
    with pytest.raises(mf.Refused, match="not clean"):
        mfb.run_filter_b(str(tmp_path), str(tmp_path), str(tmp_path), 0, str(tmp_path / "s.json"), check_commit=True)

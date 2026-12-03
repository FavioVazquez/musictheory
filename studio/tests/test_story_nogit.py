"""SM1 (design's gate on 1badd15; director 2026-11-26: the release builds from a git archive): the results story built
from a copy without .git (main's docs/INTENT.md, docs/prereg.json and eval/frozen/ from `git archive`, the studio tree
beside them) shows the question, the ingredient chips and calibration_B. Before, `cli._repo_root` found those files
only through git, and such a copy built a story with every one of them empty."""
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio import site  # noqa: E402


def _git(*a):
    return subprocess.run(["git", "-C", str(ROOT.parent), *a], capture_output=True)  # paths from the repository root


@pytest.mark.skipif(not shutil.which("git"), reason="needs git")
def test_the_story_from_an_archive_copy(tmp_path):
    if _git("rev-parse", "--verify", "-q", "main").returncode:
        pytest.skip("no main ref here")
    missing = [k for k, d in site.STORY_REPORTS.items() if not (d / "report.json").exists()]
    if missing:
        pytest.skip(f"phase-one reports not on this machine: {missing}")
    copy = tmp_path / "copy"
    copy.mkdir()
    tar = tmp_path / "main.tar"
    r = _git("archive", "--format=tar", "-o", str(tar), "main", "docs/INTENT.md", "docs/prereg.json", "eval/frozen")
    assert r.returncode == 0, r.stderr
    with tarfile.open(tar) as t:
        t.extractall(copy, filter="data")
    shutil.copytree(ROOT / "src", copy / "studio" / "src")
    assert not any(p.name == ".git" for p in copy.rglob(".git"))
    out = tmp_path / "story.html"
    args = [sys.executable, "-I", "-c", "import sys; sys.path.insert(0, sys.argv[1]); from studio import cli; sys.exit(cli.main(sys.argv[2:]))",
            str(copy / "studio" / "src"), "story", *[x for k, d in site.STORY_REPORTS.items() for x in ("--report", f"{k}={d}")],
            "--no-audio", "--out", str(out)]
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    r = subprocess.run(args, capture_output=True, text=True, cwd=tmp_path, timeout=600, env=env)
    assert r.returncode == 0, r.stderr[-2000:]
    st = json.loads(out.read_text(encoding="utf-8").split('id="studio-index">')[1].split("</script>")[0])["site"]
    sd = st["story_data"]
    assert site.story_inputs_missing(sd) == []
    assert sd["intent"]["question"] and sd["prereg"]["categories"] and sd["prereg"]["calibration_B"]["targets"]
    assert sd["frozen"]["pools"]
    # design ST2 (011cbe7): no history here, the freeze commits come from the reports
    assert sd["frozen"]["commits_from"] == "reports" and "ca15c7e 2026-11-22" in sd["frozen"]["commits"]

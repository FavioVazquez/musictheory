"""The mechanism filter's clean-tree guard (model lane's M4 audit; director, 2026-12-04).

Both filter modes refuse to run unless every tree the filter depends on is exactly as committed: nothing modified,
staged, deleted or untracked, and nothing git-ignored either, under eval/src, eval/v3/stage1, experiment_c/src and
experiment_c/prereg.json. The one exception is bytecode in __pycache__ directories (git-ignored, and not read by the
model lane's runs, which use `python -I -B -X pycache_prefix=<empty dir>`). mecha_filter.committed() checks only its
listed files and stays as it is: mecha_filter.py is byte-pinned by A7.

  arm mode   python -I -m mtcoh.mecha_filter_arm filter ...   (this guard, then mtcoh.mecha_filter's own main)
  B mode     python -I -m mtcoh.mecha_filter_b filter ...     (calls this guard itself)
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from mtcoh import mecha_filter as mf

TREES = ("eval/src", "eval/v3/stage1", "experiment_c/src", "experiment_c/prereg.json")


def dirty_paths(repo: Path) -> list[str]:
    """Every path under TREES that differs from HEAD, is untracked, or is ignored (outside __pycache__)."""
    r = subprocess.run(["git", "-C", str(repo), "status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignored",
                        "--", *TREES], capture_output=True)
    if r.returncode != 0:
        raise mf.Refused(f"{repo}: git status failed; the filter runs only from a git checkout")
    out = []
    for ent in r.stdout.decode("utf-8", "surrogateescape").split("\0"):
        if not ent:
            continue
        code, path = ent[:2], ent[3:]
        if code == "!!" and "__pycache__" in Path(path).parts:
            continue
        out.append(f"{code} {path}")
    return out


def require_clean_trees(repo: Path | None = None) -> None:
    repo = Path(repo or mf._REPO)
    bad = dirty_paths(repo)
    if bad:
        raise mf.Refused(f"the filter's trees are not clean ({len(bad)} paths, e.g. {bad[:3]}): the filter runs only "
                         f"from a committed tree; {', '.join(TREES)} must hold no change, untracked or ignored file")

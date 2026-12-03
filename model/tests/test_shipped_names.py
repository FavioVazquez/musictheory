"""No shipped model file names a lane worktree or this machine (director 2026-11-30: main is what the public export
is built from). Every git-tracked file under model/ is read; the words are built from parts so this file passes too."""

import subprocess
from pathlib import Path

MODEL = Path(__file__).resolve().parents[1]
WORDS = ("work" + "trees", "lane" + "-", "busy" + "-brattain", "/ho" + "me/")


def test_no_shipped_model_file_names_a_worktree_or_this_machine():
    files = subprocess.run(["git", "-C", str(MODEL), "ls-files", "-z", "."], capture_output=True, text=True,
                           check=True).stdout.split("\0")
    assert len([f for f in files if f]) > 50
    hits = []
    for f in filter(None, files):
        p = MODEL / f
        if not p.is_file():
            continue
        text = p.read_bytes().decode("utf-8", errors="replace")
        for n, line in enumerate(text.splitlines(), 1):
            hits += [f"model/{f}:{n}: {w!r}" for w in WORDS if w in line]
    assert not hits, "\n".join(hits[:40])

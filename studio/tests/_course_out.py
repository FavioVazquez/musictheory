"""Where the course's built chapters are, for the module tests that render on them: $MT_COURSE_OUT if set, else this
checkout's course/out, else the course lane's worktree beside this one (2026-11-29: run without $MT_COURSE_OUT, ten
module tests skipped in silence because a studio worktree has no course/out)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def course_out() -> Path:
    if os.environ.get("MT_COURSE_OUT"):
        return Path(os.environ["MT_COURSE_OUT"])
    for p in (ROOT.parent / "course" / "out", ROOT.parents[1] / "upbeat-mcclintock-aa1753" / "course" / "out"):
        if p.is_dir():
            return p
    return ROOT.parent / "course" / "out"

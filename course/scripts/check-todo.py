"""Q-TODO (director 2026-11-28): no "TODO" mark in a tracked course file. The course's files are published in a public
repo, and a "TODO" reads as unfinished work; a mark is closed with its outcome ("done <date>: ...", "not measured:
<reason>", "known gap: <what>") instead. Failed first on the 2026-11-28 tree (TODO-RENDER marks in five chapters'
claims.md and MEASURE.md and two text.md header comments).

Reads every file `git ls-files` lists under course/ with a text suffix (TEXT below), from the working tree, and reports
every word-boundary, case-sensitive TODO as path:line: text (paths relative to course/). Allowed: this file, the
regex line of scripts/check-process.py (Q-PROCESS matches the word in built pages), the check's own name "Q-TODO",
and build-public.sh's gate message. Usage: check-todo.py   (exit 1 on any finding).
"""
import re
import subprocess
import sys
from pathlib import Path

TEXT = {".md", ".py", ".json", ".js", ".css", ".html", ".tsv", ".txt", ".sh", ".mjs", ".yaml", ".yml"}
MARK = re.compile(r"\bTODO\b")
NAME = re.compile(r"\bQ-TODO\b")   # the check's own name, where the docs and the build name it
SELF = "scripts/check-todo.py"
ALLOW = {   # path (relative to course/): the lines there that may carry the word
    "scripts/check-process.py": re.compile(r"\(\?-i:\\bTODO\\b\)"),
}


def main():
    course = Path(__file__).resolve().parent.parent
    files = subprocess.run(["git", "-C", str(course), "ls-files", "-z", "--", "."], check=True,
                           capture_output=True, text=True).stdout.split("\0")
    found = 0
    for rel in sorted(f for f in files if f):
        p = course / rel
        if rel == SELF or p.suffix.lower() not in TEXT or not p.is_file():
            continue
        allow = ALLOW.get(rel)
        for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
            if not MARK.search(NAME.sub("", line)) or (allow and allow.search(line)):
                continue
            print(f"{rel}:{n}: {line.strip()}")
            found += 1
    if found:
        print(f"Q-TODO: {found} TODO mark(s) in tracked course files", file=sys.stderr)
        return 1
    print("ok: no TODO marks in tracked course files")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Q-RESUME (director 2026-11-30; the owner listens on Safari): every press path in course.js that awaits a decode
(await loadBuf) resumes the page's AudioContext before that await, synchronously in the press: Safari leaves a context
resumed only after an await suspended, and its sound silent (a first "Hear" clip). A press path is the enclosing named
function or onclick handler; it must call inPress() or a not-awaited .resume() before its first await loadBuf.

    python3 -I course/scripts/check-resume.py [course.js]      exit 1 on a finding
"""
import re
import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "src/web/course.js")
s = p.read_text(encoding="utf-8")
START = re.compile(r"function \w+\(|onclick: async")
bad = n = 0
for m in re.finditer(r"await loadBuf\(", s):
    starts = [x.start() for x in START.finditer(s, 0, m.start())]
    if not starts:
        continue
    seg = s[starts[-1]:m.start()]
    n += 1
    name = START.search(s, starts[-1]).group(0)
    head = s[starts[-1]:starts[-1] + 60].split("\n")[0]
    if not (re.search(r"\binPress\(\)", seg) or re.search(r"(?<!await )\b[\w.()]+\.resume\(", seg)):
        bad += 1
        line = s.count("\n", 0, m.start()) + 1
        print(f"FAIL {p.name}:{line} Q-RESUME: the press path ({head.strip()}...) awaits a decode before any resume()")
print(f"Q-RESUME: {bad} finding(s) in {n} press path(s)" if bad else f"Q-RESUME: {n} press path(s), each resumes the context before its first await")
sys.exit(1 if bad else 0)

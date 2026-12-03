"""Pull a fact-checker's final CSV (its hand-back message) out of its task transcript and save it with a4_save.
  .venv/bin/python -I scripts/v2/a4_from_task.py NNN <task output .jsonl>
Notes after the CSV (lines not starting with a quote) go to reports/v2/a4/batch_NNN.notes.md."""
import json
import os
import subprocess
import sys

n, path = sys.argv[1], sys.argv[2]
DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
best = None
for line in open(path, encoding="utf-8"):
    try:
        m = json.loads(line).get("message", {})
    except json.JSONDecodeError:
        continue
    for c in (m.get("content") or []) if isinstance(m, dict) else []:
        if not isinstance(c, dict):
            continue
        t = (c.get("input") or {}).get("message") if c.get("type") == "tool_use" else c.get("text")
        if isinstance(t, str) and "mxl,verdict" in t:
            best = t
if best is None:
    sys.exit(f"{n}: no CSV found in {path}")
body = best[best.index("mxl,verdict"):]
lines = body.splitlines()
csv_lines = [lines[0]] + [l for l in lines[1:] if l.startswith('"')]
notes = [l for l in lines[1:] if l.strip() and not l.startswith('"')]
if notes:
    open(os.path.join(DATA, f"reports/v2/a4/batch_{n}.notes.md"), "w").write(
        f"Fact-checker notes, batch {n} (for the final evidence check):\n" + "\n".join(notes) + "\n")
p = subprocess.run([sys.executable, "-I", os.path.join(DATA, "scripts/v2/a4_save.py"), n],
                   input="\n".join(csv_lines), text=True, capture_output=True)
print(p.stdout.strip(), p.stderr.strip()[-300:], "notes:", len(notes))

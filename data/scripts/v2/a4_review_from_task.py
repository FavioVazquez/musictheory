"""Merge one final-check review (fact-checker CSV in its task transcript) into reports/v2/a4/review.csv.
  .venv/bin/python -I scripts/v2/a4_review_from_task.py <task output .jsonl>"""
import csv
import io
import json
import os
import sys

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(DATA, "reports/v2/a4/review.csv")
COLS = ["mxl", "identified", "evidence_type", "first_pub_year", "source_url", "note"]
best = None
for line in open(sys.argv[1], encoding="utf-8"):
    try:
        m = json.loads(line).get("message", {})
    except json.JSONDecodeError:
        continue
    for c in (m.get("content") or []) if isinstance(m, dict) else []:
        if not isinstance(c, dict):
            continue
        t = (c.get("input") or {}).get("message") if c.get("type") == "tool_use" else c.get("text")
        if isinstance(t, str) and ("mxl,identified" in t or "\"mxl\",\"identified\"" in t):
            best = t
if best is None:
    sys.exit("no review CSV found")
body = best[min(i for i in (best.find("mxl,identified"), best.find("\"mxl\",\"identified\"")) if i >= 0):]
lines = body.splitlines()
new = list(csv.DictReader(io.StringIO("\n".join([lines[0]] + [l for l in lines[1:] if l.startswith('"')]))))
old = {r["mxl"]: r for r in csv.DictReader(open(OUT))} if os.path.exists(OUT) else {}
bad = 0
for r in new:
    r = {k: (r.get(k) or "").strip() for k in COLS}
    if r["identified"] not in ("certain", "inferred") or r["evidence_type"] not in (
            "imprint", "bracketed", "catalogue", "secondary", "none"):
        r["note"] = f"unrecognised values {r['identified']!r}/{r['evidence_type']!r}; " + r["note"]
        r["identified"], bad = "inferred", bad + 1
    old[r["mxl"]] = r
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(old.values())
print("merged", len(new), "total", len(old), "unrecognised", bad)

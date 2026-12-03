"""Save one A4 dating batch (fact-checker CSV on stdin) to reports/v2/a4/batch_NNN.csv.
Rows whose composer falls outside the class bound (FRAME A4: born <= 1895) are marked 'out of class' and never admit.
  .venv/bin/python -I scripts/v2/a4_save.py NNN < results.csv
"""
import csv
import io
import os
import sys

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
n = sys.argv[1]
cls = {r["mxl"] for r in csv.DictReader(open(os.path.join(DATA, "reports/v2/frame/a4_class_pdmx.csv")))}
if os.path.exists(os.path.join(DATA, "reports/v2/a4/a4_class_kern.csv")):  # FRAME a3 kern part of the class
    cls |= {r["mxl"] for r in csv.DictReader(open(os.path.join(DATA, "reports/v2/a4/a4_class_kern.csv")))}
inp = [r["mxl"] for r in csv.DictReader(open(os.path.join(DATA, f"work/v2/a4/batch_{n}.csv")))]
got = {r["mxl"].strip(): r for r in csv.DictReader(io.StringIO(sys.stdin.read().strip()))}
out = []
for m in inp:
    r = got.get(m, {"mxl": m, "verdict": "undated", "first_pub_year": "", "source_url": "", "evidence": "no row returned"})
    r = {k: (r.get(k) or "").strip() for k in ("mxl", "verdict", "first_pub_year", "source_url", "evidence", "evidence_type", "identified")}
    if r["verdict"] not in ("admit", "undated", "published after 1909"):
        r["evidence"] = f"verdict {r['verdict']!r} not recognised; " + r["evidence"]
        r["verdict"] = "undated"
    r["in_class"] = int(m in cls)
    if m not in cls:
        r["verdict"] = "out of class"
    out.append(r)
with open(os.path.join(DATA, f"reports/v2/a4/batch_{n}.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)
from collections import Counter
print(n, len(out), dict(Counter(r["verdict"] for r in out)), "unmatched returned rows:", len(set(got) - set(inp)))

"""FRAME A4 final evidence check (director's standing rule, 2026-11-23) over every dating batch.

An admit stands only if (a) the work is identified with certainty and (b) a first publication on or before 1909 rests
on primary or catalogue-level evidence: a dated edition/imprint (incl. IMSLP First Publication), a plate number with a
date (an IMSLP cataloguer date such as "n.d.[1891]" counts only when a plate number is given), a publisher, library,
copyright or legal-deposit catalogue entry. Anything weaker -> 'insufficient evidence'.
Batches 000-015 predate the evidence_type/identified columns: their admits are classified from the evidence text and
listed for review (status 'review'); a review file reports/v2/a4/review.csv (mxl, identified, evidence_type, note)
overrides the classification.
  .venv/bin/python -I scripts/v2/a4_final.py   -> reports/v2/a4/final.csv, final_counts.json
"""
import csv
import glob
import json
import os
import re
from collections import Counter

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A4 = os.path.join(DATA, "reports/v2/a4")
SECONDARY = re.compile(r"(?i)wikipedia|\bwiki\b|ru\.wiki|snippet|dealer|preface|blog|forum|museum")
PLATE = re.compile(r"(?i)\bplates?\b|\bpl\.\s*\S|\bplate\s|\b[A-Z]\.\s*\d{3,}")
BRACKET = re.compile(r"(?i)n\.d\.|\bca\.|\bc\.\s?\d|\[\d{4}|\(\d{4}\)|\d{4}s|\d{4}\s*-\s*\d{2,4}|range")
YEAR = re.compile(r"(1[5-9]\d\d)")


def guess_type(ev: str) -> str:
    if SECONDARY.search(ev):
        return "secondary"
    if BRACKET.search(ev):
        return "bracketed"
    if re.search(r"(?i)catalogue|hymnary|aberdeen|archive|library|bnf|deposit|copyright", ev):
        return "catalogue"
    return "imprint"


def main() -> None:
    review = {}
    rp = os.path.join(A4, "review.csv")
    if os.path.exists(rp):
        review = {r["mxl"]: r for r in csv.DictReader(open(rp))}
    fc = os.path.join(A4, "file_checks.csv")
    checks = {r["mxl"]: r for r in csv.DictReader(open(fc))} if os.path.exists(fc) else {}
    rows = []
    for f in sorted(glob.glob(os.path.join(A4, "batch_*.csv"))):
        n = os.path.basename(f)[6:9]
        for r in csv.DictReader(open(f)):
            r["batch"] = n
            r.setdefault("in_class", "1")
            et, ident = r.get("evidence_type") or "", r.get("identified") or ""
            src = "agent"
            if not et:
                et, src = guess_type(r["evidence"]), "guessed"
            if not ident:
                ident, src = "unchecked", "guessed"
            plate_text = r["evidence"]
            if r["mxl"] in review:
                rv = review[r["mxl"]]
                et, ident, src = rv["evidence_type"], rv["identified"], "review"
                plate_text = "" if re.search(r"(?i)no plate", rv["note"]) else rv["note"] + " " + r["evidence"]
                if rv.get("first_pub_year"):
                    r["first_pub_year"] = rv["first_pub_year"]
                r["review_note"] = rv["note"]
            if r["mxl"] in checks:  # identification settled by reading the score file itself
                ident, src = checks[r["mxl"]]["identified"], src + "+file"
                r["review_note"] = (r.get("review_note") or "") + " | " + checks[r["mxl"]]["note"]
            r["evidence_type"], r["identified"], r["class_src"] = et, ident, src
            ys = [int(y) for y in YEAR.findall(r.get("first_pub_year") or "")]
            y = max(ys) if ys else None
            if r["verdict"] != "admit":
                final, why = r["verdict"], ""
            elif ident == "unchecked":
                final, why = "review", "identification not recorded (batch before the 'identified' column)"
            elif ident != "certain":
                final, why = "insufficient evidence", "identification inferred"
            elif et == "secondary" or et == "none":
                final, why = "insufficient evidence", f"evidence {et}"
            elif et == "bracketed" and not PLATE.search(plate_text):
                final, why = "insufficient evidence", "cataloguer date without plate number"
            elif y is None or y > 1909:
                final, why = "insufficient evidence", f"first-publication year not <= 1909 ({r.get('first_pub_year')!r})"
            else:
                final, why = "admit", ""
            r["final"], r["final_reason"], r["year"] = final, why, y or ""
            rows.append(r)
    cols = ["batch", "mxl", "in_class", "verdict", "final", "final_reason", "year", "first_pub_year", "evidence_type",
            "identified", "class_src", "source_url", "evidence", "review_note"]
    with open(os.path.join(A4, "final.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    out = {"rows": len(rows), "batches": len({r["batch"] for r in rows}),
           "final": dict(Counter(r["final"] for r in rows)),
           "insufficient_reasons": dict(Counter(r["final_reason"] for r in rows if r["final"] == "insufficient evidence"))}
    json.dump(out, open(os.path.join(A4, "final_counts.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

"""Mutopia census for FRAME (a2): every piece folder of MutopiaProject ftp/ with a `mutopiacomposer` header, its status
under the v1.4.2 Mutopia rules, and whether the v1.4.2 single-voice LilyPond path could take it.

  .venv/bin/python -I scripts/v2/mutopia_census.py [--out reports/v2/frame/mutopia_census.csv]

Status, first match wins: arrangement (an `arranger` field or "arr." in the title); licence (not public domain, CC0 or
an attribution licence, or non-commercial); a `date` year <= 1894 (the latest 4-digit year in the field); a date year
> 1909; a date year 1895-1909 (composition only, needs a cited first publication); no date: the composer's death year
from the Mutopia composer list (mtdata.mutopia_composers, uncertain dates widened later): 1895-1909 excluded (v1.4.2),
<= 1894 eligible, > 1909 undated; else undated. The uncertain-date widening of the `date` field itself (c./? + 10
years) is a build rule applied later (exclusion only); this census reads the latest year as written.
Committed 2026-11-24 from the scratch script that wrote the census of 4a5895e (output byte-identical, checked).
"""
from __future__ import annotations

import argparse
import collections
import csv
import glob
import os
import re
import sys

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(DATA, "src"))
from mtdata.mutopia_composers import load as mload  # noqa: E402
from mtdata.sources_lily import clean_ly, voice_music  # noqa: E402

M = "raw/github/MutopiaProject__MutopiaProject/ftp"
H = re.compile(r'^\s*(composer|mutopiacomposer|date|arranger|title|license|copyright|mutopiainstrument|instrument'
               r'|mutopiatitle)\s*=\s*"([^"]*)"', re.M)


def header(text: str) -> dict:
    return dict(H.findall(text))


def status(h: dict, mc: dict) -> str:
    lic = h.get("license", "") or h.get("copyright", "")
    ys = [int(y) for y in re.findall(r"\b(1[0-9]\d\d|20\d\d)\b", h.get("date", ""))]
    death = mc.get(h.get("mutopiacomposer", "").strip(), {}).get("death")
    if h.get("arranger") or re.search(r"(?i)\barr\.", h.get("title", "")):
        return "arrangement"
    if not re.search(r"(?i)public domain|cc0|attribution", lic) or re.search(r"(?i)noncommercial|non-commercial", lic):
        return "licence"
    if ys and max(ys) <= 1894:
        return "eligible (composition date <=1894)"
    if ys and max(ys) > 1909:
        return "date >1909"
    if ys:
        return "composition 1895-1909 (needs first pub)"
    if death is not None and 1895 <= death <= 1909:
        return "death-bound 1895-1909 (v1.4.2: excluded)"
    if death is not None and death < 1895:
        return "eligible (composer death <=1894)"
    if death is not None:
        return "composer died after 1909, undated"
    return "undated / composer unresolved"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="reports/v2/frame/mutopia_census.csv")
    a = ap.parse_args()
    os.chdir(DATA)
    mc = mload()
    pieces: dict[str, list] = {}
    for f in sorted(glob.glob(M + "/**/*.ly", recursive=True)):
        t = open(f, errors="replace").read()
        h = header(t)
        if "mutopiacomposer" in h:
            pieces.setdefault(os.path.relpath(os.path.dirname(f), M), []).append((f, h, t))
    c: collections.Counter = collections.Counter()
    rows = []
    for key, files in pieces.items():
        f, h, t = files[0]
        st = status(h, mc)
        one = voice_music(clean_ly(t)) is not None if st.startswith("eligible") else None
        c[st] += 1
        rows.append({"piece": key, "main": f, "status": st, "single_voice": one, "n_ly_files": len(files),
                     "instrument": h.get("mutopiainstrument", h.get("instrument", ""))})
    for k, v in sorted(c.items()):
        print(v, k)
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("pieces", len(pieces))


if __name__ == "__main__":
    main()

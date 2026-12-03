"""Assemble the OMR hand check (reports/v2/omr/HANDCHECK.md): per-movement check.json files -> handcheck.csv, error
rates with bootstrap 95% CIs over movements (10,000 resamples, seed 20261123), the fail list under the committed
criterion, the imprint agreement share, and the registered bar-length diagnostic (share of bars of the movements
that pass the hand check in which some voice under-fills the time signature).

  .venv/bin/python -I scripts/v2/handcheck_report.py
Imprint codes are normalised to: agrees / contradicts / no printed year (title page or imprint without a year, or
no title page). Only "contradicts" counts towards the 5% trigger. Packet 1's volume evidence (B. W. XL = Bach-
Gesellschaft vol. 40, 1893; IA date 1893) is the printed year by the director's ruling of 2026-11-24.
"""
from __future__ import annotations

import csv
import glob
import json
import os
import random
import re
import sys
import zipfile
from fractions import Fraction

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(DATA, "src"))
HC = os.path.join(DATA, "work", "v2", "handcheck")
OUT = os.path.join(DATA, "reports", "v2", "omr")
RULED = {1: (1893, "volume evidence: footer 'B. W. XL' = Bach-Gesellschaft Band 40 (1893), IA date 1893; director "
                   "ruling 2026-11-24")}


def imprint_code(c: dict, catalogue_year: int) -> tuple[str, int | None]:
    y = RULED.get(c["n"], (None,))[0]
    if y is None:
        m = re.search(r"\b(1[5-9]\d\d)\b", str(c.get("imprint_year_printed") or ""))
        y = int(m.group(1)) if m and c.get("imprint_agrees") in ("yes", "no") else None
        if c.get("imprint_agrees") == "yes" and y is None:
            y = catalogue_year
    if y is None:
        return "no printed year", None
    return ("agrees" if y == catalogue_year else "contradicts"), y


def underfill(path: str) -> tuple[int, int]:
    """(bars where some voice with notes under-fills the time signature, bars checked); first/last bar and implicit
    bars excluded, as in the bar-length gate."""
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(path) as z:
        data = b"".join(z.read(n) for n in z.namelist() if n.endswith(".xml") and "META" not in n)
    root = ET.fromstring(data)
    under = n = 0
    for part in root.iter("part"):
        ms = list(part.findall("measure"))
        div, beats, btype = 1, None, None
        for i, m in enumerate(ms):
            a = m.find("attributes")
            if a is not None:
                if a.findtext("divisions"):
                    div = int(float(a.findtext("divisions")))
                t = a.find("time")
                if t is not None and t.findtext("beats") and t.findtext("beat-type"):
                    try:
                        beats, btype = Fraction(t.findtext("beats")), int(t.findtext("beat-type"))
                    except (ValueError, ZeroDivisionError):
                        beats = None
            if i == 0 or i == len(ms) - 1 or beats is None or m.get("implicit") == "yes":
                continue
            want = beats * Fraction(4, btype) * div
            per_voice: dict[str, Fraction] = {}
            has = set()
            for el in m:
                if el.tag != "note" or el.find("grace") is not None or el.find("chord") is not None:
                    continue
                d = el.findtext("duration")
                v = el.findtext("voice") or "1"
                if d:
                    per_voice[v] = per_voice.get(v, Fraction(0)) + Fraction(d)
                    if el.find("rest") is None:
                        has.add(v)
            if not has:
                continue
            n += 1
            under += any(per_voice[v] < want for v in has)
    return under, n


def boot(rows, num, den, reps=10000, seed=20261123):
    rng = random.Random(seed)
    k = len(rows)
    vals = []
    for _ in range(reps):
        s = [rows[rng.randrange(k)] for _ in range(k)]
        d = sum(r[den] for r in s)
        vals.append(sum(r[num] for r in s) / d if d else 0.0)
    vals.sort()
    return round(vals[int(0.025 * reps)], 4), round(vals[int(0.975 * reps) - 1], 4)


def main() -> None:
    order = {int(r["n"]): r for r in csv.DictReader(open(os.path.join(HC, "order.csv"), encoding="utf-8"))}
    rows = []
    for f in sorted(glob.glob(os.path.join(HC, "*", "check.json"))):
        c = json.load(open(f, encoding="utf-8"))
        o = order[int(c["n"])]
        cy = int(o["catalogue_year"])
        code, py = imprint_code(c, cy)
        pr = c["pitch_errors"] / c["scan_notes"] if c["scan_notes"] else 1.0
        rr = c["rhythm_errors"] / c["rhythm_events"] if c["rhythm_events"] else 1.0
        fail = c["same_music"] != "yes" or pr > 0.10 or rr > 0.10
        why = "; ".join(x for x in [
            "not the scan's music" if c["same_music"] != "yes" else "",
            f"pitch error {pr:.1%} > 10%" if pr > 0.10 else "",
            f"rhythm error {rr:.1%} > 10%" if rr > 0.10 else ""] if x)
        rows.append({"n": c["n"], "id": c["id"], "title": o["title"], "catalogue_year": cy,
                     "same_music": c["same_music"], "clefs_ok": c["clefs_ok"], "key_ok": c["key_ok"],
                     "time_ok": c["time_ok"], "scan_notes": c["scan_notes"], "pitch_errors": c["pitch_errors"],
                     "rhythm_events": c["rhythm_events"], "rhythm_errors": c["rhythm_errors"],
                     "bar_length_errors": c["bar_length_errors"], "bars_checked": c["bars_checked"],
                     "pitch_error_rate": round(pr, 4), "rhythm_error_rate": round(rr, 4),
                     "fail": "yes" if fail else "no", "fail_reason": why, "imprint_code": code,
                     "imprint_year_printed": py if py is not None else "",
                     "imprint_note": RULED.get(c["n"], (None, ""))[1] or str(c.get("imprint_year_printed") or ""),
                     "spurious_parts": c.get("spurious_parts", ""), "notes": c["notes"]})
    rows.sort(key=lambda r: r["n"])
    with open(os.path.join(OUT, "handcheck.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    from mtdata.sources_omr import omr_rows
    paths = {r["id"]: os.path.join(DATA, r["source_path"]) for r in omr_rows()}
    passing = [r for r in rows if r["fail"] == "no"]
    uf = [0, 0]
    for r in passing:
        u, n = underfill(paths[r["id"]])
        uf[0] += u
        uf[1] += n
    contra = [r for r in rows if r["imprint_code"] == "contradicts"]
    out = {
        "checked": len(rows), "fail": sum(r["fail"] == "yes" for r in rows),
        "fail_ids": [r["id"] for r in rows if r["fail"] == "yes"],
        "fail_reasons": {r["id"]: r["fail_reason"] for r in rows if r["fail"] == "yes"},
        "pooled": {"pitch_error_rate": round(sum(r["pitch_errors"] for r in rows) / sum(r["scan_notes"] for r in rows), 4),
                   "pitch_ci95": boot(rows, "pitch_errors", "scan_notes"),
                   "rhythm_error_rate": round(sum(r["rhythm_errors"] for r in rows) / sum(r["rhythm_events"] for r in rows), 4),
                   "rhythm_ci95": boot(rows, "rhythm_errors", "rhythm_events"),
                   "bar_length_error_share": round(sum(r["bar_length_errors"] for r in rows) /
                                                   max(1, sum(r["bars_checked"] for r in rows)), 4)},
        "passing_only": {"n": len(passing),
                         "pitch_error_rate": round(sum(r["pitch_errors"] for r in passing) / sum(r["scan_notes"] for r in passing), 4),
                         "pitch_ci95": boot(passing, "pitch_errors", "scan_notes"),
                         "rhythm_error_rate": round(sum(r["rhythm_errors"] for r in passing) / sum(r["rhythm_events"] for r in passing), 4),
                         "rhythm_ci95": boot(passing, "rhythm_errors", "rhythm_events")},
        "imprint": {"agrees": sum(r["imprint_code"] == "agrees" for r in rows),
                    "contradicts": len(contra), "no printed year": sum(r["imprint_code"] == "no printed year" for r in rows),
                    "contradiction_share": round(len(contra) / len(rows), 4),
                    "trigger_over_5pct": len(contra) / len(rows) > 0.05,
                    "contradictions": {r["id"]: f"catalogue {r['catalogue_year']}, printed {r['imprint_year_printed']}"
                                       for r in contra},
                    "note": "trigger: every OMR item's imprint is checked before the build; the admitted OMR items are "
                            "exactly these 20, all checked here"},
        "bar_length_diagnostic": {"bars": uf[1], "some_voice_underfills": uf[0],
                                  "share": round(uf[0] / uf[1], 4) if uf[1] else None,
                                  "scope": "movements passing the hand check"},
        "sensitivity_missing_note_also_rhythm_error": "n=14 would fail (rhythm 10/98); n=12 still fails; n=15 passes "
                                                      "(checker notes); the committed protocol counts a missing note as "
                                                      "a pitch error only",
    }
    json.dump(out, open(os.path.join(OUT, "handcheck_summary.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

"""v2 Mutopia source (reports/v2/FRAME.md (a2) and amendment A7): one row per movement that passed the A7 run
(scripts/v2/mutopia_lily.py, results in work/v2/mutopia_lily/<key>/, piece table reports/v2/mutopia/pieces.csv).

Rows are handed to build_scores as pre-canonicalized `--extra-rows` (format "lilypond", `_canon` = the canonical ABC
that passed the A7 gates): A7's gate 1 (per-pitch total duration, LilyPond event log vs MusicXML) replaces the v1.4.2
independent note count for this source, which miscounts notes split at barlines. The build still runs the implausible
metre and tuplet-grammar checks, the fingerprint, dedup (a v1.4.2 copy wins) and every dating and protocol rule.

Dating (v1.4.2 Mutopia rules, FRAME (a2)), exclusion only:
  * the `date` field's latest 4-digit year, widened by 10 years when marked uncertain (c., ca., circa, around, a `?`
    after a year); "decade" forms are not matched by the census and leave the piece undated there;
  * a widened date in 1895-1909 is composition-only: excluded (needs a cited first publication), never capped by the
    composer's death (the field may be an edition date);
  * no date: the composer's death year from the Mutopia composer list, year_source composer_death_upper_bound (the
    build excludes a death bound in 1895-1909 and the posthumous-publication composers).
Only pieces the A7 run admitted (pieces.csv admitted == True: LilyPond exit 0, every gate) are read.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUN = os.path.join(DATA, "work", "v2", "mutopia_lily")
PIECES = os.path.join(DATA, "reports", "v2", "mutopia", "pieces.csv")
CENSUS = os.path.join(DATA, "reports", "v2", "frame", "mutopia_census.csv")
SOURCE = "MutopiaProject/MutopiaProject"
_UNCERTAIN = re.compile(r"(?i)\b(c|ca|circa)\.?\s*\d|\baround\b|\d\s*\(?\?")


def date_year(field: str) -> tuple[int | None, bool]:
    """(latest year widened if uncertain, uncertain) of a Mutopia `date` field."""
    ys = [int(y) for y in re.findall(r"\b(1[0-9]\d\d|20\d\d)\b", field)]
    if not ys:
        return None, False
    unc = bool(_UNCERTAIN.search(field))
    return max(ys) + (10 if unc else 0), unc


def dating(census_status: str, date_field: str, death: int | None) -> tuple[int | None, str, str]:
    """-> (year, year_source, exclusion reason or '')."""
    if census_status.startswith("eligible (composition"):
        y, unc = date_year(date_field)
        src = "Mutopia date field" + (" (uncertain, widened +10)" if unc else "")
        if y is not None and 1895 <= y <= 1909:
            return y, src, f"composition date only, {y} after widening, in 1895-1909 (needs a cited first publication)"
        return y, src, ""
    if census_status.startswith("eligible (composer death"):
        return death, "composer_death_upper_bound", ""
    return None, "", "not frame-eligible: " + census_status


def mutopia_rows() -> list[dict]:
    from .mutopia_composers import load
    from .tags import tag
    sys.path.insert(0, os.path.join(DATA, "scripts", "v2"))
    from mutopia_census import header  # noqa: E402
    mc = load()
    census = {r["piece"]: r for r in csv.DictReader(open(CENSUS, encoding="utf-8"))}
    rows = []
    for p in csv.DictReader(open(PIECES, encoding="utf-8")):
        if p["admitted"] != "True":
            continue
        c = census[p["piece"]]
        h = header(open(os.path.join(DATA, c["main"]), errors="replace").read())
        info = mc.get(h.get("mutopiacomposer", "").strip(), {})
        y, ysrc, why = dating(p["census_status"], h.get("date", ""), info.get("death"))
        done = json.load(open(os.path.join(RUN, p["key"], "DONE")))
        passed = [m for m in done["movements"] if m["status"] == "pass"]
        title = h.get("mutopiatitle") or h.get("title", "")
        composer = h.get("composer", "") or info.get("name", "")
        lic = h.get("license", "") or h.get("copyright", "")
        for m in passed:
            abc = open(os.path.join(RUN, p["key"], f"mvt{m['mvt']}.abc"), encoding="utf-8").read()
            t = title + (f" (movement {m['mvt']})" if len(done["movements"]) > 1 else "")
            rows.append({
                "id": f"mutopia:{p['piece']}:mvt{m['mvt']}", "source": SOURCE,
                "source_path": os.path.relpath(os.path.join(RUN, p["key"], f"mvt{m['mvt']}.xml"), DATA),
                "format": "lilypond", "title": t, "composer": composer or None,
                "composer_birth": info.get("birth"), "composer_death": info.get("death"),
                "year": y, "year_source": ysrc, "first_pub_year": None,
                "edition": f"Mutopia {p['piece']} ({os.path.basename(c['main'])}; LilyPond 2.24.3, FRAME A7)",
                "edition_year": None, "license": lic, "license_class": "open",
                "role": "exclude" if why else "train", "tags": sorted(set(tag([t], source=SOURCE, composer=composer))),
                "date_reason": why, "editorial_sigs": [], "transcription": "engraved edition (Mutopia)",
                "mutopia_piece": p["piece"], "mutopia_date_field": h.get("date", ""),
                "src_notes": m["event_notes"], "grace_dropped": m.get("grace_dropped", 0),
                "_canon": {"ok": True, "abc": abc, "notes": m["notes"], "bars": m["bars"], "voices": m["voices"],
                           "error": ""},
            })
    return rows


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DATA, "work", "v2", "mutopia_rows.jsonl")
    rs = mutopia_rows()
    with open(out, "w", encoding="utf-8") as fh:
        for r in rs:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print(len(rs), "rows;", dict(Counter(r["role"] for r in rs)), dict(Counter(r["date_reason"][:60] for r in rs)))

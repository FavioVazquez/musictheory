"""FRAME A7 reporting: yield of the Mutopia option-B run (scripts/v2/mutopia_lily.py) per stage, reason and decade.

  .venv/bin/python -I scripts/v2/mutopia_yield.py [--run work/v2/mutopia_lily] [--out reports/v2/mutopia]

"Compiled" means LilyPond exited 0 and wrote a non-empty event log. A7 excludes a piece that does not compile; a run
that exits non-zero (LilyPond reported an error and recovered, aborted or crashed) has not compiled, even when its
event log passes every gate, since gate 1 checks the layout against the log, not the log against the source. Those
pieces are counted separately ("events logged, exit != 0") and excluded. Writes <out>/pieces.csv (one row per piece)
and <out>/yield.json.

Decades: the dating year (the `date` field's latest year, else the composer's death year, as the census dates it) and
the composer-death decade from the Mutopia composer list (FRAME A7 reporting), next to the holdings (all eligible
pieces). Overlap with v1.4.2: exact melody fingerprint (build_scores.melody_fingerprint) of an admitted movement
equal to a v1.4.2 work's dedup_hash; the build's dedup is the final word.
"""
from __future__ import annotations

import argparse
import collections
import csv
import glob
import json
import os
import re
import sys

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(DATA, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mtdata.mutopia_composers import load as mload  # noqa: E402
from mutopia_census import header  # noqa: E402


def dec(y):
    return f"{y // 10 * 10}s" if y is not None else "unknown"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=os.path.join(DATA, "work/v2/mutopia_lily"))
    ap.add_argument("--out", default=os.path.join(DATA, "reports/v2/mutopia"))
    a = ap.parse_args()
    os.chdir(DATA)
    import pandas as pd

    from mtdata.build_scores import melody_fingerprint
    mc = mload()
    v142 = set(pd.read_parquet("build/v1.4.2/works.parquet", columns=["dedup_hash"]).dedup_hash)
    census = {r["piece"]: r for r in csv.DictReader(open("reports/v2/frame/mutopia_census.csv"))}
    done = {d["piece"]: d for d in (json.load(open(f)) for f in glob.glob(os.path.join(a.run, "*/DONE")))}
    rows = []
    for piece, r in census.items():
        if not r["status"].startswith("eligible"):
            continue
        d = done.get(piece)
        h = header(open(r["main"], errors="replace").read())
        death = mc.get(h.get("mutopiacomposer", "").strip(), {}).get("death")
        ys = [int(y) for y in re.findall(r"\b(1[0-9]\d\d|20\d\d)\b", h.get("date", ""))]
        dating = max(ys) if "composition" in r["status"] else death
        row = {"piece": piece, "key": d["key"] if d else "", "census_status": r["status"], "date_field": h.get("date", ""),
               "dating_year": dating, "composer_death": death, "run_status": d["status"] if d else "not run",
               "compile_exit": d.get("compile_exit") if d else None}
        mv = d.get("movements", []) if d else []
        passed = [m for m in mv if m["status"] == "pass"]
        logged = d is not None and "compile_exit" in d
        row["stage"] = ("not run" if d is None else "compile failed" if not logged
                        else "events logged, exit != 0" if d["compile_exit"] != 0
                        else d["status"].split(":")[0])
        row["admitted"] = row["stage"] in ("pass", "partial")
        row["movements"] = len(mv)
        row["movements_pass"] = len(passed)
        row["grace_dropped"] = sum(m.get("grace_dropped", 0) for m in mv)
        row["notes"] = sum(m.get("notes", 0) for m in passed)
        fps = []
        for m in passed:
            p = os.path.join(a.run, d["key"], f"mvt{m['mvt']}.abc")
            fps.append(melody_fingerprint(open(p).read()) if os.path.exists(p) else "")
        row["v142_exact_dups"] = sum(f in v142 for f in fps if f)
        row["first_fail"] = next((m["status"][:90] for m in mv if m["status"] != "pass"), "")
        rows.append(row)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "pieces.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    adm = [r for r in rows if r["admitted"]]
    nonzero = [r for r in rows if r["stage"] == "events logged, exit != 0"]
    comp = [r for r in rows if r["stage"] not in ("not run", "compile failed", "events logged, exit != 0")]
    mvs = [m for r in rows if r["stage"] not in ("not run", "compile failed", "events logged, exit != 0")
           for m in done[r["piece"]]["movements"]]

    def stage_of(s):
        return s.split(":")[0]
    by = collections.Counter(stage_of(m["status"]) for m in mvs)
    laid = sum(1 for m in mvs if not m["status"].startswith(("layout refused",)))
    read = laid - by.get("musicxml unreadable", 0)
    g1 = read - by.get("gate 1", 0)
    canon = g1 - by.get("canon", 0) - by.get("canon error", 0)
    g2 = canon - by.get("gate 2", 0)
    g3 = g2 - by.get("gate 3", 0)

    def tab(key):
        hold = collections.Counter(dec(r[key]) for r in rows)
        got = collections.Counter(dec(r[key]) for r in adm)
        nt = collections.Counter()
        for r in adm:
            nt[dec(r[key])] += r["notes"]
        return {k: {"eligible": hold[k], "admitted": got[k], "share_of_admitted": round(got[k] / len(adm), 4),
                    "share_of_eligible": round(hold[k] / len(rows), 4), "notes": nt[k]} for k in sorted(hold)}
    refusals = collections.Counter(re.sub(r" (in voice \d+ )?at [\d/]+$| in voice \d+.*$", "", m["status"])[:70]
                                   for m in mvs if m["status"] != "pass")
    nz_exit = collections.Counter(str(r["compile_exit"]) for r in nonzero)
    out = {
        "eligible": len(rows), "run": sum(r["stage"] != "not run" for r in rows),
        "pieces": {"compile failed (no event log)": sum(r["stage"] == "compile failed" for r in rows),
                   "events logged, exit != 0 (excluded: did not compile)": len(nonzero),
                   "exit != 0 by code": dict(nz_exit),
                   "exit != 0 that would otherwise pass": sum(r["movements_pass"] > 0 for r in nonzero),
                   "compiled (exit 0, event log)": len(comp),
                   "no notes in event log": sum(r["stage"] == "no notes in event log" for r in rows),
                   "all movements failed": sum(r["stage"] == "all movements failed" for r in rows),
                   "partial": sum(r["stage"] == "partial" for r in rows), "pass": sum(r["stage"] == "pass" for r in rows),
                   "admitted (pass or partial)": len(adm)},
        "movements_of_compiled": {"total": len(mvs), "laid out": laid, "musicxml read": read, "gate 1 pass": g1,
                                  "canonical ABC": canon, "gate 2 pass": g2, "gate 3 pass (admitted)": g3},
        "movement_exclusion_reasons": dict(refusals.most_common()),
        "grace_notes_dropped_admitted_pieces": sum(r["grace_dropped"] for r in adm),
        "notes_admitted": sum(r["notes"] for r in adm),
        "v142_exact_fingerprint_dups": {"pieces": sum(r["v142_exact_dups"] > 0 for r in adm),
                                        "movements": sum(r["v142_exact_dups"] for r in adm)},
        "by_dating_decade": tab("dating_year"), "by_composer_death_decade": tab("composer_death"),
        "by_census_basis": {s: {"eligible": sum(r["census_status"] == s for r in rows),
                                "admitted": sum(r["census_status"] == s for r in adm)}
                            for s in sorted({r["census_status"] for r in rows})},
        "date_field_widening_note": "a `date` field with c./ca./? is widened by 10 years at build (exclusion only); "
                                    "among eligible pieces only TarregaF/claro-de-luna ('c.1885', composer d. 1909) "
                                    "moves past 1894 and is excluded at build",
    }
    json.dump(out, open(os.path.join(a.out, "yield.json"), "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("eligible", "run", "pieces", "movements_of_compiled",
                                          "grace_notes_dropped_admitted_pieces", "notes_admitted",
                                          "v142_exact_fingerprint_dups")}, indent=1))


if __name__ == "__main__":
    main()

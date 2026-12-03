"""FRAME section 2 reporting: yield of the registered OMR sample (reports/v2/frame/sample.csv, results in work/v2/omr)
per stage, catalogue and stratum, through the same gates the v2 build applies.

  .venv/bin/python -I scripts/v2/omr_yield.py [--workers 8] [--out reports/v2/omr]

Stages per sampled item: OMR exported MusicXML (after the A6 retry) -> per movement: text screen, chord-symbol screen,
note count >= 32, bar-length gate (mtdata.sources_omr.omr_gate) -> canonical ABC and decoder round trip, the v1.4.2
independent note count, implausible metre and tuplet grammar (mtdata.build_scores, unchanged) -> decide() (dating and
protocol). Writes <out>/movements.csv, <out>/items.csv and <out>/yield.json. Dedup is left to the build.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(DATA, "src"))
from mtdata import build_scores as B  # noqa: E402
from mtdata.sources_mxl import mxl_note_count  # noqa: E402
from mtdata.sources_omr import OMR, SAMPLE, item_key, omr_rows  # noqa: E402


def gate(r: dict) -> dict:
    res = B.canon_one((r["id"], os.path.join(DATA, r["source_path"]), [], os.path.join(DATA, "work", "canon_cache"),
                       "musicxml"))
    out = {"id": r["id"], "stage": "", "notes": res.get("notes")}
    if not res.get("ok"):
        out["stage"] = "canonical ABC failed: " + str(res.get("error", ""))[:80]
        return out
    kn = mxl_note_count(os.path.join(DATA, r["source_path"]))
    if abs(kn - (res.get("notes") or 0)) > max(2, 0.005 * kn):
        out["stage"] = "independent note count differs"
    elif re.search(r"M:\d+/(?:32|64|128)\b", res["abc"]):
        out["stage"] = "implausible metre"
    elif re.search(r"\(\d\d", res["abc"]):
        out["stage"] = "tuplet of 10 or more notes"
    else:
        out["stage"] = "pass"
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=os.path.join(DATA, "reports", "v2", "omr"))
    a = ap.parse_args()
    sample = list(csv.DictReader(open(SAMPLE, encoding="utf-8")))
    rows = omr_rows()
    todo = [r for r in rows if r["role"] == "train"]
    with ProcessPoolExecutor(a.workers, initializer=B._worker_init) as ex:
        res = {g["id"]: g for g in ex.map(gate, todo, chunksize=4)}
    mrows = []
    for r in rows:
        g = res.get(r["id"])
        st = r["date_reason"] if r["role"] == "exclude" else g["stage"]
        s, exps, why = (B.decide(r) if st == "pass" else ("excluded", [], st))
        mrows.append({"id": r["id"], "catalogue": r["source"].split(":")[1], "item": r["omr_item"],
                      "stratum": r["omr_stratum"], "year": r["year"], "stage": st[:90], "set": s,
                      "experiments": "+".join(exps), "reason": why[:90], "notes": g["notes"] if g and st == "pass" else 0})
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "movements.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(mrows[0]))
        w.writeheader()
        w.writerows(mrows)
    by_item = collections.defaultdict(list)
    for m in mrows:
        by_item[m["item"]].append(m)
    irows = []
    for s in sample:
        k = item_key(s["catalogue"], s["item_id"])
        done = os.path.join(OMR, k, "DONE")
        d = json.load(open(done)) if os.path.exists(done) else None
        ms = by_item.get(s["item_id"], [])
        irows.append({"catalogue": s["catalogue"], "item": s["item_id"], "stratum": s["stratum"],
                      "imprint_year": s["imprint_year"], "omr": "not run" if d is None else (
                          "musicxml" if d.get("mxl") else (d.get("status") or "no MusicXML")[:60]),
                      "sheets_dropped": len(d.get("sheets_dropped", []) or []) if d else 0,
                      "movements": len(ms), "movements_train": sum(m["set"] == "train" for m in ms),
                      "notes_train": sum(m["notes"] for m in ms if m["set"] == "train")})
    with open(os.path.join(a.out, "items.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(irows[0]))
        w.writeheader()
        w.writerows(irows)

    def table(key, rows_, f):
        t = collections.defaultdict(collections.Counter)
        for r in rows_:
            f(t[r[key]], r)
        return {k: dict(v) for k, v in sorted(t.items())}

    def item_f(c, r):
        c["sampled"] += 1
        c["musicxml"] += r["omr"] == "musicxml"
        c["admitted_items"] += r["movements_train"] > 0
        c["movements_train"] += r["movements_train"]
        c["notes_train"] += r["notes_train"]
    stage = collections.Counter(re.sub(r": .*", "", m["stage"]) if m["stage"] != "pass" else "pass" for m in mrows)
    out = {
        "items": {"sampled": len(sample), "omr run": sum(r["omr"] != "not run" for r in irows),
                  "musicxml exported": sum(r["omr"] == "musicxml" for r in irows),
                  "with sheets dropped (A6)": sum(r["sheets_dropped"] > 0 for r in irows),
                  "admitted (>= 1 train movement)": sum(r["movements_train"] > 0 for r in irows),
                  "omr outcome": dict(collections.Counter(r["omr"] for r in irows))},
        "movements": {"exported": len(mrows), "stage": dict(stage.most_common()),
                      "set": dict(collections.Counter(m["set"] for m in mrows)),
                      "experiments_of_train": dict(collections.Counter(m["experiments"] for m in mrows
                                                                       if m["set"] == "train")),
                      "notes_train": sum(m["notes"] for m in mrows if m["set"] == "train")},
        "stage_detail": dict(collections.Counter(m["stage"][:70] for m in mrows if m["stage"] != "pass").most_common(30)),
        "by_catalogue": table("catalogue", irows, item_f),
        "by_stratum": table("stratum", irows, item_f),
        "by_catalogue_stratum": table("cs", [dict(r, cs=f"{r['catalogue']} {r['stratum']}") for r in irows], item_f),
    }
    json.dump(out, open(os.path.join(a.out, "yield.json"), "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("items", "movements", "by_catalogue")}, indent=1))


if __name__ == "__main__":
    main()

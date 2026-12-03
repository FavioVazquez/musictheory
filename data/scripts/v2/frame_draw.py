"""v2 frame (b): build the LoC frame from the committed catalogue snapshot, draw the LoC share per stratum in hash
order, merge with the IMSLP walk (imslp_walk.py --salt imslp-ia --quota), fill any shortfall from the other
catalogue, and write reports/v2/frame/{loc_frame.csv.gz, sample.csv, frame_counts.json}. Metadata only.

Usage: python -I scripts/v2/frame_draw.py loc            # LoC frame + LoC draw (+ per-stratum IMSLP quotas json)
       python -I scripts/v2/frame_draw.py merge          # after the IMSLP walk: sample.csv
"""
from __future__ import annotations

import csv
import glob
import gzip
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame_lib as F  # noqa: E402

SNAP = os.path.join(F.DATA, "raw/loc_catalog/2026-11-23")
OUT = os.path.join(F.DATA, "reports/v2/frame")
_Y = re.compile(r"(?<!\d)(1[5-9]\d\d|20[0-2]\d)(?!\d)")


def loc_year(r: dict) -> int | None:
    ys = [int(y) for y in _Y.findall(str(r.get("date") or ""))]
    if not ys:
        ys = [int(y) for d in F.as_list(r.get("dates")) for y in _Y.findall(str(d))]
    return max(ys) if ys else None


def loc_frame() -> list[dict]:
    seen: dict[str, dict] = {}
    for f in sorted(glob.glob(os.path.join(SNAP, "*.json"))):
        coll = os.path.basename(f).split(".p")[0]
        for r in json.load(open(f))["results"]:
            iid = r.get("id") or r.get("url")
            if not iid:
                continue
            if iid in seen:
                seen[iid]["collections"] += ";" + coll
                continue
            fmt = {str(x).lower() for x in F.as_list(r.get("original_format"))}
            online = {str(x).lower() for x in F.as_list(r.get("online_format"))}
            res = [x for x in F.as_list(r.get("resources")) if isinstance(x, dict)]
            res.sort(key=lambda x: int(x.get("order") or 0))
            first = res[0] if res else {}  # first copy only (FRAME.md: one scan per item)
            pages = int(first.get("files") or 0)
            pdf = first.get("pdf") or ""
            y = loc_year(r)
            s = F.stratum(y)
            if "notated music" not in fmt:
                why = "not notated music"
            elif "image" not in online or pages == 0 or not pdf:
                why = "no page images or PDF"
            elif y is None:
                why = "no year"
            elif s is None:
                why = f"year {y} outside 1750-1909"
            else:
                why = "ok"
            seen[iid] = {"catalogue": "loc", "item_id": iid, "collections": coll, "year": y, "stratum": s or "",
                         "pages": pages, "pdf": pdf, "eligible": int(why == "ok"), "reason": why,
                         "order": F.order("loc", iid), "title": str(r.get("title", ""))[:150]}
    return list(seen.values())


def cmd_loc() -> None:
    rows = loc_frame()
    rows.sort(key=lambda r: r["order"])
    want = {s: F.LOC_SHARE for s in F.STRATA}
    got = Counter()
    avail = Counter(r["stratum"] for r in rows if r["eligible"])
    for r in rows:
        r["drawn"] = 0
        if r["eligible"] and got[r["stratum"]] < want[r["stratum"]]:
            r["drawn"] = 1
            got[r["stratum"]] += 1
    cols = ["order", "catalogue", "item_id", "collections", "eligible", "reason", "stratum", "year", "pages", "pdf",
            "drawn", "title"]
    F.write_csv_gz(os.path.join(OUT, "loc_frame.csv.gz"), rows, cols)
    # IMSLP quota = stratum total minus what LoC could supply (LoC shortfall moves to IMSLP)
    quota = {s: F.PER_STRATUM[s] - got[s] for s in F.STRATA}
    json.dump(quota, open(os.path.join(OUT, "imslp_quota.json"), "w"), indent=1)
    counts = {"loc_items": len(rows), "loc_reasons": Counter(r["reason"] if not r["reason"].startswith("year ")
                                                                else "year outside 1750-1909" for r in rows),
              "loc_eligible_by_stratum": {s: avail[s] for s in F.STRATA}, "loc_drawn": {s: got[s] for s in F.STRATA},
              "imslp_quota": quota}
    json.dump(counts, open(os.path.join(OUT, "frame_counts.loc.json"), "w"), indent=1)
    print(json.dumps(counts, indent=1))


def cmd_merge() -> None:
    loc = list(csv.DictReader(gzip.open(os.path.join(OUT, "loc_frame.csv.gz"), "rt")))
    imslp = list(csv.DictReader(gzip.open(os.path.join(OUT, "imslp_walk.imslp-ia.csv.gz"), "rt")))
    got = Counter()
    sample = []
    for r in imslp:
        if r.get("drawn") == "1":
            sample.append({"catalogue": "imslp-ia", "item_id": r["item_id"], "stratum": r["stratum"],
                           "imprint_year": r["imprint_year"], "pages": r.get("pages", ""), "file": r.get("ia_pdf", ""),
                           "order": r["order"], "title": r["title"]})
            got["imslp-ia", r["stratum"]] += 1
    for r in loc:
        if r["drawn"] == "1":
            sample.append({"catalogue": "loc", "item_id": r["item_id"], "stratum": r["stratum"],
                           "imprint_year": r["year"], "pages": r["pages"], "file": r["pdf"], "order": r["order"],
                           "title": r["title"]})
            got["loc", r["stratum"]] += 1
    # IMSLP shortfall (walk exhausted) moves back to LoC, continuing in LoC hash order
    quota = json.load(open(os.path.join(OUT, "imslp_quota.json")))
    for s in F.STRATA:
        short = quota[s] - got["imslp-ia", s]
        if short > 0:
            for r in loc:
                if short == 0:
                    break
                if r["eligible"] == "1" and r["stratum"] == s and r["drawn"] != "1":
                    r["drawn"] = "1"
                    sample.append({"catalogue": "loc", "item_id": r["item_id"], "stratum": s,
                                   "imprint_year": r["year"], "pages": r["pages"], "file": r["pdf"],
                                   "order": r["order"], "title": r["title"], "filled_shortfall": 1})
                    short -= 1
    sample.sort(key=lambda r: (F.STRATA.index(r["stratum"]), r["catalogue"], r["order"]))
    cols = ["catalogue", "item_id", "stratum", "imprint_year", "pages", "file", "order", "filled_shortfall", "title"]
    with open(os.path.join(OUT, "sample.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(sample)
    by = Counter((r["stratum"], r["catalogue"]) for r in sample)
    print(len(sample), {s: (by[s, "loc"], by[s, "imslp-ia"]) for s in F.STRATA})


if __name__ == "__main__":
    {"loc": cmd_loc, "merge": cmd_merge}[sys.argv[1]]()

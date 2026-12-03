"""v2 OMR tool tuning (FRAME.md amendment A3, option B): the dev set.

Dev items come from the same frame in hash order with salt 'dev' and are disjoint from the registered sample:
  * matched: IMSLP-mirror dev items whose work we also hold in a clean encoding (kern !!!COM/!!!OPS/!!!OTL,
    OpenScore Lieder/StringQuartets paths), matched by composer surname AND (opus number OR exact title); these
    measure fidelity (note and rhythm accuracy against the clean encoding);
  * unmatched: the first eligible LoC and IMSLP dev items, for the secondary gate-pass readout.
Writes reports/v2/frame/dev_sample.csv (committed before any dev scan is downloaded). Metadata only.
"""
from __future__ import annotations

import csv
import glob
import gzip
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame_lib as F  # noqa: E402

OUT = os.path.join(F.DATA, "reports/v2/frame")
N_MATCHED, N_LOC, N_IMSLP = 30, 25, 15


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def surname(s: str) -> str:
    s = str(s or "").split(",")[0] if "," in str(s or "") else (str(s or "").split() or [""])[-1]
    return norm(s)


_OP = re.compile(r"(?i)\b(?:op(?:us)?\.?\s*|k\.?\s*|kv\.?\s*|bwv\s*|hob\.?\s*[ivx]+[:/]?\s*|l\.?\s*)(\d+[a-z]?)")


def opus(s: str) -> set[str]:
    return {m.group(0).split()[0][:2].lower().rstrip(".") + m.group(1).lower() for m in _OP.finditer(str(s or ""))}


def clean_index() -> list[dict]:
    idx = []
    for f in glob.glob(os.path.join(F.DATA, "raw/github/*/**/*.krn"), recursive=True):
        if "KernScores" in f:
            continue
        head = {}
        with open(f, encoding="utf-8", errors="replace") as fh:
            for ln in fh:
                if not ln.startswith("!!!"):
                    if not ln.startswith("!"):
                        break
                    continue
                k, _, v = ln[3:].partition(":")
                head.setdefault(k.strip(), v.strip())
        com = head.get("COM", "")
        ops = head.get("OPS", "")
        ids = opus(" ".join([head.get("SCT", ""), head.get("OTL", "")])) | ({f"op{ops.split()[0].lower()}"} if ops else set())
        idx.append({"path": os.path.relpath(f, F.DATA), "surname": surname(com), "title": norm(head.get("OTL", "")),
                    "ids": ids, "movement": head.get("ONM") or head.get("OMV") or ""})
    for f in glob.glob(os.path.join(F.DATA, "raw/github/OpenScore__*/scores/*/*/**/*.mxl"), recursive=True):
        parts = os.path.relpath(f, F.DATA).split("/")
        comp, work = parts[3], parts[-2]
        idx.append({"path": os.path.relpath(f, F.DATA), "surname": surname(comp.replace("_", " ")),
                    "title": norm(re.sub(r"^\d+_", "", work).replace("_", " ")),
                    "ids": opus(" ".join(parts[4:-1]).replace("_", " ")), "movement": ""})
    return idx


def main() -> None:
    sample = {r["item_id"] for r in csv.DictReader(open(os.path.join(OUT, "sample.csv")))}
    idx = clean_index()
    by_sur: dict[str, list[dict]] = {}
    for e in idx:
        by_sur.setdefault(e["surname"], []).append(e)
    walk = [r for r in csv.DictReader(gzip.open(os.path.join(OUT, "imslp_walk.dev.csv.gz"), "rt"))
            if r["eligible"] == "1" and r["item_id"] not in sample]
    walk.sort(key=lambda r: r["order"])
    out, n_m, n_i = [], 0, 0
    for r in walk:
        src_title = r.get("source", "").rsplit("/", 1)[-1].replace("_", " ")
        ids = opus(src_title + " " + r.get("title", ""))
        t = norm(r.get("title", ""))
        cands = by_sur.get(surname(r.get("creator", "")), [])
        hits = [e for e in cands if (ids and ids & e["ids"]) or (t and len(t) > 6 and t == e["title"])]
        if hits and n_m < N_MATCHED:
            n_m += 1
            out.append({"catalogue": "imslp-ia", "item_id": r["item_id"], "kind": "matched", "stratum": r["stratum"],
                        "imprint_year": r["imprint_year"], "pages": r["pages"], "file": r["ia_pdf"],
                        "order": r["order"], "title": r["title"], "creator": r["creator"],
                        "clean": ";".join(sorted(e["path"] for e in hits))[:2000]})
        elif not hits and n_i < N_IMSLP:
            n_i += 1
            out.append({"catalogue": "imslp-ia", "item_id": r["item_id"], "kind": "unmatched", "stratum": r["stratum"],
                        "imprint_year": r["imprint_year"], "pages": r["pages"], "file": r["ia_pdf"],
                        "order": r["order"], "title": r["title"], "creator": r["creator"], "clean": ""})
    loc = [r for r in csv.DictReader(gzip.open(os.path.join(OUT, "loc_frame.csv.gz"), "rt"))
           if r["eligible"] == "1" and r["item_id"] not in sample]
    loc.sort(key=lambda r: F.order("dev", r["item_id"]))
    for r in loc[:N_LOC]:
        out.append({"catalogue": "loc", "item_id": r["item_id"], "kind": "unmatched", "stratum": r["stratum"],
                    "imprint_year": r["year"], "pages": r["pages"], "file": r["pdf"],
                    "order": F.order("dev", r["item_id"]), "title": r["title"], "creator": "", "clean": ""})
    cols = ["catalogue", "item_id", "kind", "stratum", "imprint_year", "pages", "file", "order", "title", "creator",
            "clean"]
    with open(os.path.join(OUT, "dev_sample.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    print("clean index", len(idx), "dev eligible imslp", len(walk), "matched", n_m, "imslp unmatched", n_i,
          "loc", min(N_LOC, len(loc)))
    for r in out:
        if r["kind"] == "matched":
            print(" ", r["creator"][:25], "|", r["title"][:50], "|", r["clean"].split(";")[0][-60:])


if __name__ == "__main__":
    main()

"""v2 frame (a1): date every PDMX v9 file in the dedup + no-licence-conflict pool by one uniform rule
(reports/v2/FRAME.md section 1). The part-name and arrangement screens need the score files and run in the build.: composer_name -> Wikidata person(s) by exact normalised label/alias match; dated
(composer_death_upper_bound) only if every match is the same person and that person died <= 1909.
No rating, genre, title or popularity field is read for selection.

Usage: python -I scripts/v2/pdmx_frame.py   -> reports/v2/frame/pdmx_frame.csv.gz, pdmx_frame_counts.json,
                                               a4_class_pdmx.csv (FRAME A4 class, hash order salt a4)
"""
from __future__ import annotations

import csv
import glob
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame_lib as F  # noqa: E402

WD = os.path.join(F.DATA, "raw/wikidata/2026-11-23")
OUT = os.path.join(F.DATA, "reports/v2/frame")
_Y = re.compile(r"^(-?\d{1,4})-")


def norm_name(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", s)          # parenthesised text (life dates, roles)
    s = re.sub(r"\b\d{3,4}\b", " ", s)                     # stray years
    if s.count(",") == 1:                                  # "Last, First" -> "First Last"
        a, b = s.split(",")
        s = f"{b} {a}"
    s = re.sub(r"[^a-z]+", " ", s)
    return " ".join(s.split())


def year(v: str) -> int | None:
    m = _Y.match(v or "")
    return int(m.group(1)) if m else None


def load_people() -> dict[str, dict[str, tuple[int | None, int | None]]]:
    """normalised name -> {qid: (birth, death)}. Several death values for one person: the latest counts."""
    idx: dict[str, dict[str, tuple]] = defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(WD, "people.*.csv"))):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            q = r["p"].rsplit("/", 1)[-1]
            n = norm_name(r["l"])
            if not n or " " not in n:   # single-word labels ("Bach") never date a file
                continue
            b, d = year(r.get("b", "")), year(r.get("d", ""))
            ob, od = idx[n].get(q, (None, None))
            idx[n][q] = (b if ob is None else min(ob, b) if b is not None else ob,
                         d if od is None else max(od, d) if d is not None else od)
    return idx


def main() -> None:
    import pandas as pd
    d = pd.read_csv(os.path.join(F.DATA, "raw/zenodo/pdmx_v9/PDMX.csv"), low_memory=False,
                    usecols=["mxl", "composer_name", "is_original", "n_tracks",
                             "subset:deduplicated", "subset:no_license_conflict"])
    pool = d[d["subset:deduplicated"] & d["subset:no_license_conflict"]].copy()
    people = load_people()
    hensel = {q for n in ("fanny hensel", "fanny mendelssohn", "fanny mendelssohn hensel", "fanny cacilie hensel")
              for q in people.get(n, {})}
    rows, fc_pool = [], []
    for r in pool.itertuples(index=False):
        n = norm_name(r.composer_name) if isinstance(r.composer_name, str) else ""
        row = {"mxl": r.mxl, "composer_name": r.composer_name if isinstance(r.composer_name, str) else "",
               "norm": n, "qid": "", "birth": "", "death": "", "year": "", "reason": ""}
        if not n:
            row["reason"] = "no composer_name"
        elif n not in people:
            row["reason"] = "no Wikidata match"
        else:
            m = people[n]
            if len(m) > 1:
                row["reason"] = f"ambiguous ({len(m)} people)"
            else:
                (q, (b, dd)), = m.items()
                row |= {"qid": q, "birth": b if b is not None else "", "death": dd if dd is not None else ""}
                if dd is None:
                    row["reason"] = "no death date"
                elif dd > 1909:
                    # FRAME A4 class: passes the other metadata rules; dated only by a per-work first-publication look-up
                    # class bounds of FRAME section 1 / v2 prereg section 2: unique resolution, born <= 1895
                    if b is not None and b > 1909:
                        row["reason"] = "died after 1909, born after 1909 (no work can be <= 1909)"
                    elif b is not None and b > 1895:
                        row["reason"] = "died after 1909, born 1896-1909 (outside the A4 class bound)"
                    elif b is None:
                        row["reason"] = "died after 1909, birth unknown (excluded: does not meet born <= 1895; director 2026-11-23)"
                    elif r.is_original:
                        row["reason"] = "is_original (uploader's own work)"
                    elif r.n_tracks > 32:
                        row["reason"] = "more than 32 parts"
                    else:
                        row["reason"] = "A4 class (died after 1909): needs first-publication look-up"
                        fc_pool.append(row)
                elif q in hensel:  # Fanny Hensel: death bound not used (mostly published posthumously; v1.4.2)
                    row["reason"] = "Fanny Hensel (v1.4.2 exclusion)"
                elif r.is_original:
                    row["reason"] = "is_original (uploader's own work)"
                elif r.n_tracks > 32:
                    row["reason"] = "more than 32 parts"
                else:
                    row |= {"year": dd, "reason": "dated (composer death <= 1909)"}
        rows.append(row)
    cols = ["mxl", "composer_name", "norm", "qid", "birth", "death", "year", "reason"]
    F.write_csv_gz(os.path.join(OUT, "pdmx_frame.csv.gz"), rows, cols)
    for x in fc_pool:
        x["order"] = F.order("a4", x["mxl"])
        x["birth_decade"] = int(x["birth"]) // 10 * 10 if x["birth"] != "" else ""
    fc_pool.sort(key=lambda x: x["order"])
    with open(os.path.join(OUT, "a4_class_pdmx.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["mxl", "qid", "birth", "death", "birth_decade", "order"], extrasaction="ignore")
        w.writeheader()
        w.writerows(fc_pool)
    c = Counter(r["reason"] for r in rows)
    out = {"pool": len(rows), "reasons": dict(c.most_common()), "a4_class": len(fc_pool),
           "a4_class_composers": len({x["qid"] for x in fc_pool}),
           "a4_birth_decades": dict(sorted(Counter(str(x["birth_decade"]) for x in fc_pool).items())),
           "dated_composers": len({r["qid"] for r in rows if r["year"] != ""})}
    json.dump(out, open(os.path.join(OUT, "pdmx_frame_counts.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

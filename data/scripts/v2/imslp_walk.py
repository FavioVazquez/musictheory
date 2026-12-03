"""v2 frame (b), IMSLP via its Internet Archive mirror: walk the mirror in hash order and decide eligibility from
metadata only (the IA item's IMSLP sidecar: the edition's Publisher Information, Copyright, sections and files).

Usage (sandbox off: archive.org):
  python -I scripts/v2/imslp_walk.py --salt dev --limit 40        # parser development on a disjoint dev order
  python -I scripts/v2/imslp_walk.py --salt imslp-ia --quota      # the registered draw (fills the IMSLP quotas)
Responses are cached under raw/ia_imslp_meta/ (reproducible). Output: reports/v2/frame/.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import re
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame_lib as F  # noqa: E402


_PART = re.compile(r"(?i)\bparts?\b|\bstimmen?\b|\bparties?\b")
_NOT_MUSIC_FILE = re.compile(r"(?i)\b(?:covers?|title ?pages?|librett[oi]|preface|texts?|booklet)\b")


def decide(it: dict) -> dict:
    """Eligibility from the IA item's IMSLP sidecar (<id>_imslp-files.json: one IMSLP edition with its Publisher
    Information, Copyright, section headers and files). Metadata only."""
    ident = it["identifier"]
    row = {"catalogue": "imslp-ia", "item_id": ident, "title": it.get("title", ""), "creator": it.get("creator", ""),
           "ia_date": it.get("date", ""), "source": it.get("source", "")}
    if not F.ia_item_is_notated(it):
        return row | {"eligible": 0, "reason": "not notated music (IA subject)"}
    meta = json.loads(F.http_get(f"https://archive.org/metadata/{ident}",
                                 os.path.join(F.DATA, "raw/ia_imslp_meta", ident + ".meta.json"), tries=4, pause=0.2))
    name = f"{ident}_imslp-files.json"
    if not meta.get("files"):
        raise RuntimeError("empty IA metadata")
    if not any(f.get("name") == name for f in meta["files"]):
        return row | {"eligible": 0, "reason": "no IMSLP sidecar"}
    servers = list(dict.fromkeys([*F.as_list(meta.get("workable_servers")), meta.get("d1"), meta.get("d2")]))
    cache = os.path.join(F.DATA, "raw/ia_imslp_meta", ident + ".imslp-files.json")
    body, err = None, None
    for srv in [x for x in servers if x]:
        try:
            body = F.http_get(f"https://{srv}{meta['dir']}/{name}", cache, tries=2, pause=0.2)
            break
        except RuntimeError as e:
            err = e
    if body is None:
        raise RuntimeError(f"sidecar unreachable on {servers}: {err}")
    row["ia_servers"] = ";".join(x for x in servers if x)
    g = json.loads(body)
    ext, iv = g.get("extvals") or {}, g.get("intvals") or {}
    ext, iv = (ext if isinstance(ext, dict) else {}), (iv if isinstance(iv, dict) else {})
    sh = iv.get("sectionheaders") or {}
    sections = ([str(v) for _, v in sorted(sh.items(), key=lambda kv: int(kv[0]))] if isinstance(sh, dict)
                else [str(v) for v in sh])
    files = [iv[k] for k in sorted((k for k in iv if k.isdigit()), key=int) if isinstance(iv[k], dict)]
    pub, cr = ext.get("Publisher Information", ""), ext.get("Copyright", "")
    row |= {"section": " / ".join(sections)[:120], "pubinfo": F._NOISE.sub(" ", pub)[:300], "copyright": cr[:60],
            "n_files": len(files)}
    if sections and _PART.search(sections[0]) and "score" not in sections[0].lower():
        return row | {"eligible": 0, "reason": "parts only"}
    if "public domain" not in cr.lower():
        return row | {"eligible": 0, "reason": "copyright not Public Domain"}
    y, why = F.imprint_year(pub)
    row["imprint_year"] = y
    if y is None:
        return row | {"eligible": 0, "reason": why}
    s = F.stratum(y)
    if s is None:
        return row | {"eligible": 0, "reason": f"imprint {y} outside 1750-1909"}
    keep = [f for f in files if f.get("imgtype", "Normal Scan") == "Normal Scan"
            and not (_PART.search(f.get("description", "")) and "score" not in f.get("description", "").lower())
            and not _NOT_MUSIC_FILE.search(f.get("description", ""))]
    if not keep:
        return row | {"eligible": 0, "reason": "no score file (parts, typeset or non-music files only)"}
    f = keep[0]
    return row | {"eligible": 1, "reason": why, "stratum": s, "ia_pdf": f.get("filename", ""),
                  "pages": f.get("pagecount", ""), "file_desc": f.get("description", "")[:80]}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--salt", required=True)
    ap.add_argument("--limit", type=int, default=0, help="walk only the first N items (dev)")
    ap.add_argument("--quota", action="store_true", help="stop when every stratum's IMSLP quota is filled")
    ap.add_argument("--quota-json", default="", help="per-stratum IMSLP quotas (default: 111/112 minus LoC share)")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--batch", type=int, default=200, help="prefetch batch (does not affect the draw)")
    a = ap.parse_args(argv)
    items = F.ia_imslp_items()
    items.sort(key=lambda it: F.order(a.salt, it["identifier"]))
    quota = ({s: n - F.LOC_SHARE for s, n in F.PER_STRATUM.items()} if not a.quota_json
             else json.load(open(a.quota_json)))
    got = {s: 0 for s in F.STRATA}
    rows = []
    if a.limit:
        items = items[:a.limit]
    from concurrent.futures import ThreadPoolExecutor

    def safe(it):
        try:
            return decide(it)
        except RuntimeError as e:
            return {"catalogue": "imslp-ia", "item_id": it["identifier"], "eligible": 0,
                    "reason": f"fetch failed: {e}"[:200]}

    batch = a.batch
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        for b0 in range(0, len(items), batch):
            if a.quota and all(got[s] >= quota[s] for s in F.STRATA):
                break
            chunk = items[b0:b0 + batch]
            decided = list(ex.map(safe, chunk))  # fetched in parallel, assigned below strictly in walk order
            for rnd in range(3):  # network failures are retried before anything is assigned
                bad = [i for i, r in enumerate(decided) if str(r.get("reason", "")).startswith("fetch failed")]
                if not bad:
                    break
                time.sleep(60)
                for i, r in zip(bad, ex.map(safe, [chunk[i] for i in bad])):
                    decided[i] = r
            for r in decided:
                if str(r.get("reason", "")).startswith("fetch failed"):
                    r["reason"] = "unreachable after retries: " + r["reason"][len("fetch failed: "):]
            for k, (it, r) in enumerate(zip(chunk, decided), start=b0):
                if a.quota and all(got[s] >= quota[s] for s in F.STRATA):
                    break
                r["walk_pos"] = k
                r["order"] = F.order(a.salt, it["identifier"])
                if r.get("eligible") and a.quota:
                    s = r["stratum"]
                    r["drawn"] = int(got[s] < quota[s])
                    got[s] += r["drawn"]
                rows.append(r)
            print(b0 + len(chunk), got, flush=True)
    cols = ["walk_pos", "order", "catalogue", "item_id", "eligible", "reason", "stratum", "imprint_year", "drawn",
            "section", "copyright", "pubinfo", "ia_pdf", "pages", "file_desc", "title", "creator", "ia_date", "source", "n_files", "ia_servers"]
    out = os.path.join(F.DATA, "reports/v2/frame", f"imslp_walk.{a.salt}.csv.gz")
    F.write_csv_gz(out, rows, cols)
    print("walked", len(rows), "eligible", sum(int(r.get("eligible", 0)) for r in rows), "drawn", got, "->", out)


if __name__ == "__main__":
    main()

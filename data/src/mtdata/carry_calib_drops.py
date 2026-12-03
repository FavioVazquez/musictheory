"""Carry the v1.4.1 and v1.4.2 per-experiment drops (mtdata.drop_patch.CALIB_DROPS) into a build derived from v1.4.2.

  python -m mtdata.carry_calib_drops --version v2

v1.4.1 and v1.4.2 removed records from calib1890/text_{train,val}.jsonl only, leaving the main files byte-identical,
so the main records still list "calib1890" in `experiments`. finalize derives calib1890 from main, so without this
step a build patched from v1.4.2 would put those records back into calib1890. For every listed calib1890 entry,
"calib1890" is removed from the record's experiments in build/<version>/text_{train,val}.jsonl; a listed main1909
entry must already be absent from main (checked). Exclusion-only; writes audit_logs/carry_calib_drops.json.
"""
from __future__ import annotations

import argparse
import json
import os
import re

from .drop_patch import CALIB_DROPS

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILES = ("text_train.jsonl", "text_val.jsonl")
_ID = re.compile(r'^\{"id": "((?:[^"\\]|\\.)*)"')


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--from", dest="frm", default="v1.4.1,v1.4.2")
    a = ap.parse_args(argv)
    calib, main_ids = {}, {}
    for v in a.frm.split(","):
        path, reason = CALIB_DROPS[v]
        for ln in open(os.path.join(DATA, path), encoding="utf-8"):
            r = json.loads(ln)
            (main_ids if r.get("experiment", "calib1890") == "main1909" else calib)[r["id"]] = v
    bdir = os.path.join(DATA, "build", a.version)
    rep = {"listed_calib1890": len(calib), "listed_main1909": len(main_ids), "files": {}}
    for f in FILES:
        src = os.path.join(bdir, f)
        tmp = src + ".carry.tmp"
        changed = present_main = 0
        with open(src, encoding="utf-8") as fi, open(tmp, "w", encoding="utf-8") as fo:
            for ln in fi:
                m = _ID.match(ln)
                rid = m.group(1) if m else json.loads(ln)["id"]
                if rid in calib or rid in main_ids:
                    r = json.loads(ln)
                    if r["id"] in calib and "calib1890" in r.get("experiments", []):
                        r["experiments"] = [e for e in r["experiments"] if e != "calib1890"]
                        fo.write(json.dumps(r, ensure_ascii=False) + "\n")
                        changed += 1
                        continue
                    if r["id"] in main_ids:
                        present_main += 1
                fo.write(ln)
        os.replace(tmp, src)
        rep["files"][f] = {"calib1890_removed": changed, "main1909_listed_but_present": present_main}
    if any(v["main1909_listed_but_present"] for v in rep["files"].values()):
        raise SystemExit(f"main1909 drops present in main: {rep}")
    os.makedirs(os.path.join(bdir, "audit_logs"), exist_ok=True)
    json.dump(rep, open(os.path.join(bdir, "audit_logs", "carry_calib_drops.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()

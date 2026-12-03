"""Replay strip_library_slips (current code) on every record v1.4 slip-stripped, using the v1.1 text."""
import json, sys, collections
sys.path.insert(0, "src")
from mtdata.modern_gate import strip_library_slips
old = {}
for l in open("work/investigate/empty/slips.jsonl"):
    r = json.loads(l); old[r["id"]] = r["chars"]
out = open("work/investigate/empty/replay.jsonl", "w")
seen = set()
import os
CACHE = "work/investigate/empty/v11_texts.jsonl"
if not os.path.exists(CACHE):
    with open(CACHE + ".part", "w") as cw:
        for f in ("build/v1.1/text_train.jsonl", "build/v1.1/text_val.jsonl"):
            with open(f) as fh:
                for ln in fh:
                    if ln[8:ln.index('"', 8)] in old:
                        cw.write(ln)
    os.replace(CACHE + ".part", CACHE)
for f in (CACHE,):
    with open(f) as fh:
        for ln in fh:
            i = ln[8:ln.index('"', 8)]
            if i not in old or i in seen:
                continue
            seen.add(i)
            t = json.loads(ln)["text"]
            log = []
            strip_library_slips(t, i, log)
            new = log[0]["chars"] if log else 0
            out.write(json.dumps({"id": i, "old": old[i], "new": new, "len": len(t),
                                  "removed": log[0]["line"][:400] if log else ""}) + "\n")
c = collections.Counter()
for l in open("work/investigate/empty/replay.jsonl"):
    r = json.loads(l); s = r["id"].split(":")[0]
    c[s, "kept_strip" if r["new"] else "no_strip"] += 1
print(len(seen), "of", len(old), dict(c))

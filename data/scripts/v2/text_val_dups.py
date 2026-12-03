"""Diagnostic (read-only, director 2026-11-25): text val documents that are near-copies of a train document (another
scan or edition of the same text, split apart by the id hash). Affects only text val loss / BPB.

  .venv/bin/python -I scripts/v2/text_val_dups.py [--workers 8] [--out work/v2/text_val_dups]

Method: lower-cased word 8-grams ([a-z]+ tokens), sampled 1 in 64 by a stable hash (first 8 bytes of blake2b of the
space-joined 8-gram, so every run picks the same sample; director 2026-11-25). For each val document with at least
MIN_SAMPLED sampled 8-grams, containment = share of its sampled 8-grams that also occur in one train document.
Streams build/v2/text_train.jsonl once in byte ranges. Writes <out>/pairs.csv (every val/train pair with containment
>= 0.2) and summary.json (val documents and characters at containment >= 0.5 and >= 0.8, by source).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from collections import Counter, defaultdict
from multiprocessing import Pool

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = os.path.join(DATA, "build", "v2")
K, MOD, MIN_SAMPLED, KEEP = 8, 64, 20, 0.2
_W = re.compile(r"[a-z]+")
VAL: dict[int, list[str]] = {}   # sampled 8-gram hash -> val ids (built before the fork, shared by workers)
NV: dict[str, int] = {}


def grams(text: str) -> set[int]:
    w = _W.findall(text.lower())
    out = set()
    for i in range(len(w) - K + 1):
        h = int.from_bytes(hashlib.blake2b(" ".join(w[i:i + K]).encode(), digest_size=8).digest(), "little")
        if h % MOD == 0:
            out.add(h)
    return out


def _chunk(rng):
    start, end = rng
    hits = []
    with open(os.path.join(B, "text_train.jsonl"), "rb") as f:
        f.seek(start)
        if start:
            f.readline()
        while f.tell() <= end:
            ln = f.readline()
            if not ln:
                break
            r = json.loads(ln)
            c = Counter()
            for h in grams(r["text"]):
                for v in VAL.get(h, ()):
                    c[v] += 1
            for v, n in c.items():
                if n / NV[v] >= KEEP:
                    hits.append((v, r["id"], n / NV[v]))
    return hits


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=os.path.join(DATA, "work", "v2", "text_val_dups"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    chars, src, skipped = {}, {}, 0
    for ln in open(os.path.join(B, "text_val.jsonl"), encoding="utf-8"):
        r = json.loads(ln)
        g = grams(r["text"])
        chars[r["id"]], src[r["id"]] = len(r["text"]), r["id"].split(":")[0]
        if len(g) < MIN_SAMPLED:
            skipped += 1
            continue
        NV[r["id"]] = len(g)
        for h in g:
            VAL.setdefault(h, []).append(r["id"])
    size = os.path.getsize(os.path.join(B, "text_train.jsonl"))
    n = a.workers * 16
    ranges = [(size * i // n, size * (i + 1) // n - 1) for i in range(n)]
    with Pool(a.workers) as pool:  # fork: workers inherit VAL and NV
        res = [h for part in pool.imap_unordered(_chunk, ranges) for h in part]
    best = defaultdict(lambda: (0.0, ""))
    with open(os.path.join(a.out, "pairs.csv"), "w", encoding="utf-8") as f:
        f.write("val_id,train_id,containment\n")
        for v, t, c in sorted(res, key=lambda x: -x[2]):
            f.write(f"{v},{t},{c:.3f}\n")
            if c > best[v][0]:
                best[v] = (c, t)
    summ = {"val_docs": len(chars), "val_chars": sum(chars.values()), "val_docs_measured": len(NV),
            "val_docs_too_short": skipped, "method": f"word {K}-grams sampled 1/{MOD} by blake2b (8 bytes, little-endian); containment in one train doc"}
    for th in (0.5, 0.8):
        ids = [v for v, (c, _) in best.items() if c >= th]
        summ[f"ge{th}"] = {"docs": len(ids), "chars": sum(chars[v] for v in ids),
                           "by_source": dict(Counter(src[v] for v in ids)),
                           "chars_by_source": {s: sum(chars[v] for v in ids if src[v] == s) for s in sorted({src[v] for v in ids})}}
    summ["val_chars_by_source"] = {s: sum(c for v, c in chars.items() if src[v] == s) for s in sorted(set(src.values()))}
    json.dump(summ, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()

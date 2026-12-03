"""Diagnostic (read-only): train/held-out record pairs that share 4-bar spans in build v2, under the registered A5 link
(build_scores.bar_spans: top and bottom voices, transposition-invariant, trivial spans skipped, spans shared by more
than 25 works are formulaic) and under per-voice spans (every voice, same encoding, same 25-work cap).

  .venv/bin/python -I scripts/v2/span_pairs.py [--workers 4] [--out work/v2/span_pairs]

Writes <out>/pairs.csv (one row per cross-split pair with >= 1 shared span under either definition) and summary.json.
Counts are over admitted records only (the clustering also saw the split-integrity exclusions, so its formulaic counts
can be slightly higher).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from multiprocessing import Pool

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(DATA, "src"))


def voice_spans(abc_text: str, k: int = 4) -> tuple[set[int], set[int]]:
    """(registered spans = build_scores.bar_spans, per-voice spans over every voice with the same encoding)."""
    from mtdata import build_scores as B
    from mtdata.abc import decode_events
    reg = B.bar_spans(abc_text, k)
    ev = decode_events(abc_text)
    allv: set[int] = set()
    for v in sorted(ev):
        per_bar = []
        for ln in abc_text.split("\n"):
            if not ln.startswith("[V:"):
                continue
            seg = [x for x in ln.split("[V:") if x.startswith(f"{v}]")]
            per_bar.append(seg[0] if seg else "")
        t_ev = ev[v]
        idx, bars = 0, []
        for seg in per_bar:
            body = "X:1\nK:C\n[V:1]" + seg.split("]", 1)[1] if "]" in seg else ""
            n = sum(1 for _ in decode_events(body).get(1, [])) if body else 0
            bars.append(t_ev[idx: idx + n])
            idx += n
        prev, enc = None, []
        for b in bars:
            toks, pitches = [], []
            for (_t, m, d, _tie) in b:
                if m:
                    p = max(m)
                    toks.append((0 if prev is None else p - prev, d))
                    pitches.append(p)
                    prev = p
                else:
                    toks.append(("r", d))
            enc.append((tuple(toks), pitches))
        for i in range(0, len(enc) - k + 1):
            span = enc[i:i + k]
            pitches = [p for _, ps in span for p in ps]
            if len(pitches) < 6 or len(set(pitches)) < 3:
                continue
            toks = [t for tk, _ in span for t in tk]
            first = next((j for j, t in enumerate(toks) if t[0] != "r"), None)
            if first is not None:
                toks[first] = (0, toks[first][1])
            allv.add(hash(tuple(toks)))
    return reg, allv


def _job(item):
    rid, abc = item
    try:
        return rid, voice_spans(abc)
    except Exception:  # noqa: BLE001
        return rid, (set(), set())


def main() -> None:
    import pandas as pd

    from mtdata.scores_v2 import _wkeys
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=os.path.join(DATA, "work", "v2", "span_pairs"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    b = os.path.join(DATA, "build", "v2")
    recs = {}
    for sp in ("train", "val", "test"):
        for ln in open(os.path.join(b, f"{sp}.jsonl"), encoding="utf-8"):
            r = json.loads(ln)
            recs[r["id"]] = (sp, r["abc"])
    w = pd.read_parquet(os.path.join(b, "works.parquet")).set_index("id")
    with Pool(a.workers) as pool:  # fork: workers share the parent's str-hash secret, so hashes are comparable
        res = dict(pool.map(_job, [(i, v[1]) for i, v in recs.items()], chunksize=64))
    nz = lambda v: None if v is None or (isinstance(v, float) and v != v) else v  # noqa: E731
    out = {}
    for name, ix in (("registered", 0), ("per_voice", 1)):
        idx = defaultdict(list)
        for rid, ss in res.items():
            for h in ss[ix]:
                idx[h].append(rid)
        pair = defaultdict(int)
        form = defaultdict(int)
        for h, lst in idx.items():
            sps = {recs[x][0] for x in lst}
            if len(sps) < 2 or not ({"train"} & sps and sps & {"val", "test"}):
                continue
            tr = [x for x in lst if recs[x][0] == "train"]
            ho = [x for x in lst if recs[x][0] != "train"]
            for x in tr:
                for y in ho:
                    if len(lst) > 25:
                        form[(x, y)] += 1
                    else:
                        pair[(x, y)] += 1
        out[name] = (pair, form)
    keys = set(out["registered"][0]) | set(out["per_voice"][0])
    rows = []
    for (x, y) in keys:
        wx, wy = w.loc[x], w.loc[y]
        kx = set(_wkeys({"composer": nz(wx.composer), "title": nz(wx.title)}))
        ky = set(_wkeys({"composer": nz(wy.composer), "title": nz(wy.title)}))
        rows.append({"train_id": x, "heldout_id": y, "heldout_split": recs[y][0],
                     "train_origin": "new" if wx.v2_new else "v1.4.2", "heldout_origin": "new" if wy.v2_new else "v1.4.2",
                     "registered_rare": out["registered"][0].get((x, y), 0),
                     "registered_formulaic": out["registered"][1].get((x, y), 0),
                     "per_voice_rare": out["per_voice"][0].get((x, y), 0),
                     "per_voice_formulaic": out["per_voice"][1].get((x, y), 0),
                     "title_key_link": bool(kx & ky), "train_composer": wx.composer, "heldout_composer": wy.composer,
                     "train_title": wx.title, "heldout_title": wy.title,
                     "train_spans": len(res[x][1]), "heldout_spans": len(res[y][1])})
    df = pd.DataFrame(rows).sort_values("per_voice_rare", ascending=False)
    df.to_csv(os.path.join(a.out, "pairs.csv"), index=False)
    summ = {"records": len(recs),
            "pairs_registered_rare_ge1": int((df.registered_rare >= 1).sum()),
            "pairs_per_voice_rare_ge1": int((df.per_voice_rare >= 1).sum()),
            "pairs_per_voice_rare_ge3": int((df.per_voice_rare >= 3).sum()),
            "pairs_per_voice_rare_ge8": int((df.per_voice_rare >= 8).sum()),
            "by_origin_per_voice_ge1": df[df.per_voice_rare >= 1].groupby(["train_origin", "heldout_origin"]).size().to_dict()}
    summ["by_origin_per_voice_ge1"] = {f"{k[0]}-{k[1]}": int(v) for k, v in summ["by_origin_per_voice_ge1"].items()}
    json.dump(summ, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()

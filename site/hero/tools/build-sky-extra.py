"""The sky's interactive data, from the studio's PUBLIC atlas build only (read-only), with eval's descriptor code
imported read-only through the studio's own loader (as the studio's atlas does):

  <studio venv python> -I tools/build-sky-extra.py --atlas <studio out-public>/atlas --studio-src <studio/src> \
      --eval-src <eval/src> --model-showcase <studio out/showcase> [--jobs 8]

Writes into public/data/:
  sky-names.json        title, composer and year of every point (the public build publishes them), and its licence
                        class: only open points play
  sky-notes/<k>.json    the opening of every OPEN piece (shards of 200, by atlas index): up to 40 notes in its first
                        8 s at a moderate tempo, as [onset ms, duration ms, midi]
  sky-model.json        the ten phase-one samples placed on the map: each at the inverse-distance-weighted mean
                        position of its 10 nearest OPEN scores, by the map's own features and distance (eval's
                        mtselect descriptors; L1 over pc12, iv25, on16 and 0.5 x z(density), arm C's distance). The map
                        itself is a UMAP of those features; this places a new piece among its neighbours without
                        refitting it.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import json
import multiprocessing as mp
import re
import sys
from pathlib import Path

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--atlas", type=Path, required=True)
ap.add_argument("--studio-src", type=Path, required=True)
ap.add_argument("--eval-src", type=Path, required=True)
ap.add_argument("--model-showcase", type=Path, help="the studio showcase (the samples it carries); superseded by --list-a")
ap.add_argument("--list-a", type=Path, help="tools/list-a-xml.py's list-a.json: the report's list (a), the samples the line shows")
ap.add_argument("--runs-root", type=Path, help="with --list-a: the folder the report's runs/... paths are relative to")
ap.add_argument("--jobs", type=int, default=8)
ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "public" / "data")
a = ap.parse_args()
sys.path.insert(0, str(a.studio_src))
import studio.atlas as SA  # noqa: E402

prov = SA.load_descriptor_code(a.eval_src)
# a shipped file names repository paths only, never this box's (the hygiene grep on a3e04e5's dist, 2026-11-26)
prov = {k: ("eval/src" if k == "eval_src" else v) for k, v in prov.items()}
if re.search(r"/home/|/Users/|[A-Za-z]:\\\\", json.dumps(prov)):
    raise SystemExit(f"an absolute path in the descriptor provenance: {prov}")

raw = (a.atlas / "atlas-data.js").read_text(encoding="utf-8")
A = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
P = A["points"]
if A["meta"].get("public") is not True:
    raise SystemExit("not a public atlas build")
n = P["n"]
opn = [P["lic_names"][P["lic"][i]] == "open" for i in range(n)]

# every open piece's ABC, from the public build's shards
abc = {}
for f in sorted((a.atlas / "abc").glob("*.js"), key=lambda p: int(p.stem)):
    s = f.read_text(encoding="utf-8")
    m = re.search(r'__atlasAbc\((\d+),"([^"]+)"', s)
    d = json.loads(gzip.decompress(base64.b64decode(m.group(2))))
    for j, t in d.items():   # keys are atlas indices
        abc[int(j)] = t
print("open with ABC:", len(abc), "of", sum(opn), "open")

QBPM = 100.0
MAX_MS, MAX_N = 8000, 40


def one(item):
    i, t = item
    try:
        p = SA._parse(t)
        d = SA._S.descriptors(p)
        ev = []
        for evs in p.voices.values():
            for e in evs:
                if e.attack and e.midis:
                    on = float(e.onset) * 60000 / QBPM
                    if on > MAX_MS:
                        break
                    for m in e.midis:
                        ev.append([round(on), max(60, round(float(e.dur) * 60000 / QBPM)), int(m)])
        ev.sort()
        return i, (d.tolist() if d is not None else None), ev[:MAX_N]
    except Exception:  # noqa: BLE001  an unreadable piece keeps no opening and no descriptor
        return i, None, []


ctx = mp.get_context("fork")
desc, notes = {}, {}
with ctx.Pool(a.jobs) as pool:
    for i, d, ev in pool.imap_unordered(one, sorted(abc.items()), chunksize=32):
        if d is not None:
            desc[i] = d
        if ev:
            notes[i] = ev
print("descriptors:", len(desc), "openings:", len(notes))

a.out.mkdir(parents=True, exist_ok=True)
(a.out / "sky-notes").mkdir(exist_ok=True)
SH = 200
for k in range((n + SH - 1) // SH):
    part = {str(i): notes[i] for i in range(k * SH, min(n, (k + 1) * SH)) if i in notes}
    (a.out / "sky-notes" / f"{k}.json").write_text(json.dumps(part, separators=(",", ":")), encoding="utf-8")

names = {"title": [(t or "").split("/")[-1].replace(".mxl", "").strip() if "/" in (t or "") else (t or "") for t in P["title"]],
         "composer": P["composer"], "composers": P["composers"], "year": P["year"],
         "open": [1 if o else 0 for o in opn], "plays": [1 if i in notes else 0 for i in range(n)]}
(a.out / "sky-names.json").write_text(json.dumps(names, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")

# the model's samples, placed among their nearest open neighbours: the report's list (a) (director's ruling
# 2026-11-25), read from the generation run the report names; or, without --list-a, the studio showcase's samples
if a.list_a:
    L = json.loads(a.list_a.read_text(encoding="utf-8"))
    paths = {i: a.runs_root / f"runs/gen-v1.4.2-main1909-A-s0/samples/{i}.abc" for i in L["ids"]}   # the report's own path for each
    arr = [{"id": i, "meta": {"kind": "generated", "arm": "A"}, "_abc": paths[i].read_text(encoding="utf-8")} for i in L["ids"]]
else:
    s = (a.model_showcase / "index.html").read_text(encoding="utf-8")
    arr, _ = json.JSONDecoder().raw_decode(s[s.find('"pieces":') + len('"pieces":'):])
idx = sorted(desc)
X = np.array([desc[i] for i in idx], dtype=np.float64)
dens = X[:, -1]; mu, sd = dens.mean(), dens.std() or 1.0
def design(v):
    v = np.asarray(v, dtype=np.float64)
    return np.concatenate([v[..., :-1], (SA.DENS_WEIGHT * (v[..., -1:] - mu) / sd)], axis=-1)
D = design(X)
xy = np.array([[P["x"][i], P["y"][i]] for i in idx])
ymax = max(P["y"])
out = []
for e in sorted((x for x in arr if x.get("meta", {}).get("kind") == "generated" and x.get("meta", {}).get("arm") == "A"), key=lambda x: x["id"]):
    if "_abc" in e:
        abc = e["_abc"]
    else:
        src = (a.model_showcase / e["src"]).read_text(encoding="utf-8")
        abc = json.loads(gzip.decompress(base64.b64decode(re.search(r'"([A-Za-z0-9+/=]{100,})"', src).group(1)))).get("abc") or ""
    _, v, _ = one((-1, abc))
    if v is None:
        out.append({"id": e["id"], "placed": False}); continue
    dist = np.abs(D - design(v)).sum(axis=1)
    nn = np.argsort(dist)[:10]
    w = 1.0 / (dist[nn] + 1e-6)
    pos = (xy[nn] * w[:, None]).sum(axis=0) / w.sum()
    yrs = [P["year"][idx[j]] for j in nn]
    out.append({"id": e["id"], "placed": True, "x": round(float(pos[0]), 5), "y": round(float(pos[1] / ymax), 5),
                "nn": [int(idx[j]) for j in nn], "nnYears": yrs, "medianYear": int(np.median(yrs)),
                "label": "research output"})
(a.out / "sky-model.json").write_text(json.dumps({"method": "10 nearest open scores by the map's features (arm C's L1 distance), inverse-distance weighted; the map is not refitted", "descriptors": prov, "samples": out}, indent=1), encoding="utf-8")
print("model placed:", sum(1 for x in out if x.get("placed")), "of", len(out))

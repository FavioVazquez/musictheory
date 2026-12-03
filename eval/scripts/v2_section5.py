"""The v2 numbers written into the manifest amendment (v2 pre-registration section 4.2, Amendment 6 item 9).

Run once, after section 2 step 1 is complete, after `eval baserates` on the pinned build (feature tables in
out/build_v2/, held-out copy rates in results/baserates_v2/) and after scripts/v2_numbers.py (frozen_numbers.json):

    cd eval && uv run python scripts/v2_section5.py <v2 build dir> [--spans-dir <data/reports/v2>]

Per experiment it writes results/baserates_v2/section5_v2.{json,md}:
- the P1 section 5 base-rate table: binary detectors on held-out (val + test) pieces with Wilson 95% CIs, per source
  (encoded / OMR) and pooled, plus the 12-bar windows found in the training split;
- H4 (12-bar window) with and without `proto_blues` records;
- the held-out copy base rate (P1 section 6; eval's copy check, every voice) from `eval baserates`. With
  --spans-dir it also gives the share of test pieces sharing a non-formulaic 4-bar span with train under the
  all-voice encoding (Amendment 6 item 10: data/reports/v2/heldout_train_spans_<exp>.json);
- the coherence floors, strict floors and voice bounds, copied from frozen_numbers.json (sha256 recorded);
- the trend fits (section 13, P1 section 11) on the coherent training corpus, floors from frozen_numbers.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
EVAL = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(EVAL, "src"))

from mteval.baserates import detector_fpr  # noqa: E402
from mteval.extract import load  # noqa: E402
from mteval.report import add_derived, select_experiment, trend_section  # noqa: E402
from mtselect.inputs import pinned_split  # noqa: E402
from mtselect.protocol import effective  # noqa: E402

PREREG = os.path.join(EVAL, "v2", "prereg.json")
NUMBERS = os.path.join(EVAL, "v2", "frozen_numbers.json")
CACHE = os.path.join(EVAL, "out", "build_v2")
RESULTS = os.path.join(EVAL, "results", "baserates_v2")


def sha(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def flags(build: str) -> tuple[dict, set]:
    """omr flag per id and the proto_blues ids, from the pinned build's works.parquet (metadata only)."""
    w = pd.read_parquet(os.path.join(build, "works.parquet"), columns=["id", "omr", "proto_blues", "split"])
    w = w[w["split"].isin(["train", "val", "test"])]
    omr = dict(zip(w["id"].astype(str), w["omr"].fillna(False).astype(bool)))
    truthy = w["proto_blues"].map(lambda v: v is True or str(v).strip().lower() in ("true", "1"))  # str column
    pb = set(w.loc[truthy, "id"].astype(str))
    return omr, pb


def fpr_rows(df: pd.DataFrame, detectors: dict) -> list[dict]:
    t = detector_fpr(df, detectors)
    return [{k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in r.items()}
            for r in t.to_dict("records")]


def copy_rates(exp: str) -> dict:
    p = os.path.join(RESULTS, f"copy_heldout_{exp}.csv")
    if not os.path.exists(p):
        raise SystemExit(f"{p} missing: run `eval baserates --copy-index` on the pinned build first")
    d = pd.read_csv(p)
    out = {"source": os.path.relpath(p, EVAL), "n": int(len(d))}
    for thr in (4, 8, 16):
        k = int((d["copy_bars"] >= thr).sum())
        out[f">= {thr} bars"] = {"k": k, "share": k / len(d) if len(d) else None}
    if "split" in d:
        t = d[d["split"] == "test"]
        out["test_only"] = {"n": int(len(t)), ">= 4 bars": int((t["copy_bars"] >= 4).sum())}
    return out


def span_rates(spans_dir: str | None, exp: str) -> dict | None:
    if not spans_dir:
        return None
    p = os.path.join(spans_dir, f"heldout_train_spans_{exp}.json")
    if not os.path.exists(p):
        return {"pending": f"{p} not found"}
    d = json.load(open(p))
    c = d.get("counts") or {}
    k = sum(1 for v in c.values() if int(v) > 0)
    rc = d.get("registered_counts") or {}
    rk = sum(1 for v in rc.values() if int(v) > 0)
    return {"file": "data/reports/v2/" + os.path.basename(p), "sha256": sha(p), "rule": d.get("rule"), "n_test": len(c),
            "with_span": k, "share": k / len(c) if c else None, "copy_free": len(c) - k,
            "registered_outer_voice": {"with_span": rk, "share": rk / len(rc) if rc else None, "n": len(rc)},
            "population": d.get("population")}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("build")
    ap.add_argument("--spans-dir", help="data/reports/v2 (heldout_train_spans_<exp>.json, Amendment 6 item 10)")
    a = ap.parse_args(argv)
    pre = effective(PREREG)
    pins = [{**pinned_split(os.path.join(a.build, f)), "file": f"data/build/v2/{f}"}  # no machine paths
            for f in ("train.jsonl", "val.jsonl", "test.jsonl")]
    nums = json.load(open(NUMBERS))
    if nums.get("manifest_sha256") != pins[0]["manifest_sha256"]:
        raise SystemExit(f"{NUMBERS} was computed on another manifest")
    omr, proto = flags(a.build)
    feats = {s: load(os.path.join(CACHE, f"features_{s}.parquet")) for s in ("train", "val", "test")}
    out = {"manifest_sha256": pins[0]["manifest_sha256"], "inputs": pins,
           "frozen_numbers": {"path": "eval/v2/frozen_numbers.json", "sha256": sha(NUMBERS)},
           "feature_tables": {s: {"path": f"eval/out/build_v2/features_{s}.parquet", "rows": int(len(t))}
                              for s, t in feats.items()},
           "proto_blues_ids": sorted(proto), "experiments": {}}
    det = pre["binary_detectors"]
    for exp in ("main1909", "calib1890"):
        held = pd.concat([select_experiment(feats["val"], exp), select_experiment(feats["test"], exp)],
                         ignore_index=True)
        held = held[held.get("error", "") == ""] if "error" in held else held
        is_omr = held["id"].astype(str).map(omr).fillna(False).astype(bool)
        train = select_experiment(feats["train"], exp)
        train = train[train.get("error", "") == ""] if "error" in train else train
        tb = train[train["h4_12bar_any"] > 0] if "h4_12bar_any" in train else train.iloc[0:0]
        no_pb = held[~held["id"].astype(str).isin(proto)]
        nexp = nums["experiments"][exp]
        corpus = add_derived(train, nexp["floors"])
        corpus = corpus[corpus["coherence_ok"] == 1]
        trend = trend_section(corpus, pd.DataFrame({"arm": []}), pre, exp)
        for m, e in trend.items():
            if isinstance(e, dict):
                e.pop("arms", None)
        out["experiments"][exp] = {
            "heldout_detectors": {"pooled": {"n": int(len(held)), "rows": fpr_rows(held, det)},
                                  "encoded": {"n": int((~is_omr).sum()), "rows": fpr_rows(held[~is_omr], det)},
                                  "omr": {"n": int(is_omr.sum()), "rows": fpr_rows(held[is_omr], det)}},
            "train_12bar_windows": {"n_train": int(len(train)), "k": int(len(tb)),
                                    "ids": sorted(tb["id"].astype(str))[:50]},
            "h4_proto_blues": {"with": fpr_rows(held, {"h4_12bar_any": det.get("h4_12bar_any", ">0")}),
                               "without": fpr_rows(no_pb, {"h4_12bar_any": det.get("h4_12bar_any", ">0")}),
                               "n_proto_blues": len(proto)},
            "copy_base_rate": copy_rates(exp), "all_voice_spans": span_rates(a.spans_dir, exp),
            "coherence": {k: nexp.get(k) for k in ("floors", "floors_strict_p25", "floor_n", "floor_omr_excluded",
                                                    "voice_bounds")},
            "trend": trend, "corpus_coherent_n": int(len(corpus))}
    os.makedirs(RESULTS, exist_ok=True)
    jp = os.path.join(RESULTS, "section5_v2.json")
    with open(jp, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, default=float)
    with open(os.path.join(RESULTS, "section5_v2.md"), "w", encoding="utf-8") as fh:
        fh.write(markdown(out))
    print(jp)


def _pct(k, n):
    return f"{k} / {n} ({100 * k / n:.2f}%)" if n else "-"


def markdown(o: dict) -> str:
    L = ["# v2 section 4.2 numbers (Amendment 6 item 9)", "", f"Manifest `{o['manifest_sha256']}`; frozen numbers "
         f"`{o['frozen_numbers']['sha256']}`; proto_blues ids: {len(o['proto_blues_ids'])}.", ""]
    for exp, e in o["experiments"].items():
        L += [f"## {exp}", "", "Held-out (val + test) binary detectors, Wilson 95% CI:", "",
              "| detector | pooled | encoded | OMR |", "|---|---|---|---|"]
        rows = {g: {r["detector"]: r for r in e["heldout_detectors"][g]["rows"]} for g in ("pooled", "encoded", "omr")}
        for d in rows["pooled"]:
            cells = []
            for g in ("pooled", "encoded", "omr"):
                r = rows[g].get(d)
                cells.append(f"{_pct(r['flagged'], r['n'])} [{r['ci95_lo']:.4f}, {r['ci95_hi']:.4f}]" if r and r["n"]
                             else "-")
            L.append(f"| `{d}` | " + " | ".join(cells) + " |")
        tw = e["train_12bar_windows"]
        L += ["", f"12-bar windows in training: {_pct(tw['k'], tw['n_train'])}.",
              f"H4 with and without proto_blues ({e['h4_proto_blues']['n_proto_blues']} records): "
              f"{e['h4_proto_blues']['with'][0]['flagged']} / {e['h4_proto_blues']['with'][0]['n']} and "
              f"{e['h4_proto_blues']['without'][0]['flagged']} / {e['h4_proto_blues']['without'][0]['n']}.", ""]
        c = e["copy_base_rate"]
        L += [f"Held-out copy base rate (eval copy check, n = {c['n']}): " + ", ".join(
            f"{k} {v['k']} ({100 * v['share']:.1f}%)" for k, v in c.items() if k.startswith(">="))]
        s = e.get("all_voice_spans")
        if s and "with_span" in s:
            r = s.get("registered_outer_voice") or {}
            L += [f"Test pieces sharing a non-formulaic 4-bar span with train (n = {s['n_test']}): all-voice "
                  f"{s['with_span']} ({100 * s['share']:.1f}%; copy-free {s['copy_free']}); registered outer-voice "
                  f"bar_spans {r.get('with_span')} of {r.get('n')}."]
        coh = e["coherence"]
        L += ["", f"Coherence floors {coh['floors']}, strict {coh['floors_strict_p25']}, voice bounds "
              f"{coh['voice_bounds']} (val n = {coh['floor_n']}, OMR excluded {coh['floor_omr_excluded']}).", "",
              f"Trend fits (coherent corpus n = {e['corpus_coherent_n']}):", "",
              "| metric | n | years | slope/decade | endpoint | endpoint 95% upper |", "|---|---|---|---|---|---|"]
        for m, t in e["trend"].items():
            if m.startswith("_") or not isinstance(t, dict) or "slope_per_decade" not in t:
                continue
            L.append(f"| `{m}` | {t['n']} | {t['years'][0]:.0f}-{t['years'][1]:.0f} | {t['slope_per_decade']:.4g} | "
                     f"{t['pred_endpoint']:.4g} | {t['pred_endpoint_hi95']:.4g} |")
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()

"""Bounds for the H4 blue-note hash-seed limitation (director, 2026-12-01): measures only, changes nothing.

Input: the scan (scripts/blue_tiebreak_scan.py), which lists per run or build split the pieces whose blue-note
rates depend on the order of Chord.spells. For each such piece this script recomputes h4_blue{3,5,7,any}_per100
under PYTHONHASHSEED 0..9 (one subprocess per seed, the detector code unchanged) and with the spellings sorted
ascending and descending, and checks that the value each report actually used (its cache file) is one of them.
Then, per report, it bounds every statistic that reads these columns:
  * primary[arm].hypotheses.H4.secondary mean_model / mean_corpus (blue_any, blue3, blue7);
  * the features classifier (section 15): share_above and mean_p per group, rescored with each piece's seed-min
    and seed-max rows (only the blue columns change; threshold and fit are the report's);
  * the corpus feature tables behind base rates: the mean of each blue column per split.
Bounds are conservative: every affected piece of a group's runs counts, with the report's population size as the
denominator (a piece outside the analysis population only widens the interval).

    uv run python -I scripts/blue_tiebreak_bounds.py --scan SCAN.json --out OUT.json [--seeds 10] REPORT_JSON...
"""

from __future__ import annotations

import argparse
import dataclasses
import glob
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd

COLS = ["h4_blue3_per100", "h4_blue5_per100", "h4_blue7_per100", "h4_blue_any_per100"]
SECONDARY = ["h4_blue_any_per100", "h4_blue3_per100", "h4_blue7_per100"]  # the prereg H4 secondary list


def _items(spec: dict, ids: set[str]):
    from mteval.io import iter_jsonl, iter_run

    if spec["kind"] == "run":
        return [it for it in iter_run(spec["dir"]) if it.id in ids]
    return [it for it in iter_jsonl(spec["path"], spec["experiment"] or None) if it.id in ids and it.abc]


def _blues(item, order: str | None) -> list[float]:
    from mtcoh.coherence import check_length
    from mteval.extract import scored_piece
    from mteval.features.harmony import blues_features
    from mteval.theory import Analysis

    piece = scored_piece(item)
    check_length(piece)
    a = Analysis(piece)
    if order:
        a.__dict__["chords"] = [dataclasses.replace(c, spells=tuple(sorted(c.spells, reverse=order == "desc")))
                                for c in a.chords]
    out = blues_features(a)
    return [float(out[k]) for k in COLS]


def worker(job_path: str, order: str | None) -> None:
    job = json.load(open(job_path, encoding="utf-8"))
    res = {}
    for key, spec in job.items():
        for it in _items(spec, set(spec["ids"])):
            res[f"{key}|{it.id}"] = _blues(it, order)
    json.dump(res, sys.stdout)


_ROWS: dict[str, pd.DataFrame] = {}


def cache_rows(spec: dict) -> pd.DataFrame:
    k = spec.get("dir") or spec.get("features")
    if k not in _ROWS:
        _ROWS[k] = _cache_rows(spec)
    return _ROWS[k]


def _cache_rows(spec: dict) -> pd.DataFrame:
    from mteval.extract import load

    if spec["kind"] == "run":
        import mteval.report as R

        return load(R._cache(spec["dir"], f"features_v{R.FEATURE_VERSION}.parquet")).set_index("id")
    return load(spec["features"]).set_index("id")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("reports", nargs="+")
    ap.add_argument("--scan", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--worker", help=argparse.SUPPRESS)
    ap.add_argument("--order", help=argparse.SUPPRESS)
    ap.add_argument("--feature-dir", default="out/build_v2", help="build feature tables (main1909; calib1890 below)")
    a = ap.parse_args(argv)
    if a.worker:
        worker(a.worker, a.order)
        return 0
    scan = json.load(open(a.scan, encoding="utf-8"))
    job = {}
    for name, r in scan["runs"].items():
        if not r.get("sensitive_ids"):
            continue
        if r["dir"].startswith("split:"):
            _, path, exp = r["dir"][6:].split("=", 2)
            split = name.rsplit("-", 1)[-1]  # build-<exp>-<split> or build-reference_post1911
            fdir = a.feature_dir if exp == "main1909" or split == "reference_post1911" else os.path.join(
                a.feature_dir, exp)
            job[name] = {"kind": "split", "path": path, "experiment": exp, "ids": r["sensitive_ids"],
                         "features": os.path.join(fdir, f"features_{split}.parquet")}
        else:
            job[name] = {"kind": "run", "dir": r["dir"], "ids": r["sensitive_ids"]}
    jp = a.out + ".job.json"
    json.dump(job, open(jp, "w", encoding="utf-8"))
    variants: dict[str, list[list[float]]] = {}
    me = os.path.abspath(__file__)
    procs = []
    for v in [f"seed{s}" for s in range(a.seeds)] + ["asc", "desc"]:  # one process per variant, run together
        env = dict(os.environ)
        cmd = [sys.executable, "-I", me, "--worker", jp, "--scan", a.scan, "--out", a.out, *a.reports]
        if v.startswith("seed"):
            env["PYTHONHASHSEED"] = v[4:]
        else:
            cmd += ["--order", v]
            env["PYTHONHASHSEED"] = "0"
        procs.append((v, subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, text=True)))
    for v, pr in procs:
        so, _ = pr.communicate()
        if pr.returncode:
            raise SystemExit(f"variant {v} failed ({pr.returncode})")
        got = json.loads(so)
        for k, vals in got.items():
            variants.setdefault(k, []).append(vals)
        print(f"variant {v}: {len(got)} pieces", file=sys.stderr, flush=True)
    # per piece: cached value, min, max; the cached value must be one of the realisations
    piece = {}
    not_realised = []
    for key, spec in job.items():
        cr = cache_rows(spec)
        for pid in spec["ids"]:
            vs = np.array(variants[f"{key}|{pid}"])
            cached = np.array([float(cr.loc[pid, c]) for c in COLS])
            if not any(np.array_equal(cached, x) for x in vs):
                not_realised.append(f"{key}|{pid}")
            piece[f"{key}|{pid}"] = {"cached": cached.tolist(), "min": vs.min(0).tolist(), "max": vs.max(0).tolist(),
                                     "n_distinct": len({tuple(x) for x in vs})}
    out = {"note": __doc__.split("\n\n")[0], "seeds": a.seeds, "pieces": len(piece),
           "cached_not_among_realisations": not_realised, "per_run": {}, "reports": {}, "splits": {}}
    for key, spec in job.items():
        ps = [piece[f"{key}|{p}"] for p in spec["ids"]]
        out["per_run"][key] = {"affected": len(ps), **{
            c: [min(p["min"][i] for p in ps), max(p["max"][i] for p in ps)] for i, c in enumerate(COLS)},
            "max_abs_change_blue_any": max(max(p["max"][3] - p["cached"][3], p["cached"][3] - p["min"][3])
                                           for p in ps)}
    # base-rate / corpus feature tables: mean of each blue column per split
    for key, spec in job.items():
        if spec["kind"] != "split":
            continue
        cr = cache_rows(spec)
        n = len(cr)
        ps = [piece[f"{key}|{p}"] for p in spec["ids"]]
        out["splits"][key] = {"n": n, "affected": len(ps), **{c: {
            "mean": float(cr[c].mean()),
            "lo": float(cr[c].mean() + sum(p["min"][i] - p["cached"][i] for p in ps) / n),
            "hi": float(cr[c].mean() + sum(p["max"][i] - p["cached"][i] for p in ps) / n)} for i, c in enumerate(COLS)}}
    # reports
    from mteval.classifier import load as load_clf

    for rp in a.reports:
        rep = json.load(open(rp, encoding="utf-8"))
        exp = rep.get("experiment")
        sizes = (rep.get("analysis_population") or {}).get("sizes") or {}
        groups: dict[str, list[str]] = {}
        for d in rep.get("runs") or {}:
            name = os.path.basename(os.path.normpath(d))
            arm = name.split("-")[3] if name.startswith(("gen-", "sel-")) else "A_scores_only"
            groups.setdefault(f"model:{arm}", []).append(name)
        for bn, v in (rep.get("baseline_dirs") or {}).items():
            for d in (v.get("dirs", []) if isinstance(v, dict) else []):
                groups.setdefault(bn, []).append(os.path.basename(os.path.normpath(d)))
        groups["corpus"] = [f"build-{exp}-train"]
        groups["heldout_pre1910"] = [f"build-{exp}-test"]
        aff = {g: [(k, pid) for k in names if k in job for pid in job[k]["ids"]] for g, names in groups.items()}
        rr = {"secondary": {}, "classifier": {}}
        for arm, r in (rep.get("primary") or {}).items():
            sec = ((r.get("hypotheses") or {}).get("H4") or {}).get("secondary") or {}
            for which, g in (("mean_model", f"model:{arm}"), ("mean_corpus", "corpus")):
                n = sizes.get(g) or r.get("n")
                for c in SECONDARY:
                    val = (sec.get(c) or {}).get(which)
                    if val is None or not n:
                        continue
                    i = COLS.index(c)
                    ps = [piece[f"{k}|{p}"] for k, p in aff.get(g, [])]
                    rr["secondary"].setdefault(arm, {}).setdefault(c, {})[which] = {
                        "value": val, "affected": len(ps), "n": n,
                        "lo": val + sum(p["min"][i] - p["cached"][i] for p in ps) / n,
                        "hi": val + sum(p["max"][i] - p["cached"][i] for p in ps) / n}
        for cname, c in (rep.get("classifiers") or {}).items():
            if c.get("kind") != "features":
                continue
            paths = glob.glob(os.path.join("out", "v2", cname))
            if not paths:
                rr["classifier"][cname] = {"error": "classifier file not found"}
                continue
            clf = load_clf(paths[0])
            thr = c["threshold"]
            ent = {}
            for g, share in (c.get("share_above") or {}).items():
                lst = aff.get(g, [])
                n = sizes.get(g) if g != "heldout_pre1910" else None
                if not lst or share is None:
                    ent[g] = {"affected": 0, "share_above": share, "mean_p": c.get("mean_p", {}).get(g)}
                    continue
                rows_c, rows_lo, rows_hi = [], [], []
                for k, pid in lst:
                    base = cache_rows(job[k]).loc[[pid]].reset_index()
                    p = piece[f"{k}|{pid}"]
                    rows_c.append(base)
                    lo, hi = base.copy(), base.copy()
                    lo[COLS], hi[COLS] = [p["min"]], [p["max"]]
                    rows_lo.append(lo)
                    rows_hi.append(hi)
                sc = clf.score(pd.concat(rows_c))
                slo = np.minimum(clf.score(pd.concat(rows_lo)), clf.score(pd.concat(rows_hi)))
                shi = np.maximum(clf.score(pd.concat(rows_lo)), clf.score(pd.concat(rows_hi)))
                if n is None:
                    n = len(cache_rows(job[lst[0][0]])) if lst else None
                down = int(((sc >= thr) & (slo < thr)).sum())
                up = int(((sc < thr) & (shi >= thr)).sum())
                mp = c.get("mean_p", {}).get(g)
                ent[g] = {"affected": len(lst), "n": n, "share_above": share,
                          "share_lo": share - down / n, "share_hi": share + up / n, "mean_p": mp,
                          "mean_p_lo": mp + float((slo - sc).sum()) / n if mp is not None else None,
                          "mean_p_hi": mp + float((shi - sc).sum()) / n if mp is not None else None,
                          "max_abs_score_change": float(np.max(np.maximum(shi - sc, sc - slo)))}
            rr["classifier"][cname] = {"threshold": thr, "groups": ent,
                                       "note": "threshold, AUC, TPR and FPR were fitted once on build features that "
                                               "include seed-dependent blue columns; not refitted"}
        out["reports"][os.path.basename(os.path.dirname(rp))] = rr
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({"pieces": out["pieces"], "not_realised": len(not_realised)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

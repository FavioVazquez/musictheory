"""`eval report`: apply the pre-registered protocol (prereg.json) to frozen generations.

Order of operations (fixed):
  1. verify the run's frozen hash manifest (rule 4: generations are committed before scoring);
  2. features for model samples and baselines (cached next to each run);
  3. copy detection; samples with a copied span >= the pre-registered bar count are disqualified and excluded
     from every feature test (their share is reported);
  4. derived metrics (coherence floor from held-out real pieces; coherent modernism);
  5. primary tests per confirmatory arm: model vs training corpus and vs the best baseline per metric,
     one-sided permutation tests, Holm across H1-H6 within each comparison, clustered bootstrap CIs;
  6. co-occurrence, coherence, trend extrapolation, originality report, classifier scores;
  7. the success checklist; everything written to report.json and report.md.
"""

from __future__ import annotations

import hashlib
import json
import multiprocessing as mp
import os
from datetime import date

import numpy as np
import pandas as pd

from . import stats
from .copying import CopyIndex, longest_copy, originality, point_set
from .extract import extract, load, save
from .features import FEATURE_VERSION
from .freezing import (CACHE_DIR, EVAL_DIR, FROZEN_DIR, _git, _sha_file, check_frozen, freeze,  # noqa: F401
                       hash_manifest, manifest_path, run_name)
from .io import default_workers, iter_run
from .piece import parse_abc

# ---------------------------------------------------------------------------------------------- freezing

def check_counts(counts: dict[str, int], prereg: dict) -> list[str]:
    """Confirmatory arms must have exactly the pre-registered number of samples per training seed."""
    errs = []
    for key, n in counts.items():
        arm, seed = key.split("|", 1)
        info = prereg["arms"].get(arm, {})
        if not info.get("confirmatory"):
            continue
        want = prereg["selection_C"]["keep_per_seed"] if arm == "C" else prereg["n_samples_per_arm_per_seed"]
        if n != want:
            errs.append(f"arm {arm} train_seed {seed}: {n} samples, pre-registered {want}")
    return errs


def select_experiment(t: pd.DataFrame, experiment: str | None) -> pd.DataFrame:
    """Rows of a whole-build feature table that belong to `experiment` (its comma-separated `experiments` field)."""
    if "experiments" not in t or not experiment:
        return t
    return t[t["experiments"].fillna("").astype(str).apply(lambda v: experiment in [x.strip() for x in v.split(",")])]


def run_provenance(prereg_path: str, build_dir: str | None) -> dict:
    out = {"prereg_sha256": _sha_file(prereg_path)}
    rc, head = _git(EVAL_DIR, "rev-parse", "HEAD")
    out["code_sha"] = head if rc == 0 else None
    rc, st = _git(EVAL_DIR, "status", "--porcelain", "--", ".")
    # untracked Claude Code harness state under eval/.claude/ (subagent memory notes, never imported) is listed, not
    # counted; any other change or untracked file, code or data, still makes the tree unclean
    lines = [ln for ln in st.splitlines() if ln.strip()]
    harness = [ln[3:] for ln in lines if ln.startswith("?? ") and ln[3:].startswith("eval/.claude/")]
    out["eval_tree_clean"] = rc == 0 and len(lines) == len(harness)
    out["eval_tree_ignored_untracked"] = harness
    rc, _ = _git(os.path.dirname(os.path.abspath(prereg_path)), "diff", "--quiet", "HEAD", "--",
                 os.path.basename(prereg_path))
    out["prereg_committed_unchanged"] = rc == 0
    if build_dir:
        for name in ("manifest.json", "MANIFEST.json", "manifest.yaml"):
            p = os.path.join(build_dir, name)
            if os.path.exists(p):
                out["build_manifest"] = p
                out["build_manifest_sha256"] = _sha_file(p)
                break
        else:
            out["build_manifest"] = "not found"
    out["protocol"] = protocol_provenance(os.path.dirname(EVAL_DIR))
    return out


def protocol_provenance(repo: str) -> dict:
    """The human-readable protocol as it stood at analysis time: docs/PREREGISTRATION.md may only grow by appended
    amendments, so check that the text above "## Amendments" is the frozen text (sha256 in docs/FREEZE.md, computed
    on the file as frozen, whose Amendments section read "(none yet)") and list the amendment headings."""
    import re

    md, fz = os.path.join(repo, "docs", "PREREGISTRATION.md"), os.path.join(repo, "docs", "FREEZE.md")
    if not os.path.exists(md):
        return {"path": None, "note": "docs/PREREGISTRATION.md not found"}
    text = open(md, encoding="utf-8").read()
    rc, _ = _git(repo, "diff", "--quiet", "HEAD", "--", "docs/PREREGISTRATION.md")
    out = {"path": "docs/PREREGISTRATION.md", "sha256": _sha_file(md), "committed_unchanged": rc == 0,
           "amendments": re.findall(r"^### (Amendment .*)$", text, flags=re.M)}
    m = re.search(r"`docs/PREREGISTRATION\.md` \(sha256 `([0-9a-f]{64})`\)", open(fz).read()) \
        if os.path.exists(fz) else None
    i = text.find("\n## Amendments\n")
    if m and i >= 0:
        as_frozen = text[:i] + "\n## Amendments\n\n(none yet)\n"
        out["frozen_sha256"] = m.group(1)
        out["frozen_text_unchanged"] = hashlib.sha256(as_frozen.encode("utf-8")).hexdigest() == m.group(1)
    else:
        out["frozen_text_unchanged"] = None
    return out


# ---------------------------------------------------------------------------------------------- loading


def _cache(run_dir: str, name: str) -> str:
    """Caches keyed by the run's index hash, under eval/out/runs/ (never inside the model lane's runs/)."""
    sdir = os.path.join(run_dir, "samples") if os.path.isdir(os.path.join(run_dir, "samples")) else run_dir
    idx = os.path.join(sdir, "index.jsonl")
    tag = _sha_file(idx)[:16] if os.path.exists(idx) else hashlib.sha256(run_dir.encode()).hexdigest()[:16]
    return os.path.join(CACHE_DIR, f"{run_name(run_dir)}_{tag}", name)


def run_features(run_dir: str, workers: int | None = None) -> pd.DataFrame:
    cache = _cache(run_dir, f"features_v{FEATURE_VERSION}.parquet")
    if os.path.exists(cache):
        return load(cache)
    df = extract(list(iter_run(run_dir)), workers=workers)
    save(df, cache)
    return df


_INDEX: CopyIndex | None = None


def _copy_one(item):
    from .extract import scored_piece

    try:
        r = longest_copy(scored_piece(item), _INDEX)
        return {"id": item.id, "copy_notes": r.longest_notes, "copy_bars": r.longest_bars,
                "copy_source": r.longest_source, "candidates": json.dumps(r.candidates[:20])}
    except Exception as e:  # noqa: BLE001
        return {"id": item.id, "copy_notes": np.nan, "copy_bars": np.nan, "copy_source": None,
                "candidates": "[]", "copy_error": str(e)[:200]}


def run_copies(run_dir: str, index: CopyIndex, index_path: str, workers: int | None = None) -> pd.DataFrame:
    tag = _sha_file(index_path)[:10]
    cache = _cache(run_dir, f"copies_{tag}.parquet")
    if os.path.exists(cache):
        return load(cache)
    global _INDEX
    _INDEX = index
    items = list(iter_run(run_dir))
    workers = default_workers(workers)
    if workers == 1 or len(items) < 16:
        rows = [_copy_one(x) for x in items]
    else:
        with mp.get_context("fork").Pool(workers) as pool:
            rows = list(pool.imap(_copy_one, items, chunksize=8))
    df = pd.DataFrame(rows)
    save(df, cache)
    return df


# ---------------------------------------------------------------------------------------------- derived metrics


COPY_FREE_KEY = "heldout_copy_free"  # v2 Amendment 6 item 10


def load_copy_free(path: str, experiment: str, entry: dict, manifest_sha256: str | None = None) -> set[str]:
    """v2 Amendment 6 item 10: the copy-free held-out ids of one experiment, i.e. the experiment's `test` records that
    share no non-formulaic 4-bar span with its training split (the data lane's registered `build_scores.bar_spans`).
    The file is {"experiment", "manifest_sha256", "counts": {id: number of train records sharing such a span}}; it must
    be the file the protocol pins (entry["files"][experiment]["sha256"]), else SystemExit."""
    files = (entry or {}).get("files") or {}
    want = (files.get(experiment) or {}).get("sha256")
    if not want:
        raise SystemExit(f"protocol heldout.copy_free has no pinned file for {experiment} (Amendment 6 item 10)")
    raw = open(path, "rb").read()
    got = hashlib.sha256(raw).hexdigest()
    if got != want:
        raise SystemExit(f"{path}: sha256 {got[:12]}... differs from the pinned {want[:12]}... (Amendment 6 item 10)")
    d = json.loads(raw)
    if d.get("experiment") != experiment:
        raise SystemExit(f"{path}: experiment {d.get('experiment')!r}, the report is {experiment!r}")
    if manifest_sha256 and d.get("manifest_sha256") != manifest_sha256:
        raise SystemExit(f"{path}: built on manifest {str(d.get('manifest_sha256'))[:12]}..., the pin is "
                         f"{manifest_sha256[:12]}...")
    counts = d.get("counts")
    if not isinstance(counts, dict) or not counts:
        raise SystemExit(f"{path}: needs a non-empty 'counts' {{id: n}} map")
    return {str(k) for k, v in counts.items() if int(v) == 0}


def drop_sources(df: pd.DataFrame, prefixes) -> pd.DataFrame:
    """Rows whose `source` is not one of `prefixes` (a prefix matches `omr` and `omr:<engine>`). A table without a
    `source` column (generated pools) is returned whole."""
    if not prefixes or "source" not in df:
        return df
    src = df["source"].fillna("").astype(str)
    bad = pd.Series(False, index=df.index)
    for p in prefixes:
        bad |= (src == p) | src.str.startswith(f"{p}:")
    return df[~bad]


def drop_ids(df: pd.DataFrame, ids) -> pd.DataFrame:
    return df[~df["id"].astype(str).isin(set(ids))] if ids and "id" in df else df


def coherence_floors(heldout: pd.DataFrame, prereg: dict, percentile: float | None = None) -> dict[str, float]:
    """The coherence floors: the `floor_percentile_of_heldout` (or `percentile`) of the floor split, without the sources
    the protocol excludes from the floors (v2 section 8: OMR pieces; phase one excludes none)."""
    coh = prereg["coherence"]
    q = (coh["floor_percentile_of_heldout"] if percentile is None else percentile) / 100
    heldout = drop_sources(heldout, coh.get("floor_sources_excluded") or [])
    return {m: float(heldout[m].quantile(q)) for m in coh["metrics"] if m in heldout}


def add_derived(df: pd.DataFrame, floors: dict[str, float]) -> pd.DataFrame:
    df = df.copy()
    ok = np.ones(len(df), dtype=bool)
    for m, f in floors.items():
        ok &= (df[m].fillna(-np.inf) >= f).to_numpy()
    ok &= (df.get("empty", 0) == 0).to_numpy() if "empty" in df else ok
    df["coherence_ok"] = ok.astype(float)
    lkc = df["h6_local_key_clarity"] if "h6_local_key_clarity" in df else pd.Series(np.nan, index=df.index)
    df["h6_coherent_tonal_ambiguity"] = np.where(ok, 1.0 - lkc.fillna(1.0), 0.0)
    return df


def cooccurrence(df: pd.DataFrame, corpus: pd.DataFrame, prereg: dict) -> pd.Series:
    pct = prereg["elevated_percentile"] / 100
    hyp = {h["id"]: h["primary"] for h in prereg["hypotheses"]}
    count = np.zeros(len(df))
    for hid in prereg["cooccurrence"]["hypotheses"]:
        m = hyp[hid]
        thr = corpus[m].quantile(pct)
        count += (df[m].fillna(-np.inf) > thr).to_numpy()
    return pd.Series(count, index=df.index)


def _clusters(df: pd.DataFrame, keys: list[str]) -> list[np.ndarray] | None:
    out = []
    for k in keys:
        if k in df and df[k].notna().any():
            out.append(pd.factorize(df[k].astype(str))[0])
    return out or None


# ---------------------------------------------------------------------------------------------- comparisons


def compare(x: pd.DataFrame, y: pd.DataFrame, metric: str, prereg: dict, x_cl, y_cl=None) -> dict:
    xv = x[metric].to_numpy(float) if metric in x else np.array([])
    yv = y[metric].to_numpy(float) if metric in y else np.array([])
    p = stats.perm_test_greater(xv, yv, prereg["n_perm"], seed=prereg["stat_seed"])
    est, lo, hi = stats.bootstrap_diff_ci(xv, yv, x_cl, y_cl, prereg["n_boot"], seed=prereg["stat_seed"])
    return {"metric": metric, "mean_x": float(np.nanmean(xv)) if len(xv) else np.nan,
            "mean_y": float(np.nanmean(yv)) if len(yv) else np.nan, "diff": est, "ci_lo": lo, "ci_hi": hi, "p": p,
            "cliffs_delta": stats.cliffs_delta(xv, yv), "rate_ratio": stats.rate_ratio(xv, yv),
            "n_x": int(np.isfinite(xv).sum()), "n_y": int(np.isfinite(yv).sum())}


def _classifier_entries(paths, model_k, bases_k, heldout, args) -> dict:
    """Share above threshold and mean score of each group, per trained classifier file (section 12 / v2 section 15)."""
    out = {}
    for path in paths:
        from .classifier import load as load_clf
        from .classifier import sequence_tokens

        clf = load_clf(path)
        entry = {"kind": clf.kind, "threshold": clf.threshold, "metrics": clf.metrics, "share_above": {}}
        groups = [("model:" + str(a), gm) for a, gm in model_k.groupby("arm")] + list(bases_k.items())
        groups.append(("heldout_pre1910", heldout))
        for name, df in groups:
            if clf.kind == "features":
                s = clf.score(df)
            else:
                from .extract import scored_piece

                its = _texts_for(df, args, name)
                s = clf.score([sequence_tokens(scored_piece(t)) for t in its]) if its else np.array([])
            entry["share_above"][name] = float((s >= clf.threshold).mean()) if len(s) else None
            entry.setdefault("mean_p", {})[name] = float(np.mean(s)) if len(s) else None
        out[os.path.basename(path)] = entry
    return out


def build_report(args) -> dict:
    prereg = json.load(open(args.prereg, encoding="utf-8"))
    alpha = prereg["alpha"]
    rep: dict = {"created": date.today().isoformat(), "prereg_version": prereg["version"],
                 "experiment": args.experiment, "runs": {}, "notes": [],
                 "provenance": run_provenance(args.prereg, getattr(args, "build_dir", None))}
    v2 = getattr(args, "protocol_v2", None)
    if v2 is not None:  # v2: the protocol was verified from main (docs/v2 prereg + amendments) by report_v2; the
        # prereg file given here is that verified overlay, written next to the report
        rep["provenance"]["prereg_committed_unchanged"] = bool(v2.get("verified"))
        rep["provenance"]["protocol"] = v2
    # 1. freeze check (git-tracked manifest) and pre-registered sample counts
    confirmatory_seen = False
    for rd in args.runs:
        ok, msg, info = check_frozen(rd, getattr(args, "frozen_dir", None))
        rep["runs"][rd] = {"frozen": ok, "frozen_check": msg, **info}
        arms = {str(it.meta.get("arm")) for it in iter_run(rd)}
        confirmatory_seen |= any(prereg["arms"].get(a, {}).get("confirmatory") for a in arms)
        if not ok and not args.allow_unfrozen:
            raise SystemExit(f"{rd}: not frozen ({msg}). Run `eval freeze {rd}`, commit eval/frozen/, then report.")
        if ok:
            errs = check_counts(info.get("counts", {}), prereg)
            rep["runs"][rd]["count_errors"] = errs
            if errs and not args.allow_unfrozen:
                raise SystemExit(f"{rd}: sample counts differ from the pre-registration: {errs}")
    if args.allow_unfrozen:
        if confirmatory_seen and not getattr(args, "dev", False):
            raise SystemExit("--allow-unfrozen refuses runs containing confirmatory arms (A, B, C); add --dev only "
                             "for development on synthetic data")
        rep["notes"].append("--allow-unfrozen: NOT a pre-registered analysis (development or baseline-only run)")
    pin = (prereg.get("data_build") or {}).get("manifest_sha256")
    if pin:  # the analysis is tied to the pre-registered data build (its manifest.json, via --build-dir)
        got = rep["provenance"].get("build_manifest_sha256")
        if got != pin:
            msg = (f"data build manifest sha256 {got or 'unknown (no --build-dir)'} differs from the pre-registered "
                   f"{prereg['data_build'].get('version', '')} manifest {pin}")
            if not args.allow_unfrozen:
                raise SystemExit(msg + ": pass --build-dir <the pre-registered build>")
            rep["notes"].append(msg + ": NOT a pre-registered analysis")
    if not (rep["provenance"]["eval_tree_clean"] and rep["provenance"]["prereg_committed_unchanged"]):
        rep["notes"].append("eval/ has uncommitted changes or prereg.json differs from HEAD: not a frozen analysis")

    corpus = load(args.corpus_features)
    heldout = load(args.heldout_features)  # test split: comparisons and FPRs
    floor_src = load(args.floor_features) if getattr(args, "floor_features", None) else heldout  # val split
    if str(prereg.get("feature_version")) != FEATURE_VERSION:
        raise SystemExit(f"prereg feature_version {prereg.get('feature_version')} != code {FEATURE_VERSION}")
    for nm, t in (("corpus", corpus), ("heldout", heldout), ("floor", floor_src)):
        got = set(t["feature_version"].astype(str)) if "feature_version" in t else {"?"}
        if got != {FEATURE_VERSION}:
            raise SystemExit(f"{nm} feature table has feature_version {sorted(got)}, code is {FEATURE_VERSION}: "
                             "recompute it (eval baserates --force)")
    # the experiment's own records (PREREGISTRATION.md: an experiment is selected by each record's `experiments`
    # field); the feature tables cover the whole build, and calib1890 is a subset of it
    sizes_in = {nm: len(t) for nm, t in (("corpus", corpus), ("heldout", heldout), ("floor", floor_src))}
    corpus, heldout, floor_src = (select_experiment(t, args.experiment) for t in (corpus, heldout, floor_src))
    rep["experiment_selection"] = {nm: {"table_rows": sizes_in[nm], "experiment_rows": len(t)}
                                   for nm, t in (("corpus", corpus), ("heldout", heldout), ("floor", floor_src))}
    if not getattr(args, "floor_features", None):
        rep["notes"].append("coherence floors computed from --heldout-features (no --floor-features/val given)")
    # v2 sensitivities (section 16): records of the excluded sources leave every real-music table (corpus, held-out,
    # floor split; baseline pools below); the strict-coherence report moves the floor percentile
    excl = list(getattr(args, "exclude_sources", None) or [])
    if excl:
        before = {nm: len(t) for nm, t in (("corpus", corpus), ("heldout", heldout), ("floor", floor_src))}
        corpus, heldout, floor_src = (drop_sources(t, excl) for t in (corpus, heldout, floor_src))
        rep["population_filters"] = {"exclude_sources": excl, "removed": {
            nm: before[nm] - len(t) for nm, t in (("corpus", corpus), ("heldout", heldout), ("floor", floor_src))}}
    pct = getattr(args, "floor_percentile", None)
    floors = coherence_floors(floor_src, prereg, percentile=pct)
    if getattr(args, "check_floors", None):  # v2: the computed floors must be the frozen numbers (refuses early)
        floors = args.check_floors(floors)
    rep["coherence_floors"] = floors
    rep["coherence_floor_rule"] = {"percentile": pct if pct is not None else
                                   prereg["coherence"]["floor_percentile_of_heldout"],
                                   "sources_excluded": prereg["coherence"].get("floor_sources_excluded") or []}
    corpus = add_derived(corpus, floors)
    heldout = add_derived(heldout, floors)

    index = CopyIndex.load(args.index) if args.index else None
    dq_bars = prereg["copy"]["disqualify_bars"]

    def prep(run_dir: str, label: str) -> pd.DataFrame:
        df = run_features(run_dir, args.workers)
        if index is not None:
            cp = run_copies(run_dir, index, args.index, args.workers)
            df = df.merge(cp, on="id", how="left")
            df["copy_disqualified"] = (df["copy_bars"].fillna(0) >= dq_bars).astype(float)
        else:
            df["copy_disqualified"] = np.nan
        df = add_derived(df, floors)
        df["group"] = label
        df["run"] = run_dir  # provenance only (example paths); never read by a test
        return df

    model = pd.concat([prep(rd, "model") for rd in args.runs], ignore_index=True)
    if "arm" not in model:
        model["arm"] = "A"
    bases = {}
    base_arms: dict[str, str] = {}
    rep["baseline_dirs"] = {}
    for spec in args.baseline or []:  # a repeated NAME concatenates its dirs (one dir per baseline seed 101-103)
        scope, name, rd = parse_baseline_spec(spec)
        if name in base_arms and base_arms[name] != scope:
            raise SystemExit(f"baseline {name}: scoped {base_arms[name]!r} and {scope!r}; one name has one scope")
        base_arms[name] = scope
        rep["baseline_dirs"].setdefault(name, {"scope": scope, "dirs": []})["dirs"].append(rd)
        ok, msg, _ = check_frozen(rd, getattr(args, "frozen_dir", None))  # section 3: kept runs frozen before scoring
        rep["baseline_dirs"][name].setdefault("frozen_check", []).append(msg)
        if not ok and not args.allow_unfrozen:
            raise SystemExit(f"baseline {name}: {rd} not frozen ({msg}). Run `eval freeze`, commit eval/frozen/.")
        if next(iter_run(rd), None) is None:  # e.g. an arm C null pool of which the NLL floor kept nothing
            rep["notes"].append(f"baseline {name}: {rd} holds 0 pieces")
            continue
        df = prep(rd, name)
        if excl:  # real-music pools (real_continuation, heldout_pool) carry their records' sources
            n0 = len(df)
            df = drop_sources(df, excl)
            if n0 != len(df):
                rep["population_filters"]["removed"][f"baseline:{name}"] = (
                    rep["population_filters"]["removed"].get(f"baseline:{name}", 0) + n0 - len(df))
        bases[name] = pd.concat([bases[name], df], ignore_index=True) if name in bases else df

    # 3. copy summary, then exclusion
    rep["copy"] = {}
    for name, df in [("model:" + str(a), g) for a, g in model.groupby("arm")] + list(bases.items()):
        rep["copy"][name] = {"n": int(len(df)), "disqualified_share": float(np.nanmean(df["copy_disqualified"]))
                             if df["copy_disqualified"].notna().any() else None,
                             "copy_bars_median": float(df["copy_bars"].median()) if "copy_bars" in df else None,
                             "copy_bars_max": float(df["copy_bars"].max()) if "copy_bars" in df else None}

    # pieces the per-piece length cap turned into extraction errors (implementation note piece_length_cap)
    from .extract import MAX_PIECE_QUARTERS
    capped = []
    for name, df in [("model:" + str(a), g) for a, g in model.groupby("arm")] + list(bases.items()):
        if "error" in df:
            for _, r in df[df["error"].astype(str).str.startswith("PieceTooLong")].iterrows():
                capped.append({"group": name, "id": str(r["id"]),
                               "quarters": float(str(r["error"]).split(":", 1)[1].split()[0])})
    rep["piece_length_cap"] = {"cap_quarters": MAX_PIECE_QUARTERS, "rows": capped}

    def keep(df):
        return df[(df["copy_disqualified"] != 1) & (df.get("error", "") == "")] if "error" in df else \
            df[df["copy_disqualified"] != 1]

    model_k = keep(model)
    bases_k = {k: keep(v) for k, v in bases.items()}
    # analysis population: pieces passing the coherence floor, applied identically to every group (noise is
    # maximally "syncopated" and "atonal", so incoherent pieces would decide the baseline comparison)
    pop = prereg.get("analysis_population", "all")
    rep["analysis_population"] = {"rule": pop, "sizes": {}}
    if pop == "coherent":
        min_n = prereg.get("min_coherent_baseline_n", 100)
        model_k = model_k[model_k["coherence_ok"] == 1]
        corpus = corpus[corpus["coherence_ok"] == 1]
        kept = {}
        for k, v in bases_k.items():
            v = v[v["coherence_ok"] == 1]
            rep["analysis_population"]["sizes"][k] = int(len(v))
            real = "arm" in v and len(v) and set(v["arm"].astype(str)) <= set(REAL_POOLS)
            if len(v) >= min_n or (real and len(v) > 0):  # real-music pools: n is fixed by the prompts/split
                kept[k] = v
            else:
                rep["notes"].append(f"baseline {k}: {len(v)} coherent pieces < {min_n}; excluded from comparisons")
        for k in sorted(set(base_arms) - set(bases)):  # every dir of this name was empty
            rep["analysis_population"]["sizes"][k] = 0
            rep["notes"].append(f"baseline {k}: 0 coherent pieces < {min_n}; excluded from comparisons")
        bases_k = kept
        rep["analysis_population"]["sizes"]["corpus"] = int(len(corpus))
        for a, g in model_k.groupby("arm"):
            rep["analysis_population"]["sizes"][f"model:{a}"] = int(len(g))

    # 4b. arm C comparison pools (section 3): a pre-registered selected pool that was not given is *missing* (arm C
    # not evaluable); one given but with too few coherent pieces is *excluded* by the section 9 rule and listed here
    c_ref_name = prereg.get("arm_C_reference", "heldout_sel")
    c_given = sorted(bn for bn, sc in base_arms.items() if "C" in sc)
    c_missing = []
    if c_given or (model["arm"].astype(str) == "C").any():
        c_req = [f"{b}_sel" for b in prereg.get("baselines", [])] + [c_ref_name]
        c_missing = [bn for bn in c_req if bn not in c_given]
        sizes = rep["analysis_population"]["sizes"]
        min_n = prereg.get("min_coherent_baseline_n", 100)
        rows = []
        for bn in c_req + [b for b in c_given if b not in c_req]:
            df = bases.get(bn)
            per_seed = ({str(k): int(v) for k, v in df.groupby(df["train_seed"].astype(str)).size().items()}
                        if df is not None and "train_seed" in df else {})
            if bn not in c_given:
                status = "missing (not given): arm C not evaluable"
            elif bn == c_ref_name:
                status = "reference (arm C is tested against it)"
            elif bn in bases_k:
                status = "in the comparison pool"
            else:
                status = f"excluded: fewer than {min_n} coherent pieces (section 9)"
            rows.append({"name": bn, "given": bn in c_given, "dirs": rep["baseline_dirs"].get(bn, {}).get("dirs", []),
                         "n": int(len(df)) if df is not None else 0, "n_per_seed": per_seed,
                         "n_coherent": sizes.get(bn) if bn in c_given else None, "status": status})
        rep["arm_C_pools"] = {"rule": "missing = a pre-registered selected pool not given (arm C not evaluable); "
                                      f"excluded = given, fewer than {min_n} coherent pieces after the copy rule "
                                      "(listed, not compared; real-music pools exempt)",
                              "reference": c_ref_name, "missing": c_missing, "rows": rows}

    # 5. primary tests
    rep["primary"] = {}
    arm_pools: dict[str, dict] = {}  # each arm's section 8 comparison pool, reused by calibration B
    cl_keys = prereg["cluster_keys"]
    for arm, g in model_k.groupby("arm"):
        arm_info = prereg["arms"].get(str(arm), {"confirmatory": False})
        x_cl = _clusters(g, cl_keys)
        res = {"confirmatory": arm_info.get("confirmatory", False), "n": int(len(g)), "hypotheses": {}}
        # comparison pool: baselines scoped to this arm (arm C: only the selection-aware null pools)
        pool = {bn: b for bn, b in bases_k.items() if str(arm) in base_arms.get(bn, "")}
        reference, ref_label = corpus, "training corpus"
        if str(arm) == "C":
            if c_ref_name in pool:
                reference, ref_label = pool.pop(c_ref_name), f"{c_ref_name} (selected held-out pool)"
            else:
                res["error"] = f"selection-aware null missing: no C-scoped baseline named {c_ref_name}"
                reference = corpus.iloc[0:0]
            if not pool:
                res["error"] = (res.get("error", "") + "; no C-scoped selected baseline pools").strip("; ")
            if [m for m in c_missing if m != c_ref_name]:
                res["error"] = (res.get("error", "") + "; selection-aware null missing (not given): "
                                + ", ".join(m for m in c_missing if m != c_ref_name)).strip("; ")
        res["reference"] = ref_label
        res["baseline_pool"] = sorted(pool)
        arm_pools[str(arm)] = dict(pool)
        p_c, p_b = {}, {}
        for h in prereg["hypotheses"]:
            m = h["primary"]
            vs_corpus = compare(g, reference, m, prereg, x_cl)
            best_name, best = None, None
            for bn, bdf in pool.items():
                if m in bdf and (best is None or np.nanmean(bdf[m]) > np.nanmean(best[m])):
                    best_name, best = bn, bdf
            vs_base = compare(g, best, m, prereg, x_cl) if best is not None else None
            if vs_base:
                vs_base["baseline"] = best_name
            res["hypotheses"][h["id"]] = {"metric": m, "vs_corpus": vs_corpus, "vs_best_baseline": vs_base,
                                          "secondary": {s: {"mean_model": float(np.nanmean(g[s])) if s in g else None,
                                                            "mean_corpus": float(np.nanmean(corpus[s])) if s in corpus
                                                            else None} for s in h["secondary"]}}
            p_c[h["id"]] = vs_corpus["p"]
            p_b[h["id"]] = vs_base["p"] if vs_base else float("nan")
        hc, hb = stats.holm(p_c), stats.holm(p_b)
        for hid, r in res["hypotheses"].items():
            r["vs_corpus"]["p_holm"] = hc[hid]
            if r["vs_best_baseline"]:
                r["vs_best_baseline"]["p_holm"] = hb[hid]
            vb = r["vs_best_baseline"]
            r["supported"] = bool(
                "error" not in res and hc[hid] < alpha and r["vs_corpus"]["ci_lo"] > 0
                and vb is not None and hb[hid] < alpha and vb["ci_lo"] > 0
            )
        # co-occurrence
        co_m = cooccurrence(g, corpus, prereg)
        co_h = cooccurrence(heldout, corpus, prereg)
        need = prereg["cooccurrence"]["min_elevated"]
        res["cooccurrence"] = {"share_model": float((co_m >= need).mean()),
                               "share_heldout": float((co_h >= need).mean()),
                               "p_vs_heldout": stats.perm_test_greater((co_m >= need).astype(float),
                                                                       (co_h >= need).astype(float),
                                                                       prereg["n_perm"], prereg["stat_seed"])}
        cf_ids = getattr(args, "copy_free_ids", None)
        if cf_ids is not None:  # v2 Amendment 6 item 10: S2 also against the copy-free held-out set
            h_cf = co_h[heldout["id"].astype(str).isin(cf_ids).to_numpy()]
            res["cooccurrence"][COPY_FREE_KEY] = {
                "n": int(len(h_cf)), "share": float((h_cf >= need).mean()) if len(h_cf) else None,
                "p": stats.perm_test_greater((co_m >= need).astype(float), (h_cf >= need).astype(float),
                                             prereg["n_perm"], prereg["stat_seed"]) if len(h_cf) else None}
        for bn, bdf in pool.items():
            co_b = cooccurrence(bdf, corpus, prereg)
            res["cooccurrence"][f"share_{bn}"] = float((co_b >= need).mean())
            res["cooccurrence"][f"p_vs_{bn}"] = stats.perm_test_greater(
                (co_m >= need).astype(float), (co_b >= need).astype(float), prereg["n_perm"], prereg["stat_seed"])
        # coherence
        g_all = keep(model)
        g_all = g_all[g_all["arm"] == arm]
        res["coherence_ok_share"] = float(g_all["coherence_ok"].mean())
        # S3 compares with the best baseline of the arm's own section 8 comparison pool (`pool`: scoped to the arm,
        # section 9 exclusions applied, arm C's reference removed), as H1-H6 and calibration B do; the other scoped
        # pools are listed for description only
        scoped = {bn: float(keep(b)["coherence_ok"].mean()) for bn, b in bases.items() if str(arm) in base_arms.get(bn, "")}
        res["coherence_ok_share_baselines"] = {bn: v for bn, v in scoped.items() if bn in pool}
        res["coherence_ok_share_not_in_pool"] = {bn: v for bn, v in scoped.items() if bn not in pool}
        res["coherence_ok_share_heldout"] = float(heldout["coherence_ok"].mean())
        rep["primary"][str(arm)] = res

    rep["examples"] = examples_section(model_k, corpus, prereg)
    rep["per_seed"] = per_seed_section(model_k, keep(model), corpus, prereg)

    # arm B against its control prompts (descriptive: does ingredient conditioning matter?)
    if "B" in rep["primary"] and (model_k["arm"] == "B0").any():
        gb, g0 = model_k[model_k["arm"] == "B"], model_k[model_k["arm"] == "B0"]
        rep["B_vs_B0"] = {h["id"]: compare(gb, g0, h["primary"], prereg, _clusters(gb, cl_keys))
                          for h in prereg["hypotheses"]}

    # calibration experiment B
    cb = prereg.get("calibration_B", {})
    if cb and args.experiment == cb.get("experiment"):
        rep["calibration_B"] = calibration_section(model_k, corpus, arm_pools, prereg, args)

    # trend extrapolation
    rep["trend"] = trend_section(corpus, model_k, prereg, args.experiment)

    # originality report (subset)
    if index is not None and args.corpus_jsonl:
        rep["originality"] = originality_section(model_k, bases_k, args, prereg, index)

    # classifiers (v2: also the descriptive sensitivity on v1.4.2's references alone, report_facts
    # classifier_references_v142)
    rep["classifiers"] = _classifier_entries(args.classifier or [], model_k, bases_k, heldout, args)
    v142 = getattr(args, "classifier_v142_refs", None)
    if v142:
        rep.setdefault("sensitivities", {})["classifiers_v142_references"] = {
            "descriptive": True,
            "text": "Section 15 classifiers retrained with v1.4.2's eval_only references alone as positives (the "
                    "phase-one pool, 176 records), against the same v2 negatives, scored on the same pools. The "
                    "primary classifiers use every v2 reference (section 2: works dated 1912-1935 only).",
            "classifiers": _classifier_entries(v142, model_k, bases_k, heldout, args)}

    rep["success"] = success_checklist(rep, prereg)
    return rep


PER_SEED_RULE = ("descriptive breakdown of the pooled analysis by training seed (the outer cluster, section 4): per arm "
                 "and train_seed, the analysed n, the coherent share of non-copy samples, and the mean of each "
                 "hypothesis' primary metric; no test, no criterion uses it")


def per_seed_section(model_k: pd.DataFrame, model_all: pd.DataFrame, corpus: pd.DataFrame, prereg: dict) -> dict:
    """Per-seed means (descriptive). model_k: analysed pieces; model_all: non-copy pieces before the coherence floor."""
    hyps = [(h["id"], h["primary"]) for h in prereg["hypotheses"]]
    out = {"rule": PER_SEED_RULE, "corpus_means": {hid: float(np.nanmean(corpus[m])) if m in corpus and len(corpus)
                                                    else None for hid, m in hyps}, "arms": {}}
    if "train_seed" not in model_k:
        out["note"] = "no train_seed column in the samples"
        return out
    for arm, g in model_k.groupby("arm"):
        rows = []
        ga = model_all[model_all["arm"] == arm] if "arm" in model_all else model_all.iloc[0:0]
        for seed in sorted(set(g["train_seed"].dropna().astype(str)) | set(ga.get("train_seed", pd.Series(
                dtype=object)).dropna().astype(str))):
            gs = g[g["train_seed"].astype(str) == seed]
            gas = ga[ga["train_seed"].astype(str) == seed] if "train_seed" in ga else ga.iloc[0:0]
            rows.append({"train_seed": seed, "n": int(len(gs)),
                         "coherent_share": float(gas["coherence_ok"].mean()) if "coherence_ok" in gas and len(gas)
                         else None,
                         "means": {hid: float(np.nanmean(gs[m])) if m in gs and len(gs) and gs[m].notna().any()
                                   else None for hid, m in hyps}})
        out["arms"][str(arm)] = rows
    return out


EXAMPLES_RULE = ("prereg section 13 as clarified by Amendment 2: per confirmatory arm, from its analysed pieces "
                 "(copies excluded, coherent population), list (a) unselected = the first 10 by sample_id, shown "
                 "first; list (b) = the top 10 by co-occurrence count of H1-H5 (ties by sample_id), labelled 'chosen "
                 "by detector score (hindsight)'; the lists may overlap; illustration only, no criterion uses them")


def examples_section(model: pd.DataFrame, corpus: pd.DataFrame, prereg: dict, k: int = 10) -> dict:
    """The pre-declared listening/rendering examples (studio lane renders them from these paths). Selection reads
    only sample ids and the co-occurrence count, never a human choice."""
    out: dict = {"rule": EXAMPLES_RULE, "arms": {}}
    paths: dict[tuple[str, str], str | None] = {}
    for rd in sorted(set(model["run"])) if "run" in model else []:
        for it in iter_run(rd):
            paths[(rd, it.id)] = it.path
    for arm, g in model.groupby("arm"):
        if not prereg["arms"].get(str(arm), {}).get("confirmatory"):
            continue
        g = g.assign(_co=cooccurrence(g, corpus, prereg).to_numpy(), _id=g["id"].astype(str))

        def rows(df):
            # pool: the run dir's basename, so a published example resolves to samples/<pool>/<file> without a path
            return [{"sample_id": r["_id"], "run": r.get("run"),
                     "pool": os.path.basename(os.path.normpath(str(r["run"]))) if r.get("run") else None,
                     "path": paths.get((r.get("run"), r["_id"])),
                     "cooccurrence_count": int(r["_co"])} for _, r in df.iterrows()]

        first = g.sort_values(["_id", "run"] if "run" in g else ["_id"]).head(k)
        top = g.sort_values(["_co", "_id"], ascending=[False, True], kind="mergesort").head(k)
        out["arms"][str(arm)] = {"first_by_id": rows(first), "top_cooccurrence": rows(top)}
    return out


def _texts_for(df: pd.DataFrame, args, name: str) -> list:
    """Items (with their index metadata, so prompt bars can be stripped) for the ids in df."""
    ids = set(df["id"])
    if name == "heldout_pre1910":
        if not args.heldout_jsonl:
            return []
        from .io import iter_jsonl

        return [it for it in iter_jsonl(args.heldout_jsonl, args.experiment) if it.id in ids and it.abc]
    # match on (run dir, id): sample ids repeat across dirs (baseline ids do not encode the seed, and a selected null
    # pool shares ids with the pool it was drawn from), so an id alone can name a piece from another group
    by_run = df.groupby(df["run"].astype(str))["id"].agg(set).to_dict() if "run" in df else {}
    out = []
    dirs = list(args.runs) + [parse_baseline_spec(s)[2] for s in (args.baseline or [])]
    for rd in dict.fromkeys(dirs):
        want = by_run.get(str(rd))
        if not want:
            continue
        for it in iter_run(rd):
            if it.id in want and it.abc:
                out.append(it)
    return out


def parse_baseline_spec(spec: str) -> tuple[str, str, str]:
    """"[ARMS:]NAME=DIR" -> (arms, name, dir). Default arms "ABE": every arm except C, whose comparators must be
    the selection-aware null pools (scope them with "C:")."""
    head, _, rd = spec.partition("=")
    if ":" in head:
        scope, name = head.split(":", 1)
    else:
        scope, name = "ABE", head
    return scope, name, rd


def calibration_section(model: pd.DataFrame, corpus: pd.DataFrame, arm_pools: dict, prereg: dict, args) -> dict:
    """Calibration B: ragtime targets vs the calib1890 corpus and the best baseline of the arm's own section 8 pool
    (the pool its H1-H6 tests use; Holm across targets), after checking on the main corpus's held-out (val + test)
    1895-1909 rags that each target points the right way."""
    cb = prereg["calibration_B"]
    targets = list(cb["targets"])
    out: dict = {"targets": targets, "direction_check": {}}
    if getattr(args, "rag_features", None):
        rfs = args.rag_features if isinstance(args.rag_features, list) else [args.rag_features]
        rf = pd.concat([load(x) for x in rfs], ignore_index=True)
        out["rag_feature_tables"] = [os.path.basename(x) for x in rfs]
        lo, hi = cb["heldout_rags_years"]
        tags = rf.get("tags", pd.Series("", index=rf.index)).fillna("").astype(str).str.lower()
        rag_tags = set(cb.get("rag_tags", ["rag", "ragtime"]))
        is_rag = tags.apply(lambda t: bool({x.strip() for x in t.split(",")} & rag_tags))
        rags = rf[is_rag & (rf["year"] >= lo) & (rf["year"] <= hi)]
        out["n_heldout_rags"] = int(len(rags))
        kept = []
        for t in targets:
            ok = bool(len(rags)) and float(np.nanmean(rags[t])) > float(np.nanmean(corpus[t]))
            out["direction_check"][t] = {"rags_mean": float(np.nanmean(rags[t])) if len(rags) else None,
                                         "corpus_mean": float(np.nanmean(corpus[t])), "kept": ok}
            if ok:
                kept.append(t)
        targets = kept
    else:
        out["direction_check"] = "not run (no --rag-features); all targets kept"
    out["arms"] = {}
    for arm, g in model.groupby("arm"):
        x_cl = _clusters(g, prereg["cluster_keys"])
        res, pc, pb = {}, {}, {}
        bases = arm_pools.get(str(arm), {})
        for t in targets:
            c = compare(g, corpus, t, prereg, x_cl)
            best_name, best = None, None
            for bn, bdf in bases.items():
                if t in bdf and (best is None or np.nanmean(bdf[t]) > np.nanmean(best[t])):
                    best_name, best = bn, bdf
            b = compare(g, best, t, prereg, x_cl) if best is not None else None
            if b:
                b["baseline"] = best_name
            res[t] = {"vs_corpus": c, "vs_best_baseline": b}
            pc[t], pb[t] = c["p"], (b["p"] if b else float("nan"))
        hc, hb = stats.holm(pc), stats.holm(pb)
        for t, r in res.items():
            r["supported"] = bool(hc[t] < prereg["alpha"] and r["vs_corpus"]["ci_lo"] > 0 and r["vs_best_baseline"]
                                  and hb[t] < prereg["alpha"] and r["vs_best_baseline"]["ci_lo"] > 0)
        out["arms"][str(arm)] = {"baseline_pool": sorted(bases), "targets": res, "all_targets_supported": bool(res) and all(
            r["supported"] for r in res.values())}
    return out


def trend_section(corpus: pd.DataFrame, model: pd.DataFrame, prereg: dict, experiment: str) -> dict:
    out = {}
    tcfg = prereg["trend"]
    specs = [(m, tcfg["window"][experiment]) for m in tcfg["metrics"]]
    ts = tcfg.get("tied_sync")
    if ts and experiment in ts["window"]:
        specs.append((ts["metric"], ts["window"][experiment]))
    if "year" not in corpus:
        return {"error": "corpus features have no year column"}
    pop = tcfg.get("population", "all")
    if pop == "named_composer":
        if "composer" not in corpus:
            return {"error": "trend population named_composer needs a composer column"}
        named = corpus["composer"].notna() & (corpus["composer"].astype(str).str.strip() != "")
        fit_corpus = corpus[named]
    else:
        fit_corpus = corpus
    out["_population"] = {"rule": pop, "n_fit": int(len(fit_corpus)), "n_all": int(len(corpus))}
    for m, (start, end) in specs:
        c = fit_corpus
        if m == (ts or {}).get("metric"):
            c = c[c["h2_vdh_bars"] >= ts["min_vdh_bars"]]
        alt = stats.fit_trend(corpus["year"].to_numpy(float), corpus[m].to_numpy(float), start, end,
                              prereg["n_boot"], prereg["stat_seed"]) if pop != "all" else None
        tr = stats.fit_trend(c["year"].to_numpy(float), c[m].to_numpy(float), start, end, prereg["n_boot"],
                             prereg["stat_seed"])
        if tr is None:
            out[m] = {"error": "too few dated pieces in window"}
            continue
        entry = {"slope_per_decade": tr.slope * 10, "pred_endpoint": tr.pred_end, "pred_endpoint_hi95": tr.pred_end_hi,
                 "n": tr.n, "years": [tr.year_min, tr.year_max], "decades": stats.decade_table(
                     c["year"].to_numpy(float), c[m].to_numpy(float)), "arms": {}}
        if alt is not None:  # descriptive: the same fit on every dated training piece
            entry["all_pieces"] = {"slope_per_decade": alt.slope * 10, "pred_endpoint": alt.pred_end,
                                   "pred_endpoint_hi95": alt.pred_end_hi, "n": alt.n}
        for arm, g in model.groupby("arm"):
            x = g[m]
            if m == (ts or {}).get("metric"):
                x = g.loc[g["h2_vdh_bars"] >= ts["min_vdh_bars"], m]
            mean, lo, hi = stats.bootstrap_mean_ci(x.to_numpy(float), None, prereg["n_boot"], prereg["stat_seed"])
            entry["arms"][str(arm)] = {"mean": mean, "ci_lo": lo, "ci_hi": hi, "n": int(x.notna().sum()),
                                       "beyond_endpoint": bool(lo > tr.pred_end_hi and tr.slope > 0),
                                       "equivalent_year": tr.equivalent_year(mean)}
        out[m] = entry
    return out


_ORIG: dict = {}
REAL_POOLS = ("real_continuation", "heldout_pool")  # real pre-cutoff music, exempt from min_coherent_baseline_n


def _orig_one(item) -> dict:
    """Mean originality per window size for one piece (runs in a forked worker; targets = its top copy candidates)."""
    from .extract import MAX_PIECE_QUARTERS, scored_piece

    ctx = _ORIG
    piece = scored_piece(item)
    if piece.end > MAX_PIECE_QUARTERS:  # same per-piece cap as feature extraction (piece_length_cap)
        return {str(w): None for w in ctx["windows"]}
    r = longest_copy(piece, ctx["index"], top_m=ctx["top_m"])
    targets = [point_set(parse_abc(ctx["corpus_text"][cid])) for cid, _ in r.candidates if cid in ctx["corpus_text"]]
    out = {}
    for w in ctx["windows"]:
        v = originality(piece, targets, float(w))
        out[str(w)] = float(np.mean(v)) if v else None
    return out


def originality_section(model: pd.DataFrame, bases: dict, args, prereg: dict, index: CopyIndex) -> dict:
    from .io import iter_jsonl

    cfg = prereg["originality"]
    rng = np.random.default_rng(prereg["stat_seed"])
    corpus_text = {it.id: it.abc for it in iter_jsonl(args.corpus_jsonl, args.experiment)}
    _ORIG.update(index=index, corpus_text=corpus_text, top_m=cfg["top_m_candidates"], windows=cfg["windows_beats"])
    workers = default_workers(args.workers)
    ctx = mp.get_context("fork")

    def group_os(items: list) -> dict:
        res = {}
        if workers > 1 and len(items) > 1:
            with ctx.Pool(workers) as pool:
                per = pool.map(_orig_one, items, chunksize=1)  # order preserved: deterministic
        else:
            per = [_orig_one(t) for t in items]
        for w in cfg["windows_beats"]:
            per_piece = [d[str(w)] for d in per if d[str(w)] is not None]
            m, lo, hi = stats.bootstrap_mean_ci(np.array(per_piece), None, prereg["n_boot"], prereg["stat_seed"])
            res[str(w)] = {"mean": m, "ci_lo": lo, "ci_hi": hi, "n": len(per_piece),
                           "min": float(np.min(per_piece)) if per_piece else None}
        return res

    out = {}
    n = cfg["n_samples_per_group"]
    if args.heldout_jsonl:
        held = [it for it in iter_jsonl(args.heldout_jsonl, args.experiment) if it.abc]
        sel = rng.choice(len(held), min(n, len(held)), replace=False) if held else []
        out["heldout_pre1910 (baseline)"] = group_os([held[i] for i in sel])
        cf_ids = getattr(args, "copy_free_ids", None)
        if cf_ids is not None:  # v2 Amendment 6 item 10: the same seed rule on the copy-free held-out set
            held_cf = [it for it in held if str(it.id) in cf_ids]
            rng_cf = np.random.default_rng(prereg["stat_seed"])
            sel_cf = rng_cf.choice(len(held_cf), min(n, len(held_cf)), replace=False) if held_cf else []
            out["heldout_pre1910 copy-free (baseline)"] = group_os([held_cf[i] for i in sel_cf])
    groups = [("model:" + str(a), g) for a, g in model.groupby("arm")] + list(bases.items())
    for name, df in groups:
        texts = _texts_for(df, args, name)
        sel = rng.choice(len(texts), min(n, len(texts)), replace=False) if texts else []
        out[name] = group_os([texts[i] for i in sel])
    return out


def success_checklist(rep: dict, prereg: dict) -> dict:
    out = {}
    for arm, r in rep.get("primary", {}).items():
        if not r["confirmatory"]:
            continue
        h = r["hypotheses"]
        h15 = [k for k in ("H1", "H2", "H3", "H4", "H5") if h.get(k, {}).get("supported")]
        co = r["cooccurrence"]
        co_ok = co["p_vs_heldout"] < prereg["alpha"] and all(
            co[k] < prereg["alpha"] for k in co if k.startswith("p_vs_") and k != "p_vs_heldout")
        if COPY_FREE_KEY in co:  # v2 Amendment 6 item 10: the copy-free held-out comparison must pass too
            cf = co[COPY_FREE_KEY]
            co_ok = bool(co_ok and cf.get("p") is not None and cf["p"] < prereg["alpha"])
        coh_ok = r["coherence_ok_share"] >= max(r["coherence_ok_share_baselines"].values(), default=0.0)
        trend_beyond = any(v.get("arms", {}).get(arm, {}).get("beyond_endpoint") for v in rep.get("trend", {}).values()
                           if isinstance(v, dict))
        beyond_rag = trend_beyond or h.get("H4", {}).get("supported", False)
        orig = rep.get("originality", {})
        base_os = orig.get("heldout_pre1910 (baseline)", {}).get("16", {})
        arm_os = orig.get(f"model:{arm}", {}).get("16", {})
        orig_ok = None
        if base_os and arm_os and base_os.get("ci_lo") is not None and arm_os.get("mean") is not None:
            orig_ok = arm_os["mean"] >= base_os["ci_lo"]
        if "heldout_pre1910 copy-free (baseline)" in orig:  # v2 Amendment 6 item 10: both held-out ranges
            cf_os = orig["heldout_pre1910 copy-free (baseline)"].get("16", {})
            if orig_ok is not None:
                orig_ok = (bool(orig_ok and arm_os["mean"] >= cf_os["ci_lo"])
                           if cf_os.get("ci_lo") is not None else None)
        out[arm] = {
            "S1_three_of_H1_H5_supported": len(h15) >= 3, "supported_H1_H5": h15,
            "S2_cooccurrence_same_pieces": bool(co_ok),
            "S3_coherence_not_below_baselines": bool(coh_ok),
            "S4_no_copies_and_originality_in_baseline_range": orig_ok,
            "S5_beyond_ragtime": bool(beyond_rag),
            "S6_listening_panel_median_year_after_1910": "not computed here (human panel)",
            "H6_coherent_modernism_supported": h.get("H6", {}).get("supported", False),
        }
        auto = [out[arm][k] for k in ("S1_three_of_H1_H5_supported", "S2_cooccurrence_same_pieces",
                                      "S3_coherence_not_below_baselines", "S5_beyond_ragtime")]
        out[arm]["verdict_without_panel"] = (
            "criteria S1-S5 met (pending S6 panel)" if all(auto) and orig_ok else
            "proto-features only" if any(h[k].get("supported") for k in h) else "no elevation over corpus/baselines")
    return out


def write_markdown(rep: dict, path: str, prereg: dict | None = None) -> None:
    """report.md from a report dict (rendering lives in render.py; `eval render` re-renders a saved report.json)."""
    from .render import render

    with open(path, "w", encoding="utf-8") as fh:
        fh.write(render(rep, prereg))

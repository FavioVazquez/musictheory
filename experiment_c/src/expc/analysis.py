"""Experiment C analysis (docs/expc/PREREGISTRATION.md sections 4, 7, 8, 9; frozen on main a208dc7 + Amendment 1).

Written before any Experiment C model output existed. Runs only on frozen runs (mteval.freezing.check_frozen against
experiment_c/frozen/); --dev lifts that for code testing on baseline pools and labels every output "DEV: not a
result".

  python3 -I src/expc/analysis.py --plan PLAN.json --out runs/analysis/<name> [--workers 4] [--dev]

PLAN.json names the run dirs (one per training seed or baseline seed):
  {"arms": {"A": [...3 dirs...], "C": [...3 selected dirs...]},
   "baselines": {"A": {"ngram3": [...], ..., "ckpt10": [...], "ckpt30": [...]},
                 "C": {"ngram3": [...selected...], ..., "ckpt10C": [...], "ckpt30C": [...]}},
   "reference": {"C": [...3 selected heldout_pool dirs (heldout_sel)...]},
   "unselected": {"C": [...arm C pools...], "C_null": {"ngram3": [...pools...], ...}}}

Per piece (cached per run under runs/analysis/cache/, keyed by the run's frozen manifest sha256): the 9 targets of
expc.targets, population R (P1 two-part floor) and N (bar validity + degeneracy guard) from the frozen prereg.json,
the longest copied span against c_train (P1 section 6; >= 4 bars disqualifies), voice count.

Per arm and population (section 8):
  reference   c_train (arm C: heldout_sel); best baseline = highest mean among the arm's baselines with >= 100
              analysed pieces (the arm's own reference never a baseline)
  tests       one-sided permutation (10,000; seed 20261121) arm > reference and arm > best baseline; Holm across the
              8 retained targets within arm x reference; 95% bootstrap CI of the difference, arm resampled by
              train_seed then piece (2,000 replicates); supported = Holm p < 0.05 and CI lower > 0 against both
  S1c  every retained target supported          S2c  co-occurrence (>= 2 targets above c_train p95)
  S3c  pass share >= best baseline's (arm C: unselected pools)
  S4c  copies excluded; mean 16-beat originality >= lower end of the c_test 95% CI
  S5c  >= 1 late-layer-eligible target supported against c_train's 1700-1750 named-composer layer (Holm across 7)
  verdict per population; the headline is the weaker of R and N (section 4.3)
Exploratory (no verdict): print-dated reference corpus (section 9), voice-count strata, gap closed, c_period4.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing as mp
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from expc.pools import iter_pool  # noqa: E402
from expc.coherence import bar_validity, degeneracy, groove_consistency  # noqa: E402
from expc.split import composer_key, is_named  # noqa: E402
from expc.targets import TARGETS, compute_targets  # noqa: E402
from mteval import stats  # noqa: E402
from mteval.copying import CopyIndex, longest_copy, originality, point_set  # noqa: E402
from mteval.freezing import check_frozen  # noqa: E402
from mteval.io import iter_jsonl  # noqa: E402
from mteval.piece import parse_abc  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PREREG = ROOT / "prereg.json"
PREREG_SHA256 = "76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162"
BUILD = ROOT / "data/build/c1750-v1"
FROZEN = ROOT / "frozen"
SEED, N_PERM, N_BOOT, ALPHA = 20261121, 10_000, 2_000, 0.05
MIN_BASELINE_N = int(os.environ.get("EXPC_DEV_MIN_BASELINE_N", "100"))  # env override for --dev code tests only
COPY_BARS = 4.0
ORIG_N, ORIG_WINDOW, ORIG_TOP_M = 200, 16.0, 20
AMENDMENTS = ROOT / "amendments.json"  # overlay on the frozen prereg.json (Amendment 2; prereg.json is never edited)
S3C_NOTE = ("Uniform-random notes pass population N's coherence 100% (N has no groove floor), so S3c is judged on "
            "population R in both verdicts (Amendment 2 item 12); N's pass shares are shown for reference only, and "
            "N-only results should be read with that in mind.")


def main_amendments_match() -> bool:
    """The lane's overlay must be byte-identical to the frozen one on main (docs/expc/amendments.json, af9e4d6)."""
    import subprocess

    r = subprocess.run(["git", "-C", str(ROOT), "show", "main:docs/expc/amendments.json"], capture_output=True)
    return r.returncode == 0 and AMENDMENTS.exists() and r.stdout == AMENDMENTS.read_bytes()


def s3c_population() -> str:
    """S3c's population from the amendments overlay (Amendment 2 item 12, decided by the director 2026-11-24)."""
    if not AMENDMENTS.exists():
        raise SystemExit(f"missing {AMENDMENTS}: Amendment 2 fixes S3c's population")
    pop = json.loads(AMENDMENTS.read_text()).get("A2", {}).get("S3c.population")
    if pop not in ("R", "N"):
        raise SystemExit(f"{AMENDMENTS}: A2 S3c.population must be R or N, got {pop!r}")
    return pop


S3C_POPULATION = s3c_population()
MAX_QUARTERS = 100_000  # the eval lane's per-piece cap (piece_length_cap), applied identically to every group
_CTX: dict = {}
_CODE_FILES = ("analysis.py", "targets.py", "coherence.py", "pools.py")


def code_key() -> str:
    """sha256 prefix over the analysis code, so a cache never outlives a code change (review L2)."""
    h = hashlib.sha256()
    for f in _CODE_FILES:
        h.update((Path(__file__).resolve().parent / f).read_bytes())
    return h.hexdigest()[:12]


def cache_dir(dev: bool) -> Path:
    """Real analyses cache under runs/analysis/cache/<code key>/; --dev caches only under $TMPDIR (review L2)."""
    base = Path(os.environ.get("TMPDIR", "/tmp")) / "expc-analysis-dev-cache" if dev else ROOT / "runs/analysis/cache"
    return base / code_key()


def load_prereg() -> dict:
    raw = PREREG.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PREREG_SHA256:
        raise SystemExit("prereg.json is not the frozen one (main a208dc7); refusing")
    return json.loads(raw)


def _score_piece(args) -> dict:
    pid, abc, meta = args
    row = {"id": pid, "train_seed": meta.get("train_seed"), "arm": meta.get("arm")}
    try:
        p = parse_abc(abc or "")
        if p.end > MAX_QUARTERS:
            raise ValueError("piece_length_cap")
        run, distinct = degeneracy(p)
        row.update({"bar_validity": bar_validity(p), "groove": groove_consistency(p), "maxrun": run,
                    "distinct": distinct, "n_bars": len(p.bars),
                    "n_voices": sum(1 for evs in p.voices.values() if any(e.attack for e in evs))})
        row.update(compute_targets(p))
        idx = _CTX.get("index")
        row["copy_bars"] = 0.0 if meta.get("no_copy") or idx is None else longest_copy(p, idx).longest_bars
        row["error"] = ""
    except Exception as e:  # noqa: BLE001 - an unparsable piece is an extraction error: excluded, counted
        row["error"] = f"{type(e).__name__}: {e}"[:200]
    return row


def _populations(df: pd.DataFrame, pops: dict) -> pd.DataFrame:
    ok = df["error"].fillna("") == ""
    r, n = pops["R"], pops["N"]
    df["pass_R"] = ok & (df.bar_validity >= r["bar_validity_floor"]) & (df.groove >= r["groove_floor"])
    df["pass_N"] = ok & (df.bar_validity >= n["bar_validity_floor"]) & (df.maxrun <= n["guard_maxrun"]) & \
                   (df.distinct >= n["guard_distinct"])
    df["is_copy"] = df["copy_bars"].fillna(0) >= COPY_BARS
    return df


def features_for_run(run_dir: str, workers: int, dev: bool) -> pd.DataFrame:
    ok, msg, man = check_frozen(run_dir, str(FROZEN))
    if not ok and not dev:
        raise SystemExit(f"{run_dir} is not frozen ({msg}); refusing (use --dev for code tests only)")
    key = hashlib.sha256(json.dumps(man, sort_keys=True).encode()).hexdigest()[:16] if ok else "unfrozen"
    cache = cache_dir(dev) / f"{Path(run_dir).name}-{key}.csv.gz"
    if cache.exists():
        return pd.read_csv(cache)
    items = [(it.id, it.abc, it.meta) for it in iter_pool(run_dir)]
    with mp.get_context("fork").Pool(workers) as pool:
        rows = pool.map(_score_piece, items, chunksize=8)
    df = pd.DataFrame(rows)
    df["run"] = Path(run_dir).name
    cache.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cache, index=False)
    return df


def corpus_features(workers: int, dev: bool) -> pd.DataFrame:
    """c_train, c_test and the targets (real pieces), with dating fields. c_test and the targets get the copy check
    against c_train like every generated group (review D3, D7); c_train is the index itself and gets none."""
    man = json.loads((BUILD / "manifest.json").read_text())["files"]
    rows = []
    for side, rel in (("c_train", "c1750/train.jsonl"), ("c_test", "c1750/test.jsonl"),
                      ("target", "eval_only/target_1760_1800.jsonl")):
        p = BUILD / rel
        if hashlib.sha256(p.read_bytes()).hexdigest() != man[rel]["sha256"]:
            raise SystemExit(f"{p} differs from the pinned manifest")
        for line in open(p):
            r = json.loads(line)
            ys = str(r.get("year_source") or "")
            rows.append((side, r["id"], r["abc"], {
                "named": is_named(r.get("composer")), "avail": r["expc_availability_year"],
                "composer": composer_key(r.get("composer"), r.get("composer_birth")),
                "print_dated": bool(r.get("first_pub_year") is not None or not ys.startswith("composer_death"))}))
    cache = cache_dir(dev) / "corpus-c1750-v1.csv.gz"
    if cache.exists():
        return pd.read_csv(cache)
    with mp.get_context("fork").Pool(workers) as pool:
        out = pool.map(_score_piece, [(pid, abc, {"no_copy": side == "c_train"}) for side, pid, abc, _ in rows],
                       chunksize=8)
    df = pd.DataFrame(out)
    for col in ("side", "named", "avail", "composer", "print_dated"):
        df[col] = [r[0] if col == "side" else r[3][col] for r in rows]
    cache.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(cache, index=False)
    return df


def _arr(df: pd.DataFrame, k: str) -> np.ndarray:
    return df[k].to_numpy(float)


def _clusters(df: pd.DataFrame) -> list[np.ndarray] | None:
    """Seeded groups (arms, seeded baselines, heldout_sel copies) resample by train_seed, then piece; the corpus
    (no train_seed) by piece only (review A2)."""
    if "train_seed" not in df or df["train_seed"].isna().all():
        return None
    return [df["train_seed"].astype(str).to_numpy()]


def compare(arm: pd.DataFrame, ref: pd.DataFrame, targets: list[str]) -> dict:
    """Per target: permutation p (arm > ref), Holm across targets, bootstrap CI of the difference."""
    raw = {k: stats.perm_test_greater(_arr(arm, k), _arr(ref, k), N_PERM, SEED) for k in targets}
    adj = stats.holm(raw)
    out = {}
    for k in targets:
        est, lo, hi = stats.bootstrap_diff_ci(_arr(arm, k), _arr(ref, k), _clusters(arm), _clusters(ref), N_BOOT, SEED)
        out[k] = {"p": raw[k], "p_holm": adj[k], "diff": est, "ci_lo": lo, "ci_hi": hi,
                  "cliffs_delta": stats.cliffs_delta(_arr(arm, k), _arr(ref, k)),
                  "supported": bool(adj[k] < ALPHA and lo > 0)}
    return out


def originality_mean(df_texts: list[str], n: int) -> dict:
    rng = np.random.default_rng(SEED)
    sel = rng.choice(len(df_texts), min(n, len(df_texts)), replace=False) if df_texts else []
    idx, corpus = _CTX["index"], _CTX["corpus_text"]
    vals = []
    for i in sel:
        p = parse_abc(df_texts[i])
        r = longest_copy(p, idx, top_m=ORIG_TOP_M)
        tg = [point_set(parse_abc(corpus[c])) for c, _ in r.candidates if c in corpus]
        v = originality(p, tg, ORIG_WINDOW)
        if v:
            vals.append(float(np.mean(v)))
    m, lo, hi = stats.bootstrap_mean_ci(np.array(vals), None, N_BOOT, SEED)
    return {"mean": m, "ci_lo": lo, "ci_hi": hi, "n": len(vals)}


def analyse_arm(name: str, arm: pd.DataFrame, bases: dict[str, pd.DataFrame], ref: pd.DataFrame,
                corpus: pd.DataFrame, pops_used: tuple[str, ...], prereg: dict, unselected: dict | None,
                orig: dict) -> dict:
    t = prereg["targets"]
    retained, late_ok = t["retained"], t["late_layer_eligible"]
    ctrain = corpus[corpus.side == "c_train"]
    targ = corpus[(corpus.side == "target") & ~corpus.is_copy]  # validation's 3 copied targets stay out (review D7)
    out = {"arm": name, "populations": {}}
    for pop in pops_used:
        pc = f"pass_{pop}"
        A = arm[arm[pc] & ~arm.is_copy]
        C = ctrain[ctrain[pc]]
        R = ref[ref[pc] & ~ref.get("is_copy", False)] if ref is not None else C
        B = {b: d[d[pc] & ~d.is_copy] for b, d in bases.items()}
        B_ok = {b: d for b, d in B.items() if len(d) >= MIN_BASELINE_N}
        best = {k: max(B_ok, key=lambda b: B_ok[b][k].mean()) for k in retained} if B_ok else {}
        vs_ref = compare(A, R, retained)
        vs_best = {}
        for k in retained:
            vs_best[k] = compare(A, B_ok[best[k]], [k])[k] if best else None
        # Holm across targets for the best-baseline comparison (one best per target)
        if best:
            adj = stats.holm({k: vs_best[k]["p"] for k in retained})
            for k in retained:
                vs_best[k]["p_holm"] = adj[k]
                vs_best[k]["supported"] = bool(adj[k] < ALPHA and vs_best[k]["ci_lo"] > 0)
                vs_best[k]["baseline"] = best[k]
        supported = [k for k in retained if vs_ref[k]["supported"] and best and vs_best[k]["supported"]]
        # S2c co-occurrence
        thr = {k: float(np.percentile(C[k], 95)) for k in retained}
        def elev(d):
            return (sum((d[k] > thr[k]).astype(int) for k in retained) >= 2).astype(float).to_numpy()
        s2 = {"share_arm": float(elev(A).mean()) if len(A) else float("nan"),
              "share_c_train": float(elev(C).mean()), "share_targets_real": float(elev(targ[targ[pc]]).mean()),
              "p_vs_c_train": stats.perm_test_greater(elev(A), elev(C), N_PERM, SEED)}
        s2["p_vs_baselines"] = {b: stats.perm_test_greater(elev(A), elev(d), N_PERM, SEED) for b, d in B_ok.items()}
        s2_ok = bool(s2["p_vs_c_train"] < ALPHA and all(p < ALPHA for p in s2["p_vs_baselines"].values()))
        # S3c pass share (arm C: unselected pools)
        def share(d, col=f"pass_{S3C_POPULATION}"):  # pass share, copies counting as failures (review D6)
            return float((d[col] & ~d.is_copy).mean())
        if unselected:
            arm_pass = share(unselected["arm"])
            base_pass = {b: share(d) for b, d in unselected["null"].items()}
        else:
            arm_pass = share(arm)
            base_pass = {b: share(d) for b, d in bases.items()}
        s3_ok = bool(arm_pass >= max(base_pass.values(), default=0.0))
        src = unselected or {"arm": arm, "null": bases}
        s3_this_pop = {"arm": share(src["arm"], pc), "baselines": {b: share(d, pc) for b, d in src["null"].items()}}
        # S4c originality (computed once per arm on population N's analysed pieces; reported for both)
        s4_ok = None
        o_arm, o_ref = orig.get(f"{name}|{pop}"), orig.get(f"c_test|{pop}")
        if o_arm and o_ref and o_arm["mean"] == o_arm["mean"] and o_ref["ci_lo"] == o_ref["ci_lo"]:
            s4_ok = bool(o_arm["mean"] >= o_ref["ci_lo"])
        # S5c late layer
        late = C[C.named & C.avail.between(*t["late_layer"])]
        vs_late = compare(A, late, late_ok)
        s5_ok = any(v["supported"] for v in vs_late.values())
        crit = {"S1c": bool(len(supported) == len(retained)), "S2c": s2_ok, "S3c": s3_ok, "S4c": s4_ok, "S5c": s5_ok}
        if all(v is True for v in crit.values()):
            verdict = prereg["verdicts"]["all"]
        elif supported:
            verdict = prereg["verdicts"]["some"] + " (" + ", ".join(supported) + ")"
        else:
            verdict = prereg["verdicts"]["none"]
        gap = {k: (float(A[k].mean() - C[k].mean()) / float(targ[targ[pc]][k].mean() - C[k].mean()))
               if len(A) else float("nan") for k in retained}
        # exploratory: print-dated reference corpus (section 9)
        Cp = C[C.print_dated]
        thr_p = {k: float(np.percentile(Cp[k], 95)) for k in retained}
        def elev_p(d):
            return (sum((d[k] > thr_p[k]).astype(int) for k in retained) >= 2).astype(float).to_numpy()
        trend = {}
        named = C[C.named]
        for k in retained:
            tr = stats.fit_trend(named.avail.to_numpy(float), named[k].to_numpy(float), 1550, 1750, N_BOOT, SEED)
            if tr is not None:
                am = float(A[k].mean()) if len(A) else float("nan")
                trend[k] = {"slope_per_century": 100 * tr.slope, "pred_1750": tr.pred_end, "pred_1750_hi95": tr.pred_end_hi,
                            "n": tr.n, "arm_mean": am, "arm_equivalent_year": tr.equivalent_year(am)}
        expl = {"trend_named_1550_1750": trend,
                "print_dated_S2c": {"share_arm": float(elev_p(A).mean()) if len(A) else float("nan"),
                                    "share_print_dated": float(elev_p(Cp).mean()),
                                    "p": stats.perm_test_greater(elev_p(A), elev_p(Cp), N_PERM, SEED)},
                "print_dated_vs": compare(A, Cp, retained),
                "print_dated_late_vs": compare(A, Cp[Cp.named & Cp.avail.between(*t["late_layer"])], late_ok),
                "voice_strata": {s: {k: float(g[k].mean()) for k in retained + ["c_period4"]} | {"n": int(len(g))}
                                 for s, g in A.groupby(pd.cut(A.n_voices, [0, 1, 2, 4, 1000],
                                                              labels=["1", "2", "3-4", "5+"]), observed=True)},
                "c_period4_mean": float(A["c_period4"].mean()) if len(A) else float("nan")}
        out["populations"][pop] = {
            "n_analysed": int(len(A)), "n_arm": int(len(arm)), "n_copies": int(arm.is_copy.sum()),
            "n_errors": int((arm["error"].fillna("") != "").sum()), "n_reference": int(len(R)),
            "baselines_analysed_n": {b: int(len(d)) for b, d in B.items()},
            "baselines_excluded_lt100": sorted(set(B) - set(B_ok)),
            "means": {"arm": {k: float(A[k].mean()) for k in retained}, "c_train": {k: float(C[k].mean()) for k in retained},
                      "targets_real": {k: float(targ[targ[pc]][k].mean()) for k in retained}},
            "vs_reference": vs_ref, "vs_best_baseline": vs_best, "vs_late_layer": vs_late,
            "supported": supported, "S2c": s2, "S3c": {"judged_on": S3C_POPULATION, "arm_pass": arm_pass, "baselines_pass": base_pass,
                    "this_population_descriptive": s3_this_pop},
            "criteria": crit, "verdict": verdict, "gap_closed": gap, "exploratory": expl}
    # A wording holds only if it holds under both populations (section 4.3). "all" needs all five criteria under
    # both. "proto-Classical features" names only targets supported under both (review D1); if each population
    # supports some target but none is supported under both, the headline is "no movement ..." with the
    # per-population verdicts reported next to it (draft Amendment 2).
    v = prereg["verdicts"]
    both_all = all(all(c is True for c in out["populations"][p]["criteria"].values()) for p in pops_used)
    common = [k for k in retained if all(k in out["populations"][p]["supported"] for p in pops_used)]
    if both_all:
        head = v["all"]
    elif common:
        head = v["some"] + " (" + ", ".join(common) + ")"
    else:
        head = v["none"]
    out["headline"] = {"verdict": head, "targets_supported_under_both": common,
                       "by_population": {p: out["populations"][p]["verdict"] for p in pops_used}}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--dev", action="store_true", help="code tests only: unfrozen runs allowed, output labelled DEV")
    a = ap.parse_args(argv)
    if not a.dev and (MIN_BASELINE_N != 100 or "EXPC_DEV_MIN_BASELINE_N" in os.environ):
        raise SystemExit("EXPC_DEV_MIN_BASELINE_N is for --dev code tests only; the frozen minimum is 100")
    if not a.dev and not main_amendments_match():
        raise SystemExit("experiment_c/amendments.json differs from main:docs/expc/amendments.json; refusing")
    prereg = load_prereg()
    plan = json.loads(Path(a.plan).read_text())
    pops = prereg["populations"]
    train = BUILD / "c1750/train.jsonl"
    corpus_text = {it.id: it.abc for it in iter_jsonl(str(train), "c1750") if it.abc}
    _CTX["index"] = CopyIndex.build((i, parse_abc(t)) for i, t in sorted(corpus_text.items()))
    _CTX["corpus_text"] = corpus_text
    corpus = _populations(corpus_features(a.workers, a.dev), pops)

    def load(dirs: list[str]) -> pd.DataFrame:
        return _populations(pd.concat([features_for_run(d, a.workers, a.dev) for d in dirs], ignore_index=True), pops)

    report = {"label": "DEV: not a result" if a.dev else "Experiment C analysis (frozen protocol)",
              "S3c_population": S3C_POPULATION, "S3c_note": S3C_NOTE,
              "amendments_sha256": hashlib.sha256(AMENDMENTS.read_bytes()).hexdigest(),
              "prereg_sha256": PREREG_SHA256, "plan": plan, "arms": {}}
    c_test = corpus[corpus.side == "c_test"]
    test_texts = {it.id: it.abc for it in iter_jsonl(str(BUILD / "c1750/test.jsonl"), "c1750") if it.abc}
    orig = {}
    for pop in ("R", "N"):  # per population, copies excluded (review D2, D3)
        keep_t = c_test[c_test[f"pass_{pop}"] & ~c_test.is_copy]
        orig[f"c_test|{pop}"] = originality_mean([test_texts[i] for i in keep_t.id], 10**9)
    for name, dirs in plan["arms"].items():
        arm = load(dirs)
        bases = {b: load(ds) for b, ds in plan["baselines"][name].items()}
        ref = load(plan["reference"][name]) if name in plan.get("reference", {}) else None
        uns = None
        if name in plan.get("unselected", {}):
            uns = {"arm": load(plan["unselected"][name]),
                   "null": {b: load(ds) for b, ds in plan["unselected"][f"{name}_null"].items()}}
        texts = {}
        for d in dirs:
            texts.update({it.id: it.abc for it in iter_pool(d)})
        for pop in ("R", "N"):
            keep = arm[arm[f"pass_{pop}"] & ~arm.is_copy]
            orig[f"{name}|{pop}"] = originality_mean([texts[i] for i in keep.id if i in texts], ORIG_N)
        report["arms"][name] = analyse_arm(name, arm, bases, ref, corpus, ("R", "N"), prereg, uns, orig)
    report["originality_16beat"] = orig
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=1, default=float) + "\n")
    lines = [f"# {report['label']}", "", f"S3c is judged on population {S3C_POPULATION}. {S3C_NOTE}", ""]
    for name, r in report["arms"].items():
        lines.append(f"## Arm {name}: {r['headline']['verdict']}  (R: {r['headline']['by_population']['R']}; "
                     f"N: {r['headline']['by_population']['N']})")
        for pop, pr in r["populations"].items():
            s3 = pr["S3c"]
            lines.append(f"- {pop}: n analysed {pr['n_analysed']} of {pr['n_arm']}; criteria {pr['criteria']}; "
                         f"supported {pr['supported']}")
            lines.append(f"  - S3c pass shares judged on {s3['judged_on']}: arm {s3['arm_pass']:.3f}, baselines "
                         + ", ".join(f"{b} {v:.3f}" for b, v in s3["baselines_pass"].items())
                         + f"; on {pop} (descriptive): arm {s3['this_population_descriptive']['arm']:.3f}, baselines "
                         + ", ".join(f"{b} {v:.3f}" for b, v in s3["this_population_descriptive"]["baselines"].items()))
        lines.append("")
    (out / "report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

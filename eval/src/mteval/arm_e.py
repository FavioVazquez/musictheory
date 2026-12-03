"""Arm E confirmatory analysis (v2 pre-registration section 12.3). Runs only after every lineage's outcome
sample is frozen (charter rule 4); it reads scored feature tables, never pools in progress.

Inputs per experiment:
  lineages = {"E": {seed: df}, "E0": {seed: df}, "ngram": {seed: df}}: for each lineage, its scored outcome sample
    (a fresh unselected 2,000 from the generation-4 model), with feature columns plus `coherence_ok` and
    `copy_disqualified` (copies judged against the original training split), as `eval report` prepares any group;
  corpus = the experiment's training split, scored, with `coherence_ok`;
  heldout = the experiment's held-out test pieces, scored, with `coherence_ok` (S2's real-music share).
Unit = lineage: each comparison uses the 10 lineage means of the analysed population (coherent, not a copy).
  (a) E vs E0, paired by seed; (b) E vs the analysed corpus mean; (c) E vs the n-gram lineage, paired by seed.
Exact one-sided Wilcoxon signed-rank, Holm across H1-H6 within each comparison; supported = all three Holm p < alpha.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .report import cooccurrence
from .stats import hodges_lehmann, holm, wilcoxon_greater

COMPARISONS = ("vs_E0", "vs_corpus", "vs_ngram")


def analysed(df: pd.DataFrame) -> pd.DataFrame:
    if "copy_disqualified" not in df or "coherence_ok" not in df:
        raise SystemExit("arm E tables need coherence_ok and copy_disqualified (copies vs the original corpus)")
    ok = (df["coherence_ok"] == 1) & (df["copy_disqualified"] != 1)
    if "error" in df:
        ok &= df["error"].fillna("") == ""
    return df[ok]


def lineage_means(tables: dict, metric: str) -> dict:
    return {int(s): float(analysed(df)[metric].mean()) for s, df in tables.items()}


def _diffs(e: dict, other: dict | float) -> tuple[np.ndarray, list[int]]:
    if isinstance(other, dict):
        seeds = sorted(set(e) & set(other))
        return np.array([e[s] - other[s] for s in seeds]), seeds
    seeds = sorted(e)
    return np.array([e[s] - other for s in seeds]), seeds


def compare_metrics(lineages: dict, corpus_k: pd.DataFrame, metrics: dict[str, str], alpha: float) -> dict:
    """Three comparisons for each named metric (hypothesis id -> column), Holm across the names per comparison."""
    out = {k: {"metric": m} for k, m in metrics.items()}
    raw = {c: {} for c in COMPARISONS}
    for k, m in metrics.items():
        e = lineage_means(lineages["E"], m)
        refs = {"vs_E0": lineage_means(lineages["E0"], m), "vs_corpus": float(corpus_k[m].mean()),
                "vs_ngram": lineage_means(lineages["ngram"], m)}
        out[k]["lineage_means"] = {"E": e, "E0": refs["vs_E0"], "ngram": refs["vs_ngram"],
                                   "corpus": refs["vs_corpus"]}
        for c, ref in refs.items():
            d, seeds = _diffs(e, ref)
            w = wilcoxon_greater(d)
            out[k][c] = {**w, "seeds": seeds, "median_diff_hl": hodges_lehmann(d)}
            raw[c][k] = w["p"]
    for c in COMPARISONS:
        adj = holm(raw[c])
        for k in metrics:
            out[k][c]["p_holm"] = adj[k]
    for k in metrics:
        out[k]["supported"] = bool(all(out[k][c]["p_holm"] < alpha for c in COMPARISONS))
    return out


def check_lineages(lineages: dict, prereg: dict) -> None:
    """All conditions present with the same pre-registered seeds (10 per experiment); none silently dropped."""
    seeds = set(prereg["arm_E"]["generation0"]["seeds"])
    for c in ("E", "E0", "ngram"):
        got = {int(s) for s in lineages.get(c, {})}
        if got != seeds:
            raise SystemExit(f"arm E condition {c}: seeds {sorted(got)} != pre-registered {sorted(seeds)}")


def arm_e_section(lineages: dict, corpus: pd.DataFrame, heldout: pd.DataFrame, prereg: dict,
                  heldout_copy_free: pd.DataFrame | None = None) -> dict:
    check_lineages(lineages, prereg)
    alpha = prereg["alpha"]
    corpus_k = analysed(corpus)
    hyps = {h["id"]: h["primary"] for h in prereg["hypotheses"]}
    res = {"unit": "lineage", "n_lineages": {c: len(t) for c, t in lineages.items()},
           "hypotheses": compare_metrics(lineages, corpus_k, hyps, alpha)}
    # S2: share of analysed pieces elevated on >= min_elevated of H1-H5 (corpus 95th percentile), per lineage
    need = prereg["cooccurrence"]["min_elevated"]

    def share(df):
        k = analysed(df)
        return float((cooccurrence(k, corpus_k, prereg) >= need).mean()) if len(k) else float("nan")

    co = {c: {int(s): share(df) for s, df in t.items()} for c, t in lineages.items()}
    held = share(heldout)
    refs = [("vs_E0", co["E0"]), ("vs_ngram", co["ngram"]), ("vs_heldout", held)]
    held_cf = None
    if heldout_copy_free is not None:  # v2 Amendment 6 item 10: S2 also against the copy-free held-out set
        held_cf = share(heldout_copy_free)
        refs.append(("vs_heldout_copy_free", held_cf))
    s2 = {}
    for name, ref in refs:
        d, seeds = _diffs(co["E"], ref)
        s2[name] = {**wilcoxon_greater(d), "seeds": seeds}
    res["cooccurrence"] = {"shares": co, "heldout_share": held, "heldout_copy_free_share": held_cf, "tests": s2,
                           "met": bool(all(v["p"] < alpha for v in s2.values()))}
    # S3: mean coherent share (non-copy pieces) of E not below the higher of E0's and the n-gram lineage's
    def coh(df):
        k = df[df["copy_disqualified"] != 1]
        return float(k["coherence_ok"].mean()) if len(k) else float("nan")

    cs = {c: {int(s): coh(df) for s, df in t.items()} for c, t in lineages.items()}
    mean = {c: float(np.nanmean(list(v.values()))) for c, v in cs.items()}
    res["coherence"] = {"shares": cs, "means": mean,
                        "met": bool(mean["E"] >= max(mean["E0"], mean["ngram"]))}
    sup = [h for h in ("H1", "H2", "H3", "H4", "H5") if res["hypotheses"][h]["supported"]]
    res["criteria"] = {"S1_three_of_H1_H5_supported": len(sup) >= 3, "supported_H1_H5": sup,
                       "S2_cooccurrence": res["cooccurrence"]["met"], "S3_coherence": res["coherence"]["met"],
                       "H6_supported": res["hypotheses"]["H6"]["supported"],
                       "S4_S5_S6": "computed by the report from the pooled generation-4 pieces and the panel"}
    return res


def arm_e_calibration(lineages: dict, corpus: pd.DataFrame, targets_kept: list[str], prereg: dict) -> dict:
    """calib1890 arm E on the calibration B targets kept by the direction check (Holm across the kept targets)."""
    check_lineages(lineages, prereg)
    if not targets_kept:
        return {"targets": [], "note": "no target passed the direction check"}
    res = compare_metrics(lineages, analysed(corpus), {t: t for t in targets_kept}, prereg["alpha"])
    return {"targets": res, "all_supported": bool(all(r["supported"] for r in res.values()))}

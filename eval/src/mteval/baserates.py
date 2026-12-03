"""Base rates per decade and detector false-positive rates on held-out pre-1910 pieces.

Writes small tables (Markdown + CSV, committed) to a results directory and large feature tables (parquet, not
committed) to a cache directory.
"""

from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd

from .io import default_workers
from .stats import decade_table

TABLE_METRICS = [
    "h1_long_short_share", "h1_triplet_ls_share", "h1_piece_long_short_majority",
    "h2_lhl_melody_per_bar", "h2_lhl_per_bar", "h2_wnbd", "h2_vdh_untied_per_bar", "h2_vdh_tied_per_bar",
    "h2_vdh_tied_share",
    "h3_extended_beat_share", "h3_seventh_beat_share", "h3_tonic_seventh_end_share", "h3_unresolved_dom7_share",
    "h3_dom_chain_max", "h3_iiV_per100", "h3_tritone_sub_per100", "h3_aug6_halfstep_per100", "h3_planing_per100",
    "h4_12bar_any", "h4_blue_any_per100", "h4_blue3_per100", "h4_minor_pent_window_share",
    "h5_form_any", "h5_aaba_bridge_count", "h5_riff_count", "h5_call_response_count", "h5_multistrain",
    "h6_key_clarity", "h6_local_key_clarity", "h6_pc_entropy", "h6_wholetone_bar_share", "h6_octatonic_bar_share",
    "h6_quartal_slice_share", "h6_twelve_tone_rows", "h6_irregular_meter_bar_share",
    "tr_nk_tritone_freq", "tr_nk_nondiatonic_freq", "tr_nondiatonic_share",
    "coh_bar_validity", "coh_groove_consistency", "coh_repeated_bar_share",
]


def decade_means(df: pd.DataFrame, metrics: list[str]) -> pd.DataFrame:
    rows = []
    yrs = df["year"].to_numpy(float)
    for m in metrics:
        if m not in df:
            continue
        for r in decade_table(yrs, df[m].to_numpy(float)):
            rows.append({"metric": m, **r})
    if not rows:
        return pd.DataFrame()
    t = pd.DataFrame(rows)
    return t.pivot_table(index="metric", columns="decade", values="mean").reindex(
        [m for m in metrics if m in set(t["metric"])])


def detector_fpr(df: pd.DataFrame, detectors: dict[str, str]) -> pd.DataFrame:
    rows = []
    for m, rule in detectors.items():
        if m not in df:
            continue
        v = df[m].to_numpy(float)
        thr = float(rule.lstrip(">"))
        flagged = np.isfinite(v) & (v > thr)
        k, n = int(flagged.sum()), int(np.isfinite(v).sum())
        lo, hi = _wilson(k, n)
        rows.append({"detector": f"{m} {rule}", "flagged": k, "n": n, "fpr": k / n if n else np.nan,
                     "ci95_lo": lo, "ci95_hi": hi})
    return pd.DataFrame(rows)


def _wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return float(max(0.0, c - h)), float(min(1.0, c + h))


def write_tables(results_dir: str, name: str, train: pd.DataFrame, heldout: pd.DataFrame | None, prereg: dict,
                 extra_md: list[str] | None = None) -> None:
    os.makedirs(results_dir, exist_ok=True)
    md = [f"# Base rates: {name}", ""]
    md += extra_md or []
    exps = sorted({e for v in train.get("experiments", pd.Series(dtype=str)).dropna() for e in str(v).split(",")
                   if e}) or ["all"]
    for exp in exps:
        sub = train if exp == "all" else train[train["experiments"].fillna("").apply(
            lambda v, e=exp: e in str(v).split(","))]
        sub = sub[sub.get("error", "") == ""] if "error" in sub else sub
        md += [f"## {exp}: training split (n = {len(sub)})", ""]
        if "year" in sub and sub["year"].notna().any():
            t = decade_means(sub, TABLE_METRICS)
            t.to_csv(os.path.join(results_dir, f"decades_{exp}.csv"))
            counts = sub.groupby((sub["year"] // 10 * 10).astype("Int64")).size()
            md += ["Pieces per decade: " + ", ".join(f"{int(k)}s: {v}" for k, v in counts.items()), ""]
            md += [_md_table(t), ""]
        overall = sub[[m for m in TABLE_METRICS if m in sub]].mean().to_frame("mean")
        overall["share_nonzero"] = (sub[[m for m in TABLE_METRICS if m in sub]] > 0).mean()
        overall.to_csv(os.path.join(results_dir, f"overall_{exp}.csv"))
        md += ["Overall means and share of pieces with a non-zero value:", "", _md_table(overall), ""]
    held = heldout if isinstance(heldout, dict) else ({"all": heldout} if heldout is not None else {})
    for exp, h in held.items():
        if h is None or not len(h):
            continue
        h = h[h.get("error", "") == ""] if "error" in h else h
        fpr = detector_fpr(h, prereg["binary_detectors"])
        fpr.to_csv(os.path.join(results_dir, f"detector_fpr_heldout_{exp}.csv"), index=False)
        md += [f"## {exp}: detector false-positive rates on held-out pieces (n = {len(h)})", "",
               "Every held-out piece predates the cutoff, so any flag is a false positive for a post-1909 style "
               "detector (Wilson 95% CI).", "", _md_table(fpr.set_index("detector")), ""]
        if "split" in h and (h["split"] == "val").any():
            q = prereg["coherence"]["floor_percentile_of_heldout"] / 100
            v = h[h["split"] == "val"]
            floors = {m: float(v[m].quantile(q)) for m in prereg["coherence"]["metrics"] if m in v}
            md += [f"Coherence floors ({int(q * 100)}th percentile of the val split, n = {len(v)}): "
                   + ", ".join(f"`{k}` >= {x:.4g}" for k, x in floors.items()), ""]
    with open(os.path.join(results_dir, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md))


def _md_table(df: pd.DataFrame) -> str:
    if df is None or not len(df):
        return "(empty)"
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join([df.index.name or ""] + cols) + " |", "|" + "---|" * (len(cols) + 1)]
    for idx, row in df.iterrows():
        cells = []
        for v in row.tolist():
            if isinstance(v, float):
                cells.append("" if v != v else f"{v:.4g}")
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join([str(idx)] + cells) + " |")
    return "\n".join(lines)


_IDX = None


def _copy_one(item):
    from .copying import longest_copy
    from .piece import parse_abc

    r = longest_copy(parse_abc(item.abc), _IDX)
    return {"id": item.id, "split": item.meta.get("split"), "copy_bars": r.longest_bars,
            "copy_notes": r.longest_notes, "copy_source": r.longest_source}


def heldout_copy_rates(build: str, experiment: str, index_path: str, results_dir: str,
                       workers: int | None = None) -> list[str]:
    """Longest span each held-out (val + test) piece shares with the experiment's training split: the base rate of
    the copy rule (>= 4 bars disqualifies a sample) on real pre-cutoff music that was never trained on."""
    from multiprocessing import get_context

    from .copying import CopyIndex
    from .io import iter_jsonl

    global _IDX
    _IDX = CopyIndex.load(index_path)
    items = []
    for split in ("val", "test"):
        for it in iter_jsonl(os.path.join(build, f"{split}.jsonl"), experiment):
            if it.abc:
                it.meta["split"] = split
                items.append(it)
    with get_context("fork").Pool(default_workers(workers)) as pool:
        df = pd.DataFrame(pool.map(_copy_one, items, chunksize=4))
    os.makedirs(results_dir, exist_ok=True)
    df.sort_values("copy_bars", ascending=False).to_csv(
        os.path.join(results_dir, f"copy_heldout_{experiment}.csv"), index=False)
    md = [f"## {experiment}: longest span shared with the training split, held-out pieces (n = {len(df)})", "",
          "| copied span | pieces | share | 95% CI |", "|---|---|---|---|"]
    for thr in (4, 8, 16):
        k = int((df["copy_bars"] >= thr).sum())
        lo, hi = _wilson(k, len(df))
        md.append(f"| >= {thr} bars | {k} | {k / len(df):.3f} | {lo:.3f}-{hi:.3f} |")
    md += ["", f"Per piece: `copy_heldout_{experiment}.csv` (shared spans between held-out and training pieces are "
           "cross-source duplicates or genuine borrowing such as parody masses).", ""]
    return md


def load_prereg(path: str) -> dict:
    return json.load(open(path, encoding="utf-8"))

"""Validation summaries for the music21 bundled corpus: per-piece table of named works and per-collection means."""

from __future__ import annotations

import pandas as pd

SHOW = ["year", "bucket", "n_bars", "h1_long_short_share", "h1_triplet_ls_share", "h2_lhl_melody_per_bar",
        "h2_wnbd", "h2_vdh_untied_per_bar", "h2_vdh_tied_per_bar", "h3_extended_beat_share",
        "h3_tritone_sub_per100", "h4_12bar_any", "h4_blue_any_per100", "h5_form_any", "h5_multistrain",
        "h6_local_key_clarity", "h6_pc_entropy", "h6_wholetone_bar_share", "tr_nk_tritone_freq",
        "tr_nk_nondiatonic_freq", "coh_bar_validity"]


def _fmt(v) -> str:
    if isinstance(v, float):
        return "" if v != v else f"{v:.3g}"
    return str(v)


def single_piece_table(df: pd.DataFrame) -> str:
    named = df[~df["id"].str.contains("#") & ~df["id"].str.startswith("music21:bach/")].copy()
    named["piece"] = named["id"].str.replace("music21:", "", regex=False)
    cols = [c for c in SHOW if c in named]
    lines = ["## Named pieces", "", "| piece | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for _, r in named.sort_values("year").iterrows():
        lines.append(f"| {r['piece']} | " + " | ".join(_fmt(r[c]) for c in cols) + " |")
    coll = df[df["id"].str.contains("#") | df["id"].str.startswith("music21:bach/")].copy()
    coll["collection"] = coll["id"].str.extract(r"music21:([^/]+)/")[0]
    num = [c for c in cols if c not in ("year", "bucket")]
    g = coll.groupby("collection")[num].mean()
    n = coll.groupby("collection").size()
    lines += ["", "## Collections (means)", "", "| collection | n | " + " | ".join(num) + " |",
              "|---|---|" + "---|" * len(num)]
    for idx, r in g.iterrows():
        lines.append(f"| {idx} | {n[idx]} | " + " | ".join(_fmt(r[c]) for c in num) + " |")
    errs = df[df.get("error", "") != ""] if "error" in df else df.iloc[0:0]
    lines += ["", f"Parse/feature errors: {len(errs)} of {len(df)}."]
    for _, r in errs.head(10).iterrows():
        lines.append(f"- {r['id']}: {r['error']}")
    return "\n".join(lines)

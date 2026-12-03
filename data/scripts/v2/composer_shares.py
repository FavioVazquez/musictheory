"""Composer, composer-death-decade and source shares of the main1909 training set (all splits) and of its train split,
v1.4.2 against v2, by notes. Writes reports/v2/composer_shares.json.

  .venv/bin/python -I scripts/v2/composer_shares.py

Composer names are not normalised across sources ("Bach, Johann Sebastian", "J. S. Bach", "Johann Sebastian Bach
(1685-1750)"), so shares group by an approximate key: surname plus the initials of the given names, dates and
punctuation dropped ("bach js"; J. C. Bach stays "bach jc"). Works without a composer group under "(none)".
"""
from __future__ import annotations

import json
import os
import re
import unicodedata

import pandas as pd

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(DATA, "reports", "v2", "composer_shares.json")


def key(name) -> str:
    if not isinstance(name, str) or not name.strip():
        return "(none)"
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\(.*?\)|\d{3,4}\s*[-–]?\s*\d{0,4}", " ", s)
    if "," in s:
        last, first = s.split(",", 1)
    else:
        toks = re.sub(r"\.", ". ", s).split()
        if not toks:
            return "(none)"
        last, first = toks[-1], " ".join(toks[:-1])
    last = re.sub(r"[^a-z]", "", last)
    inits = "".join(t[0] for t in re.split(r"[\s.\-]+", first) if t and t[0].isalpha())
    return f"{last} {inits}".strip() or "(none)"


def shares(w: pd.DataFrame) -> dict:
    n = w.notes.sum()
    comp = (w.groupby(w.composer.map(key)).notes.sum() / n).sort_values(ascending=False)
    dd = w.composer_death.map(lambda d: "unknown" if pd.isna(d) else f"{int(d) // 10 * 10}s")
    dec = (w.groupby(dd).notes.sum() / n).sort_index()
    src = (w.groupby("source").notes.sum() / n).sort_values(ascending=False)
    return {"works": int(len(w)), "notes": int(n),
            "top_composers": {k: round(float(v), 4) for k, v in comp.head(15).items()},
            "composer_death_decade": {k: round(float(v), 4) for k, v in dec.items()},
            "top_sources": {k: round(float(v), 4) for k, v in src.head(12).items()}}


def main() -> None:
    out = {"unit": "share of notes", "composer_key": "surname + given-name initials (approximate, see docstring)"}
    for v in ("v1.4.2", "v2"):
        w = pd.read_parquet(os.path.join(DATA, "build", v, "works.parquet"))
        t = w[(w.set == "train") & w.experiments.fillna("").str.contains("main1909")]
        out[v] = {"main1909_all_splits": shares(t), "main1909_train_split": shares(t[t.split == "train"])}
        if v == "v2":
            new = t[t.get("v2_new", False) == True]  # noqa: E712
            out[v]["main1909_new_in_v2"] = shares(new)
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

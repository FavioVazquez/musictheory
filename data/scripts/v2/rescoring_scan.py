"""Completeness check for the re-scoring review (director 2026-11-24, ruling 2: a title or credit naming a scoring
other than the work's original one is a version under FRAME (a1)).

  .venv/bin/python -I scripts/v2/rescoring_scan.py [--version v2] [--out work/v2/factcheck/rescoring_unreviewed.csv]

Lists every admitted new PDMX record (train/val/test) whose catalogue title names an instrument, a voicing, a voice
part or an ensemble (fixed pattern below, the run-7 audit's broadened scan) and has no row in
reports/v2/rescoring_review.csv. The review is complete when this list is empty. Part names are read from the file.
"""
from __future__ import annotations

import argparse
import os
import re
import zipfile

import pandas as pd

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCORING = re.compile(
    r"(?i)\b(flutes?|flauto|flauti|fl[uû]te|fl[oö]te|piccolo|oboes?|hautbois|clarinets?|clarinette|klarinette|bassoons?|"
    r"fagott?|fagot|horns?|corno|cor|trumpets?|trompete|tromba|trompeten\w*|trombones?|posaune|tubas?|cornett?o?|"
    r"violins?|violino|violon|geige|violas?|bratsche|cellos?|violoncell\w*|double\s*bass|contrabass\w*|violone|gamba|"
    r"viols?|pianos?|pianoforte|klavier|clavier|clavecin|organ|orgel|organo|harps?|harfe|harpe|arpa|guitars?|guitare|"
    r"gitarre|chitarra|guitarra|harpsichord|cembalo|lute|laute|liuto|recorders?|blockfl[oö]te|saxophones?|sax|ukulele|"
    r"mandolin\w*|accordion|harmonica|glass\s+harmonica|"
    r"satb|sab|ssa|ssaa|ssat|ssatb|satbb|ttbb|ttb|atb|stb|tb|"
    r"soprano|sopran|alto|alt|tenor|tenore|bass|basso|baritone?|bariton|baryton|"
    r"voices?|voce|voci|vocibus|stimme|stimmen|chorus|chor|chore?|choir|coro|"
    r"duo|duet|duett|trio|terzett|quartet|quartett|quintet|quintett|sextet|ensemble|orchestra|orchester|band|brass|"
    r"winds?|woodwinds?|strings?|archi|parts?)\b")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v2")
    ap.add_argument("--out", default=os.path.join(DATA, "work", "v2", "factcheck", "rescoring_unreviewed.csv"))
    a = ap.parse_args()
    w = pd.read_parquet(os.path.join(DATA, "build", a.version, "works.parquet"))
    p = w[(w.v2_new == True) & w.source.str.startswith("pdmx") & (w.set == "train")]  # noqa: E712
    reviewed = set(pd.read_csv(os.path.join(DATA, "reports", "v2", "rescoring_review.csv")).id)
    rows = []
    for i, t, path, sp, comp in zip(p.id, p.title, p.source_path, p.split, p.composer):
        m = SCORING.search(t or "")
        if not m or i in reviewed:
            continue
        with zipfile.ZipFile(os.path.join(DATA, path)) as z:
            d = b"".join(z.read(n) for n in z.namelist() if n.endswith((".xml", ".musicxml"))
                         and not n.startswith("META-INF")).decode("utf-8", "replace")
        parts = "; ".join(x.strip() for x in re.findall(r"<part-name[^>]*>([^<]*)<", d))[:160]
        rows.append({"id": i, "split": sp, "title": t, "composer": comp, "word": m.group(0), "parts": parts})
    out = pd.DataFrame(rows, columns=["id", "split", "title", "composer", "word", "parts"])
    out.to_csv(a.out, index=False)
    print(f"admitted new PDMX {len(p)}; title matches without a review row: {len(out)} -> {os.path.relpath(a.out, DATA)}")


if __name__ == "__main__":
    main()

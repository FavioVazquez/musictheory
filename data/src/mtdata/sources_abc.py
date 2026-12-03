"""ABC tunebooks bundled in the music21 corpus (installed from the PyPI mirror, music21==10.5.2).

Each tune is one work, dated by the publication of the printed collection it was transcribed from (folk/anonymous
rule). Titles, ``R:`` rhythm names, ``N:``/``Z:`` notes, quoted annotations, fingerings and bowings are all dropped by
the canonicalizer (only notes, rhythm, bars, key and metre survive).
"""

from __future__ import annotations

import os
import re

import music21

CORPUS = os.path.join(os.path.dirname(music21.__file__), "corpus")
DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# directory -> (latest publication year, evidence, licence)
ABC_BOOKS = {
    "ryansMammoth": (1883, "Ryan's Mammoth Collection, Boston: Elias Howe 1883", "music21 corpus (encoder: Ray Davies)"),
    "oneills1850": (1903, "O'Neill, Music of Ireland (1850 melodies), Chicago 1903", "GPL v2+ (O'Neill's Project)"),
    "airdsAirs": (1803, "Aird, A Selection of Scotch, English, Irish and Foreign Airs, Glasgow 1782-1803",
                  "music21 corpus"),
}


def split_tunes(text: str) -> list[str]:
    parts = re.split(r"(?m)^(?=X:)", text)
    return [p for p in parts if p.startswith("X:")]


def abc_rows() -> list[dict]:
    rows = []
    for book, (year, ev, lic) in ABC_BOOKS.items():
        d = os.path.join(CORPUS, book)
        for f in sorted(os.listdir(d)):
            if not f.endswith(".abc"):
                continue
            full = os.path.join(d, f)
            with open(full, encoding="utf-8", errors="replace") as fh:
                tunes = split_tunes(fh.read())
            for i, t in enumerate(tunes):
                m = re.search(r"(?m)^T:\s*(.*)$", t)
                title = m.group(1).strip() if m else ""
                rm = re.search(r"(?m)^R:\s*(.*)$", t)
                rhythm = rm.group(1).strip() if rm else ""
                rows.append({
                    "id": f"music21-corpus:{book}/{os.path.splitext(f)[0]}#{i}",
                    "source": f"music21-corpus/{book}", "source_path": f"music21/corpus/{book}/{f}#{i}",
                    "format": "abc", "title": title, "composer": None, "composer_birth": None,
                    "composer_death": None, "year": year, "year_source": f"collection:{ev}", "first_pub_year": year,
                    "edition": ev, "edition_year": year, "license": lic,
                    "license_class": "open" if "GPL" in lic else "research_only", "role": "train",
                    "tags": [], "date_reason": "", "editorial_sigs": [], "_rhythm": rhythm,
                })
    return rows


def load_tune(source_path: str) -> str:
    rel, idx = source_path.split("#")
    full = os.path.join(CORPUS, rel.split("music21/corpus/", 1)[1])
    with open(full, encoding="utf-8", errors="replace") as fh:
        return split_tunes(fh.read())[int(idx)]

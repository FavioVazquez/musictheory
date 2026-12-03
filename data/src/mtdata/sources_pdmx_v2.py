"""v2 PDMX source (reports/v2/FRAME.md (a1) and amendment A4): every file of the registered pool that the frame dates.

Pool and dating were applied by scripts/v2/pdmx_frame.py (reports/v2/frame/pdmx_frame.csv.gz): composer resolved to
one Wikidata person who died <= 1909 (year = death year, composer_death_upper_bound), with is_original, more than 32
parts and Fanny Hensel already rejected there. A4: files of the A4 class with a first publication <= 1909 on primary
or catalogue-level evidence (reports/v2/a4/final.csv, final == admit); year = first publication.
Screens applied here, on the file itself (failures excluded, never repaired):
  * v1.4.2 `sources_pdmx.screen()`: any <harmony> chord symbol; an arrangement/transcription/adaptation/version credit;
  * FRAME (a1) instrument screen: a part name naming an instrument that did not exist before the composer's death
    (drum set/kit, electric or bass guitar, synthesizer, electric piano, theremin; saxophone if the composer died
    before 1846; sousaphone before 1893; celesta before 1886). For an A4 admit the bound is the publication year.
Never ranks or filters by PDMX rating, genre or tags. Files are extracted once from mxl.tar.gz into
raw/zenodo/pdmx_v9/v2/ (their own directory).
"""
from __future__ import annotations

import csv
import gzip
import os
import re
import tarfile
import zipfile

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PDMX = os.path.join(DATA, "raw", "zenodo", "pdmx_v9")
TAR = os.path.join(PDMX, "mxl.tar.gz")
OUT = os.path.join(PDMX, "v2")
FRAME = os.path.join(DATA, "reports", "v2", "frame", "pdmx_frame.csv.gz")
A4_FINAL = os.path.join(DATA, "reports", "v2", "a4", "final.csv")
SOURCE = "pdmx-v9 (zenodo 15571083)"
DATED = "dated (composer death <= 1909)"

# exactly FRAME (a1)'s list; "Bass Drum", "Snare Drum", "Kettle drums" are period instruments and are not matched
_ALWAYS = re.compile(r"(?i)drum\s*-?\s*(set|kit)|drumset|electric\s+(guitar|bass|piano)|bass\s+guitar|e-bass\b|"
                     r"synth|theremin|e\.\s*piano")
_LATER = [(re.compile(r"(?i)sax"), 1846), (re.compile(r"(?i)sousaphone"), 1893), (re.compile(r"(?i)celest[ae]"), 1886)]


def instrument_screen(part_names: list[str], bound: int | None) -> str | None:
    for p in part_names:
        if _ALWAYS.search(p):
            return f"anachronistic instrument in part name: {p[:40]}"
        for rx, first in _LATER:
            if bound is not None and bound < first and rx.search(p):
                return f"anachronistic instrument in part name ({p[:40]}; before {first})"
    return None


# director 2026-11-24 (audit B1): FRAME (a1)'s "any arrangement, transcription, adaptation or version credit", read
# completely: v1.4.2's screen() reads only credit-words/words/titles/rights with _ARR. Added, exclusion-only:
#   * any non-empty <creator type="arranger">;
#   * every <creator> (composer/lyricist/translator fields often carry "Arr:", "Arranged by", "Transcribed by"), the
#     file's credit texts and its titles, against _ARR plus the credit wordings the audit found (_ARR_MORE);
#   * a copyright notice with a year after 1909 in <rights>, <credit-words> or <words> (re-audit run 2) (a modern edition's notice, e.g. "(c) Copyright 1986 by ...");
#   * the PDMX catalogue title / song_name against the registered _ARR.
_ARR_MORE = re.compile(r"(?i)\badap\.|\barr\.|\barrg?t?\.|\barreg|\btrascr|\borch\.|\bharm\.\s*(?::|by|[A-Z])|"
                       r"\bsov\.|\bsovit|\btrans\.\s|\bbearb\.|\bbew\.|\binstr\.\s*(?::|by)|"  # abbreviations (director 2026-11-24, eval tag check 1)
                       r"\btranscr|arranj|simplif|reali[sz](?:ation|ed|ing)|orchestrat(?:ed|ion|or)|\breduced\b|(?:as )?performed by|\breduction\b|easy version|"
                       r"beginner|\bcover\b|remix|instrument(?:ed|ation) by|\bfor (?:string orchestra|organ|brass|band|"
                       r"saxophone|sax|guitar|ukulele|wind|clarinet quartet|quartet)\b|pour orchestre")
_COPY = re.compile(r"(?i)(?:copyright|\u00a9).*\b(?:19[1-9]\d|20\d\d)\b|\b(?:19[1-9]\d|20\d\d)\b.*(?:copyright|\u00a9)")


def credit_screen(path: str, catalogue_titles: list[str]) -> str | None:
    from .sources_pdmx import _ARR
    with zipfile.ZipFile(path) as z:
        data = b"".join(z.read(n) for n in z.namelist() if n.endswith((".xml", ".musicxml"))
                        and not n.startswith("META-INF"))
    dec = lambda b: b.decode("utf-8", "replace").strip()  # noqa: E731
    for kind, val in re.findall(rb'<creator[^>]*type="([^"]*)"[^>]*>([^<]*)<', data):
        if kind == b"arranger" and dec(val):
            return f"arrangement credit (creator arranger): {dec(val)[:60]}"
    for kind, val in re.findall(rb'<creator[^>]*type="([^"]*)"[^>]*>([^<]*)<', data):
        if _ARR.search(val) or _ARR_MORE.search(dec(val)):
            return f"arrangement credit (creator {dec(kind)}): {dec(val)[:60]}"
    for val in re.findall(rb"<(?:credit-words|words|work-title|movement-title)[^>]*>([^<]*)<", data):
        if _ARR_MORE.search(dec(val)):
            return f"arrangement credit (credit text): {dec(val)[:60]}"
    # a modern copyright notice anywhere in the score's own texts (CPDL editors write it in credit-words/words)
    for val in re.findall(rb"<(?:rights|credit-words|words)[^>]*>([^<]*)<", data):
        if _COPY.search(dec(val)):
            return f"arrangement credit (modern copyright notice): {dec(val)[:60]}"
    for t in catalogue_titles:
        if t and _ARR.search(t.encode("utf-8")):
            return f"arrangement credit (PDMX catalogue title): {t[:60]}"
    return None


def part_names(path: str) -> list[str]:
    with zipfile.ZipFile(path) as z:
        data = b"".join(z.read(n) for n in z.namelist() if n.endswith((".xml", ".musicxml"))
                        and not n.startswith("META-INF"))
    return [m.decode("utf-8", "replace") for m in re.findall(rb"<part-(?:name|abbreviation)[^>]*>([^<]*)<", data)]


def wanted() -> dict[str, dict]:
    """mxl path -> {'kind': 'frame'|'a4', ...frame or A4 fields}."""
    out: dict[str, dict] = {}
    with gzip.open(FRAME, "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["reason"] == DATED:
                out[r["mxl"]] = {"kind": "frame", **r}
    if os.path.exists(A4_FINAL):
        for r in csv.DictReader(open(A4_FINAL, encoding="utf-8")):
            if r["mxl"].startswith("./mxl") and r["final"] == "admit":
                out[r["mxl"]] = {"kind": "a4", **r}
    return out


def extract(paths: list[str]) -> None:
    os.makedirs(OUT, exist_ok=True)
    want = {p.lstrip("./") for p in paths if not os.path.exists(os.path.join(OUT, os.path.basename(p)))}
    if not want:
        return
    with tarfile.open(TAR, "r:gz") as tf:
        for m in tf:
            name = m.name.split("PDMX/", 1)[-1].lstrip("./")
            if name in want and m.isfile():
                with tf.extractfile(m) as src, open(os.path.join(OUT, os.path.basename(name)), "wb") as dst:
                    dst.write(src.read())


def pdmx_rows_v2() -> list[dict]:
    import pandas as pd

    from .sources_pdmx import screen
    from .tags import tag
    w = wanted()
    extract(list(w))
    meta = pd.read_csv(os.path.join(PDMX, "PDMX.csv"), usecols=["mxl", "title", "song_name", "license", "composer_name"],
                       low_memory=False).set_index("mxl")
    frame = {}
    with gzip.open(FRAME, "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            frame[r["mxl"]] = r
    rows = []
    for p, info in w.items():
        f = os.path.join(OUT, os.path.basename(p))
        if not os.path.exists(f):
            continue
        m = meta.loc[p] if p in meta.index else None
        title = (str(m["title"]) if m is not None and isinstance(m["title"], str) else "") or \
                (str(m["song_name"]) if m is not None and isinstance(m["song_name"], str) else "")
        fr = frame.get(p, {})
        birth = int(fr["birth"]) if fr.get("birth") else None
        death = int(fr["death"]) if fr.get("death") else None
        if info["kind"] == "a4":
            from .v2_rules import latest_pub_year
            y = latest_pub_year(info["first_pub_year"])
            ysrc, fpy, bound = f"A4 first publication ({info['evidence_type']}): {info['source_url']}", y, y
        else:
            y, ysrc, fpy, bound = death, "composer_death_upper_bound", None, death
        cat = [str(m[k]) for k in ("title", "song_name") if m is not None and isinstance(m[k], str)]
        rej = screen(f) or credit_screen(f, cat) or instrument_screen(part_names(f), bound)
        comp = m["composer_name"] if m is not None and isinstance(m["composer_name"], str) else None
        rows.append({
            "id": f"pdmx:{os.path.basename(p)[:-4]}", "source": SOURCE, "source_path": os.path.relpath(f, DATA),
            "format": "musicxml", "title": title, "composer": comp, "composer_birth": birth, "composer_death": death,
            "year": y, "year_source": ysrc, "first_pub_year": fpy, "edition": "MuseScore user score (PDMX)",
            "edition_year": None,
            "license": f"CC BY 4.0 (PDMX dataset; score marked {m['license'] if m is not None else '?'})",
            "license_class": "open", "role": "exclude" if rej else "train",
            "tags": sorted(set(tag([title], source=SOURCE, composer=comp))), "date_reason": rej or "",
            "editorial_sigs": [], "pdmx_kind": info["kind"], "wikidata_qid": fr.get("qid") or None,
            "a4_evidence": info.get("evidence_type") if info["kind"] == "a4" else None,
        })
    return rows

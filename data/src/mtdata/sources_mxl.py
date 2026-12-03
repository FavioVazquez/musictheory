"""MusicXML sources: OpenScore Lieder, OpenScore String Quartets (CC0), ASAP scores (CC BY-NC-SA 4.0).

None of them carries per-work composition dates, so a work is dated only by its composer's death year as an upper
bound (``composer_death_upper_bound``); works by composers who died after 1909 stay undated and are excluded.
Composer dates come from the corpora's own composers tables (Wikidata-linked) and, for ASAP, from ASAP_COMPOSERS.
"""

from __future__ import annotations

import csv
import os
import re
import zipfile

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GH = os.path.join(DATA, "raw", "github")

# ASAP composer folder -> (name, birth, death). Standard reference dates.
ASAP_COMPOSERS = {
    "Bach": ("Bach, Johann Sebastian", 1685, 1750), "Balakirev": ("Balakirev, Mily", 1837, 1910),
    "Beethoven": ("Beethoven, Ludwig van", 1770, 1827), "Brahms": ("Brahms, Johannes", 1833, 1897),
    "Chopin": ("Chopin, Frederic", 1810, 1849), "Debussy": ("Debussy, Claude", 1862, 1918),
    "Glinka": ("Glinka, Mikhail", 1804, 1857), "Haydn": ("Haydn, Joseph", 1732, 1809),
    "Liszt": ("Liszt, Franz", 1811, 1886), "Mozart": ("Mozart, Wolfgang Amadeus", 1756, 1791),
    "Prokofiev": ("Prokofiev, Sergei", 1891, 1953), "Rachmaninoff": ("Rachmaninoff, Sergei", 1873, 1943),
    "Ravel": ("Ravel, Maurice", 1875, 1937), "Schubert": ("Schubert, Franz", 1797, 1828),
    "Schumann": ("Schumann, Robert", 1810, 1856), "Scriabin": ("Scriabin, Alexander", 1872, 1915),
}


def _yaml_composers(path: str) -> dict[str, tuple[str, int | None, int | None]]:
    """Minimal reader for OpenScore composers.yaml (StrictYAML, flat 2-level maps): path -> (name, born, died)."""
    out, cur = {}, {}

    def flush():
        if cur.get("path"):
            out[cur["path"]] = (cur.get("name", cur["path"]), _int(cur.get("born")), _int(cur.get("died")))

    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            if re.match(r"^\S.*:\s*$", ln) and not ln.startswith("#"):
                flush()
                cur = {}
            m = re.match(r"^\s+(\w+):\s*(.*)$", ln)
            if m:
                cur[m.group(1)] = m.group(2).strip().strip("'\"")
    flush()
    return out


def _unescape(name: str) -> str:
    return re.sub(r"#U([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), name)


def _int(v):
    try:
        return int(str(v)[:4])
    except (TypeError, ValueError):
        return None


def _row(rid, source, full, title, composer, birth, death, lic, lic_class):
    return {
        "id": rid, "source": source, "source_path": os.path.relpath(full, DATA), "format": "musicxml",
        "title": title, "composer": composer, "composer_birth": birth, "composer_death": death,
        "year": death, "year_source": "composer_death_upper_bound" if death else "", "first_pub_year": None,
        "edition": None, "edition_year": None, "license": lic, "license_class": lic_class, "role": "train",
        "tags": [], "date_reason": "" if death else "composer without dates", "editorial_sigs": [],
    }


def lieder_rows() -> list[dict]:
    base = os.path.join(GH, "OpenScore__Lieder")
    comps = _yaml_composers(os.path.join(base, "data", "composers.yaml"))
    rows = []
    for dp, _dn, fn in os.walk(os.path.join(base, "scores"), followlinks=True):
        for f in sorted(fn):
            if not f.endswith(".mxl"):
                continue
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, os.path.join(base, "scores"))
            cpath = _unescape(rel.split(os.sep)[0])  # folder names escape non-ASCII as #U00e8
            name, b, d = comps.get(cpath, (cpath.replace("_", " "), None, None))
            rows.append(_row(f"openscore-lieder:{os.path.splitext(rel)[0]}", "OpenScore/Lieder", full,
                             rel.replace("_", " "), name, b, d, "CC0 1.0 (repo LICENSE.txt)", "open"))
    return rows


def sq_rows() -> list[dict]:
    base = os.path.join(GH, "OpenScore__StringQuartets")
    comps = {}
    with open(os.path.join(base, "data", "composers.tsv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            comps[r["path"]] = (r["name"], _int(r["born"]), _int(r["died"]))
    rows = []
    for dp, _dn, fn in os.walk(os.path.join(base, "scores"), followlinks=True):
        for f in sorted(fn):
            if not f.endswith(".mxl"):
                continue
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, os.path.join(base, "scores"))
            cp = _unescape(rel.split(os.sep)[0])
            name, b, d = comps.get(cp, (cp, None, None))
            rows.append(_row(f"openscore-sq:{os.path.splitext(rel)[0]}", "OpenScore/StringQuartets", full,
                             rel.replace("_", " "), name, b, d, "CC0 1.0 (repo LICENSE.txt)", "open"))
    return rows


def asap_rows() -> list[dict]:
    base = os.path.join(GH, "fosfrancesco__asap-dataset")
    seen, rows = set(), []
    with open(os.path.join(base, "metadata.csv"), encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            x = r["xml_score"]
            if not x or x in seen:
                continue
            seen.add(x)
            name, b, d = ASAP_COMPOSERS.get(r["composer"], (r["composer"], None, None))
            rows.append(_row(f"asap:{r['folder']}", "fosfrancesco/asap-dataset", os.path.join(base, x),
                             r["title"].replace("_", " "), name, b, d, "CC BY-NC-SA 4.0 (repo LICENSE.md)", "nc"))
    return rows


def mxl_rows() -> list[dict]:
    return lieder_rows() + sq_rows() + asap_rows()


_NOTE_BLOCK = re.compile(rb"<note\b.*?</note>", re.S)


def mxl_note_count(path: str) -> int:
    """Independent count of sounding, non-grace <note> elements (chord tones each count)."""
    if path.endswith(".mxl"):
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.endswith((".xml", ".musicxml")) and not n.startswith("META-INF")]
            data = b"".join(z.read(n) for n in names)
    else:
        with open(path, "rb") as fh:
            data = fh.read()
    n = 0
    for m in _NOTE_BLOCK.finditer(data):
        blk = m.group(0)
        if b"<rest" in blk or b"<grace" in blk or b"<unpitched" in blk:
            continue
        n += 1
    return n

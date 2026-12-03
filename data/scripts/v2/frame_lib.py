"""Shared helpers for the v2 sampling frame (reports/v2/FRAME.md). Metadata only: nothing here opens a scan."""
from __future__ import annotations

import glob
import gzip
import hashlib
import json
import os
import re
import time
import urllib.parse
import urllib.request

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SEED = "20261123"
UA = "musictheory-research-client"

STRATA = ["1750-1829", "1830s", "1840s", "1850s", "1860s", "1870s", "1880s", "1890s", "1900s"]
PER_STRATUM = {s: 111 for s in STRATA} | {"1900s": 112}
LOC_SHARE = 56  # per stratum; the rest is IMSLP


def order(salt: str, item_id: str) -> str:
    return hashlib.sha256(f"{SEED}:{salt}:{item_id}".encode()).hexdigest()


def stratum(year: int | None) -> str | None:
    if year is None or year < 1750 or year > 1909:
        return None
    if year < 1830:
        return "1750-1829"
    return f"{year // 10 * 10}s"


_YEAR = re.compile(r"(?<!\d)(1[5-9]\d\d|20[0-2]\d)(?!\d)")
_PLATE = re.compile(r"(?i)\b(?:plate|pl\.|platte|cotage|no\.|nr\.|n°|op\.|opus|catalogue|cat\.)\s*[A-Z]{0,4}[\s.]*[\d][\d.,\s-]*")
_REPRINT = re.compile(r"(?i)reprint|r[ée]impression|nachdruck|ristampa|reimpresi[oó]n|facsimile|faksimile|reissue|"
                      r"r[ée][ée]dition|neuauflage|later printing")
_CA = re.compile(r"(?i)\b(?:ca\.?|c\.|circa|um|vers|ante|before|after|post)\s*\[?\s*(1[5-9]\d\d)")
_MS = re.compile(r"(?i)manuscri|autograph|\bMS\b|handschrift|copyist")
_RANGE2 = re.compile(r"(?<!\d)(1[5-9])(\d\d)\s*[-–/]\s*(\d\d)(?!\d)")
_NOISE = re.compile(r"\x7fUNIQ[^\x7f]*\x7f|https?://\S+|\[\[|\]\]")


def imprint_year(pubinfo: str | None) -> tuple[int | None, str]:
    """Imprint year of an IMSLP edition from its Publisher Information (reports/v2/FRAME.md section 2):
    wiki markers and URLs removed; plate/opus/catalogue numbers removed; a 'ca.'/'circa'/'after' year counts as
    year + 10 (conservative); the latest year wins. Reprints and facsimiles are not eligible (their own printing
    is later and usually undated). Returns (year, reason)."""
    if not pubinfo or not pubinfo.strip():
        return None, "no publisher information"
    txt = _NOISE.sub(" ", pubinfo)
    if _REPRINT.search(txt):
        return None, "reprint/facsimile"
    if _MS.search(txt):
        return None, "manuscript (not a publication)"
    txt = _RANGE2.sub(lambda m: f"{m.group(1)}{m.group(2)}-{m.group(1)}{m.group(3)}", txt)
    ca = [int(y) + 10 for y in _CA.findall(txt)]
    txt = _CA.sub(" ", txt)
    txt = _PLATE.sub(" ", txt)
    ys = [int(y) for y in _YEAR.findall(txt)] + ca
    if not ys:
        return None, "no year in publisher information"
    return max(ys), "ok" if not ca else "ok (circa + 10)"


def http_get(url: str, dest: str, tries: int = 6, pause: float = 1.0) -> bytes:
    """GET with a cache file (dest). Returns the body. Sleeps `pause` after a network fetch."""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        with open(dest, "rb") as f:
            return f.read()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    err = None
    for t in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=25) as r:
                body = r.read()
            with open(dest + ".part", "wb") as f:
                f.write(body)
            os.replace(dest + ".part", dest)
            time.sleep(pause)
            return body
        except Exception as e:  # noqa: BLE001 - network errors of every kind are retried
            err = e
            if getattr(e, "code", None) in (403, 404, 410):
                break  # a definite answer, not a network error
            ra = getattr(e, "headers", None) and e.headers.get("Retry-After")
            time.sleep(min(int(ra), 1200) if ra and str(ra).isdigit() else 10 * (t + 1))
    raise RuntimeError(f"GET failed {url}: {err}")


def ia_imslp_items() -> list[dict]:
    items = []
    for f in sorted(glob.glob(os.path.join(DATA, "raw/ia_imslp_catalog/2026-11-23/scrape.*.json"))):
        items += json.load(open(f))["items"]
    return items


def as_list(v) -> list:
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


_NOT_MUSIC = {"writings", "books", "libretti", "libretto"}


def ia_item_is_notated(it: dict) -> bool:
    subj = {s.strip().lower() for s in as_list(it.get("subject"))}
    return not (subj & _NOT_MUSIC)


def imslp_files(wikitext: str) -> list[dict]:
    """Parse the file blocks of an IMSLP work page: one dict per file with name, section, pubinfo, copyright."""
    out = []
    section = ""
    pos = 0
    for m in re.finditer(r"(?m)^(={2,5})\s*([^=\n]+?)\s*\1\s*$|\{\{#fte:imslpfile", wikitext):
        if m.group(1):
            if len(m.group(1)) <= 3:
                section = m.group(2).strip()
            continue
        start = m.end()
        depth, i = 1, start
        while i < len(wikitext) and depth:
            if wikitext.startswith("{{", i):
                depth += 1
                i += 2
            elif wikitext.startswith("}}", i):
                depth -= 1
                i += 2
            else:
                i += 1
        block = wikitext[start:i - 2]
        fields = {}
        for fm in re.finditer(r"(?m)^\|\s*([^=\n|]+?)\s*=(.*?)(?=^\||\Z)", block, re.S):
            fields[fm.group(1).strip()] = fm.group(2).strip()
        names = {k: v for k, v in fields.items() if re.fullmatch(r"File Name \d+", k)}
        for k, v in names.items():
            n = k.split()[-1]
            out.append({"name": v, "section": section, "desc": fields.get(f"File Description {n}", ""),
                        "pubinfo": fields.get("Publisher Information", ""),
                        "copyright": fields.get("Copyright", "")})
        pos = i
    return out


def norm_file(n: str) -> str:
    return urllib.parse.unquote(n).replace(" ", "_").strip().lower()


def write_csv_gz(path: str, rows: list[dict], cols: list[str]) -> None:
    import csv
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wt", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)

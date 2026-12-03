"""v2 OMR source (reports/v2/FRAME.md section 2): MusicXML movements exported by Audiveris 5.11.0 from the 1,000
sampled public-domain scans (LoC general sheet-music collections; IMSLP via its Internet Archive mirror).

Dating: year = first_pub_year = the scanned edition's own imprint year (LoC catalogue date; IMSLP Publisher
Information), so the availability rule holds by construction. Text: the canonical ABC carries no text at all
(mtdata.abc drops titles, lyrics, words, dynamics, chord symbols), and the record keeps only title and composer.
OMR-specific gates, applied here before canonicalisation (failures excluded, never repaired):
  * chord-symbol screen: any <harmony> element rejects the movement;
  * note count: at least 32 sounding notes (mxl_note_count);
  * bar-length gate: at least 90% of bars (first and last bar of each part, and bars marked implicit, excluded)
    last exactly what the time signature says; a bar's length is the furthest point of the MusicXML time cursor
    (notes and <forward> advance it, <backup> rewinds it). Lost dots, ties or tuplets break bar lengths.
The v1.4.2 gates (decoder round trip, independent note count, implausible metre, tuplet grammar) run in build_scores.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import os
import re
import zipfile
from fractions import Fraction
from xml.etree import ElementTree as ET

from .dates import years_in
from .modern_gate import TOKENS
from .sources_mxl import mxl_note_count

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAMPLE = os.path.join(DATA, "reports", "v2", "frame", "sample.csv")
OMR = os.path.join(DATA, "work", "v2", "omr")
ENGINE = "omr-audiveris-5.11.0"
MIN_NOTES = 32
MIN_BAR_OK = 0.90


def _xml(path: str) -> bytes:
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.endswith((".xml", ".musicxml")) and not n.startswith("META-INF")]
        return b"".join(z.read(n) for n in names[:1])


def bar_length_ok(data: bytes) -> tuple[float, int]:
    """Share of checked bars whose length (time-cursor extent) equals the time signature; (share, n_checked)."""
    root = ET.fromstring(data)
    ok = n = 0
    for part in root.iter("part"):
        measures = list(part.findall("measure"))
        div, beats, btype = 1, None, None
        for i, m in enumerate(measures):
            a = m.find("attributes")
            if a is not None:
                if a.findtext("divisions"):
                    div = int(float(a.findtext("divisions")))
                t = a.find("time")
                if t is not None and t.findtext("beats") and t.findtext("beat-type"):
                    try:
                        beats, btype = Fraction(t.findtext("beats")), int(t.findtext("beat-type"))
                    except (ValueError, ZeroDivisionError):
                        beats = None
            if i == 0 or i == len(measures) - 1 or beats is None or m.get("implicit") == "yes":
                continue  # first/last bar, no time signature yet, or a bar the notation marks as partial
            want = beats * Fraction(4, btype) * div
            cur = ext = Fraction(0)  # MusicXML time cursor: notes and <forward> advance it, <backup> moves it back
            has_note = False
            for el in m:
                d = el.findtext("duration")
                if el.tag == "note":
                    if el.find("grace") is not None or el.find("chord") is not None or not d:
                        continue
                    cur += Fraction(d)
                    has_note |= el.find("rest") is None
                elif el.tag == "forward" and d:
                    cur += Fraction(d)
                elif el.tag == "backup" and d:
                    cur -= Fraction(d)
                ext = max(ext, cur)
            if not has_note:
                continue
            n += 1
            ok += ext == want  # the bar's length is the furthest point its contents reach
    return (ok / n if n else 0.0), n


def omr_gate(path: str) -> tuple[str, dict]:
    """'' if the movement passes the OMR-specific gates, else the reason; plus measurements."""
    data = _xml(path)
    if b"<harmony" in data:
        return "chord symbols in OMR output (chord-symbol screen)", {}
    notes = mxl_note_count(path)
    if notes < MIN_NOTES:
        return f"fewer than {MIN_NOTES} notes ({notes})", {"omr_notes": notes}
    share, nb = bar_length_ok(data)
    meas = {"omr_notes": notes, "bar_ok_share": round(share, 3), "bars_checked": nb}
    if nb == 0 or share < MIN_BAR_OK:
        return f"bar-length gate: {share:.0%} of {nb} bars match the time signature (< 90%)", meas
    return "", meas


def item_key(catalogue: str, item_id: str) -> str:
    """Same key as scripts/v2/omr_items.py (scan and OMR folder name)."""
    return catalogue + "-" + hashlib.sha256(f"20261123:key:{item_id}".encode()).hexdigest()[:16]


def _creators() -> dict[str, str]:
    p = os.path.join(DATA, "reports", "v2", "frame", "imslp_walk.imslp-ia.csv.gz")
    if not os.path.exists(p):
        return {}
    return {r["item_id"]: r.get("creator", "") for r in csv.DictReader(gzip.open(p, "rt", encoding="utf-8"))}


def text_screen(*texts: str) -> str:
    """Modern-token and post-cutoff-year screen on the only text a record keeps (title, composer)."""
    for t in texts:
        if not t:
            continue
        m = TOKENS.search(t)
        if m:
            return f"modern token in title/composer: {m.group(0)!r}"
        late = [y for y in years_in(t) if y > 1909]
        if late:
            return f"post-1909 year in title/composer: {late[0]}"
    return ""


def omr_rows() -> list[dict]:
    """One row per exported movement of every sampled item whose OMR produced MusicXML."""
    if not os.path.exists(SAMPLE):
        return []
    creators = _creators()
    rows = []
    for s in csv.DictReader(open(SAMPLE, encoding="utf-8")):
        k = item_key(s["catalogue"], s["item_id"])
        done = os.path.join(OMR, k, "DONE")
        if not os.path.exists(done):
            continue
        st = json.load(open(done))
        y = int(s["imprint_year"])
        title = s.get("title", "")
        composer = creators.get(s["item_id"], "") if s["catalogue"] == "imslp-ia" else ""
        src = f"omr:{s['catalogue']}"  # field names fixed by the director 2026-11-23 (eval protocol reads them)
        ysrc = ("scan imprint (LoC catalogue date)" if s["catalogue"] == "loc"
                else "scan imprint (IMSLP Publisher Information)")
        for mx in st.get("mxl", []):
            path = os.path.join(OMR, k, mx)
            mvt = re.search(r"\.mvt(\d+)\.mxl$", mx)
            why = text_screen(title, composer)
            meas = {}
            if not why:
                try:
                    why, meas = omr_gate(path)
                except (zipfile.BadZipFile, ET.ParseError) as exc:
                    why = f"unreadable OMR output: {exc}"
            rows.append({
                "id": f"omr:{k}:mvt{mvt.group(1) if mvt else 1}", "source": src,
                "source_path": os.path.relpath(path, DATA), "format": "musicxml",
                "title": title + (f" (movement {mvt.group(1)})" if mvt and len(st["mxl"]) > 1 else ""),
                "composer": composer or None, "composer_birth": None, "composer_death": None,
                "year": y, "year_source": ysrc, "first_pub_year": y,
                "edition": f"scan {s['catalogue']} {s['item_id']} ({s['stratum']})", "edition_year": y,
                "license": "public domain scan (" + ("Library of Congress" if s["catalogue"] == "loc"
                                                     else "IMSLP via Internet Archive") + "); OMR by the data lane",
                "license_class": "open", "role": "exclude" if why else "train", "tags": ["omr"],
                "date_reason": why, "editorial_sigs": [], "transcription": "omr", "omr": True, "omr_engine": ENGINE,
                "omr_item": s["item_id"], "omr_stratum": s["stratum"], "omr_truncated": st.get("truncated", 0),
                **meas,
            })
    return rows

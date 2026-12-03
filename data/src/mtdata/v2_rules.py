"""v2 protocol dating rules for records new in v2 (PREREGISTRATION v2 section 2 "Dating"; FRAME.md). All are
exclusion-only and run after mtdata.build_scores.decide(); v1.4.2 records keep their v1.4.2 dating.

  * Decade-uncertain years (189-, 189?, 1890s, [1890s?]) count as the decade's last year (1899); an estimate marker
    (ca., c., circa, ?) on top adds 10 years (frame_lib.imprint_year's rule). Only ever moves a year later.
  * Composition-only dates near the cutoff (leakage audit N-13): a record dated only by a composition year in
    1895-1909, with no known first publication, is excluded. A year from a printed source collection counts as a
    publication (kern "!!!YOR (source collection)", "collection:", essen databases), so it is not composition-only.
"""
from __future__ import annotations

import re

_DECADE = re.compile(r"\b(1\d\d)(?:0'?s\b|-(?!\d)|\?)")
_EST = re.compile(r"(?i)\b(?:ca|c|circa)\.?\s*\[?\(?\s*1\d\d|\b1\d\d\d?\s*\?|\b1\d\d0'?s\s*\?|\[1\d\d0'?s\?\]")
COMPOSITION_SOURCES = ("!!!ODT", "Mutopia date field")


def decade_end(text: str | None) -> int | None:
    """Latest year a decade-uncertain form allows ('1890s' -> 1899, '189-' -> 1899), +10 if marked as an estimate;
    None when the text has no decade form."""
    if not text:
        return None
    ds = [int(m.group(1)) * 10 + 9 for m in _DECADE.finditer(text)]
    if not ds:
        return None
    return max(ds) + (10 if _EST.search(text) else 0)


def apply(row: dict, date_text: str | None = None) -> dict:
    """Apply the v2 rules to a new record after decide(); mutates and returns the row. `date_text` is the raw date
    string the year came from (Publisher Information, !!!ODT/PDT, Mutopia date field), when there is one."""
    if row.get("set") not in ("train", "reference", "buffer"):
        return row
    de = decade_end(date_text)
    if de is not None and row.get("year") is not None and de > row["year"]:
        row["year_decade_rule"] = f"{row['year']} -> {de} (decade-uncertain: {date_text[:60]!r})"
        row["year"] = de
        row["_redecide"] = True
    y, fp = row.get("year"), row.get("first_pub_year")
    if (y is not None and 1895 <= y <= 1909 and fp is None
            and str(row.get("year_source", "")).startswith(COMPOSITION_SOURCES)):
        row["set"], row["experiments"] = "excluded", []
        row["reason"] = f"composition date only ({y}) in 1895-1909 with no cited first publication (v2 rule N-13)"
        row.pop("_redecide", None)
    return row


_RANGE2 = re.compile(r"\b(1\d)(\d\d)\s*[-–/]\s*(\d\d)\b(?!\d)")


def latest_pub_year(text: str | None) -> int | None:
    """Latest year of a first-publication field, ranges by their latest year ('[1892-94]' -> 1894,
    '1885-1886' -> 1886). None if no year."""
    if not text:
        return None
    t = _RANGE2.sub(lambda m: f"{m.group(1)}{m.group(2)}-{m.group(1)}{m.group(3)}", str(text))
    ys = [int(y) for y in re.findall(r"\b(1\d\d\d)\b", t)]
    return max(ys) if ys else None

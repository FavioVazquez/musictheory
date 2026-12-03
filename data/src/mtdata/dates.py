"""Date parsing and the per-work date rule shared by every source.

Rule (docs/INTENT.md, REVIEW.md): a work belongs to an experiment only if a *dated* composition or first-publication
year is on or before that experiment's cutoff. Undated works are excluded, never guessed.

Accepted evidence, strongest first (``year_source`` records which one was used):
  1. composition date of the work (Humdrum !!!ODT, Mutopia ``date``, curated per-work table)
  2. first-publication date of the work (Humdrum !!!PDT, copyright date)
  3. publication date of the source collection the work was first written down in (folk tunebooks: !!!YOR)
  4. composer death year, as a hard *upper bound* on composition (only ever used to admit, never to guess a
     later date; recorded as ``composer_death_upper_bound``)

When a date is a range, the *latest* year counts (a work "1905-1911" is not on or before 1909).
"""

from __future__ import annotations

import re

CUTOFFS = {"main1909": 1909, "calib1890": 1890}
BUFFER = (1910, 1911)  # excluded from every set, including references
REFERENCE = (1912, 1935)  # evaluation-only references

_YEAR = re.compile(r"(?<!\d)(1[0-9]{3}|20[0-2][0-9])(?!\d)")


def years_in(text: str | None) -> list[int]:
    """All plausible 4-digit years (1000-2029) in a string."""
    if not text:
        return []
    return [int(y) for y in _YEAR.findall(text)]


def latest_year(text: str | None) -> int | None:
    ys = years_in(text)
    return max(ys) if ys else None


def earliest_year(text: str | None) -> int | None:
    ys = years_in(text)
    return min(ys) if ys else None


def parse_cdt(cdt: str | None) -> tuple[int | None, int | None]:
    """Humdrum !!!CDT 'YYYY/MM/DD/-YYYY/MM/DD/' -> (birth, death). Approximate markers (~, ?) are tolerated."""
    if not cdt:
        return None, None
    parts = re.split(r"-(?=[~?<>]?\d)", cdt.strip(), maxsplit=1)
    birth = earliest_year(parts[0]) if parts else None
    death = latest_year(parts[1]) if len(parts) > 1 else None
    return birth, death


def experiments_for(year: int | None, *, ragtime: bool = False) -> list[str]:
    """Which training sets a work with this (latest) year may enter."""
    if year is None:
        return []
    out = []
    if year <= CUTOFFS["main1909"]:
        out.append("main1909")
    if year <= CUTOFFS["calib1890"] and not ragtime:
        out.append("calib1890")
    return out


def is_reference(year: int | None) -> bool:
    return year is not None and REFERENCE[0] <= year <= REFERENCE[1]

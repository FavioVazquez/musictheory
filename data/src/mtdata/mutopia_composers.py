"""Mutopia composer list (MutopiaProject/MutopiaWeb datafiles/composers.dat, commit 92a26d60db0d): life dates by the
`mutopiacomposer` code. FRAME.md (a2) dates a Mutopia piece by its `date` field or, failing that, by the composer's
death year from this list (v1.4.2 rule 4, composer death as an upper bound).

Uncertain dates are read so that the bound can only move later, never earlier (exclusion-only):
  * "c.1785" / "ca. 1785" / "1743?"  -> 1795 / 1795 / 1753 (year + 10, the same widening as the scan imprint rule);
  * "16??" / "17??"                   -> 1699 / 1799 (the last year the digits allow);
  * "1582/83" / "1530 or 1532"        -> the later year;
  * "fl. 1474-1507", "?", "", living -> no death year: the piece is undated (excluded), never guessed.
"""
from __future__ import annotations

import os
import re

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PATH = os.path.join(DATA, "raw", "github", "MutopiaProject__MutopiaWeb", "datafiles", "composers.dat")
_DASH = re.compile(r"\s*[–—-]\s*")


def _year(part: str) -> tuple[int | None, bool]:
    """(upper-bound year, uncertain) for one side of a life-date range."""
    p = part.strip()
    if not p or p.startswith("fl") or not re.search(r"\d", p):
        return None, True
    circa = bool(re.match(r"(?i)(c|ca)\.", p))
    p = re.sub(r"(?i)^(c|ca)\.\s*", "", p)
    if " or " in p:                          # "1530 or 1532": the later year, uncertain
        p, circa = p.split(" or ")[-1].strip(), True
    m = re.fullmatch(r"(\d{4})/(\d{1,2})", p)
    if m:                                    # "1582/83": the later year
        a, b = m.groups()
        return int(a[: 4 - len(b)] + b), True
    m = re.fullmatch(r"(\d{2})([\d?])([\d?])(\??)", p)
    if not m:
        return None, True
    if "?" in m.group(2) + m.group(3):       # "16??" -> 1699
        return int(m.group(1) + m.group(2).replace("?", "9") + m.group(3).replace("?", "9")), True
    y = int(m.group(1) + m.group(2) + m.group(3))
    if circa or m.group(4):                  # "c.1785", "1743?" -> widened by 10 years
        return y + 10, True
    return y, False


def parse_entry(name: str) -> tuple[int | None, int | None, bool]:
    """(birth bound, death bound, uncertain) from a display string such as 'J. S. Bach (1685–1750)'."""
    groups = re.findall(r"\(([^()]*[\d?][^()]*)\)", name)
    if not groups:
        return None, None, True
    g = groups[-1].strip()
    if g.startswith("fl"):
        return None, None, True
    sides = _DASH.split(g, maxsplit=1)
    if len(sides) == 1:                      # a single year: not a life range
        return None, None, True
    b, _ = _year(sides[0])
    d, unc = _year(sides[1])
    return b, d, unc


def load(path: str = PATH) -> dict[str, dict]:
    """code -> {'name', 'birth', 'death', 'uncertain'}."""
    out: dict[str, dict] = {}
    if not os.path.exists(path):
        return out
    lines = [ln.rstrip("\n") for ln in open(path, encoding="utf-8")]
    for code, name in zip(lines[0::2], lines[1::2]):
        b, d, unc = parse_entry(name)
        out[code.strip()] = {"name": name.strip(), "birth": b, "death": d, "uncertain": unc}
    return out

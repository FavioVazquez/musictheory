"""The course's Q-WIDTH320 (design's gate 2026-11-28, every page at 320 px): the band explorer's chord row ran ch 10's
page to 339 px (repeat(4,1fr) tracks grow to their widest label, "Whole-tone" and "Black keys" in 600 1rem serif), and a
bare URL in a guide or record credit widened pages to 348 px. The chord tracks may shrink (minmax(0,1fr)), a name wraps
in its bar under 381 px, and both credit lines break a long unbroken string. Measured on ch 10 at 320 with every record
tab chosen: the row ends at 283 px (was 339); an unbroken 140-character URL in every credit stays inside (4 overflowed)."""
import re
from pathlib import Path

CSS = (Path(__file__).resolve().parents[1] / "src/studio/web/modules/modules.css").read_text(encoding="utf-8")


def rule(sel):
    return [m.group(1) for m in re.finditer(r"(?:^|[}\s])" + re.escape(sel) + r"\{([^}]*)\}", CSS)]


def test_the_chord_tracks_can_shrink_at_every_width():
    for body in rule(".sm-ie-chords"):
        cols = re.search(r"grid-template-columns:([^;}]*)", body)
        if cols:
            assert "minmax(0,1fr)" in cols.group(1), cols.group(1)
    assert any("min-width:0" in b and "overflow-wrap:anywhere" in b for b in rule(".sm-ie-chord"))
    assert re.search(r"@media \(max-width:380px\)\{\.sm-ie-chord\{font-size:\.875rem", CSS)


def test_credit_lines_break_a_long_unbroken_string():
    assert any("overflow-wrap:anywhere" in b for b in rule(".sm-lg-credit"))
    assert any("overflow-wrap:anywhere" in b for b in rule(".sm-ie-rec"))

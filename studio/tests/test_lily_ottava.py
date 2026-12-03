"""\\ottava (course ch 7, Mountain King, Mutopia's mountain-king.ly): the reader read past it, so the engraving drew no 8va
line and the right hand's notes an octave up, five and six ledger lines over the staff for bars on end (the course's
Q-LEDGERS). The reader keeps each run under \\ottava #n as an Ottava spanner: the MusicXML carries an octave-shift over
those notes, whose pitches stay the sounding ones, so the engraving draws them at written pitch under the bracket and
the sound and notes.json are unchanged."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio.lily import LilyError, ly_to_musicxml  # noqa: E402

LY = r"""\version "2.24.0"
\score { \new Staff { \clef treble \time 4/4 c''4 d'' e'' f'' | \ottava #1 c''''4 d'''' e'''' f'''' | g''''1 |
  \ottava #0 c''1 | \clef bass \ottava #-1 c,4 d, e, f, | \ottava#0 c1 \bar "|." } }
"""


def _xml(tmp_path, src):
    f = tmp_path / "x.ly"
    f.write_text(src, encoding="utf-8")
    return ly_to_musicxml(f)


def test_ottava_runs_become_octave_shifts_over_sounding_pitches(tmp_path):
    x = _xml(tmp_path, LY)
    shifts = re.findall(r'<octave-shift[^>]*type="(\w+)"', x)
    assert shifts == ["down", "stop", "up", "stop"], shifts  # 8va: drawn down; 8vb: drawn up
    octs = re.findall(r"<step>(\w)</step>\s*<octave>(\d)</octave>", x)
    assert octs[4:9] == [("C", "7"), ("D", "7"), ("E", "7"), ("F", "7"), ("G", "7")]  # sounding pitch kept
    assert octs[10:14] == [("C", "2"), ("D", "2"), ("E", "2"), ("F", "2")]


def test_a_shift_the_reader_cannot_draw_stops_it(tmp_path):
    with pytest.raises(LilyError):
        _xml(tmp_path, LY.replace(r"\ottava #1", r"\ottava #3"))

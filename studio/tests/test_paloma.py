"""La paloma, typeset from the Lisbon edition by Sassetti, [187-] (BNP mp-519-10-a; course ch 9, 2026-11-26): the
studio's LilyPond reader takes the file as written (every bar check against 2/4 holds, one lyric syllable per sung
note) and keeps the readings recorded in its header: pickup + 78 bars, the habanera bass, the octave coda bass."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio.lily import ly_to_musicxml  # noqa: E402

LY = ROOT / "sources/typeset/iradier-la-paloma-sassetti-187x/la-paloma.ly"


def test_it_reads_whole():
    xml = ly_to_musicxml(LY, tempo=True)
    parts = re.findall(r"<part id=\"[^\"]+\">(.*?)</part>", xml, re.S)
    assert len(parts) == 3  # voice, right hand, left hand
    assert all(len(re.findall(r"<measure ", p)) == 79 for p in parts)  # pickup + 78 bars
    assert len(re.findall(r"<lyric", parts[0])) == 225  # every syllable of verse 1 (the 8 melisma "_" carry none)
    assert "<sound tempo=\"72\"" in xml


def test_the_text_keeps_its_source_and_readings():
    src = LY.read_text(encoding="utf-8")
    assert "Engraved from the Lisbon edition by Sassetti, [187-]" in src and "not the Madrid" in src
    assert "<c, c>8. g,16 <c, c>8 g,8" in src  # the coda's octave bass on C
    assert src.count("c8. g16 <c' e'>8 g8") >= 7 and "e,8. g16 <e c'>8 g8" in src  # the voicings as printed
    assert (LY.parent / "READINGS.md").exists()

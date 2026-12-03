"""Course ch 10 (R1, R2; 2026-11-27): two short engravings read bar by bar from first editions, as La paloma was.
R1, Debussy's Faune, the solo flute's bars 1-4 (Fromont, [1895], plate E. 1091 F.); R2, Schoenberg's Op. 11 No. 1,
bars 1-11 (Universal-Edition, 1910, plate U.E. 2991). The studio's LilyPond reader takes each file as written (every
bar check holds), the readings flagged in each header stay in the text, and the header's sha256 is the scan's."""
import hashlib
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio.lily import ly_to_musicxml  # noqa: E402

FAUNE = ROOT / "sources/typeset/debussy-faune-fromont-1895/faune-flute-1-4.ly"
OP11 = ROOT / "sources/typeset/schoenberg-op11-ue-1910/op11-1-bars-1-11.ly"
RAW = {FAUNE: ROOT / "sources/raw/imslp-debussy-faune-fromont-1895/PMLP06017-CD87fe_bpt6k8804185.pdf",
       OP11: ROOT / "sources/raw/imslp-schoenberg-op11-ue-1910/PMLP02939-Schoenberg-Op11-3-Pieces-FE.pdf"}


def _pitches(xml: str) -> list[str]:
    out = []
    for step, alter, octave in re.findall(r"<pitch>\s*<step>(\w)</step>\s*(?:<alter>(-?\d)</alter>\s*)?<octave>(\d)</octave>", xml):
        out.append(step + {"": "", "1": "#", "-1": "b", "0": ""}[alter] + octave)
    return out


def test_faune_reads_whole():
    xml = ly_to_musicxml(FAUNE, tempo=True)
    assert len(re.findall(r"<measure ", xml)) == 4
    assert "<sound tempo=\"60\"" in xml
    p = _pitches(xml)
    bar1 = ["C#5", "C#5", "C#5", "B4", "A#4", "A4", "G#4", "G4", "A4", "B4", "B#4"]
    assert p[:11] == bar1 and p[11:22] == bar1  # bars 1 and 2 alike: the tied C sharp, the chromatic fall, B sharp
    assert p[22:] == ["C#5", "D#5", "G#5", "E5", "G#4", "B4", "B4", "B4", "C#5", "A#4"]


def test_op11_reads_whole():
    xml = ly_to_musicxml(OP11, tempo=True)
    assert "<staves>2</staves>" in xml and len(re.findall(r"<measure ", xml)) == 11
    assert "<sound tempo=\"66\"" in xml and "<sound tempo=\"52\"" in xml  # Massige, then langsamer at bar 9
    p = _pitches(xml)
    assert p[:3] == ["B4", "G#4", "G4"]  # the opening line
    assert "B3" in p and "C4" in p


@pytest.mark.parametrize("ly", [FAUNE, OP11], ids=["faune", "op11"])
def test_the_text_keeps_its_source_and_readings(ly):
    src = ly.read_text(encoding="utf-8")
    m = re.search(r"PDF sha256 ([0-9a-f]{64})", src)
    assert m, "the scan's sha256 belongs in the header"
    assert (ly.parent / "READINGS.md").exists()
    assert "studio's choice" in src  # the tempo is ours, not the print's
    if ly is FAUNE:
        assert "E. 1091 F." in src and "b' bis']" in src and "B sharp" in src
    else:
        assert "U.E. 2991" in src and "r4 b2 |" in src and "<g, b fis>2" in src and "Flag." in src
    raw = RAW[ly]
    if raw.exists():  # the scans are not in git (sources/raw/ is ignored): checked where they are
        assert hashlib.sha256(raw.read_bytes()).hexdigest() == m.group(1)

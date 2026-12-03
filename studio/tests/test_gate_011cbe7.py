"""Design's gate on studio 011cbe7 (sheet 7cecef4, appended aa9df83) and the director's caption item: the parts of the
fix that are Python. A card names the bars it draws by their printed numbers (a pickup is bar 0: Arm B's strips showed
bars 5-8 under "Bars 6-9"), and the prompt's; a many-staff thumbnail carries fewer-staves versions for panels where
its staff lines would stand under 4 CSS px (ST4 ruling); a card's length is its recording's (the render's tail)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio.engrave import engrave, height_gap  # noqa: E402
from studio.load import load_text  # noqa: E402
from studio.page import ogg_ms  # noqa: E402

PICKUP = "X:1\nT:t\nM:2/4\nL:1/8\nK:C\nG | c2 e2 | g2 e2 | c2 G2 | c4 | e2 g2 | c'4 | g2 e2 | c4 |]\n"


def test_cards_name_the_bars_by_their_printed_numbers():
    eng = engrave(load_text(PICKUP, ".abc"), incipit_from=4)  # a 3-bar prompt: the pickup and bars 1-2
    assert eng.incipit_bars == "4-7"  # measures 4-7 of the score, counted from one
    assert eng.extra["incipit_labels"] == ["3", "4", "5", "6"]  # drawn and printed as bars 3-6
    assert eng.extra["prompt_labels"] == ["0", "2"]  # the prompt: bars 0-2


def test_no_prompt_no_prompt_labels():
    eng = engrave(load_text(PICKUP, ".abc"))
    assert eng.extra["incipit_labels"][0] == "0" and "prompt_labels" not in eng.extra


THREE = ("X:1\nT:t\nM:4/4\nL:1/4\n%%score (V1 V2 V3)\nK:C\nV:1\nc d e f | g a b c' |]\nV:2\nC D E F | G A B c |]\n"
         "V:3 clef=bass\nC, D, E, F, | G, A, B, C |]\n")


def test_three_staves_that_cannot_reach_4px_carry_fewer_staves_versions():
    """In the 80 px panel three staves stand 2.4 px apart at best: versions of two staves, then one, ride along,
    chosen by the staves rule (no bar is silent on the top ones: the top ones)."""
    eng = engrave(load_text(THREE, ".abc"), incipit_max_staves=3)
    assert len(eng.staves) == 3 and height_gap(eng.incipit) < 4
    assert [a["staves"] for a in eng.incipit_alt] == [[1, 2], [1]]
    assert all(a["svg"].lstrip().startswith("<svg") for a in eng.incipit_alt)


def test_three_staves_that_reach_4px_keep_all_three(monkeypatch):
    """The same score where a panel is tall enough (400 px: 12 px apart): no fewer-staves version."""
    from studio import engrave as E
    monkeypatch.setattr(E, "INC_H", 400)
    eng = engrave(load_text(THREE, ".abc"), incipit_max_staves=3)
    assert len(eng.staves) == 3 and height_gap(eng.incipit, 400) >= 4
    assert eng.incipit_alt == []


def test_a_recordings_length_from_its_ogg_pages():
    skip = 312
    head = b"OggS" + bytes(2) + (0).to_bytes(8, "little") + b"\x00" * 13 + b"OpusHead" + bytes([1, 2]) + skip.to_bytes(2, "little") + b"\x00" * 8
    last = b"OggS" + bytes([0, 4]) + (48000 * 7 + 24 * 358 + skip).to_bytes(8, "little") + b"\x00" * 20
    assert ogg_ms(head + b"\x00" * 100 + last) == 7179  # 7 s + 8592 samples at 48 kHz (179 ms)
    assert ogg_ms(b"not an ogg stream") is None


SHIFT = ("X:1\nT:t\nM:4/4\nL:1/4\n%%score (V1 V2 V3)\nK:C\nV:1\nz4 | z4 | c d e f | g a b c' |]\nV:2\nC D E F | G A B c | z4 | z4 |]\n"
         "V:3 clef=bass\nz4 | z4 | z4 | z4 |]\n")


def test_fewer_staves_follow_the_rule_over_the_bars_drawn(monkeypatch):
    """ST10 (design's gate on 76155a5): the staff kept for a one-staff card is the rule's pick over the bars the panel
    draws, not over all four. Staff 1 rests in bars 1-2 and plays 3-4; staff 2 plays 1-2: over one to three bars the
    rule keeps staff 2 (8 notes to 4 over three), over four (a tie, 8 each) staff 1. A low panel (30 px) makes the
    one-staff level."""
    from studio import engrave as E
    monkeypatch.setattr(E, "INC_H", 30)
    eng = engrave(load_text(SHIFT, ".abc"), incipit_max_staves=3)
    one = {tuple(a["staves"]): a["bars"] for a in eng.incipit_alt if len(a["staves"]) == 1}
    assert one == {(2,): [1, 2, 3], (1,): [4]}
    assert eng.extra["incipit_counts"][0] == {"2": 4} and eng.extra["incipit_counts"][2] == {"1": 4}
    # each version drawn only through the last bar it serves, no spellings in a thumbnail (design's archive build of
    # 5e8a638: every version drawn through all four bars took the story page over the release's 10 MB per file)
    drawn = {tuple(a["staves"]): a["svg"].count('data-class="measure"') for a in eng.incipit_alt if len(a["staves"]) == 1}
    assert drawn == {(2,): 3, (1,): 4}
    assert eng.incipit.count('data-class="measure"') == 4
    assert not any("data-pname" in s or "data-oct" in s for s in [eng.incipit] + [a["svg"] for a in eng.incipit_alt])
    assert "data-pname" in eng.svg  # the full score keeps them

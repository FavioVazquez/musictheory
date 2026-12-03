"""Unit tests on hand-made canonical ABC (no corpus or target piece is read)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from expc.targets import TARGETS, score_abc  # noqa: E402

HDR = "X:1\nM:4/4\nL:1/16\nK:C\nV:1 clef=treble\nV:2 clef=bass\n"


def piece(top_bars, low_bars):
    body = "".join(f"[V:1]{t}|[V:2]{b}|\n" for t, b in zip(top_bars, low_bars))
    return HDR + body


ALB = "C,G,E,G, C,G,E,G, C,G,E,G, C,G,E,G,"  # Alberti on C major, sixteenths
SCALE = "C,D,E,F, G,A,B,C D,E,F,G, A,B,c,d"  # stepwise: not broken chord, not Alberti
DRUM = "C,C,C,C, C,C,C,C, C,C,C,C, C,C,C,C,"
MEL_A = "e4 g4 c'8"
MEL_B = "d2e2 f4 g8"


def test_alberti_detected():
    s = score_abc(piece([MEL_A, MEL_B] * 4, [ALB] * 8))
    assert s["c_alberti"] == 1.0
    assert s["c_broken_chord"] == 1.0
    assert s["c_drum_bass"] == 0.0


def test_scale_is_not_broken_chord():
    s = score_abc(piece([MEL_A] * 8, [SCALE] * 8))
    assert s["c_alberti"] == 0.0 and s["c_broken_chord"] == 0.0


def test_drum_bass():
    s = score_abc(piece([MEL_A] * 8, [DRUM] * 8))
    assert s["c_drum_bass"] == 1.0 and s["c_alberti"] == 0.0


def test_single_voice_scores_zero_on_accompaniment():
    abc = "X:1\nM:4/4\nL:1/8\nK:C\nV:1 clef=treble\n" + "".join("[V:1]C D E F G A B c|\n" for _ in range(8))
    s = score_abc(abc)
    for k in ("c_alberti", "c_broken_chord", "c_drum_bass", "c_mel_acc_contrast"):
        assert s[k] == 0.0


def test_mel_acc_contrast_positive_for_regular_bass_varied_melody():
    s = score_abc(piece([MEL_A, MEL_B] * 4, [ALB] * 8))
    assert s["c_mel_acc_contrast"] > 0.5


def test_period4_caesura_every_four_bars():
    # melody: three busy bars, then a bar ending on a half note in the second half (caesura), repeated
    busy = "c2d2e2f2 g2f2e2d2"
    cad = "e4d4 c8"
    top = [busy, busy, busy, cad] * 3
    low = ["C,4E,4G,4C4"] * 12
    s = score_abc(piece(top, low))
    assert s["c_period4"] == 1.0


def test_harm_stasis_high_for_one_chord_per_bar():
    s = score_abc(piece([MEL_A] * 8, [ALB] * 8))
    assert s["c_harm_stasis"] > 0.9


def test_all_targets_present_and_finite():
    s = score_abc(piece([MEL_A, MEL_B] * 4, [ALB] * 8))
    for k in TARGETS:
        assert k in s and s[k] == s[k]


def test_cadential64_counted():
    # C major: I (C) | I6/4 (G bass, C-E) then V (G bass, B-D) | I
    hdr = "X:1\nM:4/4\nL:1/4\nK:C\nV:1 clef=treble\nV:2 clef=bass\n"
    body = ("[V:1][ceg] [ceg] [ceg] [ceg]|[V:2]C, C, C, C,|\n"
            "[V:1][ceg] [ceg] [Bdg] [Bdg]|[V:2]G,, G,, G,, G,,|\n"
            "[V:1][ceg] [ceg] [ceg] [ceg]|[V:2]C, C, C, C,|\n") * 3
    s = score_abc(hdr + body)
    assert s["c_cadential64"] > 0


def test_no_cadential64_in_root_position_progression():
    hdr = "X:1\nM:4/4\nL:1/4\nK:C\nV:1 clef=treble\nV:2 clef=bass\n"
    body = ("[V:1][ceg] [ceg] [Bdg] [Bdg]|[V:2]C, C, G,, G,,|\n") * 6
    s = score_abc(hdr + body)
    assert s["c_cadential64"] == 0

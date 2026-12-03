"""Detector tests on hand-made fixtures: each fixture must trigger its own detector and not the others' key ones."""

from __future__ import annotations

from fractions import Fraction

import pytest

from fixtures import ALL
from mteval.features import compute_features
from mteval.piece import parse_abc
from mteval.theory import Analysis, grid_weights, label_beat

import numpy as np


@pytest.fixture(scope="module")
def feats():
    return {k: compute_features(parse_abc(v)) for k, v in ALL.items()}


def test_fixtures_are_well_formed(feats):
    for k, f in feats.items():
        assert f["coh_parse_errors"] == 0, k
        assert f["empty"] == 0, k


# ---- H1


def test_swing_triplets_in_blues(feats):
    assert feats["blues12"]["h1_triplet_ls_share"] > 0.9
    assert feats["hymn"]["h1_long_short_share"] == 0


def test_hornpipe_dotted_is_long_short_but_not_triplet(feats):
    f = feats["hornpipe"]
    assert f["h1_dotted_ls_share"] > 0.9
    assert f["h1_triplet_ls_share"] == 0
    assert f["h1_piece_long_short_majority"] == 1


# ---- H2


def test_lhl_zero_for_unsyncopated(feats):
    assert feats["hymn"]["h2_lhl_per_bar"] == 0
    assert feats["hornpipe"]["h2_lhl_per_bar"] == 0


def test_volk_de_haas_patterns(feats):
    u, t = feats["rag_untied"], feats["rag_tied"]
    assert u["h2_vdh_untied_per_bar"] == pytest.approx(1.5)  # 2 per bar in 3 of 4 bars
    assert u["h2_vdh_tied_per_bar"] == 0
    assert t["h2_vdh_tied_per_bar"] == pytest.approx(0.75)  # bars 1, 2 (across barline) and 4 of each 4
    assert t["h2_vdh_untied_per_bar"] == 0
    assert t["h2_vdh_tied_share"] == 1.0


def test_lhl_single_note_value():
    # 4/4: quarter rest, half note on beat 2 (weight -2) held through beat 3 (-1), quarter rest:
    # one syncopation of value 1; then a final whole note (nothing after it)
    from mteval.features.rhythm import MetricGrid, lhl_voice, voice_attacks

    p = parse_abc("X:1\nM:4/4\nL:1/8\nK:C\nz2 c4 z2|c8|\n")
    s, n = lhl_voice(MetricGrid(p), voice_attacks(p)[1], p.end)
    # c on beat 2 (weight -2); positions before the next attack (next downbeat): beat 3 (-1) held -> +1,
    # beat 4 is -2 (no record), so total 1
    assert (s, n) == (1, 1)


def test_lhl_fitch_rosenfeld_note_on_two_then_rests():
    # F&R: a single note on "2" followed by rests through the next downbeat scores 1 + 2 = 3
    from mteval.features.rhythm import MetricGrid, lhl_voice, voice_attacks

    p = parse_abc("X:1\nM:4/4\nL:1/8\nK:C\nz2 c2 z4|z8|c8|\n")
    s, n = lhl_voice(MetricGrid(p), voice_attacks(p)[1], p.end)
    assert (s, n) == (3, 2)


def test_wnbd_paper_values():
    # Gómez et al. 2005 definitions on a 4/4 bar with quarter-note pulses
    from mteval.features.rhythm import voice_attacks, wnbd_voice

    # 8th on the "and" of 1 ending at beat 2: T = 0.5 -> D = 1/T = 2; other notes on beats -> 0
    p = parse_abc("X:1\nM:4/4\nL:1/8\nK:C\nc c c2 c2 c2|\n")
    s, n = wnbd_voice(p, voice_attacks(p)[1])
    assert s == pytest.approx(2.0) and n == 5
    # off-beat quarter at 0.5 crossing beat 2, ending at 1.5 (before beat 3): D = 2/T = 4;
    # the 8th at 1.5 ends on beat 3: D = 1/T = 2; total 6
    p = parse_abc("X:1\nM:4/4\nL:1/8\nK:C\nc c2 c c4|\n")
    s, n = wnbd_voice(p, voice_attacks(p)[1])
    assert s == pytest.approx(6.0)


def test_metric_grid_weights_4_4():
    step, w = grid_weights((4, 4), Fraction(4))
    assert step == Fraction(1, 16)
    assert w[0] == 0 and w[32] == -1 and w[16] == -2 and w[48] == -2 and w[8] == -3 and w[4] == -4


def test_metric_grid_weights_6_8():
    step, w = grid_weights((6, 8), Fraction(3))
    # dotted-quarter beats at 0 and 1.5 quarters; 8ths at -2
    assert w[0] == 0 and w[int(Fraction(3, 2) / step)] == -1 and w[int(Fraction(1, 2) / step)] == -2


# ---- H3


def test_tritone_sub_vs_aug6(feats):
    assert feats["tritone_sub"]["h3_tritone_sub_per100"] > 0
    assert feats["tritone_sub"]["h3_aug6_halfstep_per100"] == 0
    assert feats["aug6"]["h3_aug6_halfstep_per100"] > 0
    assert feats["aug6"]["h3_tritone_sub_per100"] == 0


def test_german_sixth_spelling_resolving_to_c_is_aug6():
    # Db-F-Ab-B (augmented 6th spelling) -> C: the German sixth of F resolving to its V, never a tritone sub
    from fixtures import abc

    t = abc("4/4", "C", ["c8", "f4 _a4", "g8", "c8"],
            ["[C,E,G,]8", "[_D,F,_A,=B,]8", "[C,E,G,]8", "[C,E,G,]8"])
    f = compute_features(parse_abc(t))
    assert f["h3_tritone_sub_per100"] == 0
    assert f["h3_aug6_halfstep_per100"] > 0


def test_dominant_chain(feats):
    assert feats["dom_chain"]["h3_dom_chain_max"] >= 4
    assert feats["hymn"]["h3_dom_chain_max"] <= 1


def test_ii_v(feats):
    assert feats["tritone_sub"]["h3_iiV_per100"] > 0


def test_chord_templates():
    w = np.zeros(12)
    w[[0, 4, 7, 10]] = 1.0  # C E G Bb
    assert label_beat(w, 1.0, 0) == (0, "dom7")
    w = np.zeros(12)
    w[[0, 4, 7]] = 1.0
    w[2] = 0.25  # a short passing D must not make a 9th chord
    assert label_beat(w, 1.0, 0) == (0, "maj")


# ---- H4


def test_twelve_bar_blues(feats):
    assert feats["blues12"]["h4_12bar_any"] == 1
    assert feats["blues12"]["h4_12bar_dom7_count"] == 1
    assert feats["blues12"]["h4_blue3_per100"] > 5
    for k in ("hymn", "aaba", "riff", "tritone_sub"):
        assert feats[k]["h4_12bar_any"] == 0, k
    assert feats["hymn"]["h4_blue3_per100"] == 0


# ---- H5


def test_aaba(feats):
    assert feats["aaba"]["h5_aaba_any"] == 1
    assert feats["aaba"]["h5_aaba_bridge_count"] == 1
    assert feats["blues12"]["h5_aaba_any"] == 0


def test_riff_and_call_response(feats):
    assert feats["riff"]["h5_riff_count"] >= 1
    assert feats["call_response"]["h5_call_response_count"] >= 1
    assert feats["aaba"]["h5_call_response_count"] == 0
    assert feats["hymn"]["h5_riff_count"] == 0


# ---- H6


def test_modernism(feats):
    m = feats["modern"]
    assert m["h6_wholetone_bar_share"] > 0
    assert m["h6_twelve_tone_rows"] >= 1
    assert m["h6_irregular_meter_bar_share"] == 1
    assert m["h6_key_clarity"] < feats["hymn"]["h6_key_clarity"]
    for k in ("hymn", "aaba", "blues12"):
        assert feats[k]["h6_twelve_tone_rows"] == 0
        assert feats[k]["h6_wholetone_bar_share"] == 0


def test_quartal_slice():
    from fixtures import abc

    t = abc("4/4", "C", ["c8"] * 2, ["[C,F,_B,_E]8"] * 2)
    f = compute_features(parse_abc(t))
    assert f["h6_quartal_slice_share"] == 0  # melody c adds a non-4th interval on top
    t = abc("4/4", "C", ["[C,F,_B,_E]8"] * 2)
    f = compute_features(parse_abc(t))
    assert f["h6_quartal_slice_share"] == 1


# ---- trend metrics (Nakamura & Kaneko)


def test_nk_metrics():
    # C-F#-C-F#: every pc interval is a tritone
    f = compute_features(parse_abc("X:1\nM:4/4\nL:1/8\nK:C\nc2 ^f2 c2 ^f2|\n"))
    assert f["tr_nk_tritone_freq"] == 1.0
    # chromatic run C C# D D#: intervals 1,1,1 -> bigrams (1,1),(1,1) are non-diatonic
    f = compute_features(parse_abc("X:1\nM:4/4\nL:1/8\nK:C\nc2 ^c2 d2 ^d2|\n"))
    assert f["tr_nk_nondiatonic_freq"] == pytest.approx(2 / 3)
    # diatonic scale: no non-diatonic bigram
    f = compute_features(parse_abc("X:1\nM:4/4\nL:1/8\nK:C\ncdef gabc'|\n"))
    assert f["tr_nk_nondiatonic_freq"] == 0


def test_analysis_key(feats):
    a = Analysis(parse_abc(ALL["hymn"]))
    assert (a.global_key.tonic, a.global_key.mode) == (0, "M")


def test_row_rule_excludes_chromatic_lines_and_sequences():
    from mteval.features.modern import is_row

    def pcs(names, start=60):
        """Pitch names in order, each placed within a 6-semitone reach of the previous note (rows as written)."""
        pc = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7,
              "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
        out = [start + pc[names[0]]]
        for n in names[1:]:
            d = (pc[n] - out[-1]) % 12
            out.append(out[-1] + (d if d <= 6 else d - 12))
        return out

    assert is_row(pcs("E F G Db Gb Eb Ab D B C A Bb".split()))  # Schoenberg Op. 25
    assert is_row(pcs("B Bb D Eb G F# Ab E F C C# A".split()))  # Webern Op. 24
    berg = [55, 58, 62, 66, 69, 72, 76, 80, 83, 85, 87, 89]  # Berg Violin Concerto, rising thirds then whole tones
    assert is_row(berg)
    assert not is_row(list(range(60, 72)))  # chromatic scale
    dim = [60, 63, 66, 69, 68, 65, 62, 59, 58, 61, 64, 67]  # diminished-7th chain (+3+3+3-1-3-3-3-1-3+3+3)
    assert not is_row(dim)
    tri = [60, 54, 59, 53, 58, 52, 57, 51, 56, 50, 55, 49]  # alternating -6 +5 cycle
    assert not is_row(tri)
    assert not is_row([60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79])  # only 7 pitch classes


def test_piece_length_cap_turns_a_runaway_bar_into_an_error_row():
    """A malformed generated note with a ~2.9e9-quarter duration (seen in main1909 A-s0) must not stall extraction:
    the piece becomes an extraction error (excluded like a parse failure) within the time of a parse."""
    import time

    from mteval.extract import MAX_PIECE_QUARTERS, _work
    from mteval.io import Item

    abc = "X:1\nM:4/4\nL:1/8\nK:C\n[V:1]G8|C8775551493 A,2|G8|\n"
    t = time.time()
    row = _work(Item("runaway", abc, {"arm": "A"}, None))
    assert time.time() - t < 5
    assert row["error"].startswith("PieceTooLong") and "piece_length_cap" in row["error"]
    assert "n_bars" not in row
    ok = _work(Item("normal", "X:1\nM:4/4\nL:1/8\nK:C\n[V:1]G8|C8|G8|\n", {"arm": "A"}, None))
    assert ok["error"] == "" and ok["n_bars"] == 3
    assert parse_abc("X:1\nM:4/4\nL:1/8\nK:C\n[V:1]G8|C8775551493 A,2|G8|\n").end > MAX_PIECE_QUARTERS

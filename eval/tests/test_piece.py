from fractions import Fraction

from mteval.piece import parse_abc


def test_durations_ties_chords_tuplets():
    p = parse_abc("X:1\nM:4/4\nL:1/8\nK:G\n[V:1](3cBA c2- c2 [CEG]2|[V:2]z8|\n")
    v1 = p.voices[1]
    assert [e.dur for e in v1[:3]] == [Fraction(1, 3)] * 3
    assert v1[3].tie_out and v1[4].tie_in and not v1[4].attack
    assert v1[5].midis == (60, 64, 67)
    notes = p.notes()
    tied = [n for n in notes if n.midi == 72 and n.onset == 1]
    assert len(tied) == 1 and tied[0].dur == 2  # c2- c2 merged into one half note
    assert len(p.bars) == 1 and p.bars[0].length == 4


def test_key_signature_and_bar_scoped_accidentals():
    p = parse_abc("X:1\nM:2/4\nL:1/8\nK:D\nf ^c =c c|f F2 z|\n")
    m = [e.midis[0] for e in p.voices[1] if e.midis]
    # f# (key), c# explicit, c natural, c natural carried in bar; next bar f# again, F# (lower octave)
    assert m == [78, 73, 72, 72, 78, 66]
    assert p.voices[1][0].spells[0] == ("F", 1)


def test_broken_rhythm():
    p = parse_abc("X:1\nM:2/4\nL:1/8\nK:C\nc>d e<f|\n")
    assert [e.dur for e in p.voices[1]] == [Fraction(3, 4), Fraction(1, 4), Fraction(1, 4), Fraction(3, 4)]


def test_repeats_and_voltas_expand():
    p = parse_abc("X:1\nM:2/4\nL:1/8\nK:C\n|:c4|d4|[1e4:|[2f4|g4|]\n")
    assert len(p.bars) == 5
    assert p.expanded_bar_order() == [0, 1, 2, 0, 1, 3, 4]


def test_interleaved_voices_align():
    p = parse_abc("X:1\nM:3/4\nL:1/8\nK:C\nV:1\nV:2\n[V:1]c6|[V:2]C,6|\n[V:1]d6|[V:2]D,6|\n")
    assert len(p.bars) == 2
    assert [e.onset for e in p.voices[2]] == [0, 3]


def test_malformed_input_never_raises():
    p = parse_abc("X:1\nM:4/4\nK:C\n[V:1]c d $$ e ((( f| [M:9/0] g h i|\n@@@\n")
    assert p.parse_errors > 0
    assert sum(1 for _ in p.notes()) >= 4


def test_bar_validity_counts_wrong_bars():
    p = parse_abc("X:1\nM:4/4\nL:1/8\nK:C\nc8|c6|c8|c8|\n")
    assert p.bar_errors == 1 and p.voice_bars == 2

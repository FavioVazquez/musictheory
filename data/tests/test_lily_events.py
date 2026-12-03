"""LilyPond event log -> MusicXML (Mutopia option B). Fixture logs are written by hand in the exact format of
scripts/v2/lily/mt-events.ly; each test runs the MusicXML through music21 and the unchanged canonical ABC gates."""

from fractions import Fraction

import pytest
from music21 import converter

from mtdata.abc import roundtrip_ok, score_to_abc
from mtdata.lily_events import (LilyEventsError, event_note_count, fifths, parse, plain_value, split_plain,
                                to_musicxml)

S = "S\t{st}\t{v}\t{bar}\t{mpos}\t{mom}\t0/1\ttime={ts}\tkeyalt={ka}\tclef={cl}"


def sig(st="1", v="10", bar=1, mpos="0/1", mom="0/1", ts="4/4", ka="", cl="clefs.G:-2"):
    return S.format(st=st, v=v, bar=bar, mpos=mpos, mom=mom, ts=ts, ka=ka, cl=cl)


def nt(mom, bar, mpos, o, s, a, log, dots="0", sc="1/1", ln=None, st="1", v="10", grace="0/1"):
    ln = ln or str(Fraction(1, 2 ** int(log)) * (2 - Fraction(1, 2 ** int(dots))) * Fraction(sc))
    return f"N\t{st}\t{v}\t{bar}\t{mpos}\t{mom}\t{grace}\t{o}\t{s}\t{a}\t{log}\t{dots}\t{sc}\t{ln}"


def rest(mom, bar, mpos, log, dots="0", sc="1/1", st="1", v="10"):
    ln = str(Fraction(1, 2 ** int(log)) * (2 - Fraction(1, 2 ** int(dots))) * Fraction(sc))
    return f"R\t{st}\t{v}\t{bar}\t{mpos}\t{mom}\t0/1\t{log}\t{dots}\t{sc}\t{ln}"


def tie(mom, bar, mpos, st="1", v="10"):
    return f"T\t{st}\t{v}\t{bar}\t{mpos}\t{mom}\t0/1"


def run(lines):
    movs = parse("B\t1\n" + "\n".join(lines) + "\n")
    assert len(movs) == 1
    xml = to_musicxml(movs[0])
    score = converter.parseData(xml, format="musicxml")
    abc, stats = score_to_abc(score)
    ok, why = roundtrip_ok(score, abc)
    assert ok, why
    return movs[0], score, abc


def test_plain_values():
    assert plain_value(Fraction(1, 4)) == (2, 0)
    assert plain_value(Fraction(3, 8)) == (2, 1)
    assert plain_value(Fraction(5, 8)) is None
    assert [v for _, _, v in split_plain(Fraction(5, 8))] == [Fraction(1, 2), Fraction(1, 8)]


def test_fifths():
    assert fifths("") == 0
    assert fifths("3:1/2,0:1/2") == 2            # F#, C#
    assert fifths("6:-1/2,2:-1/2,5:-1/2") == -3  # Bb Eb Ab
    with pytest.raises(LilyEventsError):
        fifths("3:1/2,6:-1/2")                   # mixed: refused, never repaired


def test_single_voice_melody():
    mov, score, abc = run([sig(), nt("0/1", 1, "0/1", 0, 0, "0/1", 2), nt("1/4", 1, "1/4", 0, 1, "0/1", 2),
                           nt("1/2", 1, "1/2", 0, 2, "1/2", 2), nt("3/4", 1, "3/4", 0, 3, "0/1", 2),
                           nt("1/1", 2, "0/1", 0, 4, "0/1", 0)])
    notes = list(score.flatten().notes)
    assert [p.nameWithOctave for n in notes for p in n.pitches] == ["C4", "D4", "E#4", "F4", "G4"]
    assert event_note_count(mov) == 5 and len(notes) == 5


def test_chord_and_tie_across_barline():
    # <c' e'>2. f'4 ~ | f'2 g'2 ; then a half note starting on beat 4 of bar 3, crossing into bar 4
    lines = [sig(), nt("0/1", 1, "0/1", 0, 0, "0/1", 1, "1"), nt("0/1", 1, "0/1", 0, 2, "0/1", 1, "1"),
             nt("3/4", 1, "3/4", 0, 3, "0/1", 2), tie("3/4", 1, "3/4"),
             nt("1/1", 2, "0/1", 0, 3, "0/1", 1), nt("3/2", 2, "1/2", 0, 4, "0/1", 1),
             rest("2/1", 3, "0/1", 1, "1"), nt("11/4", 3, "3/4", 0, 5, "0/1", 1),
             rest("13/4", 4, "1/4", 2), rest("7/2", 4, "1/2", 1)]
    mov, score, abc = run(lines)
    ms = list(score.parts[0].getElementsByClass("Measure"))
    assert len(ms) == 4
    # the bar-3 half note is split at the barline into two tied quarters
    a3 = [n for n in ms[2].notes][-1]
    a4 = [n for n in ms[3].notes][0]
    assert a3.pitch.nameWithOctave == "A4" and a3.tie is not None and a3.tie.type == "start"
    assert a4.pitch.nameWithOctave == "A4" and a4.tie.type == "stop"
    assert ms[0].notes[0].isChord and len(ms[0].notes[0].pitches) == 2
    assert ms[0].notes[1].tie.type == "start" and ms[1].notes[0].tie.type == "stop"


def test_two_voices_one_staff():
    lines = [sig(v="10"), sig(v="11"),
             nt("0/1", 1, "0/1", 1, 0, "0/1", 1, v="10"), nt("1/2", 1, "1/2", 1, 1, "0/1", 1, v="10"),
             nt("0/1", 1, "0/1", 0, 0, "0/1", 0, v="11")]
    mov, score, abc = run(lines)
    m = score.parts[0].getElementsByClass("Measure")[0]
    assert len(m.voices) == 2
    assert "[V:1]" in abc and "[V:2]" in abc


def test_triplets_and_grace_dropped():
    lines = [sig(ts="2/4"),
             nt("0/1", 1, "0/1", 0, 0, "0/1", 3, sc="2/3"), nt("1/12", 1, "1/12", 0, 1, "0/1", 3, sc="2/3"),
             nt("1/6", 1, "1/6", 0, 2, "0/1", 3, sc="2/3"),
             nt("1/4", 1, "1/4", 0, 3, "0/1", 4, grace="-1/16"),   # grace: dropped and counted
             nt("1/4", 1, "1/4", 0, 4, "0/1", 2)]
    mov, score, abc = run(lines)
    assert mov.grace_dropped == 1 and event_note_count(mov) == 4
    assert "(3" in abc
    trip = list(score.flatten().notes)[:3]
    assert all(n.duration.tuplets and n.duration.tuplets[0].numberNotesActual == 3 for n in trip)


def test_anacrusis_and_changes():
    # \partial 4 in 3/4 (LilyPond: measurePosition 1/2 at moment 0), then 2 sharps and 2/4 from bar 2
    lines = [sig(bar=0, mpos="1/2", ts="3/4"), nt("0/1", 0, "1/2", 0, 4, "0/1", 2),
             nt("1/4", 1, "0/1", 0, 0, "0/1", 1, "1"),
             sig(bar=2, mom="1", ts="2/4", ka="3:1/2,0:1/2"),
             nt("1/1", 2, "0/1", 0, 3, "1/2", 1)]
    mov, score, abc = run(lines)
    ms = list(score.parts[0].getElementsByClass("Measure"))
    assert len(ms) == 3
    assert ms[0].duration.quarterLength == 1.0          # the anacrusis bar is kept short (implicit)
    assert "[K:D]" in abc or "K:D" in abc
    assert "[M:2/4]" in abc


def test_anacrusis_negative_position():
    # LilyPond 2.24 \partial 16*5 in 2/4: the pickup has measurePosition -5/16 in bar 1 (found on Mozart K.517)
    lines = [sig(bar=1, mpos="-5/16", ts="2/4"), nt("0/1", 1, "-5/16", 0, 0, "0/1", 4),
             nt("1/16", 1, "-1/4", 0, 1, "0/1", 2), nt("5/16", 1, "0/1", 0, 2, "0/1", 1),
             nt("13/16", 2, "0/1", 0, 3, "0/1", 1)]
    mov, score, abc = run(lines)
    ms = list(score.parts[0].getElementsByClass("Measure"))
    assert len(ms) == 3 and ms[0].duration.quarterLength == 1.25
    assert len(list(score.flatten().notes)) == 4


def test_multimeasure_rest():
    lines = [sig(ts="3/4"), nt("0/1", 1, "0/1", 0, 0, "0/1", 1, "1"),
             f"MR\t1\t10\t2\t0/1\t3/4\t0/1\t3/2", nt("9/4", 4, "0/1", 0, 4, "0/1", 1, "1")]
    mov, score, abc = run(lines)
    assert len(score.parts[0].getElementsByClass("Measure")) == 4


def test_refusals():
    # a tuplet note across a barline is refused (excluded), never repaired
    with pytest.raises(LilyEventsError):
        to_musicxml(parse("B\t1\n" + "\n".join([sig(ts="2/4"), nt("0/1", 1, "0/1", 0, 0, "0/1", 2),
                                                nt("1/4", 1, "1/4", 0, 1, "0/1", 2, sc="2/3"),
                                                nt("5/12", 1, "5/12", 0, 2, "0/1", 2, sc="2/3")]))[0])
    # overlapping notes in one voice that are not a chord
    with pytest.raises(LilyEventsError):
        to_musicxml(parse("B\t1\n" + "\n".join([sig(), nt("0/1", 1, "0/1", 0, 0, "0/1", 1),
                                                nt("1/4", 1, "1/4", 0, 1, "0/1", 2)]))[0])


def test_movements_split():
    text = "B\t1\n" + sig() + "\n" + nt("0/1", 1, "0/1", 0, 0, "0/1", 0) + "\nB\t2\n" + sig(st="2", v="20") + "\n" + \
        nt("0/1", 1, "0/1", 0, 2, "0/1", 0, st="2", v="20") + "\n"
    assert len(parse(text)) == 2

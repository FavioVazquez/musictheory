"""Canonical ABC: encoder/decoder round trip, accidental scoping, tuplets, and an independent music21 re-parse."""

from fractions import Fraction

import pytest
from music21 import chord, converter, key, meter, note, stream, tie

from mtdata.abc import decode_events, fmt_len, key_alters, roundtrip_ok, score_to_abc


def make_score(bars, ts="4/4", sharps=0):
    s = stream.Score()
    p = stream.Part()
    for i, elems in enumerate(bars):
        m = stream.Measure(number=i + 1)
        if i == 0:
            m.append(meter.TimeSignature(ts))
            m.append(key.KeySignature(sharps))
        for e in elems:
            m.append(e)
        p.append(m)
    s.insert(0, p)
    return s


def n(name, ql=1.0):
    return note.Note(name, quarterLength=ql)


def test_fmt_len():
    assert fmt_len(Fraction(1)) == ""
    assert fmt_len(Fraction(2)) == "2"
    assert fmt_len(Fraction(1, 2)) == "/2"
    assert fmt_len(Fraction(3, 2)) == "3/2"


def test_key_alters():
    assert key_alters(2) == {"C": 1, "D": 0, "E": 0, "F": 1, "G": 0, "A": 0, "B": 0}
    assert key_alters(-3)["B"] == -1 and key_alters(-3)["E"] == -1 and key_alters(-3)["A"] == -1


def test_accidentals_scoped_to_bar_and_octave():
    # in G major: F#4 implied; F natural must be explicit, then carries; F5 in the same bar is a different octave
    s = make_score([[n("F4"), n("F-4") if False else n("F4"), n("F#4"), n("F5")],
                    [n("F4"), n("F4"), n("G4"), n("G4")]], sharps=1)
    s.parts[0].getElementsByClass("Measure")[0].notes[0].pitch.accidental = None
    s.parts[0].getElementsByClass("Measure")[0].notes[0].pitch.name = "F"
    abc, _ = score_to_abc(s)
    body = abc.split("\n")[5:]
    assert body[0].startswith("[V:1]=F") and " F2" not in body[0]
    ok, why = roundtrip_ok(s, abc)
    assert ok, why


def test_ties_chords_rests_and_key_change():
    c = chord.Chord(["C4", "E4", "G4"], quarterLength=2.0)
    a = n("A4", 2.0)
    a.tie = tie.Tie("start")
    b = n("A4", 1.0)
    b.tie = tie.Tie("stop")
    m2 = [b, note.Rest(quarterLength=1.0), n("B-4"), n("B4")]
    s = make_score([[c, a], m2])
    s.parts[0].getElementsByClass("Measure")[1].insert(0, key.KeySignature(-1))
    abc, st = score_to_abc(s)
    assert "[CEG]4" in abc and "A4-" in abc and "[K:F]" in abc
    assert st.notes == 3 + 1 + 1 + 2
    ok, why = roundtrip_ok(s, abc)
    assert ok, why


def test_triplets_roundtrip():
    trip = [n("C5", 1 / 3), n("D5", 1 / 3), n("E5", 1 / 3)]
    s = make_score([[*trip, n("F5"), n("G5", 2.0)]])
    abc, _ = score_to_abc(s)
    assert "(3" in abc
    ok, why = roundtrip_ok(s, abc)
    assert ok, why


def test_no_text_fields():
    s = make_score([[n("C4", 4.0)]])
    s.insert(0, __import__("music21").metadata.Metadata(title="Jazz Thing", composer="Somebody"))
    abc, _ = score_to_abc(s)
    for field in ("T:", "C:", "R:", "N:", "Z:", "W:", "w:", "Jazz"):
        assert field not in abc
    assert [ln[:2] for ln in abc.split("\n") if ln[:2].endswith(":")] == ["X:", "M:", "L:", "K:", "V:"]


def _deinterleave(abc: str) -> str:
    """Interleaved canonical ABC -> classic multi-voice ABC that music21's own parser reads."""
    head = [ln for ln in abc.strip().split("\n") if ln[:2] in ("X:", "M:", "L:", "K:")]
    voices = {}
    for ln in abc.strip().split("\n"):
        if ln.startswith("[V:"):
            for seg in ln.split("[V:")[1:]:
                vid, body = seg.split("]", 1)
                voices.setdefault(vid, []).append(body)
    out = list(head)
    for vid, bodies in voices.items():
        out.append(f"V:{vid}")
        out.append(" ".join(bodies))
    return "\n".join(out) + "\n"


@pytest.mark.parametrize("path", [
    "raw/github/craigsapp__erk-liederschatz/kern/erk001.krn",
    "raw/github/craigsapp__bach-370-chorales/kern/chor001.krn",
])
def test_independent_music21_parse_agrees(path):
    """music21's ABC reader (not our decoder) must recover the same pitches and durations per voice."""
    import os
    if not os.path.exists(path):
        pytest.skip("raw data not downloaded")
    src = converter.parse(path)
    abc, _ = score_to_abc(src)
    ours = decode_events(abc)
    back = converter.parseData(_deinterleave(abc), format="abc")
    for i, part in enumerate(back.parts, 1):
        got = [(tuple(sorted(int(p.ps) for p in e.pitches)) if not e.isRest else None, Fraction(e.quarterLength))
               for e in part.flatten().notesAndRests if not e.duration.isGrace]
        exp = [(m, d) for (_t, m, d, _tie) in ours[i]]
        assert got == exp, f"voice {i}"


def test_voice_with_own_key_signature_in_bar_one():
    """Transposing instrument: voice 2 starts in a different key signature than voice 1."""
    s = stream.Score()
    for sharps, pitch in ((0, "C4"), (2, "F#4")):
        p = stream.Part()
        m = stream.Measure(number=1)
        m.append(meter.TimeSignature("4/4"))
        m.append(key.KeySignature(sharps))
        m.append(note.Note(pitch, quarterLength=4.0))
        p.append(m)
        s.insert(0, p)
    abc, _ = score_to_abc(s)
    assert "[V:2][K:D]F8" in abc
    ok, why = roundtrip_ok(s, abc)
    assert ok, why


def test_first_and_second_endings_kept_in_written_order():
    """Kern with expansion labels and 1st/2nd endings: the ABC keeps the score as written (no expansion),
    repeat signs survive, and the pitch order equals the written order of the source spine."""
    krn = "\n".join([
        "**kern", "*>[A,A1,A,A2]", "*>norep[A,A2]", "*>A", "*M2/4", "*k[]",
        "=1-", "4c", "4d", "=2", "4e", "4f", "*>A1", "=3", "4g", "4a", "=4:|!", "*>A2", "4b", "4cc", "==", "*-"])
    s = converter.parseData(krn, format="humdrum")
    abc, st = score_to_abc(s)
    assert st.notes == 8 and st.bars == 4          # not expanded (an expansion would give 12 notes)
    assert ":|" in abc
    ev = decode_events(abc)
    written = [60, 62, 64, 65, 67, 69, 71, 72]
    assert [m[0] for (_t, m, _d, _tie) in ev[1] if m] == written
    ok, why = roundtrip_ok(s, abc)
    assert ok, why


def test_chord_symbols_are_dropped_not_encoded():
    from music21 import harmony
    s = make_score([[n("C4", 2.0), n("E4", 2.0)]])
    m = s.parts[0].getElementsByClass("Measure")[0]
    m.insert(0, harmony.ChordSymbol("Cmaj7"))
    abc, st = score_to_abc(s)
    assert st.notes == 2 and st.dropped_chord_symbols == 1
    assert "maj" not in abc and '"' not in abc
    ok, why = roundtrip_ok(s, abc)
    assert ok, why

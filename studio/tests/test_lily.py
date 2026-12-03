"""studio.lily: the LilyPond subset the showcase's Mutopia engravings use."""

import pytest

from studio import lily

SRC = r"""
\version "2.14.2"
\header { title = "T" tagline = \markup { \italic "free •" } }
up = \relative c' {
  \key as \major \time 2/4 \clef treble \partial 8
  es8 |
  \repeat volta 2 {
    <as c es>4 r16 ces-( fes8-) ~ |
  } \alternative {
    { fes4 r8 es | }
    { \change Staff = "down" as,,4 \change Staff = "up" r4 | }
  }
  \key des \major des''2^\markup { \large "TRIO" } \bar "|."
}
down = \relative c { \key as \major \time 2/4 \clef bass \partial 8 r8 | \repeat volta 2 { as2 | } \alternative { { es2 | } { as,2 | } } des2 }
\score { \context PianoStaff << \context Staff = "up" \up \context Staff = "down" \down >> \layout {} }
"""


def _notes(part):
    out = []
    for n in part.flatten().notes:
        out.append((float(n.getOffsetInHierarchy(part)), " ".join(p.nameWithOctave for p in n.pitches)))
    return out


def test_relative_chords_ties_repeats_and_spelling():
    from music21 import stream

    s = lily.to_score(SRC)
    up, down = s.parts
    ms = up.getElementsByClass(stream.Measure)
    assert ms[0].number == 0 and ms[0].paddingLeft == 1.5  # the \partial 8 pickup
    # volta 1 then 2 written out: body, alt 1, body, alt 2, then the trio bar
    assert len(ms) == 1 + 5 and len(down.getElementsByClass(stream.Measure)) == 6
    got = _notes(up)
    assert got[0] == (0.0, "E-4")
    assert got[1] == (0.5, "A-4 C5 E-5")  # chord: each note relative to the one before; the chord's first note is the next reference
    assert got[2] == (1.75, "C-5") and got[3] == (2.0, "F-5")  # F-flat and C-flat kept (MIDI would say E, B)
    assert got[4] == (2.5, "F-5")  # tied over the barline
    flat = [n for n in up.flatten().notes]
    assert flat[3].tie.type == "start" and flat[4].tie.type == "stop"
    assert ("A-3" in [p for _, p in got])  # \change Staff = "down": the note is on the voice's own staff, in bass clef
    clefs = [type(c).__name__ for c in up.recurse().getElementsByClass("Clef")]
    assert clefs[:3] == ["TrebleClef", "BassClef", "TrebleClef"]
    assert got[-1][1] == "D-6"  # des'' relative to the A-flat before it, two octaves up
    keys = [k.sharps for k in up.recurse().getElementsByClass("KeySignature")]
    assert keys == [-4, -5]
    assert [p for _, p in _notes(down)] == ["A-2", "E-2", "A-2", "A-1", "D-2"]


def test_bar_check_fails_loudly():
    bad = SRC.replace("fes4 r8 es |", "fes4 r8 es16 |")
    with pytest.raises(lily.LilyError, match="bar check failed"):
        lily.to_score(bad)


def test_unsupported_command_stops():
    bad = SRC.replace(r"\key des \major des''2", r"\afterGrace des''2 { c16 }")
    with pytest.raises(lily.LilyError, match="not supported"):
        lily.to_score(bad)


MADRIGAL = r"""
\version "2.12.3"
\include "deutsch.ly"
verseS = \lyricmode { T'a -- mo mi -- a vi -- ta. }
staffS = \new Staff {
  \time 4/4 \tempo 4 = 100
  \set Staff.instrumentName = \markup { \smallCaps Canto }
  \key c \major \clef treble
  \relative c'' { \context Voice = "sop" { \autoBeamOff
    r2 a~ | a4 h8\melisma c h2\melismaEnd | b1 | R1*2 | e,1 | f |
    \set Score.measureLength = #(ly:make-moment 4 1)
    g\longa | } \bar "|." }
}
staffB = \new Staff { \clef "G_8" \relative c' { R1*7 | c\longa | } }
staffFig = \new FiguredBass { \figuremode { s1*7 | } }
\score { << \staffS \context Lyrics = "l" \lyricmode { \lyricsto "sop" \verseS } \staffB \staffFig >> \midi { } }
"""


def test_german_names_rests_longa_and_lyrics():
    from music21 import stream

    s = lily.to_score(MADRIGAL)
    assert len(s.parts) == 2  # the figured bass is not a staff
    sop, low = s.parts
    assert sop.partName == "Canto"
    ms = sop.getElementsByClass(stream.Measure)
    assert len(ms) == 8 and ms[-1].duration.quarterLength == 16  # R1*2 is two bars; the longa bar is 4 wholes long
    got = [(" ".join(p.nameWithOctave for p in n.pitches)) for n in sop.flatten().notes]
    assert got == ["A4", "A4", "B4", "C5", "B4", "B-4", "E4", "F4", "G4"]  # h = B, b = B-flat
    lyr = [(n.lyrics[0].text, n.lyrics[0].syllabic) if n.lyrics else None for n in sop.flatten().notes]
    # the tied A and the notes under \melisma take no syllable
    assert lyr == [("T'a", "begin"), None, ("mo", "end"), None, None, ("mi", "begin"), ("a", "end"), ("vi", "begin"),
                   ("ta.", "end")]
    assert type(low.recurse().getElementsByClass("Clef")[0]).__name__ == "Treble8vbClef"


def test_syllable_count_must_match():
    with pytest.raises(lily.LilyError, match="syllables"):
        lily.to_score(MADRIGAL.replace("vi -- ta.", "vi -- ta. si -- a"))


def test_includes_voices_graces_tuplets_and_named_voice_ties(tmp_path):
    from music21 import stream

    (tmp_path / "notes.ly").write_text(r"""
global = { \time 2/4 \repeat volta 2 { \skip 2 | } }
rh = \relative c'' { \repeat volta 2 { << { \appoggiatura { b16 } c8 bf \tuplet 3/2 { a16 g f } e8~ } \\ { c4 g } >> | } }
lh = \relative c { \context Voice = "low" { c4 g~ } | << \context Voice = "up" { g'4 a } \\ \context Voice = "low" { g,4 e } >> | }
""", encoding="utf-8")
    (tmp_path / "main.ly").write_text(r"""
\include "english.ly"
\include "notes.ly"
\score { \new PianoStaff << \new Staff = "rh" << \global \rh >> \new Staff = "lh" { \clef bass \lh } >> \layout { } }
""", encoding="utf-8")
    s = lily.to_score((tmp_path / "main.ly").read_text(), base=tmp_path)
    rh, lh = s.parts
    m1 = rh.getElementsByClass(stream.Measure)[0]
    assert len(rh.getElementsByClass(stream.Measure)) == 2  # the volta written out
    v1, v2 = m1.getElementsByClass(stream.Voice)
    names = [("g:" if n.duration.isGrace else "") + n.nameWithOctave for n in v1.notes]
    assert names == ["g:B4", "C5", "B-4", "A4", "G4", "F4", "E4"]  # English names, grace first, then the triplet
    assert [round(float(n.quarterLength), 3) for n in v1.notes][1:] == [0.5, 0.5, 0.167, 0.167, 0.167, 0.5]
    assert [n.nameWithOctave for n in v2.notes] == ["C4", "G3"]  # \relative carries on from the first voice's E4
    # the tie from the "low" voice reaches the later "low" G, not the "up" G (a named voice holds its ties)
    lows = [n for n in lh.recurse().notes if n.pitch.nameWithOctave == "G2"]
    assert [n.tie.type if n.tie else None for n in lows] == ["start", "stop"]
    ups = [n for n in lh.recurse().notes if n.pitch.nameWithOctave == "G3"]
    assert ups and ups[0].tie is None


# course ch 5 (2026-11-26): Mutopia no. 299, Beethoven's "Pathetique" Sonata, I
PATHETIQUE_LIKE = r"""
\version "2.10.0"
up = \relative c'' {
  \time 4/4 c4 \sfp d e f |
  \time 2/2 \break s1 \noBreak % KLUDGE: a spacer bar that forces "|:" to print
  \repeat "volta" 2 { g1 | } \alternative { { a1 | } { b1 | } }
  <<
    \context Voice = "rh" { \stemUp s2 e~ | e1 | }
    \context Voice = "rl" { \stemDown r8 c,[ e c] g'[ c, e c] | c4 \times 8/9 { c128[ d e f g a b c b] } r16 r8 r4 r4 | }
  >>
  R1*2 |
}
down = \relative c { \clef bass c1 | s1 | \repeat volta 2 { c1 | } \alternative { { d1 | } { e1 | } } c1 | c1 | R1*2 | }
\score { \context PianoStaff << \context Staff = "rh" \up \context Staff = "lh" \down >> \layout {} }
"""


def test_pathetique_constructs():
    """\\sfp, \\repeat "volta", two named Voice contexts in << >> without \\\\, a 9:8 tuplet of 128ths, a spacer bar in
    every staff (dropped: not music, the print has no such bar) and a two-bar rest (kept)."""
    from music21 import stream
    from music21.musicxml.m21ToXml import GeneralObjectExporter

    s = lily.to_score(PATHETIQUE_LIKE)
    up, down = s.parts
    ms = up.getElementsByClass(stream.Measure)
    # bar 1; the spacer bar gone; body, alt 1, body, alt 2; two bars of two voices; the two-bar rest
    assert len(ms) == 1 + 4 + 2 + 2 and len(down.getElementsByClass(stream.Measure)) == 9
    assert ms[1].timeSignature is not None and ms[1].timeSignature.ratioString == "2/2"  # the \time moved with the bar
    assert [p for _, p in _notes(down)][:5] == ["C3", "C3", "D3", "C3", "E3"]
    two = ms[5]
    assert len(two.voices) == 2  # "rh" and "rl" drawn as two voices, not one overlapping line
    tup = [n for n in ms[6].recurse().notes if n.duration.tuplets]
    assert len(tup) == 9 and all(n.duration.type == "128th" for n in tup)
    assert (tup[0].duration.tuplets[0].numberNotesActual, tup[0].duration.tuplets[0].numberNotesNormal) == (9, 8)
    GeneralObjectExporter(s).parse()  # MusicXML takes it (music21 named 1/36 of a quarter a "2048th" before)


def test_a_bar_with_music_in_one_staff_is_not_dropped():
    src = PATHETIQUE_LIKE.replace(r"\clef bass c1 | s1 |", r"\clef bass c1 | c1 |")
    from music21 import stream

    assert len(lily.to_score(src).parts[0].getElementsByClass(stream.Measure)) == 10  # the spacer bar stays: lh plays


TEMPO = r"""
\version "2.10.0"
up = \relative c'' { \time 4/4 \tempo 8 = 66 c1 | c1 | \time 2/2 \tempo "Allegro" 2 = 144 c1 | c1 | \tempo "Grave" c1 | }
\score { \context Staff = "up" \up \layout {} }
"""


def test_tempo_marks_play_when_asked_and_are_not_printed(tmp_path):
    """course ch 5 (the Pathetique's Grave, eighth = 66, against its Allegro, half = 144): with tempo=True each \\tempo
    times the notes (Verovio's timemap, so audio and notes.json follow); a words-only \\tempo keeps the tempo before it;
    the mark is not drawn. Without it, timing stays one even tempo, as renders made before."""
    import re

    from studio import engrave
    from studio.load import Source

    f = tmp_path / "t.ly"
    f.write_text(TEMPO, encoding="utf-8")
    on = lily.ly_to_musicxml(f, tempo=True)
    assert re.findall(r'<sound tempo="([^"]+)"', on) == ["33", "288"] and "<metronome" not in on
    eng = engrave.engrave(Source(on, "musicxml", "lilypond", None))
    assert [n[1] for n in eng.notes] == [0, 7273, 14545, 15379, 16212]  # 4/4 at quarter = 33; 2/2 at half = 144, kept
    groups = re.findall(r'<g[^>]*class="tempo[ "][^>]*>(.*?)</g>', eng.svg, re.S)
    assert groups and all(not re.sub(r"<[^>]+>", "", g).strip() for g in groups)  # tempo kept, nothing drawn
    off = engrave.engrave(Source(lily.ly_to_musicxml(f), "musicxml", "lilypond", None))
    assert [n[1] for n in off.notes] == [0, 2000, 4000, 6000, 8000]


def test_repeats_once_plays_the_body_with_its_last_ending():
    from music21 import stream

    s = lily.to_score(PATHETIQUE_LIKE, repeats="once")
    up, down = s.parts
    assert len(up.getElementsByClass(stream.Measure)) == 7  # bar 1, body, 2nd ending, two bars of voices, two-bar rest
    assert [p for _, p in _notes(down)][:3] == ["C3", "C3", "E3"]  # no 1st ending (D), no second pass
    written = lily.to_score(PATHETIQUE_LIKE)
    assert len(written.parts[0].getElementsByClass(stream.Measure)) == 9


CADENZA = r"""
\version "2.10.0"
ddd = \once \override Stem #'direction = #DOWN
pp = _\markup { \italic "dolce" }
up = \relative c'' { \time 3/4 \partial 4 c4 | \times 2/3 { \tupletUp c8 d e } f4 g | \ddd a2. |
  \cadenzaOn c2. \tiny { b16 [a g f] e [d c b] } \normalsize c4 \cadenzaOff \bar "|" c2. | c4 \cadenzaOn d4 e \cadenzaOff f2 | }
down = \relative c { \time 3/4 \clef bass \partial 4 r4 | c2. | f2. | \cadenzaOn c2. s4 s s \cadenzaOff \bar "|" c2. | c4 \cadenzaOn s2 \cadenzaOff c2 | }
\score { \context PianoStaff << \context Staff = "up" \up \context Staff = "down" \down >> \layout {} }
"""


def test_setting_variables_cadenza_bars_and_cue_notes():
    """Chopin's Nocturne Op. 9/2 (Mutopia 1590), as written: a variable holding only an override is a setting, not
    music; a \\cadenzaOn ... \\cadenzaOff stretch is unmetered (bar 32 is one bar of 24 quarters, as printed); \\tiny
    notes are cue size until \\normalsize."""
    from music21 import stream

    s = lily.to_score(CADENZA)
    for part in s.parts:
        ms = part.getElementsByClass(stream.Measure)
        # a cadenza from a bar line to a drawn \bar is its own bar (6 quarters); one with no \bar after it is part of its bar
        assert [float(m.duration.quarterLength) for m in ms] == [1.0, 3.0, 3.0, 6.0, 3.0, 5.0]
    rh = list(s.parts[0].flatten().notes)
    cue = [n for n in rh if n.style.noteSize == "cue"]
    assert [p.nameWithOctave for n in cue for p in n.pitches] == ["B5", "A5", "G5", "F5", "E5", "D5", "C5", "B4"]
    after = rh[rh.index(cue[-1]) + 1]
    assert after.style.noteSize != "cue" and after.nameWithOctave == "C5"  # \normalsize ends the small notes
    with pytest.raises(lily.LilyError, match="cadenza"):
        lily.to_score(CADENZA.replace(r"e \cadenzaOff f2", r"e f2"))  # an open cadenza fails loudly


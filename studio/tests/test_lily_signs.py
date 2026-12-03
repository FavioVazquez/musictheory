"""The LilyPond reader's additions for the Reading music engravings (2026-11-29):
- repeats="signs": a volta repeat drawn as printed (the body once, each ending in a bar of its own, a short first
  ending kept short, repeat bar lines and numbered endings), as Für Elise (Mutopia 931) prints it;
- fermatas and dynamics kept on the note they follow (the Fifth's opening, Mutopia 941);
- \\transposition (a B-flat clarinet's part at written pitch, the part transposing), a tie on one note of a chord,
  the old \\~ tie, \\repeat percent written out, \\tupletSpan and \\compressFullBarRests read past, a stem tremolo
  played as its note;
- a named Voice holding only spacers is no layer, and divisi inside a named Voice get layers of their own."""
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from studio.lily import ly_to_musicxml

ELISE = r"""
\score { \new PianoStaff <<
 \new Staff = "up" { \clef treble \key a \minor \time 3/8
  \repeat volta 2 { \partial 8 e''16\pp dis'' e'' dis'' e'' b' d'' c'' a'8 r16 c' e' a' }
  \alternative { { a'4 } { a'8 r16 b' c''16 d'' } }
  e''8. g'16 f'' e'' }
 \new Staff = "down" { \clef bass \key a \minor \time 3/8
  \repeat volta 2 { \partial 8 r8 a,16 e a r r8 r4. }
  \alternative { { r4 } { r4. } }
  c16 g c' r r8 }
>> }
"""


def _parts(xml: str):
    return ET.fromstring(xml).findall("part")


def _write(tmp_path: Path, text: str) -> Path:
    p = tmp_path / "x.ly"
    p.write_text(text, encoding="utf-8")
    return p


def test_signs_draws_repeats_and_endings_as_printed(tmp_path):
    x = ly_to_musicxml(_write(tmp_path, ELISE), repeats="signs")
    ms = _parts(x)[0].findall("measure")
    nums = [m.get("number") for m in ms]
    assert nums == ["0", "1", "2", "3", "4", "5"], nums
    lens = []
    for m in ms:
        div = 0
        for e in m:
            if e.tag == "note" and e.findtext("staff") in (None, "1") and e.find("chord") is None and e.find("grace") is None:
                div += int(e.findtext("duration") or 0)
            if e.tag == "backup":
                break
        lens.append(div)
    q = int(next(_parts(x)[0].iter("divisions")).text)
    assert [round(v / q * 2) for v in lens] == [1, 3, 3, 2, 3, 3], lens  # in eighths: pickup, 2 bars, short 1st ending, 2nd, after
    bl = {m.get("number"): [(b.get("location"), [r.get("direction") for r in b.findall("repeat")], [(e.get("number"), e.get("type")) for e in b.findall("ending")])
                            for b in m.findall("barline")] for m in ms}
    assert ("right", ["backward"], [("1", "stop")]) in bl["3"], bl["3"]
    assert any(e == [("1", "start")] for _l, _r, e in bl["3"]), bl["3"]
    assert any(e and e[0] == ("2", "start") for _l, _r, e in bl["4"]), bl["4"]
    assert not any(r for _l, r, _e in bl.get("0", [])), "a start repeat at the very beginning is not printed"
    written = ly_to_musicxml(_write(tmp_path, ELISE))  # the default still writes the repeat out
    assert len(_parts(written)[0].findall("measure")) > len(ms)


def test_fermata_dynamics_transposition_ties(tmp_path):
    src = r"""
\score { \new StaffGroup <<
 \new Staff = "cl" { \transposition bes \clef treble \key d \minor \time 2/4 \compressFullBarRests
   r8 a'\ff[ a' a'] f'2^\fermata <bes'~ c''>2 <bes' c''>4 r }
 \new Staff = "vc" { \clef bass \key c \minor \time 2/4 \tupletSpan 8
   r8 g\ff g g ees2\fermata \repeat percent 2 { c2:8 } }
>> }
"""
    x = ly_to_musicxml(_write(tmp_path, src))
    r = ET.fromstring(x)
    assert len(list(r.iter("fermata"))) == 2
    assert [d[0].tag for d in r.iter("dynamics")] == ["ff", "ff"]
    tr = list(r.iter("transpose"))
    assert len(tr) == 1 and tr[0].findtext("chromatic") == "-2" and tr[0].findtext("diatonic") == "-1"
    allnotes = [n for p_ in _parts(x) for n in p_.iter("note") if n.find("pitch") is not None]  # two staves export as one braced part
    cl = [n for n in allnotes if n.findtext("staff") in (None, "1")][: 8] if len(_parts(x)) == 1 else list(_parts(x)[0].iter("note"))
    tied = [(n.findtext("pitch/step"), [t.get("type") for t in n.findall("tie")]) for n in cl if n.find("pitch") is not None]
    assert ("B", ["start"]) in tied and ("B", ["stop"]) in tied, tied
    assert not any(s == "C" and t for s, t in tied), tied  # c'' is not tied
    vc = [n for n in allnotes if n.findtext("staff") == "2"] if len(_parts(x)) == 1 else list(_parts(x)[1].iter("note"))
    assert len([n for n in vc if n.findtext("pitch/step") == "C"]) == 2  # the percent repeat written out


def test_old_tie_and_named_voice_layers(tmp_path):
    src = r"""
text = { s2 s2 s2 }
fl = { << { c''4 } \\ { a'4 } >> r4 g'2\~ g'2 }
\score { \new Staff = "one" { << \context Voice = "text" \text \context Voice = fl \fl >> } }
"""
    x = ly_to_musicxml(_write(tmp_path, src))
    notes = [(n.findtext("voice"), n.findtext("pitch/step"), [t.get("type") for t in n.findall("tie")]) for n in _parts(x)[0].iter("note") if n.find("pitch") is not None]
    assert ("G" in [s for _v, s, _t in notes])
    g = [t for _v, s, t in notes if s == "G"]
    assert g == [["start"], ["stop"]], notes
    assert len({v for v, s, _t in notes if s in ("C", "A")}) == 2, notes  # the divisi on two layers


@pytest.mark.parametrize("mode", ["written", "once", "signs"])
def test_modes_accepted(tmp_path, mode):
    assert "<score-partwise" in ly_to_musicxml(_write(tmp_path, ELISE), repeats=mode)


def test_accidentals_as_printed(tmp_path):
    """A sign only where the alteration differs from the same note earlier in the bar (same octave), or else from the
    key; none on a tied continuation (Für Elise bar 15: two D-sharps, one sharp; reading lane 2026-11-29)."""
    src = r"""
\score { \new Staff { \clef treble \key a \minor \time 3/8
  e''16 dis'' e'' dis'' e'' d'' | dis''8 dis'4 ~ | dis'8 f'' fis'' | \key g \major f'8 fis' fis' }
}
"""
    x = ly_to_musicxml(_write(tmp_path, src))
    got = [[(n.findtext("pitch/step") + (n.findtext("pitch/alter") or "") + n.findtext("pitch/octave"), n.findtext("accidental"))
            for n in m.findall("note") if n.find("pitch") is not None] for m in _parts(x)[0].findall("measure")]
    assert got[0] == [("E5", None), ("D15", "sharp"), ("E5", None), ("D15", None), ("E5", None), ("D05", "natural")], got[0]
    assert got[1] == [("D15", "sharp"), ("D14", "sharp")], got[1]
    assert got[2][0] == ("D14", None), got[2]  # tied over the bar line: no sign
    assert got[2][1:] == [("F5", None), ("F15", "sharp")], got[2]
    assert got[3] == [("F04", "natural"), ("F14", "sharp"), ("F14", None)], got[3]


def test_common_time_as_lilypond_prints_it(tmp_path):
    """4/4 prints C and 2/2 alla breve, as LilyPond's default (and Beethoven's print of the Ode theme); digits only
    when the source asks for \\numericTimeSignature."""
    for body, want in ((r"\time 4/4 c'1", "common"), (r"\time 2/2 c'1", "cut"), (r"\numericTimeSignature \time 4/4 c'1", None), (r"\time 3/4 c'2.", None)):
        x = ly_to_musicxml(_write(tmp_path, r"\score { \new Staff { " + body + " } }"))
        t = next(ET.fromstring(x).iter("time"))
        assert t.get("symbol") == want, (body, t.attrib)


def test_secondary_beam_continuous(tmp_path):
    """Four sixteenths under one beam carry one continuous second beam (K. 525 bars 20-21: the export broke it after
    every eighth); an eighth and two sixteenths keep the second beam on the sixteenths only."""
    x = ly_to_musicxml(_write(tmp_path, r"\score { \new Staff { \time 2/4 c''16 d'' e'' f'' g''8 a''16 b'' } }"))
    beams = [[(b.get("number"), b.text) for b in n.findall("beam")] for n in ET.fromstring(x[x.index("<score-partwise"):]).iter("note")]
    assert [b for b in beams[:4]] == [[("1", "begin"), ("2", "begin")], [("1", "continue"), ("2", "continue")],
                                       [("1", "continue"), ("2", "continue")], [("1", "end"), ("2", "end")]], beams
    assert beams[4] == [("1", "begin")] and beams[5][1] == ("2", "begin") and beams[6][1] == ("2", "end"), beams[4:]

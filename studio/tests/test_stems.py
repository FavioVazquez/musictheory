"""Two voices on one staff stem apart: the first up, the second down (reading lane's blind review and director,
2026-11-29: BWV 846's left hand, bars 1-34, drew the bass half notes stem up and the tied upper voice stem down, so the
stems crossed; the course sweep found the same in Stars and Stripes, the Pathetique, the C minor fugue, the Mountain
King, the Nocturne, Solace and Op. 11). The LilyPond reader now writes each voice's stem direction (LilyPond's
<< \\\\ >>: voice one up, voice two down); engrave.stem_problems counts stems that go the other way."""
from pathlib import Path

from studio.engrave import engrave, stem_problems
from studio.load import load_path

BWV846_LH = r"""
\score { \new PianoStaff <<
 \new Staff = "up" { \clef treble \time 4/4 r8 g'16 c'' e'' g' c'' e'' r8 g'16 c'' e'' g' c'' e'' | r8 a'16 d'' f'' a' d'' f'' r8 a'16 d'' f'' a' d'' f'' }
 \new Staff = "down" { \clef bass \time 4/4 << { r16 e'8. ~ e'4 r16 e'8. ~ e'4 | r16 d'8. ~ d'4 r16 d'8. ~ d'4 } \\ { c'2 c' | c' c' } >> }
>> }
"""


def test_two_voices_stem_apart(tmp_path):
    p = tmp_path / "lh.ly"
    p.write_text(BWV846_LH, encoding="utf-8")
    r = stem_problems(engrave(load_path(p)).svg)
    assert r["two_voice_staves"] == 2, r
    assert r["layer1_down"] == 0 and r["layer2_up"] == 0, r
    assert r["layer1_up"] >= 4 and r["layer2_down"] == 4, r


def test_stem_problems_counts_crossed_stems():
    svg = ('<svg xmlns="http://www.w3.org/2000/svg"><g class="measure" data-id="m1"><g class="staff">'
           '<g class="layer"><g class="note"><g class="stem"><path d="M10 100 L10 400"/></g></g></g>'
           '<g class="layer"><g class="note"><g class="stem"><path d="M20 300 L20 50"/></g></g></g></g></g></svg>')
    r = stem_problems(svg)
    assert (r["two_voice_staves"], r["layer1_down"], r["layer2_up"]) == (1, 1, 1), r
    assert r["where"][0][:3] == ["m1", 1, 1]


def test_course_sources_if_present():
    """Every LilyPond source the course engraves with two voices (when the course checkout is beside this one)."""
    course = Path("<repo>/course")
    srcs = [course / "work/how-to-listen/bwv846/wtk1-prelude1.ly", course / "work/romantic-piano-and-song/nocturne/nocturne-op9-2.ly",
            Path(__file__).resolve().parents[1] / "sources/typeset/schoenberg-op11-ue-1910/op11-1-bars-1-11.ly"]
    for s in srcs:
        if not s.exists():
            continue
        r = stem_problems(engrave(load_path(s)).svg)
        assert r["two_voice_staves"] and r["layer1_down"] == 0 and r["layer2_up"] == 0, (s.name, r)

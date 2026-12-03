"""A pitch no notation writes (design's gate on studio 1badd15, the story's card for sample ...s10411825): its first bar
holds an F with 140 octave marks, which Verovio, keeping octaves in a signed byte, drew at octave -111 under 410
ledger lines. engrave.unwritable finds such notes before engraving (MEI's octaves run 0 to 9); the piece then shows
its text with the reason, computed from the score, and keeps its audio."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio import engrave  # noqa: E402
from studio.load import Source, load_text  # noqa: E402


def xml(*bars):
    """A one-part MusicXML score: each bar a list of (step, octave) notes."""
    ms = "".join(f'<measure number="{k + 1}">' + "".join(f"<note><pitch><step>{s}</step><octave>{o}</octave></pitch><duration>1</duration></note>" for s, o in b) + "</measure>"
                 for k, b in enumerate(bars))
    return Source(data=f'<?xml version="1.0"?><score-partwise><part id="P1">{ms}</part></score-partwise>', fmt="musicxml", origin="musicxml", abc=None)


def test_the_story_sample_from_its_abc():
    # the opening of ...s10411825 as the model wrote it (a C-sharp 3 octaves up, then the F 140 up), in one voice
    abc = "X:1\nM:3/4\nL:1/8\nK:Ab\n(3^c'''f" + "'" * 140 + "z |\n"
    u = engrave.unwritable(load_text(abc, "abc"))
    assert u == {"count": 1, "bar": "1", "octaves": 140, "direction": "above", "first": True, "more": 0,
                 "caption": "Its first bar asks for a note 140 octaves above the staff, beyond what notation can draw, so its text is shown instead."}
    # the page writes the caption in its language from the same facts; in English, engrave's own sentence
    from studio.page import unwritable_caption
    assert unwritable_caption(u) == u["caption"]
    assert unwritable_caption(u, "es").startswith("Su primer compás")


def test_what_can_be_written_passes():
    assert engrave.unwritable(xml([("C", 0), ("B", 9)], [("F", 5)])) is None
    assert engrave.unwritable(load_text("X:1\nM:4/4\nL:1/4\nK:C\nC,,, c''' E G |\n", "abc")) is None


def test_below_a_later_bar_and_more_than_one():
    # below: C-2 is MIDI -12; the bass staff's bottom line G2 is MIDI 43, 55 semitones higher, four whole octaves
    u = engrave.unwritable(xml([("C", 4)], [("G", 4)], [("C", -2)]))
    assert (u["bar"], u["direction"], u["octaves"], u["count"]) == ("3", "below", 4, 1)
    assert u["caption"] == "Bar 3 asks for a note 4 octaves below the staff, beyond what notation can draw, so its text is shown instead."
    # two in one bar: the farther one is named (D12, MIDI 158, six octaves above F5), the other counted
    u = engrave.unwritable(xml([("C", 4)], [("C", -2), ("D", 12)]))
    assert (u["bar"], u["direction"], u["octaves"], u["count"]) == ("2", "above", 6, 2)
    assert u["caption"] == ("Bar 2 asks for a note 6 octaves above the staff, and 1 more note lies beyond what notation can draw, "
                            "so its text is shown instead.")


def test_mei_octaves():
    mei = ('<mei xmlns="http://www.music-encoding.org/ns/mei"><music><body><mdiv><score><section>'
           '<measure n="1"><staff n="1"><layer n="1"><note pname="c" oct="4" dur="4"/></layer></staff></measure>'
           '<measure n="2"><staff n="1"><layer n="1"><note pname="a" oct="11" dur="4"/></layer></staff></measure>'
           '</section></score></mdiv></body></music></mei>')
    u = engrave.unwritable(Source(data=mei, fmt="mei", origin="mei", abc=None))
    assert (u["bar"], u["direction"], u["octaves"], u["count"]) == ("2", "above", 6, 1)  # A11 is MIDI 153; the treble top line F5 is 77: 76 semitones, six whole octaves


def test_the_page_shows_the_text_and_keeps_the_audio():
    """The card and the piece view: the reason as given, the text, and the transport without a Follow control."""
    js = (ROOT / "src/studio/web/app.js").read_text(encoding="utf-8")
    assert "const unwritableOf = p => p.render && p.render.unwritable && p.render.unwritable.caption;" in js
    view = js[js.index("if (unwritableOf(p)) {"):]
    view = view[:view.index("\n    }\n")]
    assert "new Player(p)" in view and "noScore: true" in view and "ScoreSync" not in view
    assert re.search(r"opts\.noScore \? null : h\('div', \{ class: 'ctl follow' \}", js)
    page = (ROOT / "src/studio/page.py").read_text(encoding="utf-8")
    assert 'rinfo["unwritable"] = dict(unw, caption=unwritable_caption(unw, lang))' in page and 'ekw["draw"] = False' in page

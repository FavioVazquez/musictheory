"""Notes on a transposed staff (a kern *ITr part, a MusicXML <transpose>: B-flat clarinet, horn in F, treble-8 tenor)
sound where Verovio plays them. Verovio's getMIDIValuesForElement gives such a note's WRITTEN pitch, so the note list
(notes.json: the guide strip, the lit notes) and the audio synthesized from it sat at written pitch (the home lane,
2026-11-28: Gallus's tenor, *ITrd7c12, came back as 65 where Verovio's MIDI plays 53). engrave adds the staff's
trans.semi; the note list now equals Verovio's own MIDI, note for note."""
import base64
import collections

from studio.atlas import midi_notes
from studio.engrave import engrave, mei_transpositions
from studio.load import load_text

KERN = """**kern\t**kern
*staff2\t*staff1
*clefF4\t*clefG2
*\t*ITrd7c12
*M4/4\t*M4/4
4C\t4c
4D\t4d
4E\t4e
4F\t4f
==\t==
*-\t*-
"""
# a B-flat clarinet (written D5 E5, sounding C5 D5) over a piano's C4 D4
MUSICXML = """<?xml version="1.0" encoding="UTF-8"?>
<score-partwise version="3.1"><part-list><score-part id="P1"><part-name>Clarinet in B-flat</part-name></score-part>
<score-part id="P2"><part-name>Piano</part-name></score-part></part-list>
<part id="P1"><measure number="1"><attributes><divisions>1</divisions><key><fifths>2</fifths></key><time><beats>2</beats><beat-type>4</beat-type></time>
<clef><sign>G</sign><line>2</line></clef><transpose><diatonic>-1</diatonic><chromatic>-2</chromatic></transpose></attributes>
<note><pitch><step>D</step><octave>5</octave></pitch><duration>1</duration><type>quarter</type></note>
<note><pitch><step>E</step><octave>5</octave></pitch><duration>1</duration><type>quarter</type></note></measure></part>
<part id="P2"><measure number="1"><attributes><divisions>1</divisions><key><fifths>0</fifths></key><time><beats>2</beats><beat-type>4</beat-type></time>
<clef><sign>G</sign><line>2</line></clef></attributes>
<note><pitch><step>C</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note>
<note><pitch><step>D</step><octave>4</octave></pitch><duration>1</duration><type>quarter</type></note></measure></part>
</score-partwise>"""


def _verovio_midi(data: str) -> collections.Counter:
    import verovio
    tk = verovio.toolkit()
    assert tk.loadData(data)
    return collections.Counter(p for _, _, p in midi_notes(base64.b64decode(tk.renderToMIDI())))


def _by_staff(eng) -> dict[int, list[int]]:
    out = collections.defaultdict(list)
    for n in eng.notes:
        out[n[4]].append(n[3])
    return dict(out)


def test_a_kern_itr_part_sounds_as_encoded():
    src = load_text(KERN, ".krn")
    eng = engrave(src)
    staves = _by_staff(eng)
    assert sorted(staves) == [1, 2]
    assert staves[1] == [60, 62, 64, 65], staves  # the *ITr part: kern c d e f = C4-F4 as encoded (sounding), written an octave up
    assert staves[2] == [48, 50, 52, 53], staves
    assert collections.Counter(n[3] for n in eng.notes) == _verovio_midi(src.data)
    assert set(mei_transpositions(eng.mei).values()) == {-12}


def test_a_musicxml_transposing_part_sounds_where_it_is_played():
    src = load_text(MUSICXML, ".xml")
    eng = engrave(src)
    staves = _by_staff(eng)
    assert staves[1] == [72, 74], staves  # written D5 E5 for a B-flat clarinet sound C5 D5
    assert staves[2] == [60, 62], staves
    assert collections.Counter(n[3] for n in eng.notes) == _verovio_midi(src.data)

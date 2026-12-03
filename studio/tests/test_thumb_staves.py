"""Card thumbnails of many-staff samples show the staves that carry the notes (design, 2026-11-26): the first three
when each of them holds a note in the bars shown, else the three with the most notes there (ties to the lower staff),
in score order; the caption names them. A display rule, never a selection by quality."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio.engrave import _staff_note_counts, _trim_staves, thumbnail_staves  # noqa: E402

MEI = ('<mei xmlns="http://www.music-encoding.org/ns/mei"><music><body><mdiv><score><scoreDef><staffGrp>'
       + "".join(f'<staffDef n="{i}" lines="5"/>' for i in range(1, 6)) + '</staffGrp></scoreDef><section>'
       '<measure n="1">' + "".join(f'<staff n="{i}"><layer n="1">' + ('<note pname="c" oct="4" dur="4"/>' * k) + '<mRest/></layer></staff>'
                                   for i, k in zip(range(1, 6), (0, 1, 0, 4, 2))) + '</measure>'
       '</section></score></mdiv></body></music></mei>')


def test_the_rule():
    # every bar shown has a note on staff 1, 2 or 3 (a staff resting a bar is normal): nothing changes
    assert thumbnail_staves([{1: 3, 9: 40}, {2: 1, 9: 40}, {3: 2}, {1: 1}], 29, 3) == [1, 2, 3]
    # s10410050's shape: staves 1-3 sound in bar 1 and are silent in bars 2-4; the notes are on 21-24
    shape = [{1: 2, 2: 2, 3: 2, 21: 3, 22: 3, 23: 3, 24: 3}] + [{21: 3, 22: 3, 23: 3, 24: 3}] * 3
    assert thumbnail_staves(shape, 31, 3) == [21, 22, 23]  # ties to the lower staff
    assert thumbnail_staves([{1: 6, 4: 5, 9: 5, 17: 7}, {}], 29, 3) == [1, 4, 17]  # a silent bar: most notes; 4 before 9
    assert thumbnail_staves([{}], 5, 3) == [1, 2, 3]  # nothing to choose by: the first three


def test_counts_and_trim():
    c = _staff_note_counts(MEI, 1, 1)
    assert c == {1: 0, 2: 1, 3: 0, 4: 4, 5: 2}
    keep = thumbnail_staves([c], 5, 3)
    assert keep == [1, 2, 3]  # staff 2 sounds in the one bar shown: the first three stay
    keep = thumbnail_staves([c, {}], 5, 3)  # with a second bar silent on staves 1-3
    assert keep == [2, 4, 5]
    out = _trim_staves(MEI, set(keep))
    assert sorted(int(n) for n in re.findall(r'<staffDef [^>]*n="(\d+)"', out)) == [2, 4, 5]
    assert sorted(int(n) for n in re.findall(r'<staff n="(\d+)"', out)) == [2, 4, 5]
    assert sorted(int(n) for n in re.findall(r'<staffDef [^>]*n="(\d+)"', _trim_staves(MEI, 3))) == [1, 2, 3]  # as before


def test_the_caption_names_them():
    js = (ROOT / "src/studio/web/app.js").read_text(encoding="utf-8")
    assert "const which = ks.length > 1 ? T('app.thumb.cap.some', { list: ks.slice(0, -1).join(', '), last: ks[ks.length - 1], of: n }) : T('app.thumb.cap.first', { k, of: n });" in js
    from studio import i18n
    assert i18n.t("app.thumb.cap.some", list="4, 9", last=17, of=29) == "Staves 4, 9 and 17 of 29 shown here; the score has all 29"
    assert i18n.t("app.thumb.cap.first", k=6, of=31) == "Staves 1–6 of 31 shown here; the score has all 31"
    eng = (ROOT / "src/studio/engrave.py").read_text(encoding="utf-8")
    assert '''f"{','.join(map(str, shown))} of {n}"''' in eng
    # design ST4 ruling (2026-11-26): fewer-staves versions by the same rule ride along; the page fits each panel
    assert "def pick(k, n):" in eng and "thumbnail_staves(counts[:n], N, k)" in eng and "INC_GAP_MIN = 4.0" in eng  # ST10: the rule over the bars drawn
    assert "function thumbFit(box, p) {" in js and "const THUMB_GAP = 4;" in js

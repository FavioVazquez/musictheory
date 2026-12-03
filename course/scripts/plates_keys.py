"""Basics plates, group D (sharps, flats, keys), and the hooks this file and plates_marks.py use.

plates.py is not edited. A KPlate may carry (all optional):
  labels      {note or chord id: [verse 1 text, verse 2 text]}: text under a note (any characters; localised by
              plates.label), so a label never has to fit the layer's no-spaces, no-commas token form;
  mei_fix     f(root) on the parsed MEI before engraving (e.g. a key signature without cancelling naturals);
  svg_fix     f(svg) -> svg after engraving (e.g. numbers over key-signature accidentals);
  tk          extra Verovio options for this plate (e.g. {"breaks": "encoded"});
  sound_fix   f(notes) -> notes: the heard notes (an ornament played out, chords under a lead sheet, a road map
              in playing order). The lit notes keep their engraved ids.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET

import plates as _P
from plates import Plate

NS = "http://www.music-encoding.org/ns/mei"
M = "{" + NS + "}"
XID = "{http://www.w3.org/XML/1998/namespace}id"
ET.register_namespace("", NS)
_CUR = {"p": None}


class KPlate(Plate):
    def __init__(self, pid, measures, labels=None, mei_fix=None, svg_fix=None, tk=None, sound_fix=None, **kw):
        super().__init__(pid, measures, **kw)
        self.k_labels, self.k_mei_fix, self.k_svg_fix = labels or {}, mei_fix, svg_fix
        self.k_tk, self.k_sound_fix = tk or {}, sound_fix


def _post_mei(p, mei: str) -> str:
    root = ET.fromstring(mei[mei.index("<mei"):])
    byid = {e.get(XID): e for e in root.iter() if e.get(XID)}
    for nid, texts in p.k_labels.items():
        el = byid[nid]
        if isinstance(texts, str):
            texts = [texts]
        for i, t in enumerate(texts, start=1):
            if t:
                v = ET.SubElement(el, M + "verse", {"n": str(i)})
                ET.SubElement(v, M + "syl").text = _P.label(t)
    if p.k_mei_fix:
        p.k_mei_fix(root)
    return '<?xml version="1.0" encoding="UTF-8"?>' + ET.tostring(root, encoding="unicode")


if not getattr(_P, "_k_hooks", False):
    _b, _t, _f, _r = _P.build_mei, _P.toolkit, _P.finish_svg, _P.render

    def _build(p):
        mei = _b(p)
        return _post_mei(p, mei) if isinstance(p, KPlate) else mei

    def _tk(width):
        tk = _t(width)
        p = _CUR["p"]
        if isinstance(p, KPlate) and p.k_tk:
            tk.setOptions(p.k_tk)
        return tk

    def _finish(svg, pid, *a):
        svg = _f(svg, pid, *a)
        p = _CUR["p"]
        if isinstance(p, KPlate) and p.id == pid and p.k_svg_fix:
            svg = p.k_svg_fix(svg)
        return svg

    def _render(p, sound=True):
        _CUR["p"] = p
        try:
            r = _r(p, sound)
        finally:
            _CUR["p"] = None
        if isinstance(p, KPlate) and p.k_sound_fix and r["info"].get("notes"):
            r["info"]["notes"] = sorted(p.k_sound_fix(r["info"]["notes"]), key=lambda n: (n[1], n[3]))
            r["info"]["duration_ms"] = max(n[2] for n in r["info"]["notes"]) + 300
        return r

    _P.build_mei, _P.toolkit, _P.finish_svg, _P.render, _P._k_hooks = _build, _tk, _finish, _render, True


# ---- small MEI helpers
def each(root, tag):
    return list(root.iter(M + tag))


def no_cancel(root):
    """Key signature changes without cancelling naturals (a reference row of signatures, not a piece)."""
    for sd in each(root, "scoreDef"):
        if sd.get("keysig") is not None:
            sd.set("keysig.cancelaccid", "none")
    for ks in each(root, "keySig"):
        ks.set("cancelaccid", "none")


def mrest_to_space(root):
    """A whole-bar rest becomes an empty bar (mSpace): a staff that shows only its signature."""
    for parent in root.iter():
        for i, c in enumerate(list(parent)):
            if c.tag == M + "mRest":
                parent.remove(c)
                parent.insert(i, ET.Element(M + "mSpace"))


def mrest_to_whole_space(root):
    """A whole-bar rest becomes a whole-note space: an empty bar wide enough to carry a label at beat 1."""
    for parent in root.iter():
        for i, c in enumerate(list(parent)):
            if c.tag == M + "mRest":
                parent.remove(c)
                parent.insert(i, ET.Element(M + "space", {"dur": "1"}))


def invisible_notes(ids):
    """Notes that only carry a label: drawn invisible, kept for spacing."""
    def fix(root):
        for e in root.iter():
            if e.get(XID) in ids:
                e.set("visible", "false")
    return fix


def chain(*fs):
    def run(root):
        for f in fs:
            if f:
                f(root)
    return run


def mid_dirs(m_first, gaps, place="below"):
    """W/H marks between quarter notes: ("dir", 1, beat + 0.5, text) for each gap of a 4-beat bar."""
    return [("dir", 1, b + 0.5, t, place) for b, t in gaps]


def _svg_numbers_over_keysig(svg: str) -> str:
    """Number the key-signature accidentals of the top staff 1-7, in the order they are drawn (sharps F C G D A E B,
    flats B E A D G C F), just above the staff."""
    ks = re.search(r'<g[^>]*class="keySig"[^>]*>(.*?)</g>\s*</g>', svg, re.S)
    if not ks:
        raise ValueError("no keySig in the plate")
    xs = [float(x) for x in re.findall(r'class="keyAccid"[^>]*>\s*<use[^>]*transform="translate\(([-\d.]+),', ks.group(0))]
    top = min(float(y) for y in re.findall(r'<path d="M[-\d.]+ ([-\d.]+) L', svg[:svg.index('class="keySig"')][-4000:]))
    marks = "".join(f'<text x="{x + 60:.0f}" y="{top - 430:.0f}" font-size="210" text-anchor="middle" '
                    f'font-family="inherit" fill="currentColor">{i}</text>' for i, x in enumerate(xs, start=1))
    return svg.replace(ks.group(0), ks.group(0) + marks, 1)


SCALE_GAPS = ["W", "W", "H", "W", "W", "W", "H"]

PLATES = [
    # sharp, still sharp (no sign), natural; a new bar starts plain; flat
    KPlate("p-accidentals", [
        {"l": {1: "d5q d#5q:id=a1 d#5q:hide,id=a2 dn5q:id=a3"}},
        {"l": {1: "d5h:id=a4 db5h:id=a5"}, "right": "end"},
    ], meter="4/4", sound=True, tk={"spacingLinear": 0.45, "spacingNonLinear": 0.7},
        labels={"a1": "sharp", "a2": ["", "still sharp"], "a3": "natural", "a4": ["", "a new bar starts plain"],
                "a5": "flat"}),
    # C major: the white keys fit the pattern; W/H under each step
    KPlate("p-scale-c", [
        {"l": {1: "c4q d4q e4q f4q"}, "right": "invis",
         "ev": [("dir", 1, 1.5, "W", "below"), ("dir", 1, 2.5, "W", "below"), ("dir", 1, 3.5, "H", "below"),
                ("dir", 1, 4.5, "W", "below")]},
        {"l": {1: "g4q a4q b4q c5q"}, "right": "invis",
         "ev": [("dir", 1, 1.5, "W", "below"), ("dir", 1, 2.5, "W", "below"), ("dir", 1, 3.5, "H", "below")]},
    ], meter="none", sound=True),
    # G major: written with the F sharp, then with the key signature
    KPlate("p-scale-g", [
        {"l": {1: "g4q a4q b4q c5q"}, "right": "invis",
         "ev": [("dir", 1, 1.5, "W", "below"), ("dir", 1, 2.5, "W", "below"), ("dir", 1, 3.5, "H", "below"),
                ("dir", 1, 4.5, "W", "below")]},
        {"l": {1: "d5q e5q f#5q:id=g1 g5q"}, "right": "dbl",
         "ev": [("dir", 1, 1.5, "W", "below"), ("dir", 1, 2.5, "W", "below"), ("dir", 1, 3.5, "H", "below"),
                ("dir", 1, 3, "the pattern needs F♯", "above")]},
        {"key": "1s", "l": {1: "g4q:id=g2 a4q b4q c5q"}, "right": "invis",
         "ev": [("dir", 1, 1, "the key signature says it once", "above")]},
        {"l": {1: "d5q e5q f#5q:hide g5q"}, "right": "end"},
    ], meter="none", sound=True),
    KPlate("p-sharps-order", [{"l": {1: "R", 2: "R"}, "right": "invis"}],
           staves=("G", "F"), brace=True, key="7s", meter="none", mei_fix=mrest_to_space,
           svg_fix=_svg_numbers_over_keysig, tk={"pageMarginTop": 120}),
    KPlate("p-flats-order", [{"l": {1: "R", 2: "R"}, "right": "invis"}],
           staves=("G", "F"), brace=True, key="7f", meter="none", mei_fix=mrest_to_space,
           svg_fix=_svg_numbers_over_keysig, tk={"pageMarginTop": 120}),
    # five signatures in a row, each with its two keys under it (empty bars; no cancelling naturals between them)
    KPlate("p-keysigs", [
        {"l": {1: "R"}, "right": "dbl", "ev": [("dir", 1, 1, "C major", "below"), ("dir", 1, 1, "A minor", "below")]},
        {"key": "1s", "l": {1: "R"}, "right": "dbl",
         "ev": [("dir", 1, 1, "G major", "below"), ("dir", 1, 1, "E minor", "below")]},
        {"key": "2s", "l": {1: "R"}, "right": "dbl",
         "ev": [("dir", 1, 1, "D major", "below"), ("dir", 1, 1, "B minor", "below")]},
        {"key": "1f", "l": {1: "R"}, "right": "dbl",
         "ev": [("dir", 1, 1, "F major", "below"), ("dir", 1, 1, "D minor", "below")]},
        {"key": "2f", "l": {1: "R"}, "right": "invis",
         "ev": [("dir", 1, 1, "B♭ major", "below"), ("dir", 1, 1, "G minor", "below")]},
    ], meter="none", mei_fix=chain(no_cancel, mrest_to_whole_space), tk={"spacingLinear": 0.5}),
    KPlate("p-major-minor", [
        {"l": {1: "c5q:id=mm1 e5q g5h"}, "ev": [("dir", 1, 1, "C major", "above")]},
        {"l": {1: "c5w"}, "right": "dbl"},
        {"l": {1: "a4q:id=mm2 c5q e5h"}, "ev": [("dir", 1, 1, "A minor: same signature, home A", "above")]},
        {"l": {1: "a4w"}, "right": "end"},
    ], meter="4/4", sound=True, text_em=0.5),   # room for the phone italic (course 2026-12-01)
    # intervals from C4, stacked, then one after the other
    KPlate("p-intervals", [
        {"l": {1: "[c4 d4]w:id=i2 [c4 e4]w:id=i3 [c4 f4]w:id=i4 [c4 g4]w:id=i5 [c4 a4]w:id=i6 [c4 b4]w:id=i7 "
                  "[c4 c5]w:id=i8"}, "right": "dbl"},
        {"l": {1: "c4q d4q c4q e4q c4q f4q c4q g4q c4q a4q c4q b4q c4q c5q"}, "right": "end"},
    ], meter="none", sound=True, tempo=132, tk={"spacingLinear": 0.2},   # tighter: 908 units wide at the default 0.25
        # names only: a second row ("line to space" ...) ran together at this width; the page text states the rule
        labels={"i2": "2nd", "i3": "3rd", "i4": "4th", "i5": "5th", "i6": "6th", "i7": "7th", "i8": "octave"}),
    KPlate("p-chord", [
        {"l": {1: "[c4 e4 g4]w:id=ch1"}, "ev": [("dir", 1, 1, "chord", "above")]},
        {"l": {1: "c4q:id=ch2 e4q g4q e4q"}, "right": "end", "ev": [("dir", 1, 1, "broken chord", "above")]},
    ], meter="4/4", sound=True),
]

"""Basics plates, group B (the rest): landmarks, ledger lines, middle C on the grand staff, octave numbers.
Also the two small hooks the rhythm plates use (plates.py is not edited): a plate may carry mei_post(mei) -> mei
(e.g. turn placeholder rests into invisible spaces) and info_post(info) (e.g. hold a fermata longer)."""
import re

import plates as _P
from plates import Plate

if not getattr(_P, "_post_hooks", False):
    _orig_build, _orig_render = _P.build_mei, _P.render

    def _build_mei(p):
        mei = _orig_build(p)
        f = getattr(p, "mei_post", None)
        return f(mei) if f else mei

    def _render(p, sound=True):
        r = _orig_render(p, sound)
        f = getattr(p, "info_post", None)
        if f and "notes" in r["info"]:
            f(r["info"])
        return r

    _P.build_mei, _P.render, _P._post_hooks = _build_mei, _render, True


def tildes(mei: str) -> str:
    """Labels are written with ~ for spaces (a layer is split on spaces); put the spaces back."""
    return re.sub(r"(<syl>|<dir[^>]*>)([^<]*)", lambda m: m.group(1) + m.group(2).replace("~", " "), mei)


def rests_to_space(mei: str) -> str:
    """Every <rest> becomes an invisible <space> of the same length (a staff left empty in a column)."""
    mei = re.sub(r"<rest ([^>]*?)/>", lambda m: "<space " + re.sub(r'xml:id="[^"]*"\s*', "", m.group(1)) + "/>", mei)
    return tildes(mei)


def compact(info, gap=300):
    """Tap plates: drop the silences the invisible padding leaves (any gap over `gap` ms shrinks to it) and the doubled
    middle C of a two-staff column (one sound per pitch and onset)."""
    seen, notes = set(), []
    for r in sorted(info["notes"], key=lambda r: (r[1], r[3])):
        if (r[1], r[3]) not in seen:
            seen.add((r[1], r[3]))
            notes.append(list(r))
    shift, end = 0, None
    for r in notes:
        if end is not None and r[1] - shift - end > gap:
            shift += r[1] - shift - end - gap
        r[1] -= shift
        r[2] -= shift
        end = max(end or 0, r[2])
    info["notes"] = notes
    info["duration_ms"] = max(r[2] for r in notes) + 300


class P(Plate):
    def __init__(self, *a, mei_post=None, info_post=None, **k):
        super().__init__(*a, **k)
        self.mei_post, self.info_post = mei_post, info_post


GS = dict(staves=("G", "F"), brace=True, meter="none")
INV = "invis"

PLATES = [
    # landmarks: one column per landmark (a bar with an invisible bar line), the other staff left empty
    P("p-landmarks", [   # each landmark is a note plus invisible whole-note spaces, so the long labels fit
        {"l": {1: "g4w:lyr=G:~the~treble~clef's~curl rw rw", 2: "rw rw rw"}, "right": INV},
        {"l": {1: "f5w:lyr=F:~top~line rw", 2: "rw rw"}, "right": INV},
        {"l": {1: "c4w:lyr=middle~C rw", 2: "c4w rw"}, "right": INV},
        {"l": {1: "rw rw rw", 2: "f3w:lyr=F:~between~the~bass~clef's~dots rw rw"}, "right": INV},
        {"l": {1: "rw rw", 2: "g2w:lyr=G:~bottom~line rw"}, "right": INV},
    ], sound=True, tempo=150, mei_post=rests_to_space, info_post=compact, **GS),
    # ledger lines: treble then bass on one line, a double bar and the bass clef between them
    P("p-ledger", [
        {"l": {1: "a5w:lyr=@ c6w:lyr=@ c4w:lyr=@ a3w:lyr=@"}, "right": "dbl"},
        {"l": {1: "c4w:lyr=@ e4w:lyr=@ e2w:lyr=@ c2w:lyr=@"}, "right": INV, "clef": {1: "F"}},
    ], meter="none", sound=True, tempo=150, info_post=compact),
    P("p-grand-c", [
        {"l": {1: "c4w:lyr=middle~C", 2: "rw"}},
        {"l": {1: "rw", 2: "c4w:lyr=the~same~key"}, "right": INV},
    ], mei_post=rests_to_space, text_em=0.56, tk_opts={"lyricTopMinMargin": 5}, **GS),   # room for the phone italic (course 2026-12-01); the label clear of the ledger-line C (design 2026-12-02)
    P("p-octave-nums", [
        {"l": {1: "rw", 2: "c2w:lyr=C2"}, "right": INV},
        {"l": {1: "rw", 2: "c3w:lyr=C3"}, "right": INV},
        {"l": {1: "rw", 2: "c4w:lyr=C4"}, "right": INV},
        {"l": {1: "c5w:lyr=C5", 2: "rw"}, "right": INV},
        {"l": {1: "c6w:lyr=C6", 2: "rw"}, "right": INV},
    ], sound=True, tempo=150, mei_post=rests_to_space, info_post=compact,
        tk_opts={"lyricTopMinMargin": 6}, **GS),
    # C2 hangs on two ledger lines below the bass staff: at the default margin its name touched the note (i18n-es 2026-12-01)
]

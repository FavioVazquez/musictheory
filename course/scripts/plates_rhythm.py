"""Basics plates, group C: rhythm (plates.md "C. Rhythm"; p-pickup is a crop, in plates_crops.py)."""
import itertools
import re

from plates_names import P, tildes

_pad = itertools.count(1)


def pad(dur="q", n=1):
    """Invisible padding (a note turned into a <space> by spaces()): widens a bar so a label fits."""
    return " ".join(f"b4{dur}:id=sp{next(_pad)}" for _ in range(n))


def spaces(mei: str) -> str:
    """Padding notes (ids sp<n>) become invisible spaces of the same length; ~ in labels becomes a space."""
    mei = re.sub(r'<note pname="b" oct="4" dur="(\w+)" xml:id="sp\d+"\s*/>', r'<space dur="\1"/>', mei)
    return tildes(mei)


def staff_labels(labels):
    """Text at the left of each staff (staffDef label), for the value tree's rows."""
    def post(mei):
        import plates as _p   # labels through plates.<lang>.json like every other plate label (course-review: ES rows were EN)
        for i, text in enumerate((_p.label(t) for t in labels), start=1):
            mei = re.sub(rf'<staffDef n="{i}" ([^>]*?)\s*/>', rf'<staffDef n="{i}" \1><label>{text}</label></staffDef>',
                         mei, count=1)
        return spaces(mei)
    return post


def merge_ties(info):
    """A tied pair sounds as one note: Verovio's timemap lists both halves; join a note to the next one of the same
    pitch that starts where it ends."""
    out = []
    for r in info["notes"]:
        prev = next((x for x in reversed(out) if x[3] == r[3] and abs(x[2] - r[1]) <= 2), None)
        if prev is not None and r[0] in info.get("_tied", ()):
            prev[2] = r[2]
        else:
            out.append(list(r))
    info["notes"] = out


def hold_last(factor):
    def post(info):
        last = max(info["notes"], key=lambda r: r[1])
        last[2] = round(last[1] + (last[2] - last[1]) * factor)
        info["duration_ms"] = max(r[2] for r in info["notes"]) + 300
    return post


def tie_pair(info):
    info["_tied"] = {"tieend"}
    merge_ties(info)
    info.pop("_tied")


PLATES = [
    P("p-note-parts", [
        {"l": {1: f"g4e {pad('e', 2)} ( b4e c5e )"}, "right": "invis",   # "head" a dir, italic like the others (design)
         "ev": [("dir", 1, 1, "stem~and~flag", "above"), ("dir", 1, 1, "head", "below"), ("dir", 1, 3, "beam", "below")]},
    ], meter="none", mei_post=spaces),
    P("p-value-tree", [
        {"l": {1: "b4w", 2: "b4h b4h", 3: "b4q b4q b4q b4q",
               4: "( b4e b4e ) ( b4e b4e ) ( b4e b4e ) ( b4e b4e )",
               5: "( b4s b4s b4s b4s ) ( b4s b4s b4s b4s ) ( b4s b4s b4s b4s ) ( b4s b4s b4s b4s )"},
         "right": "end"},
    ], staves=("G",) * 5, meter="4/4",
        mei_post=staff_labels(["whole: 4 beats", "half: 2", "quarter: 1", "eighth: ½", "sixteenth: ¼"])),
    P("p-rests", [
        {"l": {1: f"rw {pad('h')} rh {pad('h')} rq {pad('h')} re {pad('h')} rs {pad('h')}"}, "right": "invis",
         "ev": [("dir", 1, 1, "whole:~4~beats,~hangs", "below"), ("dir", 1, 7, "half:~2,~sits", "below"),
                ("dir", 1, 11, "quarter:~1", "below"), ("dir", 1, 14, "eighth:~½", "below"),
                ("dir", 1, 16.5, "sixteenth:~¼", "below")]},
    ], meter="none", mei_post=spaces, text_em=0.58),   # room for the phone italic (course 2026-12-01)
    P("p-dots", [
        {"l": {1: "g4h."}, "ev": [("dir", 1, 1, "3~beats", "below")]},
        {"l": {1: "g4q. g4e"}, "meter": "2/4", "ev": [("dir", 1, 1, "1½~+~½", "below")]},
        {"l": {1: "( g4e. g4s ) g4q"}, "right": "end", "ev": [("dir", 1, 1, "¾~+~¼~+~1", "below")]},
    ], meter="3/4", sound=True, tempo=60, mei_post=spaces),
    P("p-tie-slur", [
        {"l": {1: "g4h:tie g4h:id=tieend"}, "ev": [("dir", 1, 1, "tie:~one~note,~held", "below")]},
        {"l": {1: "g4h:id=s1 a4h:id=s2"}, "right": "end",
         "ev": [("slur", "s1", "s2"), ("dir", 1, 1, "slur:~two~notes,~joined", "below")]},
    ], meter="4/4", sound=True, mei_post=spaces, info_post=tie_pair),
    P("p-beams", [
        {"l": {1: "( c5e d5e ) ( e5e f5e ) ( g5e f5e ) ( e5e d5e )"}, "right": "dbl",
         "ev": [("dir", 1, 1, "4/4:~beams~show~the~four~beats", "below")]},
        {"l": {1: "( c5e d5e e5e ) ( f5e g5e a5e )"}, "meter": "6/8", "right": "end",
         "ev": [("dir", 1, 1, "6/8:~beams~show~the~two~beats", "below")]},
    ], meter="4/4", sound=True, mei_post=spaces, text_em=0.53,   # room for the phone italic (course 2026-12-01)
        dir_wrap=32),   # ES labels (40+ characters) on two lines, so each sits under its own bar (design)
    P("p-stems", [
        {"l": {1: "c4q d4q e4q f4q g4q a4q b4q c5q d5q e5q f5q g5q a5q"}, "right": "dbl",
         "ev": [("dir", 1, 7, "middle~line:~stems~turn~here", "above")]},
        {"l": {1: ["e5h d5q", "g4h."]}, "meter": "3/4", "right": "end",
         "ev": [("dir", 1, 1, "two~voices:~stems~show~who~plays~what", "below")]},
    ], meter="none", mei_post=spaces, text_em=0.53),   # phones draw the italic as a slanted regular face (course.css
    # loads Newsreader italic above 760 px only), wider: the long label ran 7 units past 624 at 390/320 (course 2026-12-01)
    P("p-timesigs-1", [
        {"l": {1: f"e4q e4q e4q e4q {pad('q', 2)}"}, "ev": [("dir", 1, 1, "4~quarter~beats", "below")]},
        {"l": {1: f"e4q e4q e4q e4q {pad('q', 1)}"}, "meter": "C", "ev": [("dir", 1, 1, "means~4/4", "below")]},
        {"l": {1: f"e4q e4q e4q {pad('q', 2)}"}, "meter": "3/4", "ev": [("dir", 1, 1, "3~quarter~beats", "below")]},
        {"l": {1: f"e4q e4q {pad('q', 2)}"}, "meter": "2/4", "right": "end", "ev": [("dir", 1, 1, "2~quarter~beats", "below")]},
    ], staves=("none",), lines={1: 1}, meter="4/4", mei_post=spaces),
    P("p-timesigs-2", [
        {"l": {1: f"e4h e4h {pad('q', 1)}"}, "ev": [("dir", 1, 1, "2~half~beats", "below")]},
        {"l": {1: f"e4h e4h {pad('q', 1)}"}, "meter": "C|", "ev": [("dir", 1, 1, "means~2/2", "below")]},
        {"l": {1: f"( e4e e4e e4e ) {pad('q', 2)}"}, "meter": "3/8",
         "ev": [("dir", 1, 1, "3~eighth~beats", "below")]},
        {"l": {1: f"( e4e e4e e4e ) ( e4e e4e e4e ) {pad('q', 2)}"}, "meter": "6/8", "right": "end",
         "ev": [("dir", 1, 1, "2~dotted-quarter~beats", "below")]},
    ], staves=("none",), lines={1: 1}, meter="2/2", mei_post=spaces),
]
_TS = PLATES[-2:]   # engraved one line each (no courtesy signature, no bar number), stacked into p-timesigs
del PLATES[-2:]


def _timesigs(lang):
    import plates as _p
    # each engraving's ids get their own letter first (a, b), or the two halves would share root and glyph ids
    parts = [_p.scope_ids(_p.render(q, False)["svg"], t) for q, t in zip(_TS, "ab")]
    boxes = [tuple(float(x) for x in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', sv).groups()) for sv in parts]
    w, h, y, body = max(b[0] for b in boxes), sum(b[1] for b in boxes), 0.0, ""
    for sv, (bw, bh) in zip(parts, boxes):
        inner = re.sub(r'^<svg ', f'<svg x="0" y="{y:.0f}" ', re.sub(r' data-plate="[^"]*" role="img"', '', sv), count=1)   # keeps the id its <style> targets
        body += inner
        y += bh
    return (f'<svg data-plate="p-timesigs" role="img" color="currentColor" width="{w:.0f}" height="{h:.0f}" '
            f'viewBox="0 0 {w:.0f} {h:.0f}" xmlns="http://www.w3.org/2000/svg">{body}</svg>')


from plates import Drawn  # noqa: E402

PLATES.append(Drawn("p-timesigs", _timesigs))
PLATES += [
    P("p-68", [
        {"l": {1: "( c5e d5e e5e ) f5q."},
         "ev": [("dir", 1, t, str(t), "below") for t in range(1, 7)]
         + [("dir", 1, 1, "ONE", "above"), ("dir", 1, 4, "TWO", "above")]},
        {"l": {1: "g5q e5e c5q."}, "right": "end"},
    ], meter="6/8", sound=True, tempo=90, mei_post=spaces),
    P("p-triplet", [
        {"l": {1: f"( c5e d5e ) ( e5e f5e ) {pad('q', 2)}"}, "ev": [("dir", 1, 1, "two~eighths~in~a~beat", "below")]},
        {"l": {1: f"3( ( g5e a5e g5e ) ) f5q {pad('q', 1)}"}, "right": "end", "ev": [("dir", 1, 1, "three~in~a~beat", "below")]},
    ], meter="2/4", sound=True, mei_post=spaces),
    P("p-fermata", [
        {"l": {1: "c5q d5q e5q"}},
        {"l": {1: "f5h.:ferm"}, "right": "end", "ev": [("dir", 1, 1, "hold~longer", "below")]},
    ], meter="3/4", sound=True, mei_post=spaces, info_post=hold_last(1.8)),
    P("p-count", [
        {"l": {1: "( g4s:lyr=1 g4s:lyr=e g4s:lyr=& g4s:lyr=a ) ( g4e:lyr=2 g4e:lyr=& ) g4q:lyr=3 g4q:lyr=4"},
         "right": "end"},
    ], meter="4/4", sound=True, tempo=60, mei_post=spaces),
]

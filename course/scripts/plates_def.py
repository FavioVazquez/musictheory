"""The basics page's plates, as plates.md describes them (reading lane). Rendered by plates.py; see its docstring for
the text form. Crops of existing engravings and the keyboard drawings live in plates_crops.py / plates_kbd.py."""
from plates import Plate

W = "w"


def names(clef, notes, dur="w"):
    """One measure per note, each named under it (lyr=@)."""
    return " ".join(f"{n}{dur}:lyr=@" for n in notes)



def centre_on_barline(*names):
    """svg_post: a dir label whose text is one of names is centred under its own measure's right bar line."""
    import re as _re
    from plates import label as _label

    wanted = {_label(n) for n in names}

    def fix(svg):
        starts = [m.start() for m in _re.finditer(r'<g data-id="[^"]+" data-class="measure"', svg)] + [len(svg)]
        out, last = [], 0
        for a, z in zip(starts, starts[1:]):
            chunk = svg[a:z]
            bar = _re.search(r'data-class="barLine"[^>]*>((?:<path d="M(\d+) [^"]*"[^>]*/>)+)</g>', chunk)
            if bar:
                xs = [int(x) for x in _re.findall(r'<path d="M(\d+) ', bar.group(1))]
                cx = round(sum(xs) / len(xs))
                for name in wanted:
                    chunk = _re.sub(r'<text x="\d+"( y="\d+" font-size="0px"><tspan[^>]*><tspan font-size="\d+px">'
                                    + _re.escape(name) + "</tspan>)",
                                    lambda m: f'<text x="{cx}" text-anchor="middle"' + m.group(1), chunk)
            out.append(svg[last:a] + chunk)
            last = z
        return "".join(out) + svg[last:]
    return fix

PLATES = [
    # ---- A. The page and the staff
    Plate("p-bars", [
        {"l": {1: "c5q d5q e5q f5q"}, "ev": [("dir", 1, 4.9, "bar line", "above")]},   # above: "barra de compás" and "doble barra" collided below (course 2026-12-01)
        {"l": {1: "g5h g5h"}, "right": "dbl", "ev": [("dir", 1, 2.9, "double bar line", "below")]},
        {"l": {1: "a5q g5q f5q e5q"}},
        {"l": {1: "c5w"}, "right": "end", "ev": [("dir", 1, 1.5, "final bar line", "below")]},
    ], meter="4/4", sound=True),
    Plate("p-steps-leaps", [
        {"l": {1: "c5q d5q e5q"}, "right": "invis", "ev": [("dir", 1, 1, "steps", "above")]},
        {"l": {1: "c5q e5q g5q"}, "right": "invis", "ev": [("dir", 1, 1, "leaps", "above")]},
    ], meter="none", sound=True, tempo=150),
    # ---- B. Note names
    Plate("p-treble-names", [{"l": {1: names("G", ["d4", "e4", "f4", "g4", "a4", "b4", "c5", "d5", "e5", "f5", "g5"])},
                              "right": "invis"}], meter="none", sound=True, tempo=150),
    Plate("p-bass-names", [{"l": {1: names("F", ["f2", "g2", "a2", "b2", "c3", "d3", "e3", "f3", "g3", "a3", "b3"])},
                            "right": "invis"}], staves=("F",), meter="none", sound=True, tempo=150),
    Plate("p-treble-lines", [{"l": {1: names("G", ["e4", "g4", "b4", "d5", "f5"])}, "right": "invis"}],
          meter="none", sound=True, tempo=150),
    Plate("p-treble-spaces", [{"l": {1: names("G", ["f4", "a4", "c5", "e5"])}, "right": "invis"}],
          meter="none", sound=True, tempo=150),
    Plate("p-bass-lines", [{"l": {1: names("F", ["g2", "b2", "d3", "f3", "a3"])}, "right": "invis"}],
          staves=("F",), meter="none", sound=True, tempo=150),
    Plate("p-bass-spaces", [{"l": {1: names("F", ["a2", "c3", "e3", "g3"])}, "right": "invis"}],
          staves=("F",), meter="none", sound=True, tempo=150),
]

for _p in PLATES:
    if _p.id == "p-bars":   # studio: "bar line" and "double bar line" centred on the lines they name
        _p.svg_post = centre_on_barline("bar line", "double bar line")

# the other groups, each in its own file (one writer per file)
import importlib  # noqa: E402

for _mod in ("plates_names", "plates_rhythm", "plates_keys", "plates_marks", "plates_crops", "plates_drawn",
             "plates_lesson0"):   # Reading Lesson 0 (studio, director 2026-12-01)
    try:
        PLATES += importlib.import_module(_mod).PLATES
    except ModuleNotFoundError as e:
        if e.name != _mod:
            raise
_ids = [p.id for p in PLATES]
assert len(_ids) == len(set(_ids)), "duplicate plate id"

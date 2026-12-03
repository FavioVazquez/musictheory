"""Reading Lesson 0 plates, a first look at a score (plates.md "H. Lesson 0"; director 2026-12-01, from owner feedback):
the pulse with its tap ticks, the staff as a graph (up = higher, right = later), and a note on a line and in a space.
Same pipeline and look as the basics plates (Verovio with studio's options, scale 40; the drawn staff as p-staff)."""
import re

from plates import Drawn, label
from plates_drawn import FONT, LINE_W, SP, svg_wrap
from plates_names import P, tildes

# ---- p-pulse: the ticks are drawn where Verovio set a placeholder lyric line (verse 2), so each tick sits under its
# own note's head and the engraving keeps the room below the staff; verse 1 carries "ONE" (over the heavy ticks),
# verse 3 "beat" (under the first tick).
TICKS = {"tick": (130, 22), "TICK": (200, 44)}   # placeholder syllable -> (height, width) in the engraving's units
# (a staff space is 180): an ordinary tick, and the taller, heavier one under each ONE


def _pulse_bar(bar):
    return " ".join(f"c5q:id=pu{bar}{beat}" for beat in range(1, 5))


def _verses(mei: str) -> str:
    """Three lyric lines under p-pulse's notes: verse 1 "ONE" on each first beat, verse 2 a placeholder for the tick
    (heavy on ONE), verse 3 "beat" under the first note only."""
    import plates as _p   # labels through plates.<lang>.json like every other plate label

    def verses(m):
        bar, beat = int(m.group(2)[0]), int(m.group(2)[1])
        lines = [_p.label("ONE") if beat == 1 else "", "TICK" if beat == 1 else "tick",
                 _p.label("beat") if (bar, beat) == (1, 1) else ""]
        body = "".join(f'<verse n="{n}"><syl>{t}</syl></verse>' for n, t in enumerate(lines, start=1) if t)
        return m.group(1) + ">" + body + "</note>"
    return tildes(re.sub(r'(<note [^>]*xml:id="pu(\d\d)")\s*/>', verses, mei))


HEAD_HALF = 106   # half a black notehead (Leipzig noteheadBlack, 1.18 staff spaces) in the engraving's units


def _ticks(svg: str) -> str:
    """Each verse-2 placeholder becomes a drawn tick under the middle of its own note's head, and that note's "ONE"
    and "beat" are centred on the same line (Verovio sets a syllable from the head's left edge)."""
    starts = [m.start() for m in re.finditer(r'<g data-id="[^"]+" data-class="note"', svg)] + [len(svg)]
    out, last = [], 0
    for a, z in zip(starts, starts[1:]):
        chunk = svg[a:z]
        head = re.search(r'class="notehead"><use [^>]*transform="translate\((\d+), ', chunk)
        if head:
            cx = int(head.group(1)) + HEAD_HALF

            def tick(t, cx=cx):
                y = int(t.group(1))
                h, w = TICKS[t.group(2)]
                return (f'<rect x="{cx - w // 2}" y="{y - 95 - h // 2}" width="{w}" height="{h}" rx="{w // 3}" '
                        f'style="fill:currentColor;stroke:none"/>')
            chunk = re.sub(r'<text x="\d+" y="(\d+)"[^>]*>(?:<tspan[^>]*>)+(tick|TICK)(?:</tspan>)+</text>', tick, chunk)
            chunk = re.sub(r'(data-class="syl" class="syl"><text) x="\d+"', rf'\1 x="{cx}" text-anchor="middle"', chunk)
        out.append(svg[last:a] + chunk)
        last = z
    return "".join(out) + svg[last:]


# ---- p-staff-graph: p-staff (plates_drawn.staff) with the two directions a score is read in
def staff_graph(lang):
    x0, x1, top = 70, 250, 26
    bottom = top + 4 * SP * 1.6
    out = []
    for i in range(5):            # line 5 at the top
        y = top + i * SP * 1.6
        out.append(f'<line x1="{x0}" x2="{x1}" y1="{y:.1f}" y2="{y:.1f}" stroke="currentColor" stroke-width="{LINE_W}"/>')
        out.append(f'<text x="{x0 - 8}" y="{y + 3.5:.1f}" text-anchor="end" font-size="10.5" {FONT} '
                   f'fill="currentColor">{label("line")} {5 - i}</text>')
    sw = 0
    for i in range(4):            # space 4 at the top
        y = top + (i + 0.5) * SP * 1.6
        txt = f"{label('space')} {4 - i}"
        sw = max(sw, len(txt))
        out.append(f'<text x="{x1 + 8}" y="{y + 3.5:.1f}" font-size="10.5" {FONT} font-style="italic" '
                   f'fill="currentColor">{txt}</text>')
    # "higher": an arrow up, right of the space labels, its word above its tip
    ax = x1 + 8 + round(sw * 10.5 * 0.5) + 14
    out.append(f'<path d="M{ax} {bottom:.1f} L{ax} {top - 4}" stroke="currentColor" stroke-width="1.2" fill="none"/>'
               f'<path d="M{ax - 4} {top + 3} L{ax} {top - 5} L{ax + 4} {top + 3}" stroke="currentColor" '
               f'stroke-width="1.2" fill="none" stroke-linejoin="round"/>')
    hi = label("higher")
    out.append(f'<text x="{ax}" y="{top - 11}" text-anchor="middle" font-size="10.5" {FONT} font-style="italic" '
               f'fill="currentColor">{hi}</text>')
    # "later": an arrow along the bottom, left to right under the staff, its word after its tip
    by = bottom + 16
    out.append(f'<path d="M{x0} {by:.1f} L{x1 + 2} {by:.1f}" stroke="currentColor" stroke-width="1.2" fill="none"/>'
               f'<path d="M{x1 - 6} {by - 4:.1f} L{x1 + 2} {by:.1f} L{x1 - 6} {by + 4:.1f}" stroke="currentColor" '
               f'stroke-width="1.2" fill="none" stroke-linejoin="round"/>')
    lt = label("later")
    out.append(f'<text x="{x1 + 8}" y="{by + 3.5:.1f}" font-size="10.5" {FONT} font-style="italic" '
               f'fill="currentColor">{lt}</text>')
    w = max(ax + round(len(hi) * 10.5 * 0.3) + 14, x1 + 8 + round(len(lt) * 10.5 * 0.5) + 14)
    h = round(by + 16)
    title = label("A staff read like a graph: up is higher, right is later")
    return svg_wrap("p-staff-graph", w, h, "".join(out), title)


PLATES = [
    P("p-pulse", [
        {"l": {1: _pulse_bar(1)}},
        {"l": {1: _pulse_bar(2)}, "right": "end"},
    ], meter="4/4", sound=True, tempo=72, mei_post=_verses),
    Drawn("p-staff-graph", staff_graph),
    P("p-line-space", [
        {"l": {1: "e4w:lyr=on~a~line f4w:lyr=in~a~space"}, "right": "invis"},
    ], meter="none", sound=True, tempo=72, mei_post=tildes, tk_opts={"spacingLinear": 0.33}),   # the two labels apart (design 2026-12-02)
]
PLATES[0].svg_post = _ticks

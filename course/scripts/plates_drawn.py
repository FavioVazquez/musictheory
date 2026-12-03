"""Plates drawn directly (no engraving): the bare staff with its lines and spaces numbered, and two keyboard strips.
Units match the engraved plates (viewBox units = CSS px at the lesson scores' size; a staff space is 9 units, as
Verovio draws it at scale 40). Stroke and fill use currentColor, so light and dark themes both work."""
import plates
from plates import Drawn, label

SP = 9            # staff space
LINE_W = 0.9      # staff line thickness at this size (Verovio's staffLineWidth 0.15 sp ~ 1.35; slightly lighter here)
FONT = 'font-family="inherit"'   # the page's font (studio's style look)


def svg_wrap(pid, w, h, body, title):
    return (f'<svg data-plate="{pid}" role="img" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'xmlns="http://www.w3.org/2000/svg" color="currentColor"><title>{title}</title>'
            f'<g style="color:var(--score-ink, currentColor)">{body}</g></svg>')   # ink on paper, as the scores (studio)


def staff(lang):
    w, h, x0, x1, top = 330, 86, 70, 250, 20
    out = []
    for i in range(5):            # line 5 at the top
        y = top + i * SP * 1.6
        out.append(f'<line x1="{x0}" x2="{x1}" y1="{y:.1f}" y2="{y:.1f}" stroke="currentColor" stroke-width="{LINE_W}"/>')
        out.append(f'<text x="{x0 - 8}" y="{y + 3.5:.1f}" text-anchor="end" font-size="10.5" {FONT} '
                   f'fill="currentColor">{label("line")} {5 - i}</text>')
    for i in range(4):            # space 4 at the top
        y = top + (i + 0.5) * SP * 1.6
        out.append(f'<text x="{x1 + 8}" y="{y + 3.5:.1f}" font-size="10.5" {FONT} font-style="italic" '
                   f'fill="currentColor">{label("space")} {4 - i}</text>')
    title = label("A staff: five lines, four spaces, counted from the bottom")
    return svg_wrap("p-staff", w, h, "".join(out), title)


WHITE = "CDEFGAB"
SOLF = {"C": "do", "D": "re", "E": "mi", "F": "fa", "G": "sol", "A": "la", "B": "si"}
BLACK_AFTER = {"C", "D", "F", "G", "A"}


def keyboard(pid, first, n_white, lang, marks=(), arcs=(), middle_c=None, names=True):
    """first: index into WHITE of the first white key; arcs: (key_a, key_b, text) with keys as ("w", i) or ("b", i)
    (white key i, or the black key right of white key i); marks: white-key indices to label."""
    kw, kh, bw, bh, x0, y0 = 22, 76, 13, 46, 10, 34
    w, h = x0 * 2 + kw * n_white, y0 + kh + 26
    out = []
    centers = {}
    for i in range(n_white):
        x = x0 + i * kw
        out.append(f'<rect x="{x}" y="{y0}" width="{kw}" height="{kh}" fill="none" '
                   f'stroke="currentColor" stroke-width="1"/>')   # white keys: the paper shows through
        name = WHITE[(first + i) % 7]
        centers[("w", i)] = (x + kw / 2, y0 + kh - 8)
        if names:
            txt = SOLF[name] if lang == "es" else name
            out.append(f'<text x="{x + kw / 2}" y="{y0 + kh - 6}" text-anchor="middle" font-size="9.5" {FONT} '
                       f'fill="currentColor">{txt}</text>')
    for i in range(n_white - 1):
        name = WHITE[(first + i) % 7]
        if name in BLACK_AFTER:
            x = x0 + (i + 1) * kw - bw / 2
            out.append(f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" style="fill:var(--score-ink, currentColor)"/>')
            centers[("b", i)] = (x + bw / 2, y0 + 8)
    if middle_c is not None:
        cx = x0 + middle_c * kw + kw / 2
        out.append(f'<path d="M{cx} {y0 + kh + 2} L{cx} {y0 + kh + 8}" stroke="currentColor" stroke-width="1"/>'
                   f'<text x="{x0 + middle_c * kw}" y="{y0 + kh + 19}" font-size="10" {FONT} font-style="italic" '
                   f'fill="currentColor">{label("middle C")}</text>')
    for a, b, text in arcs:
        (xa, _), (xb, _) = centers[a], centers[b]
        top = y0 - 4
        mid = (xa + xb) / 2
        out.append(f'<path d="M{xa:.1f} {top} Q{mid:.1f} {top - 18} {xb:.1f} {top}" fill="none" stroke="currentColor" '
                   f'stroke-width="1"/>')
        out.append(f'<text x="{mid:.1f}" y="{top - 13}" text-anchor="middle" font-size="9" {FONT} font-style="italic" '
                   f'fill="currentColor">{label(text)}</text>')
    return w, h, "".join(out)


def kbd_names(lang):
    w, h, body = keyboard("p-keyboard", 0, 10, lang, middle_c=0)   # C4 .. E5
    return svg_wrap("p-keyboard", w, h, body, label("Piano keys from middle C, with their names"))


def kbd_steps(lang):
    # C4 .. C5: white keys 0..7 (C D E F G A B C); ("b", 1) is the black key right of D, D#. The lesson's own steps
    # (lesson 4: E to D#, a half step; D to E, a whole step) plus B to C, a half step between white keys (course-review d684816)
    arcs = [(("b", 1), ("w", 2), "half step"), (("w", 6), ("w", 7), "half step")]
    w, h, body = keyboard("p-steps-kbd", 0, 8, lang, arcs=arcs)
    # the whole step D-E, drawn below the keys so it does not cross the half-step arcs
    x0, kw, y0, kh = 10, 22, 34, 76
    xa, xb, y = x0 + kw * 1.5, x0 + kw * 2.5, y0 + kh + 4
    body += (f'<path d="M{xa} {y} Q{(xa + xb) / 2} {y + 16} {xb} {y}" fill="none" stroke="currentColor" stroke-width="1"/>'
             f'<text x="{(xa + xb) / 2 + 26}" y="{y + 14}" font-size="9" {FONT} font-style="italic" '
             f'fill="currentColor">{label("whole step")}</text>')
    return svg_wrap("p-steps-kbd", w, h + 4, body, label("Half steps and a whole step on the keyboard"))


PLATES = [Drawn("p-staff", staff), Drawn("p-keyboard", kbd_names), Drawn("p-steps-kbd", kbd_steps)]

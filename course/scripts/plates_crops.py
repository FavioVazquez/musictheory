"""Crop plates for the basics page: bars cut from engravings the lessons already use, engraved again with Verovio
(the studio's options, read-only use of studio code), so ids and stems are Verovio's own and not cut out of an SVG.

Sources (studio's engraving inputs and the course's K. 525 render input):
  STUDIO/out/reading/_work/{k265-theme,waltz-op64-2,fur-elise,sym5-opening}.musicxml
  K525_LY (default course/work/classical-style/src-unfold/ekn-mvt1.ly, the course lane's joined Mutopia 900 file)
Bar numbers are the lessons' (each MEASURE.md): Für Elise and the waltz count their pickup as bar 0, so Verovio's
measureRange (a 1-based position) is bar + 1 for them.
"""
from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import plates
from plates import Drawn, finish_svg, label, scope_ids, toolkit

MEI = "{http://www.music-encoding.org/ns/mei}"
XID = "{http://www.w3.org/XML/1998/namespace}id"
ET.register_namespace("", MEI[1:-1])
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")


def work(name: str) -> Path:
    return plates.STUDIO / "out" / "reading" / "_work" / name


def k525_xml() -> str:
    from studio.load import load_path   # read-only use: studio's LilyPond reader
    ly = Path(os.environ.get("K525_LY", plates.ROOT / "course/work/classical-style/src-unfold/ekn-mvt1.ly"))
    return load_path(ly).data


def to_mei(xml: str) -> ET.Element:
    tk = toolkit(None)
    if not tk.loadData(xml):
        raise ValueError("Verovio could not load the source")
    return ET.fromstring(tk.getMEI().encode("utf-8"))


def keep_staves(root: ET.Element, keep: set[int]) -> ET.Element:
    from studio.engrave import _trim_staves   # read-only use
    root = ET.fromstring(_trim_staves(ET.tostring(root, encoding="unicode"), keep).encode("utf-8"))
    if len(keep) == 1:   # one staff left: no brace (a part's grpSym would draw half a brace at the left edge)
        for parent in list(root.iter()):
            for ch in list(parent):
                if ch.tag == MEI + "grpSym":
                    parent.remove(ch)
        for g in root.iter(MEI + "staffGrp"):
            g.attrib.pop("symbol", None)
    return root


def drop(root, *tags):
    """Remove control events that would only clutter a plate (e.g. pedal marks)."""
    for parent in list(root.iter()):
        for ch in list(parent):
            if ch.tag in {MEI + t for t in tags}:
                parent.remove(ch)
    return root


def measure(root, n: str):
    return next(m for m in root.iter(MEI + "measure") if m.get("n") == str(n))


def first_note(meas, staff: int, pred=lambda n: True):
    st = next(s for s in meas.iter(MEI + "staff") if s.get("n") == str(staff))
    return next(n for n in st.iter(MEI + "note") if pred(n))


def add_dir(meas, staff: int, text: str, place: str, startid: str | None = None, tstamp: str | None = None):
    d = ET.SubElement(meas, MEI + "dir", {"staff": str(staff), "place": place})
    if startid:
        d.set("startid", "#" + startid)
    else:
        d.set("tstamp", tstamp or "1")
    d.text = label(text)
    return d


def engrave(root: ET.Element, rng: str, **opts) -> str:
    tk = toolkit(opts.pop("pageWidth", None))
    # to_mei() already gave the source ids from seed 1; the ids this run makes for what it adds (dirs, tempo, accid,
    # bar lines) would restart that sequence and collide (course-review: 15 repeated ids in five crops), so seed 2
    tk.setOptions({"xmlIdSeed": 2})
    if opts:
        tk.setOptions(opts)
    if not tk.loadData(ET.tostring(root, encoding="unicode")):
        raise ValueError("Verovio could not load the edited MEI")
    tk.select({"measureRange": rng})
    tk.redoLayout()
    if tk.getPageCount() != 1:
        raise ValueError(f"{tk.getPageCount()} pages")
    return tk.renderToSVG(1)


def inner(svg: str):
    """(root viewBox w, h), (definition-scale viewBox w, h), page-margin translate (x, y)."""
    vb = [float(x) for x in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups()]
    ivb = [float(x) for x in re.search(r'class="definition-scale"[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups()]
    tr = [float(x) for x in re.search(r'class="page-margin" transform="translate\(([\d.-]+), ([\d.-]+)\)"', svg).groups()]
    return vb, ivb, tr


def add_overlay(svg: str, elements: str, grow_top: float = 0, grow_bottom: float = 0, grow_left: float = 0) -> str:
    """Draw extra elements (internal page-margin coordinates) and grow the drawing so they are not clipped."""
    (w, h), (iw, ih), _ = inner(svg)
    k = iw / w
    nw, nh = w + grow_left / k, h + (grow_top + grow_bottom) / k
    niw, nih = iw + grow_left, ih + grow_top + grow_bottom
    svg = re.sub(r'(<svg [^>]*?)viewBox="0 0 [\d.]+ [\d.]+"', rf'\1viewBox="0 0 {nw:.0f} {nh:.0f}"', svg, count=1)
    svg = re.sub(r'(class="definition-scale"[^>]*?)viewBox="0 0 [\d.]+ [\d.]+"',
                 rf'\1viewBox="{-grow_left:.0f} {-grow_top:.0f} {niw:.0f} {nih:.0f}"', svg, count=1)
    i = svg.index('class="page-margin"')
    j = svg.index(">", i) + 1
    return svg[:j] + elements + svg[j:]


def text_el(x, y, s, size=330, anchor="start", italic=True):
    st = ' font-style="italic"' if italic else ""
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" text-anchor="{anchor}" fill="currentColor"{st}>{s}</text>'


def line_el(x1, y1, x2, y2, w=18, arrow=False, dash=False):
    d = ' stroke-dasharray="60 50"' if dash else ""
    out = f'<path d="M{x1:.0f} {y1:.0f} L{x2:.0f} {y2:.0f}" stroke="currentColor" stroke-width="{w}" fill="none"{d}/>'
    if arrow:   # a small filled head at (x2, y2), pointing along the line
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        L, Wd = 140, 70
        p1 = (x2 - L * math.cos(a) + Wd * math.sin(a), y2 - L * math.sin(a) - Wd * math.cos(a))
        p2 = (x2 - L * math.cos(a) - Wd * math.sin(a), y2 - L * math.sin(a) + Wd * math.cos(a))
        out += f'<path d="M{x2:.0f} {y2:.0f} L{p1[0]:.0f} {p1[1]:.0f} L{p2[0]:.0f} {p2[1]:.0f} Z" fill="currentColor"/>'
    return out


def glyph_xy(svg: str, cls: str):
    """(x, y) of the first <use> of every element of class cls, in page-margin coordinates."""
    out = []
    for m in re.finditer(rf'class="{cls}"[^>]*>(.*?)</g>', svg, re.S):
        t = re.search(r'translate\(([\d.-]+),\s*([\d.-]+)\)', m.group(1))
        if t:
            out.append((float(t.group(1)), float(t.group(2))))
    return out


def text_xy(svg: str, s: str):
    """(x, y) of the text s: the last x=/y= pair written before it (Verovio puts them on <text> or a <tspan>)."""
    i = svg.index(">" + s)
    xs = list(re.finditer(r' x="([\d.-]+)" y="([\d.-]+)"', svg[:i]))
    m = xs[-1]
    return float(m.group(1)), float(m.group(2)), s


def staff_lines(svg: str):
    """y of the top and bottom line of each staff, in drawing order (system by system)."""
    out = []
    for m in re.finditer(r'class="staff"[^>]*>((?:<path d="M[\d.-]+ [\d.-]+ L[\d.-]+ [\d.-]+"[^>]*/>){5})', svg):
        ys = [float(y) for y in re.findall(r'<path d="M[\d.-]+ ([\d.-]+) L', m.group(1))]
        xs = [float(x) for x in re.findall(r'<path d="M([\d.-]+) ', m.group(1))]
        xe = [float(x) for x in re.findall(r'L([\d.-]+) ', m.group(1))]
        out.append({"top": min(ys), "bottom": max(ys), "x0": min(xs), "x1": max(xe)})
    return out


def system_boxes(svg: str):
    """Per system: (x0, x1, top, bottom) from its staves."""
    boxes = []
    for part in re.split(r'data-class="system"', svg)[1:]:
        ls = staff_lines(part)
        if ls:
            boxes.append((min(l["x0"] for l in ls), max(l["x1"] for l in ls), min(l["top"] for l in ls),
                          max(l["bottom"] for l in ls)))
    return boxes


# ---------------------------------------------------------------- the plates

def p_system(lang):
    """K. 265 theme as engraved for lesson 1 (studio: pageWidth 2200, 12 bars a line, two lines), with the reading
    path drawn in: along line 1, back to the start of line 2."""
    root = to_mei(work("k265-theme.musicxml").read_text())
    svg = engrave(root, "1-24", pageWidth=2200, breaks="auto", adjustPageWidth=False, pageMarginLeft=60,
                  pageMarginRight=60, spacingSystem=14)
    boxes = system_boxes(svg)
    assert len(boxes) == 2, f"p-system: {len(boxes)} lines, want 2 (as in lesson 1)"
    (a0, a1, at, ab), (b0, b1, bt, bb) = boxes
    y1 = at - 420
    over = line_el(a0 + 200, y1, a1 - 60, y1, w=30, arrow=True)
    gap = (ab + bt) / 2
    over += line_el(a1 - 60, ab + 120, b0 + 260, bt - 160, w=24, arrow=True, dash=True)
    over += text_el(a0 + 200, y1 - 120, label("read along the line"), 360)
    over += text_el(a0 + 200, ab + 420, label("then back to the start of the next line"), 360)
    return finish_svg(add_overlay(svg, over, grow_top=700), "p-system")


def p_top_of_page(lang):
    """The waltz's first line (bars 0-6, as on lesson 7's first line), with a page head drawn above it and labels.
    The head (title and composer) is drawn here: the engraving the lesson uses has none."""
    root = drop(to_mei(work("waltz-op64-2.musicxml").read_text()), "pedal", "pgHead")
    svg = engrave(root, "1-7", pageWidth=2200, breaks="none", adjustPageWidth=False, pageMarginLeft=90)
    ls = staff_lines(svg)
    clef = glyph_xy(svg, "clef")[0]
    keys = glyph_xy(svg, "keySig")
    meter = glyph_xy(svg, "meterSig")[0]
    top, bottom = ls[0]["top"], ls[-1]["bottom"]
    x0, x1 = ls[0]["x0"], max(l["x1"] for l in ls)
    tempo = text_xy(svg, "Tempo giusto")
    over = ""
    # the head: title centred, composer at the right, 1000 and 600 units above the tempo word
    ty, cy = tempo[1] - 1250, tempo[1] - 700
    title, comp = "Valse, Op. 64 No. 2", "F. Chopin"
    over += text_el((x0 + x1) / 2, ty, title, 520, "middle", italic=False)
    over += text_el(x1, cy, comp, 380, "end", italic=False)
    tw = len(title) * 0.5 * 520
    over += text_el((x0 + x1) / 2 - tw / 2 - 150, ty, label("title") + " →", 330, "end")
    cw = len(comp) * 0.5 * 380
    over += text_el(x1 - cw - 150, cy, label("composer") + " →", 330, "end")
    over += text_el(tempo[0] + 13 * 0.55 * 300 + 200, tempo[1], "← " + label("tempo word"), 330)
    # signs: three labels under the lower staff, stepped, with leader lines up to each sign
    kx = keys[0][0] if keys else clef[0] + 600
    # the rightmost sign gets the top row, so no leader line crosses another label
    for i, (x, s) in enumerate([(meter[0] + 120, label("time signature")), (kx + 200, label("key signature")),
                                (clef[0] + 150, label("clef"))]):
        y = bottom + 950 + i * 420   # below the low ledger-line notes of bars 1-2
        over += line_el(x, bottom + 120, x, y - 300, w=14)
        over += text_el(x - 60, y, s, 330)
    return finish_svg(add_overlay(svg, over, grow_top=1500, grow_bottom=1900), "p-top-of-page")


def p_clef_change(lang):
    """Waltz bars 12-14, lower staff alone: a small treble clef inside bar 13, the bass clef back in bar 14."""
    root = drop(keep_staves(to_mei(work("waltz-op64-2.musicxml").read_text()), {2}), "pedal")
    m13, m14 = measure(root, 13), measure(root, 14)
    # the first notes after each change (the chord on beat 2 of bar 13; bar 14's first note)
    n13 = [n for n in m13.iter(MEI + "note")]
    after = next(n for n in n13 if int(n.get("oct")) >= 4)          # the chord B3 D♯4 G♯4 B4: first written in the treble clef
    add_dir(m13, 2, "treble clef", "above", startid=after.get(XID))
    add_dir(m14, 2, "bass clef again", "below", startid=next(m14.iter(MEI + "note")).get(XID))
    return finish_svg(engrave(root, "13-15"), "p-clef-change")


def p_8va(lang):
    """Waltz bars 47-48, upper staff: the climb under its 8va bracket."""
    root = keep_staves(to_mei(work("waltz-op64-2.musicxml").read_text()), {1})
    m47 = measure(root, 47)
    add_dir(m47, 1, "8 (or 8va): play an octave higher than written", "below", startid=next(m47.iter(MEI + "note")).get(XID))
    return finish_svg(engrave(root, "48-49"), "p-8va")


def side_by_side(svgs: list[str], gap: float = 40, pad_right: float = 0) -> str:
    """Several Verovio drawings next to each other in one SVG (root units); pad_right adds room after the last one
    (fit_text does not size side-by-side drawings, so a label at the right end gets its room here)."""
    parts, x, hmax = [], 0.0, 0.0
    for s in svgs:
        w, h = [float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups()]
        body = s[s.index("<svg"):]
        body = re.sub(r"^<svg ", f'<svg x="{x:.0f}" y="0" width="{w:.0f}" height="{h:.0f}" ', body, count=1)
        parts.append(body)
        x += w + gap
        hmax = max(hmax, h)
    w = x - gap + pad_right
    out = (f'<svg viewBox="0 0 {w:.0f} {hmax:.0f}" version="1.1" xmlns="http://www.w3.org/2000/svg" '
           f'overflow="visible">' + "".join(parts) + "</svg>")
    return out.replace('color="black"', 'color="currentColor"')   # finish_svg sets the root's own color


def p_double(lang):
    """Waltz bar 2 (F double sharp, upper staff) and bar 79 (B double flat, upper staff), each labelled."""
    src = work("waltz-op64-2.musicxml").read_text()
    out = []
    for part, (bar, acc, text) in zip("ab", ((2, "x", "F double sharp: played as G"), (79, "ff", "B double flat: played as A"))):
        root = keep_staves(to_mei(src), {1})
        m = measure(root, bar)
        n = next(x for x in m.iter(MEI + "note") if (x.get("accid") or "") == acc or any(
            (a.get("accid") or "") == acc for a in x.iter(MEI + "accid")))
        add_dir(m, 1, text, "below", startid=n.get(XID))
        out.append(scope_ids(engrave(root, f"{bar + 1}-{bar + 1}"), part))   # own ids per half (a, b)
    # 16 units after the second label: phones draw the italic as a slanted regular face, wider (course 2026-12-01: ES +2)
    return finish_svg(side_by_side(out, pad_right=16), "p-double")


def p_pickup(lang):
    """Für Elise bars 0-2: the two-note pickup, then the first ONE."""
    root = to_mei(work("fur-elise.musicxml").read_text())
    m0, m1 = measure(root, 0), measure(root, 1)
    d = add_dir(m0, 1, "", "above", startid=first_note(m0, 1).get(XID))   # right-aligned: it ends where the pickup starts
    ET.SubElement(d, MEI + "rend", {"halign": "right"}).text = label("pickup")
    add_dir(m1, 1, "ONE", "above", startid=first_note(m1, 1).get(XID))
    return finish_svg(engrave(root, "1-3", pageMarginLeft=90), "p-pickup")   # room for the brace


def p_repeat(lang):
    """Für Elise bars 7-10: bar 8 under bracket 1 ends with the repeat sign; bar 9 under bracket 2; bar 10 opens with
    the next repeat sign."""
    root = to_mei(work("fur-elise.musicxml").read_text())
    m8, m9 = measure(root, 8), measure(root, 9)
    add_dir(m8, 2, "1: first time", "below", startid=first_note(m8, 2).get(XID))
    add_dir(m9, 2, "2: second time", "below", startid=first_note(m9, 2).get(XID))
    return finish_svg(engrave(root, "8-11", pageMarginLeft=90), "p-repeat")


SYM5_NAMES = ["Flutes", "Oboes", "Clarinets in B♭", "Bassoons", "Horns in E♭", "Trumpets in C", "Timpani",
              "Violin 1", "Violin 2", "Viola", "Cello", "Double bass"]


def set_label(root, n: int, text: str):
    sd = next(s for s in root.iter(MEI + "staffDef") if s.get("n") == str(n))
    for old in sd.findall(MEI + "label"):
        sd.remove(old)
    lab = ET.Element(MEI + "label")
    lab.text = text
    sd.insert(0, lab)
    for old in sd.findall(MEI + "labelAbbr"):
        sd.remove(old)


def p_full_score(lang):
    """Beethoven, Symphony No. 5, bars 1-5: twelve staves, named as lesson 3 names them."""
    root = to_mei(work("sym5-opening.musicxml").read_text())
    for grp in root.iter(MEI + "staffGrp"):      # part names live on the parts' staffGrp/label in MusicXML imports
        for old in grp.findall(MEI + "label") + grp.findall(MEI + "labelAbbr"):
            grp.remove(old)
    for i, name in enumerate(SYM5_NAMES, start=1):
        set_label(root, i, label(name))
    return finish_svg(engrave(root, "1-5"), "p-full-score")


def p_part(lang):
    """K. 525, first violin, bars 1-4, alone: what the first violinist reads."""
    root = keep_staves(to_mei(k525_xml()), {1})
    for grp in root.iter(MEI + "staffGrp"):
        for old in grp.findall(MEI + "label") + grp.findall(MEI + "labelAbbr"):
            grp.remove(old)
    set_label(root, 1, label("Violin 1"))
    m1 = measure(root, 1)
    t = ET.SubElement(m1, MEI + "tempo", {"staff": "1", "tstamp": "1", "place": "above"})
    t.text = "Allegro"
    return finish_svg(engrave(root, "1-4"), "p-part")


PLATES = [Drawn("p-system", p_system), Drawn("p-top-of-page", p_top_of_page), Drawn("p-clef-change", p_clef_change),
          Drawn("p-8va", p_8va), Drawn("p-double", p_double), Drawn("p-pickup", p_pickup),
          Drawn("p-repeat", p_repeat), Drawn("p-full-score", p_full_score), Drawn("p-part", p_part)]

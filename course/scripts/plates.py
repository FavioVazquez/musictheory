"""Engrave the basics page's plates (course/content/reading/basics/plates.md) with the studio's engraving setup.

    STUDIO=<studio dir> <studio venv python> -I course/scripts/plates.py [--lang en|es] [--only ID ...] [--no-sound]

Each plate is written here in a small text form (below), turned into MEI, engraved by Verovio with the studio's own
options (studio/src/studio/engrave.py BASE_OPTIONS, Leipzig font, scale 40: the same size as the lesson scores), and
written to course/content/reading/basics/plates/<id>[.es].svg (+ <id>.json note timings and <id>.ogg sound when the
plate has sound). The studio code is imported read-only; nothing under studio/ is written.

Text form of a layer: tokens separated by spaces.
  note   c5q   c#5q.   bb4e   fx5h   bbb5w        letter, accidentals (# b n x bb), octave, duration (w h q e s t), dots
         options after ":" joined by ",": tie (start a tie), stacc, acc, ten, ferm, grace, mord, trill,
         lyr=TEXT (text under the note; @ = the note's own name, localised), id=NAME, hide (accidental not printed),
         stem=up|down, fing=N
  rest   rq  rh.  rw  (R = whole-bar rest)
  chord  [c4 e4 g4]h   options as for a note
  beam   ( ... )        tuplet   3( ... )   (3 in the time of 2)
A measure is a dict: {"l": {staff: layer or [layer1, layer2]}, "right": "dbl|end|rptend|invis", "left": "rptstart",
"meter": "6/8" | "C" | "C|", "key": "1s", "clef": {staff: "G"|"F"}, "ev": [control events], "ending": "1"}.
Control events: ("dir", staff, tstamp, text, "above"|"below"), ("dynam", staff, tstamp, text), ("hairpin", staff,
tstamp, "0m+4"|tstamp2, "cres"|"dim"), ("pedal", staff, tstamp, "down"|"up"), ("tempo", tstamp, text, mm),
("harm", tstamp, text), ("slur", startid, endid), ("segno", tstamp), ("coda", tstamp), ("fermata", id).
"""
from __future__ import annotations

import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

STUDIO = Path(os.environ.get("STUDIO", "studio"))
sys.path.insert(0, str(STUDIO / "src"))
import verovio  # noqa: E402

from studio import engrave as sengrave  # noqa: E402  (read-only use)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "course" / "content" / "reading" / "basics" / "plates"
DUR = {"w": "1", "h": "2", "q": "4", "e": "8", "s": "16", "t": "32"}
ACC = {"#": "s", "b": "f", "n": "n", "x": "x", "bb": "ff", "##": "x"}
SOLFEGE = {"c": "do", "d": "re", "e": "mi", "f": "fa", "g": "sol", "a": "la", "b": "si"}
ACC_TXT = {"s": "♯", "f": "♭", "x": "𝄪", "ff": "𝄫", "n": "♮"}
LANG = "en"
TOKEN = re.compile(r"^([a-g])(bb|##|[#bnx]?)(\d)([whqest])(\.*)$")
REST = re.compile(r"^r([whqest])(\.*)$")


class Plate:
    def __init__(self, pid, measures, staves=("G",), key="0", meter=None, sound=False, tempo=72, labels=None,
                 width=None, brace=False, lines=None, text_em=None, tk_opts=None, dir_wrap=None):
        self.id, self.measures, self.staves, self.key, self.meter = pid, measures, staves, key, meter
        self.sound, self.tempo, self.labels, self.width, self.brace = sound, tempo, labels or {}, width, brace
        self.lines = lines or {}
        self.text_em = text_em   # this plate's label width estimate, in em, when TEXT_EM is too narrow for it
        self.dir_wrap = dir_wrap   # a dir label longer than this many characters goes on two lines
        self.tk_opts = tk_opts or {}   # this plate's own Verovio options, over toolkit()'s


def name_of(letter, acc):
    base = SOLFEGE[letter] if LANG == "es" else letter.upper()
    return base + ACC_TXT.get(acc, "")


_ES = None


def label(text):
    """Plate labels: EN in the source; other languages from basics/plates.<lang>.json ({EN: translation}), written by
    i18n-es. A label with no translation yet stays EN and is listed by --missing."""
    global _ES
    text = text.replace("~", " ").strip()   # ~ is a space in the text form; keys carry no stray spaces
    if LANG == "en" or not text:   # an empty label (a drawing with no text) has nothing to translate
        return text
    if _ES is None:
        f = OUT.parent / f"plates.{LANG}.json"
        _ES = json.loads(f.read_text()) if f.exists() else {}
    if text not in _ES:
        MISSING.add(text)
    return _ES.get(text, text)


MISSING: set = set()


class Builder:
    def __init__(self):
        self.n = 0
        self.ties = {}   # (staff, layer) -> {pitch: note element}: ties carry across bar lines

    def nid(self, kind="n"):
        self.n += 1
        return f"{kind}{self.n}"

    def note_el(self, tok, extra=None):
        opts = {}
        if ":" in tok:
            tok, o = tok.split(":", 1)
            for kv in o.split(","):
                k, _, v = kv.partition("=")
                opts[k] = v or True
        if extra:
            opts = {**extra, **opts}
        m = TOKEN.match(tok)
        if not m:
            raise ValueError(f"bad note token {tok!r}")
        letter, acc, octv, dur, dots = m.groups()
        el = ET.Element("note", {"pname": letter, "oct": octv, "dur": DUR[dur]})
        el.set("xml:id", opts.get("id") or self.nid())
        if dots:
            el.set("dots", str(len(dots)))
        if acc:
            a = ACC[acc]
            if opts.get("hide"):
                el.set("accid.ges", a)
            else:
                el.set("accid", a)
        for k, attr in (("stacc", "stacc"), ("acc", "acc"), ("ten", "ten")):
            if opts.get(k):
                el.set("artic", (el.get("artic", "") + " " + attr).strip())
        if opts.get("tie"):
            el.set("tie", "i")
        if opts.get("grace"):
            el.set("grace", "acc")
            el.set("stem.mod", "1slash")
        if opts.get("stem"):
            el.set("stem.dir", opts["stem"])
        if "lyr" in opts:
            txt = opts["lyr"]
            txt = name_of(letter, ACC.get(acc, "")) if txt == "@" else label(txt.replace("~", " "))   # ~ = a space in the text form; note names: solfège in ES
            v = ET.SubElement(el, "verse", {"n": "1"})
            ET.SubElement(v, "syl").text = txt
        return el, opts

    def layer(self, text, n, ctrl, staff):
        lay = ET.Element("layer", {"n": str(n)})
        stack = [lay]
        tie_open = self.ties.setdefault((staff, n), {})
        for tok in re.findall(r"\[[^\]]*\][^\s]*|\S+", text):
            if tok in ("(",):
                stack.append(ET.SubElement(stack[-1], "beam"))
                continue
            if tok == "3(":
                stack.append(ET.SubElement(stack[-1], "tuplet", {"num": "3", "numbase": "2", "bracket.visible": "false"}))
                continue
            if tok == ")":
                stack.pop()
                continue
            if tok == "R":
                ET.SubElement(stack[-1], "mRest")
                continue
            r = REST.match(tok)
            if r:
                e = ET.SubElement(stack[-1], "rest", {"dur": DUR[r.group(1)]})
                if r.group(2):
                    e.set("dots", str(len(r.group(2))))
                e.set("xml:id", self.nid("r"))
                continue
            if tok.startswith("["):
                inner, _, rest = tok[1:].partition("]")
                m = re.match(r"^([whqest])(\.*)(?::(.*))?$", rest)
                ch = ET.SubElement(stack[-1], "chord", {"dur": DUR[m.group(1)]})
                ch.set("xml:id", self.nid("c"))
                if m.group(2):
                    ch.set("dots", str(len(m.group(2))))
                copts = {}
                for kv in (m.group(3) or "").split(","):
                    if kv:
                        k, _, v = kv.partition("=")
                        copts[k] = v or True
                for nt in inner.split():
                    el, _ = self.note_el(nt + m.group(1) + m.group(2))
                    el.attrib.pop("dur", None)
                    el.attrib.pop("dots", None)
                    if copts.get("tie"):
                        el.set("tie", "i")
                    ch.append(el)
                for k, attr in (("stacc", "stacc"), ("acc", "acc"), ("ten", "ten")):
                    if copts.get(k):
                        ch.set("artic", attr)
                if copts.get("ferm"):
                    ctrl.append(("fermata_id", ch.get("xml:id"), staff))
                if copts.get("id"):
                    ch.set("xml:id", copts["id"])
                continue
            el, opts = self.note_el(tok)
            stack[-1].append(el)
            pitch = (el.get("pname"), el.get("oct"))
            if pitch in tie_open:   # close a tie started by the previous note of the same pitch
                el.set("tie", "t" if not opts.get("tie") else "m")
                del tie_open[pitch]
            if opts.get("tie"):
                tie_open[pitch] = el
            if opts.get("ferm"):
                ctrl.append(("fermata_id", el.get("xml:id"), staff))
            if opts.get("mord"):
                ctrl.append(("mordent_id", el.get("xml:id"), staff))
            if opts.get("trill"):
                ctrl.append(("trill_id", el.get("xml:id"), staff))
            if opts.get("fing"):
                ctrl.append(("fing_id", el.get("xml:id"), staff, opts["fing"]))
        return lay, tie_open


def staff_def(n, clef, key, meter, lines=None):
    sd = ET.Element("staffDef", {"n": str(n), "lines": str(lines or 5)})
    if clef == "G":
        sd.set("clef.shape", "G"); sd.set("clef.line", "2")
    elif clef == "F":
        sd.set("clef.shape", "F"); sd.set("clef.line", "4")
    elif clef == "none":
        sd.set("clef.visible", "false"); sd.set("clef.shape", "G"); sd.set("clef.line", "2")
    elif clef == "perc":
        sd.set("clef.shape", "perc")
    if key and key != "0":
        sd.set("keysig", key)
    set_meter(sd, meter)
    return sd


def set_meter(el, meter):
    if not meter:
        return
    if meter == "C":
        el.set("meter.sym", "common"); el.set("meter.count", "4"); el.set("meter.unit", "4")
    elif meter == "C|":
        el.set("meter.sym", "cut"); el.set("meter.count", "2"); el.set("meter.unit", "2")
    elif meter == "none":
        el.set("meter.form", "invis"); el.set("meter.count", "4"); el.set("meter.unit", "4")
    else:
        c, u = meter.split("/")
        el.set("meter.count", c); el.set("meter.unit", u)


def build_mei(p: Plate) -> str:
    b = Builder()
    mei = ET.Element("mei", {"xmlns": "http://www.music-encoding.org/ns/mei", "meiversion": "5.0"})
    head = ET.SubElement(mei, "meiHead")
    fd = ET.SubElement(head, "fileDesc")
    ET.SubElement(ET.SubElement(fd, "titleStmt"), "title").text = p.id
    ET.SubElement(fd, "pubStmt")
    score = ET.SubElement(ET.SubElement(ET.SubElement(ET.SubElement(mei, "music"), "body"), "mdiv"), "score")
    sdef = ET.SubElement(score, "scoreDef")
    meter = p.meter or "none"
    grp = ET.SubElement(sdef, "staffGrp")
    if p.brace:
        grp.set("symbol", "brace"); grp.set("bar.thru", "true")
    for i, clef in enumerate(p.staves, start=1):
        grp.append(staff_def(i, clef, p.key, meter, p.lines.get(i)))
    section = ET.SubElement(score, "section")
    parent = section
    for mi, m in enumerate(p.measures, start=1):
        if m.get("ending"):
            parent = ET.SubElement(section, "ending", {"n": m["ending"], "label": m["ending"]})
        elif parent is not section and not m.get("ending_cont"):
            parent = section
        if m.get("meter") or m.get("key") or m.get("clef"):
            sd = ET.SubElement(parent, "scoreDef")
            if m.get("meter"):
                set_meter(sd, m["meter"])
            if m.get("key"):
                sd.set("keysig", m["key"])
            if m.get("clef"):
                g = ET.SubElement(sd, "staffGrp")
                for st, c in m["clef"].items():
                    d = ET.SubElement(g, "staffDef", {"n": str(st)})
                    d.set("clef.shape", c); d.set("clef.line", "2" if c == "G" else "4")
        meas = ET.SubElement(parent, "measure", {"n": str(mi)})
        meas.set("xml:id", f"m{mi}")
        if m.get("right"):
            meas.set("right", m["right"])
        if m.get("left"):
            meas.set("left", m["left"])
        ctrl = []
        for st in range(1, len(p.staves) + 1):
            staff = ET.SubElement(meas, "staff", {"n": str(st)})
            lays = m["l"].get(st, "R")
            if isinstance(lays, str):
                lays = [lays]
            for li, text in enumerate(lays, start=1):
                lay, _ = b.layer(text, li, ctrl, st)
                staff.append(lay)
        for ev in list(m.get("ev", [])) + ctrl:
            kind = ev[0]
            if kind == "dir":
                _, st, ts, text, place = ev
                d = ET.SubElement(meas, "dir", {"staff": str(st), "tstamp": str(ts), "place": place})
                txt = label(text)
                if p.dir_wrap and len(txt) > p.dir_wrap and " " in txt:   # break at the space nearest the middle
                    cut = min((i for i, c in enumerate(txt) if c == " "), key=lambda i: abs(i - len(txt) / 2))
                    d.text = txt[:cut]
                    ET.SubElement(d, "lb").tail = txt[cut + 1:]
                else:
                    d.text = txt
            elif kind == "dynam":
                _, st, ts, text = ev
                ET.SubElement(meas, "dynam", {"staff": str(st), "tstamp": str(ts), "place": "below"}).text = text
            elif kind == "hairpin":
                _, st, ts, ts2, form = ev
                ET.SubElement(meas, "hairpin", {"staff": str(st), "tstamp": str(ts), "tstamp2": str(ts2),
                                                "form": form, "place": "below"})
            elif kind == "pedal":
                _, st, ts, d = ev
                ET.SubElement(meas, "pedal", {"staff": str(st), "tstamp": str(ts), "dir": d, "form": "pedstar"})
            elif kind == "tempo":
                _, ts, text, mm = ev
                t = ET.SubElement(meas, "tempo", {"staff": "1", "tstamp": str(ts), "place": "above"})
                if mm:
                    t.set("mm", str(mm)); t.set("mm.unit", "4")
                t.text = text
            elif kind == "harm":
                _, ts, text = ev
                ET.SubElement(meas, "harm", {"staff": "1", "tstamp": str(ts), "place": "above"}).text = text
            elif kind == "slur":
                _, a, z = ev
                ET.SubElement(meas, "slur", {"startid": "#" + a, "endid": "#" + z})
            elif kind in ("segno", "coda"):
                _, ts = ev
                d = ET.SubElement(meas, "dir", {"staff": "1", "tstamp": str(ts), "place": "above"})
                ET.SubElement(d, "symbol", {"glyph.auth": "smufl", "glyph.name": "segno" if kind == "segno" else "coda"})
            elif kind == "fermata_id":
                ET.SubElement(meas, "fermata", {"startid": "#" + ev[1], "place": "above"})
            elif kind == "mordent_id":
                ET.SubElement(meas, "mordent", {"startid": "#" + ev[1], "form": "lower"})
            elif kind == "trill_id":
                ET.SubElement(meas, "trill", {"startid": "#" + ev[1]})
            elif kind == "fing_id":
                ET.SubElement(meas, "fing", {"startid": "#" + ev[1], "place": "above"}).text = ev[3]
            else:
                raise ValueError(f"unknown control event {kind}")
    xml = ET.tostring(mei, encoding="unicode")
    return '<?xml version="1.0" encoding="UTF-8"?>' + xml.replace(' xml:id=', ' xml:id=')


def toolkit(width):
    verovio.enableLog(verovio.LOG_OFF)
    tk = verovio.toolkit()
    opts = dict(sengrave.BASE_OPTIONS)
    opts.update({"font": "Leipzig", "scale": 40, "pageWidth": width or 2200, "breaks": "none",
                 "adjustPageWidth": True, "pageMarginLeft": 30, "pageMarginRight": 30, "pageMarginTop": 30,
                 "pageMarginBottom": 30, "lyricSize": 3.0, "lyricTopMinMargin": 3,
                 "xmlIdSeed": 1})   # the same ids every run: a re-render without changes writes the same files
    tk.setOptions(opts)
    return tk


TEXT_EM = 0.45   # average glyph width of a label, in em (calibrated on the plates that already fit)


def fit_text(svg: str, em: float = TEXT_EM) -> str:
    """Verovio sizes the page by the music, not by the labels: a long label (Spanish ones are) can run past the right
    edge. Estimate each text's right end (its x, its anchor, characters x font size x TEXT_EM) and widen the drawing
    (inner and outer viewBox together) so it fits with the page's right margin."""
    if svg.count('class="definition-scale"') != 1:   # stacked or side-by-side engravings: each part sized by its maker
        return svg
    m = re.search(r'<svg class="definition-scale"([^>]*)viewBox="0 0 (\d+) (\d+)"', svg)
    pm = re.search(r'class="page-margin" transform="translate\((\d+), (\d+)\)"', svg)
    if not m or not pm:
        return svg
    wi, hi, mx = int(m.group(2)), int(m.group(3)), int(pm.group(1))
    right = 0.0
    for tm in re.finditer(r'<text x="(\d+)"(?: text-anchor="(\w+)")?[^>]*>(.*?)</text>', svg, flags=re.S):
        body = tm.group(3)
        sizes = [int(s) for s in re.findall(r'font-size="(\d+)px"', body)]
        if not sizes:
            continue
        chars = max(len(re.sub(r"<[^>]+>", "", line).strip())   # a label on two lines: its longest line
                    for line in re.split(r'<tspan[^>]*class="lb"[^>]*/>', body))
        w = chars * max(sizes) * em
        x = int(tm.group(1))
        end = x + (w / 2 if tm.group(2) == "middle" else 0 if tm.group(2) == "end" else w)
        right = max(right, end)
    need = int(right + mx + mx // 2 - wi)   # the text's end, the left offset, and half that again as right margin
    if need <= 0:
        return svg
    nw = wi + need
    svg = svg[:m.start()] + f'<svg class="definition-scale"{m.group(1)}viewBox="0 0 {nw} {hi}"' + svg[m.end():]
    ov = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    ow, oh = float(ov.group(1)), float(ov.group(2))
    now = round(ow * nw / wi)
    return svg[:ov.start()] + f'viewBox="0 0 {now} {oh:g}"' + svg[ov.end():]


def finish_svg(svg: str, pid: str, text_em: float = TEXT_EM) -> str:
    """currentColor (light and dark), and width/height = the viewBox, so a plate shows at the lesson scores' size
    (their viewBox units are CSS px at full width); the page caps it with max-width: 100%."""
    svg = svg[svg.index("<svg"):]
    svg = svg.replace('color="black"', 'color="currentColor"', 1)
    svg = re.sub(r"\b(stroke|fill)\s*:\s*black\b", r"\1:currentColor", svg)   # Verovio's <style>: lines and stems follow the theme
    svg = svg.replace('font-family="Times, serif"', 'font-family="inherit"')   # labels take the page font (studio); Leipzig spans keep theirs
    svg = fit_text(svg, text_em)
    vb = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    size = f'width="{vb.group(1)}" height="{vb.group(2)}" ' if vb else ""
    svg = re.sub(r'<svg ', f'<svg data-plate="{pid}" role="img" color="currentColor" {size}', svg, count=1)
    return svg


class Drawn:
    """A plate drawn directly (keyboard strips, the bare staff): draw(lang) returns the SVG text."""
    sound = False

    def __init__(self, pid, draw):
        self.id, self.draw = pid, draw


def render(p: Plate, sound: bool = True) -> dict:
    mei = build_mei(p)
    tk = toolkit(p.width)
    if getattr(p, "breaks", "none") != "none":   # breaks="auto": wrap at 880 px (pageWidth 2200)
        tk.setOptions({"breaks": p.breaks, "adjustPageWidth": False, "pageWidth": p.width or 2200})
    if getattr(p, "tk_opts", None):
        tk.setOptions(p.tk_opts)
    if not tk.loadData(mei):
        raise ValueError(f"{p.id}: Verovio could not load the MEI")
    svg = finish_svg(tk.renderToSVG(1), p.id, p.text_em or TEXT_EM)
    if getattr(p, "svg_post", None):   # a plate's own fix-up of the drawn SVG (e.g. labels centred on a bar line)
        svg = p.svg_post(svg)
    if tk.getPageCount() != 1:
        raise ValueError(f"{p.id}: {tk.getPageCount()} pages")
    info = {"id": p.id, "lang": LANG}
    if p.sound:
        tm = tk.renderToTimemap({"includeMeasures": False, "includeRests": False})
        notes, open_ = [], {}
        pitch = {}
        staff_of = {}
        for st in ET.fromstring(tk.getMEI().encode()).iter("{http://www.music-encoding.org/ns/mei}staff"):
            for nel in st.iter("{http://www.music-encoding.org/ns/mei}note"):
                staff_of[nel.get("{http://www.w3.org/XML/1998/namespace}id")] = int(st.get("n", "1"))
        for nel in ET.fromstring(tk.getMEI().encode()).iter("{http://www.music-encoding.org/ns/mei}note"):
            nid = nel.get("{http://www.w3.org/XML/1998/namespace}id")
            pc = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}[nel.get("pname")]
            alt = {"s": 1, "f": -1, "x": 2, "ff": -2, "n": 0}.get(nel.get("accid") or nel.get("accid.ges") or "", 0)
            pitch[nid] = 12 * (int(nel.get("oct")) + 1) + pc + alt
        scale = 120.0 / p.tempo   # Verovio's default tempo is 120 to the quarter
        for ev in tm:
            t = ev["tstamp"] * scale
            for nid in ev.get("on", []):
                open_[nid] = t
            for nid in ev.get("off", []):
                if nid in open_ and nid in pitch:
                    notes.append([nid, round(open_.pop(nid) + 500), round(t + 500), pitch[nid], staff_of.get(nid, 1)])
        info["notes"] = sorted(notes, key=lambda r: (r[1], r[3]))
        info["duration_ms"] = max(r[2] for r in notes) + 300 if notes else 0
    return {"svg": svg, "mei": mei, "info": info}


ID_ATTR = re.compile(r'(?<![\w:-])id="([^"]+)"')


def scope_ids(svg: str, pid: str) -> str:
    """Every id in a plate starts with the plate's own id (course-review d684816): the basics page inlines 55 plates,
    and Verovio gives each the same ids (one xmlIdSeed; glyph defs E050-<seed>, notes n1 ...), so ids would repeat on
    one page. References (href="#...", url(#...)) follow; the plate's .json uses the same scoped note ids."""
    ids = set(ID_ATTR.findall(svg))
    svg = ID_ATTR.sub(lambda m: f'id="{pid}-{m.group(1)}"', svg)
    # Verovio's html5 output names elements by data-id (what Play and tap look notes up by), often with no id at all:
    # every data-id is scoped too
    svg = re.sub(r'data-id="([^"]+)"', lambda m: f'data-id="{pid}-{m.group(1)}"', svg)
    svg = re.sub(r'data-related="([^"]+)"', lambda m: 'data-related="' + re.sub(   # ledger dash -> note(s): "#a #b"
        r"#([\w-]+)", lambda r: f"#{pid}-{r.group(1)}", m.group(1)) + '"', svg)
    svg = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{pid}-{m.group(1)}"' if m.group(1) in ids else m.group(0), svg)
    # Verovio's <style> selects by the root id (#l19nj5e9 path {stroke:currentColor}, g.placeholder hidden): same ids
    svg = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda s: s.group(1) + re.sub(
        r"#([\w-]+)", lambda m: f"#{pid}-{m.group(1)}" if m.group(1) in ids else m.group(0), s.group(2)) + s.group(3),
        svg, flags=re.S)
    return re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{pid}-{m.group(1)})" if m.group(1) in ids else m.group(0), svg)


VEROVIO_TITLE = re.compile(r'<title class="labelAttr">[^<]*</title>')   # "title", "[selectionScore]": hover noise


def write(p, sound: bool):
    OUT.mkdir(parents=True, exist_ok=True)
    if isinstance(p, Drawn):
        (OUT / (p.id + ("" if LANG == "en" else f".{LANG}") + ".svg")).write_text(
            scope_ids(VEROVIO_TITLE.sub("", p.draw(LANG)), p.id))
        return None
    r = render(p, sound)
    suffix = "" if LANG == "en" else f".{LANG}"
    (OUT / f"{p.id}{suffix}.svg").write_text(scope_ids(VEROVIO_TITLE.sub("", r["svg"]), p.id))
    for n in r["info"].get("notes", []):
        n[0] = f"{p.id}-{n[0]}"
    if p.sound and LANG == "en":
        (OUT / f"{p.id}.json").write_text(json.dumps(r["info"], ensure_ascii=False) + "\n")
        if sound:
            from studio import synth
            x = synth.synthesize(r["info"]["notes"], {1: 0, 2: 0}, r["info"]["duration_ms"], synth.find_soundfont(),
                                 tail_s=1.2)
            synth.encode(x, OUT / f"{p.id}.ogg", fmt="opus", bitrate="32k")
            for extra in OUT.glob(f"{p.id}.ogg.loudness.json"):
                extra.unlink()
    return r


def main(argv):
    global LANG
    from plates_def import PLATES   # the plate definitions, next to this file
    if "--lang" in argv:
        LANG = argv[argv.index("--lang") + 1]
    globals()["LANG"] = LANG
    only = set(argv[argv.index("--only") + 1:]) if "--only" in argv else set()
    sound = "--no-sound" not in argv
    done = []
    for p in PLATES:
        if only and p.id not in only:
            continue
        write(p, sound)
        done.append(p.id)
    print(f"plates: {len(done)} written to {OUT.relative_to(ROOT)} ({LANG})")
    if MISSING:
        print(f"plates: {len(MISSING)} labels have no {LANG} translation yet (basics/plates.{LANG}.json):")
        for m in sorted(MISSING):
            print("   ", json.dumps(m, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    import plates as _self   # one module object, so plates_def's Plate and LANG are this module's
    sys.exit(_self.main(sys.argv[1:]))

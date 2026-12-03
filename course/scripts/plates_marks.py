"""Basics plates, groups E (how to play it), F (the D.C./D.S. road map) and G (the lead sheet). Hooks: plates_keys.KPlate.

Sound beyond what Verovio's timemap plays is written out here (sound_fix): staccato notes shortened, the trill and the
mordent played out, the road map heard in playing order, block chords under the lead sheet. Loudness per note
(dynamics, accents) goes through VELOCITY, read by a thin wrapper around the studio synth's velocity shaping.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET

import plates as _P
from plates_keys import KPlate, M, XID, chain, each, mrest_to_space

# ---- per-note loudness: {note id: MIDI velocity}; other notes keep the synth's own shaping
VELOCITY: dict[str, int] = {}
from studio import synth as _synth  # noqa: E402  (read-only; plates.py has put the studio on sys.path)

if not getattr(_synth, "_k_velocity", False):
    _orig_vel = _synth._velocities

    def _velocities(notes, programs, seed: int = 7):
        out = _orig_vel(notes, programs, seed)
        return [VELOCITY.get(n[0], v) for n, v in zip(notes, out)]

    _synth._velocities, _synth._k_velocity = _velocities, True


def by_id(root):
    return {e.get(XID): e for e in root.iter() if e.get(XID)}


def measure(root, n):
    return next(m for m in each(root, "measure") if m.get("n") == str(n))


def text_dir(meas, staff, tstamp, parts, place="above", halign=None):
    """A dir made of text (localised) and SMuFL symbols: parts = ["Coda", ("coda",)]."""
    d = ET.SubElement(meas, M + "dir", {"staff": str(staff), "tstamp": str(tstamp), "place": place})
    host = ET.SubElement(d, M + "rend", {"halign": halign}) if halign else d
    last = None
    for part in parts:
        if isinstance(part, tuple):
            last = ET.SubElement(host, M + "symbol", {"glyph.auth": "smufl", "glyph.name": part[0]})
            last.tail = ""
        elif last is None:
            host.text = (host.text or "") + _P.label(part)
        else:
            last.tail = (last.tail or "") + _P.label(part)
    return d


# ---- E. tempo
def tempo_text(root):
    """Allegro, then a quarter-note glyph = 120 (SMuFL metNoteQuarterUp), as a metronome mark is printed."""
    for t in each(root, "tempo"):
        t.text = "Allegro\u00a0\u00a0"
        r = ET.SubElement(t, M + "rend", {"fontfam": "smufl", "fontsize": "55%"})
        r.text = ""
        r.tail = " = 120"


def lower_dir(text, dy):
    """svg_fix: the dir label text (localised) moves down by dy units (Verovio's own placement touched a stem end)."""
    import re as _re

    def fix(svg):
        name = _P.label(text)   # at render time: the language is set after import
        pat = _re.compile(r'(<g [^>]*class="dir"[^>]*><text x="\d+" y=")(\d+)("[^>]*><tspan[^>]*><tspan font-size="\d+px">'
                          + _re.escape(name) + "<)")
        assert len(pat.findall(svg)) == 1, name
        return pat.sub(lambda m: m.group(1) + str(int(m.group(2)) + dy) + m.group(3), svg)
    return fix


# ---- E. dynamics: pp p mp mf f ff, then a crescendo and a diminuendo over four quarters
DYN = ["pp", "p", "mp", "mf", "f", "ff"]
DYN_VEL = [30, 45, 60, 75, 95, 115]
for i, v in enumerate(DYN_VEL):
    VELOCITY[f"dy{i}"] = v
for i, v in enumerate([40, 60, 80, 100]):
    VELOCITY[f"cr{i}"] = v
for i, v in enumerate([100, 80, 60, 40]):
    VELOCITY[f"di{i}"] = v

# ---- E. articulation: the accented note louder, staccato notes short
VELOCITY["ar-acc"] = 108

# ---- E. accent or hairpin: both drawn ">", told apart by size and by how much they cover (course-review S4)
VELOCITY.update({"ah-0": 64, "ah-acc": 108, "ah-2": 64, "ah-3": 64})
for i, v in enumerate([100, 80, 60, 40]):
    VELOCITY[f"ah-d{i}"] = v


def short_staccato(ids, keep=0.4):
    def fix(notes):
        return [[n[0], n[1], n[1] + round((n[2] - n[1]) * keep), n[3], n[4]] if n[0] in ids else n for n in notes]
    return fix


# ---- E. ornaments: an upper mordent (note, the note above, note) and a trill, played out
def upper_mordent(root):
    """The waltz's sign (lesson 7 Deeper: an upper mordent), and the grace note as a short acciaccatura (slashed,
    unaccented: it takes almost no time from the note after it), not an appoggiatura that takes half."""
    for m in each(root, "mordent"):
        m.set("form", "upper")
    for n in each(root, "note"):
        if n.get("grace"):
            n.set("grace", "unacc")


def play_ornaments(notes):
    out = []
    for n in notes:
        nid, on, off, pitch, st = n
        if nid == "or-mord":      # E5: E F E, quick, then E held
            q = 90
            out += [[nid, on, on + q, pitch, st], ["or-mord-up", on + q, on + 2 * q, pitch + 1, st],
                    [nid + "-back", on + 2 * q, off, pitch, st]]
        elif nid == "or-trill":   # C5: C D C D ..., ending on C
            q, t = 110, on
            out.append([nid, on, on + q, pitch, st])
            t += q
            up = True
            while t + 2 * q <= off - 400:
                out.append([f"{nid}-{t}", t, t + q, pitch + (2 if up else 0), st])
                t += q
                up = not up
            if not up:   # end on the upper note's way back: one more D, then C held
                out.append([f"{nid}-{t}", t, t + q, pitch + 2, st])
                t += q
            out.append([f"{nid}-end", t, off, pitch, st])
        else:
            out.append(n)
    return out


# ---- F. the road map
DS_ORDER = [1, 2, 3, 4, 5, 6, 2, 3, 4, 7, 8]
DC_ORDER = [9, 10, 11, 12, 9, 10]


def road_map_mei(root):
    """Two lines: D.S. al Coda (bars 1-8), then D.C. al Fine (bars 9-12). Bar numbers under the notes are the labels;
    the printed bar numbers are switched off."""
    ms = {int(m.get("n")): m for m in each(root, "measure")}
    sec = next(iter(each(root, "section")))
    kids = list(sec)
    sec.insert(kids.index(ms[9]), ET.Element(M + "sb"))
    text_dir(ms[2], 1, 0.5, [("segno",)])
    text_dir(ms[4], 1, 4, ["To Coda ", ("coda",)], halign="right")
    text_dir(ms[6], 1, 4, ["D.S. al Coda"], halign="right")
    text_dir(ms[7], 1, 0.5, [("coda",), " Coda"])
    text_dir(ms[1], 1, 1, ["playing order: 1 2 3 4 5 6 | 2 3 4 | 7 8"], place="below")
    text_dir(ms[10], 1, 4, ["Fine"], halign="right")
    text_dir(ms[12], 1, 4, ["D.C. al Fine"], halign="right")
    text_dir(ms[9], 1, 1, ["playing order: 1 2 3 4 | 1 2"], place="below")
    for k, m in ms.items():   # line 2 counts its own bars from 1
        n = ET.SubElement(m.find(M + "staff").find(M + "layer").find(M + "note"), M + "verse", {"n": "1"})
        ET.SubElement(n, M + "syl").text = str(k if k <= 8 else k - 8)


def road_map_sound(notes):
    bars = sorted(notes, key=lambda n: n[1])          # one whole note per bar, bars 1-12 in order
    d = bars[0][2] - bars[0][1]
    out, t = [], 500
    for order in (DS_ORDER, DC_ORDER):
        for b in order:
            n = bars[b - 1]
            out.append([n[0], t, t + d - 40, n[3], n[4]])
            t += d
        t += d    # one bar's silence between the two road maps
    return out


# ---- G. the lead sheet: block chords under the tune
LEAD_CHORDS = ["C", "C", "F", "C", "F", "C", "G7", "C"]
CHORD_PITCHES = {"C": [48, 52, 55], "F": [53, 57, 60], "G7": [43, 47, 50, 53]}
BAR_FIRST_NOTE = [0, 2, 4, 6, 7, 9, 11, 13]   # index of each bar's first tune note (bars 4 and 8 hold one half note)


def lead_title(root):
    """The song's title as the page heading, centred over the line (a proper name: not translated). Verovio draws it
    from the header's title with header=auto; the plate's page width is set to the line's width so it centres."""
    for t in root.iter(M + "title"):
        t.text = "Ah, vous dirai-je, maman"


def no_bar_numbers(svg: str) -> str:
    """The printed bar number at the start of the second line goes (the labels under the notes count the bars)."""
    import re
    return re.sub(r'<g[^>]*class="mNum[^"]*"[^>]*><text[^>]*>.*?</text></g>', "", svg, flags=re.S)


def road_map_svg(svg: str) -> str:
    """No printed bar numbers, and each line's "playing order" on its own row under the bar-number row (studio's look:
    it touched the staff and crowded the numbers). The drawing grows at the bottom to keep it."""
    import re
    svg = no_bar_numbers(svg)
    starts = [m.start() for m in re.finditer(r'<g [^>]*class="system"', svg)] + [len(svg)]
    out, last, lowest = [], 0, 0
    for a, z in zip(starts, starts[1:]):
        chunk = svg[a:z]
        syl = [int(y) for y in re.findall(r'<g [^>]*class="verse"[^>]*>.*?<text x="\d+" y="(\d+)"', chunk, flags=re.S)]
        dirs = [(m.start(1), m.end(1), int(m.group(1))) for m in
                re.finditer(r'<g [^>]*class="dir"[^>]*><text x="\d+" y="(\d+)"', chunk)]
        if syl and dirs:
            s0, s1, y = max(dirs, key=lambda d: d[2])   # the one dir below the staff: the playing order
            ny = max(syl) + 480
            chunk = chunk[:s0] + str(ny) + chunk[s1:]
            lowest = max(lowest, ny)
        out.append(svg[last:a] + chunk)
        last = z
    svg = "".join(out) + svg[last:]
    m = re.search(r'<svg class="definition-scale"([^>]*)viewBox="0 0 (\d+) (\d+)"', svg)
    margin = int(re.search(r'class="page-margin" transform="translate\(\d+, (\d+)\)"', svg).group(1))
    need = lowest + margin + 260 - int(m.group(3))   # 260: below the text's baseline, and a margin
    if need > 0:
        wi, hi = int(m.group(2)), int(m.group(3)) + need
        svg = svg[:m.start()] + f'<svg class="definition-scale"{m.group(1)}viewBox="0 0 {wi} {hi}"' + svg[m.end():]
        ow, oh = (float(x) for x in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
        nh = round(oh * hi / (hi - need))
        svg = re.sub(r'height="[\d.]+" viewBox="0 0 [\d.]+ [\d.]+"', f'height="{nh}" viewBox="0 0 {ow:g} {nh}"',
                     svg, count=1)
    # room at the top too (course lane 2026-12-01: in a browser the segno, coda and "D.S. al Coda" over the first line
    # measured 24 units above the viewBox): the drawing starts TOP inner units higher, the plate grows by the same share
    TOP = 750
    m = re.search(r'<svg class="definition-scale"([^>]*)viewBox="0 0 (\d+) (\d+)"', svg)
    wi, hi = int(m.group(2)), int(m.group(3))
    svg = svg[:m.start()] + f'<svg class="definition-scale"{m.group(1)}viewBox="0 {-TOP} {wi} {hi + TOP}"' + svg[m.end():]
    ow, oh = (float(x) for x in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    nh = round(oh * (hi + TOP) / hi)
    return re.sub(r'height="[\d.]+" viewBox="0 0 [\d.]+ [\d.]+"', f'height="{nh}" viewBox="0 0 {ow:g} {nh}"', svg, count=1)


def lead_sound(notes):
    tune = sorted(notes, key=lambda n: n[1])
    starts = [tune[i][1] for i in BAR_FIRST_NOTE] + [tune[-1][2]]
    out = list(notes)
    for b, name in enumerate(LEAD_CHORDS):
        for k, p in enumerate(CHORD_PITCHES[name]):
            out.append([f"harm-{b + 1}-{k}", starts[b], starts[b + 1] - 30, p, 2])
    return out


PLATES = [
    KPlate("p-tempo", [
        {"l": {1: "c5q d5q e5q f5q"}, "right": "end",
         "ev": [("tempo", 1, "Allegro", 120), ("dir", 1, 1, "120 beats a minute: two a second", "below")]},
    ], meter="4/4", sound=True, tempo=120, mei_fix=tempo_text, text_em=0.5,   # room for the phone italic, as p-stems
        svg_fix=lower_dir("120 beats a minute: two a second", 100)),   # 4 px: the first stem ended on its "1" (design)
    KPlate("p-dynamics", [
        *[{"l": {1: f"c5w:id=dy{i}"}, "ev": [("dynam", 1, 1, d)]} for i, d in enumerate(DYN)],
        {"l": {1: "c5q:id=cr0 c5q:id=cr1 c5q:id=cr2 c5q:id=cr3"}, "ev": [("hairpin", 1, 1, "0m+4", "cres")]},
        {"l": {1: "c5q:id=di0 c5q:id=di1 c5q:id=di2 c5q:id=di3"}, "right": "end",
         "ev": [("hairpin", 1, 1, "0m+4", "dim")]},
    ], meter="4/4", sound=True, tempo=120),
    KPlate("p-artic", [
        {"l": {1: "c5q:id=ar-s1 d5q e5q f5q:id=ar-s2"}, "ev": [("slur", "ar-s1", "ar-s2")]},
        {"l": {1: "g5q:stacc,id=ar-st1 g5q:stacc,id=ar-st2 a5q:acc,id=ar-acc g5q:ten,id=ar-ten"}, "right": "end"},
    ], meter="4/4", sound=True, labels={"ar-s1": "slur", "ar-st1": "staccato", "ar-acc": "accent", "ar-ten": ["", "tenuto"]},
        sound_fix=short_staccato({"ar-st1", "ar-st2"})),
    KPlate("p-accent-hairpin", [
        {"l": {1: "c5q:id=ah-0 d5q:acc,id=ah-acc c5q:id=ah-2 c5q:id=ah-3"}},
        {"l": {1: "g5q:id=ah-d0 f5q:id=ah-d1 e5q:id=ah-d2 d5q:id=ah-d3"}, "right": "end",
         "ev": [("hairpin", 1, 1, "0m+4", "dim")]},
    ], meter="4/4", sound=True, tempo=96,
        labels={"ah-acc": "accent: one note", "ah-d0": ["", "hairpin: across several notes"]}, text_em=0.5),
    KPlate("p-pedal", [
        {"l": {1: "R", 2: "c3q [e3 g3]q [e3 g3]q"},
         "ev": [("pedal", 2, 1, "down"), ("pedal", 2, 3.6, "up"), ("dir", 2, 1, "down", "below"),
                ("dir", 2, 3.6, "up", "below")]},
        {"l": {1: "R", 2: "c3q [e3 g3]q [e3 g3]q"}, "right": "end",
         "ev": [("pedal", 2, 1, "down"), ("pedal", 2, 3.6, "up")]},
    ], staves=("G", "F"), brace=True, meter="3/4"),
    KPlate("p-fingering", [
        {"l": {1: "c4q:fing=1,id=fg1 d4q:fing=2 e4q:fing=3 f4q:fing=4 g4q:fing=5"}, "right": "invis",
         "ev": [("dir", 1, 1, "1 = thumb", "below")]},
    ], meter="none", mei_fix=lambda root: [sd.set("meter.count", "5") for sd in each(root, "staffDef")]),
    KPlate("p-ornaments", [
        {"l": {1: "d5e:grace,id=or-g c5h:id=or-gn c5h"}},
        {"l": {1: "e5h:mord,id=or-mord d5h"}},
        {"l": {1: "c5w:trill,id=or-trill"}, "right": "end"},
    ], meter="4/4", sound=True, labels={"or-gn": "grace note", "or-mord": "mordent", "or-trill": "trill"},
        mei_fix=upper_mordent, sound_fix=play_ornaments),
    KPlate("p-dc-ds", [
        {"l": {1: "c5w"}}, {"l": {1: "d5w"}}, {"l": {1: "e5w"}}, {"l": {1: "f5w"}},
        {"l": {1: "g5w"}}, {"l": {1: "a5w"}, "right": "dbl"},
        {"l": {1: "g5w"}}, {"l": {1: "c5w"}, "right": "end"},
        {"l": {1: "c5w"}}, {"l": {1: "d5w"}, "right": "dbl"}, {"l": {1: "e5w"}}, {"l": {1: "f5w"}, "right": "end"}],
        meter="4/4", sound=True, tempo=144, mei_fix=road_map_mei, sound_fix=road_map_sound,
        tk={"breaks": "encoded"}, svg_fix=road_map_svg),
    KPlate("p-lead-sheet", [
        {"l": {1: "c5q c5q"}, "ev": [("harm", 1, "C")]},
        {"l": {1: "g5q g5q"}, "ev": [("harm", 1, "C")]},
        {"l": {1: "a5q a5q"}, "ev": [("harm", 1, "F")]},
        {"l": {1: "g5h"}, "ev": [("harm", 1, "C")]},
        {"l": {1: "f5q f5q"}, "ev": [("harm", 1, "F")]},
        {"l": {1: "e5q e5q"}, "ev": [("harm", 1, "C")]},
        {"l": {1: "d5q d5q"}, "ev": [("harm", 1, "G7")]},
        {"l": {1: "c5h"}, "right": "end", "ev": [("harm", 1, "C")]},
    ], meter="2/4", sound=True, mei_fix=lead_title, sound_fix=lead_sound, tk={"header": "auto"}, width=1400),
]

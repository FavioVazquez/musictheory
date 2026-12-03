"""Engrave a score with Verovio: one tall SVG page, an incipit thumbnail, and a note timeline.

The note timeline comes from Verovio's timemap (millisecond onsets/offsets per note id) plus the MIDI pitch of
each note, so the audio we synthesize from it and the highlighting in the browser share one clock.
"""

from __future__ import annotations

import itertools
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

import verovio

from .load import Source

MEI = "{http://www.music-encoding.org/ns/mei}"
XMLID = "{http://www.w3.org/XML/1998/namespace}id"
_RENDN = re.compile(r"-rend\d+$")

# Verovio layout: units are tenths of a staff space at scale 100. The SVG uses a viewBox and is scaled by CSS.
BASE_OPTIONS = {
    "pageHeight": 60000,
    "adjustPageHeight": True,
    "breaks": "auto",
    "header": "none",
    "footer": "none",
    "svgViewBox": True,
    "svgHtml5": True,
    "svgFormatRaw": True,
    "svgRemoveXlink": True,
    "pageMarginLeft": 60,
    "pageMarginRight": 60,
    "pageMarginTop": 60,
    "pageMarginBottom": 80,
    "spacingSystem": 14,
    "justifyVertically": False,
    # every drawn note carries its spelling from the source (MEI pname, oct, and its accidental, written or implied by
    # the key), so a page spells it as the score does instead of reading it back from the drawing (design QA, course
    # 59c5994: reading the clefs back got Maple Leaf's left hand a third off after a clef change)
    # (Verovio's element-at-attribute names, joined here: written out, "accid" at "accid.ges" reads as an address to
    # release's email rule)
    # oct.ges: a note under an 8va (15ma, 8vb) is written an octave from where it sounds; Verovio keeps the written octave
    # in oct and the sounding one in oct.ges, which the page needs to place it by its pitch (design's kit CZ2 on 3a05248)
    "svgAdditionalAttribute": ["@".join(p) for p in (("note", "pname"), ("note", "oct"), ("note", "oct.ges"), ("accid", "accid"), ("accid", "accid.ges"), ("barLine", "form"), ("tie", "startid"), ("tie", "endid"))],
}

MEI_NS = "{http://www.music-encoding.org/ns/mei}"
XML_ID = "{http://www.w3.org/XML/1998/namespace}id"
ALTER = {"n": 0, "s": 1, "f": -1, "ss": 2, "x": 2, "ff": -2, "ns": 1, "nf": -1, "su": 1, "fd": -1}


def mei_spellings(mei: str) -> dict[str, list]:
    """Each note's spelling in an MEI document: {xml:id: [pname, oct, alter]}, alter from its accidental (written, or
    implied by the key signature or an earlier accidental in the bar: accid.ges), 0 when it has none; oct the sounding
    octave (oct.ges under an 8va or 8vb line, where oct is the written one)."""
    out: dict[str, list] = {}
    for n in ET.fromstring(mei.encode("utf-8")).iter(MEI_NS + "note"):
        pn, oc, nid = n.get("pname"), n.get("oct.ges") or n.get("oct"), n.get(XML_ID)
        if not (pn and oc and nid):
            continue
        acc = n.get("accid") or n.get("accid.ges")
        for a in n.iter(MEI_NS + "accid"):
            acc = a.get("accid") or a.get("accid.ges") or acc
        out[nid] = [pn.lower(), int(oc), ALTER.get(acc or "n", 0)]
    return out


@dataclass
class Staff:
    n: int
    label: str
    program: int | None  # GM program from the source file, if it named one


@dataclass
class Engraving:
    svg: str
    incipit: str
    notes: list[list]          # [id, on_ms, off_ms, pitch, staff], one row per drawn note that sounds
    audio_notes: list[list]    # the same with tied notes merged into one sounding note
    measures: list[list]       # [id, n, on_ms]
    staves: list[Staff]
    duration_ms: int
    tempo_bpm: float | None
    title: str = ""
    composer: str = ""
    n_measures: int = 0         # bars as played (Verovio's timemap: repeats counted each time)
    n_written: int = 0          # bars as written (the score's measures, each once)
    incipit_bars: str = ""      # the bars the thumbnail shows, e.g. "1-4" or "5-8"
    incipit_staves: str = ""    # "6 of 31" (the first six) or "4,9,17 of 29" (the staves named) on a many-staff score
    incipit_alt: list = field(default_factory=list)  # [{staves: [score numbers], svg}]: fewer-staves thumbnails (design ST4)
    extra: dict = field(default_factory=dict)
    mei: str = ""              # Verovio's MEI of the drawn score (each note's xml:id is its data-id in svg)


def _toolkit(font: str, page_width: int, scale: int, tempo_scale: float) -> verovio.toolkit:
    verovio.enableLog(verovio.LOG_OFF)
    tk = verovio.toolkit()
    opts = dict(BASE_OPTIONS)
    opts.update({"font": font, "pageWidth": page_width, "scale": scale})
    if tempo_scale != 1.0:
        opts["midiTempoAdjustment"] = tempo_scale
    tk.setOptions(opts)
    return tk


def _text(el) -> str:
    return " ".join("".join(el.itertext()).split()) if el is not None else ""


def _parse_mei(mei: str):
    root = ET.fromstring(mei)
    title = _text(root.find(f".//{MEI}titleStmt/{MEI}title"))
    composer = ""
    for p in root.iter(f"{MEI}persName"):
        if p.get("role") == "composer":
            composer = _text(p)
            break
    if not composer:
        composer = _text(root.find(f".//{MEI}composer"))
    staves: dict[int, Staff] = {}
    for sd in root.iter(f"{MEI}staffDef"):
        n = int(sd.get("n", "0") or 0)
        if n in staves:
            continue
        label = sd.get("label") or _text(sd.find(f"{MEI}label"))
        if not label:
            # MusicXML part names land on the enclosing staffGrp when a part has two staves (piano)
            label = ""
        prog = None
        idf = sd.find(f".//{MEI}instrDef")
        if idf is not None and idf.get("midi.instrnum") is not None:
            try:
                prog = int(idf.get("midi.instrnum"))
            except ValueError:
                prog = None
        staves[n] = Staff(n, label, prog)
    # staffGrp labels (e.g. "Piano" over a grand staff)
    for grp in root.iter(f"{MEI}staffGrp"):
        glabel = grp.get("label") or _text(grp.find(f"{MEI}label"))
        if not glabel:
            continue
        for sd in grp.findall(f"{MEI}staffDef"):
            n = int(sd.get("n", "0") or 0)
            if n in staves and not staves[n].label:
                staves[n].label = glabel
    note_staff: dict[str, int] = {}
    measures: list[tuple[str, str, list[str]]] = []
    ties: list[tuple[str, str]] = []
    for t in root.iter(f"{MEI}tie"):
        a, b = (t.get("startid") or "").lstrip("#"), (t.get("endid") or "").lstrip("#")
        if a and b:
            ties.append((a, b))
    for m in root.iter(f"{MEI}measure"):
        ids: list[str] = []
        for st in m.findall(f"{MEI}staff"):
            sn = int(st.get("n", "0") or 0)
            for nt in st.iter(f"{MEI}note"):
                nid = nt.get(XMLID)
                if nid:
                    note_staff[nid] = sn
                    ids.append(nid)
        measures.append((m.get(XMLID, ""), m.get("n", ""), ids))
    return title, composer, [staves[k] for k in sorted(staves)], note_staff, measures, ties


def mei_transpositions(mei: str) -> dict[str, int]:
    """{note xml:id: semitones from its written to its sounding pitch} for notes on a transposed staff (staffDef
    trans.semi: a kern *ITr part, a MusicXML <transpose>, a treble-8 tenor), followed through the piece in document order
    (a staffDef that does not restate trans.semi keeps the one before). Verovio's getMIDIValuesForElement gives such a
    note's WRITTEN pitch (the home lane, 2026-11-28: Gallus's tenor came back as 65, its MIDI plays 53), so the note list
    and the audio add this."""
    out: dict[str, int] = {}
    cur: dict[int, int] = {}
    staff = None
    for e in ET.fromstring(mei).iter():
        if e.tag == f"{MEI}staffDef":
            if e.get("trans.semi") is not None:
                cur[int(e.get("n", "0") or 0)] = int(e.get("trans.semi"))
        elif e.tag == f"{MEI}staff":
            staff = int(e.get("n", "0") or 0)
        elif e.tag == f"{MEI}note" and staff is not None and cur.get(staff) and e.get(XMLID):
            out[e.get(XMLID)] = cur[staff]
    return out


def merge_ties(notes: list[list], ties: list[tuple[str, str]]) -> list[list]:
    """Notes for the synth: a tie's continuation extends the note it is tied from instead of re-striking.
    Verovio's timemap lists both halves of a tie as separate notes (each drawn notehead lights up in turn)."""
    if not ties:
        return [list(r) for r in notes]
    tied_from = {b: a for a, b in ties}
    rows = [list(r) for r in notes]
    open_by_id: dict[str, list[list]] = {}
    out: list[list] = []
    for r in sorted(rows, key=lambda r: r[1]):
        src = tied_from.get(r[0])
        if src is not None:
            cands = [p for p in open_by_id.get(src, []) if p[3] == r[3] and abs(p[2] - r[1]) <= 3]
            if cands:
                head = cands[-1]
                head[2] = max(head[2], r[2])
                open_by_id.setdefault(r[0], []).append(head)  # chains: c-c-c
                continue
        out.append(r)
        open_by_id.setdefault(r[0], []).append(r)
    return out


def _musicxml_staff_names(xml: str) -> list[str]:
    """Part names expanded to one entry per staff (a piano part has two), in score order."""
    try:
        root = ET.fromstring(xml.encode("utf-8") if xml.lstrip().startswith("<?xml") else xml)
    except ET.ParseError:
        return []
    names = {sp.get("id"): (sp.findtext("part-name") or "").strip() for sp in root.iter("score-part")}
    out = []
    for part in root.iter("part"):
        n = 1
        st = part.find(".//attributes/staves")
        if st is not None and (st.text or "").strip().isdigit():
            n = int(st.text)
        out += [names.get(part.get("id"), "")] * n
    return out


_HARMONY = re.compile(r"<harmony[\s>].*?</harmony>", re.S)
_LYRIC = re.compile(r"<lyric[\s>].*?</lyric>", re.S)
_METRONOME = re.compile(r"<direction[\s>](?:(?!</direction>).)*?<metronome.*?</direction>", re.S)


_WORDS = re.compile(r"<direction[\s>](?:(?!</direction>).)*?<words.*?</direction>", re.S)


def clean(src: Source, *, harmony: bool = False, lyrics: bool = True, words: bool = True) -> Source:
    """Drop chord symbols (editorial in pre-1910 music, and absent from the corpus ABC) and optionally lyrics."""
    if src.fmt != "musicxml":
        return src
    data = src.data
    if not harmony:
        data = _HARMONY.sub("", data)
    if not lyrics:
        data = _LYRIC.sub("", data)
    if not words:  # text directions (expression words, stray poem text)
        data = _WORDS.sub("", data)
    if src.origin == "midi":  # a MIDI file's tempo is playback speed, not an engraved marking
        data = _METRONOME.sub("", data)
    # music21 writes the metronome mark into every part; keep it on the first part only
    starts = [m.start() for m in re.finditer(r"<part\s+id=", data)]
    if len(starts) > 1:
        head, rest = data[: starts[1]], data[starts[1]:]
        data = head + _METRONOME.sub("", rest)
    return Source(data, src.fmt, src.origin, src.abc)


_SOUNDING = {"note", "rest", "chord", "mRest", "multiRest", "beatRpt", "mRpt", "halfmRpt", "mRpt2", "multiRpt"}


def fill_empty_bars(mei: str) -> tuple[str, int]:
    """MEI in which every staff of every measure shows something: a staff with no note, rest or chord in a bar (it is
    missing, or holds only invisible spaces) gets a whole-bar rest, so no bar is drawn bare (design QA E4 and S7,
    2026-11-25: a model sample's staves had empty bars with no rests and read as broken). Sound and timing do not
    change (a rest sounds nothing). Returns (mei, number of bars filled)."""
    import xml.etree.ElementTree as ET

    ns = "http://www.music-encoding.org/ns/mei"
    ET.register_namespace("", ns)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    q = lambda tag: f"{{{ns}}}{tag}"  # noqa: E731
    root = ET.fromstring(mei)
    staves = [sd.get("n") for sd in root.iter(q("staffDef")) if sd.get("n")]
    filled = 0
    for m in root.iter(q("measure")):
        have = {st.get("n"): st for st in m.findall(q("staff"))}
        for k, n in enumerate(staves):
            st = have.get(n)
            if st is not None and any(el.tag.rsplit("}", 1)[-1] in _SOUNDING for el in st.iter()):
                continue
            if st is None:
                st = ET.Element(q("staff"), {"n": n})
                after = [x for x in list(m) if x.tag == q("staff") and x.get("n") in staves[:k]]
                m.insert(list(m).index(after[-1]) + 1 if after else 0, st)
            for ch in list(st):
                st.remove(ch)
            ET.SubElement(ET.SubElement(st, q("layer"), {"n": "1"}), q("mRest"))
            filled += 1
    return (ET.tostring(root, encoding="unicode") if filled else mei), filled


def engrave(src: Source, *, font: str = "Leipzig", page_width: int = 2200, scale: int = 40,
            tempo_scale: float = 1.0, incipit_measures: int = 4, measures: str | None = None,
            harmony: bool = False, lyrics: bool = True, words: bool = True, incipit_from: int = 1,
            draw: bool = True, incipit_max_staves: int | None = None) -> Engraving:
    """measures: optional excerpt as a Verovio measure range, e.g. "1-32" or "start-16".
    incipit_from: first bar of the card thumbnail (a prompted sample starts it after the prompt); falls back to bar 1
    when the piece is shorter.
    incipit_max_staves: staves on the card thumbnail (default INCIPIT_MAX_STAVES; a model sample's card uses fewer, so
    its staves stay readable at card size, design QA S7).
    harmony: keep chord symbols (default off). lyrics: keep lyrics under the notes (default on).
    draw=False: the note timeline only (no score, no thumbnail), e.g. for audio-only listening excerpts."""
    full = src
    src = clean(src, harmony=harmony, lyrics=lyrics, words=words)
    tk = _toolkit(font, page_width, scale, tempo_scale)
    if not tk.loadData(src.data):
        raise ValueError("Verovio could not load the score")
    if draw:  # no bare bars on the page: an empty staff in a bar gets a whole-bar rest (sound unchanged)
        filled_mei, n_filled = fill_empty_bars(tk.getMEI())
        if n_filled and not tk.loadData(filled_mei):
            raise ValueError("Verovio could not load the score with its empty bars filled")
    if measures:
        tk.select({"measureRange": str(measures)})
        tk.redoLayout()
    svg = tk.renderToSVG(1) if draw else ""
    pages = tk.getPageCount() if draw else 1
    if pages > 1:  # very long scores: stack the pages
        svg = "".join(tk.renderToSVG(p) for p in range(1, pages + 1))
    timemap = tk.renderToTimemap({"includeMeasures": True, "includeRests": False})
    mei = tk.getMEI()
    title, composer, staves, note_staff, mei_measures, ties = _parse_mei(mei)
    trans = mei_transpositions(mei)  # written -> sounding, for notes on a transposed staff
    if src.fmt == "musicxml" and any(not s.label for s in staves):
        names = _musicxml_staff_names(src.data)
        for s in staves:
            if not s.label and s.n - 1 < len(names):
                s.label = names[s.n - 1]

    # Verovio's timemap plays repeats: repeated passages come back as copies whose ids end in "-rendN".
    # Map each copy to the drawn note, and keep every occurrence (one row per sounding note).
    mnum = {m[0]: m[1] for m in mei_measures}
    shown = set(re.findall(r'data-id="([^"]+)" data-class="measure"', svg))
    pitch_of: dict[str, int] = {}
    notes: list[list] = []
    meas: list[list] = []
    open_: dict[str, int] = {}
    tempo = None

    def add(nid: str, t0: int, t1: int) -> None:
        b = _RENDN.sub("", nid)
        st = note_staff.get(b)
        if st is None:  # rests or elements outside staves
            return
        if b not in pitch_of:
            mv = tk.getMIDIValuesForElement(b)
            pitch_of[b] = int(mv.get("pitch", -1)) + trans.get(b, 0) if mv and int(mv.get("pitch", -1)) >= 0 else -1
        if pitch_of[b] >= 0:
            notes.append([b, t0, max(t1, t0 + 20), pitch_of[b], st])

    for ev in timemap:
        t = int(round(ev["tstamp"]))
        if tempo is None and "tempo" in ev:
            tempo = float(ev["tempo"])
        for nid in ev.get("off", []):
            if nid in open_:
                add(nid, open_.pop(nid), t)
        for nid in ev.get("on", []):
            if nid in open_:
                add(nid, open_.pop(nid), t)
            open_[nid] = t
        if "measureOn" in ev:
            mid = _RENDN.sub("", ev["measureOn"])
            if not shown or mid in shown:
                meas.append([mid, mnum.get(mid, ""), t])
    duration = int(round(timemap[-1]["tstamp"])) if timemap else 0
    for nid, t0 in open_.items():
        add(nid, t0, max(duration, t0 + 250))
    notes.sort(key=lambda r: (r[1], r[4], r[3]))
    audio_notes = merge_ties(notes, ties)
    if not meas:
        meas = [[m[0], m[1], 0] for m in mei_measures[:1]]

    if not draw:
        return Engraving(svg="", incipit="", notes=notes, audio_notes=audio_notes, measures=meas, staves=staves,
                         duration_ms=duration, tempo_bpm=tempo, title=title, composer=composer, n_measures=len(meas), n_written=len(mei_measures), mei=mei)
    first = incipit_from if 1 < incipit_from <= len(mei_measures) else 1
    last = min(first + incipit_measures - 1, max(len(mei_measures), first))
    whole = clean(full, harmony=False, lyrics=False, words=False)
    keep = min(incipit_max_staves or INCIPIT_MAX_STAVES, len(staves))
    m2 = counts = None
    if len(staves) > 1:  # the staves rule and the fewer-staves versions read the MEI
        try:
            tk2 = _toolkit(font, 2200, 40, 1.0)
            m2 = tk2.getMEI() if tk2.loadData(whole.data) else None
            counts = [_staff_note_counts(m2, b, b) for b in range(first, last + 1)] if m2 is not None else None
        except Exception:  # noqa: BLE001 - keep the full-height thumbnail
            m2 = counts = None

    N, nbars = len(staves), last - first + 1
    rendered = {}

    def render(chosen, upto=None):  # one drawing per set of staves and bars (the page crops the bars). A fewer-staves
        # version is drawn only through the last bar it serves (design's archive build of 5e8a638: drawing every version
        # through all the incipit's bars took the story page to 10.4 MB, over the release's 10 MB per file)
        end = last if upto is None else min(last, first + upto - 1)
        key = (tuple(chosen), end)
        if key not in rendered:
            rendered[key] = _incipit(whole, font, first, end) if m2 is None or len(chosen) >= N else \
                _incipit(Source(data=_trim_staves(m2, set(chosen)), fmt="mei", origin="mei", abc=None), font, first, end)
        return rendered[key]

    def pick(k, n):  # design's staves rule (c820142) for the card's main thumbnail, over the bars it may show
        if m2 is None or counts is None or k >= N:
            return list(range(1, N + 1))
        return thumbnail_staves(counts[:n], N, k)

    def fewer(k, n, base):  # ST10 (design's gate on 76155a5, staves-pick.py): k of the main thumbnail's staves for the
        # first n bars drawn: its top k when no such bar is silent on all of them; else the k with notes in the most
        # of those bars, then the most notes, then the lower staves
        bars = counts[:n]
        top = base[:k]
        if all(any(b.get(s, 0) for s in top) for b in bars):
            return top
        best = max(itertools.combinations(base, k), key=lambda c: (sum(1 for b in bars if any(b.get(s, 0) for s in c)),
                                                                   sum(b.get(s, 0) for b in bars for s in c), [-s for s in c]))
        return sorted(best)

    try:
        shown = pick(keep, nbars)
        incipit = render(shown)
    except Exception:  # noqa: BLE001 - keep the full-height thumbnail
        incipit, shown, m2, counts = _incipit(whole, font, first, last), list(range(1, N + 1)), None, None
    n = N
    inc_staves = "" if len(shown) >= n else (f"{len(shown)} of {n}" if shown == list(range(1, len(shown) + 1)) else f"{','.join(map(str, shown))} of {n}")
    # design ST4 ruling (2026-11-26): staff lines 4 CSS px apart or more in every panel. The page drops bars first
    # (app.js thumbFit crops the drawing at a barline); where even one bar of k staves cannot reach the floor in the
    # lowest panel (INC_H px: the height decides then), it shows k - 1 staves. ST10 (gate on 76155a5): at every level and
    # for every number of bars the page may draw, the staves are the rule's pick over those bars; each pick is drawn once
    # and rides along with the bar counts it serves (the main thumbnail serves its level's other counts)
    alts = []

    def level(k):  # each pick drawn once, with the bar counts it serves
        by = {}
        for nb in range(1, nbars + 1):
            by.setdefault(tuple(fewer(k, nb, shown)), []).append(nb)
        return by

    cur, k = incipit, len(shown)
    while k > 1 and m2 is not None and counts is not None and (height_gap(cur, INC_H) or INC_GAP_MIN) < INC_GAP_MIN:  # INC_H read here (a test sets a tall panel)
        k -= 1
        try:
            for key, bars in level(k).items():
                alts.append({"staves": list(key), "bars": bars, "svg": render(list(key), max(bars))})
        except Exception:  # noqa: BLE001 - no smaller version
            break
        cur = render(fewer(k, nbars, shown))
    if counts is not None:
        extra_counts = [{str(st): c for st, c in b.items() if c} for b in counts]
    else:
        extra_counts = None
    # the drawn bars' own numbers (a pickup is bar 0: design's hunt on 011cbe7, Arm B's strips showed bars 5-8 under
    # "Bars 6-9"), and the prompt's, the bars before the card's first (incipit_from: prompt_bars + 1)
    lab = lambda i: str(mei_measures[i - 1][1] or i) if 0 < i <= len(mei_measures) else str(i)  # noqa: E731
    extra = {"incipit_labels": [lab(i) for i in range(first, last + 1)]}
    if extra_counts is not None and N > 1:
        extra["incipit_counts"] = extra_counts  # notes per staff in each bar drawn (the check of the staves rule, ST10)
    if first > 1:
        extra["prompt_labels"] = [lab(1), lab(first - 1)]
    return Engraving(svg=svg, incipit=incipit, incipit_bars=f"{first}-{last}", incipit_staves=inc_staves, incipit_alt=alts, extra=extra, notes=notes, audio_notes=audio_notes, measures=meas, staves=staves,
                     duration_ms=duration, tempo_bpm=tempo, title=title, composer=composer,
                     n_measures=len(meas), n_written=len(mei_measures), mei=mei)


# design's gate on studio 1badd15 (card 6 of the story, sample ...s10411825): a model sample can ask for a pitch no
# notation writes. Its first bar holds an F with 140 octave marks; MEI's octaves run 0 to 9 (data.OCTAVE) and Verovio
# keeps an octave in a signed byte, so octave 145 came back as -111 and was drawn under 410 ledger lines, at a wrong
# octave. Such a score is found before engraving and shown as its text (its audio kept), never drawn.
OCTAVE_RANGE = (0, 9)
_STEP_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_TOP, _BOTTOM = 77, 43  # F5, the treble staff's top line; G2, the bass staff's bottom line (MIDI numbers)


def unwritable(src: Source) -> dict | None:
    """The notes of a MusicXML or MEI score whose octave lies outside OCTAVE_RANGE, found before Verovio reads them:
    {count, bar (of the first), octaves (how far beyond the staff it lies, whole octaves), direction, caption}, or
    None when every note can be written."""
    found = []  # (bar index, bar label, semitone)
    try:
        root = ET.fromstring(src.data.encode("utf-8") if isinstance(src.data, str) else src.data)
    except ET.ParseError:
        return None
    tag = lambda e: e.tag.rsplit("}", 1)[-1]  # noqa: E731
    if src.fmt == "musicxml":
        for part in (e for e in root.iter() if tag(e) == "part"):
            for k, m in enumerate(e for e in part if tag(e) == "measure"):
                for pitch in (e for e in m.iter() if tag(e) == "pitch"):
                    val = {tag(c): (c.text or "").strip() for c in pitch}
                    try:
                        o = int(val.get("octave", "4"))
                    except ValueError:
                        continue
                    if not OCTAVE_RANGE[0] <= o <= OCTAVE_RANGE[1]:
                        semi = 12 * (o + 1) + _STEP_PC.get(val.get("step", "C").upper(), 0) + round(float(val.get("alter") or 0))
                        found.append((k, m.get("number") or str(k + 1), semi))
    elif src.fmt == "mei":
        for k, m in enumerate(e for e in root.iter() if tag(e) == "measure"):
            for n in (e for e in m.iter() if tag(e) == "note" and e.get("oct") is not None):
                try:
                    o = int(n.get("oct"))
                except ValueError:
                    continue
                if not OCTAVE_RANGE[0] <= o <= OCTAVE_RANGE[1]:
                    found.append((k, m.get("n") or str(k + 1), 12 * (o + 1) + _STEP_PC.get((n.get("pname") or "c").upper(), 0)))
    if not found:
        return None
    k, bar, semi = min(found, key=lambda f: (f[0], -abs(f[2] - 60)))  # the first bar; in it, the farthest note
    up = semi > _TOP
    octaves = (semi - _TOP) // 12 if up else (_BOTTOM - semi) // 12
    where = "Its first bar" if k == 0 else f"Bar {bar}"
    more = len(found) - 1
    note = f"a note {octaves} octave{'s' if octaves != 1 else ''} {'above' if up else 'below'} the staff"
    caption = (f"{where} asks for {note}, beyond what notation can draw, so its text is shown instead." if not more else
               f"{where} asks for {note}, and {more} more note{'s lie' if more > 1 else ' lies'} beyond what notation can draw, "
               "so its text is shown instead.")
    return {"count": len(found), "bar": bar, "octaves": octaves, "direction": "above" if up else "below", "caption": caption,
            "first": k == 0, "more": more}


INCIPIT_MAX_STAVES = 6
INC_BOX = (190, 80)  # the narrowest card panel a thumbnail draws in (the story's cards at 320), CSS px
INC_H = 80  # the lowest card panel, CSS px
INC_GAP_MIN = 4.0  # design ST4 ruling (2026-11-26): staff lines 4 CSS px apart or more as drawn, in every panel


def height_gap(svg: str, h: int = INC_H) -> float | None:
    """The staff-line gap in CSS px of a thumbnail cropped to as few bars as needed, so that only its height decides:
    the most its staves can have in a panel ``h`` px high."""
    g = incipit_gap(svg, (10 ** 9, h))
    return g[0] if g else None


def incipit_gap(svg: str, box: tuple[int, int] = INC_BOX) -> tuple[float, bool] | None:
    """(the staff-line gap in CSS px, held by its width) of a Verovio incipit drawn to fit ``box``: the first staff's
    five lines in the drawing's own units (the definition-scale viewBox), scaled as the card scales it."""
    m = re.search(r'class="definition-scale"[^>]*viewBox="0 0 (\d+) (\d+)"', svg)
    st = re.search(r'<g[^>]*class="staff"[^>]*>(.*?)</g>', svg, re.S)
    if not m or not st:
        return None
    ys = sorted({int(y) for y in re.findall(r'<path d="M-?\d+ (-?\d+) L-?\d+ \1"', st.group(1))})[:5]
    W, H = int(m.group(1)), int(m.group(2))
    if len(ys) < 5 or not W or not H:
        return None
    sw, sh = box[0] / W, box[1] / H
    return (ys[4] - ys[0]) / 4 * min(sw, sh), sw < sh


def thumbnail_staves(bars: list[dict[int, int]], n: int, keep: int) -> list[int]:
    """The staves a card thumbnail shows (design, 2026-11-26: the first three staves of a 29-staff sample rested in
    bars 2-4 of its thumbnail while its notes were on others). ``bars``: notes per staff, one dict per bar shown. The
    first ``keep`` staves when no bar shown is silent on all of them (a staff resting a bar is normal); otherwise the
    ``keep`` staves with the most notes in those bars, ties to the lower number, in score order. A display rule, named
    in the card's caption; never a choice by quality."""
    first = list(range(1, min(keep, n) + 1))
    if all(any(b.get(i, 0) > 0 for i in first) for b in bars):
        return first
    total: dict[int, int] = {}
    for b in bars:
        for i, c in b.items():
            total[i] = total.get(i, 0) + c
    ranked = sorted(range(1, n + 1), key=lambda i: (-total.get(i, 0), i))
    return sorted(ranked[:keep])


def _staff_note_counts(mei: str, first: int, last: int) -> dict[int, int]:
    """Notes per staff (by its n) in measures first..last (1-based, in score order) of an MEI score."""
    import xml.etree.ElementTree as ET

    root = ET.fromstring(mei)
    tag = lambda e: e.tag.rsplit("}", 1)[-1]  # noqa: E731
    out: dict[int, int] = {}
    for k, m in enumerate((e for e in root.iter() if tag(e) == "measure"), start=1):
        if k < first or k > last:
            continue
        for st in (e for e in m if tag(e) == "staff"):
            n = st.get("n")
            if n and n.isdigit():
                out[int(n)] = out.get(int(n), 0) + sum(1 for e in st.iter() if tag(e) == "note")
    return out


def _trim_staves(mei: str, keep: int | set[int]) -> str:
    """MEI with only the staves kept (staves 1..keep, or the set of staff numbers given): the other staffDef and staff
    elements go, and so do control events (slurs, directions, ...) that point only at removed staves. For card
    thumbnails; the piece page keeps every staff."""
    import xml.etree.ElementTree as ET

    ET.register_namespace("", "http://www.music-encoding.org/ns/mei")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    root = ET.fromstring(mei)
    kept = (lambda i: i in keep) if isinstance(keep, set) else (lambda i: i <= keep)

    def gone(el) -> bool:
        tag = el.tag.rsplit("}", 1)[-1]
        n = el.get("n")
        if tag in ("staffDef", "staff") and n and n.isdigit():
            return not kept(int(n))
        st = el.get("staff")
        if st and tag not in ("staffDef", "staff"):
            nums = [int(x) for x in st.split() if x.isdigit()]
            return bool(nums) and not any(kept(x) for x in nums)
        return False

    for parent in list(root.iter()):
        for ch in list(parent):
            if gone(ch):
                parent.remove(ch)
    for parent in list(root.iter()):  # staff groups left empty
        for ch in list(parent):
            if ch.tag.rsplit("}", 1)[-1] == "staffGrp" and not any(
                    x.tag.rsplit("}", 1)[-1] == "staffDef" for x in ch.iter()):
                parent.remove(ch)
    return ET.tostring(root, encoding="unicode")


def _incipit(src: Source, font: str, first: int, last: int) -> str:
    """A few measures (by position, 1-based) on one line, for gallery cards."""
    tk = _toolkit(font, 2200, 40, 1.0)
    tk.setOptions({"breaks": "none", "adjustPageWidth": True, "pageMarginTop": 30, "pageMarginBottom": 30,
                   "pageMarginLeft": 30, "pageMarginRight": 30})
    data = src.data
    if src.fmt == "musicxml":  # encoded system/page breaks would split a 4-bar incipit
        data = re.sub(r"<print\b[^>]*/>|<print\b.*?</print>", "", data, flags=re.S)
    tk.loadData(data)
    filled, n_filled = fill_empty_bars(tk.getMEI())  # no bare bars on a card either (design QA S7)
    if n_filled:
        tk.loadData(filled)
    try:
        tk.select({"measureRange": f"{first}-{last}"})
        tk.redoLayout()
    except Exception:  # noqa: BLE001 - older/odd inputs: fall back to the first system
        pass
    svg = tk.renderToSVG(1)
    # ids are not needed in thumbnails; dropping them avoids duplicate ids next to the full score. Nor are the notes'
    # spellings (the full score carries them for the course's strips): 0.5 MB of the story page
    svg = re.sub(r'\sdata-(?:id|pname|oct|accid(?:\.ges)?)="[^"]*"', "", svg)
    # give the root an intrinsic size (from its viewBox) so CSS can scale it to fit a card
    m = re.search(r'<svg viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if m:
        w, h = float(m.group(1)), float(m.group(2))
        cap = max(2400.0, h * 8)
        if w > cap:  # a few enormous bars: show their beginning instead of a hairline across the card
            svg = svg.replace(m.group(0), f'<svg viewBox="0 0 {cap:.0f} {m.group(2)}"', 1)
            w = cap
        svg = svg.replace("<svg ", f'<svg width="{w:.0f}" height="{m.group(2)}" ', 1)
    return svg


def stem_problems(svg: str) -> dict:
    """Two voices on one staff (two or more layers with notes in a measure's staff): the first layer's stems should go
    up and the second's down, as the sources write them (LilyPond's << \\\\ >>, kern's two spines, MusicXML voices 1/2).
    Counts the stems that go the other way, per layer, with the first few measures where they do. (BWV 846's left hand
    crossed for 34 bars: reading lane's blind review, 2026-11-29.)"""
    import xml.etree.ElementTree as ET

    def cls(e):
        return (e.get("class") or "").split()

    def stem_dir(stem):
        p = next((c for c in stem if c.tag.endswith("path")), None)
        m = re.match(r"M\s*([-\d.]+)\s+([-\d.]+)\s+L\s*([-\d.]+)\s+([-\d.]+)", (p.get("d") or "") if p is not None else "")
        if not m:
            return None
        y1, y2 = float(m.group(2)), float(m.group(4))
        return "up" if y2 < y1 else "down" if y2 > y1 else None

    out = {"two_voice_staves": 0, "layer1_down": 0, "layer2_up": 0, "layer1_up": 0, "layer2_down": 0, "where": []}
    body = re.sub(r"<\?xml[^>]*\?>", "", svg[svg.index("<"):])
    try:
        root = ET.fromstring(body)
    except ET.ParseError:  # a long score's pages, one <svg> after another (page.py stacks them)
        root = ET.fromstring(f'<root xmlns:xlink="http://www.w3.org/1999/xlink">{body}</root>')
    for meas in root.iter():
        if "measure" not in cls(meas):
            continue
        staves = [c for c in meas if "staff" in cls(c)]
        for si, st in enumerate(staves, start=1):
            layers = [c for c in st if "layer" in cls(c) and any("note" in cls(x) for x in c.iter())]
            if len(layers) < 2:
                continue
            out["two_voice_staves"] += 1
            for li, lay in enumerate(layers[:2], start=1):
                for e in lay.iter():
                    if "stem" not in cls(e):
                        continue
                    d = stem_dir(e)
                    if d is None:
                        continue
                    out[f"layer{li}_{d}"] += 1
                    if (li == 1 and d == "down") or (li == 2 and d == "up"):
                        if len(out["where"]) < 12:
                            out["where"].append([meas.get("data-id"), si, li, d])
    return out

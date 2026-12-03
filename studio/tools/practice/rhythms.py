"""The reading-practice tool's rhythm catalogue (spec: handoff/plans/reading-practice-tool-spec.md 1.3 and 3.3;
interfaces: handoff/plans/practice-interfaces.md section 3): per level R1-R7, every bar the level's values make (or a
seeded draw of 48 of them), each engraved alone with Verovio as engrave.py does (Leipzig, its BASE_OPTIONS and the
incipit's one-line layout), with its onsets. Writes src/studio/web/modules/practice-rhythms.json:

    {levels: {R1: [{id, svg, onsetsBeats, durationsBeats, kinds, beatsPerBar, beatUnit, metre}], ...}, verovio}

- onsetsBeats and durationsBeats are in quarter notes in every metre (a quarter = 1, an eighth = 0.5, a dotted
  quarter = 1.5); beatsPerBar counts beatUnit ('quarter', or 'dotted-quarter' for 6/8 felt in two), the unit the
  page's tempo counts (MTTap.onsetsMs). durationsBeats lists every written value in order, kinds says what each is:
  n a struck note, r a rest, t a note tied from the one before (drawn, not struck). onsetsBeats are the n's starts.
- The staff: five-line treble, every note on B4 (the middle line: a neutral pitch, the rhythm alone to read), stems
  up (one voice, voice 1's way), beamed by the beat (a quarter; a dotted quarter in 6/8), clef and time signature on
  every bar. Fills and strokes are currentColor, so the page's light and dark both draw it. Notes keep their data-id
  and ties their data-startid/data-endid (a tie's end is drawn, not struck); Verovio's desc, style, ids it makes and
  page milestones are dropped. Glyph ids carry a per-bar suffix, so two bars on one page do not share ids.
- The levels (spec 1.3): R1 whole, half, quarter in 4/4 (no rests: the six bars there are); R2 + quarter rests and
  eighth pairs; R3 + dotted half, dotted quarter-eighth, eighth rests; R4 2/4 and 3/4 with R1-R3's values; R5
  sixteenths (2/4, 3/4, 4/4); R6 6/8 in two; R7 ties and syncopation (4/4, 3/4, 2/4). Every bar from R2 on holds its
  level's new element (R4: its metre) and at least two onsets; no two bars of a level tap alike (metre and onsets).
- Each bar's onsets are checked against Verovio's timemap of its engraving before it is written.

    nice -n 10 .venv/bin/python -I tools/practice/rhythms.py      (one core, a few seconds)
"""
from __future__ import annotations

import json
import random
import re
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/studio/web/modules/practice-rhythms.json"
PER_LEVEL = 48   # bars kept per level when it has more (spec: 40-80; 48 keeps the file under 1.5 MB)
SEED = 1909

Q, E, S = F(1), F(1, 2), F(1, 4)
METRE = {"4/4": (4, "quarter", F(4), Q), "3/4": (3, "quarter", F(3), Q), "2/4": (2, "quarter", F(2), Q),
         "6/8": (2, "dotted-quarter", F(3), F(3, 2))}  # beatsPerBar, beatUnit, bar length and beat in quarters


def n(d):
    return (F(d), "n")


def r(d):
    return (F(d), "r")


# cells: (name, events, where) - where(pos, bar) says where in the bar (in quarters) the cell may start
on_beat = lambda p, bar: p % 1 == 0  # noqa: E731


def halves(d):
    """On a beat, and in 4/4 not over the bar's middle (beat 3): a two-beat figure starts on beat 1 or 3 there."""
    return lambda p, bar: p % 1 == 0 and (bar != 4 or p + d <= 2 or p >= 2)


CELLS = {
    # one beat
    "q": ([n(Q)], on_beat), "qr": ([r(Q)], on_beat), "ee": ([n(E), n(E)], on_beat),
    "ere": ([r(E), n(E)], on_beat), "eer": ([n(E), r(E)], on_beat),
    "ssss": ([n(S)] * 4, on_beat), "ess": ([n(E), n(S), n(S)], on_beat), "sse": ([n(S), n(S), n(E)], on_beat),
    "des": ([n(F(3, 4)), n(S)], on_beat),
    # more than one beat: a half on beat 1, 2 or 3 of 4/4 (1 or 2 of 3/4, 1 of 2/4); a whole bar of 4/4; a dotted
    # half on beat 1 or 2 of 4/4, or the whole bar of 3/4; a dotted quarter-eighth on any beat with room, but not over
    # the middle of 4/4
    "h": ([n(2)], on_beat), "w": ([n(4)], lambda p, bar: p == 0),
    "dh": ([n(3)], lambda p, bar: p % 1 == 0 and (bar == 3 and p == 0 or bar == 4)),
    "dqe": ([n(F(3, 2)), n(E)], halves(2)),
    # syncopation (R7): eighth-quarter-eighth, the same after an eighth rest, an eighth then a dotted quarter
    "eqe": ([n(E), n(Q), n(E)], halves(2)), "erqe": ([r(E), n(Q), n(E)], halves(2)), "edq": ([n(E), n(F(3, 2))], halves(2)),
}
# 6/8, one dotted-quarter beat each: dotted quarter, quarter-eighth, eighth-quarter, three eighths, dotted-quarter
# rest, eighth rest and two eighths, quarter rest and eighth, eighth rest and quarter; dotted half for the bar
on_68 = lambda p, bar: p % F(3, 2) == 0  # noqa: E731
CELLS68 = {"dq": ([n(F(3, 2))], on_68), "qe": ([n(Q), n(E)], on_68), "eq": ([n(E), n(Q)], on_68),
           "eee": ([n(E)] * 3, on_68), "dqr": ([r(F(3, 2))], on_68), "eree": ([r(E), n(E), n(E)], on_68),
           "qre": ([r(Q), n(E)], on_68), "erq": ([r(E), n(Q)], on_68), "dh": ([n(3)], lambda p, bar: p == 0)}

R1 = ["w", "h", "q"]
R2 = R1 + ["qr", "ee"]
R3 = R2 + ["dh", "dqe", "ere", "eer"]
R5 = R3 + ["ssss", "ess", "sse", "des"]
R7 = R3 + ["eqe", "erqe", "edq"]
LEVELS = {  # cells, metres, the cells one of which every bar needs (None: none), min onsets
    "R1": (R1, ["4/4"], None, 1),
    "R2": (R2, ["4/4"], {"qr", "ee"}, 2),
    "R3": (R3, ["4/4"], {"dh", "dqe", "ere", "eer"}, 2),
    "R4": ([c for c in R3 if c != "w"], ["2/4", "3/4"], None, 2),
    "R5": (R5, ["2/4", "3/4", "4/4"], {"ssss", "ess", "sse", "des"}, 2),
    "R6": (list(CELLS68), ["6/8"], None, 2),
    "R7": (R7, ["4/4", "3/4", "2/4"], "tie-or-syncopation", 2),
}


def compose(names, cells, length):
    """Every way to fill `length` quarters with the cells, each where it may start: lists of cell names."""
    out = []

    def go(pos, acc):
        if pos == length:
            out.append(list(acc))
            return
        for c in names:
            ev, where = cells[c]
            d = sum(x for x, _ in ev)
            if pos + d <= length and where(pos, length):
                acc.append(c)
                go(pos + d, acc)
                acc.pop()
    go(F(0), [])
    return out


def events_of(seq, cells):
    return [e for c in seq for e in cells[c][0]]


def onsets(evs):
    t, out = F(0), []
    for d, k in evs:
        if k == "n":
            out.append(t)
        t += d
    return out


def syncopated(evs, beat):
    """A struck note off the beat that sounds over the next beat (ties included)."""
    t = F(0)
    starts = []
    for d, k in evs:
        starts.append(t)
        t += d
    for i, (d, k) in enumerate(evs):
        if k != "n" or starts[i] % beat == 0:
            continue
        end, j = starts[i] + d, i + 1
        while j < len(evs) and evs[j][1] == "t":
            end += evs[j][0]
            j += 1
        if (starts[i] // beat + 1) * beat < end:
            return True
    return False


def tie_variants(evs, beat):
    """The bar as written, and with one tie from a note into the next note where that next note starts on a beat
    (a value carried over the beat): the second note then sounds on, not struck."""
    yield evs
    t = F(0)
    for i, (d, k) in enumerate(evs[:-1]):
        t += d
        if k == "n" and evs[i + 1][1] == "n" and t % beat == 0:
            yield evs[:i + 1] + [(evs[i + 1][0], "t")] + evs[i + 2:]


TOK = {F(4): "w", F(3): "dh", F(2): "h", F(3, 2): "dq", Q: "q", F(3, 4): "de", E: "e", S: "s"}


def bar_id(level, metre, evs):
    toks = [("t" if k == "t" else "") + TOK[d] + ("r" if k == "r" else "") for d, k in evs]
    return f"{level}-{metre.replace('/', '')}-{'_'.join(toks)}"


def num(x: F):
    return int(x) if x.denominator == 1 else float(x)


def patterns() -> dict[str, list[dict]]:
    """Each level's bars, deterministic: every candidate in a seeded order, the first of each onset pattern kept, at
    most PER_LEVEL, listed by metre and then as drawn."""
    out = {}
    for lv, (names, metres, need, min_on) in LEVELS.items():
        rng = random.Random(f"{SEED}-{lv}")
        cand = []
        for m in metres:
            bpb, unit, length, beat = METRE[m]
            cells = CELLS68 if m == "6/8" else CELLS
            for seq in compose(names, cells, length):
                evs = events_of(seq, cells)
                variants = tie_variants(evs, beat) if need == "tie-or-syncopation" else [evs]
                for v in variants:
                    if len(onsets(v)) < min_on:
                        continue
                    if need == "tie-or-syncopation":
                        if not (any(k == "t" for _, k in v) or syncopated(v, beat)):
                            continue
                    elif need and not set(seq) & need:
                        continue
                    cand.append((m, v))
        rng.shuffle(cand)
        seen, kept = set(), []
        for m, v in cand:
            key = (m, tuple(onsets(v)))
            if key not in seen:
                seen.add(key)
                kept.append((m, v))
        if lv == "R7":  # both kinds well represented: tied and tie-less bars taken in turn
            tied = [x for x in kept if any(k == "t" for _, k in x[1])]
            plain = [x for x in kept if x not in tied]
            kept = [x for pair in zip(tied, plain) for x in pair] + tied[len(plain):] + plain[len(tied):]
        if len(metres) > 1:  # every metre of the level in the first PER_LEVEL
            by = {m: [x for x in kept if x[0] == m] for m in metres}
            kept = [x for grp in zip(*by.values()) for x in grp] + [x for m in metres for x in by[m][min(map(len, by.values())):]]
        kept = kept[:PER_LEVEL]
        kept.sort(key=lambda x: metres.index(x[0]))  # stable: by metre, then as drawn
        bars = []
        for m, v in kept:
            bpb, unit, *_ = METRE[m]
            bars.append({"id": bar_id(lv, m, v), "metre": m, "beatsPerBar": bpb, "beatUnit": unit,
                         "onsetsBeats": [num(t) for t in onsets(v)], "durationsBeats": [num(d) for d, _ in v],
                         "kinds": "".join(k for _, k in v)})
        out[lv] = bars
    return out


# ---- engraving
DUR = {F(4): ("1", 0), F(3): ("2", 1), F(2): ("2", 0), F(3, 2): ("4", 1), Q: ("4", 0), F(3, 4): ("8", 1), E: ("8", 0), S: ("16", 0)}


def mei(p: dict) -> str:
    """One bar of MEI: five-line treble, every note B4 stem up, beamed by the beat, ties as written."""
    cnt, unit = p["metre"].split("/")
    beat = METRE[p["metre"]][3]
    evs = [(F(d).limit_denominator(16), k) for d, k in zip(p["durationsBeats"], p["kinds"])]
    t, items = F(0), []
    for i, (d, k) in enumerate(evs):
        dur, dots = DUR[d]
        dot = f' dots="{dots}"' if dots else ""
        if k == "r":
            xml = f'<rest xml:id="r{i}" dur="{dur}"{dot}/>'
        else:
            xml = f'<note xml:id="n{i}" pname="b" oct="4" dur="{dur}"{dot} stem.dir="up"/>'
        group = t // beat if (t + d) <= (t // beat + 1) * beat else None  # an event over a beat stands alone
        items.append((xml, k != "r" and d < 1, group))
        t += d
    body, i = [], 0
    while i < len(items):  # beam each run of two or more flagged notes inside one beat
        j = i
        while j < len(items) and items[j][1] and items[j][2] is not None and items[j][2] == items[i][2]:
            j += 1
        if j - i >= 2:
            body.append("<beam>" + "".join(x[0] for x in items[i:j]) + "</beam>")
            i = j
        else:
            body.append(items[i][0])
            i += 1
    ties = "".join(f'<tie startid="#n{i - 1}" endid="#n{i}"/>' for i, (_, k) in enumerate(evs) if k == "t")
    return ('<?xml version="1.0" encoding="UTF-8"?><mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.0">'
            '<music><body><mdiv><score><scoreDef><staffGrp>'
            f'<staffDef n="1" lines="5" clef.shape="G" clef.line="2"><meterSig count="{cnt}" unit="{unit}"/></staffDef>'
            '</staffGrp></scoreDef><section><measure n="1"><staff n="1"><layer n="1">'
            + "".join(body) + "</layer></staff>" + ties + "</measure></section></score></mdiv></body></music></mei>")


def clean_svg(svg: str, suffix: str) -> str:
    """Verovio's SVG trimmed to what the bar needs, drawn in currentColor, its glyph ids made the bar's own."""
    m = re.match(r'<svg viewBox="([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)"[^>]* id="([^"]+)"[^>]*>', svg)
    assert m, svg[:200]
    vid = m.group(5)
    w, h = m.group(3), m.group(4)
    svg = svg[m.end():]
    svg = re.sub(r"<desc>.*?</desc>|<style[^>]*>.*?</style>", "", svg, flags=re.S)
    svg = svg.replace(f"-{vid}", f"-{suffix}")
    svg = re.sub(r'<svg class="definition-scale" color="black" font-family="[^"]*"', '<svg class="definition-scale"', svg)
    # page and system milestones, the section's placeholder, an empty key signature: nothing to draw
    svg = re.sub(r'<g [^>]*class="[^"]*(?:pageMilestone|systemMilestone|systemMilestoneEnd|pageMilestoneEnd)[^"]*"\s*/>', "", svg)
    svg = re.sub(r'<g [^>]*class="section placeholder systemMilestone"><ellipse[^>]*/></g>', "", svg)
    svg = re.sub(r'<g [^>]*class="keySig"\s*/>', "", svg)
    svg = re.sub(r'\sdata-(?:class|pname|oct|form)="[^"]*"', "", svg)
    # glyph paths in their shortest form (the same path: no space before a minus sign or around a command letter)
    svg = re.sub(r'(<path transform="scale\(1,-1\)" d=")([^"]*)"',
                 lambda mo: mo.group(1) + re.sub(r"\s*([A-Za-z])\s*", r"\1", re.sub(r"\s+(?=-)", "", mo.group(2))).strip() + '"', svg)

    def ids(mo):  # keep a note's data-id (ties name it); drop the rest
        tag = mo.group(0)
        return tag if re.search(r'class="note"', tag) else re.sub(r'\sdata-id="[^"]*"', "", tag)
    svg = re.sub(r"<g [^>]*>", ids, svg)
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" class="pr-rhythm" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            'fill="currentColor" stroke="currentColor">')
    return head + svg


def engrave_all(pats: dict[str, list[dict]]) -> tuple[dict, str]:
    import verovio

    from studio import engrave as E_

    tk = E_._toolkit("Leipzig", 2200, 40, 1.0)  # engrave.py's BASE_OPTIONS
    tk.setOptions({"breaks": "none", "adjustPageWidth": True, "pageMarginTop": 30, "pageMarginBottom": 30,
                   "pageMarginLeft": 30, "pageMarginRight": 30})  # its incipit's one-line layout
    out = {}
    for lv, bars in pats.items():
        rows = []
        for k, p in enumerate(bars):
            data = mei(p)
            if not tk.loadData(data):
                raise ValueError(f"Verovio could not load {p['id']}")
            svg = tk.renderToSVG(1)
            # the onsets Verovio plays: notes that start, less those a tie carries on
            tm = tk.renderToTimemap({"includeMeasures": False, "includeRests": False})
            ends = {f"n{i}" for i, c in enumerate(p["kinds"]) if c == "t"}
            heard = sorted({e["qstamp"] for e in tm for nid in e.get("on", []) if nid not in ends})
            assert heard == p["onsetsBeats"], (p["id"], heard, p["onsetsBeats"])
            rows.append(dict(p, svg=clean_svg(svg, f"{lv[1]}{k:02d}")))
        out[lv] = rows
    return out, verovio.toolkit().getVersion()


def main() -> int:
    pats = patterns()
    levels, ver = engrave_all(pats)
    keys = ["id", "svg", "onsetsBeats", "durationsBeats", "kinds", "beatsPerBar", "beatUnit", "metre"]
    levels = {lv: [{k: b[k] for k in keys} for b in bars] for lv, bars in levels.items()}
    doc = {"levels": levels, "verovio": ver,
           "units": "onsetsBeats and durationsBeats in quarter notes; beatsPerBar counts beatUnit, the unit the tempo counts",
           "staff": "five-line treble, every note B4, stems up"}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    counts = ", ".join(f"{lv} {len(b)}" for lv, b in levels.items())
    print(f"wrote {OUT.relative_to(ROOT)}: {counts}; {OUT.stat().st_size} bytes, Verovio {ver}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

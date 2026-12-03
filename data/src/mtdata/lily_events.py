"""LilyPond event log (scripts/v2/lily/mt-events.ly, *.mtev) -> MusicXML, for the Mutopia multi-voice path (option B).

LilyPond itself interprets the source: every note, rest and tie arrives with its spelled pitch, exact duration and
exact moment, and with the bar number and measure position of LilyPond's own Timing. This module only lays those
events out as MusicXML (one part per Staff, one <voice> per LilyPond Voice), so that the unchanged v1.4.2 gates can run
on it (canonical ABC, decoder round trip, independent note count, metre and tuplet grammar).

Nothing is repaired. A movement whose events cannot be laid out exactly raises LilyEventsError and is excluded:
  * a note that crosses a barline is split at the barline into tied notes, but only if every piece is a plain
    (optionally dotted) note value; a tuplet note across a barline is refused;
  * a key signature that is not a plain run of sharps or flats (modal/microtonal keyAlterations) is refused;
  * overlapping notes in one Voice that do not start together (not a chord) are refused.
Grace notes are dropped and counted (the canonical ABC drops them as well). Lyrics, dynamics, articulations and text
never reach the log.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from fractions import Fraction
from xml.sax.saxutils import escape

STEPS = "CDEFGAB"
TYPES = {0: "whole", 1: "half", 2: "quarter", 3: "eighth", 4: "16th", 5: "32nd", 6: "64th", 7: "128th", -1: "breve",
         -2: "long"}
SHARP_ORDER, FLAT_ORDER = "FCGDAEB", "BEADGCF"


class LilyEventsError(ValueError):
    pass


def _q(s: str) -> Fraction:
    n, _, d = s.partition("/")
    return Fraction(int(n), int(d or 1))


@dataclass
class Ev:
    tag: str            # N, R, MR, T, S
    staff: str
    voice: str
    bar: int
    mpos: Fraction
    moment: Fraction    # whole notes
    grace: Fraction
    f: list[str]

    @property
    def start(self) -> Fraction:     # measure start implied by LilyPond's own Timing
        return self.moment - self.mpos


@dataclass
class Movement:
    events: list[Ev] = field(default_factory=list)
    grace_dropped: int = 0


def parse(text: str) -> list[Movement]:
    movs: list[Movement] = []
    for ln in text.splitlines():
        if not ln.strip():
            continue
        p = ln.split("\t")
        if p[0] == "B":
            movs.append(Movement())
            continue
        if not movs:
            movs.append(Movement())
        ev = Ev(p[0], p[1], p[2], int(p[3]), _q(p[4]), _q(p[5]), _q(p[6]), p[7:])
        if ev.grace != 0 and ev.tag in ("N", "R"):
            movs[-1].grace_dropped += ev.tag == "N"
            continue
        movs[-1].events.append(ev)
    return [m for m in movs if any(e.tag == "N" for e in m.events)]


def event_note_count(mov: Movement) -> int:
    """Independent count: sounding (non-grace) note events in LilyPond's own log (chord tones each count)."""
    return sum(e.tag == "N" for e in mov.events)


# ----------------------------------------------------------------------------------------------- note values
def plain_value(length: Fraction) -> tuple[int, int] | None:
    """(log, dots) if `length` (whole notes) is a plain note value with at most 3 dots, else None."""
    for log in range(-2, 8):
        base = Fraction(1, 2 ** log) if log >= 0 else Fraction(2 ** -log)
        for dots in range(0, 4):
            if base * (2 - Fraction(1, 2 ** dots)) == length:
                return log, dots
    return None


def split_plain(length: Fraction) -> list[tuple[int, int, Fraction]]:
    """Greedy decomposition of `length` into plain values (largest first); raises if impossible."""
    out, rest = [], length
    while rest > 0:
        for log in range(-2, 12):
            base = Fraction(1, 2 ** log) if log >= 0 else Fraction(2 ** -log)
            if base <= rest:
                pv = None
                for dots in (3, 2, 1, 0):
                    v = base * (2 - Fraction(1, 2 ** dots))
                    if v <= rest:
                        pv = (log, dots, v)
                        break
                out.append(pv)
                rest -= pv[2]
                break
        else:
            raise LilyEventsError(f"cannot split {length} into note values")
        if len(out) > 8:
            raise LilyEventsError(f"cannot split {length} into note values")
    return out


# ---------------------------------------------------------------------------------------------- attributes
def fifths(keyalt: str) -> int:
    alts = {}
    for item in filter(None, keyalt.split(",")):
        step, a = item.split(":")
        alts[int(step)] = _q(a)
    if not alts:
        return 0
    names = {STEPS[s]: a for s, a in alts.items()}
    if all(a == Fraction(1, 2) for a in names.values()):
        order, sign = SHARP_ORDER, 1
    elif all(a == Fraction(-1, 2) for a in names.values()):
        order, sign = FLAT_ORDER, -1
    else:
        raise LilyEventsError(f"key signature not a plain run of sharps or flats: {keyalt}")
    n = len(names)
    if set(names) != set(order[:n]):
        raise LilyEventsError(f"key signature not in circle-of-fifths order: {keyalt}")
    return sign * n


def clef_xml(clef: str) -> str:
    glyph, _, pos = clef.partition(":")
    sign = {"clefs.G": "G", "clefs.F": "F", "clefs.C": "C", "clefs.percussion": "percussion"}.get(glyph, "G")
    line = 3 + int(pos or -2) // 2 if sign != "percussion" else 3   # staff position -2 -> line 2, 0 -> line 3
    return f"<clef><sign>{sign}</sign><line>{line}</line></clef>"


# -------------------------------------------------------------------------------------------------- layout
@dataclass
class Note:
    onset: Fraction
    length: Fraction
    log: int
    dots: int
    scale: Fraction
    pitch: tuple[int, int, Fraction] | None    # (octave, step, alter) or None for a rest
    tie_start: bool = False
    tie_stop: bool = False
    chord: bool = False
    measure_rest: bool = False

    @property
    def midi(self) -> int:
        o, s, a = self.pitch
        return 60 + 12 * o + [0, 2, 4, 5, 7, 9, 11][s] + int(a * 2)


def _voices(mov: Movement) -> dict[str, dict[str, list[Note]]]:
    """staff -> voice -> notes (chords grouped by onset), ties resolved."""
    staves: dict[str, dict[str, list[Note]]] = {}
    for e in mov.events:
        if e.tag not in ("N", "R", "MR", "T"):
            continue
        v = staves.setdefault(e.staff, {}).setdefault(e.voice, [])
        if e.tag == "N":
            o, s, a, log, dots, sc, ln = e.f[:7]
            v.append(Note(e.moment, _q(ln), int(log), int(dots), _q(sc), (int(o), int(s), _q(a))))
        elif e.tag == "R":
            log, dots, sc, ln = e.f[:4]
            v.append(Note(e.moment, _q(ln), int(log), int(dots), _q(sc), None))
        elif e.tag == "MR":
            v.append(Note(e.moment, _q(e.f[0]), 0, 0, Fraction(1), None, measure_rest=True))
        elif e.tag == "T":
            for n in reversed(v):
                if n.pitch is not None and n.onset <= e.moment < n.onset + n.length:
                    n.tie_start = True
                elif n.onset < e.moment:
                    break
    for sv in staves.values():
        for vid, notes in sv.items():
            notes.sort(key=lambda n: (n.onset, n.pitch is None, n.midi if n.pitch else 0))
            for i, n in enumerate(notes):
                if i and notes[i - 1].onset == n.onset and notes[i - 1].pitch is not None and n.pitch is not None:
                    if notes[i - 1].length != n.length:
                        raise LilyEventsError(f"chord tones of different lengths at {n.onset} in voice {vid}")
                    n.chord = True
            # a tie start resolves to the next note of the same pitch that begins where the tied note ends
            for i, n in enumerate(notes):
                if n.tie_start:
                    end = n.onset + n.length
                    nxt = [m for m in notes[i + 1:] if m.onset == end and m.pitch is not None and m.midi == n.midi]
                    if nxt:
                        nxt[0].tie_stop = True
                    else:
                        n.tie_start = False   # LilyPond draws no tie without a matching next note
            last_end = None
            for n in notes:
                if n.chord:
                    continue
                if last_end is not None and n.onset < last_end:
                    raise LilyEventsError(f"overlapping notes in voice {vid} at {n.onset}")
                last_end = n.onset + n.length
    return staves


def to_musicxml(mov: Movement, title: str = "") -> str:
    staves = _voices(mov)
    sigs: dict[str, list[tuple[Fraction, str, str, str]]] = {}
    for e in mov.events:
        if e.tag == "S":
            kv = dict(x.split("=", 1) for x in e.f if "=" in x)
            sigs.setdefault(e.staff, []).append((e.moment, kv.get("time", "4/4"), kv.get("keyalt", ""),
                                                 kv.get("clef", "clefs.G:-2")))
    first = min(n.onset for sv in staves.values() for v in sv.values() for n in v)
    # anacrusis: LilyPond 2.24 gives the pickup a negative measurePosition (its bar starts after the first moment),
    # older \partial forms a positive one (the bar starts before it). Either way the first bar begins at `first`.
    starts = sorted({max(e.start, first) for e in mov.events if e.tag in ("N", "R", "MR", "S")} | {first})
    end = max(n.onset + n.length for sv in staves.values() for v in sv.values() for n in v)
    if not starts:
        raise LilyEventsError("no events")
    # bars with no event start (inside a multi-measure rest, a long tied note): fill at the time-signature length
    allsig = sorted((t[0], t[1]) for v in sigs.values() for t in v) or [(first, "4/4")]

    def bar_len(at: Fraction) -> Fraction:
        ts = [t for m, t in allsig if m <= at] or [allsig[0][1]]
        n_, d_ = ts[-1].split("/")
        return Fraction(int(n_), int(d_))

    starts = [s for s in starts if s < end]
    filled = []
    for s, nxt in zip(starts, starts[1:] + [end]):
        filled.append(s)
        t, ln_ = s, bar_len(s)
        if s == first and starts and len(starts) > 1 and nxt - s < ln_:
            continue                                   # a short anacrusis bar: no filling inside it
        while t + ln_ < nxt:
            t += ln_
            filled.append(t)
    bounds = filled + [end]
    # divisions: per quarter note, the LCM of every denominator that occurs
    vals = [b * 4 for b in bounds] + [n.onset * 4 for sv in staves.values() for v in sv.values() for n in v] + \
        [n.length * 4 for sv in staves.values() for v in sv.values() for n in v]
    div = 1
    for x in vals:
        div = div * x.denominator // math.gcd(div, x.denominator)
    if div > 100000:
        raise LilyEventsError(f"divisions {div} too fine")

    def dur(x: Fraction) -> int:
        return int(x * 4 * div)

    parts_xml, plist = [], []
    for pi, (sid, sv) in enumerate(staves.items(), 1):
        plist.append(f'<score-part id="P{pi}"><part-name>{pi}</part-name></score-part>')
        ss = sorted(sigs.get(sid, []), key=lambda t: t[0])
        measures = []
        last_attr = (None, None, None)
        for mi, (m0, m1) in enumerate(zip(bounds[:-1], bounds[1:]), 1):
            cur = [t for t in ss if t[0] <= m0] or ss[:1] or [(m0, "4/4", "", "clefs.G:-2")]
            _, ts, ka, cl = cur[-1]
            num, den = ts.split("/")
            full = Fraction(int(num), int(den))
            implicit = ' implicit="yes"' if m1 - m0 != full else ""
            body = []
            attr = []
            if mi == 1:
                attr.append(f"<divisions>{div}</divisions>")
            if (ts, ka, cl) != last_attr:
                if ka != last_attr[1]:
                    attr.append(f"<key><fifths>{fifths(ka)}</fifths></key>")
                if ts != last_attr[0]:
                    attr.append(f"<time><beats>{num}</beats><beat-type>{den}</beat-type></time>")
                if cl != last_attr[2]:
                    attr.append(clef_xml(cl))
                last_attr = (ts, ka, cl)
            if attr:
                body.append("<attributes>" + "".join(attr) + "</attributes>")
            first_voice = True
            for vn, (vid, notes) in enumerate(sv.items(), 1):
                pieces = _measure_pieces(notes, m0, m1)
                if not any(p.pitch is not None or p.measure_rest for p in pieces):
                    continue
                if not first_voice:
                    body.append(f"<backup><duration>{dur(m1 - m0)}</duration></backup>")
                first_voice = False
                cursor = m0
                for p in pieces:
                    if p.chord:
                        body.append(_note_xml(p, vn, dur, chord=True))
                        continue
                    if p.onset > cursor:
                        body.append(f"<forward><duration>{dur(p.onset - cursor)}</duration></forward>")
                    body.append(_note_xml(p, vn, dur))
                    cursor = p.onset + p.length
            measures.append(f'<measure number="{mi}"{implicit}>' + "".join(body) + "</measure>")
        parts_xml.append(f'<part id="P{pi}">' + "".join(measures) + "</part>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<score-partwise version="3.1">'
            + (f"<work><work-title>{escape(title)}</work-title></work>" if title else "")
            + "<part-list>" + "".join(plist) + "</part-list>" + "".join(parts_xml) + "</score-partwise>\n")


def _measure_pieces(notes: list[Note], m0: Fraction, m1: Fraction) -> list[Note]:
    """The parts of each note that fall in [m0, m1); a note across the barline is split into tied plain values."""
    out = []
    for n in notes:
        a, b = n.onset, n.onset + n.length
        if b <= m0 or a >= m1:
            continue
        if n.measure_rest:
            out.append(Note(m0, m1 - m0, 0, 0, Fraction(1), None, measure_rest=True))
            continue
        lo, hi = max(a, m0), min(b, m1)
        if lo == a and hi == b:
            out.append(n)
            continue
        if n.scale != 1:
            raise LilyEventsError(f"tuplet note across a barline at {n.onset}")
        segs = split_plain(hi - lo)
        t = lo
        for k, (log, dots, v) in enumerate(segs):
            first, last = (t == a), (t + v == b)
            out.append(Note(t, v, log, dots, Fraction(1), n.pitch,
                            tie_start=(n.pitch is not None and (not last or n.tie_start)),
                            tie_stop=(n.pitch is not None and (not first or n.tie_stop))))
            t += v
    # chord tones (split or not) must follow each other: order by onset, then re-derive the chord flags
    out.sort(key=lambda p: (p.onset, p.pitch is None, p.midi if p.pitch else 0))
    for i, p in enumerate(out):
        prev = out[i - 1] if i else None
        p.chord = bool(prev and prev.onset == p.onset and prev.pitch is not None and p.pitch is not None
                       and prev.length == p.length)
    return out


def _note_xml(n: Note, voice: int, dur, chord: bool = False) -> str:
    x = ["<note>"]
    if chord:
        x.append("<chord/>")
    if n.pitch is None:
        x.append('<rest measure="yes"/>' if n.measure_rest else "<rest/>")
    else:
        o, s, a = n.pitch
        alter = int(a * 2) if a.denominator in (1, 2) and (a * 2).denominator == 1 else None
        if alter is None:
            raise LilyEventsError(f"microtonal alteration {a}")
        x.append(f"<pitch><step>{STEPS[s]}</step>" + (f"<alter>{alter}</alter>" if alter else "")
                 + f"<octave>{o + 4}</octave></pitch>")
    x.append(f"<duration>{dur(n.length)}</duration>")
    if n.tie_stop:
        x.append('<tie type="stop"/>')
    if n.tie_start:
        x.append('<tie type="start"/>')
    x.append(f"<voice>{voice}</voice>")
    if not n.measure_rest:
        if n.log not in TYPES:
            raise LilyEventsError(f"note value log {n.log}")
        x.append(f"<type>{TYPES[n.log]}</type>" + "<dot/>" * n.dots)
        if n.scale != 1:
            x.append(f"<time-modification><actual-notes>{n.scale.denominator}</actual-notes>"
                     f"<normal-notes>{n.scale.numerator}</normal-notes></time-modification>")
    if n.tie_start or n.tie_stop:
        x.append("<notations>" + ('<tied type="stop"/>' if n.tie_stop else "")
                 + ('<tied type="start"/>' if n.tie_start else "") + "</notations>")
    x.append("</note>")
    return "".join(x)

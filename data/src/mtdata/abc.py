"""Canonical interleaved ABC (docs/ARCHITECTURE.md "Canonical score text").

music21 Score -> ABC 2.1 text with:
  * header fields only ``X:1``, ``M:``, ``L:1/8``, ``K:`` and one ``V:n`` line per voice (with ``clef=`` only);
  * one bar per line, every voice of that bar on the line: ``[V:1] ... |[V:2] ... |``;
  * notes, rests, chords, ties, tuplets, barlines and repeats, inline ``[M:]``/``[K:]`` changes. Nothing else:
    no titles, lyrics, chord symbols, text, dynamics, ornaments, fingerings, tempo or grace notes (grace notes and
    ornaments are dropped and counted, because v1 keeps only pitch, rhythm and metre);
  * ``K:`` encodes the key *signature* only, as its major-key name (no mode inference, which would be analysis);
  * every accidental is written explicitly whenever the sounding pitch differs from what the key signature and
    earlier accidentals in the same bar and octave imply (ABC 2.1 bar-scoped accidentals), so the text is exact.

Determinism: the same Score always yields the same text. ``decode_events`` re-reads canonical ABC independently of
music21 for the round-trip check; ``events_from_score`` extracts the same event list from the source Score.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction

from music21 import bar, chord, clef, harmony, key, meter, note, stream


def _sounding(elems):
    """Notes, rests and chords only: chord symbols (harmony.Harmony, a zero-length Chord subclass that music21 lists
    among notesAndRests) are editorial text and never part of the canonical score."""
    return [e for e in elems if not isinstance(e, harmony.Harmony)]

UNIT = Fraction(1, 2)  # L:1/8 expressed in quarter lengths
STEP_ORDER = "CDEFGAB"
SHARP_ORDER = "FCGDAEB"
MAJOR_BY_SHARPS = {
    -7: "Cb", -6: "Gb", -5: "Db", -4: "Ab", -3: "Eb", -2: "Bb", -1: "F", 0: "C",
    1: "G", 2: "D", 3: "A", 4: "E", 5: "B", 6: "F#", 7: "C#",
}
SHARPS_BY_MAJOR = {v: k for k, v in MAJOR_BY_SHARPS.items()}
MAX_VOICES = 32


class CanonError(Exception):
    """The score cannot be written faithfully in the canonical subset; the work is skipped and counted."""


@dataclass
class Stats:
    notes: int = 0
    rests: int = 0
    bars: int = 0
    voices: int = 0
    dropped_grace: int = 0
    dropped_chord_symbols: int = 0
    dropped_text: int = 0


# ---------------------------------------------------------------------------------------------- helpers


def key_alters(sharps: int | None) -> dict[str, int]:
    """Step -> alter implied by a key signature with ``sharps`` (negative = flats)."""
    alters = {s: 0 for s in STEP_ORDER}
    if not sharps:
        return alters
    if sharps > 0:
        for s in SHARP_ORDER[:sharps]:
            alters[s] = 1
    else:
        for s in reversed(SHARP_ORDER[len(SHARP_ORDER) + sharps:]):
            alters[s] = -1
    return alters


def fmt_len(units: Fraction) -> str:
    """Duration in units of L:1/8 -> ABC length suffix ('' for 1, '2', '/2', '3/2', ...)."""
    if units <= 0:
        raise CanonError(f"non-positive duration {units}")
    if units.denominator & (units.denominator - 1):
        raise CanonError(f"non-dyadic written duration {units}")
    if units == 1:
        return ""
    if units.denominator == 1:
        return str(units.numerator)
    num = "" if units.numerator == 1 else str(units.numerator)
    return f"{num}/{units.denominator}"


def abc_pitch_name(step: str, octave: int) -> str:
    """Step + octave (C4 = middle C) -> ABC letter with octave marks, no accidental."""
    if octave >= 5:
        return step.lower() + "'" * (octave - 5)
    return step.upper() + "," * (4 - octave)


ACC_TEXT = {-2: "__", -1: "_", 0: "=", 1: "^", 2: "^^"}


def clef_name(c: clef.Clef | None) -> str:
    if c is None:
        return "treble"
    if isinstance(c, clef.PercussionClef):
        raise CanonError("percussion clef")
    sign, line = getattr(c, "sign", "G"), getattr(c, "line", 2)
    octave = getattr(c, "octaveChange", 0)
    if sign == "F":
        return "bass"
    if sign == "C":
        return {1: "soprano", 2: "mezzosoprano", 3: "alto", 4: "tenor", 5: "baritone"}.get(line, "alto")
    if sign == "G" and octave == -1:
        return "treble-8"
    return "treble"


# ---------------------------------------------------------------------------------------------- voices


@dataclass
class VoiceStream:
    """One ABC voice: a list of measures (each a list of music21 elements), aligned by measure index."""
    clef: str
    measures: list[list] = field(default_factory=list)
    meta: list[dict] = field(default_factory=list)  # per measure: barlines, time sig, key sig


def split_voices(score: stream.Score) -> list[VoiceStream]:
    parts = list(score.parts) if hasattr(score, "parts") and len(score.parts) else [score]
    voices: list[VoiceStream] = []
    n_measures = None
    for part in parts:
        measures = list(part.getElementsByClass(stream.Measure))
        if not measures:
            part = part.makeMeasures()
            measures = list(part.getElementsByClass(stream.Measure))
        if not measures:
            continue
        if n_measures is None:
            n_measures = len(measures)
        elif len(measures) != n_measures:
            raise CanonError(f"parts have different measure counts ({n_measures} vs {len(measures)})")
        # number of voices inside this part = max voices in any measure (at least 1)
        nv = max([len(m.voices) for m in measures] + [1])
        first_clef = part.recurse().getElementsByClass(clef.Clef).first()
        cname = clef_name(first_clef)
        part_voices = [VoiceStream(clef=cname) for _ in range(nv)]
        for m in measures:
            meta = {
                "left": m.leftBarline,
                "right": m.rightBarline,
                "ts": m.timeSignature,
                "ks": m.keySignature,
                "dur": Fraction(m.barDuration.quarterLength).limit_denominator(1024)
                if m.timeSignature is not None or m.barDuration is not None else None,
            }
            if len(m.voices):
                vlist = list(m.voices)
                direct = _sounding([e for e in m.notesAndRests if e.activeSite is m])
                for i in range(nv):
                    elems = _sounding(list(vlist[i].notesAndRests)) if i < len(vlist) else []
                    if i == 0 and direct:
                        elems = sorted(direct + elems, key=lambda e: e.offset)
                    part_voices[i].measures.append(elems)
                    part_voices[i].meta.append(meta)
            else:
                elems = _sounding(list(m.notesAndRests))
                part_voices[0].measures.append(elems)
                part_voices[0].meta.append(meta)
                for i in range(1, nv):
                    part_voices[i].measures.append([])
                    part_voices[i].meta.append(meta)
        voices.extend(part_voices)
    # drop voices that never sound a note (kern spine splits, empty staves): they carry no information
    voices = [v for v in voices if any(not isinstance(e, note.Rest) and not e.duration.isGrace
                                       for m in v.measures for e in m)]
    if not voices:
        raise CanonError("no measures")
    if len(voices) > MAX_VOICES:
        raise CanonError(f"{len(voices)} voices > {MAX_VOICES}")
    return voices


# ---------------------------------------------------------------------------------------------- encoder


def _measure_length(meta: dict, elems: list) -> Fraction:
    total = Fraction(0)
    for e in elems:
        if e.duration.isGrace:
            continue
        total += Fraction(e.duration.quarterLength).limit_denominator(1024)
    return total


def _barline_right(b) -> str:
    if b is None:
        return "|"
    if isinstance(b, bar.Repeat) and b.direction == "end":
        return ":|"
    t = getattr(b, "type", "regular")
    if t in ("final", "heavy-light", "light-heavy"):
        return "|]"
    if t in ("double", "light-light"):
        return "||"
    return "|"


def _barline_left(b) -> str:
    if isinstance(b, bar.Repeat) and b.direction == "start":
        return "|:"
    return ""


class _BarState:
    def __init__(self, sig: dict[str, int]):
        self.sig = sig
        self.acc: dict[tuple[str, int], int] = {}

    def token(self, p) -> str:
        step, octave = p.step, p.octave if p.octave is not None else 4
        alter = int(p.accidental.alter) if p.accidental is not None else 0
        if p.accidental is not None and p.accidental.alter != int(p.accidental.alter):
            raise CanonError("microtonal accidental")
        implied = self.acc.get((step, octave), self.sig[step])
        prefix = ""
        # explicit whenever the note differs from the key signature OR from what an earlier accidental in the bar
        # implies: correct under ABC 2.1 bar scoping and also for readers that do not carry accidentals
        if alter != implied or alter != self.sig[step]:
            if alter not in ACC_TEXT:
                raise CanonError(f"alter {alter}")
            prefix = ACC_TEXT[alter]
            self.acc[(step, octave)] = alter
        return prefix + abc_pitch_name(step, octave)


def _tuplet_ratio(e) -> tuple[int, int] | None:
    tups = e.duration.tuplets
    if not tups:
        return None
    if len(tups) > 1:
        raise CanonError("nested tuplets")
    t = tups[0]
    return int(t.numberNotesActual), int(t.numberNotesNormal)


def encode_measure(elems: list, sig: dict[str, int], stats: Stats) -> str:
    """Notes/rests of one voice in one bar -> ABC body (no barlines)."""
    state = _BarState(sig)
    out: list[str] = []
    i = 0
    graces = sum(1 for e in elems if e.duration.isGrace)
    stats.dropped_grace += graces
    elems = [e for e in elems if not e.duration.isGrace]
    while i < len(elems):
        e = elems[i]
        ratio = _tuplet_ratio(e)
        if ratio is None:
            out.append(_encode_one(e, Fraction(1), state, stats))
            i += 1
            continue
        # group consecutive notes with the same tuplet ratio until the group fills its normal-time span
        p, q = ratio
        span = Fraction(e.duration.tuplets[0].totalTupletLength()).limit_denominator(1024)
        group, acc = [], Fraction(0)
        while i < len(elems) and _tuplet_ratio(elems[i]) == ratio and acc < span:
            group.append(elems[i])
            acc += Fraction(elems[i].duration.quarterLength).limit_denominator(1024)
            i += 1
        if acc != span:
            # cannot group cleanly: give every note its own exact (p:q:1 prefix
            for g in group:
                out.append(f"({p}:{q}:1" + _encode_one(g, Fraction(p, q), state, stats))
            continue
        r = len(group)
        head = f"({p}" if (q == {2: 3, 3: 2, 4: 3, 6: 2}.get(p, -1) and r == p) else f"({p}:{q}:{r}"
        body = [_encode_one(g, Fraction(p, q), state, stats) for g in group]
        out.append(head + body[0])
        out.extend(body[1:])
    return " ".join(_join_beams(out))


def _join_beams(tokens: list[str]) -> list[str]:
    # canonical spacing: one space between every note/rest/chord token (no beam grouping)
    return tokens


def _encode_one(e, scale: Fraction, state: _BarState, stats: Stats) -> str:
    ql = Fraction(e.duration.quarterLength).limit_denominator(1024)
    written = ql * scale / UNIT
    length = fmt_len(written)
    if isinstance(e, note.Rest):
        stats.rests += 1
        return "z" + length
    tie = ""
    if isinstance(e, chord.Chord):
        pitches = sorted(e.pitches, key=lambda p: p.ps)
        if not pitches:
            raise CanonError("empty chord")
        toks = []
        for p in pitches:
            toks.append(state.token(p))
        stats.notes += len(pitches)
        if e.tie is not None and e.tie.type in ("start", "continue"):
            tie = "-"
        if len(toks) == 1:
            return toks[0] + length + tie
        return "[" + "".join(toks) + "]" + length + tie
    if isinstance(e, note.Note):
        stats.notes += 1
        if e.tie is not None and e.tie.type in ("start", "continue"):
            tie = "-"
        return state.token(e.pitch) + length + tie
    raise CanonError(f"unsupported element {type(e).__name__}")


def score_to_abc(score: stream.Score) -> tuple[str, Stats]:
    """Encode a music21 Score as canonical interleaved ABC. Raises CanonError when it cannot be exact."""
    stats = Stats()
    voices = split_voices(score)
    stats.voices = len(voices)
    stats.dropped_chord_symbols = len(list(score.recurse().getElementsByClass("Harmony")))
    n = len(voices[0].measures)

    first = voices[0].meta[0] if n else {}
    ts0 = first.get("ts")
    ks0 = first.get("ks")
    sharps0 = ks0.sharps if ks0 is not None else 0
    header = ["X:1", f"M:{ts0.ratioString if ts0 is not None else 'none'}", "L:1/8"]
    header.append(f"K:{MAJOR_BY_SHARPS.get(sharps0, 'C')}")
    for i, v in enumerate(voices, 1):
        header.append(f"V:{i} clef={v.clef}")

    cur_ts = [ts0.ratioString if ts0 is not None else None] * len(voices)
    cur_ks = [sharps0] * len(voices)
    lines: list[str] = []
    for mi in range(n):
        segs = []
        for vi, v in enumerate(voices):
            meta = v.meta[mi]
            inline = ""
            ts, ks = meta.get("ts"), meta.get("ks")
            # a voice whose own metre or key signature differs from the header (also in bar 1, e.g. transposing
            # instruments) gets an inline field at the start of that bar
            if ts is not None and ts.ratioString != cur_ts[vi]:
                cur_ts[vi] = ts.ratioString
                inline += f"[M:{ts.ratioString}]"
            if ks is not None and ks.sharps != cur_ks[vi]:
                if ks.sharps not in MAJOR_BY_SHARPS:
                    raise CanonError(f"key signature {ks.sharps}")
                cur_ks[vi] = ks.sharps
                inline += f"[K:{MAJOR_BY_SHARPS[ks.sharps]}]"
            elems = v.measures[mi]
            if not elems:
                # empty secondary voice in this bar: fill with an invisible-free plain rest of the bar length
                dur = _measure_length(meta, voices[0].measures[mi]) if voices[0].measures[mi] else None
                if not dur:
                    dur = Fraction(meta["dur"]) if meta.get("dur") else Fraction(4)
                body = "z" + fmt_len(dur / UNIT)
                stats.rests += 1
            else:
                body = encode_measure(elems, key_alters(cur_ks[vi]), stats)
            segs.append(f"[V:{vi + 1}]{_barline_left(meta['left'])}{inline}{body}{_barline_right(meta['right'])}")
        lines.append("".join(segs))
    stats.bars = n
    if stats.notes == 0:
        raise CanonError("no notes")
    return "\n".join(header + lines) + "\n", stats


# ---------------------------------------------------------------------------------------------- decoder (round trip)

_TOKEN = re.compile(
    r"\[V:(?P<voice>\d+)\]|\[(?P<field>[MK]):(?P<fval>[^\]]+)\]|(?P<bar>\|\]|\|\||:\||\|:|\|)"
    r"|\((?P<tp>\d+)(?::(?P<tq>\d+):(?P<tr>\d+))?"
    r"|(?P<chord>\[(?:(?:\^\^|\^|__|_|=)?[A-Ga-g][,']*)+\])(?P<clen>\d*(?:/\d*)?)(?P<ctie>-?)"
    r"|(?P<acc>\^\^|\^|__|_|=)?(?P<step>[A-Ga-gz])(?P<oct>[,']*)(?P<len>\d*(?:/\d*)?)(?P<tie>-?)"
    r"|(?P<space>\s+)"
)
_PITCH = re.compile(r"(\^\^|\^|__|_|=)?([A-Ga-g])([,']*)")
_ACC_VAL = {"^^": 2, "^": 1, "=": 0, "_": -1, "__": -2}
_SEMI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def _parse_len(s: str) -> Fraction:
    if not s:
        return Fraction(1)
    if "/" in s:
        num, den = s.split("/")
        return Fraction(int(num) if num else 1, int(den) if den else 2)
    return Fraction(int(s))


def decode_events(abc_text: str) -> dict[int, list[tuple]]:
    """Canonical ABC -> {voice: [(onset_ql, midi or None, dur_ql, tie_start), ...]} (rests have midi None)."""
    lines = abc_text.strip().split("\n")
    sharps = 0
    body = []
    for ln in lines:
        if re.match(r"^[XMLV]:", ln):
            continue
        if ln.startswith("K:"):
            sharps = SHARPS_BY_MAJOR[ln[2:].strip()]
            continue
        body.append(ln)
    out: dict[int, list[tuple]] = {}
    ks: dict[int, int] = {}
    onset: dict[int, Fraction] = {}
    voice = 1
    bar_acc: dict[tuple[int, str, int], int] = {}
    tup_left, tup_scale = 0, Fraction(1)

    def pitch_midi(acc, letter, octs, v):
        step = letter.upper()
        octave = 4 if letter.isupper() else 5
        octave += octs.count("'") - octs.count(",")
        k = (v, step, octave)
        if acc:
            bar_acc[k] = _ACC_VAL[acc]
        alter = bar_acc.get(k, key_alters(ks.get(v, sharps))[step])
        return 12 * (octave + 1) + _SEMI[step] + alter

    for ln in body:
        pos = 0
        while pos < len(ln):
            m = _TOKEN.match(ln, pos)
            if not m:
                raise CanonError(f"decode: cannot parse at {ln[pos:pos + 20]!r}")
            pos = m.end()
            if m.group("voice"):
                voice = int(m.group("voice"))
                out.setdefault(voice, [])
                onset.setdefault(voice, Fraction(0))
                for k in [k for k in bar_acc if k[0] == voice]:
                    del bar_acc[k]
            elif m.group("field"):
                if m.group("field") == "K":
                    ks[voice] = SHARPS_BY_MAJOR[m.group("fval")]
            elif m.group("bar"):
                for k in [k for k in bar_acc if k[0] == voice]:
                    del bar_acc[k]
            elif m.group("tp"):
                p = int(m.group("tp"))
                q = int(m.group("tq")) if m.group("tq") else {2: 3, 3: 2, 4: 3, 6: 2}[p]
                r = int(m.group("tr")) if m.group("tr") else p
                tup_left, tup_scale = r, Fraction(q, p)
            elif m.group("chord") or m.group("step"):
                if m.group("chord"):
                    dur = _parse_len(m.group("clen")) * UNIT
                    midis = tuple(sorted(pitch_midi(a, l, o, voice) for a, l, o in _PITCH.findall(m.group("chord"))))
                    tie = bool(m.group("ctie"))
                elif m.group("step") == "z":
                    dur, midis, tie = _parse_len(m.group("len")) * UNIT, None, False
                else:
                    dur = _parse_len(m.group("len")) * UNIT
                    midis = (pitch_midi(m.group("acc"), m.group("step"), m.group("oct"), voice),)
                    tie = bool(m.group("tie"))
                if tup_left:
                    dur *= tup_scale
                    tup_left -= 1
                out[voice].append((onset[voice], midis, dur, tie))
                onset[voice] += dur
    return out


def events_from_voices(voices: list[VoiceStream]) -> dict[int, list[tuple]]:
    """Same event list as decode_events, taken from the music21 objects (grace notes dropped)."""
    out: dict[int, list[tuple]] = {}
    for vi, v in enumerate(voices, 1):
        t = Fraction(0)
        evs = []
        for mi, elems in enumerate(v.measures):
            if not elems:
                ref = voices[0].measures[mi]
                dur = _measure_length(v.meta[mi], ref) if ref else None
                if not dur:
                    dur = Fraction(v.meta[mi]["dur"]) if v.meta[mi].get("dur") else Fraction(4)
                evs.append((t, None, dur, False))
                t += dur
                continue
            for e in elems:
                if e.duration.isGrace:
                    continue
                d = Fraction(e.duration.quarterLength).limit_denominator(1024)
                if isinstance(e, note.Rest):
                    evs.append((t, None, d, False))
                else:
                    ps = e.pitches
                    tie = e.tie is not None and e.tie.type in ("start", "continue")
                    evs.append((t, tuple(sorted(int(round(p.ps)) for p in ps)), d, tie))
                t += d
        out[vi] = evs
    return out


def roundtrip_ok(score: stream.Score, abc_text: str) -> tuple[bool, str]:
    """Decode the ABC independently and compare with the source events. Returns (ok, reason)."""
    try:
        a = decode_events(abc_text)
    except Exception as exc:  # noqa: BLE001
        return False, f"decode error: {exc}"
    b = events_from_voices(split_voices(score))
    if sorted(a) != sorted(b):
        return False, f"voice sets differ {sorted(a)} vs {sorted(b)}"
    for v in b:
        if a[v] != b[v]:
            for i, (x, y) in enumerate(zip(a[v], b[v])):
                if x != y:
                    return False, f"voice {v} event {i}: abc {x} != src {y}"
            return False, f"voice {v} length {len(a[v])} != {len(b[v])}"
    return True, ""

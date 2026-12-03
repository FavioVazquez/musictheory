"""Internal score representation used by every detector, plus readers.

A ``Piece`` is a list of bars (start, length, metre, key signature, repeat marks) and, per voice, a list of
``Event``s (onset, duration, pitches, ties). Times are exact ``Fraction``s in quarter notes. Chords are one event
with several pitches; rests are events with no pitches.

Readers:
  * ``parse_abc``: the canonical interleaved ABC of docs/ARCHITECTURE.md, written independently of the data lane's
    decoder and tolerant of malformed model output (bad tokens are skipped and counted, never fatal);
  * ``from_music21``: any music21 Score (kern, MusicXML, plain ABC from the bundled corpus). Chord symbols and grace
    notes are ignored, so editorial harmony never reaches a detector.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction

STEP_SEMI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SHARP_ORDER = "FCGDAEB"
MAJOR_BY_SHARPS = {
    -7: "Cb", -6: "Gb", -5: "Db", -4: "Ab", -3: "Eb", -2: "Bb", -1: "F", 0: "C",
    1: "G", 2: "D", 3: "A", 4: "E", 5: "B", 6: "F#", 7: "C#",
}
SHARPS_BY_MAJOR = {v: k for k, v in MAJOR_BY_SHARPS.items()}
# minor-key names for K: fields written by other tools (canonical ABC only writes major names)
_MINOR_BY_SHARPS = {
    -7: "Abm", -6: "Ebm", -5: "Bbm", -4: "Fm", -3: "Cm", -2: "Gm", -1: "Dm", 0: "Am",
    1: "Em", 2: "Bm", 3: "F#m", 4: "C#m", 5: "G#m", 6: "D#m", 7: "A#m",
}
SHARPS_BY_MINOR = {v.lower(): k for k, v in _MINOR_BY_SHARPS.items()}


@dataclass(slots=True)
class Event:
    onset: Fraction
    dur: Fraction
    midis: tuple[int, ...]  # empty = rest
    spells: tuple[tuple[str, int], ...] = ()  # (letter, alter) per pitch, same order as midis
    tie_out: bool = False  # tied into the next event of this voice
    tie_in: bool = False  # continuation of a tie (no new attack)

    @property
    def is_rest(self) -> bool:
        return not self.midis

    @property
    def attack(self) -> bool:
        """True when the event sounds a new note (not a rest, not a tie continuation)."""
        return bool(self.midis) and not self.tie_in


@dataclass(slots=True)
class Bar:
    start: Fraction
    length: Fraction
    ts: tuple[int, int] | None  # (numerator, denominator), None for free metre
    key_sharps: int
    repeat_start: bool = False
    repeat_end: bool = False
    ending: int | None = None  # volta number, if any

    @property
    def nominal(self) -> Fraction | None:
        if self.ts is None:
            return None
        return Fraction(4 * self.ts[0], self.ts[1])


@dataclass(slots=True)
class Note:
    """A sounding note after tie chains are merged."""

    onset: Fraction
    dur: Fraction
    midi: int
    voice: int
    spell: tuple[str, int] | None = None

    @property
    def end(self) -> Fraction:
        return self.onset + self.dur

    @property
    def pc(self) -> int:
        return self.midi % 12


@dataclass
class Piece:
    bars: list[Bar]
    voices: dict[int, list[Event]]
    meta: dict = field(default_factory=dict)
    parse_errors: int = 0
    bar_errors: int = 0  # voice-bars whose content length disagrees with the metre (pickups excluded)
    voice_bars: int = 0  # voice-bars checked for bar_errors

    # ------------------------------------------------------------------ derived views

    @property
    def end(self) -> Fraction:
        if not self.bars:
            return Fraction(0)
        return self.bars[-1].start + self.bars[-1].length

    def notes(self) -> list[Note]:
        """All sounding notes with tie chains merged, sorted by (onset, midi)."""
        out: list[Note] = []
        for v, evs in self.voices.items():
            open_: dict[int, Note] = {}  # midi -> note still tied
            for e in evs:
                nxt_open: dict[int, Note] = {}
                for i, m in enumerate(e.midis):
                    sp = e.spells[i] if i < len(e.spells) else None
                    held = open_.get(m)
                    if held is not None and held.end == e.onset:
                        held.dur += e.dur
                        n = held
                    else:
                        n = Note(e.onset, e.dur, m, v, sp)
                        out.append(n)
                    if e.tie_out:
                        nxt_open[m] = n
                open_ = nxt_open
        out.sort(key=lambda n: (n.onset, n.midi))
        return out

    def drop_bars(self, k: int) -> "Piece":
        """A copy without the first k bars (times shifted so the remaining first bar starts at 0)."""
        if k <= 0:
            return self
        if k >= len(self.bars):
            return Piece([], {}, dict(self.meta), self.parse_errors, self.bar_errors, self.voice_bars)
        t0 = self.bars[k].start
        bars = [Bar(b.start - t0, b.length, b.ts, b.key_sharps, b.repeat_start, b.repeat_end, b.ending)
                for b in self.bars[k:]]
        voices = {}
        for v, evs in self.voices.items():
            kept = [Event(e.onset - t0, e.dur, e.midis, e.spells, e.tie_out, e.tie_in) for e in evs if e.onset >= t0]
            if kept and kept[0].tie_in:
                kept[0].tie_in = False  # its tie started in the prompt: it is the first attack here
            if kept:
                voices[v] = kept
        return Piece(bars, voices, dict(self.meta), self.parse_errors, self.bar_errors, self.voice_bars)

    def bar_index_at(self, t: Fraction) -> int:
        """Index of the bar containing time t (binary search)."""
        lo, hi = 0, len(self.bars) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if self.bars[mid].start <= t:
                lo = mid
            else:
                hi = mid - 1
        return lo

    def expanded_bar_order(self, max_bars: int = 4000) -> list[int]:
        """Bar indices in performance order: simple |: :| repeats and 1st/2nd endings expanded once."""
        order: list[int] = []
        n = len(self.bars)
        i = 0
        sec_start = 0
        pass_no = 1
        taken: set[int] = set()  # repeat-end bars already repeated
        while i < n and len(order) < max_bars:
            b = self.bars[i]
            if b.repeat_start and pass_no == 1:
                sec_start = i
            if b.ending is not None and b.ending != pass_no:
                # skip this volta on this pass
                i += 1
                continue
            order.append(i)
            if b.repeat_end and i not in taken:
                taken.add(i)
                i = sec_start
                pass_no = 2
                continue
            if b.repeat_end:
                pass_no = 1
                sec_start = i + 1
            elif b.ending is None and pass_no == 2 and i > sec_start and self.bars[i - 1].ending is not None:
                pass_no = 1
            i += 1
        return order


# ---------------------------------------------------------------------------------------------- ABC reader

_TOKEN = re.compile(
    r"(?P<voice>\[V:\s*(?P<vnum>[^\]\s]+)[^\]]*\])"
    r"|\[(?P<field>[MKL]):(?P<fval>[^\]]*)\]"
    r"|(?P<volta>\[(?P<vn>[1-9]))"
    r"|(?P<bar>:\|\]|\|\]|\|\||::|:\|\|?|\|:|\|(?P<bvolta>[1-9])?)"
    r"|\((?P<tp>[2-9])(?::(?P<tq>\d*)(?::(?P<tr>\d+))?)?"
    r"|(?P<chord>\[(?:(?:\^\^|\^|__|_|=)?[A-Ga-g][,']*\d*(?:/\d*)?-?)+\])(?P<clen>\d*(?:/\d*)?)(?P<ctie>-?)"
    r"|(?P<acc>\^\^|\^|__|_|=)?(?P<step>[A-Ga-gzxZ])(?P<oct>[,']*)(?P<len>\d*(?:/+\d*)?)(?P<tie>-?)"
    r"|(?P<broken>[<>]{1,3})"
    r"|(?P<space>[\s`]+)"
)
_PITCH = re.compile(r"(\^\^|\^|__|_|=)?([A-Ga-g])([,']*)")
# non-canonical ABC furniture (chord symbols/annotations, decorations, grace groups, line continuations)
# (inline fields such as [M:3/4] are kept: group 1)
_NONCANON = re.compile(r'(\[[A-Za-z]:[^\]]*\])|"[^"]*"|![^!]*!|\+[^+\s]*\+|\{[^}]*\}|[~.HJLMOPRSTuv\\]')


def _strip_noncanon(s: str) -> str:
    return _NONCANON.sub(lambda m: m.group(1) or "", s)
_ACC_VAL = {"^^": 2, "^": 1, "=": 0, "_": -1, "__": -2}


def key_alters(sharps: int) -> dict[str, int]:
    alters = {s: 0 for s in STEP_SEMI}
    if sharps > 0:
        for s in SHARP_ORDER[:sharps]:
            alters[s] = 1
    elif sharps < 0:
        for s in SHARP_ORDER[len(SHARP_ORDER) + sharps:]:
            alters[s] = -1
    return alters


def _parse_len(s: str) -> Fraction:
    if not s:
        return Fraction(1)
    if "/" in s:
        num, _, rest = s.partition("/")
        slashes = 1 + rest.count("/")
        den = rest.replace("/", "")
        if den:
            return Fraction(int(num) if num else 1, int(den))
        return Fraction(int(num) if num else 1, 2**slashes)
    return Fraction(int(s))


def _parse_meter(v: str) -> tuple[int, int] | None:
    v = v.strip()
    if v in ("C", "c"):
        return (4, 4)
    if v in ("C|", "c|"):
        return (2, 2)
    m = re.match(r"^\(?(\d+(?:\+\d+)*)\)?/(\d+)$", v)
    if not m:
        return None
    num = sum(int(x) for x in m.group(1).split("+"))
    den = int(m.group(2))
    if num <= 0 or den <= 0 or num > 64:
        return None
    return (num, den)


def _parse_key(v: str) -> int | None:
    v = v.strip().split()[0] if v.strip() else "C"
    if v in SHARPS_BY_MAJOR:
        return SHARPS_BY_MAJOR[v]
    if v.lower() in SHARPS_BY_MINOR:
        return SHARPS_BY_MINOR[v.lower()]
    if v.lower().endswith("min") and v[:-3].lower() + "m" in SHARPS_BY_MINOR:
        return SHARPS_BY_MINOR[v[:-3].lower() + "m"]
    if v.lower().endswith("maj") and v[:-3] in SHARPS_BY_MAJOR:
        return SHARPS_BY_MAJOR[v[:-3]]
    if v.lower() in ("none", "hp"):
        return 0
    return None


@dataclass
class _VoiceState:
    events: list[tuple[int, Event]] = field(default_factory=list)  # (bar index, event with bar-relative onset)
    bar: int = 0
    pos: Fraction = Fraction(0)  # position within current bar
    content: bool = False  # current bar has events
    sharps: int = 0
    acc: dict = field(default_factory=dict)  # (letter, octave) -> alter, bar-scoped
    tup_left: int = 0
    tup_scale: Fraction = Fraction(1)
    broken: int = 0  # pending broken-rhythm adjustment for the next note: -1 shorten, +1 lengthen
    broken_k: int = 1  # number of > or < signs


def parse_abc(text: str, meta: dict | None = None) -> Piece:
    """Parse (canonical interleaved) ABC into a Piece. Never raises on malformed music; counts errors instead."""
    lines = text.replace("\r", "").split("\n")
    ts: tuple[int, int] | None = (4, 4)
    unit = Fraction(1, 8)
    sharps = 0
    body: list[str] = []
    in_body = False
    errors = 0
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("%"):
            continue
        m = re.match(r"^([A-Za-z]):(.*)$", s)
        if m and not s.startswith("[") and (not in_body or m.group(1) in "MLKV"):
            k, v = m.group(1), m.group(2)
            if k == "M":
                ts = _parse_meter(v) if v.strip().lower() != "none" else None
            elif k == "L":
                try:
                    unit = Fraction(v.strip())
                except (ValueError, ZeroDivisionError):
                    errors += 1
            elif k == "K":
                ks = _parse_key(v)
                if ks is None:
                    errors += 1
                else:
                    sharps = ks
                in_body = True
            continue
        in_body = True
        body.append(_strip_noncanon(s))

    # bar metadata collected per bar index from whichever voice reaches it first
    bar_ts: dict[int, tuple[int, int] | None] = {}
    bar_ks: dict[int, int] = {}
    bar_rs: dict[int, bool] = {}
    bar_re: dict[int, bool] = {}
    bar_end: dict[int, int] = {}
    vs: dict[str, _VoiceState] = {}
    voice_ids: dict[str, int] = {}
    cur_ts_by_voice: dict[str, tuple[int, int] | None] = {}

    def get_voice(name: str) -> _VoiceState:
        if name not in vs:
            vs[name] = _VoiceState(sharps=sharps)
            voice_ids[name] = len(voice_ids) + 1
            cur_ts_by_voice[name] = ts
        return vs[name]

    cur = "1"
    st = get_voice(cur)

    def close_bar(st: _VoiceState, name: str) -> None:
        bar_ts.setdefault(st.bar, cur_ts_by_voice[name])
        bar_ks.setdefault(st.bar, st.sharps)
        st.bar += 1
        st.pos = Fraction(0)
        st.content = False
        st.acc.clear()

    for ln in body:
        pos = 0
        while pos < len(ln):
            m = _TOKEN.match(ln, pos)
            if not m:
                errors += 1
                pos += 1
                continue
            pos = m.end()
            if m.group("voice"):
                cur = m.group("vnum")
                st = get_voice(cur)
                st.acc.clear()
            elif m.group("field"):
                f, v = m.group("field"), m.group("fval")
                if f == "M":
                    cur_ts_by_voice[cur] = _parse_meter(v) if v.strip().lower() != "none" else None
                    if not st.content:
                        bar_ts[st.bar] = cur_ts_by_voice[cur]
                elif f == "K":
                    ks = _parse_key(v)
                    if ks is None:
                        errors += 1
                    else:
                        st.sharps = ks
                        if not st.content:
                            bar_ks[st.bar] = ks
                elif f == "L":
                    try:
                        unit = Fraction(v.strip())
                    except (ValueError, ZeroDivisionError):
                        errors += 1
            elif m.group("volta"):
                bar_end.setdefault(st.bar, int(m.group("vn")))
            elif m.group("bar"):
                b = m.group("bar")
                ends = b.startswith(":")
                starts = b.endswith(":") or b == "::"
                if b == "::":
                    ends = True
                if st.content:
                    if ends:
                        bar_re[st.bar] = True
                    close_bar(st, cur)
                elif ends and st.bar > 0:
                    bar_re[st.bar - 1] = True
                if starts:
                    bar_rs[st.bar] = True
                if m.group("bvolta"):
                    bar_end.setdefault(st.bar, int(m.group("bvolta")))
            elif m.group("tp"):
                p = int(m.group("tp"))
                q_default = {2: 3, 3: 2, 4: 3, 6: 2, 8: 3}.get(p, 2)
                q = int(m.group("tq")) if m.group("tq") else q_default
                r = int(m.group("tr")) if m.group("tr") else p
                if q <= 0 or r <= 0:
                    errors += 1
                    continue
                st.tup_left, st.tup_scale = r, Fraction(q, p)
            elif m.group("broken"):
                k = len(m.group("broken"))
                if not st.events:
                    errors += 1
                    continue
                # a>b: a lengthened by (1 - 2^-k) of its length, b shortened by the same factor (ABC 2.1 4.4)
                bi, last = st.events[-1]
                factor = Fraction(1, 2**k)
                if m.group("broken")[0] == ">":
                    delta = last.dur * (1 - factor)
                    st.broken = -1
                else:
                    delta = -last.dur * (1 - factor)
                    st.broken = 1
                last.dur += delta
                if bi == st.bar:
                    st.pos += delta
                st.events[-1] = (bi, last)
                st.broken_k = k
            elif m.group("chord") or m.group("step"):
                if m.group("chord"):
                    raw = m.group("chord")
                    inner = re.findall(r"((?:\^\^|\^|__|_|=)?[A-Ga-g][,']*)(\d*(?:/\d*)?)(-?)", raw)
                    try:
                        inner_len = _parse_len(inner[0][1]) if inner else Fraction(1)
                        dur = inner_len * _parse_len(m.group("clen")) * unit * 4
                    except (ValueError, ZeroDivisionError):
                        errors += 1
                        continue
                    pitches = [_pitch(st, a, l, o) for a, l, o in (_PITCH.match(x[0]).groups() for x in inner)]
                    tie = bool(m.group("ctie")) or any(x[2] for x in inner)
                    midis = tuple(p[0] for p in pitches)
                    spells = tuple(p[1] for p in pitches)
                else:
                    step = m.group("step")
                    try:
                        dur = _parse_len(m.group("len")) * unit * 4
                    except (ValueError, ZeroDivisionError):
                        errors += 1
                        continue
                    if step in "zx":
                        midis, spells, tie = (), (), False
                    elif step == "Z":
                        nb = int(m.group("len") or 1)
                        nominal = Fraction(4 * ts[0], ts[1]) if ts else Fraction(4)
                        for _ in range(max(1, min(nb, 64))):
                            st.events.append((st.bar, Event(Fraction(0), nominal, ())))
                            st.content = True
                            close_bar(st, cur)
                        continue
                    else:
                        midi, spell = _pitch(st, m.group("acc"), step, m.group("oct"))
                        midis, spells, tie = (midi,), (spell,), bool(m.group("tie"))
                if dur <= 0:
                    errors += 1
                    continue
                if st.tup_left:
                    dur *= st.tup_scale
                    st.tup_left -= 1
                if st.broken:
                    k = st.broken_k
                    factor = Fraction(1, 2**k)
                    if st.broken == -1:  # previous was lengthened: this one shortened
                        dur = dur * factor
                    else:
                        dur = dur * (2 - factor)
                    st.broken = 0
                ev = Event(st.pos, dur, midis, spells, tie_out=tie)
                st.events.append((st.bar, ev))
                st.pos += dur
                st.content = True
            # spaces and backticks ignored
        # end of line: no implicit barline (canonical lines end with one)

    for name, s in vs.items():
        if s.content:
            close_bar(s, name)

    nbars = max((s.bar for s in vs.values()), default=0)
    # content length per bar = max over voices
    content_len: dict[int, Fraction] = {}
    per_voice_len: dict[tuple[str, int], Fraction] = {}
    for name, s in vs.items():
        for bi, e in s.events:
            end = e.onset + e.dur
            per_voice_len[(name, bi)] = max(per_voice_len.get((name, bi), Fraction(0)), end)
            content_len[bi] = max(content_len.get(bi, Fraction(0)), end)

    bars: list[Bar] = []
    t = Fraction(0)
    last_ts = ts
    last_ks = sharps
    for bi in range(nbars):
        bts = bar_ts.get(bi, last_ts)
        bks = bar_ks.get(bi, last_ks)
        last_ts, last_ks = bts, bks
        length = content_len.get(bi)
        if not length:
            length = Fraction(4 * bts[0], bts[1]) if bts else Fraction(4)
        bars.append(Bar(t, length, bts, bks, bar_rs.get(bi, False), bar_re.get(bi, False), bar_end.get(bi)))
        t += length

    bar_errors = 0
    voice_bars = 0
    for (name, bi), ln in per_voice_len.items():
        b = bars[bi]
        if b.nominal is None or bi in (0, nbars - 1):
            continue  # pickups and final bars may be short
        voice_bars += 1
        boundary = b.repeat_end or b.repeat_start or (bi + 1 < nbars and bars[bi + 1].repeat_start) or (
            bi > 0 and bars[bi - 1].repeat_end
        ) or b.ending is not None
        if ln > b.nominal or (ln < b.nominal and not boundary):
            bar_errors += 1

    voices: dict[int, list[Event]] = {}
    for name, s in vs.items():
        evs = []
        for bi, e in s.events:
            if bi >= len(bars):
                continue
            e.onset = bars[bi].start + e.onset
            evs.append(e)
        if evs:
            voices[voice_ids[name]] = evs
    for evs in voices.values():
        _mark_tie_in(evs)
    return Piece(bars, voices, dict(meta or {}), parse_errors=errors, bar_errors=bar_errors, voice_bars=voice_bars)


def _pitch(st: _VoiceState, acc: str | None, letter: str, octs: str) -> tuple[int, tuple[str, int]]:
    step = letter.upper()
    octave = 4 if letter.isupper() else 5
    octave += octs.count("'") - octs.count(",")
    k = (step, octave)
    if acc:
        st.acc[k] = _ACC_VAL[acc]
    alter = st.acc.get(k, key_alters(st.sharps)[step])
    return 12 * (octave + 1) + STEP_SEMI[step] + alter, (step, alter)


def _mark_tie_in(evs: list[Event]) -> None:
    prev: Event | None = None
    for e in evs:
        if prev is not None and prev.tie_out and e.midis and prev.midis and set(e.midis) & set(prev.midis):
            e.tie_in = set(e.midis) <= set(prev.midis)
        prev = e


# ---------------------------------------------------------------------------------------------- music21 reader


def from_music21(score, meta: dict | None = None) -> Piece:
    """Convert a music21 Score/Part/Opus-item into a Piece (chord symbols and grace notes ignored)."""
    from music21 import bar as m21bar
    from music21 import chord, harmony, note, stream

    if isinstance(score, stream.Opus):
        score = score.scores[0]
    if not isinstance(score, stream.Score):
        s = stream.Score()
        s.insert(0, score)
        score = s
    try:
        score = score.voicesToParts()
    except Exception:  # noqa: BLE001 - music21 raises many types; fall back to parts as they are
        pass
    parts = list(score.parts) or [score]
    measures0 = list(parts[0].getElementsByClass(stream.Measure))
    bars: list[Bar] = []
    cur_ts: tuple[int, int] | None = None
    cur_ks = 0
    if measures0:
        for mi, mobj in enumerate(measures0):
            tsobj = mobj.timeSignature
            if tsobj is None and mi == 0:
                tsobj = next(iter(parts[0].recurse().getElementsByClass("TimeSignature")), None)
            if tsobj is not None:
                cur_ts = (int(tsobj.numerator), int(tsobj.denominator))
            ksobj = mobj.keySignature
            if ksobj is None and mi == 0:
                ksobj = next(iter(parts[0].recurse().getElementsByClass("KeySignature")), None)
            if ksobj is not None:
                cur_ks = int(ksobj.sharps)
            start = Fraction(mobj.offset).limit_denominator(10000)
            length = Fraction(mobj.duration.quarterLength).limit_denominator(10000)
            if length <= 0:
                length = Fraction(4 * cur_ts[0], cur_ts[1]) if cur_ts else Fraction(4)
            rs = isinstance(mobj.leftBarline, m21bar.Repeat) and mobj.leftBarline.direction == "start"
            re_ = isinstance(mobj.rightBarline, m21bar.Repeat) and mobj.rightBarline.direction == "end"
            bars.append(Bar(start, length, cur_ts, cur_ks, rs, re_))
        for sp in parts[0].recurse().getElementsByClass("RepeatBracket"):
            try:
                num = int(str(sp.number).split(",")[0])
            except ValueError:
                continue
            for mobj in sp.getSpannedElements():
                if mobj in measures0:
                    bars[measures0.index(mobj)].ending = num
    voices: dict[int, list[Event]] = {}
    for pi, part in enumerate(parts, 1):
        evs: list[Event] = []
        for el in part.flatten().notesAndRests:
            if isinstance(el, harmony.Harmony) or el.duration.isGrace:
                continue
            on = Fraction(el.getOffsetInHierarchy(part)).limit_denominator(10000)
            du = Fraction(el.duration.quarterLength).limit_denominator(10000)
            if du <= 0:
                continue
            if isinstance(el, note.Rest):
                evs.append(Event(on, du, ()))
                continue
            pitches = el.pitches if isinstance(el, chord.Chord) else (el.pitch,)
            pitches = sorted(pitches, key=lambda p: p.midi)
            midis = tuple(int(p.midi) for p in pitches)
            spells = tuple((p.step, int(p.accidental.alter) if p.accidental else 0) for p in pitches)
            tie = el.tie
            if tie is None and isinstance(el, chord.Chord):
                ties = [n.tie for n in el.notes if n.tie is not None]
                tie = ties[0] if ties else None
            tie_out = tie is not None and tie.type in ("start", "continue")
            tie_in = tie is not None and tie.type in ("stop", "continue")
            evs.append(Event(on, du, midis, spells, tie_out, tie_in))
        evs.sort(key=lambda e: e.onset)
        if any(e.midis for e in evs):
            voices[pi] = evs
    if not bars:
        end = max((e.onset + e.dur for evs in voices.values() for e in evs), default=Fraction(4))
        t = Fraction(0)
        while t < end:
            bars.append(Bar(t, Fraction(4), (4, 4), 0))
            t += 4
    return Piece(bars, voices, dict(meta or {}))


def load_path(path: str, meta: dict | None = None) -> Piece:
    """Load a file: canonical ABC (.abc) with the fast reader, anything else through music21."""
    if path.endswith(".abc"):
        with open(path, encoding="utf-8", errors="replace") as fh:
            return parse_abc(fh.read(), meta)
    from music21 import converter

    return from_music21(converter.parse(path), meta)

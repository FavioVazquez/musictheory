# Vendored unchanged from the model lane: model/src/mtmodel/transpose.py at commit 82928c62fd78b4cf32343ba5fe30598dc5012c67
# (branch claude/bold-archimedes-016952), sha256 144a03295d0004bf398ba8a368ff84f9deb0c5b9175d198a78442b7c90735df0 of the
# original file. The same transposer as the training augmentation (v2 section 14, S6-auto judge 1 input). Do not edit:
# re-vendor and update these lines instead (a test checks the body against the recorded sha).
"""Key-aware chromatic transposition of canonical interleaved ABC (docs/ARCHITECTURE.md; data lane's mtdata.abc).

Semantics, not string substitution: every note is decoded to (diatonic step, alteration) under ABC 2.1 rules (key
signature, bar-scoped accidentals per voice and octave, reset at every bar line and at each [V:n]), moved by the
interval implied by the key change (`d` letter steps, `s` semitones), and re-encoded under the new key with the
canonical accidental policy: an accidental is written whenever the pitch differs from the key signature or from what
an earlier accidental in the bar implies. So the output is canonical whenever the input is, and every pitch moves by
exactly `s` semitones.

Keys: `K:` and inline `[K:]` are transposed per voice. The new signature is the old one plus 7·s fifths, reduced to
-6..+5 (Gb rather than F#, Db rather than C#), keeping the mode suffix and anything after it (`clef=...`).
`K:none` (or empty) keeps no signature; spelling then follows C major moved by the same interval. Quoted strings,
decorations, comments and header fields other than X M L Q K V raise TransposeError: they are outside the canonical
subset, and copying them would carry words (chord symbols, titles) into training.

`transpose_abc(text, s)` for s in -5..+6; s = 0 returns the text unchanged.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

STEPS = "CDEFGAB"
SEMI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SHARP_ORDER = "FCGDAEB"
ACC_VAL = {"^^": 2, "^": 1, "=": 0, "_": -1, "__": -2}
ACC_TEXT = {-2: "__", -1: "_", 0: "=", 1: "^", 2: "^^"}
MODE_OFFSET = {"": 0, "maj": 0, "ion": 0, "m": -3, "min": -3, "aeo": -3, "mix": -1, "dor": -2, "phr": -4,
               "lyd": 1, "loc": -5}
SHIFTS = tuple(range(-5, 7))  # the 12 transpositions used for augmentation

_KEY = re.compile(r"^(?P<lead>\s*)(?P<tonic>[A-G])(?P<acc>[#b]?)(?P<mode>[A-Za-z]*)(?P<rest>.*)$", re.S)
_TOKEN = re.compile(
    r"(?P<voice>\[V:(?P<vnum>[^\]\s]+)[^\]]*\])"
    r"|(?P<field>\[(?P<fname>[A-Za-z]):(?P<fval>[^\]]*)\])"
    r"|(?P<string>\"[^\"]*\")"
    r"|(?P<deco>![^!\n]*!)"
    r"|(?P<comment>%.*$)"
    r"|(?P<bar>\|\]|\|\||:\||\|:|::|\[\d|\|)"
    r"|(?P<note>(?P<acc>\^\^|\^|__|_|=)?(?P<step>[A-Ga-g])(?P<oct>[,']*))"
    r"|(?P<other>.)",
    re.S,
)


class TransposeError(ValueError):
    """Text outside the supported subset, or a pitch that would need more than a double accidental."""


@dataclass(frozen=True)
class Key:
    sig: int  # sharps (negative = flats)
    tonic_fifths: int | None  # tonic on the line of fifths (C = 0); None for K:none
    text: str  # original field value

    def alters(self) -> dict[str, int]:
        a = {s: 0 for s in STEPS}
        if self.sig > 0:
            for s in SHARP_ORDER[: self.sig]:
                a[s] = 1
        elif self.sig < 0:
            for s in SHARP_ORDER[self.sig :]:
                a[s] = -1
        return a


def _fifths_of(tonic: str, acc: str) -> int:
    return SHARP_ORDER.index(tonic) - 1 + {"": 0, "#": 7, "b": -7}[acc]


def _name_of(fifths: int) -> str:
    letter = SHARP_ORDER[(fifths + 1) % 7]
    acc = {0: "", 1: "#", -1: "b"}.get((fifths + 1) // 7)
    if acc is None:
        raise TransposeError(f"tonic at {fifths} fifths needs a double accidental")
    return letter + acc


def parse_key(value: str) -> Key:
    v = value.strip()
    if v == "" or v.lower().startswith("none") or v.startswith("clef="):
        return Key(0, None, value)
    m = _KEY.match(value)
    if not m:
        raise TransposeError(f"unsupported key {value!r}")
    mode = m.group("mode").lower()[:3]
    if mode == "maj" or mode == "":
        mode = ""
    if m.group("mode").lower() == "m":
        mode = "m"
    if mode not in MODE_OFFSET:
        raise TransposeError(f"unsupported mode in key {value!r}")
    rest = m.group("rest")
    if re.search(r"(^|\s)(exp|[_^=][A-Ga-g])", rest):
        raise TransposeError(f"explicit key accidentals not supported: {value!r}")
    tf = _fifths_of(m.group("tonic"), m.group("acc"))
    return Key(tf + MODE_OFFSET[mode], tf, value)


def transpose_key(key: Key, s: int) -> tuple[Key, int]:
    """New key and the letter-step shift d that goes with semitone shift s."""
    if s == 0:
        return key, 0
    new_sig = (key.sig + 7 * s + 6) % 12 - 6  # -6..+5
    old_tf = key.tonic_fifths if key.tonic_fifths is not None else 0
    new_tf = old_tf + (new_sig - key.sig)
    old_letter = SHARP_ORDER[(old_tf + 1) % 7]
    new_letter = SHARP_ORDER[(new_tf + 1) % 7]
    d_mod = (STEPS.index(new_letter) - STEPS.index(old_letter)) % 7
    d = min((d_mod, d_mod - 7), key=lambda x: abs(x - s * 7 / 12))
    if key.tonic_fifths is None:
        return Key(0, None, key.text), d
    m = _KEY.match(key.text)
    text = m.group("lead") + _name_of(new_tf) + m.group("mode") + m.group("rest")
    return Key(new_sig, new_tf, text), d


class _Voice:
    def __init__(self, kin: Key, kout: Key, d: int):
        self.kin, self.kout, self.d = kin, kout, d
        self.ain, self.aout = kin.alters(), kout.alters()
        self.bar_in: dict[tuple[str, int], int] = {}
        self.bar_out: dict[tuple[str, int], int] = {}

    def reset_bar(self):
        self.bar_in.clear()
        self.bar_out.clear()


def _move_note(v: _Voice, acc: str | None, letter: str, octs: str, s: int) -> str:
    step = letter.upper()
    octave = (4 if letter.isupper() else 5) + octs.count("'") - octs.count(",")
    if acc:
        alter = ACC_VAL[acc]
        v.bar_in[(step, octave)] = alter
    else:
        alter = v.bar_in.get((step, octave), v.ain[step])
    n = octave * 7 + STEPS.index(step) + v.d
    p = 12 * octave + SEMI[step] + alter + s
    step2, oct2 = STEPS[n % 7], n // 7
    alter2 = p - (12 * oct2 + SEMI[step2])
    if alter2 not in ACC_TEXT:
        raise TransposeError(f"{acc or ''}{letter}{octs} moved by {s} needs alteration {alter2}")
    implied = v.bar_out.get((step2, oct2), v.aout[step2])
    prefix = ""
    if alter2 != implied or alter2 != v.aout[step2]:
        prefix = ACC_TEXT[alter2]
        v.bar_out[(step2, oct2)] = alter2
    name = step2.lower() + "'" * (oct2 - 5) if oct2 >= 5 else step2 + "," * (4 - oct2)
    return prefix + name


def transpose_abc(text: str, s: int) -> str:
    if s == 0:
        return text
    if s not in SHIFTS:
        raise TransposeError(f"shift {s} outside {SHIFTS[0]}..{SHIFTS[-1]}")
    lines = text.split("\n")
    out: list[str] = []
    header_key: tuple[Key, Key, int] | None = None
    voices: dict[str, _Voice] = {}
    cur = "1"
    in_header = True

    def voice(vid: str) -> _Voice:
        if vid not in voices:
            if header_key is None:
                raise TransposeError("note or voice before the K: field")
            voices[vid] = _Voice(*header_key)
        return voices[vid]

    for line in lines:
        fm = re.match(r"^([A-Za-z]):(.*)$", line)
        if fm and (in_header or not line.startswith("[")):
            name, value = fm.groups()
            if name == "K":
                kin = parse_key(value)
                kout, d = transpose_key(kin, s)
                if in_header:
                    header_key = (kin, kout, d)
                    in_header = False
                else:  # a K: line inside the body applies to every voice
                    for vid in list(voices):
                        voices[vid] = _Voice(kin, kout, d)
                    header_key = (kin, kout, d)
                out.append(f"K:{kout.text}")
            elif name in "XMLQV":
                out.append(line)
            else:
                raise TransposeError(f"field {name}: is outside the canonical subset: {line[:40]!r}")
            continue
        if in_header and line.strip() and not line.startswith("%"):
            raise TransposeError(f"music before the K: field: {line[:40]!r}")
        buf = []
        for m in _TOKEN.finditer(line):
            kind = m.lastgroup
            if kind == "voice":
                cur = m.group("vnum")
                voice(cur).reset_bar()
                buf.append(m.group(0))
            elif kind == "field":
                if m.group("fname") == "K":
                    kin = parse_key(m.group("fval"))
                    kout, d = transpose_key(kin, s)
                    voices[cur] = _Voice(kin, kout, d)
                    buf.append(f"[K:{kout.text}]")
                else:
                    buf.append(m.group(0))
            elif kind == "bar":
                voice(cur).reset_bar()
                buf.append(m.group(0))
            elif kind == "note":
                buf.append(_move_note(voice(cur), m.group("acc"), m.group("step"), m.group("oct"), s))
            elif kind in ("string", "deco", "comment"):
                raise TransposeError(f"{kind} outside the canonical subset: {m.group(0)[:30]!r}")
            else:  # durations, rests, ties, chord brackets, tuplets, spaces
                buf.append(m.group(0))
        out.append("".join(buf))
    return "\n".join(out)


def epoch_shift(seed: int, doc_index: int, epoch: int) -> int:
    """Deterministic 'fresh random key per epoch' for one document: uniform over SHIFTS."""
    import numpy as np

    return SHIFTS[int(np.random.default_rng([seed, 2, doc_index, epoch]).integers(0, len(SHIFTS)))]

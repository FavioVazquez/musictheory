"""Shared music-theory machinery: metre grid, key finding, beat-level chord labelling.

Everything here is deterministic code over a ``Piece``; no learned model, no music21 analysis calls (speed and
reproducibility). Times are converted to float quarter notes once.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property

import numpy as np

from .piece import Note, Piece

# Krumhansl & Kessler (1982) key profiles, as used by the Krumhansl-Schmuckler algorithm
KK_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
KK_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
MAJOR_SCALE = (0, 2, 4, 5, 7, 9, 11)
NATURAL_MINOR = (0, 2, 3, 5, 7, 8, 10)
HARMONIC_MINOR_EXTRA = (11,)  # raised 7th counts as diatonic in minor
MELODIC_MINOR_EXTRA = (9, 11)

COMPOUND_NUMERATORS = {6, 9, 12, 15, 18, 24}


def is_compound(ts: tuple[int, int] | None) -> bool:
    return ts is not None and ts[0] in COMPOUND_NUMERATORS and ts[1] >= 8


def beat_length(ts: tuple[int, int] | None) -> Fraction:
    """Beat in quarter notes: the denominator unit in simple metres, the dotted unit in compound metres."""
    if ts is None:
        return Fraction(1)
    if is_compound(ts):
        return Fraction(12, ts[1])
    return Fraction(4, ts[1])


def metric_levels(ts: tuple[int, int] | None) -> list[int]:
    """Subdivision factors from the bar down to the 64th-note grid (Longuet-Higgins & Lee style hierarchy).

    4/4 -> [2, 2, 2, 2, 2, 2] (bar, half, quarter, 8th, 16th, 32nd, 64th); 3/4 -> [3, 2, 2, 2, 2];
    6/8 -> [2, 3, 2, 2, 2]; 2/2 -> [2, 2, 2, 2, 2, 2, 2]; 5/4 -> [5, 2, 2, 2, 2].
    """
    if ts is None:
        ts = (4, 4)
    n, d = ts
    if is_compound(ts):
        top = [n // 3] if n // 3 in (2, 3, 5, 7) else _factor(n // 3)
        levels = top + [3]
        unit = Fraction(4, d)  # the 8th in x/8
    else:
        levels = [2, 2] if n == 4 else ([n] if n in (2, 3, 5, 7, 11, 13) else _factor(n))
        unit = Fraction(4, d)
    # subdivide the notated unit down to a 1/64-whole (1/16 quarter) grid
    finest = Fraction(1, 16)
    while unit > finest:
        levels.append(2)
        unit /= 2
    return levels


def _factor(n: int) -> list[int]:
    out, p = [], 2
    while n > 1 and p <= n:
        while n % p == 0:
            out.append(p)
            n //= p
        p += 1
    return out or [1]


def grid_weights(ts: tuple[int, int] | None, bar_len: Fraction) -> tuple[Fraction, list[int]]:
    """(grid step in quarters, metrical weight per grid position) for one bar: 0 = downbeat, -1, -2, ..."""
    levels = metric_levels(ts)
    nominal = Fraction(4 * ts[0], ts[1]) if ts else Fraction(4)
    total = 1
    for f in levels:
        total *= f
    step = nominal / total
    weights = [0] * total
    span = total
    level = 0
    for f in levels:
        level -= 1
        span //= f
        for i in range(0, total, span):
            if weights[i] == 0 and i != 0:
                weights[i] = level
    # positions that never got a level are the finest; weights[0] stays 0 (downbeat)
    n = max(1, int(bar_len / step)) if bar_len else total
    if n != total:
        # partial bar (pickup): weights are taken from the end of a full bar so the barline stays strong
        if n < total:
            weights = weights[total - n:]
        else:
            weights = (weights * (n // total + 1))[:n]
    return step, weights


# ---------------------------------------------------------------------------------------------- keys


@dataclass(frozen=True)
class Key:
    tonic: int
    mode: str  # "M" or "m"
    r: float = 0.0  # correlation with the key profile

    def diatonic(self) -> frozenset[int]:
        base = MAJOR_SCALE if self.mode == "M" else NATURAL_MINOR + HARMONIC_MINOR_EXTRA + MELODIC_MINOR_EXTRA
        return frozenset((self.tonic + i) % 12 for i in base)

    def strict_diatonic(self) -> frozenset[int]:
        base = MAJOR_SCALE if self.mode == "M" else NATURAL_MINOR
        return frozenset((self.tonic + i) % 12 for i in base)


_PROFILES = []
for t in range(12):
    _PROFILES.append((t, "M", np.roll(KK_MAJOR, t)))
for t in range(12):
    _PROFILES.append((t, "m", np.roll(KK_MINOR, t)))
_PROF_MAT = np.stack([p[2] for p in _PROFILES])
_PROF_Z = (_PROF_MAT - _PROF_MAT.mean(1, keepdims=True)) / _PROF_MAT.std(1, keepdims=True)


def key_correlations(hist: np.ndarray) -> np.ndarray:
    """Pearson r of a 12-bin pitch-class histogram with all 24 KK profiles (zeros if the histogram is flat)."""
    h = np.asarray(hist, dtype=float)
    sd = h.std()
    if sd == 0:
        return np.zeros(24)
    hz = (h - h.mean()) / sd
    return _PROF_Z @ hz / 12.0


def best_key(hist: np.ndarray, prior: dict[tuple[int, str], float] | None = None) -> Key:
    r = key_correlations(hist)
    score = r.copy()
    if prior:
        for i, (t, m, _) in enumerate(_PROFILES):
            score[i] += prior.get((t, m), 0.0)
    i = int(np.argmax(score))
    return Key(_PROFILES[i][0], _PROFILES[i][1], float(r[i]))


# ---------------------------------------------------------------------------------------------- chords

# name -> (intervals above root, essential intervals, extension intervals that need a stronger presence)
TEMPLATES: dict[str, tuple[tuple[int, ...], frozenset[int], frozenset[int]]] = {
    "maj": ((0, 4, 7), frozenset({0, 4}), frozenset()),
    "min": ((0, 3, 7), frozenset({0, 3}), frozenset()),
    "dim": ((0, 3, 6), frozenset({0, 3, 6}), frozenset()),
    "aug": ((0, 4, 8), frozenset({0, 4, 8}), frozenset()),
    "sus4": ((0, 5, 7), frozenset({0, 5, 7}), frozenset()),
    "dom7": ((0, 4, 7, 10), frozenset({0, 4, 10}), frozenset()),
    "maj7": ((0, 4, 7, 11), frozenset({0, 4, 11}), frozenset()),
    "min7": ((0, 3, 7, 10), frozenset({0, 3, 10}), frozenset()),
    "minmaj7": ((0, 3, 7, 11), frozenset({0, 3, 11}), frozenset()),
    "hdim7": ((0, 3, 6, 10), frozenset({0, 3, 6, 10}), frozenset()),
    "dim7": ((0, 3, 6, 9), frozenset({0, 3, 6, 9}), frozenset()),
    "maj6": ((0, 4, 7, 9), frozenset({0, 4, 9}), frozenset()),
    "dom7b5": ((0, 4, 6, 10), frozenset({0, 4, 6, 10}), frozenset()),
    "dom9": ((0, 4, 7, 10, 2), frozenset({0, 4, 10, 2}), frozenset({2})),
    "dom7b9": ((0, 4, 7, 10, 1), frozenset({0, 4, 10, 1}), frozenset({1})),
    "maj9": ((0, 4, 7, 11, 2), frozenset({0, 4, 11, 2}), frozenset({2})),
    "min9": ((0, 3, 7, 10, 2), frozenset({0, 3, 10, 2}), frozenset({2})),
    "dom11": ((0, 7, 10, 2, 5), frozenset({0, 10, 2, 5}), frozenset({2, 5})),
    "dom13": ((0, 4, 7, 10, 2, 9), frozenset({0, 4, 10, 9}), frozenset({9})),
    "dom7s11": ((0, 4, 7, 10, 6), frozenset({0, 4, 10, 6}), frozenset({6})),
}
SEVENTH_QUALITIES = {"dom7", "maj7", "min7", "minmaj7", "hdim7", "dim7", "dom7b5"}
EXTENDED_QUALITIES = {"dom9", "dom7b9", "maj9", "min9", "dom11", "dom13", "dom7s11"}
DOMINANT_QUALITIES = {"dom7", "dom7b5", "dom9", "dom7b9", "dom11", "dom13", "dom7s11"}
MAJORISH = {"maj", "maj7", "maj6", "maj9", "dom7", "dom9", "dom13"}
MINORISH = {"min", "min7", "min9", "minmaj7"}

ESSENTIAL_MIN = 0.2  # essential chord tone must sound at least this share of the beat (summed over voices)
EXTENSION_MIN = 0.75  # extension tones (9, 11, 13, b9, #11) need three quarters of the beat: passing tones do not count
EXTENSION_PENALTY = 0.2  # score penalty (share of beat weight) per extension tone, so a triad plus a non-chord tone
#                          only becomes a 9th/11th/13th chord when the extra tone is strong


@dataclass
class Chord:
    root: int
    quality: str
    start: float
    dur: float
    bar: int
    bass: int | None  # lowest sounding pc at the start
    spells: frozenset[tuple[str, int]]  # spelled pitches sounding in the segment
    pcs: frozenset[int]


def _build_template_mats():
    names, roots, member, ess_n, ess_x, size = [], [], [], [], [], []
    for name, (ivs, ess, ext) in TEMPLATES.items():
        for r in range(12):
            m = np.zeros(12)
            for iv in ivs:
                m[(r + iv) % 12] = 1
            en = np.zeros(12)
            ex = np.zeros(12)
            for iv in ess:
                (ex if iv in ext else en)[(r + iv) % 12] = 1
            names.append(name)
            roots.append(r)
            member.append(m)
            ess_n.append(en)
            ess_x.append(ex)
            size.append(len(ivs) + EXTENSION_PENALTY / 0.04 * len(ext))
    return (names, np.array(roots), np.array(member), np.array(ess_n), np.array(ess_x), np.array(size, dtype=float))


_T_NAMES, _T_ROOTS, _T_MEMBER, _T_ESSN, _T_ESSX, _T_SIZE = _build_template_mats()
_T_ESSN_COUNT = _T_ESSN.sum(1)
_T_ESSX_COUNT = _T_ESSX.sum(1)


def label_beats(weights: np.ndarray, beat_durs: np.ndarray, bass_pcs: np.ndarray) -> list[tuple[int, str] | None]:
    """Vectorised template labelling. weights (B,12) duration per pitch class; bass_pcs (B,) or -1."""
    if len(weights) == 0:
        return []
    total = weights.sum(1)  # (B,)
    pres_e = (weights >= ESSENTIAL_MIN * beat_durs[:, None]).astype(float)
    pres_x = (weights >= EXTENSION_MIN * beat_durs[:, None]).astype(float)
    ok = (pres_e @ _T_ESSN.T >= _T_ESSN_COUNT - 1e-9) & (pres_x @ _T_ESSX.T >= _T_ESSX_COUNT - 1e-9)
    in_w = weights @ _T_MEMBER.T  # (B, T)
    out_w = total[:, None] - in_w
    bass_bonus = 0.15 * total[:, None] * (bass_pcs[:, None] == _T_ROOTS[None, :])
    score = in_w - 1.2 * out_w + bass_bonus - 0.04 * total[:, None] * (_T_SIZE[None, :] - 3)
    score = np.where(ok, score, -np.inf)
    best = score.argmax(1)
    out: list[tuple[int, str] | None] = []
    for i, j in enumerate(best):
        if not np.isfinite(score[i, j]) or score[i, j] <= 0.3 * total[i] or total[i] <= 0:
            out.append(None)
        else:
            out.append((int(_T_ROOTS[j]), _T_NAMES[j]))
    return out


def label_beat(weights: np.ndarray, beat_dur: float, bass_pc: int | None) -> tuple[int, str] | None:
    return label_beats(weights[None, :], np.array([beat_dur]), np.array([-1 if bass_pc is None else bass_pc]))[0]


class Analysis:
    """Lazily computed analysis views of one Piece, shared by all feature modules."""

    def __init__(self, piece: Piece):
        self.piece = piece

    @cached_property
    def notes(self) -> list[Note]:
        return self.piece.notes()

    @cached_property
    def arrays(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        ns = self.notes
        on = np.array([float(n.onset) for n in ns])
        en = np.array([float(n.end) for n in ns])
        midi = np.array([n.midi for n in ns], dtype=int)
        voice = np.array([n.voice for n in ns], dtype=int)
        return on, en, midi, voice

    @cached_property
    def bar_starts(self) -> np.ndarray:
        return np.array([float(b.start) for b in self.piece.bars] + [float(self.piece.end)])

    @cached_property
    def bar_pc_hist(self) -> np.ndarray:
        """(n_bars, 12) duration-weighted pitch-class histogram per bar."""
        nb = len(self.piece.bars)
        h = np.zeros((max(nb, 1), 12))
        on, en, midi, _ = self.arrays
        bs = self.bar_starts
        for o, e, m in zip(on, en, midi):
            i = max(0, int(np.searchsorted(bs, o, side="right")) - 1)
            while i < nb and bs[i] < e:
                ov = min(e, bs[i + 1]) - max(o, bs[i])
                if ov > 0:
                    h[i, m % 12] += ov
                i += 1
        return h

    @cached_property
    def global_key(self) -> Key:
        hist = self.bar_pc_hist.sum(0)
        prior: dict[tuple[int, str], float] = {}
        if self.piece.bars:
            t = (7 * self.piece.bars[0].key_sharps) % 12  # major tonic of the key signature
            prior[(t, "M")] = prior.get((t, "M"), 0) + 0.1
            prior[((t + 9) % 12, "m")] = prior.get(((t + 9) % 12, "m"), 0) + 0.1
        ns = self.notes
        if ns:
            # final bass: the lowest note still sounding at the end of the piece
            end = max(n.end for n in ns)
            final = [n for n in ns if n.end == end]
            final_bass = min(final, key=lambda n: n.midi).pc
            for mode in ("M", "m"):
                prior[(final_bass, mode)] = prior.get((final_bass, mode), 0) + 0.1
        return best_key(hist, prior)

    @cached_property
    def local_keys(self) -> list[Key]:
        """Key per bar from an 8-bar window (bars b-3..b+4), with a small bonus for the global key."""
        h = self.bar_pc_hist
        nb = len(self.piece.bars)
        cs = np.vstack([np.zeros(12), np.cumsum(h, 0)])
        g = self.global_key
        out = []
        for b in range(nb):
            lo, hi = max(0, b - 3), min(nb, b + 5)
            out.append(best_key(cs[hi] - cs[lo], {(g.tonic, g.mode): 0.05}))
        return out

    @cached_property
    def beats(self) -> list[tuple[float, float, int]]:
        """(start, duration, bar index) for every beat of the piece."""
        out = []
        for bi, b in enumerate(self.piece.bars):
            bl = beat_length(b.ts)
            t = b.start
            end = b.start + b.length
            while t < end:
                d = min(bl, end - t)
                out.append((float(t), float(d), bi))
                t += bl
        return out

    @cached_property
    def beat_chords(self) -> list[tuple[int, str] | None]:
        on, en, midi, _ = self.arrays
        beats = self.beats
        if not beats:
            self._beat_weights = np.zeros((0, 12))  # beat_weights/chords of a piece without beats: empty, not an error
            return []
        starts = np.array([b[0] for b in beats] + [beats[-1][0] + beats[-1][1]])
        w = np.zeros((len(beats), 12))
        bass = [None] * len(beats)
        bass_m = [999] * len(beats)
        for o, e, m in zip(on, en, midi):
            i = max(0, int(np.searchsorted(starts, o, side="right")) - 1)
            while i < len(beats) and starts[i] < e:
                ov = min(e, starts[i + 1]) - max(o, starts[i])
                if ov > 0:
                    w[i, m % 12] += ov
                    if o <= starts[i] + 1e-9 and m < bass_m[i]:
                        bass_m[i] = m
                        bass[i] = m % 12
                i += 1
        self._beat_weights = w
        durs = np.array([b[1] for b in beats])
        bpc = np.array([-1 if b is None else b for b in bass])
        return label_beats(w, durs, bpc)

    @cached_property
    def beat_weights(self) -> np.ndarray:
        _ = self.beat_chords
        return self._beat_weights

    @cached_property
    def chords(self) -> list[Chord]:
        """Harmonic segments: consecutive beats with the same (root, quality) merged; unlabelled beats break them."""
        out: list[Chord] = []
        lab = self.beat_chords
        beats = self.beats
        w = self.beat_weights
        notes = self.notes
        on = self.arrays[0]
        cur: Chord | None = None
        for i, l in enumerate(lab):
            if l is None:
                cur = None
                continue
            start, dur, bar = beats[i]
            if cur is not None and (cur.root, cur.quality) == l and abs(cur.start + cur.dur - start) < 1e-9:
                cur.dur += dur
                cur.pcs = cur.pcs | frozenset(np.nonzero(w[i] > 0)[0].tolist())
                continue
            # bass: lowest note sounding at the beat start
            lo = int(np.searchsorted(on, start + 1e-9, side="right"))
            sounding = [n for n in notes[max(0, lo - 64):lo] if n.onset <= start + 1e-9 < float(n.end)]
            bass = min(sounding, key=lambda n: n.midi).pc if sounding else None
            spells = frozenset(n.spell for n in sounding if n.spell is not None)
            cur = Chord(l[0], l[1], start, dur, bar, bass, spells, frozenset(np.nonzero(w[i] > 0)[0].tolist()))
            out.append(cur)
        return out

    @cached_property
    def bar_roots(self) -> list[tuple[int, str] | None]:
        """Dominant harmony per bar (root, quality) by summed beat duration; None if no beat was labelled."""
        nb = len(self.piece.bars)
        acc: list[dict] = [dict() for _ in range(nb)]
        for (start, dur, bar), lab in zip(self.beats, self.beat_chords):
            if lab is None:
                continue
            acc[bar][lab] = acc[bar].get(lab, 0.0) + dur
        out: list[tuple[int, str] | None] = []
        for d in acc:
            if not d:
                out.append(None)
                continue
            # prefer the chord on the downbeat when tied
            out.append(max(d.items(), key=lambda kv: kv[1])[0])
        return out

    @cached_property
    def melody(self) -> list[Note]:
        """Top line: the highest attacked note of voice 1 (the top staff in canonical ABC) at each onset."""
        if not self.piece.voices:
            return []
        v1 = min(self.piece.voices)
        mel: dict[Fraction, Note] = {}
        for n in self.notes:
            if n.voice != v1:
                continue
            if n.onset not in mel or n.midi > mel[n.onset].midi:
                mel[n.onset] = n
        return [mel[k] for k in sorted(mel)]

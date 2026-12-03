"""Experiment C candidate targets: galant/Classical (1760-1800) style markers, computed from notes only.

Every target is signed so that HIGHER = closer to the expected 1760-1800 style (DESIGN.md section 4 states the
expected direction of each before any target piece was scored). Each is computed per piece from the canonical-ABC
reader of the eval lane (`mteval.piece.parse_abc`, `mteval.theory.Analysis`), imported read-only. Nothing here is
ever used by training, prompting, sampling or selection: targets are computed only on frozen outputs and on real
pieces (charter rule 4).

Roles. The melody is the eval lane's top line (`Analysis.melody`: highest attack of the top staff). Accompaniment
voices are all other voices with at least 8 attacks. A one-voice piece has no accompaniment: accompaniment targets
score 0 for it ("no such pattern"), as H6 scores incoherent pieces 0 in phase one.

Candidates (name: definition; expected 1760-1800 > <=1750):
  c_alberti          share of bars in which some accompaniment voice starts an Alberti group: 4 contiguous
                     single-note attacks of equal duration <= half a beat, pitches (a, c, b, c) with a < b < c and
                     c - a <= 12 semitones (low-high-middle-high).
  c_broken_chord     share of bars in which some accompaniment voice starts a broken-chord group: 4 contiguous
                     single-note attacks of equal duration <= half a beat, every interval 3-12 semitones, >= 3
                     distinct pitch classes, all inside one triad or seventh chord.
  c_drum_bass        share of bars in which some accompaniment voice starts 4 contiguous equal attacks of the same
                     pitch (or the same chord) of duration <= half a beat (repeated-note "drum" bass).
  c_harm_stasis      share of adjacent labelled beat pairs whose chord label (root, quality) is unchanged: 1 minus
                     the harmonic rhythm per beat (slower harmonic rhythm = higher).
  c_mel_acc_contrast rhythmic regularity of the most regular accompaniment voice minus that of the melody;
                     regularity = share of consecutive bar pairs (both with attacks in that voice) whose onset
                     positions within the bar are identical. 0 for one-voice pieces.
  c_period4          among melodic caesura bars (below), the share at bar numbers divisible by 4 (bar 1 = first
                     full bar); 0 for pieces with fewer than 2 caesuras.
  c_parallel_period  share of aligned 8-bar windows (bars 8k+1..8k+8) whose bars 5-6 restate bars 1-2: mean
                     transposition-invariant Jaccard similarity of the two bar pairs' melodies >= 0.5.
  c_half_cadence     among caesura bars, the share whose last labelled chord is a major triad or dominant seventh on
                     the dominant of the bar's local key; 0 for pieces with fewer than 2 caesuras.
  c_cadential64      cadential 6/4 progressions per 100 labelled beats: a beat labelled a tonic triad of the local key
                     with the dominant in the bass, followed within 2 beats by a beat labelled a major triad or
                     dominant seventh on the dominant with the same bass pitch class.

Caesura bar: a bar (not the last) containing a melody attack in its second half whose inter-onset interval to the
next melody attack (or to the piece end) is at least one beat and at least twice the piece's median melody IOI.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

_EVAL_SRC = Path(__file__).resolve().parents[3] / "eval" / "src"
if str(_EVAL_SRC) not in sys.path:
    sys.path.insert(0, str(_EVAL_SRC))

from mteval.features.form import _groove_consistency, bar_melodies, jaccard  # noqa: E402
from mteval.piece import Event, Piece, parse_abc  # noqa: E402
from mteval.theory import Analysis, beat_length  # noqa: E402

TARGETS = ("c_alberti", "c_broken_chord", "c_drum_bass", "c_harm_stasis", "c_mel_acc_contrast", "c_period4",
           "c_parallel_period", "c_half_cadence", "c_cadential64")
FEATURE_VERSION = 1

_CHORD_SETS = []
for _r in range(12):
    for _ivs in ((0, 4, 7), (0, 3, 7), (0, 3, 6), (0, 4, 8), (0, 4, 7, 10), (0, 4, 7, 11), (0, 3, 7, 10),
                 (0, 3, 6, 10), (0, 3, 6, 9)):
        _CHORD_SETS.append(frozenset((_r + i) % 12 for i in _ivs))
DOMINANT_QUALITIES = {"maj", "dom7"}  # a major triad or dominant seventh (mteval.theory template names)


def _voice_attacks(evs: list[Event]) -> list[Event]:
    return [e for e in evs if e.attack]


def _groups(evs: list[Event], piece: Piece, size: int = 4):
    """Yield (bar index, group) for each run of `size` contiguous attacked events of equal duration <= half a beat,
    each starting where the previous ends (no rests, no ties in between)."""
    seq = [e for e in evs if not e.tie_in]
    for i in range(len(seq) - size + 1):
        g = seq[i:i + size]
        if any(e.is_rest for e in g):
            continue
        d = g[0].dur
        if any(e.dur != d for e in g):
            continue
        if any(g[j + 1].onset != g[j].onset + g[j].dur for j in range(size - 1)):
            continue
        bi = piece.bar_index_at(g[0].onset)
        if d > beat_length(piece.bars[bi].ts) / 2:
            continue
        yield bi, g


def _is_alberti(g: list[Event]) -> bool:
    if any(len(e.midis) != 1 for e in g):
        return False
    a, c, b, c2 = (e.midis[0] for e in g)
    return a < b < c and c2 == c and c - a <= 12


def _is_broken_chord(g: list[Event]) -> bool:
    if any(len(e.midis) != 1 for e in g):
        return False
    ps = [e.midis[0] for e in g]
    if any(not 3 <= abs(ps[j + 1] - ps[j]) <= 12 for j in range(len(ps) - 1)):
        return False
    pcs = frozenset(p % 12 for p in ps)
    return len(pcs) >= 3 and any(pcs <= s for s in _CHORD_SETS)


def _is_drum(g: list[Event]) -> bool:
    return len({e.midis for e in g}) == 1


def accompaniment_voices(piece: Piece) -> list[int]:
    if len(piece.voices) < 2:
        return []
    top = min(piece.voices)
    return [v for v, evs in piece.voices.items() if v != top and sum(1 for e in evs if e.attack) >= 8]


def _pattern_bar_share(piece: Piece, acc: list[int], test) -> float:
    nb = len(piece.bars)
    if not acc or nb == 0:
        return 0.0
    hit = set()
    for v in acc:
        for bi, g in _groups(piece.voices[v], piece):
            if bi not in hit and test(g):
                hit.add(bi)
    return len(hit) / nb


def _regularity(piece: Piece, evs: list[Event]) -> float | None:
    bars = piece.bars
    pos: list[set] = [set() for _ in bars]
    for e in evs:
        if e.attack:
            bi = piece.bar_index_at(e.onset)
            pos[bi].add(e.onset - bars[bi].start)
    pairs = [(pos[i - 1], pos[i]) for i in range(1, len(bars)) if pos[i - 1] and pos[i]]
    if not pairs:
        return None
    return sum(1 for x, y in pairs if x == y) / len(pairs)


def _first_full_bar(piece: Piece) -> int:
    if len(piece.bars) > 1:
        b0 = piece.bars[0]
        if b0.nominal is not None and b0.length < b0.nominal:
            return 1
    return 0


def caesura_bars(a: Analysis) -> list[int]:
    mel = a.melody
    piece = a.piece
    if len(mel) < 4 or len(piece.bars) < 2:
        return []
    ons = [n.onset for n in mel]
    iois = [ons[i + 1] - ons[i] for i in range(len(ons) - 1)] + [max(Fraction(0), piece.end - ons[-1])]
    med = Fraction(sorted(iois)[len(iois) // 2])
    out = set()
    last = len(piece.bars) - 1
    for n, ioi in zip(mel, iois):
        bi = piece.bar_index_at(n.onset)
        if bi >= last:
            continue
        b = piece.bars[bi]
        if n.onset - b.start < b.length / 2:
            continue
        if ioi >= beat_length(b.ts) and ioi >= 2 * med:
            out.add(bi)
    return sorted(out)


def compute_targets(piece: Piece) -> dict[str, float]:
    a = Analysis(piece)
    nb = len(piece.bars)
    acc = accompaniment_voices(piece)
    out: dict[str, float] = {}
    out["c_alberti"] = _pattern_bar_share(piece, acc, _is_alberti)
    out["c_broken_chord"] = _pattern_bar_share(piece, acc, _is_broken_chord)
    out["c_drum_bass"] = _pattern_bar_share(piece, acc, _is_drum)

    # harmonic stasis over adjacent labelled beats
    beats, labs = a.beats, a.beat_chords
    same = tot = 0
    for i in range(1, len(labs)):
        if labs[i] is None or labs[i - 1] is None:
            continue
        if abs(beats[i - 1][0] + beats[i - 1][1] - beats[i][0]) > 1e-9:
            continue
        tot += 1
        same += labs[i] == labs[i - 1]
    out["c_harm_stasis"] = same / tot if tot else 0.0

    # melody vs accompaniment regularity
    if acc:
        regs = [r for r in (_regularity(piece, piece.voices[v]) for v in acc) if r is not None]
        top = min(piece.voices)
        mel_evs = [e for e in piece.voices[top]]
        rm = _regularity(piece, mel_evs)
        out["c_mel_acc_contrast"] = (max(regs) - rm) if regs and rm is not None else 0.0
    else:
        out["c_mel_acc_contrast"] = 0.0

    # phrase structure
    f0 = _first_full_bar(piece)
    cz = [b for b in caesura_bars(a) if b >= f0]
    if len(cz) >= 2:
        out["c_period4"] = sum(1 for b in cz if (b - f0 + 1) % 4 == 0) / len(cz)
    else:
        out["c_period4"] = 0.0
    _, rel, _ = bar_melodies(a)
    wins = hits = 0
    k = f0
    while k + 8 <= nb:
        wins += 1
        s = (jaccard(rel[k], rel[k + 4]) + jaccard(rel[k + 1], rel[k + 5])) / 2
        if (rel[k] or rel[k + 1]) and s >= 0.5:
            hits += 1
        k += 8
    out["c_parallel_period"] = hits / wins if wins else 0.0

    # cadences
    lk = a.local_keys
    if len(cz) >= 2:
        hc = 0
        for b in cz:
            last = None
            for (start, dur, bar), lab in zip(beats, labs):
                if bar == b and lab is not None:
                    last = lab
            if last is not None and lk:
                dom = (lk[b].tonic + 7) % 12
                if last[0] == dom and last[1] in DOMINANT_QUALITIES:
                    hc += 1
        out["c_half_cadence"] = hc / len(cz)
    else:
        out["c_half_cadence"] = 0.0
    out["c_cadential64"] = cadential64_rate(a)
    return out


def _beat_bass(a: Analysis) -> list[int | None]:
    """Lowest pitch class attacked or sounding at each beat start."""
    on, en, midi, _ = a.arrays
    res = []
    for start, dur, _ in a.beats:
        m = (on <= start + 1e-9) & (en > start + 1e-9)
        res.append(int(midi[m].min() % 12) if m.any() else None)
    return res


def cadential64_rate(a: Analysis) -> float:
    labs, beats = a.beat_chords, a.beats
    nlab = sum(1 for l in labs if l is not None)
    if nlab == 0:
        return 0.0
    bass = _beat_bass(a)
    lk = a.local_keys
    n = 0
    i = 0
    while i < len(labs):
        lab = labs[i]
        if lab is not None and lk:
            key = lk[beats[i][2]]
            tonic, dom = key.tonic % 12, (key.tonic + 7) % 12
            if lab[0] == tonic and lab[1] in ("maj", "min") and bass[i] == dom:
                for j in (i + 1, i + 2):
                    if j < len(labs) and labs[j] is not None and labs[j][0] == dom and \
                            labs[j][1] in DOMINANT_QUALITIES and bass[j] == dom:
                        n += 1
                        i = j
                        break
        i += 1
    return 100.0 * n / nlab


def coherence(piece: Piece) -> dict[str, float]:
    """The eval lane's two coherence descriptors (P1 section 7), same definitions."""
    a = Analysis(piece)
    return {"coh_bar_validity": 1.0 - piece.bar_errors / piece.voice_bars if piece.voice_bars else 1.0,
            "coh_groove_consistency": _groove_consistency(a)}


def score_abc(abc: str) -> dict[str, float]:
    p = parse_abc(abc)
    out = coherence(p)
    out.update(compute_targets(p))
    out["n_voices"] = float(len(p.voices))
    out["n_bars"] = float(len(p.bars))
    return out

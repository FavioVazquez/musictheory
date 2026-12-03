"""Copy / originality detection against the training corpus.

1. Longest copied span (the disqualification rule). Every voice becomes a sequence of (pitch interval, inter-onset
   interval) tokens, which is transposition-invariant, so one index covers all transpositions. K-gram hashes of
   the training corpus are stored in a sorted array; a sample's copied span is the longest run of consecutive
   K-grams that match the *same* training voice on the same alignment (diagonal). The span is converted to bars of
   the sample's metre; >= 4 bars disqualifies the sample (pre-registered).

2. Originality report after Yin, Reuben, Stepney & Collins (2022, SN Computer Science 3:340): windows of n beats
   (n = 8 and 16 crotchet beats, 50% overlap) from a sample are compared with the training corpus by the
   cardinality score cs(q, r) = |(q + t) ∩ r| / max(|q|, |r|) over points (onset in beats, morphetic pitch),
   maximised over translations t in time and pitch. Originality OS = 1 - max cs. Exhaustive comparison against a
   large corpus is too slow, so targets are restricted to the M training pieces sharing the most K-grams with the
   sample (candidate retrieval; documented deviation). The baseline is the same computation for held-out real
   pieces; Yin et al. ask whether the generated mean falls inside the baseline 95% CI (no fixed threshold).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

from .piece import STEP_SEMI, Piece

K_DEFAULT = 8
MIN_DISTINCT = 5  # a copied span must contain at least this many distinct (interval, IOI) tokens
_MASK = (1 << 61) - 1
_STEPS = "CDEFGAB"


def voice_tokens(piece: Piece) -> dict[int, tuple[list[int], list[Fraction]]]:
    """voice -> (token ids, attack onsets). Token = hash of (interval from the previous attack's top pitch, IOI)."""
    out = {}
    for v, evs in piece.voices.items():
        att = [(e.onset, max(e.midis)) for e in evs if e.attack]
        toks: list[int] = []
        ons: list[Fraction] = []
        for i in range(1, len(att)):
            iv = att[i][1] - att[i - 1][1]
            ioi = att[i][0] - att[i - 1][0]
            toks.append(hash((iv, ioi.numerator, ioi.denominator)) & _MASK)
            ons.append(att[i - 1][0])
        if att:
            ons.append(att[-1][0])
        out[v] = (toks, ons)
    return out


def kgram_hashes(toks: list[int], k: int) -> np.ndarray:
    if len(toks) < k:
        return np.zeros(0, dtype=np.int64)
    arr = np.array(toks, dtype=np.uint64)
    h = np.zeros(len(toks) - k + 1, dtype=np.uint64)
    P = np.uint64(1_000_003)
    with np.errstate(over="ignore"):
        for j in range(k):
            h = h * P + arr[j:len(toks) - k + 1 + j]
    return h.view(np.int64)


@dataclass
class CopyIndex:
    k: int
    hashes: np.ndarray  # sorted int64
    doc: np.ndarray  # int32 piece index
    voice: np.ndarray  # int16
    pos: np.ndarray  # int32 position of the k-gram in the voice sequence
    ids: list[str]

    @classmethod
    def build(cls, items, k: int = K_DEFAULT) -> "CopyIndex":
        """items: iterable of (id, Piece)."""
        hs, ds, vs, ps, ids = [], [], [], [], []
        for di, (pid, piece) in enumerate(items):
            ids.append(pid)
            for v, (toks, _) in voice_tokens(piece).items():
                h = kgram_hashes(toks, k)
                if not len(h):
                    continue
                hs.append(h)
                ds.append(np.full(len(h), di, dtype=np.int32))
                vs.append(np.full(len(h), v, dtype=np.int16))
                ps.append(np.arange(len(h), dtype=np.int32))
        if hs:
            H = np.concatenate(hs)
            order = np.argsort(H, kind="stable")
            return cls(k, H[order], np.concatenate(ds)[order], np.concatenate(vs)[order], np.concatenate(ps)[order],
                       ids)
        z = np.zeros(0, dtype=np.int64)
        return cls(k, z, z.astype(np.int32), z.astype(np.int16), z.astype(np.int32), ids)

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        np.savez(path, k=self.k, hashes=self.hashes, doc=self.doc, voice=self.voice, pos=self.pos,
                 ids=np.array(self.ids, dtype=object))

    @classmethod
    def load(cls, path: str) -> "CopyIndex":
        z = np.load(path, allow_pickle=True)
        return cls(int(z["k"]), z["hashes"], z["doc"], z["voice"], z["pos"], list(z["ids"]))

    def lookup(self, h: int, cap: int) -> tuple[np.ndarray, np.ndarray, np.ndarray] | None:
        lo = np.searchsorted(self.hashes, h, side="left")
        hi = np.searchsorted(self.hashes, h, side="right")
        if hi - lo > cap:
            return None  # too common: treated as a wildcard that neither starts nor breaks a run
        return self.doc[lo:hi], self.voice[lo:hi], self.pos[lo:hi]


@dataclass
class CopyResult:
    longest_notes: int  # attacks in the longest copied span
    longest_bars: float  # its duration in bars of the sample
    longest_source: str | None
    candidates: list[tuple[str, int]]  # top training pieces by number of shared k-grams


def longest_copy(piece: Piece, index: CopyIndex, cap: int = 2000, top_m: int = 20) -> CopyResult:
    best_len = 0
    best_span: tuple[Fraction, Fraction] | None = None
    best_src: int | None = None
    shared: dict[int, int] = {}
    bar_nominal = _typical_bar(piece)
    for v, (toks, ons) in voice_tokens(piece).items():
        hs = kgram_hashes(toks, index.k)
        runs: dict[tuple[int, int, int], int] = {}
        for i, h in enumerate(hs.tolist()):
            hit = index.lookup(h, cap)
            new: dict[tuple[int, int, int], int] = {}
            if hit is None:
                new = {key: r + 1 for key, r in runs.items()}
            else:
                d, vv, p = hit
                for dd, v2, pp in zip(d.tolist(), vv.tolist(), p.tolist()):
                    key = (dd, v2, pp - i)
                    new[key] = runs.get(key, 0) + 1
                for dd in set(d.tolist()):
                    shared[dd] = shared.get(dd, 0) + 1
            runs = new
            for key, r in runs.items():
                if r > best_len:
                    start = i - r + 1
                    if len(set(toks[start:i + index.k])) < MIN_DISTINCT:
                        continue  # trivial repetition (repeated chords, a trill): not counted as a copy
                    best_len = r
                    # span covers tokens start .. i + k - 1, i.e. attacks start .. i + k
                    end_att = min(i + index.k, len(ons) - 1)
                    best_span = (ons[start], ons[end_att])
                    best_src = key[0]
    notes = best_len + index.k if best_len else 0
    bars = float((best_span[1] - best_span[0]) / bar_nominal) if best_span else 0.0
    cands = sorted(shared.items(), key=lambda kv: -kv[1])[:top_m]
    return CopyResult(notes, bars, index.ids[best_src] if best_src is not None else None,
                      [(index.ids[d], c) for d, c in cands])


def _typical_bar(piece: Piece) -> Fraction:
    lens: dict[Fraction, int] = {}
    for b in piece.bars:
        n = b.nominal or b.length
        lens[n] = lens.get(n, 0) + 1
    return max(lens.items(), key=lambda kv: kv[1])[0] if lens else Fraction(4)


# ---------------------------------------------------------------------------------------------- originality


def point_set(piece: Piece) -> np.ndarray:
    """(onset in crotchet beats, morphetic pitch) points, duplicates removed, sorted by onset."""
    pts = set()
    for n in piece.notes():
        if n.spell is not None:
            letter, alter = n.spell
            octave = (n.midi - alter - STEP_SEMI[letter]) // 12 - 1
            morph = 7 * octave + _STEPS.index(letter)
        else:
            morph = round(n.midi * 7 / 12)
        pts.add((float(n.onset), morph))
    if not pts:
        return np.zeros((0, 2))
    a = np.array(sorted(pts))
    return a


def cardinality_score(q: np.ndarray, r: np.ndarray, window: float) -> float:
    """max over translations t of |(q+t) ∩ r_w| / max(|q|, |r_w|), r_w = points of r inside the translated window.

    Candidate translations are all point-pair differences; the 5 most frequent are checked against the window
    density of r. Times are compared on a 1/48-beat grid.
    """
    if len(q) == 0 or len(r) == 0:
        return 0.0
    dti = np.round((r[None, :, 0] - q[:, None, 0]) * 48).astype(np.int64).ravel()
    dp = (r[None, :, 1] - q[:, None, 1]).astype(np.int64).ravel()
    key = dti * 100_000 + (dp + 50_000)
    vals, counts = np.unique(key, return_counts=True)
    best = 0.0
    q0 = q[0, 0]
    for j in np.argsort(-counts, kind="stable")[:5]:
        t = (vals[j] // 100_000) / 48.0
        lo = q0 + t
        nr = int(((r[:, 0] >= lo - 1e-9) & (r[:, 0] < lo + window - 1e-9)).sum())
        best = max(best, counts[j] / max(len(q), nr))
    return float(min(best, 1.0))


def originality(piece: Piece, targets: list[np.ndarray], window_beats: float) -> list[float]:
    """OS = 1 - max cs for each window of n beats (50% overlap) of `piece` with >= 3 points."""
    q_all = point_set(piece)
    if len(q_all) == 0:
        return []
    end = float(piece.end)
    out = []
    starts = np.arange(0.0, max(end - window_beats, 0.0) + 1e-9, window_beats / 2)
    for t in starts:
        q = q_all[(q_all[:, 0] >= t) & (q_all[:, 0] < t + window_beats)]
        if len(q) >= 3:
            best = max((cardinality_score(q, r, window_beats) for r in targets), default=0.0)
            out.append(1.0 - best)
    return out

"""H6 modernism metrics and the trend-line pitch metrics (tritone, non-diatonic share).

Noise also scores as "atonal", so every H6 metric is interpreted only together with the coherence metrics
(see features/form.py and features/__init__.py); the pre-registration states the pairing.
"""

from __future__ import annotations

import math

import numpy as np

from ..theory import Analysis, best_key, key_correlations

WT = [frozenset(range(0, 12, 2)), frozenset(range(1, 12, 2))]
OCT = [frozenset((s + i) % 12 for i in (0, 1, 3, 4, 6, 7, 9, 10)) for s in range(3)]


def _sharps_of(tonic: int, mode: str) -> int:
    t = tonic if mode == "M" else (tonic + 3) % 12
    s = (t * 7) % 12  # C=0 G=1 ... ; map to -5..6
    return s - 12 if s > 6 else s


def _kidx(k) -> int:
    return k.tonic + (0 if k.mode == "M" else 12)


ROW_MAX_STEPS = 7  # a row has at most 7 of its 11 intervals within 2 semitones
ROW_MAX_PERIOD = 4  # interval sizes repeating with period <= 4 (one mismatch allowed) make a sequence


def is_row(midis: list[int]) -> bool:
    """12 attacks (MIDI, in register) that form a twelve-tone row: all 12 pitch classes, fewer than 8 of the 11
    intervals within 2 semitones (excludes chromatic scales and chromatic voice-leading), and interval sizes not
    periodic with period <= 4 (excludes sequences: diminished-seventh chains, alternating-interval cycles)."""
    if len(midis) != 12 or len({m % 12 for m in midis}) != 12:
        return False
    iv = [b - a for a, b in zip(midis, midis[1:])]
    if sum(abs(x) <= 2 for x in iv) > ROW_MAX_STEPS:
        return False
    for p in range(1, ROW_MAX_PERIOD + 1):
        if sum(abs(iv[i]) != abs(iv[i + p]) for i in range(len(iv) - p)) <= 1:
            return False
    return True


def modern_features(a: Analysis) -> dict[str, float]:
    out: dict[str, float] = {}
    piece = a.piece
    h = a.bar_pc_hist
    nb = len(piece.bars)
    out["h6_key_clarity"] = float(a.global_key.r)
    # local key clarity: non-overlapping 4-bar windows with at least 8 attacks
    on = a.arrays[0]
    bs = a.bar_starts
    vals = []
    for b in range(0, nb, 4):
        hi = min(nb, b + 4)
        n_att = int(((on >= bs[b]) & (on < bs[hi])).sum())
        if n_att >= 8:
            vals.append(float(key_correlations(h[b:hi].sum(0)).max()))
    out["h6_local_key_clarity"] = float(np.mean(vals)) if vals else float("nan")
    # pitch-class entropy over attack counts (bits), as in MusPy
    cnt = np.zeros(12)
    for n in a.notes:
        cnt[n.pc] += 1
    p = cnt / cnt.sum() if cnt.sum() else cnt
    out["h6_pc_entropy"] = float(-sum(x * math.log2(x) for x in p if x > 0))
    # whole-tone / octatonic bars
    wt = octn = elig4 = elig5 = 0
    for b in range(nb):
        pcs = frozenset(np.nonzero(h[b] >= 0.1)[0].tolist())
        if len(pcs) >= 4:
            elig4 += 1
            if any(pcs <= w for w in WT):
                wt += 1
        if len(pcs) >= 5:
            elig5 += 1
            if any(pcs <= o for o in OCT):
                octn += 1
    out["h6_wholetone_bar_share"] = wt / max(1, elig4)
    out["h6_octatonic_bar_share"] = octn / max(1, elig5)
    # quartal sonorities: at each attack time, >= 3 distinct sounding pitches stacked only in perfect 4ths
    notes = a.notes
    times = sorted({n.onset for n in notes})
    quartal = elig = 0
    j = 0
    active: list = []
    for t in times:
        while j < len(notes) and notes[j].onset <= t:
            active.append(notes[j])
            j += 1
        active = [n for n in active if n.end > t]
        ms = sorted({n.midi for n in active})
        if len(ms) >= 3:
            elig += 1
            if all(ms[k + 1] - ms[k] == 5 for k in range(len(ms) - 1)):
                quartal += 1
    out["h6_quartal_slice_share"] = quartal / max(1, elig)
    # twelve-tone rows: 12 consecutive attacks of one voice covering all 12 pitch classes, not a chromatic/scalar
    # line and not a sequence (build v1 dry run, draft-3: those were 54 of 55 flagged held-out windows)
    rows = 0
    for v, evs in piece.voices.items():
        seq = [max(e.midis) for e in evs if e.attack]
        k = 0
        while k + 12 <= len(seq):
            if is_row(seq[k:k + 12]):
                rows += 1
                k += 12
            else:
                k += 1
    out["h6_twelve_tone_rows"] = float(rows)
    # metre
    irregular = sum(1 for b in piece.bars if b.ts and b.ts[0] in (5, 7, 10, 11, 13, 14, 15) and b.ts[1] <= 8
                    and not (b.ts[0] == 15 and b.ts[1] == 8))
    out["h6_irregular_meter_bar_share"] = irregular / max(1, nb)
    changes = sum(1 for i in range(1, nb) if piece.bars[i].ts != piece.bars[i - 1].ts)
    out["h6_meter_changes_per16"] = 16.0 * changes / max(1, nb)
    # polytonality: 4-bar windows where two voices (each >= 8 attacks, r >= 0.6) imply key signatures >= 3 apart
    poly = elig_w = 0
    vids = list(piece.voices)
    if len(vids) >= 2:
        vh = {v: np.zeros((nb, 12)) for v in vids}
        for n in notes:
            bi = piece.bar_index_at(n.onset)
            vh[n.voice][bi, n.pc] += float(n.dur)
        vcount = {v: np.zeros(nb) for v in vids}
        for n in notes:
            vcount[n.voice][piece.bar_index_at(n.onset)] += 1
        for b in range(0, nb, 4):
            hi = min(nb, b + 4)
            ks = []
            for v in vids:
                if vcount[v][b:hi].sum() >= 8:
                    hv = vh[v][b:hi].sum(0)
                    k = best_key(hv)
                    if k.r >= 0.75:
                        ks.append((k, key_correlations(hv)))
            if len(ks) >= 2:
                elig_w += 1
                found = False
                for x in range(len(ks)):
                    for y in range(x + 1, len(ks)):
                        (k1, r1), (k2, r2) = ks[x], ks[y]
                        d = abs(_sharps_of(k1.tonic, k1.mode) - _sharps_of(k2.tonic, k2.mode))
                        d = min(d, 12 - d)
                        # each voice must fit its own key well and the other voice's key badly
                        if d >= 3 and r1[_kidx(k2)] < 0.5 and r2[_kidx(k1)] < 0.5:
                            found = True
                poly += found
    out["h6_polytonal_window_share"] = poly / max(1, elig_w)
    return out


# Nakamura & Kaneko (2019), "Statistical evolutionary laws in music styles", Sci. Rep. 9:15993: the 20 bigrams of
# pitch-class intervals that cannot be realised on a diatonic scale
NK_NONDIATONIC = frozenset({
    (1, 1), (1, 3), (1, 8), (1, 10), (2, 11), (3, 1), (3, 8), (4, 4), (4, 9), (4, 11),
    (8, 1), (8, 3), (8, 8), (9, 4), (9, 11), (10, 1), (11, 2), (11, 4), (11, 9), (11, 11),
})


def nk_intervals(a: Analysis) -> list[int]:
    """Key-free pitch-class interval stream after Nakamura & Kaneko: all notes ordered by (onset, pitch ascending)
    (their order was MIDI-file order; ours is fixed and documented), x_n = (pc_{n+1} - pc_n) mod 12, zeros dropped.
    Melodic and harmonic intervals are mixed, as in the paper."""
    pcs = [n.pc for n in a.notes]
    xs = [(pcs[i + 1] - pcs[i]) % 12 for i in range(len(pcs) - 1)]
    return [x for x in xs if x != 0]


def trend_pitch_features(a: Analysis) -> dict[str, float]:
    """Pitch metrics for the trend test. Primary (published definitions): tr_nk_tritone_freq, tr_nk_nondiatonic_freq.
    Secondary (ours, key-aware):

    * tr_tritone_vertical_share: share of labelled-or-not beats whose strongly sounding pitch classes (>= 20% of the
      beat) contain a tritone pair.
    * tr_tritone_melodic_share: share of top-line melodic intervals that are tritones (6 or 18 semitones).
    * tr_nondiatonic_share: duration-weighted share of notes outside the (natural/harmonic/melodic) scale of the
      bar's local key.
    """
    out: dict[str, float] = {}
    xs = nk_intervals(a)
    out["tr_nk_tritone_freq"] = sum(1 for x in xs if x == 6) / len(xs) if xs else float("nan")
    out["tr_nk_nondiatonic_freq"] = (
        sum(1 for i in range(len(xs) - 1) if (xs[i], xs[i + 1]) in NK_NONDIATONIC) / len(xs) if xs else float("nan")
    )
    w = a.beat_weights
    durs = np.array([b[1] for b in a.beats]) if a.beats else np.zeros(0)
    if len(w):
        strong = w >= 0.2 * durs[:, None]
        tri = strong & np.roll(strong, -6, axis=1)
        out["tr_tritone_vertical_share"] = float(tri.any(1).mean())
    else:
        out["tr_tritone_vertical_share"] = 0.0
    mel = a.melody
    ivs = [abs(mel[i + 1].midi - mel[i].midi) for i in range(len(mel) - 1)]
    ivs = [x for x in ivs if x > 0]
    out["tr_tritone_melodic_share"] = sum(1 for x in ivs if x in (6, 18)) / max(1, len(ivs))
    keys = a.local_keys
    tot = nond = 0.0
    for n in a.notes:
        k = keys[min(a.piece.bar_index_at(n.onset), len(keys) - 1)]
        d = float(n.dur)
        tot += d
        if n.pc not in k.diatonic():
            nond += d
    out["tr_nondiatonic_share"] = nond / tot if tot else 0.0
    return out

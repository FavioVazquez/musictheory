"""H1 notated swing and H2 syncopation (Longuet-Higgins & Lee, WNBD, tied vs untied syncopation share).

All measures are computed per voice on attacks (tie continuations are not attacks) and pooled per piece.
"""

from __future__ import annotations

from fractions import Fraction

from ..piece import Bar, Piece
from ..theory import Analysis, beat_length, grid_weights, is_compound


# ---------------------------------------------------------------------------------------------- helpers


def voice_attacks(piece: Piece) -> dict[int, list[tuple[Fraction, Fraction]]]:
    """voice -> sorted [(onset, sounding duration incl. tie continuations)]."""
    out: dict[int, list[tuple[Fraction, Fraction]]] = {}
    for v, evs in piece.voices.items():
        seq: list[list[Fraction]] = []
        for e in evs:
            if not e.midis:
                continue
            if e.tie_in and seq and seq[-1][0] + seq[-1][1] == e.onset:
                seq[-1][1] += e.dur
            else:
                seq.append([e.onset, e.dur])
        out[v] = [(a, b) for a, b in seq]
    return out


class MetricGrid:
    """Metrical weight lookup for any time point of a piece (LHL hierarchy per bar)."""

    def __init__(self, piece: Piece):
        self.piece = piece
        self._cache: dict[tuple, tuple[Fraction, list[int]]] = {}

    def bar_grid(self, b: Bar) -> tuple[Fraction, list[int]]:
        k = (b.ts, b.length)
        if k not in self._cache:
            self._cache[k] = grid_weights(b.ts, b.length)
        return self._cache[k]

    def weight(self, t: Fraction) -> int:
        bi = self.piece.bar_index_at(t)
        b = self.piece.bars[bi]
        step, w = self.bar_grid(b)
        pos = (t - b.start) / step
        if pos.denominator != 1:
            return min(w) - 1  # off-grid (tuplet) position: weaker than anything on the grid
        i = int(pos)
        return w[i] if 0 <= i < len(w) else min(w) - 1

    def weights_between(self, p: Fraction, q: Fraction):
        """Yield the grid weights of positions strictly between p and q, in time order (stops at 32 bars)."""
        piece = self.piece
        bi = piece.bar_index_at(p)
        seen = 0
        while bi < len(piece.bars) and seen < 32:
            b = piece.bars[bi]
            if b.start >= q:
                return
            step, w = self.bar_grid(b)
            i = int((p - b.start) / step) + 1 if b.start <= p else 0
            end_pos = (min(q, b.start + b.length) - b.start) / step
            while i < len(w) and i < end_pos:
                yield w[i]
                i += 1
            bi += 1
            seen += 1

    def max_weight_between(self, p: Fraction, q: Fraction) -> int | None:
        """Strongest grid weight strictly between p and q (None if no grid point lies between)."""
        piece = self.piece
        bi = piece.bar_index_at(p)
        best: int | None = None
        while bi < len(piece.bars):
            b = piece.bars[bi]
            if b.start >= q:
                break
            if b.start > p:
                return 0  # a barline lies inside the span: the downbeat is the strongest position
            step, w = self.bar_grid(b)
            lo = (p - b.start) / step
            i = int(lo) + 1
            end_pos = (min(q, b.start + b.length) - b.start) / step
            while i < len(w) and i < end_pos:
                if best is None or w[i] > best:
                    best = w[i]
                i += 1
            bi += 1
        return best


# ---------------------------------------------------------------------------------------------- H1


def swing_features(a: Analysis) -> dict[str, float]:
    """Notated long-short ("written swing") at the beat and half-beat level, simple metres only.

    A split unit is a beat (or half beat) in which a voice has exactly two attacks, the first on the unit start and
    the second inside it, and the second note lasts to the end of the unit (or beyond, tied/held).
    ratio = IOI1 / IOI2. Long-short = ratio >= 1.8; triplet long-short = ratio exactly 2; dotted = ratio exactly 3.
    """
    piece = a.piece
    units = ls = trip = dotted = straight = 0
    for v, att in voice_attacks(piece).items():
        onsets = [o for o, _ in att]
        ends = {o: o + d for o, d in att}
        for b in piece.bars:
            if b.ts is None or is_compound(b.ts):
                continue
            bl = beat_length(b.ts)
            for unit in (bl, bl / 2):
                t = b.start
                while t + unit <= b.start + b.length:
                    u_end = t + unit
                    j = _first_at_or_after(onsets, t)
                    inside = []
                    while j < len(onsets) and onsets[j] < u_end and len(inside) < 3:
                        inside.append(onsets[j])
                        j += 1
                    if len(inside) == 2 and inside[0] == t and ends[inside[1]] >= u_end:
                        r = (inside[1] - t) / (u_end - inside[1])
                        units += 1
                        ls += r >= Fraction(9, 5)
                        trip += r == 2
                        dotted += r == 3
                        straight += r == 1
                    t = u_end
    out = {
        "h1_split_units": float(units),
        "h1_long_short_share": ls / units if units else 0.0,
        "h1_triplet_ls_share": trip / units if units else 0.0,
        "h1_dotted_ls_share": dotted / units if units else 0.0,
        "h1_straight_share": straight / units if units else 0.0,
    }
    out["h1_piece_long_short_majority"] = float(units >= 8 and ls / units > 0.5)
    return out


def _first_at_or_after(xs: list[Fraction], t: Fraction) -> int:
    lo, hi = 0, len(xs)
    while lo < hi:
        m = (lo + hi) // 2
        if xs[m] < t:
            lo = m + 1
        else:
            hi = m
    return lo


# ---------------------------------------------------------------------------------------------- H2


def lhl_voice(grid: MetricGrid, att: list[tuple[Fraction, Fraction]], piece_end: Fraction) -> tuple[float, int]:
    """Longuet-Higgins & Lee syncopation of one voice as operationalised by Fitch & Rosenfeld (2007).

    Weights: bar 0, then -1, -2, ... per metrical level. A note attacked at weight N followed, before the next
    attack of the voice, by a rest or tied continuation on a stronger position R > N gives a syncopation R - N.
    Rests/ties on consecutive positions merge into one unit, so we count each *record-breaking* stronger position
    inside the silent/held span once: a note on beat 2 of 4/4 followed by rests to the next downbeat scores
    (-1 - -2) + (0 - -2) = 3, as in F&R's example. Returns (sum of values, number of syncopations).
    The final note of the voice is not followed by anything inside the piece and scores 0 (no wrap-around).
    """
    total = 0.0
    count = 0
    for i, (o, _d) in enumerate(att):
        if i + 1 >= len(att):
            continue
        nxt = att[i + 1][0]
        wn = grid.weight(o)
        rec = wn
        for w in grid.weights_between(o, nxt):
            if w > rec:
                total += w - wn
                count += 1
                rec = w
                if w == 0:
                    break
    return total, count


def wnbd_voice(piece: Piece, att: list[tuple[Fraction, Fraction]]) -> tuple[float, int]:
    """Weighted Note-to-Beat Distance (Gómez, Melvin, Rappaport & Toussaint 2005), sum and note count.

    For note e_i with onset between beats x_j and x_j+1: T = distance to the nearest beat in beat units.
    D = 0 if T = 0; otherwise D = 1/T if the note ends before or at x_j+1, 2/T if it ends after x_j+1 but before
    or at x_j+2, and 1/T if it ends after x_j+2. The end of a note is the next attack of the voice.
    """
    total = 0.0
    n = 0
    for i, (o, d) in enumerate(att):
        end = att[i + 1][0] if i + 1 < len(att) else o + d
        bi = piece.bar_index_at(o)
        b = piece.bars[bi]
        bl = beat_length(b.ts)
        rel = (o - b.start) / bl
        j = int(rel)  # beat index before the onset (within the bar)
        frac = rel - j
        n += 1
        if frac == 0:
            continue
        t = min(frac, 1 - frac)
        x1 = b.start + (j + 1) * bl
        x2 = x1 + bl
        if end <= x1:
            total += 1 / float(t)
        elif end <= x2:
            total += 2 / float(t)
        else:
            total += 1 / float(t)
    return total, n


def beat_crossing(grid: MetricGrid, piece: Piece, att: list[tuple[Fraction, Fraction]]) -> tuple[int, int]:
    """Generic (any metre) split of LHL-type syncopations: (held across a beat or barline, inside the beat)."""
    across = inside = 0
    for i, (o, d) in enumerate(att):
        if i + 1 >= len(att):
            continue
        held_to = min(att[i + 1][0], o + d)
        wn = grid.weight(o)
        wr = grid.max_weight_between(o, held_to) if held_to > o else None
        if wr is None or wr <= wn:
            continue
        b = piece.bars[piece.bar_index_at(o)]
        if wr >= _beat_level_weight(grid, b):
            across += 1
        else:
            inside += 1
    return across, inside


# Volk & de Haas (ISMIR 2013), Fig. 1: the "121" pattern (16th-8th-16th in 2/4) on 8 slots per bar, matched over
# two-bar windows that overlap by one bar. I = onset, O = no onset, None = wildcard.
_VDH_UNTIED = [(0, "IIOI"), (4, "IIOI")]  # (b), (c): inside beat 1 / beat 2
_VDH_TIED = [(2, "IIOI"), (6, "IIOI")]  # (d): middle note across beat 2; (e): across the barline
VDH_METRES = {(2, 4), (2, 2), (4, 4)}


def vdh_melody_onsets(piece: Piece) -> list[Fraction]:
    """Skyline melody as in Volk & de Haas: the highest attacked note at each onset, notes below middle C dropped.

    (Their dip-removal step for isolated drops > 9 semitones is not applied; documented in PREREGISTRATION.md.)
    """
    tops: dict[Fraction, int] = {}
    for v, evs in piece.voices.items():
        for e in evs:
            if e.attack:
                m = max(e.midis)
                if m >= 60 and m > tops.get(e.onset, -1):
                    tops[e.onset] = m
    return sorted(tops)


def vdh_patterns(piece: Piece) -> tuple[int, int, int]:
    """(untied matches, tied matches, bars scanned). Only bars in 2/4, 2/2 or 4/4 (their corpus filter)."""
    onsets = set(vdh_melody_onsets(piece))
    bars = piece.bars
    slots: list[list[bool] | None] = []
    for b in bars:
        if b.ts not in VDH_METRES or b.length != b.nominal:
            slots.append(None)
            continue
        step = b.length / 8
        slots.append([(b.start + k * step) in onsets for k in range(8)])
    untied = tied = scanned = 0
    for i, sl in enumerate(slots):
        if sl is None:
            continue
        scanned += 1
        nxt = slots[i + 1] if i + 1 < len(slots) else None
        window = sl + (nxt if nxt is not None else [None] * 8)  # type: ignore[operator]
        for start, pat in _VDH_UNTIED + _VDH_TIED:
            ok = True
            for k, ch in enumerate(pat):
                val = window[start + k]
                if val is None or val != (ch == "I"):
                    ok = False
                    break
            if ok:
                if (start, pat) in _VDH_TIED:
                    tied += 1
                else:
                    untied += 1
    return untied, tied, scanned


def _beat_level_weight(grid: MetricGrid, b: Bar) -> int:
    step, w = grid.bar_grid(b)
    bl = beat_length(b.ts)
    k = int(bl / step)
    if 0 < k < len(w):
        return w[k]
    return -1


def syncopation_features(a: Analysis) -> dict[str, float]:
    piece = a.piece
    grid = MetricGrid(piece)
    atts = voice_attacks(piece)
    nb = max(1, len(piece.bars))
    lhl_sum = 0.0
    lhl_n = 0
    wn_sum = 0.0
    wn_n = 0
    tied = untied = 0
    n_att = 0
    mel_voice = min(atts) if atts else None
    mel_lhl = 0.0
    for v, att in atts.items():
        s, c = lhl_voice(grid, att, piece.end)
        lhl_sum += s
        lhl_n += c
        ws, wc = wnbd_voice(piece, att)
        wn_sum += ws
        wn_n += wc
        t, u = beat_crossing(grid, piece, att)
        tied += t
        untied += u
        n_att += len(att)
        if v == mel_voice:
            mel_lhl = s
    nv = max(1, len(atts))
    vu, vt, vb = vdh_patterns(piece)
    return {
        "h2_lhl_per_bar": lhl_sum / (nb * nv),
        "h2_lhl_melody_per_bar": mel_lhl / nb,
        "h2_syncopations_per100": 100.0 * lhl_n / max(1, n_att),
        "h2_wnbd": wn_sum / max(1, wn_n),
        "h2_beat_crossing_sync_per100": 100.0 * tied / max(1, n_att),
        "h2_inbeat_sync_per100": 100.0 * untied / max(1, n_att),
        "h2_vdh_untied_per_bar": vu / vb if vb else float("nan"),
        "h2_vdh_tied_per_bar": vt / vb if vb else float("nan"),
        "h2_vdh_tied_share": vt / (vt + vu) if (vt + vu) else float("nan"),
        "h2_vdh_bars": float(vb),
    }

"""H5 form detectors (AABA, riff ostinato, call-and-response) and bar-level coherence descriptors.

Bars are compared in performance order (repeats expanded). A bar's melodic content is the set of
(position-in-bar, pitch) attacks of the top line; similarity is Jaccard overlap. A transposition-invariant variant
uses pitch relative to the bar's first melody note.
"""

from __future__ import annotations

from fractions import Fraction

from mtcoh.coherence import groove_consistency

from ..theory import Analysis


def bar_melodies(a: Analysis) -> tuple[list[frozenset], list[frozenset], list[tuple]]:
    """Per written bar: absolute (pos, midi) set, relative (pos, midi - first) set, rhythm tuple of positions."""
    nb = len(a.piece.bars)
    attacks: list[list[tuple[Fraction, int]]] = [[] for _ in range(nb)]
    for n in a.melody:
        bi = a.piece.bar_index_at(n.onset)
        attacks[bi].append((n.onset - a.piece.bars[bi].start, n.midi))
    absl, rel, rhy = [], [], []
    for at in attacks:
        at.sort()
        absl.append(frozenset(at))
        if at:
            f = at[0][1]
            rel.append(frozenset((p, m - f) for p, m in at))
        else:
            rel.append(frozenset())
        rhy.append(tuple(p for p, _ in at))
    return absl, rel, rhy


def jaccard(x: frozenset, y: frozenset) -> float:
    if not x and not y:
        return 1.0
    return len(x & y) / len(x | y)


def span_sim(sets: list[frozenset], order: list[int], i: int, j: int, n: int) -> float:
    return sum(jaccard(sets[order[i + k]], sets[order[j + k]]) for k in range(n)) / n


def form_features(a: Analysis) -> dict[str, float]:
    out: dict[str, float] = {}
    order = a.piece.expanded_bar_order()
    absl, rel, rhy = bar_melodies(a)
    nbo = len(order)
    roots = a.bar_roots
    keys = a.local_keys
    # ---- AABA (8-bar phrases)
    aaba = aaba_bridge = 0
    i = 0
    while i + 32 <= nbo:
        s_a2 = span_sim(absl, order, i, i + 8, 8)
        s_a3 = span_sim(absl, order, i, i + 24, 6)  # last A may have its own cadence
        s_b = span_sim(absl, order, i, i + 16, 8)
        nonempty = all(absl[order[k]] for k in range(i, i + 32, 4))
        if nonempty and s_a2 >= 0.7 and s_a3 >= 0.7 and s_b <= 0.4:
            aaba += 1
            ka = keys[order[i + 2]]
            kb = keys[order[i + 20]]
            rb = roots[order[i + 16]]
            if (kb.tonic, kb.mode) != (ka.tonic, ka.mode) or (rb is not None and rb[0] != ka.tonic):
                aaba_bridge += 1
            i += 32
        else:
            i += 1
    out["h5_aaba_count"] = float(aaba)
    out["h5_aaba_any"] = float(aaba > 0)
    out["h5_aaba_bridge_count"] = float(aaba_bridge)

    # ---- riff ostinato: a 1- or 2-bar cell (>= 3 attacks) repeated >= 4 times in a row, transposition allowed,
    # with the bar harmony changing at least once underneath
    covered = [False] * nbo
    riffs = 0
    for cell in (1, 2):
        i = 0
        while i + cell * 4 <= nbo:
            first = [rel[order[i + k]] for k in range(cell)]
            if sum(len(x) for x in first) < 3:
                i += 1
                continue
            reps = 1
            while i + cell * (reps + 1) <= nbo and all(
                rel[order[i + cell * reps + k]] == first[k] for k in range(cell)
            ):
                reps += 1
            if reps >= 4:
                rs = {roots[order[k]] for k in range(i, i + cell * reps) if roots[order[k]] is not None}
                if len(rs) >= 2:
                    riffs += 1
                    for k in range(i, i + cell * reps):
                        covered[k] = True
                i += cell * reps
            else:
                i += 1
    out["h5_riff_count"] = float(riffs)
    out["h5_riff_bar_share"] = sum(covered) / max(1, nbo)

    # ---- call-and-response: 2-bar units u0 u1 u2 ...; >= 3 consecutive (call, response) pairs whose responses are
    # near-identical (transposition-invariant), calls differ from responses, and calls are not all the same
    cr = 0
    cr_bars = [False] * nbo
    unit = 2

    def usim(p: int, q: int) -> float:
        return sum(jaccard(rel[order[p + k]], rel[order[q + k]]) for k in range(unit)) / unit

    for off in (0, unit):
        p = off
        while p + unit * 6 <= nbo:
            pairs = 0
            while p + unit * 2 * (pairs + 1) <= nbo:
                c = p + unit * 2 * pairs
                r = c + unit
                if usim(c, r) >= 0.5:
                    break
                if pairs and usim(p + unit, r) < 0.8:
                    break
                pairs += 1
            if pairs >= 3:
                calls = [p + unit * 2 * k for k in range(pairs)]
                call_sims = [usim(calls[0], c) for c in calls[1:]]
                nonempty = all(rel[order[c]] for c in calls)
                if nonempty and sum(call_sims) / len(call_sims) < 0.8:
                    cr += 1
                    for k in range(p, p + unit * 2 * pairs):
                        cr_bars[k] = True
                p += unit * 2 * pairs
            else:
                p += unit * 2
    out["h5_call_response_count"] = float(cr)
    out["h5_call_response_bar_share"] = sum(cr_bars) / max(1, nbo)

    out["h5_form_any"] = float(aaba_bridge > 0 or riffs > 0 or cr > 0)

    # ---- multi-strain (march / rag) form: 16-bar strains, each stated at least twice, >= 3 distinct strains.
    # Pre-1910 marches and rags already have it; used as the "rag form" feature of the 1890 calibration run.
    best_strains = 0
    for off in range(0, 9):
        segs = [order[k:k + 16] for k in range(off, nbo - 15, 16)]
        if len(segs) < 3:
            break
        groups: list[list[int]] = []
        for si, seg in enumerate(segs):
            for g in groups:
                ref = segs[g[0]]
                if sum(jaccard(absl[ref[k]], absl[seg[k]]) for k in range(16)) / 16 >= 0.8:
                    g.append(si)
                    break
            else:
                groups.append([si])
        repeated = sum(1 for g in groups if len(g) >= 2)
        best_strains = max(best_strains, repeated)
    out["h5_repeated_strains"] = float(best_strains)
    out["h5_multistrain"] = float(best_strains >= 3)

    # ---- coherence descriptors
    written = [b for b in range(len(absl)) if absl[b]]
    seen: dict[frozenset, int] = {}
    for b in written:
        seen[rel[b]] = seen.get(rel[b], 0) + 1
    out["coh_repeated_bar_share"] = sum(1 for b in written if seen[rel[b]] > 1) / max(1, len(written))
    out["coh_groove_consistency"] = _groove_consistency(a)
    return out


def _groove_consistency(a: Analysis) -> float:
    """Groove consistency; the definition lives in the detector-free module (mtcoh.coherence, v2 section 4.1)."""
    return groove_consistency(a.piece, a.notes)

"""Experiment C analysis population: bar-validity floor + degeneracy guard (PREREGISTRATION.md sections 4.3-4.4).

Detector-free: imports only the eval lane's score reader (`mteval.piece`), never a target, feature, statistic or
classifier, so arm C's selection may use it (a test enforces the import list).

  bar_validity(piece)  1 - voice-bars whose length disagrees with the metre / voice-bars checked (P1 section 7)
  degeneracy(piece)    (longest run of identical consecutive bars, share of distinct bars); a bar's content is the
                       sorted tuple of its attacks (voice, offset in bar, duration, pitches); a bar without attacks
                       breaks a run and is not counted as distinct content
  groove_consistency   P1 section 7, reimplemented here (detector-free)
  passes_r(piece, nums) population R: bar_validity >= bar_validity_floor and groove >= groove_floor
  passes(piece, nums)  population N: bar_validity >= nums["bar_validity_floor"] and maxrun <= nums["guard_maxrun"] and
                       distinct share >= nums["guard_distinct"]
The numbers are computed once from c_val (floor) and c_train (guard) by scripts/guard_numbers.py and frozen in
prereg.json.
"""

from __future__ import annotations

import sys
from pathlib import Path

_EVAL_SRC = Path(__file__).resolve().parents[3] / "eval" / "src"
if str(_EVAL_SRC) not in sys.path:
    sys.path.insert(0, str(_EVAL_SRC))

from mteval.piece import Piece  # noqa: E402


def bar_validity(piece: Piece) -> float:
    return 1.0 - piece.bar_errors / piece.voice_bars if piece.voice_bars else 1.0


def degeneracy(piece: Piece) -> tuple[int, float]:
    bars = piece.bars
    nb = len(bars)
    if nb == 0:
        return 0, 0.0
    starts = [b.start for b in bars]
    cont: list[list] = [[] for _ in bars]
    import bisect

    for v, evs in piece.voices.items():
        for e in evs:
            if not e.attack:
                continue
            bi = max(0, bisect.bisect_right(starts, e.onset) - 1)
            cont[bi].append((v, e.onset - starts[bi], e.dur, e.midis))
    keys = [tuple(sorted(c)) for c in cont]
    best = run = 0
    prev = None
    for k in keys:
        if k and k == prev:
            run += 1
        else:
            run = 1 if k else 0
        best = max(best, run)
        prev = k
    nonempty = [k for k in keys if k]
    distinct = len(set(nonempty)) / len(nonempty) if nonempty else 0.0
    return best, distinct


def groove_consistency(piece: Piece) -> float:
    """P1 section 7 groove consistency, reimplemented without importing mteval.features (so arm C selection stays
    detector-free): 1 - mean Hamming distance between the 1/12-quarter onset grids of consecutive bars, all voices'
    tie-merged attacks. Identical to mteval.features.form._groove_consistency (tests/test_coherence.py checks c_val)."""
    bars = piece.bars
    if len(bars) < 2:
        return 1.0
    res = 12
    grids: list[set[int]] = [set() for _ in bars]
    for n in piece.notes():
        bi = piece.bar_index_at(n.onset)
        grids[bi].add(int((n.onset - bars[bi].start) * res))
    dists = []
    for i in range(1, len(bars)):
        length = int(max(bars[i].length, bars[i - 1].length) * res) or 1
        dists.append(len(grids[i] ^ grids[i - 1]) / length)
    return 1.0 - sum(dists) / len(dists)


def passes_r(piece: Piece, nums: dict) -> bool:
    """Population R (registered, DESIGN.md at 8592757): P1's two-part floor."""
    if not piece.bars:
        return False
    return bar_validity(piece) >= nums["bar_validity_floor"] and groove_consistency(piece) >= nums["groove_floor"]


def passes(piece: Piece, nums: dict) -> bool:
    if not piece.bars:
        return False
    run, distinct = degeneracy(piece)
    return (bar_validity(piece) >= nums["bar_validity_floor"] and run <= nums["guard_maxrun"]
            and distinct >= nums["guard_distinct"])

import numpy as np

from fixtures import ALL, abc
from mteval.copying import CopyIndex, cardinality_score, longest_copy, originality, point_set
from mteval.piece import parse_abc


def _index():
    items = [(k, parse_abc(v)) for k, v in ALL.items() if k != "blues12"]
    return CopyIndex.build(items, k=6)


def test_exact_copy_in_other_key_is_found():
    idx = _index()
    # the AABA fixture's first 8 bars transposed up a whole step (C -> D), melody only
    src = ["e2 g2 c'2 g2", "a2 g2 e2 c2", "d2 f2 a2 f2", "g4 d4", "e2 g2 c'2 g2", "a2 g2 e2 c2", "d2 B2 G2 B2", "c8"]
    up = {"c": "d", "d": "e", "e": "^f", "f": "g", "g": "a", "a": "b", "B": "c", "G": "A"}
    import re

    def tr(bar):
        return re.sub(r"([A-Ga-g])('?)", lambda m: (up[m.group(1)] if m.group(1) in up else m.group(1)) + m.group(2)
                      if m.group(1) != "B" else "c" + m.group(2), bar)

    moved = [tr(b).replace("c'2", "d'2") for b in src]
    p = parse_abc(abc("4/4", "C", ["z8"] + moved))
    res = longest_copy(p, idx)
    assert res.longest_source == "aaba"
    assert res.longest_bars >= 4


def test_unrelated_piece_has_no_long_copy():
    idx = _index()
    res = longest_copy(parse_abc(ALL["blues12"]), idx)
    assert res.longest_bars < 4


def test_index_roundtrip(tmp_path):
    idx = _index()
    f = tmp_path / "i.npz"
    idx.save(str(f))
    j = CopyIndex.load(str(f))
    assert (j.hashes == idx.hashes).all() and j.ids == idx.ids


def test_cardinality_score_translation_invariant():
    q = np.array([[0, 10], [1, 12], [2, 14], [3, 10]], dtype=float)
    r = q + np.array([5.0, 3.0])
    assert cardinality_score(q, r, 4.0) == 1.0
    r2 = np.vstack([r, [[5.5, 0], [6.5, 1]]])  # two extra points inside the window
    assert abs(cardinality_score(q, r2, 4.0) - 4 / 6) < 1e-9


def test_originality_self_is_zero():
    p = parse_abc(ALL["aaba"])
    os_ = originality(p, [point_set(p)], 8.0)
    assert os_ and max(os_) < 1e-9

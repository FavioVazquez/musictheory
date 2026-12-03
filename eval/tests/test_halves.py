"""Tests for mteval.halves (v3 design/confirm halves, docs/v3/PREREGISTRATION.md 2.5)."""

import hashlib

from fixtures import AABA, BLUES_12, HORNPIPE, HYMN, abc
from mteval.halves import SALT, Item, assign_halves, composer_key, content_hash, half_of, half_sizes


def test_composer_key_normalisation():
    assert composer_key("Morton, Jelly Roll") == "morton jelly roll"
    assert composer_key("  MORTON,   Jelly  Roll ") == "morton jelly roll"
    assert composer_key("Dvořák, Antonín") == "dvorak antonin"  # NFKD marks dropped
    assert composer_key("Gomółka") == "gomoka"  # a letter with no decomposition is dropped too
    assert composer_key("O'Neill") == "o neill"
    assert composer_key("J. S. Bach") == "j s bach"


def test_composer_key_anonymous_is_none():
    for n in (None, "", "  ", "Anonymous", "anon.", "Unknown", "Traditional", "trad"):
        assert composer_key(n) is None, n


def test_half_rule_exact_string():
    assert SALT == "20261203|v3|halves|"
    for key in ("morton jelly roll", "anon:" + "0" * 64):
        expect = int(hashlib.sha256(("20261203|v3|halves|" + key).encode()).hexdigest(), 16) % 2
        assert half_of(key) == expect
    # golden values computed once by hand, so any change to the rule or the salt fails here
    assert {k: half_of(k) for k in ("a", "e", "j", "brown", "smith john", "morton jelly roll")} == {
        "a": 0, "e": 1, "j": 1, "brown": 1, "smith john": 1, "morton jelly roll": 0}


def test_content_hash_ignores_headers_and_comments():
    a = AABA
    b = AABA.replace("X:1", "X:7").replace("K:C", "K:C\n%v3h voices=2 bars=b3 metre=4/4")
    assert content_hash(a) == content_hash(b)
    assert content_hash(a) != content_hash(HYMN)


def _items(*specs):
    return [Item(id=i, abc=t, composer=c, source=s) for i, t, c, s in specs]


def test_exact_and_near_copies_share_a_group_and_half():
    # the same tune as anonymous records: one with a different header, one transposed with an 8-bar prefix
    # AABA's first A (8 bars, melody) a whole step up, after one bar of rest
    moved = abc("4/4", "C", ["z8", "^f2 a2 d'2 a2", "b2 a2 ^f2 d2", "e2 g2 b2 g2", "a4 e4",
                             "^f2 a2 d'2 a2", "b2 a2 ^f2 d2", "e2 ^c2 A2 ^c2", "d8"])
    its = _items(("p1", AABA, None, "s1"), ("p2", AABA.replace("X:1", "X:2"), "Anonymous", "s2"),
                 ("p3", moved, None, "s3"), ("p4", BLUES_12, None, "s1"))
    out = {a.id: a for a in assign_halves(its)}
    assert out["p1"].group_key == out["p2"].group_key
    assert out["p1"].half == out["p2"].half
    assert out["p3"].group_key == out["p1"].group_key, "a >= 4-bar transposed copy joins the group"
    assert out["p4"].group_key != out["p1"].group_key
    assert out["p1"].group_key.startswith("anon:")


def test_composer_groups_and_named_key_wins():
    its = _items(("a", AABA, "Smith, John", "s"), ("b", HYMN, "smith john", "s"),
                 ("c", AABA.replace("X:1", "X:3"), None, "t"), ("d", HORNPIPE, "Brown", "s"))
    out = {a.id: a for a in assign_halves(its)}
    assert out["a"].group_key == out["b"].group_key == out["c"].group_key == "smith john"
    assert out["a"].half == half_of("smith john")
    assert out["d"].group_key == "brown"


def test_order_independent_and_additions_do_not_move_others():
    base = _items(("a", AABA, None, "s"), ("b", HYMN, "X", "s"), ("c", HORNPIPE, None, "t"))
    out1 = {a.id: (a.half, a.group_key) for a in assign_halves(base)}
    out2 = {a.id: (a.half, a.group_key) for a in assign_halves(list(reversed(base)))}
    assert out1 == out2
    more = base + _items(("d", BLUES_12, "Y", "u"))
    out3 = {a.id: (a.half, a.group_key) for a in assign_halves(more)}
    assert all(out3[k] == v for k, v in out1.items())


def test_half_sizes_per_source():
    its = _items(("a", AABA, "A", "s"), ("b", HYMN, "B", "s"), ("c", HORNPIPE, "C", "t"))
    asg = assign_halves(its)
    sizes = half_sizes(its, asg)
    assert sizes["*"][0] + sizes["*"][1] == 3
    assert sizes["s"][0] + sizes["s"][1] == 2 and sizes["t"][0] + sizes["t"][1] == 1


def test_duplicate_ids_refused():
    import pytest

    with pytest.raises(ValueError):
        assign_halves(_items(("a", AABA, None, "s"), ("a", HYMN, None, "s")))

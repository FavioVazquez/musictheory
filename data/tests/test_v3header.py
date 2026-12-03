"""v3 %v3h header writer (docs/v3/PREREGISTRATION.md 2.2; F1.md M2)."""
from __future__ import annotations

import json

import pytest

from mtdata import v3header as H

EDGES = [24.0, 43.0, 80.0, 137.0]
ABC = "X:1\nT:Some Title\nC:Some Composer\nM:3/4\nL:1/8\nK:G\nV:1 clef=treble\nV:2 clef=bass\n" \
      "[V:1]G2 A2 B2|c6|[V:2]G,6|C,6|\n[V:1]d6|]|[V:2]G,6|]|\n"


def test_line_two_and_grammar():
    out = H.add_header(ABC, EDGES)
    lines = out.split("\n")
    assert lines[0] == "X:1"
    assert H.GRAMMAR.fullmatch(lines[1])
    assert lines[1] == "%v3h voices=2 bars=b1 metre=3/4"
    assert sum(1 for ln in lines if ln.startswith("%v3h")) == 1
    assert "\n".join(lines[:1] + lines[2:]) == ABC  # nothing else changes


def test_grammar_is_the_frozen_twin():
    assert H.GRAMMAR.pattern == r"%v3h voices=(1|2|3|4|5\+) bars=b[1-5] metre=(\d{1,2}/\d{1,2}|none)"


def test_header_ignores_title_composer_key():
    other = ABC.replace("T:Some Title", "T:Maple Leaf Rag").replace("C:Some Composer", "C:Joplin, Scott") \
               .replace("K:G", "K:Eb")
    assert H.header_line(other, EDGES) == H.header_line(ABC, EDGES)


@pytest.mark.parametrize("m,want", [("M:C", "4/4"), ("M:C|", "2/2"), ("M:6/8", "6/8"), ("M:none", "none"),
                                    ("M:12/16", "12/16")])
def test_metre(m, want):
    assert H.metre(ABC.replace("M:3/4", m)) == want


def test_metre_absent_and_bad():
    assert H.metre(ABC.replace("M:3/4\n", "")) == "none"
    with pytest.raises(H.HeaderError):
        H.metre(ABC.replace("M:3/4", "M:2+3/8"))


@pytest.mark.parametrize("n,want", [(1, "1"), (4, "4"), (5, "5+"), (27, "5+")])
def test_voice_bins(n, want):
    assert H.voices_bin(n) == want


def test_no_voice_refused():
    with pytest.raises(H.HeaderError):
        H.voices_bin(0)


@pytest.mark.parametrize("n,want", [(1, "b1"), (24, "b1"), (25, "b2"), (43, "b2"), (44, "b3"), (80, "b3"),
                                    (81, "b4"), (137, "b4"), (138, "b5")])
def test_bar_bins_edge_falls_low(n, want):
    assert H.bars_bin(n, EDGES) == want


def test_already_headed_refused():
    with pytest.raises(H.HeaderError):
        H.add_header(H.add_header(ABC, EDGES), EDGES)


@pytest.mark.parametrize("path", ["build/c1750v3/eval_only/target_1760_1800.jsonl",
                                  "build/v2/eval_only/reference_post1911.jsonl", "x/reference_post1911_jazz.jsonl"])
def test_fit_refuses_eval_only(tmp_path, path):
    p = tmp_path / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"id": "a", "abc": ABC}) + "\n")
    with pytest.raises(H.HeaderError):
        H.fit_bar_edges(p)


def test_fit_edges_on_train(tmp_path):
    p = tmp_path / "c1750" / "train.jsonl"
    p.parent.mkdir()
    p.write_text("".join(json.dumps({"id": str(i), "abc": ABC}) + "\n" for i in range(5)))
    edges, info = H.fit_bar_edges(p)
    assert edges == [3.0, 3.0, 3.0, 3.0] and info["records"] == 5


@pytest.mark.parametrize("name", ["buffer_1751_1759.jsonl", "Reference_post1911.jsonl", "eval-only/x.jsonl",
                                  "EVAL_ONLY/train.jsonl"])
def test_name_refusal_hardened(name):
    assert H.is_eval_only(name)


def test_symlink_to_eval_only_refused(tmp_path):
    real = tmp_path / "eval_only" / "target_1760_1800.jsonl"
    real.parent.mkdir()
    real.write_text(json.dumps({"id": "t", "abc": ABC}) + "\n")
    link = tmp_path / "c1750" / "train.jsonl"
    link.parent.mkdir()
    link.symlink_to(real)
    with pytest.raises(H.HeaderError):
        H.fit_bar_edges(link)


def test_renamed_copy_refused_by_content_hash(tmp_path):
    ref = tmp_path / "eval_only" / "reference_post1911.jsonl"
    ref.parent.mkdir()
    ref.write_text(json.dumps({"id": "r", "abc": ABC}) + "\n")
    deny, info = H.eval_only_hashes([ref])
    train = tmp_path / "c1750" / "train.jsonl"
    train.parent.mkdir()
    other = ABC.replace("T:Some Title", "T:Renamed")  # same notes, different header: same content hash
    train.write_text(json.dumps({"id": "a", "abc": other}) + "\n")
    with pytest.raises(H.HeaderError):
        H.fit_bar_edges(train, deny)
    assert info[0]["records"] == 1


def test_metre_leading_whitespace():
    assert H.metre(ABC.replace("M:3/4", "  M:6/8")) == "6/8"


def test_model_guard_constant_matches_twin():
    g = H.model_grammar()
    if g is None:
        pytest.skip("mtmodel.corpus.V3H_GRAMMAR not on this checkout yet (model lane M1)")
    assert g == H.GRAMMAR.pattern

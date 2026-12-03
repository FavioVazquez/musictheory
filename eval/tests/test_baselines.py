import random

import numpy as np

from fixtures import ALL
from mteval.baselines import NGram, abc_tokens, detokenize, generate, shuffle_bars, write_abc
from mteval.piece import parse_abc


def _sig(p):
    return sorted((n.onset, n.midi, n.dur) for n in p.notes())


def test_writer_roundtrip_all_fixtures():
    for k, t in ALL.items():
        p = parse_abc(t)
        q = parse_abc(write_abc(p))
        assert q.parse_errors == 0, k
        assert _sig(p) == _sig(q), k


def test_tokenizer_roundtrip():
    t = ALL["blues12"]
    assert _sig(parse_abc(detokenize(abc_tokens(t)))) == _sig(parse_abc(t))


def test_shuffle_bars_keeps_bar_multiset():
    t = ALL["aaba"]
    s = shuffle_bars(t, random.Random(1))
    assert sorted(t.split("\n")) == sorted(s.split("\n"))


def test_ngram_only_emits_seen_ngrams():
    m = NGram(5).fit([ALL["hymn"]])
    out = m.sample(np.random.default_rng(0))
    train = abc_tokens(ALL["hymn"])
    seen = {tuple(train[i:i + 5]) for i in range(len(train) - 4)}
    got = abc_tokens(out)
    assert len(got) > 20
    assert all(tuple(got[i:i + 5]) in seen for i in range(len(got) - 4))


def test_generators_produce_parseable_abc():
    texts = list(ALL.values())
    for kind in ("ngram", "shuffle_bars", "shuffle_pitches", "random"):
        outs = generate(kind, texts, 5, seed=3, order=3)
        assert len(outs) == 5
        for o in outs:
            p = parse_abc(o)
            assert p.bars, kind

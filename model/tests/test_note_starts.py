"""v3 M4 (docs/v3/PREREGISTRATION.md 2.3): note-weighted window starts. mt-prepare writes a work-start index per abc
stream file; with q = 0.5 a window starts at the first token of a work drawn in proportion to its notes, otherwise
uniformly as v2; reproducible from train_rng. Toy data and CPU only."""

import json
from pathlib import Path

import numpy as np
import pytest

from mtmodel.corpus import iter_records
from mtmodel.data import NOTE_Q, Mixture, TokenStream, starts_path, train_rng
from mtmodel.prepare import prepare
from mtmodel.tokenizer import MusicTokenizer, save_tokenizer, train_tokenizer
from mtmodel.train import train


def _stream(tmp_path: Path, n_tokens: int, offs: list[int], notes: list[int]) -> TokenStream:
    f = tmp_path / "train_abc.bin"
    np.arange(n_tokens, dtype=np.uint16).tofile(f)
    np.save(starts_path(f), np.array(list(zip(offs, notes)), dtype=np.int64))
    s = TokenStream(f)
    s.load_starts()
    return s


def test_start_frequencies_match_the_note_weights(tmp_path):
    offs, notes = [0, 1000, 2500, 4000, 9000], [10, 40, 5, 25, 20]
    s, block, n = _stream(tmp_path, 12_000, offs, notes), 64, 200_000
    x, _ = s.windows(np.random.default_rng(7), n, block, q=NOTE_Q)
    starts = x[:, 0]
    hi = 12_000 - block - 1
    w = np.array(notes) / sum(notes)
    for o, wi in zip(offs, w):
        p = NOTE_Q * wi + (1 - NOTE_Q) / hi           # a uniform start can land on a work start too
        got = (starts == o).mean()
        assert abs(got - p) < 5 * np.sqrt(p * (1 - p) / n), (o, got, p)
    at_work = np.isin(starts, offs).mean()
    assert abs(at_work - NOTE_Q) < 0.01


def test_q0_draws_exactly_as_v2(tmp_path):
    s = _stream(tmp_path, 5000, [0, 300], [1, 1])
    hi = 5000 - 32 - 1
    want = np.random.default_rng(3).integers(0, hi, size=50)
    x, y = s.windows(np.random.default_rng(3), 50, 32)
    assert (x[:, 0] == want).all() and (y[:, 0] == want + 1).all()


def test_a_work_in_the_last_window_starts_at_the_edge_and_bad_indexes_are_refused(tmp_path):
    s = _stream(tmp_path, 1000, [0, 990], [1, 1_000_000])
    x, _ = s.windows(np.random.default_rng(1), 2000, 32, q=1.0)
    assert set(np.unique(x[:, 0])) <= {0, 1000 - 32 - 1}
    for bad in ([[0, 1], [500, 0]], [[400, 1], [300, 1]], [[0, 1], [5000, 1]]):
        np.save(starts_path(s.path), np.array(bad, dtype=np.int64))
        with pytest.raises(ValueError):
            TokenStream(s.path).load_starts()


@pytest.fixture(scope="module")
def prepared(tmp_path_factory):
    d = tmp_path_factory.mktemp("notes")
    recs = []
    for i in range(30):
        bars = "".join(f"CDEF GABc|c2B2 A2G{(i + j) % 7}|\n" for j in range(2 + i % 11))
        recs.append({"id": f"w{i}", "abc": f"X:1\nM:4/4\nL:1/8\nK:C\n{bars}", "year": 1700, "notes": 16 * (2 + i % 11),
                     "experiments": ["main1909"]})
    src = d / "train.jsonl"
    src.write_text("".join(json.dumps(r) + "\n" for r in recs))
    save_tokenizer(train_tokenizer([r["abc"] for r in iter_records([src], "main1909")], 300), d / "tok.json", "main1909")
    meta = prepare([str(src)], [], "main1909", str(d / "tok.json"), 48, str(d / "data"), val_frac=0.2,
                   augment_epochs=3)
    return d, meta


def test_prepare_writes_a_start_index_per_abc_file(prepared):
    d, meta = prepared
    tok = MusicTokenizer.load(d / "tok.json")
    e = meta["streams"]["abc"]["train"]
    assert len(e["files"]) == 3 and [s["file"] for s in e["starts"]] == [Path(f).stem + ".starts.npy" for f in e["files"]]
    for f, info in zip(e["files"], e["starts"]):
        data = np.fromfile(d / "data" / f, dtype=np.uint16)
        idx = np.load(d / "data" / info["file"])
        assert info["works"] == e["records"] == len(idx) and info["works_without_notes"] == 0
        assert (data[idx[:, 0]] == tok.mode_ids["abc"]).all()                # each offset is a document start
        assert idx[0, 0] == 0 and (np.diff(idx[:, 0]) > 0).all()
        n_docs = int((data == tok.mode_ids["abc"]).sum())
        assert n_docs > len(idx)                                               # long works chunked: only firsts indexed
    val = meta["streams"]["abc"]["val"]
    assert np.load(d / "data" / val["starts"][0]["file"]).shape[0] == val["records"]


def test_note_mixture_is_reproducible_from_train_rng_and_trains(prepared, tmp_path):
    d, meta = prepared
    m = Mixture(d / "data", meta, "train", "abc=1", 32, starts="note")
    a = m.batch(train_rng(1337, 5, 0), 8, 32, "cpu", 0.0)
    b = m.batch(train_rng(1337, 5, 0), 8, 32, "cpu", 0.0)
    assert all((u == v).all() for u, v in zip(a, b))
    w = Mixture(d / "data", meta, "train", "abc=1", 32)
    assert not all((u == v).all() for u, v in zip(a, w.batch(train_rng(1337, 5, 0), 8, 32, "cpu", 0.0)))
    with pytest.raises(ValueError, match="work or note"):
        Mixture(d / "data", meta, "train", "abc=1", 32, starts="notes")
    out = train(dict(run=str(tmp_path / "r"), data=str(d / "data"), preset="tiny", n_layer=2, n_head=2, n_embd=32,
                     block_size=32, micro_batch=2, grad_accum=2, max_steps=4, warmup_steps=1, decay_frac=0.25,
                     eval_interval=2, eval_iters=1, log_interval=1, device="cpu", compile=False, dropout=0.0,
                     mix="abc=1", starts="note"))
    assert out["status"] == "complete"
    assert json.loads((tmp_path / "r" / "config.json").read_text())["config"]["starts"] == "note"

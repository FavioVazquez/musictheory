import json
import math
from pathlib import Path

import pytest
import torch
import torch.nn.functional as F

from mtmodel.corpus import LeakageError
from mtmodel.model import GPT, GPTConfig
from mtmodel.score import main as score_main, read_items, score_items, windows
from mtmodel.tokenizer import MusicTokenizer, train_tokenizer

TOY = Path(__file__).parents[1] / "fixtures" / "toy_corpus.jsonl"


@pytest.fixture(scope="module")
def tok():
    texts = [json.loads(x).get("abc") or json.loads(x)["text"] for x in open(TOY)]
    return MusicTokenizer(train_tokenizer(texts, 300))


def model(block=32):
    torch.manual_seed(0)
    return GPT(GPTConfig(vocab_size=300, block_size=block, n_layer=2, n_head=2, n_embd=32)).eval()


@pytest.mark.parametrize("n,first,block", [(10, 1, 32), (100, 1, 32), (100, 40, 32), (100, 90, 16), (33, 1, 32)])
def test_windows_score_each_target_once(n, first, block):
    ids = list(range(n))
    seen = []
    start = 0
    for w, lo, hi in windows(ids, first, block):
        assert len(w) <= block
        off = ids.index(w[0])
        seen += [off + t + 1 for t in range(lo, hi)]
        if off > 0:
            assert lo >= block // 2 - 1  # at least half a context of history
    assert sorted(seen) == list(range(first, n)) and len(seen) == len(set(seen))


def test_short_piece_matches_direct_computation(tok):
    m = model()
    text = "X:1\nK:C\n[V:1]C D E F|\n"
    (row,) = score_items(m, tok, [{"key": "id", "id": "a", "text": text, "row": None}], "cpu")
    ids = torch.tensor([[tok.mode_ids["abc"], *tok.encode(text)]])
    with torch.no_grad():
        logits, _ = m(ids[:, :-1], all_logits=True)
    expect = F.cross_entropy(logits[0], ids[0, 1:]).item()
    assert row["id"] == "a" and row["n_tokens"] == ids.shape[1] - 1 and math.isclose(row["nll"], expect, rel_tol=1e-5)


def test_long_piece_and_batching_consistent(tok):
    m = model(block=16)
    long = "X:1\nK:C\n" + "".join(f"[V:1]C D E F G{i % 3}|\n" for i in range(20))
    items = [{"key": "id", "id": str(i), "text": t, "row": None} for i, t in enumerate([long, "X:1\n", "", long])]
    rows = score_items(m, tok, items, "cpu", batch_tokens=40)
    assert rows[0]["nll"] == pytest.approx(rows[3]["nll"], rel=1e-5) and rows[2]["nll"] is None
    assert rows[0]["n_tokens"] == len(tok.encode(long))
    solo = score_items(m, tok, items[:1], "cpu", batch_tokens=10**6)
    assert solo[0]["nll"] == pytest.approx(rows[0]["nll"], rel=1e-5)


def test_read_items_formats_and_guard(tmp_path):
    run = tmp_path / "run" / "samples"
    run.mkdir(parents=True)
    (run / "s1.abc").write_text("X:1\n")
    (run / "index.jsonl").write_text(json.dumps({"sample_id": "s1", "prompt_id": None}) + "\n")
    assert read_items(str(tmp_path / "run"))[0] | {"row": None} == {"key": "sample_id", "id": "s1", "text": "X:1\n",
                                                                  "row": None, "mode": "abc"}
    split = tmp_path / "val.jsonl"
    split.write_text(json.dumps({"id": "v1", "abc": "X:1\n"}) + "\n")
    assert read_items(str(split))[0]["key"] == "id"
    ref = tmp_path / "eval_only"
    ref.mkdir()
    (ref / "pieces.jsonl").write_text("")
    with pytest.raises(LeakageError):
        read_items(str(ref / "pieces.jsonl"))


def test_cli_end_to_end(tmp_path):
    from mtmodel.prepare import prepare
    from mtmodel.tokenizer import save_tokenizer
    from mtmodel.train import train
    d = tmp_path / "d"
    texts = [json.loads(x).get("abc") or json.loads(x)["text"] for x in open(TOY)]
    d.mkdir()
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(d / "tok.json"), 32, str(d), val_frac=0.3)
    run = tmp_path / "r"
    train(dict(run=str(run), data=str(d), preset="tiny", n_layer=2, n_head=2, n_embd=32, block_size=32,
               micro_batch=4, grad_accum=1, max_steps=3, eval_interval=3, eval_iters=1, device="cpu", compile=False,
               seed=1))
    out = tmp_path / "nll.jsonl"
    score_main(["--checkpoint", str(run / "ckpt" / "best.pt"), "--input", str(TOY), "--out", str(out),
                "--device", "cpu"])
    rows = [json.loads(x) for x in open(out)]
    assert len(rows) == 12 and all(r["nll"] > 0 and r["train_seed"] == 1 for r in rows)
    assert sum(r["mode"] == "text" for r in rows) == 3
    assert {"id", "nll", "nll_sum", "n_tokens", "n_bytes", "checkpoint_sha256"} <= set(rows[0])


def test_batches_never_exceed_batch_tokens(tok, monkeypatch):
    # many tiny pieces followed by long ones (eval's ngram/random pools): every forward pass stays within the budget
    m = model(block=16)
    shapes = []
    real = m.forward
    monkeypatch.setattr(m, "forward", lambda x, **kw: (shapes.append(tuple(x.shape)), real(x, **kw))[1])
    long = "X:1\nK:C\n" + "".join(f"[V:1]C D E F G{i % 3}|\n" for i in range(20))
    items = [{"key": "id", "id": str(i), "text": t, "row": None}
             for i, t in enumerate(["X:1\n"] * 50 + [long] * 5)]
    rows = score_items(m, tok, items, "cpu", batch_tokens=64)
    assert all(r * (c + 1) <= 64 or r == 1 for r, c in shapes), shapes
    solo = score_items(model(block=16), tok, items[-1:], "cpu", batch_tokens=10**6)
    assert rows[-1]["nll"] == pytest.approx(solo[0]["nll"], rel=1e-5)

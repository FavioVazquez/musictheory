"""v3 M5 (docs/v3/PREREGISTRATION.md 3.2 "Validation loss"): header-masked val BPB with sliding windows. Tiny random
models on CPU; toy documents."""

import math

import pytest
import torch
import torch.nn.functional as F

from mtmodel.model import build_model
from mtmodel.tokenizer import MusicTokenizer, save_tokenizer, train_tokenizer
from mtmodel.valbpb import doc_nll, masked_doc, val_bpb

HEAD = "%v3h voices=2 bars=b3 metre=3/4"


def body(i: int, bars: int) -> str:
    return "M:3/4\nL:1/8\nK:G\n" + "".join(f"GAB c{i % 7}e|d2B2 G2|\n" for _ in range(bars))


@pytest.fixture(scope="module")
def tok(tmp_path_factory):
    d = tmp_path_factory.mktemp("tok")
    texts = [f"X:1\n{HEAD}\n" + body(i, 5) for i in range(40)] + ["X:1\n" + body(i, 5) for i in range(40)]
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    return MusicTokenizer.load(d / "tok.json")


def model(tok, block, seed=0):
    torch.manual_seed(seed)
    return build_model("tiny", n_layer=2, n_head=2, n_embd=32, vocab_size=tok.vocab_size, block_size=block).eval()


@torch.no_grad()
def plain_bpb(m, tok, docs):
    nats = nbytes = 0
    for d in docs:
        ids = torch.tensor(tok.encode_doc("abc", d))[None]
        logits, _ = m(ids[:, :-1], all_logits=True)
        nats += float(F.cross_entropy(logits[0], ids[0, 1:], reduction="sum"))
        nbytes += len(d.encode())
    return nats / math.log(2) / nbytes


def test_bpb_is_unchanged_for_no_header_data(tok):
    m = model(tok, 256)
    docs = ["X:1\n" + body(i, 3) for i in range(6)]
    for header in (True, False):
        assert val_bpb(m, tok, docs, header, "cpu")["bpb"] == pytest.approx(plain_bpb(m, tok, docs), rel=1e-6)


def test_header_and_no_header_runs_score_the_same_tokens_and_bytes(tok):
    doc = f"X:1\n{HEAD}\n" + body(3, 4)
    ids_h, mask_h, bytes_h = masked_doc(tok, doc, header=True)
    ids_n, mask_n, bytes_n = masked_doc(tok, doc, header=False)
    assert bytes_h == bytes_n == len(("X:1\n" + body(3, 4)).encode())
    assert [i for i, k in zip(ids_h, mask_h) if k] == [i for i, k in zip(ids_n, mask_n) if k]
    assert ids_n == tok.encode_doc("abc", "X:1\n" + body(3, 4))
    assert sum(not k for k in mask_h) > 2 and mask_n == [False] + [True] * (len(ids_n) - 1)
    head_ids = [i for i, k in zip(ids_h[1:], mask_h[1:]) if not k]
    assert tok.decode(head_ids) == HEAD + "\n"


def test_equal_across_contexts_on_short_documents(tok):
    small, big = model(tok, 128), model(tok, 512)
    big.load_state_dict(small.state_dict(), strict=False)
    docs = [f"X:1\n{HEAD}\n" + body(i, 2) for i in range(5)]
    assert max(len(masked_doc(tok, d, True)[0]) for d in docs) <= 128
    a, b = val_bpb(small, tok, docs, True, "cpu"), val_bpb(big, tok, docs, True, "cpu")
    assert a["bpb"] == pytest.approx(b["bpb"], rel=1e-6) and a["scored_tokens"] == b["scored_tokens"]


@torch.no_grad()
def test_sliding_window_scores_every_token_once_with_half_context(tok):
    m = model(tok, 64)
    doc = f"X:1\n{HEAD}\n" + body(1, 90)
    ids, mask, _ = masked_doc(tok, doc, True)
    assert len(ids) > 4 * 64
    total, count = doc_nll(m, ids, mask, 64, "cpu")
    assert count == sum(mask)
    # reference: target t is scored by the first window (starts 0, 32, 64, ...) whose end reaches it
    x = torch.tensor(ids)
    want, s, done = 0.0, 0, 1
    while done < len(ids):
        e = min(len(ids), s + 65)
        logits, _ = m(x[None, s : e - 1], all_logits=True)
        for t in range(done, e):
            assert t - s <= 64 and (s == 0 or t - s > 32)   # at least ctx/2 tokens of left context after the first
            if mask[t]:
                want += float(F.cross_entropy(logits[0, t - s - 1][None], x[t][None]))
        done, s = e, s + 32
    assert total == pytest.approx(want, rel=1e-6)

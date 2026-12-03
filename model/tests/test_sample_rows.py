"""v3 M6: per-row prompts and refill (sample.generate_rows) give the same samples as generate() for each job alone.
Tiny random-init model on CPU; nothing is written to disk."""

import pytest
import torch

from mtmodel.model import build_model
from mtmodel.sample import generate, generate_rows

EOS = 3


@pytest.fixture(scope="module")
def model():
    torch.manual_seed(0)
    m = build_model("tiny", n_layer=2, n_head=2, n_embd=32, vocab_size=48, block_size=32)
    return m.eval()


def jobs():
    g = torch.Generator().manual_seed(1)
    out = []
    for i, (plen, cap) in enumerate([(1, 12), (5, 70), (9, 3), (40, 25), (2, 90), (17, 1), (3, 45), (30, 60), (6, 8)]):
        prompt = (torch.randint(4, 48, (plen,), generator=g)).tolist()   # 40 > block: the prompt is cut as generate does
        out.append((prompt, 1000 + 7 * i, cap))
    return out


def alone(model, js, temperature, **kw):
    return [generate(model, p, [s], temperature, kw.get("top_k", 0), kw.get("top_p", 1.0), cap, EOS, "cpu",
                     kw.get("min_p", 0.0))[0] for p, s, cap in js]


@pytest.mark.parametrize("refill", [True, False])
@pytest.mark.parametrize("slots", [1, 3, 4, 20])
@pytest.mark.parametrize("temperature,kw", [(1.0, {}), (0.8, {"min_p": 0.05}), (1.2, {"top_k": 10, "top_p": 0.9}),
                                            (0.0, {})])
@torch.no_grad()
def test_rows_match_generate_alone(model, refill, slots, temperature, kw):
    js = jobs()
    want = alone(model, js, temperature, **kw)
    got = generate_rows(model, js, slots, temperature, kw.get("top_k", 0), kw.get("top_p", 1.0), EOS, "cpu",
                        kw.get("min_p", 0.0), refill=refill)
    assert got == want
    if temperature > 0:                                       # both endings occur (greedy never picks <eos> here)
        assert any(stopped for _, stopped in want) and any(not stopped for _, stopped in want)
    assert max(len(p) + len(n) for (p, _, _), (n, _) in zip(js, want)) > 32                  # the window slid


@torch.no_grad()
def test_same_prompt_rows_match_a_lockstep_batch(model):
    """With one shared prompt, generate_rows equals generate's lockstep batch (the v2 path)."""
    prompt, seeds = [5, 9, 11], [3, 4, 5, 6, 7]
    want = generate(model, prompt, seeds, 1.0, 0, 1.0, 50, EOS, "cpu", 0.05)
    got = generate_rows(model, [(prompt, s, 50) for s in seeds], 2, 1.0, 0, 1.0, EOS, "cpu", 0.05)
    assert got == want


def test_a_zero_cap_is_refused(model):
    with pytest.raises(ValueError, match="max new tokens 0"):
        generate_rows(model, [([5], 1, 0)], 2, 1.0, 0, 1.0, EOS, "cpu")


def test_generate_rows_builds_no_autograd_graph_when_called_with_grad_on(model):
    """mt-sample --refill calls generate_rows with grad mode on; it must not build a graph (2026-12-03 grid OOM)."""
    import mtmodel.sample as smp
    seen = []
    orig = smp._decode_rows

    def spy(*a, **k):
        out = orig(*a, **k)
        seen.append((torch.is_grad_enabled(), out.requires_grad))
        return out
    smp._decode_rows = spy
    try:
        assert torch.is_grad_enabled()
        generate_rows(model, [([5, 6], 1, 20), ([7], 2, 20)], 2, 1.0, 0, 1.0, EOS, "cpu")
    finally:
        smp._decode_rows = orig
    assert seen and all(g is False and r is False for g, r in seen)

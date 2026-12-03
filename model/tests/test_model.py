import pytest
import torch

from mtmodel.model import GPT, GPTConfig, PRESETS, apply_rope, build_model, rope_cache


def tiny(**kw):
    cfg = dict(vocab_size=97, block_size=32, n_layer=2, n_head=2, n_embd=32)
    cfg.update(kw)
    return GPT(GPTConfig(**cfg))


def test_forward_shapes_and_loss():
    m = tiny()
    x, y = torch.randint(0, 97, (3, 16)), torch.randint(0, 97, (3, 16))
    logits, loss = m(x, y)
    assert logits.shape == (3, 16, 97)
    assert loss.ndim == 0 and abs(loss.item() - torch.log(torch.tensor(97.0)).item()) < 0.5
    last, none = m(x)
    assert last.shape == (3, 1, 97) and none is None


def test_tied_embeddings():
    m = tiny()
    assert m.lm_head.weight.data_ptr() == m.wte.weight.data_ptr()


@pytest.mark.parametrize("preset,lo,hi", [("30m", 30e6, 37e6), ("100m", 95e6, 105e6), ("250m", 230e6, 260e6)])
def test_preset_param_counts(preset, lo, hi):
    with torch.device("meta"):
        m = build_model(preset, vocab_size=16384)
    assert lo < m.num_params() < hi


def test_causal_no_future_leak():
    m = tiny().eval()
    x = torch.randint(0, 97, (1, 20))
    y = x.clone()
    y[0, 12:] = (y[0, 12:] + 1) % 97
    with torch.no_grad():
        a, _ = m(x, x)
        b, _ = m(y, y)
    assert torch.allclose(a[0, :12], b[0, :12], atol=1e-5)
    assert not torch.allclose(a[0, 12:], b[0, 12:], atol=1e-5)


def test_rope_is_relative():
    cos, sin = rope_cache(64, 8, 10000.0)
    q, k = torch.randn(1, 1, 1, 8), torch.randn(1, 1, 1, 8)

    def score(i, j):
        qi = apply_rope(q, cos[i : i + 1], sin[i : i + 1])
        kj = apply_rope(k, cos[j : j + 1], sin[j : j + 1])
        return (qi * kj).sum().item()

    assert abs(score(5, 2) - score(40, 37)) < 1e-4
    assert abs(score(5, 2) - score(5, 4)) > 1e-4


def test_kv_cache_matches_full_forward():
    m = tiny().eval()
    x = torch.randint(0, 97, (2, 10))
    with torch.no_grad():
        full, _ = m(x, x)
        caches = [dict() for _ in m.blocks]
        out, _ = m(x[:, :6], kv_caches=caches, pos=0)
        assert torch.allclose(out[:, 0], full[:, 5], atol=1e-5)
        for t in range(6, 10):
            out, _ = m(x[:, t : t + 1], kv_caches=caches, pos=t)
            assert torch.allclose(out[:, 0], full[:, t], atol=1e-5)


def test_presets_exist():
    assert {"tiny", "30m", "100m", "250m"} <= set(PRESETS)

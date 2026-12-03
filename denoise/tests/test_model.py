"""The real model on a synthetic record. Skipped unless the v0.0 weights are already in the cache (no download in
tests). About 30 s of CPU at 4 threads."""
import numpy as np
import pytest

from conftest import SR, band_db, band_noise, melody
from denoise import api, dsp, weights


def _have_weights():
    try:
        d = weights.cache_dir() / f"moliner-{weights.DEFAULT}"
        return weights._is_verified(d, weights.DEFAULT)
    except OSError:
        return False


pytestmark = [pytest.mark.model, pytest.mark.skipif(not _have_weights(), reason="v0.0 weights not cached")]


def test_model_keeps_length_and_reduces_in_band_hiss(rng):
    n = int(7.3 * SR)   # more than one 5-s segment, not a multiple of it
    music = melody(n, rng)
    noise = band_noise(n, 0, 16700, -40, rng)
    x = music + noise
    res = api.process(x, SR, strength=1.0, lowpass="off", threads=4)
    y = res.audio
    assert len(y) == n and np.all(np.isfinite(y))
    S = dsp.spectrogram(x, SR)
    q = np.repeat(S.quiet, 1)
    # quiet passages: the hiss between 4 and 8 kHz must go down by at least 10 dB
    idx = np.concatenate([np.arange(int(t * SR) - 2048, int(t * SR) + 2048) for t in S.t[q]])
    idx = idx[(idx >= 0) & (idx < n)]
    assert band_db(x[idx], 4000, 8000) - band_db(y[idx], 4000, 8000) >= 10
    half = api.process(x, SR, strength=0.5, lowpass="off", threads=4).audio
    assert np.allclose(half, x + 0.5 * (y - x), atol=1e-6)   # the mix is exactly O + s(D - O)

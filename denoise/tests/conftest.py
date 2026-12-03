import numpy as np
import pytest
import scipy.signal as ss

SR = 44100


def band_noise(n, lo, hi, level_db, rng, sr=SR):
    """White noise band-passed to lo..hi Hz (zero phase), scaled to an RMS of level_db re full scale."""
    w = rng.standard_normal(n)
    if lo > 0 and hi < sr / 2:
        sos = ss.butter(8, [lo, hi], btype="band", fs=sr, output="sos")
    elif hi < sr / 2:
        sos = ss.butter(8, hi, btype="low", fs=sr, output="sos")
    else:
        sos = ss.butter(8, lo, btype="high", fs=sr, output="sos")
    w = ss.sosfiltfilt(sos, w)
    return w / np.sqrt(np.mean(w ** 2)) * 10 ** (level_db / 20)


def melody(n, rng, sr=SR, top=3000.0, note_s=0.5, rest_every=4):
    """A band-limited 'record': harmonic notes (partials up to `top`) that change every note_s, with a rest every
    rest_every notes so there are quiet passages, and a decaying envelope on each note (onsets)."""
    x = np.zeros(n)
    t = np.arange(int(note_s * sr)) / sr
    env = np.exp(-t * 3) * np.minimum(1, t / 0.01)
    k = 0
    for start in range(0, n - len(t), len(t)):
        k += 1
        if k % rest_every == 0:
            continue
        f0 = 196.0 * 2 ** (rng.integers(0, 19) / 12)
        note = sum((0.6 / h) * np.sin(2 * np.pi * f0 * h * t + rng.uniform(0, 6.28))
                   for h in range(1, 20) if f0 * h < top)
        x[start:start + len(t)] += 0.3 * env * note
    return x


@pytest.fixture
def rng():
    return np.random.default_rng(20261128)


@pytest.fixture
def record(rng):
    """8 s: melody below 3 kHz + white hiss to 16.7 kHz (the transfer's own band edge) at -45 dB."""
    n = 8 * SR
    return melody(n, rng) + band_noise(n, 0, 16700, -45, rng)


def band_db(x, lo, hi, sr=SR):
    f, P = ss.welch(x, fs=sr, nperseg=8192)
    m = (f >= lo) & (f < hi)
    return 10 * np.log10(P[m].sum() * (f[1] - f[0]) + 1e-30)

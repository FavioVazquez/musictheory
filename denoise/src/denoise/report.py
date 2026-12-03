"""Measurements of an original O and a processed P. They describe; they do not judge. No number here says that P
sounds better than O: the ear decides (see README, "What the report is not").

Per side (O and P), over the music span (lead-in and run-out left out):
  floor_db            residual noise floor: mean power of the quiet frames (bottom 10 % of the span), dB re full scale
  floor_inband_db     the same, 300 Hz to the cutoff
  floor_above_db      the same, cutoff to min(bandwidth, 16 kHz)
  above_quiet_db      energy above the cutoff against energy below it, quiet frames (dB; the "static" band)
  above_music_db      the same, loud frames (top half of the span)
  octave_quiet_db     quiet-frame level per octave band (centres 125 Hz .. 16 kHz), for the noise's shape
  hf_quiet_db         quiet-frame level in 2-4, 4-8, 8-12, 12-14.5, 14.5-17 and 17 kHz-Nyquist: where the noise is left
  hf_flatness_quiet   spectral flatness (0 tonal .. 1 white) above the cutoff in quiet frames
  tones               steady narrowband tones (dsp.find_steady_tones)
Between them:
  musical_noise_dpsi  {inband, above}: ln(kurtosis_P / kurtosis_O) of the normalised power in quiet frames, over the
                      bins P leaves within 40 dB of its loudest quiet bin (Uemura/Saruwatari log-kurtosis ratio). Near 0: the noise kept its texture; well above 0: sparse
                      "birdies" that come and go (musical noise)
  onset_change_db     attack energy (30 ms after each onset found in O by spectral flux), P against O, minus the
                      same ratio over the whole span: below 0 means attacks lost level relative to the rest
  removed_db          level of O - P over the span, dB re the level of O
  hf_kept_db          per hf band: P minus O in quiet frames (0 = the band was left as it was)
"""
from __future__ import annotations

import numpy as np
import scipy.signal as ss

from . import dsp

OCTAVES = [125, 250, 500, 1000, 2000, 4000, 8000, 16000]
HF_EDGES = [2000, 4000, 8000, 12000, 14500, 17000, 24000]   # bands that show where a denoiser stops working


def _band(f, lo, hi):
    return (f >= lo) & (f < hi)


def _kurtosis(v: np.ndarray) -> float:
    v = v[np.isfinite(v)]
    if v.size < 16:
        return float("nan")
    m = v.mean()
    s2 = ((v - m) ** 2).mean()
    return float(((v - m) ** 4).mean() / (s2 ** 2 + dsp.EPS))


def _norm_quiet_power(S: dsp.Spectrogram, band: np.ndarray) -> np.ndarray:
    """Quiet-frame power in band, each frequency bin divided by its own mean, so spectral shape does not count."""
    Q = S.P[band][:, S.quiet]
    if Q.size == 0:
        return np.array([])
    return (Q / (Q.mean(axis=1, keepdims=True) + dsp.EPS)).ravel()


def side(x: np.ndarray, sr: int, cutoff: float, S: dsp.Spectrogram | None = None, tones: bool = True) -> dict:
    S = S or dsp.spectrogram(x, sr)
    f = S.f
    top = min(16000.0, 0.98 * sr / 2)
    inb, abv = _band(f, 300, cutoff), _band(f, cutoff, top)
    q, ld = S.quiet, S.loud

    def lev(mask, frames):
        if not frames.any() or not mask.any():
            return -200.0
        return round(dsp.db(S.P[mask][:, frames].sum(axis=0).mean()), 2)

    def ratio(frames):
        return round(lev(abv, frames) - lev(inb, frames), 2) if abv.any() else None

    hf_db = {}
    for lo, hi in zip(HF_EDGES[:-1], HF_EDGES[1:]):
        if lo < sr / 2:
            hf_db[f"{lo}-{min(hi, sr // 2)}"] = lev(_band(f, lo, min(hi, sr / 2)), q)
    oct_db = {}
    for c in OCTAVES:
        if c * 2 ** 0.5 <= sr / 2:
            oct_db[str(c)] = lev(_band(f, c / 2 ** 0.5, c * 2 ** 0.5), q)
    if abv.any() and q.any():
        Pq = S.P[abv][:, q].mean(axis=1) + dsp.EPS
        flat = round(float(np.exp(np.mean(np.log(Pq))) / np.mean(Pq)), 3)
    else:
        flat = None
    out = {
        "floor_db": lev(np.ones_like(f, bool), q),
        "floor_inband_db": lev(inb, q),
        "floor_above_db": lev(abv, q),
        "above_quiet_db": ratio(q),
        "above_music_db": ratio(ld),
        "octave_quiet_db": oct_db,
        "hf_quiet_db": hf_db,
        "hf_flatness_quiet": flat,
    }
    if tones:
        out["tones"] = [t.as_dict() for t in dsp.find_steady_tones(x, sr)]
    return out


def onsets(x: np.ndarray, sr: int, S: dsp.Spectrogram | None = None) -> np.ndarray:
    """Onset times (s) in x: peaks of half-wave-rectified log spectral flux, at least 100 ms apart, above a median
    + 1.5 MAD threshold, inside the music span."""
    f, t, Z = ss.stft(x, fs=sr, nperseg=2048, noverlap=2048 - 512, window="hann", boundary=None, padded=False)
    L = np.log1p(1000 * np.abs(Z))
    flux = np.maximum(np.diff(L, axis=1), 0).sum(axis=0)
    if flux.size < 8:
        return np.array([])
    med = np.median(flux)
    mad = np.median(np.abs(flux - med)) + dsp.EPS
    pk, _ = ss.find_peaks(flux, height=med + 1.5 * mad * 1.4826, distance=max(1, int(0.1 * sr / 512)))
    return t[1:][pk]


def compare(o: np.ndarray, p: np.ndarray, sr: int, cutoff: float | None = None, tones: bool = True) -> dict:
    n = min(len(o), len(p))
    o, p = o[:n], p[:n]
    cut = dsp.measure_cutoff(o, sr)
    cutoff = float(cutoff or cut["cutoff_hz"])
    So, Sp = dsp.spectrogram(o, sr), dsp.spectrogram(p, sr)
    # both sides use O's frame classes, so quiet means the same moments on both
    Sp.in_span, Sp.loud, Sp.quiet = So.in_span, So.loud, So.quiet
    rep = {"sr": sr, "duration_s": round(n / sr, 2), "cutoff": cut | {"used_hz": round(cutoff)},
           "original": side(o, sr, cutoff, So, tones), "processed": side(p, sr, cutoff, Sp, tones)}
    top = min(16000.0, 0.98 * sr / 2)
    dpsi = {}
    for name, (lo, hi) in {"inband": (300, cutoff), "above": (cutoff, top)}.items():
        b = _band(So.f, lo, hi)
        if b.any() and So.quiet.any():   # only bins P leaves within 40 dB of its loudest quiet bin: what can be heard
            lp = 10 * np.log10(Sp.P[:, So.quiet].mean(axis=1) + dsp.EPS)
            b = b & (lp >= lp[b].max() - 40)
        ko, kp = _kurtosis(_norm_quiet_power(So, b)), _kurtosis(_norm_quiet_power(Sp, b))
        dpsi[name] = round(float(np.log(kp / ko)), 3) if np.isfinite(ko) and np.isfinite(kp) and ko > 0 else None
    rep["musical_noise_dpsi"] = dpsi
    on = onsets(o, sr)
    w = int(0.03 * sr)
    idx = [int(t * sr) for t in on if int(t * sr) + w <= n]
    if idx:
        eo = sum(float(np.sum(o[i:i + w] ** 2)) for i in idx)
        ep = sum(float(np.sum(p[i:i + w] ** 2)) for i in idx)
        whole = dsp.db(np.sum(p ** 2)) - dsp.db(np.sum(o ** 2))
        rep["onset_change_db"] = round(dsp.db(ep) - dsp.db(eo) - whole, 2)
        rep["onsets"] = len(idx)
    else:
        rep["onset_change_db"] = None
        rep["onsets"] = 0
    rep["hf_kept_db"] = {k: round(rep["processed"]["hf_quiet_db"][k] - v, 2)
                         for k, v in rep["original"]["hf_quiet_db"].items() if v > -150}
    rep["removed_db"] = round(dsp.db(np.mean((o - p) ** 2)) - dsp.db(np.mean(o ** 2)), 2)
    return rep

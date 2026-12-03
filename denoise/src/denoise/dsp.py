"""Signal processing around the model: the strength mix, the record's own cutoff, a zero-phase low-pass, steady-tone
detection with narrow zero-phase notches, a peaking EQ, and plain gain. Everything here is linear and time-invariant
except the detectors, which only measure. No limiter, no compressor, no gate.

All signals are 1-D float64 numpy arrays at a known sample rate.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import scipy.signal as ss
from scipy.ndimage import median_filter

EPS = 1e-20


def db(p: float) -> float:
    """Power to dB, floored at -200 dB."""
    return float(10 * np.log10(max(float(p), EPS)))


# ------------------------------------------------------------------------------------------------------- the mix
def mix(original: np.ndarray, denoised: np.ndarray, strength: float) -> np.ndarray:
    """O + s * (D - O). s = 1 is the model's full output, s = 0 the original."""
    if not 0.0 <= strength <= 1.0:
        raise ValueError(f"strength must be within 0..1, got {strength}")
    n = min(len(original), len(denoised))
    o = original[:n]
    return o + strength * (denoised[:n] - o)


# ----------------------------------------------------------------------------------------- frames and quiet spans
def window_rms(x: np.ndarray, sr: int, win: float = 0.1) -> np.ndarray:
    n = max(1, int(sr * win))
    k = len(x) // n
    if k == 0:
        return np.sqrt(np.array([np.mean(x ** 2) + EPS]))
    return np.sqrt((x[: k * n].reshape(k, n) ** 2).mean(axis=1) + EPS)


def music_span(rms_db: np.ndarray) -> tuple[int, int]:
    """First to last 100 ms window more than 15 dB above the quietest-5 % level: the music, without lead-in and run-out."""
    floor = np.percentile(rms_db, 5)
    idx = np.where(rms_db > floor + 15)[0]
    if len(idx) < 10:
        return 0, len(rms_db)
    return int(idx[0]), int(idx[-1]) + 1


def band_edges(fmin: float = 50.0, fmax: float = 24000.0, per_oct: int = 6) -> np.ndarray:
    n = int(np.floor(np.log2(fmax / fmin) * per_oct))
    return fmin * 2 ** (np.arange(n + 1) / per_oct)


@dataclass
class Spectrogram:
    f: np.ndarray        # Hz
    t: np.ndarray        # s
    P: np.ndarray        # power, bins x frames
    win_db: np.ndarray   # 100 ms window level, dB re full scale, per frame
    in_span: np.ndarray  # bool per frame
    loud: np.ndarray     # bool per frame: top half of the span
    quiet: np.ndarray    # bool per frame: bottom 10 % of the span


def spectrogram(x: np.ndarray, sr: int, nperseg: int = 4096, hop: int = 1024) -> Spectrogram:
    rdb = 20 * np.log10(window_rms(x, sr))
    s0, s1 = music_span(rdb)
    span_db = rdb[s0:s1]
    nperseg = min(nperseg, max(256, len(x)))
    hop = min(hop, nperseg // 2)
    f, t, Z = ss.stft(x, fs=sr, nperseg=nperseg, noverlap=nperseg - hop, window="hann", boundary=None, padded=False)
    P = (np.abs(Z) ** 2) * 2
    tw = np.clip((t / 0.1).astype(int), 0, len(rdb) - 1)
    in_span = (tw >= s0) & (tw < s1)
    fr = rdb[tw]
    loud = in_span & (fr >= np.percentile(span_db, 50))
    quiet = in_span & (fr <= np.percentile(span_db, 10))
    return Spectrogram(f, t, P, fr, in_span, loud, quiet)


# ------------------------------------------------------------------------------------------------- the cutoff
CAP_HZ = 6000.0   # acoustic-era cutterheads reach about 2.5-4 kHz; an estimate above 6 kHz is an estimator failure


def measure_cutoff(x: np.ndarray, sr: int, acoustic: bool = True) -> dict:
    """The record's own musical cutoff, as the course's recording gate measures it (course/scripts/check-gate.py):
    the top edge of the highest 1/6-octave band, centre 1-12 kHz and below the file's bandwidth, where loud frames stay
    at least 6 dB above quiet frames after a 3-band running median; 1500 Hz if none, clipped to 1.5-12 kHz and, on an
    acoustic-era record, capped at 6 kHz. Returns cutoff_hz, bw_hz and capped."""
    S = spectrogram(x, sr)
    edges = band_edges(fmax=sr / 2)
    centres = np.sqrt(edges[:-1] * edges[1:])
    masks = [(S.f >= edges[i]) & (S.f < edges[i + 1]) for i in range(len(edges) - 1)]
    B = np.array([S.P[m].sum(axis=0) if m.any() else np.full(S.P.shape[1], np.nan) for m in masks])

    def levels(frames):
        if not frames.any():
            frames = np.ones_like(frames)
        with np.errstate(invalid="ignore"):
            return np.array([db(B[i, frames].mean()) if masks[i].any() else -200.0 for i in range(len(masks))])

    lv = levels(S.in_span)
    ok = np.where(lv >= lv.max() - 70)[0]
    bw = float(min(edges[ok[-1] + 1], sr / 2)) if len(ok) else sr / 2
    d = levels(S.loud) - levels(S.quiet)
    ds = np.array([np.median(d[max(0, i - 1): i + 2]) for i in range(len(d))])
    ok = np.where((centres >= 1000) & (centres <= min(12000.0, bw)) & (ds >= 6.0))[0]
    cutoff = float(np.clip(float(edges[ok[-1] + 1]) if len(ok) else 1500.0, 1500.0, 12000.0))
    cutoff = min(cutoff, bw)
    capped = bool(acoustic and cutoff > CAP_HZ)
    if acoustic:
        cutoff = min(cutoff, CAP_HZ)
    return {"cutoff_hz": round(cutoff), "bw_hz": round(bw), "capped": capped}


# ------------------------------------------------------------------------------------------------- filters
LOWPASS_ORDER = 2        # the course's shipped low-pass: Butterworth order 2, run forward and back (order 4, 0 phase)
LOWPASS_FACTOR = 1.15    # the course's fc: 1.15 x the record's measured musical cutoff


def lowpass(x: np.ndarray, sr: int, fc: float, order: int = LOWPASS_ORDER) -> np.ndarray:
    """Zero-phase Butterworth low-pass (scipy sosfiltfilt): no phase shift, -6 dB at fc after both passes."""
    if not 0 < fc < sr / 2:
        raise ValueError(f"low-pass frequency must be within 0..{sr / 2:g} Hz, got {fc}")
    return ss.sosfiltfilt(ss.butter(order, fc, btype="low", fs=sr, output="sos"), x)


def peaking(x: np.ndarray, sr: int, f0: float, gain_db: float, q: float) -> np.ndarray:
    """RBJ peaking biquad, causal (as the course's version C, the Down Hearted pick)."""
    A = 10 ** (gain_db / 40)
    w = 2 * np.pi * f0 / sr
    al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A])
    a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    return ss.lfilter(b / a[0], a / a[0], x)


def notch(x: np.ndarray, sr: int, f0: float, bw_hz: float) -> np.ndarray:
    """A narrow second-order notch at f0 with -3 dB width bw_hz, run forward and back (zero phase)."""
    if not 0 < f0 < sr / 2:
        raise ValueError(f"notch frequency must be within 0..{sr / 2:g} Hz, got {f0}")
    b, a = ss.iirnotch(f0, f0 / max(bw_hz, 1.0), fs=sr)
    return ss.filtfilt(b, a, x, padtype="odd", padlen=min(len(x) - 1, int(3 * sr / max(bw_hz, 1.0))))


def gain(x: np.ndarray, gain_db: float) -> np.ndarray:
    return x * 10 ** (gain_db / 20)


# --------------------------------------------------------------------------------------------- steady tones
@dataclass
class Tone:
    hz: float              # centre, parabolic interpolation on the long-term quiet spectrum
    width_hz: float        # -3 dB width of the long-term peak
    prominence_db: float   # long-term quiet spectrum above its local median baseline
    persist_quiet: float   # share of quiet frames where this bin stands >= 6 dB above its local baseline
    persist_all: float     # same, over every frame in the music span
    level_db: float        # tone power in the long-term quiet spectrum, dB re full scale (relative scale)

    def as_dict(self) -> dict:
        return {k: round(v, 3) if isinstance(v, float) else v for k, v in asdict(self).items()}


def _baseline(logp: np.ndarray, half: int) -> np.ndarray:
    """Running median along frequency (axis 0), window 2*half+1 bins."""
    return median_filter(logp, size=(2 * half + 1,) + (1,) * (logp.ndim - 1), mode="nearest")


def find_steady_tones(x: np.ndarray, sr: int, fmin: float = 500.0, fmax: float | None = None,
                      min_prominence_db: float = 6.0, min_persist: float = 0.6, audible_range_db: float = 60.0,
                      nperseg: int = 16384, hop: int = 4096) -> list[Tone]:
    """Steady narrowband tones: long-term spectrum peaks that persist across the quiet passages AND across the whole
    music span at one fixed frequency. A musical note moves with the music, so it does not stand in the same bin in
    most quiet frames and most frames; a whine from the transfer chain, the recording or the denoiser does. A held
    note can still pass, which is why notch "auto" only looks above the record's own cutoff (api.process).

    Frequency resolution sr/nperseg (2.7 Hz at 44.1 kHz). A bin counts in a frame when its log power stands at least
    min_prominence_db above the running median of the ~170 Hz around it. A tone is a run of bins whose persistence is at
    least min_persist in quiet frames and in all span frames, whose long-term quiet spectrum peak stands at least
    min_prominence_db above its baseline, and whose level is within audible_range_db of the loudest bin of the music's
    long-term spectrum (300 Hz to 16 kHz, all span frames): a line 60 dB or more under the music is masked or below
    the threshold of hearing at any sane playback level (Moliner's output has a comb of such lines at multiples of
    44100/512 Hz near 17-21 kHz, about 80 dB down)."""
    fmax = fmax if fmax is not None else 0.98 * sr / 2
    if len(x) < nperseg * 4:
        return []
    S = spectrogram(x, sr, nperseg=nperseg, hop=hop)
    f, P = S.f, S.P
    df = f[1] - f[0]
    half = max(3, int(round(85.0 / df)))
    band = (f >= fmin) & (f <= fmax)
    span = S.in_span if S.in_span.sum() >= 8 else np.ones_like(S.in_span)
    quiet = S.quiet if S.quiet.sum() >= 4 else span
    L = 10 * np.log10(P + EPS)
    prom = L - _baseline(L, half)
    above = prom >= min_prominence_db
    pq = above[:, quiet].mean(axis=1)
    pa = above[:, span].mean(axis=1)
    lt = 10 * np.log10(P[:, quiet].mean(axis=1) + EPS)
    lt_prom = lt - _baseline(lt, half)
    la = 10 * np.log10(P[:, span].mean(axis=1) + EPS)
    ref = float(la[(f >= 300) & (f <= min(16000.0, 0.98 * sr / 2))].max())
    cand = band & (pq >= min_persist) & (pa >= min_persist) & (lt_prom >= min_prominence_db) & \
        (lt >= ref - audible_range_db)
    tones: list[Tone] = []
    i = 0
    n = len(f)
    while i < n:
        if not cand[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and cand[j + 1]:
            j += 1
        k = i + int(np.argmax(lt[i: j + 1]))
        if 0 < k < n - 1:   # parabolic interpolation of the peak on the dB spectrum
            a, b, c = lt[k - 1], lt[k], lt[k + 1]
            den = a - 2 * b + c
            off = 0.5 * (a - c) / den if den != 0 else 0.0
        else:
            off = 0.0
        hz = float(f[k] + off * df)
        lo = k
        while lo > 0 and lt[lo - 1] > lt[k] - 3:
            lo -= 1
        hi = k
        while hi < n - 1 and lt[hi + 1] > lt[k] - 3:
            hi += 1
        width = float(max(df, (hi - lo + 1) * df))
        tones.append(Tone(hz=hz, width_hz=width, prominence_db=float(lt_prom[k]), persist_quiet=float(pq[k]),
                          persist_all=float(pa[k]), level_db=float(lt[k])))
        i = j + 1
    return tones


def notch_width(tone: Tone, df: float = 44100 / 16384) -> float:
    """Notch -3 dB width for a detected tone: 1.5 x its measured width, at least 3 analysis bins (about 8 Hz), at most
    60 Hz, so the notch stays narrow next to any musical partial."""
    return float(np.clip(1.5 * tone.width_hz, 3 * df, 60.0))

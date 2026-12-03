"""The Python API. One call, fixed step order:

    1. model     O + strength x (D - O), D = the U-Net's output (skipped at strength 0)
    2. notch     narrow zero-phase notches at steady tones (auto: found above the record's cutoff)
    3. lowpass   zero-phase Butterworth at the record's cutoff (auto: 1.15 x the measured cutoff)
    4. peak      optional peaking EQ (kept for the course's one shipped pick that uses it)
    5. gain      plain gain; nothing else touches the level (no limiter, no compressor)

The record's cutoff is measured on the input (or given), so the model's output cannot move it.

The default preset, strength 1.0 then lowpass auto, is the owner's blind pick on 7 of 7 records (static A/B page 3,
2026-11-28): the model alone leaves the 14.5-16.7 kHz hiss band untouched and, with the hiss below it gone, unmasked.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from . import dsp

SR = 44100


@dataclass
class Result:
    audio: np.ndarray
    sr: int
    steps: list[dict] = field(default_factory=list)
    cutoff: dict = field(default_factory=dict)
    report: dict | None = None

    def describe(self) -> str:
        return "; ".join(s["step"] + "".join(f" {k}={v}" for k, v in s.items() if k != "step") for s in self.steps)


def _parse_lowpass(v) -> str | float:
    if v is None or v is False:
        return "off"
    if isinstance(v, (int, float)):
        return float(v)
    v = str(v).strip().lower()
    if v in ("off", "auto"):
        return v
    return float(v)


def _parse_notch(v) -> str | list[float]:
    if v is None or v is False:
        return "off"
    if isinstance(v, (int, float)):
        return [float(v)]
    if isinstance(v, (list, tuple)):
        return [float(a) for a in v]
    v = str(v).strip().lower()
    if v in ("off", "auto"):
        return v
    return [float(a) for a in v.split(",") if a.strip()]


def process(x: np.ndarray, sr: int = SR, strength: float = 1.0, lowpass="auto", notch="off",
            peaks: Sequence[tuple[float, float, float]] = (), gain_db: float = 0.0, notch_width_hz: float | None = None,
            weights_dir=None, threads: int | None = None, report: bool = False, acoustic: bool = True,
            cutoff_hz: float | None = None) -> Result:
    """Denoise a mono 44.1 kHz signal. See the module docstring for the order of the steps. cutoff_hz overrides the
    measured cutoff (e.g. one measured on the original when x is already denoised)."""
    if sr != SR:
        raise ValueError(f"process() wants {SR} Hz; use load() to decode and resample")
    x = np.asarray(x, dtype=np.float64)
    if x.ndim != 1:
        raise ValueError("process() wants mono; use load() to downmix")
    if not 0.0 <= strength <= 1.0:
        raise ValueError(f"strength must be within 0..1, got {strength}")
    lp, nt = _parse_lowpass(lowpass), _parse_notch(notch)
    cut = dsp.measure_cutoff(x, sr, acoustic=acoustic)
    if cutoff_hz:
        cut = cut | {"measured_hz": cut["cutoff_hz"], "cutoff_hz": round(float(cutoff_hz)), "given": True}
    steps: list[dict] = []
    y = x
    if strength > 0:
        from . import model

        y = dsp.mix(x, model.denoise(x, weights_dir=weights_dir, threads=threads), strength)
        steps.append({"step": "moliner", "weights": "v0.0", "strength": strength})
    if nt == "auto":
        tones = dsp.find_steady_tones(y, sr, fmin=max(500.0, float(cut["cutoff_hz"])))
        freqs = [(t.hz, notch_width_hz or dsp.notch_width(t)) for t in tones]
        steps.append({"step": "notch-detect", "fmin_hz": max(500, cut["cutoff_hz"]), "found": len(tones)})
    elif nt == "off":
        freqs = []
    else:
        freqs = [(f, notch_width_hz or 10.0) for f in nt]
    for f0, bw in freqs:
        y = dsp.notch(y, sr, f0, bw)
        steps.append({"step": "notch", "f0_hz": round(f0, 1), "bw_hz": round(bw, 1)})
    if lp != "off":
        fc = dsp.LOWPASS_FACTOR * cut["cutoff_hz"] if lp == "auto" else float(lp)
        fc = round(fc)
        y = dsp.lowpass(y, sr, fc)
        steps.append({"step": "lowpass", "fc_hz": fc, "order": dsp.LOWPASS_ORDER, "zerophase": True,
                      **({"from": f"1.15 x cutoff {cut['cutoff_hz']}"} if lp == "auto" else {})})
    for f0, g, q in peaks:
        y = dsp.peaking(y, sr, f0, g, q)
        steps.append({"step": "peak", "f0_hz": f0, "gain_db": g, "q": q})
    if gain_db:
        y = dsp.gain(y, gain_db)
        steps.append({"step": "gain", "db": gain_db})
    res = Result(audio=y, sr=sr, steps=steps, cutoff=cut)
    if report:
        from . import report as rp

        res.report = rp.compare(x, y, sr, cutoff=cut["cutoff_hz"]) | {"steps": steps}
    return res


# ------------------------------------------------------------------------------------------------- files
def load(path: str | os.PathLike) -> np.ndarray:
    """Decode any audio file to mono 44.1 kHz float64. ffmpeg when it is on PATH (-ac 1 -ar 44100, as the course
    decodes), else soundfile with a channel mean and a polyphase resample."""
    path = str(path)
    if shutil.which("ffmpeg"):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
            out = os.path.join(t, "in.wav")
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                            "-c:a", "pcm_f32le", out], check=True)
            x, _ = sf.read(out, dtype="float64")
            return x
    x, sr = sf.read(path, dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    if sr != SR:
        g = np.gcd(int(sr), SR)
        x = resample_poly(x, SR // g, int(sr) // g)
    return x


def save(path: str | os.PathLike, y: np.ndarray, sr: int = SR, subtype: str | None = None) -> dict:
    """Write y. Float WAV keeps everything; a fixed-point file (FLAC, PCM WAV) that would clip is scaled down by plain
    gain to a 0.999 peak instead (reported), never limited."""
    path = Path(path)
    if subtype is None:
        subtype = "PCM_24" if path.suffix.lower() == ".flac" else "FLOAT"
    info = {"path": str(path), "subtype": subtype, "scaled_from_peak": None}
    peak = float(np.max(np.abs(y))) if len(y) else 0.0
    if not subtype.startswith("FLOAT") and not subtype.startswith("DOUBLE") and peak > 1.0:
        y = y / peak * 0.999
        info["scaled_from_peak"] = round(peak, 4)
    sf.write(str(path), y, sr, subtype=subtype)
    return info


def run(inp, out, report_path=None, **kw) -> Result:
    """File to file: load, process, save, and (optionally) write the report as JSON."""
    x = load(inp)
    res = process(x, SR, report=report_path is not None, **kw)
    info = save(out, res.audio, SR)
    if info["scaled_from_peak"]:
        res.steps.append({"step": "gain", "db": round(20 * np.log10(0.999 / info["scaled_from_peak"]), 2),
                          "why": "fixed-point output would clip"})
    if report_path is not None:
        rep = dict(res.report or {})
        rep.update({"input": str(inp), "output": str(out), "steps": res.steps,
                    "note": "measurements only; they do not say which version sounds better"})
        Path(report_path).write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")
    return res

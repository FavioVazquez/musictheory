"""Instrument samples for the line, from VSCO 2 Community Edition (CC0; organ by Simon Dalzell of Ivy Audio).

  python3 -I tools/build-samples.py --vsco <VSCO-2-CE checkout> [--out public/audio]

Each source file is decoded with ffmpeg, its pitch measured (the file names' octave numbers are not trusted), trimmed
with a short fade, and written as mono AAC (.m4a, decodable by every browser's Web Audio) under <out>/<instrument>/
<midi>.m4a. <out>/samples.json lists the pitches per instrument. Outputs are git-ignored and rebuilt.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

SR = 44100
SETS = {
    # instrument: (folder glob list, seconds kept, fade seconds)
    "organ": (["Keys/Organ/Quiet/NT5_Man3Quiet_*_rr1.wav", "Keys/Organ/Quiet/NT5_PedalQuiet_*_rr1.wav"], 7.0, 0.6),
    "violins": (["Strings/Violin Section/susVib/*_v2.wav"], 6.0, 0.5),
    "violas": (["Strings/Viola Section/susvib/*_v2_1.wav"], 6.0, 0.5),
    "cellos": (["Strings/Cello Section/susvib/*_v3_1.wav"], 6.0, 0.5),
}


def decode(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def f0(x: np.ndarray) -> float:
    """Pitch of the steady part, by harmonic product spectrum over 1.5 s from 0.5 s in."""
    a = int(0.5 * SR)
    seg = x[a:a + int(1.5 * SR)]
    if len(seg) < SR // 2:
        seg = x[: int(1.5 * SR)]
    seg = seg * np.hanning(len(seg))
    n = 1 << 18
    spec = np.abs(np.fft.rfft(seg, n))
    hps = spec.copy()
    for h in (2, 3, 4):
        d = spec[::h]
        hps[: len(d)] *= d
    freqs = np.fft.rfftfreq(n, 1 / SR)
    lo, hi = np.searchsorted(freqs, 25), np.searchsorted(freqs, 2500)
    return float(freqs[lo + int(np.argmax(hps[lo:hi]))])


NAMES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def piano(src_dir: Path, out: Path) -> list:
    """Salamander Grand Piano V3 (Alexander Holm, CC BY 3.0), velocity layer 8 of 16, one sample every minor third:
    the pitch is in the file name (A0v8.mp3 = A0 = MIDI 21)."""
    d = out / "piano"
    d.mkdir(parents=True, exist_ok=True)
    got = []
    for f in sorted(src_dir.glob("*v8.mp3")):
        name, octv = f.stem[:-2][:-1], int(f.stem[:-2][-1])
        midi = 12 * (octv + 1) + NAMES[name]
        if not 28 <= midi <= 100:
            continue
        x = decode(f)
        peak = float(np.max(np.abs(x))) or 1.0
        start = int(np.argmax(np.abs(x) > peak * 0.003))
        x = x[max(0, start - 32): max(0, start - 32) + int(5.5 * SR)]
        nf = int(0.8 * SR)
        x[-nf:] *= np.linspace(1, 0, nf) ** 2
        x = x / peak * 0.89
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "aac", "-b:a", "96k",
                        "-movflags", "+faststart", str(d / f"{midi}.m4a")], input=x.astype(np.float32).tobytes(), check=True)
        got.append(midi)
    print("piano", len(got), "pitches", min(got), "-", max(got), f"{sum(p.stat().st_size for p in d.glob('*.m4a')) / 1e6:.1f} MB")
    return sorted(got)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vsco", type=Path, required=True)
    ap.add_argument("--piano", type=Path, help="the audio/ folder of @audio-samples/piano-mp3-velocity8")
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "public" / "audio")
    a = ap.parse_args()
    manifest = {}
    for inst, (globs, keep, fade) in SETS.items():
        d = a.out / inst
        d.mkdir(parents=True, exist_ok=True)
        got = {}
        for g in globs:
            for src in sorted(a.vsco.glob(g)):
                x = decode(src)
                # start at the attack: first sample above -50 dB of the peak
                peak = float(np.max(np.abs(x))) or 1.0
                start = int(np.argmax(np.abs(x) > peak * 0.003))
                x = x[max(0, start - 64): max(0, start - 64) + int(keep * SR)]
                fz = f0(x)
                midi = int(round(69 + 12 * np.log2(fz / 440.0)))
                nf = int(fade * SR)
                x[-nf:] *= np.linspace(1, 0, nf) ** 2
                x = x / peak * 0.89
                if midi in got:
                    continue
                dst = d / f"{midi}.m4a"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                                "-c:a", "aac", "-b:a", "80k", "-movflags", "+faststart", str(dst)],
                               input=x.astype(np.float32).tobytes(), check=True)
                got[midi] = src.name
        manifest[inst] = sorted(got)
        print(inst, len(got), "pitches", min(got), "-", max(got), f"{sum(p.stat().st_size for p in d.glob('*.m4a')) / 1e6:.1f} MB")
    if a.piano:
        manifest["piano"] = piano(a.piano, a.out)
    (a.out / "samples.json").write_text(json.dumps(manifest))


if __name__ == "__main__":
    main()

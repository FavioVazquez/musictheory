"""Level of single piano notes from the panel SoundFont (MuseScore_General.sf2), tinysoundfont vs FluidSynth.

    cd studio && uv run python scripts/check_renderer.py [--sf soundfonts/MuseScore_General.sf2] [--out DIR]

Prints, per velocity and key, the RMS level (dB full scale) of the first 0.2 s of one note, rendered by tinysoundfont
(the studio renderer, REPORT.md section 6) and by the fluidsynth binary (the reference SF2 player; reverb and chorus
off), each with its default gain. Same note, same preset (bank 0, program 0), same velocity. A renderer that follows
the SoundFont should get louder with velocity and keep the registers within a few dB of each other.
"""

from __future__ import annotations

import argparse
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

KEYS = (36, 48, 60, 72, 84, 96)
VELS = (40, 64, 70, 75, 80, 90, 100, 110, 127)
SR = 44100


def db(x: np.ndarray) -> float:
    return float(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9))


def tsf_level(sf: Path, key: int, vel: int) -> float:
    import tinysoundfont as tsf

    s = tsf.Synth(samplerate=SR, gain=-6)
    i = s.sfload(str(sf))
    s.program_select(0, i, 0, 0, False)
    s.noteon(0, key, vel)
    x = np.frombuffer(s.generate(int(0.2 * SR)), dtype=np.float32).reshape(-1, 2).mean(axis=1)
    return db(x)


def _vlq(n: int) -> bytes:
    b = [n & 0x7F]
    n >>= 7
    while n:
        b.insert(0, (n & 0x7F) | 0x80)
        n >>= 7
    return bytes(b)


def fluid_level(sf: Path, key: int, vel: int, tmp: Path) -> float:
    ev = _vlq(0) + bytes([0xC0, 0]) + _vlq(0) + bytes([0x90, key, vel]) + _vlq(960) + bytes([0x80, key, 0]) \
        + _vlq(0) + b"\xff\x2f\x00"
    mid, wav = tmp / f"{vel}_{key}.mid", tmp / f"{vel}_{key}.wav"
    mid.write_bytes(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 480) + b"MTrk" + struct.pack(">I", len(ev)) + ev)
    subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.5", "-r", str(SR), "-F", str(wav),
                    str(sf), str(mid)], check=True, capture_output=True)
    with wave.open(str(wav)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()) / 32768.0
    return db(x.mean(axis=1)[: int(0.2 * SR)])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sf", default=str(Path(__file__).resolve().parent.parent / "soundfonts" / "MuseScore_General.sf2"))
    a = ap.parse_args()
    sf = Path(a.sf)
    head = "vel " + " ".join(f"{k:>6}" for k in KEYS)
    print(f"tinysoundfont, {sf.name}: dB of the first 0.2 s\n{head}")
    for v in VELS:
        print(f"{v:>3} " + " ".join(f"{tsf_level(sf, k, v):6.1f}" for k in KEYS))
    if not shutil.which("fluidsynth"):
        print("fluidsynth not found: reference skipped")
        return
    ver = subprocess.run(["fluidsynth", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    with tempfile.TemporaryDirectory() as t:
        print(f"\n{ver}, reverb and chorus off: dB of the first 0.2 s\n{head}")
        for v in VELS:
            print(f"{v:>3} " + " ".join(f"{fluid_level(sf, k, v, Path(t)):6.1f}" for k in KEYS))


if __name__ == "__main__":
    main()

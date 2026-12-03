"""A tap sprite's MP3 against its OGG (Q-TAPMP3, week 1; studio's tap-level finding, 2026-12-02: the transcode came out
0.45 dB under the sprite on every note). Each note's attack is read as Q-TAP and studio's tapref.py read it: the peak
1024-sample RMS over the note's first 0.35 s, at 48 kHz mono. The MP3 must match the OGG within 0.25 dB on every note."""
from __future__ import annotations

import math
import subprocess

import numpy as np

SR, WIN, HOP, SPAN = 48000, 1024, 96, 0.35
LIMIT_DB = 0.25


def decode(path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def attack(x: np.ndarray, a: float) -> float:
    i0, i1 = int(a * SR), int((a + SPAN) * SR)
    best = 0.0
    for i in range(i0, max(i0 + 1, i1 - WIN), HOP):
        w = x[i:i + WIN]
        if w.size:
            best = max(best, float(np.sqrt(np.mean(w.astype(np.float64) ** 2))))
    return best


def note_db(ogg, mp3, notes) -> list[tuple[str, float]]:
    """[(note id, mp3 attack over ogg attack in dB)] for every note [id, onset s, end s] with a measurable attack."""
    xo, xm = decode(ogg), decode(mp3)
    out = []
    for nid, a, _z in notes:
        ro, rm = attack(xo, a), attack(xm, a)
        if ro > 1e-4 and rm > 0:
            out.append((nid, 20 * math.log10(rm / ro)))
    return out


def median_db(ds: list[tuple[str, float]]) -> float:
    v = sorted(d for _, d in ds)
    return v[len(v) // 2] if v else 0.0


def problems(ogg, mp3, notes, limit=LIMIT_DB) -> list[str]:
    return [f"{nid} {d:+.2f} dB" for nid, d in note_db(ogg, mp3, notes) if abs(d) > limit]

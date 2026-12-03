"""Loudness matching for every sound the course plays (owner review 2026-11-24): EBU R128 integrated loudness of
-23 LUFS, true peak at or below -1 dBTP, reached by plain gain only (no compression, limiting or de-noising).
Raw downloads are never changed; the gain applied to each derived file is recorded in SOURCES.csv."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

LUFS_TARGET, TP_MAX = -23.0, -1.0
TP_HEADROOM = 0.5     # leave half a dB under TP_MAX for the MP3 encoder's overshoot
VERSION = 2          # bump when the matching changes: cached demo renders are redone


def loudness(path: Path):
    """(integrated loudness in LUFS, true peak in dBTP) of an audio file, from ffmpeg's ebur128 filter."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace")   # tags that are not UTF-8 (some Commons uploads) must not crash a measure
    summ = r.stderr[r.stderr.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summ).group(1))
    tp = float(re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", summ, re.S).group(1))
    return i, tp


def gain_for(path: Path):
    """(gain in dB, peak_limited) that brings the file to LUFS_TARGET, or as close as plain gain allows while the true
    peak stays at TP_MAX - TP_HEADROOM."""
    i, tp = loudness(path)
    gain = LUFS_TARGET - i
    limited = tp + gain > TP_MAX - TP_HEADROOM
    if limited:
        gain = TP_MAX - TP_HEADROOM - tp
    return round(gain, 2), limited


def encode_matched(wav: Path, dst: Path, br: str, channels: int | None = None):
    """Encode wav to dst (MP3) with the loudness-matching gain. Returns (gain_db, peak_limited)."""
    gain, limited = gain_for(wav)

    def enc(g):
        args = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af", f"volume={g:.2f}dB"]
        if channels:
            args += ["-ac", str(channels)]
        subprocess.run(args + ["-b:a", br, str(dst)], check=True)

    enc(gain)
    # the MP3 low-pass trims the K-weighted high end (about -0.5 LU at 96k): measure the result and correct once
    i, tp = loudness(dst)
    fix = min(LUFS_TARGET - i, TP_MAX - TP_HEADROOM - tp)
    if abs(fix) > 0.2:
        gain += fix
        limited = limited or fix < LUFS_TARGET - i
        enc(gain)
    return round(gain, 1), limited


def check(files: dict, where: Path):
    """Every listed file (name -> peak_limited) sits within 1 LU of LUFS_TARGET with its true peak at or below TP_MAX,
    or the build fails. A peak-limited file (a click or crackle peak stops plain gain short) fails too: move the
    excerpt's start or end past the click; the owner's rule allows changing only the gain and the start. Where the
    click sits inside music the page needs, the track may declare "loudness_exception" (why) in chapter.json: it is
    printed on every build and reported, never silent."""
    bad, excepted = [], []
    for name, lim in sorted(files.items()):
        i, tp = loudness(where / name)
        if abs(i - LUFS_TARGET) > 1 and isinstance(lim, str) and tp <= TP_MAX:
            excepted.append(f"{name}: {i:.1f} LUFS ({lim})")      # chapter.json track.loudness_exception, reported
        elif abs(i - LUFS_TARGET) > 1:
            bad.append(f"{name}: {i:.1f} LUFS, {tp:.1f} dBTP" + (" (peak-limited: move the excerpt past the click)" if lim else ""))
        elif tp > TP_MAX:
            bad.append(f"{name}: true peak {tp:.1f} dBTP")
    for e in excepted:
        print("loudness EXCEPTION (declared in chapter.json): " + e)
    if bad:
        raise SystemExit("loudness check failed: " + "; ".join(bad))
    print(f"loudness: {len(files) - len(excepted)}/{len(files)} files within 1 LU of {LUFS_TARGET:g} LUFS, true peak <= {TP_MAX:g} dBTP")


def music_onset(path: Path, below_median_db=18.0):
    """Seconds of lead-in (disc surface, silence) before the music starts: the first 50 ms window whose RMS comes within
    below_median_db of the file's median RMS. The player fades in across it (spec audio.first_onset_ms) so the band does not
    burst out of the hiss; the file itself keeps its lead-in."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    w = 400
    n = len(x) // w
    if not n:
        return 0.0
    db = 20 * np.log10(np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(axis=1)) + 1e-9)
    return round(int(np.argmax(db > np.median(db) - below_median_db)) * 0.05, 2)

"""Render the processed recordings listed in scripts/processed.tsv (director 2026-11-27: the owner's static A/B picks ship
as full-length files made with the same method and settings as the excerpt the owner heard).

For each row: decode the original's own file (SOURCES local_path, checked against its sha256) to mono 44.1 kHz float,
exactly as the A/B page's excerpts were decoded (ffmpeg -ac 1 -ar 44100), apply the method's steps in order, and write
assets/processed/<id>.flac (24-bit). The original stays untouched in assets/raw. No loudness change here: the build
brings the cut excerpt to the chapter level by plain gain, as it does for every recording.

Steps (the method grammar, documented in processed.tsv):
  lowpass fc=<Hz> order=<n> zerophase   scipy butter(order, fc, low) as sos, sosfiltfilt
  peak f0=<Hz> gain=<dB> q=<Q>           RBJ peaking biquad, lfilter (causal), as the A/B page's version C
  moliner weights=v0.0 mix=<m>           scripts/moliner-denoise.py in work/dhr/.venv (TensorFlow); O + m x (denoised - O)

Usage (from course/): .venv/bin/python scripts/process-audio.py [id ...]   (every row by default; --force re-renders)
"""
import csv
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import scipy.signal as ss
import soundfile as sf

COURSE = Path(__file__).resolve().parent.parent
SR = 44100
LIST = COURSE / "scripts" / "processed.tsv"
OUTD = COURSE / "assets" / "processed"
DHR = COURSE / "work" / "dhr"

STEP = {
    "lowpass": re.compile(r"^lowpass fc=(?P<fc>\d+(?:\.\d+)?) order=(?P<order>\d+) zerophase$"),
    "peak": re.compile(r"^peak f0=(?P<f0>\d+(?:\.\d+)?) gain=(?P<gain>[+-]?\d+(?:\.\d+)?) q=(?P<q>\d+(?:\.\d+)?)$"),
    "moliner": re.compile(r"^moliner weights=(?P<weights>v0\.0) mix=(?P<mix>0(?:\.\d+)?|1(?:\.0+)?)$"),
}


def rows():
    out = []
    for line in LIST.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        pid, of, method, title, pick = line.split("\t")
        out.append({"id": pid, "of": of, "method": method, "title": title, "pick": pick})
    return out


def parse(method):
    """[(name, {param: value})] or SystemExit naming the step that does not fit the grammar."""
    steps = []
    for s in method.split("; "):
        name = s.split(" ", 1)[0]
        m = STEP.get(name) and STEP[name].match(s)
        if not m:
            raise SystemExit(f"method step not in the grammar (every parameter named): {s!r}")
        steps.append((name, m.groupdict()))
    return steps


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def peaking(x, f0, gain_db, q):
    A = 10 ** (gain_db / 40)
    w = 2 * np.pi * f0 / SR
    al = np.sin(w) / (2 * q)
    b = np.array([1 + al * A, -2 * np.cos(w), 1 - al * A])
    a = np.array([1 + al / A, -2 * np.cos(w), 1 - al / A])
    return ss.lfilter(b / a[0], a / a[0], x)


def moliner(x, tmp):
    i, d, r = tmp / "in.wav", tmp / "den.wav", tmp / "res.wav"
    sf.write(i, x, SR, subtype="FLOAT")
    threads = os.environ.get("DHR_THREADS", "4")
    subprocess.run([str(DHR / ".venv" / "bin" / "python"), str(COURSE / "scripts" / "moliner-denoise.py"), str(i), str(d), str(r)],
                   check=True, env={"TF_USE_LEGACY_KERAS": "1", "PATH": "/usr/bin:/bin", "TF_CPP_MIN_LOG_LEVEL": "2",
                                    "DHR_WEIGHTS": str(DHR / "trained_model" / "checkpoint"), "OMP_NUM_THREADS": threads,
                                    "TF_NUM_INTRAOP_THREADS": threads, "TF_NUM_INTEROP_THREADS": "1",
                                    "TMPDIR": os.environ.get("TMPDIR", str(tmp))})
    dn, _ = sf.read(d)
    return dn[:len(x)]


def render(row, src, force=False):
    dst = OUTD / f"{row['id']}.flac"
    if dst.exists() and not force:
        print(f"kept {dst.relative_to(COURSE)} (exists; --force re-renders)")
        return
    orig = src.get(row["of"])
    if orig is None:
        raise SystemExit(f"{row['id']}: original {row['of']} is not in SOURCES.csv")
    raw = COURSE / orig["local_path"]
    if sha256(raw) != orig["sha256"]:
        raise SystemExit(f"{row['id']}: {raw} does not match its SOURCES sha256")
    steps = parse(row["method"])
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as t:
        t = Path(t)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le",
                        str(t / "o.wav")], check=True)
        o, _ = sf.read(t / "o.wav")
        x = o.copy()
        for name, p in steps:
            if name == "lowpass":
                x = ss.sosfiltfilt(ss.butter(int(p["order"]), float(p["fc"]), btype="low", fs=SR, output="sos"), x)
            elif name == "peak":
                x = peaking(x, float(p["f0"]), float(p["gain"]), float(p["q"]))
            elif name == "moliner":
                m = float(p["mix"])
                x = x + m * (moliner(x, t) - x)
        peak = float(np.max(np.abs(x)))
        if peak > 1.0:   # FLAC is fixed point: scale down rather than clip (the build sets the level by plain gain anyway)
            x = x / peak * 0.999
        OUTD.mkdir(parents=True, exist_ok=True)
        sf.write(dst, x, SR, subtype="PCM_24")
    print(f"wrote {dst.relative_to(COURSE)}: {len(x) / SR:.1f} s, {row['method']}" + (f" (scaled from peak {peak:.3f})" if peak > 1 else ""))


def main(argv):
    force = "--force" in argv
    only = [a for a in argv if not a.startswith("--")]
    src = {r["id"]: r for r in csv.DictReader(open(COURSE / "assets" / "SOURCES.csv", newline="", encoding="utf-8"))}
    todo = [r for r in rows() if not only or r["id"] in only]
    for r in todo:
        parse(r["method"])   # every row fits the grammar before anything renders
    for r in todo:
        render(r, src, force)


if __name__ == "__main__":
    main(sys.argv[1:])

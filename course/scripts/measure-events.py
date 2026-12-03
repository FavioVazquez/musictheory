"""Measured-event records (director, 2026-11-26): a second source for the times a quiz about form taps, bound to the
audio file by its sha256, so a check fails when the audio changes and the times don't.

For a guided recording, measures on the source file itself (the MEASURE.md method: librosa onset_detect, hop 128, in a
4 s window around each time;
total level in 0.25 s windows) the onset nearest each section start, cue and quiz target, and the level step across it
(mean of 1 s after minus 1 s before, dB), and writes content/<slug>/measured/<track>.json:
  {"source": id, "file": path, "sha256": ..., "start": s, "method": ..., "measured": "YYYY-MM-DD",
   "events": [{"t": onset time (track clock), "near": the chapter time it was taken for, "step_db": ...}, ...]}
An event whose nearest onset is more than 0.3 s from the chapter time is recorded with "t": null (not confirmed).
`--events FILE.json` takes the event times from an independent measurement instead (e.g. a re-time's measured map),
and records only their onsets and steps.

    .venv/bin/python -I scripts/measure-events.py SLUG TRACK [--events FILE.json]
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np  # noqa: E402

COURSE = Path(__file__).resolve().parents[1]
SR = 22050


def decode(p, t0, t1):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.3f}"] + (["-to", f"{t1:.3f}"] if t1 else []) + \
          ["-i", str(p), "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)


def main():
    a = sys.argv[1:]
    ext = None
    if "--events" in a:
        i = a.index("--events"); ext = json.loads(Path(a[i + 1]).read_text()); del a[i:i + 2]
    slug, tid = a
    cj = json.loads((COURSE / "content" / slug / "chapter.json").read_text())
    t = next(x for x in cj["tracks"] if x["id"] == tid)
    if t.get("render"):
        sys.exit(f"{tid} is a render: its times come from the render's notes.json, not a measurement")
    srcs = {r["id"]: r for r in csv.DictReader(open(COURSE / "assets" / "SOURCES.csv", newline="", encoding="utf-8"))}
    raw = COURSE / srcs[t["source"]]["local_path"]
    sha = hashlib.sha256(raw.read_bytes()).hexdigest()
    start, end = t.get("start", 0.0) or 0.0, t.get("end")
    import librosa
    x = decode(raw, start, end)
    n = int(0.25 * SR)
    lvl = 10 * np.log10(np.convolve(x ** 2, np.ones(n) / n, mode="same") + 1e-12)

    def step(tt):
        i = int(tt * SR)
        return round(float(lvl[i:i + SR].mean() - lvl[max(0, i - SR):i].mean()), 1) if 0 < i < len(lvl) else None

    if ext is not None:
        wanted = sorted(set(float(v) for v in ext))
        how = "independent event times given (--events), each placed on its nearest onset"
    else:
        wanted = sorted({s["t0"] for s in t["sections"]} | {c["t"] for c in t["cues"]} |
                        {q / 1000 for q in (t.get("quiz") or {}).get("targets", [])})
        how = "nearest onset to each section start, cue and quiz target of chapter.json"
    events = []
    for w in wanted:   # onsets picked in a 4 s window around each time, so a soft passage is judged on its own level
        a0 = max(0.0, w - 2.0)
        seg = x[int(a0 * SR):int((w + 2.0) * SR)]
        on = librosa.onset.onset_detect(y=seg, sr=SR, hop_length=128, units="time") + a0 if len(seg) > SR // 2 else np.array([])
        k = int(np.argmin(np.abs(on - w))) if len(on) else None
        tt = float(on[k]) if k is not None and abs(on[k] - w) <= 0.3 else None
        events.append({"t": round(tt, 3) if tt is not None else None, "near": w, "step_db": step(tt if tt is not None else w)})
    rec = {"source": t["source"], "file": str(raw.relative_to(COURSE)), "sha256": sha, "start": start,
           "method": f"librosa {librosa.__version__} onset_detect (sr {SR}, hop 128) on the source file, in a 4 s window around each time; level step = mean "
                     f"0.25 s-window level over 1 s after minus 1 s before (dB); {how}",
           "measured": date.today().isoformat(), "events": events}
    outp = COURSE / "content" / slug / "measured" / f"{tid}.json"
    outp.parent.mkdir(exist_ok=True)
    outp.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    conf = sum(1 for e in events if e["t"] is not None)
    print(f"{slug}/{tid}: {conf}/{len(events)} events on an onset; sha256 {sha[:12]}; wrote {outp.relative_to(COURSE)}")


if __name__ == "__main__":
    main()

"""Concept demos for the pilot chapter: the same short tune played straight and syncopated ("ragged"), and the same
phrase in even and in swung eighths. Written for the course; piano from MuseScore_General.sf2 via FluidSynth.

    uv run --project course python -m course.demos --sf PATH/MuseScore_General.sf2 --out course/work/demos
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import numpy as np

from .band import encode, render, write_midi

TEMPO = 100   # quarter notes per minute, a ragtime "not fast" march tempo; 2/4 bars of two quarters


def oompah(bars, chords):
    """Left hand of a rag: bass note on each beat's first half, chord on the second half (2/4, eighth-note pulse)."""
    out = []
    for bar in range(bars):
        root, chord = chords[bar % len(chords)]
        b0 = bar * 2
        out += [(b0, .45, root, 78), (b0 + 1, .45, root + 7 if root + 7 < 52 else root - 5, 74)]
        out += [(b0 + .5, .4, n, 62) for n in chord] + [(b0 + 1.5, .4, n, 62) for n in chord]
    return out


CHORDS_C = [(36, [52, 55, 60]), (36, [52, 55, 60]), (43, [53, 55, 59]), (36, [52, 55, 60])]

# Melody in sixteenths (beat = quarter). Straight: every note on an eighth-note grid point.
STRAIGHT = [(0, .5, 72), (.5, .5, 76), (1, .5, 79), (1.5, .5, 76),
            (2, .5, 72), (2.5, .5, 76), (3, 1, 79),
            (4, .5, 77), (4.5, .5, 74), (5, .5, 71), (5.5, .5, 74),
            (6, 2, 72)]
# Ragged: the same pitches, but the melody pushes ahead of the beat: short-long-short (sixteenth, eighth, sixteenth)
# figures and ties across the beat, the classic ragtime syncopation.
RAGGED = [(0, .25, 72), (.25, .5, 76), (.75, .75, 79), (1.5, .5, 76),
          (2, .25, 72), (2.25, .5, 76), (2.75, 1.25, 79),
          (4, .25, 77), (4.25, .5, 74), (4.75, .75, 71), (5.5, .5, 74),
          (6, 2, 72)]


def swing_phrase(swung):
    """A two-bar phrase of running eighths in 4/4 (beat = quarter); swung = long-short (about 2:1)."""
    pitches = [67, 69, 70, 72, 74, 72, 70, 69, 67, 65, 67, 70, 74, 72, 70, 67]
    out = []
    for i, n in enumerate(pitches[:15]):
        beat, off = divmod(i, 2)
        t = beat + (0 if off == 0 else (2 / 3 if swung else .5))
        d = (2 / 3 if off == 0 else 1 / 3) if swung else .5
        out.append((t, d * .95, n, 88 if off == 0 else 72))
    out.append((7.5, 1, 67, 86))
    bass = []
    for beat in range(8):   # walking quarter-note bass and a soft hi-hat-like piano chord on 2 and 4
        bass.append((beat, .9, [43, 45, 46, 48, 50, 48, 46, 45][beat], 76))
        if beat % 2 == 1:
            bass += [(beat, .3, n, 54) for n in (58, 62, 65)]
    return out, bass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sf", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "mid").mkdir(parents=True, exist_ok=True)
    meta = {}
    lh = oompah(4, CHORDS_C)
    clips = {
        "straight": ([(b, d, n, 90) for b, d, n in STRAIGHT], lh, TEMPO, 8),
        "ragged": ([(b, d, n, 90) for b, d, n in RAGGED], lh, TEMPO, 8),
        "even": (*swing_phrase(False), 132, 8.5),
        "swung": (*swing_phrase(True), 132, 8.5),
    }
    for name, (melody, acc, tempo, beats) in clips.items():
        notes = melody + acc
        mid = out / "mid" / f"{name}.mid"
        write_midi(mid, notes, 0, tempo=tempo, end_beats=beats + 1)
        secs = (beats + 1) * 60 / tempo + .8
        x, sr = render(mid, out / "mid" / f"{name}.wav", a.sf, secs)
        x = x * (0.8 / max(1e-9, np.abs(x).max()))
        encode(x, sr, out / f"demo-{name}.mp3")
        mel = [(round(b, 4), round(d, 4), n) for b, d, n, *_ in melody]
        meta[name] = {"file": f"demo-{name}.mp3", "tempo": tempo, "beats": beats, "seconds": round(secs, 3),
                      "melody": sorted(mel)}
    (out / "demos.json").write_text(json.dumps(meta, indent=1))
    print("demos:", ", ".join(meta))


def render_chapter(chapter: str, sf2: str, out: Path) -> dict:
    """Render a chapter's demos (chapter.json "demos", content/SCHEMA.md) into out/: demo-<name>.mp3 and demos.json.
    Skips the render when demos.json already holds the same notes (a hash of the demo data)."""
    import hashlib
    course = Path(__file__).resolve().parents[2]
    # the page's content folder: COURSE_CONTENT (relative to course/) for a Reading music lesson (H1), else content/
    base = course / os.environ["COURSE_CONTENT"] if os.environ.get("COURSE_CONTENT") else course / "content"
    data = json.loads((base / chapter / "chapter.json").read_text())
    variants = [v for d in data.get("demos", []) for v in d.get("pair", [])]
    from .loud import VERSION as LOUD_VERSION
    key = hashlib.sha256(json.dumps([variants, LOUD_VERSION, "meta-accomp"], sort_keys=True).encode()).hexdigest()[:16]   # re-render on a loudness change
    meta_p = out / "demos.json"
    if meta_p.exists():
        old = json.loads(meta_p.read_text())
        if old.get("_key") == key and all((out / m["file"]).exists() for k, m in old.items() if k != "_key"):
            return _with_velocity(old, variants)
    (out / "mid").mkdir(parents=True, exist_ok=True)
    meta = {"_key": key}
    for v in variants:
        name, tempo, beats = v["name"], v["tempo"], v["beats"]
        vel = lambda n: (n[0], n[1], n[2], n[3] if len(n) > 3 else 80)
        melody = [vel(n) for n in v["melody"]]
        notes = melody + [vel(n) for n in v.get("accomp", [])]
        mid = out / "mid" / f"{name}.mid"
        write_midi(mid, notes, v.get("program", 0), drums=v.get("program") == "drums", tempo=tempo, end_beats=beats + 1)
        secs = (beats + 1) * 60 / tempo + .8
        x, sr = render(mid, out / "mid" / f"{name}.wav", sf2, secs)
        x = x * (0.8 / max(1e-9, np.abs(x).max()))           # headroom for the PCM write; loudness set in encode
        gain, limited = encode(x, sr, out / f"demo-{name}.mp3", matched=True)
        meta[name] = {"file": f"demo-{name}.mp3", "tempo": tempo, "beats": beats, "seconds": round(secs, 3),
                      "gain_db": gain, "peak_limited": limited, "beat_group": v.get("beat_group", 4), "label": v.get("label", name),
                      "melody": sorted((round(b, 4), round(d, 4), n) for b, d, n, *_ in melody),
                      "accomp": sorted((round(b, 4), round(d, 4), n) for b, d, n, *_ in (vel(x) for x in v.get("accomp", [])))}
    meta_p.write_text(json.dumps(meta, indent=1))
    meta = _with_velocity(meta, variants)
    return meta


if __name__ == "__main__":
    main()


def _with_velocity(meta, variants):
    """The page's demo drawing shows loudness (QA C15: a demo that changes only loudness drew the same figure twice), so
    each note carries its velocity: [beat, length, pitch, velocity], from chapter.json (the audio is unchanged)."""
    vel = lambda n: (round(n[0], 4), round(n[1], 4), n[2], n[3] if len(n) > 3 else 80)
    for v in variants:
        m = meta.get(v["name"])
        if isinstance(m, dict):
            m["melody"] = sorted(vel(n) for n in v["melody"])
            m["accomp"] = sorted(vel(n) for n in v.get("accomp", []))
            if v.get("show_accents"):      # content/SCHEMA.md: a contour or A/B figure draws this variant's loud notes taller
                m["show_accents"] = True
            if v.get("envelope") == "struck":   # SCHEMA: a struck sound that dies away (celesta); drawn as tapering bars (QA C15:
                m["envelope"] = "struck"         # a demo that changes only the instrument drew the same figure twice)
    return meta

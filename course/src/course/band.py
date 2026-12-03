"""Instrument-explorer stems: one twelve-bar blues in B-flat, written for the course, played by each instrument of the
early jazz band in the role it took around 1917, plus a range sweep per pitched instrument.

Every stem has the same length and starts at 0, so the page can start them together and mix them (solo, mute, the
front line, the rhythm section, the full band). Sounds: General MIDI presets of MuseScore_General.sf2 rendered with
FluidSynth (the studio's synth path). The tune is a generic blues written here, not a copy of any recording.

    uv run --project course python -m course.band --sf PATH/MuseScore_General.sf2 --out course/work/band
"""
from __future__ import annotations

import argparse
import json
import shutil
import struct
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

TEMPO = 168            # quarter notes per minute: a brisk two-beat one-step
TPQ = 480              # MIDI ticks per quarter
BARS = 12
END_BEATS = BARS * 4 + 3   # final chord rings for three beats

# Chords of the twelve-bar blues, one per bar (B-flat): I I I I  IV IV I I  V IV I V, ending on I.
CHORDS = ["Bb7"] * 4 + ["Eb7"] * 2 + ["Bb7"] * 2 + ["F7", "Eb7", "Bb7", "F7"]
TONES = {"Bb7": [46, 50, 53, 56], "Eb7": [51, 55, 58, 49], "F7": [53, 57, 48, 51]}   # root, 3rd, 5th, 7th (pitch class anchors)


def pcs(ch):
    return [t % 12 for t in TONES[ch]]


def near(pc, lo, hi):
    """All MIDI notes with pitch class pc in [lo, hi]."""
    return [n for n in range(lo, hi + 1) if n % 12 == pc]


# ---- the parts: lists of (beat, beats, midi, velocity); a 5th field "slide" bends up into the note from below ----

def cornet():
    # The lead: a plain blues melody with a blue third (D-flat bending to D) and answers left open for the others.
    m = [
        (0, 1, 70, 96), (1, .5, 68, 88), (1.5, 1.5, 65, 92), (3, 1, 62, 88),
        (4, 1, 61, 90), (5, .5, 62, 92), (5.5, 2.5, 58, 94),
        (8, 1, 65, 88), (9, 1, 67, 90), (10, 2, 70, 96),
        (16, 1, 70, 96), (17, .5, 67, 88), (17.5, 1.5, 63, 92), (19, 1, 61, 88),
        (20, 1, 60, 88), (21, .5, 61, 90), (21.5, 2.5, 63, 94),
        (24, 1, 62, 90), (25, .5, 61, 88), (25.5, 1.5, 58, 92), (27, 1, 65, 90),
        (28, 2.5, 70, 96),
        (32, 1, 72, 98), (33, .5, 70, 90), (33.5, 1.5, 69, 92), (35, 1, 65, 88),
        (36, 1, 67, 92), (37, .5, 65, 88), (37.5, 1.5, 63, 90), (39, 1, 61, 88),
        (40, 1, 62, 90), (41, 1, 65, 92), (42, 2, 70, 98),
        (44, .5, 69, 90), (44.5, .5, 70, 90), (45, 1, 72, 96), (46, 1.5, 65, 90),
        (48, 3, 70, 100),
    ]
    return m


def voice():
    # The same melody sung an octave down (alto), legato, with the blue note held a little longer.
    return [(b, d * 1.05, n - 12 if n > 66 else n, v - 6) for b, d, n, v in cornet()]


def clarinet():
    # Obbligato: long high notes under the cornet's phrases, running arpeggios in the gaps (bars 3-4, 7-8, 11-12).
    out = []
    busy = {0, 1, 4, 5, 8, 9}
    for bar, ch in enumerate(CHORDS):
        b0 = bar * 4
        tones = sorted(n for pc in pcs(ch) for n in near(pc, 70, 89))
        if bar in busy:
            third, seventh = near(pcs(ch)[1], 74, 86)[0], near(pcs(ch)[3], 74, 86)[0]
            out += [(b0, 2, third, 74), (b0 + 2, 2, seventh, 72)]
        else:
            run = tones[:8] if bar % 2 == 0 else list(reversed(tones[-8:]))
            for i, n in enumerate(run[:8]):
                out.append((b0 + i * .5, .5, n, 84 + (6 if i % 2 == 0 else 0)))
    out.append((48, 3, 82, 92))
    return out


def trombone():
    # Tailgate trombone: chord tones in the middle-low register, with slides (smears) up into the answers.
    out = []
    for bar, ch in enumerate(CHORDS):
        b0 = bar * 4
        root, third, fifth, sev = (near(pc, 43, 62)[0] for pc in pcs(ch))
        if bar in (2, 6, 10):
            out += [(b0, 1.5, fifth, 92, 5), (b0 + 2, 2, root + 12 if root < 50 else root, 96, 7)]
        elif bar in (3, 7, 11):
            out += [(b0, 1, sev, 88), (b0 + 1, 1, fifth, 86), (b0 + 2, 1, third, 86), (b0 + 3, 1, root, 88)]
        else:
            out += [(b0, 2, third, 82), (b0 + 2, 2, root, 80)]
    out.append((48, 3, 46, 96, 7))
    return out


def banjo():
    # Four even strums to the bar, chord voiced in the middle register, a hair of strum spread.
    out = []
    for bar, ch in enumerate(CHORDS):
        voicing = sorted(near(pcs(ch)[0], 55, 66)[:1] + near(pcs(ch)[1], 57, 69)[:1] + near(pcs(ch)[2], 60, 72)[:1] + near(pcs(ch)[3], 62, 74)[:1])
        for beat in range(4):
            acc = 92 if beat in (1, 3) else 80
            for k, n in enumerate(voicing):
                out.append((bar * 4 + beat + k * 0.02, .45, n, acc - k * 2))
    out += [(48 + k * .02, 2.5, n, 90) for k, n in enumerate([58, 62, 65, 68])]
    return out


def tuba():
    # Two-beat bass: root on beat 1, fifth on beat 3.
    out = []
    for bar, ch in enumerate(CHORDS):
        root = near(pcs(ch)[0], 34, 45)[0]
        fifth = near(pcs(ch)[2], 36, 47)[0]
        out += [(bar * 4, 1.6, root, 100), (bar * 4 + 2, 1.6, fifth, 94)]
    out.append((48, 2.5, 34, 104))
    return out


def piano():
    # Stride-style left hand (bass on 1 and 3, chord on 2 and 4) and right-hand chords on the off-beats.
    out = []
    for bar, ch in enumerate(CHORDS):
        b0 = bar * 4
        root = near(pcs(ch)[0], 34, 45)[0]
        fifth = near(pcs(ch)[2], 38, 50)[0]
        mid = sorted(near(pcs(ch)[1], 52, 63)[:1] + near(pcs(ch)[2], 53, 64)[:1] + near(pcs(ch)[3], 55, 66)[:1])
        high = sorted(near(pcs(ch)[0], 65, 76)[:1] + near(pcs(ch)[1], 66, 77)[:1] + near(pcs(ch)[3], 67, 79)[:1])
        out += [(b0, .9, root, 92), (b0, .9, root + 12, 80), (b0 + 2, .9, fifth, 88)]
        for b in (1, 3):
            out += [(b0 + b, .7, n, 76) for n in mid]
        for b in (1.5, 3.5):
            out += [(b0 + b, .4, n, 70) for n in high]
    out += [(48, 3, n, 90) for n in (34, 46, 58, 62, 65, 68, 70)]
    return out


def drums():
    # Trap drummer c.1917: bass drum on 1 and 3, wood block on 2 and 4 with pickups, a choke cymbal to end phrases.
    BD, SN, WB_HI, WB_LO, COW, CR = 36, 38, 76, 77, 56, 49
    out = []
    for bar in range(BARS):
        b0 = bar * 4
        out += [(b0, .5, BD, 100), (b0 + 2, .5, BD, 96)]
        out += [(b0 + 1, .5, WB_HI, 92), (b0 + 3, .5, WB_HI, 92), (b0 + 3.5, .25, WB_LO, 70)]
        if bar in (3, 7):
            out += [(b0 + 2 + i * .25, .25, SN, 58 + i * 6) for i in range(8)]
        if bar == 11:
            out += [(b0 + 3, .5, COW, 96)]
    out += [(48, 2, BD, 110), (48, 2, CR, 104)]
    return out


PARTS = {
    "cornet":   dict(program=56, part=cornet,   gain=1.00, label="Cornet", gm="Trumpet (GM 57)"),
    "clarinet": dict(program=71, part=clarinet, gain=1.13, label="Clarinet", gm="Clarinet (GM 72)"),
    "trombone": dict(program=57, part=trombone, gain=0.52, label="Trombone", gm="Trombone (GM 58)"),
    "banjo":    dict(program=105, part=banjo,   gain=0.46, label="Banjo", gm="Banjo (GM 106)"),
    "tuba":     dict(program=58, part=tuba,     gain=0.62, label="Tuba", gm="Tuba (GM 59)"),
    "drums":    dict(program=0, part=drums,     gain=0.72, label="Drums", gm="Standard drum kit (GM channel 10)", drums=True),
    "piano":    dict(program=0, part=piano,     gain=0.80, label="Piano", gm="Acoustic Grand Piano (GM 1)"),
    "voice":    dict(program=53, part=voice,    gain=1.10, label="Voice", gm="Voice Oohs (GM 54)"),
}

# Gains balance the stems by RMS (cornet as reference, rhythm section a step behind), measured 2026-11-24.
# Range sweeps (sounding pitch): an arpeggio up the instrument's usual range and back, B-flat major chord tones.
RANGES = {
    "cornet": (52, 82), "clarinet": (50, 94), "trombone": (40, 77), "banjo": (50, 84),
    "tuba": (26, 65), "piano": (21, 108), "voice": (40, 84),
}


def sweep(lo, hi):
    tones = [n for n in range(lo, hi + 1) if n % 12 in (10, 2, 5)]
    step = min(.25, 6.0 / max(1, 2 * len(tones)))
    seq = tones + tones[-2::-1]
    out = [(i * step, step * 1.1, n, 88) for i, n in enumerate(seq)]
    out.append((len(seq) * step, 1.5, tones[0], 92))
    return out, len(seq) * step + 2.0


# ---- minimal MIDI writer (format 0, one channel) ----

def _vlq(n):
    b = [n & 0x7F]
    n >>= 7
    while n:
        b.insert(0, (n & 0x7F) | 0x80)
        n >>= 7
    return bytes(b)


def write_midi(path, notes, program, drums=False, tempo=TEMPO, end_beats=None, swing=0.0):
    ch = 9 if drums else 0
    ev = []   # (tick, order, bytes)
    us = int(60_000_000 / tempo)
    ev.append((0, 0, b"\xff\x51\x03" + us.to_bytes(3, "big")))
    if not drums:
        ev.append((0, 1, bytes([0xC0 | ch, program])))
        # pitch-bend range 12 semitones (RPN 0), for trombone smears
        for cc, val in ((101, 0), (100, 0), (6, 12), (38, 0)):
            ev.append((0, 2, bytes([0xB0 | ch, cc, val])))
    ev.append((0, 2, bytes([0xB0 | ch, 91, 30])))   # a little reverb send
    for nt in notes:
        beat, dur, n, vel = nt[:4]
        slide = nt[4] if len(nt) > 4 else 0
        if swing and (beat * 2) % 2 == 1:           # off-beat eighths lean late
            beat += swing
        t0 = int(round(beat * TPQ))
        t1 = max(t0 + 10, int(round((beat + dur) * TPQ)) - 8)
        if slide:
            steps = 12
            span = int(TPQ * 0.35)
            for i in range(steps + 1):
                semis = -slide * (1 - i / steps)
                val = int(8192 + semis / 12 * 8191)
                val = max(0, min(16383, val))
                ev.append((t0 + span * i // steps, 3, bytes([0xE0 | ch, val & 0x7F, val >> 7])))
        ev.append((t0, 4, bytes([0x90 | ch, n, vel])))
        ev.append((t1, 1, bytes([0x80 | ch, n, 0])))
        if slide:
            ev.append((t1, 0, bytes([0xE0 | ch, 0, 64])))
    end_tick = int((end_beats if end_beats is not None else max(b + d for b, d, *_ in notes)) * TPQ)
    ev.append((end_tick, 9, b"\xff\x2f\x00"))
    ev.sort(key=lambda e: (e[0], e[1]))
    trk = bytearray()
    last = 0
    for t, _, data in ev:
        trk += _vlq(t - last) + data
        last = t
    with open(path, "wb") as f:
        f.write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, TPQ))
        f.write(b"MTrk" + struct.pack(">I", len(trk)) + trk)


def render(mid, wav, sf2, seconds):
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", "44100", "-F", str(wav), str(sf2), str(mid)],
                   check=True, capture_output=True)
    x, sr = sf.read(wav, always_2d=True)
    n = int(seconds * sr)
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    return x, sr


def encode(x, sr, out_mp3, matched=False):
    """Stereo 128k MP3. matched=True brings it to the course loudness (loud.py) by plain gain; returns (gain_db, limited)."""
    tmp = out_mp3.with_suffix(".tmp.wav")
    sf.write(tmp, x, sr, subtype="PCM_16")
    r = None
    if matched:
        from .loud import encode_matched
        r = encode_matched(tmp, out_mp3, "128k", channels=2)
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-ac", "2", "-b:a", "128k", str(out_mp3)], check=True)
    tmp.unlink()
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sf", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "mid").mkdir(parents=True, exist_ok=True)
    if not shutil.which("fluidsynth"):
        raise SystemExit("fluidsynth not on PATH")
    seconds = END_BEATS * 60 / TEMPO + 1.0
    stems = {}
    for name, p in PARTS.items():
        mid = out / "mid" / f"{name}.mid"
        write_midi(mid, p["part"](), p["program"], p.get("drums", False), end_beats=END_BEATS, swing=0.08)
        x, sr = render(mid, out / "mid" / f"{name}.wav", a.sf, seconds)
        stems[name] = x * p["gain"]
    mix = sum(stems.values())
    norm = 0.89 / max(1e-9, np.abs(mix).max())       # one factor for all stems keeps the balance of the mix
    meta = {"tempo": TEMPO, "bars": BARS, "seconds": round(seconds, 3), "chords": CHORDS,
            "bar_seconds": round(4 * 60 / TEMPO, 4), "stems": {}, "ranges": {}}
    for name, x in stems.items():
        encode(x * norm, sr, out / f"band-{name}.mp3")
        meta["stems"][name] = {"file": f"band-{name}.mp3", "gm": PARTS[name]["gm"]}
    for name, (lo, hi) in RANGES.items():
        notes, secs = sweep(lo, hi)
        mid = out / "mid" / f"range-{name}.mid"
        write_midi(mid, notes, PARTS[name]["program"], end_beats=secs * TEMPO / 60, tempo=60)
        x, sr = render(mid, out / "mid" / f"range-{name}.wav", a.sf, secs)
        x = x * (0.8 / max(1e-9, np.abs(x).max()))
        encode(x, sr, out / f"range-{name}.mp3")
        meta["ranges"][name] = {"file": f"range-{name}.mp3", "low": lo, "high": hi}
    # the same notes in ms (swing as rendered), for the studio InstrumentExplorer's demo / ensemble_demo
    spb = 60_000 / TEMPO
    meta["parts"] = {}
    for name, p in PARTS.items():
        rows = []
        for nt in p["part"]():
            beat, dur, n = nt[0], nt[1], nt[2]
            if (beat * 2) % 2 == 1:
                beat += 0.08
            rows.append([round(beat * spb), round((beat + dur) * spb), n])
        meta["parts"][name] = sorted(rows)
    (out / "band.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps({k: v for k, v in meta.items() if k != "stems"}, indent=None)[:400])


if __name__ == "__main__":
    main()

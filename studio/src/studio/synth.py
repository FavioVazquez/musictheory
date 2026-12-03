"""Synthesize audio from the engraved note timeline with a SoundFont (tinysoundfont), add a little room, encode.

The synth is driven by the same [id, on_ms, off_ms, pitch, staff] list the page highlights, so sound and score
cannot drift. Sample-accurate event loop adapted from showtime (github.com/FavioVazquez/showtime, MIT) skills/showtime/lib/st/audio/compose.py
(render_sf); SoundFont search order follows find_soundfont() there.
"""

from __future__ import annotations

import os
import random
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

SR = 44100
ROOT = Path(__file__).resolve().parents[2]  # studio/
SOUNDFONT_DIRS = [ROOT / "soundfonts"]
PREFERRED = ("GeneralUser", "FluidR3")

# General MIDI programs we use by name (0-based)
GM = {
    "piano": 0, "bright piano": 1, "harpsichord": 6, "celesta": 8, "music box": 10,
    "church organ": 19, "reed organ": 20, "accordion": 21, "harmonica": 22,
    "nylon guitar": 24, "steel guitar": 25, "acoustic bass": 32,
    "violin": 40, "viola": 41, "cello": 42, "contrabass": 43, "tremolo strings": 44, "pizzicato": 45, "harp": 46,
    "timpani": 47, "strings": 48, "slow strings": 49, "choir": 52, "voice": 53,
    "trumpet": 56, "trombone": 57, "tuba": 58, "horn": 60, "brass": 61,
    "soprano sax": 64, "alto sax": 65, "oboe": 68, "english horn": 69, "bassoon": 70, "clarinet": 71,
    "piccolo": 72, "flute": 73, "recorder": 74, "pan flute": 75, "whistle": 78, "fiddle": 110, "bagpipe": 109,
}
GM_NAMES = {v: k for k, v in GM.items()}
ALIASES = {"organ": 19, "grand piano": 0, "guitar": 24, "voices": 52, "choir aahs": 52, "voice oohs": 53, "oohs": 53,
           "string ensemble": 48, "french horn": 60, "double bass": 43}

# keyword in a staff label -> GM program
LABEL_HINTS = [
    (("pianoforte", "piano", "klavier", "pf."), 0),
    (("organ", "orgel", "organo"), 19),
    (("harpsichord", "cembalo", "clavecin", "continuo", "b.c.", "basso continuo"), 6),
    (("violoncello", "cello", "vc."), 42),
    (("contrabass", "double bass", "kontrabass"), 43),
    (("viola", "vla", "va."), 41),
    (("violin", "violino", "vn", "vl."), 40),
    (("flute", "flauto", "fl."), 73),
    (("oboe",), 68),
    (("clarinet", "clarinetto"), 71),
    (("bassoon", "fagott"), 70),
    (("horn", "corno"), 60),
    (("trumpet", "tromba", "cornet"), 56),
    (("trombone",), 57),
    (("tuba",), 58),
    (("harp", "arpa"), 46),
    (("guitar",), 24),
    (("soprano", "alto", "tenor", "bass", "canto", "quinto", "voice", "voce", "singstimme", "cantus",
      "altus", "bassus", "s.", "a.", "t.", "b.", "chorus", "choir"), 52),
]


def find_soundfont(name: str | None = None) -> Path:
    env = name or os.environ.get("STUDIO_SOUNDFONT")
    if env:
        p = Path(env).expanduser()
        if p.is_file():
            return p
        for d in SOUNDFONT_DIRS:
            for f in sorted(d.glob("*.sf[23]")):
                if env.lower() in f.name.lower():
                    return f
        raise FileNotFoundError(f"SoundFont {env!r} not found")
    fonts = [f for d in SOUNDFONT_DIRS if d.is_dir() for f in sorted(d.glob("*.sf[23]"))]
    for pref in PREFERRED:
        for f in fonts:
            if f.name.startswith(pref):
                return f
    if fonts:
        return fonts[0]
    raise FileNotFoundError("no SoundFont found: run `bash studio/scripts/fetch-soundfont.sh` (sandbox off)")


def program_for(label: str, default: int = 0) -> int:
    low = (label or "").lower()
    for keys, prog in LABEL_HINTS:
        if any(k in low for k in keys):
            return prog
    return default


def resolve_program(x) -> int:
    if isinstance(x, int):
        return x
    s = str(x).strip().lower()
    if s.isdigit():
        return int(s)
    if s in GM:
        return GM[s]
    if s in ALIASES:
        return ALIASES[s]
    raise ValueError(f"unknown instrument {x!r}; use a GM program number or one of: {', '.join(sorted(GM))}")


def _velocities(notes, staves_programs, seed: int = 7):
    """Gentle, deterministic shaping: top staff sings a little louder, a touch of human variance."""
    rnd = random.Random(seed)
    top = min((n[4] for n in notes), default=1)
    out = []
    for nid, on, off, pitch, staff in notes:
        v = 74 + (8 if staff == top else 0) + rnd.randint(-5, 5)
        prog = staves_programs.get(staff, 0)
        if prog in (52, 53, 19, 20, 48, 49):  # sustained timbres: less bite
            v -= 6
        out.append(max(30, min(118, v)))
    return out


def synthesize(notes: list[list], programs: dict[int, int], duration_ms: int, sf_path: Path,
               tail_s: float = 2.5) -> np.ndarray:
    """notes: [id, on_ms, off_ms, pitch, staff]; programs: staff -> GM program. Returns float32 (n, 2)."""
    import tinysoundfont as tsf

    s = tsf.Synth(samplerate=SR, gain=-6)
    sfid = s.sfload(str(sf_path))
    staves = sorted({n[4] for n in notes})
    chan = {}
    c = 0
    for st in staves:
        if c == 9:
            c += 1
        chan[st] = c % 16
        prog = programs.get(st, 0)
        s.program_select(chan[st], sfid, 0, prog, False)
        s.control_change(chan[st], 7, 112)
        s.control_change(chan[st], 11, 127)
        s.control_change(chan[st], 10, 64)
        c += 1
    # spread staves slightly across the stereo field (pan CC 10)
    if len(staves) > 1:
        for i, st in enumerate(staves):
            pan = int(64 + (i - (len(staves) - 1) / 2) / max(1, len(staves) - 1) * 36)
            s.control_change(chan[st], 10, max(0, min(127, pan)))
    vel = _velocities(notes, programs)
    ev = []
    for (nid, on, off, pitch, staff), v in zip(notes, vel):
        a = int(round(on / 1000 * SR))
        b = max(a + 64, int(round(off / 1000 * SR)) - 32)  # tiny gap so repeated notes re-articulate
        ch = chan[staff]
        ev.append((a, 1, ch, pitch, v))
        ev.append((b, 0, ch, pitch, 0))
    ev.sort(key=lambda e: (e[0], e[1]))
    n_samples = int((duration_ms / 1000 + tail_s) * SR)
    out = np.zeros((n_samples, 2), np.float32)
    pos = 0

    def gen(k):
        nonlocal pos
        while k > 0:
            m = min(k, 65536)
            buf = np.frombuffer(s.generate(m), dtype=np.float32).reshape(-1, 2)
            out[pos:pos + m] = buf[:m]
            pos += m
            k -= m

    for smp, typ, ch, a1, a2 in ev:
        smp = min(smp, n_samples)
        if smp > pos:
            gen(smp - pos)
        if typ == 1:
            s.noteon(ch, a1, a2)
        else:
            s.noteoff(ch, a1)
    if pos < n_samples:
        gen(n_samples - pos)
    return out


def room(x: np.ndarray, rt60: float = 1.8, wet: float = 0.22, seed: int = 3) -> np.ndarray:
    """A small synthetic hall: decorrelated stereo noise IR with exponential decay and darkening, FFT-convolved."""
    rng = np.random.default_rng(seed)
    n = int(rt60 * 1.2 * SR)
    t = np.arange(n) / SR
    env = np.exp(-6.9 * t / rt60)
    pre = int(0.018 * SR)
    ir = rng.standard_normal((n, 2)).astype(np.float32) * env[:, None]
    # darken: one-pole low-pass whose cutoff falls with time (air absorption, cheaply)
    a = 0.55
    for ch in range(2):
        y = ir[:, ch]
        for i in range(1, n):
            y[i] = y[i] * (1 - a) + y[i - 1] * a
    ir[: pre] = 0
    ir /= np.sqrt((ir ** 2).sum(axis=0, keepdims=True)) + 1e-9
    L = x.shape[0] + n - 1
    nfft = 1 << (L - 1).bit_length()
    X = np.fft.rfft(x, nfft, axis=0)
    H = np.fft.rfft(ir, nfft, axis=0)
    wetsig = np.fft.irfft(X * H, nfft, axis=0)[: x.shape[0]].astype(np.float32)
    return (x * (1 - wet * 0.5) + wetsig * wet).astype(np.float32)


MAX_AUDIO_BYTES = 9_500_000  # every published file stays under the export's 10 MB limit


# Loudness (owner via director, 2026-11-24: the record start was too loud): every published track is matched by one plain
# gain to -23 LUFS integrated (EBU R128), true peak at most -1 dBTP; no compression, no limiting, no de-noising. The
# gain and both measurements are written beside the file (<file>.loudness.json) and into the page's data.
TARGET_LUFS, MAX_TRUE_PEAK = -23.0, -1.0


def measure_loudness(src, fmt_args: list[str] | None = None) -> dict:
    """{"lufs": integrated loudness, "true_peak": dBTP} by ffmpeg's ebur128 filter. src: a path, or raw float32 stereo
    samples at SR (bytes, with fmt_args None)."""
    ff = shutil.which("ffmpeg")
    if not ff:
        raise FileNotFoundError("ffmpeg not found on PATH")
    inp = ["-i", str(src)] if not isinstance(src, (bytes, bytearray)) else ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-"]
    r = subprocess.run([ff, "-hide_banner", "-nostats", *inp, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       input=src if isinstance(src, (bytes, bytearray)) else None, capture_output=True, check=True)
    txt = r.stderr.decode("utf-8", "replace")
    summ = txt[txt.rfind("Summary:"):]
    i = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summ)
    tp = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", summ)
    f = lambda m: float("-inf") if not m or m.group(1) == "-inf" else float(m.group(1))  # noqa: E731
    return {"lufs": f(i), "true_peak": f(tp)}


def loudness_gain(x: np.ndarray) -> dict:
    """The one gain (dB) that takes x to TARGET_LUFS, lowered if needed so its true peak stays at MAX_TRUE_PEAK."""
    m = measure_loudness(x.astype(np.float32).tobytes())
    if m["lufs"] == float("-inf"):
        return {"gain_db": 0.0, "source_lufs": None, "source_true_peak": None, "peak_limited": False}
    g = TARGET_LUFS - m["lufs"]
    limited = m["true_peak"] + g > MAX_TRUE_PEAK
    if limited:
        g = MAX_TRUE_PEAK - m["true_peak"]
    return {"gain_db": round(g, 2), "source_lufs": round(m["lufs"], 2), "source_true_peak": round(m["true_peak"], 2),
            "peak_limited": bool(limited)}


def mix_notes(waves: dict[int, np.ndarray], notes, note_gain: float, sr: int = SR, tau: float = 0.08,
              tail: float = 0.6) -> np.ndarray:
    """What a page's Web Audio sampler sounds like, offline: each note is its key's sample at note_gain, held to its
    off time, then released exponentially (setTargetAtTime(0, off, tau)) and cut tail seconds later. notes:
    [(on_ms, off_ms, key)]; a key without a sample takes the nearest one. Returns mono float32."""
    if not notes or not waves:
        return np.zeros(1, np.float32)
    keys = sorted(waves)
    end = max(n[1] for n in notes) / 1000 + tail + 0.1
    out = np.zeros(int(end * sr) + 1, np.float32)
    for on, off, key in notes:
        k = min(keys, key=lambda x: abs(x - key))
        w = waves[k]
        a, b = int(on / 1000 * sr), int(max(off, on + 60) / 1000 * sr)
        n = min(len(w), b - a + int(tail * sr), len(out) - a)
        if n <= 0:
            continue
        env = np.ones(n, np.float32)
        rel = np.arange(max(0, n - (b - a)), dtype=np.float32)
        if len(rel):
            env[b - a:] = np.exp(-rel / (tau * sr))
        out[a:a + n] += w[:n] * env * note_gain
    return out


def calibrate(waves: dict[int, np.ndarray], notes, note_gain: float, sr: int = SR) -> dict:
    """The master gain (linear) that puts a page's live sampler at TARGET_LUFS for the reference notes, played the
    way the page plays them (mix_notes). True peak is reported, and the gain is lowered so it stays at MAX_TRUE_PEAK."""
    x = mix_notes(waves, notes, note_gain, sr)
    st = np.stack([x, x], 1).reshape(-1).astype(np.float32)
    if sr != SR:
        raise ValueError("calibrate: samples at SR only")
    m = measure_loudness(st.tobytes())
    if m["lufs"] == float("-inf"):
        return {"master": 1.0, "lufs_at_unity": None, "true_peak_at_unity": None}
    g = TARGET_LUFS - m["lufs"]
    g = min(g, MAX_TRUE_PEAK - m["true_peak"])
    return {"master": round(10 ** (g / 20), 4), "gain_db": round(g, 2), "lufs_at_unity": round(m["lufs"], 2),
            "true_peak_at_unity": round(m["true_peak"], 2), "note_gain": note_gain, "target_lufs": TARGET_LUFS}


def decode_mono(path: Path, sr: int = SR) -> np.ndarray:
    """A sample file decoded by ffmpeg, as the page's browser decodes it: mono float32 at sr."""
    ff = shutil.which("ffmpeg")
    r = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def encode(x: np.ndarray, out: Path, fmt: str = "opus", bitrate: str = "48k") -> Path:
    """Match the loudness by one plain gain (TARGET_LUFS, true peak <= MAX_TRUE_PEAK) and encode with ffmpeg. fmt:
    opus | mp3 | wav. A long piece gets a lower bitrate so the file stays under MAX_AUDIO_BYTES (opus no lower than
    12 kbit/s); if it still comes out larger, it is encoded again at 70% of the rate until it fits. Writes
    <out>.loudness.json: the gain, the source's loudness and peak, and the encoded file's own measurements."""
    ff = shutil.which("ffmpeg")
    if not ff:
        raise FileNotFoundError("ffmpeg not found on PATH")
    peak = float(np.max(np.abs(x))) or 1.0
    x = (x / peak * 0.5).astype(np.float32)  # headroom only (a plain scale); the loudness gain follows
    lg = loudness_gain(x)
    x = (x * (10 ** (lg["gain_db"] / 20))).astype(np.float32)
    seconds = x.size / 2 / SR
    budget_k = int(MAX_AUDIO_BYTES * 8 * 0.92 / max(seconds, 1.0) / 1000)
    kbps = int(bitrate.rstrip("k"))
    if fmt in ("opus", "mp3"):
        kbps = max(12, min(kbps if fmt == "opus" else 160, budget_k))
    def enc(x, kbps):
        for _ in range(6):
            codec = {"opus": ["-c:a", "libopus", "-b:a", f"{kbps}k", "-vbr", "on", "-application", "audio"],
                     "mp3": (["-c:a", "libmp3lame", "-q:a", "3"] if budget_k >= 200 else ["-c:a", "libmp3lame", "-b:a", f"{kbps}k"]),
                     "wav": ["-c:a", "pcm_s16le"]}[fmt]
            cmd = [ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                   "-ar", "48000" if fmt == "opus" else str(SR), *codec, str(out)]
            subprocess.run(cmd, input=x.tobytes(), check=True)
            if fmt == "wav" or out.stat().st_size <= MAX_AUDIO_BYTES or kbps <= 8:
                break
            kbps = max(8, int(kbps * 0.7))
        return kbps
    kbps = enc(x, kbps)
    got = measure_loudness(out)
    trim = 0.0
    for _ in range(2):  # a lossy codec can overshoot the true peak (sparse, peaky renders): the same plain gain, lowered
        if fmt == "wav" or got["true_peak"] <= MAX_TRUE_PEAK + 0.05:
            break
        d = got["true_peak"] - MAX_TRUE_PEAK + 0.2
        trim += d
        x = (x * (10 ** (-d / 20))).astype(np.float32)
        kbps = enc(x, kbps)
        got = measure_loudness(out)
    info = {**lg, "target_lufs": TARGET_LUFS, "max_true_peak": MAX_TRUE_PEAK, "lufs": round(got["lufs"], 2), "true_peak": round(got["true_peak"], 2)}
    if trim:
        info.update(gain_db=round(lg["gain_db"] - trim, 2), codec_trim_db=round(trim, 2), peak_limited=True)
    Path(str(out) + ".loudness.json").write_text(json.dumps(info))
    return out


# reverb presets: (convolution rt60, wet) for tinysoundfont; (room size, damping, CC91 send) for FluidSynth
REVERB = {"dry": ((0.5, 0.0), (0.2, 0.5, 0)), "room": ((1.4, 0.16), (0.45, 0.45, 42)),
          "hall": ((2.2, 0.26), (0.7, 0.35, 64)), "church": ((3.2, 0.34), (0.88, 0.25, 88))}


def _staff_channels(notes) -> dict[int, int]:
    chan, c = {}, 0
    for st in sorted({n[4] for n in notes}):
        if c == 9:
            c += 1
        chan[st] = c % 16
        c += 1
    return chan


def _vlq(n: int) -> bytes:
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def notes_to_midi(notes, programs: dict[int, int], duration_ms: int, send: int = 40, tail_ms: int = 3000, cc64=None) -> bytes:
    """Standard MIDI file (format 0) from the note list, 1 tick = 1 ms, one channel per staff. cc64: optional sustain
    pedal [(ms, value 0-127)], sent on every channel (the Reading music pedal pair, 2026-11-29)."""
    chan = _staff_channels(notes)
    staves = sorted(chan)
    vel = _velocities(notes, programs)
    ev: list[tuple[int, int, bytes]] = []  # (tick, order, data); order: control 0, off 1, on 2
    for i, st in enumerate(staves):
        ch = chan[st]
        pan = 64 if len(staves) == 1 else int(64 + (i - (len(staves) - 1) / 2) / max(1, len(staves) - 1) * 36)
        ev += [(0, 0, bytes([0xC0 | ch, programs.get(st, 0) & 0x7F])), (0, 0, bytes([0xB0 | ch, 7, 112])),
               (0, 0, bytes([0xB0 | ch, 10, max(0, min(127, pan))])), (0, 0, bytes([0xB0 | ch, 91, send])),
               (0, 0, bytes([0xB0 | ch, 93, 0]))]
    for (nid, on, off, pitch, staff), v in zip(notes, vel):
        ch = chan[staff]
        a = int(on)
        b = max(a + 1, int(off) - 1)  # a hair early so a repeated pitch re-strikes
        ev.append((a, 2, bytes([0x90 | ch, pitch & 0x7F, v])))
        ev.append((b, 1, bytes([0x80 | ch, pitch & 0x7F, 0])))
    for t, v in cc64 or ():
        for ch in chan.values():
            ev.append((int(t), 0, bytes([0xB0 | ch, 64, max(0, min(127, int(v)))])))
    ev.sort(key=lambda e: (e[0], e[1]))
    trk = bytearray(_vlq(0) + b"\xff\x51\x03" + (1_000_000).to_bytes(3, "big"))  # 1 quarter = 1 s
    last = 0
    for t, _, data in ev:
        trk += _vlq(t - last) + data
        last = t
    end = max(last, int(duration_ms) + tail_ms)
    trk += _vlq(end - last) + b"\xff\x2f\x00"
    return b"MThd" + (6).to_bytes(4, "big") + (0).to_bytes(2, "big") + (1).to_bytes(2, "big") + \
        (1000).to_bytes(2, "big") + b"MTrk" + len(trk).to_bytes(4, "big") + bytes(trk)


def fluidsynth_render(notes, programs, duration_ms, sf_path: Path, reverb: str = "room", cc64=None) -> np.ndarray:
    """Render with the FluidSynth CLI (reference SF2 engine: filters, modulators, freeverb)."""
    import tempfile
    import wave

    size, damp, send = REVERB[reverb][1]
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        mid, wav = Path(d) / "x.mid", Path(d) / "x.wav"
        mid.write_bytes(notes_to_midi(notes, programs, duration_ms, send=send, cc64=cc64))
        cmd = [shutil.which("fluidsynth"), "-ni", "-q", "-F", str(wav), "-T", "wav", "-O", "s16", "-r", str(SR),
               "-g", "0.5", "-o", f"synth.reverb.room-size={size}", "-o", f"synth.reverb.damp={damp}",
               "-o", "synth.reverb.width=0.9", "-o", "synth.reverb.level=0.8", "-o", "synth.chorus.active=0",
               "-o", "synth.polyphony=512", str(sf_path), str(mid)]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        with wave.open(str(wav)) as w:
            n, ch = w.getnframes(), w.getnchannels()
            x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32).reshape(-1, ch) / 32768.0
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    return x


def engine_name() -> str:
    return "fluidsynth" if shutil.which("fluidsynth") and os.environ.get("STUDIO_ENGINE", "fluidsynth") == "fluidsynth" \
        else "tinysoundfont"


def render_audio(notes, programs, duration_ms, out: Path, *, sf: str | None = None, fmt: str = "opus",
                 reverb: str = "room", cc64=None) -> Path:
    sf_path = find_soundfont(sf)
    if engine_name() == "fluidsynth":
        x = fluidsynth_render(notes, programs, duration_ms, sf_path, reverb, cc64=cc64)
    else:
        x = synthesize(notes, programs, duration_ms, sf_path)
        rt60, wet = REVERB[reverb][0]
        if wet > 0:
            x = room(x, rt60=rt60, wet=wet)
    return encode(x, out, fmt)

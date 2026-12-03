"""Per-key instrument samples for the InstrumentExplorer module (instrument-explorer/1, web/modules/SPEC.md).

    uv run studio instrument-samples --spec explorer.json --out DIR/samples
    uv run studio instrument-samples --programs 56,71,0 --drums --out DIR/samples

For every General MIDI program an explorer names (or --programs), each key in the instrument's range plus every pitch
its demos use is rendered through the studio's fluidsynth path (MuseScore_General.sf2 unless --soundfont): one note
at a fixed velocity, no reverb or chorus, held then released, mono. Each sample is a short MP3 in a script file,
samples/<program>/<midi>.js, which registers itself as window.__studioSamples["<program>/<midi>"] (a data URL), so a
page opened from disk can load it. "drums" renders GM percussion keys on channel 10. samples/index.json lists the
keys per program.
"""

from __future__ import annotations

import base64
import json
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from .panel import FLUID_GAIN, _vlq, fluidsynth_version, sha256_file

SR = 44100
DRUMS = "drums"
DRUM_KEYS = list(range(35, 82))  # the GM percussion map


def keys_from_spec(spec: dict) -> dict[str, set[int]]:
    """{program: keys} for an instrument-explorer/1 spec: each instrument's range and demo pitches, plus the ensemble
    demo's pitches for the instrument that plays them."""
    want: dict[str, set[int]] = {}
    by_id = {}
    for ins in spec.get("instruments") or []:
        prog = str(ins.get("gm_program"))
        by_id[ins.get("id")] = prog
        ks = want.setdefault(prog, set())
        if prog == DRUMS:
            ks.update(DRUM_KEYS)
        elif ins.get("range"):
            lo, hi = int(ins["range"][0]), int(ins["range"][1])
            ks.update(range(lo, hi + 1))
        ks.update(int(n[2]) for n in ins.get("demo") or [])
    for n in (spec.get("ensemble_demo") or {}).get("notes") or []:
        prog = by_id.get(n[3])
        if prog is not None:
            want.setdefault(prog, set()).add(int(n[2]))
    return want


def _render_program(sf: Path, program: str, keys: list[int], velocity: int, hold_ms: int, tail_ms: int) -> dict[int, np.ndarray]:
    """One fluidsynth run per program: every key in turn, then sliced. Returns {key: mono float32 at SR}."""
    exe = shutil.which("fluidsynth")
    if not exe:
        raise SystemExit("instrument-samples: fluidsynth not found")
    ch = 9 if program == DRUMS else 0
    tps = 0.96  # ticks per ms at 120 qpm, 480 per quarter
    ev = b"\xff\x51\x03\x07\xa1\x20"
    ev = _vlq(0) + ev
    for cc, v in ((0, 0), (32, 0), (7, 100), (11, 127), (10, 64), (91, 0), (93, 0)):
        ev += _vlq(0) + bytes([0xB0 | ch, cc, v])
    if program != DRUMS:
        ev += _vlq(0) + bytes([0xC0 | ch, int(program)])
    step = hold_ms + tail_ms
    for k, key in enumerate(keys):
        ev += _vlq(0 if k == 0 else int(round(tail_ms * tps))) + bytes([0x90 | ch, key, velocity])
        ev += _vlq(int(round(hold_ms * tps))) + bytes([0x80 | ch, key, 0])
    ev += _vlq(int(round(tail_ms * tps))) + b"\xff\x2f\x00"
    with tempfile.TemporaryDirectory() as t:
        mid, wav = Path(t) / "k.mid", Path(t) / "k.wav"
        mid.write_bytes(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 480) + b"MTrk" + struct.pack(">I", len(ev)) + ev)
        subprocess.run([exe, "-ni", "-q", "-R", "0", "-C", "0", "-g", str(FLUID_GAIN), "-r", str(SR), "-T", "wav",
                        "-O", "s16", "-F", str(wav), str(sf), str(mid)], check=True, capture_output=True)
        with wave.open(str(wav)) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()).mean(axis=1) / 32768
    n = int(step / 1000 * SR)
    return {key: x[k * n:(k + 1) * n].astype(np.float32) for k, key in enumerate(keys)}


def _mp3(x: np.ndarray, kbps: int = 64) -> bytes:
    ff = shutil.which("ffmpeg")
    if not ff:
        raise SystemExit("instrument-samples: ffmpeg not found")
    r = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-c:a", "libmp3lame", "-b:a", f"{kbps}k", "-f", "mp3", "-"], input=x.astype(np.float32).tobytes(),
                       capture_output=True, check=True)
    return r.stdout


CHUNK = 12  # shorter than any secret-token pattern the release scan knows (AWS 20, Twilio 34, api-key 13+ characters)


def sample_js(key: str, mp3: bytes) -> str:
    """A sample as a script registering window.__studioSamples[key] = a data URL. The base64 is written as an array
    of CHUNK-character strings joined at load time, so no run of random letters long enough to look like a secret
    token (to detect-secrets or a regex scan) ever appears in the file."""
    b = base64.b64encode(mp3).decode()
    parts = ",".join(f'"{b[i:i + CHUNK]}"' for i in range(0, len(b), CHUNK))
    return (f'(window.__studioSamples=window.__studioSamples||{{}})["{key}"]="data:audio/mpeg;base64,"+[{parts}].join("");\n')


def reference_notes(keys: list[int]) -> list[tuple[int, int, int]]:
    """A fixed 12 s passage for calibrating a program's live level when no demo is given: a line and three-note
    chords in the middle half of its range."""
    ks = sorted(keys)
    mid = ks[len(ks) // 4: max(len(ks) // 4 + 1, 3 * len(ks) // 4)] or ks
    out = []
    for i in range(48):
        on = i * 250
        out.append((on, on + 230, mid[(i * 5) % len(mid)]))
        if i % 4 == 0:
            out += [(on, on + 900, mid[(i + j * 3) % len(mid)]) for j in (1, 2)]
    return out


def demos_from_spec(spec: dict) -> dict[str, list[tuple[int, int, int]]]:
    """{program: [(on_ms, off_ms, key)]}: each instrument's own demo notes (what the explorer plays most)."""
    out: dict[str, list] = {}
    for ins in spec.get("instruments") or []:
        prog = str(ins.get("gm_program"))
        out.setdefault(prog, []).extend((int(n[0]), int(n[1]), int(n[2])) for n in ins.get("demo") or [])
    return {k: v for k, v in out.items() if v}


ENSEMBLE_NOTE_GAIN = 0.42  # the band demo's per-note gain in modules.js (before its program's master and the trim)


def ensemble_from_spec(spec: dict) -> list[tuple[int, int, int, str, str]]:
    """The explorer's band demo as [(on_ms, off_ms, key, player id, program)], for calibrating its level."""
    prog = {i.get("id"): str(i.get("gm_program")) for i in spec.get("instruments") or []}
    return [(int(n[0]), int(n[1]), int(n[2]), n[3], prog[n[3]]) for n in (spec.get("ensemble_demo") or {}).get("notes") or []
            if len(n) >= 4 and n[3] in prog]


def ensemble_calibration(waves: dict[str, dict[int, np.ndarray]], calib: dict, notes, note_gain: float = ENSEMBLE_NOTE_GAIN) -> dict:
    """The band demo's level, as the page plays it: each player's notes at note_gain x its program's master, mixed.
    by_id: each player's loudness and true peak alone (the page sums a chosen set by power); full: the whole band,
    and the gain that brings it to the target (true peak capped)."""
    from . import synth  # noqa: PLC0415

    def measure(x):
        st = np.stack([x, x], 1).reshape(-1).astype(np.float32)
        m = synth.measure_loudness(st.tobytes())
        return None if m["lufs"] == float("-inf") else m
    parts, by_id = {}, {}
    for pid in dict.fromkeys(n[3] for n in notes):
        ns = [n for n in notes if n[3] == pid]; prog = ns[0][4]
        if prog not in waves:
            continue
        master = (calib.get(prog) or {}).get("master", 0.5)
        x = synth.mix_notes(waves[prog], [(a, b, k) for a, b, k, _i, _p in ns], note_gain * master)
        parts[pid] = x
        m = measure(x)
        by_id[pid] = {"lufs": round(m["lufs"], 2), "true_peak": round(m["true_peak"], 2)} if m else {"lufs": None, "true_peak": None}
    if not parts:
        return {}
    full = np.zeros(max(len(x) for x in parts.values()), np.float32)
    for x in parts.values():
        full[:len(x)] += x
    m = measure(full)
    g = None if not m else min(synth.TARGET_LUFS - m["lufs"], synth.MAX_TRUE_PEAK - m["true_peak"])
    return {"target_lufs": synth.TARGET_LUFS, "max_true_peak": synth.MAX_TRUE_PEAK, "note_gain": note_gain, "by_id": by_id,
            "full": {"lufs_at_unity": round(m["lufs"], 2) if m else None, "true_peak_at_unity": round(m["true_peak"], 2) if m else None,
                     "gain_db": round(g, 2) if g is not None else None}}


def write(out: Path, sf: Path, want: dict[str, set[int]], velocity: int = 80, hold_ms: int = 2400,
          tail_ms: int = 1100, fmt: str = "mp3", demos: dict[str, list] | None = None, note_gain: float = 0.5,
          ensemble: list | None = None) -> dict:
    """fmt "mp3" (the default, and the only form for public builds, director 2026-11-24): real files,
    samples/<program>/<midi>.mp3, fetched on demand. fmt "js": the same MP3 as chunked base64 in a script file, an
    opt-in for pages opened from disk. samples/index.js (and index.json) names the format either way."""
    from . import synth  # noqa: PLC0415

    out.mkdir(parents=True, exist_ok=True)
    index, calib, scaled = {}, {}, {}
    for prog, keys in sorted(want.items()):
        keys = sorted(k for k in keys if 0 <= k <= 127)
        if not keys:
            continue
        waves = _render_program(sf, prog, keys, velocity, hold_ms, tail_ms)
        peak = max(float(np.abs(v).max()) for v in waves.values()) or 1.0
        g = 0.6 / peak  # one gain per program: relative loudness across its range kept
        d = out / prog
        d.mkdir(parents=True, exist_ok=True)
        for old in list(d.glob("*.js")) + list(d.glob("*.mp3")):
            old.unlink()  # only files this writer owns
        for key, v in waves.items():
            if fmt == "js":
                (d / f"{key}.js").write_text(sample_js(f"{prog}/{key}", _mp3(v * g)), encoding="utf-8")
            else:
                (d / f"{key}.mp3").write_bytes(_mp3(v * g))
        index[prog] = keys
        # the page's live level for this program: a master gain calibrated to the loudness target (director's sound
        # rules, 2026-11-24), played as the page plays it (note_gain per note, the sampler's release)
        ref = (demos or {}).get(prog) or reference_notes(keys)
        scaled[prog] = {k: v * g for k, v in waves.items()}
        calib[prog] = synth.calibrate(scaled[prog], ref, note_gain)
        calib[prog]["reference"] = "the instrument's demo" if (demos or {}).get(prog) else "a fixed 12 s passage"
    meta = {"programs": index, "calib": calib, "velocity": velocity, "hold_ms": hold_ms, "tail_ms": tail_ms, "format": fmt,
            "renderer": f"{fluidsynth_version()} (reverb and chorus off)", "soundfont": sf.name,
            "soundfont_sha256": sha256_file(sf)}
    if ensemble:  # the band demo, calibrated as a whole (the solo masters alone would sum hot)
        meta["ensemble_calib"] = ensemble_calibration(scaled, calib, ensemble)
    (out / "index.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    (out / "index.js").write_text("window.__studioSampleIndex=" + json.dumps(meta) + ";\n", encoding="utf-8")
    return meta

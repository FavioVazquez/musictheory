"""Tap sprites for the Reading plates (studio, director 2026-12-01: the owner heard "multiple notes at a time and
weird" when tapping a note).

Before this, a tap played a slice of the plate's whole render, [t0, max(t0 + 0.35, t1) + 0.15 s] (plates.js). Plate
notes are contiguous, so every tap also played the next note's attack under the tapped note's tail. A tap sprite
renders each note ALONE:

    <id>.tap.ogg   every tap event in the plate's note order, each in its own slot: the note held for its written
                   length (at most HOLD_S), its natural release, faded to zero by SOUND_S, then GAP_S of true silence
    <id>.json      gets "tap": [[note id, t0 s, t1 s], ...] (seconds, as plates.js's data-notes) and "tap_src" (a hash
                   of the note rows the sprite was made from, so a stale sprite after a plate re-render is caught)

Notes sharing one onset (a chord, a grand-staff column) are one tap event, as before: a tap on any of them played
all of them, because the old slice covered the whole column. Each of their ids maps to that event.

Same sound as the plate: one studio synth pass (synth.synthesize: the same SoundFont, channels, pan and seeded
velocities, since the rows keep their order), then the plate's own loudness transform (the headroom scale and
TARGET_LUFS gain that synth.encode gives the plate's render), with no gain of its own, encoded as the plates are
(opus 32k). So a tapped note is as loud as the same note in Play.

    STUDIO=<studio dir> <studio venv python> -I course/scripts/plates_tap.py render [--only ID ...]
    ... plates_tap.py check     P-TAP on every tap plate (also run by check-plates.py)
    ... plates_tap.py slices    the old slices, measured the same way (fail-first)
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
B = ROOT / "course" / "content" / "reading" / "basics"
D = Path(os.environ.get("PLATES_DIR", B / "plates"))
STUDIO = Path(os.environ.get("STUDIO", ROOT / "studio"))
sys.path.insert(0, str(STUDIO / "src"))

LEAD_S = 0.10    # silence before the first event
HOLD_S = 0.60    # the key is held for the written length, at most this long
SOUND_S = 0.95   # from the attack to silence: the hold plus the natural release, faded out over FADE_S
FADE_S = 0.20
GAP_S = 0.35     # true silence between events (the director asked for at least 0.3 s)
BITRATE = os.environ.get("TAP_BITRATE", "24k")   # mono opus: the build ships every clip mono (encode_excerpt -ac 1)
PROGRAMS = {1: 0, 2: 0}   # plates.py: piano on both staves
TAIL_S = 1.2              # plates.py synthesizes the plate with tail_s=1.2
SOUND_ONLY = ("or-", "harm-")   # sound-only rows (plates_marks.py): no notehead, never tapped

# the check
SR = 22050
ONSET_MIN_GAP_S = 0.08    # two flux peaks closer than this are one attack
RISE_DB = 3.0             # and an attack raises the level: 10-60 ms after it against 10-60 ms before (measured
                          # 2026-12-01: real attacks rise 11-134 dB; a held E4's sample changes colour 0.35 s in with a
                          # flux peak 1.25x the floor and -0.8 dB, in the plate's own render too, and is no attack)
SILENCE_DBFS = -60.0
EDGE_S = 0.02             # the gap is measured from t1 + EDGE_S to the next t0 - EDGE_S (codec smear at the edges)
LEVEL_DB = 1.5            # median |sprite - plate| attack level, over a plate's events


def tap_plates() -> list[str]:
    """Plates marked "tap" in plates.md (a paragraph starting **p-id** with the word tap in it)."""
    out = []
    for para in re.split(r"\n\s*\n", (B / "plates.md").read_text()):
        m = re.match(r"\*\*(p-[\w-]+)\*\*", para.strip())
        if m and re.search(r"\btap\b", para):
            out.append(m.group(1))
    return out


def rows_of(info: dict) -> list[list]:
    return [r for r in info["notes"] if not str(r[0]).removeprefix(info["id"] + "-").startswith(SOUND_ONLY)]


def src_hash(info: dict) -> str:
    return hashlib.sha256(json.dumps(info["notes"]).encode()).hexdigest()[:16]


def events(info: dict) -> list[list[list]]:
    """The tap events: rows grouped by onset, in the plate's order."""
    ev, by_on = [], {}
    for r in rows_of(info):
        if r[1] not in by_on:
            by_on[r[1]] = []
            ev.append(by_on[r[1]])
        by_on[r[1]].append(r)
    return ev


# ---------------------------------------------------------------------------------------------------- render

def render(pid: str) -> dict:
    import numpy as np
    from studio import synth

    jf = D / f"{pid}.json"
    info = json.loads(jf.read_text())
    sf = synth.find_soundfont()
    # the plate's own loudness transform, as synth.encode computed it for <id>.ogg
    x = synth.synthesize(info["notes"], PROGRAMS, info["duration_ms"], sf, tail_s=TAIL_S)
    peak = float(np.max(np.abs(x))) or 1.0
    gain = 0.5 / peak * 10 ** (synth.loudness_gain((x / peak * 0.5).astype(np.float32))["gain_db"] / 20)
    # the sprite: the same rows in the same order (so the same seeded velocities), each event in its own slot
    slot = SOUND_S + GAP_S
    moved, tap = [], []
    evs = events(info)
    for k, ev in enumerate(evs):
        t0 = LEAD_S + k * slot
        for r in ev:
            hold = min((r[2] - r[1]) / 1000, HOLD_S)
            moved.append([r[0], round(t0 * 1000), round((t0 + hold) * 1000), r[3], r[4]])
            tap.append([r[0], round(t0, 3), round(t0 + SOUND_S, 3)])
    # each note keeps the velocity it has in the plate (synth._velocities is seeded along the plate's row order; the
    # sprite has fewer rows when sound-only rows are left out, so the plate's values are pinned by note id)
    vel = dict(zip((r[0] for r in info["notes"]), synth._velocities(info["notes"], PROGRAMS)))
    order = {r[0]: i for i, r in enumerate(info["notes"])}
    moved.sort(key=lambda r: order[r[0]])
    total_s = LEAD_S + len(evs) * slot
    own = synth._velocities
    synth._velocities = lambda notes, progs, seed=7: [vel[r[0]] for r in notes]
    try:
        y = synth.synthesize(moved, PROGRAMS, round(total_s * 1000), sf, tail_s=0.0)
    finally:
        synth._velocities = own
    n = y.shape[0]
    env = np.zeros(n, np.float32)
    fade = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, int(FADE_S * synth.SR)))
    for k in range(len(evs)):
        a = int(round((LEAD_S + k * slot) * synth.SR))
        z = int(round((LEAD_S + k * slot + SOUND_S) * synth.SR))
        env[a:z] = 1.0
        env[z - fade.size:z] = fade
    y = (y * env[:, None] * gain).astype(np.float32)
    out = D / f"{pid}.tap.ogg"
    ff = shutil.which("ffmpeg")
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(synth.SR), "-ac", "2",
                    "-i", "-", "-ac", "1", "-ar", "48000", "-c:a", "libopus", "-b:a", BITRATE, "-vbr", "on", "-application", "audio",
                    "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(out)],
                   input=y.tobytes(), check=True)
    info["tap"] = tap
    info["tap_src"] = src_hash(info)
    jf.write_text(json.dumps(info, ensure_ascii=False) + "\n")
    return {"id": pid, "events": len(evs), "notes": len(tap), "bytes": out.stat().st_size,
            "gain_db": round(20 * np.log10(gain), 2)}


# ---------------------------------------------------------------------------------------------------- check

def decode(path: Path):
    import numpy as np
    raw = subprocess.run([shutil.which("ffmpeg"), "-hide_banner", "-loglevel", "error", "-i", str(path), "-ac", "1",
                          "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def flux_of(x):
    """Spectral flux in 10 ms hops (check-plates P-AUDIO's), with each frame's time at its window's middle."""
    import numpy as np
    hop, win = int(0.01 * SR), 1024
    w = np.hanning(win)
    pad = np.concatenate([np.zeros(win // 2, np.float32), x, np.zeros(win, np.float32)])
    mags = np.array([np.abs(np.fft.rfft(w * pad[i:i + win])) for i in range(0, max(1, pad.size - win), hop)])
    flux = np.concatenate([[0.0], np.maximum(mags[1:] - mags[:-1], 0).sum(axis=1)])
    return flux, hop / SR


def plate_floor(pid: str) -> float:
    """An attack: a flux peak of at least 40% of the plate render's 99th-percentile flux (P-AUDIO's rule), taken from
    the plate's own render, so the old slices and the sprite are judged by the same bar."""
    import numpy as np
    flux, _ = flux_of(decode(D / f"{pid}.ogg"))
    return max(4 * float(np.median(flux)), 0.4 * float(np.percentile(flux, 99))) + 1e-9


def rise_db(x, t):
    import numpy as np
    r = lambda s: 20 * np.log10(float(np.sqrt(np.mean(s ** 2))) + 1e-12) if s.size else -240.0
    return r(x[int((t + 0.01) * SR):int((t + 0.06) * SR)]) - r(x[max(0, int((t - 0.06) * SR)):max(0, int((t - 0.01) * SR))])


def onsets(flux, dt, floor, a_s, z_s, x) -> list[float]:
    """Attack times in [a_s, z_s): local flux maxima over the floor that raise the level by RISE_DB, at least
    ONSET_MIN_GAP_S apart."""
    a, z = max(1, int(a_s / dt)), min(len(flux) - 1, int(z_s / dt) + 1)
    peaks = [i for i in range(a, z) if flux[i] >= floor and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]
             and rise_db(x, i * dt) >= RISE_DB]
    out = []
    for i in peaks:
        if out and (i * dt - out[-1]) < ONSET_MIN_GAP_S:
            continue
        out.append(i * dt)
    return out


def attack_db(x, t):
    import numpy as np
    seg = x[int(t * SR):int((t + 0.15) * SR)]
    return 20 * np.log10(float(np.sqrt(np.mean(seg ** 2))) + 1e-12) if seg.size else -200.0


def check(pid: str) -> list[str]:
    """P-TAP for one tap plate: the sprite exists and is current, every drawn note has a tap row, each event has
    exactly one attack, each gap is silent, and the attacks are as loud as the plate's."""
    import numpy as np
    jf, of = D / f"{pid}.json", D / f"{pid}.tap.ogg"
    if not jf.exists():
        return [f"P-TAP {pid}: no {pid}.json"]
    info = json.loads(jf.read_text())
    if "tap" not in info or not of.exists():
        return [f"P-TAP {pid}: no tap sprite ({pid}.tap.ogg and a \"tap\" map in {pid}.json)"]
    fs = []
    if info.get("tap_src") != src_hash(info):
        fs.append(f"P-TAP {pid}: the sprite was made from other note rows (re-run plates_tap.py render --only {pid})")
    want = {r[0] for r in rows_of(info)}
    got = {r[0] for r in info["tap"]}
    if want != got:
        fs.append(f"P-TAP {pid}: tap ids differ from the note ids: missing {sorted(want - got)[:3]}, extra "
                  f"{sorted(got - want)[:3]}")
    segs = sorted({(r[1], r[2]) for r in info["tap"]})
    x = decode(of)
    flux, dt = flux_of(x)
    floor = plate_floor(pid)
    end = x.size / SR
    for i, (t0, t1) in enumerate(segs):
        n = onsets(flux, dt, floor, t0 - 0.03, t1, x)
        if len(n) != 1:
            fs.append(f"P-TAP {pid}: the event at {t0:.2f}-{t1:.2f} s has {len(n)} attacks ({[round(v, 2) for v in n]})")
        g0, g1 = t1 + EDGE_S, (segs[i + 1][0] if i + 1 < len(segs) else end) - EDGE_S
        gap = x[int(g0 * SR):int(g1 * SR)]
        if g1 - g0 < 0.3 - 2 * EDGE_S:
            fs.append(f"P-TAP {pid}: the gap after {t1:.2f} s is {g1 - g0 + 2 * EDGE_S:.2f} s (< 0.3 s)")
        if gap.size and 20 * np.log10(float(np.abs(gap).max()) + 1e-12) > SILENCE_DBFS:
            fs.append(f"P-TAP {pid}: the gap after {t1:.2f} s peaks at "
                      f"{20 * np.log10(float(np.abs(gap).max()) + 1e-12):.1f} dBFS (> {SILENCE_DBFS:g})")
    # level: each event's first 150 ms against the same notes' first 150 ms in the plate's render
    plate = decode(D / f"{pid}.ogg")
    on_of = {r[0]: r[1] / 1000 for r in info["notes"]}
    deltas = []
    for t0, _ in segs:
        nid = next(r[0] for r in info["tap"] if r[1] == t0)
        deltas.append(attack_db(x, t0) - attack_db(plate, on_of[nid]))
    if deltas and float(np.median(np.abs(deltas))) > LEVEL_DB:
        fs.append(f"P-TAP {pid}: attacks differ from the plate's by a median {float(np.median(np.abs(deltas))):.1f} dB")
    return fs


def level_deltas(pid: str):
    import numpy as np
    info = json.loads((D / f"{pid}.json").read_text())
    x, plate = decode(D / f"{pid}.tap.ogg"), decode(D / f"{pid}.ogg")
    on_of = {r[0]: r[1] / 1000 for r in info["notes"]}
    d = [attack_db(x, t0) - attack_db(plate, on_of[nid]) for nid, t0, _ in
         {r[1]: r for r in info["tap"]}.values()]
    return round(float(np.median(d)), 2), round(float(np.max(np.abs(d))), 2)


def slices(pid: str) -> tuple[int, int, list]:
    """The old tap: plates.js's slice [a, max(a + 0.35, b) + 0.15 s] of the plate's render, per drawn note. Returns
    (notes, notes whose slice holds more than one attack, examples)."""
    info = json.loads((D / f"{pid}.json").read_text())
    x = decode(D / f"{pid}.ogg")
    flux, dt = flux_of(x)
    floor = plate_floor(pid)
    bad, ex = 0, []
    rows = rows_of(info)
    for r in rows:
        a = r[1] / 1000
        z = max(a + 0.35, r[2] / 1000) + 0.15
        n = onsets(flux, dt, floor, a - 0.03, z, x)
        if len(n) > 1:
            bad += 1
            if len(ex) < 2:
                ex.append((r[0].removeprefix(pid + "-"), round(a, 2), round(z, 2), [round(v, 2) for v in n]))
    return len(rows), bad, ex


def main(argv):
    cmd = argv[0] if argv else "check"
    only = set(argv[argv.index("--only") + 1:]) if "--only" in argv else set()
    ids = [p for p in tap_plates() if not only or p in only]
    if cmd == "render":
        for pid in ids:
            print(json.dumps(render(pid)))
        return 0
    if cmd == "slices":
        tn = tb = 0
        for pid in ids:
            n, b, ex = slices(pid)
            tn, tb = tn + n, tb + b
            print(f"  {pid}: {b}/{n} taps hold more than one attack" + (f"  e.g. {ex}" if ex else ""))
        print(f"slices: {tb} of {tn} tap notes on {len(ids)} tap plates hold more than one attack")
        return 1 if tb else 0
    fs = []
    for pid in ids:
        f = check(pid)
        fs += f
        if not f:
            med, mx = level_deltas(pid)
            info = json.loads((D / f"{pid}.json").read_text())
            print(f"  {pid}: {len({r[1] for r in info['tap']})} events, one attack each, gaps silent, level "
                  f"{med:+.2f} dB median (max |{mx:.2f}|), {(D / f'{pid}.tap.ogg').stat().st_size} B")
    for f in fs:
        print("  " + f)
    print(f"P-TAP: {len(ids)} tap plates, {len(fs)} findings")
    return 1 if fs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

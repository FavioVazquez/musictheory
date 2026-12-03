"""The listening panel (S6): excerpts, a seeded balanced incomplete design, identical straight-timed audio and one
static rater page per rater.

What goes in (v2 plan section 6, REPORT.md section 6): every confirmatory arm of each phase and experiment, taken
from the report's own unselected example list (first 10 by sample_id, in the report's order), plus real anchors drawn
by a seeded hash with no content criterion: pieces from the held-out test split dated on or before 1909, and eval-only
references dated 1912-1935. Nothing is ranked, filtered or chosen by what it sounds like; an excerpt that cannot be
rendered is listed in the key with the reason and left out of the design.

How it sounds (REPORT.md section 6, the pre-registered panel protocol): every excerpt is played by one piano (GM
program 0 of MuseScore_General.sf2 from Hugging Face, MuScriptor/assets; sha-256 recorded;
never substituted) through fluidsynth 2.6.0 (Amendment 3; tinysoundfont before it mis-rendered this SoundFont), every
note at the same velocity, no reverb or chorus, at one fixed tempo whatever the score says
(tempo marks are removed before parsing), mono, loudness-normalised to one level, the first ``seconds`` seconds with a
fade when cut. A prompted sample (arm B) starts at its first generated bar: the prompt is real held-out music.

What the rater sees: a page that names no project, goal, period, style or source; excerpts are labelled only by random
codes; audio files are named by the same codes; nothing is fetched from the network. Answers are kept in the browser
while the rater works and saved to a JSON file the rater sends back. The code -> source key never enters a rater
bundle.

Hard rule (director, 2026-11-23): a pilot pool or an intermediate arm E generation is never read, rendered or played.
``guard_run`` refuses them before any file is opened.
"""

from __future__ import annotations

import hashlib
import html
import json
import math
import os
import random
import re
import shutil
import struct
import subprocess
import time
import zipfile
from pathlib import Path

import numpy as np

from . import pools as P
from .synth import SR, find_soundfont

WEB = Path(__file__).parent / "web"

DEFAULTS = {
    "seconds": 30.0,        # excerpt length
    "fade_s": 2.0,          # fade-out when the piece is cut
    "tail_s": 1.0,          # ring-out after the last note when the piece ends inside the window
    "tempo_qpm": 100.0,     # one tempo for every excerpt, in quarter notes per minute
    "velocity": 80,         # one velocity for every note
    "program": 0,           # GM acoustic grand piano
    "soundfont": "MuseScore_General",  # REPORT.md section 6; never substituted
    "loudness_lufs": -20.0,
    "per_rater": 40,
    "min_ratings": 6,
    "min_raters": 20,
    "anchors_n": 15,        # per anchor set
    "anchor_min_s": 30.0,   # anchors only among pieces at least this long at the panel tempo (director 2026-11-23)
    "seed": 20261123,
}

# Words a rater bundle must never contain (the goal, the period, the styles, the method). Checked on every build.
FORBIDDEN = [r"\bjazz", r"\bragtime", r"\brags?\b", r"\bblues", r"\bswing", r"\b19(0\d|1\d)\b", r"\b18[89]\d\b",
             r"\bcut-?off", r"\binvent", r"\bsyncopat", r"\bmodel", r"\bgenerat", r"\bneural", r"machine learning",
             r"\bartificial", r"\bai\b", r"musictheory", r"\bstudio", r"prereg", r"hypothes", r"\barms?\b",
             r"\bcorpus", r"\bsampl", r"\bbaseline", r"\bdetector", r"\banchor", r"\bnovel", r"\bselect(ed|ion)",
             r"https?:", r"//cdn", r"@import", r"\bsrc=\"http", r"\bfetch\(", r"xmlhttprequest", r"websocket"]

CONFIRMATORY = {"phase1": ["A", "B", "C"], "v2": ["A", "B", "C", "E", "E0"]}
CODE_ALPHABET = "ACDEFHJKLMNPRTUVWXY3479"  # no 0/O, 1/I, 2/Z, 5/S, 6/G, 8/B look-alikes


README = """Listening panel build {build}

raters/R01 ... : one folder per rater ({k} pieces each, {r} raters, {n} pieces in all). Send each rater their own
                 folder (or the .zip next to it). They open index.html in a browser; nothing is fetched from the
                 network. At the end the page saves answers-<rater>.json, which the rater sends back.
assignment.json: which codes each rater hears, in their play order (no sources).
key.json:        ANALYST ONLY. Code -> source (phase, experiment, arm or anchor), rendering parameters, the design and
                 every piece that could not be rendered. Never send it, or anything derived from it, to a rater.
audio/:          every rendered piece, named by code.

Merge returned answers:  uv run studio panel-collect answers-*.json --key key.json --out ratings.csv
"""


class GuardError(ValueError):
    pass


# ---------------------------------------------------------------------------------------------------------- guard
_GEN = re.compile(r"(?:^|[-_])g(?:en)?(\d+)(?:$|[-_])", re.I)


def guard_run(run: Path, arm: str, final_generation: int | None) -> None:
    """Refuse a pilot pool anywhere, and for arms E/E0 anything but the declared final generation."""
    parts = [p.lower() for p in Path(run).parts]
    if any("pilot" in p for p in parts):
        raise GuardError(f"refused: {run} is a pilot pool (never rendered or played before the v2 reports are final)")
    if arm in ("E", "E0"):
        if final_generation is None:
            raise GuardError(f"refused: arm {arm} needs --final-generation (only the final generation is shown)")
        m = _GEN.search(Path(run).name)
        if not m:
            raise GuardError(f"refused: cannot tell the generation of arm {arm} run {Path(run).name}")
        if int(m.group(1)) != final_generation:
            raise GuardError(f"refused: {Path(run).name} is generation {m.group(1)}, not the final generation "
                             f"{final_generation} (intermediate arm E pools are never rendered or played)")


# ------------------------------------------------------------------------------------------------------- excerpts
def _hash_order(seed: int, key: str) -> str:
    return hashlib.sha256(f"{seed}:{key}".encode()).hexdigest()


def model_excerpts(phase: str, exp: str, report_dir: Path, frozen_dir: Path | None, final_generation: int | None,
                   check_freeze: bool = True) -> list[dict]:
    """The report's unselected example list (first_by_id) for each confirmatory arm of this phase, in its order."""
    r = json.loads((Path(report_dir) / "report.json").read_text(encoding="utf-8"))
    arms = (r.get("examples") or {}).get("arms") or {}
    out = []
    for arm in CONFIRMATORY[phase]:
        rows = (arms.get(arm) or {}).get("first_by_id")
        if rows is None:
            raise ValueError(f"{report_dir}: no first_by_id example list for arm {arm}")
        by_run: dict[str, list[dict]] = {}
        for row in rows:
            path = Path(str(row["path"]))
            run = Path(str(row.get("run") or path.parent.parent))
            guard_run(run, arm, final_generation)
            by_run.setdefault(str(run), []).append(row)
        idx: dict[str, dict] = {}
        for run_s, rws in by_run.items():
            run = Path(run_s)
            meta = {str(x["sample_id"]): x for x in P.read_index(run)}
            shown = [meta[str(x["sample_id"])] for x in rws if str(x["sample_id"]) in meta]
            if check_freeze:
                ok, msg = P.freeze_status(run, shown, frozen_dir)
                if not ok:
                    raise GuardError(f"{run.name}: {msg}")
            for x in rws:
                idx[str(x["sample_id"])] = {"meta": meta.get(str(x["sample_id"]), {}), "run": run}
        prompts: dict = {}
        for row in rows:
            sid = str(row["sample_id"])
            run, meta = idx[sid]["run"], idx[sid]["meta"]
            rec = {"key": f"{phase}/{exp}/{arm}/{sid}", "stratum": f"{phase} {exp} {arm}", "kind": "model",
                   "phase": phase, "experiment": exp, "arm": arm, "sample_id": sid, "run": str(run),
                   "path": str(row["path"]), "prompt_bars": meta.get("prompt_bars")}
            if meta.get("prompt_bars"):
                if not prompts:
                    files = sorted(run.parent.glob("gen-*-prompts/*.jsonl"))
                    prompts = P.read_prompts(files) if files else {}
                why = P.check_prompt(meta, run, prompts)
                if why:
                    rec["error"] = f"prompt not located ({why}): the excerpt cannot start after it"
            out.append(rec)
    return out


def ngram_excerpts(phase: str, exp: str, runs: Path, order: int, n: int, frozen_dir: Path | None,
                   check_freeze: bool = True) -> list[dict]:
    """The n-gram baseline of this order (REPORT.md section 6 lists n-gram output among the stimuli): its unprompted
    pools base-<version>-<exp>-ngram<order>-s<seed>, pooled over seeds, the first n by (sample_id, run), each pool
    freeze-checked. Sample ids repeat across seeds, so the run name breaks ties; nothing about the music is read."""
    pat = re.compile(rf"^base-(?P<ver>[^-]+(?:\.\d+)*)-{re.escape(exp)}-ngram{order}-s(?P<seed>\d+)$")
    found = [(d, pat.match(d.name)) for d in sorted(Path(runs).iterdir()) if d.is_dir() and pat.match(d.name)]
    vers = {m.group("ver") for _, m in found}
    if not found:
        raise ValueError(f"no base-*-{exp}-ngram{order}-s* pools in {runs}")
    if len(vers) != 1:
        raise ValueError(f"n-gram pools of more than one data version in {runs}: {sorted(vers)}")
    rows = []
    for d, _m in found:
        guard_run(d, "ngram", None)
        for r in P.read_index(d):
            rows.append((str(r["sample_id"]), d.name, d, r))
    rows.sort(key=lambda x: (x[0], x[1]))
    shown = rows[:n]
    if check_freeze:
        for d in sorted({x[2] for x in shown}):
            ok, msg = P.freeze_status(d, [x[3] for x in shown if x[2] == d], frozen_dir)
            if not ok:
                raise GuardError(f"{d.name}: {msg}")
    arm = f"ngram{order}"
    return [{"key": f"{phase}/{exp}/{arm}/{run}/{sid}", "stratum": f"{phase} {exp} {arm}", "kind": "baseline",
             "phase": phase, "experiment": exp, "arm": arm, "sample_id": sid, "run": str(d),
             "path": str(P.samples_dir(d) / f"{sid}.abc"), "prompt_bars": None}
            for sid, run, d, _r in shown]


ANCHOR_RULE = ("anchors: among pieces dated within the set's years (and, for the held-out set, in main1909), in "
               "sha256(seed:set:id) order, the first n whose whole score lasts at least {min_s:g} s at the panel tempo "
               "(quarter = {qpm:g}, tempo marks removed), i.e. a uniform draw among pieces at least that long. A length "
               "rule, not a content rule: it keeps anchors from being cued by being shorter than the model excerpts. "
               "Model and baseline excerpts keep their unselected first-10 rule whatever their length.")


def score_seconds(text: str, tolerant: bool, p: dict) -> float:
    """How long the whole piece plays at the panel tempo (seconds from the first note to the last note-off)."""
    from .engrave import engrave
    from .load import load_text

    eng = engrave(load_text(strip_tempo(text), ".abc", tolerant=tolerant), draw=False, lyrics=False, words=False)
    if not eng.audio_notes:
        return 0.0
    scale = (eng.tempo_bpm or 120.0) / p["tempo_qpm"]
    return max(n[2] for n in eng.audio_notes) * scale / 1000


def anchor_excerpts(path: Path, label: str, lo: int, hi: int, n: int, seed: int,
                    experiment: str | None = None, min_seconds: float | None = None,
                    p: dict | None = None, log=None) -> list[dict]:
    """n records with lo <= year <= hi (and the experiment, if given), in sha256(seed:id) order: no content. With
    min_seconds, only pieces whose whole score lasts at least that long at the panel tempo count (ANCHOR_RULE); each
    chosen record carries how many candidates were looked at to reach it."""
    recs = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        y = r.get("year")
        if y is None or not (lo <= int(y) <= hi):
            continue
        if experiment and experiment not in (r.get("experiments") or [experiment]):
            continue
        recs.append(r)
    recs.sort(key=lambda r: _hash_order(seed, f"{label}:{r['id']}"))
    out, looked, short = [], 0, 0
    for r in recs:
        if len(out) >= n:
            break
        looked += 1
        e = {"key": f"anchor/{label}/{r['id']}", "stratum": f"anchor {label}", "kind": "anchor", "anchor": label,
             "id": r["id"], "year": r.get("year"), "source": r.get("source"), "abc": r["abc"],
             "draw_position": looked, "eligible_pool": len(recs)}
        if min_seconds:
            try:
                e["score_length_s"] = round(score_seconds(r["abc"], False, p or DEFAULTS), 2)
            except Exception as ex:  # noqa: BLE001 - cannot be timed, so cannot qualify
                e["score_length_s"], e["length_error"] = None, f"{type(ex).__name__}: {ex}"
            if not e["score_length_s"] or e["score_length_s"] < min_seconds:
                short += 1
                continue
        out.append(e)
    if log:
        log(f"anchors {label}: {len(out)} drawn from {len(recs)} dated pieces; looked at {looked}, "
            f"{short} shorter than {min_seconds or 0:g} s skipped")
    return out


def placeholder_excerpts(phase: str, experiments: list[str], fixture_run: Path, per_arm: int = 10) -> list[dict]:
    """Stand-ins for pools that do not exist yet (layout and pipeline tests only): fixture samples, cycled."""
    from .engrave import engrave
    from .load import load_text

    files = []
    for f in sorted((Path(fixture_run) / "samples").glob("*.abc")):
        try:  # the fixture also holds a deliberately unreadable sample; a stand-in must play
            if engrave(load_text(f.read_text(encoding="utf-8"), ".abc", tolerant=True), draw=False).audio_notes:
                files.append(f)
        except Exception:  # noqa: BLE001
            pass
    out, i = [], 0
    for exp in experiments:
        for arm in CONFIRMATORY[phase] + ["ngram4"]:  # the n-gram baseline is a stratum of its own, as the arms
            for k in range(per_arm):
                f = files[i % len(files)]
                i += 1
                out.append({"key": f"{phase}/{exp}/{arm}/placeholder-{k:02d}", "stratum": f"{phase} {exp} {arm}",
                            "kind": "placeholder", "placeholder": True, "phase": phase, "experiment": exp, "arm": arm,
                            "path": str(f), "prompt_bars": None})
    return out


# --------------------------------------------------------------------------------------------------------- design
def raters_needed(n: int, per_rater: int, min_ratings: int, min_raters: int) -> int:
    return max(min_raters, math.ceil(n * min_ratings / per_rater))


def _interleave(keys_by_stratum: dict[str, list[str]]) -> list[str]:
    """One pass over every excerpt, strata spread evenly (largest deficit first, ties by stratum name)."""
    total = sum(len(v) for v in keys_by_stratum.values())
    taken = {s: 0 for s in keys_by_stratum}
    out = []
    for i in range(total):
        s = max((s for s in keys_by_stratum if taken[s] < len(keys_by_stratum[s])),
                key=lambda s: ((i + 1) * len(keys_by_stratum[s]) / total - taken[s], -sorted(keys_by_stratum).index(s)))
        out.append(keys_by_stratum[s][taken[s]])
        taken[s] += 1
    return out


def design(excerpts: list[dict], per_rater: int, min_ratings: int, min_raters: int, seed: int) -> dict:
    """A seeded balanced incomplete design. Passes over all excerpts are laid end to end (each pass a stratum-
    interleaved order, the order within each stratum re-drawn per pass) and cut into consecutive blocks of per_rater;
    a block that would repeat an excerpt swaps it with the nearest later one it lacks. So every excerpt is rated
    floor or ceil(R*k/N) times, every rater hears about the same mix of strata, and pairs vary from pass to pass.
    Each rater's play order is then shuffled on its own seed."""
    n = len(excerpts)
    if n < per_rater:
        raise ValueError(f"{n} excerpts are fewer than {per_rater} per rater")
    R = raters_needed(n, per_rater, min_ratings, min_raters)
    passes = math.ceil(R * per_rater / n)
    strata: dict[str, list[str]] = {}
    for e in excerpts:
        strata.setdefault(e["stratum"], []).append(e["code"])
    seq: list[str] = []
    for p in range(passes):
        ordered = {s: sorted(v, key=lambda c: _hash_order(seed, f"pass{p}:{c}")) for s, v in sorted(strata.items())}
        seq += _interleave(ordered)
    raters = []
    for j in range(R):
        a, b = j * per_rater, (j + 1) * per_rater
        block = seq[a:b]
        seen: set[str] = set()
        for t in range(per_rater):
            if block[t] in seen:
                for u in range(b, len(seq)):
                    if seq[u] not in seen and seq[u] not in block[t + 1:]:
                        seq[a + t], seq[u] = seq[u], seq[a + t]
                        break
                else:
                    raise RuntimeError("could not build a block without repeats")
                block = seq[a:b]
            seen.add(block[t])
        order = sorted(block, key=lambda c: _hash_order(seed, f"R{j + 1:02d}:{c}"))
        raters.append({"rater": f"R{j + 1:02d}", "codes": order})
    counts = {e["code"]: 0 for e in excerpts}
    pairs: dict[tuple[str, str], int] = {}
    for r in raters:
        for c in r["codes"]:
            counts[c] += 1
        cs = sorted(r["codes"])
        for i in range(len(cs)):
            for k in range(i + 1, len(cs)):
                pairs[(cs[i], cs[k])] = pairs.get((cs[i], cs[k]), 0) + 1
    code_stratum = {e["code"]: e["stratum"] for e in excerpts}
    mix = [{s: sum(code_stratum[c] == s for c in r["codes"]) for s in sorted(strata)} for r in raters]
    return {"raters": raters, "n_excerpts": n, "n_raters": R, "per_rater": per_rater, "passes": passes,
            "ratings_per_excerpt": {"min": min(counts.values()), "max": max(counts.values())},
            "pair_cooccurrence_max": max(pairs.values()) if pairs else 0,
            "stratum_mix_per_rater": {s: {"min": min(m[s] for m in mix), "max": max(m[s] for m in mix)}
                                      for s in sorted(strata)},
            "rule": design.__doc__.split("\n\n")[0] if design.__doc__ else ""}


def make_codes(n: int, seed: int, length: int = 5) -> list[str]:
    rnd = random.Random(f"{seed}:codes")
    out: list[str] = []
    while len(out) < n:
        c = "".join(rnd.choice(CODE_ALPHABET) for _ in range(length))
        if c not in out:
            out.append(c)
    return out


# ---------------------------------------------------------------------------------------------------------- audio
_Q_LINE = re.compile(r"^Q:.*\n?", re.M)
_Q_INLINE = re.compile(r"\[Q:[^\]]*\]")


def strip_tempo(abc: str) -> str:
    return _Q_INLINE.sub("", _Q_LINE.sub("", abc))


def excerpt_notes(notes: list[list], measures: list[list], tempo_bpm: float | None, prompt_bars: int | None,
                  p: dict) -> tuple[list[tuple[int, int, int, int]], int, bool, int]:
    """(notes as (on_ms, off_ms, pitch, staff) at the panel tempo, window length ms, cut?, start in score ms)."""
    scale = (tempo_bpm or 120.0) / p["tempo_qpm"]
    start = 0
    if prompt_bars:
        if len(measures) <= int(prompt_bars):
            raise ValueError(f"the piece has no bar after its {prompt_bars}-bar prompt")
        start = int(measures[int(prompt_bars)][2])
    win = int(p["seconds"] * 1000)
    out = []
    for _nid, on, off, pitch, staff in notes:
        a = (on - start) * scale
        b = (off - start) * scale
        if a < 0 or a >= win:
            continue
        out.append((int(round(a)), int(round(min(b, win))), int(pitch), int(staff)))
    if not out:
        raise ValueError("no playable notes in the excerpt window")
    last = max(o[1] for o in out)
    cut = any((off - start) * scale > win for _n, on, off, _p, _s in notes if (on - start) >= 0) or \
        any((on - start) * scale >= win for _n, on, _o, _p, _s in notes)
    return sorted(out), (win if cut else last), cut, start


# Amendment 3 (docs/v2/amendments.json A3, main d83a35d): judge 2's renders use fluidsynth 2.6.0 with this SoundFont.
# tinysoundfont 0.3.7 played MuseScore_General's piano wrongly (velocity 71-100 ~20 dB down at C4, treble 25-35 dB low;
# scripts/check_renderer.py).
JUDGE2_SYNTH = "fluidsynth 2.6.0"
JUDGE2_SF_SHA256 = "ee51d2c4b1525e70f19a45909c4fd7a2e26d91d115fa89dbf5a6bc413d8b9bf3"
FLUID_GAIN = 0.5  # master gain into 16-bit; a clipped render is redone at half gain; loudness normalisation follows


def fluidsynth_version() -> str:
    """"fluidsynth <x.y.z>" of the binary on PATH, or "" when there is none."""
    exe = shutil.which("fluidsynth")
    if not exe:
        return ""
    out = subprocess.run([exe, "--version"], capture_output=True, text=True).stdout
    m = re.search(r"version\s+(\d+\.\d+\.\d+)", out)
    return f"fluidsynth {m.group(1)}" if m else "fluidsynth ?"


def renderer_version() -> str:
    return f"{fluidsynth_version() or 'fluidsynth (missing)'} (reverb and chorus off)"


RENDER_CODE = ("studio/src", "studio/pyproject.toml", "studio/uv.lock")


def render_code() -> dict:
    """The render code's commit for the manifest (eval's runner checks it): HEAD of the repository holding this
    package, and whether the render code (RENDER_CODE paths) differs from that commit. A dirty tree is reported, so
    the commit names the code that ran only when "clean" is true."""
    here = Path(__file__).resolve().parent
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True,
                             check=True).stdout.strip()
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=top, capture_output=True, text=True,
                             check=True).stdout.strip()
        st = subprocess.run(["git", "status", "--porcelain", "--", *RENDER_CODE], cwd=top, capture_output=True,
                            text=True, check=True).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError) as e:
        return {"commit": None, "clean": False, "error": f"git: {e}"}
    return {"commit": sha, "clean": not st, "paths": list(RENDER_CODE), "dirty": [x[3:] for x in st]}


def _vlq(n: int) -> bytes:
    b = [n & 0x7F]
    n >>= 7
    while n:
        b.insert(0, (n & 0x7F) | 0x80)
        n >>= 7
    return bytes(b)


def notes_midi(notes: list[tuple[int, int, int, int]], end_ms: int, program: int, velocity: int) -> bytes:
    """A format-0 MIDI file at 120 qpm, 480 ticks per quarter (960 ticks per second, so times stay in ms): one channel
    per staff (never the drum channel), each with bank 0 / `program`, volume 100, expression 127, centred, reverb and
    chorus sends 0; every note at `velocity`. A note ends a hair early so a repeated pitch re-strikes."""
    tps = 0.96  # ticks per ms
    chan, c = {}, 0
    for st in sorted({n[3] for n in notes}):
        if c == 9:
            c += 1
        chan[st] = c % 16
        c += 1
    ev: list[tuple[int, int, bytes]] = [(0, 0, b"\xff\x51\x03\x07\xa1\x20")]  # tempo 500,000 us per quarter
    for ch in sorted(set(chan.values())):
        for cc, v in ((0, 0), (32, 0), (7, 100), (11, 127), (10, 64), (91, 0), (93, 0)):
            ev.append((0, 0, bytes([0xB0 | ch, cc, v])))
        ev.append((0, 0, bytes([0xC0 | ch, program])))
    for on, off, pitch, st in notes:
        a = int(round(on * tps))
        b = max(a + 2, int(round(off * tps)) - 1)
        ev.append((a, 2, bytes([0x90 | chan[st], pitch, velocity])))
        ev.append((b, 1, bytes([0x80 | chan[st], pitch, 0])))
    ev.sort(key=lambda e: (e[0], e[1]))
    trk, t = b"", 0
    for tick, _, msg in ev:
        trk += _vlq(tick - t) + msg
        t = tick
    trk += _vlq(max(0, int(round(end_ms * tps)) - t)) + b"\xff\x2f\x00"
    return b"MThd" + struct.pack(">IHHH", 6, 0, 1, 480) + b"MTrk" + struct.pack(">I", len(trk)) + trk


def render_wave(notes: list[tuple[int, int, int, int]], length_ms: int, p: dict, sf: Path) -> np.ndarray:
    """fluidsynth (Amendment 3; REPORT.md section 6's SoundFont): every staff on its own channel with the same piano
    preset (bank 0, program p["program"]), centred, every note at velocity p["velocity"], reverb and chorus off.
    Returns mono float32 at SR, length_ms + tail + 0.5 s long."""
    import tempfile
    import wave

    exe = shutil.which("fluidsynth")
    if not exe:
        raise RuntimeError("fluidsynth not found (Amendment 3 renders with fluidsynth 2.6.0)")
    n = int((length_ms / 1000 + p["tail_s"] + 0.5) * SR)
    gain = FLUID_GAIN
    with tempfile.TemporaryDirectory() as t:
        mid, wav = Path(t) / "x.mid", Path(t) / "x.wav"
        mid.write_bytes(notes_midi(notes, int(n / SR * 1000), int(p["program"]), int(p["velocity"])))
        for _ in range(4):
            subprocess.run([exe, "-ni", "-q", "-R", "0", "-C", "0", "-g", str(gain), "-r", str(SR), "-T", "wav",
                            "-O", "s16", "-F", str(wav), str(sf), str(mid)], check=True, capture_output=True)
            with wave.open(str(wav)) as w:
                ch = w.getnchannels()
                raw = np.frombuffer(w.readframes(w.getnframes()), "<i2")
            if not len(raw) or int(np.abs(raw.astype(np.int32)).max()) < 32767:
                break
            gain /= 2  # clipped: render again quieter (deterministic, so the same piece always lands on the same gain)
        x = raw.astype(np.float32) / 32768.0
    x = x.reshape(-1, ch).mean(axis=1)
    out = np.zeros(n, np.float32)
    out[:min(n, len(x))] = x[:n]
    return out


def finish(x: np.ndarray, length_ms: int, cut: bool, p: dict) -> np.ndarray:
    end = int(SR * (length_ms / 1000 + (0 if cut else p["tail_s"])))
    x = x[:end]
    if len(x) < end:
        x = np.pad(x, (0, end - len(x)))
    if cut:
        f = min(len(x), int(SR * p["fade_s"]))
        x[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
    else:
        f = min(len(x), int(SR * 0.05))
        x[-f:] *= np.linspace(1.0, 0.0, f, dtype=np.float32)
    return x


def encode_mp3(x: np.ndarray, out: Path, lufs: float, wav_rate: int = 0) -> None:
    """Loudness-normalise once, then write the mp3 (44.1 kHz, for listening) and, with wav_rate, a lossless mono
    16-bit WAV at that rate next to it (same name, .wav): both from the same normalised signal, in one ffmpeg run."""
    ff = shutil.which("ffmpeg")
    if not ff:
        raise FileNotFoundError("ffmpeg not found on PATH")
    peak = float(np.max(np.abs(x))) or 1.0
    x = (x / peak * 0.9).astype(np.float32)
    tmp = out.with_name(f".{out.name}.{os.getpid()}.part.mp3")
    wav = out.with_suffix(".wav")
    tmpw = out.with_name(f".{wav.name}.{os.getpid()}.part.wav")
    norm = f"loudnorm=I={lufs}:TP=-1.5:LRA=11"
    graph = f"[0:a]{norm},asplit=2[m][w];[m]aresample={SR}[mo];[w]aresample={int(wav_rate)}[wo]" if wav_rate \
        else f"[0:a]{norm},aresample={SR}[mo]"
    cmd = [ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
           "-filter_complex", graph, "-map", "[mo]", "-ac", "1", "-c:a", "libmp3lame", "-q:a", "4",
           "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-id3v2_version", "0",
           "-write_id3v1", "0", str(tmp)]
    if wav_rate:
        cmd += ["-map", "[wo]", "-ac", "1", "-c:a", "pcm_s16le", "-map_metadata", "-1", "-fflags", "+bitexact",
                "-flags:a", "+bitexact", "-f", "wav", str(tmpw)]
    subprocess.run(cmd, input=x.tobytes(), check=True)
    tmp.replace(out)
    if wav_rate:
        tmpw.replace(wav)


LINEAR_PEAK_CAP_DBTP = 0.0  # judge-2 linear mode: the true-peak ceiling (director's ruling on Amendment 3)


def _ffmpeg() -> str:
    ff = shutil.which("ffmpeg")
    if not ff:
        raise FileNotFoundError("ffmpeg not found on PATH")
    return ff


def resample(x: np.ndarray, rate: int) -> np.ndarray:
    """The mono float signal at SR, resampled to rate by ffmpeg's aresample (as encode_mp3 does), still float."""
    cmd = [_ffmpeg(), "-hide_banner", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
           "-af", f"aresample={int(rate)}", "-ac", "1", "-f", "f32le", "-"]
    r = subprocess.run(cmd, input=np.ascontiguousarray(x, dtype=np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def k_weighting(rate: int) -> list[tuple[list[float], list[float]]]:
    """ITU-R BS.1770-4 K-weighting at any rate: the high shelf and the high pass as biquads from their analog
    prototypes (the parameters libebur128 uses; at 48 kHz they give the standard's coefficients)."""
    k = math.tan(math.pi * 1681.974450955533 / rate)
    q, vh = 0.7071752369554196, 10 ** (3.999843853973347 / 20)
    vb = vh ** 0.4996667741545416
    a0 = 1 + k / q + k * k
    shelf = ([(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0],
             [1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0])
    k = math.tan(math.pi * 38.13547087602444 / rate)
    q = 0.5003270373238773
    a0 = 1 + k / q + k * k
    return [shelf, ([1.0, -2.0, 1.0], [1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0])]


def integrated_lufs(y: np.ndarray, rate: int) -> float:
    """ITU-R BS.1770-4 integrated loudness of a mono signal (LUFS): K-weighted, 400 ms blocks every 100 ms, the
    absolute gate at -70 LUFS and the relative gate 10 LU below the absolutely gated level. Computed exactly (no
    histogram), so a gain of g dB moves it by exactly g LU while no block crosses the absolute gate."""
    from scipy.signal import lfilter
    z = np.asarray(y, dtype=np.float64)
    for b, a in k_weighting(rate):
        z = lfilter(b, a, z)
    n, hop = int(round(0.4 * rate)), int(round(0.1 * rate))
    if len(z) < n:
        return float("-inf")
    c = np.concatenate([[0.0], np.cumsum(z * z)])
    starts = np.arange(0, len(z) - n + 1, hop)
    ms = (c[starts + n] - c[starts]) / n
    with np.errstate(divide="ignore"):
        lj = -0.691 + 10 * np.log10(ms)
    g = ms[lj >= -70.0]
    if not len(g):
        return float("-inf")
    rel = -0.691 + 10 * math.log10(float(np.mean(g))) - 10.0
    g = ms[(lj >= -70.0) & (lj >= rel)]
    return -0.691 + 10 * math.log10(float(np.mean(g)))


def ebur128(src, rate: int | None = None) -> tuple[float, float]:
    """ffmpeg's ebur128 reading: (integrated LUFS, true peak dBTP), of a WAV file (a Path) or a mono float signal at
    rate. Its integrated value comes from a 0.01 LU histogram (a cross-check here, steps of ~0.03 LU); its true peak
    (oversampled, the running maximum, to 0.001 linear) is the one the linear mode caps."""
    cmd = [_ffmpeg(), "-hide_banner", "-nostats", "-loglevel", "error"]
    data = None
    if isinstance(src, (str, Path)):
        cmd += ["-i", str(src)]
    else:
        cmd += ["-f", "f32le", "-ar", str(int(rate)), "-ac", "1", "-i", "-"]
        data = np.ascontiguousarray(src, dtype=np.float32).tobytes()
    cmd += ["-af", "ebur128=peak=true:metadata=1,ametadata=mode=print:file=-", "-f", "null", "-"]
    txt = subprocess.run(cmd, input=data, capture_output=True, check=True).stdout.decode()
    i = re.findall(r"lavfi\.r128\.I=(\S+)", txt)
    tp = re.findall(r"lavfi\.r128\.true_peak=(\S+)", txt)
    if not i or not tp:
        raise ValueError("ebur128 gave no reading (too short?)")
    peak = float(tp[-1])
    return float(i[-1]), (20 * math.log10(peak) if peak > 0 else float("-inf"))


def read_wav16(path: Path) -> tuple[np.ndarray, int]:
    import wave
    with wave.open(str(path)) as w:
        if w.getsampwidth() != 2 or w.getnchannels() != 1:
            raise ValueError(f"{path}: not mono 16-bit PCM")
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2") / 32768.0, w.getframerate()


def measure_loudness(path: Path) -> tuple[float, float]:
    """A written WAV's (integrated loudness, BS.1770-4 exact; true peak, ffmpeg ebur128)."""
    y, rate = read_wav16(path)
    return integrated_lufs(y, rate), ebur128(path)[1]


def _write_wav16(y: np.ndarray, out: Path, rate: int) -> int:
    """Mono 16-bit PCM WAV, plain rounding (no dither); returns how many samples hit full scale (clipped)."""
    import wave
    s = np.round(np.asarray(y, dtype=np.float64) * 32768.0)
    clipped = int(np.count_nonzero((s > 32767) | (s < -32768)))
    q = np.clip(s, -32768, 32767).astype("<i2")
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(rate))
        w.writeframes(q.tobytes())
    return clipped


def write_linear_wav(x: np.ndarray, out: Path, target_lufs: float, rate: int,
                     peak_cap_dbtp: float = LINEAR_PEAK_CAP_DBTP) -> dict:
    """Judge-2 linear mode: one plain gain to the target integrated loudness, no loudnorm, compressor or limiter.
    Pass 1 measures the signal (resampled to rate): integrated loudness by BS.1770-4 (integrated_lufs), true peak by
    ffmpeg ebur128; the gain is target - measured, or, if that would take the true peak above the cap, the gain that
    reaches the cap (peak_limited). Pass 2 measures the written file; a residual over 0.002 LU, or a true peak over
    the cap, is corrected by the same rule and the file written again (at most 3 times). gain_db is the gain of the
    file as written; ffmpeg_lufs is ffmpeg's own integrated reading of it (cross-check)."""
    y = resample(x, rate)
    l0, t0 = integrated_lufs(y, rate), ebur128(y, rate)[1]
    if not math.isfinite(l0):
        raise ValueError(f"no integrated loudness to scale ({l0} LUFS)")
    gain, limited = target_lufs - l0, False
    if t0 + gain > peak_cap_dbtp:
        gain, limited = peak_cap_dbtp - t0, True
    tmp = out.with_name(f".{out.name}.{os.getpid()}.part.wav")
    for it in range(4):
        clipped = _write_wav16(y * 10 ** (gain / 20), tmp, rate)
        lufs, tp = measure_loudness(tmp)
        step = 0.0 if limited else target_lufs - lufs
        if tp + step > peak_cap_dbtp + 0.001:
            step, limited = peak_cap_dbtp - tp, True
        if abs(step) < 0.002 or it == 3:
            break
        gain += step
    ff = ebur128(tmp)[0]
    tmp.replace(out)
    return {"loudness_mode": "linear", "gain_db": round(gain, 4), "lufs": round(lufs, 3), "true_peak_dbtp": round(tp, 3),
            "peak_limited": limited, "clipped_samples": clipped, "ffmpeg_lufs": ff, "source_lufs": round(l0, 3),
            "source_true_peak_dbtp": round(t0, 3), "passes": it + 1, "target_lufs": target_lufs,
            "peak_cap_dbtp": peak_cap_dbtp}


def render_excerpt(e: dict, out: Path, p: dict, sf: Path) -> dict:
    """Render one excerpt to out (mp3; in judge-2 linear mode only the WAV next to it). Returns facts for the key:
    duration, start bar time, cut, staves, and in linear mode the gain and measured loudness."""
    from .engrave import engrave
    from .load import load_text

    if e.get("error"):
        raise ValueError(e["error"])
    real = e["kind"] in ("anchor", "corpus")  # real music, carried inline as ABC
    if not real:
        P.guard_path(Path(e["path"]))  # a run with "unseen" rows is refused (v2 protocol)
    text = e["abc"] if real else Path(e["path"]).read_text(encoding="utf-8", errors="replace")
    src = load_text(strip_tempo(text), ".abc", tolerant=not real)
    eng = engrave(src, draw=False, lyrics=False, words=False)
    notes, length, cut, start = excerpt_notes(eng.audio_notes, eng.measures, eng.tempo_bpm, e.get("prompt_bars"), p)
    x = render_wave(notes, length, p, sf)
    x = finish(x, length, cut, p)
    loud = {}
    if p.get("judge2_linear"):  # the judge-2 linear mode (no mp3, no loudnorm); the panel path below is unchanged
        loud = write_linear_wav(x, out.with_suffix(".wav"), float(p["loudness_lufs"]), int(p["wav_rate"]))
    else:
        encode_mp3(x, out, p["loudness_lufs"], int(p.get("wav_rate") or 0))
    return {"duration_s": round(len(x) / SR, 2), "played_s": round(length / 1000, 2), "cut": cut,
            "score_start_ms": start, "notes": len(notes),
            "staves": len({n[3] for n in notes}), "score_tempo_bpm": eng.tempo_bpm, **loud}


def _render_job(job: tuple) -> tuple[str, dict]:
    e, out, p, sf, limit = job
    import signal

    def _alarm(*_):
        raise TimeoutError(f"rendering took over {limit} s")
    if limit:
        signal.signal(signal.SIGALRM, _alarm)
        signal.setitimer(signal.ITIMER_REAL, limit, 5)
    t0 = time.time()
    try:
        facts = render_excerpt(e, Path(out), p, Path(sf))
        facts["render_s"] = round(time.time() - t0, 1)
        return e["code"], facts
    except Exception as ex:  # noqa: BLE001 - listed in the key, left out of the design
        return e["code"], {"error": f"{type(ex).__name__}: {ex}"}
    finally:
        if limit:
            signal.setitimer(signal.ITIMER_REAL, 0)


def judge_list(path: Path, frozen_dir: Path | None, final_generation: int | None,
               check_freeze: bool = True, inline_real: bool = False) -> list[dict]:
    """Excerpts for the automated judges from eval's list (JSONL, eval chooses the rows: e.g. the first 100 by
    sample_id within the analysis population, per arm). A row names a generated piece by "run" (dir) + "sample_id",
    or a real piece by "corpus" (JSONL) + "id"; "arm", "experiment" and "group" are carried through. Every run is
    name-guarded, refused if any row is "unseen", and freeze-checked for the listed pieces; a prompted sample keeps
    its prompt check, and its excerpt starts after the prompt."""
    rows = [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]
    out: list[dict] = []
    by_run: dict[str, list[dict]] = {}
    corpora: dict[str, dict] = {}
    P.refuse_unseen(rows, path)  # a list row marked unseen (v2 prereg section 0.6); runs are checked below
    for i, r in enumerate(rows):  # inline music carrying the sampler's unseen mark
        P.refuse_marked(r.get("abc"), f"{path}:{i + 1}")
    for i, r in enumerate(rows):
        if r.get("run"):
            by_run.setdefault(str(r["run"]), []).append(r)
        elif inline_real and r.get("abc") and r.get("key"):
            continue  # real music carried inline (eval's render request): declared real by the caller (--inline-real)
        elif r.get("corpus"):
            if r["corpus"] not in corpora:
                corpora[r["corpus"]] = {json.loads(x)["id"]: json.loads(x) for x in
                                        Path(r["corpus"]).read_text(encoding="utf-8").splitlines() if x.strip()}
        else:
            raise ValueError(f"{path}:{i + 1}: a row needs run + sample_id or corpus + id"
                             + (" (or key + abc with --inline-real)" if not inline_real else " or key + abc"))
    index: dict[str, dict] = {}
    for run_s, rs in by_run.items():
        run = Path(run_s)
        for r in rs:
            guard_run(run, str(r.get("arm") or ""), final_generation)
        meta = {str(x["sample_id"]): x for x in P.read_index(run)}  # refuses "unseen" runs
        missing = [str(r["sample_id"]) for r in rs if str(r["sample_id"]) not in meta]
        if missing:
            raise ValueError(f"{run.name}: not in its index: {missing[:5]}")
        if check_freeze:
            ok, msg = P.freeze_status(run, [meta[str(r["sample_id"])] for r in rs], frozen_dir)
            if not ok:
                raise GuardError(f"{run.name}: {msg}")
        prompts: dict = {}
        if any(meta[str(r["sample_id"])].get("prompt_bars") for r in rs):
            files = sorted(run.parent.glob("gen-*-prompts/*.jsonl"))
            prompts = P.read_prompts(files) if files else {}
        index[run_s] = {"meta": meta, "prompts": prompts}
    for i, r in enumerate(rows):
        base = {k: r.get(k) for k in ("arm", "experiment", "group") if r.get(k) is not None}
        if r.get("run"):
            run, sid = Path(str(r["run"])), str(r["sample_id"])
            m = index[str(r["run"])]["meta"][sid]
            e = {**base, "key": f"{run.name}/{sid}", "file": re.sub(r"[^A-Za-z0-9._-]+", "_", f"{run.name}__{sid}"),
                 "kind": "model", "run": str(run), "sample_id": sid,
                 "path": str(P.samples_dir(run) / f"{sid}.abc"), "prompt_bars": m.get("prompt_bars")}
            if m.get("prompt_bars"):
                why = P.check_prompt(m, run, index[str(r["run"])]["prompts"])
                if why:
                    e["error"] = f"prompt not located ({why}): the excerpt cannot start after it"
        elif inline_real and r.get("abc") and r.get("key"):
            k = str(r["key"])
            e = {**base, "key": k, "kind": "corpus", "abc": r["abc"], "prompt_bars": None, "inline": True,
                 "file": re.sub(r"[^A-Za-z0-9._-]+", "_", k)[:120] + "_" + hashlib.sha1(k.encode()).hexdigest()[:8]}
        else:
            rec = corpora[r["corpus"]].get(r["id"])
            if rec is None:
                raise ValueError(f"{path}:{i + 1}: {r['id']} is not in {r['corpus']}")
            P.refuse_unseen([rec], f"{r['corpus']} ({r['id']})")
            P.refuse_marked(rec.get("abc"), f"{r['corpus']} ({r['id']})")
            e = {**base, "key": f"corpus/{r['id']}", "kind": "corpus", "id": r["id"], "year": rec.get("year"),
                 "abc": rec["abc"], "prompt_bars": None,
                 "file": re.sub(r"[^A-Za-z0-9._-]+", "_", f"corpus__{r['id']}")[:150]}
        e["code"] = e["file"]
        e.setdefault("stratum", " ".join(str(x) for x in (r.get("experiment"), r.get("group") or r.get("arm")) if x))
        out.append(e)
    if len({e["file"] for e in out}) != len(out):
        raise ValueError("two list rows map to the same excerpt")
    return out


def render_all(excerpts: list[dict], audio_dir: Path, p: dict, sf: Path, jobs: int, limit: int, log=print) -> None:
    import concurrent.futures as cf
    import multiprocessing as mp

    audio_dir.mkdir(parents=True, exist_ok=True)
    todo = [(e, str(audio_dir / f"{e['code']}.mp3"), p, str(sf), limit) for e in excerpts]
    by_code = {e["code"]: e for e in excerpts}
    if jobs <= 1:
        results = map(_render_job, todo)
    else:
        ex = cf.ProcessPoolExecutor(max_workers=jobs, mp_context=mp.get_context("fork"))
        results = ex.map(_render_job, todo)
    for code, facts in results:
        by_code[code].update(facts)
        e = by_code[code]
        log(f"{'ok  ' if 'error' not in facts else 'FAIL'} {code} {e['stratum']:<22} "
            f"{facts.get('duration_s', '')}{'s' if 'duration_s' in facts else facts.get('error', '')}")
    if jobs > 1:
        ex.shutdown()


# ---------------------------------------------------------------------------------------------------------- pages
def forbidden_hits(text: str) -> list[str]:
    low = text.lower()
    return [w for w in FORBIDDEN if re.search(w, low)]


def rater_page(rater: str, codes: list[str], build: str, test_build: bool) -> str:
    data = {"rater": rater, "build": build, "items": [{"code": c, "src": f"audio/{c}.mp3"} for c in codes],
            "test": test_build}
    tpl = (WEB / "panel.html").read_text(encoding="utf-8")
    css = (WEB / "panel.css").read_text(encoding="utf-8")
    js = (WEB / "panel.js").read_text(encoding="utf-8")
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    return (tpl.replace("/*CSS*/", css).replace("/*JS*/", js).replace("/*DATA*/", blob)
            .replace("{{N}}", str(len(codes))).replace("{{RATER}}", html.escape(rater)))


def write_bundles(raters: list[dict], audio_dir: Path, out: Path, build: str, test_build: bool) -> list[Path]:
    root = out / "raters"
    if root.exists():
        shutil.rmtree(root)
    made = []
    for r in raters:
        d = root / r["rater"]
        (d / "audio").mkdir(parents=True)
        page = rater_page(r["rater"], r["codes"], build, test_build)
        hits = forbidden_hits(page)
        if hits:
            raise RuntimeError(f"rater page {r['rater']} contains words that could hint at the study: {hits}")
        (d / "index.html").write_text(page, encoding="utf-8")
        for c in r["codes"]:
            shutil.copyfile(audio_dir / f"{c}.mp3", d / "audio" / f"{c}.mp3")
        z = root / f"{r['rater']}.zip"
        with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:
            for f in sorted(d.rglob("*")):
                if f.is_file():
                    zi = zipfile.ZipInfo(f"{r['rater']}/{f.relative_to(d).as_posix()}", date_time=(2026, 1, 1, 0, 0, 0))
                    zf.writestr(zi, f.read_bytes())
        made.append(d)
    return made


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

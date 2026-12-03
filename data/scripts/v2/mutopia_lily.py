"""FRAME A7 (Mutopia option B): compile every frame-eligible Mutopia piece with GNU LilyPond 2.24.3 and the event
listener, lay the events out as MusicXML (mtdata.lily_events), and run the gates. Failures are excluded, never repaired.

  .venv/bin/python -I scripts/v2/mutopia_lily.py [--limit N] [--jobs J] [--salt mutopia-a7] [--out work/v2/mutopia_lily]

Per piece (hash order of the piece path, salt given): copy the piece folder to <out>/<key>/src (raw data is never
touched), `convert-ly -e` the main file (syntax upgrade only), `lilypond -dno-print-pages
-dinclude-settings=scripts/v2/lily/mt-events.ly`, then per \\score (movement):
  * layout: mtdata.lily_events.to_musicxml (refusals raise and exclude the movement);
  * gate 1, independent pitch-duration check: for every MIDI pitch, the total sounding length in LilyPond's event log
    equals the total in the MusicXML as music21 reads it (exact fractions; barline splits do not change it);
  * gate 2, the v1.4.2 canonical ABC (mtdata.abc.score_to_abc) and its decoder round trip;
  * gate 3, the v1.4.2 metre and tuplet grammar checks (no M:x/32|64|128, no tuplet of 10 or more).
Writes <out>/<key>/DONE (JSON) and <out>/<key>/mvtN.xml for movements that pass; summary in <out>/summary.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(DATA, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame_lib as F  # noqa: E402

LB = os.path.join(DATA, ".venv/lib/python3.12/site-packages/lilypond-binaries/bin")
LISTENER = os.path.join(DATA, "scripts/v2/lily/mt-events.ly")
CENSUS = os.path.join(DATA, "reports/v2/frame/mutopia_census.csv")


def pitch_durations_events(mov) -> Counter:
    from mtdata.lily_events import _q
    c: Counter = Counter()
    for e in mov.events:
        if e.tag == "N":
            o, s, a = int(e.f[0]), int(e.f[1]), _q(e.f[2])
            midi = 60 + 12 * o + [0, 2, 4, 5, 7, 9, 11][s] + int(a * 2)
            c[midi] += _q(e.f[6])
    return c


def pitch_durations_score(score) -> Counter:
    c: Counter = Counter()
    for n in score.flatten().notes:
        if n.duration.isGrace:
            continue
        for p in n.pitches:
            c[p.midi] += Fraction(n.duration.quarterLength).limit_denominator(100000) / 4
    return c


_INC = re.compile(r'\\include\s+"([^"]+)"')


def main_file(folder: str, census_main: str) -> str:
    """The file to compile: a .ly in the piece folder that no other .ly there includes and that holds a \\score or
    \\book (Mutopia keeps the header or the parts in included files). Ties: the one including the census file."""
    lys = [f for f in sorted(os.listdir(folder)) if f.endswith(".ly")]
    text = {f: open(os.path.join(folder, f), encoding="utf-8", errors="replace").read() for f in lys}
    included = {os.path.basename(i) for t in text.values() for i in _INC.findall(t)}
    cands = [f for f in lys if f not in included and re.search(r"\\(score|book)\b", text[f])]
    if not cands:
        return census_main
    if len(cands) > 1:
        inc = [f for f in cands if census_main in {os.path.basename(i) for i in _INC.findall(text[f])}]
        if census_main in cands:
            return census_main
        if inc:
            return inc[0]
    return cands[0]


def one(r: dict, out_root: str) -> dict:
    from music21 import converter

    from mtdata.abc import CanonError, roundtrip_ok, score_to_abc
    from mtdata.lily_events import LilyEventsError, event_note_count, parse, to_musicxml
    key = hashlib.sha1(r["piece"].encode()).hexdigest()[:12]
    d = os.path.join(out_root, key)
    if os.path.exists(os.path.join(d, "DONE")):
        return json.load(open(os.path.join(d, "DONE")))
    shutil.rmtree(d, ignore_errors=True)
    src = os.path.join(d, "src")
    shutil.copytree(os.path.dirname(os.path.join(DATA, r["main"])), src, symlinks=False)
    main = main_file(src, os.path.basename(r["main"]))
    env = dict(os.environ, GUILE_AUTO_COMPILE="0")
    res = {"piece": r["piece"], "key": key, "main": main, "status": "", "movements": []}
    t0 = time.time()
    try:
        subprocess.run([os.path.join(LB, "convert-ly"), "-e", main], cwd=src, env=env, capture_output=True,
                       timeout=300)
        p = subprocess.run([os.path.join(LB, "lilypond"), "-dno-print-pages", f"-dinclude-settings={LISTENER}",
                            "-o", "out", main], cwd=src, env=env, capture_output=True, text=True, timeout=900)
        ev = os.path.join(src, "out.mtev")
        if not os.path.exists(ev) or os.path.getsize(ev) == 0:
            tail = [ln for ln in (p.stderr or "").splitlines() if "error" in ln.lower()][-1:]
            res["status"] = "compile failed: " + (tail[0][:160] if tail else f"exit {p.returncode}")
            return res
        res["compile_exit"] = p.returncode
        movs = parse(open(ev, encoding="utf-8", errors="replace").read())
        if not movs:
            res["status"] = "no notes in event log"
            return res
        for i, m in enumerate(movs, 1):
            mv = {"mvt": i, "event_notes": event_note_count(m), "grace_dropped": m.grace_dropped}
            try:
                xml = to_musicxml(m)
            except LilyEventsError as exc:
                mv["status"] = f"layout refused: {exc}"[:160]
                res["movements"].append(mv)
                continue
            path = os.path.join(d, f"mvt{i}.xml")
            open(path, "w").write(xml)
            try:
                score = converter.parse(path, forceSource=True)
            except Exception as exc:  # noqa: BLE001
                mv["status"] = f"musicxml unreadable: {type(exc).__name__}"[:160]
                res["movements"].append(mv)
                continue
            if pitch_durations_events(m) != pitch_durations_score(score):
                mv["status"] = "gate 1: pitch-duration totals differ between LilyPond log and MusicXML"
                res["movements"].append(mv)
                continue
            try:
                abc, st = score_to_abc(score)
            except CanonError as exc:
                mv["status"] = f"canon: {exc}"[:160]
                res["movements"].append(mv)
                continue
            except Exception as exc:  # noqa: BLE001
                mv["status"] = f"canon error: {type(exc).__name__}: {exc}"[:160]
                res["movements"].append(mv)
                continue
            ok, why = roundtrip_ok(score, abc)
            if not ok:
                mv["status"] = f"gate 2: roundtrip: {why}"[:160]
            elif re.search(r"M:\d+/(?:32|64|128)\b", abc):
                mv["status"] = "gate 3: implausible meter"
            elif re.search(r"\(\d\d", abc):
                mv["status"] = "gate 3: tuplet of 10 or more notes"
            else:
                mv.update(status="pass", notes=st.notes, bars=st.bars, voices=st.voices)
                open(os.path.join(d, f"mvt{i}.abc"), "w").write(abc)
            if mv["status"] != "pass":
                os.remove(path)
            res["movements"].append(mv)
        n_pass = sum(m["status"] == "pass" for m in res["movements"])
        res["status"] = "pass" if n_pass == len(res["movements"]) else ("partial" if n_pass else "all movements failed")
    except subprocess.TimeoutExpired:
        res["status"] = "timeout"
    except Exception as exc:  # noqa: BLE001
        res["status"] = f"error: {type(exc).__name__}: {exc}"[:200]
    finally:
        res["secs"] = round(time.time() - t0, 1)
        shutil.rmtree(src, ignore_errors=True)   # the copied source is not kept; raw/ is the record
        os.makedirs(d, exist_ok=True)
        json.dump(res, open(os.path.join(d, "DONE"), "w"))
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--salt", default="mutopia-a7")
    ap.add_argument("--out", default=os.path.join(DATA, "work/v2/mutopia_lily"))
    a = ap.parse_args()
    rows = [r for r in csv.DictReader(open(CENSUS)) if r["status"].startswith("eligible")]
    rows.sort(key=lambda r: F.order(a.salt, r["piece"]))
    if a.limit:
        rows = rows[: a.limit]
    os.makedirs(a.out, exist_ok=True)
    with ProcessPoolExecutor(max_workers=a.jobs) as ex:
        res = list(ex.map(one, rows, [a.out] * len(rows)))
    c = Counter(r["status"].split(":")[0] for r in res)
    mv = Counter(m["status"].split(":")[0] for r in res for m in r.get("movements", []))
    reasons = Counter(m["status"][:70] for r in res for m in r.get("movements", []) if m["status"] != "pass")
    comp = Counter(r["status"][:80] for r in res if r["status"].startswith(("compile", "timeout", "error", "no notes")))
    out = {"pieces": len(res), "piece_status": dict(c), "movement_status": dict(mv),
           "movement_fail_reasons": dict(reasons.most_common(25)), "compile_fail_reasons": dict(comp.most_common(15)),
           "grace_dropped": sum(m.get("grace_dropped", 0) for r in res for m in r.get("movements", [])),
           "notes_admitted": sum(m.get("notes", 0) for r in res for m in r.get("movements", [])
                                 if m["status"] == "pass")}
    json.dump(out, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

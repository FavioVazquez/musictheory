"""Reading practice, the level catalogue and its item generators (owner via the director, 2026-11-29; interface:
handoff/plans/practice-interfaces.md section 2; levels: reading-practice-tool-spec.md 1.1 and 1.2):
src/studio/web/modules/practice-levels.js, checked in node against hand tables written apart from the code:
- the catalogue: every stable id present once, in teaching order, with its mode, clef and string keys;
- note items: 2,000 seeded draws per level, every one in its level's range and key rules (N1-N3 naturals, N4 sharps and
  flats without a key, N5 a key by sub-step with about 1 in 5 notes natural against it, grand on either staff);
- key items: the answer for all 15 major and 15 minor keys (hand table by number of sharps or flats);
- isRight (the written note: enharmonics are wrong; the octave only when asked) and progressOf (ready at 20 answers
  with 18 right).
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ROOT / "src/studio/web/modules/practice-levels.js"

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs node")

RNG = "const rng = (s => () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648)(SEED);"


def run(js: str, seed: int = 7):
    """Evaluate js in node with the levels module loaded as L and a seeded rng; returns what it prints as JSON."""
    assert LEVELS.exists(), LEVELS
    prog = (f"const L = require({json.dumps(str(LEVELS))});\n" + RNG.replace("SEED", str(seed)) +
            f"\nconst out = (() => {{ {js} }})();\nconsole.log(JSON.stringify(out));")
    r = subprocess.run(["node", "-e", prog], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


STEPS = "CDEFGAB"
dia = lambda s: int(s[-1]) * 7 + STEPS.index(s[0])  # noqa: E731  (C0 = 0)
nd = lambda n: n["oct"] * 7 + STEPS.index(n["step"])  # noqa: E731

IDS = (["treble-N1", "treble-N2", "treble-N3", "treble-N4", "treble-N5",
        "bass-N1", "bass-N2", "bass-N3", "bass-N4", "bass-N5",
        "grand-N1", "grand-N2", "grand-N3",
        "keys-K1", "keys-K2", "keys-K3", "keys-K4",
        "rhythm-R1", "rhythm-R2", "rhythm-R3", "rhythm-R4", "rhythm-R5", "rhythm-R6", "rhythm-R7"])

# the spec's ranges (1.1), by hand; N4 and N5 read over the N3 range
RANGE = {"treble": {"N1": ("E4", "F5"), "N2": ("C4", "A5"), "N3": ("A3", "C6")},
         "bass": {"N1": ("G2", "A3"), "N2": ("E2", "C4"), "N3": ("C2", "E4")}}
RANGE["treble"]["N4"] = RANGE["treble"]["N5"] = RANGE["treble"]["N3"]
RANGE["bass"]["N4"] = RANGE["bass"]["N5"] = RANGE["bass"]["N3"]

# a key's alterations by hand: sharps F C G D A E B, flats B E A D G C F
SHARPS, FLATS = "FCGDAEB", "BEADGCF"


def alters(fifths):
    return {s: 1 for s in SHARPS[:fifths]} if fifths > 0 else {s: -1 for s in FLATS[:-fifths]}


# the 15 major and 15 minor keys by number of sharps (+) or flats (-), by hand
MAJOR = {-7: "Cb", -6: "Gb", -5: "Db", -4: "Ab", -3: "Eb", -2: "Bb", -1: "F", 0: "C",
         1: "G", 2: "D", 3: "A", 4: "E", 5: "B", 6: "F#", 7: "C#"}
MINOR = {-7: "Ab", -6: "Eb", -5: "Bb", -4: "F", -3: "C", -2: "G", -1: "D", 0: "A",
         1: "E", 2: "B", 3: "F#", 4: "C#", 5: "G#", 6: "D#", 7: "A#"}
name = lambda a: a["step"] + {0: "", 1: "#", -1: "b"}[a["alter"]]  # noqa: E731


def test_catalogue():
    got = run("return L.LEVELS;")
    assert [x["id"] for x in got] == IDS
    assert len({x["id"] for x in got}) == len(IDS)
    for x in got:
        kind = x["id"].split("-")[0]
        assert x["mode"] == {"treble": "notes", "bass": "notes", "grand": "notes", "keys": "keys", "rhythm": "rhythm"}[kind], x
        if x["mode"] == "notes":
            assert x["clef"] == kind, x
        assert x["label_key"] == "practice.level." + x["id"], x
        assert x["describe_key"] == "practice.level." + x["id"] + ".describe", x


def draws(level, n=2000, history="[]", seed=7):
    return run(f"const h = {history}; const r = []; for (let i = 0; i < {n}; i++) r.push(L.noteItem({json.dumps(level)}, h, rng)); return r;", seed)


@pytest.mark.parametrize("clef", ["treble", "bass"])
@pytest.mark.parametrize("lv", ["N1", "N2", "N3"])
def test_naturals_in_range(clef, lv):
    got = draws(f"{clef}-{lv}")
    lo, hi = RANGE[clef][lv]
    for it in got:
        assert it["clef"] == clef and it["fifths"] == 0 and it["note"]["alter"] == 0, it
        assert dia(lo) <= nd(it["note"]) <= dia(hi), it
    assert {nd(it["note"]) for it in got} == set(range(dia(lo), dia(hi) + 1))  # every note of the level comes


@pytest.mark.parametrize("clef", ["treble", "bass"])
def test_n4_sharps_and_flats_no_key(clef):
    got = draws(f"{clef}-N4")
    lo, hi = RANGE[clef]["N4"]
    for it in got:
        n = it["note"]
        assert it["clef"] == clef and it["fifths"] == 0, it
        assert dia(lo) <= nd(n) <= dia(hi), it
        assert n["alter"] in (-1, 0, 1), it
        assert name(n) not in ("E#", "B#", "Cb", "Fb"), it  # the white-key enharmonics wait for N5's keys
    seen = {name(it["note"]) for it in got}
    assert {"F#", "C#", "Bb", "Eb", "G", "D"} <= seen, seen
    share = sum(it["note"]["alter"] != 0 for it in got) / len(got)
    assert 0.4 <= share <= 0.8, share


def band_history(fifths, n_right, n_wrong=0, clef="treble"):
    """n answers to N5 items in a key of `fifths` (the note is the key's own tonic; only its key matters here)."""
    item = {"clef": clef, "note": {"step": "C", "alter": 0, "oct": 4}, "fifths": fifths}
    return [{"item": item, "ok": True}] * n_right + [{"item": item, "ok": False}] * n_wrong


def check_n5(got, clef, allowed_fifths):
    lo, hi = RANGE[clef]["N5"]
    nat = 0
    for it in got:
        n, f = it["note"], it["fifths"]
        assert it["clef"] == clef and f in allowed_fifths, it
        assert dia(lo) <= nd(n) <= dia(hi), it
        k = alters(f).get(n["step"], 0)
        assert n["alter"] == k or (n["alter"] == 0 and k != 0), it  # read in the key, or a natural against it
        nat += n["alter"] != k
    return nat / len(got)


@pytest.mark.parametrize("clef", ["treble", "bass"])
def test_n5_keys_by_substep(clef):
    # sub-step 1: one or two sharps or flats
    got = draws(f"{clef}-N5")
    share = check_n5(got, clef, {-2, -1, 1, 2})
    assert {it["fifths"] for it in got} == {-2, -1, 1, 2}
    assert 0.10 <= share <= 0.30, share
    # 17 of 20 right is not yet enough to move on
    got = draws(f"{clef}-N5", 400, json.dumps(band_history(2, 17, 3, clef)))
    check_n5(got, clef, {-2, -1, 1, 2})
    # 18 of the last 20 right at sub-step 1: three or four
    got = draws(f"{clef}-N5", history=json.dumps(band_history(-1, 18, 2, clef)))
    share = check_n5(got, clef, {-4, -3, 3, 4})
    assert {it["fifths"] for it in got} == {-4, -3, 3, 4}
    assert 0.10 <= share <= 0.30, share
    # and 20 right at sub-step 2 after that: all 15 keys
    got = draws(f"{clef}-N5", 3000, json.dumps(band_history(1, 20, 0, clef) + band_history(-4, 20, 0, clef)))
    share = check_n5(got, clef, set(range(-7, 8)))
    assert {it["fifths"] for it in got} == set(range(-7, 8))
    assert 0.10 <= share <= 0.30, share
    # in seven sharps every letter is sharp: E# and B# are read there
    assert {"E#", "B#"} <= {name(it["note"]) for it in got if it["fifths"] == 7}


@pytest.mark.parametrize("lv", ["N1", "N2", "N3"])
def test_grand_either_staff(lv):
    got = draws(f"grand-{lv}")
    for it in got:
        assert it["clef"] in ("treble", "bass") and it["fifths"] == 0 and it["note"]["alter"] == 0, it
        lo, hi = RANGE[it["clef"]][lv]
        assert dia(lo) <= nd(it["note"]) <= dia(hi), it
    t = sum(it["clef"] == "treble" for it in got) / len(got)
    assert 0.4 <= t <= 0.6, t


def test_misses_come_back_sooner():
    hist = [{"item": {"clef": "treble", "note": {"step": "F", "alter": 1, "oct": 4}, "fifths": 0}, "ok": False}] * 10
    hist += [{"note": {"step": "G", "alter": 0, "oct": 4}, "ok": False}] * 10  # the core's {note, ok} form too
    got = draws("treble-N4", 4000, json.dumps(hist), seed=11)
    fs = sum(name(it["note"]) == "F#" and it["note"]["oct"] == 4 for it in got) / len(got)
    g = sum(name(it["note"]) == "G" and it["note"]["oct"] == 4 for it in got) / len(got)
    base = draws("treble-N4", 4000, seed=11)
    fs0 = sum(name(it["note"]) == "F#" and it["note"]["oct"] == 4 for it in base) / len(base)
    assert fs > 3 * fs0 and g > 3 * fs0 and fs <= 0.5, (fs, g, fs0)


def test_key_answers_all_30():
    got = run("const r = {}; for (const id of ['keys-K1', 'keys-K2', 'keys-K3', 'keys-K4']) { r[id] = [];"
              " for (let i = 0; i < 2000; i++) r[id].push(L.keyItem(id, [], rng)); } return r;")
    for id_, items in got.items():
        for it in items:
            table = MAJOR if it["mode"] == "major" else MINOR
            assert name(it["answer"]) == table[it["fifths"]], it
            assert it["clef"] in ("treble", "bass"), it
    k1, k2, k3, k4 = (got[f"keys-K{i}"] for i in (1, 2, 3, 4))
    assert {it["fifths"] for it in k1} == set(range(-3, 4)) and {it["mode"] for it in k1} == {"major"}
    assert {it["fifths"] for it in k2} == set(range(-7, 8)) and {it["mode"] for it in k2} == {"major"}
    assert {it["fifths"] for it in k3} == set(range(-7, 8)) and {it["mode"] for it in k3} == {"minor"}
    assert {(it["fifths"], it["mode"]) for it in k4} == {(f, m) for f in range(-7, 8) for m in ("major", "minor")}
    for items in (k1, k2, k3, k4):
        assert {it["clef"] for it in items} == {"treble", "bass"}
    # spot checks from the hand table, spelled out
    assert any(it["fifths"] == 3 and name(it["answer"]) == "A" for it in k2)
    assert any(it["fifths"] == 3 and name(it["answer"]) == "F#" for it in k3)
    assert any(it["fifths"] == -6 and name(it["answer"]) == "Gb" for it in k2)
    assert any(it["fifths"] == -6 and name(it["answer"]) == "Eb" for it in k3)


def test_key_misses_come_back_sooner():
    hist = [{"item": {"clef": "treble", "fifths": 5, "mode": "major", "answer": {"step": "B", "alter": 0}}, "ok": False}] * 5
    got = run("const h = %s; let b = 0; for (let i = 0; i < 3000; i++) { const it = L.keyItem('keys-K2', h, rng); if (it.fifths === 5) b++; } return b / 3000;" % json.dumps(hist))
    assert got > 3 / 15 and got <= 0.5, got


def test_is_right():
    n = lambda s, o=4: {"step": s[0], "alter": {"#": 1, "b": -1}.get(s[1:2], 0), "oct": o}  # noqa: E731
    item = lambda s, o=4: {"clef": "treble", "note": n(s, o), "fifths": 0}  # noqa: E731
    key = lambda f, m, a: {"clef": "bass", "fifths": f, "mode": m, "answer": {"step": a[0], "alter": {"#": 1, "b": -1}.get(a[1:2], 0)}}  # noqa: E731
    cases = [
        (item("C#"), {"step": "C", "alter": 1}, False, True),
        (item("C#"), {"step": "D", "alter": -1}, False, False),  # the enharmonic is not the written note
        (item("C#"), {"step": "D", "alter": -1, "oct": 4}, True, False),
        (item("C#"), n("C#", 5), True, False),  # wrong octave
        (item("C#"), n("C#", 5), False, True),  # octave not asked
        (item("C#"), n("C#", 4), True, True),
        (item("C#"), {"step": "C"}, False, False),  # no accidental given: C natural
        (item("E"), {"step": "E"}, False, True),
        (item("E"), {"step": "F", "alter": -1}, False, False),  # Fb sounds as E but is not what is written
        (item("B", 3), {"step": "B", "alter": 0, "oct": 3}, True, True),
        (key(3, "major", "A"), {"step": "A", "alter": 0}, False, True),
        (key(3, "minor", "F#"), {"step": "F", "alter": 1}, False, True),
        (key(3, "minor", "F#"), {"step": "G", "alter": -1}, False, False),  # enharmonic key name
        (key(-6, "major", "Gb"), {"step": "F", "alter": 1}, False, False),
        (key(-6, "major", "Gb"), {"step": "G", "alter": -1}, False, True),
        (key(-6, "minor", "Eb"), {"step": "E", "alter": -1}, False, True),
        (key(0, "major", "C"), {"step": "A", "alter": 0}, False, False),  # the relative minor is not the answer
    ]
    got = run("return " + json.dumps([[it, a, o] for it, a, o, _ in cases]) + ".map(([it, a, o]) => L.isRight(it, a, { octave: o }));")
    assert got == [w for *_, w in cases]


def test_progress_ready_at_20_with_18_right():
    def prog(oks):
        h = [{"note": {"step": "C", "alter": 0, "oct": 4}, "ok": bool(x)} for x in oks]
        return run("return L.progressOf('treble-N1', %s);" % json.dumps(h))
    p = prog([1] * 19)
    assert (p["tried"], p["right"], p["last20Right"], p["ready"]) == (19, 19, 19, False)
    p = prog([1] * 18 + [0] * 2)
    assert (p["tried"], p["right"], p["last20Right"], p["ready"]) == (20, 18, 18, True)
    p = prog([1] * 17 + [0] * 3)
    assert (p["tried"], p["right"], p["last20Right"], p["ready"]) == (20, 17, 17, False)
    p = prog([0] * 5 + [1] * 9 + [0] + [1] * 9 + [0])
    assert (p["tried"], p["right"], p["last20Right"], p["ready"]) == (25, 18, 18, True)
    p = prog([1] * 20 + [0] * 3)  # three misses in the last 20: no longer ready
    assert (p["tried"], p["right"], p["last20Right"], p["ready"]) == (23, 20, 17, False)
    p = prog([])
    assert (p["tried"], p["right"], p["last20Right"], p["ready"]) == (0, 0, 0, False)

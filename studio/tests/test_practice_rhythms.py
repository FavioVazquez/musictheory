"""Reading practice, the rhythm catalogue (handoff/plans/practice-interfaces.md section 3; spec 1.3 and 3.3):
tools/practice/rhythms.py writes src/studio/web/modules/practice-rhythms.json, one-bar engravings per level R1-R7
with their onsets. Checked here against the rules, written apart from the generator:
- every level present; R2-R7 hold 40-80 bars; R1 (whole, half, quarter in 4/4, no rests) holds the only six bars there
  are, listed by hand below;
- ids unique; no two bars of a level tap alike (same metre and onsets);
- every bar's written values fill its metre; its onsets are the starts of its struck notes;
- each level's values and metres (R1-R3 4/4, R4 2/4 and 3/4, R6 6/8 felt in two on a dotted-quarter beat), and each
  level's new element in every bar of it;
- every svg parses as XML, draws on currentColor (no black, no desc), and draws as many struck notes (notes that are
  not the end of a tie) as the bar has onsets, and as many rests as it has rests; every tie is drawn;
- the catalogue is what the generator makes (its patterns), and stays small.
"""
import importlib.util
import json
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "src/studio/web/modules/practice-rhythms.json"
GEN = ROOT / "tools/practice/rhythms.py"
LEVELS = [f"R{i}" for i in range(1, 8)]
QUARTERS = {"4/4": 4, "3/4": 3, "2/4": 2, "6/8": 3}          # a bar's length in quarters
BEATS = {"4/4": (4, "quarter"), "3/4": (3, "quarter"), "2/4": (2, "quarter"), "6/8": (2, "dotted-quarter")}
SVG = "{http://www.w3.org/2000/svg}"


@pytest.fixture(scope="module")
def cat():
    assert CAT.exists(), CAT
    return json.loads(CAT.read_text(encoding="utf-8"))


def bars(cat):
    for lv in LEVELS:
        for b in cat["levels"][lv]:
            yield lv, b


def starts(b):
    """(start, duration, kind) for each written event, starts in quarters."""
    t, out = Fraction(0), []
    for d, k in zip(b["durationsBeats"], b["kinds"]):
        out.append((t, Fraction(d), k))
        t += Fraction(d)
    return out


def test_levels_and_counts(cat):
    assert sorted(cat["levels"]) == LEVELS
    for lv in LEVELS[1:]:
        assert 40 <= len(cat["levels"][lv]) <= 80, (lv, len(cat["levels"][lv]))
    # R1: whole, half, quarter notes in 4/4 make exactly these bars (in quarters)
    r1 = sorted(tuple(b["durationsBeats"]) for b in cat["levels"]["R1"])
    assert r1 == sorted([(4,), (2, 2), (2, 1, 1), (1, 2, 1), (1, 1, 2), (1, 1, 1, 1)])
    assert cat["verovio"]


def test_ids_unique_and_no_two_alike(cat):
    ids = [b["id"] for _, b in bars(cat)]
    assert len(ids) == len(set(ids))
    for lv in LEVELS:
        keys = [(b["metre"], tuple(b["onsetsBeats"])) for b in cat["levels"][lv]]
        assert len(keys) == len(set(keys)), lv


def test_bars_fill_their_metre(cat):
    for lv, b in bars(cat):
        m = b["metre"]
        assert (b["beatsPerBar"], b["beatUnit"]) == BEATS[m], b["id"]
        assert len(b["durationsBeats"]) == len(b["kinds"]) and set(b["kinds"]) <= set("nrt"), b["id"]
        assert sum(Fraction(d) for d in b["durationsBeats"]) == QUARTERS[m], b["id"]
        ev = starts(b)
        assert [float(t) for t, _, k in ev if k == "n"] == b["onsetsBeats"], b["id"]
        for i, (_, _, k) in enumerate(ev):  # a tied continuation follows a note (struck or tied)
            if k == "t":
                assert i > 0 and ev[i - 1][2] in "nt", b["id"]
        assert b["onsetsBeats"] and b["onsetsBeats"] == sorted(b["onsetsBeats"]), b["id"]


def syncopated(b):
    """A struck note off the beat that sounds over the next beat (ties included)."""
    beat = Fraction(3, 2) if b["beatUnit"] == "dotted-quarter" else Fraction(1)
    ev = starts(b)
    for i, (t, d, k) in enumerate(ev):
        if k != "n" or t % beat == 0:
            continue
        end = t + d
        j = i + 1
        while j < len(ev) and ev[j][2] == "t":
            end += ev[j][1]
            j += 1
        if (t // beat + 1) * beat < end:
            return True
    return False


def test_levels_use_their_values(cat):
    F = Fraction
    for lv, b in bars(cat):
        ds = {F(d) for d in b["durationsBeats"]}
        ev = starts(b)
        rests = {d for _, d, k in ev if k == "r"}
        if lv in ("R1", "R2", "R3"):
            assert b["metre"] == "4/4", b["id"]
        if lv == "R1":
            assert ds <= {F(4), F(2), F(1)} and not rests, b["id"]
        if lv == "R2":
            assert ds <= {F(4), F(2), F(1), F(1, 2)} and rests <= {F(1)}, b["id"]
            assert rests or F(1, 2) in ds, ("R2 bar without a quarter rest or eighths", b["id"])
            for t, d, k in ev:  # eighths come in pairs on the beat
                if d == F(1, 2) and t % 1 == 0:
                    assert k == "n" and any(t2 == t + F(1, 2) and d2 == d for t2, d2, _ in ev), b["id"]
        if lv == "R3":
            assert ds <= {F(4), F(3), F(2), F(3, 2), F(1), F(1, 2)} and rests <= {F(1), F(1, 2)}, b["id"]
            assert ds & {F(3), F(3, 2)} or F(1, 2) in rests, ("R3 bar without its new values", b["id"])
        if lv == "R4":
            assert b["metre"] in ("2/4", "3/4"), b["id"]
        if lv == "R5":
            assert F(1, 4) in ds, ("R5 bar without a sixteenth", b["id"])
        if lv == "R6":
            assert b["metre"] == "6/8" and b["beatUnit"] == "dotted-quarter" and b["beatsPerBar"] == 2, b["id"]
        if lv == "R7":
            assert "t" in b["kinds"] or syncopated(b), ("R7 bar without a tie or syncopation", b["id"])
        if lv != "R7":
            assert "t" not in b["kinds"], b["id"]
    assert {b["metre"] for b in cat["levels"]["R4"]} == {"2/4", "3/4"}
    assert any("t" in b["kinds"] for b in cat["levels"]["R7"]) and any(syncopated(b) and "t" not in b["kinds"] for b in cat["levels"]["R7"])


def cls(e):
    return (e.get("class") or "").split()


def test_svgs_draw_the_bar(cat):
    for lv, b in bars(cat):
        svg = b["svg"]
        root = ET.fromstring(svg)
        assert root.tag == SVG + "svg", b["id"]
        assert "<desc" not in svg and "black" not in svg and "currentColor" in svg, b["id"]
        notes = [e for e in root.iter() if "note" in cls(e)]
        rests = [e for e in root.iter() if "rest" in cls(e)]
        ties = [e for e in root.iter() if "tie" in cls(e)]
        ends = {t.get("data-endid", "").lstrip("#") for t in ties}
        struck = [n for n in notes if n.get("data-id") not in ends]
        assert len(struck) == len(b["onsetsBeats"]), (b["id"], len(struck), b["onsetsBeats"])
        assert len(notes) == b["kinds"].count("n") + b["kinds"].count("t"), b["id"]
        assert len(rests) == b["kinds"].count("r"), b["id"]
        assert len(ties) == b["kinds"].count("t"), b["id"]
        for t in ties:  # drawn: a curve, between two notes of this bar
            assert any(x.tag == SVG + "path" for x in t.iter()), b["id"]
            assert {t.get("data-startid", "").lstrip("#"), t.get("data-endid", "").lstrip("#")} <= {n.get("data-id") for n in notes}, b["id"]
        # every <use> points at a glyph this svg defines
        defined = {e.get("id") for e in root.iter() if e.get("id")}
        for u in root.iter(SVG + "use"):
            href = u.get("href") or u.get("{http://www.w3.org/1999/xlink}href")
            assert href and href[1:] in defined, (b["id"], href)


def test_the_catalogue_is_the_generators_and_small(cat):
    spec = importlib.util.spec_from_file_location("rhythms", GEN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    pats = mod.patterns()
    for lv in LEVELS:
        want = [(p["id"], p["metre"], p["durationsBeats"], p["kinds"]) for p in pats[lv]]
        got = [(b["id"], b["metre"], b["durationsBeats"], b["kinds"]) for b in cat["levels"][lv]]
        assert got == want, lv
    assert CAT.stat().st_size < 1_500_000, CAT.stat().st_size

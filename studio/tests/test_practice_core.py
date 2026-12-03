"""Reading practice (owner via the director, 2026-11-29; spec: handoff/plans/reading-practice-tool-spec.md), its
design-independent core, src/studio/web/modules/practice-core.js (pure functions, no page), checked in node against
hand tables written apart from the code:
- staff positions (0 = the bottom line) per clef, ledger lines, key-signature positions for all 15 keys per clef (the
  standard sharp order F C G D A E B and flat order B E A D G C F, written out by hand below), the accidental a note
  shows in a key, MIDI numbers, key tonics;
- the level generators (every draw in the level's range; every note of the level drawn), the weighted mix (a missed
  note comes back more often, never more than half the draws);
- tap scoring (on time within 60 ms, early or late to 140 ms with the ms, missed, extra);
- the glyphs taken from our own engravings (tools/practice/glyphs.py: Verovio's Leipzig paths).
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "src/studio/web/modules/practice-core.js"
GLYPHS = ROOT / "src/studio/web/modules/practice-glyphs.json"

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs node")


def run(js: str):
    """Evaluate js in node with the core loaded as P; returns what the script prints as JSON."""
    prog = f"const P = require({json.dumps(str(CORE))});\nconst out = (() => {{ {js} }})();\nconsole.log(JSON.stringify(out));"
    r = subprocess.run(["node", "-e", prog], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


N = lambda s: {"step": s[0], "alter": s.count("#") - s.count("b") if len(s) > 2 else ({"#": 1, "b": -1}.get(s[1], 0) if s[1] in "#b" else 0), "oct": int(s[-1])}  # noqa: E731


def test_the_core_loads():
    assert CORE.exists(), CORE
    got = run("return Object.keys(P).sort();")
    for k in ("staffPos", "ledgers", "keyAlters", "keySigPositions", "accidentalFor", "midi", "tonic", "levelNotes", "draw", "scoreTaps"):
        assert k in got, (k, got)


def test_staff_positions_and_ledgers():
    want = {"treble": {"E4": 0, "F4": 1, "G4": 2, "B4": 4, "F5": 8, "C4": -2, "A5": 10, "C6": 12, "A3": -4},
            "bass": {"G2": 0, "A3": 8, "C4": 10, "E2": -2, "C2": -4, "B2": 2}}
    got = run("const W = " + json.dumps({c: {k: N(k) for k in v} for c, v in want.items()}) +
              "; const r = {}; for (const c in W) { r[c] = {}; for (const k in W[c]) r[c][k] = P.staffPos(c, W[c][k]); } return r;")
    assert got == want
    led = {"-2": [-2], "-3": [-2], "-4": [-4, -2], "-5": [-4, -2], "3": [], "8": [], "9": [], "10": [10], "11": [10], "12": [10, 12]}
    got = run("const r = {}; for (const p of " + json.dumps([int(k) for k in led]) + ") r[p] = P.ledgers(p).slice().sort((a, b) => a - b); return r;")
    assert got == led


def test_key_signatures():
    got = run("return [P.keyAlters(2), P.keyAlters(-3), P.keyAlters(0)];")
    assert got == [{"F": 1, "C": 1}, {"B": -1, "E": -1, "A": -1}, {}]
    want = {"treble": {"7": [8, 5, 9, 6, 3, 7, 4], "-7": [4, 7, 3, 6, 2, 5, 1]},
            "bass": {"7": [6, 3, 7, 4, 1, 5, 2], "-7": [2, 5, 1, 4, 0, 3, -1]}}
    got = run("const r = {}; for (const c of ['treble', 'bass']) { r[c] = {}; for (const f of [7, -7]) r[c][f] = P.keySigPositions(c, f); } return r;")
    assert got == want
    got = run("return [P.keySigPositions('treble', 2), P.keySigPositions('bass', -3)];")
    assert got == [[8, 5], [2, 5, 1]]


def test_accidental_in_a_key():
    cases = [("F#4", 2, None), ("F4", 2, "natural"), ("Bb4", 0, "flat"), ("C#5", 0, "sharp"), ("Bb4", -1, None),
             ("B4", -1, "natural"), ("F##4", 0, "double-sharp"), ("Bbb4", 0, "double-flat"), ("E4", 0, None)]
    got = run("return " + json.dumps([[N(n), f] for n, f, _ in cases]) + ".map(([n, f]) => P.accidentalFor(n, f));")
    assert got == [w for *_, w in cases]


def test_midi_and_tonics():
    got = run("return " + json.dumps([N(n) for n in ("C4", "A4", "F#4", "Bb3", "C2", "C6")]) + ".map(P.midi);")
    assert got == [60, 69, 66, 58, 36, 84]
    got = run("return [0, 1, -1, 7, -7, 2, -6].map(f => P.tonic(f, 'major'));")
    assert got == [{"step": "C", "alter": 0}, {"step": "G", "alter": 0}, {"step": "F", "alter": 0}, {"step": "C", "alter": 1},
                   {"step": "C", "alter": -1}, {"step": "D", "alter": 0}, {"step": "G", "alter": -1}]
    got = run("return [0, 3, -3, 7].map(f => P.tonic(f, 'minor'));")
    assert got == [{"step": "A", "alter": 0}, {"step": "F", "alter": 1}, {"step": "C", "alter": 0}, {"step": "A", "alter": 1}]


RANGES = {("treble", "N1"): ("E4", "F5"), ("treble", "N2"): ("C4", "A5"), ("treble", "N3"): ("A3", "C6"),
          ("bass", "N1"): ("G2", "A3"), ("bass", "N2"): ("E2", "C4"), ("bass", "N3"): ("C2", "E4")}


def test_levels_cover_their_range():
    """Naturals only through N3; every note in range appears in 2,000 seeded draws, and none outside it."""
    STEPS = "CDEFGAB"
    d = lambda s: int(s[-1]) * 7 + STEPS.index(s[0])  # noqa: E731
    js = """const rng = (s => () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648)(7);
      const R = {}; for (const [c, l] of %s) { const seen = {}; for (let i = 0; i < 2000; i++) { const n = P.draw(c, l, [], rng);
        const k = n.step + (n.alter ? n.alter : '') + n.oct; seen[k] = 1; } R[c + ' ' + l] = Object.keys(seen); } return R;""".replace("%s", json.dumps([list(k) for k in RANGES]), 1)
    got = run(js)
    for (c, l), (lo, hi) in RANGES.items():
        names = got[f"{c} {l}"]
        want = {f"{STEPS[i % 7]}{i // 7}" for i in range(d(lo), d(hi) + 1)}
        assert set(names) == want, (c, l, sorted(set(names) ^ want))


def test_weighted_mix_returns_misses_sooner():
    js = """const rng = (s => () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648)(11);
      const hist = []; for (let i = 0; i < 20; i++) hist.push({ note: { step: 'G', alter: 0, oct: 4 }, ok: false });
      for (let i = 0; i < 20; i++) hist.push({ note: { step: 'A', alter: 0, oct: 4 }, ok: true });
      let g = 0, a = 0; const n = 4000; for (let i = 0; i < n; i++) { const x = P.draw('treble', 'N1', hist, rng); if (x.step === 'G' && x.oct === 4) g++; if (x.step === 'A' && x.oct === 4) a++; }
      return { g: g / n, a: a / n, uniform: 1 / P.levelNotes('treble', 'N1').length };"""
    got = run(js)
    assert got["g"] > 1.5 * got["uniform"] and got["g"] <= 0.5, got
    assert got["a"] < got["g"], got


def test_tap_scoring():
    js = """const on = [0, 500, 1000, 1500];
      return { exact: P.scoreTaps(on, [0, 500, 1000, 1500]), late: P.scoreTaps(on, [80, 580, 1080, 1580]), early: P.scoreTaps(on, [-100, 500, 1000, 1500]),
        missed: P.scoreTaps(on, [0, 500, 1500]), extra: P.scoreTaps(on, [0, 250, 500, 1000, 1500]), far: P.scoreTaps(on, [0, 700, 1000, 1500]) };"""
    got = run(js)
    assert [x["kind"] for x in got["exact"]["notes"]] == ["on"] * 4 and got["exact"]["extra"] == 0
    assert [x["kind"] for x in got["late"]["notes"]] == ["late"] * 4 and [round(x["ms"]) for x in got["late"]["notes"]] == [80] * 4
    assert got["early"]["notes"][0]["kind"] == "early" and round(got["early"]["notes"][0]["ms"]) == -100
    assert [x["kind"] for x in got["missed"]["notes"]] == ["on", "on", "missed", "on"]
    assert got["extra"]["extra"] == 1 and all(x["kind"] == "on" for x in got["extra"]["notes"])
    assert got["far"]["notes"][1]["kind"] == "missed" and got["far"]["extra"] == 1  # 200 ms off is not that note's tap


def test_glyphs_from_our_engravings():
    """The SMuFL glyphs the composer draws with, taken from Verovio's Leipzig output (tools/practice/glyphs.py)."""
    assert GLYPHS.exists(), GLYPHS
    g = json.loads(GLYPHS.read_text(encoding="utf-8"))
    for k in ("E050", "E062", "E05C", "E0A2", "E0A3", "E0A4", "E262", "E260", "E261", "E263", "E264", "E000"):
        assert k in g["glyphs"] and g["glyphs"][k]["d"].startswith("M"), k
    assert g["font"] == "Leipzig" and g["units_per_em"] > 0 and "verovio" in g


def test_staff_svg_places_the_note():
    """staffSvg draws the clef, the signature, the ledger lines and the note at its position (data attributes, read
    by the browser tests against the drawn staff lines)."""
    g = json.loads(GLYPHS.read_text(encoding="utf-8")) if GLYPHS.exists() else {"glyphs": {}}
    js = "const G = %s; const out = {};" % json.dumps(g) + """
      for (const [c, n, f] of [['treble', {step: 'C', alter: 0, oct: 4}, 0], ['treble', {step: 'A', alter: 0, oct: 5}, 2], ['bass', {step: 'C', alter: 1, oct: 2}, 0], ['treble', {step: 'F', alter: 0, oct: 5}, 1]]) {
        const s = P.staffSvg(G, { clef: c, note: n, fifths: f });
        const pos = +((/class="pr-note"[^>]*data-pos="(-?\\d+)"/.exec(s) || [])[1]);
        out[c + n.step + n.alter + n.oct + 'k' + f] = { pos, ledgers: (s.match(/class="pr-ledger"/g) || []).length, keyAcc: (s.match(/class="pr-keyacc"/g) || []).length,
          accid: (/class="pr-accid" data-accid="([a-z-]+)"/.exec(s) || [])[1] || null, clef: /data-clef="(\\w+)"/.exec(s)[1], svg: s.startsWith('<svg') };
      } return out;"""
    got = run(js)
    assert got["trebleC04k0"] == {"pos": -2, "ledgers": 1, "keyAcc": 0, "accid": None, "clef": "treble", "svg": True}
    assert got["trebleA05k2"] == {"pos": 10, "ledgers": 1, "keyAcc": 2, "accid": None, "clef": "treble", "svg": True}
    assert got["bassC12k0"] == {"pos": -4, "ledgers": 2, "keyAcc": 0, "accid": "sharp", "clef": "bass", "svg": True}
    assert got["trebleF05k1"] == {"pos": 8, "ledgers": 0, "keyAcc": 1, "accid": "natural", "clef": "treble", "svg": True}


def test_grand_staff_draws_both_staves_and_a_brace():
    """The grand-staff levels (reading-music 2026-12-02; spec 3.2 "Grand staff: two staves and a brace"): staffSvg with
    grand draws the treble and the bass staff, each with its clef and the signature, a system line and a brace, and the
    note on the staff its item names, at its position against THAT staff's lines. Before, a grand level drew one staff."""
    g = json.loads(GLYPHS.read_text(encoding="utf-8")) if GLYPHS.exists() else {"glyphs": {}}
    js = "const G = %s; const out = {};" % json.dumps(g) + """
      for (const [c, n, f] of [['bass', {step: 'C', alter: 0, oct: 4}, 0], ['treble', {step: 'C', alter: 0, oct: 4}, 0], ['bass', {step: 'E', alter: 0, oct: 2}, -3], ['treble', {step: 'A', alter: 0, oct: 5}, 2]]) {
        const S = 10, s = P.staffSvg(G, { clef: c, note: n, fifths: f, space: S, grand: true });
        const groups = [...s.matchAll(/<g class="pr-lines" data-staff="(\\w+)">(.*?)<\\/g>/g)].map(m => ({ staff: m[1], ys: [...m[2].matchAll(/data-pos="(\\d)"[^>]*y1="([-\\d.]+)"/g)].map(x => [+x[1], +x[2]]) }));
        const note = /<path class="pr-note"[^>]*data-pos="(-?\\d+)"[^>]*data-staff="(\\w+)"[^>]*transform="translate\\([-\\d.]+ ([-\\d.]+)\\)/.exec(s);
        const own = groups.find(x => x.staff === c), top = own ? own.ys.find(x => x[0] === 8)[1] : null;
        out[c + n.step + n.oct + 'k' + f] = { staves: groups.map(x => x.staff).sort().join(','), lines: groups.map(x => x.ys.length),
          clefs: [...s.matchAll(/class="pr-clef" data-clef="(\\w+)"/g)].map(m => m[1]).sort().join(','),
          keyAcc: (s.match(/class="pr-keyacc"/g) || []).length, brace: (s.match(/class="pr-brace"/g) || []).length,
          sysline: (s.match(/pr-sysline/g) || []).length, noteStaff: note && note[2],
          onItsStaff: !!note && top != null && Math.abs(+note[3] - (top + (8 - +note[1]) * S / 2)) < 0.01, grand: /data-grand=""/.test(s) };
      } return out;"""
    got = run(js)
    for k, f in (("bassC4k0", 0), ("trebleC4k0", 0), ("bassE2k-3", -3), ("trebleA5k2", 2)):
        x = got[k]
        assert x["staves"] == "bass,treble" and x["lines"] == [5, 5] and x["clefs"] == "bass,treble", (k, x)
        assert x["keyAcc"] == 2 * abs(f) and x["brace"] == 1 and x["sysline"] == 1 and x["grand"], (k, x)
        assert x["noteStaff"] == k[:k.index("C" if "C4" in k else ("E" if "E2" in k else "A"))] and x["onItsStaff"], (k, x)


def test_staff_svg_holds_every_glyph():
    """The drawing's box holds every glyph whole: the treble clef rises above the staff and its tail falls below it
    (the first draft cut both, found by eye on 2026-11-29)."""
    g = json.loads(GLYPHS.read_text(encoding="utf-8")) if GLYPHS.exists() else {"glyphs": {}}
    js = "const G = %s;" % json.dumps(g) + """
      const out = [];
      for (const [c, n, f] of [['treble', {step: 'C', alter: 0, oct: 4}, 0], ['treble', {step: 'A', alter: 0, oct: 5}, 2], ['bass', {step: 'E', alter: 0, oct: 3}, -7], ['treble', {step: 'B', alter: 0, oct: 4}, 0]]) {
        const S = 10, s = P.staffSvg(G, { clef: c, note: n, fifths: f, space: S });
        const vb = /viewBox="([^"]+)"/.exec(s)[1].split(' ').map(Number);
        // every glyph's box from its transform and the font's box: top = ty - (y + h) k, bottom = ty - y k
        const k = 4 * S / G.units_per_em, CODE = { 'pr-clef': c === 'treble' ? 'E050' : 'E062' };
        for (const m of s.matchAll(/<path class="(pr-[a-z]+)"[^>]*transform="translate\\(([-\\d.]+) ([-\\d.]+)\\)/g)) {
          if (!CODE[m[1]]) continue;
          const b = G.glyphs[CODE[m[1]]], ty = +m[3], top = ty - (b.y + b.bh) * k, bot = ty - b.y * k;
          out.push({ c, top, bot, vbTop: vb[1], vbBot: vb[1] + vb[3], ok: top >= vb[1] - 0.01 && bot <= vb[1] + vb[3] + 0.01 });
        }
      } return out;"""
    got = run(js)
    assert got and all(x["ok"] for x in got), got

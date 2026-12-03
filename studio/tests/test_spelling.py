"""Note spelling through clef changes (design QA, course 59c5994: Maple Leaf's left hand moves to the treble clef inside
a bar, and the guide strip, reading only each staff's opening clef, drew those notes a third low).

The engraving carries each note's spelling from the source (data-pname / data-oct / data-accid), and the strip's
speller (modules.js svgLetters / spellStep) reads it; for an engraving without it, the speller follows every clef, the
changes inside a layer included, through the bars."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from studio.engrave import engrave, mei_spellings
from studio.load import Source

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "src/studio/web/modules/modules.js"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"

# a bass staff: E-flat 3 and A 3 under the F clef, then a G clef inside the layer (mid-bar), E-flat 4 by the key
# (accid.ges) and B-natural 3; the next bar starts on the treble clef, and a change back to F clef at the end of that
# bar (as Verovio draws a change before the next bar) puts bar 3's D 3 under the bass clef again
MEI = """<?xml version="1.0" encoding="UTF-8"?>
<mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.0"><meiHead><fileDesc><titleStmt><title>clefs</title></titleStmt><pubStmt/></fileDesc></meiHead>
<music><body><mdiv><score>
<scoreDef key.sig="3f" meter.count="4" meter.unit="4"><staffGrp><staffDef n="1" lines="5" clef.shape="F" clef.line="4"/></staffGrp></scoreDef>
<section>
<measure n="1"><staff n="1"><layer n="1">
  <note xml:id="a1" pname="e" oct="3" dur="4" accid.ges="f"/><note xml:id="a2" pname="a" oct="3" dur="4" accid="n"/>
  <clef xml:id="k1" shape="G" line="2"/>
  <note xml:id="a3" pname="e" oct="4" dur="4" accid.ges="f"/><note xml:id="a4" pname="b" oct="3" dur="4" accid="n"/>
</layer></staff></measure>
<measure n="2"><staff n="1"><layer n="1">
  <note xml:id="b1" pname="g" oct="4" dur="4"/><note xml:id="b2" pname="c" oct="5" dur="4"/><note xml:id="b3" pname="f" oct="4" dur="2"/>
  <clef xml:id="k2" shape="F" line="4"/>
</layer></staff></measure>
<measure n="3"><staff n="1"><layer n="1">
  <note xml:id="c1" pname="d" oct="3" dur="2"/><note xml:id="c2" pname="g" oct="2" dur="2"/>
</layer></staff></measure>
</section></score></mdiv></body></music></mei>"""
WANT = {"a1": ["e", 3, -1], "a2": ["a", 3, 0], "a3": ["e", 4, -1], "a4": ["b", 3, 0],
        "b1": ["g", 4, 0], "b2": ["c", 5, 0], "b3": ["f", 4, 0], "c1": ["d", 3, 0], "c2": ["g", 2, 0]}
STEP = {k: (v[1] - 4) * 7 + "cdefgab".index(v[0]) for k, v in WANT.items()}


def _engraving():
    return engrave(Source(data=MEI, fmt="mei", origin="mei", abc=None))


def test_mei_spellings_read_written_and_implied_accidentals():
    assert mei_spellings(MEI) == WANT


def test_engraving_carries_the_source_spelling_on_every_note():
    eng = _engraving()
    assert mei_spellings(eng.mei) == WANT
    notes = dict((m.group(1), (m.group(2), int(m.group(3)))) for m in re.finditer(
        r'data-id="([^"]+)" data-class="note"[^>]*data-pname="([a-g])" data-oct="(\d)"', eng.svg))
    assert notes == {k: (v[0], v[1]) for k, v in WANT.items()}
    assert len(re.findall(r'data-class="clef"', eng.svg)) >= 3  # the opening clef and both changes are drawn


@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")), reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_strip_speller_follows_clef_changes(tmp_path):
    svg = _engraving().svg
    bare = re.sub(r' data-(pname|oct|accid|accid\.ges)="[^"]*"', "", svg)  # an engraving made before the spellings
    (tmp_path / "page.html").write_text("<!doctype html><meta charset=utf-8><body>"
        f"<div id=a>{svg}</div><div id=b>{bare}</div><script>{MODULES.read_text(encoding='utf-8')}</script>", encoding="utf-8")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const p = await b.newPage(); await p.goto('file://' + {json.dumps(str(tmp_path / 'page.html'))});
console.log(JSON.stringify(await p.evaluate(() => {{
  const {{ svgLetters, spellStep }} = window.StudioModules._spell;
  const A = svgLetters(document.getElementById('a')), B = svgLetters(document.getElementById('b'));
  // spellStep with a letter a third off (the 9064e21 misreading of E-flat 3 as C): refused, the key's spelling instead
  const wrong = new Map([['a1', 0]]);
  return {{ steps: Object.fromEntries(A.steps), letters: Object.fromEntries(B), barSteps: B.steps.size,
    wrong: spellStep(['a1', 0, 500, 51], {{ notes: [['a1', 0, 500, 51]], letters: wrong, key: 'Eb' }}) }};
}})));
await b.close();
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["steps"] == STEP  # from the source spellings
    assert got["barSteps"] == 0
    assert got["letters"] == {k: s % 7 for k, s in STEP.items()}  # from the clefs, through both changes
    assert got["wrong"] == STEP["a1"]  # E-flat 3 on E, not on C

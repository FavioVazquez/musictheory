"""Notes under an 8va line (design's kit CZ2 on 3a05248, course ch 7's Mountain King): Verovio keeps such a note's
written octave in oct and its sounding octave in oct.ges. The engraving carried only data-oct, so the guide strip
placed the right hand's "Piu vivo" an octave under its pitch (MIDI 83 drawn as B4). The engraving now carries
data-oct.ges too, the spellings read the sounding octave, and the strip takes the octave from the pitch where an
older engraving's written octave parts from it by octaves."""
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

# bar 1 at pitch; bar 2 under an 8va line: B5 and D6 written as B4 and D5
MEI = """<?xml version="1.0" encoding="UTF-8"?>
<mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.0"><meiHead><fileDesc><titleStmt><title>8va</title></titleStmt><pubStmt/></fileDesc></meiHead>
<music><body><mdiv><score>
<scoreDef meter.count="2" meter.unit="4"><staffGrp><staffDef n="1" lines="5" clef.shape="G" clef.line="2"/></staffGrp></scoreDef>
<section>
<measure n="1"><staff n="1"><layer n="1"><note xml:id="a1" pname="c" oct="5" dur="4"/><note xml:id="a2" pname="e" oct="5" dur="4"/></layer></staff></measure>
<measure n="2"><staff n="1"><layer n="1"><note xml:id="b1" pname="b" oct="4" oct.ges="5" dur="4"/><note xml:id="b2" pname="d" oct="5" oct.ges="6" dur="4"/></layer></staff>
  <octave xml:id="o1" staff="1" startid="#b1" endid="#b2" dis="8" dis.place="above"/></measure>
</section></score></mdiv></body></music></mei>"""
SOUNDING = {"a1": ["c", 5, 0], "a2": ["e", 5, 0], "b1": ["b", 5, 0], "b2": ["d", 6, 0]}
MIDI = {"a1": 72, "a2": 76, "b1": 83, "b2": 86}
STEP = {k: (v[1] - 4) * 7 + "cdefgab".index(v[0]) for k, v in SOUNDING.items()}


def _engraving():
    return engrave(Source(data=MEI, fmt="mei", origin="mei", abc=None))


def test_spellings_and_the_engraving_carry_the_sounding_octave():
    assert mei_spellings(MEI) == SOUNDING
    eng = _engraving()
    assert mei_spellings(eng.mei) == SOUNDING
    ges = dict(re.findall(r'data-id="([^"]+)" data-class="note"[^>]*data-oct\.ges="(\d)"', eng.svg))
    assert ges == {"b1": "5", "b2": "6"}, ges  # only the notes under the line, at their sounding octave


@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")), reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_strip_places_notes_under_an_8va_line_at_their_pitch(tmp_path):
    svg = _engraving().svg
    old = re.sub(r' data-oct\.ges="[^"]*"', "", svg)  # an engraving made before data-oct.ges (3a05248's Mountain King)
    (tmp_path / "page.html").write_text("<!doctype html><meta charset=utf-8><body>"
        f"<div id=a>{svg}</div><div id=b>{old}</div><script>{MODULES.read_text(encoding='utf-8')}</script>", encoding="utf-8")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const p = await b.newPage(); await p.goto('file://' + {json.dumps(str(tmp_path / 'page.html'))});
console.log(JSON.stringify(await p.evaluate(midi => {{
  const {{ svgLetters, spellStep }} = window.StudioModules._spell, out = {{}};
  for (const k of ['a', 'b']) {{
    const L = svgLetters(document.getElementById(k)), notes = Object.entries(midi).map(([id, m]) => [id, 0, 500, m]);
    out[k] = Object.fromEntries(notes.map(n => [n[0], spellStep(n, {{ notes, letters: L }})]));
  }}
  return out;
}}, {json.dumps(MIDI)})));
await b.close();
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["a"] == STEP  # from data-oct.ges
    assert got["b"] == STEP  # an older engraving: the letter from the source, the octave from the pitch

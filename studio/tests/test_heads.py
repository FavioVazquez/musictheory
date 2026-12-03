"""Notehead spacing on the staff strip (course QA, design's hunt of course 15493d1: in ch 4 at 390 px the Nachtmusik's
repeated notes merged into one smear). modules.js spreads a dense passage so that heads that could touch stand at
least NOTE_PX apart, and shows 9 s where notes are sparse; tools/heads.mjs (qa-regress NH) measures it in the page."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from studio.modules import bundle_head  # web/i18n.js and the strings, as the bundle carries them

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "src/studio/web/modules/modules.js"
HEADS = ROOT / "tools/heads.mjs"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
OK = bool(shutil.which("node")) and CHROME.exists() and PLAYWRIGHT.exists()

# 0-10 s: quarters a third apart (600 ms); 10-20 s: G4 repeated in sixteenths (100 ms), the ch 4 case; 20-30 s: quarters
NOTES = ([[f"a{k}", k * 600, k * 600 + 550, 67 + 4 * (k % 2), 1] for k in range(16)]
         + [[f"b{k}", 10000 + k * 100, 10000 + k * 100 + 90, 67, 1] for k in range(100)]
         + [[f"c{k}", 20000 + k * 600, 20000 + k * 600 + 550, 67 + 4 * (k % 2), 1] for k in range(16)])
GUIDE = {"schema": "listening-guide/1", "id": "g", "title": "dense", "audio": {"src": "none.mp3", "duration_ms": 30000},
         "score": {"notes": NOTES, "measures": [[k + 1, 0, k * 2400] for k in range(13)], "clef": "treble"}}
# a static strip: a pair 4 px apart on one line (fails), a chord (one x, not compared), a pair 4 px apart but 20 px
# apart in height (cannot touch), a pair 12 px apart (passes)
STATIC = ("<div style='width:350px;height:96px'><svg class=sm-lg-staff width=350 height=96 viewBox='0 0 350 96'>"
          "<ellipse class=nh cx=40 cy=40 rx=3.4 ry=2.4 data-id=p1 /><ellipse class=nh cx=44 cy=40 rx=3.4 ry=2.4 data-id=p2 />"
          "<ellipse class=nh cx=100 cy=40 rx=3.4 ry=2.4 data-id=c1 /><ellipse class=nh cx=100 cy=43 rx=3.4 ry=2.4 data-id=c2 />"
          "<ellipse class=nh cx=160 cy=20 rx=3.4 ry=2.4 data-id=v1 /><ellipse class=nh cx=164 cy=40 rx=3.4 ry=2.4 data-id=v2 />"
          "<ellipse class=nh cx=220 cy=40 rx=3.4 ry=2.4 data-id=f1 /><ellipse class=nh cx=232 cy=40 rx=3.4 ry=2.4 data-id=f2 />"
          "</svg></div>")


@pytest.mark.skipif(not OK, reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_dense_notes_spread_and_the_check_sees_it(tmp_path):
    (tmp_path / "static.html").write_text("<!doctype html><meta charset=utf-8><body style='margin:0'>" + STATIC, encoding="utf-8")
    (tmp_path / "guide.html").write_text("<!doctype html><meta charset=utf-8><body style='margin:0;padding:0 20px'><div id=g></div>"
        f"<script>{bundle_head() + MODULES.read_text(encoding='utf-8')}</script><script>new StudioModules.ListeningGuide(document.getElementById('g'), "
        f"{json.dumps(GUIDE)});</script>", encoding="utf-8")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
import {{ headsMeasure, headsSweep, headsOk, sweepArgs, NOTE_FLOOR }} from {json.dumps(str(HEADS))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
let p = await b.newPage({{ viewport: {{ width: 390, height: 844 }} }});
await p.goto('file://' + {json.dumps(str(tmp_path / 'static.html'))});
out.static = await p.evaluate(headsMeasure, NOTE_FLOOR); await p.close();
p = await b.newPage({{ viewport: {{ width: 390, height: 844 }} }});
await p.goto('file://' + {json.dumps(str(tmp_path / 'guide.html'))}); await p.waitForTimeout(300);
const sw = await p.evaluate(headsSweep, sweepArgs()); out.sweep = sw.map(r => ({{ ...r, ok: headsOk(r) }}));
out.okCases = [headsOk({{ heads: 40, pairs: 0, close: 0 }}), headsOk({{ heads: 0, pairs: 0, close: 0 }}), headsOk({{ heads: 40, pairs: 9, close: 1 }})];
out.map = await p.evaluate(() => {{
  const g = [...StudioModules.ListeningGuide._all][0], M = g._map(), W = g.stripEl.clientWidth;
  const span = t => M.ms(M.x(t) + W * 0.68) - M.ms(M.x(t) - W * 0.32);
  // a drag of 100 px moves the music 100 px, inside the dense passage too
  return {{ W, sparse: span(3000), dense: span(15000), late: span(26000), step16: M.x(15100) - M.x(15000), back: M.ms(M.x(15037)) }};
}});
await b.close(); console.log(JSON.stringify(out));
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    st = got["static"]
    assert st["heads"] == 8 and st["pairs"] == 2  # the chord and the pair apart in height are not compared
    assert [c["ids"] for c in st["close"]] == [["p1", "p2"]]
    [g] = got["sweep"]
    assert g["ok"] and g["pairs"] > 100 and g["close"] == 0, g
    assert got["okCases"] == [True, False, False]  # sparse heads with nothing to compare pass; no heads, or a close pair, fail
    m = got["map"]
    assert abs(m["sparse"] - 9000) < 1 and abs(m["late"] - 9000) < 1  # sparse music: 9 s across the strip, as before
    assert m["dense"] < 4000 and m["step16"] >= 11 - 1e-6  # sixteenths: 11 px apart (at 9 s they would be 3.9 px)
    assert abs(m["back"] - 15037) < 1e-6

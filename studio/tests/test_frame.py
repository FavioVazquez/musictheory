"""ST6 (design's ruling on the studio sheet, 6430372; the piece views at 390 scaled the whole score down to fit, staff
lines 2.8 px apart): at a phone's width a piece view keeps the desktop staff size in a frame that scrolls sideways only,
with a "more" cue and focus, follows the music while it plays (a bar of lead room), never moves a paused reader's
scroll, and resumes the follow on play. tools/frame.mjs holds the checks qa-regress runs on every story piece view at
390 and 320; this runs them on a built page with the fixture piece."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from studio import page
from studio.load import load_path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
FRAME = ROOT / "tools/frame.mjs"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
OK = bool(shutil.which("node")) and CHROME.exists() and PLAYWRIGHT.exists() and any((page.synth.ROOT / "soundfonts").glob("*.sf[23]"))


@pytest.mark.skipif(not OK, reason="needs node, playwright-core, the headless shell and a SoundFont")
def test_phone_piece_view_scrolls_sideways_at_desktop_staff_size(tmp_path):
    p = page.build_piece(load_path(FIX / "interleaved.abc"), {"title": "Fixture"}, pid="fixture", log=lambda *a: None)
    out = page.write_page([p], tmp_path / "index.html", mode="gallery")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
import {{ frameMeasure, frameOk, frameFollow, followOk }} from {json.dumps(str(FRAME))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))}, args: ['--autoplay-policy=no-user-gesture-required'] }});
const out = {{}};
for (const [w, h] of [[1440, 900], [390, 844], [320, 640]]) {{
  const ctx = await b.newContext({{ viewport: {{ width: w, height: h }}, deviceScaleFactor: 2, isMobile: w < 500, hasTouch: w < 500 }});
  const p = await ctx.newPage();
  await p.goto('file://' + {json.dumps(str(out))} + '#/p/fixture', {{ waitUntil: 'load' }});
  await p.waitForSelector('.stage .score svg'); await p.waitForTimeout(600);
  const m = await p.evaluate(frameMeasure);
  // the frame's arrow keys scroll it and do not seek (the page's arrows seek 5 s)
  let keys = null;
  if (m.wider) {{
    keys = await p.evaluate(async () => {{ const box = document.querySelector('.stage .score'), pl = window.studio.player; box.scrollLeft = 0; box.focus(); const t0 = pl.t;
      box.dispatchEvent(new KeyboardEvent('keydown', {{ key: 'ArrowRight', bubbles: true }})); await new Promise(r => setTimeout(r, 900));
      return {{ moved: box.scrollLeft > 10, seeked: Math.abs(pl.t - t0) > 1000 }}; }});
  }}
  const f = await p.evaluate(frameFollow);
  out[w] = {{ m, ok: frameOk(m), keys, f, fok: followOk(f) }};
  await ctx.close();
}}
await b.close(); console.log(JSON.stringify(out));
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=240)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert not got["1440"]["m"]["wider"] and got["1440"]["ok"]  # the desktop view fits its column, as before
    for w in ("390", "320"):
        g = got[w]
        assert g["ok"] and g["m"]["wider"] and g["m"]["gap"] >= 3.95, g  # the desktop staff size, in a sideways frame
        assert g["keys"] == {"moved": True, "seeked": False}, g
        assert g["fok"] and g["f"]["wide"], g  # follows while playing, keeps a paused reader's scroll, resumes on play


SHORT = """X:1
T:Short
M:4/4
L:1/8
K:C
CDEF GABc|c2B2 A4|]
"""


@pytest.mark.skipif(not OK, reason="needs node, playwright-core, the headless shell and a SoundFont")
def test_short_piece_on_a_phone_is_not_a_frame_of_blank_paper(tmp_path):
    # ST6-A (design's gate on 96213f9): every phone frame was laid out at the full page's width, so a piece that ends a
    # third of the way across scrolled on into blank paper, its "more" cue promising music that wasn't there.
    (tmp_path / "short.abc").write_text(SHORT, encoding="utf-8")
    p = page.build_piece(load_path(tmp_path / "short.abc"), {"title": "Short"}, pid="short", log=lambda *a: None)
    out = page.write_page([p], tmp_path / "index.html", mode="gallery")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
import {{ frameMeasure, frameOk }} from {json.dumps(str(FRAME))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
for (const [w, h] of [[1440, 900], [390, 844], [320, 640]]) {{
  const ctx = await b.newContext({{ viewport: {{ width: w, height: h }}, deviceScaleFactor: 2, isMobile: w < 500, hasTouch: w < 500 }});
  const p = await ctx.newPage();
  await p.goto('file://' + {json.dumps(str(out))} + '#/p/short', {{ waitUntil: 'load' }});
  await p.waitForSelector('.stage .score svg'); await p.waitForTimeout(600);
  const m = await p.evaluate(frameMeasure);
  out[w] = {{ m, ok: frameOk(m) }};
  await ctx.close();
}}
await b.close(); console.log(JSON.stringify(out));
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=240)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got["1440"]["ok"] and not got["1440"]["m"]["wider"], got["1440"]
    for w in ("390", "320"):
        m = got[w]["m"]
        assert got[w]["ok"] and m["gap"] >= 3.95, m  # the desktop staff size
        assert not m["scrolls"] and not m["cue"] and m["end"] <= m["cw"], m  # the music fits: no frame, no cue

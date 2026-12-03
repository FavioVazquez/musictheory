"""The sound control at 380 px and under (course, design's gate 2026-11-28: at 320 the course header's doors and the
70 px control, a 44 px mute + 6 px gap + 20 px chevron, ran 51 px past the screen): one 44 px button, no chevron; a tap
opens the sheet (volume and the Mute switch) instead of muting, the button says so (aria-haspopup, aria-expanded), and
Escape closes it back to the button. At 390 the control is as before: a tap mutes, the chevron opens the sheet."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from studio import i18n

ROOT = Path(__file__).resolve().parents[1]
SOUND = ROOT / "src/studio/web/sound.js"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"


@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")), reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_one_button_under_381_px_and_as_before_above(tmp_path):
    (tmp_path / "page.html").write_text("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'>"
        f"<body style='margin:0'><header style='display:flex;justify-content:flex-end;padding:0 12px'><span id=slot></span></header>"
        f"<script>{i18n.js_prelude('en', ('sound',)) + SOUND.read_text(encoding='utf-8')}</script><script>document.getElementById('slot').append(MTSound.control())</script>", encoding="utf-8")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
for (const w of [320, 380, 390]) {{
  const ctx = await b.newContext({{ viewport: {{ width: w, height: 700 }}, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }});
  const p = await ctx.newPage(); await p.goto('file://' + {json.dumps(str(tmp_path / 'page.html'))});
  const box = await p.evaluate(() => {{ const c = document.querySelector('.mt-sound'), m = c.querySelector('.mt-sound-mute'), ch = c.querySelector('.mt-sound-chev');
    return {{ width: Math.round(c.getBoundingClientRect().width), mute: [Math.round(m.getBoundingClientRect().width), Math.round(m.getBoundingClientRect().height)],
      chevron: getComputedStyle(ch).display !== 'none', popup: m.getAttribute('aria-haspopup'), label: m.getAttribute('aria-label'), muted: MTSound.muted }}; }});
  await p.tap('.mt-sound-mute'); await p.waitForTimeout(150);
  box.after_tap = await p.evaluate(() => ({{ sheet: !document.querySelector('.mt-sound-sheet').hidden, muted: MTSound.muted,
    expanded: document.querySelector('.mt-sound-mute').getAttribute('aria-expanded') }}));
  if (box.after_tap.sheet) {{
    await p.tap('.mt-sound-sw'); await p.waitForTimeout(100); box.switch_mutes = await p.evaluate(() => MTSound.muted);
    await p.keyboard.press('Escape'); await p.waitForTimeout(100);
    box.escape = await p.evaluate(() => ({{ closed: document.querySelector('.mt-sound-sheet').hidden, focus: document.activeElement && document.activeElement.className }}));
  }}
  out[w] = box; await ctx.close();
}}
console.log(JSON.stringify(out)); await b.close();
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    for w in ("320", "380"):
        g = got[w]
        assert g["width"] <= 44 and g["mute"] == [44, 44] and not g["chevron"], g
        assert g["popup"] == "dialog" and g["label"] == i18n.t("sound.mute.narrow_off_aria" if g["muted"] else "sound.mute.narrow_on_aria"), g
        assert g["after_tap"] == {"sheet": True, "muted": g["muted"], "expanded": "true"}, g  # a tap opens, does not mute
        assert g["switch_mutes"] is (not g["muted"]), g
        assert g["escape"]["closed"] and "mt-sound-mute" in g["escape"]["focus"], g
    g = got["390"]
    assert g["chevron"] and g["width"] >= 64 and g["popup"] is None, g
    assert g["after_tap"]["sheet"] is False and g["after_tap"]["muted"] is (not g["muted"]), g  # a tap mutes, as before

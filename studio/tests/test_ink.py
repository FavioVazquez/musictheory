"""Score thumbnails readable in both themes (design's gate on studio 1badd15, SD1: in dark mode the story's sample
cards drew their incipits black on the dark card, 1.2:1). tools/ink.mjs (qa-regress SD1) measures each thumbnail's
noteheads and staff lines against its own ground; the story card's rule takes the paper's ink as the showcase's does."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
INK = ROOT / "tools/ink.mjs"
CSS = ROOT / "src/studio/web/app.css"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
OK = bool(shutil.which("node")) and CHROME.exists() and PLAYWRIGHT.exists()

# a Verovio-shaped incipit: a staff line and a notehead that inherit the svg's fill and stroke
SVG = ('<svg viewBox="0 0 100 40" width="100" height="40"><g class="staff"><path d="M0 20 H100" stroke="currentColor"/>'
       '<g class="note"><g class="notehead"><use href="#h"/></g></g></g><defs><path id="h" d="M10 18 h6 v4 h-6z"/></defs></svg>')


def test_story_cards_take_the_paper_ink():
    css = CSS.read_text(encoding="utf-8")
    rule = re.search(r"\.st-card \.inc svg\{([^}]*)\}", css).group(1)
    for prop in ("color", "fill", "stroke"):
        assert f"{prop}:var(--paper-ink)" in rule, prop


@pytest.mark.skipif(not OK, reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_ink_check_fails_black_on_dark(tmp_path):
    head = "<!doctype html><meta charset=utf-8><body style='margin:0;background:#15100E'>"
    pages = {
        # the story's defect: no ink rule, so the svg's black on the dark card
        "dark-black.html": head + f"<div class=inc style='background:#1E1713'>{SVG}</div>",
        # fixed: the paper's ink of the dark theme
        "dark-ink.html": head + "<div class=inc style='background:#1E1713'>" + SVG.replace("<svg ", "<svg style='color:#EDE2D0;fill:#EDE2D0;stroke:#EDE2D0' ", 1) + "</div>",
        # light: black on the paper passes
        "light.html": "<!doctype html><meta charset=utf-8><body style='margin:0'>" + f"<div class=stop-inc style='background:#FFFCF4'>{SVG}</div>",
    }
    for n, html in pages.items():
        (tmp_path / n).write_text(html, encoding="utf-8")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
import {{ inkMeasure, inkArgs, inkOk }} from {json.dumps(str(INK))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
for (const n of {json.dumps(list(pages))}) {{
  const p = await b.newPage(); await p.goto('file://' + {json.dumps(str(tmp_path))} + '/' + n);
  const r = await p.evaluate(inkMeasure, inkArgs()); out[n] = {{ ...r, ok: inkOk(r) }}; await p.close();
}}
await b.close(); console.log(JSON.stringify(out));
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    bad = got["dark-black.html"]
    assert bad["thumbs"] == 1 and not bad["ok"] and {x["what"] for x in bad["low"]} == {"notehead", "staff line"}
    assert bad["min"] < 1.3
    assert got["dark-ink.html"]["ok"] and got["dark-ink.html"]["min"] > 10, got["dark-ink.html"]
    assert got["light.html"]["ok"] and got["light.html"]["thumbs"] == 1

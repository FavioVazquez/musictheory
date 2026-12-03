"""tools/width.mjs (W-WIDTH; director 2026-11-26: the results story was 483 px wide on a 390 phone and no gate saw it):
each way a page grows past a phone is caught, and what is meant to bleed or scroll is not."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WIDTH = ROOT / "tools/width.mjs"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
OK = bool(shutil.which("node")) and CHROME.exists() and PLAYWRIGHT.exists()

HEAD = "<!doctype html><meta charset=utf-8><style>body{margin:0;font:16px sans-serif}.wrap{padding:0 18px}</style><body><div class=wrap>"
PAGES = {
    # the story's defect: a card grid whose item keeps a wide drawing's intrinsic width
    "cards.html": HEAD + "<div style='display:grid;grid-template-columns:1fr'><div><svg width=440 height=40></svg></div></div>",
    # a table in a sideways scroller: the page stays 390 wide, but the table's last columns hide
    "table.html": HEAD + "<div style='overflow-x:auto'><table><tr>" + "<td>column&nbsp;heading</td>" * 6 + "</tr></table></div>",
    # an unbreakable path in a source line
    "spill.html": HEAD + "<p>eval/results/report_text_v1.4.2/main1909/report_text_with_a_very_long_name.md</p>",
    # a table whose rows a scrolling wrapper cuts off (a table restyled to a short block inside overflow-x: auto)
    "rows.html": HEAD + "<div style='overflow-x:auto'><table style='display:flex;height:14px;overflow:hidden'><tbody><tr><td>a</td></tr><tr><td>b</td></tr><tr><td>c</td></tr></tbody></table></div>",
    # the same three, fixed: min-width 0 on the item, a table that fits, a line that breaks anywhere
    "fixed.html": HEAD + "<div style='display:grid;grid-template-columns:1fr'><div style='min-width:0'><svg width=440 height=40 style='max-width:100%'></svg></div></div>"
    "<table><tr><td>a</td><td>b</td></tr></table><p style='overflow-wrap:anywhere'>eval/results/report_text_v1.4.2/main1909/report_text_with_a_very_long_name.md</p>",
    # meant to bleed or scroll: clipped decoration, an absolutely placed label, a sideways nav strip
    "allowed.html": HEAD + "<section style='overflow:hidden'><div style='width:600px;height:20px;background:#ccc'></div></section>"
    "<div style='display:flex;position:relative;width:30px'><span style='position:absolute;width:90px'>a label</span></div>"
    "<nav style='overflow-x:auto;white-space:nowrap'>" + "<a href=#>chapter&nbsp;link</a> " * 12 + "</nav>",
}


@pytest.mark.skipif(not OK, reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_width_catches_each_way_a_page_grows_past_a_phone(tmp_path):
    for n, html in PAGES.items():
        (tmp_path / n).write_text(html, encoding="utf-8")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
import {{ widthMeasure, widthOk }} from {json.dumps(str(WIDTH))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
for (const n of {json.dumps(list(PAGES))}) {{
  const p = await b.newPage({{ viewport: {{ width: 390, height: 844 }} }});
  await p.goto('file://' + {json.dumps(str(tmp_path))} + '/' + n);
  const r = await p.evaluate(widthMeasure); out[n] = {{ ...r, ok: widthOk(r) }}; await p.close();
}}
await b.close(); console.log(JSON.stringify(out));
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert not got["cards.html"]["ok"] and got["cards.html"]["overgrown"] and got["cards.html"]["sw"] > 390
    assert not got["table.html"]["ok"] and got["table.html"]["wide"] and got["table.html"]["sw"] == 390
    assert not got["spill.html"]["ok"] and got["spill.html"]["spill"]
    assert not got["rows.html"]["ok"] and "rows hidden" in got["rows.html"]["wide"][0]
    assert got["fixed.html"]["ok"], got["fixed.html"]
    assert got["allowed.html"]["ok"], got["allowed.html"]

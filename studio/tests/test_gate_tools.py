"""The checks added for design's gate on studio 1badd15 (tools/ink.mjs, tools/piece.mjs): each catches its defect on a
fixture and passes the fixed form. contrastSweep (every text and figure mark, the ground as painted under it),
labelsMeasure (SM13), clippedTextMeasure (SM15), figTextMeasure (SM6), forestMeasure (SM12), captionMeasure (SM4)."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
INK, PIECE = ROOT / "tools/ink.mjs", ROOT / "tools/piece.mjs"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
OK = bool(shutil.which("node")) and CHROME.exists() and PLAYWRIGHT.exists()
HEAD = "<!doctype html><meta charset=utf-8><body style='margin:0;background:#FBF6EE;color:#231915;font:16px sans-serif'>"

PAGES = {
    # SM3's shape: gold text on cream; a label painted over a dark panel it is not inside; a badge on its own fill
    "contrast.html": HEAD + "<p id=low style='color:#E9B949'>Hear pieces on the showcase</p>"
    "<div style='position:relative;height:60px'><div style='position:absolute;inset:0;background:#1C1512'></div>"
    "<span style='position:absolute;left:8px;top:8px;color:#F07B6E'>31 Dec 1909</span></div>"
    "<span style='background:#2E6B5E;color:#fff;padding:2px 6px'>supported</span>"
    "<figure><svg class=fig-svg viewBox='0 0 100 20' width=100 height=20><line class=zero x1=50 x2=50 y1=0 y2=20 stroke='#E8DFD2'/>"
    "<line class=gl x1=0 x2=100 y1=10 y2=10 stroke='#F4EEE5'/></svg></figure>",
    # the fixed forms
    "contrast-ok.html": HEAD + "<p style='color:#A3111D'>Hear pieces on the showcase</p>"
    "<figure><svg class=fig-svg viewBox='0 0 100 20' width=100 height=20><line class=zero x1=50 x2=50 y1=0 y2=20 stroke='#5B4A40'/></svg></figure>",
    # SM13: "1800s" and "1900s" run together; SM15: a label cut by a box that hides its overflow; and a scroller (allowed)
    "labels.html": HEAD + "<div class=cents style='position:relative;width:120px;height:40px'><span style='position:absolute;left:40px'>1800s</span>"
    "<span style='position:absolute;left:70px'>1900s</span></div>"
    "<div style='width:60px;overflow:hidden'><span style='white-space:nowrap'>THE MODEL'S SIDE</span></div>"
    "<div style='width:60px;overflow-x:auto'><span style='white-space:nowrap'>a scrolling row of text</span></div>",
    "labels-ok.html": HEAD + "<div class=cents style='display:flex;justify-content:space-between;width:200px'><span>1800s</span><span>1900s</span></div>"
    "<div style='width:90px;overflow:hidden'><span>THE MODEL'S SIDE</span></div>",
    # SM6: a 980-unit drawing in a 320 px box: 11 px text drawn at 3.6 px
    "figtext.html": HEAD + "<figure style='width:320px'><svg class=fig-svg viewBox='0 0 980 200' style='width:100%'><text x=10 y=50 style='font:11px sans-serif'>1850</text></svg></figure>",
    # SM12: an old card (no printed scale) and a fixed-scale card with a near-zero dot on the zero line
    "forest.html": HEAD + "<article class=st-h><span class=st-hid>H4</span><div class=st-forest><svg viewBox='0 0 300 40'><line class=zero x1=150 x2=150 y1=0 y2=40/>"
    "<circle class=pt cx=20 cy=20 r=5><title>vs corpus: diff -0.0004, 95% CI [-0.0008, -0.0001]</title></circle></svg></div></article>"
    "<article class=st-h><span class=st-hid>H4</span><div class=st-forest><svg viewBox='0 0 300 62'><line class=zero x1=150 x2=150 y1=0 y2=46/>"
    "<text class=ax x=10 y=59 text-anchor=start>−1</text><text class=ax x=150 y=59 text-anchor=middle>0</text><text class=ax x=290 y=59 text-anchor=end>+1</text>"
    "<circle class=pt cx=149.94 cy=20 r=5><title>vs corpus: diff -0.0004, 95% CI [-0.0008, -0.0001]</title></circle></svg></div></article>",
    # SM4: a caption crossed by a stem
    "caption.html": HEAD + "<div class=score><svg width=300 height=100><g class=system><g class=measure>"
    "<text class=pm-label x=10 y=30 style='font:14px sans-serif'>The model continues →</text><g class=stem><rect x=40 y=10 width=2 height=60 /></g></g></g></svg></div>",
}


@pytest.mark.skipif(not OK, reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_the_gate_checks_catch_each_defect(tmp_path):
    for n, html in PAGES.items():
        (tmp_path / n).write_text(html, encoding="utf-8")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
import {{ contrastSweep, labelsMeasure, clippedTextMeasure, figTextMeasure }} from {json.dumps(str(INK))};
import {{ forestMeasure, captionMeasure, INK as PINK }} from {json.dumps(str(PIECE))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
const open = async n => {{ const p = await b.newPage({{ viewport: {{ width: 390, height: 844 }} }}); await p.goto('file://' + {json.dumps(str(tmp_path))} + '/' + n); return p; }};
for (const n of ['contrast.html', 'contrast-ok.html']) {{ const p = await open(n); out[n] = await p.evaluate(contrastSweep, [4.5, 3]); await p.close(); }}
for (const n of ['labels.html', 'labels-ok.html']) {{ const p = await open(n); out[n] = {{ labels: await p.evaluate(labelsMeasure), clipped: await p.evaluate(clippedTextMeasure) }}; await p.close(); }}
{{ const p = await open('figtext.html'); out.fig = await p.evaluate(figTextMeasure, [9]); await p.close(); }}
{{ const p = await open('forest.html'); out.forest = await p.evaluate(forestMeasure); await p.close(); }}
{{ const p = await open('caption.html'); out.caption = await p.evaluate(captionMeasure, [PINK, 1]); await p.close(); }}
await b.close(); console.log(JSON.stringify(out));
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    low = got["contrast.html"]["low"]
    # the gold text and the faint zero line fail; the label over the dark panel and the badge on its fill pass;
    # the gridline is decoration
    assert sorted((x["kind"], x.get("text") or x.get("cls")) for x in low) == [("mark", "zero"), ("text", "Hear pieces on the showcase")], low
    assert got["contrast-ok.html"]["low"] == []
    assert got["labels.html"]["labels"]["hits"] == ["1800s / 1900s"] and got["labels-ok.html"]["labels"]["hits"] == []
    assert [c["text"] for c in got["labels.html"]["clipped"]["cut"]] == ["THE MODEL'S SIDE"]  # the scroller is allowed
    assert got["labels-ok.html"]["clipped"]["cut"] == []
    assert got["fig"]["small"] and got["fig"]["minPx"] < 4
    fo = got["forest"]
    assert fo["plots"] == 2 and any(x.get("why") == "no zero line or no printed scale" for x in fo["bad"])
    assert len(fo["bad"]) == 1  # the fixed card passes: its near-zero dot on the zero line, its scale printed
    assert got["caption"]["captions"] == 1 and got["caption"]["hits"]

"""qa-regress's CZ2 (tools/cz2.mjs) finds every guide strip on a page, whatever holds it, and a page with an engraving
where nothing was compared fails (director 2026-11-25: on the course's pages the check measured nothing until it was
pointed at #listen, and said n/a). n/a is kept for a page with no engraving at all."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CZ2 = ROOT / "tools/cz2.mjs"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
HAS_NODE = bool(shutil.which("node"))
HAS_BROWSER = HAS_NODE and CHROME.exists() and PLAYWRIGHT.exists()

# a treble strip as the studio's guide draws it: staff lines carrying their diatonic steps (C4 = 0, 3 units a step),
# the G clef on G4, and heads with their MIDI pitch and note id
Y = lambda s: 40 - 3 * s  # noqa: E731


def strip(heads):
    lines = "".join(f'<line class="ln" data-step="{s}" x1="0" x2="100" y1="{Y(s)}" y2="{Y(s)}"/>' for s in (2, 4, 6, 8, 10))
    hs = "".join(f'<ellipse class="nh" data-m="{m}" data-id="{i}" cx="{20 + 10 * k}" cy="{Y(s)}" rx="2" ry="1.5"/>'
                 for k, (i, m, s) in enumerate(heads))
    return (f'<svg class="sm-lg-staff" viewBox="0 0 100 50" width="300" height="60">{lines}'
            f'<g class="clefs" data-clef="treble"><path class="clef" data-clef="G" transform="translate(4 {Y(4)})" d="M0 0h1"/></g>{hs}</svg>')


def score(notes):
    return ('<div class="sm-lg-scorebox"><svg>' + "".join(
        f'<g class="note" data-id="{i}" data-pname="{p}" data-oct="{o}"></g>' for i, p, o in notes) + "</svg></div>")


HEADS = [("n1", 60, 0), ("n2", 64, 2), ("n3", 67, 4)]  # C4, E4, G4 where they belong
SPELT = [("n1", "c", 4), ("n2", "e", 4), ("n3", "g", 4)]
MISSPELT = [("n1", "c", 4), ("n2", "e", 4), ("n3", "f", 4)]  # the source says F, the strip draws G: compared, and caught


def guide(title, heads=HEADS, notes=SPELT):
    return f'<div class="sm-lg"><p class="sm-lg-title">{title}</p>{strip(heads)}{score(notes)}</div>'


def run_node(tmp_path, body):
    (tmp_path / "run.mjs").write_text(body, encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


@pytest.mark.skipif(not HAS_NODE, reason="needs node")
def test_verdicts_fail_an_engraving_with_nothing_compared_and_keep_na_without_one(tmp_path):
    got = run_node(tmp_path, f"""
import {{ cz2Verdicts }} from {json.dumps(str(CZ2))};
const v = (cz, e) => cz2Verdicts(cz, e).map(x => ({{ n: x.n, ok: x.ok, why: (x.info && x.info.why) || null }}));
const one = {{ title: 'a', clef: 'treble', heads: 3, vsSource: 3, off: 0, misspelt: 0, clamped: 0, bad: [], ok: true, spelt: true, at: 'start' }};
console.log(JSON.stringify({{
  boxNoStrip: v([], {{ score_boxes: 1, engraved_notes: 40 }}),
  declaredOnly: v([], {{ declared: 1 }}),
  noSource: v([{{ ...one, vsSource: 0 }}], {{ score_boxes: 1, engraved_notes: 3 }}),
  nothing: v([], {{}}),
  stripNoEngraving: v([{{ ...one, vsSource: 0 }}], {{}}),
  compared: v([one], {{ score_boxes: 1, engraved_notes: 3 }}),
}}));
""")
    for k in ("boxNoStrip", "declaredOnly"):  # an engraving, no strip compared: both FAIL, saying so
        assert [(x["n"], x["ok"]) for x in got[k]] == [(1, False), (1, False)], k
        assert all(x["why"] == "engraving present, nothing compared" for x in got[k]), k
    assert got["noSource"][0]["ok"] is True  # heads compared against the clef
    assert (got["noSource"][1]["n"], got["noSource"][1]["ok"]) == (1, False)
    assert got["noSource"][1]["why"].startswith("engraving present, nothing compared against the source spelling")
    assert [x["n"] for x in got["nothing"]] == [0, 0]  # no engraving at all: n/a
    assert (got["stripNoEngraving"][0]["n"], got["stripNoEngraving"][0]["ok"], got["stripNoEngraving"][1]["n"]) == (1, True, 0)
    assert [(x["n"], x["ok"]) for x in got["compared"]] == [(1, True), (3, True)]


@pytest.mark.skipif(not HAS_BROWSER, reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_strips_found_in_any_container_and_an_engraving_without_one_fails(tmp_path):
    frame_doc = "<!doctype html><body>" + guide("In a frame", notes=MISSPELT)
    pages = {
        # #listen as the course nests it, a shadow root, a same-origin frame, a closed fold, and a host that builds
        # its guide slot 2.5 s after load
        "deep.html": "<!doctype html><meta charset=utf-8><body><main><section id=listen><div class=guide-slot><div class=cg-host>"
        + guide("Plain") + "</div></div></section>"
        + "<div id=sh></div>"
        + f"<iframe id=fr width=400 height=200 srcdoc='{frame_doc}'></iframe>"
        + "<details><summary>More</summary>" + guide("In a fold") + "</details>"
        + "<div class=guide-slot id=late></div>"
        + "<script>const r = document.getElementById('sh').attachShadow({mode: 'open'}); r.innerHTML = " + json.dumps(guide("In a shadow root")) + ";"
        + "setTimeout(() => { document.getElementById('late').innerHTML = " + json.dumps(guide("Built late")) + "; }, 2500);</script>",
        # an engraving, its strip never built
        "nostrip.html": "<!doctype html><body><section id=listen>" + score(SPELT) + "</section>",
        # a guide score declared by the page's script, never mounted
        "declared.html": "<!doctype html><body><div class=guide-slot></div><script>window.SPEC = {\"score\": {\"svg\": \"media/x.svg\"}};</script>",
        "empty.html": "<!doctype html><body><p>No guide here.</p>",
    }
    for n, html in pages.items():
        (tmp_path / n).write_text(html, encoding="utf-8")
    got = run_node(tmp_path, f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
import {{ czMeasure, czDeclared, czReady, mergeEngr, cz2Verdicts }} from {json.dumps(str(CZ2))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
for (const n of {json.dumps(list(pages))}) {{
  const p = await b.newPage(); await p.goto('file://' + {json.dumps(str(tmp_path))} + '/' + n, {{ waitUntil: 'load' }});
  const declared = await p.evaluate(czDeclared), ready = await czReady(p, {{ declared, timeout: 6000 }});
  const r = await p.evaluate(czMeasure), cz = r.res.map(x => ({{ ...x, at: 'start' }}));
  out[n] = {{ ready, titles: cz.map(x => x.title).sort(), heads: cz.reduce((s, x) => s + (x.heads || 0), 0),
    misspelt: Object.fromEntries(cz.map(x => [x.title, x.misspelt])), engr: r.engr,
    v: cz2Verdicts(cz, mergeEngr({{ declared }}, r.engr)).map(x => ({{ n: x.n, ok: x.ok, why: (x.info && x.info.why) || null }})) }};
  await p.close();
}}
await b.close();
console.log(JSON.stringify(out));
""")
    deep = got["deep.html"]
    assert deep["titles"] == sorted(["Plain", "In a shadow root", "In a frame", "In a fold", "Built late"]), deep
    assert deep["heads"] == 15
    assert deep["misspelt"] == {"Plain": 0, "In a shadow root": 0, "In a frame": 1, "In a fold": 0, "Built late": 0}
    assert not deep["ready"].get("timed_out")
    assert deep["v"][0] == {"n": 5, "ok": True, "why": None}
    assert (deep["v"][1]["n"], deep["v"][1]["ok"]) == (15, False)  # the frame's G drawn where its source says F
    for n in ("nostrip.html", "declared.html"):
        assert [(x["n"], x["ok"], x["why"]) for x in got[n]["v"]] == [(1, False, "engraving present, nothing compared")] * 2, n
    assert got["declared.html"]["ready"]["timed_out"]  # it waited for a strip that never came
    assert [x["n"] for x in got["empty.html"]["v"]] == [0, 0]
    assert not got["empty.html"]["ready"].get("timed_out")

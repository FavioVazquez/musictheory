"""CR10 (design's QA of course 3ab79d7, ch 7's Mountain King strip at 1440, passed on by the course 2026-11-26): the staff
strip reads as a score. A grand staff's two staves stand apart (they were two spaces apart and read as one ten-line
staff; design's check: the distance between them is at least 4 line spaces), and the lead-in before measure 1 is not
drawn as a bar (it had full staff lines and no opening barline, so it read as an empty bar 1; design's check: no bar is
empty on every staff). tools/strips.mjs holds both checks (qa-regress runs them on every guide of a course page); CZ2
(tools/cz2.mjs) reads each staff of a grand staff from its own lines."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from studio.modules import bundle_head  # web/i18n.js and the strings, as the bundle carries them

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "src/studio/web/modules/modules.js"
CSS = ROOT / "src/studio/web/modules/modules.css"  # the playhead's light has its size from here (GL)
TOKENS = ROOT / "src/studio/web/modules/tokens.css"
STRIPS = ROOT / "tools/strips.mjs"
CZ2 = ROOT / "tools/cz2.mjs"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
OK = bool(shutil.which("node")) and CHROME.exists() and PLAYWRIGHT.exists()

# a grand staff: 2 s of lead-in (the recording's silence), then four 2 s bars; right hand around middle C and up (C4,
# D4, G4, C5), left hand below (B3, G3, C3)
RH = [60, 62, 67, 72]
LH = [59, 55, 48]
NOTES = sorted([[f"r{k}", 2000 + k * 500, 2000 + k * 500 + 450, RH[k % 4], 1] for k in range(16)]
               + [[f"l{k}", 2000 + k * 1000, 2000 + k * 1000 + 900, LH[k % 3], 1] for k in range(8)], key=lambda n: n[1])
GRAND = {"schema": "listening-guide/1", "id": "g", "title": "grand", "audio": {"src": "none.mp3", "duration_ms": 12000},
         "score": {"notes": NOTES, "measures": [[k + 1, 0, 2000 + k * 2000] for k in range(4)], "clef": "grand"}}
# a pickup: one note at 1.5 s, measure 1 at 2 s; the staff starts before the pickup and measure 1 keeps its barline
PICK = {"schema": "listening-guide/1", "id": "p", "title": "pickup", "audio": {"src": "none.mp3", "duration_ms": 12000},
        "score": {"notes": [["u0", 1500, 1950, 67, 1]] + [[f"q{k}", 2000 + k * 500, 2450 + k * 500, 64 + k % 3, 1] for k in range(16)],
                  "measures": [[k + 1, 0, 2000 + k * 2000] for k in range(4)], "clef": "treble"}}
# a static strip: lines from x 0, a lead-in to the first barline at 150, a bar with a note, then an empty bar
STATIC = ("<div style='width:400px;height:96px'><svg class=sm-lg-staff width=400 height=96 viewBox='0 0 400 96'>"
          + "".join(f"<line class=ln x1=0 x2=400 y1={30 + 6 * k} y2={30 + 6 * k} data-step={10 - 2 * k} />" for k in range(5))
          + "<line class=bar x1=150 x2=150 y1=30 y2=54 /><line class=bar x1=250 x2=250 y1=30 y2=54 /><line class=bar x1=350 x2=350 y1=30 y2=54 />"
          "<ellipse class=nh cx=180 cy=42 rx=3.4 ry=2.4 /><g class=clefs data-clef=treble><rect class=clefback x=0 y=0 width=24 height=96 /></g></svg></div>")


@pytest.mark.skipif(not OK, reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_grand_staves_apart_and_no_lead_in_bar(tmp_path):
    (tmp_path / "static.html").write_text("<!doctype html><meta charset=utf-8><body style='margin:0'>" + STATIC, encoding="utf-8")
    (tmp_path / "guide.html").write_text(f"<!doctype html><meta charset=utf-8><style>{TOKENS.read_text(encoding='utf-8')}{CSS.read_text(encoding='utf-8')}</style>"
        "<body style='margin:0;padding:0 20px'><div id=g></div><div id=p></div>"
        f"<script>{bundle_head() + MODULES.read_text(encoding='utf-8')}</script><script>new StudioModules.ListeningGuide(document.getElementById('g'), "
        f"{json.dumps(GRAND)}); new StudioModules.ListeningGuide(document.getElementById('p'), {json.dumps(PICK)});</script>", encoding="utf-8")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
import {{ stripMeasure, stripsSweep, stripsArgs, gsOk, ebOk, glOk }} from {json.dumps(str(STRIPS))};
import {{ czMeasure }} from {json.dumps(str(CZ2))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
let p = await b.newPage({{ viewport: {{ width: 1440, height: 900 }} }});
await p.goto('file://' + {json.dumps(str(tmp_path / 'static.html'))});
out.static = await p.evaluate(src => {{ const f = new Function('return (' + src + ')')(); const sv = document.querySelector('svg');
  return {{ first: f(sv, true), later: f(sv, false) }}; }}, stripMeasure.toString()); await p.close();
for (const w of [1440, 390]) {{
  p = await b.newPage({{ viewport: {{ width: w, height: 900 }} }});
  await p.goto('file://' + {json.dumps(str(tmp_path / 'guide.html'))}); await p.waitForTimeout(300);
  const sw = await p.evaluate(stripsSweep, stripsArgs());
  out['sweep' + w] = sw.map(r => ({{ ...r, gs: gsOk(r), eb: ebOk(r), gl: glOk(r) }}));
  out['at0_' + w] = await p.evaluate(() => [...StudioModules.ListeningGuide._all].map(g => {{ g.seek(0);
    const L = [...g.stripEl.querySelectorAll('line.ln')].map(l => +l.getAttribute('x1')), cl = g.stripEl.querySelector('g.clefs'), lead = [...g.stripEl.querySelectorAll('line.lead')];
    return {{ title: g.spec.title, linesFrom: Math.min(...L), clef: cl.getAttribute('transform'), lead: lead.length, leadTo: lead.length ? +lead[0].getAttribute('x2') : null, bars: g.stripEl.querySelectorAll('line.bar').length }}; }}));
  const cz = [];
  for (const t of [2600, 6000, 9000]) {{ await p.evaluate(t => [...StudioModules.ListeningGuide._all].forEach(g => g.seek(t)), t); cz.push(...(await p.evaluate(czMeasure)).res); }}
  out['cz' + w] = cz.map(r => ({{ title: r.title, clef: r.clef, heads: r.heads, off: r.off, bad: r.bad, ok: r.ok }}));
  await p.close();
}}
await b.close(); console.log(JSON.stringify(out));
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    st = got["static"]
    assert [e["kind"] for e in st["first"]["empty"]] == ["lead-in", "bar"]  # the lead-in drawn as a bar, and the empty bar
    assert [e["kind"] for e in st["later"]["empty"]] == ["bar"]  # mid-piece the stretch before the first barline is a cut bar
    for w in (1440, 390):
        g, pk = got[f"sweep{w}"]
        assert g["grand"] and g["minRatio"] >= 4 and gsOk(g), g  # the staves stand apart
        assert g["empty"] == 0 and pk["empty"] == 0, (g, pk)  # no lead-in drawn as a bar, no empty bar
        a0, p0 = got[f"at0_{w}"]
        assert a0["linesFrom"] > 0 and p0["linesFrom"] > 0  # at 0:00 the full staff starts with the music, not at the strip's edge
        # the clef keeps the left edge (design, course 28c0bef: moved to the music's start it sat under the playhead's
        # light); the lead-in is a faded stub up to where the full staff begins
        assert a0["clef"] is None and p0["clef"] is None
        assert a0["lead"] == 10 and a0["leadTo"] == a0["linesFrom"] and p0["lead"] == 5
        assert g["gl"] and pk["gl"], (g, pk)  # no clef under the light, at any moment
        assert all(c["ok"] and c["off"] == 0 and c["heads"] > 0 for c in got[f"cz{w}"]), got[f"cz{w}"]  # every head at its pitch
        assert {c["clef"] for c in got[f"cz{w}"]} == {"grand", "treble"}


def gsOk(r):
    return not r["grand"] or r["minRatio"] >= 3.99

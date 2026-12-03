"""The double sharp and double flat draw as signs, not empty boxes, in the course's text (course review M-R5, director
2026-11-29: "F□" in lesson 7's guide notes, Deeper and the glossary, EN and ES). The module package's fonts.css and
tokens.css, in headless Chromium on this Linux box: for each of 𝄪 𝄫 ♯ ♭ ♮ in the body, display and figure stacks
(var(--font-body), --font-display, --font-figure), the page's fonts say the "MT Accidentals" face covers it and it has
loaded, and its pixels differ from those of an unassigned code point of the same block (U+1D127), which can only draw as
the box. The guide's note names use the same stacks (modules.read.step + 𝄪/𝄫, M-R6)."""
import json
import shutil
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from studio import modules as MO

ROOT = Path(__file__).resolve().parents[1]
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<link rel="stylesheet" href="studio-modules/fonts.css"><link rel="stylesheet" href="studio-modules/tokens.css"></head>
<body><p id="t" style="font-family:var(--font-body);font-size:40px">F\U0001d12a B\U0001d12b C♯ D♭ E♮</p></body></html>"""

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const p = await b.newPage();
await p.goto(process.argv[2] + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(500);
const out = await p.evaluate(async () => {
  await document.fonts.ready;
  const cs = getComputedStyle(document.documentElement), res = {};
  for (const v of ['--font-body', '--font-display', '--font-figure']) {
    const fam = cs.getPropertyValue(v).trim();
    const draw = ch => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); x.font = `48px ${fam}`; x.fillText(ch, 4, 50); return [...x.getImageData(0, 0, 64, 64).data].filter((_, i) => i % 4 === 3).join(','); };
    const box = draw('\u{1D127}');
    res[v] = { fam };
    for (const ch of ['\u{1D12A}', '\u{1D12B}', '♯', '♭', '♮']) {
      const faces = await document.fonts.load(`48px ${fam}`, ch);
      res[v][ch] = { ours: faces.some(f => f.family.replace(/"/g, '') === 'MT Accidentals' && f.status === 'loaded'), drawn: draw(ch) !== box, ink: draw(ch).split(',').some(a => +a > 0) };
    }
  }
  return res;
});
console.log(JSON.stringify(out)); await b.close();
"""


@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")), reason="needs node, playwright-core and the headless shell")
def test_double_sharp_and_flat_are_drawn(tmp_path):
    MO.package(tmp_path)
    (tmp_path / "index.html").write_text(PAGE, encoding="utf-8")
    (tmp_path / "probe.mjs").write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(tmp_path)))
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(tmp_path / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/"], capture_output=True, text=True, timeout=120)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout)
    bad = [(v, ch, d) for v, row in got.items() for ch, d in row.items() if ch != "fam" and not (d["ours"] and d["drawn"] and d["ink"])]
    assert not bad, json.dumps(bad, ensure_ascii=False)

"""A solo Demo sounds at once (owner 2026-11-30: "the woodwind clips in The band take seconds to start"; course: an
instrument card's Demo played its notes at the band score's times, so the flute was silent for 8 s, the oboe 10 s,
the trumpet in opera-orchestra-nations 23 s, until its part came in). On every chapter with an instrument explorer
(EN, and ES on how-to-listen), each card's Demo gives a signal at the page's AudioContext destination (an
AnalyserNode tap) within 1 s of the press; "Play the band" keeps the score's shared timeline (its own checks).
The pages: $MT_SOUND_SITE (default the release lane's preview of the course pair) with THIS tree's module package in
place of the shipped one (MT_REVIEW_SHIPPED=1 runs the shipped one). Fail-first: the shipped package (cd90df5) leaves
the woodwinds and most later chapters' parts silent for 4-23 s."""
import json
import os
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
SITE = Path(os.environ.get("MT_SOUND_SITE", str(ROOT.parents[1] / "pensive-ardinghelli-9316c5/release/out/preview/site")))

NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (SITE / "listen/how-to-listen/index.html").exists()),
                           reason="needs node, playwright-core, the headless shell and the course's built site ($MT_SOUND_SITE)")

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const base = process.argv[2], pages = JSON.parse(process.argv[3]), out = [];
const tap = () => {
  const AC = window.AudioContext; window.__ctxs = [];
  window.AudioContext = function (...a) { const c = new AC(...a); window.__ctxs.push(c); c.__an = c.createAnalyser(); c.__an.fftSize = 512; return c; };
  window.AudioContext.prototype = AC.prototype;
  const conn = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dst, ...r) { if (dst instanceof AudioDestinationNode && this.context.__an) conn.call(this, this.context.__an); return conn.call(this, dst, ...r); };
  window.__rms = () => Math.max(0, ...window.__ctxs.map(c => { const d = new Float32Array(512); c.__an.getFloatTimeDomainData(d); let s = 0; for (const x of d) s += x * x; return Math.sqrt(s / d.length); }));
  window.__waitSound = ms => new Promise(res => { const t0 = performance.now(); const f = () => { if (window.__rms() > 1e-4) return res(Math.round(performance.now() - t0)); if (performance.now() - t0 > ms) return res(null); setTimeout(f, 10); }; f(); });
  window.__quiet = ms => new Promise(res => { const t0 = performance.now(); const f = () => { if (window.__rms() < 1e-5 && performance.now() - t0 > 100) return res(true); if (performance.now() - t0 > ms) return res(false); setTimeout(f, 20); }; f(); });
};
const one = async path => {
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }); await ctx.addInitScript(tap);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(`${base}${path}`, { waitUntil: 'load' });
  const ex = p.locator('#explorer'); await ex.scrollIntoViewIfNeeded(); await p.waitForTimeout(1500);
  const demos = p.locator('#explorer .sm-ie-acts .sm-ie-btn.primary');
  const n = await demos.count(), cards = [];
  for (let i = 0; i < n; i++) {
    const d = demos.nth(i); await d.scrollIntoViewIfNeeded();
    const name = await d.evaluate(el => { const c = el.closest('.sm-ie-body'); const h = c && c.querySelector('.sm-ie-name'); return h ? h.textContent.trim() : '?'; });
    // the samples come first (a fetch per note, ~28 KB): load them, stop, then time the second press
    await d.click(); await p.evaluate(() => window.__waitSound(4000)); await d.click(); await p.evaluate(() => window.__quiet(2000));
    const wait = p.evaluate(() => window.__waitSound(25000)); await d.click(); const ms = await wait;
    await d.click(); await p.evaluate(() => window.__quiet(2000));
    cards.push({ name, ms });
  }
  out.push({ path, errs: errs.slice(0, 3), cards });
  await ctx.close();
};
const queue = pages.slice();
await Promise.all([0, 1, 2].map(async () => { while (queue.length) { const pg = queue.shift(); try { await one(pg); } catch (e) { out.push({ path: pg, errs: ['probe: ' + String(e).slice(0, 200)], cards: [] }); } } }));
console.log(JSON.stringify(out)); await b.close();
"""


class _H(SimpleHTTPRequestHandler):
    pkg: Path = None

    def translate_path(self, path):
        p = path.split("?")[0]
        for name in ("modules.js", "modules.css", "tokens.css"):
            if p.endswith("/studio-modules/" + name):
                return str(self.pkg / name)
        return super().translate_path(path)

    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def log_message(self, *a, **k):
        pass


def _pages():
    out = [f"listen/{ix.parent.name}/index.html" for ix in sorted((SITE / "listen").glob("*/index.html"))
           if 'id="explorer"' in ix.read_text(encoding="utf-8")]
    if (SITE / "es/listen/how-to-listen/index.html").exists():
        out.append("es/listen/how-to-listen/index.html")
    return out


@pytest.fixture(scope="module")
def got(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("demo")
    _H.pkg = SITE / "listen/how-to-listen/studio-modules" if os.environ.get("MT_REVIEW_SHIPPED") else MO.package(tmp / "pkg")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(SITE)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    f = tmp / "p.mjs"
    f.write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/", json.dumps(_pages())], capture_output=True, text=True, timeout=1200)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


@NEEDS
def test_every_explorer_page_was_probed(got):
    assert {x["path"] for x in got} == set(_pages()) and len(_pages()) >= 2
    assert all(x["cards"] for x in got), [x["path"] for x in got if not x["cards"]]


@NEEDS
def test_every_demo_sounds_within_a_second(got):
    bad = [{"path": x["path"], "errs": x["errs"], "late": [c for c in x["cards"] if c["ms"] is None or c["ms"] > 1000]} for x in got]
    bad = [y for y in bad if y["errs"] or y["late"]]
    assert not bad, json.dumps(bad, ensure_ascii=False)[:4000]

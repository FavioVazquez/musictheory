"""Reading music's "Show it on the score" works for a reader (course review MUST-FIX, director 2026-11-29: in lessons 1-3,
16 of 18 presses left no score on screen; a press aimed at another record tab's score did nothing; the light was too
faint over the play shading). Every highlight button of the seven reading lessons, English and Spanish, is pressed on
the course's built pages with THIS tree's module package in place of the one the build shipped:
- the guide named by the button lights at least one sign (a guide on another tab is opened: the module asks with an
  "sm-highlight-request" event, else clicks the host's [data-sm-guide-tab]);
- a lit sign lies wholly inside the window and inside its score box;
- its outline is at least 2 px on screen and at least 3:1 against the score's paper (WCAG's non-text contrast);
at 1440 x 900 and 390 x 844 in the light theme and 1440 x 900 in the dark one.
The pages: $MT_READING_OUT (default the course lane's work/readtest2/out) and its Spanish twin ($MT_READING_OUT_ES, or es/
beside an en/ folder, or OUT-es); skipped without them, or without the headless shell ($MT_CHROME overrides its path).
Where the course's tabs do not carry data-sm-guide-tab yet, the test sets it from window.CH (and says so in its output),
so it checks the module's half of the contract on its own."""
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
CHROME = Path(os.environ["MT_CHROME"]) if os.environ.get("MT_CHROME") else ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"  # MT_CHROME: a headless shell elsewhere (a checkout without .browsers)
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
OUT = Path(os.environ.get("MT_READING_OUT", "<repo>/course/work/readtest2/out"))
LESSONS = ["reading-1-the-staff", "reading-2-note-names", "reading-3-rhythm", "reading-4-keys", "reading-5-piano-score",
           "reading-6-the-marks", "reading-7-chopin-waltz"]

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio'] });
const [base, lessons, configs] = [process.argv[2], JSON.parse(process.argv[3]), JSON.parse(process.argv[4])];
const out = [];
for (const [lang, w, hh, theme] of configs) for (const ls of lessons) {
  const ctx = await b.newContext({ viewport: { width: w, height: hh }, isMobile: w < 800, colorScheme: theme });
  await ctx.addInitScript(t => { try { localStorage.setItem('mt-theme', t); } catch (e) {} }, theme);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(`${base}${lang === 'en' ? '' : lang + '/'}listen/${ls}/index.html`, { waitUntil: 'load' }); await p.waitForTimeout(2500);  // the site's own layout: listen/ and es/listen/ (Spanish pages load shared files from /listen/)
  const shim = await p.evaluate(() => { const tabs = [...document.querySelectorAll('.cg-tab')]; let set = 0;
    tabs.forEach((t, i) => { if (!t.hasAttribute('data-sm-guide-tab') && window.CH && CH.guides[i]) { t.setAttribute('data-sm-guide-tab', CH.guides[i].id); set++; } }); return set; });
  const n = await p.locator('[data-sm-highlight]').count();
  for (let i = 0; i < n; i++) {
    const btn = p.locator('[data-sm-highlight]').nth(i);
    const key = await btn.getAttribute('data-sm-highlight');
    await btn.scrollIntoViewIfNeeded(); await btn.click();
    // a reader's wait, at most 4 s: until a lit sign lies wholly in the window and its box (the largest score, K. 525,
    // loads, lights and settles; on a busy box that took past 2 s), then measured
    await p.waitForFunction(key => { const [id] = key.split(' '), G = window.StudioModules && StudioModules.ListeningGuide, g = G && [...G._all].find(x => x.spec.id === id);
      if (!g) return false; const br = g.scoreBox.getBoundingClientRect();
      return [...g.scoreBox.querySelectorAll('rect.sm-lg-hlbox')].some(e => { const q = e.getBoundingClientRect(); return q.width > 0 && q.top >= 0 && q.bottom <= innerHeight && q.top >= br.top - 1 && q.bottom <= br.bottom + 1 && q.left >= br.left - 1 && q.right <= br.right + 1; }); },
      key, { timeout: 4000, polling: 100 }).catch(() => {});
    await p.waitForTimeout(150);
    const r = await p.evaluate(key => {
      const [id] = key.split(' '), G = window.StudioModules && StudioModules.ListeningGuide;
      const g = G && [...G._all].find(x => x.spec.id === id); if (!g) return { guide: false };
      const box = g.scoreBox, br = box.getBoundingClientRect(), lit = [...box.querySelectorAll('rect.sm-lg-hlbox')];
      const inView = lit.filter(e => { const q = e.getBoundingClientRect(); return q.width > 0 && q.top >= 0 && q.bottom <= innerHeight && q.left >= 0 && q.right <= innerWidth
        && q.top >= br.top - 1 && q.bottom <= br.bottom + 1 && q.left >= br.left - 1 && q.right <= br.right + 1; }).length;
      const lum = c => { const k = c.startsWith('color(') ? 1 : 255, m = c.replace(/^color\(srgb/, '').match(/[\d.]+/g).map(Number); const f = v => { v /= k; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
      let contrast = null, px = null;
      if (lit.length) { const cs = getComputedStyle(lit[0]); const a = lum(cs.stroke), c = lum(getComputedStyle(box).backgroundColor); contrast = (Math.max(a, c) + 0.05) / (Math.min(a, c) + 0.05); px = parseFloat(cs.strokeWidth); }
      const res = { guide: true, lit: lit.length, inView, contrast, px };
      g._clearHl(); return res;
    }, key);
    out.push({ lang, w, theme, lesson: ls, key, shim, errs: errs.slice(0, 2), ...r });
  }
  await ctx.close();
}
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

    def log_message(self, *a, **k):
        pass


NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (OUT / LESSONS[0] / "index.html").exists()),
                           reason="needs node, playwright-core, the headless shell and the course's built reading lessons ($MT_READING_OUT)")


@pytest.fixture(scope="module")
def presses(tmp_path_factory):
    tmp_path = tmp_path_factory.mktemp("hl")
    site = tmp_path / "site"
    site.mkdir()
    (site / "listen").symlink_to(OUT)
    # the Spanish build: $MT_READING_OUT_ES, else a sibling "es" of an "en" folder (a course pair, pub-<sha>/{en,es}), else OUT-es
    es = Path(os.environ["MT_READING_OUT_ES"]) if os.environ.get("MT_READING_OUT_ES") else OUT.parent / ("es" if OUT.name == "en" else OUT.name + "-es")
    langs = ["en"] + (["es"] if (es / LESSONS[0] / "index.html").exists() else [])
    if "es" in langs:
        (site / "es").mkdir()
        (site / "es" / "listen").symlink_to(es)
    # MT_HL_SHIPPED=1: the package the course build shipped (the fail-first run), else this tree's
    pkg = OUT / LESSONS[0] / "studio-modules" if os.environ.get("MT_HL_SHIPPED") else MO.package(tmp_path / "pkg")
    _H.pkg = pkg
    (tmp_path / "probe.mjs").write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(site)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    configs = [[lg, 1440, 900, "light"] for lg in langs] + [[lg, 390, 844, "light"] for lg in langs] + [[lg, 1440, 900, "dark"] for lg in langs]
    try:
        r = subprocess.run(["node", str(tmp_path / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/", json.dumps(LESSONS), json.dumps(configs)],
                           capture_output=True, text=True, timeout=3000)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout)
    assert len(got) >= 40 * len(configs) // len(langs), len(got)
    print(f"{len(got)} presses; tabs labelled by the test where the course had not: {sum(1 for x in got if x['shim'])} presses")
    return got


@NEEDS
def test_a_press_brings_its_lit_signs_into_view_with_contrast(presses):
    """The module's half: every press whose guide lights something opens that guide's tab, shows a lit sign wholly in
    the window and its score box, outlined 2 px at 3:1 or more."""
    bad = [x for x in presses if x["errs"] or not x.get("guide") or (x.get("lit") and (not x.get("inView") or (x.get("contrast") or 0) < 3 or (x.get("px") or 0) < 2))]
    assert not bad, f"{len(bad)} of {len(presses)} presses: " + json.dumps(bad[:8], ensure_ascii=False)


@NEEDS
def test_every_press_lights_something(presses):
    """The data half: every lesson's highlight finds its signs in the engraving it names (a press on a type the
    engraving lacks shows nothing: the course's BWV 846 before the 2026-11-29 re-engraving had no fermata)."""
    none = sorted({(x["lesson"], x["key"]) for x in presses if x.get("guide") and not x.get("lit")})
    assert not none, f"{len(none)} highlights light nothing: {none}"

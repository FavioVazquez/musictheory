"""Reading music's guides, design's gate of the course pair 0fbce50 (2026-11-29), on the course's built pages with THIS
tree's module package, lessons 1-7, English and Spanish, at 1440 and 390:
- a guide with fewer than two sections draws no Sections row (lessons 1 and 4 drew a lone hairline over ~90 px of empty
  paper); a guide with two or more draws it;
- the speed buttons read 1×, 0.75×, 0.5× (0,75× and 0,5× in Spanish) at the bar's own size, not the ¾ and ½ glyphs
  that drew about 7 px tall.
The pages: $MT_READING_SITE (default the course lane's work/readtest5/site, listen/ and es/listen/). MT_REVIEW_SHIPPED=1
serves the package the build shipped (the fail-first run)."""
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
CHROME = Path(os.environ["MT_CHROME"]) if os.environ.get("MT_CHROME") else ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
SITE = Path(os.environ.get("MT_READING_SITE", str(ROOT.parents[1] / "upbeat-mcclintock-aa1753/course/work/readtest5/site")))
LESSONS = ["reading-1-the-staff", "reading-2-note-names", "reading-3-rhythm", "reading-4-keys", "reading-5-piano-score",
           "reading-6-the-marks", "reading-7-chopin-waltz"]

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio'] });
const [base, lessons] = [process.argv[2], JSON.parse(process.argv[3])]; const out = [];
for (const [lang, w, hh] of [['', 1440, 900], ['es/', 1440, 900], ['', 390, 844], ['es/', 390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: hh }, isMobile: w < 800 });
  for (const ls of lessons) {
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
    await p.goto(`${base}${lang}listen/${ls}/index.html`, { waitUntil: 'load' }); await p.waitForTimeout(1800);
    const g = await p.evaluate(() => [...StudioModules.ListeningGuide._all].map(g => {
      const fr = g.root.querySelector('.sm-lg-formrow'), bar = g.root.querySelector('.sm-lg-readbar, .sm-lg-ovl');
      const rates = [...g.root.querySelectorAll('.sm-lg-speed button')];
      return { id: g.spec.id, sections: (g.sections || []).length, row: fr ? Math.round(fr.getBoundingClientRect().height) : 0,
        rates: rates.map(b => b.textContent), rateFont: rates.length ? parseFloat(getComputedStyle(rates[0]).fontSize) : null };
    }));
    out.push({ lang: lang || 'en', w, ls, errs: errs.slice(0, 1), g });
    await p.close();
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

    def handle(self):
        try:
            super().handle()
        except ConnectionResetError:
            pass

    def log_message(self, *a, **k):
        pass


@pytest.fixture(scope="module")
def got(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("bars")
    _H.pkg = SITE / "listen" / LESSONS[0] / "studio-modules" if os.environ.get("MT_REVIEW_SHIPPED") else MO.package(tmp / "pkg")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(SITE)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    f = tmp / "p.mjs"
    f.write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/", json.dumps(LESSONS)], capture_output=True, text=True, timeout=900)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (SITE / "listen" / LESSONS[0] / "index.html").exists()),
                           reason="needs node, playwright-core, the headless shell and the course's built reading lessons ($MT_READING_SITE)")


@NEEDS
def test_no_sections_row_under_two_sections(got):
    rows = [(x["lang"], x["w"], x["ls"], g["id"], g["sections"], g["row"]) for x in got for g in x["g"]]
    assert any(r[4] < 2 for r in rows) and any(r[4] >= 2 for r in rows), rows  # both kinds are on the track
    bad = [r for r in rows if (r[4] < 2 and r[5] > 0) or (r[4] >= 2 and r[5] < 10)]
    assert not bad and not any(x["errs"] for x in got), json.dumps(bad, ensure_ascii=False)


@NEEDS
def test_speed_reads_as_numbers(got):
    want = {"en": ["1×", "0.75×", "0.5×"], "es": ["1×", "0,75×", "0,5×"]}
    bad = [(x["lang"], x["w"], x["ls"], g["id"], g["rates"], g["rateFont"]) for x in got for g in x["g"]
           if g["rates"] and (g["rates"] != want["es" if x["lang"].startswith("es") else "en"] or (g["rateFont"] or 0) < 12)]
    assert any(g["rates"] for x in got for g in x["g"]), "no speed buttons on the track"
    assert not bad, json.dumps(bad, ensure_ascii=False)

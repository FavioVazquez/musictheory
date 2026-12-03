"""The Experiment page has no empty stretch under the samples' licence note (design's Q-GAP on 955eff3, 2026-11-28: at
1024-1440, EN and ES, 226-303 px of empty page between "9,919 of the 15,044 scores..." and "One time axis, one pitch
axis", because the samples' column ran past the text column). Rendered from a built tree's Experiment pages
(MT_I18N_BOTH, default out/.out-i18n-both; skipped when there is none) with this tree's experiment.js (MT_WEB for
another tree's) in place of the one the build embedded, in headless Chromium:
- side by side (1024 x 768, 1280 x 720, 1440 x 900, 1920 x 1080): from the licence note's last line to the next
  heading at most 160 px (Q-GAP's limit), and the side-by-side score columns at least 24 px under the samples' last line;
- stacked (390 x 844): the next section where it was (nothing lifted), nothing overlapping."""
import json
import os
import shutil
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = Path(os.environ.get("MT_WEB", ROOT / "src/studio/web"))
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
BUILD = Path(os.environ.get("MT_I18N_BOTH", ROOT / "out/.out-i18n-both"))
PAGES = {"en": "experiment/index.html", "es": "es/experiment/index.html"}
MARK = "const s4 = h('section', { class: 'sec', id: 'wrote'"  # experiment.js's own line, to find its script

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const out = {};
for (const [lang, rel] of JSON.parse(process.argv[3])) for (const [w, hh] of [[1024, 768], [1280, 720], [1440, 900], [1920, 1080], [390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: hh }, isMobile: w < 800 }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(process.argv[2] + rel, { waitUntil: 'load' }); await p.waitForTimeout(2500);
  await p.evaluate(() => document.querySelector('#wrote').scrollIntoView()); await p.waitForTimeout(800);
  out[`${lang}-${w}`] = await p.evaluate(() => {
    const Y = r => r + scrollY, ink = el => Math.max(...[...el.children].filter(e => e.getClientRects().length).map(e => Y(e.getBoundingClientRect().bottom)));
    const w = document.querySelector('#wrote'), L = w.querySelector('.row > .l'), R = w.querySelector('.row > .r'), s = document.querySelector('section.sbs');
    const lic = document.querySelector('.licnote').getBoundingClientRect(), h2 = s.querySelector('h2').getBoundingClientRect(), cols = s.querySelector('.cols').getBoundingClientRect();
    const lr = L.getBoundingClientRect(), rr = R.getBoundingClientRect();
    return { side: Math.abs(lr.top - rr.top) <= 2 && rr.left >= lr.right - 1, lic: Y(lic.bottom), h2: Y(h2.top), cols: Y(cols.top), rInk: ink(R), lInk: ink(L), lift: s.style.marginTop || '' };
  });
  out[`${lang}-${w}`].errs = errs;
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


class _Handler(SimpleHTTPRequestHandler):
    overrides: dict = {}

    def do_GET(self):  # noqa: N802
        body = self.overrides.get(self.path.split("?")[0].lstrip("/"))
        if body is None:
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a, **k):
        pass


def _with_this_js(html: str) -> str:
    """The page as built, its embedded experiment.js replaced by this tree's: page.py writes the file last in its script
    (after the prelude, sound.js and langbar.js), so the script's text from the file's first line on is swapped."""
    mine = (WEB / "experiment.js").read_text(encoding="utf-8")
    first = mine.split("\n", 1)[0]
    m = html.index(MARK)
    s0 = html.rindex("<script>", 0, m)
    i, e = html.index(first, s0), html.index("</script>", m)
    assert i < m, "experiment.js's first line is not before its own line in the page"
    return html[:i] + mine.replace("</script", "<\\/script") + html[e:]


@pytest.mark.skipif(not all((BUILD / p).exists() for p in PAGES.values()), reason="needs a built tree with both Experiment pages (MT_I18N_BOTH)")
@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")), reason="needs node, playwright-core and the headless shell")
def test_no_empty_stretch_under_the_licence_note(tmp_path):
    _Handler.overrides = {rel: _with_this_js((BUILD / rel).read_text(encoding="utf-8")).encode() for rel in PAGES.values()}
    (tmp_path / "probe.mjs").write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Handler, directory=str(BUILD)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(tmp_path / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/", json.dumps(list(PAGES.items()))],
                           capture_output=True, text=True, timeout=300)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout)
    bad = []
    for key, v in got.items():
        if v["errs"]:
            bad.append((key, "page errors", v["errs"][:2]))
        if key.endswith("-390"):
            if v["side"] or v["lift"]:
                bad.append((key, "the phone's stacked columns lifted", v))
            continue
        if not v["side"]:
            bad.append((key, "columns not side by side", v))
        if v["h2"] - v["lic"] > 160:
            bad.append((key, f"{round(v['h2'] - v['lic'])} px empty under the licence note", v))
        if v["cols"] - v["rInk"] < 24:
            bad.append((key, f"the score columns {round(v['cols'] - v['rInk'])} px under the samples' last line", v))
    assert not bad, "\n".join(map(str, bad))

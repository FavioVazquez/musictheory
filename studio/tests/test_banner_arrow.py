"""The phase-one research banner's link keeps its arrow with its last word, and a showcase card keeps "n.º 1", "© 2007"
and "CC BY-SA 2.0" on one line (design's hunt on 6315f84: on the Spanish pages at 320 "→" stood alone on its own line,
and Roll, Jordan, Roll broke "n.º" / "1", "©" / "2007", "CC" / "BY-SA"). Rendered from a built tree's phase-one pages (MT_I18N_BOTH, default
out/.out-i18n-both; skipped when there is none) with this tree's app.js in place of the one the build embedded, in
headless Chromium at 320, 390 and 1440, English and Spanish."""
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
WEB = Path(os.environ.get("MT_WEB", ROOT / "src/studio/web"))  # another tree's web/ for a fail-first run
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
BUILD = Path(os.environ.get("MT_I18N_BOTH", ROOT / "out/.out-i18n-both"))
PAGES = {"en": "model-samples/phase-one/index.html", "es": "es/model-samples/phase-one/index.html"}
SHOWCASE = {"en": "showcase/index.html", "es": "es/showcase/index.html"}

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const out = {};
for (const [lang, rel] of JSON.parse(process.argv[3])) for (const w of [320, 390, 1440]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 800 }, isMobile: w < 800 }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(process.argv[2] + rel, { waitUntil: 'load' }); await p.waitForTimeout(1500);
  out[`${lang}-${w}`] = await p.evaluate(() => {
    const a = document.querySelector('.site-banner .banner-link'); if (!a) return { none: true };
    const t = [...a.childNodes].filter(n => n.nodeType === 3).pop(), s = t.data, k = s.lastIndexOf('→');
    if (k < 0) return { text: s, arrow: false };
    // the arrow and the word before it: one line
    const j = s.slice(0, k).trimEnd().search(/\S+$/), r = document.createRange(); r.setStart(t, j); r.setEnd(t, k + 1);
    const tops = new Set([...r.getClientRects()].filter(x => x.width > 0).map(x => Math.round(x.top)));
    return { text: s, arrow: true, lines: tops.size };
  });
  out[`${lang}-${w}`].errs = errs;
  await ctx.close();
}
for (const [lang, rel] of JSON.parse(process.argv[4])) for (const w of [320, 390]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 800 }, isMobile: true }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(process.argv[2] + rel, { waitUntil: 'load' }); await p.waitForTimeout(2000);
  out[`showcase-${lang}-${w}`] = await p.evaluate(() => {
    const res = [], tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), re = /(n\.º|No\.)[  ]\d|©[  ]\d|CC[  ]BY-⁠?SA[  ]\d\.\d/g;
    for (let n; (n = tw.nextNode());) {
      if (!n.parentElement || !n.parentElement.getClientRects().length) continue;
      for (let m; (m = re.exec(n.data));) { const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
        res.push({ text: m[0], lines: new Set([...r.getClientRects()].filter(x => x.width > 0).map(x => Math.round(x.top))).size }); }
    }
    return { toks: res };
  });
  out[`showcase-${lang}-${w}`].errs = errs;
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


def _with_this_app_js(html: str) -> str:
    """The page as built, its embedded app.js replaced by this tree's (page.py embeds it whole in one script tag)."""
    scripts, k = [], 0
    while (k := html.find("<script>", k)) >= 0:
        e = html.index("</script>", k)
        scripts.append((k + len("<script>"), e))
        k = e
    mine = (WEB / "app.js").read_text(encoding="utf-8")
    # app.js is the embedded script that holds the banner's renderer
    hits = [(s, e) for s, e in scripts if "class: 'site-banner'" in html[s:e]]
    assert len(hits) == 1, len(hits)
    s, e = hits[0]
    return html[:s] + mine.replace("</script", "<\\/script") + html[e:]


@pytest.mark.skipif(not all((BUILD / p).exists() for p in [*PAGES.values(), *SHOWCASE.values()]), reason="needs a built tree with both phase-one pages (MT_I18N_BOTH)")
@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")), reason="needs node, playwright-core and the headless shell")
def test_the_banner_arrow_keeps_its_last_word(tmp_path):
    _Handler.overrides = {rel: _with_this_app_js((BUILD / rel).read_text(encoding="utf-8")).encode() for rel in [*PAGES.values(), *SHOWCASE.values()]}
    (tmp_path / "probe.mjs").write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Handler, directory=str(BUILD)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(tmp_path / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/", json.dumps(list(PAGES.items())), json.dumps(list(SHOWCASE.items()))],
                           capture_output=True, text=True, timeout=300)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout)
    for key, v in got.items():
        assert not v.get("errs"), (key, v.get("errs"))
        assert not v.get("none"), (key, "no banner link")
        if key.startswith("showcase"):
            assert v["toks"], (key, "no number, year or licence name found")
            assert not [t for t in v["toks"] if t["lines"] > 1], (key, [t for t in v["toks"] if t["lines"] > 1][:4])
            continue
        if v["arrow"]:
            assert v["lines"] == 1, (key, "the arrow is alone on a line", v["text"])

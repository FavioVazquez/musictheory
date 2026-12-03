"""The reading-practice tool in the module package (studio modules.package): a bundle of its own, studio-modules/
practice.js (the practice strings in every catalogue language, then practice-core, -levels, -tap, -input and the
panel), with practice.css, practice-glyphs.json and practice-rhythms.json beside OFL-Leipzig.txt (release's guard,
396c41f: every copy of a file with Leipzig outlines sits beside the notice). modules.js is the same with or without it
(a page that does not practise loads nothing more). A page that loads modules.js and practice.js mounts the panel and
speaks the page's language."""
import json
import shutil
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from studio import i18n
from studio import modules as MO

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "src/studio/web/modules"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"


def test_the_package_carries_the_tool(tmp_path):
    d = MO.package(tmp_path)
    for f in ("practice.js", "practice.css", "practice-glyphs.json", "practice-rhythms.json", "OFL-Leipzig.txt"):
        assert (d / f).exists(), f
    js = (d / "practice.js").read_text(encoding="utf-8")
    for part in ("MTPractice", "MTPracticeLevels", "MTTap", "MTPracticeInput", "ReadingPractice"):
        assert part in js, part
    assert '"practice.title"' in js and i18n.t("practice.title", "es") in js  # the strings, Spanish too
    assert (d / "practice-glyphs.json").read_bytes() == (MOD / "practice-glyphs.json").read_bytes()
    assert '"practice.title"' not in (d / "modules.js").read_text(encoding="utf-8")  # modules.js unchanged: no practice strings
    assert "ReadingPractice" not in (d / "modules.js").read_text(encoding="utf-8")


@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")), reason="needs node, playwright-core and the headless shell")
def test_a_page_mounts_it_from_the_package(tmp_path):
    MO.package(tmp_path)
    for lang in ("en", "es"):
        (tmp_path / f"{lang}.html").write_text(f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<link rel="stylesheet" href="studio-modules/fonts.css"><link rel="stylesheet" href="studio-modules/tokens.css"><link rel="stylesheet" href="studio-modules/practice.css"></head>
<body><div id="p"></div><script src="studio-modules/modules.js"></script><script src="studio-modules/practice.js"></script>
<script>window.__p = new StudioModules.ReadingPractice(document.getElementById('p'), {{ level: 'treble-N2' }});</script></body></html>""", encoding="utf-8")
    probe = tmp_path / "p.mjs"
    probe.write_text(r"""
import { chromium } from %s;
const b = await chromium.launch({ executablePath: %s });
const out = {};
for (const lang of ['en', 'es']) {
  const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(process.argv[2] + lang + '.html'); await p.waitForTimeout(1200);
  out[lang] = await p.evaluate(() => ({ title: document.querySelector('#p .pr-title').textContent, drawn: !!document.querySelector('#p .pr-staff .pr-note'),
    letters: [...document.querySelectorAll('#p .pr-letter')].map(b => b.textContent) }));
  out[lang].errs = errs; await p.close();
}
console.log(JSON.stringify(out)); await b.close();
""" % (json.dumps(str(PLAYWRIGHT)), json.dumps(str(CHROME))), encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(tmp_path)))
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(probe), f"http://127.0.0.1:{httpd.server_address[1]}/"], capture_output=True, text=True, timeout=120)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout)
    assert got["en"] == {"title": "Practice reading", "drawn": True, "letters": list("CDEFGAB"), "errs": []}, got["en"]
    assert got["es"]["title"] == i18n.t("practice.title", "es") and got["es"]["drawn"] and got["es"]["letters"][0] == "Do" and not got["es"]["errs"], got["es"]

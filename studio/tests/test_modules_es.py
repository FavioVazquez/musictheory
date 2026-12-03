"""The studio modules in Spanish (director 2026-11-28, from design's find: the course's /es/ chapters showed the modules'
own words in English, from 4fdd47a's English-only bundle): built from a course chapter's specs into the modules' demo
page in lang es, every module on it (the guides, the explorer, the kit's aids) renders, and none shows an English text
of the catalogue's sound.* or modules.* whose Spanish differs (a guide's own words are the course's spec: not counted).
The chapter: $MT_COURSE_CHAPTER (a built course chapter folder with specs/ and media/), else skipped."""
import json
import os
import shutil
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from studio import i18n

ROOT = Path(__file__).resolve().parents[1]
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
from _course_out import course_out  # noqa: E402
CHAPTER = Path(os.environ.get("MT_COURSE_CHAPTER", course_out() / "ragtime-to-jazz"))
needs = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (CHAPTER / "specs" / "index.json").exists()),
                           reason="needs node, playwright-core, the headless shell and a built course chapter ($MT_COURSE_CHAPTER)")


def _runs() -> list[tuple[str, str]]:
    """(key, the English text's longest literal run of 10+ characters) for each module text whose Spanish differs."""
    import re
    en, es, out = i18n.catalog("en"), i18n.catalog("es"), []
    for k, v in en.items():
        if not k.startswith(("modules.", "sound.")) or es.get(k) == v:
            continue
        runs = sorted((x.strip() for x in re.split(r"\{\w+\}|<[^>]*>", v) if len(x.strip()) >= 10 and re.search(r"[a-z]{3}", x, re.I)),
                      key=len, reverse=True)
        if runs and runs[0] not in es.get(k, ""):
            out.append((k, runs[0]))
    return out


@needs
def test_every_module_speaks_spanish_on_a_spanish_page(tmp_path):
    from studio import modules as MO
    out = tmp_path / "demo"
    MO.demo(out, CHAPTER, lang="es")
    spec_text = "\n".join(f.read_text(encoding="utf-8") for f in (CHAPTER / "specs").glob("*.json"))
    runs = [(k, run) for k, run in _runs() if run not in spec_text]  # the course's own words (its spec, in English here) aside
    index = json.loads((CHAPTER / "specs" / "index.json").read_text(encoding="utf-8"))
    empty = not index.get("guides") and not index.get("explorer")  # the spec lists no module (the course's what-came-after)
    families = sorted({(x.get("family") or "") for x in json.loads((CHAPTER / "specs" / "explorer.json").read_text()).get("instruments", [])
                       if isinstance(x, dict)} - {""}) if (CHAPTER / "specs" / "explorer.json").exists() else []
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
for (const w of [1440, 390]) {{
  const ctx = await b.newContext({{ viewport: {{ width: w, height: 900 }} }}); const p = await ctx.newPage();
  const errs = [], miss = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => {{ if (m.type() === 'error' && /i18n/.test(m.text())) miss.push(m.text()); }});
  await p.goto(process.argv[2] + 'index.html', {{ waitUntil: 'load' }}); await p.waitForTimeout(2500);
  await p.evaluate(async () => {{ for (let y = 0; y < document.documentElement.scrollHeight; y += 600) {{ scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); }} }});
  await p.waitForTimeout(800);
  const text = await p.evaluate(() => {{ const o = [document.body.innerText]; for (const e of document.querySelectorAll('body *')) for (const a of ['aria-label', 'title', 'alt', 'placeholder', 'aria-valuetext']) if (e.hasAttribute(a)) o.push(e.getAttribute(a)); return o.join('\\n').replace(/\\s+/g, ' '); }});
  out[w] = {{ lang: await p.evaluate(() => document.documentElement.lang), text, errs, miss, mods: await p.evaluate(() => document.querySelectorAll('[class^="sm-"]').length),
    fam: await p.evaluate(() => [...document.querySelectorAll('.sm-ie-fam')].map(e => e.textContent)) }};
  await ctx.close();
}}
console.log(JSON.stringify(out)); await b.close();
""", encoding="utf-8")
    handler = partial(SimpleHTTPRequestHandler, directory=str(out))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(tmp_path / "run.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/"],
                           capture_output=True, text=True, timeout=240)
    finally:
        httpd.shutdown()
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout)
    for w, g in got.items():
        # a chapter whose spec lists modules shows them (over 50 module elements); one that lists none shows none
        assert g["lang"] == "es" and (g["mods"] == 0 if empty else g["mods"] > 50) and not g["errs"] and not g["miss"], (w, empty, g["errs"], g["miss"][:3], g["mods"])
        hits = [(k, run) for k, run in runs if run in g["text"]]
        assert not hits, (w, hits[:10])
        if families:  # the explorer's eyebrows: the families' Spanish names, never the spec's codes
            want = {i18n.t(f"modules.family.{f.lower()}", "es") for f in families}
            assert g["fam"] and set(g["fam"]) <= want, (w, sorted(set(g["fam"])), sorted(want))

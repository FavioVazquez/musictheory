"""The sound control speaks the page's language on a page that copies sound.js alone (the home page, home-hero 2026-11-28:
its /es/ check failed on the control's English), and a host sets its own narrow width (design's picker spec 53516e2:
under 520 px the home bar is [mark][Menu][ES][sound], every target 44 px, where the 380 px default left a mute + a 20 px
chevron). sound.js carries the catalogue's sound.* texts for en and es, used when no MT_I18N is on the page."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from studio import i18n

ROOT = Path(__file__).resolve().parents[1]
SOUND = ROOT / "src/studio/web/sound.js"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
needs = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")), reason="needs node, playwright-core and the headless shell (studio/tools)")


def _tables() -> dict:
    src = SOUND.read_text(encoding="utf-8")
    body = src[src.index("const SOUND_TEXT = ") + len("const SOUND_TEXT = "):]
    body = body[: body.index("};") + 1]
    r = subprocess.run(["node", "-e", f"process.stdout.write(JSON.stringify({body}))"], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_the_built_in_texts_are_the_catalogues():
    t = _tables()
    for lang in ("en", "es"):
        want = {k[len("sound."):]: v for k, v in i18n.catalog(lang).items() if k.startswith("sound.")}
        assert want and t[lang] == want, lang


def _page(tmp_path, name, lang, call):
    f = tmp_path / f"{name}.html"
    f.write_text(f"<!doctype html><html lang={lang}><meta charset=utf-8><meta name=viewport content='width=device-width'>"
                 "<body style='margin:0'><header style='display:flex;justify-content:flex-end'><span id=slot></span></header>"
                 f"<script>{SOUND.read_text(encoding='utf-8')}</script><script>document.getElementById('slot').append(MTSound.control({call}))</script>",
                 encoding="utf-8")
    return f


@needs
def test_sound_js_alone_speaks_the_pages_language_and_takes_the_hosts_width_and_words(tmp_path):
    pages = {"es": _page(tmp_path, "es", "es", "{narrow: '(max-width:519px)'}"), "en": _page(tmp_path, "en", "en", ""),
             "lab": _page(tmp_path, "lab", "en", "{labels: {'settings.aria': 'Audio settings'}}")}
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
for (const [name, file, w] of [['es390', {json.dumps(str(pages['es']))}, 390], ['es520', {json.dumps(str(pages['es']))}, 520], ['en390', {json.dumps(str(pages['en']))}, 390], ['lab390', {json.dumps(str(pages['lab']))}, 390]]) {{
  const ctx = await b.newContext({{ viewport: {{ width: w, height: 700 }}, isMobile: true, hasTouch: true }});
  const p = await ctx.newPage(); const errs = []; p.on('console', m => {{ if (m.type() === 'error') errs.push(m.text()); }});
  await p.goto('file://' + file);
  out[name] = await p.evaluate(() => {{ const c = document.querySelector('.mt-sound'), m = c.querySelector('.mt-sound-mute'), ch = c.querySelector('.mt-sound-chev');
    return {{ narrow: c.classList.contains('mt-sound-narrow'), mute: [Math.round(m.getBoundingClientRect().width), Math.round(m.getBoundingClientRect().height)],
      chevron: getComputedStyle(ch).display !== 'none', label: m.getAttribute('aria-label'), chev: ch.getAttribute('aria-label'),
      sheet: c.querySelector('.mt-sound-sheet').getAttribute('aria-label'), sw: c.querySelector('.mt-sound-sw').textContent, muted: MTSound.muted }}; }});
  out[name].errors = errs; await ctx.close();
}}
console.log(JSON.stringify(out)); await b.close();
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    g = json.loads(r.stdout)
    es = lambda k: i18n.t(k, "es")  # noqa: E731
    on = "off" if g["es390"]["muted"] else "on"
    assert g["es390"]["narrow"] and g["es390"]["mute"] == [44, 44] and not g["es390"]["chevron"], g["es390"]
    assert g["es390"]["label"] == es(f"sound.mute.narrow_{on}_aria") and g["es390"]["sheet"] == es("sound.sheet.aria"), g["es390"]
    assert g["es390"]["sw"] == es("sound.sheet.mute") and not g["es390"]["errors"], g["es390"]
    assert not g["es520"]["narrow"] and g["es520"]["chevron"] and g["es520"]["label"] == es(f"sound.mute.{on}_aria"), g["es520"]
    # the default width (380) at 390, in English: as before
    assert not g["en390"]["narrow"] and g["en390"]["chevron"] and g["en390"]["chev"] == i18n.t("sound.settings.aria"), g["en390"]
    assert g["lab390"]["chev"] == "Audio settings" and g["lab390"]["label"] == i18n.t(f"sound.mute.{on}_aria"), g["lab390"]

"""One theme switch in the top bar of every studio page (owner via the director, 2026-11-30; design's spec
design/critique/2026-11-30-spec-theme-switch.md, the kit in web/theme/ copied from design 31c7f40).

On a built public site ($MT_THEME_SITE, default studio/out-public), for experiment, showcase, story, model-samples and
atlas (Explore), EN and ES, at 1440 and 390:
- the stored theme applies before the first paint: localStorage 'mt-theme' is written once, on a blank page of the
  same origin, before the first load (design's shared-browser rule: never re-written per page); on every page
  data-theme already equals it when <body> first appears (a MutationObserver from an init script that only records);
- exactly one switch, [data-mt-theme], the last control of the top bar, 44 x 44, 8 px after the sound control, named
  "Dark theme" / "Tema oscuro", aria-pressed true exactly in dark;
- a press stores the choice and it carries: dark on the showcase (EN) is dark on the experiment page (ES) before
  paint, a press there back to light is light on the atlas (EN) and the story (ES) before paint;
- nothing in the build reads or writes the old key 'studio-theme'.
Fail-first: the launch build (c7a157a7, 27868d5) keeps the choice under 'studio-theme', and the experiment and atlas
pages have no switch at all."""
import json
import os
import shutil
import subprocess
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
SITE = Path(os.environ.get("MT_THEME_SITE", str(ROOT / "out-public")))
PAGES = ["showcase/index.html", "story/index.html", "model-samples/phase-one/index.html", "atlas/index.html",
         "experiment/index.html"]  # the app pages, Explore, Experiment
ALL = PAGES + ["es/" + p for p in PAGES]

NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")
                                and all((SITE / p).exists() for p in ALL)),
                           reason="needs node, playwright-core, the headless shell and a built public site ($MT_THEME_SITE)")

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const base = process.argv[2], pages = JSON.parse(process.argv[3]), out = { pages: {}, carry: [] };
// records the theme on <html> when <body> first appears; writes nothing
const rec = () => { const o = new MutationObserver(() => { if (document.body && !window.__atBody) { window.__atBody = document.documentElement.dataset.theme || 'unset'; o.disconnect(); } });
  o.observe(document, { childList: true, subtree: true }); };
const state = () => {
  const bs = [...document.querySelectorAll('[data-mt-theme]')], btn = bs[0];
  const bar = document.querySelector('header.top, header.bar');
  const r = btn && btn.getBoundingClientRect();
  const snd = bar && bar.querySelector('.mt-sound');
  const s = snd && snd.getBoundingClientRect();
  // the bar's controls in reading order, by their right edge: the switch must be the last one shown
  const ctl = bar ? [...bar.querySelectorAll('a, button')].filter(e => { const q = e.getBoundingClientRect(); return q.width > 0 && q.height > 0 && getComputedStyle(e).visibility !== 'hidden'; }) : [];
  const last = ctl.sort((x, y) => x.getBoundingClientRect().right - y.getBoundingClientRect().right).pop();
  return { atBody: window.__atBody, theme: document.documentElement.dataset.theme, n: bs.length, inBar: !!(btn && bar && bar.contains(btn)),
           last: !!(btn && last === btn), w: r ? Math.round(r.width) : null, h: r ? Math.round(r.height) : null,
           gap: r && s ? Math.round(r.left - s.right) : null, label: btn && btn.getAttribute('aria-label'), pressed: btn && btn.getAttribute('aria-pressed'), title: btn && btn.getAttribute('title'),
           note: (() => { const id = btn && btn.getAttribute('aria-describedby'), e = id && document.getElementById(id); return e ? e.textContent : null; })(),
           stored: (() => { try { return localStorage.getItem('mt-theme'); } catch (e) { return 'x'; } })(),
           old: (() => { try { return localStorage.getItem('studio-theme'); } catch (e) { return 'x'; } })() };
};
for (const W of [1440, 390]) {
  for (const preset of ['dark', 'light']) {
    const ctx = await b.newContext({ viewport: { width: W, height: 900 } }); await ctx.addInitScript(rec);
    const p = await ctx.newPage();
    await p.goto(`${base}blank.html`); await p.evaluate(t => localStorage.setItem('mt-theme', t), preset);  // once, before the first load
    for (const pg of pages) { await p.goto(`${base}${pg}`, { waitUntil: 'load' }); await p.waitForTimeout(400); out.pages[`${pg}@${W}@${preset}`] = await p.evaluate(state); }
    await ctx.close();
  }
}
// a press carries across pages and languages
{ const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }); await ctx.addInitScript(rec); const p = await ctx.newPage();
  await p.goto(`${base}blank.html`); await p.evaluate(() => localStorage.setItem('mt-theme', 'light'));
  const step = async (pg, press) => { await p.goto(`${base}${pg}`, { waitUntil: 'load' }); await p.waitForTimeout(400); const a = await p.evaluate(state);
    let after = null; if (press) { const btn = p.locator('[data-mt-theme]').first(); if (await btn.count()) { await btn.click(); await p.waitForTimeout(150); after = await p.evaluate(state); } }
    out.carry.push({ pg, ...a, after }); };
  const n = pages.length / 2, seq = [[pages[0], true], [pages[n + 1], true], [pages[n - 1], false], [pages[n], false]];
  for (const [pg, press] of seq) await step(pg, press);   // light -> dark on the first; dark before paint on the second, -> light; light on the rest
  await ctx.close(); }
// the old key, set before the first load, becomes mt-theme before paint and is removed
{ const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }); await ctx.addInitScript(rec); const p = await ctx.newPage();
  await p.goto(`${base}blank.html`); await p.evaluate(() => localStorage.setItem('studio-theme', 'dark'));
  await p.goto(`${base}${pages[0]}`, { waitUntil: 'load' }); await p.waitForTimeout(300); out.migrate = await p.evaluate(state); await ctx.close(); }
console.log(JSON.stringify(out)); await b.close();
"""


class _H(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path.split("?")[0] == "/blank.html":
            return str(_H.blank)
        return super().translate_path(path)

    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def log_message(self, *a, **k):
        pass


@pytest.fixture(scope="module")
def got(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("theme")
    _H.blank = tmp / "blank.html"
    _H.blank.write_text("<!doctype html><title>blank</title>", encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(SITE)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    f = tmp / "p.mjs"
    f.write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    env = dict(os.environ, DBUS_SESSION_BUS_ADDRESS="disabled:", XDG_CACHE_HOME=tempfile.mkdtemp(dir=tmp))
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/", json.dumps(ALL)],
                           capture_output=True, text=True, timeout=900, env=env)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


@NEEDS
def test_the_stored_theme_applies_before_paint_on_every_page(got):
    bad = {k: (v.get("atBody"), v.get("theme")) for k, v in got["pages"].items() if not (v.get("atBody") == v.get("theme") == k.rsplit("@", 1)[1])}
    assert not bad, bad


@NEEDS
def test_one_switch_last_in_the_bar_named_and_pressed(got):
    bad = {}
    for k, v in got["pages"].items():
        dark = k.endswith("@dark")
        want = "Tema oscuro" if k.startswith("es/") else "Dark theme"
        ok = (v["n"] == 1 and v["inBar"] and v["last"] and v["w"] == 44 and v["h"] == 44 and v["label"] == want
              and v["pressed"] == ("true" if dark else "false") and (v["gap"] is None or v["gap"] == 8))
        if not ok:
            bad[k] = v
    assert not bad, json.dumps(bad)[:3000]


@NEEDS
def test_a_press_carries_across_pages_and_languages(got):
    a, e, *rest = got["carry"]
    assert not a["pg"].startswith("es/") and e["pg"].startswith("es/"), (a["pg"], e["pg"])  # EN to ES and back
    assert a["after"] and a["after"]["theme"] == "dark" and a["after"]["stored"] == "dark" and a["after"]["old"] is None, a
    assert e.get("atBody") == "dark" and e["after"] and e["after"]["theme"] == "light" and e["after"]["stored"] == "light", e
    for x in rest:
        assert x.get("atBody") == x.get("theme") == "light", x


@NEEDS
def test_nothing_uses_the_old_key():
    # only the kit's head script names it: the one-time migration (a valid mt-theme wins; studio-theme is then removed)
    head = (ROOT / "src/studio/web/theme/head.html").read_bytes().rstrip(b"\n")
    hits = [str(f.relative_to(SITE)) for f in SITE.rglob("*") if f.is_file() and f.suffix in (".html", ".js")
            and b"studio-theme" in f.read_bytes().replace(head, b"")]
    assert not hits, hits[:10]


@NEEDS
def test_a_stored_studio_theme_is_migrated_before_paint(got):
    m = got["migrate"]
    assert m["atBody"] == m["theme"] == "dark" and m["stored"] == "dark" and m["old"] is None, m


@NEEDS
def test_the_experiment_page_says_it_stays_night(got):
    # design (2026-11-30): Experiment is night in both themes; its switch's title says so and a hidden note describes it,
    # while its name stays the kit's
    want = {"en": ("Dark theme (this page is night in both)", "This page is night in both themes."),
            "es": ("Tema oscuro (esta página es de noche en ambos)", "Esta página es de noche en ambos temas.")}
    bad = {k: (v["title"], v["note"]) for k, v in got["pages"].items() if k.split("@")[0].endswith("experiment/index.html")
           and (v["title"], v["note"]) != want["es" if k.startswith("es/") else "en"]}
    assert not bad, bad

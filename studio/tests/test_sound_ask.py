"""The sound state never gets lost (director via the course, 2026-11-29; the owner: "it's very important"), on the
course's built pages with THIS tree's module package (modules.js carries web/sound.js) in place of the one the build
shipped, English and Spanish, at 1440 and 390:
- the bar's sound control says it is muted: the slashed speaker drawn (the bell's waves hidden), its label and tooltip
  "Sound off" in the page's language;
- a Play pressed while muted never plays silently: nothing starts, "Sound is off · Turn on" appears beside the button,
  inside the window; "Turn on" unmutes and the player starts, at a level above 0;
- MTSound.ask(button), for a host's own Play: true at once with sound on; with sound off, true once turned on, false
  when the visitor leaves it (Escape), still muted.
The pages: $MT_READING_SITE (a site with listen/ and es/listen/), else the course's newest pair whose head players
carry the stop._bus fix (course/work/pub-<sha>/{en,es}); skipped without one. MT_REVIEW_SHIPPED=1
runs the package the build shipped (the fail-first run)."""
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
from studio import modules as MO

ROOT = Path(__file__).resolve().parents[1]
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
def _fixed(course_js: Path) -> bool:
    """The course's head players claim the bus once, not on every frame: studioGuides marks its stop as already on the
    bus (stop._bus = true, course 8aff357) before it listens for 'time'. A build without it plays its guides at gain 0."""
    try:
        s = course_js.read_text(encoding="utf-8")
    except OSError:
        return False
    a = s.find("stop = () => gi.pause();")
    b = s.find("g.on('time'", a)
    return a >= 0 and b > a and "stop._bus = true" in s[a:b]


def _newest_fixed_pair() -> Path | None:
    """The course's newest pair (course/work/pub-<sha>/{en,es} in the course lane's worktree beside this one, newest
    first by time) whose head players carry the fix; never the old readtest5 links (director 2026-11-30: a stale site
    with the per-frame claim made this test fail for the course's bug, not studio's)."""
    work = ROOT.parents[1] / "upbeat-mcclintock-aa1753" / "course" / "work"
    pairs = sorted((p for p in work.glob("pub-*") if not p.name.endswith("-noreading") and _fixed(p / "en" / "how-to-listen" / "course.js")),
                   key=lambda p: p.stat().st_mtime, reverse=True) if work.is_dir() else []
    return pairs[0] if pairs else None


def _site_for(env_site: str | None, pair: Path | None, tmp: Path) -> Path:
    """A site laid out as listen/ and es/listen/: $ENV as is, else links to the pair's en/ and es/."""
    if env_site:
        return Path(env_site)
    site = tmp / "site"
    site.mkdir()
    (site / "listen").symlink_to(pair / "en")
    if (pair / "es").is_dir():
        (site / "es").mkdir()
        (site / "es" / "listen").symlink_to(pair / "es")
    return site


ENV_SITE = os.environ.get("MT_READING_SITE")
PAIR = None if ENV_SITE else _newest_fixed_pair()
HAVE = (Path(ENV_SITE) / "listen/how-to-listen/index.html").exists() if ENV_SITE else PAIR is not None

NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and HAVE),
                           reason="needs node, playwright-core, the headless shell and a course pair whose head players carry the "
                                  "stop._bus fix ($MT_READING_SITE, a site with listen/ and es/listen/, else the newest course/work/pub-*)")

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio', '--autoplay-policy=no-user-gesture-required'] });
const base = process.argv[2], out = [];
for (const [lang, w, hh] of [['', 1440, 900], ['es/', 1440, 900], ['', 390, 844], ['es/', 390, 844]]) {
  const ctx = await b.newContext({ viewport: { width: w, height: hh }, isMobile: w < 800, hasTouch: w < 800 });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(`${base}${lang}listen/how-to-listen/index.html`, { waitUntil: 'load' }); await p.waitForTimeout(2000);
  // 1. the bar's control, muted
  const icon = await p.evaluate(async () => {
    MTSound.setMuted(true); await new Promise(r => setTimeout(r, 200));
    const c = document.querySelector('.mt-sound'), m = c && c.querySelector('.mt-sound-mute'); if (!m) return null;
    const shown = sel => [...m.querySelectorAll(sel)].some(e => getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0);
    return { muted: c.classList.contains('is-muted'), slash: shown('svg .off'), waves: shown('svg .on'), aria: m.getAttribute('aria-label'), title: m.getAttribute('title') };
  });
  // 2. a Play while muted
  const ring = p.locator('[data-sm-play]').first(); await ring.scrollIntoViewIfNeeded(); await ring.click(); await p.waitForTimeout(600);
  const asked = await p.evaluate(() => {
    const a = document.querySelector('.mt-sound-ask'), btn = document.querySelector('[data-sm-play]');
    const playing = [...document.querySelectorAll('audio')].filter(x => !x.paused).length;
    if (!a) return { ask: false, playing, pressed: btn.getAttribute('aria-pressed') };
    const q = a.getBoundingClientRect(), r = btn.getBoundingClientRect();
    return { ask: true, text: a.textContent, inWindow: q.left >= 0 && q.right <= innerWidth && q.top >= 0 && q.bottom <= innerHeight,
             near: Math.max(0, q.top - r.bottom, r.top - q.bottom) <= 16, playing, pressed: btn.getAttribute('aria-pressed'), muted: MTSound.muted };
  });
  let after = null;
  if (asked.ask) {
    await p.locator('.mt-sound-ask button').click(); await p.waitForTimeout(1500);
    after = await p.evaluate(() => { const btn = document.querySelector('[data-sm-play]');
      return { muted: MTSound.muted, level: MTSound.level(), pressed: btn.getAttribute('aria-pressed'), playing: [...document.querySelectorAll('audio')].filter(x => !x.paused).length, askGone: !document.querySelector('.mt-sound-ask') }; });
    await p.evaluate(() => { const btn = document.querySelector('[data-sm-play]'); if (btn.getAttribute('aria-pressed') === 'true') btn.click(); });
  }
  // 3. the helper
  const api = await p.evaluate(async () => {
    if (typeof MTSound.ask !== 'function') return { has: false };
    const btn = document.querySelector('[data-sm-play]');
    MTSound.setMuted(false); const on = await MTSound.ask(btn);
    MTSound.setMuted(true); const pr = MTSound.ask(btn); await new Promise(r => setTimeout(r, 100));
    const shown = !!document.querySelector('.mt-sound-ask');
    document.querySelector('.mt-sound-ask button').dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
    const left = await pr;
    const pr2 = MTSound.ask(btn); await new Promise(r => setTimeout(r, 100)); document.querySelector('.mt-sound-ask button').click(); const turned = await pr2;
    return { has: true, on, shown, left, stillMuted: true, turned, mutedAfter: MTSound.muted };
  });
  out.push({ lang: lang || 'en', w, errs: errs.slice(0, 2), icon, asked, after, api });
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
    tmp = tmp_path_factory.mktemp("snd")
    site = _site_for(ENV_SITE, PAIR, tmp)
    _H.pkg = site / "listen/how-to-listen/studio-modules" if os.environ.get("MT_REVIEW_SHIPPED") else MO.package(tmp / "pkg")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(site)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    f = tmp / "p.mjs"
    f.write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/"], capture_output=True, text=True, timeout=600)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def _t(key, lang):
    return i18n.t(key, "es" if lang.startswith("es") else "en")


@NEEDS
def test_the_bar_shows_muted(got):
    bad = []
    for x in got:
        i = x["icon"]
        if x["errs"] or not i or not (i["muted"] and i["slash"] and not i["waves"]) or i["aria"] != _t("sound.mute.off_aria", x["lang"]) or i["title"] != _t("sound.mute.off_title", x["lang"]):
            bad.append(x)
    assert not bad, json.dumps(bad, ensure_ascii=False)


@NEEDS
def test_a_play_while_muted_asks_and_is_never_silent(got):
    bad = []
    for x in got:
        a, f = x["asked"], x["after"]
        want = _t("sound.note.off", x["lang"])
        if not a["ask"] or want not in a["text"] or not a["inWindow"] or not a["near"] or a["playing"] or a["pressed"] == "true" or not a["muted"]:
            bad.append({"where": [x["lang"], x["w"]], "asked": a})
        elif not f or f["muted"] or f["level"] <= 0 or f["pressed"] != "true" or not f["askGone"]:
            bad.append({"where": [x["lang"], x["w"]], "after": f})
    assert not bad, json.dumps(bad, ensure_ascii=False)


@NEEDS
def test_ask_is_a_helper_for_a_hosts_own_play(got):
    bad = [x["api"] for x in got if not (x["api"].get("has") and x["api"]["on"] is True and x["api"]["shown"] and x["api"]["left"] is False and x["api"]["turned"] is True and x["api"]["mutedAfter"] is False)]
    assert not bad, json.dumps(bad, ensure_ascii=False)

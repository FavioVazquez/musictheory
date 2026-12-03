"""A press is heard, and Stop stops (owner report 2026-11-30, 04:5x UTC, launch-blocking): on the course's how-to-listen
chapter the hero's "Play the Stars and Stripes Forever" turned to Stop with the guide's clock and light running and
nothing audible, Stop did nothing, and the guides below stayed silent after it. Cause: the course re-claimed the page's
sound bus on every guide 'time' tick with an owner of its own (course.js studioGuides: claim(stop) without
stop._bus), so MTSound faded the guide's own <audio> to gain 0 on every frame and re-armed its pause, which never
landed. Fix: course.js marks that stop as already on the bus (stop._bus = true), as its kit path does.

On every chapter and lesson page (EN and ES at 1440), with a real AudioContext whose destination is tapped by an
AnalyserNode, in the owner's order (head Play, head Stop, then the first guide's own Play and Stop; a reading lesson has the guide only):
- after each Play, a signal above silence reaches the destination (RMS > 1e-3 at some moment in 0.6 s), the playing
  element's gain on the bus is above 0 and the element is not muted;
- after each Stop, every element is paused, the destination is silent, and the guide's clock and light hold still.
The pages: $MT_SOUND_SITE (a site laid out as listen/ and es/listen/), else the course's newest pair whose head players
carry the stop._bus fix (course/work/pub-<sha>/{en,es}; skipped without one), with THIS tree's module package in place of the one the build shipped (MT_REVIEW_SHIPPED=1 runs the shipped
one); skipped without them. Fail-first: the preview of course pub-db26f4b (studio cd90df5) fails every check; the
same site with course.js's one line fixed passes."""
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


ENV_SITE = os.environ.get("MT_SOUND_SITE")
PAIR = None if ENV_SITE else _newest_fixed_pair()
HAVE = (Path(ENV_SITE) / "listen/how-to-listen/index.html").exists() if ENV_SITE else PAIR is not None

NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and HAVE),
                           reason="needs node, playwright-core, the headless shell and a course pair whose head players carry the "
                                  "stop._bus fix ($MT_SOUND_SITE, a site with listen/ and es/listen/, else the newest course/work/pub-*)")

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });  // the real autoplay policy: sound starts on the press
const base = process.argv[2], out = [];
const tap = () => {  // every AudioContext's destination also feeds an AnalyserNode
  const AC = window.AudioContext; window.__ctxs = [];
  window.AudioContext = function (...a) { const c = new AC(...a); window.__ctxs.push(c); c.__an = c.createAnalyser(); c.__an.fftSize = 2048; return c; };
  window.AudioContext.prototype = AC.prototype;
  const conn = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dst, ...r) { if (dst instanceof AudioDestinationNode && this.context.__an) conn.call(this, this.context.__an); return conn.call(this, dst, ...r); };
  const rms = () => Math.max(0, ...window.__ctxs.map(c => { const d = new Float32Array(2048); c.__an.getFloatTimeDomainData(d); let s = 0; for (const x of d) s += x * x; return Math.sqrt(s / d.length); }));
  window.__state = async () => {
    let peak = 0; for (let i = 0; i < 30; i++) { peak = Math.max(peak, rms()); await new Promise(r => setTimeout(r, 20)); }
    const els = [...document.querySelectorAll('audio')];
    const on = els.filter(a => !a.paused);
    const lg = document.querySelector('#lg');
    const still = lg ? [lg.querySelector('.sm-lg-time')?.textContent, lg.querySelector('.sm-lg-staff')?.innerHTML.length, lg.querySelector('.sm-lg-light')?.getAttribute('style')].join('|') : null;
    return { peak, playing: on.length, gains: on.map(a => a._mtGain ? a._mtGain.gain.value : null), muted: on.some(a => a.muted), ctx: window.__ctxs.map(c => c.state), still,
             hero: document.querySelector('.cv-play')?.getAttribute('aria-pressed') };
  };
};
const pages = JSON.parse(process.argv[3]);  // [{path, hero, guide}]
const one = async pg => {
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }); await ctx.addInitScript(tap);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(`${base}${pg.path}`, { waitUntil: 'load' }); await p.waitForTimeout(2000);
  const st = () => p.evaluate(() => window.__state());
  const steps = {};
  const stopped = async () => { await p.waitForTimeout(600); const a = await st(); await p.waitForTimeout(600); const z = await st(); return { ...z, held: a.still === z.still }; };
  if (pg.hero) {
    await p.locator('.cv-play').click(); await p.waitForTimeout(2500); steps.hero_play = await st();
    await p.locator('.cv-play').click(); steps.hero_stop = await stopped();
  }
  if (pg.guide) {
    const ring = p.locator('#lg .sm-lg-ring').first(); await ring.waitFor({ timeout: 15000 }); await ring.scrollIntoViewIfNeeded();
    await ring.click(); await p.waitForTimeout(2500); steps.guide_play = await st();
    await ring.click(); steps.guide_stop = await stopped();
  }
  out.push({ path: pg.path, errs: errs.slice(0, 3), steps });
  await ctx.close();
};
const queue = pages.slice();
await Promise.all([0, 1, 2, 3].map(async () => { while (queue.length) { const pg = queue.shift(); try { await one(pg); } catch (e) { out.push({ path: pg.path, errs: ['probe: ' + String(e).slice(0, 200)], steps: {} }); } } }));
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


def _pages(site: Path):
    """Every chapter and lesson page, EN and ES: its head's Play (.cv-play) and its first guide (#lg), where it has them."""
    out = []
    for lang in ("", "es/"):
        for ix in sorted((site / lang / "listen").glob("*/index.html")):
            html = ix.read_text(encoding="utf-8")
            hero, guide = 'cv-play' in html, 'id="lg"' in html
            if hero or guide:
                out.append({"path": f"{lang}listen/{ix.parent.name}/index.html", "hero": hero, "guide": guide})
    return out


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    return _site_for(ENV_SITE, PAIR, tmp_path_factory.mktemp("reach-site"))


@pytest.fixture(scope="module")
def got(tmp_path_factory, site):
    tmp = tmp_path_factory.mktemp("reach")
    _H.pkg = site / "listen/how-to-listen/studio-modules" if os.environ.get("MT_REVIEW_SHIPPED") else MO.package(tmp / "pkg")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(site)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    f = tmp / "p.mjs"
    f.write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/", json.dumps(_pages(site))], capture_output=True, text=True, timeout=900)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def _heard(s):
    return s["playing"] >= 1 and s["peak"] > 1e-3 and all(g is None or g > 0.05 for g in s["gains"]) and not s["muted"]


def _stopped(s):
    return s["playing"] == 0 and s["peak"] < 1e-4 and s["held"]


@NEEDS
def test_every_page_was_probed(got, site):
    want = {p["path"] for p in _pages(site)}
    assert want and {x["path"] for x in got} == want
    assert sum(1 for p in _pages(site) if p["hero"]) >= 13 * 2  # the 13 chapter heads, EN and ES


@NEEDS
def test_every_head_play_is_heard_and_its_stop_stops(got, site):
    bad = [{"path": x["path"], "errs": x["errs"], "play": x["steps"].get("hero_play"), "stop": x["steps"].get("hero_stop")} for x in got
           if any(p["path"] == x["path"] and p["hero"] for p in _pages(site))]
    bad = [y for y in bad if y["errs"] or not y["play"] or not _heard(y["play"]) or not _stopped(y["stop"]) or y["stop"]["hero"] != "false"]
    assert not bad, json.dumps(bad, ensure_ascii=False)[:4000]


@NEEDS
def test_every_guide_after_the_head_is_heard_and_its_stop_stops(got, site):
    bad = [{"path": x["path"], "errs": x["errs"], "play": x["steps"].get("guide_play"), "stop": x["steps"].get("guide_stop")} for x in got
           if any(p["path"] == x["path"] and p["guide"] for p in _pages(site))]
    bad = [y for y in bad if y["errs"] or not y["play"] or not _heard(y["play"]) or not _stopped(y["stop"])]
    assert not bad, json.dumps(bad, ensure_ascii=False)[:4000]

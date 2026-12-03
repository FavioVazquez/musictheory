"""Reading music's "Show it on the score" works for a reader, on the course's built pages with THIS tree's module package
in place of the one the build shipped (course review MUST-FIX, director 2026-11-29; rewritten for the score in place,
director 2026-12-03). Since the score moved in place (course, 2026-12-01), a press lights the signs in its own excerpt
under the question (aside.hl-ex, named by the figure's data-hl-ex, lit through the module's ListeningGuide.highlight),
not in the guide below. For every highlight figure (figure.vis-highlight) of the nine reading lessons (0 to 8), English
and Spanish, at 1440 x 900 and 390 x 844 in the light theme and 1440 x 900 in the dark one:
- the figure has an excerpt, built within 3 s of coming into view, and the press lights at least one sign in it;
- a lit sign lies wholly inside the window and the excerpt's box (1 px slack), as course's check-inplace.mjs measures;
- its outline is at least 2 px on screen and at least 3:1 against the excerpt's paper (WCAG's non-text contrast);
- the page carries the theme it was opened in, and raises no error.

The pages, in order:
1. $MT_READING_OUT (the English site root of a course pair: reading-*/index.html in it) with $MT_READING_OUT_ES, or es/
   beside an en/ folder; used as given.
2. A pointer written by the course's pair build, course/work/READING-PAIR.json {"en", "es", "sha", "built"}:
   $MT_READING_PAIR, else that file in any worktree of this repository (git worktree list), newest "built" first. A
   pointer is used only when its sha is an ancestor of HEAD and the pages are current: no change since that sha to
   what builds or lights them (git diff, by content, on course/content/reading, course/src and studio/src/studio/web).
   A merge that changes nothing there does not make the pages stale, so the check reads the trees, not the log.
Without pages that qualify the tests skip, saying why for each pointer; the pair and sha used are printed."""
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
REPO = ROOT.parent
CHROME = Path(os.environ["MT_CHROME"]) if os.environ.get("MT_CHROME") else ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"  # MT_CHROME: a headless shell elsewhere (a checkout without .browsers)
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
LESSONS = ["reading-0-the-page", "reading-1-the-staff", "reading-2-note-names", "reading-3-rhythm", "reading-4-keys",
           "reading-5-piano-score", "reading-6-the-marks", "reading-7-chopin-waltz", "reading-8-unseen-page"]
POINTER = Path("course") / "work" / "READING-PAIR.json"
# what builds the reading pages or lights them: a pair older than a change here is not the pages this tree would build
STALE = ("course/content/reading", "course/src", "studio/src/studio/web")
MIN_FIGURES = 60  # per language and viewport (65 on d75a818, 2026-12-03: 6, 5, 5, 9, 9, 6, 7, 9, 9 in lessons 0-8)

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio'] });
const [base, lessons, configs] = [process.argv[2], JSON.parse(process.argv[3]), JSON.parse(process.argv[4])];
const out = [];
for (const [lang, w, hh, theme] of configs) for (const ls of lessons) {
  const ctx = await b.newContext({ viewport: { width: w, height: hh }, isMobile: w < 800, colorScheme: theme });
  await ctx.addInitScript(t => { try { localStorage.setItem('mt-theme', t); } catch (e) {} }, theme);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(`${base}${lang === 'en' ? '' : lang + '/'}listen/${ls}/index.html`, { waitUntil: 'load' });  // the site's own layout: listen/ and es/listen/
  await p.evaluate(() => document.fonts.ready);
  const themeNow = await p.evaluate(() => document.documentElement.dataset.theme || '');
  const n = await p.evaluate(() => document.querySelectorAll('figure.vis-highlight').length);
  out.push({ lang, w, theme, themeNow, lesson: ls, page: true, figures: n, errs });  // errs: the live list, serialised at the end
  for (let i = 0; i < n; i++) {
    const pre = await p.evaluate(async i => {
      const fig = document.querySelectorAll('figure.vis-highlight')[i], btn = fig.querySelector('button.hl-btn');
      fig.scrollIntoView({ block: 'center', behavior: 'instant' });
      const exid = fig.dataset.hlEx || '', ex = exid && document.getElementById(exid);
      for (let k = 0; ex && k < 60 && !ex.classList.contains('built'); k++) await new Promise(r => setTimeout(r, 50));
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      return { exid, built: !!(ex && ex.classList.contains('built')), btn: !!btn,
               key: btn ? (btn.dataset.hl || btn.getAttribute('data-sm-highlight') || '') : '', label: btn ? btn.textContent.trim() : '' };
    }, i);
    if (pre.btn) {
      await p.locator('figure.vis-highlight').nth(i).locator('button.hl-btn').click();
      // a reader's wait, at most 4 s: until a lit sign lies wholly in the window and its excerpt's box
      await p.waitForFunction(id => { const ex = id && document.getElementById(id); if (!ex) return true;
        const bx = ex.querySelector('.rp-box').getBoundingClientRect();
        return [...ex.querySelectorAll('.sm-hl')].some(e => { const q = e.getBoundingClientRect(); return q.width + q.height > 0 && q.top >= 0 && q.bottom <= innerHeight && q.left >= 0 && q.right <= innerWidth && q.top >= bx.top - 1 && q.bottom <= bx.bottom + 1 && q.left >= bx.left - 1 && q.right <= bx.right + 1; }); },
        pre.exid, { timeout: 4000, polling: 100 }).catch(() => {});
      await p.waitForTimeout(150);
    }
    const r = await p.evaluate(id => {
      const ex = id && document.getElementById(id); if (!ex) return {};
      const box = ex.querySelector('.rp-box'), bx = box.getBoundingClientRect(), lit = [...ex.querySelectorAll('.sm-hl')];
      const whole = lit.filter(e => { const q = e.getBoundingClientRect(); return q.width + q.height > 0 && q.top >= 0 && q.bottom <= innerHeight && q.left >= 0 && q.right <= innerWidth
        && q.top >= bx.top - 1 && q.bottom <= bx.bottom + 1 && q.left >= bx.left - 1 && q.right <= bx.right + 1; }).length;
      // colours through a canvas (any CSS colour form), the paper: the first opaque background from the box up
      const cv = document.createElement('canvas').getContext('2d');
      const rgba = c => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = '#000'; cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data]; };
      const L = v => { const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(v[0]) + 0.7152 * f(v[1]) + 0.0722 * f(v[2]); };
      let paper = null; for (let e = box; e && !paper; e = e.parentElement) { const v = rgba(getComputedStyle(e).backgroundColor); if (v[3] > 200) paper = v; }
      paper = paper || rgba(getComputedStyle(document.body).backgroundColor);
      const rects = [...ex.querySelectorAll('rect.sm-lg-hlbox')];
      let contrast = null, px = null;
      if (rects.length) { const cs = getComputedStyle(rects[0]), a = L(rgba(cs.stroke)), z = L(paper); contrast = (Math.max(a, z) + 0.05) / (Math.min(a, z) + 0.05); px = parseFloat(cs.strokeWidth); }
      return { lit: lit.length, whole, rects: rects.length, contrast, px };
    }, pre.exid);
    if (pre.btn && r.lit) { await p.locator('figure.vis-highlight').nth(i).locator('button.hl-btn').click(); await p.waitForTimeout(150); }  // a second press clears it
    out.push({ lang, w, theme, themeNow, lesson: ls, fig: i + 1, errs: errs.slice(0, 2), ...pre, ...r });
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


def _git(*a: str) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:  # no git here
        return subprocess.CompletedProcess(a, 127, "", str(e))


def _pointers() -> list[Path]:
    if os.environ.get("MT_READING_PAIR"):
        return [Path(os.environ["MT_READING_PAIR"])]
    r = _git("worktree", "list", "--porcelain")
    trees = [Path(x[9:]) for x in r.stdout.splitlines() if x.startswith("worktree ")] if r.returncode == 0 else []
    return [t / POINTER for t in dict.fromkeys([REPO, *trees]) if (t / POINTER).is_file()]


def _es_beside(en: Path) -> Path:
    return Path(os.environ["MT_READING_OUT_ES"]) if os.environ.get("MT_READING_OUT_ES") else en.parent / ("es" if en.name == "en" else en.name + "-es")


def pick_pages() -> tuple[Path | None, Path | None, str]:
    """(en, es, what was used) or (None, None, why nothing qualifies)."""
    if os.environ.get("MT_READING_OUT"):
        en = Path(os.environ["MT_READING_OUT"])
        if not (en / LESSONS[0] / "index.html").is_file():
            return None, None, f"$MT_READING_OUT={en} has no {LESSONS[0]}/index.html"
        m = en / "build-manifest.json"
        sha = json.loads(m.read_text()).get("git_sha", "?") if m.is_file() else "?"
        return en, _es_beside(en), f"$MT_READING_OUT={en} (its manifest's sha {sha[:12]}, used as given)"
    ptrs = _pointers()
    if not ptrs:
        return None, None, (f"no {POINTER} in any worktree (the course's pair build writes it) and no $MT_READING_PAIR "
                            "or $MT_READING_OUT")
    why, cand = [], []
    for f in ptrs:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            cand.append((str(d.get("built") or ""), f, d))
        except (OSError, ValueError) as e:
            why.append(f"{f}: unreadable ({e})")
    for _, f, d in sorted(cand, key=lambda x: x[0], reverse=True):
        sha, en, es = str(d.get("sha") or ""), Path(d.get("en") or ""), Path(d.get("es") or "")
        if len(sha) != 40:
            why.append(f"{f}: sha {sha!r} is not a full commit sha")
            continue
        if not (en / LESSONS[0] / "index.html").is_file():
            why.append(f"{f}: its en {en} has no {LESSONS[0]}/index.html")
            continue
        m = en / "build-manifest.json"
        if m.is_file() and json.loads(m.read_text()).get("git_sha") != sha:
            why.append(f"{f}: its sha {sha[:12]} is not the one {m} records")
            continue
        if _git("merge-base", "--is-ancestor", sha, "HEAD").returncode != 0:
            why.append(f"{f}: its sha {sha[:12]} is not an ancestor of HEAD")
            continue
        ch = _git("diff", "--name-only", sha, "HEAD", "--", *STALE)
        if ch.returncode != 0 or ch.stdout.strip():
            files = ch.stdout.split() if ch.returncode == 0 else [ch.stderr.strip()[:200]]
            why.append(f"{f}: the pages are older than this tree: {len(files)} file(s) under {', '.join(STALE)} changed "
                       f"since {sha[:12]} ({', '.join(files[:4])})")
            continue
        return en, es, f"pair {en.parent} (pointer {f}, sha {sha[:12]}, built {d.get('built')})"
    return None, None, "no reading pair qualifies: " + "; ".join(why)


NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")),
                           reason="needs node, playwright-core and the headless shell")


@pytest.fixture(scope="module")
def presses(tmp_path_factory):
    en, es, used = pick_pages()
    if en is None:
        pytest.skip(used)
    print(f"reading highlight: {used}")
    tmp_path = tmp_path_factory.mktemp("hl")
    site = tmp_path / "site"
    site.mkdir()
    (site / "listen").symlink_to(en)
    langs = ["en"] + (["es"] if (es / LESSONS[0] / "index.html").is_file() else [])
    if "es" in langs:
        (site / "es").mkdir()
        (site / "es" / "listen").symlink_to(es)
    # MT_HL_SHIPPED=1: the package the course build shipped (the fail-first run), else this tree's
    pkg = en / LESSONS[0] / "studio-modules" if os.environ.get("MT_HL_SHIPPED") else MO.package(tmp_path / "pkg")
    _H.pkg = pkg
    (tmp_path / "probe.mjs").write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    (tmp_path / "xdg").mkdir()  # an empty cache: the shared fontconfig cache is stale (CLAUDE.md, 2026-11-26)
    env = dict(os.environ, XDG_CACHE_HOME=str(tmp_path / "xdg"), DBUS_SESSION_BUS_ADDRESS="disabled:")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(site)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    configs = [[lg, 1440, 900, "light"] for lg in langs] + [[lg, 390, 844, "light"] for lg in langs] + [[lg, 1440, 900, "dark"] for lg in langs]
    try:
        r = subprocess.run(["node", str(tmp_path / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/", json.dumps(LESSONS), json.dumps(configs)],
                           capture_output=True, text=True, timeout=3000, env=env)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout)
    figs = [x for x in got if x.get("fig")]
    print(f"reading highlight: {len(figs)} figures pressed over {len(configs)} configurations ({', '.join(langs)}), "
          f"{sum(1 for x in figs if x.get('lit'))} lit; {used}")
    return {"used": used, "configs": configs, "pages": [x for x in got if x.get("page")], "figs": figs}


@NEEDS
def test_every_reading_lesson_is_pressed(presses):
    """All nine lessons load in every configuration, each with at least one highlight, and no fewer figures than the
    course has (a page that lost its figures would otherwise pass)."""
    short = [(x["lang"], x["w"], x["theme"], x["lesson"]) for x in presses["pages"] if not x["figures"]]
    assert not short, f"lessons with no highlight figure: {short} ({presses['used']})"
    broken = [(x["lang"], x["w"], x["theme"], x["lesson"], x["errs"][:2], x["themeNow"]) for x in presses["pages"]
              if x["errs"] or x["themeNow"] != x["theme"]]
    assert not broken, f"pages with errors or out of their theme: {broken} ({presses['used']})"
    for lang, w, _, theme in presses["configs"]:
        n = sum(x["figures"] for x in presses["pages"] if (x["lang"], x["w"], x["theme"]) == (lang, w, theme))
        assert n >= MIN_FIGURES, f"{lang} {w} {theme}: {n} figures, fewer than {MIN_FIGURES} ({presses['used']})"
    assert len(presses["pages"]) == len(LESSONS) * len(presses["configs"])


@NEEDS
def test_a_press_lights_its_excerpt_in_view_with_contrast(presses):
    """The module's half: every figure has its excerpt, built in time; a press that lights something shows a lit sign
    wholly in the window and the excerpt's box, outlined 2 px at 3:1 or more; the page is in its theme, error-free."""
    bad = [x for x in presses["figs"] if x["errs"] or x.get("themeNow") != x["theme"] or not x.get("btn") or not x.get("exid")
           or not x.get("built") or (x.get("lit") and (not x.get("whole") or (x.get("contrast") or 0) < 3 or (x.get("px") or 0) < 2))]
    assert not bad, f"{len(bad)} of {len(presses['figs'])} presses ({presses['used']}): " + json.dumps(bad[:8], ensure_ascii=False)


@NEEDS
def test_every_press_lights_something(presses):
    """The data half: every highlight finds its signs in its own excerpt (a press on a type the excerpt lacks shows
    nothing: the course's BWV 846 before the 2026-11-29 re-engraving had no fermata)."""
    none = sorted({(x["lesson"], x["fig"], x.get("key")) for x in presses["figs"] if x.get("built") and not x.get("lit")})
    assert not none, f"{len(none)} highlights light nothing ({presses['used']}): {none}"

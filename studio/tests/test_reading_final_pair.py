"""Reading music, the Monday pair's last findings (course review and design, 2026-11-29, on the course's readtest4
build with modules b77a119), checked on the course's built pages with THIS tree's module package in place of the one
the build shipped:
- M-R7: a lit small sign (lesson 4: Für Elise's accidentals, K. 525's one-sharp key signature, the nocturne's flats)
  stands clear of its frame by at least 3 px on every side, at 1440 and 390, English and Spanish (the frame sat ~1 px
  out and a lone sharp read as a black slot);
- names: with "Note names" on, a score widens at most 2.2 times the width it had when the names came on, a system
  with its names is no taller than the score box, no two names overlap, and the box's own fit drawing them again
  changes nothing (the Spanish waltz grew 3.4 times as wide and as tall, one staff to the window), lessons 2, 4, 5 and
  7 at 1440, 390 and 320;
- with names on, the score window shows ink and a lit note (pixels: the waltz's window went empty);
- the frame's fill: a lit sign's staff lines stay in sight inside its frame (a light fill hid them);
- S-R9: the staff names a later system gets (K. 525, lesson 3) lie inside the score box (at 390 "Violin 1" lost its
  first letters past the left edge).
The pages: $MT_READING_SITE (default the course lane's work/readtest4/site: listen/<lesson>/ and es/listen/<lesson>/);
skipped without them. MT_REVIEW_SHIPPED=1 runs the package the build shipped (the fail-first run)."""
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
SITE = Path(os.environ.get("MT_READING_SITE", str(ROOT.parents[1] / "upbeat-mcclintock-aa1753/course/work/readtest4/site")))  # the course lane's worktree beside this one

NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (SITE / "listen/reading-4-keys/index.html").exists()),
                           reason="needs node, playwright-core, the headless shell and the course's built reading lessons ($MT_READING_SITE)")

COMMON = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio'] });
const base = process.argv[2], out = [];
const page = async (lang, w, hh, ls) => {
  const ctx = await b.newContext({ viewport: { width: w, height: hh }, isMobile: w < 800 });
  await ctx.addInitScript(() => { try { localStorage.setItem('mt-theme', 'light'); localStorage.removeItem('sm-note-names'); } catch (e) {} });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(`${base}${lang}listen/${ls}/index.html`, { waitUntil: 'load' }); await p.waitForTimeout(2000);
  return { ctx, p, errs };
};
"""

FRAMES = COMMON + r"""
for (const [lang, w, hh] of [['', 1440, 900], ['es/', 1440, 900], ['', 390, 844], ['es/', 390, 844]]) {
  const { ctx, p, errs } = await page(lang, w, hh, 'reading-4-keys');
  for (const key of ['elise accidental', 'k525 keysig', 'nocturne keysig']) {
    const btn = p.locator(`[data-sm-highlight="${key}"]`).first(); await btn.scrollIntoViewIfNeeded(); await btn.click();
    await p.waitForFunction(id => { const G = window.StudioModules && StudioModules.ListeningGuide, g = G && [...G._all].find(x => x.spec.id === id); return g && g._hl && g._hl.els.length; }, key.split(' ')[0], { timeout: 6000, polling: 100 }).catch(() => {});
    const r = await p.evaluate(id => {
      const g = [...StudioModules.ListeningGuide._all].find(x => x.spec.id === id); if (!g || !g._hl) return { lit: 0 };
      const rects = [...g.scoreBox.querySelectorAll('rect.sm-lg-hlbox')].map(e => e.getBoundingClientRect());
      // each lit sign's frame: the smallest frame around its centre; the clearance, the least of its four sides
      const gaps = g._hl.els.map(e => { const a = e.getBoundingClientRect(), cx = (a.left + a.right) / 2, cy = (a.top + a.bottom) / 2;
        const f = rects.filter(q => q.left <= cx && cx <= q.right && q.top <= cy && cy <= q.bottom).sort((u, v) => u.width * u.height - v.width * v.height)[0];
        return f ? Math.min(a.left - f.left, f.right - a.right, a.top - f.top, f.bottom - a.bottom) - 1 : -99; });  // less the frame's 1 px half-stroke
      const res = { lit: gaps.length, minGap: gaps.length ? +Math.min(...gaps).toFixed(2) : null };
      g._clearHl(); return res;
    }, key.split(' ')[0]);
    out.push({ lang: lang || 'en', w, key, errs: errs.slice(0, 1), ...r });
  }
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""

NAMES = COMMON + r"""
for (const [lang, w, hh] of [['', 1440, 900], ['es/', 1440, 900], ['', 390, 844], ['es/', 390, 844], ['es/', 320, 640]])
for (const ls of ['reading-2-note-names', 'reading-4-keys', 'reading-5-piano-score', 'reading-7-chopin-waltz']) {
  const { ctx, p, errs } = await page(lang, w, hh, ls);
  const ids = await p.evaluate(() => [...StudioModules.ListeningGuide._all].filter(g => g.namesBtn).map(g => g.spec.id));
  for (const id of ids) {
    const r = await p.evaluate(async id => {
      const g = [...StudioModules.ListeningGuide._all].find(x => x.spec.id === id); g.root.scrollIntoView();
      const box = g.scoreBox, outer = box.querySelector(':scope > svg');
      g.namesBtn.click(); await new Promise(r => setTimeout(r, 900));
      const w1 = outer.getBoundingClientRect().width;
      // the width the names widened from: the box's own width, or a phone's readable width (7 px to a staff space)
      const base = g._nnW1 || box.clientWidth;
      const sysH = Math.max(...[...box.querySelectorAll('g.system')].map(s => s.getBoundingClientRect().height));
      const tt = [...box.querySelectorAll('g.sm-lg-nn text')].map(t => t.getBoundingClientRect()).filter(q => q.width);
      // no name clipped: every name of every system lies inside the engraving's own drawing (its svg)
      const ob = outer.getBoundingClientRect(), clipped = tt.filter(q => q.top < ob.top - 0.5 || q.bottom > ob.bottom + 0.5 || q.left < ob.left - 0.5 || q.right > ob.right + 0.5).length;
      // and the first system, scrolled to, shows both staves and their names whole in the box
      const s0 = box.querySelector('g.system'); s0.scrollIntoView({ block: 'nearest' }); box.scrollTop = 0; await new Promise(r => setTimeout(r, 100));
      const bb = box.getBoundingClientRect(), ob2 = outer.getBoundingClientRect(), q0 = s0.getBoundingClientRect();  // what the svg draws of it (the play band reaches past the drawing)
      const t0 = Math.max(q0.top, ob2.top), b0 = Math.min(q0.bottom, ob2.bottom), whole0 = t0 >= bb.top - 1 && b0 <= bb.bottom + 1;
      let nn = 0; for (let i = 0; i < tt.length; i++) for (let j = i + 1; j < Math.min(tt.length, i + 60); j++) { const a = tt[i], c = tt[j]; if (a.left < c.right - 1 && c.left < a.right - 1 && a.top < c.bottom - 1 && c.top < a.bottom - 1) nn++; }
      g._fitBox(); await new Promise(r => setTimeout(r, 300)); g._fitBox(); await new Promise(r => setTimeout(r, 300));
      const w2 = outer.getBoundingClientRect().width;
      return { names: tt.length, clipped, whole0, d0: [Math.round(t0 - bb.top), Math.round(b0 - bb.bottom)], widen: +(w1 / base).toFixed(3), sysH: Math.round(sysH), boxH: box.clientHeight, nn, refit: +(w2 / w1).toFixed(3) };
    }, id);
    out.push({ lang: lang || 'en', w, ls, id, errs: errs.slice(0, 1), ...r });
  }
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""

STAVES = COMMON + r"""
for (const [lang, w, hh] of [['', 1440, 900], ['', 390, 844], ['es/', 390, 844], ['es/', 320, 640]]) {
  const { ctx, p, errs } = await page(lang, w, hh, 'reading-3-rhythm');
  const r = await p.evaluate(() => {
    const g = [...StudioModules.ListeningGuide._all].find(x => x.spec.id === 'k525'); if (!g) return { found: false };
    g.root.scrollIntoView(); const br = g.scoreBox.getBoundingClientRect();
    const ts = [...g.scoreBox.querySelectorAll('text.sm-lg-sname')].map(t => t.getBoundingClientRect()).filter(q => q.width);
    return { found: true, names: ts.length, out: ts.filter(q => q.left < br.left - 0.5 || q.right > br.right + 0.5).length, left: ts.length ? Math.round(Math.min(...ts.map(q => q.left - br.left))) : null };
  });
  out.push({ lang: lang || 'en', w, errs: errs.slice(0, 1), ...r });
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


LINES = COMMON + r"""
const outd = process.argv[3];
for (const [lang, w, hh] of [['', 1440, 900], ['es/', 390, 844]]) {
  const { ctx, p, errs } = await page(lang, w, hh, 'reading-4-keys');
  for (const key of ['elise accidental', 'k525 keysig', 'nocturne keysig']) {
    const id = key.split(' ')[0];
    const btn = p.locator(`[data-sm-highlight="${key}"]`).first(); await btn.scrollIntoViewIfNeeded(); await btn.click();
    await p.waitForFunction(id => { const G = window.StudioModules && StudioModules.ListeningGuide, g = G && [...G._all].find(x => x.spec.id === id); return g && g._hl && g._hl.els.length; }, id, { timeout: 6000, polling: 100 }).catch(() => {});
    await p.waitForTimeout(700);
    // the inside of the first lit sign's frame wholly in the window (3 px in from the frame's edge, clear of its stroke)
    const clip = await p.evaluate(id => {
      const g = [...StudioModules.ListeningGuide._all].find(x => x.spec.id === id); if (!g || !g._hl) return null;
      for (const r of g.scoreBox.querySelectorAll('rect.sm-lg-hlbox')) { const q = r.getBoundingClientRect();
        if (q.width > 8 && q.top >= 0 && q.bottom <= innerHeight && q.left >= 0 && q.right <= innerWidth) return { x: q.left + 3, y: q.top + 3, width: q.width - 6, height: q.height - 6 }; }
      return null;
    }, id);
    const name = `${(lang || 'en/').replace('/', '')}-${w}-${key.replace(' ', '-')}`;
    if (clip) {
      await p.screenshot({ path: `${outd}/${name}-on.png`, clip });
      await p.evaluate(id => { const g = [...StudioModules.ListeningGuide._all].find(x => x.spec.id === id); g._clearHl(); }, id);  // the light off, nothing scrolled
      await p.waitForTimeout(200);
      await p.screenshot({ path: `${outd}/${name}-off.png`, clip });
    }
    out.push({ lang: lang || 'en', w, key, name, errs: errs.slice(0, 1), clip });
  }
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


def light_changes(tmp, name):
    """How much the light changes what lies inside its frame: the mean difference in luminance, 0-255, light on
    against off (the staff lines under a lit sign went white under a light fill)."""
    from PIL import Image, ImageChops
    a, b = (Image.open(tmp / f"{name}-{k}.png").convert("L") for k in ("on", "off"))
    d = ImageChops.difference(a, b)
    return sum(i * n for i, n in enumerate(d.histogram())) / (d.width * d.height)

INK = COMMON + r"""
const outd = process.argv[3];
for (const [lang, w, hh] of [['', 1440, 900], ['es/', 1440, 900], ['', 390, 844], ['es/', 390, 844], ['', 320, 640], ['es/', 320, 640]])
for (const ls of ['reading-2-note-names', 'reading-4-keys', 'reading-5-piano-score', 'reading-6-the-marks', 'reading-7-chopin-waltz']) {
  const { ctx, p, errs } = await page(lang, w, hh, ls);
  const ids = await p.evaluate(() => [...StudioModules.ListeningGuide._all].filter(g => g.namesBtn).map(g => g.spec.id));
  for (const id of ids) {
    const name = `${(lang || 'en/').replace('/', '')}-${w}-${ls.slice(8, 9)}-${id}`;
    const r = await p.evaluate(async id => {
      const g = [...StudioModules.ListeningGuide._all].find(x => x.spec.id === id); g.root.scrollIntoView();
      g.namesBtn.click(); await new Promise(r => setTimeout(r, 1500));
      const box = g.scoreBox; box.scrollIntoView({ block: 'center' }); await new Promise(r => setTimeout(r, 300));
      const br = box.getBoundingClientRect();
      // a note drawn in the window, lit as the sync lights it while the music plays
      const inBox = q => q.width && q.top >= br.top && q.bottom <= br.bottom && q.left >= br.left && q.right <= br.right;
      const n = (g.notes || []).find(n => { const e = g.noteEls.get(n[0]), h = e && e.querySelector(':scope > g.notehead'); return n[1] > 0 && h && !e.classList.contains('on') && !e.closest('g.system.sm-out') && inBox(h.getBoundingClientRect()); });  // not one lit already (at 0 the first note is)
      let head = null;
      if (n) { const h = g.noteEls.get(n[0]).querySelector(':scope > g.notehead').getBoundingClientRect(); head = { x: h.left - br.left, y: h.top - br.top, w: h.width, h: h.height, t: n[1] + 1, nid: n[0] }; }
      const shown = [...box.querySelectorAll('g.system')].filter(s => !s.classList.contains('sm-out')).filter(s => { const q = s.getBoundingClientRect(); return q.bottom > br.top && q.top < br.bottom; }).length;
      return { shown, head, paper: getComputedStyle(box).backgroundColor };
    }, id);
    await p.waitForTimeout(150);
    const hb = await p.evaluateHandle(id => [...StudioModules.ListeningGuide._all].find(x => x.spec.id === id).scoreBox, id);
    await hb.asElement().screenshot({ path: `${outd}/${name}-ink.png` });
    if (r.head) {  // then lit, as the sync lights it while the music plays
      r.head.lit = await p.evaluate(([id, t, nid]) => { const g = [...StudioModules.ListeningGuide._all].find(x => x.spec.id === id); g._syncScore(t); return g.noteEls.get(nid).classList.contains('on'); }, [id, r.head.t, r.head.nid]);
      await p.waitForTimeout(150);
      await hb.asElement().screenshot({ path: `${outd}/${name}-lit.png` });
    }
    out.push({ lang: lang || 'en', w, ls, id, name, errs: errs.slice(0, 1), ...r });
  }
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


def ink_in(png, box=None):
    """The share of pixels that are not the score's paper (more than 60 apart in RGB from the commonest colour), in the
    whole image or a box of it."""
    from collections import Counter
    from PIL import Image
    im = Image.open(png).convert("RGB")
    paper = Counter(im.getdata()).most_common(1)[0][0]
    if box:
        im = im.crop(box)
    px = list(im.getdata())
    far = sum(1 for c in px if sum((a - b) ** 2 for a, b in zip(c, paper)) > 60 ** 2)
    return far / max(1, len(px))


def change_in(a_png, b_png, box):
    """The mean difference, 0-255, between two shots of the same box."""
    from PIL import Image, ImageChops
    a, b = (Image.open(p).convert("L").crop(box) for p in (a_png, b_png))
    d = ImageChops.difference(a, b)
    return sum(i * n for i, n in enumerate(d.histogram())) / max(1, d.width * d.height)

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
def run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("fp")
    _H.pkg = SITE / "listen/reading-4-keys/studio-modules" if os.environ.get("MT_REVIEW_SHIPPED") else MO.package(tmp / "pkg")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(SITE)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    def go(src, name):
        f = tmp / f"{name}.mjs"
        f.write_text(src.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/", str(tmp)], capture_output=True, text=True, timeout=1500)
        assert r.returncode == 0, r.stderr[-2000:]
        return json.loads(r.stdout)
    go.tmp = tmp
    yield go
    httpd.shutdown()
    httpd.server_close()


@NEEDS
def test_a_lit_small_sign_stands_clear_of_its_frame(run):
    got = run(FRAMES, "frames")
    bad = [x for x in got if x["errs"] or not x.get("lit") or x["minGap"] < 3]
    assert not bad, json.dumps(bad, ensure_ascii=False)


@NEEDS
def test_names_widen_once_and_a_system_fits_its_box(run):
    got = run(NAMES, "names")
    assert len(got) >= 20, len(got)
    bad = [x for x in got if x["errs"] or not x["names"] or x["widen"] > 2.21 or x["sysH"] > x["boxH"] + 2 or x["nn"] or x["clipped"] or not x["whole0"] or abs(x["refit"] - 1) > 0.01]
    assert not bad, f"{len(bad)} of {len(got)}: " + json.dumps(bad, ensure_ascii=False)


@NEEDS
def test_later_systems_staff_names_lie_inside_the_box(run):
    got = run(STAVES, "staves")
    bad = [x for x in got if x["errs"] or not x.get("found") or not x["names"] or x["out"]]
    assert not bad, json.dumps(bad, ensure_ascii=False)


@NEEDS
def test_a_lit_signs_staff_lines_stay_in_sight(run):
    """The light adds a frame and changes nothing inside it (course review, 2026-11-29: a light fill hid the staff lines
    under a lit sharp, and the lines are part of what a reading lesson reads): inside the frame, light on and light off
    differ by under 2 of 255 in mean luminance."""
    got = run(LINES, "lines")
    bad = [x for x in got if x["errs"] or not x["clip"]]
    for x in got:
        if x["clip"]:
            d = light_changes(run.tmp, x["name"])
            if d >= 2:
                bad.append({"lang": x["lang"], "w": x["w"], "key": x["key"], "mean_change": round(d, 2)})
    assert not bad, json.dumps(bad, ensure_ascii=False)


@NEEDS
def test_with_names_on_the_score_window_shows_ink_and_a_lit_note(run):
    """Pixels, not geometry (design, course e533f63: with names on, the waltz's window was empty while every box test
    passed): with names on, the score window holds at least 1% ink, at least one system is shown in it, and a note
    the sync lights there is drawn in the light (its head at least 25% off the paper's colour, and changed by the light);
    lessons 2, 4, 5, 6 and 7, EN/ES, 1440/390/320."""
    got = run(INK, "ink")
    assert len(got) >= 30, len(got)
    bad = []
    for x in got:
        whole = ink_in(run.tmp / f"{x['name']}-ink.png")
        hd = x.get("head")
        hbox = (int(hd["x"]), int(hd["y"]), int(hd["x"] + hd["w"]) + 1, int(hd["y"] + hd["h"]) + 1) if hd else None
        hb = ink_in(run.tmp / f"{x['name']}-lit.png", hbox) if hd else 0
        ch = change_in(run.tmp / f"{x['name']}-ink.png", run.tmp / f"{x['name']}-lit.png", hbox) if hd else 0
        if x["errs"] or not x["shown"] or whole < 0.01 or not hd or not hd["lit"] or hb < 0.25 or ch < 4:
            bad.append({k: x[k] for k in ("lang", "w", "ls", "id", "errs", "shown")} | {"ink": round(whole, 4), "head_ink": round(hb, 2), "lit_change": round(ch, 1), "lit": bool(hd and hd.get("lit"))})
    assert not bad, f"{len(bad)} of {len(got)}: " + json.dumps(bad[:10], ensure_ascii=False)

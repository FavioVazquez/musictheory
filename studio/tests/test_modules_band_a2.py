"""The course review's second Band A round in the studio modules (director 2026-11-28; course-review 274b353, A15 and
A19's rule), rendered from built course chapters ($MT_COURSE_OUT, else skipped):
- A15 an ensemble score names its staves on every system: ch 4's Nachtmusik (string quartet; the engraving labels
  system 1 only) gets each later system's four staves named, top to bottom, in the page's language (score.staves from
  the course; else the engraving's own labels), at about 11 px on screen at 1440 and 390 (10 px, short names, at 320),
  left of the staff, inside the score's box, and not on the staff or on each other; a piano score gets none.
- A19's rule for every studio play control ([data-sm-play]: the guide's ring, the explorer's Demo, record and band
  buttons): pressed, it shows its playing state (aria-pressed true) within 300 ms, and a second press stops it (aria-
  pressed false within 300 ms, its sound paused or cancelled). Fail-first: the explorer's buttons had no aria-pressed
  and were marked "Loading…" only after two awaits, and could not be stopped while loading."""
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
from _course_out import course_out  # noqa: E402
OUT = course_out()
needs = lambda ch: pytest.mark.skipif(  # noqa: E731
    not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (OUT / ch / "specs" / "index.json").exists()),
    reason=f"needs node, playwright-core, the headless shell and a built course chapter ($MT_COURSE_OUT/{ch})")
STAVES = {"en": [{"name": "Violin 1", "short": "Vn 1"}, {"name": "Violin 2", "short": "Vn 2"}, {"name": "Viola", "short": "Va"}, {"name": "Cello", "short": "Vc"}],
          "es": [{"name": "Violín 1", "short": "Vl 1"}, {"name": "Violín 2", "short": "Vl 2"}, {"name": "Viola", "short": "Va"}, {"name": "Violonchelo", "short": "Vc"}]}


def _serve(out: Path, script: str, tmp: Path, *args) -> dict:
    (tmp / "probe.mjs").write_text(script.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(out)))
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(tmp / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/", *args], capture_output=True, text=True, timeout=400)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


NAMES = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const out = {};
for (const w of [1440, 390, 320]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 }, isMobile: w < 800 }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(process.argv[2] + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(3500);
  out[w] = await p.evaluate(() => {
    const res = [];
    window.__guides.forEach((g, k) => {
      const box = g.scoreBox; if (!box || !box.querySelector('svg')) return;
      box.style.height = 'auto'; box.style.maxHeight = 'none';  // every system on screen, so each can be measured
      for (const s of box.querySelectorAll('g.system.sm-out')) s.classList.remove('sm-out');
      const br = box.getBoundingClientRect();
      const systems = [...box.querySelectorAll('g.system')].map((sys, i) => {
        const names = [...sys.querySelectorAll(':scope > text.sm-lg-sname')].map(t => { const r = t.getBoundingClientRect(); return { t: t.textContent, l: r.left, r: r.right, top: r.top, bot: r.bottom, h: r.height }; });
        const st = [...(sys.querySelector(':scope > g.measure') || sys).querySelectorAll(':scope > g.staff')].map(x => { const ls = [...x.querySelectorAll(':scope > path')].map(q => q.getBoundingClientRect()).filter(r => r.height < 3); return ls.length ? { l: Math.min(...ls.map(r => r.left)), top: Math.min(...ls.map(r => r.top)), bot: Math.max(...ls.map(r => r.bottom)) } : null; }).filter(Boolean);
        const own = [...sys.querySelectorAll(':scope > g.label')].filter(x => getComputedStyle(x).display !== 'none').map(x => [...x.querySelectorAll('text')].map(t => t.textContent.trim())).flat();
        return { i, own, names, staves: st };
      });
      const fs = (box.querySelector('text.sm-lg-sname') || {}).getAttribute ? box.querySelector('text.sm-lg-sname').getBoundingClientRect().height : 0;
      res.push({ id: g.spec.id, kind: g.spec.score_kind || null, staves: (g.spec.score || {}).staves || null, box: { l: br.left, r: br.right }, systems, short: box.clientWidth < 520 });
    });
    return res;
  });
  out[w].errs = errs;
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


def _quartet(tmp: Path, lang: str) -> Path:
    ch = tmp / f"cs-{lang}"
    shutil.copytree(OUT / "classical-style" / "specs", ch / "specs")
    (ch / "media").symlink_to(OUT / "classical-style" / "media")
    order = json.loads((ch / "specs" / "index.json").read_text())
    order.pop("explorer", None)  # the guides only (no samples to render)
    (ch / "specs" / "index.json").write_text(json.dumps(order))
    f = ch / "specs" / "guide-nachtmusik.json"
    g = json.loads(f.read_text(encoding="utf-8"))
    g["score_kind"] = "ensemble"
    if lang == "es" and not g["score"].get("staves"):
        g["score"]["staves"] = STAVES["es"]
    f.write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    return ch


@needs("classical-style")
@pytest.mark.parametrize("lang", ["en", "es"])
def test_ensemble_staves_named_on_every_system(tmp_path, lang):
    out = tmp_path / "demo"
    MO.demo(out, _quartet(tmp_path, lang), samples=False, lang=lang)
    got = _serve(out, NAMES, tmp_path)
    for w, gs in got.items():
        errs = gs.pop("errs") if isinstance(gs, dict) else None
        assert not errs, (w, errs)
        q = [x for x in gs if x["id"] == "nachtmusik"]
        assert q, (w, [x["id"] for x in gs])
        q = q[0]
        names = q["staves"] or STAVES[lang]  # the course's own (its build carries score.staves), else what the test injected
        want = [(s.get("short") or s["name"] if q["short"] and q["staves"] else s["name"]) for s in names]  # the engraving's own labels have no short form
        assert q["systems"][0]["own"] == [s["name"] for s in names], (w, "system 1's own labels", q["systems"][0]["own"])
        later = [s for s in q["systems"][1:] if len(s["staves"]) == 4]
        assert len(later) > 10, (w, len(q["systems"]))
        for s in later:
            assert [n["t"] for n in s["names"]] == want, (w, s["i"], [n["t"] for n in s["names"]])
            for n, st in zip(s["names"], s["staves"]):
                assert n["l"] >= q["box"]["l"] - 0.5, (w, s["i"], n, "left of the score's box")
                assert n["r"] <= st["l"] - 2, (w, s["i"], n, st, "on the staff")
                assert st["top"] - 2 <= (n["top"] + n["bot"]) / 2 <= st["bot"] + 2, (w, s["i"], n, st, "not beside its staff")
                assert 8 <= n["h"] <= 18, (w, s["i"], n["h"], "not about 11 px")
            for a, b in zip(s["names"], s["names"][1:]):
                assert a["bot"] <= b["top"] + 1, (w, s["i"], a, b, "names overlap")
        for x in gs:
            if x["id"] != "nachtmusik" and x["kind"] == "piano":
                assert not any(s["names"] for s in x["systems"]), (w, x["id"], "a piano score named")


PLAY = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--autoplay-policy=no-user-gesture-required'] });
const out = [];
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }); const p = await ctx.newPage();
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(process.argv[2] + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(3500);
// the play controls by their classes (the guide's ring, the explorer's buttons but its presets), so a control the kit
// forgot to mark [data-sm-play] is still checked; each must carry the mark
const { n, marked } = await p.evaluate(() => { const L = [...document.querySelectorAll('.sm-lg-ring, .sm-ie-btn')].filter(b => !b.closest('.sm-ie-presets'));
  L.forEach((b, k) => b.setAttribute('data-pk', String(k))); return { n: L.length, marked: L.filter(b => b.hasAttribute('data-sm-play')).length }; });
const state = k => p.evaluate(k => document.querySelector(`[data-pk="${k}"]`).getAttribute('aria-pressed'), k);
// timed inside the page (director 2026-11-29: the 300 ms rule flaked at 316 ms on a busy box, measured by polling from
// outside): from the click event's own timeStamp to the moment aria-pressed changes (a MutationObserver's
// performance.now()), so the test's round trips are not counted; the rule itself stays 300 ms
await p.evaluate(() => { window.__pk = {}; for (const el of document.querySelectorAll('[data-pk]')) {
  el.addEventListener('click', ev => { window.__pk[el.dataset.pk] = { click: ev.timeStamp, change: null, to: null }; }, true);
  new MutationObserver(() => { const r = window.__pk[el.dataset.pk]; if (r && r.change == null) { r.change = performance.now(); r.to = el.getAttribute('aria-pressed'); } })
    .observe(el, { attributes: true, attributeFilter: ['aria-pressed'] }); } });
const inPage = k => p.evaluate(k => { const r = window.__pk[k]; return r && r.change != null ? { ms: Math.round(r.change - r.click), to: r.to } : null; }, String(k));
const wait = async (k, want, max) => { const t0 = Date.now(); while (Date.now() - t0 < max) { if (await state(k) === want) { const r = await inPage(k); return r && r.to === want ? r.ms : Date.now() - t0; } await p.waitForTimeout(10); } return null; };
for (let k = 0; k < n; k++) {
  const el = await p.$(`[data-pk="${k}"]`);
  if (!(await el.isVisible())) { out.push({ k, hidden: true }); continue; }
  await el.scrollIntoViewIfNeeded();
  const label = (await el.textContent()).trim(), before = await state(k);
  await el.click({ noWaitAfter: true }); const on = await wait(k, 'true', 1500);
  await p.waitForTimeout(500);
  const sounding = await p.evaluate(() => [...document.querySelectorAll('audio')].some(a => !a.paused) || !!(window.__explorer && window.__explorer.playing));
  await el.click({ noWaitAfter: true }); const off = await wait(k, 'false', 1500);
  await p.waitForTimeout(350);
  const after = await p.evaluate(() => ({ audio: [...document.querySelectorAll('audio')].filter(a => !a.paused).length, ie: !!(window.__explorer && window.__explorer.playing) }));
  out.push({ k, label, before, on, sounding, off, after });
}
console.log(JSON.stringify({ n, marked, out, errs })); await b.close();
"""


@needs("how-to-listen")
def test_every_play_control_shows_playing_and_stops(tmp_path):
    out = tmp_path / "demo"
    MO.demo(out, OUT / "how-to-listen", samples=True, lang="en")
    got = _serve(out, PLAY, tmp_path)
    assert not got["errs"], got["errs"][:3]
    shown = [x for x in got["out"] if not x.get("hidden")]
    kinds = {x["label"] for x in shown}
    assert got["n"] >= 10 and len(shown) >= 8, (got["n"], len(shown), kinds)
    bad = [x for x in shown if x["before"] != "false" or x["on"] is None or x["on"] > 300 or not x["sounding"] or x["off"] is None or x["off"] > 300
           or x["after"]["audio"] or x["after"]["ie"]]
    assert not bad, f"{len(bad)} controls: " + json.dumps(bad[:6], ensure_ascii=False)
    assert got["marked"] == got["n"], (got["n"], got["marked"], "play controls without data-sm-play")


@needs("dance-and-the-violin")
def test_system_one_labels_in_the_page_language_when_the_engraving_labels_some_staves(tmp_path):
    """Corelli's Follia: two staves, and the engraving's one label, "Violin", stands for the brace over both. On a Spanish
    page system 1 showed that English label (the labels were relabelled only when every staff had one): now its labels
    give way and system 1's staves are named from score.staves like every later system's."""
    ch = tmp_path / "dv"
    shutil.copytree(OUT / "dance-and-the-violin" / "specs", ch / "specs")
    (ch / "media").symlink_to(OUT / "dance-and-the-violin" / "media")
    order = json.loads((ch / "specs" / "index.json").read_text())
    order.pop("explorer", None)
    (ch / "specs" / "index.json").write_text(json.dumps(order))
    f = ch / "specs" / "guide-corelli-follia.json"
    g = json.loads(f.read_text(encoding="utf-8"))
    g["score_kind"] = "ensemble"
    names = [{"name": "Violín", "short": "Vl."}, {"name": "Bajo continuo", "short": "B. c."}]
    g["score"]["staves"] = names
    f.write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "demo"
    MO.demo(out, ch, samples=False, lang="es")
    got = _serve(out, NAMES, tmp_path)
    for w, gs in got.items():
        q = [x for x in gs if x["id"] == "corelli-follia"]
        assert q, (w, [x["id"] for x in gs])
        q = q[0]
        want = [n["short"] if q["short"] else n["name"] for n in names]
        s1 = q["systems"][0]
        assert not [t for t in s1["own"] if t not in ("Violín", "Bajo continuo")], (w, "English on system 1", s1["own"])
        assert [n["t"] for n in s1["names"]] == want, (w, "system 1's names", [n["t"] for n in s1["names"]])
        for n, st in zip(s1["names"], s1["staves"]):
            assert n["l"] >= q["box"]["l"] - 0.5 and n["r"] <= st["l"] - 2, (w, n, st)
            assert st["top"] - 2 <= (n["top"] + n["bot"]) / 2 <= st["bot"] + 2, (w, n, st)

"""The course review's Band A items in the studio modules (director 2026-11-28; course-review REVIEW.md section 4, A1-A4),
rendered from a built course chapter's specs with the fields the course agreed to send (studio <-> course 2026-11-28):
- A1 every synced score has its legend (line 1 always; line 2 from score_kind "piano" | "ensemble") between the score
  and its credit;
- A2 the form row says "Sections" unless the track sets form_label "strains"; a key under it ("Same letter, same
  tune."); an unlettered block (form x) says "link" or "ending", or a dot that the key then explains;
- A3 the Degrees toggle carries its note as a tooltip before it is used; the tap toggle says what to tap (the quiz label);
- A4 each chord cell names its job, the symbol small beneath.
In English and Spanish, at 1440, 390 and 320: nothing past the viewport, the new parts inside their boxes and not on
their neighbours. The chapter: $MT_COURSE_OUT/how-to-listen (a built course out/ folder; else skipped).
spec_problems: the same items as a data check the course can run on its specs (no browser)."""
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
from _course_out import course_out  # noqa: E402
CHAPTER = course_out() / "how-to-listen"
needs = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (CHAPTER / "specs" / "index.json").exists()),
                           reason="needs node, playwright-core, the headless shell and a built course chapter ($MT_COURSE_OUT/how-to-listen)")
JOBS = {"en": ["home", "away", "leaning home", "home", "away", "away", "leaning home", "home"],
        "es": ["casa", "fuera", "hacia casa", "casa", "fuera", "fuera", "hacia casa", "casa"]}


def _chapter(tmp: Path, lang: str) -> Path:
    """A copy of the chapter with the agreed fields set: the synced score piano, the march's form_label "strains", a
    job on every chord (made up here; the course writes the real ones)."""
    ch = tmp / f"ch-{lang}"
    shutil.copytree(CHAPTER / "specs", ch / "specs")
    (ch / "media").symlink_to(CHAPTER / "media")
    for f in (ch / "specs").glob("guide-*.json"):
        g = json.loads(f.read_text(encoding="utf-8"))
        if g.get("score"):
            g["score_kind"] = "piano"
        if "stars" in g["id"]:
            g["form_label"] = "strains"
        f.write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    ex = ch / "specs" / "explorer.json"
    e = json.loads(ex.read_text(encoding="utf-8"))
    for k, c in enumerate(e["ensemble_demo"]["chords"]):
        c["job"] = JOBS[lang][k % len(JOBS[lang])]
    ex.write_text(json.dumps(e, ensure_ascii=False), encoding="utf-8")
    return ch


PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const out = {};
for (const w of [1440, 390, 320]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 }, isMobile: w < 800, hasTouch: w < 800 }); const p = await ctx.newPage();
  const errs = [], miss = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error' && /i18n/.test(m.text())) miss.push(m.text()); });
  await p.goto(process.argv[2] + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(3000);
  await p.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 80)); } scrollTo(0, 0); });
  await p.waitForTimeout(800);
  out[w] = await p.evaluate(() => {
    const R = e => e.getBoundingClientRect(), vis = e => e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
    const hit = (a, b) => { const x = R(a), y = R(b); return x.width && y.width && x.left < y.right - 0.5 && y.left < x.right - 0.5 && x.top < y.bottom - 0.5 && y.top < x.bottom - 0.5; };
    const inside = (a, b) => { const x = R(a), y = R(b); return x.left >= y.left - 0.5 && x.right <= y.right + 0.5 && x.top >= y.top - 0.5 && x.bottom <= y.bottom + 0.5; };
    const guides = [...document.querySelectorAll('.sm-lg')].map((g, k) => {
      const spec = window.__guides[k].spec, fig = g.querySelector('.sm-lg-score');
      const lg = fig && fig.querySelector('.sm-lg-legend'), cap = fig && fig.querySelector('figcaption'), box = fig && fig.querySelector('.sm-lg-scorebox');
      const kids = fig ? [...fig.children] : [];
      const segs = [...g.querySelectorAll('.sm-lg-seg')].filter(s => s.dataset.form === 'x' && s.textContent);
      const fkey = g.querySelector('.sm-lg-fkey'), dotKey = fkey && [...fkey.children].find(s => !s.hidden && s.textContent === MT_I18N.t('modules.guide.form_key_dot'));
      const deg = [...g.querySelectorAll('.sm-lg-ovl button')].find(x => x.textContent === MT_I18N.t('modules.guide.degrees'));
      const tap = g.querySelector('.sm-lg-taptog');
      return { id: spec.id, score: !!fig, kind: spec.score_kind || null,
        legend: lg ? [...lg.querySelectorAll('p')].map(x => x.textContent) : null,
        legendOrder: fig ? kids.indexOf(box) < kids.indexOf(lg) && (!cap || kids.indexOf(lg) < kids.indexOf(cap)) : null,
        legendClear: lg ? (!cap || !hit(lg, cap)) && !hit(lg, box) && R(lg).right <= innerWidth + 0.5 : null,
        formLabel: g.querySelector('.sm-lg-fl').textContent, formLabelSpec: spec.form_label || null,
        lettered: (spec.annotations || []).some(a => a.kind === 'section' && a.form && a.form !== 'i' && a.form !== 'x'),
        fkey: fkey && vis(fkey) ? [...fkey.children].filter(s => !s.hidden).map(s => s.textContent) : null,
        fkeyClear: fkey && vis(fkey) ? !hit(fkey, g.querySelector('.sm-lg-formbar')) && !hit(fkey, g.querySelector('.sm-lg-fl')) && R(fkey).right <= innerWidth + 0.5 : null,
        xsegs: segs.map(s => ({ t: s.textContent, fits: s.scrollWidth <= s.clientWidth + 0.5 })), dotKey: !!dotKey,
        deg: deg ? { tip: deg.dataset.tip || null, desc: (document.getElementById(deg.getAttribute('aria-describedby') || '') || {}).textContent || null } : null,
        tap: tap ? tap.textContent : null, quizLabel: (Array.isArray(spec.quiz) ? spec.quiz[0] : spec.quiz || {}).label || null };
    });
    const cells = [...document.querySelectorAll('.sm-ie-chord')].map(c => ({ job: (c.querySelector('.sm-ie-job') || {}).textContent || null, sym: (c.querySelector('.sm-ie-sym') || {}).textContent || null,
      inside: [...c.children].every(k => inside(k, c)), apart: !(c.children.length === 2 && hit(c.children[0], c.children[1])) }));
    const over = [...document.querySelectorAll('.sm-lg *, .sm-ie *')].filter(e => vis(e) && !e.closest('.sm-lg-scorebox, .sm-lg-strip, .sm-ie-kb, .sm-lg-list, .sm-sr') && R(e).right > innerWidth + 1).map(e => `${e.tagName} in ${(e.closest('[class]') || {}).className} '${(e.textContent || '').slice(0, 30)}' ${Math.round(R(e).right)}`).slice(0, 6);
    return { lang: document.documentElement.lang, guides, cells, over, docW: document.documentElement.scrollWidth, vw: innerWidth };
  });
  // the Degrees tooltip shows on keyboard focus before the toggle is used, inside the viewport, and is gone after
  const tip = await p.evaluate(async () => {
    const b = [...document.querySelectorAll('.sm-lg-ovl button.sm-lg-tip')][0]; if (!b) return null;
    b.scrollIntoView({ block: 'center' }); return true; });
  if (tip) {
    await p.keyboard.press('Tab'); // focus-visible needs a keyboard focus: move focus by keys onto the button
    await p.evaluate(() => { const b = document.querySelector('.sm-lg-ovl button.sm-lg-tip'); b.focus({ focusVisible: true }); });
    out[w].tip = await p.evaluate(() => { const b = document.querySelector('.sm-lg-ovl button.sm-lg-tip'), s = getComputedStyle(b, '::after');
      return { content: s.content, right: b.getBoundingClientRect().left + parseFloat(s.width || '0') + parseFloat(s.paddingLeft || '0') * 2, vw: innerWidth }; });
    await p.evaluate(() => document.querySelector('.sm-lg-ovl button.sm-lg-tip').click());
    out[w].tipAfter = await p.evaluate(() => { const b = document.querySelector('.sm-lg-ovl button[aria-describedby]'); return { tip: b.classList.contains('sm-lg-tip'), note: !document.getElementById(b.getAttribute('aria-describedby')).hidden }; });
  }
  out[w].errs = errs; out[w].miss = miss;
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


def _render(tmp: Path, lang: str) -> dict:
    out = tmp / f"demo-{lang}"
    MO.demo(out, _chapter(tmp, lang), samples=False, lang=lang)
    (tmp / "probe.mjs").write_text(PROBE % {"pw": json.dumps(str(PLAYWRIGHT)), "chrome": json.dumps(str(CHROME))}, encoding="utf-8")
    handler = partial(SimpleHTTPRequestHandler, directory=str(out))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(tmp / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/"], capture_output=True, text=True, timeout=300)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


@needs
@pytest.mark.parametrize("lang", ["en", "es"])
def test_band_a_rendered(tmp_path, lang):
    T = lambda k: i18n.t(k, lang)  # noqa: E731
    got = _render(tmp_path, lang)
    for w, g in got.items():
        assert g["lang"] == lang and not g["errs"] and not g["miss"], (w, g["errs"], g["miss"][:3])
        assert g["docW"] <= g["vw"] and not g["over"], (w, "past the viewport", g["docW"], g["over"])
        scored = [x for x in g["guides"] if x["score"]]
        assert scored, "the chapter has no synced score to check"
        for x in g["guides"]:
            if x["score"]:  # A1
                want = [f'{T("modules.guide.legend.lead")} {T("modules.guide.legend.how")}'] + ([T(f"modules.guide.legend.{x['kind']}")] if x["kind"] else [])
                assert x["legend"] == want, (w, x["id"], "legend", x["legend"])
                assert x["legendOrder"] and x["legendClear"], (w, x["id"], "legend between the score and its credit, clear of both")
            # A2
            assert x["formLabel"] == (T("modules.guide.form.strains") if x["formLabelSpec"] == "strains" else T("modules.guide.form.sections")), (w, x["id"], x["formLabel"])
            if x["lettered"]:
                assert x["fkey"] and x["fkey"][0] == T("modules.guide.form_key") and x["fkeyClear"], (w, x["id"], "form key", x["fkey"], x["fkeyClear"])
            for s in x["xsegs"]:
                assert s["t"] in (T("modules.form.link"), T("modules.form.ending"), "·") and s["fits"], (w, x["id"], s)
            assert x["dotKey"] == any(s["t"] == "·" for s in x["xsegs"]), (w, x["id"], "a dot block and the key's dot sentence go together")
            # A3
            if x["deg"]:
                assert x["deg"]["tip"] == T("modules.guide.degrees_help") and x["deg"]["desc"] == T("modules.guide.degrees_help"), (w, x["id"], x["deg"])
            if x["quizLabel"]:
                assert x["tap"] == x["quizLabel"], (w, x["id"], "tap toggle", x["tap"])
        if "tip" in g:
            assert T("modules.guide.degrees_help") in g["tip"]["content"] and g["tip"]["right"] <= g["tip"]["vw"] + 1, (w, g["tip"])
            assert g["tipAfter"] == {"tip": False, "note": True}, (w, g["tipAfter"])
        # A4
        assert g["cells"] and all(c["job"] and c["sym"] and c["inside"] and c["apart"] for c in g["cells"]), (w, [c for c in g["cells"] if not (c["job"] and c["inside"] and c["apart"])][:3])


def test_spec_problems_fail_first(tmp_path):
    """The data check flags each Band A gap in a course's specs (fail-first: a spec without the fields fails)."""
    sp = tmp_path / "specs"
    sp.mkdir()
    sec = lambda f: {"t_ms": 0, "kind": "section", "label": "s", "form": f}  # noqa: E731
    (sp / "guide-a.json").write_text(json.dumps({"schema": "listening-guide/1", "id": "a", "score": {"svg": "x.svg.js"}, "annotations": [sec("A")]}))
    (sp / "guide-b.json").write_text(json.dumps({"schema": "listening-guide/1", "id": "b", "form_label": "Strains", "annotations": [sec("A")]}))
    (sp / "explorer.json").write_text(json.dumps({"schema": "instrument-explorer/1", "ensemble_demo": {"chords": [{"t_ms": 0, "end_ms": 1, "label": "C"}]}}))
    (sp / "index.json").write_text(json.dumps({"guides": ["guide-a.json", "guide-b.json"], "explorer": "explorer.json"}))
    assert MO.spec_problems(tmp_path / "nope") == [f"{tmp_path / 'nope'}: no specs folder with JSON specs to check"]
    probs = MO.spec_problems(sp)
    assert any("guide-a" in p and "score_kind" in p for p in probs), probs
    assert any("guide-b" in p and "form_label" in p for p in probs), probs
    assert any("explorer" in p and "job" in p for p in probs), probs
    # fixed, it is clean
    a = json.loads((sp / "guide-a.json").read_text())
    a["score_kind"] = "piano"
    (sp / "guide-a.json").write_text(json.dumps(a))
    b = json.loads((sp / "guide-b.json").read_text())
    b["form_label"] = "strains"
    (sp / "guide-b.json").write_text(json.dumps(b))
    e = json.loads((sp / "explorer.json").read_text())
    e["ensemble_demo"]["chords"][0]["job"] = "home"
    e["ensemble_demo"]["chords"] += [{"t_ms": 1, "end_ms": 2, "label": "Whole-tone"}, {"t_ms": 2, "end_ms": 3, "label": "Black keys"}]  # words, not symbols
    (sp / "explorer.json").write_text(json.dumps(e))
    assert MO.spec_problems(sp) == []
    e["ensemble_demo"]["chords"].append({"t_ms": 3, "end_ms": 4, "label": "B♭7"})
    (sp / "explorer.json").write_text(json.dumps(e))
    assert MO.spec_problems(sp) == [f"{tmp_path.name}/explorer: 1 chord cell(s) with no job label (B♭7)"]

"""Reading music features in the listening guide (reading lane spec, 2026-11-29, handoff/plans/reading-music-STUDIO-SPEC.md):
legendMore, names, tap, slow, highlight. Rendered from the course's built how-to-listen chapter (Bach's Prelude in C,
synced to the recording; $MT_COURSE_OUT, else skipped), its guide given `reading: {names, tap: "record", slow}` and a
`legend_more` link, in English and Spanish at 1440 x 900, 1024 x 768, 390 x 844 and 320 x 640:
- legendMore: the legend's last line is the link, its text the catalogue's;
- names: a "Note names" toggle under the score, off at first and remembered after a reload; every name is the note's
  own spelling (letter from the engraving, sharp or flat from the sync's pitch: its pitch class is the note's), at least
  10 px on screen, 4.5:1 on the paper, inside the score's box, never on another name or on a notehead (in a row per
  staff: design QA on the first draft, names under each head fell on the next heads); every head of the drawn systems has one;
- tap: a click on a notehead plays that note alone (from its start, stopping by its end + 0.35 s) with a ring on its
  head; on the focused score the arrow keys move a cursor note by note (not the 5 s seek) and Enter plays it;
- slow: 1/2x sets playbackRate 0.5 with the pitch kept, and the recording moves at half speed;
- highlight: clef, staff:2 and bars:1-4 light that many symbols (a light behind each), a page button
  data-sm-highlight="ID TYPE" lights its type and shows pressed, everything clears after 4 s; a type the engraving
  lacks (dynamic) lights nothing;
- tapAlong (bars 1-4, lower staff: 16 struck notes, the tied ones left out; on the new engraving in out/reading/bwv846): Hear it plays those bars and stops; one bar of clicks counts in (4 beats, read
  from the engraving's 4/4); taps on time land within 120 ms of the onsets; the drawing has a plain stroke per onset and a
  ring per tap, nothing marked right or wrong; with quiz.clicks "onsets" the clicks are the staff's own onsets, counted in
  by bar 1's pattern a bar early;
- nothing wider than the viewport."""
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
OUT = course_out()
CH = OUT / "how-to-listen"
SIZES = [(1440, 900), (1024, 768), (390, 844), (320, 640)]

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--autoplay-policy=no-user-gesture-required'] });
const out = {};
const sizes = JSON.parse(process.argv[3]);
for (const [w, hh] of sizes) {
  const ctx = await b.newContext({ viewport: { width: w, height: hh }, isMobile: w < 800 }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(process.argv[2] + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(3000);
  const G = `[...window.__guides].find(g => g.spec.id === 'bach-prelude')`;
  const r = {};
  r.base = await p.evaluate(G => { const g = eval(G);
    const leg = g.root.querySelector('.sm-lg-legend'), last = leg && leg.lastElementChild, a = last && last.querySelector('a');
    const nb = g.namesBtn;
    return { legLast: a ? { t: a.textContent, href: a.getAttribute('href') } : null, namesBtn: nb ? { t: nb.textContent, pressed: nb.getAttribute('aria-pressed') } : null,
      speed: g.rateBtns ? g.rateBtns.map(b => b.textContent) : null, labels: g.scoreBox.querySelectorAll('g.sm-lg-nn text').length,
      over: document.documentElement.scrollWidth - document.documentElement.clientWidth };
  }, G);
  // names on
  await p.evaluate(G => { const g = eval(G); g.root.scrollIntoView(); g.namesBtn.click(); }, G); await p.waitForTimeout(400);
  const names = () => p.evaluate(G => { const g = eval(G), box = g.scoreBox, br = box.getBoundingClientRect();
    const byId = new Map(g.spec.score.notes.map(n => [n[0], n[3]]));
    const sysWithNames = [...box.querySelectorAll('g.system')].filter(s => s.querySelector('g.sm-lg-nn'));
    const heads = sysWithNames.reduce((m, s) => m + s.querySelectorAll('g.note[data-id] > g.notehead').length, 0);
    const lum = c => { const k = c.startsWith('color(') ? 1 : 255, m = c.replace(/^color\(srgb/, '').match(/[\d.]+/g).map(Number); const f = v => { v /= k; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
    const probe = document.createElement('i'); box.append(probe);
    const col = v => { probe.style.color = v; return getComputedStyle(probe).color; };
    const ts = [...box.querySelectorAll('g.sm-lg-nn text')].map(t => { const r = t.getBoundingClientRect(); return { id: t.getAttribute('data-n'), t: t.textContent, midi: byId.get(t.getAttribute('data-n')), h: r.height, px: parseFloat(t.getAttribute('font-size')) * t.getScreenCTM().a, l: r.left, r: r.right, sl: box.scrollLeft }; });
    const t0 = box.querySelector('g.sm-lg-nn text'); if (!t0) { probe.remove(); return { n: 0, heads, systems: 0, ts: [], contrast: 0, pressed: g.namesBtn.getAttribute('aria-pressed') }; }
    const fill = getComputedStyle(t0).fill, paper = getComputedStyle(box).backgroundColor;
    probe.remove();
    const tr = [...box.querySelectorAll('g.sm-lg-nn text')].map(t => t.getBoundingClientRect());
    const hr = [...box.querySelectorAll('g.note[data-id] > g.notehead')].map(e => e.getBoundingClientRect());
    const hit = (a, b) => a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5;
    let nn = 0, nh = 0; const srt = tr.slice().sort((a, b) => a.left - b.left);
    for (let i = 0; i < srt.length; i++) for (let j = i + 1; j < srt.length && srt[j].left < srt[i].right; j++) if (hit(srt[i], srt[j])) nn++;
    for (const a of tr) for (const b of hr) if (hit(a, b)) nh++;
    const L1 = lum(fill), L2 = lum(paper), contrast = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    return { n: ts.length, heads, systems: sysWithNames.length, ts: ts.slice(0, 400), contrast, nn, nh, boxL: br.left, boxR: br.left + box.scrollWidth, pressed: g.namesBtn.getAttribute('aria-pressed') };
  }, G);
  r.names = await names();
  await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(3000);
  r.remembered = await p.evaluate(G => { const g = eval(G); return { pressed: g.namesBtn.getAttribute('aria-pressed'), labels: g.scoreBox.querySelectorAll('g.sm-lg-nn text').length }; }, G);
  await p.evaluate(G => { const g = eval(G); g.setNames(false); }, G);
  // tap: a notehead of the first system
  r.tap = await p.evaluate(async G => { const g = eval(G); g.root.scrollIntoView();
    const n = g.notes[3], el = g.noteEls.get(n[0]).querySelector('g.notehead');
    el.dispatchEvent(new MouseEvent('click', { bubbles: true }));
    const ring = !!g.scoreBox.querySelector('circle.sm-lg-tapring');
    const t0 = performance.now(); let started = null;
    while (performance.now() - t0 < 4000) { await new Promise(r => setTimeout(r, 50)); if (!g.audio.paused && started == null) started = g.audio.currentTime; if (started != null && g.audio.paused) break; }
    return { on: n[1], off: n[2], ring, started, endAt: g.audio.currentTime * 1000, paused: g.audio.paused };
  }, G);
  // keyboard
  await p.evaluate(G => { const g = eval(G); g.pause(); g._cursor = null; g.scoreBox.focus(); }, G);
  await p.keyboard.press('ArrowRight'); await p.keyboard.press('ArrowRight');
  r.keys = await p.evaluate(G => { const g = eval(G); return { cursor: g._cursor, ring: !!g.scoreBox.querySelector('circle.sm-lg-cursor'), live: g._live ? g._live.textContent : null, t: g.time }; }, G);
  await p.keyboard.press('Enter'); await p.waitForTimeout(1500);
  r.keyPlay = await p.evaluate(G => { const g = eval(G); return { at: g.audio.currentTime * 1000, paused: g.audio.paused, on: g.notes[1][1], off: g.notes[1][2] }; }, G);
  // slow
  r.slow = await p.evaluate(async G => { const g = eval(G); g.rateBtns[2].click(); g._clip = null; g.seek(20000); g.play();
    await new Promise(r => setTimeout(r, 600)); const a0 = g.audio.currentTime, t0 = performance.now();
    await new Promise(r => setTimeout(r, 2000)); const da = g.audio.currentTime - a0, dt = (performance.now() - t0) / 1000; g.pause();
    const res = { rate: g.audio.playbackRate, pitch: g.audio.preservesPitch, ratio: da / dt, pressed: g.rateBtns.map(b => b.getAttribute('aria-pressed')) }; g.setRate(1); return res; }, G);
  // highlight
  r.hl = await p.evaluate(async G => { const g = eval(G);
    const c = {}; for (const t of ['clef', 'staff:2', 'bars:1-4', 'dynamic', 'keysig']) { c[t] = { n: g.highlight(t), rects: g.scoreBox.querySelectorAll('rect.sm-lg-hlbox').length }; g._clearHl(); }
    c.measures = g.scoreBox.querySelectorAll('g.measure').length;
    const bt = document.createElement('button'); bt.setAttribute('data-sm-highlight', 'bach-prelude clef'); bt.textContent = 'clef'; document.body.append(bt); bt.click();
    await new Promise(r => setTimeout(r, 800));  // the press resolves once its guide's score is ready (StudioModules.showHighlight, M-R3)
    c.button = { pressed: bt.getAttribute('aria-pressed'), rects: g.scoreBox.querySelectorAll('rect.sm-lg-hlbox').length };
    await new Promise(r => setTimeout(r, 3800));
    c.after = { rects: g.scoreBox.querySelectorAll('rect.sm-lg-hlbox').length, lit: g.scoreBox.querySelectorAll('.sm-hl').length, pressed: bt.getAttribute('aria-pressed') };
    return c; }, G);
  // tap along: hear bars 1-2 (plays from bar 1, stops by bar 3), then tap at the right-hand onsets over the clicks
  r.ta = await p.evaluate(async G => { const g = eval(G); const R = g._taRange();
    g.taHear.click(); const t0 = performance.now(); let started = null;
    while (performance.now() - t0 < (R.end - R.a) + 4000) { await new Promise(r => setTimeout(r, 50)); if (!g.audio.paused && started == null) started = g.audio.currentTime * 1000; if (started != null && g.audio.paused) break; }
    const heard = { started, endAt: g.audio.currentTime * 1000, a: R.a, end: R.end, paused: g.audio.paused };
    g.taGo.click(); const A = g.ta, tl = A.t0;
    const want = R.onsets.slice(0, 6);
    for (const on of want) { const wait = tl + (on - A.base) / A.rate - performance.now(); if (wait > 0) await new Promise(r => setTimeout(r, wait)); g._taTap(); }
    const stateWhile = A.state, enabled = !g.taTapBtn.disabled;
    await new Promise(r => setTimeout(r, (R.end - A.base) / A.rate - (performance.now() - tl) + 1500));
    const lines = g.taSvg.querySelectorAll('line.acc'), rings = g.taSvg.querySelectorAll('circle.tap');
    const err = A.taps.map((t, k) => Math.abs(t - want[k]));
    return { heard, beats: R.beats, onsets: R.onsets.length, lines: lines.length, rings: rings.length, classes: [...new Set([...lines].map(l => l.getAttribute('class')))], stateWhile, enabled, state: A.state,
      say: g.taSay.textContent, legend: !g.taLegend.hidden, maxErr: Math.max(...err), hear2: g.taHear.textContent, disabledAfter: g.taTapBtn.disabled };
  }, G);
  // quiz.clicks "onsets": the clicks fall on the staff's own onsets; the count-in is bar 1's pattern a bar early
  r.onsetClicks = await p.evaluate(async G => { const g = eval(G); g.ta.q.clicks = 'onsets'; const R = g._taRange();
    g._taStart(); const c = g.ta.clicks.slice(); clearTimeout(g._taT1); clearTimeout(g._taT2); g.ta.state = 'done'; delete g.ta.q.clicks;
    const b0 = R.bars[0], first = R.onsets.filter(t => t < b0.on + b0.len - 20);
    return { n: c.length, want: first.length + R.onsets.length, tail: c.slice(first.length).every((t, k) => Math.abs(t - R.onsets[k]) < 0.5),
             head: c.slice(0, first.length).every((t, k) => Math.abs(t - (first[k] - b0.len)) < 0.5) }; }, G);
  r.over = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  r.errs = errs;
  out[`${w}x${hh}`] = r;
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""

STEP = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}


def _pc(name: str, lang: str) -> int:
    letters = {i18n.t(f"modules.read.step.{k}", lang): v for k, v in STEP.items()}
    acc = {"\u266f": 1, "\u266d": -1, "\U0001d12a": 2, "\U0001d12b": -2}  # ♯ ♭ 𝄪 𝄫
    base = name.rstrip("".join(acc))
    return (letters[base] + sum(acc[c] for c in name[len(base):])) % 12


@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (CH / "specs" / "index.json").exists()),
                    reason="needs node, playwright-core, the headless shell and a built course chapter ($MT_COURSE_OUT/how-to-listen)")
@pytest.mark.parametrize("lang", ["en", "es"])
def test_reading_features(tmp_path, lang):
    ch = tmp_path / "ch"
    shutil.copytree(CH / "specs", ch / "specs")
    (ch / "media").symlink_to(CH / "media")
    order = json.loads((ch / "specs" / "index.json").read_text(encoding="utf-8"))
    order.pop("explorer", None)
    (ch / "specs" / "index.json").write_text(json.dumps(order), encoding="utf-8")
    f = ch / "specs" / "guide-bach-prelude.json"
    g = json.loads(f.read_text(encoding="utf-8"))
    g["reading"] = {"names": True, "tap": "record", "slow": True}
    g["quiz"] = [{"kind": "tap_along", "staff": 2, "bars": [1, 4]}]  # lesson 5: the left hand's 16 struck notes
    new = ROOT / "out/reading/bwv846"
    if (new / "sync.json").exists():  # the engraving with stems by voice and tie ids (tools/reading/build.py), its sync carried over
        sy = json.loads((new / "sync.json").read_text(encoding="utf-8"))
        g["score"]["svg"] = (new / "index/score.svg").read_text(encoding="utf-8")
        g["score"]["notes"] = [[n[0], round(n[1] * 1000), round(n[2] * 1000), n[3], n[4]] for n in sy["notes"]]
        g["score"]["measures"] = [[m[0], m[1], round(m[2] * 1000)] for m in sy["measures"]]
    g["legend_more"] = {"href": "../reading/index.html"}
    f.write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "demo"
    MO.demo(out, ch, samples=False, lang=lang)
    (tmp_path / "probe.mjs").write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(out)))
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(tmp_path / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/", json.dumps(SIZES)], capture_output=True, text=True, timeout=500)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-3000:]
    got = json.loads(r.stdout)
    bad = []
    for size, v in got.items():
        B = lambda *a: bad.append((size, *a))  # noqa: E731
        if v["errs"]:
            B("page errors", v["errs"][:2])
        b = v["base"]
        if not b["legLast"] or b["legLast"]["t"] != i18n.t("modules.guide.legend_more", lang) or b["legLast"]["href"] != "../reading/index.html":
            B("legend's last line is not the reading link", b["legLast"])
        if not b["namesBtn"] or b["namesBtn"]["t"] != i18n.t("modules.read.names", lang) or b["namesBtn"]["pressed"] != "false" or b["labels"]:
            B("names toggle missing, mislabelled or on at first", b["namesBtn"], b["labels"])
        if b["speed"] != (["1×", "0,75×", "0,5×"] if lang == "es" else ["1×", "0.75×", "0.5×"]):  # numbers, not the 7 px ¾ ½ glyphs (design, 2026-11-29)
            B("speed buttons", b["speed"])
        n = v["names"]
        if n["pressed"] != "true" or not n["n"]:
            B("names did not draw", n["pressed"], n["n"])
        elif n["n"] != n["heads"]:
            B(f"{n['n']} names for {n['heads']} heads on {n['systems']} systems")
        for t in n["ts"]:
            if t["midi"] is None:
                continue
            try:
                ok = _pc(t["t"], lang) == t["midi"] % 12
            except KeyError:
                ok = False
            if not ok:
                B("misspelled", t)
                break
            if t["px"] < 10:
                B("name under 10 px", t)
                break
        if n.get("nn") or n.get("nh"):
            B(f"names overlap: {n.get('nn')} name on name, {n.get('nh')} name on a notehead")
        if n["contrast"] < 4.5:
            B("names under 4.5:1", round(n["contrast"], 2))
        if v["remembered"]["pressed"] != "true" or not v["remembered"]["labels"]:
            B("names not remembered after a reload", v["remembered"])
        tp = v["tap"]
        if not tp["ring"]:
            B("no ring on the tapped head")
        if tp["started"] is None or abs(tp["started"] * 1000 - tp["on"]) > 250:
            B("the tap did not play from the note", tp)
        elif not tp["paused"] or tp["endAt"] > max(tp["off"], tp["on"] + 350) + 350:
            B("the tap did not stop by the note's end", tp)
        k = v["keys"]
        if k["cursor"] != 1 or not k["ring"] or not k["live"]:
            B("arrow keys did not step to the second note", k)
        if k["t"] > 4000:
            B("an arrow key sought 5 s instead of stepping", k)
        kp = v["keyPlay"]
        if not kp["paused"] or not (kp["on"] - 50 <= kp["at"] <= max(kp["off"], kp["on"] + 350) + 350):
            B("Enter did not play the cursor's note", kp)
        s = v["slow"]
        if s["rate"] != 0.5 or s["pitch"] is not True or not (0.35 <= s["ratio"] <= 0.65) or s["pressed"] != ["false", "false", "true"]:
            B("half speed", s)
        h = v["hl"]
        if not h["clef"]["n"] or h["clef"]["rects"] != h["clef"]["n"]:
            B("clef highlight", h["clef"])
        if h["staff:2"]["n"] != h["measures"]:
            B("staff:2 highlight", h["staff:2"], h["measures"])
        if h["bars:1-4"]["n"] != 4:
            B("bars:1-4 highlight", h["bars:1-4"])
        if h["keysig"]["n"] != 2 or h["keysig"]["rects"] != 2:
            B("C major's empty key signature: its place on both staves should light", h["keysig"])
        if h["dynamic"]["n"] or h["dynamic"]["rects"]:
            B("dynamic lit on a score without dynamics", h["dynamic"])
        if h["button"]["pressed"] != "true" or not h["button"]["rects"]:
            B("page button did not light its type", h["button"])
        if h["after"]["rects"] or h["after"]["lit"] or h["after"]["pressed"] != "false":
            B("highlight not cleared after 4 s", h["after"])
        ta = v["ta"]
        th = ta["heard"]
        if th["started"] is None or abs(th["started"] - th["a"]) > 250 or not th["paused"] or th["endAt"] > th["end"] + 400:
            B("tapAlong's Hear it did not play its bars only", th)
        if ta["onsets"] != 16:
            B("tapAlong's targets for the left hand, bars 1-4, are not the 16 struck notes (tied continuations left out)", ta["onsets"])
        if ta["beats"] != 4 or ta["stateWhile"] != "tapping" or not ta["enabled"]:
            B("tapAlong's count-in or tapping state", ta)
        if ta["state"] != "done" or ta["lines"] != ta["onsets"] or ta["rings"] != 6 or ta["classes"] != ["acc"] or not ta["legend"] or not ta["disabledAfter"]:
            B("tapAlong's drawing (every onset a plain stroke, every tap a ring, nothing marked right or wrong)", ta)
        if ta["maxErr"] > 120:
            B("taps timed against the score more than 120 ms off", ta["maxErr"])
        if ta["say"] != i18n.t("modules.ta.done", lang) or ta["hear2"] != i18n.t("modules.ta.hear_again", lang):
            B("tapAlong's words", ta["say"], ta["hear2"])
        oc = v["onsetClicks"]
        if oc["n"] != oc["want"] or not oc["tail"] or not oc["head"]:
            B("tapAlong's onset clicks are not the staff's onsets after bar 1's pattern a bar early", oc)
        if v["over"] > 0 or b["over"] > 0:
            B("wider than the viewport", v["over"], b["over"])
    assert not bad, "\n".join(map(str, bad))

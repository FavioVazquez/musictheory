"""Reading practice, the rhythm tapping made plain (owner via the director, 2026-12-04, after reviewing d5403d7: "it
should be more clear what you have to do ... I didn't see when I tapped what was happening"). In a headless browser on
test_practice_panel's page, EN and ES, at 1440, 390 and 320 px, with the sound OFF (MTSound muted) the whole time:
- before Start: a plain line says what to do (practice.rhythm.how, or how_touch where there is no fine pointer), above
  the bar, naming the Start and Tap buttons by their labels; the beat numbers 1..n of the bar are shown;
- the run: the beat numbers light with the clicks (dashed in the count-in, filled in the bar); a line runs through the
  bar while it is tapped (it moves right);
- at EACH tap, at once: a mark on the bar where the tap fell, labelled on time, early or late (extra for a tap with no
  note), its line joined to its note, the label left of the note for early and right of it for late; the full label
  under the bar;
- at the end: every note has a mark (missed for the notes with no tap), no two labels lie over each other, every label
  is inside the bar box and the window, and the summary says how many were on time, early, late and missed;
- a dense bar (sixteenths) tapped on every note at 320 keeps its labels apart too;
- (design QA on d0e1ce1) the Tap pad never moves from Start to the result (P2-1: label rows added mid-bar pushed it
  down 22-44 px); a messy dense bar (note 1 tapped 100 ms early and again 20 ms late, every other note tapped on time and
  again 70 ms later) shows live the marks it ends with (P3-14), and a label with no room left is a dot clear of every
  label (P3-13);
- (design QA on c74fd24, P3-17) on a short phone (360x780, 320x640), arriving with the panel at the top of the window,
  Start brings the bar's top and the whole Tap pad into view, in every bar of R5 and R2."""
import json
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest

from studio import i18n
from test_practice_panel import CHROME, NEEDS, PLAYWRIGHT, _site

PROBE = r"""
import { chromium } from %(pw)s;
const S = %(strings)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio', '--autoplay-policy=no-user-gesture-required'] });
const base = process.argv[2], out = {};
const put = (k, ok, d) => { (out[k] = out[k] || []).push({ ok: !!ok, d }); };
const fill = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => o[k]);
for (const lang of ['en', 'es']) for (const [w, theme] of [[1440, 'light'], [390, 'dark'], [320, 'light']]) {
  const L = S[lang], tag = `${lang}-${w}-${theme}`;
  const ctx = await b.newContext({ viewport: { width: w, height: 900 }, isMobile: w < 800, hasTouch: w < 800, colorScheme: theme, reducedMotion: 'reduce' });
  await ctx.addInitScript(t => { try { if (!sessionStorage.getItem('__fresh')) { localStorage.clear(); sessionStorage.setItem('__fresh', '1'); } localStorage.setItem('mt-theme', t); } catch (e) {} }, theme);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('dialog', d => d.accept());
  await p.goto(`${base}${lang}.html`, { waitUntil: 'load' }); await p.waitForTimeout(700);
  await p.evaluate(() => { MTSound.setMuted(true); });
  // a bar of rhythm-R2 with three or more notes, at 60 bpm (an eighth is 500 ms: a tap 100 ms off is near one note only)
  await p.evaluate(async () => { const P = window.__p; P.setLevel('rhythm-R2', false); await new Promise(r => setTimeout(r, 300));
    for (let i = 0; i < 200 && !(P.bar && P.bar.onsetsBeats.length >= 4); i++) await P.newItem(); });
  // before Start
  const pre = await p.evaluate(() => { const how = document.querySelector('#p .pr-rhythmhow'), bar = document.querySelector('#p .pr-bar');
    const vis = e => !!e && !e.hidden && e.getClientRects().length > 0;
    return { how: how ? how.textContent : null, howVis: vis(how), above: how && bar ? how.getBoundingClientRect().bottom <= bar.getBoundingClientRect().top + 1 : false,
      fine: matchMedia('(hover: hover) and (pointer: fine)').matches, beats: [...document.querySelectorAll('#p .pr-beat')].filter(vis).map(x => x.textContent), bpb: window.__p.bar.beatsPerBar,
      start: document.querySelector('#p .pr-start').textContent, tap: document.querySelector('#p .pr-tappad').textContent }; });
  const want = pre.fine ? L.how : L.how_touch;
  put('how', pre.howVis && pre.how === want && pre.above && pre.how.includes(pre.start) && pre.how.includes(pre.tap), { tag, pre: Object.assign({}, pre, { how: (pre.how || '').slice(0, 60) }) });
  put('beats', pre.beats.join() === Array.from({ length: pre.bpb }, (_, i) => String(i + 1)).join(), { tag, beats: pre.beats, bpb: pre.bpb });
  // the run, muted: taps at note 1 on time, note 2 100 ms late, note 3 100 ms early, one tap between notes far from any
  // (if the bar has room), the rest left untapped; samples of the beat numbers, the running line and the marks
  const run = await p.evaluate(async () => {
    const P = window.__p, vis = e => !!e && e.getClientRects().length > 0;
    const pad = () => document.querySelector('#p .pr-tappad').getBoundingClientRect().top + scrollY, tops = [pad()];
    const done = P.startRhythm({ bpm: 60 }); const Ss = P.session;
    while (Ss.t0 == null) await new Promise(r => setTimeout(r, 5));
    const at = ms => Ss.t0 + Ss.countInMs + ms;
    const until = async t => { const w = t - performance.now() - 8; if (w > 0) await new Promise(r => setTimeout(r, w)); while (performance.now() < t) {} };
    const look = () => { const bx = document.querySelector('#p .pr-bar').getBoundingClientRect(), hd = document.querySelector('#p .pr-head-line');
      const be = document.querySelector('#p .pr-beats');
      return { inCount: !!be && be.classList.contains('pr-beats-in'), inBar: !!be && be.classList.contains('pr-beats-bar'),
        now: [...document.querySelectorAll('#p .pr-beat.pr-beat-now')].map(x => x.textContent), head: vis(hd) ? hd.getBoundingClientRect().left - bx.left : null }; };
    const o = Ss.onsetsMs, heads = () => [...document.querySelectorAll('#p .pr-bar g.note')].filter(g => !document.querySelector(`#p .pr-bar g.tie[data-endid="#${g.getAttribute('data-id')}"]`));
    const beat = Ss.barMs / P.bar.beatsPerBar;
    await until(at(-Ss.countInMs + beat * 1.3)); const sCount = look();
    const plan = [[o[0], 'on'], [o[1] + 100, 'late'], [o[2] - 100, 'early']];
    let gap = -1; for (let i = 2; i + 1 < o.length; i++) if (o[i + 1] - o[i] >= 900) { gap = (o[i] + o[i + 1]) / 2; break; }
    if (gap > 0) plan.push([gap, 'extra']);
    plan.sort((a, b) => a[0] - b[0]);
    const taps = []; let sBar1 = null, sBar2 = null;
    for (const [t, kind] of plan) {
      await until(at(t)); P.tapRhythm(); tops.push(pad());
      const chips = [...document.querySelectorAll('#p .pr-tapchip')], last = chips[chips.length - 1], bx = document.querySelector('#p .pr-bar').getBoundingClientRect();
      const lines = [...document.querySelectorAll('#p .pr-tap')];
      taps.push({ want: kind, n: chips.length, kind: last && last.dataset.kind, text: last && last.textContent, live: (document.querySelector('#p .pr-taplive') || {}).textContent || '',
        x: last ? last.getBoundingClientRect().left + last.getBoundingClientRect().width / 2 - bx.left : null, lines: lines.length, t });
      if (taps.length === 2) sBar1 = look(); else if (taps.length === 3) sBar2 = look();   // after the downbeat's own click has run
    }
    const res = await done; tops.push(pad());
    const bx = document.querySelector('#p .pr-bar').getBoundingClientRect();
    const xs = heads().map(g => { const r = (g.querySelector('.notehead') || g).getBoundingClientRect(); return r.left + r.width / 2 - bx.left; });
    const chips = [...document.querySelectorAll('#p .pr-tapchip')].map(c => { const r = c.getBoundingClientRect(); return { kind: c.dataset.kind, text: c.textContent, label: !c.classList.contains('pr-tapchip-nolabel'), r: [r.left, r.top, r.right, r.bottom] }; });
    return { tops, taps, xs, onsets: o.length, sCount, sBar1, sBar2, chips, box: [bx.left, bx.top, bx.right, bx.bottom], iw: innerWidth, say: document.querySelector('#p .pr-say').textContent,
      res: res && res.notes.map(n => n.kind), extra: res && res.extra, next: !document.querySelector('#p .pr-next').disabled, ask: !!document.querySelector('.mt-sound-ask'), muted: MTSound.muted };
  });
  put('beats-lit', run.sCount.inCount && run.sCount.now.length === 1 && run.sBar1 && run.sBar1.inBar && run.sBar1.now.length === 1, { tag, count: run.sCount, bar: run.sBar1 });
  put('head-runs', run.sBar1 && run.sBar2 && run.sBar1.head != null && run.sBar2.head != null && run.sBar2.head > run.sBar1.head, { tag, a: run.sBar1 && run.sBar1.head, b: run.sBar2 && run.sBar2.head });
  // each tap marked at once, with its kind's short label, the full label below the bar
  const short = k => k === 'on' ? L.on_time : L[`mark_${k}`];
  let k = 0; const per = run.taps.map(t => { k++; const ok = t.n === k && t.kind === t.want && t.text === short(t.want) && t.lines >= k - 0 && t.live.length > 0; return { ok, t }; });
  put('each-tap', per.every(x => x.ok) && per.length >= 3, { tag, taps: run.taps });
  // the mark sits where the tap fell: right of its note when late, left when early, on it when on time
  const byNote = (t) => { const i = run.taps.indexOf(t); return i; };
  const tapsOn = run.taps.filter(t => t.want !== 'extra');
  const side = tapsOn.every((t, i) => { const x = run.xs[i]; return t.want === 'on' ? Math.abs(t.x - x) < 6 : t.want === 'late' ? t.x > x + 2 : t.x < x - 2; });
  put('where', side, { tag, taps: tapsOn.map(t => [t.want, Math.round(t.x)]), notes: run.xs.map(Math.round) });
  // the end: every note marked, labels apart and inside the box and the window, the summary counts, Next on, nothing asked
  const kinds = run.chips.filter(c => c.kind !== 'extra').map(c => c.kind);
  const missed = run.onsets - 3, lab = run.chips.filter(c => c.label);
  const apart = lab.every((a, i) => lab.every((c, j) => j <= i || a.r[2] <= c.r[0] || c.r[2] <= a.r[0] || a.r[3] <= c.r[1] || c.r[3] <= a.r[1]));
  const inside = run.chips.every(c => c.r[0] >= run.box[0] - 0.5 && c.r[2] <= run.box[2] + 0.5 && c.r[3] <= run.box[3] + 0.5 && c.r[0] >= 0 && c.r[2] <= run.iw);
  put('end-marks', kinds.length === run.onsets && kinds.filter(x => x === 'missed').length === missed && apart && inside, { tag, chips: run.chips.map(c => [c.kind, c.text, c.label, c.r.map(Math.round)]), box: run.box.map(Math.round) });
  const sum = [fill(run.onsets === 1 ? L.result_one : L.result_other, { on: 1, n: run.onsets }), fill(L.sum_early, { n: 1 }), fill(L.sum_late, { n: 1 }), ...(missed ? [fill(L.sum_missed, { n: missed })] : [])].join(' · ');
  put('summary', run.say.startsWith(sum) && run.next, { tag, say: run.say, want: sum, next: run.next });
  put('sound-off', run.muted === true && !run.ask, { tag, muted: run.muted, ask: run.ask });
  const still = t => Math.max(...t) - Math.min(...t) < 0.5;
  put('pad-still', still(run.tops), { tag, run: 'R2', tops: run.tops.map(Math.round) });
  // the messy dense bar (rhythm-R5, 8 or more notes), at every width
  await p.evaluate(async () => { const P = window.__p; P.setLevel('rhythm-R5', false); await new Promise(r => setTimeout(r, 300));
    for (let i = 0; i < 300 && !(P.bar && P.bar.onsetsBeats.length >= 8); i++) await P.newItem(); });
  const messy = await p.evaluate(async () => {
    const P = window.__p, pad = () => document.querySelector('#p .pr-tappad').getBoundingClientRect().top + scrollY, tops = [pad()];
    const chipsNow = () => { const bx = document.querySelector('#p .pr-bar').getBoundingClientRect();
      return [...document.querySelectorAll('#p .pr-tapchip')].map(c => { const r = c.getBoundingClientRect();
        return { kind: c.dataset.kind, label: !c.classList.contains('pr-tapchip-nolabel'), x: Math.round(r.left + r.width / 2 - bx.left), r: [r.left, r.top, r.right, r.bottom] }; }); };
    const done = P.startRhythm({ bpm: 60 }), Ss = P.session;
    while (Ss.t0 == null) await new Promise(r => setTimeout(r, 5));
    tops.push(pad());
    const until = async t => { const w = t - performance.now() - 8; if (w > 0) await new Promise(r => setTimeout(r, w)); while (performance.now() < t) {} };
    const o = Ss.onsetsMs, plan = [o[0] - 100, o[0] + 20];
    for (let i = 1; i < o.length; i++) plan.push(o[i], o[i] + 70);
    for (const t of plan) { await until(Ss.t0 + Ss.countInMs + t); P.tapRhythm(); tops.push(pad()); }
    const live = chipsNow(); await done; tops.push(pad());
    return { n: o.length, tops, live, fin: chipsNow(), iw: innerWidth };
  });
  put('pad-still', messy.n >= 8 && still(messy.tops), { tag, run: 'R5 messy', n: messy.n, tops: messy.tops.map(Math.round) });
  const fin = messy.fin.filter(c => c.kind !== 'missed');
  const same = messy.live.length === fin.length && messy.live.every(a => fin.some(c => c.kind === a.kind && Math.abs(c.x - a.x) <= 1));
  put('live-final', same && messy.live.filter(c => c.kind === 'on').length === messy.n, { tag, live: messy.live.map(c => [c.kind, c.x]), fin: fin.map(c => [c.kind, c.x]) });
  const hit = (a, c) => !(a.r[2] <= c.r[0] || c.r[2] <= a.r[0] || a.r[3] <= c.r[1] || c.r[3] <= a.r[1]);
  for (const [when, cs] of [['live', messy.live], ['end', messy.fin]]) {
    const dots = cs.filter(c => !c.label), labs = cs.filter(c => c.label);
    put('dots-clear', dots.every(d => labs.every(l => !hit(d, l))) && labs.every((a, i) => labs.every((c, j) => j <= i || !hit(a, c))) && cs.every(c => c.r[0] >= 0 && c.r[2] <= messy.iw),
      { tag, when, dots: dots.map(d => [d.kind, d.r.map(Math.round)]), over: dots.flatMap(d => labs.filter(l => hit(d, l)).map(l => [d.kind, d.x, l.kind, l.x])) });
  }
  // a dense bar at 320: rhythm-R5 (sixteenths), every note tapped on time
  if (w === 320) {
    await p.evaluate(async () => { const P = window.__p; P.setLevel('rhythm-R5', false); await new Promise(r => setTimeout(r, 300));
      let best = null; for (let i = 0; i < 300; i++) { await P.newItem(); if (!best || P.bar.onsetsBeats.length > best) best = P.bar.onsetsBeats.length; if (P.bar.onsetsBeats.length >= 8) break; } });
    const dense = await p.evaluate(async () => {
      const P = window.__p, pad = () => document.querySelector('#p .pr-tappad').getBoundingClientRect().top + scrollY, tops = [pad()];
      const done = P.startRhythm({ bpm: 60 }), Ss = P.session;
      while (Ss.t0 == null) await new Promise(r => setTimeout(r, 5));
      for (const t of Ss.onsetsMs) { const at = Ss.t0 + Ss.countInMs + t, w = at - performance.now() - 8; if (w > 0) await new Promise(r => setTimeout(r, w)); while (performance.now() < at) {} P.tapRhythm(); tops.push(pad()); }
      await done; tops.push(pad());
      const bx = document.querySelector('#p .pr-bar').getBoundingClientRect();
      const chips = [...document.querySelectorAll('#p .pr-tapchip')].map(c => { const r = c.getBoundingClientRect(); return { kind: c.dataset.kind, label: !c.classList.contains('pr-tapchip-nolabel'), r: [r.left, r.top, r.right, r.bottom] }; });
      return { tops, n: Ss.onsetsMs.length, chips, box: [bx.left, bx.top, bx.right, bx.bottom], iw: innerWidth };
    });
    const lab2 = dense.chips.filter(c => c.label);
    const apart2 = lab2.every((a, i) => lab2.every((c, j) => j <= i || a.r[2] <= c.r[0] || c.r[2] <= a.r[0] || a.r[3] <= c.r[1] || c.r[3] <= a.r[1]));
    const inside2 = dense.chips.every(c => c.r[0] >= 0 && c.r[2] <= dense.iw && c.r[3] <= dense.box[3] + 0.5);
    put('pad-still', still(dense.tops), { tag, run: 'R5 on time', tops: dense.tops.map(Math.round) });
    put('dense', dense.n >= 8 && dense.chips.length === dense.n && apart2 && inside2 && dense.chips.filter(c => c.kind === 'on').length >= dense.n - 1, { tag, n: dense.n, chips: dense.chips.map(c => [c.kind, c.label, c.r.map(Math.round)]) });
  }
  put('errors', !errs.length, { tag, errs: errs.slice(0, 3) });
  await ctx.close();
}
// short phones: after Start, the bar's top and the whole Tap pad are in the window (reduced motion: the scroll is instant)
for (const lang of ['en', 'es']) for (const [w, hgt] of [[360, 780], [320, 640]]) {
  const tag = `${lang}-${w}x${hgt}`;
  const ctx = await b.newContext({ viewport: { width: w, height: hgt }, isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
  await ctx.addInitScript(() => { try { if (!sessionStorage.getItem('__fresh')) { localStorage.clear(); sessionStorage.setItem('__fresh', '1'); } } catch (e) {} });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(`${base}${lang}.html`, { waitUntil: 'load' }); await p.waitForTimeout(700);
  await p.evaluate(() => { MTSound.setMuted(true); });
  const seen = await p.evaluate(async () => {
    const P = window.__p, got = [];
    for (const lv of ['rhythm-R5', 'rhythm-R2']) {
      P.setLevel(lv, false); await new Promise(r => setTimeout(r, 300));
      for (let k = 0; k < 8; k++) {
        await P.newItem();
        const el = document.querySelector('#p'); scrollTo(0, scrollY + el.getBoundingClientRect().top);   // arriving by link
        P.startRhythm({ bpm: 60 }); await new Promise(r => setTimeout(r, 50));
        const pad = document.querySelector('#p .pr-tappad').getBoundingClientRect(), bar = document.querySelector('#p .pr-bar').getBoundingClientRect();
        got.push({ lv, k, n: P.bar.onsetsBeats.length, pad: [Math.round(pad.top), Math.round(pad.bottom)], bar: Math.round(bar.top), vh: innerHeight,
          ok: pad.top >= 0 && pad.bottom <= innerHeight && bar.top >= 0 });
        P._stopSession();
      }
    }
    return got;
  });
  put('tap-in-view', seen.length === 16 && seen.every(x => x.ok), { tag, bad: seen.filter(x => !x.ok) });
  put('errors', !errs.length, { tag, errs: errs.slice(0, 3) });
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


@pytest.fixture(scope="module")
def got(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("tapping")
    site = _site(tmp)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(site)))
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    keys = {"how": "practice.rhythm.how", "how_touch": "practice.rhythm.how_touch", "on_time": "practice.rhythm.on_time",
            "mark_early": "practice.rhythm.mark.early", "mark_late": "practice.rhythm.mark.late", "mark_extra": "practice.rhythm.mark.extra",
            "result_one": "practice.rhythm.result.one", "result_other": "practice.rhythm.result.other",
            "sum_early": "practice.rhythm.sum.early", "sum_late": "practice.rhythm.sum.late", "sum_missed": "practice.rhythm.sum.missed"}
    strings = {lg: {k: i18n.t(v, lg) for k, v in keys.items()} for lg in ("en", "es")}
    probe = PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))).replace("%(strings)s", json.dumps(strings, ensure_ascii=False))
    f = tmp / "t.mjs"
    f.write_text(probe, encoding="utf-8")
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/"], capture_output=True, text=True, timeout=900)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-3000:]
    return json.loads(r.stdout)


def _bad(got, k):
    return [x["d"] for x in got.get(k, [{"ok": False, "d": "not measured"}]) if not x["ok"]]


@NEEDS
@pytest.mark.parametrize("check", ["how", "beats", "beats-lit", "head-runs", "each-tap", "where", "end-marks", "summary", "sound-off", "dense", "pad-still", "live-final", "dots-clear", "tap-in-view"])
def test_rhythm_tapping_is_plain(got, check):
    assert not _bad(got, check), _bad(got, check)


@NEEDS
def test_no_page_errors(got):
    assert not _bad(got, "errors"), _bad(got, "errors")

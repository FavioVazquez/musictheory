// Q-INPLACE (course lane, 2026-12-01; design spec cc59580, director: the owner "has to go back and forth all the time"):
// every "Show it on the score" shows it in place. For every highlight figure (figure.vis-highlight) on every page given,
// at each width:
// - it has an excerpt of the score in place (aside.hl-ex, named by data-hl-ex) whose box has its final height before it
//   is built (its height changes by 1 px or less as it fills: no layout jump), and whose build-time crop (the svg's
//   viewBox) holds everything its systems draw (2 units of slack);
// - a press lights the target inside that excerpt, the page does not scroll, and the first lit sign is inside both the
//   window and the excerpt's box; every glyph the excerpt draws resolves (its <use> hrefs point at defs in the page);
//   a second press clears the light; the button and the excerpt's Play are 44 px targets;
// - at the first width, each excerpt's Play is heard at the AudioContext's destination within 5 s (an analyser on
//   every connection to it, as Q-SIGNAL measures), the notes it plays light in the excerpt while it plays, and a second
//   press silences it within 0.6 s; its Play window holds only the bars it names (their first pass) unless it ends on a
//   D.C. / D.S., which its label then names, and a tap at a note group's middle plays the note (nearest within 10 px).
// On a build without the score in place (faad292, dcb5992) every press scrolls the page down to the guide: all fail.
//   [THEMES=light,dark] node check-inplace.mjs BASE WIDTHS PATH...  (WIDTHS "1440,390"; PATHs as served)  exit 1 on a finding
//   The button reads at 4.5:1 or more on its background, in every theme run.
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, widthsArg, ...paths] = process.argv.slice(2);
const widths = widthsArg.split(',').map(Number);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
const ON = 0.001, OFF = 0.0005;
let bad = 0, presses = 0, plays = 0, figs = 0;
// course-review's gate walk of cc81a3e (P2-G1): these excerpts' Play windows end with their bars' first pass (ms)
const WANT_T1 = { 'how-to-listen/ ex-v54': 10435, 'reading-0-the-page/ ex-v13': 10435, 'reading-1-the-staff/ ex-v13': 10435,
  'reading-1-the-staff/ ex-v22': 41739, 'reading-4-keys/ ex-v25': 10937, 'reading-8-unseen-page/ ex-v14': 31978 };
const fail = w => { bad++; console.log(`FAIL ${w}`); };
const tap = () => {
  const taps = window.__taps = [], orig = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dst, ...r) {
    const out = orig.call(this, dst, ...r);
    if (dst instanceof AudioDestinationNode) { const c = dst.context; if (!c.__an) { c.__an = c.createAnalyser(); c.__an.fftSize = 2048; taps.push(c.__an); } orig.call(this, c.__an); }
    return out;
  };
  window.__rms = () => { let best = 0; const buf = new Float32Array(2048); for (const a of taps) { a.getFloatTimeDomainData(buf); let s = 0; for (const x of buf) s += x * x; best = Math.max(best, Math.sqrt(s / buf.length)); } return best; };
};
const until = async (p, want, ms) => {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { const r = await p.evaluate(() => window.__rms ? window.__rms() : 0); if (want ? r > ON : r < OFF) return Date.now() - t0; await p.waitForTimeout(40); }
  return null;
};
// THEMES (env, default "light"): each theme runs every width; the sound runs at the first width of the first theme only
const themes = (process.env.THEMES || 'light').split(',');
for (const [ti, theme] of themes.entries()) for (const [wi0, width] of widths.entries()) {
  const wi = ti === 0 ? wi0 : 1;
  for (const path of paths) {
    const ctx = await b.newContext({ viewport: { width, height: 900 }, colorScheme: theme });
    await ctx.addInitScript(tap);
    await ctx.addInitScript(t => { try { localStorage.removeItem('mt-sound-muted'); localStorage.setItem('mt-theme', t); } catch (e) {} }, theme);
    const p = await ctx.newPage();
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(base + path, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    if (await p.evaluate(() => !!window.MTSound && window.MTSound.muted)) await p.evaluate(() => window.MTSound.setMuted(false));
    const n = await p.evaluate(() => document.querySelectorAll('figure.vis-highlight').length);
    // heights before anything is built (the boxes are empty until they near the viewport)
    const h0 = await p.evaluate(() => Object.fromEntries([...document.querySelectorAll('aside.hl-ex')].map(e => [e.id, e.querySelector('.rp-box').getBoundingClientRect().height])));
    const heard = new Set();
    for (let i = 0; i < n; i++) {
      figs++;
      const where = `${path} @${width}${theme === 'light' ? '' : ' ' + theme}: highlight ${i + 1}`;
      const r = await p.evaluate(async i => {
        const fig = document.querySelectorAll('figure.vis-highlight')[i];
        fig.scrollIntoView({ block: 'center', behavior: 'instant' });
        const exid = fig.dataset.hlEx, ex = exid && document.getElementById(exid);
        for (let k = 0; ex && k < 60 && !ex.classList.contains('built'); k++) await new Promise(r => setTimeout(r, 50));
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        return { exid: exid || '', built: !!(ex && ex.classList.contains('built')), y: scrollY, label: (fig.querySelector('.hl-btn, [data-sm-highlight]') || {}).textContent || '' };
      }, i);
      if (!r.exid) { fail(`${where}: no score in place (no excerpt): a press goes to the guide below`); }
      else if (!r.built) fail(`${where}: its excerpt ${r.exid} was not built within 3 s of coming into view`);
      // the build-time crop holds what the systems draw (stems, ledger lines, words above); a system taller than the cap is
      // shown as a window of it on purpose (data-window, with "more below")
      if (r.exid && r.built && !(await p.evaluate(id => document.getElementById(id).hasAttribute('data-window'), r.exid))) {
        const c = await p.evaluate(id => {
          const ex = document.getElementById(id), svg = ex.querySelector('svg.rp-svg'), s = svg.getBoundingClientRect();
          let top = 1e9, bot = -1e9;
          for (const g of svg.querySelectorAll('g.system')) { const q = g.getBoundingClientRect(); if (q.height) { top = Math.min(top, q.top); bot = Math.max(bot, q.bottom); } }
          const k = 880 / s.width;     // px -> outer units
          return { above: (s.top - top) * k, below: (bot - s.bottom) * k };
        }, r.exid);
        if (c.above > 2 || c.below > 2) fail(`${where}: the crop cuts the music: ${Math.max(0, c.above).toFixed(0)} units above and ${Math.max(0, c.below).toFixed(0)} below the excerpt's viewBox`);
      }
      if (r.exid && r.built) {      // the bar the excerpt names (bars:A-B, or at:N) is in view as it opens, before any press
        const v = await p.evaluate(id => {
          const ex = document.getElementById(id), bar = ex.dataset.bar; if (!bar) return null;
          const spec = (window.CH.guides || []).find(g => g.id === ex.dataset.track), m = ((spec && spec.score.measures) || []).find(x => String(x[1]) === bar);
          const el = m && ex.querySelector(`g.measure[data-id="${CSS.escape(m[0])}"]`); if (!el) return { bar, missing: true };
          const q = el.getBoundingClientRect(), b = ex.querySelector('.rp-box').getBoundingClientRect();
          return { bar, seen: q.right > b.left + 8 && q.left < b.right - 8 };
        }, r.exid);
        if (v && v.missing) fail(`${where}: the excerpt names bar ${v.bar}, which it does not draw`);
        else if (v && !v.seen) fail(`${where}: bar ${v.bar}, which the question names, is outside the excerpt's box as it opens`);
      }
      if (r.exid && r.built && h0[r.exid] != null) {
        const h1 = await p.evaluate(id => document.getElementById(id).querySelector('.rp-box').getBoundingClientRect().height, r.exid);
        if (Math.abs(h1 - h0[r.exid]) > 1) fail(`${where}: the excerpt's box grew from ${h0[r.exid].toFixed(1)} to ${h1.toFixed(1)} px as it filled (a layout jump)`);
      }
      await p.locator('figure.vis-highlight').nth(i).locator('button.hl-btn').click();
      presses++;
      await p.waitForTimeout(450);
      const a = await p.evaluate(([i, y0]) => {
        const fig = document.querySelectorAll('figure.vis-highlight')[i], ex = fig.dataset.hlEx && document.getElementById(fig.dataset.hlEx);
        const out = { dy: Math.round(scrollY - y0) };
        if (!ex) return out;
        const lit = [...ex.querySelectorAll('.sm-hl')], box = ex.querySelector('.rp-box').getBoundingClientRect();
        out.lit = lit.length;
        const inside = e => { const q = e.getBoundingClientRect(); return q.width + q.height > 0 && q.right > box.left + 1 && q.left < box.right - 1 && q.bottom > 0 && q.top < innerHeight && q.right > 0 && q.left < innerWidth; };
        out.seen = lit.some(inside);
        const svg = ex.querySelector('svg.rp-svg');
        out.uses = svg.querySelectorAll('use').length;
        out.broken = [...svg.querySelectorAll('use')].filter(u => { const h = u.getAttribute('href') || u.getAttribute('xlink:href') || ''; return h.startsWith('#') && !document.getElementById(h.slice(1)); }).length;
        const line = svg.querySelector('g.staff > path');      // the engraving draws: its staff lines have a stroke
        out.stroke = line ? getComputedStyle(line).stroke : 'none';
        out.pressed = fig.querySelector('button.hl-btn').getAttribute('aria-pressed');
        {      // the button's text against what it sits on: 4.5:1 or more (design P1 on cc81a3e: ch 0's era ink on the dark page, 1.1:1)
          const btn = fig.querySelector('button.hl-btn'), cv = document.createElement('canvas').getContext('2d');
          const rgba = c => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = '#000'; cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data]; };
          let bg = null; for (let e = btn; e && !bg; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor; const v = rgba(c); if (c !== 'transparent' && !/rgba\([^)]*,\s*0\)$/.test(c) && v[3] > 200) bg = v; }
          bg = bg || rgba(getComputedStyle(document.body).backgroundColor);
          const L = v => { const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(v[0]) + 0.7152 * f(v[1]) + 0.0722 * f(v[2]); };
          const fg = rgba(getComputedStyle(btn).color), a = L(fg), z = L(bg);
          out.contrast = (Math.max(a, z) + 0.05) / (Math.min(a, z) + 0.05);
        }
        out.btnH = fig.querySelector('button.hl-btn').getBoundingClientRect().height;      // a 44 px target (design on cc81a3e)
        out.playH = (ex.querySelector('.hl-play') || { getBoundingClientRect: () => ({ height: 44 }) }).getBoundingClientRect().height;
        out.answer = !(fig.querySelector('.vis-answer') || { hidden: false }).hidden;
        return out;
      }, [i, r.y]);
      if (Math.abs(a.dy) > 2) fail(`${where}: the press scrolled the page by ${a.dy} px`);
      if (r.exid) {
        if (!a.lit) fail(`${where}: the press lit nothing in the excerpt`);
        else if (!a.seen) fail(`${where}: the lit sign is outside the excerpt's box or the window`);
        if (!a.uses || a.broken) fail(`${where}: the excerpt draws ${a.uses} glyph(s), ${a.broken} of them pointing at no defs`);
        if (!a.stroke || a.stroke === 'none') fail(`${where}: the excerpt's staff lines draw no stroke (the engraving's own style does not reach the clone)`);
        if (a.btnH < 43.5) fail(`${where}: "Show it on the score" is ${a.btnH.toFixed(1)} px tall (44 px target)`);
        if (a.playH < 43.5) fail(`${where}: the excerpt's Play is ${a.playH.toFixed(1)} px tall (44 px target)`);
        if (a.contrast < 4.5) fail(`${where}: "Show it on the score" reads at ${a.contrast.toFixed(2)}:1 on its background (4.5:1 needed)`);
        if (a.pressed !== 'true') fail(`${where}: the button is not aria-pressed after the press`);
        if (!a.answer) fail(`${where}: the answer did not show`);
        await p.locator('figure.vis-highlight').nth(i).locator('button.hl-btn').click();
        await p.waitForTimeout(200);
        const left = await p.evaluate(id => document.getElementById(id).querySelectorAll('.sm-hl').length, r.exid);
        if (left) fail(`${where}: a second press left ${left} sign(s) lit`);
        // pressed with the button at the window's bottom edge (a reader reaching it) and at its top edge (a reader past
        // the box, reading the answer) (course-review SHIP P3-S1: L3 ex-v33, L5 ex-v10, L6 ex-v21 at 390 lit only signs
        // off the window): a lit sign is on screen after the press (the page brings the first in, block 'nearest', only
        // when none is)
        for (const edge of ['bottom', 'top']) {
          // the top edge is just under the page's fixed bar; the press is the button's own click(), so the browser driver
          // does not scroll it clear of the bar first (on the ship pair it did, and hid the finding)
          await p.evaluate(([i, edge]) => {
            const bar = document.querySelector('header.bar'), top = bar && getComputedStyle(bar).position.match(/fixed|sticky/) ? bar.getBoundingClientRect().bottom : 0;
            const q = document.querySelectorAll('figure.vis-highlight')[i].querySelector('button.hl-btn').getBoundingClientRect();
            scrollBy({ top: edge === 'bottom' ? q.bottom - innerHeight + 4 : q.top - top - 4, behavior: 'instant' });
          }, [i, edge]);
          await p.waitForTimeout(150);
          await p.evaluate(i => document.querySelectorAll('figure.vis-highlight')[i].querySelector('button.hl-btn').click(), i);
          await p.waitForTimeout(700);
          const e2 = await p.evaluate(id => {
            const ex = document.getElementById(id), box = ex.querySelector('.rp-box').getBoundingClientRect(), lit = [...ex.querySelectorAll('.sm-hl')];
            return { lit: lit.length, seen: lit.some(e => { const q = e.getBoundingClientRect(); return q.width + q.height > 0 && q.right > box.left + 1 && q.left < box.right - 1 && q.bottom > 0 && q.top < innerHeight && q.right > 0 && q.left < innerWidth; }) };
          }, r.exid);
          if (e2.lit && !e2.seen) fail(`${where}: pressed with the button at the window's ${edge} edge, no lit sign is on screen (P3-S1: bring the first in)`);
          await p.evaluate(i => document.querySelectorAll('figure.vis-highlight')[i].querySelector('button.hl-btn').click(), i);
          await p.waitForTimeout(200);
        }
        // back where the figure was (centred): the window and tap tests below read points on screen, and at an edge the
        // page's fixed bar covered them
        await p.evaluate(i => document.querySelectorAll('figure.vis-highlight')[i].scrollIntoView({ block: 'center', behavior: 'instant' }), i);
        await p.waitForTimeout(150);
      }
      // its Play window (once per excerpt, at the first width): the named bars' first pass only, unless it ends on a D.C. /
      // D.S. (data-jump), which Play names; the gate walk's six end times; a tap at a note group's middle finds the note
      if (wi === 0 && r.exid && r.built && !heard.has(r.exid)) {
        const w = await p.evaluate(id => {
          const ex = document.getElementById(id), t0 = +ex.dataset.t0, t1 = +ex.dataset.t1, rg = ex.dataset.range;
          const spec = (window.CH.guides || []).find(g => g.id === ex.dataset.track), ms = (spec && spec.score.measures) || [];
          const out = { t1, jump: ex.dataset.jump || '', play: (ex.querySelector('.hl-play') || {}).textContent || '' };
          // its last sound: the window ends with the music, not on a silent tail (studio on L8 ex-v7: a D.C. window ran to
          // the record's end, 4.3 s after Fine; week 1)
          const offs = ((spec && spec.score.notes) || []).filter(n => n[1] < t1).map(n => n[2]);
          out.tail = offs.length ? t1 - Math.max(...offs) : 0;
          // the bars Play sounds (each bar whose onset falls inside the window): Play's words say one bar only when it
          // plays one (course-review SHIP P3-S2: L4 ex-v25 said "Play this bar" and played bars 7-8; week 1)
          out.nbars = new Set(ms.filter(m => m[2] >= t0 - 1 && m[2] < t1 - 1).map(m => String(m[1]))).size;
          if (rg && !ex.dataset.jump) {
            const [a, b] = rg.split('-').map(Number), firstA = ms.find(m => String(m[1]) === String(a));
            out.outside = ms.filter(m => firstA && m[2] >= firstA[2] && m[2] >= t0 && m[2] < t1 - 1 && !(+m[1] >= a && +m[1] <= b)).map(m => m[1]).slice(0, 4);
          }
          return out;
        }, r.exid);
        const key = Object.keys(WANT_T1).find(k => path.endsWith(k.split(' ')[0]) && k.split(' ')[1] === r.exid);
        if (key && Math.abs(w.t1 - WANT_T1[key]) > 2) fail(`${where}: ${r.exid}'s Play ends at ${w.t1} ms, not ${WANT_T1[key]} (its bars' first pass)`);
        if (w.nbars > 1 && /\bthis bar\b|\beste compás\b/i.test(w.play)) fail(`${where}: ${r.exid}'s Play says "${w.play.trim()}" but plays ${w.nbars} bars`);
        // a D.C. / D.S. window that ends the piece (L8 ex-v7) ends with its last note; a window that simply runs to the
        // record's end keeps the record's own ending (L5 ex-v30: the final chord still sounds, about -40 dB, for 8 s after
        // the score's last note-off)
        if (w.jump && w.tail > 750) fail(`${where}: ${r.exid}'s Play runs ${(w.tail / 1000).toFixed(1)} s past the last note it holds after its ${w.jump} (a silent tail; end at Fine)`);
        if (w.outside && w.outside.length) fail(`${where}: ${r.exid}'s Play runs on into bar(s) ${w.outside.join(', ')}, outside the bars it names`);
        if (w.jump && !w.play.includes(w.jump)) fail(`${where}: ${r.exid}'s Play crosses a ${w.jump} but its label "${w.play.trim()}" does not say so`);
        const c = await p.evaluate(id => {      // a stemmed note's group: its middle, off head and stem
          const ex = document.getElementById(id), box = ex.querySelector('.rp-box').getBoundingClientRect();
          for (const g of ex.querySelectorAll('g.note[data-id]')) {
            const q = g.getBoundingClientRect();
            if (q.height > 2.5 * q.width && q.left > box.left + 4 && q.right < box.right - 4 && q.top > 0 && q.bottom < innerHeight) {
              const x = q.left + q.width / 2, y = q.top + q.height / 2, hit = document.elementFromPoint(x, y);
              if (hit && !hit.closest('g.note')) return { x, y, id: g.dataset.id };
            }
          }
          return null;
        }, r.exid);
        if (c) {
          await p.mouse.click(c.x, c.y);
          // the note lights while it sounds (it may be over in 0.6 s): watched for 1.2 s, not read once at the end
          const lit = await p.evaluate(async id => { const ex = document.getElementById(id); for (let k = 0; k < 24; k++) { if (ex.querySelector('g.note.rp-on')) return 1; await new Promise(r => setTimeout(r, 50)); } return 0; }, r.exid);
          if (!lit) fail(`${where}: a tap at note ${c.id}'s middle (off head and stem) played nothing (the plates find the nearest note within 10 px)`);
          await p.keyboard.press('Escape'); await p.waitForTimeout(300);
        }
        // a hollow head (a half note, SMuFL E0A3) tapped at its centre, in its hole: studio heard 32 of 138 such taps silent
        const h = await p.evaluate(id => {
          const ex = document.getElementById(id), box = ex.querySelector('.rp-box').getBoundingClientRect();
          for (const u of ex.querySelectorAll('g.note[data-id] use')) {
            if (!/E0A3/.test(u.getAttribute('href') || u.getAttribute('xlink:href') || '')) continue;
            const q = u.getBoundingClientRect(), x = q.left + q.width / 2, y = q.top + q.height / 2;
            if (x > box.left + 4 && x < box.right - 4 && y > 0 && y < innerHeight) return { x, y, id: u.closest('g.note').dataset.id };
          }
          return null;
        }, r.exid);
        if (h) {
          await p.mouse.click(h.x, h.y);
          // the note lights while it sounds (it may be over in 0.6 s): watched for 1.2 s, not read once at the end
          const lit = await p.evaluate(async id => { const ex = document.getElementById(id); for (let k = 0; k < 24; k++) { if (ex.querySelector('g.note.rp-on')) return 1; await new Promise(r => setTimeout(r, 50)); } return 0; }, r.exid);
          if (!lit) fail(`${where}: a tap in hollow head ${h.id}'s centre played nothing`);
          await p.keyboard.press('Escape'); await p.waitForTimeout(300);
        }
      }
      // the excerpt's sound, once per excerpt, at the first width
      if (wi === 0 && r.exid && r.built && !heard.has(r.exid)) {
        heard.add(r.exid);
        const play = `#${r.exid} .hl-play`;
        await p.locator(play).scrollIntoViewIfNeeded();
        await p.click(play);
        if (await until(p, true, 5000) == null) fail(`${where}: the excerpt's Play gave no signal at the destination within 5 s`);
        else {
          plays++;
          await p.waitForTimeout(700);
          const on = await p.evaluate(id => document.getElementById(id).querySelectorAll('g.note.rp-on').length, r.exid);
          if (!on) fail(`${where}: no note lights in the excerpt while its Play sounds`);
          await p.click(play);
          if (await until(p, false, 600) == null) fail(`${where}: a second press on Play left it sounding after 0.6 s`);
        }
      }
    }
    if (errs.length) fail(`${path} @${width}: page errors: ${errs.slice(0, 3).join(' | ')}`);
    await ctx.close();
  }
}
await b.close();
console.log(`Q-INPLACE: ${figs} highlight(s) on ${paths.length} page(s) x ${widths.join('/')} px, ${presses} press(es), ${plays} excerpt Play(s) heard, ${bad} finding(s)`);
process.exit(bad ? 1 : 0);

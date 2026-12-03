/* The Experiment landing (design spec 3.1, section 6). Display only: the corpus counts come from the atlas, the
   samples and the real pieces from the showcase build (scores, notes and audio, read from showcase/pieces and
   showcase/audio as they are). The samples are shown in their own order (sample_id), never ranked. */
(() => {
'use strict';
const T = (k, v) => MT_I18N.t(k, v);
const D = JSON.parse(document.getElementById('ex-data').textContent);
const app = document.getElementById('app');
function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  if (attrs) for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === 'class') e.className = v; else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) e.append(k.nodeType ? k : document.createTextNode(String(k)));
  return e;
}
const SVGNS = 'http://www.w3.org/2000/svg';
const sv = (tag, attrs) => { const e = document.createElementNS(SVGNS, tag); for (const [k, v] of Object.entries(attrs || {})) if (v != null) e.setAttribute(k, v); return e; };
const fmt = n => MT_I18N.num(n);  // '—' for none
// a century in Roman numerals (1500 -> XVI), for a language that names centuries so (experiment.cutoff.century {roman})
const roman = n => [[10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I']].reduce((o, [v, r]) => { while (n >= v) { o += r; n -= v; } return o; }, '');
// bars as written, and as played when repeats make that longer (design SM14 on 1badd15)
const barsTxt = p => { const w = p.render && p.render.bars_written, n = p.n_measures; if (!n) return T('experiment.bars.unknown'); return w && n !== w ? T(w === 1 ? 'experiment.bars.repeats.one' : 'experiment.bars.repeats.other', { written: w, played: n }) : T(n === 1 ? 'experiment.bars.one' : 'experiment.bars.other', { n }); };
const fmtT = ms => { const s = Math.max(0, Math.floor((ms || 0) / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const RING = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19.5"/><path class="sw" d="M13 18.5v3"/><path class="sw" d="M16.5 14v12"/><path class="sw" d="M20 11v18"/><path class="sw" d="M23.5 15.5v9"/><path class="sw" d="M27 18v4"/></svg>';
const RING_STOP = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19.5"/><rect x="14.5" y="14.5" width="11" height="11" fill="currentColor"/></svg>';
const C = D.corpus, S = D.samples, R = D.real;

// ---------- the showcase's files: "showcase/" in the assembled site (experiment/showcase/), "../showcase/" in the studio tree
const BASES = [...new Set([D.showcase_base || '../showcase/', 'showcase/', '../showcase/'])];  // the page's own base first: no probe 404
let base = null;
const waits = new Map();
window.__studioPiece = (n, b64) => { const w = waits.get(n); if (w) w(b64); };
async function gunzipB64(b64) {
  const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  return JSON.parse(await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
}
const loadScript = src => new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = () => rej(new Error(src)); document.head.append(s); });
const cache = new Map();
function payload(p) {  // {svg, notes: [[id, on, off, pitch, staff]], measures: [[id, n, on]]}
  if (cache.has(p.id)) return cache.get(p.id);
  const n = +String(p.src).match(/(\d+)\.js$/)[1];
  const pr = (async () => {
    const got = new Promise(res => waits.set(n, res));
    let ok = false;
    for (let k = 0; k < 3 && !ok; k++) {  // a load that fails under load is tried again (E6), not cached as a failure
      if (k) await new Promise(r => setTimeout(r, 700 * k));
      for (const b of base ? [base] : BASES) { try { await loadScript(b + p.src); ok = true; if (base !== b) { base = b; relink(); } break; } catch (e) { /* the other place */ } }
    }
    if (!ok) throw new Error(base ? T('experiment.error.score') : T('experiment.error.unreachable'));  // shown on the page
    return gunzipB64(await got);
  })();
  pr.catch(() => cache.delete(p.id));  // the next open tries again
  cache.set(p.id, pr); return pr;
}
const audioUrl = p => (base || BASES[0]) + (p.audio || [])[0];
// links built here are not rewritten by the release, so they follow the showcase folder the page actually found
const linkEls = [];
const link = (rel, attrs, ...kids) => { const a = h('a', attrs, ...kids); a._rel = rel; linkEls.push(a); setHref(a); return a; };
function setHref(a) { a.setAttribute('href', (base || BASES[0]) + a._rel); }  // relative: showcase/... or ../showcase/...
const relink = () => linkEls.forEach(setHref);

// ---------- chrome
const markSvg = '<svg class="mark" viewBox="0 0 28 20" aria-hidden="true"><path d="M0 4h28M0 8h28M0 12h28M0 16h28"/><path class="db" d="M20 1v18M23 1v18"/></svg>';
// the bar: [mark] [doors] [EN · ES] [sound]; under 520 px [mark] [Menu] ... [the other code] [sound], the doors in the
// Menu's sheet (web/langbar.js, design's picker spec 2026-11-28), every target 44 px
const brandEl = h('a', { class: 'brand', href: '../index.html', html: `${markSvg}<span>musictheory</span>` });
const doorsNav = h('nav', { class: 'doors-nav', 'aria-label': T('experiment.nav.aria') }, h('a', { href: '../listen/index.html' }, T('experiment.nav.listen')), h('a', { href: '../explore/index.html' }, T('experiment.nav.explore')), h('a', { href: 'index.html', 'aria-current': 'page' }, T('experiment.nav.experiment')));
// the theme switch, the bar's last control (design's kit, web/theme/; spec 2026-11-30), from <template id="mt-theme-btn">
const themeEl = (tp => { if (!tp) return null; const b = tp.content.firstElementChild.cloneNode(true); b.setAttribute('aria-pressed', String(document.documentElement.dataset.theme === 'dark'));
  // this page is night in both themes (design, 2026-11-30): the switch still stores and carries the choice; its title says
  // so, its name stays the kit's, and a hidden note describes it
  b.title = T('experiment.theme.title'); b.setAttribute('aria-describedby', 'mt-theme-note'); return b; })(document.getElementById('mt-theme-btn'));
// design's page note (theme spec, "The page note", 48dddd7): right after the button, visually hidden
const themeNote = themeEl ? h('span', { class: 'mt-theme-note', id: 'mt-theme-note' }, T('experiment.theme.note')) : null;
const sndEl = window.MTSound.control({ narrow: '(max-width:519px)' });
const bar = h('header', { class: 'bar' }, brandEl, h('div', { class: 'bar-r' }, doorsNav, sndEl, themeEl, themeNote));
if (window.MTLang) MTLang.bar({ brand: brandEl, doors: doorsNav, sound: sndEl, narrow: '(max-width:519px)' });
queueMicrotask(() => { if (window.MTTheme) MTTheme.sync(); });  // once the bar is in the page

// ---------- 1. the question, over the corpus's stars (x: the year; up: longer pieces)
const starBox = h('div', { class: 'stars' }), starCv = h('canvas', { role: 'img', 'aria-label': T('experiment.q.stars_aria', { n: fmt(C.n) }) });
starBox.append(starCv);
let starPts = null;
gunzipB64(C.stars).then(a => { starPts = a; drawStars(); });
function drawStars() {
  if (!starPts) return;
  const r = starCv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1; if (!r.width) return;
  starCv.width = r.width * dpr; starCv.height = r.height * dpr;
  const g = starCv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = css('--star');
  const lo = Math.log(7) * 100, hi = Math.log(22447) * 100;
  for (let j = 0; j < starPts.length; j += 2) {
    const y = starPts[j], x = (Math.max(1500, y) - 1500 + ((j * 2654435761) >>> 0) / 4294967296) / 410 * r.width;
    const yy = r.height - 6 - (starPts[j + 1] - lo) / (hi - lo) * (r.height - 12);
    g.globalAlpha = 0.5; g.fillRect(x, yy, 1.2, 1.2);
  }
}
new ResizeObserver(drawStars).observe(starCv);
const firstCv = h('canvas', { class: 'first-cv', role: 'img', 'aria-label': T('experiment.q.first_roll_aria') });  // the roll's start (spec 3.12)
const s1row = h('div', { class: 'row' },
    h('div', { class: 'l' }, h('p', { class: 'side' }, T('experiment.q.left')), starBox,
      h('div', { class: 'axis mono' }, h('span', null, '1500'), h('span', null, T('experiment.q.axis')), h('span', null, '1909'))),
    h('div', { class: 'r' }, h('p', { class: 'side' }, T('experiment.q.right')),
      h('a', { class: 'go', href: '#wrote', onclick: e => { e.preventDefault(); if (solace && !L.p) setReal(solace); openSample(0); document.getElementById('wrote').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); } }, T('experiment.q.go')), firstCv));
// the first screen: the question above, then the stars and the empty night either side of the bar (the bar starts
// under the question: it never crosses type)
const s1 = h('section', { class: 's1', 'aria-label': T('experiment.q.aria') }, h('div', { class: 'q' }, h('h1', null, D.question)), h('div', { class: 'spine' }, s1row));

// ---------- the right of the line, live (design spec 3.9 item 7): the model's own notes, its phase-one samples one
// after another, drawn in vermilion as a roll that grows down the right of the line as the reader scrolls through
// screens 2 and 3 (time runs down, pitch across, low notes by the line); it flows around the text in that column.
// Phase-one data only (D.rolls: the samples' notes, read from the showcase's piece files at build time).
const ROLLS = (D.rolls || []).map(f => { const a = []; for (let i = 0; i + 2 < f.length; i += 3) a.push([f[i] * 100, f[i + 1] * 100, f[i + 2]]); return a; });
const wakeCv = h('canvas', { class: 'wake-cv', 'aria-hidden': 'true' });
const wakeMini = h('canvas', { class: 'wake-mini', role: 'img', 'aria-label': T('experiment.wake.mini_aria') });
const wakeCap = h('p', { class: 'wake-cap' }, S.length === 10 ? T('experiment.wake.caption.ten') : T('experiment.wake.caption.other', { n: S.length }));
// the samples one after another as one stream (time runs down): its notes, where each sample starts, its pitch range
const GAP = 4000, STREAM = (() => {
  const lens = ROLLS.map(ns => ns.reduce((m, n) => Math.max(m, n[0] + n[1]), 0)), starts = []; let t = 0;
  lens.forEach(L => { starts.push(t); t += L + GAP; });
  let lo = Infinity, hi = -Infinity; for (const ns of ROLLS) for (const n of ns) { if (n[2] < lo) lo = n[2]; if (n[2] > hi) hi = n[2]; }
  return { starts, total: t, lo, hi, notes: ROLLS.flatMap((ns, j) => ns.map(n => [starts[j] + n[0], n[1], n[2], j])) };
})();
// one stretch of the stream [tA, tB) on a canvas: y = top + (t - tA) * k; nothing under the text in that column
function drawSeg(cv, { top = 0, tA = 0, tB = STREAM.total, k, avoid = [], labels = true } = {}) {
  const r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1; if (!r.width || !r.height || !STREAM.notes.length) return;
  cv.width = Math.round(r.width * dpr); cv.height = Math.round(r.height * dpr);
  const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, r.width, r.height);
  const Wd = r.width, X = p => 8 + (p - STREAM.lo) / Math.max(1, STREAM.hi - STREAM.lo) * (Wd - 16), Y = t => top + (t - tA) * k;
  const hit = (x, y, hh) => avoid.some(a => x >= a.x0 && x <= a.x1 && y + hh >= a.y0 && y <= a.y1);
  let lastY = -1e9; cv._labels = [];  // the sample numbers drawn (qa-regress, SX8)
  if (labels) STREAM.starts.forEach((t0, j) => {
    if (t0 < tA || t0 >= tB) return; const y0 = Y(t0);
    // QA SX8: a number never dropped: past a text block it moves below it (still within its sample's stretch)
    let y = y0; for (let n = 0; n < 4; n++) { const a = avoid.find(a => 0 <= a.x1 && 150 >= a.x0 && y + 2 >= a.y0 && y - 14 <= a.y1); if (!a) break; y = a.y1 + 16; }
    const next = j + 1 < STREAM.starts.length ? Y(STREAM.starts[j + 1]) : Infinity;
    if (y - lastY < 18) y = lastY + 18;  // a very short sample: its number just after the one before (QA SX8)
    if (y > next - 4 && j + 1 < STREAM.starts.length) return; lastY = y; const y0b = y;
    cv._labels.push(j + 1);
    g.fillStyle = css('--after-2'); g.globalAlpha = 0.9; g.font = `13px ${css('--mono')}`; g.fillText(String(j + 1).padStart(2, '0'), 8, y0b - 4); g.fillRect(36, y0b - 8, Math.min(120, Wd - 44), 1);
  });
  g.fillStyle = css('--after'); g.globalAlpha = 0.88;
  for (const n of STREAM.notes) { if (n[0] < tA || n[0] >= tB) continue; const x = X(n[2]), y = Y(n[0]), hh = Math.max(1.6, n[1] * k - 0.6); if (!hit(x, y, hh)) g.fillRect(x - 1.1, y, 2.2, hh); }
  g.globalAlpha = 1;
}
function drawWake() {
  if (!STREAM.notes.length) return;
  const wide = innerWidth > 860, fr = firstCv.getBoundingClientRect(), h1 = Math.max(0, fr.height - 28);
  if (wide) {  // the first screen and screens 2 and 3 share one scale: the roll that starts under the question goes on
    const cr = wakeCv.getBoundingClientRect();
    const avoid = [...wake.querySelectorAll('.row > .r > *, .rule .how')].map(e => e.getBoundingClientRect()).filter(b => b.width && b.height)
      .map(b => ({ x0: b.left - cr.left - 12, x1: b.right - cr.left + 12, y0: b.top - cr.top - 14, y1: b.bottom - cr.top + 14 }));
    const hd = wake.querySelector('.wake-head'), top = hd ? Math.max(40, hd.getBoundingClientRect().bottom - cr.top + 36) : 40;
    const ru = wake.querySelector('.rules'), bottom = ru ? ru.getBoundingClientRect().top - cr.top - 8 : cr.height;
    const h2 = Math.max(1, bottom - top - 24), k = (h1 + h2) / STREAM.total, t1 = h1 / k;
    drawSeg(firstCv, { top: 22, tA: 0, tB: t1, k });
    drawSeg(wakeCv, { top, tA: t1, tB: STREAM.total, k, avoid });
  } else {
    const k = h1 / Math.min(STREAM.total, STREAM.starts[1] || STREAM.total);  // the phone: the first sample under the question
    drawSeg(firstCv, { top: 22, tA: 0, tB: h1 / k, k });
    const mr = wakeMini.getBoundingClientRect(); drawSeg(wakeMini, { top: 18, k: (mr.height - 42) / STREAM.total, labels: false });
  }
  revealWake();
}
function revealWake() {  // grows with the reading: revealed down to 80% of the viewport; whole under reduced motion
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { wakeCv.style.clipPath = wakeMini.style.clipPath = 'none'; return; }
  for (const cv of [wakeCv, wakeMini]) { const r = cv.getBoundingClientRect(); if (!r.height) continue; const reach = innerHeight * 0.8 - r.top; cv.style.clipPath = `inset(0 0 ${Math.max(0, Math.min(r.height, r.height - reach)).toFixed(0)}px 0)`; }
}
addEventListener('scroll', () => requestAnimationFrame(revealWake), { passive: true });

// ---------- 2. the cutoff: the corpus by decade against the empty night after the bar
const decs = []; for (let d = 1500; d <= 1900; d += 10) decs.push([d, C.decades[d] || 0]);
const maxDec = decs.reduce((a, b) => b[1] > a[1] ? b : a, [0, 0]);
const hist = sv('svg', { class: 'hist', viewBox: '0 0 820 190', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
decs.forEach(([d, n], k) => { const hh = n / maxDec[1] * 160; hist.append(sv('rect', { x: k * 20 + 2, y: 170 - hh, width: 14, height: Math.max(n ? 1 : 0, hh) })); });
hist.append(sv('path', { class: 'base', d: 'M0 170.5H820' }));
const cents = [1500, 1600, 1700, 1800, 1900].map(c => [c, decs.filter(([d]) => d >= c && d < c + 100).reduce((a, [, n]) => a + n, 0)]);
const s2 = h('section', { class: 'sec', 'aria-label': T('experiment.cutoff.aria') }, h('div', { class: 'row' },
  h('div', { class: 'l' }, h('div', { class: 'sec-head' }, h('span', { class: 'k' }, T('experiment.cutoff.kicker')), h('h2', null, T('experiment.cutoff.title')),
    h('p', null, T('experiment.cutoff.body'))),
    h('p', null, h('span', { class: 'big' }, fmt(C.n)), ' ', h('span', { class: 'mono', style: 'color:var(--ink-2)' }, T('experiment.cutoff.count_label'))),
    h('p', { class: 'mono', style: 'text-align:right;color:var(--ink-2)' }, T('experiment.cutoff.peak', { decade: maxDec[0], n: fmt(maxDec[1]) })), hist,
    h('div', { class: 'cents mono' }, ...cents.map(([c, n], k) => h('span', { class: k === cents.length - 1 ? 'end' : null, style: `left:${k === cents.length - 1 ? 100 : (k * 10 * 20 + 2) / 820 * 100}%` }, h('b', null, T('experiment.cutoff.century', { century: c, roman: roman(Math.floor(c / 100) + 1) })), fmt(n))))),
  h('div', { class: 'r' }, h('div', { class: 'wake-head' }, h('b', null, T('experiment.wake.head')), wakeCap, wakeMini))));

// ---------- 3. the four rules, set as a roll punched from Solace's opening
const solace = R.find(p => p.id === D.default) || R[0];
const rollCvs = [];
const s3 = h('section', { class: 'sec', 'aria-label': T('experiment.rules.aria') },
  h('div', { class: 'row' }, h('div', { class: 'l' }, h('div', { class: 'sec-head' }, h('span', { class: 'k' }, T('experiment.rules.kicker')), h('h2', null, T('experiment.rules.title')), h('p', null, T('experiment.rules.lede')))), h('div')),
  h('div', { class: 'rules' }, ...D.rules.map(([t, body, how, src], k) => {
    const cv = h('canvas', { 'aria-hidden': 'true' }); rollCvs.push(cv);
    return h('div', { class: 'rule' },
      h('div', { class: 'paper' }, cv, h('span', { class: 'n' }, String(k + 1).padStart(2, '0')), h('h3', null, t), h('p', null, body)),
      h('div', { class: 'how' }, h('p', { class: 'k' }, T('experiment.rules.how_label')), h('p', { class: 'mono', style: 'margin-top:6px' }, how), h('p', { class: 'mono src' }, src)));
  })),
  solace ? h('p', { class: 'roll-cap mono' }, T('experiment.rules.roll_caption', { title: `${solace.title}`, composer: `${solace.composer}`, year: `${solace.year}`, source: solace.source || '', licence: solace.license || '' })) : null);
// the roll's score (a showcase piece's payload, 0.2 MB gzipped) loads when the rules come near the screen, not with the
// page (page weight, director 2026-11-27: the page's first load was 593 of its 600 KB budget)
let punchNear = false;
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver(xs => { if (xs.some(x => x.isIntersecting)) { io.disconnect(); punchNear = true; punch(); } }, { rootMargin: '500px' });  // the rules start 1578 px down at 1440
  io.observe(s3);
} else punchNear = true;
async function punch() {  // each rule's strip is the next three bars of the roll
  if (!solace || !punchNear) return;
  let pl; try { pl = await payload(solace); } catch (e) { return; }
  const ms = pl.measures.map(m => m[2]), end = ms[12] ?? (ms[ms.length - 1] || 12000), notes = pl.notes.filter(n => n[1] < end);
  if (!notes.length) return;
  const lo = Math.min(...notes.map(n => n[3])), hi = Math.max(...notes.map(n => n[3]));
  rollCvs.forEach((cv, k) => {
    const a = ms[k * 3] ?? 0, b = ms[k * 3 + 3] ?? end, r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    cv.width = r.width * dpr; cv.height = r.height * dpr;
    const g = cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = css('--roll-hole');
    for (const n of notes) { if (n[1] < a || n[1] >= b) continue; const x = (n[1] - a) / (b - a) * r.width, w = Math.max(2, (Math.min(n[2], b) - n[1]) / (b - a) * r.width - 1), y = r.height - 3 - (n[3] - lo) / Math.max(1, hi - lo) * (r.height - 6); g.fillRect(x, y - 1.2, w, 2.4); }
  });
}

// ---------- 4. what the model wrote: the ten, one open at a time; and side by side with a real piece
let cur = 0;
const ends = h('div', { class: 'ends', role: 'group', 'aria-label': T('experiment.samples.group_aria') }, ...S.map((p, k) => h('button', { type: 'button', 'aria-label': T('experiment.samples.button_aria', { n: k + 1, total: S.length }), onclick: () => openSample(k) }, String(k + 1).padStart(2, '0'))));
const prevB = h('button', { type: 'button', 'aria-label': T('experiment.samples.prev_aria'), onclick: () => openSample(cur - 1) }, '←');
const nextB = h('button', { type: 'button', 'aria-label': T('experiment.samples.next_aria'), onclick: () => openSample(cur + 1) }, '→');
const stepTxt = h('span', { class: 'mono', 'aria-live': 'polite' });
const sroll = h('canvas', { class: 'sroll', role: 'img', 'aria-label': T('experiment.samples.roll_aria') });
const sinfo = h('p', { class: 'mono prov' });
const s4 = h('section', { class: 'sec', id: 'wrote', 'aria-label': T('experiment.wrote.aria') }, h('div', { class: 'row' },
  h('div', { class: 'l' }, h('div', { class: 'sec-head' }, h('span', { class: 'k' }, T('experiment.wrote.kicker')), h('h2', null, T('experiment.wrote.title')),
    h('p', null, S.length === 10 ? T('experiment.wrote.lede.ten') : T('experiment.wrote.lede.other', { n: S.length }))),
    h('p', { class: 'mono licnote', style: 'color:var(--ink-3)' }, T('experiment.wrote.licence_note', { restricted: fmt(C.restricted), n: fmt(C.n), open: fmt(C.open) }))),
  h('div', { class: 'r' }, h('div', { class: 'step' }, prevB, stepTxt, nextB), ends, sroll,
    h('p', { class: 'cap' }, T('experiment.wrote.roll_caption')),
    h('p', { class: 'mono lab' }, D.label), h('p', { class: 'mono prov' }, D.provenance), sinfo)));
// side by side: one clock for both columns; a column's light is the same moment in both
const W = 16000;  // the window: 16 s, turning page by page as the sound plays
const col = which => {
  const isM = which === 'm';
  const head = h('div', { class: `col-h${isM ? ' m' : ''}` });
  const nota = h('div', { class: `notation${isM ? ' m' : ''}` }, h('p', { class: 'msg' }, T('experiment.sbs.loading_score')));
  const prBox = h('div', { class: 'pr', role: 'img', 'aria-label': isM ? T('experiment.sbs.pr_aria.sample') : T('experiment.sbs.pr_aria.real') }), cv = h('canvas');
  prBox.append(cv);
  const ring = h('button', { class: 'ring', type: 'button', disabled: true, style: isM ? 'color:var(--after)' : null, html: RING + `<span>${T('experiment.sbs.play')}</span>` });
  const time = h('span', { class: 'time mono' }, '0:00');
  const cred = h('p', { class: `cred mono${isM ? ' m' : ''}` });
  const audio = h('audio', { preload: 'none' });
  return { isM, head, nota, prBox, cv, ring, time, cred, audio, p: null, pl: null, lit: [] };
};
const L = col('r'), M = col('m');
const pick = h('select', { 'aria-label': T('experiment.sbs.pick_aria'), onchange: e => setReal(R.find(p => p.id === e.target.value)) }, ...R.map(p => h('option', { value: p.id }, `${p.title} · ${p.composer || ''} · ${p.year || ''}${p.sa_label ? ` · ${p.sa_label}` : ''}`)));
const sbs = h('section', { class: 'sbs', 'aria-label': T('experiment.sbs.aria') },
  h('div', { class: 'row' }, h('div', { class: 'l' }, h('div', { class: 'sec-head' }, h('span', { class: 'k' }, T('experiment.sbs.kicker')), h('h2', null, T('experiment.sbs.title')),
    h('p', null, T('experiment.sbs.lede')))), h('div')),
  h('div', { class: 'cols' },
    h('div'), L.head, M.head,
    h('div', { class: 'h k' }, h('b', null, T('experiment.sbs.row.notation')), T('experiment.sbs.row.notation_sub')), L.nota, M.nota,
    h('div', { class: 'h k' }, h('b', null, T('experiment.sbs.row.data')), T('experiment.sbs.row.data_sub')), L.prBox, M.prBox,
    h('div', { class: 'h k' }, h('b', null, T('experiment.sbs.row.sound')), T('experiment.sbs.row.sound_sub')), h('div', { class: 'splay' }, L.ring, L.time), h('div', { class: 'splay', style: 'color:var(--after)' }, M.ring, M.time),
    h('div'), L.cred, M.cred), L.audio, M.audio);
let now = 0, playing = null, raf = 0;
const HUES = [215, 150, 85, 270, 120, 300, 185, 240];
function drawPr(c) {
  const r = c.cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1; if (!r.width) return;
  c.cv.width = r.width * dpr; c.cv.height = r.height * dpr;
  const g = c.cv.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, r.width, r.height);
  const t0 = Math.floor(now / W) * W, X = t => (t - t0) / W * r.width;
  g.strokeStyle = css('--hair'); g.lineWidth = 1;
  for (let s = 0; s <= 16; s += 4) { g.beginPath(); g.moveTo(X(t0 + s * 1000), 0); g.lineTo(X(t0 + s * 1000), r.height); g.stroke(); }
  if (c.pl) {
    const ns = c.pl.notes.filter(n => n[2] > t0 && n[1] < t0 + W), all = c.pl.notes.map(n => n[3]);
    const lo = Math.min(...all), hi = Math.max(...all), Y = p => r.height - 6 - (p - lo) / Math.max(1, hi - lo) * (r.height - 12);
    for (const n of ns) {
      const on = n[1] <= now && n[2] > now;
      g.fillStyle = c.isM ? (on ? css('--after') : css('--after-2')) : on ? `oklch(78% 0.09 ${HUES[(n[4] - 1) % HUES.length]})` : css('--ink-2');
      g.globalAlpha = on ? 1 : 0.72;
      g.fillRect(X(n[1]), Y(n[3]) - 1.5, Math.max(2, X(n[2]) - X(n[1]) - 1), on ? 4 : 3);
    }
    g.globalAlpha = 1;
  } else { g.fillStyle = css('--ink-3'); g.font = `12px ${css('--mono')}`; g.fillText(T('experiment.sbs.pr_loading'), 12, 20); }
  g.fillStyle = css('--star'); g.globalAlpha = 0.9; g.fillRect(X(now) - 1, 0, 2, r.height); g.globalAlpha = 1;  // the light, the same moment in both
}
function litNotes(c) {
  for (const e of c.lit) e.classList.remove('on'); c.lit = [];
  if (!c.pl || !c.svgReady) return;
  for (const n of c.pl.notes) { if (n[1] > now) break; if (n[2] > now) { const e = c.nota.querySelector(`g.note[data-id="${n[0]}"]`); if (e) { e.classList.add('on'); c.lit.push(e); } } }
  const mi = c.pl.measures.reduce((k, m, j) => m[2] <= now ? j : k, 0), m = c.pl.measures[mi];
  const el = m && c.nota.querySelector(`g.measure[data-id="${m[0]}"]`);
  if (!el) return;
  const br = c.nota.getBoundingClientRect(), er = el.getBoundingClientRect();
  if (er.height > br.height - 16 && c.lit.length) {  // a system taller than the box (many staves): follow the notes sounding, not the top staff
    const tops = c.lit.map(e => e.getBoundingClientRect()).filter(r => r.height); if (!tops.length) return;
    const lo = Math.min(...tops.map(r => r.top)), hi = Math.max(...tops.map(r => r.bottom));
    if (lo < br.top + 8 || hi > br.bottom - 8) { c.nota.scrollTop += lo - br.top - Math.max(16, (br.height - (hi - lo)) / 3); showSys(c); }
  } else if (er.top < br.top || er.bottom > br.bottom) scrollToSys(c, el.closest('g.system'));
}
// QA E3: no system is cut by its box. Each box is as tall as the tallest system it holds (210 to 420 px, the same in
// both columns), scrolling lands on a system's top, and a system the box cannot show whole is hidden, not sliced.
function sysOf(c) {
  if (!c._sys) {
    const sr = c.nota.getBoundingClientRect();
    // a system's extent is its staves (QA SX1: text set above the top staff made Lift Every Voice's every system reach
    // above the box, so none "fitted" and the whole score was hidden); its text may run a little past the box
    c._sys = [...c.nota.querySelectorAll('g.system')].map(g => {
      const st = [...g.querySelectorAll('g.staff')].map(e => e.getBoundingClientRect()).filter(r => r.height);
      const r = st.length ? { top: Math.min(...st.map(q => q.top)), bottom: Math.max(...st.map(q => q.bottom)) } : g.getBoundingClientRect();
      return { g, top: r.top - sr.top + c.nota.scrollTop, bot: r.bottom - sr.top + c.nota.scrollTop };
    }).filter(s => s.bot > s.top);
  }
  return c._sys;
}
function showSys(c) {
  if (!c.svgReady) return;
  const t = c.nota.scrollTop, H = c.nota.clientHeight;
  const br = c.nota.getBoundingClientRect();
  let cut = null;  // the foot of the last whole staff shown, when a tall system has staves hidden below it
  for (const s of sysOf(c)) {
    const tall = s.bot - s.top > H - 4, out = tall ? (s.bot < t || s.top > t + H) : (s.top < t - 2 || s.bot > t + H + 2);
    s.g.classList.toggle('out', out);
    // a system taller than the box (many staves): each staff the box cannot show whole is hidden, not sliced
    if (tall && !out) {
      let last = null, hid = false;
      for (const st of s.g.querySelectorAll('g.staff')) { const r = st.getBoundingClientRect(), o = r.height > 0 && (r.top < br.top - 1 || r.bottom > br.bottom + 1); st.classList.toggle('out', o); if (o && r.top > br.top) hid = true; else if (!o && r.height) last = Math.max(last ?? -1e9, r.bottom - br.top); }
      if (hid && last != null) cut = Math.max(cut ?? 0, last);
    } else if (tall) for (const st of s.g.querySelectorAll('g.staff.out')) st.classList.remove('out');
  }
  const all = sysOf(c);
  if (all.length && all.every(s => s.g.classList.contains('out'))) {  // never an empty box (QA SX1): the system most in view stays
    const best = all.reduce((x, s) => { const v = Math.min(s.bot, t + H) - Math.max(s.top, t); return v > x.v ? { s, v } : x; }, { s: all[0], v: -1e9 }).s;
    best.g.classList.remove('out');
  }
  // the barlines span every staff: below the last whole staff shown the box is masked, so no stub runs on (director 2026-11-25)
  const svg = c.nota.querySelector('svg'), at = svg && cut != null ? Math.ceil(cut + 6 - (svg.getBoundingClientRect().top - br.top)) : null;  // in the score's own box (the box keeps its paper)
  const m = at != null ? `linear-gradient(#000 ${at}px, transparent ${at}px)` : '';
  if (svg && svg.style.maskImage !== m) { svg.style.maskImage = m; svg.style.webkitMaskImage = m; }
  c.nota.dataset.cut = cut != null ? String(Math.ceil(cut + 6)) : '';
}
function scrollToSys(c, g) {
  const s = g && sysOf(c).find(x => x.g === g);
  if (s) c.nota.scrollTop = Math.max(0, s.top - 16);  // room above the top staff for its markings
  showSys(c);
}
function fitBoxes() {
  for (const c of [L, M]) { if (!c.svgReady) continue; for (const s of c.nota.querySelectorAll('g.system.out, g.staff.out')) s.classList.remove('out'); c._sys = null; }
  let H = 210;
  for (const c of [L, M]) if (c.svgReady) for (const s of sysOf(c)) H = Math.max(H, Math.min(420, Math.ceil(s.bot - s.top) + 36));
  // SM14 (design, 1badd15, 320 px): a short score in a box sized for the other card's tall systems showed two systems
  // and two thirds blank; a box is no taller than its own score needs
  for (const c of [L, M]) {
    let hc = H;
    if (c.svgReady) { const ss = sysOf(c); if (ss.length) hc = Math.max(120, Math.min(H, Math.ceil(ss[ss.length - 1].bot - ss[0].top) + 36)); }
    c.nota.style.height = `${hc}px`; c._sys = null; if (c.svgReady) showSys(c);
  }
}
// open on the staves that carry the notes (spec 3.9 item 8): the noteheads of the next 4 s, gathered near the top of the box
function focusNotes(c) {
  if (!c.pl || !c.svgReady) return;
  const els = c.pl.notes.filter(n => n[1] >= now && n[1] < now + 4000).map(n => c.nota.querySelector(`g.note[data-id="${n[0]}"]`)).filter(Boolean);
  if (!els.length) return;
  const mids = els.map(e => [e.getBoundingClientRect().top, e]).sort((x, y) => x[0] - y[0]), mid = mids[Math.floor(mids.length / 2)][1];
  scrollToSys(c, mid.closest('g.system'));  // the system those notes sit in, from its top (QA E3)
}
function tick() {
  if (playing) now = playing.audio.currentTime * 1000;
  for (const c of [L, M]) { drawPr(c); litNotes(c); c.time.textContent = `${fmtT(c === playing ? now : now)} / ${fmtT(c.p && c.p.duration)}`; }
  drawSampleRoll();
  if (playing && !playing.audio.paused) raf = requestAnimationFrame(tick);
}
function setRing(c, on) { c.ring.innerHTML = (on ? RING_STOP : RING) + `<span>${on ? T('experiment.sbs.stop') : T('experiment.sbs.play')}</span>`; }
function stopAll() { for (const c of [L, M]) { window.MTSound.pause(c.audio); setRing(c, false); } playing = null; cancelAnimationFrame(raf); }
for (const c of [L, M]) {
  c.ring.addEventListener('click', () => {
    if (playing === c) { stopAll(); tick(); return; }
    stopAll(); playing = c; setRing(c, true);
    c.audio.currentTime = Math.min(now, (c.p.duration || 0) - 50) / 1000;
    window.MTSound.play(c.audio).catch(() => { setRing(c, false); playing = null; });
    raf = requestAnimationFrame(tick);
  });
  c.audio.addEventListener('ended', () => { stopAll(); tick(); });
  c.audio.addEventListener('pause', () => { if (playing === c) { playing = null; setRing(c, false); } });  // another sound took the bus
  c.prBox.addEventListener('click', e => { const r = c.prBox.getBoundingClientRect(); now = Math.floor(now / W) * W + (e.clientX - r.left) / r.width * W; if (playing) { playing.audio.currentTime = now / 1000; window.MTSound.jumped(playing.audio); } tick(); });
}
// a peak-limited render (plain gain capped by its true peak; director 2026-11-24): said where it plays
const QUIET_NOTE = T('experiment.sbs.quiet_note');
async function fill(c, p) {
  c.p = p; c.pl = null; c.err = null; c.svgReady = false; c.ring.disabled = true;
  c.head.replaceChildren(c.isM ? h('span', null, h('span', null, T('experiment.sbs.sample_head')), h('br'), h('span', { class: 'mono' }, T('experiment.sbs.sample_line', { n: cur + 1, total: S.length, bars: barsTxt(p), notes: fmt(p.n_notes) }))) : h('span', null, pick));
  c.cred.textContent = (c.isM ? `${D.label} · ${D.provenance} · ${T('experiment.sbs.engraved')}${p.quiet ? ` · ${QUIET_NOTE}` : ''}` : [p.sa_label ? `${p.sa_label} · ${p.sa_credit || ''}` : null, p.source, p.license, T('experiment.sbs.engraved')].filter(Boolean).join(' · ')).replace(/ · /g, '\u00a0· ');  // design minor (011cbe7): a wrapped line began with "·"
  c.nota.replaceChildren(h('p', { class: 'msg' }, T('experiment.sbs.loading_score'))); drawPr(c);
  try {
    const pl = await payload(p); if (c.p !== p) return;
    c.pl = pl; c.audio.src = audioUrl(p); c.ring.disabled = !p.audio.length;
    if (c.isM && c.dense) { c.dense = false; now = denseStart(pl); }  // open on a passage whose staves carry notes
    if (pl.svg) { c.nota.innerHTML = pl.svg; c.svgReady = true; } else c.nota.replaceChildren(h('p', { class: 'msg' }, T('experiment.sbs.not_music')));
    c.nota.scrollTop = 0; c._sys = null;
    requestAnimationFrame(() => { fitBoxes(); if (c.isM) { litNotes(c); focusNotes(c); } });
  } catch (e) { if (c.p !== p) return; c.err = e.message; c.nota.replaceChildren(h('p', { class: 'msg' }, e.message)); }
  tick();
}
// the first 16 s page with at least 60% of the densest page's notes (spec 3.9 item 8: the sparse opening bars of a
// sample read as a broken render); the sparse passages stay a click away on the roll
function denseStart(pl) {
  const per = new Map(); for (const n of pl.notes) { const k = Math.floor(n[1] / W); per.set(k, (per.get(k) || 0) + 1); }
  if (!per.size) return 0;
  const max = Math.max(...per.values()), k = [...per.keys()].sort((a, b) => a - b).find(x => per.get(x) >= max * 0.6);
  return (k || 0) * W;
}
function setReal(p) { if (!p) return; if (playing === L) stopAll(); pick.value = p.id; fill(L, p); }
function drawSampleRoll() {
  const r = sroll.getBoundingClientRect(), dpr = window.devicePixelRatio || 1; if (!r.width) return;
  sroll.width = r.width * dpr; sroll.height = r.height * dpr;
  const g = sroll.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, r.width, r.height);
  const say = (a, b) => { g.fillStyle = css('--roll-ink'); g.globalAlpha = 0.75; g.font = `13px ${css('--mono')}`; g.fillText(a, 14, 26); if (b) g.fillText(b, 14, 46); g.globalAlpha = 1; };
  if (!M.pl) { if (M.p) say(M.err ? T('experiment.samples.roll_error', { error: M.err }) : T('experiment.samples.roll_loading')); return; }
  if (!M.pl.notes.length) { say(T('experiment.samples.roll_no_notes'), T('experiment.samples.roll_no_notes_2')); return; }
  const dur = Math.max(1, M.p.duration || 1), all = M.pl.notes.map(n => n[3]), lo = Math.min(...all), hi = Math.max(...all);
  g.fillStyle = css('--after');
  for (const n of M.pl.notes) g.fillRect(n[1] / dur * r.width, r.height - 6 - (n[3] - lo) / Math.max(1, hi - lo) * (r.height - 12) - 1, Math.max(1.5, (n[2] - n[1]) / dur * r.width), 2.4);
  g.fillStyle = css('--roll-ink'); g.fillRect(now / dur * r.width - 1, 0, 2, r.height);
}
function openSample(k) {
  if (!S.length) return;
  cur = clamp(k, 0, S.length - 1);
  if (playing === M) stopAll();
  now = 0;
  [...ends.children].forEach((b, j) => b.setAttribute('aria-current', String(j === cur)));
  prevB.disabled = cur === 0; nextB.disabled = cur === S.length - 1;
  stepTxt.textContent = T('experiment.samples.step', { n: cur + 1, total: S.length });
  M.dense = true;
  const p = S[cur]; sinfo.textContent = T('experiment.samples.info', { bars: barsTxt(p), notes: fmt(p.n_notes), id: p.id });
  fill(M, p);
}
let s4in = false;
new IntersectionObserver(es => { for (const e of es) s4in = e.isIntersecting; }, { threshold: 0.05 }).observe(s4);
document.addEventListener('keydown', e => { if (!s4in || e.target.closest('input,select,textarea')) return; if (e.key === 'ArrowRight') { e.preventDefault(); openSample(cur + 1); } else if (e.key === 'ArrowLeft') { e.preventDefault(); openSample(cur - 1); } });

// ---------- 5. where it stands: phase one, v2, Experiment C (studio stages.py, site/stages.json: one text for every page)
const G = D.stages, where = G ? h('section', { class: 'sec where', id: 'where', 'aria-label': T('experiment.where.aria') }, h('div', { class: 'row' },
  h('div', { class: 'l' }, h('div', { class: 'sec-head' }, h('span', { class: 'k' }, G.kicker), h('h2', null, G.title), G.lede_html ? h('p', { html: G.lede_html }) : null)), h('div')),
  h('div', { class: 'where-b', html: G.html })) : null;
if (where) for (const a of where.querySelectorAll('a[data-page]')) { a._rel = a.getAttribute('href'); linkEls.push(a); setHref(a); }  // the story, beside the showcase

// ---------- 6. three ways on
const firstS = S[0], ways = h('nav', { class: 'ways', 'aria-label': T('experiment.ways.aria') },
  link(D.links.showcase, {}, h('span', { class: 'k' }, T('experiment.ways.showcase.kicker')), h('h3', null, T('experiment.ways.showcase.title')), h('p', null, T('experiment.ways.showcase.body'))),
  link(firstS && solace ? D.links.compare.replace('{a}', encodeURIComponent(firstS.id)).replace('{b}', encodeURIComponent(solace.id)) : D.links.showcase, {}, h('span', { class: 'k' }, T('experiment.ways.compare.kicker')), h('h3', null, T('experiment.ways.compare.title')), h('p', null, T('experiment.ways.compare.body'))),
  D.links.story ? link(D.links.story, {}, h('span', { class: 'k' }, T('experiment.ways.story.kicker')), h('h3', null, T('experiment.ways.story.title')), h('p', null, T('experiment.ways.story.body'))) : null);
const foot = h('footer', { class: 'foot mono' },
  h('div', null, h('b', null, T('experiment.foot.sources_head')), T('experiment.foot.sources', { n: fmt(C.n), open: fmt(C.open), restricted: fmt(C.restricted), roll: solace ? `${solace.title}, ${solace.source}, ${solace.license}` : '—' })),
  h('div', null, h('b', null, T('experiment.foot.made_head')), T('experiment.foot.made')),
  h('div', null, h('b', null, T('experiment.foot.cutoff_head')), T('experiment.foot.cutoff')));

const wake = h('div', { class: 'wake' }, wakeCv, s2, s3);
app.replaceChildren(h('a', { class: 'skip', href: '#wrote' }, T('experiment.skip')), bar, s1, h('div', { class: 'spine' }, wake, s4), sbs, where, ways, foot);
// "What it has written so far": the samples' column (picker, roll, caption, labels) runs past the text column, which
// left 180-300 px of empty page under the licence note before "One time axis" (design's Q-GAP on 955eff3, 1024-1440,
// EN and ES). The side-by-side section rises by that overhang, so its heading follows the licence note at the
// section's usual distance; its score columns stay 40 px under the samples' last line. Side by side only (a phone
// stacks the columns); measured again on every resize, on a new sample's labels and once the fonts are in.
const s4L = s4.querySelector('.row > .l'), s4R = s4.querySelector('.row > .r'), sbsCols = sbs.querySelector('.cols');
const inkBottom = el => Math.max(-Infinity, ...[...el.children].filter(e => e.getClientRects().length).map(e => e.getBoundingClientRect().bottom));
function liftSbs() {
  sbs.style.marginTop = '';
  const l = s4L.getBoundingClientRect(), r = s4R.getBoundingClientRect();
  if (Math.abs(l.top - r.top) > 2 || r.left < l.right - 1) return;  // stacked: nothing beside the text column
  const lb = inkBottom(s4L), rb = inkBottom(s4R), over = rb - lb;
  if (!(over > 0)) return;
  const lift = Math.min(over, sbsCols.getBoundingClientRect().top - rb - 40);
  if (lift > 0) sbs.style.marginTop = `-${Math.round(lift)}px`;
}
{ const ro = new ResizeObserver(() => liftSbs()); ro.observe(s4L); ro.observe(s4R); ro.observe(sbs.querySelector('.row')); }
if (document.fonts) document.fonts.ready.then(liftSbs);
new ResizeObserver(() => { fitBoxes(); punch(); tick(); drawWake(); }).observe(document.body);
// E6 (design QA 2026-11-25: a roll blank twice in 26 loads, with five browsers on one GPU): under GPU memory pressure
// Chrome drops a 2D canvas's backing store and later restores it blank ("contextlost" / "contextrestored", fired on the
// canvas, not bubbling). Every canvas here is redrawn from its data then, and when the tab is shown again.
const redrawAll = () => { drawStars(); punch(); tick(); drawWake(); };
document.addEventListener('contextrestored', redrawAll, true);
document.addEventListener('visibilitychange', () => { if (!document.hidden) redrawAll(); });
if (document.fonts) document.fonts.ready.then(redrawAll);  // the rolls' labels and the layout settle once the fonts are in
// the pieces' scores and notes (about 0.2-1 MB each) load when "What the model wrote" comes near the screen, or at once
// when asked for (page weight, director 2026-11-27: loaded at idle, the real piece's score took the page's first load to
// 593 of its 600 KB budget)
const prefill = () => { if (solace && !L.p) setReal(solace); if (!M.p) openSample(0); };
if (location.hash === '#wrote') { if (solace) setReal(solace); openSample(0); requestAnimationFrame(() => document.getElementById('wrote').scrollIntoView()); }
else if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver(xs => { if (xs.some(x => x.isIntersecting)) { io.disconnect(); prefill(); } }, { rootMargin: '1200px' });
  io.observe(s4);
} else (window.requestIdleCallback || (f => setTimeout(f, 1200)))(prefill, { timeout: 4000 });
window.__exDebug = { openSample, setReal, redrawAll, get now() { return now; }, get cur() { return cur; }, get loaded() { return !!M.pl && M.p === S[cur]; } };
})();

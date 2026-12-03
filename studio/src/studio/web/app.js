/* musictheory studio: one offline page that shows a gallery, a piece (engraved score + synced audio + piano roll)
   or a side-by-side comparison. No dependencies; data lives in <script> tags written by `studio` (Python).
   Index:  #studio-index (JSON).  Piece:  #piece-<n> (base64 gzip JSON).  Audio: #audio-<n>-<k> (base64). */
(() => {
'use strict';

// ---------------------------------------------------------------- tiny helpers
const $ = (s, r = document) => r.querySelector(s);
const SVGNS = 'http://www.w3.org/2000/svg';
// the page's words, by key, in the page's language (web/i18n.js; the English is i18n/en/app.json)
const T = (k, v) => MT_I18N.t(k, v);
// a text with live elements in it: each {name} left in the text by T() becomes els[name] (so a translation can move it)
// a number written the page's way with d decimals: toFixed(d) (English unchanged, digit for digit) with the page
// language's decimal mark (MT_I18N.num: "0.25" in English, "0,25" in Spanish); no grouping (years stay "1909")
const decMark = () => MT_I18N.num(1.5).replace(/\d/g, '') || '.';
const locDot = s => String(s).replace('.', decMark());
const fixedDec = (x, d) => locDot(Number(x).toFixed(d));
const tEls = (text, els) => String(text).split(/(\{\w+\})/).map(s => { const m = /^\{(\w+)\}$/.exec(s); return m && els[m[1]] ? els[m[1]] : s; }).filter(s => s !== '');
function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  if (attrs) for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === 'class') e.className = v;
    else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) e.append(k.nodeType ? k : document.createTextNode(String(k)));
  return e;
}
const fmt = ms => { if (!isFinite(ms) || ms < 0) ms = 0; const s = Math.floor(ms / 1000); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
function bisect(arr, x) { let lo = 0, hi = arr.length; while (lo < hi) { const m = (lo + hi) >> 1; if (arr[m] <= x) lo = m + 1; else hi = m; } return lo; }
function b64bytes(s) { const bin = atob(s.replace(/\s+/g, '')); const u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return u; }
async function gunzipJSON(b64) {
  const stream = new Blob([b64bytes(b64)]).stream().pipeThrough(new DecompressionStream('gzip'));
  return JSON.parse(await new Response(stream).text());
}
const ICON = {
  play: '<svg class="play" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5z"/></svg>',
  pause: '<svg class="pause" viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="4" width="4.2" height="16" rx="1.2"/><rect x="13.8" y="4" width="4.2" height="16" rx="1.2"/></svg>',
  sun: '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6"/></svg>',
  moon: '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5a8.5 8.5 0 1 0 10.7 10.7z"/></svg>',
  left: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6"/></svg>',
  right: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18l6-6-6-6"/></svg>',
  cmp: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="3" y="4" width="7.5" height="16" rx="1.5"/><rect x="13.5" y="4" width="7.5" height="16" rx="1.5"/></svg>',
  brand: '<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 9.5h26M3 13.5h26M3 17.5h26M3 21.5h26" opacity=".35"/><ellipse cx="12.4" cy="21.6" rx="4.2" ry="3" transform="rotate(-22 12.4 21.6)" fill="currentColor" stroke="none"/><path d="M16.2 20.4V5.2c3.2 1.6 6.6 3.4 7.4 7.2" stroke-width="2" stroke-linecap="round"/></svg>',
};

// ---------------------------------------------------------------- data
const INDEX = JSON.parse($('#studio-index').textContent);
const SITE = INDEX.site || {};
const PIECES = INDEX.pieces;
const BY_ID = new Map(PIECES.map((p, i) => [p.id, Object.assign(p, { _n: i })]));
const pieceCache = new Map();
// the app script sits before the data blobs, so wait for the parser to reach them
const domReady = new Promise(r => document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', () => r(), { once: true }) : r());
// light pages: each piece's payload is a small script, pieces/<n>.js, that calls __studioPiece(n, base64)
const pendingPieces = new Map();
window.__studioPiece = (n, b64) => { const f = pendingPieces.get(n); if (f) { pendingPieces.delete(n); f(b64); } };
function loadPieceScript(e) {
  return new Promise((resolve, reject) => {
    pendingPieces.set(e._n, resolve);
    const s = document.createElement('script'); s.src = e.src; s.async = true;
    s.onerror = () => reject(new Error(`could not load ${e.src}`));
    document.head.append(s);
  });
}
// page weight (director 2026-11-27: the story's first load was 0.96 MB gzipped, 0.71 of it thumbnail drawings): a light
// page keeps each card's drawings (incipit, incipit_alt) in thumbs/<n>.js, a small script that calls
// __studioThumb(n, base64), loaded when the card comes within THUMB_AHEAD px of the screen, with every waiting thumbnail
// of the same scrolling row. A single-file page carries them in its index, as before.
const THUMB_AHEAD = 1500;
const hasInc = p => !!(p && (p.incipit || p.thumb));
const pendingThumbs = new Map(), thumbLoads = new Map();
window.__studioThumb = (n, b64) => { const f = pendingThumbs.get(n); if (f) { pendingThumbs.delete(n); f(b64); } };
function loadThumb(e) {
  if (e.incipit || !e.thumb) return Promise.resolve(e);
  if (!thumbLoads.has(e._n)) thumbLoads.set(e._n, new Promise((resolve, reject) => {
    pendingThumbs.set(e._n, resolve);
    const s = document.createElement('script'); s.src = e.thumb; s.async = true;
    s.onerror = () => { thumbLoads.delete(e._n); reject(new Error(`could not load ${e.thumb}`)); };
    document.head.append(s);
  }).then(gunzipJSON).then(d => {
    e.incipit = d.incipit; e.incipit_alt = d.incipit_alt || []; delete e._vers;
    const w = e._thumbWait || []; e._thumbWait = []; for (const f of w) f();
    return e;
  }));
  return thumbLoads.get(e._n);
}
const scrollRow = el => { for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if (o === 'auto' || o === 'scroll') return a; } return null; };
const thumbIO = 'IntersectionObserver' in window ? new IntersectionObserver(xs => {
  for (const x of xs) {
    if (!x.isIntersecting) continue;
    const row = scrollRow(x.target), boxes = row ? [...row.querySelectorAll('[data-thumb-wait]')] : [];
    for (const b of [x.target, ...boxes]) { thumbIO.unobserve(b); if (b._wake) b._wake(); }
  }
}, { rootMargin: `${THUMB_AHEAD}px` }) : null;
// for checks and screenshots: every thumbnail of the page loaded (and drawn where its panel is on the page)
window.__studioThumbsAll = () => Promise.all(PIECES.filter(p => p.thumb && !p.incipit).map(loadThumb));
window.__studioIndex = INDEX;
function getPiece(id) {
  if (!pieceCache.has(id)) {
    const e = BY_ID.get(id);
    const b64 = e.src ? loadPieceScript(e) : domReady.then(() => $(`#piece-${e._n}`).textContent);
    pieceCache.set(id, b64.then(gunzipJSON).then(d => prepPiece(e, d)));
  }
  return pieceCache.get(id);
}
function prepPiece(entry, d) {
  const n = d.notes.length;
  const on = new Float64Array(n), off = new Float64Array(n), pitch = new Uint8Array(n), staff = new Uint8Array(n);
  let maxDur = 0, pmin = 127, pmax = 0;
  d.notes.forEach((r, i) => { on[i] = r[1]; off[i] = r[2]; pitch[i] = r[3]; staff[i] = r[4]; maxDur = Math.max(maxDur, r[2] - r[1]); pmin = Math.min(pmin, r[3]); pmax = Math.max(pmax, r[3]); });
  const staffIdx = new Map(entry.staves.map((s, i) => [s.n, i]));
  let promptEnd = -1;
  const nb = promptBars(entry);
  if (nb) {
    const seen = [];
    for (const m of d.measures) { if (!seen.includes(m[0])) { seen.push(m[0]); if (seen.length === nb + 1) { promptEnd = m[2]; break; } } }
    if (promptEnd < 0 && seen.length) promptEnd = Infinity;
  }
  return Object.assign({}, entry, d, { ids: d.notes.map(r => r[0]), on, off, pitch, staff, maxDur, pmin, pmax, staffIdx, promptEnd,
    mOn: Float64Array.from(d.measures.map(m => m[2])) });
}
const audioCache = new Map();
function audioURL(entry, k) {
  const key = `${entry._n}-${k}`;
  if (entry.audio[k].src) return entry.audio[k].src;   // light page: a file next to the page, streamed
  if (!audioCache.has(key)) {
    const a = entry.audio[k];
    const tag = $(`#audio-${key}`);
    audioCache.set(key, URL.createObjectURL(new Blob([b64bytes(tag.textContent)], { type: a.mime })));
  }
  return audioCache.get(key);
}
function activeAt(p, t) {
  const lo = bisect(p.on, t - p.maxDur), hi = bisect(p.on, t);
  const out = [];
  for (let i = lo; i < hi; i++) if (p.off[i] > t) out.push(i);
  return out;
}
function measureAt(p, t) { return Math.max(0, bisect(p.mOn, t) - 1); }

// ---------------------------------------------------------------- theme + colors
const root = document.documentElement;
let themeVersion = 0;
// the site's one theme switch (design spec 2026-11-30, web/theme/): head.html sets the theme before the first paint,
// mt-theme.js (MTTheme) stores the choice under 'mt-theme', the one key for the whole site, and fires 'mt-theme' on
// document; the canvases redraw from themeVersion and the colour cache
function setTheme(t) { if (window.MTTheme) MTTheme.set(t); else { root.dataset.theme = t; themeVersion++; colorCache = null; } }
document.addEventListener('mt-theme', () => { themeVersion++; colorCache = null; });
// the kit's button (web/theme/button.<lang>.html, carried in the page as <template id="mt-theme-btn">), its pressed
// state from the theme now; MTTheme keeps it in step after that
function themeButton() {
  const tp = document.getElementById('mt-theme-btn'); if (!tp) return null;
  const b = tp.content.firstElementChild.cloneNode(true); b.setAttribute('aria-pressed', String(root.dataset.theme === 'dark'));
  return b;
}
let colorCache = null;
function colors() {
  if (!colorCache) {
    const cs = getComputedStyle(root), v = k => cs.getPropertyValue(k).trim();
    colorCache = { staff: [1, 2, 3, 4, 5, 6, 7, 8].map(i => v(`--s${i}`)), ink: v('--ink'), muted: v('--muted'), line: v('--line'), line2: v('--line-2'),
      rollBg: v('--roll-bg'), row: v('--roll-row'), c: v('--roll-c'), bar: v('--roll-bar'), keyW: v('--key-w'), keyB: v('--key-b'), keyLine: v('--key-line'),
      hl: v('--hl'), accent: v('--accent'), mark: v('--mark'), raise: v('--raise'), tint: v('--tint') };
  }
  return colorCache;
}
const staffColor = (p, s) => colors().staff[(p.staffIdx.get(s) ?? 0) % 8];
const staffVar = i => `var(--s${(i % 8) + 1})`;

// ---------------------------------------------------------------- frame loop
const tickers = new Set();
(function loop() { for (const f of tickers) { try { f(); } catch (e) { console.error(e); } } requestAnimationFrame(loop); })();

// ---------------------------------------------------------------- player
const players = new Set();
let mainPlayer = null;
class Player {
  constructor(entry) {
    this.entry = entry; this.k = 0; this.rate = 1;
    const a = this.audio = new Audio(); a.preload = 'auto'; a.preservesPitch = true;
    this.ct = 0; this.stamp = performance.now(); this.subs = new Set();
    a.addEventListener('play', () => { for (const p of players) if (p !== this) p.pause(); this.emit(); });
    a.addEventListener('pause', () => this.emit());
    a.addEventListener('ended', () => this.emit());
    a.addEventListener('seeked', () => this.emit());
    this.ready = this.load(0);
    players.add(this);
  }
  async load(k) {
    const was = this.playing, t = this.audio.currentTime || 0;
    await domReady;
    this.k = k; this.audio.src = audioURL(this.entry, k);
    await new Promise(r => { this.audio.addEventListener('loadedmetadata', r, { once: true }); this.audio.addEventListener('error', r, { once: true }); this.audio.load(); });
    this.audio.playbackRate = this.rate; this.audio.currentTime = t;
    if (was) this.play();
  }
  get playing() { return !this.audio.paused && !this.audio.ended; }
  get t() {
    const a = this.audio, ct = a.currentTime;
    if (!this.playing) { this.ct = ct; return ct * 1000; }
    const now = performance.now();
    if (ct !== this.ct) { this.ct = ct; this.stamp = now; }
    return (ct + (now - this.stamp) / 1000 * a.playbackRate) * 1000;
  }
  // the recording's length: the score's note timeline, or the audio file when it runs longer (a short sample's
  // synth tail: design SM5 on 1badd15, '0:03 / 0:02' with the playhead pinned at the strip's end)
  get dur() { const a = this.audio.duration; return Math.max(this.entry.duration || 0, Number.isFinite(a) ? a * 1000 : 0); }
  // through the page's sound bus (sound.js): a 0.5 s fade in on every start, 0.15 s out, the volume and mute, one at a time
  async play() { await this.ready; mainPlayer = this; if (this.audio.ended || this.audio.currentTime * 1000 >= this.dur) this.audio.currentTime = 0; return window.MTSound.play(this.audio).catch(() => {}); }
  pause() { window.MTSound.pause(this.audio); }
  toggle() { this.playing ? this.pause() : this.play(); }
  seek(ms) { this.audio.currentTime = clamp(ms, 0, this.dur) / 1000; this.ct = this.audio.currentTime; this.stamp = performance.now(); window.MTSound.jumped(this.audio); this.emit(); }
  setRate(r) { this.rate = r; this.audio.playbackRate = r; this.emit(); }
  on(f) { this.subs.add(f); return () => this.subs.delete(f); }
  emit() { for (const f of this.subs) f(this); }
  destroy() { this.pause(); this.subs.clear(); players.delete(this); this.audio.removeAttribute('src'); }
}

// ---------------------------------------------------------------- score sync
// ST6 (design's ruling, 6430372): on a narrow screen the score keeps the desktop staff size (lines STAFF_FLOOR px apart
// or more) in a frame that scrolls sideways only; a vertical swipe scrolls the page (touch-action pan-x pan-y), the
// frame has no vertical scroll of its own (every staff at full height). A fade with "more" marks each side with more
// score past it; the frame takes focus and its arrow keys scroll it. While playing, the current bar stays in the frame
// with a bar of lead room (and its system on the screen); a paused reader's scroll is never moved; play resumes the
// follow. The sticky clef and staff-label column is an open minor.
const STAFF_FLOOR = 4;
function staffGap(svg) {  // CSS px between the first staff's lines, as drawn now
  const st = svg.querySelector('g.staff'); if (!st) return null;
  const ys = [...st.querySelectorAll(':scope > path')].map(q => q.getBoundingClientRect()).filter(r => r.width > 20).map(r => (r.top + r.bottom) / 2).sort((a, b) => a - b);
  return ys.length >= 5 ? (ys[4] - ys[0]) / 4 : null;
}
class ScoreSync {
  constructor(box, p) {
    this.box = box; this.p = p; this.follow = true; this.userUntil = 0; this.wide = false; this.phone = false; this.isPlaying = () => false;
    box.innerHTML = p.svg;
    this.svg = box.querySelector('svg');
    const host = box.parentElement;
    this.cueL = h('div', { class: 'more-cue l', 'aria-hidden': 'true', hidden: true }, h('span', null, T('app.score.more_left')));
    this.cueR = h('div', { class: 'more-cue r', 'aria-hidden': 'true', hidden: true }, h('span', null, T('app.score.more_right')));
    if (host) host.append(this.cueL, this.cueR);
    const hands = () => { this.userUntil = performance.now() + 2600; this.toLeft = null; };
    box.addEventListener('pointerdown', hands, { passive: true });
    box.addEventListener('scroll', () => this.cue(), { passive: true });
    box.addEventListener('keydown', ev => {
      if (!this.wide || (ev.key !== 'ArrowLeft' && ev.key !== 'ArrowRight') || ev.metaKey || ev.ctrlKey || ev.altKey) return;
      ev.preventDefault(); ev.stopPropagation(); hands();  // the frame's arrows scroll it (the page's arrows seek)
      box.scrollBy({ left: (ev.key === 'ArrowRight' ? 1 : -1) * box.clientWidth * 0.8, behavior: reduceMotion ? 'auto' : 'smooth' });
    });
    const away = () => { if (this.phone && box.isConnected) hands(); };  // a reader scrolling the page while it plays
    window.addEventListener('wheel', away, { passive: true }); window.addEventListener('touchmove', away, { passive: true });
    new ResizeObserver(() => this.fit()).observe(box);
    this.els = new Map();
    for (const g of box.querySelectorAll('g.note[data-id]')) this.els.set(g.dataset.id, g);
    this.lit = new Set(); this.mIdx = -1; this.sys = null;
    this.band = document.createElementNS(SVGNS, 'rect'); this.band.setAttribute('class', 'mband'); this.band.setAttribute('rx', 60);
    const stop = () => { this.userUntil = performance.now() + 2600; this.toLeft = null; };
    box.addEventListener('wheel', stop, { passive: true }); box.addEventListener('touchmove', stop, { passive: true });
    this.idToIdx = new Map(); p.ids.forEach((id, i) => { if (!this.idToIdx.has(id)) this.idToIdx.set(id, []); this.idToIdx.get(id).push(i); });
    this.measEls = new Map();
    for (const g of box.querySelectorAll('g.measure[data-id]')) this.measEls.set(g.dataset.id, g);
    const nb = promptBars(p);   // the corpus prompt a sample started from: drawn quieter, labelled
    if (nb) {
      const ms = [...box.querySelectorAll('g.measure')];
      ms.slice(0, nb).forEach(g => g.classList.add('prompt-m'));
      const label = (g, text, cls) => {   // a small caption above a measure, in the score's own units
        if (!g) return;
        // anchor to the first staff's five lines (a staff's bbox grows with high notes), so both captions sit level
        const st = g.querySelector('g.staff'), bb = g.getBBox();
        const lines = st ? [...st.querySelectorAll(':scope > path')].map(x => x.getBBox()) : [];
        const top = lines.length ? Math.min(...lines.map(b => b.y)) : bb.y, hgt = lines.length ? Math.max(...lines.map(b => b.y + b.height)) - top : bb.height / 3;
        const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        t.setAttribute('x', bb.x); t.setAttribute('y', top - hgt * 0.75);
        t.setAttribute('font-size', hgt * 0.5); t.setAttribute('class', 'pm-label ' + cls); t.textContent = text;
        // a measure near the end of a system: keep the caption inside the staff's right end, not clipped by the page
        // (the system's box is read before the caption joins it)
        const sys = g.closest('g.system'), end = sys ? sys.getBBox() : null;
        g.appendChild(t);
        if (end && bb.x + t.getBBox().width > end.x + end.width) {
          t.setAttribute('x', end.x + end.width); t.setAttribute('text-anchor', 'end');
        }
        return t;
      };
      // design SM4 (1badd15 gate): high notes' stems and ledger lines ran through a caption. Each caption is lifted
      // above the notation under its width (its system's notes, stems, ledgers, beams, accidentals, slurs and ties),
      // with a gap of a third of its size; both are then set to the higher of the two, so they stay level.
      const INK = 'g.note, g.stem, g.ledgerLines, g.beam, g.accid, g.artic, g.slur, g.tie, g.tuplet, g.chord, g.rest';
      const clear = t => {
        if (!t) return null;
        const tb = t.getBBox(), sys = t.closest('g.system'), gap = +t.getAttribute('font-size') / 3;
        let top = tb.y;
        for (const e of sys ? sys.querySelectorAll(INK) : []) {
          const b = e.getBBox(); if (!b.width && !b.height) continue;
          if (b.x < tb.x + tb.width && b.x + b.width > tb.x && b.y < top + tb.height + gap) top = Math.min(top, b.y - gap - tb.height);
        }
        return +t.getAttribute('y') - (tb.y - top);
      };
      // ST13 (design's gate on 76155a5): the prompt's bars by their printed numbers, as the captions number them (a pickup is bar 0)
      const prr = promptRange(p.render ? p : ((typeof BY_ID !== 'undefined' && BY_ID.get(p.id)) || p));
      const caps = [label(ms[0], T('app.score.prompt_caption', { range: rangeTxt(prr).toLowerCase() }), 'pm-prompt'), label(ms[nb], T('app.score.model_caption'), 'pm-model')];
      if (caps[0] && prr.startsWith('0-')) { const tt = document.createElementNS(SVGNS, 'title'); tt.textContent = PICKUP_HINT; caps[0].append(tt); }
      const ys = caps.map(clear);
      const same = caps[0] && caps[1] && caps[0].closest('g.system') === caps[1].closest('g.system');
      caps.forEach((t, k) => { if (t) t.setAttribute('y', same ? Math.min(ys[0], ys[1]) : ys[k]); });  // level on one system
      this.captions = caps.filter(Boolean);
    }
  }
  onClick(seek, now) {
    this.box.addEventListener('click', ev => {  // every page of the engraving (a long piece is drawn as several)
      const g = ev.target.closest('g.note');
      if (!g) return;
      const occ = this.idToIdx.get(g.dataset.id);
      if (!occ) return;
      const t = now ? now() : 0;
      let best = occ[0];
      for (const i of occ) if (Math.abs(this.p.on[i] - t) < Math.abs(this.p.on[best] - t)) best = i;
      seek(this.p.on[best]);
    });
  }
  update(t, act) {
    const want = new Set(act.map(i => this.p.ids[i]));
    for (const id of this.lit) if (!want.has(id)) { const e = this.els.get(id); if (e) e.classList.remove('on'); }
    for (const id of want) if (!this.lit.has(id)) { const e = this.els.get(id); if (e) e.classList.add('on'); }
    this.lit = want;
    const mi = measureAt(this.p, t);
    if (mi !== this.mIdx) { this.mIdx = mi; this.placeBand(this.measEls.get(this.p.measures[mi]?.[0])); }
    if (this.wide) this.keepLit();
  }
  following() { return this.follow && this.isPlaying() && performance.now() > this.userUntil; }
  scrollX(left) {  // ST6: one sideways target at a time (a smooth scroll is still on its way when the next note sounds)
    this.toLeft = Math.max(0, Math.min(left, this.box.scrollWidth - this.box.clientWidth));
    this.box.scrollTo({ left: this.toLeft, behavior: reduceMotion ? 'auto' : 'smooth' });
  }
  keepLit() {  // ST6: the sounding notes inside the frame too (a bar can be wider than a phone's frame), a third in
    if (!this.lit.size || !this.following()) return;
    const br = this.box.getBoundingClientRect(), shift = (this.toLeft ?? this.box.scrollLeft) - this.box.scrollLeft;
    let l = Infinity, r = -Infinity;
    for (const id of this.lit) { const e = this.els.get(id), q = e && e.getBoundingClientRect(); if (q && q.width) { l = Math.min(l, q.left - shift); r = Math.max(r, q.right - shift); } }
    if (l === Infinity) return;
    if (l < br.left + 8 || r > br.right - Math.min(80, br.width * .25)) this.scrollX(this.box.scrollLeft + shift + l - br.left - br.width * .3);
  }
  placeBand(m) {
    if (!m) return;
    if (this.band.parentNode) this.band.remove();
    let bb; try { bb = m.getBBox(); } catch (e) { return; }
    const staffs = m.querySelectorAll(':scope > g.staff');
    let y0 = bb.y, y1 = bb.y + bb.height;
    if (staffs.length) { // staff area only, so slurs and text above do not stretch the band
      try { const a = staffs[0].getBBox(), b = staffs[staffs.length - 1].getBBox(); y0 = Math.min(a.y, y0 + 0) ; y0 = a.y; y1 = b.y + b.height; } catch (e) {}
    }
    const pad = 120;
    this.band.setAttribute('x', bb.x - 40); this.band.setAttribute('width', bb.width + 80);
    this.band.setAttribute('y', y0 - pad); this.band.setAttribute('height', y1 - y0 + 2 * pad);
    m.insertBefore(this.band, m.firstChild);
    if (this.phone) {  // ST6: only while playing; the bar in the frame with a bar of lead room, its system on the screen
      if (!this.following()) return;
      const br = this.box.getBoundingClientRect(), mr = m.getBoundingClientRect(), smooth = reduceMotion ? 'auto' : 'smooth';
      if (this.wide && mr.left < br.left + 8 || mr.right + Math.max(mr.width, 40) > br.right) this.scrollX(this.box.scrollLeft + mr.left - br.left - 16);
      const sys = m.closest('g.system') || m;
      if (sys !== this.sys) {
        this.sys = sys; const sr = sys.getBoundingClientRect(), bottom = innerHeight - 96;
        if (sr.top < 72 || sr.top > bottom - Math.min(sr.height, bottom - 72)) window.scrollBy({ top: sr.top - 88, behavior: smooth });
      }
      return;
    }
    if (this.follow && performance.now() > this.userUntil) {
      const sys = m.closest('g.system') || m;
      if (sys !== this.sys) {
        this.sys = sys;
        const br = this.box.getBoundingClientRect(), sr = sys.getBoundingClientRect();
        if (sr.top < br.top + 8 || sr.bottom > br.bottom - 24 || sr.top > br.top + br.height * .45) {
          this.box.scrollTo({ top: this.box.scrollTop + sr.top - br.top - Math.min(60, br.height * .08), behavior: 'smooth' });
        }
      }
    }
  }
  reset() { this.mIdx = -1; this.sys = null; this.toLeft = null; }
  attach(player) {  // the follow runs while this player plays, and starts again when it starts
    this.isPlaying = () => player.playing; let was = false;
    player.on(() => { const now = player.playing; if (now && !was) { this.userUntil = 0; this.reset(); } was = now; });
  }
  fit() {  // ST6: the desktop staff size, in a sideways frame where the box is too narrow for it
    const box = this.box, svg = this.svg; if (!svg || !box.clientWidth) return;
    const at = box.scrollWidth > box.clientWidth ? box.scrollLeft / (box.scrollWidth - box.clientWidth) : 0;
    // a long piece is engraved as several pages, one <svg> each, at one scale: each is fitted and cut like the first
    const pages = [...box.querySelectorAll(':scope > svg')];
    for (const s of pages) { s.style.width = ''; s.style.maxWidth = ''; this.crop(s, false); }
    const w = box.clientWidth, cw = svg.getBoundingClientRect().width || w, g = staffGap(svg);  // cw: the frame's content width
    let need = g && g < STAFF_FLOOR ? Math.ceil(w * STAFF_FLOOR / g) + 1 : 0, widest = need;
    // ST6-B (design's gate on 4ab387e): at the floor (a phone), the frame is never capped in height, even where the cut
    // page fits sideways: every staff at full height, no scroll of its own; the follow keeps the system on the screen
    this.phone = need > cw + 1;
    box.classList.toggle('phone', this.phone);
    if (this.phone) {  // ST6-A: each page only as wide as its drawn music (a short piece's page is mostly blank paper)
      const ks = pages.map(s => this.crop(s, true)), K = Math.max(...ks);
      const fits = Math.ceil(need * K) > cw && g / K >= STAFF_FLOOR;  // the widest cut page fits the frame at the floor: no frame
      const full = fits ? cw / K : need;
      widest = 0;
      pages.forEach((s, i) => { const px = fits ? Math.floor(full * ks[i]) : Math.ceil(full * ks[i]); s.style.width = `${px}px`; s.style.maxWidth = 'none'; widest = Math.max(widest, px); });
    }
    this.wide = widest > cw + 1;
    box.classList.toggle('wide', this.wide);
    if (this.wide) { box.tabIndex = 0; box.setAttribute('role', 'region'); box.setAttribute('aria-label', T('app.score.frame_aria')); box.scrollLeft = at * (box.scrollWidth - box.clientWidth); }
    else { box.removeAttribute('tabindex'); box.removeAttribute('role'); box.removeAttribute('aria-label'); }
    this.capFit(); this.cue();
  }
  crop(svg, on) {  // ST6-A (design's gate on 96213f9): a page cut at its music's right end, the left margin mirrored; returns the part of the width kept
    const inner = svg.querySelector(':scope > svg');
    if (svg._vb0 === undefined) svg._vb0 = svg.getAttribute('viewBox');
    const vb = (svg._vb0 || '').split(/[\s,]+/).map(Number);
    if (vb.length !== 4 || !inner) return 1;
    svg.setAttribute('viewBox', svg._vb0);
    if (!on) return 1;
    const sr = svg.getBoundingClientRect(); if (!sr.width) return 1;
    let l = Infinity, r = -Infinity, bot = -Infinity;
    for (const s of svg.querySelectorAll('g.system')) {  // a system ends with its last measure (its barline)
      for (const e of s.querySelectorAll(':scope > g.measure > :not(.mband)')) { const q = e.getBoundingClientRect(); if (q.width || q.height) bot = Math.max(bot, q.bottom); }
      const ms = s.querySelectorAll('g.measure'), last = ms[ms.length - 1];
      for (const e of last ? last.children : []) {
        if (e.classList.contains('mband')) continue;
        const q = e.getBoundingClientRect(); if (q.width || q.height) r = Math.max(r, q.right);
      }
      const f = ms[0] && ms[0].querySelector(':scope > g.staff'), q = (f || s).getBoundingClientRect(); l = Math.min(l, q.left);
    }
    if (r === -Infinity || l === Infinity) return 1;
    let k = (r - sr.left + Math.max(0, l - sr.left)) / sr.width;
    if (!(k > 0) || (1 - k) * sr.width < 2) k = 1;  // in pixels, not a share: a tall page's few percent is hundreds of px
    // design's gate on bf606af: under the last staff, half the left margin of paper, not the page's whole bottom margin
    const kh = bot > -Infinity ? Math.min(1, (bot - sr.top + Math.max(0, l - sr.left) / 2) / sr.height) : 1;
    const cutH = (1 - kh) * sr.height >= 2;
    if (k === 1 && !cutH) return 1;
    inner.setAttribute('width', vb[2]); inner.setAttribute('height', vb[3]);  // the music's own scale, in the page's units
    svg.setAttribute('viewBox', `${vb[0]} ${vb[1]} ${vb[2] * k} ${vb[3] * (cutH ? kh : 1)}`);
    return k;
  }
  capFit() {  // design's gate on 96213f9: in a sideways frame at rest, the model's caption is not cut at the frame's right edge
    const t = (this.captions || []).find(c => c.classList.contains('pm-model')); if (!t) return;
    if (!this.capFull) this.capFull = t.textContent;
    t.textContent = this.capFull;
    if (!this.wide) return;
    const b = this.box, edge = b.getBoundingClientRect().left + b.clientWidth - b.scrollLeft, q = t.getBoundingClientRect();  // the frame's right edge at scrollLeft 0
    if (q.left < edge && q.right > edge - 2) t.textContent = T('app.score.model_caption_short');
  }
  capCut() {  // a caption that would straddle the frame's edge waits, faded out, until the frame scrolls it fully in or out
    if (!this.captions) return;
    const b = this.box, br = b.getBoundingClientRect(), r = br.left + b.clientWidth;
    for (const t of this.captions) {
      const q = t.getBoundingClientRect();
      t.classList.toggle('cut', this.wide && q.width > 0 && ((q.left < r && q.right > r + 1) || (q.left < br.left - 1 && q.right > br.left)));
    }
  }
  cue() {
    this.capCut();
    const b = this.box, more = this.wide ? b.scrollWidth - b.clientWidth : 0;
    this.cueL.hidden = !(more > 4 && b.scrollLeft > 4); this.cueR.hidden = !(more > 4 && b.scrollLeft < more - 4);
  }
}

// ---------------------------------------------------------------- piano roll
const BLACK = new Set([1, 3, 6, 8, 10]);
class Roll {
  constructor(canvas, p, opts = {}) {
    this.c = canvas; this.p = p; this.kb = opts.compact ? 34 : 46; this.pxPerMs = opts.compact ? 0.085 : 0.11; this.head = 0.28;
    this.lo = Math.max(0, p.pmin - 3); this.hi = Math.min(127, p.pmax + 3);
    this.dirty = true; this.theme = -1;
    this.ro = new ResizeObserver(() => { this.size(); this.dirty = true; }); this.ro.observe(canvas);
    this.size();
  }
  size() {
    const r = this.c.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    this.w = r.width; this.hgt = r.height; this.c.width = Math.max(1, r.width * dpr); this.c.height = Math.max(1, r.height * dpr);
    this.ctx = this.c.getContext('2d'); this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  timeAtX(x) { return this.t0 + (x - this.kb - (this.w - this.kb) * this.head) / this.pxPerMs; }
  draw(t, act) {
    const { ctx, w, hgt: H, kb, p } = this, C = colors();
    const rows = this.hi - this.lo + 1, rh = (H - 8) / rows, yOf = m => 4 + (this.hi - m) * rh;
    this.t0 = t;
    const x0 = kb + (w - kb) * this.head, xOf = ms => x0 + (ms - t) * this.pxPerMs;
    ctx.clearRect(0, 0, w, H);
    ctx.fillStyle = C.rollBg; ctx.fillRect(0, 0, w, H);
    for (let m = this.lo; m <= this.hi; m++) { // black-key rows + C lines
      if (BLACK.has(m % 12)) { ctx.fillStyle = C.row; ctx.fillRect(kb, yOf(m), w - kb, rh); }
      if (m % 12 === 0) { ctx.fillStyle = C.c; ctx.fillRect(kb, yOf(m) + rh - 0.5, w - kb, 1); }
    }
    // bar lines
    const tA = t - (x0 - kb) / this.pxPerMs, tB = t + (w - x0) / this.pxPerMs;
    ctx.fillStyle = C.bar;
    for (let i = bisect(p.mOn, tA); i < p.mOn.length && p.mOn[i] <= tB; i++) ctx.fillRect(Math.round(xOf(p.mOn[i])), 0, 1, H);
    // notes
    const lo = bisect(p.on, tA - p.maxDur), hi = bisect(p.on, tB);
    const actSet = new Set(act);
    const r = Math.min(3, rh / 2);
    for (let pass = 0; pass < 2; pass++) {
      for (let i = lo; i < hi; i++) {
        if (p.off[i] < tA) continue;
        const isAct = actSet.has(i);
        if ((pass === 1) !== isAct) continue;
        const xa = xOf(p.on[i]), xb = xOf(p.off[i]), y = yOf(p.pitch[i]);
        const col = p.on[i] < p.promptEnd ? C.muted : staffColor(p, p.staff[i]);
        ctx.globalAlpha = isAct ? 1 : (p.off[i] < t ? 0.32 : 0.78);
        ctx.fillStyle = col;
        if (isAct) { ctx.shadowColor = col; ctx.shadowBlur = 12; }
        roundRect(ctx, xa, y + 0.5, Math.max(2, xb - xa - 1.5), Math.max(1.5, rh - 1), r); ctx.fill();
        ctx.shadowBlur = 0;
      }
    }
    ctx.globalAlpha = 1;
    // playhead
    ctx.fillStyle = C.ink; ctx.globalAlpha = .55; ctx.fillRect(Math.round(x0), 0, 1.5, H); ctx.globalAlpha = 1;
    // keyboard
    const actPitch = new Map(); for (const i of act) actPitch.set(p.pitch[i], staffColor(p, p.staff[i]));
    ctx.fillStyle = C.keyW; ctx.fillRect(0, 0, kb, H);
    for (let m = this.lo; m <= this.hi; m++) {
      const y = yOf(m), blk = BLACK.has(m % 12), ac = actPitch.get(m);
      if (blk) { ctx.fillStyle = ac || C.keyB; ctx.fillRect(0, y, kb * .62, rh); }
      else if (ac) { ctx.fillStyle = ac; ctx.fillRect(0, y, kb, rh); }
      if (!blk && (m % 12 === 4 || m % 12 === 11)) { ctx.fillStyle = C.keyLine; ctx.fillRect(0, y - .5, kb, 1); }
      if (m % 12 === 0 && rh > 3) { ctx.fillStyle = ac ? '#fff' : C.muted; ctx.font = `500 ${Math.min(9, Math.max(7, rh))}px Inter, sans-serif`; ctx.textBaseline = 'middle'; ctx.fillText(T('app.roll.c_label', { octave: m / 12 - 1 }), kb * .66, y + rh / 2); }
    }
    ctx.fillStyle = C.line2; ctx.fillRect(kb - 1, 0, 1, H);
    this.dirty = false; this.theme = themeVersion;
  }
  destroy() { this.ro.disconnect(); }
}
function roundRect(ctx, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }

// ---------------------------------------------------------------- falling notes onto a keyboard
// Idea (a keyboard whose keys go down and light while they sound) from showtime (github.com/FavioVazquez/showtime, MIT)
// skills/showtime/library/xray/piano/mechanism.js; drawn here as a waterfall over the piece's own range.
class FallRoll {
  constructor(canvas, p) {
    this.c = canvas; this.p = p; this.secs = 4.2;
    let lo = p.pmin, hi = p.pmax;
    if (hi - lo < 24) { const mid = (lo + hi) >> 1; lo = mid - 12; hi = mid + 12; }
    lo -= 2; hi += 2;
    if (BLACK.has(((lo % 12) + 12) % 12)) lo--;
    if (BLACK.has(hi % 12)) hi++;
    this.lo = Math.max(0, lo); this.hi = Math.min(127, hi);
    this.dirty = true;
    this.ro = new ResizeObserver(() => { this.size(); this.dirty = true; }); this.ro.observe(canvas);
    this.size();
  }
  size() {
    const r = this.c.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    this.w = r.width; this.hgt = r.height; this.c.width = Math.max(1, r.width * dpr); this.c.height = Math.max(1, r.height * dpr);
    this.ctx = this.c.getContext('2d'); this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    let whites = 0; for (let m = this.lo; m <= this.hi; m++) if (!BLACK.has(m % 12)) whites++;
    const ww = this.w / whites, bw = ww * 0.6;
    this.kx = new Map(); let wi = 0;
    for (let m = this.lo; m <= this.hi; m++) {
      if (BLACK.has(m % 12)) this.kx.set(m, [wi * ww - bw / 2, bw, true]);
      else { this.kx.set(m, [wi * ww, ww, false]); wi++; }
    }
    this.kbH = clamp(this.hgt * 0.26, 48, 84); this.nowY = this.hgt - this.kbH;
  }
  timeAtY(y) { return this.t0 + (this.nowY - y) / (this.nowY / (this.secs * 1000)); }
  draw(t, act) {
    const { ctx, w, hgt: H, p, nowY, kbH } = this, C = colors();
    this.t0 = t;
    const ppm = nowY / (this.secs * 1000), tB = t + this.secs * 1000;
    ctx.clearRect(0, 0, w, H);
    ctx.fillStyle = C.rollBg; ctx.fillRect(0, 0, w, nowY);
    // lanes: a faint line at every C and F, so the eye finds octaves
    ctx.fillStyle = C.bar;
    for (let m = this.lo; m <= this.hi; m++) if (m % 12 === 0 || m % 12 === 5) { const [x] = this.kx.get(m); ctx.fillRect(Math.round(x), 0, 1, nowY); }
    // bar lines drift down with the music
    ctx.fillStyle = C.c;
    for (let i = bisect(p.mOn, t); i < p.mOn.length && p.mOn[i] <= tB; i++) ctx.fillRect(0, Math.round(nowY - (p.mOn[i] - t) * ppm), w, 1);
    // notes
    const lo = bisect(p.on, t - p.maxDur), hi = bisect(p.on, tB), actSet = new Set(act);
    for (let pass = 0; pass < 2; pass++) for (let i = lo; i < hi; i++) {
      if (p.off[i] < t) continue;
      const isAct = actSet.has(i); if ((pass === 1) !== isAct) continue;
      const k = this.kx.get(p.pitch[i]); if (!k) continue;
      const yb = Math.min(nowY, nowY - (p.on[i] - t) * ppm), yt = nowY - (p.off[i] - t) * ppm;
      if (yb - yt < 1) continue;
      const col = p.on[i] < p.promptEnd ? C.muted : staffColor(p, p.staff[i]);
      ctx.globalAlpha = isAct ? 1 : 0.82; ctx.fillStyle = col;
      if (isAct) { ctx.shadowColor = col; ctx.shadowBlur = 16; }
      roundRect(ctx, k[0] + 1.5, yt, Math.max(3, k[1] - 3), yb - yt - 1, Math.min(5, k[1] / 3)); ctx.fill();
      ctx.shadowBlur = 0;
    }
    ctx.globalAlpha = 1;
    // soft fade at the top: notes arrive out of the dark
    ctx.globalCompositeOperation = 'destination-out';  // erase to the panel colour behind the canvas
    const g = ctx.createLinearGradient(0, 0, 0, 56); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, w, 56);
    ctx.globalCompositeOperation = 'source-over';
    // keyboard
    const lit = new Map(); for (const i of act) lit.set(p.pitch[i], staffColor(p, p.staff[i]));
    const kt = nowY;
    ctx.fillStyle = C.keyB; ctx.fillRect(0, kt, w, kbH);
    for (const pass of [false, true]) for (let m = this.lo; m <= this.hi; m++) {
      const [x, kw, blk] = this.kx.get(m); if (blk !== pass) continue;
      const col = lit.get(m), down = col ? 2 : 0, kh = blk ? kbH * 0.62 : kbH;
      ctx.fillStyle = col || (blk ? C.keyB : C.keyW);
      roundRect(ctx, x + (blk ? 0 : 0.5), kt + down - 4, kw - (blk ? 0 : 1), kh - down + 4 - (blk ? 0 : 1), blk ? 2.5 : 4); ctx.fill();
      if (!blk && !col) { // a little depth on resting white keys
        const gg = ctx.createLinearGradient(0, kt + kh - 10, 0, kt + kh); gg.addColorStop(0, 'rgba(0,0,0,0)'); gg.addColorStop(1, 'rgba(0,0,0,.10)');
        ctx.fillStyle = gg; ctx.fillRect(x + 0.5, kt + kh - 10, kw - 1, 9);
      }
      if (col) { ctx.globalAlpha = .35; ctx.fillStyle = col; ctx.shadowColor = col; ctx.shadowBlur = 18; ctx.fillRect(x + 2, kt - 3, kw - 4, 3); ctx.shadowBlur = 0; ctx.globalAlpha = 1; }
      if (!blk && m % 12 === 0 && kw > 13) { ctx.fillStyle = col ? '#fff' : C.muted; ctx.font = '500 9px Inter, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; ctx.fillText(T('app.roll.c_label', { octave: m / 12 - 1 }), x + kw / 2, kt + kh - 7); ctx.textAlign = 'start'; }
    }
    // the now line
    ctx.fillStyle = C.mark; ctx.globalAlpha = .9; ctx.fillRect(0, kt - 5, w, 1.5); ctx.globalAlpha = 1;
    this.dirty = false;
  }
  destroy() { this.ro.disconnect(); }
}

// ---------------------------------------------------------------- scrub bar (whole-piece minimap)
class Scrub {
  constructor(el, p, player) {
    this.el = el; this.p = p; this.player = player;
    this.c = h('canvas'); this.tip = h('div', { class: 'tip' }); el.append(this.c, this.tip);
    this.ro = new ResizeObserver(() => this.build()); this.ro.observe(el);
    if (player.ready) player.ready.then(() => this.build());  // the audio's length is known only once it loads (SM5)
    let drag = false;
    const at = ev => { const r = el.getBoundingClientRect(); return clamp((ev.clientX - r.left) / r.width, 0, 1) * player.dur; };
    el.addEventListener('pointerdown', ev => { drag = true; el.setPointerCapture(ev.pointerId); player.seek(at(ev)); });
    el.addEventListener('pointermove', ev => {
      const t = at(ev), r = el.getBoundingClientRect();
      this.tip.style.left = `${clamp(ev.clientX - r.left, 30, r.width - 30)}px`;
      const mi = measureAt(p, t), mn = p.measures[mi]?.[1];
      this.tip.textContent = mn ? T('app.scrub.tip_bar', { time: fmt(t), bar: mn }) : fmt(t);
      if (drag) player.seek(t);
    });
    el.addEventListener('pointerup', () => { drag = false; });
  }
  build() {
    const r = this.el.getBoundingClientRect(), dpr = window.devicePixelRatio || 1, p = this.p, C = colors();
    this.w = r.width; this.hh = r.height;
    this.c.width = r.width * dpr; this.c.height = r.height * dpr;
    this.ctx = this.c.getContext('2d'); this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const mk = colored => {
      const o = document.createElement('canvas'); o.width = this.c.width; o.height = this.c.height;
      const g = o.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0);
      const W = r.width, H = r.height, pad = 6, span = Math.max(12, p.pmax - p.pmin + 1);
      g.fillStyle = C.tint; roundRect(g, 0, 0, W, H, 8); g.fill();
      for (let i = 0; i < p.on.length; i++) {
        const D = this.player.dur || p.duration, x = p.on[i] / D * W, ww = Math.max(1, (p.off[i] - p.on[i]) / D * W - .4);
        const y = pad + (1 - (p.pitch[i] - p.pmin + .5) / span) * (H - 2 * pad);
        g.fillStyle = colored ? staffColor(p, p.staff[i]) : C.line2; g.globalAlpha = colored ? .9 : 1;
        g.fillRect(x, y - 1, ww, 2);
      }
      return o;
    };
    this.base = mk(false); this.col = mk(true); this.theme = themeVersion; this.drawAt(this.player.t);
  }
  drawAt(t) {
    if (this.theme !== themeVersion) return this.build();
    const { ctx, w, hh } = this; if (!ctx) return;
    const x = clamp(t / (this.player.dur || this.p.duration), 0, 1) * w, dpr = window.devicePixelRatio || 1;
    ctx.clearRect(0, 0, w, hh);
    ctx.drawImage(this.base, 0, 0, w, hh);
    if (x > 0) ctx.drawImage(this.col, 0, 0, x * dpr, this.c.height, 0, 0, x, hh);
    ctx.fillStyle = colors().ink; ctx.fillRect(Math.round(x) - 1, 2, 2, hh - 4);
  }
  destroy() { this.ro.disconnect(); }
}

// ---------------------------------------------------------------- shared chrome
function header(active) {
  const multi = PIECES.length > 1 && SITE.mode !== 'piece';
  const snd = window.MTSound ? window.MTSound.control({ narrow: '(max-width:519px)' }) : null;
  let links = null, brand = null;
  const top = h('header', { class: 'top' },
    SITE.banner ? h('div', { class: 'site-banner', role: 'note' }, h('div', { class: 'wrap' }, h('b', null, SITE.banner_label || T('app.header.banner_label')), h('span', null, SITE.banner), SITE.banner_link ? h('a', { class: 'banner-link', href: SITE.banner_link.href }, String(SITE.banner_link.label).replace(/ (→)$/, '\u00a0$1')) : null)) : null,
    h('div', { class: 'wrap' },
    brand = h('a', { class: 'brand', href: multi ? '#/' : null, html: `${ICON.brand}<b>${esc(SITE.brand || 'musictheory')}</b><span>${esc(SITE.brand_sub || 'studio')}</span>` }),
    h('nav', { class: 'nav' }, links = h('span', { class: 'nav-links' },
      multi ? h('a', { href: '#/', 'aria-current': active === 'gallery' ? 'page' : null }, SITE.nav_home || T('app.nav.gallery')) : null,
      multi && SITE.story ? h('a', { href: '#/collection', onclick: ev => { const c = document.getElementById('collection'); if (c) { ev.preventDefault(); c.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); } } }, T('app.nav.collection')) : null,
      PIECES.length > 1 ? h('a', { href: `#/compare/${enc(PIECES[0].id)}/${enc(PIECES[1].id)}`, 'aria-current': active === 'compare' ? 'page' : null }, T('app.nav.compare')) : null),
      snd,
      themeButton())));  // on every page, the story and the showcase included (design spec 2026-11-30)
  // the language picker (web/langbar.js; design's picker spec 2026-11-28): "EN · ES" before the sound control at 520 px
  // and up; under 520 the bar is [mark] [Menu] ... [the other code] [sound] [theme], the nav's links in the Menu's sheet
  // (at 320 the showcase's links, the code and the sound control ran 5 px past the screen in English)
  if (window.MTLang && snd) MTLang.bar({ brand, doors: links.childElementCount ? links : null, sound: snd, narrow: '(max-width:519px)' });
  queueMicrotask(() => { if (window.MTTheme) MTTheme.sync(); });  // after the view mounts the header
  return top;
}
// a piece that is not readable as music shows the start of its text on its card, not a phrase about it (QA S1)
// a score that holds a pitch no notation writes (studio engrave.unwritable): its text, with the reason
// design ST5 (011cbe7; 1badd15 items 18, 19): a card's bar range in words, "Bar 5" for one bar (was "Bars 5–5"). The
// caption's hatched swatch matched nothing drawn; a prompted card's strip (the continuation only) now carries the same
// hatch as a band along its foot (.inc.cont), so the swatch names something a reader sees (director: an encoding)
const rangeTxt = r => { const [a, b] = String(r).split('-'); return !b || a === b ? T('app.range.one', { bar: a }) : T('app.range.many', { from: a, to: b }); };
// a piece's length as heard: its recording's (score + the render's tail; the player's total, Player.dur), else its score's
const lenOf = p => Math.max(p.duration || 0, p.audio_ms || 0);
// a card's bars by their printed numbers (render.incipit_labels; a pickup is bar 0): the first n drawn. Director (011cbe7):
// Arm B's strips showed bars 5-8 under "Bars 6-9", the caption counting measures from one
const drawnRange = (p, n) => { const L = p.render && p.render.incipit_labels; if (!L || !L.length) { const ib = (p.render && p.render.incipit_bars) || '1-4', a = +ib.split('-')[0]; return `${a}-${a + (n || (+ib.split('-')[1] - a + 1)) - 1}`; } return `${L[0]}-${L[Math.min(L.length, n || L.length) - 1]}`; };
// the prompt's bars by their printed numbers, "(bars 0–4)" where they do not run from 1
const promptRange = p => { const L = p.render && p.render.prompt_labels; return L ? `${L[0]}-${L[1]}` : `1-${promptBars(p)}`; };
// director (2026-11-26): where a range starts at bar 0, a hint for readers who do not read music
const PICKUP_HINT = T('app.pickup.hint');
const promptNote = p => { const r = promptRange(p); return r.startsWith('1-') ? null : h('span', { class: 'pk', title: PICKUP_HINT }, ` (${rangeTxt(r).toLowerCase()})`); };
// the same, as visible text (touch has no hover): under the first such caption of a list (CSS hides the repeats)
const pickupNote = p => promptRange(p).startsWith('0-') ? h('div', { class: 'pk-note' }, T('app.pickup.note')) : null;
const unwritableOf = p => p.render && p.render.unwritable && p.render.unwritable.caption;
function textInc(p, cls = 'inc inc-text') {
  const unw = unwritableOf(p), err = p.render && p.render.error;
  const src = p.abc || p.abc_head;
  if (!(err || unw) || !src) return h('div', { class: cls }, h('span', null, err ? T('app.text.unreadable') : T('app.text.no_score')));
  const head = String(src).split('\n').filter(l => l.trim()).slice(0, unw ? 5 : 7).map(l => l.length > 60 ? l.slice(0, 59) + '…' : l).join('\n');
  const el = h('div', { class: `${cls} has-text${unw ? ' unwritable' : ''}` }, h('span', { class: 'tx-k' }, unw || T('app.text.unreadable_text')), h('pre', { class: 'tx' }, ...head.split('\n').map(l => h('span', { class: 'ln' }, l))));
  const fit = () => fitLines(el), ro = new ResizeObserver(fit); ro.observe(el); ro.observe(el.querySelector('.tx-k')); if (document.fonts) document.fonts.ready.then(fit);  // the reason re-wraps when the fonts load (ST3: 2 px)
  return el;
}
// design ST3 (011cbe7): a text panel shows whole lines only. Card 6's reason took three lines, and the text's second
// line was cut in half by the panel's edge; a line the panel (or the text's own height cap) cannot hold whole is now
// hidden, and the last line shown ends in "…" when lines were hidden
function fitLines(box) {
  const pre = box.querySelector('pre.tx'); if (!pre || !box.isConnected) return;
  const lns = [...pre.children]; for (const l of lns) { l.hidden = false; l.classList.remove('more'); }
  const cs = getComputedStyle(box), br = box.getBoundingClientRect(), pr = pre.getBoundingClientRect();
  if (!br.height) return;
  const bottom = Math.min(br.bottom - parseFloat(cs.paddingBottom || '0'), pr.bottom);
  let last = -1; lns.forEach((l, i) => { if (l.getBoundingClientRect().bottom <= bottom + 0.5) last = i; });
  if (last < 0 && lns.length) { last = 0; box.style.height = 'auto'; }  // ST3b (gate on 76155a5): at least the first line, the panel growing for it
  lns.forEach((l, i) => { l.hidden = i > last; });
  if (last >= 0 && last < lns.length - 1) lns[last].classList.add('more');
}
// the previous / next link's name: the composer, or for a model sample (whose composer is "the model") its sample id
// (design 1badd15 wave 1: both links read "the model")
function pnName(e) { const m = M(e), c = m.composer || ''; return (m.sample_id && (!c || m.kind === 'generated')) ? m.sample_id.split('-').pop() : (c || m.title || e.id); }
// what an arm's model pieces were compared with, in the report's own words (design SM10 on 1badd15: arm C's rows read
// "vs training corpus" while its reference is the selected held-out pool): "heldout_sel (selected held-out pool)" ->
// "selected held-out pool"; none given -> the training corpus
// the report's own "training corpus" (English data) reads in the page's language
function refName(r) { const s = String(r || '').trim(); if (!s) return T('app.ref.training_corpus'); const m = s.match(/\(([^)]+)\)\s*$/), out = (m ? m[1] : s.replace(/_/g, ' ')).trim(); const known = { 'training corpus': 'app.ref.training_corpus', 'the training corpus': 'app.ref.training_corpus', 'selected held-out pool': 'app.ref.heldout_pool' }[out.toLowerCase()]; return known ? T(known) : out; }
// a message from the build that starts with the page language's prefix (pools.freeze_status: "not frozen: ..."), without it
function unPrefix(msg, prefix) { const s = String(msg || ''), p = String(prefix || '').trim(); return p && s.toLowerCase().startsWith(p.toLowerCase()) ? s.slice(p.length).trimStart() : s; }
// a piece's length in bars: as written, and as played when its repeats make that longer (design SM14 on 1badd15:
// "20 bars" under a score of 10 bars with a repeat sign); its notes are counted as played
function barsTxt(p) { const w = p.render && p.render.bars_written, n = p.n_measures; return w && n && n !== w ? T('app.bars.with_repeats', { written: w, played: n }) : MT_I18N.tn('app.bars.count', n); }
function esc(s) { return String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]); }
const enc = encodeURIComponent;
const M = e => e.meta || {};
function yearOf(e) { const m = M(e); return m.year ?? m.first_pub_year ?? null; }
function composerLine(e) { const m = M(e); const d = m.composer_birth || m.composer_death ? ` (${m.composer_birth ?? '?'}–${m.composer_death ?? '?'})` : ''; return (m.composer || T('app.meta.composer_unknown')) + d; }
// a code the report or a record writes (a prompt category, a classifier kind, a sample's detail field, a reverb) in the
// page's words where the catalogue names it (app.<group>.<code>), else as it is; the codes named are listed here, so an
// unnamed one shows itself and asks for no key (tests/test_app_codes.py: each listed code has a text in every language)
const CODES = {
  'app.story.category': ['habanera_danza', 'hornpipe_reel', 'march', 'minstrel_parlour', 'rag_cakewalk', 'spiritual'],
  'app.story.clf.kind': ['features', 'sequence'],
  'app.meta.detail': ['checkpoint', 'arm', 'prompt_id', 'prompt_category', 'prompt_bars', 'prompt_source_id', 'temperature', 'top_k', 'top_p', 'min_p', 'seed', 'train_seed', 'n_new_tokens', 'stopped_at_eos'],
  'app.meta.detail_bool': ['true', 'false'],
  'app.gallery.kind_chip': ['corpus', 'heldout', 'generated', 'reference', 'showcase'],
  'app.meta.reverb_kind': ['dry', 'room', 'hall', 'church'],
};
const codeName = (group, code, fallback) => (CODES[group] || []).includes(code) ? T(`${group}.${code}`) : fallback != null ? fallback : code;
// a prompt category ("hornpipe_reel"): its name, else the code with " / " for "_"
const catLabel = c => codeName('app.story.category', c, String(c).replace(/_/g, ' / '));
function kindLabel(k) { return ({ corpus: T('app.kind.corpus'), heldout: T('app.kind.heldout'), generated: T('app.kind.generated'), reference: T('app.kind.reference'), showcase: T('app.kind.showcase') })[k] || k; }
// showcase_only pieces (e.g. our own transcriptions) are never training data: show that instead of eligibility
const SHOWCASE_ONLY = T('app.tags.showcase_only');
const expsOf = e => M(e).showcase_only ? [SHOWCASE_ONLY] : (M(e).experiments || []);
const expChip = x => x === SHOWCASE_ONLY
  ? h('span', { class: 'tag only', title: T('app.tags.showcase_only_title') }, x)
  : h('span', { class: 'tag exp', title: T('app.tags.eligible_title') }, x);
const fixesOf = e => (e.render && e.render.fixes) || [];
// prompt bars are marked only when known: the pools command checks each against its prompt file (prompt_check = why not)
const promptBars = e => { const m = M(e); return m.prompt_bars && !m.prompt_check ? m.prompt_bars : 0; };
function tagsOf(e) {
  const m = M(e), out = [];
  if (m.kind && m.kind !== 'showcase') out.push(h('span', { class: 'tag kind' }, kindLabel(m.kind)));
  if (m.pool_label) out.push(h('span', { class: 'tag pool' }, m.pool_label));
  for (const x of expsOf(e)) out.push(expChip(x));
  for (const x of m.tags || []) out.push(h('span', { class: 'tag' }, x));
  const fx = fixesOf(e);
  if (fx.length) out.push(h('span', { class: 'tag fix', title: T('app.tags.fix_title') }, T(fx.length > 1 ? 'app.tags.fix.other' : 'app.tags.fix.one', { n: fx.length })));
  return out;
}

// ---------------------------------------------------------------- views
let view = null;
function mount(v) { if (view) view.destroy(); view = v; const app = $('#app'); app.replaceChildren(...v.nodes); window.scrollTo(0, 0); v.after && v.after(); }

// ---------------------------------------------------------------- the story (front page)
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
function storySections() {
  const S = SITE.story, stops = (S.stops || []).filter(x => BY_ID.has(x.id));
  const gen = (S.generated || []).filter(id => BY_ID.has(id));          // the model's pieces, right of the line
  const items = stops.concat(gen.map(id => ({ id, generated: true })));
  const Y0 = S.from || 1700, YC = 1910, Y1 = S.to || 1935;   // YC: the threshold (1 Jan 1910)
  const SPLIT = S.split || 70;
  const pct = y => y <= YC ? ((y - Y0) / (YC - Y0)) * SPLIT : SPLIT + ((y - YC) / (Y1 - YC)) * (100 - SPLIT);
  let cur = null, tour = null, raf = null;

  // hero
  const hero = h('section', { class: 'house story-hero' },
    h('div', { class: 'staves-deco', html: '<svg viewBox="0 0 540 200" fill="none" stroke="#F3EADD" stroke-width="1.2">' + [0, 1, 2, 3, 4].map(i => `<path d="M0 ${60 + i * 14} C 180 ${40 + i * 14}, 360 ${90 + i * 14}, 540 ${62 + i * 14}"/>`).join('') + '</svg>' }),
    h('div', { class: 'wrap' },
      heroFigure(),
      h('div', { class: 'kicker rise' }, S.kicker || ''),
      h('h1', { class: 'title rise', html: S.heading_html || '' }),
      h('div', { class: 'story-lede rise' }, ...(S.lede || []).map(t => h('p', { html: t }))),
      h('div', { class: 'actions rise' },
        h('button', { class: 'btn primary', html: ICON.play.replace('class="play"', 'width="16" height="16"') + ` ${esc(S.tour_label || T('app.front.tour_label'))}`, onclick: () => startTour(0) }),
        h('a', { class: 'link-arrow', href: '#/collection', onclick: ev => { ev.preventDefault(); document.getElementById('collection').scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth' }); } }, T('app.front.browse_all') + ' ', h('span', null, '↓')))));

  function heroFigure() {
    const ids = (S.hero_pieces || []).filter(id => BY_ID.has(id));
    if (!ids.length) return null;
    const sheets = ids.slice(0, 3).map((id, i) => {
      const e = BY_ID.get(id);
      return h('a', { class: `sheet-${i}`, href: `#/p/${enc(id)}`, title: `${M(e).title}, ${yearOf(e)}` },
        thumbBox('hf-inc', e),
        h('div', { class: 'hf-cap' }, h('b', null, M(e).title), h('span', null, `${M(e).composer}, ${yearOf(e)}`)));
    });
    return h('figure', { class: 'hero-fig rise' }, ...sheets.reverse());
  }

  // timeline
  const track = h('div', { class: 'tl-track' });
  const ticks = [];
  for (let y = Math.ceil(Y0 / 50) * 50; y <= 1900; y += 50) ticks.push(h('div', { class: `tl-tick${pct(y) < 2 ? ' first' : ''}`, style: `left:${pct(y)}%` }, h('span', null, y)));  // the first label starts at its tick (QA S3: ".700")
  const dots = stops.map((x, i) => {
    const e = BY_ID.get(x.id), y = yearOf(e);
    return h('button', { class: `tl-stop lvl0${pct(y) > SPLIT - 4 ? ' edge' : ''}`, style: `left:${pct(y)}%`, 'data-near': pct(y) > SPLIT - 4 ? '1' : null, 'aria-label': `${x.era}: ${M(e).title}, ${y}`, onclick: () => select(i, true) },
      h('span', { class: 'ring' }), h('span', { class: 'pin' }), h('span', { class: 'lead', 'aria-hidden': 'true' }),  // the leader: on the dot, whatever side its label takes (QA SY3)
      h('span', { class: 'lab' }, h('b', null, y), h('i', null, x.short || x.era)));
  });
  const ghosts = (S.ghosts || [1914, 1919, 1924, 1929]).map(y => h('span', { class: 'tl-ghost', style: `left:${pct(y)}%` }, '?'));
  const threshold = h('div', { class: 'tl-threshold', style: `left:${pct(YC)}%` }, h('span', { class: 'tl-th-label' }, S.threshold_label || T('app.front.threshold_label')));
  const known = h('div', { class: 'tl-known', style: `width:${pct(YC)}%` });
  const unknown = h('div', { class: 'tl-unknown', style: `left:${pct(YC)}%` }, h('span', null, S.unknown_label || T('app.front.unknown_label')));
  const progress = h('div', { class: 'tl-progress', style: 'width:0' });
  track.append(known, unknown, progress, ...ticks, threshold, ...ghosts, ...dots);
  // QA S4: each label takes the lowest level and the first anchor (centred, to the left of its dot, to its right) where
  // it touches no other label, no other stop's leader runs through it, and it stays clear of the 31 Dec 1909 line
  function placeLabels() {
    const W = track.clientWidth; if (!W) return;
    const xLine = pct(YC) / 100 * W;
    // a label's height in level steps (34 px): 1, or 2 when its name wraps (tlEnd's wrap-name)
    const items = dots.map(d => { const lb = d.querySelector('.lab'); return { d, w: lb.offsetWidth + 6, x: parseFloat(d.style.left) / 100 * W, near: !!d.dataset.near,
      span: Math.max(1, Math.ceil((lb.querySelector('b').offsetHeight + lb.querySelector('i').offsetHeight - 4) / 34)) }; });
    const ext = (it, a) => a === 'c' ? [it.x - it.w / 2, it.x + it.w / 2] : a === 'l' ? [it.x - it.w - 4, it.x - 4] : [it.x + 4, it.x + it.w + 4];
    const opts = items.map(it => { const o = []; for (let lvl = 0; lvl < 4; lvl++) for (const a of it.near ? ['l'] : ['c', 'l', 'r']) { const [l, r] = ext(it, a); if (l >= 0 && r <= xLine - 5) o.push({ lvl, a, l, r, x: it.x, top: lvl + it.span - 1 }); } return o; });
    // labels on overlapping levels keep 8 px apart; a higher label's leader stays 5 px clear of a lower label (one label
    // is one level; a two-line one is two)
    const fits = (p, q) => p.lvl <= q.top && q.lvl <= p.top ? (p.r + 8 < q.l || q.r + 8 < p.l) : p.lvl < q.lvl ? (q.x < p.l - 5 || q.x > p.r + 5) : (p.x < q.l - 5 || p.x > q.r + 5);
    // the first assignment, stop by stop in order of preference (low, centred), that clears every pair; a few
    // stops, so a short search; if none is found, the lowest level each can take alone
    const pick = [], budget = { n: 0 };
    const go = k => { if (k === items.length) return true; for (const o of opts[k]) { if (++budget.n > 50000) return false; if (pick.every(q => fits(q, o))) { pick.push(o); if (go(k + 1)) return true; pick.pop(); } } return false; };
    const ok = go(0);
    items.forEach((it, k) => {
      const o = ok ? pick[k] : (opts[k][0] || { lvl: 3, a: it.near ? 'l' : 'c' });
      it.d.classList.remove('lvl0', 'lvl1', 'lvl2', 'lvl3', 'edge', 'right');
      it.d.classList.add(`lvl${o.lvl}`); if (o.a === 'l') it.d.classList.add('edge'); if (o.a === 'r') it.d.classList.add('right');
    });
    return ok;
  }
  // a stop name on two lines (tlEnd): split at the space that leaves the longer line shortest; one word stays as it is
  const wrapName = d => { const i = d.querySelector('.lab i'), full = i.dataset.full || i.textContent, ws = full.split(' ');
    if (ws.length < 2) return false;
    let best = 1; for (let k = 2; k < ws.length; k++) if (Math.max(ws.slice(0, k).join(' ').length, ws.slice(k).join(' ').length) < Math.max(ws.slice(0, best).join(' ').length, ws.slice(best).join(' ').length)) best = k;
    i.dataset.full = full; i.replaceChildren(ws.slice(0, best).join(' '), h('br'), ws.slice(best).join(' ')); d.classList.add('wrap-name'); return true; };
  const unwrapNames = () => dots.forEach(d => { const i = d.querySelector('.lab i'); if (i.dataset.full) { i.textContent = i.dataset.full; delete i.dataset.full; } d.classList.remove('wrap-name'); });
  // QA SX6: the closest two stops at least 14 px apart (1896 and 1899 overlapped as "OO" on the phone): the track's
  // minimum width follows the smallest gap between stops
  { const ps = dots.map(d => parseFloat(d.style.left) / 100).sort((a, b) => a - b); let g = 1; for (let k = 1; k < ps.length; k++) g = Math.min(g, ps[k] - ps[k - 1]);
    if (g > 0 && g < 1) track.style.minWidth = `${Math.max(860, Math.ceil(14 / g))}px`; }
  requestAnimationFrame(placeLabels); if (document.fonts) document.fonts.ready.then(placeLabels);
  new ResizeObserver(placeLabels).observe(track);

  // stop cards
  const cards = stops.map((x, i) => {
    const e = BY_ID.get(x.id), m = M(e);
    const play = h('button', { class: 'pbtn sm', 'aria-label': T('app.play_aria', { title: m.title }), html: ICON.play + ICON.pause, onclick: ev => { ev.stopPropagation(); tour = null; playStop(i, { toggle: true }); } });
    const bar = h('div', { class: 'stop-bar' }, h('i'));
    const card = h('article', { class: 'stop', tabindex: '0', onclick: () => select(i, false) },
      thumbBox('stop-inc', e),
      h('div', { class: 'stop-body' },
        h('div', { class: 'stop-era' }, h('span', null, x.era), h('b', null, yearOf(e))),
        h('h3', null, m.title),
        h('div', { class: 'stop-who' }, m.composer), saLine(m, 'mono'),
        h('p', { class: 'stop-why' }, x.ingredient || ''),
        h('div', { class: 'stop-foot' }, play, h('span', { class: 'mono muted' }, fmt(lenOf(e))), h('a', { href: `#/p/${enc(e.id)}`, class: 'stop-open', onclick: ev => ev.stopPropagation() }, T('app.front.stop_score') + ' ', h('span', null, '→')))),
      bar);
    card._play = play; card._bar = bar.firstChild;
    return card;
  });
  const row = h('div', { class: 'stops' }, ...cards);
  // QA S2: on a narrow screen the track is wider than the window; it opens on its right end (the stops, the line and
  // the model's turn), with a cue that earlier years are to the left
  const tlScroll = h('div', { class: 'tl-scroll' }, track);
  const tlEnd = () => {
    if (!tlScroll._moved && tlScroll.scrollWidth > tlScroll.clientWidth + 4) {
      // open with the 31 Dec 1909 line 45% across (the latest stops on its left, the start of the model's turn on its
      // right, never cut; QA SY1: opening on the right end left the dark panel cut under the left fade), then step left so
      // no stop label is cut by the left edge (QA SX6)
      // design's gate on d9b2a59 (es/showcase at 320: "Marcha de Sousa" and "Maple Leaf Rag" cut at the left edge): the
      // opening must also show the 31 Dec 1909 label whole; when no opening clears every label (a language's longer stop
      // names), the widest name of two words or more goes on two lines (wrapName), the labels are placed again and the
      // search runs again, then the next widest, until the labels place without touching and an opening clears them. A page
      // whose labels already clear (the English one) keeps its one-line names
      const widest = dots.slice().sort((a, b) => b.querySelector('.lab i').offsetWidth - a.querySelector('.lab i').offsetWidth);
      let x, best = null;
      for (let k = 0; ; k++) {
        const placed = placeLabels() !== false;
        const lineX = threshold.getBoundingClientRect().left - tlScroll.getBoundingClientRect().left + tlScroll.scrollLeft;
        const tr = track.getBoundingClientRect(), sr = tlScroll.getBoundingClientRect(), off = tr.left - sr.left + tlScroll.scrollLeft;
        const labs = dots.map(d => { const r = d.querySelector('.lab').getBoundingClientRect(); return [r.left - tr.left + off, r.right - tr.left + off]; });
        const thR = threshold.querySelector('.tl-th-label').getBoundingClientRect().right - tr.left + off;
        // among openings with the line 30% to 85% across, the one nearest half way where no stop label is cut by the left
        // edge or sits under its 24 px fade (older stops lie to the left, behind the scroll cue)
        const cw = tlScroll.clientWidth, maxX = tlScroll.scrollWidth - cw, FADE = 24, ok = x => thR <= x + cw && !labs.some(([l, rr]) => l < x + FADE && rr > x);
        x = Math.max(0, Math.min(maxX, lineX - cw * 0.5)); best = null;
        for (let c = lineX - cw * 0.85; c <= lineX - cw * 0.3; c += 2) { const xc = Math.max(0, Math.min(maxX, c)); if (ok(xc) && (best == null || Math.abs(xc - (lineX - cw * 0.5)) < Math.abs(best - (lineX - cw * 0.5)))) best = xc; }
        if (!placed) best = null;
        if (best != null) break;
        while (k < widest.length && !wrapName(widest[k])) k++;
        if (k >= widest.length) { unwrapNames(); placeLabels(); break; }  // nothing left to wrap: the labels as they were
      }
      if (best != null) x = best;
      if (Math.abs(tlScroll.scrollLeft - x) > 1) { tlScroll._auto = true; tlScroll.scrollLeft = x; }
    } else if (dots.some(d => d.classList.contains('wrap-name')) && tlScroll.scrollWidth <= tlScroll.clientWidth + 4) { unwrapNames(); placeLabels(); }  // the whole track shows again: one-line names
    tlScroll.classList.toggle('more-left', tlScroll.scrollLeft > 4);
  };
  // design ST12 (gate on 76155a5): "the model's turn" ran past the screen at 320 ("TURN" cut): its label wraps inside
  // the part of its panel the screen shows, refitted as the timeline scrolls or resizes
  const fitUnknown = () => { const sp = unknown.querySelector('span'); if (!sp) return; const vr = Math.min(innerWidth, tlScroll.getBoundingClientRect().right), l = sp.getBoundingClientRect().left;
    sp.style.maxWidth = `min(calc(100% - 28px), ${Math.max(56, Math.floor(vr - l - 10))}px)`; };
  tlScroll.addEventListener('scroll', fitUnknown, { passive: true }); new ResizeObserver(fitUnknown).observe(tlScroll); requestAnimationFrame(fitUnknown);
  tlScroll.addEventListener('scroll', () => { if (tlScroll._auto) tlScroll._auto = false; else tlScroll._moved = true; tlScroll.classList.toggle('more-left', tlScroll.scrollLeft > 4); }, { passive: true });
  tlScroll.addEventListener('pointerdown', () => { tlScroll._moved = true; });
  requestAnimationFrame(() => requestAnimationFrame(tlEnd));
  new ResizeObserver(tlEnd).observe(tlScroll);
  const journey = h('section', { class: 'journey' }, h('div', { class: 'wrap' },
    h('div', { class: 'sec-head' }, h('div', { class: 'kicker' }, S.journey_kicker || ''), h('h2', { class: 'title' }, S.journey_title || ''), S.journey_lede ? h('p', { class: 'lede-2' }, S.journey_lede) : null),
    tlScroll), h('div', { class: 'stops-wrap' }, row));

  // the model's own pieces (story.generated): cards on the dark side of the line
  const genCards = gen.map((id, j) => {
    const e = BY_ID.get(id), m = M(e), i = stops.length + j, det = m.details || {};
    const play = h('button', { class: 'pbtn sm', 'aria-label': T('app.play_aria', { title: m.title }), html: ICON.play + ICON.pause, onclick: ev => { ev.stopPropagation(); tour = null; playStop(i, { toggle: true }); } });
    const bar = h('div', { class: 'stop-bar' }, h('i'));
    const c = h('article', { class: 'gen-card', onclick: () => select(i, false) },
      hasInc(e) ? thumbBox('gen-inc', e) : textInc(e, 'gen-inc gen-text'), hasInc(e) ? staveCap(e) : null,
      h('b', null, m.title || id),
      m.label ? h('span', { class: 'mono gen-label' }, m.label) : null,
      h('span', { class: 'mono' }, [det.checkpoint, sampleLine(e)].filter(Boolean).join(' · ')),
      h('div', { class: 'gen-foot' }, e.audio.length ? play : null, h('span', { class: 'mono' }, e.duration ? fmt(lenOf(e)) : T('app.card.no_audio')), h('a', { href: `#/p/${enc(id)}`, onclick: ev => ev.stopPropagation() }, e.audio.length ? T('app.score_link') : T('app.text_link'))),
      bar);
    c._play = play; c._bar = bar.firstChild;
    return c;
  });

  // the threshold: what lies to the right
  const TH = S.threshold || {};
  const future = h('section', { class: 'future', id: 'made' }, h('div', { class: 'wrap future-grid' },
    h('div', { class: 'future-copy' }, h('div', { class: 'kicker' }, TH.kicker || ''), h('h2', { class: 'title' }, TH.title || ''), ...((gen.length && TH.body_generated) || TH.body || []).map(t => h('p', { html: t })),
      TH.link ? h('a', { class: 'fp-link', href: TH.link.href }, TH.link.label, '\u00a0→') : null),
    h('div', { class: 'future-panel' },
      h('div', { class: 'fp-head' }, h('span', { class: 'fp-line' }), h('span', null, TH.panel_label || T('app.front.panel_label'))),
      gen.length ? h('div', { class: 'fp-cards gen' }, ...genCards)
        : h('div', { class: 'fp-cards' }, ...[0, 1, 2].map(i => h('div', { class: 'ghost-card', style: `animation-delay:${i * 0.6}s` },
          h('div', { class: 'gc-staff', html: '<svg viewBox="0 0 200 60" preserveAspectRatio="none">' + [0, 1, 2, 3, 4].map(k => `<line x1="0" x2="200" y1="${10 + k * 10}" y2="${10 + k * 10}"/>`).join('') + '</svg>' }),
          h('b', null, '?'), h('span', null, (TH.ghosts || [])[i] || T('app.front.ghost_pending'))))),
      h('p', { class: 'fp-note' }, gen.length ? (TH.generated_note || TH.panel_note || '') : (TH.panel_note || '')))));

  // where the experiment stands (studio stages.py, site/stages.json: the same text on the Experiment pages)
  const STG = SITE.stages;
  const where = STG ? h('section', { class: 'where', id: 'where' }, h('div', { class: 'wrap' },
    h('div', { class: 'sec-head' }, h('div', { class: 'kicker' }, STG.kicker), h('h2', { class: 'title' }, STG.title), STG.lede_html ? h('p', { class: 'where-lede', html: STG.lede_html }) : null),
    h('div', { class: 'stg-host', html: STG.html }))) : null;

  // how we keep it honest
  const H = S.honest || {};
  const honest = h('section', { class: 'honest' }, h('div', { class: 'wrap' },
    h('div', { class: 'sec-head' }, h('div', { class: 'kicker' }, H.kicker || ''), h('h2', { class: 'title' }, H.title || '')),
    h('div', { class: 'honest-grid' }, ...(H.items || []).map((it, i) => h('div', { class: 'hitem' }, h('span', { class: 'hnum' }, String(i + 1).padStart(2, '0')), h('h3', null, it.title), h('p', null, it.body))))));

  // ---- behaviour
  function select(i, scroll) {
    const all = cards.concat(genCards);
    all.forEach((c, k) => c.classList.toggle('sel', k === i));
    dots.forEach((d, k) => d.classList.toggle('sel', k === i));
    if (scroll && all[i]) all[i].scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'nearest', inline: 'center' });
  }
  async function playStop(i, opts = {}) {
    const x = items[i];
    if (cur && cur.i === i && opts.toggle) { cur.player.toggle(); return; }
    const p = await getPiece(x.id);
    teardown();
    const player = new Player(p); mainPlayer = player;
    const tb = transportBar(player, p, { link: true });
    document.body.append(tb.el);
    cur = { i, p, player, tb };
    select(i, !opts.toggle);
    await player.ready;
    if (opts.start) player.seek(opts.start);
    player.audio.volume = 1;
    player.play();
    if (!raf) raf = tick;
    tickers.add(tick);
  }
  function teardown() { if (!cur) return; cur.player.destroy(); cur.tb.scrub.destroy(); cur.tb.el.remove(); cur = null; }
  function startTour(i) { tour = { i }; const x = stops[i]; playStop(i, { start: (x.tour?.[0] || 0) * 1000 }); }
  function tick() {
    const playingIdx = cur && cur.player.playing ? cur.i : -1;
    const all = cards.concat(genCards);
    all.forEach((c, k) => { c.classList.toggle('playing', k === playingIdx); });
    dots.forEach((d, k) => d.classList.toggle('playing', k === playingIdx));
    track.classList.toggle('live', playingIdx >= 0);
    if (!cur) return;
    const t = cur.player.t, p = cur.p, x = items[cur.i];
    cur.tb.update(t);
    all.forEach((c, k) => { c._bar.style.width = k === cur.i ? `${clamp(t / cur.player.dur, 0, 1) * 100}%` : '0'; });
    progress.style.width = `${x.generated ? SPLIT : pct(yearOf(BY_ID.get(x.id)))}%`;
    if (tour && tour.i === cur.i && cur.player.playing) {
      const end = ((x.tour?.[0] || 0) + (x.tour?.[1] || 24)) * 1000;
      const fade = 1500;
      if (t > end - fade) cur.player.audio.volume = clamp((end - t) / fade, 0, 1);
      if (t >= end || cur.player.audio.ended) {
        const n = tour.i + 1;
        if (n < stops.length) startTour(n); else { tour = null; cur.player.pause(); }
      }
    }
  }
  return {
    nodes: [hero, journey, future, where, honest].filter(Boolean),
    after() { select(stops.length - 1, false); },
    destroy() { tickers.delete(tick); teardown(); },
  };
}

function sampleLine(p) {
  const m = M(p), d = m.details || {};
  return [m.arm != null ? T('app.arm_inline', { arm: m.arm }) : null, m.temperature != null ? T('app.sample.temperature', { t: typeof m.temperature === 'number' ? locDot(String(m.temperature)) : m.temperature }) : null,
    d.seed != null ? T('app.seed', { seed: d.seed }) : null, m.prompt_bars ? T('app.sample.prompt_bars', { n: m.prompt_bars }) : (m.kind === 'generated' && m.arm ? T('app.sample.no_prompt') : null)].filter(Boolean).join(' · ');
}
function sourceOf(p) { const sid = M(p).prompt_source_id; return sid && BY_ID.has(sid) ? BY_ID.get(sid) : null; }

function galleryView() {
  const st = { q: '', period: null, forces: null, exp: null, kind: null, arm: null, temp: null, pcat: null, sort: SITE.default_sort || 'year' };
  const years = PIECES.map(yearOf).filter(y => y != null);
  const totalMs = PIECES.reduce((a, p) => a + (p.duration || 0), 0);
  const periodOf = y => y == null ? T('app.gallery.period.undated') : y <= 1600 ? T('app.gallery.period.before_1600') : y <= 1750 ? '1600–1750' : y <= 1820 ? '1750–1820' : y <= 1870 ? '1820–1870' : '1870–1909';
  const PERIODS = [T('app.gallery.period.before_1600'), '1600–1750', '1750–1820', '1820–1870', '1870–1909', T('app.gallery.period.undated')];
  const uniq = f => [...new Set(PIECES.flatMap(f).filter(Boolean))];
  const groups = [
    ['period', T('app.gallery.filter.period'), PERIODS.filter(x => PIECES.some(p => periodOf(yearOf(p)) === x)), p => [periodOf(yearOf(p))]],
    ['forces', T('app.gallery.filter.forces'), uniq(p => [M(p).forces]), p => [M(p).forces]],
    ['exp', T('app.gallery.filter.eligible'), uniq(p => expsOf(p)), p => expsOf(p)],
    ['kind', T('app.gallery.filter.kind'), uniq(p => [M(p).kind]), p => [M(p).kind], v => codeName('app.gallery.kind_chip', v)],  // the chip in the page's words (English: the code, as before); the filter keeps the code
    ['arm', T('app.gallery.filter.arm'), uniq(p => [M(p).arm]), p => [M(p).arm]],
    ['temp', T('app.gallery.filter.temperature'), uniq(p => [M(p).temperature != null ? String(M(p).temperature) : null]), p => [M(p).temperature != null ? String(M(p).temperature) : null], locDot],
    ['pcat', T('app.gallery.filter.prompt'), uniq(p => [M(p).prompt_category]), p => [M(p).prompt_category]],
  ].filter(g => g[2].length > 1);
  const grid = h('div', { class: 'grid wrap' });
  const count = h('div', { class: 'count' });
  const render = () => {
    const q = st.q.toLowerCase();
    let list = PIECES.filter(p => {
      for (const [k, , , f] of groups) if (st[k] && !f(p).includes(st[k])) return false;
      if (q) { const m = M(p); const hay = [m.title, m.composer, m.source, ...(m.tags || []), m.forces, String(yearOf(p))].join(' ').toLowerCase(); if (!hay.includes(q)) return false; }
      return true;
    });
    const by = { index: (a, b) => a._n - b._n, year: (a, b) => (yearOf(a) ?? 9999) - (yearOf(b) ?? 9999), '-year': (a, b) => (yearOf(b) ?? 0) - (yearOf(a) ?? 0),
      composer: (a, b) => String(M(a).composer_sort || M(a).composer).localeCompare(M(b).composer_sort || M(b).composer), dur: (a, b) => a.duration - b.duration }[st.sort];
    list = list.slice().sort(by);
    count.textContent = T('app.gallery.count', { n: list.length, total: PIECES.length });
    grid.replaceChildren(...(list.length ? list.map(card) : [h('div', { class: 'empty' }, T('app.gallery.empty'))]));
  };
  const card = (p, i) => {
    const m = M(p), y = yearOf(p);
    const inc = hasInc(p) ? thumbBox('inc', p)
      : textInc(p);
    if (p.audio && p.audio.length) inc.append(h('span', { class: 'play-badge', html: ICON.play.replace('class="play"', '') }));
    if (m.kind === 'generated' && !m.subtitle) m.subtitle = sampleLine(p);
    return h('a', { class: 'card-p rise', href: `#/p/${enc(p.id)}`, style: `animation-delay:${Math.min(i, 12) * 40}ms` }, inc,
      h('div', { class: 'body' },
        h('div', { class: 'who' }, m.composer || T('app.meta.composer_unknown')),
        h('h3', null, m.title || p.id),
        m.subtitle ? h('div', { class: 'sub' }, tie(m.subtitle)) : null, saLine(m, 'mono'),
        h('div', { class: 'foot' }, y != null ? h('span', { class: 'yr' }, y) : null, m.forces ? h('span', { class: 'tag' }, m.forces) : null,
          ...expsOf(p).map(expChip), h('span', { style: 'margin-left:auto', class: 'mono' }, p.duration ? fmt(lenOf(p)) : T('app.card.no_audio')))));
  };
  const filters = h('div', { class: 'filters wrap' },
    h('div', { class: 'fgroup' }, h('label', { for: 'q' }, T('app.gallery.search_label')), h('input', { id: 'q', class: 'search', type: 'search', placeholder: T('app.gallery.search_placeholder'), oninput: e => { st.q = e.target.value; render(); } })),
    ...groups.map(([k, lab, vals, , name]) => h('div', { class: 'fgroup' }, h('span', { class: 'lab' }, lab), h('div', { class: 'chips' },
      ...vals.map(v => h('button', { class: 'chip', 'aria-pressed': 'false', 'data-v': v, onclick: e => { st[k] = st[k] === v ? null : v; e.target.parentNode.querySelectorAll('.chip').forEach(c => c.setAttribute('aria-pressed', String(c.dataset.v === st[k]))); render(); } }, name ? name(v) : v))))),
    h('div', { class: 'fgroup' }, h('span', { class: 'lab' }, T('app.gallery.sort_label')), h('select', { class: 'sortsel', onchange: e => { st.sort = e.target.value; render(); } },
      SITE.default_sort === 'index' ? h('option', { value: 'index', selected: true }, T('app.gallery.sort.index')) : null,
      h('option', { value: 'year' }, T('app.gallery.sort.year')), h('option', { value: '-year' }, T('app.gallery.sort.year_desc')), h('option', { value: 'composer' }, T('app.gallery.sort.composer')), h('option', { value: 'dur' }, T('app.gallery.sort.duration')))),
    count);
  const ymin = years.length ? Math.min(...years) : 1600, ymax = years.length ? Math.max(...years) : 1909;
  const hero = h('section', { class: 'house' },
    h('div', { class: 'staves-deco', html: '<svg viewBox="0 0 540 200" fill="none" stroke="#F3EADD" stroke-width="1.2">' + [0, 1, 2, 3, 4].map(i => `<path d="M0 ${60 + i * 14} C 180 ${40 + i * 14}, 360 ${90 + i * 14}, 540 ${62 + i * 14}"/>`).join('') + '</svg>' }),
    h('div', { class: 'wrap' },
      h('div', { class: 'kicker rise' }, SITE.kicker || T('app.gallery.kicker')),
      h('h1', { class: 'title rise', html: SITE.heading_html || esc(SITE.title || T('app.gallery.title')) }),
      SITE.lede ? h('p', { class: 'lede rise' }, SITE.lede) : null,
      h('div', { class: 'stats rise' },
        h('div', null, h('b', null, PIECES.length), h('span', null, T(PIECES.length === 1 ? 'app.gallery.stat.pieces.one' : 'app.gallery.stat.pieces.other'))),
        years.length ? h('div', null, h('b', null, ymin === ymax ? ymin : `${ymin}–${ymax}`), h('span', null, T('app.gallery.stat.composed'))) : null,
        h('div', null, h('b', null, T('app.gallery.stat.minutes', { n: Math.round(totalMs / 60000) })), h('span', null, T('app.gallery.stat.of_music'))),
        (nc => h('div', null, h('b', null, nc), h('span', null, MT_I18N.tn('app.gallery.stat.composers', nc))))(new Set(PIECES.map(p => M(p).composer)).size)),
      years.length > 1 ? timeline() : null));
  function timeline() {
    const W = 1200, H = 92, a = Math.floor(Math.min(ymin, 1900) / 50) * 50, b = Math.max(1925, Math.ceil((ymax + 10) / 25) * 25);
    const x = y => 20 + (y - a) / (b - a) * (W - 40);
    let s = `<svg viewBox="0 0 ${W} ${H}"><line class="axis" x1="20" x2="${W - 20}" y1="58" y2="58"/>`;
    for (let y = a; y <= b; y += 50) s += `<g class="tick"><line x1="${x(y)}" x2="${x(y)}" y1="54" y2="62"/><text x="${x(y)}" y="80" text-anchor="middle">${y}</text></g>`;
    const cut = SITE.cutoff_year || 1909.99;
    s += `<g class="cut"><line x1="${x(cut)}" x2="${x(cut)}" y1="8" y2="66"/><text x="${x(cut) + 6}" y="16">${esc(SITE.cutoff_label || T('app.gallery.cutoff_label'))}</text></g>`;
    const placed = [];
    PIECES.filter(p => yearOf(p) != null).sort((p, q) => yearOf(p) - yearOf(q)).forEach(p => {
      const px = x(yearOf(p)); let lvl = 0; while (placed.some(([qx, ql]) => ql === lvl && Math.abs(qx - px) < 14)) lvl++;
      placed.push([px, lvl]);
      const y = 58 - lvl * 13, anchor = px > W - 160 ? 'end' : 'start', dx = anchor === 'end' ? -10 : 10;
      s += `<g class="dot" data-id="${esc(p.id)}"><circle cx="${px}" cy="${y}" r="5"/><text x="${px + dx}" y="${y - 9}" text-anchor="${anchor}">${esc(M(p).composer || '')}, ${yearOf(p)}</text></g>`;
    });
    const el = h('div', { class: 'timeline rise', html: s + '</svg>' });
    el.addEventListener('click', ev => { const g = ev.target.closest('.dot'); if (g) location.hash = `#/p/${enc(g.dataset.id)}`; });
    return el;
  }
  const foot = footer();
  render();
  if (SITE.story) {
    const st = storySections();
    const colHead = h('section', { class: 'col-head wrap', id: 'collection' },
      h('div', { class: 'kicker' }, T('app.gallery.collection_kicker')),
      h('h2', { class: 'title' }, SITE.collection_title || T('app.gallery.collection_title')),
      SITE.collection_lede ? h('p', { class: 'lede-2' }, SITE.collection_lede) : null);
    const v = { nodes: [header('gallery'), ...st.nodes, colHead, filters, grid, foot], destroy() { st.destroy(); } };
    v.after = () => {  // #collection and #made (the after-1909 panel, "What the model made") scroll to their sections
      st.after();
      if (location.hash.includes('collection')) setTimeout(() => colHead.scrollIntoView(), 50);
      else if (location.hash.replace(/^#\/?/, '') === 'made') setTimeout(() => { const e = document.getElementById('made'); if (e) e.scrollIntoView(); }, 50);
    };
    return v;
  }
  return { nodes: [header('gallery'), hero, filters, grid, foot], destroy() {} };
}

// ---------------------------------------------------------------- pre-registered pools (studio pools)
function tabName(key) { const t = ((SITE.pools || {}).tabs || []).find(x => x.key === key); return t ? t.name : key; }
let lastArm = null;
// a many-staff score's card shows its first staves only (engrave.py INCIPIT_MAX_STAVES); say so
// ---- design ST4 ruling (2026-11-26): a thumbnail's staff lines stand 4 CSS px apart or more as drawn, in every panel
// and at every width. Each panel fits its own thumbnail: the most staves first (the piece's thumbnail, then engrave's
// fewer-staves versions, p.incipit_alt, chosen by the staves rule), and with them the most bars that keep the floor (the
// drawing cropped after bar n). One staff that still misses it, held by its own ledger span, is drawn at the floor
// with its extreme notes cut at the panel's edge, marked ↑ / ↓. The caption says which staves and bars are drawn.
const THUMB_GAP = 4;
const thumbStaves = p => {  // the main thumbnail's staves in the score, and how many the score has
  const st = p.render && p.render.incipit_staves, n = (p.staves || []).length;
  if (!st) return { list: Array.from({ length: Math.max(1, n) }, (_, i) => i + 1), of: Math.max(1, n) };
  const [k, of] = st.split(' of '), ks = k.split(',').map(Number);
  return { list: ks.length > 1 ? ks : Array.from({ length: ks[0] }, (_, i) => i + 1), of: +of };
};
const stavesTxt = (ks, of) => ks.length === 1 ? T('app.staves.one', { staff: ks[0], of }) : ks.every((k, i) => k === i + 1) ? T('app.staves.first', { n: ks.length, of }) : T('app.staves.some', { list: ks.slice(0, -1).join(', '), last: ks[ks.length - 1], of });
function thumbGeom(sv) {  // the drawing's staves, bars and ink in the outer viewBox's units, read from the screen through the
  // svg's own screen matrix (Verovio's page-margin transform and any letterboxing included); inner size pinned so a crop is a crop
  if (sv._g) return sv._g;
  const vb = (sv.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number), inner = sv.querySelector('svg.definition-scale');
  if (vb.length < 4 || !inner || !sv.getClientRects().length) return null;
  inner.setAttribute('width', vb[2]); inner.setAttribute('height', vb[3]);
  const M = sv.getScreenCTM(); if (!M) return null;
  // an element's box in the outer viewBox's units: its own bbox through its matrix to the outer svg, in floats (screen
  // boxes are rounded to layout units, which at s410029's 0.03 px per staff space misread the gap by 2.5 %)
  const Mi = M.inverse(), box = el => { const b = el.getBBox(), Tm = Mi.multiply(el.getScreenCTM()), p = [new DOMPoint(b.x, b.y), new DOMPoint(b.x + b.width, b.y + b.height)].map(q => q.matrixTransform(Tm));
    return { l: Math.min(p[0].x, p[1].x), r: Math.max(p[0].x, p[1].x), t: Math.min(p[0].y, p[1].y), b: Math.max(p[0].y, p[1].y), w: b.width }; };
  const ys = [];
  for (const st of inner.querySelectorAll('g.staff')) {
    const y = [...st.querySelectorAll(':scope > path')].map(q => { const b = box(q); return (b.t + b.b) / 2; }).sort((a, b) => a - b);
    if (y.length >= 5) ys.push(y);
  }
  if (!ys.length) return null;
  const ms = [...inner.querySelectorAll('g.measure')].map(box).filter(b => b.w);
  if (!ms.length && inner.querySelectorAll('g.measure').length) return null;  // not laid out yet (a closed fold)
  const ink = box(inner.querySelector('g.page-margin') || inner), it = ink.t, ib = ink.b;  // the drawing's ink, not the inner viewport
  // inner units to outer: one scale and an offset (the inner drawing is letterboxed when its shape differs: s410029)
  const Tm = Mi.multiply(inner.getScreenCTM());
  return (sv._g = { inner, sa: Tm.a, ox: Tm.e, oy: Tm.f, W: vb[2], H: vb[3], gap: (ys[0][4] - ys[0][0]) / 4, top: Math.min(...ys.map(y => y[0])), bot: Math.max(...ys.map(y => y[4])),
    meas: ms.length ? ms.map(b => ({ l: b.l, r: b.r })).sort((a, b) => a.l - b.l) : [{ l: 0, r: vb[2] }], inkTop: it, inkBot: ib });
}
const thumbVersions = p => p._vers || (p._vers = [{ staves: thumbStaves(p).list, svg: p.incipit }, ...(p.incipit_alt || [])]);
function thumbFit(box, p) {
  if (!box.isConnected || !box.getClientRects().length) return;
  const cs = getComputedStyle(box), W = box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight), H = box.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
  if (W <= 0 || H <= 0) return;
  const main = thumbStaves(p), vers = thumbVersions(p);
  const use = v => {  // put version v's drawing in the box (other children stay)
    if (box._v === v) return box.querySelector(':scope > svg');
    const t = document.createElement('template'); t.innerHTML = v.svg.trim(); const sv = t.content.querySelector('svg'); if (!sv) return null;
    const old = box.querySelector(':scope > svg'); old ? old.replaceWith(sv) : box.prepend(sv); box._v = v; return sv;
  };
  // ST10 (gate on 76155a5): the staves are the rule's pick over the bars drawn: engrave tags each version with the bar
  // counts it serves (v.bars); a level's main version serves the rest
  const levels = [...new Set(vers.map(v => v.staves.length))].sort((a, b) => b - a);
  const verFor = (k, n) => vers.find(v => v.staves.length === k && v.bars && v.bars.includes(n)) || vers.find(v => v.staves.length === k && !v.bars) || vers.find(v => v.staves.length === k);
  const L = (p.render && p.render.incipit_labels) || [], NB = L.length || 4;
  // ST9 (gate on 76155a5): the crop ends at bar n's own barline, so no sliver of bar n + 1 shows (it counted as a bar).
  // A tie belongs to the bar it starts in and reaches past its barline (Corelli at 390): the barline is where bar n + 1 begins
  const endOf = (g, n) => n < g.meas.length ? Math.min(g.meas[n - 1].r, g.meas[n].l) : g.meas[n - 1].r;
  let pick = null;
  for (const k of levels) {
    for (let n = NB; n >= 1 && !pick; n--) {
      const v = verFor(k, n), sv = use(v), g = sv && thumbGeom(sv); if (!g) return;
      if (n > g.meas.length) continue;
      const cw = Math.min(g.W, endOf(g, n)), sc = Math.min(W / cw, H / g.H);
      if (g.gap * sc >= THUMB_GAP - 0.01) pick = { v, sv, g, n, cw, y0: 0, hh: g.H, sc };
    }
    if (pick) break;
  }
  if (!pick) {  // fewest staves, drawn at the floor; notes past the panel are cut, and the cut side marked
    const k = levels[levels.length - 1];
    for (let n = NB; n >= 1 && !pick; n--) {
      const v = verFor(k, n), sv = use(v), g = sv && thumbGeom(sv); if (!g) return;
      if (n > g.meas.length) continue;
      const sc = THUMB_GAP / g.gap;
      if (endOf(g, n) * sc <= W + 0.5 || n === 1) pick = { v, sv, g, n, sc, part: endOf(g, n) * sc > W + 0.5 };  // bar 1 too wide: part of it
    }
    const { g, sc } = pick, hh = H / sc, yc = (g.top + g.bot) / 2;
    const y0 = g.inkBot - g.inkTop <= hh ? (g.inkTop + g.inkBot) / 2 - hh / 2 : Math.max(g.inkTop, Math.min(yc - hh / 2, g.inkBot - hh));  // ink that fits is centred; else the staff is, within the ink
    Object.assign(pick, { cw: pick.part ? W / sc : endOf(g, pick.n), y0, hh, up: g.inkTop < y0 - 0.5, down: g.inkBot > y0 + hh + 0.5, right: pick.part });
  }
  const { v, sv, g, cw, y0, hh, sc, part } = pick;
  // the crop is the inner drawing's own viewBox (in its units), so nothing lays out past the panel (W-WIDTH saw the
  // pinned full-width drawing reach past its box, clipped but there)
  sv.setAttribute('viewBox', `0 0 ${cw} ${hh}`); sv.setAttribute('width', (cw * sc).toFixed(2)); sv.setAttribute('height', (hh * sc).toFixed(2)); sv.style.overflow = 'hidden';
  g.inner.setAttribute('viewBox', `${(0 - g.ox) / g.sa} ${(y0 - g.oy) / g.sa} ${cw / g.sa} ${hh / g.sa}`); g.inner.setAttribute('width', cw); g.inner.setAttribute('height', hh);
  // the bars drawn, as laid out: a bar that starts inside the panel and shows half of itself or more (part of one bar: that bar)
  const sr = sv.getBoundingClientRect();
  const n = part ? 1 : Math.max(1, [...sv.querySelectorAll('g.measure')].filter(m => { const b = m.getBoundingClientRect(); return b.width && b.left < sr.right - 2 && (Math.min(b.right, sr.right) - Math.max(b.left, sr.left)) / b.width >= 0.5; }).length);  // as design's probe-thumbs counts (a tie can reach past a barline)
  for (const [k, on, ch] of [['up', pick.up, '↑'], ['down', pick.down, '↓'], ['right', pick.right, '→']]) {
    let m = box.querySelector(`:scope > .thumb-cut.${k}`);
    if (on && !m) box.append(m = h('span', { class: `thumb-cut ${k}`, 'aria-hidden': 'true', title: k === 'up' ? T('app.thumb.cut_up') : k === 'down' ? T('app.thumb.cut_down') : T('app.thumb.cut_right') }, ch));
    if (m) m.hidden = !on;
  }
  // the continuation's hatch band (ST5) runs under the drawing, not the panel (design minor, 76155a5)
  const bx = box.getBoundingClientRect(); box.style.setProperty('--cont-l', `${(sr.left - bx.left).toFixed(1)}px`); box.style.setProperty('--cont-w', `${sr.width.toFixed(1)}px`);
  // what is drawn, for the caption and the checks (tools/piece.mjs thumbGapMeasure, captionBarsMeasure)
  const ib = (p.render && p.render.incipit_bars) || '1-' + g.meas.length, a = +ib.split('-')[0], nb = g.meas.length, dr = drawnRange(p, n);
  box.dataset.shown = `${v.staves.join(',')}|${a}-${a + n - 1}|${nb}|${main.of}|${dr}${part ? '|part' : ''}`;
  const host = box.parentElement; if (!host) return;
  const rt = part ? T('app.thumb.part_of_bar', { bar: dr.split('-')[0] }) : rangeTxt(dr);
  const rng = host.querySelector('.inc-cap .rng'); if (rng) rng.textContent = rt;
  const fewer = v.staves.length < main.of, cut = part || n < nb;
  let cap = host.querySelector(':scope > .inc-cap.stv');
  const all = main.of > 2;  // "Staff 2 of 2 ...; the score has all 2" read like a slip
  const sv_ = { staves: stavesTxt(v.staves, main.of), bars: rt.toLowerCase(), n: main.of };
  const say = fewer ? (cut ? (all ? T('app.thumb.shown.staves_bars_all', sv_) : T('app.thumb.shown.staves_bars', sv_)) : (all ? T('app.thumb.shown.staves_all', sv_) : T('app.thumb.shown.staves', sv_)))
    : cut && !rng ? T('app.thumb.shown.bars', { bars: rt }) : '';
  if (say && !cap) {  // after the card's other captions, so the order is the same on every card
    cap = h('div', { class: 'inc-cap stv' }); let at = box; while (at.nextElementSibling && at.nextElementSibling.classList.contains('inc-cap')) at = at.nextElementSibling; at.after(cap);
  }
  if (cap) { cap.textContent = say; cap.hidden = !say; }
}
function thumbBox(cls, p) {  // a thumbnail panel that fits its drawing (thumbFit), refitted when the panel changes size;
  // on a light page the drawing arrives as the panel nears the screen (loadThumb)
  const e = (p && BY_ID.get(p.id)) || p, b = h('div', { class: cls });
  if (!hasInc(e)) return b;
  const draw = () => {
    if (b._v) return;
    b.removeAttribute('data-thumb-wait'); b._wake = null;
    b.insertAdjacentHTML('afterbegin', e.incipit); b._v = thumbVersions(e)[0];
    const fit = () => thumbFit(b, e); new ResizeObserver(fit).observe(b);
  };
  if (e.incipit) draw();
  else {
    b.dataset.thumbWait = ''; (e._thumbWait || (e._thumbWait = [])).push(draw);
    b._wake = () => { b._wake = null; loadThumb(e).catch(err => console.error(err)); };
    if (thumbIO) thumbIO.observe(b); else b._wake();
  }
  return b;
}
function staveCap(p) {  // "6 of 31": the first six; "4,9,17 of 29": the staves that carry the notes (engrave.thumbnail_staves)
  const st = p.render && p.render.incipit_staves; if (!st) return null;
  const [k, n] = st.split(' of '), ks = k.split(',');
  const which = ks.length > 1 ? T('app.thumb.cap.some', { list: ks.slice(0, -1).join(', '), last: ks[ks.length - 1], of: n }) : T('app.thumb.cap.first', { k, of: n });
  return h('div', { class: 'inc-cap stv' }, which);
}
function poolsView(armKey) {
  const P = SITE.pools || { tabs: [] }, tabs = P.tabs || [];
  const tab = tabs.find(t => t.key === armKey) || tabs.find(t => t.key === P.page_arm) || tabs.find(t => t.key === lastArm) || tabs[0];  // page_arm: one page per arm
  if (!tab) return notFound();
  lastArm = tab.key;
  const shown = t => t.seeds.reduce((a, e) => a + (e.ids || []).length, 0);
  const total = tabs.reduce((a, t) => a + shown(t), 0);
  const hero = h('section', { class: 'house pools-hero' }, h('div', { class: 'wrap' },
    h('div', { class: 'kicker rise' }, SITE.kicker || T('app.pools.kicker')),
    h('h1', { class: 'title rise', html: SITE.heading_html || esc(SITE.title || T('app.pools.title')) }),
    SITE.lede ? h('p', { class: 'lede rise' }, SITE.lede) : null,
    h('div', { class: 'stats rise' },
      h('div', null, h('b', null, tabs.length), h('span', null, T(tabs.length === 1 ? 'app.pools.stat.pools.one' : 'app.pools.stat.pools.other'))),
      h('div', null, h('b', null, total), h('span', null, T('app.pools.stat.samples'))),
      h('div', null, h('b', null, `${P.first}`), h('span', null, T('app.pools.stat.per_pool')))),
    P.showcase ? h('a', { class: 'fp-link rise', href: P.showcase }, T('app.pools.back_showcase')) : null));
  const tablist = h('nav', { class: 'pool-tabs wrap', role: 'tablist', 'aria-label': T('app.pools.tabs_aria') },
    ...tabs.map(t => h('a', { role: 'tab', href: P.page_arm && t !== tab && t.href ? t.href : `#/arm/${enc(t.key)}`, 'aria-selected': String(t === tab), class: 'pool-tab' + (t.label ? ' labelled' : '') },
      h('b', null, t.key === 'control' ? T('app.pools.tab.control') : t.key === 'Csel' ? T('app.pools.tab.csel') : t.key), h('span', null, shown(t) ? `${shown(t)}` : '–'))));
  const card = (p, rank, seed) => {
    const m = M(p), nb = promptBars(p), ib = p.render && p.render.incipit_bars;
    const inc = hasInc(p) ? thumbBox('inc', p)
      : textInc(p);
    if (hasInc(p) && nb && ib) inc.classList.add('cont');  // ST5: the strip carries the continuation's hatch
    if (p.audio && p.audio.length) inc.append(h('span', { class: 'play-badge', html: ICON.play.replace('class="play"', '') }));
    const fx = fixesOf(p).length;
    return h('a', { class: 'card-p pool-card rise', href: `#/p/${enc(p.id)}`, style: `animation-delay:${Math.min(rank, 10) * 30}ms` },
      h('span', { class: 'rank', title: P.rule }, rank), inc,
      nb ? h('div', { class: 'inc-cap' }, ib ? h('span', { class: 'pn-swatch' }) : null, ib ? h('span', null, ...tEls(T('app.card.continuation', { n: nb }), { range: h('span', { class: 'rng' }, rangeTxt(drawnRange(p))) }), promptNote(p)) : T(nb === 1 ? 'app.pools.card.prompt_quiet.one' : 'app.pools.card.prompt_quiet.other', { range: rangeTxt(promptRange(p)) }), ib ? pickupNote(p) : null)
        : m.prompt_check ? h('div', { class: 'inc-cap' }, T('app.pools.card.prompt_unconfirmed', { why: m.prompt_check })) : null,
      staveCap(p),
      h('div', { class: 'body' },
        h('div', { class: 'who' }, T('app.pools.card.seed_rank', { seed, rank })),
        h('h3', { class: 'sid' }, m.title || p.id),
        h('div', { class: 'sub' }, sampleLine(p)),
        nb && (m.prompt_category || m.prompt_source_id) ? h('div', { class: 'sub' }, T('app.pools.card.prompt_from', { prompt: [m.prompt_category, m.prompt_source_id].filter(Boolean).join(', ') })) : null,
        h('div', { class: 'foot' }, m.pool_label ? h('span', { class: 'tag pool' }, m.pool_label) : null,
          fx ? h('span', { class: 'tag fix' }, T(fx > 1 ? 'app.pools.card.repairs.other' : 'app.pools.card.repairs.one', { n: fx })) : null,
          h('span', { style: 'margin-left:auto', class: 'mono' }, p.duration ? fmt(lenOf(p)) : T('app.card.no_audio')))));
  };
  const panel = h('section', { class: 'pool-panel wrap', role: 'tabpanel' },
    h('div', { class: 'pool-head' },
      h('h2', { class: 'title' }, tab.name),
      tab.label ? h('p', { class: 'pool-label' }, tab.label) : null,
      h('p', { class: 'pool-about' }, tab.about || '')),
    ...tab.seeds.map(e => {
      const head = h('div', { class: 'seed-head' }, h('h3', null, T('app.pools.seed_title', { seed: e.seed })),
        h('span', { class: 'mono' }, e.missing ? T('app.pools.seed_missing', { run: e.run })
          : [T('app.pools.seed_count', { n: (e.ids || []).length, pool: MT_I18N.num(e.n_pool || 0), rule: P.rule }), e.checkpoint, e.temperatures && e.temperatures.length ? T('app.pools.seed_temps', { temps: e.temperatures.map(x => typeof x === 'number' ? locDot(String(x)) : x).join(decMark() === ',' ? '; ' : ', ') }) : null].filter(Boolean).join(' · ')),
        e.missing ? null : h('span', { class: 'freeze ' + (e.frozen ? 'ok' : 'no'), title: e.run }, e.frozen ? e.freeze : T('app.pools.not_frozen', { why: unPrefix(e.freeze, T('app.pools.freeze_prefix')) })));
      if (e.missing) return h('div', { class: 'seed' }, head, h('div', { class: 'seed-missing' }, T('app.pools.seed_empty')));
      return h('div', { class: 'seed' }, head, h('div', { class: 'grid pool-grid' }, ...(e.ids || []).map((id, i) => BY_ID.has(id) ? card(BY_ID.get(id), i + 1, e.seed) : h('div', { class: 'empty' }, T('app.pools.not_built', { id })))));
    }));
  return { nodes: [header('gallery'), hero, tablist, panel, footer()], destroy() {} };
}

function footer() {
  return h('footer', { class: 'foot' }, h('div', { class: 'wrap' },
    h('p', { html: SITE.footer_html || T('app.footer.default') }),
    h('p', { class: 'mono' }, SITE.generated ? T('app.footer.built', { date: SITE.generated }) : '')));
}

// `backticked` runs in a repair note are quotes of the written text
// share-alike: a render of a CC BY-SA encoding carries "CC BY-SA <version>" and its credit wherever it is shown or played
// a number, a year or a licence's name keeps what it belongs to on one line: "n.º 1", "No. 1", "© 2007", "CC BY-SA 2.0"
// (no-break spaces and a word joiner; design's hunt on 6315f84: Roll, Jordan, Roll at 320 broke "n.º" / "1", "©" / "2007",
// "CC" / "BY-SA")
const tie = s => String(s).replace(/(^|[\s(])(n\.º|No\.) (?=\d)/g, '$1$2\u00a0').replace(/© (?=\d)/g, '©\u00a0').replace(/CC BY-SA (\d(?:\.\d)?)/g, 'CC\u00a0BY-\u2060SA\u00a0$1');
const saLine = (m, cls) => m.sa_label ? h('div', { class: `sa-line ${cls || ''}` }, m.sa_url ? h('a', { href: m.sa_url, target: '_blank', rel: 'noopener' }, tie(m.sa_label)) : tie(m.sa_label), `\u00a0· ${tie(m.sa_credit || '')}`) : null;
function codeSpans(t) { return String(t).split('`').map((x, i) => i % 2 ? h('code', null, x) : x); }

function metaCard(p) {
  const m = M(p), rows = [];
  const row = (k, v, small) => { if (v == null || v === '' || (Array.isArray(v) && !v.length)) return; rows.push(h('dt', null, k), h('dd', null, v, small ? h('small', null, small) : null)); };
  row(T('app.meta.row.composer'), composerLine(p));
  if (m.lyricist) row(T('app.meta.row.words'), m.lyricist);
  row(T('app.meta.row.year'), m.year != null ? String(m.year) : null, m.year_source ? T('app.meta.year_source', { source: m.year_source }) : null);
  if (m.first_pub_year != null && m.first_pub_year !== m.year) row(T('app.meta.row.first_published'), String(m.first_pub_year), m.publisher || null);
  row(T('app.meta.row.catalogue'), m.catalogue);
  row(T('app.meta.row.source'), m.source, m.source_path || null);
  row(T('app.meta.row.license'), m.license);
  if (m.sa_label) row(T('app.meta.row.share_alike'), saLine(m));
  if (expsOf(p).length) row(m.showcase_only ? T('app.meta.row.training') : T('app.meta.row.eligible'), h('span', { style: 'display:inline-flex;gap:5px;flex-wrap:wrap' }, ...expsOf(p).map(expChip)));
  if (m.excerpt) row(T('app.meta.row.excerpt'), m.excerpt);
  // a sample's details (the generation's settings, by the record's field names): the field in the page's words, a
  // true/false in them (English keeps the record's words), a decimal with the page's mark
  const detailVal = v => typeof v === 'boolean' ? codeName('app.meta.detail_bool', String(v)) : typeof v === 'number' ? locDot(String(v)) : String(v);
  for (const [k, v] of Object.entries(m.details || {})) row(codeName('app.meta.detail', k), detailVal(v));
  const grouped = [];
  p.staves.forEach((s, i) => { const g = grouped[grouped.length - 1]; if (g && g.label === s.label && g.instrument === s.instrument && s.label) g.idx.push(i); else grouped.push({ label: s.label, instrument: s.instrument, idx: [i], n: s.n }); });
  const forces = h('div', { class: 'forces' }, ...grouped.map(g => h('div', null, ...g.idx.map(i => h('span', { class: 'sw', style: `background:${staffVar(i)}` })), h('span', null, g.label || T('app.meta.staff_n', { n: g.n })), h('span', { class: 'muted' }, '→ ' + g.instrument))));
  const enc_ = p.render || {};
  return h('aside', { class: 'meta' },
    h('h2', null, T('app.meta.about')), h('dl', null, ...rows),
    m.note ? [h('hr'), h('p', { class: 'note-text' }, m.note)] : null,
    h('hr'), h('h2', null, T('app.meta.rendering')), forces,
    h('dl', { style: 'margin-top:12px' },
      h('dt', null, T('app.meta.dt.tempo')), h('dd', null, enc_.tempo_bpm ? T('app.meta.tempo_value', { bpm: Math.round(enc_.tempo_bpm) }) : '—'),
      h('dt', null, T('app.meta.dt.length')), h('dd', null, p.duration ? T('app.meta.length_value', { time: fmt(lenOf(p)), bars: barsTxt(p), notes: p.n_notes }) : '—'),
      h('dt', null, T('app.meta.dt.encoding')), h('dd', null, enc_.origin || '—'),
      h('dt', null, T('app.meta.dt.sound')), h('dd', null, [enc_.engine === 'fluidsynth' ? 'FluidSynth' : enc_.engine, enc_.soundfont, enc_.reverb ? T('app.meta.reverb', { reverb: codeName('app.meta.reverb_kind', enc_.reverb) }) : null].filter(Boolean).join(' · ') || '—')),
    fixesOf(p).length ? h('div', { class: 'fixes', id: 'repairs' }, h('h3', null, T('app.meta.repairs_title')),
      h('p', { class: 'muted' }, T('app.meta.repairs_lede')),
      h('ol', null, ...fixesOf(p).map(f => h('li', null, ...codeSpans(f))))) : null,
    p.abc ? h('details', null, h('summary', null, T('app.meta.abc_summary')), h('pre', null, p.abc)) : null);
}

// a peak-limited render (its plain gain capped by its true peak, no limiter: director 2026-11-24) says so where it plays
const QUIET_NOTE = T('app.player.quiet_note');
const quietLine = p => ((p && p.audio) || []).some(a => a && a.loudness && a.loudness.peak_limited) ? h('span', { class: 'quiet-note' }, QUIET_NOTE) : null;
function transportBar(player, p, opts = {}) {
  const bar = h('div', { class: 'transport' });
  const btn = h('button', { class: 'pbtn', 'aria-label': T('app.player.play_aria'), html: ICON.play + ICON.pause, onclick: () => player.toggle() });
  const time = h('div', { class: 'time' }); const scrubEl = h('div', { class: 'scrub' });
  const rates = [0.5, 0.75, 1, 1.25];
  const seg = h('div', { class: 'seg' }, ...rates.map(r => h('button', { 'aria-pressed': String(r === 1), onclick: e => { player.setRate(r); seg.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b === e.target))); } }, `${locDot(String(r))}×`)));
  const inst = p.audio.length > 1 ? h('div', { class: 'ctl' }, h('label', null, T('app.player.sound_label')), h('select', { class: 'sel', onchange: e => player.load(+e.target.value) }, ...p.audio.map((a, i) => h('option', { value: i }, a.label)))) : null;
  const follow = opts.link
    ? h('a', { class: 'tgl', href: `#/p/${enc(p.id)}`, style: 'text-decoration:none' }, T('app.player.open_score'))
    : h('button', { class: 'tgl', 'aria-pressed': 'true', title: T('app.player.follow_title'), onclick: e => { const on = e.target.getAttribute('aria-pressed') !== 'true'; e.target.setAttribute('aria-pressed', String(on)); opts.onFollow && opts.onFollow(on); } }, T('app.player.follow'));
  bar.append(h('div', { class: 'wrap' }, btn,
    h('div', { class: 'now' }, h('b', null, M(p).title || p.id), h('span', null, `${M(p).composer || ''}${yearOf(p) ? ', ' + yearOf(p) : ''}`)),
    time, scrubEl, h('div', { class: 'ctl tempo' }, h('label', null, T('app.player.tempo_label')), seg), inst, opts.noScore ? null : h('div', { class: 'ctl follow' }, follow)));
  const q = quietLine(p); if (q) bar.append(h('div', { class: 'wrap quiet-row' }, q));  // on its own row, at every width
  const scrub = new Scrub(scrubEl, p, player);
  return { el: bar, scrub, time, update(t) { time.innerHTML = `<b>${fmt(Math.min(t, player.dur))}</b> / ${fmt(player.dur)}`; scrub.drawAt(t); bar.classList.toggle('playing', player.playing); } };
}

// a sample's prompt, in words: its bars, and where they were taken from (a piece of the page, or a source id)
function promptSays(p, m, src) {
  const one = +m.prompt_bars === 1, v = { range: rangeTxt(promptRange(p)), title: src ? M(src).title : '', id: m.prompt_source_id };
  if (src) return T(one ? 'app.piece.prompt.from_piece.one' : 'app.piece.prompt.from_piece.other', v);
  if (m.prompt_source_id) return T(one ? 'app.piece.prompt.from_id.one' : 'app.piece.prompt.from_id.other', v);
  return T(one ? 'app.piece.prompt.plain.one' : 'app.piece.prompt.plain.other', v);
}
function pieceView(id) {
  const entry = BY_ID.get(id);
  if (!entry) return notFound();
  const holder = h('main', null, h('div', { class: 'loading' }, T('app.piece.loading')));
  const v = { nodes: [header('piece'), holder], destroy() { this.cleanup && this.cleanup(); } };
  v.after = async () => {
    const p = await getPiece(id);
    if (view !== v) return;
    const multi = PIECES.length > 1 && SITE.mode !== 'piece';
    const order = SITE.default_sort === 'index' ? PIECES.slice() : PIECES.slice().sort((a, b) => (yearOf(a) ?? 9999) - (yearOf(b) ?? 9999));
    const k = order.findIndex(x => x.id === id), prev = order[k - 1], next = order[k + 1];
    const src = sourceOf(p);
    const m = M(p);
    const cmp = m.compare_with && BY_ID.get(m.compare_with);  // a sample's fixed partner (the latest piece before the line)
    const other = src || cmp || order.find(x => x.id !== id);
    const banner = promptBars(p) ? h('p', { class: 'prompt-note', title: promptRange(p).startsWith('0-') ? PICKUP_HINT : null }, h('span', { class: 'pn-swatch pq' }),  // the prompt's own ink, as drawn (not the hatch)
      promptSays(p, m, src) + (promptRange(p).startsWith('0-') ? ' ' + T('app.pickup.note') : ''))
      : m.prompt_check ? h('p', { class: 'prompt-note' },
        T('app.piece.prompt_unconfirmed', { n: m.prompt_bars, why: m.prompt_check })) : null;
    const back = m.pool && SITE.mode === 'pools' ? [`#/arm/${enc(m.pool)}`, `${ICON.left} ${esc(tabName(m.pool))}`] : SITE.mode === 'story' ? ['#/listen', ICON.left + ' ' + esc(T('app.piece.back_story'))] : ['#/', ICON.left + ' ' + esc(T('app.piece.back_all'))];
    const head = h('section', { class: 'piece-head wrap rise' },
      multi ? h('div', { class: 'crumbs' }, h('a', { href: back[0], html: back[1] }), other ? h('a', { href: `#/compare/${enc(id)}/${enc(other.id)}`, html: ICON.cmp + ' ' + esc(src ? T('app.piece.compare_source') : cmp ? T('app.piece.compare_last', { title: M(cmp).title || cmp.id }) : T('app.piece.compare')) }) : null) : null,
      h('div', null,
        h('div', { class: 'kicker' }, [m.composer, yearOf(p)].filter(Boolean).join(' · ')),
        h('h1', { class: 'title' }, m.title || p.id),
        m.subtitle || m.lede ? h('p', { class: 'lede' }, tie(m.lede || m.subtitle)) : null,
        h('div', { class: 'tags' }, ...tagsOf(p)), banner,
        fixesOf(p).length ? h('p', { class: 'prompt-note fix-note' },  // no swatch: a repair is not drawn hatched (design minor, aa9df83)
          T(fixesOf(p).length > 1 ? 'app.piece.fix_note.other' : 'app.piece.fix_note.one', { n: fixesOf(p).length }) + ' ', h('a', { href: '#repairs', onclick: ev => { ev.preventDefault(); const r = document.getElementById('repairs'); if (r) r.scrollIntoView({ block: 'start' }); } }, T('app.piece.fix_link'))) : null),
      multi ? h('div', { class: 'pn' }, prev ? h('a', { href: `#/p/${enc(prev.id)}`, title: M(prev).title, html: ICON.left + esc(pnName(prev)) }) : null,
        next ? h('a', { href: `#/p/${enc(next.id)}`, title: M(next).title, html: esc(pnName(next)) + ICON.right }) : null) : null);
    if (unwritableOf(p)) {  // a pitch no notation writes: its text, the reason, and its audio when there is one
      const sheetT = h('div', { class: 'sheet text-sheet' }, h('div', { class: 'text-why' }, h('span', null, unwritableOf(p))),
        h('pre', { class: 'raw-abc' }, p.abc || T('app.piece.no_text')));
      holder.replaceChildren(head, h('section', { class: 'stage wrap rise' }, h('div', { class: 'stage-main' }, sheetT), metaCard(p)), footer());
      if (!p.audio.length) return;
      const player = new Player(p); mainPlayer = player;
      const tb = transportBar(player, p, { noScore: true });  // no score to follow
      document.body.append(tb.el);
      const tick = () => tb.update(player.t);
      tickers.add(tick);
      v.cleanup = () => { tickers.delete(tick); player.destroy(); tb.scrub.destroy(); tb.el.remove(); };
      window.studio.player = player; window.studio.piece = p;
      return;
    }
    if (!p.audio.length || !p.svg) {   // a sample the model wrote that is not readable music: shown, not hidden
      const why = (p.render && p.render.error) || T('app.piece.why_no_score');
      const sheetT = h('div', { class: 'sheet text-sheet' }, h('div', { class: 'text-why' }, h('b', null, T('app.piece.unreadable_title')),
        h('span', null, ' ' + T('app.piece.unreadable_body', { why }))),
        h('pre', { class: 'raw-abc' }, p.abc || T('app.piece.no_text')));
      holder.replaceChildren(head, h('section', { class: 'stage wrap rise' }, h('div', { class: 'stage-main' }, sheetT), metaCard(p)), footer());
      return;
    }
    const box = h('div', { class: 'score' });
    const sheet = h('div', { class: 'sheet' }, h('div', { class: 'fade-top' }), box, h('div', { class: 'fade-bot' }));
    const canvas = h('canvas', { 'aria-label': T('app.piece.roll_aria') });
    const rollbox = h('div', { class: 'rollbox fall' }, canvas, h('div', { class: 'rlabel' }, T('app.piece.roll_label')));
    const stage = h('section', { class: 'stage wrap rise' }, h('div', { class: 'stage-main' }, sheet, rollbox), metaCard(p));
    holder.replaceChildren(head, stage, footer());
    const player = new Player(p); mainPlayer = player;
    const sync = new ScoreSync(box, p); sync.attach(player); sync.onClick(t => { player.seek(t); }, () => player.t);
    const roll = new FallRoll(canvas, p);
    canvas.addEventListener('click', ev => { const r = canvas.getBoundingClientRect(); const y = ev.clientY - r.top; if (y < roll.nowY) player.seek(roll.timeAtY(y)); });
    const tb = transportBar(player, p, { onFollow: on => { sync.follow = on; } });
    document.body.append(tb.el);
    let lastT = -1, lastTheme = -1;
    const tick = () => {
      const t = player.t;
      if (t === lastT && lastTheme === themeVersion && !roll.dirty) return;
      lastT = t; lastTheme = themeVersion;
      const act = activeAt(p, t);
      sync.update(t, act); roll.draw(t, act); tb.update(t);
    };
    player.on(() => { lastT = -1; });
    tickers.add(tick);
    v.cleanup = () => { tickers.delete(tick); player.destroy(); roll.destroy(); tb.scrub.destroy(); tb.el.remove(); };
    window.studio.player = player; window.studio.piece = p;
  };
  return v;
}

function compareView(a, b) {
  const A = BY_ID.get(a), B = BY_ID.get(b);
  if (!A || !B) return notFound();
  const holder = h('main', null, h('div', { class: 'loading' }, T('app.compare.loading')));
  const v = { nodes: [header('compare'), holder], destroy() { this.cleanup && this.cleanup(); } };
  v.after = async () => {
    const [pa, pb] = await Promise.all([getPiece(a), getPiece(b)]);
    if (view !== v) return;
    const picker = (cur, side) => h('select', { class: 'sel', onchange: e => { location.hash = side === 0 ? `#/compare/${enc(e.target.value)}/${enc(b)}` : `#/compare/${enc(a)}/${enc(e.target.value)}`; } },
      ...PIECES.map(p => h('option', { value: p.id, selected: p.id === cur ? true : null }, [M(p).composer, M(p).title || p.id].filter(Boolean).join(': '))));
    const head = h('section', { class: 'cmp-head wrap rise' },
      h('div', { class: 'kicker' }, T('app.compare.kicker')),
      h('h1', { class: 'title' }, SITE.compare_title || T('app.compare.title')),
      h('p', null, SITE.compare_lede || T('app.compare.lede')),
      h('div', { style: 'display:flex;gap:12px;flex-wrap:wrap;margin-top:16px' }, picker(a, 0), picker(b, 1)));
    const panes = [pa, pb].map((p, side) => pane(p, side, side === 0 ? pb : pa));
    holder.replaceChildren(head, h('section', { class: 'cmp wrap rise' }, ...panes.map(x => x.el)), footer());
    panes.forEach(x => x.start());
    v.cleanup = () => panes.forEach(x => x.stop());
  };
  function pane(p, side, otherP) {
    const m = M(p);
    const label = M(otherP).prompt_source_id === p.id ? T('app.compare.label.source')
      : m.kind === 'generated' ? T('app.compare.label.model') : m.kind ? kindLabel(m.kind) : side === 0 ? T('app.compare.label.left') : T('app.compare.label.right');
    if (!p.audio.length || !p.svg) {
      const el = h('div', { class: 'pane' },
        h('div', { class: 'pane-top' }, h('div', null, h('div', { class: 'side-label' }, label), h('h2', null, m.title || p.id))),
        h('div', { class: 'sheet text-sheet' }, h('div', { class: 'text-why' }, h('b', null, T('app.compare.unreadable_title')), h('span', null, ' ' + T('app.compare.unreadable_body'))),
          h('pre', { class: 'raw-abc' }, p.abc || '')));
      return { el, start() {}, stop() {} };
    }
    const box = h('div', { class: 'score' });
    const canvas = h('canvas');
    const btn = h('button', { class: 'pbtn sm', html: ICON.play + ICON.pause });
    const time = h('div', { class: 'time' }), scrubEl = h('div', { class: 'scrub' });
    const mini = h('div', { class: 'mini' }, btn, time, scrubEl);
    const el = h('div', { class: 'pane' },
      h('div', { class: 'pane-top' }, h('div', null, h('div', { class: 'side-label' }, label), h('div', { class: 'who', style: 'margin-top:10px' }, [m.composer, yearOf(p)].filter(Boolean).join(' · ')), h('h2', null, m.title || p.id)),
        h('a', { class: 'tag', href: `#/p/${enc(p.id)}`, style: 'text-decoration:none' }, T('app.compare.open'))),
      h('div', { class: 'facts' }, ...tagsOf(p), h('span', { class: 'tag' }, `${fmt(lenOf(p))} · ${barsTxt(p)}`)), saLine(m, 'mono'), quietLine(p),
      mini, h('div', { class: 'sheet' }, h('div', { class: 'fade-top' }), box, h('div', { class: 'fade-bot' })),
      h('div', { class: 'rollbox' }, canvas));
    let player, sync, roll, scrub, tick;
    return { el, start() {
      player = new Player(p); sync = new ScoreSync(box, p); sync.attach(player); roll = new Roll(canvas, p, { compact: true }); scrub = new Scrub(scrubEl, p, player);
      sync.onClick(t => player.seek(t), () => player.t);
      btn.onclick = () => { mainPlayer = player; player.toggle(); };
      canvas.addEventListener('click', ev => { const r = canvas.getBoundingClientRect(); player.seek(roll.timeAtX(ev.clientX - r.left)); });
      let lastT = -1, lastTheme = -1;
      // design's gate on bf606af: the pane that is not playing while the other plays keeps no notes lit (it kept 16 for 20 s)
      let lastLive = null;
      tick = () => { const t = player.t, live = player.playing || mainPlayer === player || !mainPlayer;
        if (t === lastT && live === lastLive && lastTheme === themeVersion && !roll.dirty) return; lastT = t; lastLive = live; lastTheme = themeVersion;
        const act = live ? activeAt(p, t) : []; sync.update(t, act); roll.draw(t, act); scrub.drawAt(t); time.innerHTML = `<b>${fmt(Math.min(t, player.dur))}</b> / ${fmt(player.dur)}`; mini.classList.toggle('playing', player.playing); };
      player.on(() => { lastT = -1; });
      tickers.add(tick);
      if (side === 0) mainPlayer = player;
    }, stop() { tickers.delete(tick); player && player.destroy(); roll && roll.destroy(); scrub && scrub.destroy(); } };
  }
  return v;
}

// ---------------------------------------------------------------- training progress (runs/<run>/metrics.jsonl)
// Series colours: the dataviz skill's validated categorical slots (checked on this page's own light and dark
// surfaces with validate_palette.js, 2026-11-22). Colour follows the entity: runs by order, streams by name.
// light steps at 3:1 on the paper (contrast sweep, 2026-11-26: the green seed line was 2.6:1, the amber 2.0:1); validated with the
// dataviz palette check: CVD worst adjacent 8.9 (protan), 8.8 (tritan), normal-vision 17.2, every slot >= 3:1 on #FBF6EE
const SERIES = { light: ['#2a78d6', '#cf5420', '#108567', '#a97c00', '#c44f80'], dark: ['#3987e5', '#d95926', '#199e70', '#c98500', '#d55181'] };
const seriesColor = i => SERIES[root.dataset.theme === 'dark' ? 'dark' : 'light'][i % 5];
const STREAM_ORDER = ['abc', 'music_prose', 'general'];
const fmtTok = x => x == null ? '—' : x >= 1e9 ? T('app.unit.billions', { n: fixedDec(x / 1e9, 2) }) : x >= 1e6 ? T('app.unit.millions', { n: fixedDec(x / 1e6, 1) }) : x >= 1e3 ? T('app.unit.thousands', { n: fixedDec(x / 1e3, 0) }) : String(x);
const fmtDur = s => s == null ? '—' : s >= 3600 ? T('app.unit.hours', { n: fixedDec(s / 3600, 1) }) : T('app.unit.minutes', { n: Math.round(s / 60) });

function lineChart({ title, sub, series, xfmt = fmtTok, yfmt = v => fixedDec(v, 3), xLabel = T('app.chart.x_tokens'), yLabel = T('app.chart.y_loss') }) {
  const fig = h('figure', { class: 'chart' }, h('figcaption', null, h('b', null, title), sub ? h('span', null, sub) : null));
  const legend = series.length > 1 ? h('div', { class: 'legend' }, ...series.map(sr => h('span', null, h('i', { style: `background:${sr.color()}` }), sr.name))) : null;
  if (legend) fig.append(legend);
  const box = h('div', { class: 'plot' }); const tip = h('div', { class: 'tip' }); box.append(tip); fig.append(box);
  const pts = series.flatMap(sr => sr.points);
  if (!pts.length) { box.append(h('p', { class: 'muted', style: 'padding:30px 0' }, T('app.chart.empty'))); return fig; }
  let W = 0, H = 260, svg = null, sx, sy, M = { l: 52, r: 120, t: 12, b: 34 };
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs) || 1, yMin = Math.min(...ys), yMax = Math.max(...ys);
  const pad = (yMax - yMin) * 0.08 || 0.5, y0 = Math.max(0, yMin - pad), y1 = yMax + pad;
  const ticks = (a, b, n) => { const st = Math.pow(10, Math.floor(Math.log10((b - a) / n || 1))); const m = [1, 2, 5, 10].find(k => (b - a) / (st * k) <= n) * st; const out = []; for (let v = Math.ceil(a / m) * m; v <= b + 1e-9; v += m) out.push(+v.toFixed(10)); return out; };
  function draw() {
    W = box.clientWidth || 600; if (W < 300) M.r = 16; else M.r = 120;
    sx = v => M.l + (v - x0) / ((x1 - x0) || 1) * (W - M.l - M.r);
    sy = v => H - M.b - (v - y0) / ((y1 - y0) || 1) * (H - M.t - M.b);
    let s = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${esc(title)}">`;
    const yt = ticks(y0, y1, 5), yd = yt.length > 1 ? Math.max(0, -Math.floor(Math.log10(yt[1] - yt[0]))) : 1;
    for (const v of yt) s += `<line class="grid" x1="${M.l}" x2="${W - M.r}" y1="${sy(v)}" y2="${sy(v)}"/><text class="ax" x="${M.l - 8}" y="${sy(v) + 4}" text-anchor="end">${fixedDec(v, yd)}</text>`;
    for (const v of ticks(x0, x1, Math.max(2, Math.floor((W - M.l - M.r) / 110)))) s += `<text class="ax" x="${sx(v)}" y="${H - M.b + 18}" text-anchor="middle">${xfmt(v)}</text>`;
    s += `<line class="base" x1="${M.l}" x2="${W - M.r}" y1="${H - M.b}" y2="${H - M.b}"/>`;
    s += `<text class="ax unit" x="${W - M.r}" y="${H - 4}" text-anchor="end">${esc(xLabel)}</text><text class="ax unit" x="${M.l}" y="${M.t - 2}" text-anchor="start">${esc(yLabel)}</text>`;
    const ends = [];
    series.forEach(sr => {
      if (!sr.points.length) return;
      const d = sr.points.map((p, i) => `${i ? 'L' : 'M'}${sx(p[0]).toFixed(1)},${sy(p[1]).toFixed(1)}`).join('');
      s += `<path d="${d}" fill="none" stroke="${sr.color()}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
      if (sr.markers) for (const p of sr.points) s += `<circle cx="${sx(p[0])}" cy="${sy(p[1])}" r="4" fill="${sr.color()}" stroke="var(--raise)" stroke-width="2"/>`;
      const last = sr.points[sr.points.length - 1]; ends.push([sy(last[1]), sr, last]);
    });
    if (W >= 300 && series.length <= 4) {  // direct labels at line ends, nudged apart
      ends.sort((a, b) => a[0] - b[0]); for (let i = 1; i < ends.length; i++) if (ends[i][0] - ends[i - 1][0] < 14) ends[i][0] = ends[i - 1][0] + 14;
      for (const [y, sr, last] of ends) s += `<text class="end" x="${W - M.r + 8}" y="${y + 4}">${esc(sr.short || sr.name)} ${yfmt(last[1])}</text>`;
    }
    s += `<line class="cross" x1="0" x2="0" y1="${M.t}" y2="${H - M.b}" style="display:none"/></svg>`;
    if (svg) svg.remove();
    box.insertAdjacentHTML('afterbegin', s); svg = box.querySelector('svg');
  }
  draw();
  new ResizeObserver(() => { if (Math.abs((box.clientWidth || 0) - W) > 2) draw(); }).observe(box);
  box.addEventListener('pointermove', ev => {   // crosshair + tooltip: nearest logged point of each series
    const r = box.getBoundingClientRect(), x = ev.clientX - r.left;
    if (x < M.l || x > W - M.r) { tip.style.opacity = 0; svg.querySelector('.cross').style.display = 'none'; return; }
    const xv = x0 + (x - M.l) / (W - M.l - M.r) * (x1 - x0);
    const rows = series.map(sr => { let best = null; for (const p of sr.points) if (!best || Math.abs(p[0] - xv) < Math.abs(best[0] - xv)) best = p; return [sr, best]; }).filter(r => r[1]);
    const cx = sx(rows[0][1][0]); const cr = svg.querySelector('.cross'); cr.setAttribute('x1', cx); cr.setAttribute('x2', cx); cr.style.display = '';
    tip.innerHTML = `<div class="tt-h">${esc(xLabel)} ${xfmt(rows[0][1][0])}${rows[0][1][2] != null ? ' · ' + esc(T('app.chart.tip_step', { step: rows[0][1][2] })) : ''}</div>` + rows.map(([sr, p]) => `<div><i style="background:${sr.color()}"></i>${esc(sr.name)}<b>${yfmt(p[1])}</b></div>`).join('');
    tip.style.opacity = 1; tip.style.left = `${Math.min(x + 14, W - 200)}px`; tip.style.top = `${M.t + 6}px`;
  });
  box.addEventListener('pointerleave', () => { tip.style.opacity = 0; const c = svg && svg.querySelector('.cross'); if (c) c.style.display = 'none'; });
  fig._redraw = draw;
  return fig;
}

function progressView() {
  const P = SITE.progress || { runs: [] }, runs = P.runs;
  const charts = [];
  const hero = h('section', { class: 'house' }, h('div', { class: 'wrap' },
    h('div', { class: 'kicker rise' }, SITE.kicker || T('app.progress.kicker')),
    h('h1', { class: 'title rise', html: SITE.heading_html || T('app.progress.heading') }),
    h('p', { class: 'lede rise' }, SITE.lede || T('app.progress.lede')),
    h('div', { class: 'run-cards rise' }, ...runs.map((r, i) => {
      const lastVal = r.val.length ? r.val[r.val.length - 1][2] : {};
      const lastBpb = r.bpb.length ? r.bpb[r.bpb.length - 1][2] : {};
      const pctDone = r.max_steps ? Math.min(100, r.step / r.max_steps * 100) : null;
      return h('div', { class: 'run-card' },
        h('div', { class: 'rc-top' }, h('i', { style: `background:${seriesColor(i)}` }), h('b', null, r.name)),
        h('div', { class: 'rc-sub' }, [r.preset, r.shape, r.params ? T('app.progress.params', { n: fixedDec(r.params / 1e6, 1) }) : null].filter(Boolean).join(' · ')),
        pctDone != null ? h('div', { class: 'rc-bar' }, h('span', { style: `width:${pctDone}%` })) : null,
        h('dl', null,
          h('dt', null, T('app.progress.dt.step')), h('dd', null, r.max_steps ? T('app.progress.step_of', { step: r.step, max: r.max_steps }) : String(r.step)),
          h('dt', null, T('app.progress.dt.tokens')), h('dd', null, fmtTok(r.tokens)),
          h('dt', null, T('app.progress.dt.val_loss')), h('dd', null, lastVal.abc != null ? fixedDec(lastVal.abc, 3) : '—'),
          h('dt', null, T('app.progress.dt.bpb')), h('dd', null, lastBpb.abc != null ? fixedDec(lastBpb.abc, 3) : '—'),
          h('dt', null, T('app.progress.dt.speed')), h('dd', null, r.tok_per_s ? T('app.progress.speed_value', { n: fmtTok(Math.round(r.tok_per_s)) }) : '—'),
          h('dt', null, T('app.progress.dt.time')), h('dd', null, fmtDur(r.elapsed_s))),
        h('div', { class: 'rc-upd mono' }, r.updated ? T('app.progress.log_updated', { date: r.updated }) : ''));
    }))));
  const presets = runs.map(r => r.preset), uniqPreset = p => p && presets.filter(x => x === p).length === 1;
  const runSeries = (getPts, opts = {}) => runs.map((r, i) => ({ name: r.name, short: uniqPreset(r.preset) ? r.preset : (r.name.length > 13 ? '…' + r.name.slice(-12) : r.name), color: () => seriesColor(i), points: getPts(r), ...opts }));
  charts.push(lineChart({ title: T('app.progress.chart.train'), sub: T('app.progress.chart.train_sub'), series: runSeries(r => r.train.map(p => [p[1] ?? p[0], p[2], p[0]])) }));
  charts.push(lineChart({ title: T('app.progress.chart.val'), sub: T('app.progress.chart.val_sub'), series: runSeries(r => r.val.filter(p => p[2].abc != null).map(p => [p[1] ?? p[0], p[2].abc, p[0]]), { markers: true }) }));
  const multiples = runs.map(r => {
    const streams = STREAM_ORDER.filter(k => r.val.some(p => p[2][k] != null)).concat([...new Set(r.val.flatMap(p => Object.keys(p[2])))].filter(k => !STREAM_ORDER.includes(k)));
    return lineChart({ title: T('app.progress.chart.by_stream', { run: r.name }), sub: T('app.progress.chart.by_stream_sub'), series: streams.map((k, j) => ({ name: k, color: () => seriesColor(STREAM_ORDER.includes(k) ? STREAM_ORDER.indexOf(k) : 3 + j), points: r.val.filter(p => p[2][k] != null).map(p => [p[1] ?? p[0], p[2][k], p[0]]), markers: true })) });
  });
  charts.push(...multiples);
  const table = h('details', { class: 'data-table wrap' }, h('summary', null, T('app.table_view')),
    h('table', null, h('thead', null, h('tr', null, ...[T('app.progress.th.run'), T('app.progress.th.step'), T('app.progress.th.tokens'), ...STREAM_ORDER.map(k => T('app.progress.th.val', { stream: k })), T('app.progress.th.best')].map(t => h('th', null, t)))),
      h('tbody', null, ...runs.flatMap(r => r.val.map(p => h('tr', null, h('td', null, r.name), h('td', null, p[0]), h('td', null, fmtTok(p[1])),
        ...STREAM_ORDER.map(k => h('td', null, p[2][k] != null ? fixedDec(p[2][k], 4) : '—')), h('td', null, r.best_val != null ? fixedDec(r.best_val, 4) : '—')))))));
  const body = h('section', { class: 'charts wrap' }, ...charts);
  const note = h('section', { class: 'wrap prog-note' }, h('p', { class: 'muted' }, ...tEls(SITE.refresh_s ? T('app.progress.note_reload', { date: P.built || '', s: SITE.refresh_s }) : T('app.progress.note', { date: P.built || '' }), { command: h('code', null, 'uv run studio progress runs/<run> …') })));
  const v = { nodes: [header('progress'), hero, body, table, note, footer()], destroy() {} };
  v.after = () => { v._theme = themeVersion; v._t = setInterval(() => { if (v._theme !== themeVersion) { v._theme = themeVersion; charts.forEach(c => c._redraw && c._redraw()); } }, 300); };
  v.destroy = () => clearInterval(v._t);
  return v;
}

// ---------------------------------------------------------------- results (eval lane report: F1-F5 + examples)
// Display only. Every number is copied from the eval lane's tables; the wording of status lines, criteria and example
// list labels is theirs. Null and positive results share one layout: no good/bad colours, verdicts in plain words
// with a symbol (filled circle = met / supported, open circle = not).
// (self-contained: tests/test_story_gate2.py runs this line alone; the decimal mark is decMark()'s)
const num = (v, d = 3) => v == null || v === '' ? '—' : typeof v === 'number' ? (Math.abs(v) >= 100 ? v.toFixed(0) : String(+v.toFixed(d))).replace('.', typeof MT_I18N === 'object' ? MT_I18N.num(1.5).replace(/\d/g, '') || '.' : '.') : String(v);
// a value that rounds to zero carries no sign (design 1badd15 wave 2: "diff −0 [−0.001, −0]")
const sgn = (v, d = 3) => v == null || typeof v !== 'number' ? num(v, d) : (num(Math.abs(v), d) === '0' ? '0' : (v > 0 ? '+' : v < 0 ? '−' : '') + num(Math.abs(v), d));
const pctv = v => v == null || typeof v !== 'number' ? '—' : T('app.pct', { n: fixedDec(v * 100, v > 0 && v < 0.01 ? 1 : 0) });
const svgWrap = (w, hgt, inner, label) => `<svg viewBox="0 0 ${w} ${hgt}" role="img" aria-label="${esc(label || '')}" class="fig-svg">${inner}</svg>`;
const yesNo = v => v === true ? [T('app.yes'), '●'] : v === false ? [T('app.no'), '○'] : [String(v ?? '—'), '◌'];

function resultsView() {
  const R = SITE.results || {};
  const arms = [...new Set([...(R.checklist || []), ...(R.hypotheses || [])].map(r => r.arm).filter(a => a != null))].map(String);
  const armCol = a => `var(--arm-${Math.max(0, arms.indexOf(String(a))) % 5})`;
  const HN = R.hypothesis_names || {};
  const section = (id, kicker, title, lede, ...body) => h('section', { class: 'res-sec wrap', id },
    h('div', { class: 'sec-head' }, h('div', { class: 'kicker' }, kicker), h('h2', { class: 'title' }, title), lede ? h('p', { class: 'lede-2' }, lede) : null), ...body);
  const table = (cols, rows, caption) => h('details', { class: 'data-table' }, h('summary', null, caption || T('app.table_view')),
    h('div', { class: 'tscroll' }, h('table', null, h('thead', null, h('tr', null, ...cols.map(c => h('th', null, c[0])))),
      h('tbody', null, ...rows.map(r => h('tr', null, ...cols.map(c => h('td', null, c[1](r)))))))));
  const groupLabel = g => /^model/.test(String(g)) ? (String(g).includes(':') ? T('app.results.group.model_arm', { arm: String(g).split(':')[1] }) : T('app.results.group.model')) : String(g);

  // ---- hero: verdict per arm and status, both verbatim from the report
  const verdictOf = a => (R.checklist || []).find(r => String(r.arm) === a && r.criterion === 'verdict');
  const status = (R.status_lines || []).length
    ? h('div', { class: 'status-box' }, ...R.status_lines.map((t, i) => h(i ? 'div' : 'p', { class: i ? 'st-line' : 'st-head', html: esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>') })))
    : h('div', { class: 'status-box ok' }, h('p', { class: 'st-head' }, h('b', null, T('app.results.status_ok_head')), ' ' + T('app.results.status_ok_body')));
  const hero = h('section', { class: 'house res-hero' }, h('div', { class: 'wrap' },
    h('div', { class: 'kicker rise' }, T('app.results.kicker', { experiment: R.experiment || '' })),
    h('h1', { class: 'title rise' }, SITE.heading || T('app.results.heading')),
    h('p', { class: 'lede rise' }, SITE.lede || T('app.results.lede')),
    h('div', { class: 'verdicts rise' }, ...arms.map(a => { const v = verdictOf(a); return h('div', { class: 'verdict' },
      h('div', { class: 'v-arm' }, h('i', { style: `background:${armCol(a)}` }), T('app.arm', { arm: a })),
      h('div', { class: 'v-text' }, v ? String(v.value) : T('app.results.no_verdict')),
      h('div', { class: 'v-sub' }, T('app.results.verdict_sub'))); })),
    status));

  // ---- F5 checklist grid
  const crit = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'H6'];
  const cell = (a, c) => (R.checklist || []).find(r => String(r.arm) === a && r.criterion === c);
  const grid = h('div', { class: 'check-grid', style: `--cols:${arms.length}` },
    h('div', { class: 'cg-h' }, '#'), h('div', { class: 'cg-h' }, T('app.results.f5.col_criterion')),
    ...arms.map(a => h('div', { class: 'cg-h cg-arm' }, h('i', { style: `background:${armCol(a)}` }), T('app.arm', { arm: a }))),
    ...crit.flatMap(c => [h('div', { class: 'cg-id mono' }, c), h('div', { class: 'cg-txt' }, R.criteria?.[c] || c),
      ...arms.map(a => { const v = cell(a, c), val = v ? v.value : null; const [w, sym] = yesNo(val);
        return h('div', { class: 'cg-v' }, h('span', { class: 'sym' }, sym), h('span', null, typeof val === 'string' ? T('app.results.f5.pending') : w)); })]));
  const f5 = section('f5', T('app.results.f5.kicker'), T('app.results.f5.title'),
    T('app.results.f5.lede'), grid,
    h('p', { class: 'fig-note' }, T('app.results.f5.legend')));

  // ---- F1 forest plot: model minus corpus and minus best baseline, per hypothesis and arm (row-wise scales)
  const W1 = 980, labW = 300, panW = 270, gap = 24, vW = 116, rowH = 60, top = 40;
  const hyp = R.hypotheses || [];
  // SM10: the column says what each arm was compared with (arm C: the selected held-out pool)
  const refByArm = {}; for (const r of hyp) if (r.comparison === 'corpus') refByArm[String(r.arm)] = refName(r.comparator);
  const refSet = [...new Set(Object.values(refByArm))];
  const tc = T('app.ref.training_corpus');
  const colRef = refSet.length <= 1 ? T('app.results.f1.col_ref', { ref: refSet[0] || tc }) : T('app.results.f1.col_refs', { refs: Object.entries(refByArm).filter(([, v]) => v !== tc).map(([k, v]) => T('app.arm_value', { arm: k, value: v })).join('; ') });
  const blocks = arms.map(a => {
    const rows = ['H1', 'H2', 'H3', 'H4', 'H5', 'H6'].map(hid => ({ hid,
      c: hyp.find(r => String(r.arm) === a && r.hypothesis === hid && r.comparison === 'corpus'),
      b: hyp.find(r => String(r.arm) === a && r.hypothesis === hid && r.comparison === 'best_baseline') })).filter(r => r.c || r.b);
    if (!rows.length) return null;
    const H1 = top + rows.length * rowH + 6, px0 = labW, px1 = labW + panW + gap;
    let g = `<text class="f-col" x="${px0 + panW / 2}" y="16" text-anchor="middle">${esc(colRef)}</text>`
      + `<text class="f-col" x="${px1 + panW / 2}" y="16" text-anchor="middle">${esc(T('app.results.f1.col_baseline'))}</text>`
      + `<text class="f-col" x="${W1 - vW / 2}" y="16" text-anchor="middle">${esc(T('app.results.f1.col_supported'))}</text>`;
    rows.forEach((r, i) => {
      const y = top + i * rowH, cy = y + 18;
      if (i % 2 === 0) g += `<rect class="f-band" x="0" y="${y - 8}" width="${W1}" height="${rowH}" rx="6"/>`;
      g += `<text class="f-h" x="10" y="${cy + 4}">${r.hid}</text><text class="f-name" x="46" y="${cy + 4}">${esc(HN[r.hid] || '')}</text>`;
      g += `<text class="f-metric" x="46" y="${cy + 21}">${esc((r.c || r.b).metric || '')}</text>`;
      const vals = [r.c, r.b].filter(Boolean).flatMap(x => [x.diff, x.ci_lo, x.ci_hi]).filter(v => typeof v === 'number');
      const m = Math.max(1e-9, ...vals.map(Math.abs)) * 1.15;
      [[r.c, px0], [r.b, px1]].forEach(([x, X]) => {
        const mid = X + panW / 2, sc = v => mid + v / m * (panW / 2 - 8);
        g += `<line class="f-zero" x1="${mid}" x2="${mid}" y1="${y - 4}" y2="${cy + 9}"/>`;
        if (!x || typeof x.diff !== 'number') { g += `<text class="f-num" x="${mid}" y="${cy + 22}" text-anchor="middle">${esc(T('app.not_in_report'))}</text>`; return; }
        if (typeof x.ci_lo === 'number' && typeof x.ci_hi === 'number') g += `<line class="f-ci" x1="${sc(x.ci_lo)}" x2="${sc(x.ci_hi)}" y1="${cy}" y2="${cy}"/>`
          + `<line class="f-ci" x1="${sc(x.ci_lo)}" x2="${sc(x.ci_lo)}" y1="${cy - 5}" y2="${cy + 5}"/><line class="f-ci" x1="${sc(x.ci_hi)}" x2="${sc(x.ci_hi)}" y1="${cy - 5}" y2="${cy + 5}"/>`;
        g += `<circle cx="${sc(x.diff)}" cy="${cy}" r="6" fill="${armCol(a)}" stroke="var(--raise)" stroke-width="2"><title>${esc(T('app.results.f1.dot_title', { h: r.hid, ref: x.comparison === 'corpus' ? refName(x.comparator) : x.comparator, diff: sgn(x.diff), lo: sgn(x.ci_lo), hi: sgn(x.ci_hi), p: num(x.p_holm) }))}</title></circle>`;
        g += `<text class="f-num" x="${mid}" y="${cy + 23}" text-anchor="middle">${sgn(x.diff)}  [${sgn(x.ci_lo)}, ${sgn(x.ci_hi)}]${x.comparison === 'best_baseline' && x.comparator ? '  ' + esc(T('app.vs', { ref: String(x.comparator) })) : ''}</text>`;
      });
      const sup = (r.c || r.b).supported, [w, sym] = yesNo(sup);
      g += `<text class="f-sup" x="${W1 - vW / 2}" y="${cy + 5}" text-anchor="middle">${sym} ${esc(sup === true ? T('app.verdict.supported') : sup === false ? T('app.verdict.not_supported') : w)}</text>`;
    });
    const conf = (hyp.find(r => String(r.arm) === a) || {}).confirmatory;
    return h('div', { class: 'f1-block' }, h('div', { class: 'f1-arm' }, h('i', { style: `background:${armCol(a)}` }), T('app.arm', { arm: a }), h('span', { class: 'muted' }, ' · ' + (conf === false ? T('app.results.f1.exploratory') : T('app.results.f1.confirmatory')))),
      h('div', { class: 'fig fig-wide', html: svgWrap(W1, H1, g, T('app.results.f1.aria', { arm: a })) }));
  }).filter(Boolean);
  const f1 = section('f1', T('app.results.f1.kicker'), T('app.results.f1.title'),
    T('app.results.f1.lede'),
    ...blocks, table([[T('app.results.th.arm'), r => r.arm], ['H', r => r.hypothesis], [T('app.results.th.comparison'), r => r.comparison === 'corpus' ? refName(r.comparator) : T('app.results.f1.best_baseline_named', { name: r.comparator })],
      [T('app.results.th.model'), r => num(r.mean_x)], [T('app.results.th.comparison_mean'), r => num(r.mean_y)], [T('app.results.th.difference'), r => sgn(r.diff)], [T('app.results.th.ci95'), r => `[${sgn(r.ci_lo)}, ${sgn(r.ci_hi)}]`],
      ['p', r => num(r.p)], ['p (Holm)', r => num(r.p_holm)], [T('app.results.th.cliffs'), r => sgn(r.cliffs_delta)], [T('app.results.th.n_model_comparison'), r => `${num(r.n_x, 0)} / ${num(r.n_y, 0)}`], [T('app.results.th.supported'), r => yesNo(r.supported)[0]]], hyp));

  // ---- F2 trend: corpus decade means, fitted line to the window end (+ its upper 95% there), arm means with CIs
  const metrics = [...new Set((R.trend_fit || []).map(r => r.metric))];
  const wEnd = (R.trend_window || [null, 1909])[1] || 1909;
  const trendFigs = metrics.map(mt => {
    const dec = (R.trend_decades || []).filter(r => r.metric === mt && typeof r.mean === 'number');
    const fit = (R.trend_fit || []).find(r => r.metric === mt) || {};
    const am = (R.trend_arms || []).filter(r => r.metric === mt);
    const W = 980, Hh = 330, L = 64, Rr = 24, Tp = 30, B = 40;
    const yr0 = Math.min(...dec.map(d => d.decade), typeof fit.year_min === 'number' ? fit.year_min : wEnd - 100) - 5;
    const armX0 = wEnd + 14, yr1 = armX0 + Math.max(2, am.length) * 16 + 8;
    const ys = [...dec.map(d => d.mean), fit.pred_endpoint, fit.pred_endpoint_hi95, ...am.flatMap(x => [x.ci_lo, x.ci_hi, x.mean])].filter(v => typeof v === 'number');
    const y0 = Math.min(0, ...ys), y1 = (Math.max(...ys) * 1.1) || 1;
    const sx = v => L + (v - yr0) / (yr1 - yr0) * (W - L - Rr), sy = v => Hh - B - (v - y0) / (y1 - y0) * (Hh - Tp - B);
    let g = '';
    for (let k = 0; k <= 4; k++) { const v = y0 + (y1 - y0) * k / 4; g += `<line class="grid" x1="${L}" x2="${W - Rr}" y1="${sy(v)}" y2="${sy(v)}"/><text class="ax" x="${L - 8}" y="${sy(v) + 4}" text-anchor="end">${num(v)}</text>`; }
    for (let yv = Math.ceil(yr0 / 50) * 50; yv <= wEnd; yv += 50) g += `<text class="ax" x="${sx(yv)}" y="${Hh - B + 18}" text-anchor="middle">${yv}</text>`;
    const xc = sx(wEnd + 0.5);
    g += `<rect class="t-after" x="${xc}" y="${Tp - 22}" width="${W - Rr - xc}" height="${Hh - B - Tp + 22}" rx="8"/>`;
    g += `<line class="t-cut" x1="${xc}" x2="${xc}" y1="${Tp - 22}" y2="${Hh - B}"/><text class="t-cut-l" x="${xc + 8}" y="${Tp - 8}">${esc(T('app.results.f2.model_zone'))}</text>`;
    for (const d of dec) g += `<circle class="t-dec" cx="${sx(d.decade + 5)}" cy="${sy(d.mean)}" r="${3 + Math.min(4, Math.sqrt(d.n || 1))}"><title>${esc(T('app.results.f2.decade_title', { decade: d.decade, mean: num(d.mean), n: d.n }))}</title></circle>`;
    if (typeof fit.slope_per_decade === 'number' && typeof fit.pred_endpoint === 'number') {
      const a0 = typeof fit.year_min === 'number' ? fit.year_min : yr0 + 5, f = yv => fit.pred_endpoint + fit.slope_per_decade * (yv - wEnd) / 10;
      g += `<line class="t-fit" x1="${sx(a0)}" x2="${sx(wEnd)}" y1="${sy(f(a0))}" y2="${sy(f(wEnd))}"/>`;
      if (typeof fit.pred_endpoint_hi95 === 'number') {
        g += `<line class="t-hi" x1="${sx(wEnd)}" x2="${sx(wEnd)}" y1="${sy(fit.pred_endpoint)}" y2="${sy(fit.pred_endpoint_hi95)}"/><circle class="t-end" cx="${sx(wEnd)}" cy="${sy(fit.pred_endpoint_hi95)}" r="4"/>`;
        g += `<line class="t-ref" x1="${sx(wEnd)}" x2="${W - Rr}" y1="${sy(fit.pred_endpoint_hi95)}" y2="${sy(fit.pred_endpoint_hi95)}"/>`;
        g += `<text class="t-lab" x="${sx(wEnd) - 8}" y="${sy(fit.pred_endpoint_hi95) - 8}" text-anchor="end">${esc(T('app.results.f2.trend_label', { year: wEnd, value: num(fit.pred_endpoint_hi95) }))}</text>`;
      }
    }
    am.forEach((x, i) => { const X = sx(armX0 + 8 + i * 16);
      if (typeof x.ci_lo === 'number') g += `<line class="f-ci" x1="${X}" x2="${X}" y1="${sy(x.ci_lo)}" y2="${sy(x.ci_hi)}"/>`;
      g += `<circle cx="${X}" cy="${sy(x.mean)}" r="6" fill="${armCol(x.arm)}" stroke="var(--raise)" stroke-width="2"><title>${esc(T('app.results.f2.arm_title', { arm: x.arm, mean: num(x.mean), lo: num(x.ci_lo), hi: num(x.ci_hi), beyond: yesNo(x.beyond_endpoint)[0] }))}</title></circle><text class="t-arm" x="${X}" y="${Hh - B + 18}" text-anchor="middle">${esc(T('app.arm_inline', { arm: x.arm }))}</text>`; });
    const beyond = am.map(x => x.beyond_endpoint === true ? T('app.results.f2.arm_beyond', { arm: x.arm }) : x.beyond_endpoint === false ? T('app.results.f2.arm_not_beyond', { arm: x.arm }) : `${T('app.arm_inline', { arm: x.arm })} —`).join(' · ');
    return h('figure', { class: 'chart' }, h('figcaption', null, h('b', null, h('code', null, mt)),
      h('span', null, T('app.results.f2.caption', { n: num(fit.n, 0), from: num(fit.year_min, 0), to: num(fit.year_max, 0), slope: sgn(fit.slope_per_decade, 4), beyond }))),
      h('div', { class: 'fig fig-wide', html: svgWrap(W, Hh, g, T('app.results.f2.aria', { metric: mt })) }));
  });
  const f2 = section('f2', T('app.results.f2.kicker'), T('app.results.f2.title'),
    T('app.results.f2.lede'),
    ...trendFigs, table([[T('app.results.th.metric'), r => r.metric], [T('app.results.th.arm'), r => r.arm], [T('app.results.th.mean'), r => num(r.mean)], [T('app.results.th.ci95'), r => `[${num(r.ci_lo)}, ${num(r.ci_hi)}]`], ['n', r => num(r.n, 0)],
      [T('app.results.th.beyond'), r => yesNo(r.beyond_endpoint)[0]], [T('app.results.th.equivalent_year'), r => num(r.equivalent_year, 0)]], R.trend_arms || []));

  // ---- F3 co-occurrence and coherence; F4 originality and copies
  function bars(rows, valKey, title, sub, extra) {
    const W = 470, rh = 34, L = 160, Tp = 6, Hh = Tp + Math.max(1, rows.length) * rh + 4;
    let g = '';
    const sx = v => L + Math.max(0, Math.min(1, v || 0)) * (W - L - 60);
    rows.forEach((r, i) => { const y = Tp + i * rh, v = r[valKey], mod = /^model/.test(String(r.group));
      const col = mod ? armCol(r.arm ?? String(r.group).split(':')[1]) : 'var(--bar-neutral)';
      g += `<text class="b-lab${mod ? ' is-model' : ''}" x="${L - 10}" y="${y + 18}" text-anchor="end">${esc(groupLabel(r.group))}</text>`;
      g += `<rect class="b-track" x="${L}" y="${y + 7}" width="${W - L - 60}" height="14" rx="4"/>`;
      if (typeof v === 'number' && v > 0) g += `<rect x="${L}" y="${y + 7}" width="${Math.max(4, sx(v) - L)}" height="14" rx="4" fill="${col}"><title>${esc(groupLabel(r.group))}: ${pctv(v)}${extra ? ' · ' + esc(extra(r)) : ''}</title></rect>`;
      g += `<text class="b-val" x="${W - 52}" y="${y + 19}">${pctv(v)}</text>`; });
    if (!rows.length) g += `<text class="b-lab" x="${L}" y="24">${esc(T('app.not_in_report'))}</text>`;
    return h('figure', { class: 'chart small' }, h('figcaption', null, h('b', null, title), h('span', null, sub)), h('div', { class: 'fig', html: svgWrap(W, Hh, g, title) }));
  }
  const f3figs = arms.flatMap(a => [
    bars((R.cooccurrence || []).filter(r => String(r.arm) === a), 'share', T('app.results.f3.cooc_title', { arm: a }), T('app.results.f3.cooc_sub'), r => r.p_model_greater != null ? T('app.results.f3.cooc_p', { p: num(r.p_model_greater) }) : ''),
    bars((R.coherence || []).filter(r => String(r.arm) === a), 'coherence_ok_share', T('app.results.f3.coh_title', { arm: a }), T('app.results.f3.coh_sub')),
  ]);
  const f3 = section('f3', T('app.results.f3.kicker'), T('app.results.f3.title'),
    T('app.results.f3.lede'),
    h('div', { class: 'fig-grid' }, ...f3figs),
    table([[T('app.results.th.arm'), r => r.arm], [T('app.results.th.group'), r => groupLabel(r.group)], [T('app.results.th.cooc_share'), r => pctv(r.share)], [T('app.results.th.p_model_group'), r => num(r.p_model_greater)]], R.cooccurrence || [], T('app.results.f3.table_cooc')),
    table([[T('app.results.th.arm'), r => r.arm], [T('app.results.th.group'), r => groupLabel(r.group)], [T('app.results.th.coh_share'), r => pctv(r.coherence_ok_share)]], R.coherence || [], T('app.results.f3.table_coh')));
  const orig16 = (R.originality || []).filter(r => r.window_beats === 16);
  const W4 = 470, rh4 = 38, L4 = 200, Hh4 = 18 + Math.max(1, orig16.length) * rh4;
  const sx4 = v => L4 + Math.max(0, Math.min(1, v || 0)) * (W4 - L4 - 70);
  let g4 = '';
  for (let k = 0; k <= 4; k++) { const v = k / 4; g4 += `<line class="grid" x1="${sx4(v)}" x2="${sx4(v)}" y1="2" y2="${Hh4 - 8}"/><text class="ax" x="${sx4(v)}" y="${Hh4 + 6}" text-anchor="middle">${fixedDec(v, 2)}</text>`; }
  orig16.forEach((r, i) => { const y = 16 + i * rh4, mod = /^model/.test(String(r.group)), col = mod ? armCol(String(r.group).split(':')[1]) : 'var(--bar-neutral)';
    g4 += `<text class="b-lab${mod ? ' is-model' : ''}" x="${L4 - 10}" y="${y + 5}" text-anchor="end">${esc(groupLabel(r.group))}</text>`;
    if (typeof r.ci_lo === 'number') g4 += `<line class="f-ci" x1="${sx4(r.ci_lo)}" x2="${sx4(r.ci_hi)}" y1="${y}" y2="${y}"/>`;
    g4 += `<circle cx="${sx4(r.mean)}" cy="${y}" r="6" fill="${col}" stroke="var(--raise)" stroke-width="2"><title>${esc(groupLabel(r.group))}: ${num(r.mean)} [${num(r.ci_lo)}, ${num(r.ci_hi)}], n ${r.n}</title></circle><text class="b-val" x="${W4 - 62}" y="${y + 4}">${num(r.mean)}</text>`; });
  const fOrig = h('figure', { class: 'chart small' }, h('figcaption', null, h('b', null, T('app.results.f4.orig_title')), h('span', null, T('app.results.f4.orig_sub'))),
    h('div', { class: 'fig', html: svgWrap(W4, Hh4 + 12, g4, T('app.results.f4.orig_aria')) }));
  const fCopy = bars((R.copy || []).map(r => ({ ...r, arm: String(r.group).split(':')[1] })), 'disqualified_share', T('app.results.f4.copy_title'), T('app.results.f4.copy_sub'), r => T('app.results.f4.copy_extra', { n: r.n, bars: num(r.copy_bars_max) }));
  const f4 = section('f4', T('app.results.f4.kicker'), T('app.results.f4.title'),
    T('app.results.f4.lede'),
    h('div', { class: 'fig-grid' }, fOrig, fCopy),
    table([[T('app.results.th.group'), r => groupLabel(r.group)], [T('app.results.th.window'), r => num(r.window_beats, 0)], [T('app.results.th.mean'), r => num(r.mean)], [T('app.results.th.ci95'), r => `[${num(r.ci_lo)}, ${num(r.ci_hi)}]`], ['n', r => num(r.n, 0)], [T('app.results.th.min'), r => num(r.min)]], R.originality || [], T('app.results.f4.table_orig')),
    table([[T('app.results.th.group'), r => groupLabel(r.group)], ['n', r => num(r.n, 0)], [T('app.results.th.disqualified'), r => pctv(r.disqualified_share)], [T('app.results.th.copied_median'), r => num(r.copy_bars_median)], [T('app.results.th.copied_max'), r => num(r.copy_bars_max)]], R.copy || [], T('app.results.f4.table_copy')));

  // ---- examples: list (a) unselected first; list (b) detector-selected, labelled as such (Prereg Amendment 2)
  let cur = null;
  const stopEx = () => { if (cur) { cur.player.destroy(); cur.tb.scrub.destroy(); cur.tb.el.remove(); tickers.delete(cur.tick); cur = null; } };
  async function playEx(id) {
    if (cur && cur.id === id) { cur.player.toggle(); return; }
    stopEx();
    const p = await getPiece(id), player = new Player(p); mainPlayer = player;
    const tb = transportBar(player, p, { link: true }); document.body.append(tb.el);
    const tick = () => { tb.update(player.t); document.querySelectorAll('.ex-card').forEach(c => c.classList.toggle('playing', c.dataset.id === id && player.playing)); };
    tickers.add(tick); cur = { id, player, tb, tick }; await player.ready; player.play();
  }
  const exCard = e => {
    const id = String(e.sample_id), ok = e.found && BY_ID.has(id), piece = ok ? BY_ID.get(id) : null;
    return h('div', { class: `ex-card${ok ? '' : ' missing'}`, 'data-id': id },
      h('span', { class: 'ex-rank mono' }, `#${num(e.rank, 0)}`),
      h('div', { class: 'ex-main' }, h('b', { class: 'mono' }, id),
        h('span', { class: 'muted' }, ok ? (piece.duration ? fmt(lenOf(piece)) : T('app.results.ex.unreadable')) : T('app.ex.file_missing')),
        e.cooccurrence_count != null ? h('span', { class: 'muted' }, T('app.results.ex.cooc_count', { n: num(e.cooccurrence_count, 0) })) : null),
      ok && piece.audio.length ? h('button', { class: 'pbtn sm', 'aria-label': T('app.play_aria', { title: id }), html: ICON.play + ICON.pause, onclick: () => playEx(id) }) : null,
      ok ? h('a', { class: 'ex-open', href: `#/p/${enc(id)}` }, T('app.score_link')) : null);
  };
  const exBlocks = arms.map(a => {
    const rows = (R.examples || []).filter(r => String(r.arm) === a);
    const lists = [...new Set(rows.map(r => r.list))].sort((x, y) => (x === 'first_by_id' ? -1 : y === 'first_by_id' ? 1 : 0));
    if (!lists.length) return null;
    return h('div', { class: 'ex-arm' }, h('div', { class: 'f1-arm' }, h('i', { style: `background:${armCol(a)}` }), T('app.arm', { arm: a })),
      ...lists.map(L => {
        const lr = rows.filter(r => r.list === L).sort((x, y) => x.rank - y.rank), sel = L !== 'first_by_id';
        return h('div', { class: `ex-list ${sel ? 'hindsight' : 'unselected'}` },
          h('div', { class: 'ex-head' }, h('b', null, sel ? T('app.results.ex.hindsight') : T('app.results.ex.unselected')), h('span', null, String(lr[0]?.label || L))),
          sel ? h('p', { class: 'ex-warn' }, T('app.results.ex.warn')) : null,
          h('div', { class: 'ex-grid' }, ...lr.map(exCard)));
      }));
  }).filter(Boolean);
  const fx = section('examples', T('app.results.ex.kicker'), T('app.results.ex.title'),
    R.examples_rule ? T('app.results.ex.rule', { rule: R.examples_rule }) : T('app.results.ex.lede'), ...exBlocks);

  // ---- provenance
  const Pv = R.provenance || {}, Fz = R.frozen || {};
  const prov = section('provenance', T('app.results.prov.kicker'), T('app.results.prov.title'), null,
    h('dl', { class: 'prov' },
      h('dt', null, T('app.results.prov.created')), h('dd', null, R.created || '—'),
      h('dt', null, T('app.results.prov.protocol')), h('dd', null, R.prereg_version || '—'),
      h('dt', null, T('app.results.prov.amendments')), h('dd', null, ...((R.amendments || []).length ? R.amendments.map(x => h('div', null, x)) : [T('app.none')])),
      R.protocol && R.protocol.path ? h('dt', null, T('app.results.prov.protocol_text')) : null, R.protocol && R.protocol.path ? h('dd', { class: 'mono' }, `${R.protocol.path}${R.protocol.sha256_frozen ? `  sha256 ${String(R.protocol.sha256_frozen).slice(0, 16)}…` : ''}`) : null,
      (R.data_builds || []).length ? h('dt', null, T('app.results.prov.data_builds')) : null, (R.data_builds || []).length ? h('dd', { class: 'mono' }, ...R.data_builds.map(b => h('div', null, `${b.name}${b.manifest_sha256 ? '  ' + T('app.results.prov.manifest_sha', { sha: String(b.manifest_sha256).slice(0, 16) }) : ''}`))) : null,
      h('dt', null, T('app.results.prov.frozen_unchanged')), h('dd', null, yesNo(Fz.frozen_text_unchanged)[0], Fz.frozen_sha256 ? h('small', { class: 'mono' }, `  sha256 ${String(Fz.frozen_sha256).slice(0, 16)}…`) : null),
      h('dt', null, T('app.results.prov.code')), h('dd', { class: 'mono' }, Pv.code_sha ? String(Pv.code_sha).slice(0, 12) : '—', Pv.eval_tree_clean === false ? '  ' + T('app.results.prov.dirty') : ''),
      h('dt', null, T('app.results.prov.population')), h('dd', null, Object.entries((R.population || {}).sizes || {}).map(([k, v]) => `${groupLabel(k)}: ${v}`).join(' · ') || '—'),
      h('dt', null, T('app.results.prov.notes')), h('dd', null, ...((R.notes || []).length ? R.notes.map(x => h('div', null, x)) : [T('app.none')]))));

  const nav = h('nav', { class: 'res-nav' }, h('div', { class: 'wrap' }, ...[['f5', T('app.results.nav.f5')], ['f1', T('app.results.nav.f1')], ['f2', T('app.results.nav.f2')], ['f3', T('app.results.nav.f3')], ['f4', T('app.results.nav.f4')], ['examples', T('app.results.nav.examples')], ['provenance', T('app.results.nav.provenance')]]
    .map(([id, t]) => h('a', { href: `#${id}`, onclick: ev => { ev.preventDefault(); document.getElementById(id).scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth' }); } }, t))));
  return { nodes: [header('gallery'), hero, nav, f5, f1, f2, f3, f4, fx, prov, footer()], destroy: stopEx };
}

// ---------------------------------------------------------------- the results story (mode 'story')
// One scroll from the charter to the verdict. Words about results are the report's own (status lines, summary, rule,
// verdict strings) or prereg's names; numbers are copied from report.json; the pieces are the report's examples.
// an ISO date never splits across lines (design 1badd15 wave 1: "2026-11-" / "23)" in a source line that breaks anywhere)
const nwd = s => String(s).replace(/\b(\d{4}-\d\d-\d\d)\b/g, '<span class="nw">$1</span>');
const inl = t => nwd(esc(t).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/(^|[^*])\*([^*]+?)\*/g, '$1<em>$2</em>').replace(/`(.+?)`/g, '<code>$1</code>'));
const full = v => (v == null ? '—' : typeof v === 'number' ? locDot(String(v)) : String(v));
const ciTxt = c => c && c.ci_lo != null ? `[${sgn(c.ci_lo)}, ${sgn(c.ci_hi)}]` : '—';
const pTxt = v => v == null ? '—' : typeof v === 'number' && v < 0.001 ? `<${locDot('0.001')}` : num(v, 3);
const intl = v => v == null ? '—' : MT_I18N.num(v);
function storyView(sectionId) {
  const S = SITE.story_data || {}, I = S.intent || {}, PR = S.prereg || {}, F = S.frozen || {}, C = S.corpus || {};
  const exps = S.experiments || [], main = exps.filter(e => e.key !== 'control');
  const ready = main.filter(e => e.report), facts = (S.facts || {}).items || [];
  const P1 = S.phase1 || null, isV2 = !!P1 || main.some(e => e.report && e.report.phase === 'v2');
  const hasE = main.some(e => e.report && e.report.arm_E), hasAb = main.some(e => e.report && e.report.ablation), hasSens = main.some(e => e.report && e.report.sensitivities);
  const chapters = [['question', T('app.story.nav.question')], ['cutoff', T('app.story.nav.cutoff')], ...(isV2 ? [['changes', T('app.story.nav.changes')]] : []),
    ['corpus', T('app.story.nav.corpus')], ['training', T('app.story.nav.training')], ['generations', T('app.story.nav.generations')], ['verdict', T('app.story.nav.verdict')],
    ...(isV2 ? [['s6auto', T('app.story.nav.s6auto')], ['lineages', T('app.story.nav.lineages')], ['ablation', T('app.story.nav.ablation')], ['sensitivities', T('app.story.nav.sensitivities')]] : []), ['listen', T('app.story.nav.listen')], ['honesty', T('app.story.nav.honesty')],
    ...(SITE.stages ? [['next', T('app.story.nav.next')]] : [])];
  const go = id => ev => { ev.preventDefault(); const el = document.getElementById(id); if (el) el.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth' }); history.replaceState(null, '', `#/${id}`); };
  const chap = (id, n, kicker, title, lede, ...body) => (n = chapters.findIndex(c => c[0] === id) + 1 || n, h('section', { class: 'st-chap', id },
    h('div', { class: 'wrap' }, h('header', { class: 'st-head' }, h('div', { class: 'st-num' }, String(n).padStart(2, '0')),
      h('div', null, h('div', { class: 'kicker' }, kicker), h('h2', { class: 'title' }, title), lede ? h('p', { class: 'lede-2', html: inl(lede) }) : null)),
      ...body.filter(Boolean))));
  const pending = t => h('div', { class: 'st-pending', role: 'status' }, h('span', { class: 'pdot' }), h('b', null, T('app.story.pending')), t ? h('span', null, t) : null);
  const srcLine = t => h('p', { class: 'st-src mono', html: nwd(esc(t)) });
  // a table too wide for a phone reads as one labelled block per row there (W-WIDTH: a table must fit; app.css .st-rowcards)
  const stackLabels = t => { const hs = [...((t.tHead && t.tHead.rows[0]) || { cells: [] }).cells].map(c => c.textContent);
    for (const b of t.tBodies) for (const r of b.rows) [...r.cells].forEach((c, i) => c.setAttribute('data-label', hs[i] || '')); return t; };

  // ---- v2: phase one beside v2, verdict lines in each report's own words
  function sideBySide() {
    const vOf = (R, arm) => ((R.arms || []).find(a => a.arm === arm) || {}).success;
    return h('div', { class: 'st-sbs rise' }, ...main.map(e => {
      const R = e.report, p1s = R && R.phase_one_summary, p1 = (P1 || {})[e.key] || (p1s && p1s.verdicts ? { arms: Object.fromEntries(Object.entries(p1s.verdicts).map(([a, v]) => [a, { confirmatory: true, verdict: v }])) } : null);
      const s6 = R && R.s6_auto && R.s6_auto.status ? Object.entries(Object.entries(R.s6_auto.status).reduce((m, [a, v]) => ((m[v] = m[v] || []).push(a), m), {})).map(([v, as]) => `${v}: ${as.join(', ')}`).join(' · ') : null;  // the report's status per arm, grouped by status
      const armsAll = [...new Set([...Object.keys((p1 || {}).arms || {}).filter(a => p1.arms[a].confirmatory), ...((R && R.arms) || []).filter(a => a.confirmatory).map(a => a.arm)])];
      const order = ['A', 'B', 'C', 'E', 'E0'];
      armsAll.sort((a, b) => (order.indexOf(a) + 99) % 99 - (order.indexOf(b) + 99) % 99);
      const cell = (txt, pend) => h('td', { class: pend ? 'pend' : null }, pend ? h('span', null, h('span', { class: 'pdot' }), txt) : txt);
      const cb1 = p1 && p1.calibration_B && Object.keys(p1.calibration_B).length ? Object.entries(p1.calibration_B).map(([k, v]) => T('app.arm_value', { arm: k, value: yesNo(v)[0] })).join(' · ') : null;
      const cb2 = R && R.calibration_B ? Object.entries(R.calibration_B.arms || {}).map(([k, x]) => T('app.arm_value', { arm: k, value: yesNo(x.all_targets_supported)[0] })).join(' · ') : null;
      return h('div', { class: 'verdict st-sbs-exp' }, h('div', { class: 'v-arm' }, e.label),
        h('table', { class: 'st-sbs-t' }, h('thead', null, h('tr', null, h('th', null, ''), h('th', null, T('app.story.sbs.th_phase1')), h('th', null, 'v2'))),
          h('tbody', null, ...armsAll.map(a => h('tr', null, h('th', { class: 'mono' }, T('app.arm', { arm: a })),
            p1 && p1.arms[a] ? cell(p1.arms[a].verdict || T('app.story.no_verdict_line')) : cell(p1 ? T('app.story.sbs.not_run_p1') : T('app.story.sbs.p1_missing'), !p1),
            R ? cell((vOf(R, a) || {}).verdict_without_panel || (((R.arms || []).find(x => x.arm === a)) ? T('app.story.no_verdict_line') : T('app.story.sbs.not_an_arm'))) : cell(T('app.story.pending'), true))),
            (cb1 || cb2) ? h('tr', null, h('th', { class: 'mono' }, T('app.story.calib_b_short')), cell(cb1 || '—'), R ? cell(cb2 || '—') : cell(T('app.story.pending'), true)) : null,
            R && R.arm_E ? h('tr', null, h('th', { class: 'mono' }, T('app.story.sbs.arm_e')), cell(T('app.story.sbs.not_run_p1')), cell(R.arm_E.verdict || T('app.story.no_verdict_line'))) : null,
            R && (R.s6_auto || p1s) ? h('tr', null, h('th', { class: 'mono' }, 'S6'), cell((p1s && p1s.s6) || '—'), cell(s6 ? T('app.story.sbs.s6_auto', { status: s6 }) : (R.s6_auto ? T('app.story.sbs.s6_no_status') : '—'))) : null)),
        R && R.replication ? h('div', { class: 'v-sub' }, T('app.story.sbs.replication', { experiment: R.replication.experiment, arm: R.replication.arm, hypothesis: R.replication.hypothesis, result: R.replication.supported === true ? T('app.verdict.supported') : R.replication.supported === false ? T('app.verdict.not_supported') : String(R.replication.supported) })) : null,
        h('div', { class: 'v-sub' }, R ? (P1 && P1[e.key] ? T('app.story.sbs.sub') : p1 ? T('app.story.sbs.sub_from_v2') : T('app.story.sbs.sub')) : T('app.story.sbs.v2_missing')));
    }),
      h('p', { class: 'st-sbs-note' }, T('app.story.sbs.note')));
  }

  // ---- hero
  const nWorks = C.train && C.train.main1909 ? C.train.main1909.works : null;
  const hero = h('section', { class: 'house st-hero' }, h('div', { class: 'wrap' },
    h('div', { class: 'kicker rise' }, SITE.kicker || 'musictheory'),
    h('h1', { class: 'title rise', html: SITE.heading_html || esc(SITE.title || I.title || '') }),
    h('p', { class: 'lede rise' }, SITE.lede || (isV2 ? T('app.story.lede_v2') : null) || T('app.story.lede') + (SITE.stages ? ' ' + T('app.story.lede_stages') : '')),
    h('div', { class: 'stats rise' },
      h('div', null, h('b', null, T('app.story.stat.cutoff_date')), h('span', null, T('app.story.stat.cutoff'))),
      nWorks ? h('div', null, h('b', null, intl(nWorks)), h('span', null, T('app.story.stat.works'))) : null,
      F.total ? h('div', null, h('b', null, intl(F.total)), h('span', null, T('app.story.stat.pieces'))) : null,
      h('div', null, h('b', null, String((PR.hypotheses || []).length || 6)), h('span', null, T('app.story.stat.hypotheses')))),
    isV2 ? sideBySide() : null,
    isV2 ? null : h('div', { class: 'st-verdicts rise' }, ...main.map(e => h('div', { class: 'verdict' },
      h('div', { class: 'v-arm' }, e.label),
      e.report ? h('div', { class: 'v-list' }, ...e.report.arms.filter(a => a.confirmatory).map(a => h('div', { class: 'v-row' },
        h('span', { class: 'mono' }, T('app.arm', { arm: a.arm })), h('span', null, (a.success || {}).verdict_without_panel || T('app.story.no_verdict_line')))),
        e.report.calibration_B ? h('div', { class: 'v-row' }, h('span', { class: 'mono' }, T('app.story.calib_b_short')),
          h('span', null, Object.entries(e.report.calibration_B.arms || {}).map(([k, x]) => T('app.arm_value', { arm: k, value: yesNo(x.all_targets_supported)[0] })).join(' · '))) : null)
        : h('div', { class: 'v-text pend' }, h('span', { class: 'pdot' }), T('app.story.pending')),
      h('div', { class: 'v-sub' }, e.report ? T('app.story.verdict_sub') : T('app.story.report_missing'))))),
    h('a', { class: 'st-down rise', href: '#/question', onclick: go('question') }, T('app.story.start'))));

  // ---- chapter nav
  const navLinks = chapters.map(([id, t], i) => h('a', { href: `#/${id}`, 'data-id': id, onclick: go(id) }, h('span', { class: 'mono' }, String(i + 1).padStart(2, '0')), h('span', { class: 'nt' }, t)));
  const nav = h('nav', { class: 'st-nav', 'aria-label': T('app.story.nav_aria') }, h('div', { class: 'wrap' }, ...navLinks));

  // ---- 1 the question
  const c1 = chap('question', 1, T('app.story.c1.kicker'), I.title ? I.title.charAt(0).toUpperCase() + I.title.slice(1) : T('app.story.c1.title'), null,
    h('div', { class: 'st-cols' },
      h('div', { class: 'st-prose' }, ...(I.question || []).map((t, i) => h('p', { class: i === 1 ? 'st-big' : '', html: inl(t) }))),
      (I.honest || []).length ? h('aside', { class: 'st-aside' }, h('div', { class: 'kicker' }, T('app.story.c1.aside')),
        h('ul', null, ...I.honest.map(t => h('li', { html: inl(t) })))) : null),
    srcLine(T('app.story.c1.src', { source: I.source || 'docs/INTENT.md' })));

  // ---- 2 the cutoff and the ingredients
  const cats = PR.categories || [], cb = PR.calibration_B;
  const c2 = chap('cutoff', 2, T('app.story.c2.kicker'), T('app.story.c2.title'), null,
    h('div', { class: 'st-cols' },
      h('div', { class: 'st-prose' }, ...(I.cutoff || []).slice(0, 2).map(t => h('p', { html: inl(t) }))),
      h('aside', { class: 'st-aside' }, h('div', { class: 'kicker' }, T('app.story.c2.aside')),
        h('p', { class: 'muted' }, T('app.story.c2.categories', { n: PR.prompt_bars || 4 })),
        h('div', { class: 'st-chips' }, ...cats.map(c => h('span', { class: 'st-chip' }, catLabel(c)))),
        (PR.arms && PR.arms.B && PR.arms.B.note) ? h('p', { class: 'st-note' }, T('app.story.prereg_note', { note: PR.arms.B.note })) : null)),
    h('div', { class: 'st-exps' }, ...exps.map(e => h('div', { class: 'st-exp' }, h('b', null, e.label),
      h('span', { class: 'muted' }, e.key === 'calib1890' && cb ? T('app.story.c2.calib', { targets: cb.targets.join(', '), years: cb.heldout_rags_years.join('–') })
        : e.key === 'control' ? T('app.story.c2.control') : T('app.story.c2.headline'))))),
    S.links && S.links.showcase ? h('div', { class: 'st-more' }, h('a', { class: 'fp-link pg', href: S.links.showcase }, T('app.story.c2.showcase_link'))) : null);

  // ---- 3 the corpus (with the decade counts of the report's trend section)
  const D = S.decades || {}, dec = D.decades || [];
  let hist = null;
  if (dec.length) {
    // design SM6 (1badd15): one 980-unit drawing scaled to a phone made its labels about 4.5 px; drawn at the figure's
    // own width instead (one unit a CSS pixel), redrawn when that changes, so the text keeps its size at every width
    const draw = W => {
      W = Math.max(280, Math.round(W || 980));
      const H = 220, pl = 46, pr = 12, pt = 30, pb = 30, mx = Math.max(...dec.map(d => d.n)), d0 = dec[0].decade, d1 = Math.max(1920, dec[dec.length - 1].decade + 10);
      const x = v => pl + (v - d0) / (d1 - d0) * (W - pl - pr), y = v => pt + (1 - v / mx) * (H - pt - pb), bw = Math.max(1, (W - pl - pr) / ((d1 - d0) / 10) - (W < 600 ? 1 : 2));
      const step = W < 420 ? 100 : 50, ticks = []; for (let t = Math.ceil(d0 / step) * step; t <= d1; t += step) ticks.push(t);
      const cut = x(1910);
      return `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${esc(T('app.story.c3.hist_aria'))}" class="fig-svg st-hist">` +
        ticks.map(t => `<line x1="${x(t)}" x2="${x(t)}" y1="${pt}" y2="${H - pb}" class="gl"/><text x="${x(t)}" y="${H - 10}" class="ax" text-anchor="middle">${t}</text>`).join('') +
        dec.map(d => `<rect x="${x(d.decade) + 1}" y="${y(d.n)}" width="${bw}" height="${Math.max(0, H - pb - y(d.n))}" rx="2" class="st-bar"><title>${esc(MT_I18N.tn('app.story.c3.hist_bar', d.n, { decade: d.decade, n: d.n }))}</title></rect>`).join('') +
        `<line x1="${cut}" x2="${cut}" y1="${pt - 6}" y2="${H - pb}" class="st-cut"/><text x="${cut - 6}" y="${pt - 14}" class="st-cut-t" text-anchor="end">${esc(T('app.story.c3.hist_cut'))}</text>` +
        `<text x="${pl - 8}" y="${pt + 8}" class="ax" text-anchor="end">${mx}</text><text x="${pl - 8}" y="${H - pb}" class="ax" text-anchor="end">0</text></svg>`;
    };
    const box = h('div', { class: 'st-hist-box', html: draw(980) });
    let drawnW = 0;
    new ResizeObserver(() => { const w = box.clientWidth; if (w && Math.abs(w - drawnW) > 1) { drawnW = w; box.innerHTML = draw(w); } }).observe(box);
    hist = h('figure', { class: 'st-fig' }, box,
      h('figcaption', null, T('app.story.c3.hist_caption', { experiment: D.experiment, population: D.population, decade: dec[0].decade })));
  }
  const ct = C.train || {};
  const c3 = chap('corpus', 3, T('app.story.c3.kicker'), T('app.story.c3.title'), null,
    Object.keys(ct).length ? h('div', { class: 'st-tiles' },
      ...Object.entries(ct).map(([k, v]) => h('div', { class: 'st-tile' }, h('div', { class: 'kicker' }, k),
        h('b', null, intl(v.works)), h('span', null, T('app.story.c3.works')),
        h('div', { class: 'st-tile-sub mono' }, T('app.story.c3.tile_sub', { notes: fixedDec(v.notes / 1e6, 1), tokens: fixedDec(v.est_tokens / 1e6, 1) })))),
      C.works_scanned ? h('div', { class: 'st-tile' }, h('div', { class: 'kicker' }, T('app.story.c3.scanned')), h('b', null, intl(C.works_scanned)), h('span', null, T('app.story.c3.works_read')),
        h('div', { class: 'st-tile-sub mono' }, MT_I18N.tn('app.story.c3.duplicates', C.duplicates_removed, { n: intl(C.duplicates_removed) }))) : null)
      : pending(T('app.story.c3.no_counts')),
    hist || pending(T('app.story.c3.no_hist')),
    C.version ? srcLine(T('app.story.c3.src', { version: C.version })) : null);

  // ---- 4 training
  const TR = S.training, charts = [];
  let c4body = [pending(T('app.story.c4.no_runs'))];
  if (TR && TR.runs && TR.runs.length) {
    const fam = r => r.name.replace(/^main-v[\d.]+-/, '').replace(/-s\d+$/, '');
    for (const f of [...new Set(TR.runs.map(fam))]) {
      const rs = TR.runs.filter(r => fam(r) === f);
      const series = rs.map((r, i) => ({ name: r.name, short: T('app.seed', { seed: (r.name.match(/-s(\d+)$/) || [, i])[1] }), color: () => seriesColor(i),
        points: r.val.filter(p => p[2].abc != null).map(p => [p[1] ?? p[0], p[2].abc, p[0]]), markers: true }));
      // design minor (011cbe7): a family whose seeds each logged one held-out loss drew three dots at the left edge
      // under "one line per training seed"; it now says so and lists the readings
      if (series.every(sr => sr.points.length <= 1)) {
        charts.push(h('figure', { class: 'chart' }, h('figcaption', null, h('b', null, T('app.story.c4.chart_title', { family: f })),
          h('span', null, T('app.story.c4.chart_sub_one'))),
          h('ul', { class: 'st-readings mono' }, ...series.map(sr => h('li', null, sr.points.length ? T('app.story.c4.reading', { seed: sr.short, value: fixedDec(sr.points[0][1], 3), tokens: fmtTok(sr.points[0][0]) }) : T('app.story.c4.no_reading', { seed: sr.short }))))));
        continue;
      }
      charts.push(lineChart({ title: T('app.story.c4.chart_title', { family: f }), sub: T('app.story.c4.chart_sub'), series }));
    }
    const under = facts.find(f => f.id === 'undertrained');
    c4body = [h('div', { class: 'charts st-charts' }, ...charts), under ? h('p', { class: 'st-note' }, h('b', null, under.title.replace(/[.:!?]?$/, '.') + ' '), under.text) : null];
  }
  const c4 = chap('training', 4, T('app.story.c4.kicker'), T('app.story.c4.title'), T('app.story.c4.lede'), ...c4body);

  // ---- 5 the generations, frozen
  const pools = F.pools || [];
  const armsOrder = ['A', 'B', 'B0', 'C', 'ckpt10', 'ckpt30', 'ckpt10C', 'ckpt30C', 'control'];
  const grid = pools.length ? h('div', { class: 'st-frozen' }, ...[...new Set(pools.map(p => p.experiment))].sort((a, b) => (a === 'main1909' ? -1 : b === 'main1909' ? 1 : a.localeCompare(b))).map(ex => h('div', { class: 'sf-exp' },
    h('div', { class: 'sf-name mono' }, ex),
    h('div', { class: 'sf-arms' }, ...armsOrder.filter(a => pools.some(p => p.experiment === ex && p.arm === a)).map(a => {
      const ps = pools.filter(p => p.experiment === ex && p.arm === a).sort((x, y) => x.seed - y.seed);
      return h('div', { class: 'sf-arm' }, h('div', { class: 'sf-cells' }, ...ps.map(p => h('span', { class: 'sf-cell', style: `--s:${Math.sqrt(p.n / 10000).toFixed(3)}`, title: MT_I18N.tn('app.story.c5.cell_title', p.run, { run: p.run, n: intl(p.n) }) }))),
        h('div', { class: 'sf-lab mono' }, a), h('div', { class: 'sf-n mono' }, intl(ps.reduce((s, p) => s + p.n, 0))));
    }))))) : null;
  const c5 = chap('generations', 5, T('app.story.c5.kicker'), F.total ? T('app.story.c5.title_n', { n: intl(F.total) }) : T('app.story.c5.title'),
    T('app.story.c5.lede'),
    grid || pending(T('app.story.c5.no_manifests')),
    pools.length ? h('p', { class: 'st-note' }, T('app.story.c5.note_pools', { n: F.n_pools }) + ' ' + (F.baseline_samples ? T('app.story.c5.note_baseline', { n: intl(F.baseline_samples) }) + ' ' : '') + T('app.story.c5.note_commits', { commits: (F.commits || []).join(', ') || '—', dir: F.dir })) : null,
    S.links && S.links.pools ? h('div', { class: 'st-more' }, ...main.map(e => h('a', { class: 'fp-link pg', href: S.links.pools.replace('{exp}', e.key) }, T('app.story.c5.pools_link', { experiment: e.key })))) : null);

  // ---- 6 the verdict
  // design SM12 (1badd15; director: a fixed, labelled scale, the same across panels, from the protocol, not the data):
  // each card was scaled to its own largest value, so H4's "diff 0 [−0.001, 0]" drew as long as H1's real effect.
  // The scale is each primary metric's range as the protocol defines it: H1, H3, H4, H5 and H6 are shares or
  // proportions of pieces, so a difference lies in [−1, +1]; H2 counts syncopations per bar, which has no bound, and
  // takes a fixed symmetric-log axis (director 2026-11-26: on ±2 most H2 marks were pinned): linear within ±0.1 of zero,
  // logarithmic beyond, to ±100 per bar, with ticks at 0, ±0.1, ±1, ±10 and ±100 and "log scale" on the card, the same on
  // every H2 card. A value beyond the scale is pinned to the edge and says so; each row prints its estimate and interval.
  const FOREST_SCALE = { H2: { log: 0.1, max: 100, ticks: [0.1, 1, 10, 100] } };
  // the scale follows the measure, not the card's number (design minor, 011cbe7: Calibration B's T2 measures
  // h2_lhl_melody_per_bar, drawn linear there and log on the H2 cards)
  const isH2 = (key, metric) => key === 'H2' || /^h2_/.test(metric || '');
  const forestScale = (key, metric) => FOREST_SCALE[isH2(key, metric) ? 'H2' : key] || { max: 1, ticks: [1] };
  const forest = (rows, sup, key, metric) => {   // model minus comparison with its 95% interval; zero in the middle; green only on a supported card
    // design ST1 (011cbe7): no rule runs through a glyph. Each row is two text lines (its comparison, then the estimate and
    // interval) above a band that holds the interval, the dot and that row's piece of the zero line; the ticks have their
    // own row under the last band. Every rule keeps 4 px or more from any text (checked: tools/ink.mjs ruleTextMeasure).
    const sc = forestScale(key, metric), m = sc.max, W = 300, rh = 60, n = rows.length, yb = n * rh - 2, Hh = yb + (sc.log ? 47 : 30);
    const f = v => sc.log ? Math.sign(v) * Math.log10(1 + Math.abs(v) / sc.log) : v, x = v => W / 2 + f(v) / f(m) * (W / 2 - 10);
    const tk = (v, row = 0) => `<text x="${x(v)}" y="${yb + 25 + row * 17}" class="ax" text-anchor="${v < 0 && Math.abs(v) === m ? 'start' : v > 0 && v === m ? 'end' : 'middle'}">${v === 0 ? '0' : (v > 0 ? '+' : '−') + locDot(String(Math.abs(v)))}</text>`
      + `<line x1="${x(v)}" x2="${x(v)}" y1="${yb}" y2="${yb + 5}" class="tick"/>`;
    // the ticks: ±max at the ends and 0; on the log axis every tick, ±0.1 on a line of their own (they sit close to 0)
    const ends = (!sc.log ? [-m, 0, m] : [0, ...sc.ticks.flatMap(t => [t, -t])]).map(v => tk(v, sc.log && Math.abs(v) === sc.log ? 1 : 0)).join('');  // "log scale" is said in the card's note, under the plot
    const scaleAttr = sc.log ? `symlog:${sc.log}:${m}` : `linear:${m}`;  // read by the check (tools/piece.mjs forestMeasure)
    return h('div', { class: 'st-forest', 'data-scale': scaleAttr, html: svgWrap(W, Hh, ends + rows.map((r, i) => {
      const y0 = i * rh, yy = y0 + 46, c = r.c;
      const lab = `<text x="4" y="${y0 + 13}" class="ax">${esc(r.label)}</text>`, zero = `<line x1="${W / 2}" x2="${W / 2}" y1="${y0 + 38}" y2="${y0 + 54}" class="zero"/>`;
      if (!c || c.ci_lo == null) return lab + `<text x="4" y="${y0 + 29}" class="ax st-est">${esc(T('app.story.forest.not_tested'))}</text>` + zero;  // on its row's lines (design 1badd15)
      const pos = sup === true && !r.old, k = r.old ? ' old' : pos ? ' pos' : '';
      const X = v => Math.max(6, Math.min(W - 6, x(v))), off = [c.ci_lo, c.ci_hi, c.diff].some(v => typeof v === 'number' && Math.abs(v) > m);
      const est = `${sgn(c.diff)} [${sgn(c.ci_lo)}, ${sgn(c.ci_hi)}]${off ? ' · ' + T('app.story.forest.off_scale') : ''}`;  // the estimate and its interval, as text over the mark
      return lab + `<text x="4" y="${y0 + 29}" class="ax st-est">${esc(est)}</text>` + zero + (X(c.ci_hi) - X(c.ci_lo) > 12 ? `<line x1="${X(c.ci_lo)}" x2="${X(c.ci_hi)}" y1="${yy}" y2="${yy}" class="ci${k}"/>` : '') +  // narrower than the dot: the dot, the interval printed above (design minor, 76155a5)

        `<circle cx="${X(c.diff)}" cy="${yy}" r="5" class="pt${k}"><title>${esc(T('app.story.forest.dot_title', { label: r.label, diff: full(c.diff), lo: full(c.ci_lo), hi: full(c.ci_hi) }))}</title></circle>`;
    }).join(''), T('app.story.forest.aria')) });
  };
  const keep = t => t.split(' · ').map(x => x.replace(/ /g, '\u00a0')).join(' · ');  // design minor (76155a5): a pair or an interval never breaks on a phone
  const cmpLine = (label, c, none) => c ? h('div', { class: 'st-cmp' }, h('span', { class: 'lab' }, label),
    h('span', { class: 'mono', title: JSON.stringify(c) }, keep(T(c.n_x != null ? 'app.story.cmp.line_n' : 'app.story.cmp.line', { mx: num(c.mean_x), my: num(c.mean_y), diff: sgn(c.diff), ci: ciTxt(c), cliff: sgn(c.cliffs_delta), p: pTxt(c.p), holm: pTxt(c.p_holm), nx: intl(c.n_x), ny: intl(c.n_y) }))))
    : h('div', { class: 'st-cmp' }, h('span', { class: 'lab' }, label), h('span', { class: 'muted' }, none || T('app.story.cmp.none')));
  const hcard = (x, armConf, p1, repl, ref) => {  // ref: the arm's reference (the report's "reference"), refName
    const sup = x.supported, badge = armConf === false ? ['desc', T('app.story.badge.descriptive')] : sup === true ? ['yes', T('app.verdict.supported')] : sup === false ? ['no', T('app.verdict.not_supported')] : ['na', String(sup)];
    const b = x.vs_best_baseline, vsRef = T('app.vs', { ref: refName(ref) });
    const rows = [{ label: vsRef, c: x.vs_corpus }, { label: T('app.vs', { ref: (b && b.baseline) || T('app.story.best_baseline') }), c: b }];
    if (p1) rows.unshift({ label: T('app.story.h.p1_label', { ref: refName(ref) }), c: p1.vs_corpus, old: true });
    return h('article', { class: `st-h ${badge[0]}${repl ? ' repl' : ''}` },
      h('div', { class: 'st-h-top' }, h('span', { class: 'st-hid' }, x.id), repl ? h('span', { class: 'st-badge repl' }, T('app.story.badge.replication')) : null, h('span', { class: `st-badge ${badge[0]}` }, badge[1])),
      h('h4', { class: x.code ? 'code' : null }, x.name), x.metric ? h('div', { class: 'mono muted st-metric' }, x.metric) : null,
      forest(rows, armConf === false ? null : sup, x.id, x.metric || x.name),
      isH2(x.id, x.metric || x.name) && x.vs_corpus && typeof x.vs_corpus.mean_y === 'number' ? h('p', { class: 'st-axisnote mono' },
        T(x.vs_corpus.n_y ? 'app.story.h.h2_note_n' : 'app.story.h.h2_note', { ref: refName(ref), mean: num(x.vs_corpus.mean_y, 2), n: intl(x.vs_corpus.n_y) })) : null,
      p1 ? h('div', { class: 'st-cmp old' }, h('span', { class: 'lab' }, T('app.story.h.p1_short')), h('span', { class: 'mono' }, T('app.story.h.p1_line', { result: p1.supported === true ? T('app.verdict.supported') : p1.supported === false ? T('app.verdict.not_supported') : String(p1.supported ?? '—'), diff: sgn((p1.vs_corpus || {}).diff), ci: ciTxt(p1.vs_corpus), holm: pTxt((p1.vs_corpus || {}).p_holm) }))) : null,
      cmpLine(vsRef, x.vs_corpus), cmpLine(b ? T('app.story.vs_best_baseline_named', { name: b.baseline }) : T('app.vs', { ref: T('app.story.best_baseline') }), b, T('app.story.cmp.no_baseline')));
  };
  const p1Hyp = (e, arm, hid) => { const a = P1 && P1[e.key] && P1[e.key].arms && P1[e.key].arms[arm]; return a && a.hyps ? a.hyps[hid] || null : null; };
  const isRepl = (e, arm, hid) => { const r = e.report && e.report.replication; return !!r && r.experiment === e.key && r.arm === arm && r.hypothesis === hid; };
  const crits = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'H6'];
  const succKey = { S1: 'S1_three_of_H1_H5_supported', S2: 'S2_cooccurrence_same_pieces', S3: 'S3_coherence_not_below_baselines', S4: 'S4_no_copies_and_originality_in_baseline_range', S5: 'S5_beyond_ragtime', S6: 'S6_listening_panel_median_year_after_1910', H6: 'H6_coherent_modernism_supported' };
  const ANCHORS = new Set(), anchorId = k => { let id = k.replace(/[^\w-]+/g, '-'), n = 2; while (ANCHORS.has(id)) id = `${k}-${n++}`; ANCHORS.add(id); return id; };  // unique ids for each arm's plots
  const armBlock = (e, a) => {
    const R = e.report, s = a.success || {};
    return h('div', { class: 'st-arm' },
      h('div', { class: 'st-arm-head' }, h('h3', null, T('app.arm', { arm: a.arm }), a.name ? h('span', null, ` · ${a.name}`) : null),
        h('span', { class: 'st-tag' }, a.confirmatory ? (a.headline ? T('app.story.tag.confirmatory_headline') : T('app.story.tag.confirmatory')) : T('app.story.tag.descriptive')),
        h('span', { class: 'muted mono' }, T('app.story.arm.n_ref', { n: intl(a.n), ref: a.reference ? refName(a.reference) : '—' }))),
      a.note ? h('p', { class: 'st-note' }, T('app.story.prereg_note', { note: a.note })) : null,
      a.confirmatory && Object.keys(s).length ? h('div', { class: 'st-verdict-line' }, h('span', { class: 'kicker' }, T('app.story.arm.verdict_kicker')), h('b', null, s.verdict_without_panel || '—')) : null,
      a.confirmatory && Object.keys(s).length ? h('div', { class: 'st-checks' }, ...crits.map(c => { const v = s[succKey[c]], [w, sym] = yesNo(v);
        return h('div', { class: `st-check ${v === true ? 'yes' : v === false ? 'no' : 'na'}` }, h('b', { class: 'mono' }, c), h('span', { class: 'sym' }, sym),
          h('span', { class: 'ct' }, R.criteria[c] || succKey[c].replace(/_/g, ' ')), h('em', null, typeof v === 'string' ? T('app.story.check_pending') : w)); })) : null,
      a.arm && e.report && e.report.replication && isRepl(e, a.arm, e.report.replication.hypothesis) && e.report.replication.text ? h('p', { class: 'st-rule' }, h('b', null, T('app.story.arm.replication') + ' '), e.report.replication.text) : null,
      h('div', { class: 'st-hgrid', id: anchorId(`v-${e.key}-${a.arm}`) }, ...a.hypotheses.map(x => hcard(x, a.confirmatory, isV2 ? p1Hyp(e, a.arm, x.id) : null, isRepl(e, a.arm, x.id), a.reference))));
  };
  const pendingArms = () => h('div', { class: 'st-hgrid' }, ...(PR.hypotheses || []).map(x => h('article', { class: 'st-h pend' },
    h('div', { class: 'st-h-top' }, h('span', { class: 'st-hid' }, x.id), h('span', { class: 'st-badge na' }, T('app.story.badge.pending'))),
    h('h4', null, x.name), h('div', { class: 'mono muted st-metric' }, x.primary), h('div', { class: 'st-skel' }))));
  const calib = R => {
    const c = R.calibration_B; if (!c) return null;
    return h('div', { class: 'st-arm st-calib' }, h('div', { class: 'st-arm-head' }, h('h3', null, T('app.story.calib.title')), h('span', { class: 'st-tag' }, T('app.story.calib.tag'))),
      c.direction_check && typeof c.direction_check === 'object' ? h('div', { class: 'tscroll' }, stackLabels(h('table', { class: 'st-table st-rowcards' }, h('thead', null, h('tr', null, ...[T('app.story.calib.th.target'), T('app.story.calib.th.rags_mean', { n: intl(c.n_heldout_rags) }), T('app.story.calib.th.corpus_mean'), T('app.story.calib.th.kept')].map(t => h('th', null, t)))),
        h('tbody', null, ...Object.entries(c.direction_check).map(([t, d]) => h('tr', null, h('td', { class: 'mono' }, t), h('td', null, num(d.rags_mean)), h('td', null, num(d.corpus_mean)), h('td', null, yesNo(d.kept)[0]))))))) : h('p', { class: 'st-note' }, String(c.direction_check || '')),
      ...Object.entries(c.arms || {}).map(([arm, x]) => { const conf = !(PR.arms && PR.arms[arm] && PR.arms[arm].confirmatory === false);
        return h('div', null, h('div', { class: 'st-verdict-line' }, h('span', { class: 'kicker' }, conf ? T('app.story.calib.verdict', { arm }) : T('app.story.calib.verdict_desc', { arm })), h('b', null, yesNo(x.all_targets_supported)[0])),
        h('div', { class: 'st-hgrid', id: anchorId(`v-calib-${arm}`) }, ...Object.entries(x.targets || {}).map(([t, r], i) => hcard({ id: `T${i + 1}`, name: t, code: true, metric: '', vs_corpus: r.vs_corpus, vs_best_baseline: r.vs_best_baseline, supported: r.supported }, conf)))); }));
  };
  const G = S.groups || {};
  const groupLabel = g => { const base = g.replace(/^model:/, '').replace(/_sel$/, ''), sel = /_sel$/.test(g);
    return g.startsWith('model:') ? T('app.story.group.model', { arm: base }) : sel ? T('app.story.group.selected', { group: base }) : base; };
  const groupDesc = g => G[g.replace(/^model:/, '').replace(/_sel$/, '')] || '';
  const clf = R => {
    const CL = R.classifiers || {}; if (!Object.keys(CL).length) return null;
    return h('div', { class: 'st-arm st-clf' }, h('div', { class: 'st-arm-head' }, h('h3', null, T('app.story.clf.title')), h('span', { class: 'st-tag' }, T('app.story.clf.tag'))),
      ...(R.classifier_text || []).map(t => h('p', { class: 'st-rule', html: inl(t) })),
      h('div', { class: 'st-clfgrid' }, ...Object.entries(CL).map(([name, c]) => { const m = c.metrics || {};
        return h('div', { class: 'st-clfcard' }, h('h4', null, T('app.story.clf.card_title', { kind: c.kind ? codeName('app.story.clf.kind', c.kind) : '' })), h('div', { class: 'mono muted' }, T('app.story.clf.card_sub', { name, threshold: num(c.threshold) })),
          h('dl', { class: 'st-dl' },
            h('dt', null, T('app.story.clf.auc')), h('dd', null, num(m.oof_auc)),
            h('dt', null, T('app.story.clf.tpr')), h('dd', null, pctv(m.oof_tpr)),
            h('dt', null, T('app.story.clf.fpr')), h('dd', null, pctv(m.oof_fpr)),
            h('dt', null, T('app.story.clf.fpr_heldout', { n: intl(m.heldout_pre1910_n) })), h('dd', null, pctv(m.heldout_pre1910_fpr)),
            h('dt', null, T('app.story.clf.trained_on')), h('dd', null, T('app.story.clf.trained_on_value', { pos: intl(m.n_pos), neg: intl(m.n_neg) }))),
          h('div', { class: 'st-share-h' }, T('app.story.clf.share_above')),
          h('div', { class: 'st-shares' }, ...Object.entries(c.share_above || {}).map(([g, v]) => h('div', { class: `st-share${g.startsWith('model:') ? ' model' : ''}${g === 'heldout_pre1910' ? ' real' : ''}${g === 'random' ? ' noise' : ''}`, title: groupDesc(g) },
            h('span', { class: 'lab' }, groupLabel(g), (g === 'random' || g === 'heldout_pre1910') ? h('small', null, groupDesc(g)) : null),
            h('span', { class: 'bar' }, h('i', { style: `width:${Math.max(0, Math.min(100, v * 100)).toFixed(1)}%` })),
            h('span', { class: 'val mono' }, pctv(v)))))); })));
  };
  const bb0 = R => R.B_vs_B0 ? h('details', { class: 'data-table st-bb0' }, h('summary', null, T('app.story.bb0.summary')),
    h('div', { class: 'tscroll' }, h('table', null, h('thead', null, h('tr', null, ...['H', 'B', 'B0', T('app.story.th.diff'), T('app.results.th.ci95'), 'p'].map(t => h('th', null, t)))),
      h('tbody', null, ...Object.entries(R.B_vs_B0).map(([k, c]) => h('tr', null, h('td', null, k), h('td', null, num(c.mean_x)), h('td', null, num(c.mean_y)), h('td', null, sgn(c.diff)), h('td', null, ciTxt(c)), h('td', null, pTxt(c.p)))))))) : null;
  const expBlock = e => {
    const R = e.report;
    return h('div', { class: 'st-expblock', id: `v-${e.key}` }, h('h3', { class: 'st-exptitle' }, e.label),
      !R ? h('div', null, pending(e.given ? T('app.story.report_not_written') : T('app.story.report_not_given')), pendingArms()) : h('div', null,
        (R.status_lines || []).length ? h('div', { class: 'st-status' }, ...R.status_lines.map(t => h('p', { html: inl(t) }))) : null,
        R.headline ? h('div', { class: 'st-prose-r' }, h('p', { html: inl(R.headline) }), h('p', { class: 'st-src mono' }, T('app.story.headline_src'))) : null,
        (R.summary_prose && R.summary_prose.prose.length) ? h('div', { class: 'st-prose-r' }, ...R.summary_prose.prose.map(t => h('p', { html: inl(t) })),
          h('p', { class: 'st-src mono', html: nwd(esc(T('app.story.summary_src', { source: R.summary_prose.source }))) })) : null,
        (R.summary || []).length ? h('div', { class: 'st-summary' }, h('div', { class: 'kicker' }, T('app.story.summary_lines')), h('ul', null, ...R.summary.map(t => h('li', { html: inl(t) })))) : null,
        ...[['panel', T('app.story.panel_head')], ['exploratory', T('app.story.exploratory_head')]].map(([k, t]) => R[k] && (R[k].prose.length || R[k].generated.length)
          ? h('p', { class: 'st-rule' }, h('b', null, `${t}. `), ...[...R[k].generated, ...R[k].prose].map(x => h('span', { html: inl(x) + ' ' }))) : null),
        R.rule ? h('p', { class: 'st-rule' }, h('b', null, T('app.story.rule_head') + ' '), R.rule) : null,
        ...R.arms.filter(a => a.confirmatory).map(a => armBlock(e, a)),
        R.arms.some(a => !a.confirmatory) ? h('details', { class: 'st-desc' }, h('summary', null, T('app.story.desc_arms', { arms: R.arms.filter(a => !a.confirmatory).map(a => a.arm).join(', ') })), ...R.arms.filter(a => !a.confirmatory).map(a => armBlock(e, a))) : null,
        calib(R), bb0(R), clf(R),
        S.links && S.links.results ? h('a', { class: 'fp-link pg', href: S.links.results.replace('{exp}', e.key) }, T('app.story.results_link', { experiment: e.key })) : null));
  };
  const ctrl = exps.find(e => e.key === 'control');
  const c6 = chap('verdict', 6, T('app.story.c6.kicker'), T('app.story.c6.title'),
    T('app.story.c6.lede'),
    ...main.map(expBlock),
    ctrl ? h('div', { class: 'st-control' }, ctrl.report ? h('details', { class: 'st-desc' }, h('summary', null, ctrl.label), ...ctrl.report.arms.map(a => armBlock(ctrl, a)))
      : h('div', null, h('h3', { class: 'st-exptitle' }, ctrl.label), pending())) : null);

  // ---- v2: what changed, arm E lineages, the 2x2 ablation (all from the v2 reports; nothing computed here)
  const firstWith = k => main.find(e => e.report && e.report[k]);
  const chg = firstWith('changes');
  const cChanges = isV2 ? chap('changes', 3, T('app.story.changes.kicker'), T('app.story.changes.title'),
    T('app.story.changes.lede'),
    chg ? h('div', { class: 'tscroll' }, h('table', { class: 'st-table st-changes' }, h('thead', null, h('tr', null, h('th', null, T('app.story.changes.th_observation')), h('th', null, T('app.story.changes.th_consequence')))),
      h('tbody', null, ...chg.report.changes.map(c => h('tr', null, h('td', { html: inl(c.observation || '') }), h('td', { html: inl(c.consequence || '') })))))) : pending(T('app.story.changes.pending')),
    chg ? srcLine(T('app.story.changes.src', { experiment: chg.key })) : null,
    ...main.filter(e => e.report && (e.report.report_facts || []).length).map(e => h('div', { class: 'st-expblock' },
      h('h3', { class: 'st-exptitle' }, T('app.story.rfacts.title', { label: e.label })),
      h('div', { class: 'tscroll' }, h('table', { class: 'st-table st-rfacts' }, h('thead', null, h('tr', null, ...['', T('app.story.rfacts.th_kind'), T('app.story.rfacts.th_date'), T('app.story.rfacts.th_text')].map(t => h('th', null, t)))),
        h('tbody', null, ...e.report.report_facts.map(x => h('tr', { class: x.kind === 'deviation' ? 'dev' : null }, h('th', { class: 'mono' }, x.id || ''), h('td', null, x.kind || ''), h('td', { class: 'mono' }, x.date || ''), h('td', { html: inl(x.text || '') })))))),
      srcLine(T('app.story.rfacts.src', { experiment: e.key }))))) : null;

  const COND = { E: 'var(--arm-0)', E0: 'var(--bar-neutral)', ngram: 'var(--arm-1)' };
  const condLabel = (AE, c) => ((AE.conditions || {})[c] || {}).label || c;
  const linPanel = (AE, key) => {
    const W = 320, Hh = 200, L = 46, Rr = 14, Tp = 12, B = 28, gens = AE.generations || [];
    const ls = (AE.lineages || []).filter(l => l.values && Array.isArray(l.values[key]));
    const means = AE.means || {}, corp = (AE.corpus || {})[key];
    const vals = [...ls.flatMap(l => l.values[key]), ...Object.values(means).flatMap(m => m[key] || []), corp].filter(v => typeof v === 'number' && isFinite(v));
    const cap = h('figcaption', null, h('b', null, key), h('span', { class: 'mono muted' }, (AE.metrics || {})[key] || ''));
    if (!vals.length || gens.length < 2) return h('figure', { class: 'st-lin' }, cap, h('p', { class: 'muted' }, T('app.not_in_report')));
    let y0 = Math.min(...vals), y1 = Math.max(...vals); const pad = (y1 - y0 || 1) * 0.08; y0 -= pad; y1 += pad;
    const sx = g => L + (g - gens[0]) / (gens[gens.length - 1] - gens[0]) * (W - L - Rr), sy = v => Tp + (1 - (v - y0) / (y1 - y0)) * (Hh - Tp - B);
    let g = '';
    for (let k = 0; k <= 3; k++) { const v = y0 + (y1 - y0) * k / 3; g += `<line class="gl" x1="${L}" x2="${W - Rr}" y1="${sy(v)}" y2="${sy(v)}"/><text class="ax" x="${L - 6}" y="${sy(v) + 4}" text-anchor="end">${num(v, 2)}</text>`; }
    gens.forEach(gn => { g += `<text class="ax" x="${sx(gn)}" y="${Hh - 8}" text-anchor="middle">${gn}</text>`; });
    if (typeof corp === 'number') g += `<line class="lin-corp" x1="${L}" x2="${W - Rr}" y1="${sy(corp)}" y2="${sy(corp)}"><title>${esc(T('app.story.lin.corpus_title', { value: num(corp) }))}</title></line>`;
    const pts = xs => xs.map((v, i) => typeof v === 'number' ? `${sx(gens[i]).toFixed(1)},${sy(v).toFixed(1)}` : null).filter(Boolean).join(' ');
    for (const c of ['ngram', 'E0', 'E']) {
      for (const l of ls.filter(l => l.condition === c)) g += `<polyline class="lin-l lc-${c}" points="${pts(l.values[key])}" style="stroke:${COND[c]}"><title>${esc(T('app.story.lin.lineage_title', { condition: condLabel(AE, c), seed: l.seed, values: l.values[key].map(v => num(v)).join(' → ') }))}</title></polyline>`;
    }
    for (const c of ['ngram', 'E0', 'E']) {
      const m = (means[c] || {})[key]; if (!m) continue;
      g += `<polyline class="lin-m lc-${c}" points="${pts(m)}" style="stroke:${COND[c]}"/>`;
      m.forEach((v, i) => { if (typeof v === 'number') g += `<circle class="lin-pt" cx="${sx(gens[i])}" cy="${sy(v)}" r="4" style="fill:${COND[c]}"><title>${esc(T('app.story.lin.mean_title', { condition: condLabel(AE, c), generation: gens[i], value: num(v) }))}</title></circle>`; });
    }
    return h('figure', { class: 'st-lin' }, cap, h('div', { html: svgWrap(W, Hh, g, T('app.story.lin.aria', { metric: key })) }));
  };
  const linBlock = e => {
    const AE = e.report && e.report.arm_E;
    if (!e.report) return h('div', { class: 'st-expblock' }, h('h3', { class: 'st-exptitle' }, e.label), pending(T('app.story.v2_not_written')));
    if (!AE) return h('div', { class: 'st-expblock' }, h('h3', { class: 'st-exptitle' }, e.label), pending(T('app.story.lin.no_section')));
    const keys = AE.keys || Object.keys(AE.tests || {}), conds = Object.keys(AE.conditions || COND).filter(c => COND[c]);
    const tcell = (c, f) => c ? f(c) : '—';
    return h('div', { class: 'st-expblock', id: `e-${e.key}` }, h('h3', { class: 'st-exptitle' }, e.label),
      h('div', { class: 'st-verdict-line' }, h('span', { class: 'kicker' }, T('app.story.lin.verdict_kicker', { generation: AE.final_generation ?? '—' })), h('b', null, AE.verdict || '—')),
      AE.rule ? h('p', { class: 'st-rule' }, h('b', null, T('app.story.rule_head') + ' '), AE.rule) : null,
      h('div', { class: 'st-legend' }, ...conds.map(c => h('span', null, h('i', { style: `background:${COND[c]}` }), condLabel(AE, c))),
        h('span', null, h('i', { class: 'dash' }), T('app.story.lin.legend_corpus')), h('span', { class: 'muted' }, T('app.story.lin.legend_lines'))),
      h('div', { class: 'st-lingrid' }, ...keys.map(k => linPanel(AE, k))),
      h('div', { class: 'tscroll' }, h('table', { class: 'st-table' },
        h('thead', null, h('tr', null, ...['', T('app.story.lin.th.e_e0'), T('app.story.lin.th.w_pairs'), T('app.story.lin.th.p_exact'), 'Holm', T('app.story.lin.th.e_corpus'), T('app.story.lin.th.e_ngram'), T('app.results.th.supported')].map(t => h('th', null, t)))),
        h('tbody', null, ...keys.map(k => { const t = (AE.tests || {})[k] || {}, a = t.E_vs_E0, c = t.E_vs_corpus, n = t.E_vs_ngram;
          return h('tr', null, h('th', { class: 'mono' }, k), h('td', null, tcell(a, a => `${sgn(a.diff)} ${ciTxt(a)}`)), h('td', null, tcell(a, wTxt)),
            h('td', null, tcell(a, a => pTxt(a.p))), h('td', null, tcell(a, a => pTxt(a.p_holm))),
            h('td', null, tcell(c, c => `${sgn(c.diff)} ${ciTxt(c)} · Holm ${pTxt(c.p_holm)}`)), h('td', null, tcell(n, n => `${sgn(n.diff)} ${ciTxt(n)} · Holm ${pTxt(n.p_holm)}`)),
            h('td', null, t.supported === true ? T('app.verdict.supported') : t.supported === false ? T('app.verdict.not_supported') : '—')); })))),
      h('p', { class: 'st-src mono' }, T('app.story.lin.src')),
      AE.criteria ? h('div', { class: 'st-crit' }, h('span', { class: 'kicker' }, T('app.story.lin.criteria')),
        ...['S1', 'S2', 'S3', 'S4', 'S5', 'S6'].filter(c => c in AE.criteria).map(c => h('span', { class: `st-badge ${AE.criteria[c] === true ? 'yes' : AE.criteria[c] === false ? 'no' : 'na'}` }, `${c} ${AE.criteria[c] === true ? T('app.met') : AE.criteria[c] === false ? T('app.not_met') : '—'}`)),
        h('span', { class: 'mono muted' }, T('app.story.lin.h1h5', { list: (AE.criteria.supported_H1_H5 || []).join(', ') || T('app.none') }))) : null);
  };
  const wTxt = a => T('app.story.lin.w', { w: a.w_plus ?? '—', n: a.n_pairs ?? '—' }) + (a.zeros_dropped ? ' ' + T(a.zeros_dropped > 1 ? 'app.story.lin.zeros.other' : 'app.story.lin.zeros.one', { n: a.zeros_dropped }) : '');
  const cLineages = isV2 ? chap('lineages', 0, T('app.story.lin.kicker'), T('app.story.lin.title'),
    T('app.story.lin.lede'),
    ...(hasE ? main.map(linBlock) : [pending(T('app.story.lin.pending'))])) : null;

  const tableV = (cols, rows, caption) => h('details', { class: 'data-table' }, h('summary', null, caption || T('app.table_view')),
    h('div', { class: 'tscroll' }, h('table', null, h('thead', null, h('tr', null, ...cols.map(c => h('th', null, c[0])))),
      h('tbody', null, ...rows.map(r => h('tr', null, ...cols.map(c => h('td', null, c[1](r)))))))));
  // ---- S6-auto: the automated judges (eval's schema, eval/v2/REPORT_SCHEMA.md; every number the report's)
  const hasS6 = main.some(e => e.report && e.report.s6_auto);
  const STYLE_COL = i => `var(--arm-${i % 5})`;
  const isProb = J => J.unit === 'probability' || J.unit === 'share';
  const jf = (J, v) => isProb(J) ? num(v, 2) : num(v, 0);
  const judgeDots = J => {
    const rows = [...(J.arms || []).map(x => ({ lab: T('app.arm', { arm: x.arm }), v: x, model: true })), ...(J.references || []).map(x => ({ lab: x.label || x.group, v: x, model: false }))];
    const th = J.threshold && typeof J.threshold.value === 'number' ? J.threshold : null;  // the criterion's line, from the report
    const hasMed = rows.some(r => typeof r.v.median === 'number');
    const vs = [...rows.flatMap(r => [r.v.value, r.v.ci_lo, r.v.ci_hi, r.v.median, r.v.median_ci_lo, r.v.median_ci_hi]), th ? th.value : null].filter(v => typeof v === 'number');
    if (!vs.length) return h('p', { class: 'muted' }, T('app.not_in_report'));
    const W = 1100, rh = hasMed ? 36 : 30, L = 270, Rr = 30, Tp = th ? 22 : 8, Hh = Tp + rows.length * rh + 26;
    let lo = Math.min(...vs), hi = Math.max(...vs); const pad = (hi - lo || 1) * 0.08; lo -= pad; hi += pad;
    if (isProb(J)) { lo = Math.max(0, lo); hi = Math.min(1, hi); }
    const sx = v => L + (v - lo) / (hi - lo) * (W - L - Rr), f = v => jf(J, v);
    let g = '';
    for (let k = 0; k <= 4; k++) { const v = lo + (hi - lo) * k / 4; g += `<line class="gl" x1="${sx(v)}" x2="${sx(v)}" y1="${Tp}" y2="${Hh - 22}"/><text class="ax" x="${sx(v)}" y="${Hh - 6}" text-anchor="middle">${f(v)}</text>`; }
    if (th) g += `<line class="j-th" x1="${sx(th.value)}" x2="${sx(th.value)}" y1="${Tp - 2}" y2="${Hh - 22}"><title>${esc(th.label || '')}</title></line>`
      + (sx(th.value) > W * 0.6 ? `<text class="j-th-l" x="${sx(th.value) - 6}" y="${Tp - 6}" text-anchor="end">${esc(th.label || f(th.value))}</text>`
        : `<text class="j-th-l" x="${sx(th.value) + 6}" y="${Tp - 6}">${esc(th.label || f(th.value))}</text>`);
    rows.forEach((r, i) => { const yc = Tp + i * rh + rh / 2, med = typeof r.v.median === 'number', y = med ? yc - 6 : yc, ym = yc + 7, col = r.model ? 'var(--arm-0)' : 'var(--bar-neutral)';
      g += `<text class="ax${r.model ? ' strong' : ''}" x="${L - 10}" y="${yc + 4}" text-anchor="end">${esc(r.lab)}</text>`;
      if (typeof r.v.ci_lo === 'number') g += `<line class="ab-ci" x1="${sx(r.v.ci_lo)}" x2="${sx(r.v.ci_hi)}" y1="${y}" y2="${y}" style="stroke:${col}"/>`;
      if (typeof r.v.value === 'number') g += `<circle class="lin-pt" cx="${sx(r.v.value)}" cy="${y}" r="5" style="fill:${col}"><title>${esc(T(r.v.n != null ? 'app.story.dots.mean_title_n' : 'app.story.dots.mean_title', { label: r.lab, mean: f(r.v.value), lo: f(r.v.ci_lo), hi: f(r.v.ci_hi), n: r.v.n }))}</title></circle>`;
      if (med) { const X = sx(r.v.median);
        if (typeof r.v.median_ci_lo === 'number') g += `<line class="ab-ci j-med-ci" x1="${sx(r.v.median_ci_lo)}" x2="${sx(r.v.median_ci_hi)}" y1="${ym}" y2="${ym}" style="stroke:${col}"/>`;
        g += `<path class="j-med" d="M${X} ${ym - 6}L${X + 6} ${ym}L${X} ${ym + 6}L${X - 6} ${ym}Z" style="stroke:${col}"><title>${esc(T('app.story.dots.median_title', { label: r.lab, median: f(r.v.median), lo: f(r.v.median_ci_lo), hi: f(r.v.median_ci_hi) }))}</title></path>`; } });
    return h('div', null, h('div', { class: 'st-forest st-judge-dots', html: svgWrap(W, Hh, g, T('app.story.dots.aria', { label: J.label, measure: J.measure })) }),
      h('div', { class: 'st-legend' }, h('span', null, h('i', { style: 'background:var(--arm-0)' }), T('app.story.dots.legend_arms')), h('span', null, h('i', { style: 'background:var(--bar-neutral)' }), T('app.story.dots.legend_refs')),
        h('span', { class: 'muted' }, T('app.story.dots.legend_mean') + (hasMed ? ' · ' + T('app.story.dots.legend_median') : '') + (th ? ' · ' + T('app.story.dots.legend_threshold') : ''))),
      J.interval_note ? h('p', { class: 'st-src mono' }, J.interval_note) : null);
  };
  const styleBars = J => {
    const SL = J.style_labels || {}, groups = Object.keys(SL); if (!groups.length) return null;
    const labs = [...new Set(groups.flatMap(g => SL[g].map(x => x.label)))];
    return h('div', { class: 'st-styles' }, h('div', { class: 'st-legend' }, ...labs.map((l, i) => h('span', null, h('i', { style: `background:${STYLE_COL(i)}` }), l)), h('span', { class: 'muted' }, T('app.story.styles.legend'))),
      ...groups.map(g => h('div', { class: 'st-style-row' }, h('span', { class: 'lab mono' }, /^[A-Z]/.test(g) && g.length <= 3 ? T('app.arm', { arm: g }) : g),
        h('span', { class: 'st-stack' }, ...SL[g].map(x => h('i', { style: `width:${Math.max(0, x.share * 100).toFixed(1)}%;background:${STYLE_COL(labs.indexOf(x.label))}`, title: `${x.label}: ${pctv(x.share)}` }))))));
  };
  const metTxt = v => v === true ? T('app.met') : v === false ? T('app.not_met') : '—';
  const cmpTxt = (c, d = 3) => c ? `${sgn(c.diff, d)} [${sgn(c.ci_lo, d)}, ${sgn(c.ci_hi, d)}] · Holm ${pTxt(c.p_holm)}` : '—';
  const judgeCard = (J, passedHere) => {
    const gate = J.validation_gate || {}, gp = gate.passed, sets = Object.entries(gate.sets || {}), M = J.model || {};
    const arms = J.arms || [], has = k => arms.some(x => x[k] != null), yr = J.unit === 'year', cd = yr ? 1 : 3, ct = c => cmpTxt(c, cd);
    const cols = [['', x => h('span', { class: 'mono' }, T('app.arm', { arm: x.arm }))], ['n', x => num(x.n, 0)], [T('app.story.judge.th_unit'), x => x.unit_of_test || '—'],
      [T('app.story.judge.th_mean', { measure: J.measure || T('app.story.judge.value') }), x => `${jf(J, x.value)} [${jf(J, x.ci_lo)}, ${jf(J, x.ci_hi)}]`],
      ...(has('median') ? [[T('app.story.judge.th_median'), x => `${jf(J, x.median)}${x.median_ci_lo != null ? ` [${jf(J, x.median_ci_lo)}, ${jf(J, x.median_ci_hi)}]` : ''}`]] : []),
      ...(has('median_above_threshold') ? [[T('app.story.judge.th_median_after', { threshold: J.threshold ? J.threshold.value : T('app.story.judge.threshold') }), x => yesNo(x.median_above_threshold)[0]]] : []),
      [T('app.story.judge.th_vs_heldout'), x => ct(x.vs_heldout)], [T('app.story.judge.th_vs_baseline'), x => x.vs_baseline ? (x.vs_baseline.baseline ? `${x.vs_baseline.baseline}: ` : '') + ct(x.vs_baseline) : '—'],
      ...(has('vs_E0') ? [[T('app.story.judge.th_vs_e0'), x => ct(x.vs_E0)]] : []), ...(has('vs_ngram') ? [[T('app.story.judge.th_vs_ngram'), x => ct(x.vs_ngram)]] : []),
      ...(has('n_recognised') ? [[T('app.story.judge.th_recognised'), x => num(x.n_recognised, 0)]] : []), [T('app.story.judge.th_met'), x => metTxt(x.met)]];
    const RG = J.ragtime_reported;
    return h('div', { class: 'st-arm st-judge' },
      h('div', { class: 'st-arm-head' }, h('h3', null, J.label || J.id), h('span', { class: 'st-tag' }, `${J.id ? J.id + ' · ' : ''}${J.input || ''}${J.measure ? ' · ' + J.measure : ''}${J.unit ? ' (' + J.unit + ')' : ''}`),
        h('span', { class: `st-badge ${gp === true ? 'yes' : gp === false ? 'no' : 'na'}` }, gp === true ? T('app.story.judge.gate_passed') : gp === false ? T('app.story.judge.gate_failed') : T('app.story.judge.gate_pending')),
        passedHere != null && passedHere !== gp ? h('span', { class: 'st-badge na' }, passedHere ? T('app.story.judge.jp_listed') : T('app.story.judge.jp_not_listed')) : null),
      M.id || M.repo ? h('div', { class: 'mono muted st-metric' }, `${M.id || M.repo}${M.revision ? ' @ ' + M.revision : ''}${M.sha256 ? ' · sha256 ' + String(M.sha256).slice(0, 12) + '…' : ''}`) : null,
      gate.text ? h('p', { class: 'st-rule', html: inl(gate.text) }) : null,
      sets.length ? h('div', { class: 'tscroll' }, h('table', { class: 'st-table st-gate' }, h('thead', null, h('tr', null, ...[T('app.story.judge.th_set'), T('app.story.judge.th_auc'), T('app.story.judge.th_posneg'), T('app.story.judge.th_recognised_excluded'), T('app.story.judge.th_passed')].map(t => h('th', null, t)))),
        h('tbody', null, ...sets.map(([k, v]) => h('tr', null, h('th', { class: 'mono' }, k), h('td', null, `${num(v.auc, 3)} [${num(v.ci_lo, 3)}, ${num(v.ci_hi, 3)}]`), h('td', null, `${num(v.n_pos, 0)} / ${num(v.n_neg, 0)}`), h('td', null, num(v.n_recognised_excluded, 0)), h('td', null, yesNo(v.passed)[0])))))) : null,
      gate.year_mae != null ? h('div', { class: 'mono muted st-metric' }, T('app.story.judge.mae', { n: num(gate.year_mae, 1) })) : null,
      judgeDots(J),
      h('div', { class: 'tscroll' }, h('table', { class: 'st-table' }, h('thead', null, h('tr', null, ...cols.map(c => h('th', null, c[0])))),
        h('tbody', null, ...arms.map(x => h('tr', null, ...cols.map((c, i) => h(i ? 'td' : 'th', null, c[1](x)))))))),
      RG && Object.keys(RG).length ? h('div', { class: 'mono muted st-metric' }, T('app.story.judge.ragtime', { list: Object.entries(RG).map(([g, v]) => `${/^[A-Z]/.test(g) && g.length <= 3 ? T('app.arm_inline', { arm: g }) : g} ${num(v, 2)}`).join(' · ') })) : null,
      styleBars(J));
  };
  const s6Block = e => {
    const S6 = e.report && e.report.s6_auto;
    if (!e.report) return h('div', { class: 'st-expblock' }, h('h3', { class: 'st-exptitle' }, e.label), pending(T('app.story.v2_not_written')));
    if (!S6) return h('div', { class: 'st-expblock' }, h('h3', { class: 'st-exptitle' }, e.label), pending(T('app.story.s6.no_section')));
    const st = Object.entries(S6.status || {}), jp = Array.isArray(S6.judges_passed) ? S6.judges_passed : null;
    return h('div', { class: 'st-expblock' }, h('h3', { class: 'st-exptitle' }, e.label),
      h('div', { class: 'st-verdict-line' }, h('span', { class: 'kicker' }, T('app.story.s6.verdict_kicker')), h('b', null, S6.verdict || '—')),
      st.length ? h('div', { class: 'st-crit' }, h('span', { class: 'kicker' }, T('app.story.s6.per_arm')), ...st.map(([a, v]) => h('span', { class: `st-badge ${v === 'met' ? 'yes' : v === 'not met' ? 'no' : 'na'}` }, T('app.story.s6.arm_status', { arm: a, status: v })))) : null,
      jp ? h('div', { class: 'mono muted st-metric' }, T('app.story.s6.passed', { experiment: e.key, list: jp.join(', ') || T('app.none') })) : null,
      S6.rule ? h('p', { class: 'st-rule' }, h('b', null, T('app.story.rule_head') + ' '), S6.rule) : null,
      ...(S6.judges || []).map(J => judgeCard(J, jp ? jp.includes(J.id) : null)));
  };
  const cS6 = isV2 ? chap('s6auto', 0, T('app.story.s6.kicker'), T('app.story.s6.title'),
    T('app.story.s6.lede'),
    ...(hasS6 ? main.map(s6Block) : [pending(T('app.story.s6.pending'))])) : null;

  const AB_COL = ['var(--bar-neutral)', 'var(--arm-0)'];
  const abPanel = (AB, m) => {
    const W = 260, Hh = 190, L = 46, Rr = 16, Tp = 12, B = 30, recs = AB.recipes || [], cps = AB.corpora || [];
    const cell = (r, c) => (AB.cells || []).find(x => x.recipe === r && x.corpus === c);
    const vs = (AB.cells || []).flatMap(x => { const v = (x.values || {})[m]; return v ? [v.mean, v.ci_lo, v.ci_hi] : []; }).filter(v => typeof v === 'number');
    const cap = h('figcaption', null, h('b', null, m));
    if (!vs.length || cps.length !== 2) return h('figure', { class: 'st-lin' }, cap, h('p', { class: 'muted' }, T('app.not_in_report')));
    let y0 = Math.min(...vs), y1 = Math.max(...vs); const pad = (y1 - y0 || 1) * 0.1; y0 -= pad; y1 += pad;
    const sx = i => L + 30 + i * (W - L - Rr - 60), sy = v => Tp + (1 - (v - y0) / (y1 - y0)) * (Hh - Tp - B);
    let g = '';
    for (let k = 0; k <= 3; k++) { const v = y0 + (y1 - y0) * k / 3; g += `<line class="gl" x1="${L}" x2="${W - Rr}" y1="${sy(v)}" y2="${sy(v)}"/><text class="ax" x="${L - 6}" y="${sy(v) + 4}" text-anchor="end">${num(v, 2)}</text>`; }
    cps.forEach((c, i) => { g += `<text class="ax" x="${sx(i)}" y="${Hh - 10}" text-anchor="middle">${esc(T('app.story.ab.corpus_axis', { corpus: c }))}</text>`; });
    recs.forEach((r, ri) => {
      const v = cps.map(c => ((cell(r, c) || {}).values || {})[m]), off = (ri - 0.5) * 8;
      if (v.every(Boolean)) g += `<line class="ab-l" x1="${sx(0) + off}" x2="${sx(1) + off}" y1="${sy(v[0].mean)}" y2="${sy(v[1].mean)}" style="stroke:${AB_COL[ri % 2]}"/>`;
      v.forEach((x, i) => { if (!x) return; const X = sx(i) + off;
        if (typeof x.ci_lo === 'number') g += `<line class="ab-ci" x1="${X}" x2="${X}" y1="${sy(x.ci_lo)}" y2="${sy(x.ci_hi)}" style="stroke:${AB_COL[ri % 2]}"/>`;
        g += `<circle class="lin-pt" cx="${X}" cy="${sy(x.mean)}" r="5" style="fill:${AB_COL[ri % 2]}"><title>${esc(T('app.story.ab.dot_title', { recipe: r, corpus: cps[i], mean: num(x.mean), lo: num(x.ci_lo), hi: num(x.ci_hi) }))}</title></circle>`; });
    });
    return h('figure', { class: 'st-lin' }, cap, h('div', { html: svgWrap(W, Hh, g, T('app.story.ab.aria', { metric: m })) }));
  };
  const abBlock = e => {
    const AB = e.report && e.report.ablation;
    if (!AB) return null;
    return h('div', { class: 'st-expblock' }, h('h3', { class: 'st-exptitle' }, e.label, h('span', { class: 'st-tag' }, AB.exploratory === false ? T('app.story.ab.as_labelled') : T('app.story.tag.exploratory'))),
      AB.text ? h('p', { class: 'st-rule', html: inl(AB.text) }) : null,
      h('div', { class: 'st-legend' }, ...(AB.recipes || []).map((r, i) => h('span', null, h('i', { style: `background:${AB_COL[i % 2]}` }), r)), h('span', { class: 'muted' }, T('app.story.ab.legend') + (AB.heldout ? ' · ' + T('app.story.ab.heldout', { set: AB.heldout }) : ''))),
      h('div', { class: 'st-lingrid ab' }, ...(AB.metrics || []).map(m => abPanel(AB, m))),
      tableV([[T('app.results.th.metric'), r => r.m], [T('app.story.ab.th_recipe'), r => r.recipe], [T('app.story.ab.th_corpus'), r => r.corpus], [T('app.results.th.mean'), r => num(r.v.mean)], [T('app.results.th.ci95'), r => `[${num(r.v.ci_lo)}, ${num(r.v.ci_hi)}]`], [T('app.story.ab.th_seeds'), r => num(r.n_seeds, 0)]],
        (AB.metrics || []).flatMap(m => (AB.cells || []).filter(c => c.values && c.values[m]).map(c => ({ m, recipe: c.recipe, corpus: c.corpus, v: c.values[m], n_seeds: c.n_seeds }))), T('app.story.ab.table')));
  };
  const cAblation = isV2 ? chap('ablation', 0, T('app.story.ab.kicker'), T('app.story.ab.title'),
    T('app.story.ab.lede'),
    ...(hasAb ? main.map(abBlock) : [pending(T('app.story.ab.pending'))])) : null;

  // ---- sensitivities (exploratory): per variant and arm, which hypotheses the report marks supported, and S6's status
  const SENS_LABEL = { no_omr: T('app.story.sens.no_omr'), strict_coherence: T('app.story.sens.strict_coherence'), arm_C_phase_one_rule: T('app.story.sens.arm_c_p1'), h4_without_proto_blues: T('app.story.sens.h4_no_proto_blues') };  // the protocol's list (v2 PREREGISTRATION, sensitivities)
  const sensBlock = e => {
    const SE = e.report && e.report.sensitivities; if (!SE) return null;
    const vars = Object.keys(SE);
    const hypsOf = (v, a) => { const x = ((SE[v] || {}).hypotheses || {})[a]; return x ? (x.hypotheses || x) : null; };
    const arms = [...new Set(vars.flatMap(v => [...Object.keys((SE[v] || {}).hypotheses || {}), ...Object.keys((((SE[v] || {}).s6_auto) || {}).status || {})]))];
    const cellOf = (v, a) => { const H = hypsOf(v, a), st = ((((SE[v] || {}).s6_auto) || {}).status || {})[a];
      const sup = H ? Object.entries(H).filter(([, x]) => x && x.supported === true).map(([k]) => k) : null;
      return [sup == null ? null : T('app.story.sens.supported', { list: sup.join(', ') || T('app.none') }), st ? `S6 ${st}` : null].filter(Boolean).join(' · ') || '—'; };
    return h('div', { class: 'st-expblock' }, h('h3', { class: 'st-exptitle' }, e.label, h('span', { class: 'st-tag' }, T('app.story.tag.exploratory'))),
      h('div', { class: 'tscroll' }, h('table', { class: 'st-table' }, h('thead', null, h('tr', null, h('th', null, T('app.story.sens.th_variant')), ...arms.map(a => h('th', null, T('app.arm', { arm: a }))))),
        h('tbody', null, ...vars.map(v => h('tr', null, h('th', null, h('div', null, SENS_LABEL[v] || v), h('div', { class: 'mono muted' }, v)), ...arms.map(a => h('td', null, cellOf(v, a)))))))),
      srcLine(T('app.story.sens.src', { experiment: e.key })));
  };
  const cSens = isV2 ? chap('sensitivities', 0, T('app.story.sens.kicker'), T('app.story.sens.title'),
    T('app.story.sens.lede'),
    ...(hasSens ? main.map(sensBlock) : [pending(T('app.story.sens.pending'))])) : null;

  // ---- 7 listen: the report's examples, list (a) first
  let cur = null;
  const stopEx = () => { if (cur) { cur.player.destroy(); cur.tb.scrub.destroy(); cur.tb.el.remove(); tickers.delete(cur.tick); cur = null; } };
  async function playEx(id) {
    if (cur && cur.id === id) { cur.player.toggle(); return; }
    stopEx();
    const p = await getPiece(id), player = new Player(p); mainPlayer = player;
    const tb = transportBar(player, p, { link: true }); document.body.append(tb.el);
    const tick = () => { tb.update(player.t); document.querySelectorAll('.st-card').forEach(c => c.classList.toggle('playing', c.dataset.id === id && player.playing)); };
    tickers.add(tick); cur = { id, player, tb, tick }; await player.ready; player.play();
  }
  const miniCard = (id, i, co, lab) => {  // lab: the label of the list it is shown in
    const p = BY_ID.get(id);
    if (!p) return h('div', { class: 'st-card missing' }, h('span', { class: 'rank' }, i), h('div', { class: 'body' }, h('b', { class: 'mono sid' }, id.split('~').pop()), h('div', { class: 'sub' }, (S.missing_examples || []).includes(id) ? T('app.ex.file_missing') : T('app.story.listen.not_built'))));
    const m = M(p), nb = promptBars(p), ib = p.render && p.render.incipit_bars;
    const inc = hasInc(p) ? thumbBox('inc', p) : textInc(p);
    if (hasInc(p) && nb && ib) inc.classList.add('cont');  // ST5: the strip carries the continuation's hatch
    return h('div', { class: 'st-card', 'data-id': id },
      h('span', { class: 'rank' }, i), inc,
      nb ? h('div', { class: 'inc-cap' }, ib ? h('span', { class: 'pn-swatch' }) : null, ib ? h('span', null, ...tEls(T('app.card.continuation', { n: nb }), { range: h('span', { class: 'rng' }, rangeTxt(drawnRange(p))) }), promptNote(p)) : T(nb === 1 ? 'app.card.prompt_is.one' : 'app.card.prompt_is.other', { range: rangeTxt(promptRange(p)) }), ib ? pickupNote(p) : null) : null,
      staveCap(p),
      h('div', { class: 'body' }, h('b', { class: 'mono sid' }, m.sample_id || id), (lab || m.label) ? h('div', { class: 'sub st-label' }, lab || m.label) : null, h('div', { class: 'sub' }, sampleLine(p)),
        co != null ? h('div', { class: 'sub' }, T('app.story.listen.cooc', { n: co })) : null),
      h('div', { class: 'foot' }, p.audio && p.audio.length ? h('button', { class: 'pbtn sm', 'aria-label': T('app.play_aria', { title: m.sample_id || id }), html: ICON.play + ICON.pause, onclick: () => playEx(id) }) : null,
        h('span', { class: 'mono muted' }, p.duration ? fmt(lenOf(p)) : T('app.card.no_audio')), h('a', { href: `#/p/${enc(id)}`, class: 'open' }, T('app.score_link'))));
  };
  const pair = it => {
    const ref = it.closest_training_id || it.copy_source, post = it.reference_id;
    if (!ref && !post) return null;
    return h('div', { class: 'st-pair' }, ref && BY_ID.has(ref) ? h('a', { href: `#/compare/${enc(it.id)}/${enc(ref)}` }, T('app.story.listen.pair_training', { title: M(BY_ID.get(ref)).title || ref })) : null,
      post && BY_ID.has(post) ? h('a', { href: `#/compare/${enc(it.id)}/${enc(post)}` }, T('app.story.listen.pair_reference', { title: M(BY_ID.get(post)).title || post })) : null);
  };
  const room = e => {
    const rooms = e.rooms || {};
    if (!e.report) return h('div', { class: 'st-room' }, h('h3', { class: 'st-exptitle' }, e.label), pending(T('app.story.listen.pending')));
    if (!Object.keys(rooms).length) return h('div', { class: 'st-room' }, h('h3', { class: 'st-exptitle' }, e.label), h('p', { class: 'muted' }, T('app.story.listen.none')));
    return h('div', { class: 'st-room' }, h('h3', { class: 'st-exptitle' }, e.label),
      ...Object.entries(rooms).map(([arm, r]) => h('div', { class: 'st-roomarm' }, h('h4', null, T('app.arm', { arm }), PR.arms && PR.arms[arm] ? h('span', null, ` · ${PR.arms[arm].name}`) : null),
        ...r.lists.map(L => h('div', { class: `ex-list ${L.label}` },
          h('div', { class: 'ex-head' }, h('b', null, L.label === 'hindsight' ? T('app.story.listen.list_b') : T('app.story.listen.list_a')),
            h('span', null, L.label === 'hindsight' ? T('app.story.listen.list_b_sub') : T('app.story.listen.list_a_sub'))),
          L.label === 'hindsight' ? h('p', { class: 'ex-warn' }, T('app.story.listen.warn')) : null,
          h('div', { class: 'st-cards' }, ...L.items.map((it, i) => h('div', { class: 'st-slot' }, miniCard(it.id, i + 1, L.label === 'hindsight' ? it.cooccurrence_count : null, it.label), pair(it)))))))),
      srcLine(T('app.story.listen.rule', { rule: Object.values(rooms)[0].rule || '' })));
  };
  const c7 = chap('listen', 7, T('app.story.listen.kicker'), T('app.story.listen.title'),
    T('app.story.listen.lede'),
    ...main.map(room));

  // ---- 8 honesty
  const kinds = [['deviation', T('app.story.honesty.deviations'), 'dev'], ['implementation_note', T('app.story.honesty.impl_notes'), 'impl'], ['limitation', T('app.story.honesty.limitations'), 'lim']];
  const factBlock = ([k, t, cls]) => { const xs = facts.filter(f => f.kind === k); return xs.length ? h('div', { class: `st-facts ${cls}` }, h('h3', null, t, h('span', { class: 'mono' }, ` ${xs.length}`)),
    ...xs.map(f => h('div', { class: 'st-fact' }, h('b', null, f.title), h('p', { html: inl(f.text || '') })))) : null; };
  const withReport = ready.concat(ctrl && ctrl.report ? [ctrl] : []);
  // a section 11 paragraph that lists many pieces ("...: a; b; c; ..."): its opening and first items, the rest one click away
  const longList = t => {
    const i = t.indexOf(': '), items = i > 0 ? t.slice(i + 2).replace(/\.$/, '').split('; ') : [];
    if (t.length < 700 || items.length < 6) return h('p', { html: inl(t) });
    return h('div', null, h('p', { html: inl(`${t.slice(0, i + 1)} ${items.slice(0, 3).join('; ')}; …`) }),
      h('details', { class: 'st-list' }, h('summary', null, T('app.story.honesty.all_listed', { n: items.length })), h('p', { class: 'mono', html: inl(items.join('; ')) })));
  };
  const countsRows = withReport.map(e => { const R = e.report, sz = (R.population || {}).sizes || {};
    return h('tr', null, h('td', null, e.key), h('td', null, T('app.story.honesty.frozen_of', { frozen: R.runs.frozen, n: R.runs.n })), h('td', null, intl(R.runs.samples)),
      h('td', null, Object.entries(R.copy || {}).filter(([g]) => g.startsWith('model')).map(([g, c]) => `${g.replace('model:', '')} ${pctv(c.disqualified_share)}`).join(' · ') || '—'),
      h('td', null, Object.entries(sz).map(([g, n]) => `${g.replace('model:', '')} ${intl(n)}`).join(' · ')),
      h('td', { class: 'mono' }, (R.provenance.code_sha || '').slice(0, 10)), h('td', null, R.provenance.eval_tree_clean && R.provenance.prereg_committed_unchanged ? T('app.yes') : T('app.no'))); });
  const notes = withReport.flatMap(e => (e.report.notes || []).map(n => [e.key, n]));
  const c8 = chap('honesty', 8, T('app.story.honesty.kicker'), T('app.story.honesty.title'),
    T('app.story.honesty.lede'),
    facts.length ? h('div', { class: 'st-factgrid' }, ...kinds.map(factBlock)) : pending(T('app.story.honesty.no_facts')),
    withReport.some(e => (e.report.section11 || []).length) ? h('div', { class: 'st-facts impl st-s11' }, h('h3', null, T('app.story.honesty.section11')),
      ...withReport.filter(e => (e.report.section11 || []).length).map(e => h('div', { class: 'st-fact' }, h('b', null, e.label), ...e.report.section11.map(longList)))) : null,
    notes.length ? h('div', { class: 'st-facts dev' }, h('h3', null, T('app.story.honesty.notes')), ...notes.map(([k, n]) => h('div', { class: 'st-fact' }, h('b', null, k), h('p', null, n)))) : null,
    countsRows.length ? h('div', { class: 'tscroll' }, stackLabels(h('table', { class: 'st-table st-rowcards' }, h('thead', null, h('tr', null, ...[T('app.story.honesty.th.report'), T('app.story.honesty.th.frozen'), T('app.story.honesty.th.read'), T('app.story.honesty.th.copies'), T('app.story.honesty.th.analysed'), T('app.story.honesty.th.code'), T('app.story.honesty.th.clean')].map(t => h('th', null, t)))), h('tbody', null, ...countsRows)))) : pending(T('app.story.honesty.no_counts')),
    (S.facts || {}).sha256 ? srcLine(T('app.story.honesty.facts_src', { path: (S.facts || {}).path, sha: (S.facts || {}).sha256.slice(0, 12) }) + ' ' + ((S.facts || {}).source || '')) : null);

  // where the experiment stands (studio stages.py, site/stages.json: the same text on the Experiment pages)
  const STG = SITE.stages;
  const c9 = STG ? chap('next', 9, STG.kicker, STG.title, null, STG.lede_html ? h('p', { class: 'lede-2 stg-lede', html: STG.lede_html }) : null, h('div', { class: 'stg-host rise', html: STG.html })) : null;

  let io = null;
  const v = { nodes: [header('gallery'), hero, nav, c1, c2, cChanges, c3, c4, c5, c6, cS6, cLineages, cAblation, cSens, c7, c8, c9, footer()].filter(Boolean), destroy() { stopEx(); if (io) io.disconnect(); clearInterval(v._t); } };
  v.after = () => {
    const top = document.querySelector('header.top'); if (top) root.style.setProperty('--top-h', `${top.offsetHeight}px`);
    v._theme = themeVersion; v._t = setInterval(() => { if (v._theme !== themeVersion) { v._theme = themeVersion; charts.forEach(c => c._redraw && c._redraw()); } }, 300);
    // design SM11 (1badd15, the story at 390): the bar kept a chip off screen ("08 Honest" cut at the edge), marked
    // "02 The cutoff" while chapter 01 filled the view, and left a band under a header whose height changed after load.
    // The current chapter is the last one whose top has passed a line a third of the way down the space under the bar;
    // its chip is scrolled into the bar's view; the bar's offset follows the header's height.
    const bar = nav.querySelector('.wrap'), chaps = [...document.querySelectorAll('.st-chap')];
    let curId = null, raf = 0;
    const pick = () => {
      raf = 0;
      const nb = nav.getBoundingClientRect().bottom, line = nb + (innerHeight - nb) / 3;
      let c = null; for (const ch of chaps) if (ch.getBoundingClientRect().top <= line) c = ch;
      const id = c ? c.id : null;
      if (id === curId) return; curId = id;
      let on = null; navLinks.forEach(a => { const y = a.dataset.id === id; a.classList.toggle('on', y); if (y) on = a; });
      if (on && bar) { const l = on.offsetLeft - bar.offsetLeft, want = l - (bar.clientWidth - on.offsetWidth) / 2;
        if (l < bar.scrollLeft || l + on.offsetWidth > bar.scrollLeft + bar.clientWidth || Math.abs(bar.scrollLeft - want) > bar.clientWidth / 2) bar.scrollTo({ left: Math.max(0, want), behavior: reduceMotion ? 'auto' : 'smooth' }); }
    };
    const onScroll = () => { if (!raf) raf = requestAnimationFrame(pick); };
    addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll);
    const hdr = document.querySelector('header.top');
    const ro = hdr ? new ResizeObserver(() => { root.style.setProperty('--top-h', `${hdr.offsetHeight}px`); onScroll(); }) : null; if (ro) ro.observe(hdr);
    io = { disconnect() { removeEventListener('scroll', onScroll); removeEventListener('resize', onScroll); if (ro) ro.disconnect(); } };
    pick();
    if (sectionId && sectionId !== 'p') { const el = document.getElementById(sectionId); if (el) el.scrollIntoView(); }
  };
  return v;
}

function notFound() { return { nodes: [header(''), h('main', { class: 'wrap' }, h('div', { class: 'loading' }, T('app.notfound')))], destroy() {} }; }

function route() {
  if (SITE.mode === 'progress') return mount(progressView());
  const hsh = decodeURIComponent(location.hash.replace(/^#\/?/, ''));
  const parts = hsh.split('/').filter(Boolean);
  if (SITE.mode === 'results' && !(parts[0] === 'p' || parts[0] === 'compare')) return mount(resultsView());
  if (SITE.mode === 'story' && !(parts[0] === 'p' || parts[0] === 'compare')) return mount(storyView(parts[0]));
  if (parts[0] === 'p' && parts[1]) return mount(pieceView(parts.slice(1).join('/')));
  if (parts[0] === 'compare' && parts.length >= 3) return mount(compareView(parts[1], parts[2]));
  if (SITE.mode === 'compare' && PIECES.length >= 2) return mount(compareView(PIECES[0].id, PIECES[1].id));
  if (SITE.mode === 'pools') return mount(poolsView(parts[0] === 'arm' ? parts[1] : null));
  if (SITE.mode === 'piece' || PIECES.length === 1) return mount(pieceView(PIECES[0].id));
  return mount(galleryView());
}
// piece ids may contain "/" or ":" (e.g. "jrp:Jos2721"); routes encode them
window.addEventListener('hashchange', route);
document.addEventListener('keydown', ev => {
  const tg = ev.target;
  if (tg && tg.closest && tg.closest('input,select,textarea,[contenteditable]')) return;
  if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
  const p = mainPlayer; if (!p) return;
  if (ev.code === 'Space') { ev.preventDefault(); p.toggle(); }
  else if (ev.key === 'ArrowRight') p.seek(p.t + 5000);
  else if (ev.key === 'ArrowLeft') p.seek(p.t - 5000);
  else if (ev.key === 'Home') p.seek(0);
});
window.studio = { route, setTheme, get view() { return view; } };
route();
})();

// The record player and the band are the studio's shared modules (studio-modules/modules.js: ListeningGuide,
// InstrumentExplorer). This file adds the course's own parts: the mode button, the cover's ring and roll, the scene
// rail, concept demos, the timeline, the record tabs.
// musictheory Listen: interactive parts of a course chapter. Plain JS, no build step, no network beyond the page's
// own files. Data comes from data.js (window.CH), written by course/src/course/build.py.
(() => {
'use strict';
const CH = window.CH || {};
// The chrome's words come from window.UI (data.js, written by build.py in the page's language: every key read here
// through t); each call carries the English, used when UI lacks the key. {name} placeholders are filled from vars.
const UI = window.UI || {};
const t = (key, en, vars) => { let s = UI[key] || en; for (const [k, v] of Object.entries(vars || {})) s = s.split(`{${k}}`).join(v); return s; };
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const h = (tag, attrs, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') e.className = v; else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) e.append(k.nodeType ? k : document.createTextNode(k));
  return e;
};
const svgEl = (tag, attrs) => { const e = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v); return e; };
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const ICON = {
  tri: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l13-7.5z"/></svg>',
};

// ---------- theme: the top bar's switch and the page head's script (design kit 31c7f40, mt-theme.js inlined in each
// template) own data-theme / data-mode; course.js keeps no theme code

// One thing plays at a time across the page.
let stopOthers = null;
const claim = stop => {   // and on the page's sound bus (studio sound.js, window.MTSound): a guide starting stops a demo, and back
  if (stopOthers && stopOthers !== stop) stopOthers(); stopOthers = stop;
  const S = window.MTSound; if (S && !stop._bus) { stop._mt = stop._mt || { fadeOut: () => stop() }; S.claim(stop._mt); }   // _bus: the bus already claimed it (media through MTSound.play)
};

// ---------- WebAudio helpers (demos) ----------
let actx = null;
const ctx = () => (window.MTSound && window.MTSound.context && window.MTSound.context()) || (actx ||= new (window.AudioContext || window.webkitAudioContext)());
const bufCache = new Map();
async function loadBuf(url) {
  if (bufCache.has(url)) return bufCache.get(url);
  const p = (async () => {
    let data;
    if (location.protocol === 'file:') data = await new Promise((res, rej) => { const x = new XMLHttpRequest(); x.open('GET', url); x.responseType = 'arraybuffer'; x.onload = () => res(x.response); x.onerror = rej; x.send(); });
    else data = await (await fetch(url)).arrayBuffer();
    return await ctx().decodeAudioData(data);
  })();
  bufCache.set(url, p); return p;
}

// ---------- concept demos: straight vs ragged, even vs swung ----------
function demo(box) {
  const pair = box.dataset.pair.split(','), labels = box.dataset.labels.split(box.dataset.labels.includes('|') ? '|' : ',');
  const seg = h('div', { class: 'seg', role: 'group' });
  const svg = svgEl('svg', { class: 'grid-svg', viewBox: '0 0 600 120', 'aria-hidden': 'true' });
  // spec 3.13: the legend lists only what the drawn version has (an "off the beat" key with no off-beat notes misled)
  const legOff = h('span', null, h('i', { class: 'off' }), t('demo.legend_off', 'off the beat'));
  const legAcc = h('span', null, h('i', { class: 'acc' }), t('demo.legend_accomp', 'the part under the tune'));
  const legLoud = h('span', null, h('i', { class: 'loud' }), t('demo.legend_loud', 'taller bars: louder notes'));
  const legStruck = h('span', null, h('i', { class: 'struck' }), t('demo.legend_struck', 'tapering bars: struck, the sound dies away'));   // QA C15: an instrument-only demo
  box.append(seg, svg, h('div', { class: 'legend' }, h('span', null, h('i'), t('demo.legend_on', 'on the beat')), legOff, legAcc, legLoud, legStruck));
  let src = null, raf = 0, active = null;
  const stop = () => { if (src) { try { src.stop(); } catch {} src = null; } cancelAnimationFrame(raf); $$('button', seg).forEach(b => b.setAttribute('aria-pressed', 'false')); cursor.setAttribute('x1', -10); cursor.setAttribute('x2', -10); };
  let cursor;
  function draw(name) {
    const d = CH.demos[name]; svg.replaceChildren();
    seg.querySelectorAll('button').forEach((b, i) => { const on = pair[i] === name; b.classList.toggle('shown', on); if (on) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });   // design: the drawn version is marked
    const beats = d.beats, g = d.beat_group || 2, X = b => 20 + b / beats * 560;   // g: beats per bar (strong beats drawn)
    const denseD = 560 / beats < (PHONE() ? 19 : 16);   // digits that would touch: only each ONE is numbered
    const ty = PHONE() ? 128 : 116;   // on the phone the larger digits sit clear below the beat lines (QA CX3)
    svg.setAttribute('viewBox', `0 0 600 ${PHONE() ? 134 : 120}`);
    for (let b = 0; b <= beats; b++) { const down = b % g === 0; svg.append(svgEl('line', { class: 'beat' + (down ? ' down' : ''), x1: X(b), x2: X(b), y1: 14, y2: 106 })); if (b < beats && (down || !denseD)) { const tx = svgEl('text', { x: X(b) + 3, y: ty }); tx.textContent = (b % g) + 1; svg.append(tx); } }
    const struck = d.envelope === 'struck';
    const acc = d.accomp || [];   // QA C15: "With chords" drew nothing new; the part under the tune is drawn, lighter
    const ps = d.melody.concat(acc).map(m => m[2]), lo = Math.min(...ps), hi = Math.max(...ps);
    const vels = d.melody.map(m => m[3] || 90), vlo = Math.min(...vels), vhi = Math.max(...vels), vary = vhi - vlo > 8;
    const avs = acc.map(m => m[3] || 70), alo = Math.min(...avs), ahi = Math.max(...avs), avary = ahi - alo > 8;   // the part under it fades too (ch 3)
    const Yp = p => 96 - (p - lo) / Math.max(1, hi - lo) * 74;
    const bars = acc.map(([b, dur, p, v]) => ({ b, e: b + dur, y: Yp(p), h: avary ? 3 + ((v || 70) - alo) / (ahi - alo) * 5 : 5, cls: 'n acc', min: 3 }))
      .concat(d.melody.map(([b, dur, p, v]) => ({ b, e: b + dur, y: Yp(p), h: vary ? 4 + ((v || 90) - vlo) / (vhi - vlo) * 10 : 8,   // QA C15: louder notes are taller bars
        cls: 'n' + (Math.abs(b - Math.round(b)) < 1e-3 ? '' : ' off'), min: 4 })));
    for (const r of bars) {   // QA CZ6: a held note stops where a later note at an overlapping height begins
      const nx = bars.filter(o => o.b > r.b + 1e-6 && Math.abs(o.y - r.y) < (o.h + r.h) / 2 + 1).reduce((m, o) => Math.min(m, o.b), Infinity);
      const full = Math.max(r.min, X(r.e) - X(r.b) - 2), lim = nx < Infinity ? X(nx) - X(r.b) - 2 : Infinity, w = Math.max(2, Math.min(full, lim));
      if (struck) { const x0 = X(r.b), t = Math.max(.6, r.h * .12);   // a struck note: full height at the strike, fading to a hair
        svg.append(svgEl('path', { class: r.cls, d: `M${x0} ${r.y - r.h / 2}L${x0 + w} ${r.y - t / 2}L${x0 + w} ${r.y + t / 2}L${x0} ${r.y + r.h / 2}Z` })); continue; }
      svg.append(svgEl('rect', { class: r.cls, x: X(r.b), y: r.y - r.h / 2, width: w, height: r.h, rx: Math.min(r.cls.includes('acc') ? 2.5 : 4, r.h / 2) }));
    }
    legStruck.hidden = !struck;
    legAcc.hidden = !acc.length;
    legLoud.hidden = !vary;
    legOff.hidden = d.melody.every(([b]) => Math.abs(b - Math.round(b)) < 1e-3);
    cursor = svgEl('line', { class: 'cur', x1: -10, x2: -10, y1: 8, y2: 110 }); svg.append(cursor);
    return X;
  }
  pair.forEach((name, i) => seg.append(h('button', { type: 'button', 'aria-pressed': 'false', html: ICON.tri + labels[i], onclick: async ev => {
    const btn = ev.currentTarget, was = btn.getAttribute('aria-pressed') === 'true';
    stop(); if (was) return;
    claim(stop); inPress(); btn.setAttribute('aria-pressed', 'true'); active = name;   // inPress: Safari, before the await (Q-RESUME)
    const X = draw(name), d = CH.demos[name], buf = await loadBuf(d.file); if (active !== name || btn.getAttribute('aria-pressed') !== 'true') return;
    const { c, out } = bus(); await c.resume(); src = c.createBufferSource(); src.buffer = buf; const t0 = c.currentTime + .03; const gn = c.createGain(); gn.gain.setValueAtTime(0, t0); gn.gain.linearRampToValueAtTime(1, t0 + FADE_IN); src.connect(gn); gn.connect(out); src.start(t0);   // fades and level: the bus
    const spb = 60 / d.tempo; src.onended = () => { if (active === name) stop(); };
    const step = () => { const b = (c.currentTime - t0) / spb; if (b <= d.beats + .5) { const x = X(Math.min(b, d.beats)); cursor.setAttribute('x1', x); cursor.setAttribute('x2', x); raf = requestAnimationFrame(step); } };
    step();
  } })));
  draw(pair[1]);
}


// ---------- meanwhile ----------
function meanwhile(box) {
  // design spec 3.7: packed, not to scale. Each lane keeps its order; the step between neighbours is at most one card
  // plus 24 px, and a long skip is marked on the axis ("· 45 years ·"); every lane starts in the first view. Cards go
  // into the page in year order, so on the phone (CSS) the strip is a list by year with the lane named on each card.
  // Each lane is as tall as its tallest card plus 24 px, under its own label gutter (design gate, 93477f4).
  const M = CH.meanwhile, hasClip = id => M.some(m => m.lane === id && m.clip) ? 1 : 0;
  const lanes = [...CH.meanwhile_lanes].sort((a, b) => hasClip(a.id) - hasClip(b.id));   // lanes that play sit lowest, next to what follows (the 1,800 px rule)
  const PX = 6, CARD = 228, STEP_MIN = CARD + 10, STEP_MAX = CARD + 24, TOP = 40, X0 = 0, LABEL = 26, PAD = 16;
  const scroller = $('.mw', box), inner = h('div', { class: 'mw-inner' });
  scroller.append(inner);
  inner.append(h('div', { class: 'mw-axis', style: `top:${TOP - 18}px` }));
  const pos = new Map(), breaks = [], laneEnd = []; let W = 0;
  const laneEls = lanes.map(ln => { const el = h('div', { class: 'mw-lane' }, h('span', { class: 'mw-lane-lab' }, ln.label)); inner.append(el); return el; });
  lanes.forEach((ln, li) => {
    const items = M.filter(m => m.lane === ln.id).sort((a, b) => a.year - b.year);
    let x = X0, prev = null;
    for (const m of items) {
      if (prev) {
        const dy = m.year - prev.year;
        const step = Math.min(STEP_MAX, Math.max(STEP_MIN, CARD + dy * PX));
        if (dy * PX > STEP_MAX - CARD && dy >= 10) breaks.push([x + CARD + (step - CARD) / 2, dy]);
        x += step;
      }
      pos.set(m, { x, li, lane: ln.label }); prev = m; W = Math.max(W, x + CARD + 56);   // room past the last card for the edge fade
      laneEnd[li] = x + CARD;
    }
  });
  // the breaks sit on the axis above the lanes, clear of the lane labels; two that would touch keep the first
  let lastB = -1e9;
  for (const [bx, dy] of breaks.sort((p, q) => p[0] - q[0])) {
    if (bx - lastB < 120) continue; lastB = bx;
    inner.append(h('span', { class: 'mw-break mono', style: `left:${bx}px;top:${TOP - 34}px` }, t('meanwhile.gap_years', '\u00b7 {n} years \u00b7', { n: dy })));
  }
  inner.style.width = `${W}px`;
  const cards = [];
  for (const m of M.slice().sort((a, b) => a.year - b.year)) {
    const p = pos.get(m); if (!p) continue;
    const card = h('article', { class: `mw-card ${m.lane}${m.bridge ? ' bridge' : ''}`, id: m.id ? `mw-${m.id}` : null, tabindex: '0', style: `left:${p.x}px` },
      m.img ? h('div', { class: 'img' + (m.fit && m.fit !== 'cover' ? ' mw-' + m.fit : ''), style: m.y ? `--mw-y:${m.y}` : null }, h('img', { src: m.img, alt: m.alt || m.title, loading: 'lazy' }))   // the band by the picture's shape (design 31c7f40)
        : h('div', { class: 'img mw-yr', 'aria-hidden': 'true' }, h('span', null, ((m.when || '').match(/\d{4}(?:[–-]\d{2,4})?/) || [String(m.year)])[0])),   // spec 3.13: one picture band for every card; design CH10-D: the plate shows the year alone ("1899 (dated 1900)" wrapped through the staff lines); the card's date line keeps the full text
      h('div', { class: 'tx' }, m.bridge ? h('span', { class: 'bridge-tag' }, t('meanwhile.bridge_tag', 'Bridge')) : null,
        h('div', { class: 'y' }, m.when || String(m.year), h('span', { class: 'mw-lane-tag' }, '\u00a0\u00b7 ' + p.lane)), h('h4', { html: m.title }), h('p', { html: m.text }),
        m.clip ? h('button', { type: 'button', class: 'hear mw-hear', id: `mw-h-${m.id || Math.round(m.year)}`, 'data-src': m.clip.src, 'data-t0': m.clip.t0, 'data-t1': m.clip.t1,
          html: `<span class="hear-i" aria-hidden="true"></span><span class="hear-l">${m.clip.label}</span>` }) : null,
        (m.credit || []).length ? h('p', { class: 'mw-credit', html: m.credit.join(' ') }) : null));   // design CH10-C: outside the clamp
    inner.append(card); cards.push([card, p.li]);
  }
  // a borrowed record names its chapter under its button (context chapter rule)
  for (const m of M) if (m.clip && m.clip.from) {
    const b = document.getElementById(`mw-h-${m.id || Math.round(m.year)}`);
    const [pre, post] = t('tokens.from_chapter', 'from {chapter_link}\u00a0\u00b7 {rec}').split('{chapter_link}');   // the link sits where the sentence puts it
    if (b) b.after(h('span', { class: 'hear-from mono' }, pre, h('a', { class: 'ch-ref', href: m.clip.from.href }, m.clip.from.text), (post || '').split('{rec}').join(m.clip.from.rec)));
  }
  $$('.mw-hear', inner).forEach(hearButton);
  const lay = () => {      // lane heights from the cards as drawn (the phone's list ignores these: CSS)
    if (getComputedStyle(cards.length ? cards[0][0] : inner).position !== 'absolute') return;
    cards.forEach(c => c[0].style.removeProperty('height'));
    const tall = lanes.map((_, li) => Math.max(120, ...cards.filter(c => c[1] === li).map(c => c[0].offsetHeight)));
    cards.forEach(c => { c[0].style.height = `${tall[c[1]]}px`; c[0].style.setProperty('--h', `${tall[c[1]]}px`); });   // --h: its height at rest (CZ13: it grows when open)
    let y = TOP;
    lanes.forEach((_, li) => {
      laneEls[li].style.top = `${y}px`;
      cards.filter(c => c[1] === li).forEach(c => { c[0].style.top = `${y + LABEL}px`; });
      y += LABEL + tall[li] + PAD;
    });
    inner.style.height = `${y}px`;
  };
  lay();
  if (document.fonts) document.fonts.ready.then(lay);
  $$('img', inner).forEach(i => i.addEventListener('load', lay));
  addEventListener('resize', () => { clearTimeout(lay._t); lay._t = setTimeout(lay, 120); });
  const fades = () => {
    const more = scroller.scrollWidth > scroller.clientWidth + 2;
    scroller.style.setProperty('--fl', '0px');   // QA C18: the lane titles sit at the left edge; only the right edge fades
    scroller.style.setProperty('--fr', more && scroller.scrollLeft + scroller.clientWidth < scroller.scrollWidth - 4 ? '72px' : '0px');
  };
  scroller.addEventListener('scroll', fades, { passive: true });
  addEventListener('resize', fades);
  fades();
  // drag to scroll with a mouse; arrows step a few years
  let sx = 0, sl = 0, down = false;
  scroller.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') return; down = true; sx = e.clientX; sl = scroller.scrollLeft; scroller.classList.add('drag'); });
  addEventListener('pointerup', () => { down = false; scroller.classList.remove('drag'); });
  addEventListener('pointermove', e => { if (down) scroller.scrollLeft = sl - (e.clientX - sx); });
  // design CR5 (its first option): each lane scrolls by its own content. A lane packed shorter than the strip holds its
  // last card at the left edge once the lane has nothing later, so no lane shows its title over an empty row; "Later"
  // goes on to the end of the longest lane
  const lastCard = lanes.map((_, li) => { const own = cards.filter(c => c[1] === li); return own.length ? own[own.length - 1][0] : null; });
  const hold = () => {
    const abs = cards.length && getComputedStyle(cards[0][0]).position === 'absolute', sl = scroller.scrollLeft;
    lastCard.forEach((c, li) => { if (!c) return; const x = laneEnd[li] - CARD; c.style.left = `${abs ? Math.max(x, sl + 1) : x}px`; c.classList.toggle("held", abs && sl + 1 > x); });
  };
  scroller.addEventListener('scroll', hold, { passive: true }); addEventListener('resize', hold); hold();
  const arrows = $$('.mw-arrows button', box), endLeft = () => scroller.scrollWidth - scroller.clientWidth;
  const arrowState = () => arrows.forEach(b => { const off = +b.dataset.dir > 0 ? scroller.scrollLeft >= endLeft() - 1 : scroller.scrollLeft <= 1; b.setAttribute('aria-disabled', String(off)); });
  arrows.forEach(b => b.addEventListener('click', () => scroller.scrollBy({ left: (+b.dataset.dir) * STEP_MAX * 2, behavior: reduce ? 'auto' : 'smooth' })));
  scroller.addEventListener('scroll', arrowState, { passive: true }); addEventListener('resize', arrowState); arrowState();
}

// A module mounts when its slot nears the viewport, or once the page has loaded and gone idle, whichever is first:
// the first paint never waits for it (the guide's engraved score is large), and it is always there a moment later.
// A deep link (#scene-3, #src-4) is re-applied after a late mount moves the page, until the reader scrolls themselves.
let readerMoved = false;
for (const ev of ['wheel', 'touchstart', 'keydown', 'pointerdown']) addEventListener(ev, () => { readerMoved = true; }, { once: true, passive: true });
const keepHash = () => {
  if (readerMoved || !location.hash) return;
  const t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (t) requestAnimationFrame(() => t.scrollIntoView({ block: 'start' }));
};
if (document.fonts) document.fonts.ready.then(keepHash);
// the hero's meta line: once its counts take more than one line it becomes a list, one count to a line, so no "·"
// ends or starts a line (design minor on 783d462, at 1440)
{
  const span = document.querySelector('.cover .cv-span');
  const stack = () => {
    if (!span) return;
    span.classList.remove('stack');
    const n = [...span.querySelectorAll('.nw')];
    if (n.length > 1 && n.some(e => Math.abs(e.offsetTop - n[0].offsetTop) > 2)) span.classList.add('stack');
  };
  stack();
  if (document.fonts) document.fonts.ready.then(stack);
  let st; addEventListener('resize', () => { clearTimeout(st); st = setTimeout(stack, 100); });
}
function whenNear(el, fn) {
  let done = false;
  const go = () => { if (done) return; done = true; if (io) io.disconnect(); fn(); keepHash(); };
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) go(); }, { rootMargin: '700px 0px' }) : null;
  if (io) io.observe(el);
  const idle = () => (window.requestIdleCallback ? requestIdleCallback(go, { timeout: 1500 }) : setTimeout(go, 600));
  if (document.readyState === 'complete') idle(); else addEventListener('load', idle, { once: true });
}

// ---------- the studio's shared ListeningGuide (studio-modules/modules.js) plays each record; one instance per tab.
// It mounts when its slot nears the viewport (its score is large) or when the cover's ring asks for it.
function studioGuides(box) {
  const tabs = h('div', { class: 'cg-tabs', role: 'tablist', 'aria-label': t('guide.tabs_aria', 'Records') }), host = h('div', { class: 'cg-host' });
  box.append(tabs, host);
  let g = null, cur = -1;
  const subs = new Set(), emit = (ev, gi) => subs.forEach(f => f(ev, cur, gi));
  const open = i => {
    if (cur === i && g) return g;
    if (g) g.destroy();
    host.replaceChildren();
    cur = i;
    $$('.cg-tab', tabs).forEach((b, k) => b.setAttribute('aria-selected', String(k === i)));
    g = new window.StudioModules.ListeningGuide(host, CH.guides[i]);
    const gi = g, stop = () => gi.pause();   // bound to this instance: after a tab switch it must not pause the new guide
    stop._bus = true;   // the guide plays through MTSound.play, which claims the bus with its own owner: a second claim here, on every
    // 'time' event, faded the guide's own audio out each frame and re-armed its pause, so it played on at gain 0 and Stop did nothing (owner, pub-db26f4b)
    g.on('time', () => claim(stop));
    if (gi.audio) for (const ev of ['play', 'pause', 'ended']) gi.audio.addEventListener(ev, () => { if (gi === g) emit(ev, gi); });
    emit('open', gi);
    return g;
  };
  // data-sm-guide-tab: the studio module opens this tab when a "Show it on the score" press targets its guide (studio, M-R3)
  CH.guides.forEach((s, i) => tabs.append(h('button', { class: 'cg-tab', type: 'button', role: 'tab', 'aria-selected': String(i === 0), 'data-sm-guide-tab': s.id, onclick: () => open(i) },
    h('b', null, s.title), h('span', null, [s.performer, s.recorded].filter(Boolean).join('\u00a0\u00b7\u00a0')))));   // the year never wraps alone; a render has no year (design ch 10 minor: no dangling dot)
  whenNear(box, () => { if (cur < 0) open(0); });
  return { open, on: f => subs.add(f), get g() { return g; }, get cur() { return cur; } };
}

// ---------- the cover's roll (world V) or staff strip (worlds I to IV): the chapter's span, its first synced music
// example punched (or inked) behind the light and printed ahead of it; the light follows the guide while it plays.
const DIAT = { 0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 4, 7: 4, 8: 5, 9: 5, 10: 6, 11: 6 };   // flat spelling
function coverRoll(box) {
  const svg = $('.roll-svg', box), strip = $('.roll-strip', box), ref = $('.cv-years:not(.cv-years-up) .cv-years-in', box);   // the row under the strip (the upper one is hidden on the phone)
  if (!svg || !strip || !ref) return null;
  const a = +box.dataset.from, b = +box.dataset.to, bar = box.dataset.bar ? +box.dataset.bar : null, tech = box.dataset.tech;
  // the strip belongs to the hero's record (owner on the preview: "when I hit play, the score doesn't move"; director
  // 2026-11-30: never draw notes that are not sounding). Where the hero's guide has a synced score the strip carries it,
  // as before; where it is a record only (7 chapters), the strip keeps its staff and era band, draws no notes, and its
  // light runs on that record's own clock (it used to show another track's notes, standing still)
  const gs = CH.guides || [], hring = $('.cv-play'), hi = hring ? +hring.dataset.track : -1;
  const rec = hi >= 0 && !!gs[hi] && !(gs[hi].score && gs[hi].score.notes && gs[hi].score.notes.length);
  const gi = rec ? hi : gs.findIndex(g => g.score && g.score.notes && g.score.notes.length);
  const G = !rec && gi >= 0 ? CH.guides[gi] : null;
  let geo = null, nowX = 0, dur = 0;
  // a record's strip says what its light measures (design 0332c6e): the elapsed m:ss rides the light (6 px right of it,
  // left of it within 56 px of the end); the record's length, once known, ends 6 px before the light's end (never past
  // the 1909 bar) and steps aside while the elapsed time is within 8 px of it
  const span = c => { const e = strip.appendChild(Object.assign(document.createElement('span'), { className: c })); e.setAttribute('aria-hidden', 'true'); return e; };   // the record's own controls say the time; the strip's figures are not read twice (design 7f1a135)
  const lab = rec ? span('roll-t') : null, tot = rec ? span('roll-dur') : null;
  const mss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
  let shown = -1, last = 0;   // last: the record's last real time, so a redraw puts the light where the sound is, not at the label's whole second (design 7f1a135)
  const stamp = t => { if (!lab) return; const s = Math.max(0, Math.floor(t)); if (s !== shown) { shown = s; lab.textContent = mss(s); } };
  const place = () => {
    if (!lab || !geo) return;
    const w = lab.offsetWidth, l = nowX > geo.xEnd - 56 ? nowX - 6 - w : nowX + 6, tw = tot.offsetWidth, tl = geo.xEnd - 6 - tw;
    lab.style.left = `${f(l)}px`; tot.style.left = `${f(tl)}px`;
    tot.style.visibility = tw && l + w > tl - 8 && l < tl + tw + 8 ? 'hidden' : '';
  };
  const length = a => { if (rec && a && isFinite(a.duration) && a.duration > 0) { dur = a.duration; tot.textContent = mss(dur); place(); } };
  stamp(0);
  const f = x => Math.round(x * 100) / 100;
  function draw() {
    const W = strip.clientWidth, H = strip.clientHeight;
    if (!W || !H) return;
    const sr = strip.getBoundingClientRect(), rr = ref.getBoundingClientRect();
    const yx = y => rr.left - sr.left + (y - a) / (b - a) * rr.width;
    const phone = W < 760;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    let base = '', behind = '', ahead = '';
    const mid = H / 2, gap = phone ? 5 : 6;
    if (tech === 'staff' || rec) for (let k = -2; k <= 2; k++) base += `<line x1="0" x2="${W}" y1="${f(mid + k * gap)}" y2="${f(mid + k * gap)}" stroke="${tech === 'staff' ? 'var(--era-ink)' : 'oklch(20% 0.02 160)'}" stroke-width="0.7" opacity="0.45"/>`;   // a record on a roll (blues-and-jazz-age) gets the empty staff too (design 0332c6e)
    if (!G && !rec) { svg.innerHTML = base; geo = null; return; }
    let xEnd = bar ? yx(bar) - 26 : yx(b) - 28;
    const leftNote = $('.roll-note.left', box);   // a note set left of the bar: the music stops short of it
    if (leftNote && leftNote.offsetParent) xEnd = Math.min(xEnd, leftNote.getBoundingClientRect().left - sr.left - 18);
    const xa = yx(a) + 8;
    let x0, t0, tEnd, X;
    if (rec) {   // a record: the light crosses the strip from its start (at rest) to its end over the record's length
      x0 = xa; t0 = tEnd = 0;
      X = t => x0 + (dur > 0 ? Math.min(1, Math.max(0, t / dur)) : 0) * (xEnd - x0);
    } else {
      const notes = G.score.notes;   // [id, on ms, off ms, midi, staff]
      const yr = parseInt(G.composed || G.recorded, 10) || a;
      x0 = yx(Math.min(Math.max(yr, a), bar || b));
      x0 = Math.max(xa, Math.min(x0, xEnd - Math.min(phone ? 150 : 320, (xEnd - xa) * 0.8)));
      t0 = Math.min(...notes.map(n => n[1])) / 1000;
      const pxs = (phone ? 33 : 52) * Math.max(1, rr.width / 1312);
      tEnd = t0 + (xEnd - x0) / pxs;
      X = t => x0 + (t - t0) * pxs;
      if (tech === 'roll') {
        const k = Math.max(1, rr.width / 1312), top = phone ? 12 : 16 * k, bot = H - (phone ? 12 : 16 * k), r = phone ? 1.05 : 1.55 * k, step = phone ? 2.6 : 3.7 * k, ph = phone ? 1.9 : 2.7 * k;
        const Y = m => bot - (Math.min(92, Math.max(32, m)) - 32) / 60 * (bot - top);
        for (const [, on, off, m] of notes) {
          const s = on / 1000; if (s >= tEnd) continue;
          const xa_ = X(s); let xb = Math.min(X(off / 1000), xEnd); if (xb - xa_ < step) xb = xa_ + step;
          const y = f(Y(m));
          for (let p = xa_ + r; p <= xb - 1.2 + r; p += step) behind += `<circle cx="${f(p)}" cy="${y}" r="${f(r + 0.7)}" fill="oklch(76% 0.05 80)"/><circle cx="${f(p)}" cy="${y}" r="${r}" fill="oklch(26% 0.03 155)"/>`;
          ahead += `<rect x="${f(xa_)}" y="${f(Y(m) - ph / 2)}" width="${f(Math.max(0.8, xb - 1.2 - xa_))}" height="${ph}" fill="oklch(20% 0.02 160)" opacity="0.78"/>`;
        }
      } else {
        const cnt = {}; for (const n of notes) { const s = n[1] / 1000; if (s >= t0 && s < tEnd) cnt[n[4]] = (cnt[n[4]] || 0) + 1; }
        const top = Object.keys(cnt).map(Number).filter(k => cnt[k] >= 3).sort((p, q) => p - q)[0] ?? notes[0][4];   // design 59c5994: the highest staff that sounds here
        const Y = m => { const d = Math.min(46, Math.max(22, (Math.floor(m / 12) - 1) * 7 + DIAT[m % 12])); return mid + 2 * gap - (d - 30) * gap / 2; };
        for (const [, mm, ms] of (G.score.measures || [])) { const s = ms / 1000; if (s > t0 && s < tEnd) base += `<line x1="${f(X(s) - 3)}" x2="${f(X(s) - 3)}" y1="${f(mid - 2 * gap)}" y2="${f(mid + 2 * gap)}" stroke="var(--era-ink)" stroke-width="0.8" opacity="0.6"/>`; }
        for (const [, on, , m, st] of notes) {
          const s = on / 1000; if (s >= tEnd || st !== top) continue;
          const x = f(X(s) + 4), y = f(Y(m)), e = `<ellipse cx="${x}" cy="${y}" rx="3.3" ry="2.35" transform="rotate(-20 ${x} ${y})" fill="var(--era-ink)"/>`;
          behind += e; ahead += e;
        }
      }
    }
    svg.innerHTML = `<defs><clipPath id="rc-b"><rect class="cb" x="0" y="0" width="0" height="${H}"/></clipPath><clipPath id="rc-a"><rect class="ca" x="0" y="0" width="${W}" height="${H}"/></clipPath>`
      + `<linearGradient id="rlift" x1="0" x2="1"><stop offset="0" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/><stop offset="0.45" stop-color="oklch(99% 0.01 90)" stop-opacity="0.36"/><stop offset="0.55" stop-color="oklch(99% 0.01 90)" stop-opacity="0.36"/><stop offset="1" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/></linearGradient></defs>`
      + base + `<g clip-path="url(#rc-b)">${behind}</g><g clip-path="url(#rc-a)" opacity="${tech === 'roll' ? 1 : 0.28}">${ahead}</g>`
      + `<g class="rlight"><rect x="-16" y="0" width="32" height="${H}" fill="url(#rlift)"/><rect x="-1" y="0" width="2" height="${H}" fill="oklch(99% 0.01 90)"/></g>`;
    geo = { X, x0, xEnd, t0, tEnd, W };
    setX(rec ? X(reduce ? 0 : last) : nowX ? Math.min(Math.max(nowX, x0), xEnd) : X(t0 + 0.42 * (tEnd - t0)));   // a record's light stays at its time through a redraw
  }
  function setX(x) {
    if (!geo) return;
    x = Math.max(0, Math.min(geo.W, x));   // a span too short for its music (the phone) can put the light off the strip
    nowX = x;
    const cb = $('.cb', svg), ca = $('.ca', svg), l = $('.rlight', svg);
    cb.setAttribute('width', f(x)); ca.setAttribute('x', f(x)); ca.setAttribute('width', f(Math.max(0, geo.W - x)));
    l.setAttribute('transform', `translate(${f(x)} 0)`);
    if (lab) place();
  }
  let raf = 0;
  function follow(guide) {
    cancelAnimationFrame(raf);
    if (!geo || !guide || !guide.audio) return;
    if (rec) meta(guide);
    if (reduce) return;   // reduced motion: the light stays at rest; a record's time still counts (meta's timeupdate)
    const step = () => { if (!geo) return; const t = guide.audio.currentTime; if (rec) { last = t; length(guide.audio); stamp(t); } setX(Math.min(Math.max(geo.X(t), geo.x0), geo.xEnd)); if (!guide.audio.paused) raf = requestAnimationFrame(step); };
    step();
  }
  draw();
  let rt = 0;
  addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { nowX = 0; draw(); }, 120); });
  if (document.fonts) document.fonts.ready.then(() => { nowX = 0; draw(); });
  // a record's length as soon as its audio knows it; at its end the light and the time go back to rest (design 0332c6e)
  function meta(guide) {
    const a = guide && guide.audio; if (!rec || !a || a._mtRoll) return; a._mtRoll = true;
    length(a); a.addEventListener('loadedmetadata', () => length(a));
    if (reduce) a.addEventListener('timeupdate', () => { length(a); stamp(a.currentTime); });   // a few times a second; the label changes once a second (design 7f1a135)
    a.addEventListener('ended', () => { cancelAnimationFrame(raf); last = 0; stamp(0); setX(geo ? geo.x0 : 0); });
  }
  return { gi, follow, rec, meta };
}

// ---------- the years by the strip: every tick keeps its label (spec 3.2), in at most two rows: one under the strip,
// and when one row would crowd, every other year hangs above it. Within a row a label sits right of its tick (or left
// of it near the end), wraps to a narrower box rather than reach the next tick, and never covers another tick, so the
// short ticks cross no words. On the phone the years are a two-row list (CSS) instead of a hidden scroll.
function fitYears(box) {
  const down = $('.cv-years:not(.cv-years-up) .cv-years-in', box), up = $('.cv-years-up .cv-years-in', box);
  const ys = $$('.yr', box);
  if (!ys.length || !down) return;
  // a short label stays whole: "In C", "La mer", "rock and roll" broke a word per line at 1024/768 (design on 5964a9e)
  ys.forEach(y => { const l = y.querySelector('.yl'); if (l && l.textContent.trim().length <= 14) l.textContent = l.textContent.trim().replace(/ /g, ' '); });
  const phone = matchMedia('(max-width: 760px)');
  const fit = () => {
    ys.forEach(y => { down.append(y); y.classList.remove('up', 'flip', 'yo', 'yx', 'lv2'); y.removeAttribute('title'); y.style.maxWidth = ''; y.style.removeProperty('--lv'); });
    if (up) up.style.height = '0px';
    if (phone.matches) { down.style.height = ''; return; }
    const W = down.clientWidth, xs = ys.map(y => parseFloat(y.style.getPropertyValue('--x')) / 100 * W);
    // each label's natural width (up to 14rem) and its narrowest (its longest word): it may wrap anywhere between
    const nat = ys.map(y => { y.style.maxWidth = '14rem'; return y.offsetWidth; });
    const narrow = ys.map(y => { y.style.width = 'min-content'; const w = y.offsetWidth; y.style.width = ''; return w; });
    const set = (i, w, flip) => { ys[i].style.maxWidth = `${Math.ceil(Math.max(narrow[i], Math.min(nat[i], w)))}px`; ys[i].classList.toggle('flip', flip); return ys[i].offsetWidth; };
    // a small search for each year's row and side (right of its tick, or left): a label never covers a tick of its own
    // row, never touches its neighbours (8 px) and never passes the content edge; feasibility is judged at each label's
    // narrowest width, one row is preferred to two, the right side to the left, and the row whose last tick is older
    const all = ys.map((_, i) => i);
    let CLEAR = 16;   // spec 3.7: 16 px between neighbours where it fits (1843 and 1887 crowded at 8), else 8
    let FACE = 28;    // a right-set label after a left-set one: their words face each other (design on 5964a9e, ch 8: 15-30 px read across); 20, then 12, where nothing fits
    const search = nrows => {
      let nodes = 0;
      const go = (k, st, acc) => {   // st: [edge, last tick] for each row
        if (k === all.length) return acc;
        if (++nodes > 40000) return null;
        const i = all[k], x = xs[i];
        const pref = nrows === 1 ? [0] : (st[0][1] <= st[1][1] ? [0, 1] : [1, 0]);
        for (const r of pref) for (const flip of [false, true]) {
          const [edge, tick, lastLeft] = st[r];
          if (x <= edge + CLEAR) continue;
          if (!flip && x + narrow[i] > W) continue;
          if (flip && (x - narrow[i] < Math.max(edge, tick) + (lastLeft ? FACE : CLEAR) || x - narrow[i] < 0)) continue;   // nor past the left edge (design on 709d84c: ch 2, ch 6 at 768)
          const s2 = st.map(v => v.slice());
          s2[r] = [flip ? x : x + narrow[i], x, !flip];
          const res = go(k + 1, s2, [...acc, [i, r, flip]]);
          if (res) return res;
        }
        return null;
      };
      return go(0, [[-Infinity, -Infinity], [-Infinity, -Infinity]], []);
    };
    let plan = search(1) || (up && search(2));
    if (!plan) { CLEAR = 8; FACE = 20; plan = search(1) || (up && search(2)); }
    if (!plan) { FACE = 14; plan = search(1) || (up && search(2)); }   // a dense line keeps every label whole at 14 px (12 as measured) rather than hide some
    // (no 8 px pass: design on 5964a9e ruled facing captions under 12 px apart read as one line; better a label waits)
    // the last resort, where no layout fits every whole label (1024 and 768: design on 709d84c, ch 0 and ch 10 labels
    // printed over each other; Q-YEARS): label by label, the first row and side where it fits at its narrowest; else the
    // year alone (its words in a tooltip); else nothing at this width. No two labels touch, none passes the edge
    if (!plan) {
      // design's ruling on 5964a9e: the labels that matter go first, so the ones that wait are the least important.
      // First the 1909 rule's year and any year the chapter's own text names, then the rest, left to right. A label takes
      // the first row and side where its words stay clear of every placed label (12 px when they face each other, 8
      // otherwise), cover no other tick and have no placed label over their own tick; else it waits for a wider screen
      const cap = [...document.querySelectorAll('.cover figcaption, .cover .cv-lede')].map(e => e.textContent).join(' ');   // the hero's caption
      const prose = [...document.querySelectorAll('.prose')].map(e => e.textContent).join(' ');                                 // the scenes
      const yearOf = i => ((ys[i].querySelector('b') || {}).textContent || '').trim();
      const named = (y, txt) => y && new RegExp(`(^|\\D)${y}(\\D|$)`).test(txt);
      const key = i => { const y = yearOf(i); return y === '1909' ? 0 : named(y, cap) ? 1 : named(y, prose) ? 2 : 3; };   // 1909 first, then the caption's years, then the scenes'
      const order = [...all].sort((a, b) => key(a) - key(b) || xs[a] - xs[b]);
      const placed = [[], [], [], []];   // 0 down, 1 up, 2 and 3 their second (staggered) levels
      const fits = (r, L, R, x, flip) => L >= 0 && R <= W && placed[r].every(p => {
        const facing = (p.r <= L && !p.flip && flip) || (R <= p.l && !flip && p.flip);
        const gap = facing ? 14 : 8;   // 14 placed, 12 as measured
        return (R + gap <= p.l || p.r + gap <= L) && !(p.x > L && p.x < R) && !(x > p.l && x < p.r);
      }) && (r >= 2 ? placed[r - 2].every(p => !(x > p.l - 4 && x < p.r + 4))     // a staggered tick crosses no first-level words
                    : placed[r + 2].every(p => !(p.x > L - 4 && p.x < R + 4)));    // nor does a first-level label cover a staggered tick
      plan = [];
      for (const i of order) {
        const x = xs[i], w = narrow[i];
        let put = null;
        for (const r of (up ? [0, 1, 2, 3] : [0, 2])) { for (const flip of [false, true]) {
          const L = flip ? x - w : x, R = flip ? x : x + w;
          if (fits(r, L, R, x, flip)) { put = [i, r, flip]; placed[r].push({ l: L, r: R, x, flip }); break; } } if (put) break; }
        if (!put) { ys[i].classList.add('yx'); put = [i, 0, false]; }
        plan.push(put);
      }
      plan.sort((a, b) => xs[a[0]] - xs[b[0]]);   // the width pass reads each row left to right
      FACE = 14;
    }
    // rows: 0 down, 1 up, 2 down's second level, 3 up's second level (the staggered labels, their ticks drawn longer)
    const rows = [[], [], [], []];
    const flips = {};
    for (const [i, r, flip] of plan) { if (ys[i].classList.contains('yx')) continue; rows[r].push(i); flips[i] = flip; }   // a hidden label takes no room
    // then each label takes as much width as its row allows: up to the next tick, less what a next left-set label needs;
    // a first-level label also stops short of the ticks of its row's second level, which pass through it
    rows.forEach((row, ri) => {
      const through = ri < 2 ? rows[ri + 2].map(i => xs[i]) : [];
      let edge = -Infinity;
      for (const [k, i] of row.entries()) {
        const x = xs[i], next = row[k + 1];
        const nx = Math.min(next == null ? W + 8 : xs[next], ...through.filter(t => t > x));
        const px = Math.max(k ? xs[row[k - 1]] : -Infinity, ...through.filter(t => t < x));
        const prevLeft = k > 0 && !flips[row[k - 1]];
        if (flips[i]) { set(i, Math.min(x, x - Math.max(edge, px)) - (prevLeft ? FACE : 8), true); edge = x; continue; }   // never past the left edge; facing words keep FACE
        let room = Math.min(nx - 8, W) - x;
        if (next != null && flips[next]) room = Math.min(room - narrow[next] - FACE, Math.max(narrow[i], (nx - x) / 2 - FACE / 2));   // share the gap with a left-set next label, FACE between their words
        edge = x + set(i, room, false);
      }
    });
    if (up) [...rows[1], ...rows[3]].forEach(i => { up.append(ys[i]); ys[i].classList.toggle('up', true); });
    const tall = list => list.length ? Math.max(...list.map(i => ys[i].offsetHeight)) : 0;
    const lvDown = tall(rows[0]) + 10, lvUp = tall(rows[1]) + 10;   // a second level sits below (above) the first
    rows[2].forEach(i => { ys[i].classList.add('lv2'); ys[i].style.setProperty('--lv', `${lvDown}px`); });
    rows[3].forEach(i => { ys[i].classList.add('lv2'); ys[i].style.setProperty('--lv', `${lvUp}px`); });
    down.style.height = `${12 + tall(rows[0]) + 6 + (rows[2].length ? 10 + tall(rows[2]) : 0)}px`;
    if (up) up.style.height = rows[1].length || rows[3].length ? `${tall(rows[1]) + 18 + (rows[3].length ? 10 + tall(rows[3]) : 0)}px` : '0px';
  };
  fit();
  addEventListener('resize', fit);
  if (document.fonts) document.fonts.ready.then(fit);
}

// ---------- the scene rail: the scene (and section) under the reading line is marked; on the phone its tab scrolls in
function rail() {
  const links = $$('.rail a[href^="#"]');
  const items = links.map(a => ({ a, el: document.getElementById(a.getAttribute('href').slice(1)) })).filter(x => x.el);
  if (!items.length) return;
  const strip = $('.rail-in');
  let ticking = false;
  const railBox = $('.rail');
  // spec 3.13: a scene starts at its plate's top edge (the plate is most of a screen high, so its heading crossed the
  // line one scene late); the active scene is the last one whose start has crossed the top third of the viewport
  const startOf = el => (el.closest('.plate') || el).getBoundingClientRect().top;
  const mark = () => {
    ticking = false;
    const line = innerHeight / 3;
    let act = null, best = -1e9;   // the item whose start is the last one above the reading line
    for (const it of items) {
      const t = startOf(it.el);
      if (t <= line && t > best) { best = t; act = it; }
    }
    // the desktop rail never runs off the top at the end of the page: it shrinks to the room left (scrolling within
    // itself) and steps away when too little is left
    if (railBox && strip && getComputedStyle(railBox).position !== 'sticky') {
      const room = Math.min(innerHeight, railBox.getBoundingClientRect().bottom);
      strip.style.maxHeight = `${Math.max(0, Math.round(room))}px`;
      railBox.classList.toggle('spent', room < 260);
      if (act && strip.scrollHeight > strip.clientHeight) {
        const r = act.a.getBoundingClientRect(), s = strip.getBoundingClientRect();
        if (r.top < s.top + 96 || r.bottom > s.bottom) strip.scrollTop += r.top - s.top - 120;
      }
    }
    for (const it of items) {
      if (it === act) it.a.setAttribute('aria-current', 'true'); else it.a.removeAttribute('aria-current');
    }
    if (act && act.a.offsetParent && strip && strip.scrollWidth > strip.clientWidth) {
      const r = act.a.getBoundingClientRect(), s = strip.getBoundingClientRect();
      if (r.left < s.left || r.right > s.right) strip.scrollTo({ left: strip.scrollLeft + r.left - s.left - 16, behavior: reduce ? 'auto' : 'smooth' });
    }
  };
  // the phone's scene bar steps away while the reader scrolls down and comes back on scroll up or at a new scene
  const railEl = $('.rail'); let lastY = scrollY;
  const away = () => {
    if (!railEl || getComputedStyle(railEl).position !== 'sticky') return;
    const y = scrollY;
    const atHeading = $$('.scene-h').some(h => { const t = h.getBoundingClientRect().top; return t >= 0 && t < 72; });   // a scene heading at the top
    // CR12: only a stuck bar steps away; before it sticks it sits in flow under the cover, and the lift would paint it over
    // the cover's last 45 px (its "All N dates" link). Its own place = its box less the transform it has now
    // and only once the cover has left the screen entirely: a tolerance of 1 px let the bar lift while the cover's last
    // sub-pixel row was still in view (a cover 1000.98 px high, read at 1000 px of scroll), painting it over the cover
    const tf = getComputedStyle(railEl).transform, cov = $('.cover');
    const stuck = railEl.getBoundingClientRect().top - (tf && tf !== 'none' ? new DOMMatrixReadOnly(tf).m42 : 0) <= 1 && (!cov || cov.getBoundingClientRect().bottom <= 0);
    if (!stuck || atHeading || y < lastY - 8) railEl.classList.remove('away');
    else if (y > lastY + 8 && y > 240) railEl.classList.add('away');
    lastY = y;
  };
  addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(() => { mark(); away(); }); } }, { passive: true });
  addEventListener('scrollend', () => mark(), { passive: true });
  addEventListener('resize', () => mark());
  if (strip) {   // the phone's tab strip fades at the side where more tabs wait, so its scrolling shows
    const fades = () => {
      const more = strip.scrollWidth > strip.clientWidth + 2;
      strip.style.setProperty('--fl', more && strip.scrollLeft > 4 ? '28px' : '0px');
      strip.style.setProperty('--fr', more && strip.scrollLeft + strip.clientWidth < strip.scrollWidth - 4 ? '44px' : '0px');
    };
    strip.addEventListener('scroll', fades, { passive: true });
    addEventListener('resize', fades);
    fades();
  }
  mark();
}

const lg = $('#lg');
const guides = lg && CH.guides && CH.guides.length && window.StudioModules ? studioGuides(lg) : null;
const rollBox = $('.cv-roll');
const roll = rollBox && rollBox.dataset.tech !== 'none' ? coverRoll(rollBox) : null;
if (rollBox) fitYears(rollBox);
// the hero title keeps 16 px clear of the hero picture beside it (its size is estimated from its length; at 768 a long
// title's last letter ran onto the picture or its caption: design on 709d84c, ch 13 and ES ch 0; Q-TITLEFIG)
{ const ttl = $('.cover .cv-title'), fig = $('.cover .cv-fig');
  const fitTitle = () => { if (!ttl || !fig) return; ttl.style.fontSize = '';
    const f = fig.getBoundingClientRect(); if (!f.width || getComputedStyle(fig).position === 'absolute') return;   // a phone's small picture sits in its own corner (CSS)
    const r = ttl.getBoundingClientRect(); if (r.bottom <= f.top || r.top >= f.bottom || r.right <= f.left - 16) return;
    const k = Math.max(0.5, (f.left - 16 - r.left) / r.width);
    ttl.style.fontSize = `${Math.floor(parseFloat(getComputedStyle(ttl).fontSize) * k * 0.99)}px`; };
  fitTitle(); addEventListener('resize', fitTitle); if (document.fonts) document.fonts.ready.then(fitTitle); }
const ring = $('.cv-play');
if (ring && guides) {
  const i = +ring.dataset.track, lab = $('.ring-l', ring), base = ring.dataset.label;
  ring.addEventListener('click', () => { const g = guides.cur === i && guides.g ? guides.g : guides.open(i); g.toggle(); });
  guides.on((ev, cur, g) => {
    const playing = cur === i && g.audio && !g.audio.paused;
    ring.setAttribute('aria-pressed', String(playing));
    lab.textContent = playing ? t('common.stop', 'Stop') : base;
  });
}
if (roll && guides) guides.on((ev, cur, g) => { if (cur === roll.gi && ev === 'play') roll.follow(g); });
if (roll && roll.rec && guides) guides.on((ev, cur, g) => { if (cur === roll.gi) roll.meta(g); });   // the record's length once its guide opens
const ex = $('#explorer');
if (ex && CH.explorer && window.StudioModules) {
  const mount = () => new window.StudioModules.InstrumentExplorer(ex, CH.explorer, { title: false });
  whenNear(ex, mount);
}
// ---------- teaching parts inside the scenes (TEACHING.md; tokens written by src/course/tokens.py) ----------
// Sound goes through one gain that follows the page's sound bus (window.MTSound, studio 6a8ba6a: volume 0.7 at first,
// then the visitor's, mute, M, muted while the tab is hidden), or 0.7 without it. Every start fades in over 0.5 s and
// every stop fades out over 0.15 s; one sound at a time (claim, shared with the studio's players).
// a Reading music clip starts on the note it is about: a short fade keeps that note's attack (course review S-R8: the
// 0.5 s fade swallowed bar 1's E in lesson 4). Chapter clips keep 0.5 s until an ear says otherwise
const FADE_IN = document.body.classList.contains('lesson') ? 0.03 : 0.5, FADE_OUT = 0.15, FIRST_LEVEL = 0.7;
let busOut = null;
const bus = () => {
  const c = ctx(), S = window.MTSound;
  if (S && S.output && S.output()) return { c, out: S.output() };   // sound/2: the bus level, behind its safety limiter
  if (!busOut) {
    busOut = c.createGain(); busOut.gain.value = S ? S.level() : FIRST_LEVEL; busOut.connect(c.destination);
    if (S) S.on(l => busOut.gain.setTargetAtTime(l, c.currentTime, 0.03));
  }
  return { c, out: busOut };
};
// Safari counts a resume() as part of a press only when it runs in the press handler itself, not after an await: every
// press path that awaits (a decode) resumes the page's context first, synchronously (owner on Safari, 2026-11-30)
const inPress = () => { try { const c = bus().c; if (c.state !== 'running') c.resume().catch(() => {}); } catch {} };
// a highlight aid (Reading music): the studio guide lights the signs (data-sm-highlight); its answer shows once pressed
document.addEventListener('click', ev => { const b = ev.target.closest('.vis-highlight [data-sm-highlight]'); if (!b) return; const a = b.closest('figure').querySelector('.vis-answer'); if (a) a.hidden = false; });
// ---- the score in place (design spec cc59580, 2026-12-01; the owner: "you have to go back and forth all the time") ----
// Each highlight figure carries an excerpt of its guide's own engraving (aside.hl-ex, written by the build with its crop
// as the svg's viewBox, so its box has its final size from the first paint). It is filled as it nears the viewport: a
// clone of the guide's SVG with its ids re-suffixed (no <use> points into another copy's defs) and only the chosen
// systems kept. The button lights its target on the excerpt, with the guide's own highlight() run on the clone, and kept
// lit; the page never scrolls, only the box. Any clip of the guide's record in the same scene (the excerpt's Play, a
// {{hear}}, a tapped note) lights the sounding notes there ('mt:cliptime'). Without the score the button does what it did.
{
  const exs = $$('aside.hl-ex');
  let nEx = 0;
  const sceneOf = el => { const s = el && el.closest && el.closest('[data-scene],[data-mu]'); return s ? (s.dataset.scene || s.dataset.mu) : ''; };
  const abs = u => { try { return new URL(u, location.href).href; } catch { return u; } };
  const scoreText = url => new Promise((res, rej) => {
    const key = url.replace(/\.js$/, ''), got = () => (window.__score || {})[key];
    if (got()) { res(got()); return; }
    const sc = document.createElement('script'); sc.src = url;
    sc.onload = () => (got() ? res(got()) : rej(new Error('no score ' + key))); sc.onerror = () => rej(new Error('could not load ' + url));
    document.head.appendChild(sc);
  });
  const specOf = ex => (CH.guides || []).find(g => g.id === ex.dataset.track);
  const userKeys = ['wheel', 'touchstart', 'pointerdown', 'keydown'];
  function fill(ex) {
    if (ex._built) return ex._built;
    ex._built = (async () => {
      const spec = specOf(ex);
      if (!spec || !spec.score || !spec.score.svg) throw new Error('no guide score for ' + ex.dataset.track);
      let str = await scoreText(spec.score.svg);
      const sfx = ex.dataset.sfx, nid = sfx ? sfx + '-x' + (++nEx) : '';
      if (sfx) str = str.split(sfx).join(nid);
      const doc = new DOMParser().parseFromString(str, 'image/svg+xml'), outer = doc.documentElement;
      const inner = outer && outer.querySelector('svg.definition-scale');
      if (!inner || doc.querySelector('parsererror')) throw new Error('unreadable score');
      const keep = new Set((ex.dataset.keep || '0').split(',').map(Number));
      const drop = [...inner.querySelectorAll('g.system')].filter((g, i) => !keep.has(i));
      for (const g of drop) g.parentNode.removeChild(g);      // the clone holds only its own systems (§2)
      const vb = (outer.getAttribute('viewBox') || '0 0 880 0').split(/\s+/).map(Number);
      inner.setAttribute('x', '0'); inner.setAttribute('y', '0'); inner.setAttribute('width', String(vb[2])); inner.setAttribute('height', ex.dataset.h0 || String(vb[3]));
      inner.removeAttribute('color');      // the page's ink, both themes (as a plate)
      inner.setAttribute('overflow', 'visible');      // words drawn above the page's top edge stay (the crop reaches them)
      const svg = $('svg.rp-svg', ex), frag = document.createDocumentFragment();
      if (nid) svg.id = nid;      // Verovio's own <style> is scoped to its outer svg's id (#ID path {stroke: currentColor}): staff lines, stems
      for (const c of [...outer.childNodes]) frag.appendChild(document.importNode(c, true));
      svg.appendChild(frag);
      const box = $('.rp-box', ex);
      for (const k of userKeys) box.addEventListener(k, () => { ex._user = performance.now() + 4000; }, { passive: true });
      const bar = ex.dataset.bar, ms = (spec.score.measures || []).find(m => String(m[1]) === bar);
      const el = ms && svg.querySelector(`g.measure[data-id="${CSS.escape(ms[0])}"]`);
      // bar A 24 px inside the box's left edge (§3), unless it opens its system (the clef, key and time stay in view)
      if (el && box.scrollWidth > box.clientWidth + 1 && el !== (el.closest('g.system') || svg).querySelector('g.measure')) {
        // not for a nudge under 16 px (design's gate on cc81a3e, P3: short scrolls of 3-21 px read as a twitch; week 1)
        const r = el.getBoundingClientRect(), b = box.getBoundingClientRect(), dx = r.left - b.left - 24;
        if (Math.abs(dx) >= 16) box.scrollTo({ left: box.scrollLeft + dx, behavior: 'instant' });
      }
      ex._lg = { scoreBox: box, measures: spec.score.measures || [], spec: { id: '\u0000ex' }, _hl: null, userUntil: 0 };
      ex.classList.add('built');
      return true;
    })();
    return ex._built;
  }
  const proto = window.StudioModules && window.StudioModules.ListeningGuide && window.StudioModules.ListeningGuide.prototype;
  function light(ex, type) { if (!proto) return 0; const g = Object.assign(ex._lg, { _clearHl: proto._clearHl }); return proto.highlight.call(g, type, 0, {}); }
  function unlight(ex) { if (proto && ex._lg) proto._clearHl.call(ex._lg); if (ex._btn) ex._btn.setAttribute('aria-pressed', 'false'); ex._btn = null; }
  if (exs.length) {
    const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { io.unobserve(e.target); fill(e.target).catch(() => {}); }
    }), { rootMargin: '800px 0px' }) : null;
    exs.forEach(ex => (io ? io.observe(ex) : fill(ex).catch(() => {})));
    for (const fig of $$('figure.vis-highlight[data-hl-ex]')) {
      const btn = $('.hl-btn', fig), ex = document.getElementById(fig.dataset.hlEx);
      if (!btn || !ex) continue;
      const want = btn.getAttribute('data-sm-highlight'), type = want.split(/\s+/)[1];
      btn.removeAttribute('data-sm-highlight'); btn.dataset.hl = want; btn.setAttribute('aria-pressed', 'false');
      btn.addEventListener('click', async () => {
        const a = $('.vis-answer', fig); if (a) a.hidden = false;
        try { await fill(ex); } catch (e) {          // no score here: the guide below, as before
          if (window.StudioModules && window.StudioModules.showHighlight) window.StudioModules.showHighlight(want.split(/\s+/)[0], type, btn);
          return;
        }
        if (ex._btn === btn) { unlight(ex); return; }
        unlight(ex);
        light(ex, type); ex._btn = btn; btn.setAttribute('aria-pressed', 'true');
        // a lit sign on screen (course-review SHIP P3-S1: pressed with the button low in a phone's window, the signs lit
        // above it): the box already brought the first into its own view; when none is in the window either, the page
        // brings the first in, as little as it takes (block 'nearest'). The page stays put whenever one is in view.
        const lit = $$('.sm-hl', ex), bx = $('.rp-box', ex).getBoundingClientRect();
        const seen = e => { const q = e.getBoundingClientRect(); return q.width + q.height > 0 && q.right > bx.left + 1 && q.left < bx.right - 1 && q.bottom > 0 && q.top < innerHeight && q.right > 0 && q.left < innerWidth; };
        if (lit.length && !lit.some(seen)) lit[0].scrollIntoView({ block: 'nearest', inline: 'nearest' });
      });
    }
    // the excerpt's own sound (§5): "Play these bars" over its span, a tapped note over its own [on, off], through clip() and the page's bus (one sound at a time; the record decoded, so a seek is exact on
    // any host); its time goes out as 'mt:cliptime', so the light follows
    const tell = (ex, t) => document.dispatchEvent(new CustomEvent('mt:cliptime', { detail: { src: ex.dataset.src, t, from: ex } }));
    let playing = null;    // {ex, stop}
    const halt = () => { if (playing) playing.stop(); };
    const sound = (ex, t0, t1, btn, lit = t0) => {      // lit: the light starts there (a tap's clip starts before its note)
      halt();
      const me = { ex };
      if (btn) btn.setAttribute('aria-pressed', 'true');
      me.stop = clip(ex.dataset.src, t0, t1, t => tell(ex, Math.max(t, lit)), () => {
        if (playing === me) playing = null;
        if (btn) btn.setAttribute('aria-pressed', 'false');
        tell(ex, null);
      });
      playing = me; claim(me.stop);
    };
    document.addEventListener('click', e => {
      const t = e.target, pb = t.closest && t.closest('aside.hl-ex .hl-play');
      if (pb) {
        const ex = pb.closest('aside.hl-ex');
        if (playing && playing.ex === ex && pb.getAttribute('aria-pressed') === 'true') { halt(); return; }
        sound(ex, +ex.dataset.t0 / 1000, +ex.dataset.t1 / 1000, pb);
        return;
      }
      // the note a tap means, as on the plates (plates.js pick(); course-review's gate walk P3-G11: 0 of 8 at a group's
      // centre; studio 2026-12-02: a wider g box covered the next head): measured by its notehead's box (its g's box
      // without one), within 10 px, a tie to the nearest head centre; a tap on a head plays that head's note
      const svg = t.closest && t.closest('aside.hl-ex svg.rp-svg');
      if (!svg) return;
      let g = null;
      { const hd = t.closest('g.notehead'), own = hd && hd.closest('g.note[data-id]');
        if (own && svg.contains(own)) g = own;
        else {      // first by heads; with no head within 10 px, by whole notes (a stem's middle, a group's centre)
          const near = byHead => {
            let best = null, bd = 1e9, bc = 1e9;
            for (const q of svg.querySelectorAll('g.note[data-id]')) {
              const hd = q.querySelector('g.notehead'), r = ((byHead && hd) || q).getBoundingClientRect();
              if (!r.width && !r.height) continue;
              const d = Math.max(Math.max(r.left - e.clientX, 0, e.clientX - r.right), Math.max(r.top - e.clientY, 0, e.clientY - r.bottom));
              if (d > 10) continue;
              const hr = (hd || q).getBoundingClientRect(), c = Math.hypot(e.clientX - (hr.left + hr.right) / 2, e.clientY - (hr.top + hr.bottom) / 2);
              if (d < bd - 0.5 || (d <= bd + 0.5 && c < bc)) { bd = d; bc = c; best = q; }
            }
            return best;
          };
          g = near(true) || near(false);
        } }
      if (!g) return;
      const ex = g.closest('aside.hl-ex');
      let ns = ex._ns; if (!ns) { try { ns = ex._ns = JSON.parse(ex.dataset.notes || '[]'); } catch { ns = ex._ns = []; } }
      const n = ns.find(x => x[0] === g.dataset.id);
      // the note alone, ending at its own end (clip()'s fade inside it), as on the plates: from 45 ms before its onset, so
      // the 0.03 s fade in is over before the attack (studio's tap-level finding, 2026-12-02); lit from the onset
      if (n) sound(ex, Math.max(0, n[1] - 0.045), Math.max(n[2], n[1] + 0.2), null, n[1]);
    });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && playing) halt(); });
    // the light follows the sound: the notes sounding at t, in every built excerpt of the clip's scene on the same record
    document.addEventListener('mt:cliptime', e => {
      const d = e.detail || {}, src = abs(d.src || ''), sc = sceneOf(d.from);
      for (const ex of exs) {
        if (!ex.classList.contains('built') || abs(ex.dataset.src) !== src || sceneOf(ex) !== sc) continue;
        const svg = $('svg.rp-svg', ex), box = $('.rp-box', ex);
        let ns = ex._ns; if (!ns) { try { ns = ex._ns = JSON.parse(ex.dataset.notes || '[]'); } catch { ns = ex._ns = []; } }
        const on = d.t == null ? [] : ns.filter(n => n[1] <= d.t && d.t < n[2]);
        const ids = new Set(on.map(n => n[0]));
        for (const g of svg.querySelectorAll('g.note.rp-on')) if (!ids.has(g.dataset.id)) g.classList.remove('rp-on');
        let newest = null, nt = -1;
        for (const n of on) for (const g of svg.querySelectorAll(`g.note[data-id="${CSS.escape(n[0])}"]`)) { g.classList.add('rp-on'); if (n[1] > nt) { nt = n[1]; newest = g; } }
        if (newest && !(performance.now() < (ex._user || 0)) && box.scrollWidth > box.clientWidth + 1) {
          const r = newest.getBoundingClientRect(), b = box.getBoundingClientRect();
          if (r.right > b.right - 24 || r.left < b.left) box.scrollTo({ left: box.scrollLeft + r.left - b.left - box.clientWidth / 3, behavior: 'instant' });
        }
      }
    });
  }
}
// the page's sound control in the bar, after the doors (design spec 3.4 §11)
{ const right = $('header.bar .bar-r') || $('header.bar .doors-nav'); if (right && window.MTSound && !$('.mt-sound', right.parentNode)) right.insertBefore(window.MTSound.control(), $('.mt-theme', right)); }   // the bar's right group (picker spec 2026-11-28): the sound control stays in the bar when the doors move into the Menu
// plays [t0, t1] of a file; onTime(t) while playing; onEnd(complete) when it stops
function clip(src, t0, t1, onTime, onEnd) {
  const S = window.MTSound;
  if (false && S && S.playClip) {   // not used: playClip reuses one <audio> per file, so a second clip of the same record cut the first without a fade
    let last = t0 * 1000;
    const c = S.playClip(src, t0 * 1000, t1 * 1000, { onProgress: ms => { last = ms; onTime && onTime(ms / 1000); },
      onEnd: () => onEnd && onEnd(last >= t1 * 1000 - 400) });
    const stop = () => c.stop(); stop._bus = true; return stop;
  }
  let stopped = false, node = null, raf = 0, g = null, c = null;
  const stop = (complete = false) => {
    if (stopped) return; stopped = true; cancelAnimationFrame(raf);
    if (g && c) { const n = c.currentTime; g.gain.cancelScheduledValues(n); g.gain.setValueAtTime(g.gain.value, n); g.gain.linearRampToValueAtTime(0, n + FADE_OUT); }
    const nd = node; setTimeout(() => { try { nd && nd.stop(); } catch {} }, FADE_OUT * 1000 + 30);
    onEnd && onEnd(complete);
  };
  inPress();   // Safari: the context resumes in the press itself, before the first await (director 2026-11-30, Q-RESUME)
  (async () => {
    const buf = await loadBuf(src); if (stopped) return;
    const b = bus(); c = b.c; await c.resume(); if (stopped) return;
    g = c.createGain(); g.connect(b.out);
    node = c.createBufferSource(); node.buffer = buf; node.connect(g);
    const s = c.currentTime + 0.03, dur = Math.max(0.1, Math.min(t1, buf.duration) - t0);
    g.gain.setValueAtTime(0, s); g.gain.linearRampToValueAtTime(1, s + FADE_IN);
    g.gain.setValueAtTime(1, s + Math.max(FADE_IN, dur - FADE_OUT)); g.gain.linearRampToValueAtTime(0, s + dur);
    node.start(s, t0, dur);
    node.onended = () => { if (!stopped) { stopped = true; cancelAnimationFrame(raf); onTime && onTime(t1); onEnd && onEnd(true); } };
    const tick = () => { if (stopped) return; onTime && onTime(t0 + Math.max(0, c.currentTime - s)); raf = requestAnimationFrame(tick); };
    tick();
  })();
  return stop;
}
const visDraw = {};      // visual id -> update(t) for the visual tied to a hear button
const visFor = id => $$(`.vis[data-for="${id}"]`).map(f => visDraw[f.id]).filter(Boolean);
// Escape stops the clip a hear button is playing (design's gate on cc81a3e, P3, week 1), as it stops a plate's or an
// excerpt's sound; a sheet or menu that takes the Escape itself (preventDefault) keeps the sound
let hearStop = null;
document.addEventListener('keydown', e => { if (e.key === 'Escape' && hearStop && !e.defaultPrevented) hearStop(); });
function hearButton(btn) {
  const src = btn.dataset.src, t0 = +btn.dataset.t0, t1 = +btn.dataset.t1;
  let stop = null;
  btn.setAttribute('aria-pressed', 'false');
  const kf = $$('figure.vis.kit').find(f => f.dataset.for === btn.id && f._kit);
  if (kf) {                     // the clip plays on its aid's clock, so the aid lights in step
    const { clock } = kf._kit; let on = false;
    const tell = t => document.dispatchEvent(new CustomEvent('mt:cliptime', { detail: { src, t, from: btn } }));   // the score in place follows
    const halt = () => clock.pause();
    const end = complete => {
      if (!on) return; on = false; btn.setAttribute('aria-pressed', 'false'); btn.style.removeProperty('--p'); tell(null);
      if (hearStop === halt) hearStop = null;
      if (complete) { btn.classList.add('heard'); document.dispatchEvent(new CustomEvent('mt:heard', { detail: btn.id })); }
    };
    clock.on('time', t => {
      if (!on) return;
      tell(t / 1000);
      btn.style.setProperty('--p', Math.min(1, Math.max(0, (t / 1000 - t0) / (t1 - t0))).toFixed(3));
      if (t >= t1 * 1000 - 150) { clock.pause(); end(true); }
    });
    clock.on('pause', () => end(false));
    btn.addEventListener('click', () => {
      if (on) { clock.pause(); return; }
      on = true; btn.setAttribute('aria-pressed', 'true'); clock.seek(t0 * 1000); clock.play(); hearStop = halt;
      const st = () => clock.pause(); st._bus = true; claim(st);
    });
    return;
  }
  btn.addEventListener('click', () => {
    if (stop) { stop(); return; }
    btn.setAttribute('aria-pressed', 'true');
    const vs = visFor(btn.id);
    const tell = t => document.dispatchEvent(new CustomEvent('mt:cliptime', { detail: { src, t, from: btn } }));   // the score in place follows
    stop = clip(src, t0, t1, t => {
      btn.style.setProperty('--p', Math.min(1, (t - t0) / (t1 - t0)).toFixed(3));
      vs.forEach(v => v(t)); tell(t);
    }, complete => {
      tell(null);
      if (hearStop === me) hearStop = null;
      stop = null; btn.setAttribute('aria-pressed', 'false'); btn.style.removeProperty('--p');
      if (complete) { btn.classList.add('heard'); document.dispatchEvent(new CustomEvent('mt:heard', { detail: btn.id })); }
      vs.forEach(v => v(null));
    });
    const me = () => stop && stop(); hearStop = me;
    claim(stop);
  });
}
function askBlock(box) {
  const show = $('.ask-show', box), ans = $('.ask-a', box);
  const reveal = () => { ans.hidden = false; show.hidden = true; box.classList.add('shown'); };
  show.addEventListener('click', reveal);
  if (box.dataset.after) document.addEventListener('mt:heard', e => { if (e.detail === box.dataset.after) reveal(); });
}
function chooseBlock(box) {
  const fb = $('.choose-fb', box);
  $$('.choose-o', box).forEach(b => b.addEventListener('click', () => {
    $$('.choose-o', box).forEach(o => { o.classList.toggle('right', o.dataset.right === '1'); o.setAttribute('aria-pressed', String(o === b)); });
    box.classList.add('chosen'); box.dataset.picked = b.dataset.right === '1' ? 'right' : 'other';
    fb.hidden = false;
  }));
}
// ---- visual aids: drawn at once (a diagram without sound), lit while their clip plays ----
const W = 600;
// QA C8, C22, C23: drawn labels never touch and keep their whole text
function packLabel(rows, x, w, max = 4, minX = -Infinity, minRow = 0) {   // minX: a label never moves left of its own block (QA CX3)
  const xx = Math.max(2, Math.min(x, W - 2 - w));
  if (xx < minX) return null;
  for (let r = minRow; r < max; r++) { if (rows[r] == null || xx >= rows[r] + 8) { rows[r] = xx + w; return { r, x: xx }; } }
  return null;
}
let labCx = null;   // a form label's width in its own font and size (user units of the 600-wide drawing)
function labW(el, size) {
  labCx = labCx || document.createElement('canvas').getContext('2d');
  const cs = getComputedStyle(el); labCx.font = `${cs.fontStyle} ${cs.fontWeight} ${size}px ${cs.fontFamily}`;
  return s => labCx.measureText(s).width + 1;
}
const PHONE = () => matchMedia('(max-width: 760px)').matches;   // the aids' 600-unit drawings shrink about 0.57x on a phone
const KIT = { form: 'FormBlocks', contour: 'Strip', wave: 'Strip', spot: 'SpotIt' };
function kitAid(fig, d) {
  const SM = window.StudioModules, K = KIT[d.kind];
  if (!SM || !K || !SM[K] || !SM.clockFor || (fig.closest('.plate') && d.kind !== 'spot')) return false;   // spec 3.11: plates draw everything at rest; a tap aid is interactive (QA C25)
  const au = new Audio(); au.preload = 'none'; au.src = d.src;
  const clock = SM.clockFor(au, { duration_ms: Math.round(d.t1 * 1000) });
  const ms = x => Math.round(x * 1000), era = fig.dataset.era ? +fig.dataset.era : undefined;
  let spec;
  if (d.kind === 'form') spec = { sections: d.sections.map(x => ({ t_ms: ms(x.t0), end_ms: ms(x.t1), form: /^[A-Eix]$/.test(x.k) ? x.k : undefined, label: x.label })), duration_ms: ms(d.t1) };
  else if (d.kind === 'contour') {
    const meas = (d.beats || []).filter((_, i) => i % (d.group || 4) === 0).map((t, i) => [i, String(i + 1), ms(t)]);
    spec = { notes: d.notes.concat(d.accomp || []).map((n, i) => [i, ms(n[0]), ms(n[0] + n[1]), n[2], 0]), measures: meas, duration_ms: ms(d.t1) };
  } else if (d.kind === 'spot') spec = { prompt_html: (fig.querySelector('.vis-target') || {}).innerHTML || t('vis.tap_prompt_default', 'Tap with the music'), label: t('vis.tap_label', 'Tap'), targets: d.targets.map(ms), tolerance_ms: 250, span_ms: [ms(d.t0), ms(d.t1)] };
  else spec = { sections: [], moments: d.marks.map(([t, l]) => ({ t_ms: ms(t), label: l })), duration_ms: ms(d.t1) };
  if (era) spec.era = era;
  const box = $('.vis-box', fig); fig.classList.add('kit');
  const aid = new SM[K](box, spec, { clock });
  clock.seek(ms(d.t0));
  fig._kit = { clock, t0: d.t0, t1: d.t1, aid };
  if (d.kind === 'spot' && fig.closest('.plate') && fig.dataset.for) {   // its clip button is in the text below: a play control here
    fig.querySelector('.vis-target').after(h('button', { type: 'button', class: 'hear vis-play', 'data-hear': fig.dataset.for,
      html: '<span class="hear-i" aria-hidden="true"></span><span class="hear-l">' + t('vis.play_then_tap', 'Play the clip, then tap') + '</span>' }));
  }
  return true;
}
function visual(fig) {
  const d = (CH.vis || {})[fig.dataset.vis]; if (!d) return;
  if (kitAid(fig, d)) { visTie(fig, d); return; }
  const box = $('.vis-box', fig), span = Math.max(0.1, d.t1 - d.t0), X = t => 16 + (t - d.t0) / span * (W - 32);
  let svg, update = () => {};
  if (d.kind === 'beats') {
    svg = svgEl('svg', { viewBox: `0 0 ${W} 86`, class: 'vis-svg' });
    const dots = d.beats.map((t, i) => {
      const k = ((i - (d.phase || 0)) % d.group + d.group) % d.group;
      const c = svgEl('circle', { cx: X(t), cy: 38, r: k === 0 ? 11 : 6, class: 'bt' + (k === 0 ? ' one' : '') });
      const dense = d.beats.length > 1 && Math.min(...d.beats.slice(1).map((b, j) => X(b) - X(d.beats[j]))) < (PHONE() ? 19 : 16);   // QA: digits that would touch: only each ONE
      const tx = svgEl('text', { x: X(t), y: 74, class: 'bt-n mono', 'text-anchor': 'middle' }); tx.textContent = dense && k ? '' : k + 1;
      svg.append(c, tx); return [t, c];
    });
    update = t => dots.forEach(([bt, c]) => c.classList.toggle('lit', t != null && t >= bt - 0.03 && t < bt + 0.22));
  } else if (d.kind === 'contour' || d.kind === 'ab') {
    svg = svgEl('svg', { viewBox: `0 0 ${W} 154`, class: 'vis-svg' });
    const draw = (nd, other) => {
      svg.replaceChildren();
      const acc = nd.accomp || [], ps = nd.notes.concat(acc).map(n => n[2]), lo = Math.min(...ps), hi = Math.max(...ps), sp = Math.max(0.1, nd.t1 - nd.t0);
      const Xn = t => 16 + (t - nd.t0) / sp * (W - 32), Y = p => 128 - (p - lo) / Math.max(1, hi - lo) * 108;
      const bts = nd.beats || [], denseB = bts.length > 1 && Math.min(...bts.slice(1).map((b, j) => Xn(b) - Xn(bts[j]))) < (PHONE() ? 19 : 16);
      bts.forEach((t, i) => {     // the metre: every beat a hairline, the ONE heavier and numbered (only the ONE where digits would touch)
        const one = i % nd.group === 0;
        svg.append(svgEl('line', { x1: Xn(t), x2: Xn(t), y1: 6, y2: 134, class: 'ct-beat' + (one ? ' one' : '') }));
        if (i < nd.beats.length - 1 && (one || !denseB)) { const tx = svgEl('text', { x: Xn(t) + 3, y: 146, class: 'ct-bn mono' }); tx.textContent = i % nd.group + 1; svg.append(tx); }
      });
      acc.forEach(n => svg.append(svgEl('rect', { x: Xn(n[0]), y: Y(n[2]) - 3, width: Math.max(3, Xn(n[0] + n[1]) - Xn(n[0]) - 2), height: 6, rx: 3, class: 'ct-acc' })));
      const key = n => `${n[0]}:${n[2]}`, oth = other ? new Set(other.notes.map(key)) : null;
      const pts = nd.notes.map(n => `${Math.min(W - 16, Xn(n[0] + Math.min(n[1], 0.3) / 2)).toFixed(1)},${Y(n[2]).toFixed(1)}`).join(' ');
      const poly = nd.notes.some((n, i) => nd.notes.some((m, j) => j !== i && m[0] < n[0] + n[1] - 0.02 && m[0] + m[1] > n[0] + 0.02));
      if (!poly) svg.append(svgEl('polyline', { points: pts, class: 'ct-line' }));   // a joining line only for one line of notes (reader pass: it zigzagged between voices)
      const bars = nd.notes.map(n => { const x = Xn(n[0]), w = Math.max(4, Math.min(W - 16, Xn(n[0] + n[1])) - x - 2), hi = n[3] === 1;   // an accent (a demo's loud note) is drawn taller
        const r = svgEl('rect', { x, y: Y(n[2]) - (hi ? 8 : 4), width: w, height: hi ? 16 : 8, rx: 4, class: 'ct-n' + (hi ? ' acc' : '') + (oth && !oth.has(key(n)) ? ' chg' : '') }); svg.append(r); return [n[0], n[0] + n[1], r]; });
      const cur = svgEl('line', { x1: -10, x2: -10, y1: 6, y2: 144, class: 'vis-cur' }); svg.append(cur);
      return t => { bars.forEach(([a, b, r]) => { r.classList.toggle('lit', t != null && t >= a && t < b + 0.05); r.classList.toggle('past', t != null && t >= b); }); const x = t == null ? -10 : Xn(t); cur.setAttribute('x1', x); cur.setAttribute('x2', x); };
    };
    if (d.kind === 'contour') update = draw(d);
    else {
      const seg = h('div', { class: 'seg', role: 'group' }); let stop = null;
      const shown = k => seg.querySelectorAll('button').forEach((o, i) => { const on = (i === 0 ? 'a' : 'b') === k; o.classList.toggle('shown', on); if (on) o.setAttribute('aria-current', 'true'); else o.removeAttribute('aria-current'); });   // design: the drawn version is marked
      [['a', d.la], ['b', d.lb]].forEach(([k, lab]) => seg.append(h('button', { type: 'button', 'aria-pressed': 'false', html: ICON.tri + lab, onclick: ev => {
        const b = ev.currentTarget, was = b.getAttribute('aria-pressed') === 'true';
        if (stop) stop(); if (was) return;
        $$('button', seg).forEach(o => o.setAttribute('aria-pressed', String(o === b)));
        const up = draw(d[k], d[k === 'a' ? 'b' : 'a']); shown(k);
        stop = clip(d[k].src, d[k].t0, d[k].t1, up, () => { stop = null; b.setAttribute('aria-pressed', 'false'); up(null); });
        claim(stop);
      } })));
      box.before(seg); draw(d.b, d.a); shown('b');
    }
  } else if (d.kind === 'form') {
    svg = svgEl('svg', { viewBox: `0 0 ${W} 74`, class: 'vis-svg' });
    const fills2 = {}, g = svgEl('g'), missing = []; svg.append(g);
    box.append(svg);   // on the page from the start, so a label's width is measured in its own font (0 when the box is hidden)
    // on a phone, and for a chart of 8 blocks or more, the labels are a numbered list under the drawing, in block order
    // (course review re-walk M2: ch 4 scene 4's 11 labels sat in a 5-row staircase, out of order, about 9 px at 390)
    let asList = PHONE() || d.sections.length >= 8;
    const measL = s => { const tx = svgEl('text', { x: -9999, y: -9999, class: 'fm-l' }); tx.textContent = s; g.append(tx); const w = tx.getComputedTextLength(); tx.remove(); return w; };   // g: the chart; letters that fit nowhere in a block go in a row above it
    const fills = d.sections.map((s, bi) => {
      const x0 = X(s.t0), x1 = X(s.t1), k = /^[A-E]$/.test(s.k) ? s.k : 'x';
      g.append(svgEl('rect', { x: x0, y: 10, width: Math.max(2, x1 - x0 - 3), height: 34, rx: 5, class: `fm f-${k}`, 'data-b': bi }));
      const f = svgEl('rect', { x: x0, y: 10, width: 0, height: 34, rx: 5, class: `fm-fill f-${k}` }); g.append(f);
      // design CR6: a letter shows whole inside its block, 3 screen px clear of each border, or not in the block at all
      // (a letter of the form then sits in the row above, as before; an intro that cannot say "intro" says "i" or nothing)
      const wd = x1 - x0 - 3, sc = (box.clientWidth || W) / W, chW = 0.62 * (PHONE() ? 21 : 14), clr = 3 / sc + 2;
      const fitsAt = k => 6 + k.length * chW + clr <= wd, fitsMid = k => k.length * chW + 2 * clr <= wd;
      const intro = t('vis.form_intro', 'intro'), key = s.k === 'i' ? (fitsAt(intro) ? intro : t('vis.form_intro_short', 'i')) : s.k === 'x' ? '' : s.k;
      const lw = (key.length || 1) * chW, cx = x0 + wd / 2, wide = !!key && fitsAt(key);
      const fits = !wide && !!key && fitsMid(key) && cx - lw / 2 >= (fills2.lastK || -1e9) + 4;   // clear of the letters before and after
      const tx = svgEl('text', { x: wide ? x0 + 6 : cx, y: 33, class: 'fm-k mono' + (fits ? ' mid' : ''), 'data-b': bi, 'text-anchor': wide ? 'start' : 'middle' });
      tx.textContent = wide || fits ? key : ''; g.append(tx);   // letters never touch
      if (tx.textContent) fills2.lastK = (wide ? x0 + 6 : cx - lw / 2) + lw;
      else if (/^[A-E]$/.test(key)) { tx.remove(); missing.push({ bi, cx, key, lw }); }   // director: a letter is never omitted
      const cw = PHONE() ? 11 : 6.6, step = fills2.step = PHONE() ? 25 : 17, top = PHONE() ? 68 : 64;   // rows clear the phone's larger type
      if (!asList && (wd > 6 || s.label.length * cw < 3 * wd)) {     // a sliver (an intro chord, a final chord) keeps only its key
        const head = s.label.split(/\s*[(:,;\u2014]\s*/)[0];
        let p = null, text = '';
        // a block under 20 screen px (no label required there, Q-FORMPOS) offers only its short label, so slivers don't take
        // the rows a wider block after them needs (2026-11-28: the Spanish Fifth's block 10 on a phone)
        const narrow = (x1 - x0) * sc < 20;
        // a label that runs into the next block goes a row lower when that block's own label fits inside it, so it never
        // pushes that one off the first row (design minor on 783d462, Spanish ch 3's "Parte central, ..."; Q-FORMPOS). The
        // label itself stays whole: a quiz answer may name it (Q-ANSWERLABELS)
        // a rendered label's own width where the box is shown; else the safe per-character width (a canvas may measure
        // before the web font loads, and read narrower)
        const cv = labW(box, PHONE() ? 20 : 12), mw = t => measL(t) || cv(t), pw = t => { const m = measL(t); return m ? m + 2 : Math.max(t.length * cw, cv(t)); };
        const cands = (narrow ? [s.short || head] : [s.label, head, s.short]).filter(Boolean);
        const nb = d.sections[bi + 1], nx = nb ? X(nb.t0) + 2 : Infinity, ends = t => Math.min(x0 + 2, W - 2 - pw(t)) + pw(t);
        const nFits = !!nb && [nb.label, nb.label.split(/\s*[(:,;\u2014]\s*/)[0], nb.short].filter(Boolean).some(t => mw(t) <= X(nb.t1) - X(nb.t0) - 4);
        for (const t of cands) { p = packLabel(fills2.rows || (fills2.rows = []), x0 + 2, pw(t), 6, x0 - 5 * W / Math.max(1, box.clientWidth || W), ends(t) > nx - 8 && nFits ? 1 : 0); if (p) { text = t; break; } }
        if (p) {
          const lb = svgEl('text', { x: p.x, y: top + p.r * step, class: 'fm-l', 'data-b': bi }); lb.textContent = text; g.append(lb);

        }
      }
      return [s, x0, x1, f];
    });
    // labels that need more than two rows read as the next blocks' (design on 9d0ddd3: ES ch 10 scene 5 at 1440): the
    // chart lists them instead, as on a phone
    if (!asList && (fills2.rows || []).length > 2) { g.querySelectorAll('text.fm-l').forEach(x => x.remove()); fills2.rows = []; asList = true; }
    let lift = 0;
    if (missing.length) {   // the letters above their blocks, centred, in rows so no two touch
      const rowH = PHONE() ? 24 : 16, lrows = [], placed = missing.map(m => { let r = lrows.findIndex(e => e + 6 <= m.cx - m.lw / 2); if (r < 0) { lrows.push(0); r = lrows.length - 1; } lrows[r] = m.cx + m.lw / 2; return [m, r]; });
      lift = lrows.length * rowH + 2;
      g.setAttribute('transform', `translate(0 ${lift})`);
      placed.forEach(([m, r]) => { const t = svgEl('text', { x: m.cx, y: lift - 4 - r * rowH, class: 'fm-k mono above', 'data-b': m.bi, 'text-anchor': 'middle' }); t.textContent = m.key; svg.append(t); });
    }
    svg.setAttribute('viewBox', `0 0 ${W} ${lift + (PHONE() ? 76 : 70) + Math.max(0, (fills2.rows || []).length - 1) * (fills2.step || 17)}`);
    let rows = [];
    if (asList) {
      const mm = x => { x = Math.max(0, x); return `${Math.floor(x / 60)}:${String(Math.floor(x % 60)).padStart(2, '0')}`; };
      const ol = h('ol', { class: 'fm-list' });
      d.sections.forEach((s, i) => {
        const key = /^[A-E]$/.test(s.k) ? s.k : s.k === 'i' ? t('vis.form_intro_short', 'i') : '·';
        const li = h('li', { 'data-b': String(i) }, h('b', { class: `fm-li-k mono f-${/^[A-E]$/.test(s.k) ? s.k : 'x'}` }, key), h('span', { class: 'fm-li-l' }, s.label), h('span', { class: 'fm-li-t mono' }, mm(s.t0)));
        ol.append(li); rows.push([s, li]);
      });
      box.after(ol);
    }
    update = t => {
      fills.forEach(([s, x0, x1, f]) => f.setAttribute('width', t == null ? 0 : Math.max(0, Math.min(x1 - x0 - 3, X(Math.min(t, s.t1)) - x0))));
      rows.forEach(([s, li]) => li.classList.toggle('now', t != null && t >= s.t0 && t < s.t1));
    };
  } else if (d.kind === 'voices') {   // one band per voice, top to bottom; each entry of the subject shaded and named
    const PH = PHONE(), bandH = PH ? 66 : 46, gap = PH ? 10 : 8, left = PH ? 92 : 62, top = 4, Hh = top + d.voices.length * (bandH + gap);
    svg = svgEl('svg', { viewBox: `0 0 ${W} ${Hh}`, class: 'vis-svg' });
    const Xv = t => left + (t - d.t0) / span * (W - left - 16), labH = PH ? 24 : 16, bars = [];
    d.voices.forEach((v, i) => {
      const y0 = top + i * (bandH + gap), ps = v.notes.map(n => n[2]), lo = Math.min(...ps), hi = Math.max(...ps);
      const Y = p => y0 + bandH - 6 - (p - lo) / Math.max(1, hi - lo) * (bandH - labH - 10);
      svg.append(svgEl('rect', { x: left, y: y0, width: W - left - 16, height: bandH, rx: 4, class: 'vc-band' }));
      const nm = svgEl('text', { x: left - 8, y: y0 + bandH / 2 + (PH ? 7 : 4), class: 'fm-l vc-name', 'text-anchor': 'end' }); nm.textContent = v.name; svg.append(nm);
      const ents = d.entries.filter(e => e.voice === v.name);
      ents.forEach(e => {
        svg.append(svgEl('rect', { x: Xv(Math.max(d.t0, e.t0)), y: y0, width: Xv(Math.min(d.t1, e.t1)) - Xv(Math.max(d.t0, e.t0)), height: bandH, rx: 4, class: 'vc-entry' }));
        const lb = svgEl('text', { x: Xv(Math.max(d.t0, e.t0)) + 5, y: y0 + labH - (PH ? 4 : 3), class: 'fm-l vc-lab' }); lb.textContent = e.label; svg.append(lb);
      });
      v.notes.forEach(n => {
        const subj = ents.some(e => n[0] >= e.t0 - 0.01 && n[0] < e.t1), x = Xv(n[0]), w = Math.max(3, Xv(n[0] + n[1]) - x - 1.5);
        const r = svgEl('rect', { x, y: Y(n[2]) - 3, width: w, height: 6, rx: 3, class: subj ? 'ct-n' : 'ct-acc' }); svg.append(r); bars.push([n[0], n[0] + n[1], r]);
      });
    });
    const cur = svgEl('line', { x1: -10, x2: -10, y1: 0, y2: Hh, class: 'vis-cur' }); svg.append(cur);
    svg.querySelectorAll('.vc-lab').forEach(l => svg.append(l));   // design: the playhead passes under the entry labels
    // each entry on its own: a row of buttons under the drawing (the drawing itself is hidden from screen readers)
    const mm = s => { s = Math.round(s); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
    const row = h('div', { class: 'vc-row', role: 'group', 'aria-label': t('vis.entries_aria', 'Hear each entry alone') }); let vstop = null;
    d.entries.forEach(e => {
      const b = h('button', { type: 'button', class: 'hear vis-play vc-play', 'aria-pressed': 'false',
        html: `<span class="hear-i" aria-hidden="true"></span><span class="hear-l">${t('vis.entry_button', "the {voice}'s {label}", { voice: e.voice, label: e.label })}</span><span class="hear-t mono">${mm(e.t0)}–${mm(e.t1)}</span>`,
        onclick: () => { const was = b.getAttribute('aria-pressed') === 'true'; if (vstop) vstop(); if (was) return;
          row.querySelectorAll('button').forEach(o => o.setAttribute('aria-pressed', String(o === b)));
          // the same states as every sound button (course review A19): pressed while it plays, its progress, heard when done
          vstop = clip(d.src, e.t0, e.t1, t => { update(t); b.style.setProperty('--p', Math.min(1, Math.max(0, (t - e.t0) / (e.t1 - e.t0))).toFixed(3)); },
            complete => { vstop = null; b.setAttribute('aria-pressed', 'false'); b.style.removeProperty('--p'); if (complete) b.classList.add('heard'); update(null); }); claim(vstop); } });
      row.append(b);
    });
    box.after(row);
    update = t => { bars.forEach(([a, b, r]) => { r.classList.toggle('lit', t != null && t >= a && t < b + 0.05); r.classList.toggle('past', t != null && t >= b); }); const x = t == null ? -10 : Xv(t); cur.setAttribute('x1', x); cur.setAttribute('x2', x); };
  } else if (d.kind === 'wave') {
    svg = svgEl('svg', { viewBox: `0 0 ${W} 120`, class: 'vis-svg' });
    const n = d.cols.length, xs = i => 16 + i / Math.max(1, n - 1) * (W - 32);
    const amp = Math.max(1e-3, ...d.cols.map(c => Math.max(Math.abs(c[0]), Math.abs(c[1]))));
    const path = d.cols.map((c, i) => `M${xs(i).toFixed(1)} ${(50 - c[1] / amp * 40).toFixed(1)}V${(50 - c[0] / amp * 40).toFixed(1)}`).join('');
    svg.append(svgEl('path', { d: path, class: 'wv' }));
    const lit = svgEl('path', { d: path, class: 'wv lit', 'clip-path': `url(#${fig.id}-clip)` });
    const cp = svgEl('clipPath', { id: `${fig.id}-clip` }), cr = svgEl('rect', { x: 0, y: 0, width: 0, height: 100 }); cp.append(cr);
    svg.append(cp, lit);
    const wrows = [], wcw = PHONE() ? 11 : 6.6, wst = PHONE() ? 24 : 15, wtop = PHONE() ? 125 : 119;   // row 0 clears the dots (QA CX9)
    const mx = d.marks.map(([t]) => X(t));
    d.marks.forEach(([t, lab], k) => {   // a label that would run under another mark's dot starts on the next row (QA CX9)
      // CR15: a label starts 4 units right of its own mark; one that would pass the right edge ends 4 units left of it
      // (anchored at its end) instead of sliding left, away from its mark, on its row
      const w = lab.length * wcw, right = X(t) + 4 + w <= W - 2 || X(t) - 4 - w < 2, x0 = right ? X(t) + 4 : X(t) - 4 - w;
      const under = mx.some((x, j) => j !== k && (right ? x > X(t) && x < X(t) + 4 + w + 6 : x < X(t) && x > X(t) - 4 - w - 6)), r0 = wrows[0];
      if (under) wrows[0] = Infinity;
      const p = packLabel(wrows, x0, w, 6, right ? -Infinity : x0 - 0.5) || { r: 0, x: x0 };
      if (under) wrows[0] = r0;
      svg.append(svgEl('line', { x1: X(t), x2: X(t), y1: 4, y2: 100, class: 'wv-mk' }));
      svg.append(svgEl('circle', { cx: X(t), cy: 103, r: 2.5, class: 'wv-dot' }));   // the label below starts (or ends) at this mark
      const tx = svgEl('text', right ? { x: p.x, y: wtop + p.r * wst, class: 'wv-l' } : { x: X(t) - 4, y: wtop + p.r * wst, class: 'wv-l', 'text-anchor': 'end' });
      tx.textContent = lab; svg.append(tx);
    });
    svg.setAttribute('viewBox', `0 0 ${W} ${wtop + 8 + Math.max(0, wrows.length - 1) * wst}`);
    update = t => cr.setAttribute('width', t == null ? 0 : X(t));
  }
  if (!svg) return;
  box.append(svg);
  visDraw[fig.id] = update;
  // a legend for the marks this aid draws (reader passes: grey bars with no legend told a beginner nothing)
  const leg = [];
  if (d.kind === 'beats') leg.push(t('vis.legend_beats_dot', 'each dot is a beat'), t('vis.legend_beats_one', 'the big dots are the ONE'));
  if (d.kind === 'contour' || d.kind === 'ab') {
    const n = d.kind === 'ab' ? d.a : d;
    if (n.unpitched) leg.push(t('vis.legend_unpitched', 'each bar is one stroke (no pitch)'));   // reader pass: "higher notes" on claves misled
    else leg.push(t('vis.legend_pitch', 'higher bars are higher notes'));
    // course review A16: what the thin lines are (eight quick pulses where the bar is counted in eight, ch 9; else the beats)
    if (n.beats) leg.push(n.group === 8 ? t('vis.legend_pulse_lines', 'the thin lines are the eight quick pulses of each bar') : t('vis.legend_beat_thin', 'the thin lines are the beats'));
    if (n.beats) leg.push(t('vis.legend_beat_lines', 'the heavier lines are each ONE'));
    if ((n.accomp || []).length || (d.b && (d.b.accomp || []).length)) leg.push(n.unpitched ? t('vis.legend_accomp_unpitched', 'strong bars: the pattern; faint bars: the steady part under it') : t('vis.legend_accomp', 'strong bars: the line to follow; faint bars: the other parts'));
    const key = x => `${x[0]}:${x[2]}`, ka = new Set(d.kind === 'ab' ? d.a.notes.map(key) : []);
    if (d.kind === 'ab' && d.b.notes.some(x => !ka.has(key(x))))   // QA C5: no "dashed" key where nothing is dashed
      leg.push(n.unpitched ? t('vis.legend_dashed_unpitched', 'dashed: the strokes that move') : t('vis.legend_dashed', 'dashed: the notes that change'));
  }
  if (d.kind === 'form') leg.push(t('vis.legend_form', 'each block is a section; it fills as the music plays'));
  if (d.kind === 'voices') leg.push(t('vis.legend_voices_band', 'each band is one voice; higher bars are higher notes'), t('vis.legend_voices_shaded', 'shaded: the subject as each voice brings it in'), t('vis.legend_voices_bars', 'strong bars: the subject; faint bars: the other lines'));
  if (d.kind === 'wave') leg.push(t('vis.legend_wave', 'taller means louder'));
  if (leg.length) box.append(h('span', { class: 'vis-legend' }, leg.join('\u00a0· ')));
  visTie(fig, d);
}
function visTie(fig, d) {
  const box = $('.vis-box', fig);
  // the target is read before pressing play: a clip button alone just before its aid moves under the target line
  const plate = !!fig.closest('.plate');
  const hb = !plate && fig.dataset.for && document.getElementById(fig.dataset.for), hp = hb && hb.parentElement;
  if (d.kind === 'ab' || plate) { /* an A/B aid plays both versions itself: its clip buttons stay where they are */ }
  else if (hb && hb.nextElementSibling === fig) $('.vis-target', fig).after(hb);       // a block button right before it
  else if (hp && hp.tagName === 'P' && hp.nextElementSibling === fig && hp.textContent.trim() === hb.textContent.trim()) {
    $('.vis-target', fig).after(hb); hp.remove();                                          // a paragraph holding only it
  }
  const ans = $('.vis-answer', fig);   // the answer to the listening target shows once its clip has played (or on a click)
  if (ans) {
    const show = h('button', { type: 'button', class: 'ask-show vis-show', hidden: d.kind === 'spot', onclick: () => { ans.hidden = false; show.hidden = true; } }, t('tokens.show_answer', 'Show the answer'));   // SpotIt has its own
    ans.before(show);
    document.addEventListener('mt:heard', e => { if (e.detail === fig.dataset.for) { ans.hidden = false; show.hidden = true; } });
    const aid = d.kind === 'spot' && fig._kit && fig._kit.aid;   // QA CX8: the tap aid's targets show whenever the answer does, and back
    if (aid) {
      new MutationObserver(() => { if (!ans.hidden && !aid.shown) aid.reveal(); }).observe(ans, { attributes: true, attributeFilter: ['hidden'] });
      fig.addEventListener('click', e => { if (e.target.closest('.sm-aid-show') && aid.shown) ans.hidden = false; });
    }
  }
  // a visual with no hear button before it gets its own
  if ((!fig.dataset.for || plate) && d.kind !== 'ab' && d.kind !== 'spot') {
    const b = h('button', { type: 'button', class: 'hear vis-play', id: `${fig.id}-play`, 'data-src': d.src, 'data-t0': d.t0, 'data-t1': d.t1, html: '<span class="hear-i" aria-hidden="true"></span><span class="hear-l">' + t('common.play', 'Play') + '</span>' });
    fig.dataset.for = b.id; box.before(b); hearButton(b);
  }
}
$$('.vis[data-vis]').forEach(visual);
$$('button.hear:not(.vis-play)').forEach(hearButton);
$$('.ask').forEach(askBlock);
$$('.choose').forEach(chooseBlock);

$$('.demo[data-pair]').forEach(demo);
const mw = $('#meanwhile-strip'); if (mw && CH.meanwhile) meanwhile(mw);
// a Meanwhile card's text is cut here, not by CSS line-clamp: the visible copy ends on a whole word, trailing space and
// punctuation off, then one "…"; screen readers get the whole text; hover or focus shows it all (as studio 4cc75f5 does
// for credits). The number of lines still comes from the CSS (-webkit-line-clamp), read at this width.
function clampCut(el) {
  const full = el.innerHTML; let lastW = -1, open = false;
  const restore = () => { el.classList.remove('mw-cut'); el.innerHTML = full; };
  const build = k => {
    const box = h('span', { html: full }), walk = document.createTreeWalker(box, NodeFilter.SHOW_TEXT); let n, seen = 0, last = null;
    while ((n = walk.nextNode())) { if (seen + n.data.length >= k) { const r = document.createRange(); r.setStart(n, k - seen); r.setEndAfter(box.lastChild); r.deleteContents(); last = n; break; } seen += n.data.length; }
    const texts = []; { const w2 = document.createTreeWalker(box, NodeFilter.SHOW_TEXT); let x; while ((x = w2.nextNode())) texts.push(x); }
    // off the end: spaces and punctuation, and any last token with no letter or digit in it (the "=" of "E = mc²", a lone
    // "(" or "&"), so the "…" always follows a word; counted on the whole text, taken off the last text nodes
    const all = texts.map(x => x.data).join(''); let keep = all, prev;
    do { prev = keep; keep = keep.replace(/[\s.,;:·–—-]+$/u, '').replace(/(^|\s)[^\p{L}\p{N}\s]+$/u, '$1'); } while (keep !== prev);
    for (let i = texts.length - 1, drop = all.length - keep.length; i >= 0 && drop > 0; i--) { const d = Math.min(drop, texts[i].data.length); texts[i].data = texts[i].data.slice(0, texts[i].data.length - d); drop -= d; }
    box.append('…'); return box.innerHTML;
  };
  const cut = () => {
    restore(); if (open) return;
    const cs = getComputedStyle(el), lines = parseInt(cs.webkitLineClamp || cs.getPropertyValue('-webkit-line-clamp'), 10);
    if (!(lines > 0)) return;
    el.classList.add('mw-cut');
    const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.4, maxH = lines * lh + 1;
    if (el.scrollHeight <= maxH) { el.classList.remove('mw-cut'); return; }
    const text = el.textContent, words = []; for (let k = 1; k < text.length; k++) if (/\s/.test(text[k]) && !/\s/.test(text[k - 1])) words.push(k);
    const vis = h('span', { class: 'mw-cut-v', 'aria-hidden': 'true' }), sr = h('span', { class: 'mw-sr', html: full });
    let lo = 0, hi = words.length - 1, best = null;
    while (lo <= hi) { const mid = (lo + hi) >> 1; vis.innerHTML = build(words[mid]); el.replaceChildren(vis, sr); if (el.scrollHeight <= maxH) { best = vis.innerHTML; lo = mid + 1; } else hi = mid - 1; }
    vis.innerHTML = best != null ? best : build(words[0] || text.length); el.replaceChildren(vis, sr);
  };
  const fit = () => { const w = el.clientWidth; if (!w || w === lastW) return; lastW = w; cut(); };
  new ResizeObserver(fit).observe(el); if (document.fonts) document.fonts.ready.then(() => { lastW = -1; fit(); });
  const card = el.closest('.mw-card');   // a Meanwhile card opens on hover or focus (its CSS did); the cover caption folds the rest under "Look closer"
  if (card) {
    const on = () => { open = true; restore(); card.classList.add('mw-open');   // design CZ13: the card grows to show all of it; near the strip's foot it rises
      requestAnimationFrame(() => { const box = card.offsetParent, over = box ? card.offsetTop + card.offsetHeight - box.clientHeight + 6 : 0; card.style.transform = over > 0 ? `translateY(${-over}px)` : ''; }); };
    const off = () => { if (card.matches(':hover') || card.contains(document.activeElement)) return; open = false; card.classList.remove('mw-open'); card.style.transform = ''; lastW = -1; fit(); };
    card.addEventListener('mouseenter', on); card.addEventListener('focusin', on);
    card.addEventListener('mouseleave', off); card.addEventListener('focusout', () => setTimeout(off, 0));
  }
}
$$('.mw-card p, .cv-fig figcaption').forEach(clampCut);   // every text the CSS clamps (course.css -webkit-line-clamp)
// ---------- the margin budget: page.py set each unit's level from an estimate (the state without script); here each
// unit starts from level 0 and steps up only while its margin still ends more than 40 px below its text, so the real
// layout at this width keeps as many full notes and margin figures as fit.
// scripts/check-layout.mjs measures the same thing and fails above 48 px.
const overhang = u => {
  if (!u.offsetParent) return 0;
  const floats = [...u.querySelectorAll('.sn, figure')].filter(e => e.offsetParent && getComputedStyle(e).float === 'right');   // the margin: right floats (a left-floated figure sits in the measure)
  const text = [...u.querySelectorAll('p, h3, h4, li, figure')].filter(e => e.offsetParent && !floats.includes(e) && !e.closest('.sn-m'));
  const side = u.closest('.blk-head') && u.closest('.blk') && u.closest('.blk').querySelector(':scope > .mg');
  if (side && side.offsetParent) floats.push(side);
  if (!floats.length || !text.length) return 0;
  return Math.max(...floats.map(e => e.getBoundingClientRect().bottom)) - Math.max(...text.map(e => e.getBoundingClientRect().bottom));
};
window.__mtOverhang = overhang;   // shared with scripts/check-layout.mjs
function marginBudget() {
  const units = $$('[data-mu]');
  if (!units.length) return;
  const fit = () => {
    for (const u of units) {
      let lv = 0;   // the least that fits in this layout (page.py's estimate stays the no-script state)
      u.dataset.muLevel = lv;
      const side = u.closest('.blk-head') && u.closest('.blk').querySelector(':scope > .mg img');
      if (side) side.style.maxHeight = '';
      while (overhang(u) > 40 && lv < 3) u.dataset.muLevel = ++lv;
      if (side && overhang(u) > 40) side.style.maxHeight = `${Math.max(140, side.getBoundingClientRect().height - overhang(u) + 24)}px`;
    }
  };
  let t = 0;
  const later = () => { clearTimeout(t); t = setTimeout(fit, 80); };
  fit();
  addEventListener('resize', later);
  addEventListener('load', later);
  if (document.fonts) document.fonts.ready.then(later);
  for (const u of units) u.querySelectorAll('img').forEach(i => i.addEventListener('load', later));
  $$('details').forEach(d => d.addEventListener('toggle', later));
  const side = $$('.blk > .mg img');
  side.forEach(i => i.addEventListener('load', later));
}
// the phone cover's "All 15 turning points" (spec 3.6)
$$('.cv-all').forEach(b => {
  const label = b.textContent;
  b.addEventListener('click', () => {
    const y = b.closest('.cv-years'), all = !y.classList.contains('all');
    y.classList.toggle('all', all); b.setAttribute('aria-expanded', String(all)); b.textContent = all ? t('cover.fewer_dates', 'Fewer \u2191') : label;
  });
});
// design spec 3.7: a note's superscript opens the folded Sources at that note
const openNote = id => { const t = id && document.getElementById(id), d = t && t.closest('details'); if (d && !d.open) d.open = true; };
document.addEventListener('click', e => { const a = e.target.closest && e.target.closest('a[href^="#src-"]'); if (a) openNote(a.getAttribute('href').slice(1)); });
if (location.hash.startsWith('#src-')) openNote(location.hash.slice(1));
// design spec 3.13: the listening card's marks and lines play the scene's clips through the text's own buttons, and
// show their state (playing, heard); a mark and its line light together under the pointer
$$('[data-hear]').forEach(el => {
  const btn = document.getElementById(el.dataset.hear);
  if (!btn) return;
  el.addEventListener('click', () => btn.click());
  const sync = () => { el.setAttribute('aria-pressed', btn.getAttribute('aria-pressed') || 'false'); el.classList.toggle('heard', btn.classList.contains('heard')); };
  new MutationObserver(sync).observe(btn, { attributes: true, attributeFilter: ['aria-pressed', 'class'] });
  sync();
  const pair = on => $$(`[data-hear="${el.dataset.hear}"]`).forEach(x => x.classList.toggle('hot', on));
  el.addEventListener('pointerenter', () => pair(true));
  el.addEventListener('pointerleave', () => pair(false));
});
// design spec 3.13: the guide's section labels never touch; a label that does not fit its section is left out (its
// title and aria-label keep it), so no two read as one word ("IntroA")
{
  const lgBox = $('#lg');
  // CR11 (design 2026-11-26, the CR6 rule): a label is drawn only when its own text box, measured as a Range, ends 3 px
  // or more short of its segment's right edge (the next segment's divider); scrollWidth, an integer, let a letter that
  // overflowed by up to 1 px stay drawn and be shaved by the divider
  const fit = () => $$('.sm-lg-seg', lgBox || document).forEach(sg => {
    const sb = sg.getBoundingClientRect(); if (!sb.width) return;   // not laid out (a hidden tab): measured when shown
    if (!sg.textContent.trim()) { sg.classList.remove('tight'); return; }
    const rg = document.createRange(); rg.selectNodeContents(sg);
    sg.classList.toggle('tight', rg.getBoundingClientRect().right > sb.right - 3);
  });
  if (lgBox) { new MutationObserver(() => requestAnimationFrame(fit)).observe(lgBox, { childList: true, subtree: true }); addEventListener('resize', fit);
    if (document.fonts) document.fonts.ready.then(fit); }
}
// QA C7: a spread scene is at least as tall as its figure column (picture or card, and its notes), so the column's
// notes are never clipped to the prose height
{
  const fitSpreads = () => $$('.mu.spread').forEach(m => {
    const c = $('.sp-in', m);
    m.style.minHeight = '';
    if (!c || getComputedStyle(c).position !== 'sticky') return;
    m.style.minHeight = `${Math.ceil(c.scrollHeight) + 8}px`;
  });
  fitSpreads();
  addEventListener('load', fitSpreads);
  addEventListener('resize', () => { clearTimeout(fitSpreads._t); fitSpreads._t = setTimeout(fitSpreads, 150); });
  $$('.mu.spread img').forEach(i => i.addEventListener('load', fitSpreads));
  if (document.fonts) document.fonts.ready.then(fitSpreads);
}
marginBudget();
keepHash();
rail();
// reading-grid images: page.py moved their src to data-src; each loads as it comes near
{
  const imgs = $$('img[data-src]');
  const load = img => { img.src = img.dataset.src; delete img.dataset.src; };
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => { for (const e of es) if (e.isIntersecting) { io.unobserve(e.target); load(e.target); } }, { rootMargin: '500px 0px' });
    imgs.forEach(i => io.observe(i));
  } else imgs.forEach(load);
}
// a term's definition on tap (course review A7; inside the module, where h and t live: outside it every tap threw): the first tap on a <dfn class="gl"> opens its definition, with a link
// to its glossary entry; a tap elsewhere or Escape closes it (hover shows the same text as a title)
{
  let pop = null, from = null;
  const close = () => { if (pop) { pop.remove(); pop = null; if (from) from.setAttribute('aria-expanded', 'false'); from = null; } };
  document.addEventListener('click', ev => {
    const a = ev.target.closest && ev.target.closest('dfn.gl > a');
    if (pop && pop.contains(ev.target)) return;
    if (!a) { close(); return; }
    if (from === a) { close(); return; }       // a second tap on the same term follows nothing: it closes
    ev.preventDefault(); close();
    const d = a.parentElement, r = a.getBoundingClientRect();
    pop = h('div', { class: 'gl-pop', role: 'dialog', 'aria-label': a.textContent });
    pop.append(h('span', null, d.getAttribute('title') || ''), h('br'), h('a', { href: a.getAttribute('href') }, t('glossary.open_entry', 'In the glossary →')));
    document.body.append(pop);
    const x = Math.max(8, Math.min(r.left + scrollX, scrollX + innerWidth - pop.offsetWidth - 8));
    pop.style.left = x + 'px'; pop.style.top = (r.bottom + scrollY + 6) + 'px';
    from = a; a.setAttribute('aria-expanded', 'true');
  });
  addEventListener('keydown', ev => { if (ev.key === 'Escape') close(); });
}
})();

// a link that lands on a Deeper box opens it (the basics page's "See it in lesson N" -> #deeper-clefs; course lane 2026-12-01)
(function () {
  function openTarget() {
    var id = decodeURIComponent((location.hash || '').slice(1)); if (!id) return;
    var el = document.getElementById(id);
    if (el && el.tagName === 'DETAILS' && !el.open) { el.open = true; el.scrollIntoView(); }
  }
  addEventListener('hashchange', openTarget);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', openTarget); else openTarget();
})();

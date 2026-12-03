/* The world of 1909: an atlas of the main1909 training corpus, the Explore door (design spec 3.1, section 5). Display
   only: every position, count and pick comes from the build (`studio atlas`); the page computes no feature and ranks
   nothing (the century contours and the lean-in counts are counts of the build's own columns). It starts from
   atlas-index.js (gzip+base64 columns) and fetches a piece's details, notes and score when it is opened; a star's
   hover sound comes from the incipit shards. A page given the whole atlas-data.js (window.__ATLAS) works the same. */
(async () => {
'use strict';
const T = (k, v) => MT_I18N.t(k, v);  // the page's words (web/i18n.js and the page's table load first)
async function gunzipB64(b64) {
  const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
  return JSON.parse(await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).text());
}
// the language-neutral files (score, text, notes and incipit shards, Verovio, piano samples) live beside the English page;
// a translated page sets window.__ATLAS_SHARED (e.g. "../../atlas/") to load them from there. Details and the index
// are localized and stay beside the page. Unset (English): nothing changes.
const SHARED = window.__ATLAS_SHARED || '';
const IX = window.__ATLAS_INDEX;
const A = IX ? { points: await gunzipB64(IX.core), meta: IX.meta, text: IX.text } : (window.__ATLAS || { points: { n: 0 }, meta: {}, text: {} });
const P = A.points, M = A.meta, TX = A.text || {}, N = P.n;
const app = document.getElementById('app'), tip = document.getElementById('tip');

// ---------- helpers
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
const sv = (tag, attrs, ...kids) => { const e = document.createElementNS(SVGNS, tag); for (const [k, v] of Object.entries(attrs || {})) if (v != null) e.setAttribute(k, v); for (const k of kids) if (k) e.append(k); return e; };
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const fmt = n => MT_I18N.num(n);  // '—' for none
const fmtT = ms => { const s = Math.max(0, Math.floor((ms || 0) / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const cssv = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const RING = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19.5"/><path class="sw" d="M13 18.5v3"/><path class="sw" d="M16.5 14v12"/><path class="sw" d="M20 11v18"/><path class="sw" d="M23.5 15.5v9"/><path class="sw" d="M27 18v4"/></svg>';
const RING_STOP = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19.5"/><rect x="14.5" y="14.5" width="11" height="11" fill="currentColor"/></svg>';

// ---------- derived columns
const tagName = P.tag_names || [], tagLab = new Map(tagName.map((t, i) => [t, (P.tag_labels || [])[i]])), procTags = new Set((P.process_tags || []).map(t => tagName.indexOf(t)));
const repTags = tagName.map((_, i) => i).filter(i => !procTags.has(i));
const yearsAll = P.year.filter(y => y != null);
const YMIN = Math.min(...yearsAll), R0 = 1500, R1 = 1910;
const lower = { title: P.title.map(t => String(t).toLowerCase()), comp: (P.composers || []).map(c => String(c).toLowerCase()) };
const TAGLAB = t => tagLab.get(t) ?? String(t).replace(/_/g, ' ');  // a tag's name in the page's language (the build's tag_labels)
const LIC = i => (P.lic_names || [])[(P.lic || [])[i]] || 'unclear';
const withheld = i => !!M.public && LIC(i) !== 'open';
const PLAY = P.play ? (i => P.play[i] === 1) : (i => !withheld(i));
let nPlay = 0; for (let i = 0; i < N; i++) nPlay += PLAY(i) ? 1 : 0;
const WHY = i => (P.lic_whys || [])[(P.lic_why || [])[i]];
const WHYC = i => (P.lic_why_codes || [])[(P.lic_why || [])[i]];  // the reason's code (atlas.py WHY_TEXT)
// share-alike: a render of a CC BY-SA encoding carries "CC BY-SA <version>" and its credit wherever it is shown or played
const SA = i => { const j = (P.sa || [])[i]; return j != null && j >= 0 ? (P.sa_labels || [])[j] : null; };
// a licence's name and an arrow are one token on screen: "CC BY-SA 2.0" never breaks at a space or its hyphen, nor "->"
// at its hyphen (no-break spaces and word joiners; design's hunt on 6315f84: Spanish at 320 "CC / BY-SA 2.0 o posterior",
// the licences note "nc - / > restringido")
const joinTok = s => String(s).replace(/CC BY-SA (\d(?:\.\d)?)/g, 'CC\u00a0BY-\u2060SA\u00a0$1').replace(/ -> /g, '\u00a0-\u2060> ');
const saText = i => { const x = SA(i); return x ? `${joinTok(x.label)}\u00a0· ${x.credit || ''}` : ''; };
const saLine = i => { const x = SA(i); return x ? h('p', { class: 'sa-line mono' }, h('a', { href: x.url, target: '_blank', rel: 'noopener' }, joinTok(x.label)), `\u00a0· ${x.credit || ''}`) : null; };
// a piece closed for a stated reason (a GPL encoding; a part at the wrong pitch in the source encoding, director
// 2026-11-27): the point stays, the reason is said in the plate's place
const CLOSEDW = i => WHYC(i) === 'gpl' || WHYC(i) === 'source_error';
const closedLine = i => T(`atlas.drawer.closed.${WHYC(i)}`);
const noPlayWhy = i => withheld(i) ? (CLOSEDW(i) ? WHY(i) : LIC(i) === 'restricted' ? T('atlas.noplay.restricted') : T('atlas.noplay.unconfirmed')) : T('atlas.noplay.not_engraved');
const YEAR_SRC = v => {  // how the build dated a piece, in plain words
  const s = String(v || '');
  if (s === 'composer_death_upper_bound') return T('atlas.dated.composer_death');
  if (s === '!!!PDT') return T('atlas.dated.pdt');
  if (s === '!!!ODT') return T('atlas.dated.odt');
  if (s === 'first_pub') return T('atlas.dated.first_pub');
  if (s.startsWith('collection:')) return T('atlas.dated.collection', { name: s.slice(11).trim() });
  if (s.startsWith('essen_source:')) return T('atlas.dated.essen_source', { name: s.slice(13).replace(/^\s*[A-Z0-9]+\s*\((.*)\)\s*$/, '$1') });
  if (s.startsWith('essen_ballade_comment')) return T('atlas.dated.essen_ballade');
  if (s.startsWith('curated:')) {  // the project's own curated dates: their words in the page's language, an edition's name kept
    const c = s.slice(8).trim(), m = /^publication year of the first edition(?: \((.+)\))?$/.exec(c);
    if (!m) return c;
    const fc = m[1] && /^fact-checked (\d{4}-\d{2}-\d{2})$/.exec(m[1]);
    return m[1] ? T('atlas.dated.first_edition_note', { note: fc ? T('atlas.dated.fact_checked', { date: fc[1] }) : m[1] }) : T('atlas.dated.first_edition');
  }
  return s.replace(/_/g, ' ');
};
const CITE = i => (P.source_cites || [])[P.source[i]] || P.sources[P.source[i]];
const ROMAN = ['0', 'I', 'II', 'III', 'IV', 'V', 'VI'];
const eraMark = y => h('span', { class: 'era-mark', title: T('atlas.era.title', { n: ROMAN[ERA(y)] }), 'aria-label': T('atlas.era.aria', { n: ROMAN[ERA(y)] }) }, ROMAN[ERA(y)]);  // the era as a small mark (spec 3.12)
// a licence's short name as people say it ("CC BY 4.0", "CC0", "public domain"); a source without its codes in brackets
const shortLic = t => { const s = String(t || ''), g = /(?<![A-Za-z])GPL(?:[- ]?v?\d(?:\.\d)?\+?)?/.exec(s); if (g) return g[0];  // "GPL-3.0", "GPL v2+": a closed point's licence (director 2026-11-27)
  const m = /\b(CC0(?: 1\.0)?|CC BY(?:-(?:NC|SA|ND))*(?: \d\.\d)?|public domain)\b/i.exec(s); return m ? (/^public/i.test(m[1]) ? T('atlas.licence.public_domain') : m[1].toUpperCase().replace(/^CC0 1\.0$/, 'CC0')) : ''; };
const plainSrc = t => String(t || '').replace(/\s*\([^)]*\)/g, '').replace(/\s*!{2,}[A-Z]+\s*/g, ' ').trim();
const GROUP = y => y == null ? -1 : y < 1600 ? 0 : y < 1700 ? 1 : y < 1800 ? 2 : y < 1900 ? 3 : 4;
const GROUP_NAMES = [1500, 1600, 1700, 1800, 1900].map(c => T(`atlas.century.${c}`));
// each century's outline in star ink at full strength, told apart by its dash (spec 3.9 item 5), labelled on the map
const GROUP_DASH = [[1.5, 3.5], [6, 4], [14, 5], [], [10, 4, 2, 4]];
const ERA = y => y == null ? 5 : y < 1650 ? 1 : y < 1760 ? 2 : y < 1825 ? 3 : y < 1885 ? 4 : 5;
const catNames = { tag: tagName, region: P.regions || [], source: P.sources || [] };
const catCounts = { region: new Array(catNames.region.length).fill(0), source: new Array(catNames.source.length).fill(0), tag: new Array(tagName.length).fill(0) };
for (let i = 0; i < N; i++) { catCounts.region[P.region[i]]++; catCounts.source[P.source[i]]++; for (const t of P.tags[i]) catCounts.tag[t]++; }

// ---------- state and the filter
const S = { y0: YMIN, y1: 1909, q: '', sets: { tag: null, region: null, source: null }, heard: true, view: 'map' };
const pass = new Uint8Array(N);
function applyFilter() {
  const q = S.q.trim().toLowerCase(); let n = 0, all = 0, allPlay = 0, noEngr = 0;
  for (let i = 0; i < N; i++) {
    const y = P.year[i];
    let ok = y != null && y >= S.y0 && y <= S.y1;
    if (ok && q) ok = lower.title[i].includes(q) || lower.comp[P.composer[i]].includes(q);
    if (ok && S.sets.tag) ok = P.tags[i].some(t => S.sets.tag.has(t));
    if (ok && S.sets.region) ok = S.sets.region.has(P.region[i]);
    if (ok && S.sets.source) ok = S.sets.source.has(P.source[i]);
    if (ok) { all++; if (PLAY(i)) allPlay++; else if (!withheld(i)) noEngr++; }
    if (ok && S.heard) ok = PLAY(i);
    pass[i] = ok ? 1 : 0; n += ok;
  }
  S.nPass = n; S.nAll = all; S.nAllPlay = allPlay; S.nNoEngr = noEngr;
}
// "1880s", "1880-1889" or "1880" in the search field set the years (the survey line's handles follow)
function readQuery(v) {
  const t = v.trim();
  let m = /^(1\d{2})0s$/.exec(t);
  if (m) return { y0: +m[1] * 10, y1: +m[1] * 10 + 9 };
  m = /^(1\d{3})\s*[-–]\s*(1\d{3})$/.exec(t);
  if (m) return { y0: Math.min(+m[1], +m[2]), y1: Math.max(+m[1], +m[2]) };
  m = /^(1\d{3})$/.exec(t);
  if (m) return { y0: +m[1], y1: +m[1] };
  return null;
}

// ---------- shards (scores, text, details, notes, incipits): scripts that call back with gzip+base64 JSON
const kinds = ['mei', 'abc', 'detail', 'notes', 'incipit'];
const shardCache = {}, shardWait = {}, shardRes = {};
for (const k of kinds) { shardCache[k] = new Map(); shardWait[k] = new Map(); shardRes[k] = new Map(); }
function loadScript(src, low) { return new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; if (low) s.fetchPriority = 'low'; s.onload = res; s.onerror = () => rej(new Error('could not load ' + src)); document.head.append(s); }); }
const onShard = kind => (k, b64) => gunzipB64(b64).then(o => { shardCache[kind].set(k, o); const r = shardRes[kind].get(k); if (r) r(o); });
window.__atlasMei = onShard('mei'); window.__atlasAbc = onShard('abc'); window.__atlasDetail = onShard('detail');
window.__atlasNotes = onShard('notes'); window.__atlasIncipit = onShard('incipit');
function getShard(kind, n) {
  const C = shardCache[kind]; if (C.has(n)) return Promise.resolve(C.get(n));
  const W = shardWait[kind]; if (W.has(n)) return W.get(n);
  const p = new Promise((res, rej) => { shardRes[kind].set(n, res); loadScript(`${kind === 'detail' ? '' : SHARED}${kind}/${n}.js`).catch(e => { W.delete(n); rej(e); }); });
  W.set(n, p); return p;
}
const inRanges = (R, i) => { let lo = 0, hi = (R || []).length - 1; while (lo <= hi) { const m = (lo + hi) >> 1; if (i < R[m][0]) hi = m - 1; else if (i > R[m][1]) lo = m + 1; else return m; } return -1; };
const NM = M.notes || {};
const DSZ = M.detail_shard_size || 1000, detailDone = new Set();
function detail(i) {
  if (!IX) return Promise.resolve();
  const k = Math.floor(i / DSZ);
  if (detailDone.has(k)) return Promise.resolve();
  return getShard('detail', k).then(o => {
    if (detailDone.has(k)) return;
    for (const [c, v] of Object.entries(o)) { if (!P[c]) P[c] = new Array(N); for (let j = 0; j < v.length; j++) P[c][k * DSZ + j] = v[j]; }
    detailDone.add(k);
  });
}
const unflat = flat => { const out = []; let t = 0; for (let j = 0; j + 2 < flat.length; j += 3) { t += flat[j]; out.push([t, t + flat[j + 1], flat[j + 2]]); } return out; };
const unbars = b => { const out = []; let t = 0; for (const d of b || []) { t += d; out.push(t); } return out; };
async function notesOf(i) {  // [[on, off, pitch]] in ms, and the bar onsets
  const k = inRanges(NM.ranges, i); if (k < 0) return null;
  const r = (await getShard('notes', k))[String(i)]; if (!r) return null;
  return { notes: unflat(r.n || r), bars: unbars(r.b) };
}
async function incipitOf(i) {
  if (!NM.incipit_shard || !PLAY(i)) return null;
  try { const f = (await getShard('incipit', Math.floor(i / NM.incipit_shard)))[String(i)]; return f ? unflat(f) : null; } catch (e) { return null; }
}

// ---------- Verovio (engraving only; sound no longer waits for it), fetched at idle once the page is usable
let vrv = null, vrvLoading = null;
function verovio(low) {
  if (vrv) return Promise.resolve(vrv);
  if (vrvLoading) return vrvLoading;
  vrvLoading = loadScript(SHARED + 'vendor/verovio-toolkit-wasm.js', low).then(() => new Promise(res => {
    const done = () => { vrv = new window.verovio.toolkit(); res(vrv); };
    if (window.verovio.module.calledRun) done(); else window.verovio.module.onRuntimeInitialized = done;
  }));
  vrvLoading.catch(() => { vrvLoading = null; });
  return vrvLoading;
}

// ---------- sound: the panel SoundFont's piano, one sample per key (mp3 files in a public build)
let ctx = null, master = null; const sampleBuf = new Map(), sampleWait = new Map();
const SM = M.samples || {};
// the live piano's level: a master calibrated at build time to the site's loudness target (-23 LUFS, director's sound
// rules), times the page's sound bus (volume, mute, hidden tab); a peak-only limiter as a safety, never a compressor
const SND = window.MTSound;
const CAL = (SM.calib && SM.calib.master) || 0.5;
function audio() {
  if (!ctx) {
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -1; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.003; lim.release.value = 0.1;
    master = ctx.createGain(); master.gain.value = CAL * SND.level(); master.connect(lim); lim.connect(ctx.destination);
    SND.on(l => master.gain.setTargetAtTime(CAL * l, ctx.currentTime, 0.03));
  }
  if (ctx.state === 'suspended') ctx.resume();
  return ctx;
}
window.__atlasSample = (m, b64) => { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer; ctx.decodeAudioData(bin).then(buf => { sampleBuf.set(m, buf); const w = sampleWait.get(m); if (w) w(buf); }); };
function sample(m) {
  m = clamp(m, SM.lo || 21, SM.hi || 108);
  if (sampleBuf.has(m)) return Promise.resolve(sampleBuf.get(m));
  if (!sampleWait.has(m + 1000)) {
    const prog = SM.program || 0;
    sampleWait.set(m + 1000, SM.format === 'mp3'
      ? fetch(`${SHARED}samples/${prog}/${m}.mp3`).then(r => r.arrayBuffer()).then(b => ctx.decodeAudioData(b)).then(buf => { sampleBuf.set(m, buf); return buf; })
      : SM.format === 'mp3js' ? loadScript(`${SHARED}samples/${prog}/${m}.js`).then(() => { const url = (window.__studioSamples || {})[`${prog}/${m}`]; return ctx.decodeAudioData(Uint8Array.from(atob(url.split(',')[1]), c => c.charCodeAt(0)).buffer); }).then(buf => { sampleBuf.set(m, buf); return buf; })
      : SM.format === 'wav' ? fetch(`${SHARED}samples/${m}.wav`).then(r => r.arrayBuffer()).then(b => ctx.decodeAudioData(b)).then(buf => { sampleBuf.set(m, buf); return buf; })
      : new Promise(res => { sampleWait.set(m, res); loadScript(`${SHARED}samples/${m}.js`); }));
  }
  return sampleWait.get(m + 1000);
}
// one voice at a time on the page: the drawer's Play, or a star's hover
const play = { on: false, notes: [], from: 0, t0: 0, sched: 0, timer: 0, srcs: [], until: Infinity, gain: 0.3, onEnd: null, onTick: null, raf: 0, voice: null };
const atlasSnd = { fadeOut: () => stopSound() };  // one sound at a time across the page
function stopSound() {  // fades out over 0.15 s, then the voices stop
  play.on = false; clearInterval(play.timer); cancelAnimationFrame(play.raf);
  const srcs = play.srcs, v = play.voice; play.srcs = []; play.voice = null;
  if (v && ctx) { const t = ctx.currentTime; v.gain.cancelScheduledValues(t); v.gain.setValueAtTime(Math.max(0.0001, v.gain.value), t); v.gain.linearRampToValueAtTime(0.0001, t + SND.FADE_OUT); }
  setTimeout(() => { for (const s of srcs) { try { s.stop(); } catch (e) { /* done */ } } }, SND.FADE_OUT * 1000 + 30);
  SND.release(atlasSnd);
  const f = play.onEnd; play.onEnd = null; play.onTick = null; if (f) f();
}
async function startSound(notes, { from = 0, until = Infinity, gain = 0.3, onTick = null, onEnd = null } = {}) {
  stopSound();
  audio();
  const want = notes.filter(n => n[1] > from && n[0] < until);
  await Promise.all([...new Set(want.slice(0, 400).map(n => n[2]))].map(sample));
  Object.assign(play, { on: true, notes: want, from, until, gain, onTick, onEnd, sched: 0, t0: ctx.currentTime + 0.08 });
  SND.claim(atlasSnd);
  play.voice = ctx.createGain(); play.voice.connect(master);  // every start fades in over 0.5 s
  play.voice.gain.setValueAtTime(0.0001, ctx.currentTime); play.voice.gain.linearRampToValueAtTime(1, play.t0 + SND.FADE_IN);
  const end = Math.min(until, want.length ? Math.max(...want.map(n => n[1])) : 0);
  const key = p => clamp(p, SM.lo || 21, SM.hi || 108);
  const schedule = () => {
    const horizon = (ctx.currentTime - play.t0) * 1000 + from + 1500;
    while (play.sched < play.notes.length && play.notes[play.sched][0] <= horizon) {
      const n = play.notes[play.sched++];
      const go = () => {
        const buf = sampleBuf.get(key(n[2])); if (!buf || !play.on) return;
        const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = buf; s.connect(g); g.connect(play.voice || master);
        const a = Math.max(ctx.currentTime, play.t0 + Math.max(0, n[0] - from) / 1000), b = Math.max(a + 0.06, play.t0 + (Math.min(n[1], until) - from) / 1000);
        g.gain.setValueAtTime(play.gain, a); g.gain.setTargetAtTime(0, b, 0.07);
        s.start(a); s.stop(b + 0.6); play.srcs.push(s);
        s.onended = () => { const k = play.srcs.indexOf(s); if (k >= 0) play.srcs.splice(k, 1); };
      };
      if (sampleBuf.has(key(n[2]))) go(); else sample(n[2]).then(go);
    }
  };
  schedule(); play.timer = setInterval(schedule, 200);
  const tick = () => {
    if (!play.on) return;
    const now = (ctx.currentTime - play.t0) * 1000 + from;
    if (play.onTick) play.onTick(now);
    if (now > end + 700) { stopSound(); return; }
    play.raf = requestAnimationFrame(tick);
  };
  play.raf = requestAnimationFrame(tick);
}

// ---------- the sky: stars (canvas), century contours, lean-in marks (SVG overlay)
const sky = h('section', { class: 'sky', id: 'map', 'aria-label': T('atlas.map.aria') });
const cv = h('canvas', { class: 'stars', role: 'img', 'aria-label': T('atlas.map.canvas_aria', { n: fmt(N) }) });
const ov = sv('svg', { class: 'overlay', 'aria-hidden': 'true' });
const leanBox = h('div', { class: 'leans', 'aria-hidden': 'true' });
sky.append(cv, ov, leanBox);
const view = { W: 0, H: 0, dpr: 1, k: 1, tx: 0, ty: 0, hover: -1, focus: -1 };
const fit = { x0: 0, y0: 0, sx: 1, sy: 1 };
function layoutFit(keep) {  // the largest cloud that keeps stars 32 px clear of the header and the survey line (spec 3.1 §9)
  const W = view.W, sr = sky.getBoundingClientRect(), gap = 32;
  const rect = sel => { const e = sky.querySelector(sel); if (!e || !e.offsetParent) return null; const r = e.getBoundingClientRect(); return { l: r.left - sr.left, t: r.top - sr.top, r: r.right - sr.left, b: r.bottom - sr.top }; };
  const hd = rect('.atlas-head') || { l: 0, t: 0, r: 0, b: 90 }, sv_ = rect('.survey') || { t: view.H - 200 };
  const top = 76, bottom = sv_.t - gap, x0 = W * 0.05, x1 = W * 0.93;
  const zone = { l: hd.l - gap, t: hd.t - gap, r: hd.r + gap, b: hd.b + gap };
  const step = Math.max(1, Math.floor(N / 3000));  // a sample of the stars is enough to test a placement
  const intrude = (c, z = zone) => { let n = 0; for (let i = 0; i < N; i += step) { const x = P.x[i] * c.sx + c.x0, y = (1 - P.y[i]) * c.sy + c.y0; if (x > z.l && x < z.r && y > z.t && y < z.b) n++; } return n * step; };
  // a century outline over the header's own box rejects a cloud too (the stars may clear it while an outline crosses the
  // text: 320 x 700, "→ Experiment"); the outlines are in map units, y down
  const crosses = c => { for (const k of contours) for (const sg of k.segs) for (const j of [0, 2]) { const x = sg[j] * c.sx + c.x0, y = sg[j + 1] * c.sy + c.y0; if (x > hd.l && x < hd.r && y > hd.t && y < hd.b) return true; } return false; };
  // kept while it clears the header's own box (the 32 px margin is for choosing a cloud, not for moving a drawn one)
  if (keep && fit.sx > 1 && intrude(fit, hd) <= 3 && !crosses(fit)) return false;
  const cands = [];
  for (const f of [1, 0.92, 0.84, 0.76, 0.72, 0.68, 0.64]) for (const dx of [1, 0.5, 0]) {  // full width, then smaller, anchored right
    const w = (x1 - x0) * f, h = (bottom - top) * f;
    cands.push({ x0: x0 + (x1 - x0 - w) * dx, sx: w, y0: top + (bottom - top - h), sy: h, scaled: true });
  }
  cands.push({ x0, sx: x1 - x0, y0: hd.b + gap, sy: bottom - hd.b - gap });               // under the header
  if (W >= 760) cands.push({ x0: hd.r + gap, sx: x1 - hd.r - gap, y0: top, sy: bottom - top });  // beside it
  const ok = cands.filter(c => c.sx > 100 && c.sy > 80 && intrude(c) <= 3 && !crosses(c)), area = c => c.sx * c.sy;
  // a short phone (320 x 640, 360 x 640: the header takes most of the screen) has no cloud clear of the header, and the
  // largest scaled one was drawn over the intro text (design's gate on 955eff3). The sky grows instead, so the map gets
  // a band of its own under the header, the dock below it; on the next fit (the canvas resizes) the band is taken.
  // A window resize clears it (see the listener below), so a taller or turned screen fits afresh.
  if (!ok.length && W < 760) { const need = 240 - (bottom - hd.b - gap); if (need > 0) sky.style.minHeight = `${Math.ceil(view.H + need)}px`; }
  const most = cs => cs.reduce((a, c) => area(c) > area(a) ? c : a);
  let best = most(ok.length ? ok : cands.slice(-2));
  // a scaled cloud keeps the map's shape (under or beside the header stretches it): the largest scaled one is taken
  // when it is nearly as large, so a taller header (the Spanish lede runs a line longer) does not reshape the map and
  // move every cluster, note and label (design's gate on d9b2a59); the scales under 0.76 are there for that
  const sc = ok.filter(c => c.scaled);
  if (!best.scaled && sc.length && area(most(sc)) >= 0.85 * area(best)) best = most(sc);
  Object.assign(fit, { x0: best.x0, y0: best.y0, sx: best.sx, sy: best.sy });
}
const SX = i => (P.x[i] * fit.sx + fit.x0) * view.k + view.tx, SY = i => ((1 - P.y[i]) * fit.sy + fit.y0) * view.k + view.ty;
const nx = x => ((x - view.tx) / view.k - fit.x0) / fit.sx, ny = y => 1 - ((y - view.ty) / view.k - fit.y0) / fit.sy;
const G = 96, grid = Array.from({ length: G * G }, () => []);
for (let i = 0; i < N; i++) grid[Math.min(G - 1, Math.floor(P.x[i] * G)) * G + Math.min(G - 1, Math.floor(P.y[i] * G))].push(i);
let sprites = new Map();
function sprite(color, r, alpha) {
  const dpr = view.dpr, key = `${color}|${r}|${alpha}|${dpr}`;
  let s = sprites.get(key); if (s) return s;
  const R = Math.ceil((r + 1) * dpr), c = document.createElement('canvas'); c.width = c.height = 2 * R;
  const g = c.getContext('2d'); g.globalAlpha = alpha; g.fillStyle = color; g.beginPath(); g.arc(R, R, r * dpr, 0, Math.PI * 2); g.fill();
  s = { c, R }; sprites.set(key, s); return s;
}
// century contours: per group a 64 x 64 count, lightly smoothed; the line encloses about 70% of the group's pieces
const contours = (() => {
  const g = 72, mg = 4, inner = g - 2 * mg, out = [], w = [1, 4, 6, 4, 1];
  const cell = v => Math.min(g - 1, Math.floor(mg + v * inner));
  for (let k = 0; k < GROUP_NAMES.length; k++) {
    const d = new Float32Array(g * g); let n = 0;
    for (let i = 0; i < N; i++) if (GROUP(P.year[i]) === k) { d[cell(1 - P.y[i]) * g + cell(P.x[i])]++; n++; }
    if (!n) continue;
    const tmp = new Float32Array(g * g), s = new Float32Array(g * g);
    for (let r = 0; r < g; r++) for (let c = 0; c < g; c++) { let a = 0; for (let j = -2; j <= 2; j++) { const cc = c + j; if (cc >= 0 && cc < g) a += d[r * g + cc] * w[j + 2]; } tmp[r * g + c] = a / 16; }
    for (let r = 0; r < g; r++) for (let c = 0; c < g; c++) { let a = 0; for (let j = -2; j <= 2; j++) { const rr = r + j; if (rr >= 0 && rr < g) a += tmp[rr * g + c] * w[j + 2]; } s[r * g + c] = a / 16; }
    const vals = Array.from(s).sort((a, b) => b - a), tot = vals.reduce((a, b) => a + b, 0);
    let acc = 0, level = 0; for (const v of vals) { acc += v; level = v; if (acc >= tot * 0.7) break; }
    const segs = [], val = (r, c) => s[r * g + c], lerp = (a, b) => (level - a) / ((b - a) || 1e-9);
    for (let r = 0; r < g - 1; r++) for (let c = 0; c < g - 1; c++) {  // marching squares, map coordinates (x right, y down)
      const a = val(r, c), b = val(r, c + 1), cc = val(r + 1, c + 1), dd = val(r + 1, c);
      const idx = (a > level) | ((b > level) << 1) | ((cc > level) << 2) | ((dd > level) << 3);
      if (idx === 0 || idx === 15) continue;
      const top = [(c + lerp(a, b)) / g, r / g], right = [(c + 1) / g, (r + lerp(b, cc)) / g], bot = [(c + lerp(dd, cc)) / g, (r + 1) / g], left = [c / g, (r + lerp(a, dd)) / g];
      const L = { 1: [left, top], 2: [top, right], 3: [left, right], 4: [right, bot], 5: [left, top, right, bot], 6: [top, bot], 7: [left, bot], 8: [left, bot], 9: [top, bot], 10: [left, bot, top, right], 11: [right, bot], 12: [left, right], 13: [top, right], 14: [left, top] }[idx];
      const un = v => ((v + 0.5 / g) * g - mg) / inner;  // back to map coordinates
      for (let j = 0; j < L.length; j += 2) segs.push([un(L[j][0]), un(L[j][1]), un(L[j + 1][0]), un(L[j + 1][1])]);
    }
    out.push({ k, n, segs });
  }
  return out;
})();
function draw() {
  const g = cv.getContext('2d'), { W, H, dpr, k } = view;
  g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
  const ink = cssv('--sky-star') || '#f3ead8', labs = [], segPts = [];
  g.lineWidth = 1.15; g.lineJoin = 'round'; g.lineCap = 'round';
  for (const c of contours) {
    g.strokeStyle = ink; g.globalAlpha = 0.92; g.setLineDash(GROUP_DASH[c.k] || []); g.beginPath();
    let top = null; const cp = [];
    for (const s of c.segs) {
      const x0 = (s[0] * fit.sx + fit.x0) * k + view.tx, y0 = (s[1] * fit.sy + fit.y0) * k + view.ty;
      const x1 = (s[2] * fit.sx + fit.x0) * k + view.tx, y1 = (s[3] * fit.sy + fit.y0) * k + view.ty;
      g.moveTo(x0, y0); g.lineTo(x1, y1); segPts.push([x0, y0], [(x0 + x1) / 2, (y0 + y1) / 2]); cp.push([x0, y0]);
      if (!top || y0 < top[1]) top = [x0, y0];
    }
    g.stroke();
    if (top) labs.push({ k: c.k, x: top[0], y: top[1], pts: cp });
  }
  g.setLineDash([]); g.globalAlpha = 1;
  labs.sort((a, b) => a.y - b.y);
  view.centLabs = labs; view.segPts = segPts;  // labels drawn in the overlay after the lean-in notes; the outline points steer the notes
  g.textAlign = 'start'; g.textBaseline = 'alphabetic'; g.lineWidth = 1;
  const star = cssv('--sky-star') || '#f3ead8', r = clamp(1.05 * Math.sqrt(k), 1, 4.2);
  const sp = [sprite(star, r * 0.9, 0.1), sprite(star, r, 0.42), sprite(star, r * 1.08, 0.95)];
  const groups = [[], [], []];
  for (let i = 0; i < N; i++) {
    const x = SX(i), y = SY(i); if (x < -6 || y < -6 || x > W + 6 || y > H + 6) continue;
    groups[pass[i] ? (PLAY(i) ? 2 : 1) : 0].push(i);
  }
  sp.forEach((s, j) => { const R = s.R / dpr; for (const i of groups[j]) g.drawImage(s.c, SX(i) - R, SY(i) - R, 2 * R, 2 * R); });
  drawOverlay();
}
function nearest(mx, my) {
  const dx = nx(mx), dy = ny(my), rr = 10 / (Math.min(fit.sx, fit.sy) * view.k);
  const c0 = Math.floor((dx - rr) * G), c1 = Math.floor((dx + rr) * G), r0 = Math.floor((dy - rr) * G), r1 = Math.floor((dy + rr) * G);
  let best = -1, bd = 12 * 12;
  for (let a = Math.max(0, c0); a <= Math.min(G - 1, c1); a++) for (let b = Math.max(0, r0); b <= Math.min(G - 1, r1); b++)
    for (const i of grid[a * G + b]) { if (!pass[i]) continue; const d = (SX(i) - mx) ** 2 + (SY(i) - my) ** 2; if (d < bd) { bd = d; best = i; } }
  return best;
}
// lean in: at most four sampling marks on real clusters, each a ring on one star and a note on a patch of night
const LEAN = (() => {
  const tagI = t => tagName.indexOf(t), compI = re => (P.composers || []).findIndex(c => re.test(c)), srcI = s => (P.sources || []).indexOf(s);
  const defs = [
    { sel: i => P.tags[i].includes(tagI('chorale')), by: compI(/^Bach, Johann Sebastian/), say: (n, b, k) => [b ? T('atlas.lean.chorales_by', { n: fmt(n), b: fmt(b) }) : T('atlas.lean.chorales', { n: fmt(n) }), T('atlas.lean.chorales_knot', { k: fmt(k) })] },
    { sel: i => P.source[i] === srcI('TassoInMusicProject/tasso-scores'), say: (n, b, k) => [T('atlas.lean.tasso', { n: fmt(n) }), T('atlas.lean.tasso_here', { k: fmt(k) })] },
    { sel: i => P.source[i] === srcI('music21-corpus/ryansMammoth'), say: (n, b, k) => [T('atlas.lean.ryan', { n: fmt(n) }), T('atlas.lean.ryan_here', { k: fmt(k) })] },
    { sel: i => P.tags[i].includes(tagI('rag')), by: compI(/^Joplin/), say: (n, b, k) => [b ? T('atlas.lean.rags_by', { n: fmt(n), b: fmt(b) }) : T('atlas.lean.rags', { n: fmt(n) }), T('atlas.lean.rags_here', { k: fmt(k) })] },
  ];
  const out = [];
  for (const d of defs) {
    const mem = []; for (let i = 0; i < N; i++) if (d.sel(i)) mem.push(i);
    if (mem.length < 8) continue;
    const g = 40, cnt = new Map();
    for (const i of mem) { const key = Math.floor(P.x[i] * g) * g + Math.floor(P.y[i] * g); cnt.set(key, (cnt.get(key) || 0) + 1); }
    const best = [...cnt.entries()].sort((a, b) => b[1] - a[1])[0][0], bx = (Math.floor(best / g) + 0.5) / g, by = (best % g + 0.5) / g;
    const near = mem.filter(i => Math.hypot(P.x[i] - bx, P.y[i] - by) < 0.045);
    const cx = near.reduce((a, i) => a + P.x[i], 0) / near.length, cy = near.reduce((a, i) => a + P.y[i], 0) / near.length;
    const star = near.reduce((b, i) => Math.hypot(P.x[i] - cx, P.y[i] - cy) < Math.hypot(P.x[b] - cx, P.y[b] - cy) ? i : b, near[0]);
    const nb = d.by != null && d.by >= 0 ? mem.filter(i => P.composer[i] === d.by).length : 0;
    out.push({ star, lines: d.say(mem.length, nb, near.length) });
  }
  return out;
})();
const zones = () => [...document.querySelectorAll('.atlas-head, .survey, .key, .bar, .drawer:not([hidden]) .sheet, .listview:not([hidden])')].map(e => e.getBoundingClientRect());
const leanNote = (L, style) => h('p', { class: 'lean mono', style }, h('b', null, L.lines[0]), L.lines[1]);
// a note's own size, set as the page sets it (the Spanish notes are wider than the English; design's gate on d9b2a59:
// a leader drawn to a fixed 280 px box ended 78 px short of a narrower note, and a wider one could cover what it missed)
function leanSize(L) { const p = leanNote(L, 'left:0;top:0;visibility:hidden'); leanBox.append(p); const r = p.getBoundingClientRect(); p.remove(); return { w: Math.ceil(r.width), h: Math.ceil(r.height) }; }
function drawOverlay() {
  const { W, H } = view; ov.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const kids = [], notes = [], phone = W < 760;
  const sr = sky.getBoundingClientRect(), Z = zones().map(r => ({ l: r.left - sr.left - 32, t: r.top - sr.top - 32, r: r.right - sr.left + 32, b: r.bottom - sr.top + 32 }));
  const hit = b => Z.some(z => !(b.r < z.l || b.l > z.r || b.b < z.t || b.t > z.b));
  if (S.view === 'map' && !phone) {
    // each note beside its star if there is night there; else in the empty band of the left column, under the header
    const hd = sky.querySelector('.atlas-head').getBoundingClientRect(), padL = hd.left - sr.left, slots = [];
    for (let k = 0; k < 4; k++) slots.push({ bx: padL, by: hd.bottom - sr.top + 48 + k * 64, slot: true });
    // the placements are kept while the view and the panels stay put (the overlay redraws on every hover)
    const key = [view.k.toFixed(4), Math.round(view.tx), Math.round(view.ty), W, H, ...Z.map(z => `${Math.round(z.l)},${Math.round(z.t)},${Math.round(z.r)},${Math.round(z.b)}`)].join('|');
    if (!view.leanCache || view.leanCache.key !== key) view.leanCache = { key, picks: new Map() };
    for (const [li, L] of LEAN.slice(0, 4).entries()) {
      const x = SX(L.star), y = SY(L.star); if (x < 0 || y < 0 || x > W || y > H) continue;
      if (hit({ l: x - 10, t: y - 10, r: x + 10, b: y + 10 })) continue;
      // in clear space on a leader line (spec 3.12): every candidate spot around the cluster is scored by the stars and
      // the century outlines it would cover, and by its distance; a spot over a panel is never taken, nor one too busy.
      // The patch kept clear is the note's own size (measured), at least the 280 x 40 the spots were laid out for
      const pts = view.segPts || [];
      const busy = b => { let n = 0; for (let i = 0; i < N; i += 2) { const sx = SX(i), sy = SY(i); if (sx >= b.l && sx <= b.r && sy >= b.t && sy <= b.b) n += 2; }
        let m = 0; for (const q of pts) if (q[0] >= b.l - 4 && q[0] <= b.r + 4 && q[1] >= b.t - 4 && q[1] <= b.b + 4) m++; return n + m * 30; };
      let c = null;
      if (view.leanCache.picks.has(li)) c = view.leanCache.picks.get(li); else {
        // the best spot for a w x hb patch, if one is clear enough (else the note is left out rather than set over the stars)
        const pick = (cands, w, hb) => { let q0 = null, best = Infinity; for (const q of cands) {
          if (q.bx + 7 < padL || q.bx + w > W - 4 || q.by < 70 || q.by + hb > H - 4) continue;  // a note's text never in the page's left margin (its box pads it 7 px; ES 1280's Bach note's text sat at x 13)
          const bx = { l: q.bx, t: q.by, r: q.bx + w, b: q.by + hb }; if (hit(bx)) continue;
          const sc = busy(bx) + q.d * 0.08; if (sc < best) { best = sc; q0 = q; }
        } return best <= 60 ? q0 : null; };
        const near = w => { const out = [];
          for (const dx of [44, 90, 150, 220]) for (const side of [1, -1]) for (const dy of [-80, -20, 34, -140, 96])
            out.push({ bx: side > 0 ? x + dx : x - dx - w, by: y + dy, d: Math.hypot(dx, dy) });
          for (const sl of slots) { const d = Math.hypot(sl.bx + w / 2 - x, sl.by + 20 - y); if (d < 300) out.push({ ...sl, d }); }
          return out; };
        const sz = leanSize(L), w = Math.max(280, sz.w), hb = Math.max(40, sz.h);
        c = pick(near(w), w, hb);
        // which notes show is decided on the 280 x 40 spot, as before; a note longer than that (the Spanish ones, and some
        // English) that finds no room at its own size beside the cluster goes further out on a longer leader
        if (!c && (w > 280 || hb > 40) && pick(near(280), 280, 40)) {
          const far = [];
          for (const dx of [-w / 2, 0, 44, 150, 300, 420]) for (const side of [1, -1]) for (const dy of [-hb - 160, -hb - 100, -hb - 40, -hb / 2, 34, 96, 160, 240])
            far.push({ bx: dx < 0 ? x + dx : side > 0 ? x + dx : x - dx - w, by: y + dy, d: Math.hypot(Math.max(dx, 0), dy) });
          c = pick(far, w, hb);
        }
        if (c) c = { ...c, nw: sz.w, nh: sz.h };
      }
      view.leanCache.picks.set(li, c);
      if (!c) continue;
      // kept clear of later notes and labels: the note's own box and 4 px, at least the 280 x 40 spot and 8 px (as before)
      Z.push({ l: c.bx - 8, t: c.by - 8, r: Math.max(c.bx + 288, c.bx + c.nw + 4), b: Math.max(c.by + 48, c.by + c.nh + 4) });
      // the leader runs from the ring to the note's own edge: its near side at the spots' mid-height, or, for a note set
      // straight above or below the star, its near top or bottom
      const over = c.bx <= x && c.bx + c.nw >= x, below = c.by > y;
      const [x0, y0, x1, y1] = over ? [x, y + (below ? 11 : -11), x, below ? c.by : c.by + c.nh]
        : c.bx > x ? [x + 11, y, c.bx, c.by + Math.min(20, c.nh / 2)] : [x - 11, y, c.bx + c.nw, c.by + Math.min(20, c.nh / 2)];
      kids.push(sv('circle', { class: 'lean-ring', cx: x, cy: y, r: 9 }), sv('path', { class: 'lean-leader', d: `M${x0} ${y0} L${x1} ${y1}` }));
      notes.push(leanNote(L, `left:${c.bx}px;top:${c.by}px;${c.bx + c.nw < x && !c.slot ? 'text-align:right;' : ''}`));
    }
  }
  if (view.hover >= 0) kids.push(sv('circle', { class: 'hover-ring', cx: SX(view.hover), cy: SY(view.hover), r: 6 }));
  if (view.focus >= 0) {  // the open piece: a ring with four ticks, as the spec's sampling mark
    const x = SX(view.focus), y = SY(view.focus);
    kids.push(sv('circle', { class: 'open-ring', cx: x, cy: y, r: 8 }));
    for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]]) kids.push(sv('path', { class: 'open-tick', d: `M${x + dx * 11} ${y + dy * 11}L${x + dx * 17} ${y + dy * 17}` }));
  }
  // each century outline's label, on its own line at the outline's top: beside it where a note, a panel or another label is there
  if (S.view === 'map') {
    const placed = [], mg = document.createElement('canvas').getContext('2d'); mg.font = `15px ${cssv('--font-display') || 'serif'}`;
    for (const L of view.centLabs || []) {
      // the label's own width (a name in any language), never under the 46 px it had
      const w = Math.max(46, Math.ceil(mg.measureText(GROUP_NAMES[L.k]).width) + 6), hh = 18;
      const spots = [[L.x, L.y - 6], [L.x + 40, L.y - 6], [L.x - 40, L.y - 6], [L.x, L.y + 22], [L.x + 60, L.y + 14], [L.x - 60, L.y + 14]];
      // else the highest free place on the outline itself (a label is the map's key, so it is never left out for want of
      // room at the top: design's gate on 6315f84, the Spanish map's top-right cluster ran into the bar's 32 px at 1024
      // and 1920 x 900 and lost its "1800" and "1900")
      const along = (L.pts || []).slice().sort((a, b) => a[1] - b[1]), st = Math.max(1, Math.floor(along.length / 48));
      for (let j = 0; j < along.length; j += st) spots.push([along[j][0], along[j][1] - 6], [along[j][0], along[j][1] + 22]);
      const sp = spots.find(([x, y]) => { const b = { l: x - w / 2, t: y - hh, r: x + w / 2, b: y }; return x > 30 && x < W - 30 && y > 30 && y < H - 8 && !hit(b) && !placed.some(q => !(b.r < q.l || b.l > q.r || b.b < q.t || b.t > q.b)); });
      if (!sp) continue;
      placed.push({ l: sp[0] - w / 2 - 6, t: sp[1] - hh - 4, r: sp[0] + w / 2 + 6, b: sp[1] + 4 });
      const t = sv('text', { class: 'cent-lab', x: sp[0], y: sp[1], 'text-anchor': 'middle' }); t.textContent = GROUP_NAMES[L.k]; kids.push(t);
    }
  }
  ov.replaceChildren(...kids); leanBox.replaceChildren(...notes);
}
function resize() {
  const r = cv.getBoundingClientRect(); view.dpr = window.devicePixelRatio || 1; view.W = r.width; view.H = r.height;
  cv.width = Math.round(view.W * view.dpr); cv.height = Math.round(view.H * view.dpr); sprites = new Map(); layoutFit(); draw();
}
function zoomBy(f, cx = view.W / 2, cy = view.H / 2) { const nk = clamp(view.k * f, 0.8, 40); view.tx = cx - (cx - view.tx) * nk / view.k; view.ty = cy - (cy - view.ty) * nk / view.k; view.k = nk; draw(); }
function focusStar(i) { view.focus = i; const nk = Math.max(view.k, 3); view.k = nk; view.tx = view.W * 0.4 - (P.x[i] * fit.sx + fit.x0) * nk; view.ty = view.H * 0.45 - ((1 - P.y[i]) * fit.sy + fit.y0) * nk; draw(); }
// pointer: drag to pan, wheel or pinch to zoom, hover to see (and, after a first click, hear), click to open and play
let drag = null, moved = false, hoverTimer = 0, hoverSound = -1; const touches = new Map();
cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); touches.set(e.pointerId, [e.offsetX, e.offsetY]); drag = { x: e.offsetX, y: e.offsetY, tx: view.tx, ty: view.ty, d: null }; moved = false; audio(); });
cv.addEventListener('pointermove', e => {
  if (touches.has(e.pointerId)) touches.set(e.pointerId, [e.offsetX, e.offsetY]);
  if (drag && touches.size === 2) {
    const [a, b] = [...touches.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), cx = (a[0] + b[0]) / 2, cy = (a[1] + b[1]) / 2;
    if (!drag.d) drag.d = { d, k: view.k, tx: view.tx, ty: view.ty, cx, cy };
    const nk = clamp(drag.d.k * d / drag.d.d, 0.8, 40); view.tx = cx - (drag.d.cx - drag.d.tx) * nk / drag.d.k; view.ty = cy - (drag.d.cy - drag.d.ty) * nk / drag.d.k; view.k = nk; moved = true; draw(); return;
  }
  if (drag) { const ddx = e.offsetX - drag.x, ddy = e.offsetY - drag.y; if (Math.abs(ddx) + Math.abs(ddy) > 3) moved = true; if (moved) { view.tx = drag.tx + ddx; view.ty = drag.ty + ddy; tip.hidden = true; draw(); return; } }
  const i = nearest(e.offsetX, e.offsetY);
  if (i !== view.hover) {
    view.hover = i; drawOverlay(); clearTimeout(hoverTimer);
    if (hoverSound >= 0 && openIdx < 0) { stopSound(); hoverSound = -1; }
    if (i >= 0 && e.pointerType === 'mouse' && ctx && ctx.state === 'running' && PLAY(i) && openIdx < 0)
      hoverTimer = setTimeout(() => incipitOf(i).then(n => { if (n && view.hover === i && openIdx < 0) { hoverSound = i; startSound(n, { until: 4000, gain: 0.22 }); } }), 160);
  }
  showTip(i, e.clientX, e.clientY); cv.style.cursor = i >= 0 ? 'pointer' : 'grab';
});
const up = e => { touches.delete(e.pointerId); if (drag && !moved && touches.size === 0) { const i = nearest(e.offsetX, e.offsetY); if (i >= 0) openPiece(i, { play: true }); } if (touches.size === 0) drag = null; };
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
cv.addEventListener('pointerleave', () => { view.hover = -1; tip.hidden = true; clearTimeout(hoverTimer); if (hoverSound >= 0 && openIdx < 0) { stopSound(); hoverSound = -1; } drawOverlay(); });
cv.addEventListener('wheel', e => { e.preventDefault(); zoomBy(Math.exp(-e.deltaY * 0.0015), e.offsetX, e.offsetY); }, { passive: false });
function showTip(i, x, y) {
  if (i < 0) { tip.hidden = true; return; }
  const snd = PLAY(i) ? `● ${ctx && ctx.state === 'running' ? T('atlas.tip.heard') : T('atlas.tip.heard_first_click')}` : `○ ${T('atlas.tip.no_play', { why: noPlayWhy(i) })}`;
  tip.innerHTML = `<b>${esc(P.title[i])}</b>${esc(P.composers[P.composer[i]])} · ${P.year[i] ?? '—'}<br>${esc(P.sources[P.source[i]])} · ${esc(P.regions[P.region[i]])}<br>${snd}${SA(i) ? `<br>${esc(saText(i))}` : ''}`;
  tip.hidden = false;
  const r = tip.getBoundingClientRect();
  tip.style.left = `${clamp(x + 14, 8, innerWidth - r.width - 8)}px`; tip.style.top = `${y + 16 + r.height > innerHeight ? y - r.height - 12 : y + 16}px`;
}

// ---------- chrome, header, key
const markSvg = '<svg class="mark" viewBox="0 0 28 20" aria-hidden="true"><path d="M0 4h28M0 8h28M0 12h28M0 16h28"/><path class="db" d="M20 1v18M23 1v18"/></svg>';
// the bar: [mark] [doors] [EN · ES] [sound]; under 520 px [mark] [Menu] ... [the other code] [sound], the doors in the
// Menu's sheet (web/langbar.js, design's picker spec 2026-11-28), every target 44 px
const brandEl = h('a', { class: 'brand', href: '../index.html', html: `${markSvg}<span>musictheory</span>` });
const doorsNav = h('nav', { class: 'doors-nav', 'aria-label': T('atlas.bar.doors_aria') }, h('a', { href: '../listen/index.html' }, T('atlas.bar.listen')), h('a', { href: 'index.html', 'aria-current': 'page' }, T('atlas.bar.explore')), h('a', { href: '../experiment/index.html' }, T('atlas.bar.experiment')));
// the theme switch, the bar's last control (design's kit, web/theme/; spec 2026-11-30), from <template id="mt-theme-btn">
const themeEl = (tp => { if (!tp) return null; const b = tp.content.firstElementChild.cloneNode(true); b.setAttribute('aria-pressed', String(document.documentElement.dataset.theme === 'dark')); return b; })(document.getElementById('mt-theme-btn'));
const sndEl = SND.control({ narrow: '(max-width:519px)' });
const bar = h('header', { class: 'bar' }, brandEl,
  h('p', { class: 'question' }, T('atlas.bar.question', { n: fmt(N) })),
  h('div', { class: 'bar-r' }, doorsNav, sndEl, themeEl));
if (window.MTLang) MTLang.bar({ brand: brandEl, doors: doorsNav, sound: sndEl, narrow: '(max-width:519px)' });
queueMicrotask(() => { if (window.MTTheme) MTTheme.sync(); });  // once the bar is in the page
const head = h('div', { class: 'atlas-head' },
  h('nav', { class: 'subnav mono', 'aria-label': T('atlas.subnav.aria') }, h('a', { href: '#map' }, T('atlas.subnav.map')), h('a', { href: '#timeline' }, T('atlas.subnav.timeline')), h('a', { href: '#ingredients' }, T('atlas.subnav.ingredients')), h('a', { href: '#about' }, T('atlas.subnav.about'))),
  h('h1', null, T('atlas.head.title')),
  h('p', { class: 'lede' }, T('atlas.head.lede')),
  h('p', { class: 'count mono', html: T('atlas.head.count', { n: fmt(N), heard: fmt(nPlay) }) }),
  h('p', { class: 'exline', html: T('atlas.head.exline') }));
const key = h('div', { class: 'key mono' },
  h('ul', null, ...GROUP_NAMES.map((n, k) => h('li', { class: `n${k + 1}` }, h('i'), n))),
  h('span', null, T('atlas.key.note')));
sky.append(bar, head);
// the bar's centred line ("15,044 pieces, all on or before 31 December 1909") between the brand and the doors: centred on
// the page while it clears both by 32 px, else centred in the room between them, else not shown (design's gate on
// 6315f84: at 1024 and 1280 it ran under "Listen Explore", "Escuchar Explorar"; the count is in the header below)
const qEl = bar.querySelector('.question'), barR = bar.querySelector('.bar-r');
function fitQuestion() {
  qEl.classList.remove('q-off'); qEl.style.left = '';
  if (!qEl.getClientRects().length) return;  // not shown under 760 px
  const b = bar.getBoundingClientRect(), a = brandEl.getBoundingClientRect(), z = barR.getBoundingClientRect(), q = qEl.getBoundingClientRect(), gap = 32;
  if (q.left >= a.right + gap && q.right <= z.left - gap) return;
  if (q.width <= z.left - a.right - 2 * gap) { qEl.style.left = `${(a.right + z.left) / 2 - b.left}px`; return; }
  qEl.classList.add('q-off');
}
{ const ro = new ResizeObserver(fitQuestion); ro.observe(bar); ro.observe(barR); }
if (document.fonts) document.fonts.ready.then(fitQuestion);

// ---------- the survey line: search, the year ruler with brass handles, the facets, the views
const qIn = h('input', { type: 'search', placeholder: T('atlas.search.placeholder'), 'aria-label': T('atlas.search.aria') });
const results = h('p', { class: 'results', 'aria-live': 'polite' });
const yIn0 = h('input', { type: 'number', inputmode: 'numeric', min: YMIN, max: 1909, 'aria-label': T('atlas.range.from_aria') });
const yIn1 = h('input', { type: 'number', inputmode: 'numeric', min: YMIN, max: 1909, 'aria-label': T('atlas.range.to_aria') });
const what = h('span', { class: 'what' });
const rangeBox = h('div', { class: 'range' }, h('span', { class: 'yl' }, T('atlas.range.years')), yIn0, h('span', { 'aria-hidden': 'true' }, '–'), yIn1);
const moreNote = h('p', { class: 'more-note' });
const rulerSvg = sv('svg', { 'aria-hidden': 'true', preserveAspectRatio: 'none' });
const labels = h('div', { class: 'labels mono', 'aria-hidden': 'true' });
const ruler = h('div', { class: 'ruler' }, rulerSvg, labels);
const perYear = new Map(); for (let i = 0; i < N; i++) { const y = P.year[i]; if (y == null) continue; const yy = Math.max(R0, y); perYear.set(yy, (perYear.get(yy) || 0) + 1); }
const yMax = Math.max(...perYear.values());
const XR = (y, W) => (clamp(y, R0, R1) - R0) / (R1 - R0) * W;
function drawRuler() {
  const W = ruler.clientWidth || 800, Hh = rulerSvg.clientHeight || 60, base = Hh - 6, hm = base - 8;
  rulerSvg.setAttribute('viewBox', `0 0 ${W} ${Hh}`);
  const lo = Math.max(R0, S.y0), hi = S.y1 + 1, kids = [];
  kids.push(sv('rect', { class: 'light', x: XR(lo, W), y: 0, width: Math.max(1, XR(hi, W) - XR(lo, W)), height: base }));
  const g = sv('g', { class: 'bars' }), bw = Math.max(1, W / (R1 - R0) - 0.6);
  for (const [y, n] of perYear) { const hgt = Math.max(1, Math.sqrt(n / yMax) * hm); g.append(sv('rect', { class: (y >= lo && y < hi) || (y === R0 && S.y0 < R0) ? 'in' : null, x: XR(y, W), y: base - hgt, width: bw, height: hgt })); }
  kids.push(g, sv('path', { class: 'base', d: `M0 ${base + 0.5}H${W}` }));
  for (let y = R0; y <= 1900; y += 10) kids.push(sv('path', { class: 'tk' + (y % 50 === 0 ? ' big' : ''), d: `M${XR(y, W)} ${base}V${base + (y % 50 === 0 ? 6 : 3)}` }));
  for (const [y, which] of [[lo, 0], [hi, 1]]) {
    const x = XR(y, W);
    kids.push(sv('path', { class: 'h-rule', d: `M${x} 0V${base}` }), sv('rect', { class: 'h-tab', x: x - 3.5, y: base - 4, width: 7, height: 12, rx: 1 }),
      sv('rect', { class: 'h-hit', 'data-h': which, x: x - 10, y: 0, width: 20, height: Hh }));
  }
  rulerSvg.replaceChildren(...kids);
  labels.replaceChildren(...[1500, 1550, 1600, 1650, 1700, 1750, 1800, 1850].filter(y => W > 520 || y % 100 === 0).map(y => h('span', { style: `left:${XR(y, W) / W * 100}%` }, y)), h('span', { class: 'end', style: 'left:100%' }, '1909'));
  yIn0.value = S.y0 <= YMIN ? YMIN : S.y0; yIn1.value = S.y1;
  const span = S.y1 - S.y0 + 1, dec = span === 10 && S.y0 % 10 === 0;
  const lab = (S.y0 <= YMIN && S.y1 >= 1909) ? T('atlas.range.all') : dec ? T('atlas.range.decade', { decade: S.y0 }) : span === 1 ? String(S.y0) : S.y0 <= YMIN ? T('atlas.range.up_to', { to: S.y1 }) : T('atlas.range.span', { from: S.y0, to: S.y1 });
  what.innerHTML = T('atlas.range.summary', { range: lab, n: fmt(S.nAll), heard: fmt(S.nAllPlay) });
}
let rdrag = null;
ruler.addEventListener('pointerdown', e => {
  if (e.target.closest('input')) return;
  const r = ruler.getBoundingClientRect(), W = r.width, x = e.clientX - r.left;
  const d0 = Math.abs(x - XR(Math.max(R0, S.y0), W)), d1 = Math.abs(x - XR(S.y1 + 1, W));
  rdrag = { which: e.target.dataset && e.target.dataset.h != null ? +e.target.dataset.h : (d0 <= d1 ? 0 : 1) };
  ruler.setPointerCapture(e.pointerId); moveHandle(Math.round(R0 + x / W * (R1 - R0)));
});
ruler.addEventListener('pointermove', e => { if (!rdrag) return; const r = ruler.getBoundingClientRect(); moveHandle(Math.round(R0 + (e.clientX - r.left) / r.width * (R1 - R0))); });
ruler.addEventListener('pointerup', () => { rdrag = null; });
function moveHandle(yr) {
  if (rdrag.which === 0) S.y0 = yr <= R0 ? YMIN : clamp(yr, R0, S.y1);
  else S.y1 = clamp(yr - 1, Math.max(R0, S.y0), 1909);
  redraw();
}
const onYear = () => { const a = +yIn0.value, b = +yIn1.value; S.y0 = a && a > YMIN ? clamp(a, YMIN, 1909) : YMIN; S.y1 = clamp(b || 1909, Math.max(S.y0, YMIN), 1909); redraw(); };
let yt = 0; const onYearSoon = () => { clearTimeout(yt); yt = setTimeout(onYear, 450); };
yIn0.addEventListener('change', onYear); yIn1.addEventListener('change', onYear);
yIn0.addEventListener('input', onYearSoon); yIn1.addEventListener('input', onYearSoon);
let qt = 0;
qIn.addEventListener('input', () => { clearTimeout(qt); qt = setTimeout(() => { const yr = readQuery(qIn.value); if (yr) { S.y0 = yr.y0; S.y1 = yr.y1; S.q = ''; } else S.q = qIn.value; redraw(); }, 160); });
// facets: Repertoire, Region, Source (popovers of values with counts), and "Can be heard" (on by default)
const pops = {};
let survey = null;
function facetButton(dim, label) {
  const btn = h('button', { class: 'facet', type: 'button', 'aria-haspopup': 'true', 'aria-expanded': 'false' });
  const idx = dim === 'tag' ? repTags.slice().sort((a, b) => catCounts.tag[b] - catCounts.tag[a]) : catNames[dim].map((_, i) => i).sort((a, b) => catCounts[dim][b] - catCounts[dim][a]);
  const pop = h('div', { class: 'pop', hidden: true, role: 'group', 'aria-label': label });
  const fill = () => pop.replaceChildren(h('div', { class: 'pop-h mono' }, h('span', null, label), h('button', { type: 'button', class: 'linkish', style: 'width:auto', onclick: () => { S.sets[dim] = null; redraw(); } }, T('atlas.facet.all_button'))),
    ...idx.map(i => h('button', { type: 'button', 'aria-pressed': String(!!(S.sets[dim] && S.sets[dim].has(i))), onclick: () => { const s = S.sets[dim] || new Set(); if (s.has(i)) s.delete(i); else s.add(i); S.sets[dim] = s.size ? s : null; redraw(); } },
      h('span', null, dim === 'tag' ? TAGLAB(catNames[dim][i]) : catNames[dim][i]), h('small', null, fmt(catCounts[dim][i])))));
  btn.addEventListener('click', ev => {
    ev.stopPropagation(); const open = pop.hidden;
    for (const p of Object.values(pops)) { p.pop.hidden = true; p.btn.setAttribute('aria-expanded', 'false'); }
    if (open) { fill(); pop.hidden = false; btn.setAttribute('aria-expanded', 'true'); const r = btn.getBoundingClientRect(), sr = survey.getBoundingClientRect(); pop.style.left = `${r.left - sr.left}px`; pop.style.bottom = `${sr.bottom - r.top + 6}px`; }  // above its button
  });
  pops[dim] = { btn, pop, fill };
  return btn;
}
const facetTag = facetButton('tag', T('atlas.facet.repertoire')), facetRegion = facetButton('region', T('atlas.facet.region')), facetSource = facetButton('source', T('atlas.facet.source'));
document.addEventListener('click', e => { if (!e.target.closest('.pop')) for (const p of Object.values(pops)) { p.pop.hidden = true; p.btn.setAttribute('aria-expanded', 'false'); } if (!e.target.closest('.survey') && !morePanel.hidden) setMore(false); });
const heardBtn = h('button', { class: 'facet', type: 'button', 'aria-pressed': 'true', onclick: () => { S.heard = !S.heard; redraw(); } });
const viewMap = h('button', { class: 'linkish', type: 'button', 'aria-pressed': 'true', onclick: () => setView('map') }, T('atlas.view.map'));
const viewList = h('button', { class: 'linkish', type: 'button', 'aria-pressed': 'false', onclick: () => setView('list') }, T('atlas.view.list'));
const zoomWords = h('span', null, h('button', { class: 'linkish', type: 'button', onclick: () => zoomBy(1.5) }, T('atlas.zoom.in')), h('button', { class: 'linkish', type: 'button', onclick: () => zoomBy(1 / 1.5) }, T('atlas.zoom.out')),
  h('button', { class: 'linkish', type: 'button', onclick: () => { view.k = 1; view.tx = 0; view.ty = 0; draw(); } }, T('atlas.zoom.reset')));
// the dock (spec 3.9 item 4): one row (search, years, "Can be heard", the count, Map or List); repertoire, region,
// source and the year ruler behind "More filters", a panel that opens above the row; one dock in both views
const moreBtn = h('button', { class: 'facet more-btn', type: 'button', 'aria-expanded': 'false', onclick: ev => { ev.stopPropagation(); setMore(morePanel.hidden); } });
const morePanel = h('div', { class: 'more', hidden: true, role: 'group', 'aria-label': T('atlas.more.aria') },
  h('div', { class: 'more-h' }, what, h('button', { type: 'button', class: 'linkish', onclick: () => setMore(false) }, T('atlas.more.close'))), ruler,
  h('div', { class: 'facet-words' }, facetTag, facetRegion, facetSource), moreNote);
function setMore(on) { morePanel.hidden = !on; moreBtn.setAttribute('aria-expanded', String(on)); if (on) drawRuler(); else for (const q of Object.values(pops)) { q.pop.hidden = true; q.btn.setAttribute('aria-expanded', 'false'); } }
survey = h('div', { class: 'survey' }, morePanel,
  h('div', { class: 'dock' }, h('label', { class: 'search' }, qIn), rangeBox, heardBtn, moreBtn, results,
    h('div', { class: 'zoom' }, h('span', null, viewMap, viewList), zoomWords)),
  ...Object.values(pops).map(p => p.pop));
sky.append(survey);
{ const dockEl = survey.querySelector('.dock');  // the list ends above the dock row, however many rows it wraps to (B1)
  new ResizeObserver(() => sky.style.setProperty('--dock-h', `${Math.ceil(dockEl.getBoundingClientRect().height)}px`)).observe(dockEl); }
function renderFacets() {
  const label = (dim, word, all) => { const s = S.sets[dim]; pops[dim].btn.classList.toggle('set', !!s); pops[dim].btn.replaceChildren(word, ' ', h('span', { class: 'v' }, s ? (s.size === 1 ? (dim === 'tag' ? TAGLAB(catNames[dim][[...s][0]]) : catNames[dim][[...s][0]]) : T('atlas.facet.chosen', { n: s.size })) : all)); if (!pops[dim].pop.hidden) pops[dim].fill(); };
  label('tag', T('atlas.facet.repertoire'), T('atlas.facet.all_tags', { n: repTags.length })); label('region', T('atlas.facet.region'), T('atlas.facet.all', { n: catNames.region.length })); label('source', T('atlas.facet.source'), T('atlas.facet.all', { n: catNames.source.length }));
  heardBtn.setAttribute('aria-pressed', String(S.heard));
  heardBtn.replaceChildren(h('span', { class: 'dot', 'aria-hidden': 'true' }, S.heard ? '●' : '○'), T('atlas.heard.button'), ' ', h('span', { class: 'v' }, S.heard ? T('atlas.heard.on') : T('atlas.heard.off')));
  const more = S.heard ? S.nAll - S.nPass : 0;
  results.textContent = T('atlas.filter.results', { n: fmt(S.nPass), total: fmt(N) });
  moreNote.textContent = more ? (S.nNoEngr ? T('atlas.filter.more_note_engr', { more: fmt(more), n: fmt(S.nNoEngr) }) : T('atlas.filter.more_note', { more: fmt(more) })) : '';
  const nSet = ['tag', 'region', 'source'].filter(d => S.sets[d]).length + ((S.y0 > YMIN || S.y1 < 1909) ? 1 : 0);
  moreBtn.replaceChildren(T('atlas.more.button'), nSet ? h('span', { class: 'v' }, ` · ${T('atlas.more.n_set', { n: nSet })}`) : '');
}

// ---------- the list: a plain table on the sky (● or ○, year, title, composer, source), by year, playable first
const LIST_MAX = 400, listNote = h('span'), listBody = h('tbody');
const listView = h('div', { class: 'listview', hidden: true, role: 'region', 'aria-label': T('atlas.list.aria') },
  h('div', { class: 'lv-h' }, h('h2', null, T('atlas.list.title')), h('p', { class: 'lv-note' }, T('atlas.list.note'), listNote), h('p', { class: 'lv-key' }, `● ${T('atlas.list.key_heard')}`, h('br'), `○ ${T('atlas.list.key_no_play')}`)),
  h('table', { class: 't' }, h('thead', null, h('tr', null, h('th', { 'aria-label': T('atlas.list.col_heard_aria') }, '●'), ...['year', 'title', 'composer', 'source'].map(t => h('th', null, T(`atlas.list.col_${t}`))))), listBody));
sky.append(listView);
function renderList() {
  if (S.view !== 'list') return;
  const all = []; for (let i = 0; i < N; i++) if (pass[i]) all.push(i);
  all.sort((a, b) => (P.year[a] ?? 0) - (P.year[b] ?? 0) || (PLAY(b) ? 1 : 0) - (PLAY(a) ? 1 : 0) || a - b);
  const rows = all.slice(0, LIST_MAX);
  listNote.textContent = all.length > LIST_MAX ? ` · ${T('atlas.list.first_of', { n: fmt(LIST_MAX), total: fmt(all.length) })}` : ` · ${fmt(all.length)}`;
  listBody.replaceChildren(...rows.map(i => h('tr', { 'data-i': i, tabindex: 0, class: (PLAY(i) ? 'can' : 'cannot') + (i === openIdx ? ' open' : ''), 'aria-current': i === openIdx ? 'true' : null, onclick: () => openPiece(i, { play: true }), onkeydown: e => { if (e.key === 'Enter') openPiece(i, { play: true }); } },
    h('td', { class: 'pl' }, h('span', { role: 'img', 'aria-label': PLAY(i) ? T('atlas.list.row_heard_aria') : T('atlas.list.row_no_play_aria', { why: noPlayWhy(i) }), title: PLAY(i) ? T('atlas.list.row_heard_title') : T('atlas.list.row_no_play_title', { why: noPlayWhy(i) }) }, PLAY(i) ? '●' : '○')),
    h('td', { class: 'yr' }, P.year[i] ?? '—'), h('td', { title: P.title[i] }, P.title[i]), h('td', { title: P.composers[P.composer[i]] }, P.composers[P.composer[i]]), h('td', { class: 'src', title: CITE(i) + (SA(i) ? ` · ${saText(i)}` : '') }, plainSrc(CITE(i)), SA(i) ? h('span', { class: 'sa-cell' }, ` · ${saText(i)}`) : null))));
}
function setView(v) { S.view = v; sky.classList.toggle('list-on', v === 'list'); viewMap.setAttribute('aria-pressed', String(v === 'map')); viewList.setAttribute('aria-pressed', String(v === 'list')); listView.hidden = v !== 'list'; renderList(); drawOverlay(); }

// ---------- the piece drawer: a printed sheet on the night, on its era's paper; it docks away from its star
const drawer = h('aside', { class: 'drawer', hidden: true, 'aria-label': T('atlas.drawer.aria') });
sky.append(drawer);
let openIdx = -1, openTok = 0;
// QA X3: on the phone the sheet covers the lower part of the sky; the chosen star moves into the band above it
function frameOnPhone(i) {
  if (innerWidth >= 760 || S.view !== 'map') return;
  requestAnimationFrame(() => {
    const sh = drawer.querySelector('.sheet'); if (!sh || openIdx !== i) return;
    const top = sh.getBoundingClientRect().top - cv.getBoundingClientRect().top, bar = 64;
    if (top < bar + 40) return;
    view.k = Math.max(view.k, 2);
    view.tx += view.W / 2 - SX(i); view.ty += bar + (top - bar) * 0.5 - SY(i); draw();
  });
}
function closePiece() { stopSound(); drawer.hidden = true; sky.classList.remove('drawer-open', 'drawer-left'); openIdx = -1; view.focus = -1; drawOverlay(); renderList(); }
document.addEventListener('keydown', e => { if (e.key === 'Escape' && openIdx >= 0) closePiece(); });
function srcLink(i, label) { const u = (P.source_urls || [])[P.source[i]]; return u ? h('a', { href: u, target: '_blank', rel: 'noopener' }, label || P.sources[P.source[i]]) : null; }
function kicker(i) {
  const tg = P.tags[i].filter(t => !procTags.has(t)).map(t => TAGLAB(tagName[t])).slice(0, 1);
  const v = P.voices && P.voices[i] ? T(P.voices[i] > 1 ? 'atlas.kicker.voices.other' : 'atlas.kicker.voices.one', { n: P.voices[i] }) : null;
  const k = P.keys && P.key && P.key[i] != null && P.keys[P.key[i]] !== '?' ? T('atlas.kicker.key', { key: P.keys[P.key[i]] }) : null;
  const m = P.metres && P.metre && P.metre[i] != null && P.metres[P.metre[i]] !== '?' ? P.metres[P.metre[i]] : null;
  return [...tg, v, k, m].filter(Boolean).join(' · ').toUpperCase();
}
const strip = () => sv('svg', { class: 'strip', viewBox: '0 0 200 40', preserveAspectRatio: 'none', 'aria-hidden': 'true' });
function drawStrip(el, notes, t) {  // the player in miniature: five lines, 6 s of notes, the light a third in
  const W = 200, Hh = 40, win = 6000, t0 = t - win / 3, X = ms => (ms - t0) / win * W, kids = [];
  for (let k = 0; k < 5; k++) kids.push(sv('path', { class: 'ln', d: `M0 ${10 + k * 5}H${W}` }));
  if (notes && notes.length) {
    if (el._mid == null) { const ps = notes.map(n => n[2]).sort((a, b) => a - b); el._mid = ps[Math.floor(ps.length / 2)]; }
    for (const n of notes) { if (n[1] < t0 || n[0] > t0 + win) continue; kids.push(sv('ellipse', { class: 'nh' + (n[0] <= t && n[1] > t ? ' on' : n[1] <= t ? ' done' : ''), cx: X(n[0]) + 2, cy: clamp(20 - (n[2] - el._mid) * 0.9, 3, 37), rx: 2.3, ry: 1.6 })); }
  }
  kids.push(sv('rect', { class: 'lt', x: W / 3 - 1, y: 0, width: 2, height: Hh }));
  el.replaceChildren(...kids);
}
function fingerprint(notes, bars, canvas, ink) {  // bar against bar: darker where two bars share pitches and rhythm
  const B = Math.min(48, bars.length), vec = [];
  for (let b = 0; b < B; b++) {
    const a = bars[b], z = b + 1 < bars.length ? bars[b + 1] : a + 2000, v = new Float32Array(28);
    for (const n of notes) { if (n[0] < a || n[0] >= z) continue; v[n[2] % 12] += 1; v[12 + Math.min(15, Math.floor((n[0] - a) / Math.max(1, z - a) * 16))] += 1; }
    let s = 0; for (const x of v) s += x * x; s = Math.sqrt(s) || 1; for (let j = 0; j < 28; j++) v[j] /= s; vec.push(v);
  }
  const W = 168, cell = W / Math.max(1, B), Hh = W / 2 + 4, dpr = window.devicePixelRatio || 1;
  canvas.width = W * dpr; canvas.height = Hh * dpr; canvas.style.width = `${W}px`; canvas.style.height = `${Hh}px`;
  const g = canvas.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = ink;
  for (let a = 0; a < B; a++) for (let b = a + 1; b < B; b++) {
    let s = 0; for (let j = 0; j < 28; j++) s += vec[a][j] * vec[b][j];
    if (s < 0.35) continue;
    g.globalAlpha = clamp((s - 0.35) / 0.65, 0, 1) * 0.9;
    const cx = (a + b + 1) / 2 * cell, cy = Hh - 2 - (b - a) / 2 * cell;  // the bars along the base, their distance up
    g.beginPath(); g.moveTo(cx, cy - cell / 2); g.lineTo(cx + cell / 2, cy); g.lineTo(cx, cy + cell / 2); g.lineTo(cx - cell / 2, cy); g.fill();
  }
  g.globalAlpha = 0.55; g.fillRect(0, Hh - 1.5, W, 0.7);
  return B;
}
async function openPiece(i, { play: andPlay = false } = {}) {
  stopSound(); hoverSound = -1; openIdx = i; const tok = ++openTok;
  try { await detail(i); } catch (e) { /* opens without its details */ }
  if (openTok !== tok) return;
  view.focus = i; tip.hidden = true; renderList();
  const onLeft = S.view === 'map' && SX(i) > sky.getBoundingClientRect().width * 0.55;
  drawer.classList.toggle('left', onLeft); sky.classList.add('drawer-open'); sky.classList.toggle('drawer-left', onLeft);  // the title steps aside
  const y = P.year[i], era = ERA(y), wh = withheld(i), canPlay = PLAY(i);
  const lic = (P.licenses || [])[(P.license || [])[i]] || '';
  const comp = P.composers[P.composer[i]];
  const close = h('button', { type: 'button', onclick: closePiece }, T('atlas.drawer.close'));
  const showMap = h('button', { type: 'button', onclick: () => { setView('map'); focusStar(i); } }, T('atlas.drawer.show_on_map'));
  // a withheld piece's reason is said once, by the line in the plate's place (design's gate on 51828c3: the GPL drawer
  // printed "score not shown (GPL source)" there and again here)
  const meta = h('p', { class: 'meta' }, [comp, y ?? '—', ...(wh ? [] : [LIC(i) === 'open' ? T('atlas.drawer.open_licence') : T(`atlas.licence_class.${LIC(i)}`)])].join(' · '));
  const ys = P.year_sources && P.year_source && P.year_source[i] != null ? YEAR_SRC(P.year_sources[P.year_source[i]]) : '';
  // the card's credit in plain words; the full record (source link, licence text, dating, engraver) behind a disclosure
  const plain = [shortLic(lic) || (LIC(i) === 'open' ? T('atlas.drawer.open_licence') : (WHY(i) || T('atlas.drawer.restricted_licence'))), plainSrc(CITE(i)), canPlay ? T('atlas.drawer.engraved_here') : null].filter(Boolean).join(' · ');
  // a year in the source's name that is not the piece's date gets one line (spec 3.12: "1903" beside "1850 melodies")
  const other = y != null ? (String(CITE(i) || '').match(/\b1[4-9]\d\d\b/g) || []).find(n => +n !== y) : null;
  const credit = h('div', { class: 'credit' }, h('p', null, plain), other ? h('p', { class: 'date-why' }, T('atlas.drawer.date_why', { year: y, other })) : null,
    h('details', { class: 'srcd' }, h('summary', null, T('atlas.drawer.source_details')),
      h('p', null, srcLink(i, CITE(i)) || CITE(i), lic ? ` · ${T('atlas.drawer.licence', { licence: lic })}` : '', ys ? ` · ${T('atlas.drawer.dated_by', { how: ys })}` : '', canPlay ? ` · ${T('atlas.drawer.engraved_with', { engraver: String(M.verovio || 'Verovio').split(' (')[0] })}` : '')));
  if (!canPlay) {
    const blind = sv('svg', { viewBox: '0 0 400 70', 'aria-hidden': 'true' });
    for (let k = 0; k < 5; k++) blind.append(sv('path', { class: 'lo', d: `M8 ${16 + k * 9}H392` }), sv('path', { class: 'hi', d: `M8 ${17 + k * 9}H392` }));
    for (const x of [110, 210, 300, 392]) blind.append(sv('path', { class: 'lo', d: `M${x} 16V52` }), sv('path', { class: 'hi', d: `M${x + 1} 16V52` }));
    drawer.replaceChildren(h('div', { class: 'sheet', 'data-era': String(era), role: 'dialog', 'aria-label': P.title[i] },
      h('div', { class: 'card-top mono' }, h('span', null, `○ ${kicker(i)}`), close),
      h('p', { class: 'plate-sub' }, eraMark(y), comp), h('h3', { class: 'plate-title' }, P.title[i]),
      h('div', { class: 'plate blind' }, blind),
      h('p', { class: 'kept' }, wh ? (CLOSEDW(i) ? closedLine(i) : T('atlas.drawer.kept_off', { why: WHY(i) || T('atlas.drawer.restricted_licence') })) : T('atlas.drawer.not_engraved')),
      meta, saLine(i), credit, h('div', { class: 'acts mono' }, showMap)));
    drawer.hidden = false; drawOverlay(); frameOnPhone(i); return;
  }
  const engr = h('div', { class: 'engr' }, h('p', { class: 'msg' }, vrv ? T('atlas.engrave.engraving') : T('atlas.engrave.waiting')));
  const ring = h('button', { class: 'ring', type: 'button', disabled: true, html: RING + `<span>${T('atlas.player.loading')}</span>` });
  const st = strip(), time = h('span', { class: 'time mono' }, '0:00');
  const fpCanvas = h('canvas', { 'aria-hidden': 'true' }), fpNote = h('p', { class: 'form-note' }), fpBox = h('div', { class: 'form', hidden: true }, fpCanvas, fpNote);
  const sheet = h('div', { class: 'sheet', 'data-era': String(era), role: 'dialog', 'aria-label': P.title[i] },
    h('div', { class: 'card-top mono' }, h('span', null, kicker(i)), close),
    h('div', { class: 'plate' }, h('p', { class: 'plate-sub' }, eraMark(y), `${comp}${y ? `, ${y}` : ''}`), h('h3', { class: 'plate-title' }, P.title[i]), engr),
    h('div', { class: 'player' }, ring, st, time), fpBox, meta, saLine(i), credit,
    h('div', { class: 'acts mono' }, showMap));
  drawer.replaceChildren(sheet); drawer.hidden = false; drawOverlay(); frameOnPhone(i);
  const nb = await notesOf(i).catch(() => null);
  if (openTok !== tok) return;
  if (!nb || !nb.notes.length) { ring.querySelector('span').textContent = T('atlas.player.no_sound'); return; }
  const dur = Math.max(...nb.notes.map(n => n[1]));
  time.innerHTML = `<b>0:00</b> / ${fmtT(dur)}`; drawStrip(st, nb.notes, 0);
  if (nb.bars.length >= 4) {
    const B = fingerprint(nb.notes, nb.bars, fpCanvas, getComputedStyle(sheet).color);
    fpNote.textContent = B < nb.bars.length ? T('atlas.form.note_first', { n: B, total: nb.bars.length }) : MT_I18N.tn('atlas.form.note', B);
    fpBox.hidden = false;
  }
  let lit = [], tm = [];
  const lightNotes = t => {
    for (const e of lit) e.classList.remove('on'); lit = [];
    for (const n of tm) if (n.on <= t && n.off > t) { const el = engr.querySelector(`[id="${n.id}"]`); if (el) { el.classList.add('on'); lit.push(el); } }
  };
  const setRing = on => { ring.innerHTML = (on ? RING_STOP : RING) + `<span>${on ? T('atlas.player.stop') : T('atlas.player.play')}</span>`; };
  const go = () => {
    if (play.on) { stopSound(); return; }
    setRing(true);
    startSound(nb.notes, { gain: 0.3, onTick: t => { time.innerHTML = `<b>${fmtT(t)}</b> / ${fmtT(dur)}`; drawStrip(st, nb.notes, t); lightNotes(t); }, onEnd: () => { setRing(false); for (const e of lit) e.classList.remove('on'); lit = []; } });
  };
  ring.disabled = false; setRing(false); ring.onclick = go;
  if (andPlay) go();
  // the opening, engraved when Verovio is there; its notes light up as they sound
  try {
    const sk = inRanges(M.mei_ranges, i);
    const [tk, shard] = await Promise.all([verovio(), sk >= 0 ? getShard('mei', sk) : Promise.resolve({})]);
    if (openTok !== tok) return;
    const mei = shard[String(i)]; if (!mei) { engr.replaceChildren(h('p', { class: 'msg' }, T('atlas.engrave.not_in_build'))); return; }
    const w = Math.max(300, engr.clientWidth || 380);
    tk.setOptions({ pageWidth: Math.round(w * 100 / 30), scale: 30, adjustPageHeight: true, pageHeight: 60000, breaks: 'auto', header: 'none', footer: 'none', svgViewBox: true, pageMarginLeft: 20, pageMarginRight: 20, pageMarginTop: 10, pageMarginBottom: 10 });
    tk.loadData(mei);
    try { tk.select({ measureRange: '1-4' }); tk.redoLayout(); } catch (e) { /* older toolkit: the first page */ }
    engr.innerHTML = tk.renderToSVG(1);
    const on = new Map(), off = new Map();
    for (const e of tk.renderToTimemap({ includeMeasures: false, includeRests: false })) { for (const id of e.on || []) on.set(id, e.tstamp); for (const id of e.off || []) off.set(id, e.tstamp); }
    tm = [...on.entries()].map(([id, t]) => ({ id, on: t, off: off.get(id) ?? t + 400 }));
  } catch (e) { if (openTok === tok) engr.replaceChildren(h('p', { class: 'msg' }, T('atlas.engrave.failed', { error: e.message }))); }
}

// ---------- below the sky: timeline, ingredients, about (the site paper)
function chap(id, kickerText, title, lede, ...body) {
  return h('section', { class: 'chap', id }, h('div', { class: 'wrap' },
    h('header', { class: 'chap-head' }, h('div', null, h('div', { class: 'k' }, kickerText), h('h2', null, title)), lede ? h('p', null, lede) : null), ...body));
}
const tlCanvas = h('canvas', { role: 'img', 'aria-label': T('atlas.timeline.canvas_aria') });
function drawTimeline() {
  // narrow (the phone): labels sit above their bands and rows, the chart takes the full width, and the year axis steps
  // so its labels never touch (B2); the caption has its own band that no grid or 1909 line crosses (X1)
  const W = tlCanvas.clientWidth || 1000, narrow = W < 560, L0 = narrow ? 0 : 150, Rr = narrow ? 10 : 22, DUST = narrow ? 120 : 150, BARS = 120,
    ROW = narrow ? 36 : 24, GAP = 30, Y0 = Math.floor(YMIN / 10) * 10, Y1 = 1910, LABH = narrow ? 18 : 0;
  const tags = repTags.filter(t => catCounts.tag[t] >= 2).sort((a, b) => catCounts.tag[b] - catCounts.tag[a]).slice(0, 16);
  const dpr = window.devicePixelRatio || 1, g = tlCanvas.getContext('2d');
  g.font = `12px ${cssv('--font-figure')}`;
  // the label column: as wide as the page's longest label (design's gate on d9b2a59: the Spanish tag names, "popular EE. UU.
  // s. XIX 25", ran across the 1500 line from a 150 px column), never under 150 (English as it was), at most 30% of the width
  const tagLab = t => `${TAGLAB(tagName[t])}  ${fmt(catCounts.tag[t])}`;
  const L = narrow ? 0 : Math.min(Math.round(W * 0.3), Math.max(L0, Math.ceil(Math.max(...[T('atlas.timeline.every_piece'), T('atlas.timeline.per_decade'), ...tags.map(tagLab)].map(x => g.measureText(x).width)) + 20)));
  const words = T('atlas.timeline.caption').split(' '), capLines = [];
  for (const w of words) { const last = capLines[capLines.length - 1]; if (last != null && g.measureText(`${last} ${w}`).width <= W - L - Rr) capLines[capLines.length - 1] = `${last} ${w}`; else capLines.push(w); }
  const yDust = 30 + LABH, yBars = yDust + DUST + GAP + LABH, capTop = yBars + BARS + 16, capBot = capTop + capLines.length * 16 + 6, yTags = capBot + 4,
    H = yTags + tags.length * ROW + 40;
  tlCanvas.width = W * dpr; tlCanvas.height = H * dpr; tlCanvas.style.height = `${H}px`;
  g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
  const ink = cssv('--p-ink'), muted = cssv('--p-muted'), rule = cssv('--p-rule'), X = y => L + (y - Y0) / (Y1 - Y0) * (W - L - Rr);
  g.font = `12px ${cssv('--font-figure')}`; g.textBaseline = 'middle';
  // every label is set last, on a paper knockout: no grid, 1600 or 1909 line runs through a word
  const texts = [], text = (s, x, y, align, color) => texts.push([s, x, y, align, color]);
  const vline = (x, top, bot) => { g.beginPath(); g.moveTo(x, top); g.lineTo(x, capTop - 4); g.moveTo(x, capBot); g.lineTo(x, bot); g.stroke(); };  // never through the caption
  const pxYear = (W - L - Rr) / (Y1 - Y0), labW = g.measureText('1900').width + 14;
  const step = [50, 100, 200].find(s => s * pxYear >= labW) || 200;
  for (let y = Math.ceil(Y0 / 50) * 50; y <= 1900; y += 50) {
    g.strokeStyle = rule; vline(X(y), yDust - 8, H - 26);
    if (y % step === 0 && X(1910) - X(y) >= labW * 0.75) text(String(y), X(y), H - 12, 'center', muted);
  }
  const lab = (t, y, top) => { if (narrow) text(t, 0, top - 10, 'left', muted); else text(t, L - 14, y, 'right', muted); };
  lab(T('atlas.timeline.every_piece'), yDust + DUST / 2, yDust - 8);
  const decades = []; for (let d = Y0; d < Y1; d += 10) decades.push(d);
  const tot = decades.map(() => 0), sel = decades.map(() => 0);
  g.fillStyle = ink;
  for (let i = 0; i < N; i++) {
    const y = P.year[i]; if (y == null) continue;
    const jx = (Math.imul(i + 1, 2654435761) >>> 0) / 4294967296, jy = (Math.imul(i + 7, 2246822507) >>> 0) / 4294967296;
    g.globalAlpha = pass[i] ? 0.7 : 0.08; g.fillRect(X(y + jx), yDust + jy * DUST, 1.4, 1.4);
    const d = Math.floor((y - Y0) / 10); if (d >= 0 && d < decades.length) { tot[d]++; sel[d] += pass[i]; }
  }
  g.globalAlpha = 1; lab(T('atlas.timeline.per_decade'), yBars + BARS / 2, yBars);
  const mx = Math.max(...tot, 1), bw = Math.max(1, X(Y0 + 10) - X(Y0) - (narrow ? 1 : 2));
  decades.forEach((d, j) => { const x = X(d) + (narrow ? 0.5 : 1); g.fillStyle = rule; g.fillRect(x, yBars + BARS - tot[j] / mx * BARS, bw, tot[j] / mx * BARS); g.fillStyle = ink; g.fillRect(x, yBars + BARS - sel[j] / mx * BARS, bw, sel[j] / mx * BARS); });
  capLines.forEach((s, k) => text(s, L, capTop + 8 + k * 16, 'left', muted));
  tags.forEach((t, k) => {
    const y = yTags + k * ROW, cnt = decades.map(() => 0);
    for (let i = 0; i < N; i++) if (P.tags[i].includes(t) && P.year[i] != null) { const d = Math.floor((P.year[i] - Y0) / 10); if (d >= 0 && d < decades.length) cnt[d]++; }
    const m = Math.max(...cnt, 1), rowH = narrow ? ROW - 16 : ROW - 6; g.fillStyle = ink;
    if (narrow) text(tagLab(t), 0, y + 7, 'left', ink); else text(tagLab(t), L - 14, y + ROW / 2, 'right', ink);
    cnt.forEach((v, j) => { if (v) { const hh = Math.max(2, v / m * rowH); g.fillRect(X(decades[j]) + (narrow ? 0.5 : 1), y + ROW - 3 - hh, bw, hh); } });
  });
  g.setLineDash([4, 4]); g.strokeStyle = muted; vline(X(1600), yDust - 8, H - 26); g.setLineDash([]);
  g.strokeStyle = cssv('--after'); g.lineWidth = 1; vline(X(1910) - 4, 8 + LABH, H - 26); g.lineWidth = 2.5; vline(X(1910), 8 + LABH, H - 26); g.lineWidth = 1;
  text(T('atlas.timeline.cutoff'), X(1910) - 10, 14, 'right', ink);
  const paperC = cssv('--paper') || '#f4f5f8', qa = [];
  for (const [s, x, y, align, color] of texts) {
    const w = g.measureText(s).width, x0 = clamp(align === 'right' ? x - w : align === 'center' ? x - w / 2 : x, 0, W - w);  // inside the canvas (the phone's "1500" was half off)
    g.fillStyle = paperC; g.fillRect(x0 - 3, y - 8, w + 6, 16);
    g.fillStyle = color; g.textAlign = 'left'; g.fillText(s, x0, y);
    qa.push({ s, l: x0, r: x0 + w, t: y - 7, b: y + 7, knock: true });
  }
  tlCanvas._qa = { labels: qa, lines: [], W };  // what tools/qa-regress.mjs checks (B2, X1)
}
const cTl = chap('timeline', T('atlas.timeline.kicker'), T('atlas.timeline.title'),
  T('atlas.timeline.lede', { n: fmt(P.year.filter(y => y != null && y < 1600).length) }),
  h('div', { class: 'stage tl' }, tlCanvas));
function setTags(names) { const ids = names.map(t => tagName.indexOf(t)).filter(i => i >= 0); S.sets.tag = ids.length ? new Set(ids) : null; redraw(); }
const ING = M.ingredients || [];
const toSky = () => sky.scrollIntoView({ behavior: reduced() ? 'auto' : 'smooth' });
const cards = ING.map(ing => {
  const tx = (TX.ingredients || {})[ing.key] || {};
  const picks = ing.picks || [], lead = picks.find(PLAY);
  const counts = Object.entries(ing.counts || {}).map(([t, v]) => `${fmt(v)} ${TAGLAB(t)}`).join(' · ');
  return h('article', { class: 'card' },
    h('div', { class: 'n' }, T(ing.n === 1 ? 'atlas.ingredients.count.one' : 'atlas.ingredients.count.other', { n: fmt(ing.n), counts })),
    h('h3', null, tx.title || ing.title), tx.subtitle ? h('div', { class: 'sub' }, tx.subtitle) : null,
    ...(tx.paragraphs || []).map(p => h('p', { html: p })), tx.note ? h('p', { class: 'muted', html: tx.note }) : null,
    lead != null ? h('button', { class: 'lead', type: 'button', 'data-era': String(ERA(P.year[lead])), onclick: () => { toSky(); openPiece(lead, { play: true }); }, html: RING },
      h('span', null, h('b', null, P.title[lead]), h('span', null, `${P.composers[P.composer[lead]]} · ${P.year[lead] ?? '—'} · ${P.sources[P.source[lead]]}`), SA(lead) ? h('span', null, saText(lead)) : null)) : null,
    picks.length ? h('ul', { class: 'picks' }, ...picks.filter(i => i !== lead).map(i => h('li', null, h('button', { type: 'button', class: PLAY(i) ? '' : 'cannot', onclick: () => { toSky(); openPiece(i, { play: true }); }, 'aria-label': PLAY(i) ? null : T('atlas.ingredients.pick_no_play_aria', { title: P.title[i], why: noPlayWhy(i) }) },
      h('span', { 'aria-hidden': 'true' }, PLAY(i) ? '●' : '○'), h('span', null, P.title[i], h('small', null, `${P.composers[P.composer[i]]} · ${P.year[i] ?? '—'}${SA(i) ? ` · ${saText(i)}` : ''}`)))))) : h('p', { class: 'muted' }, T('atlas.ingredients.none')),
    h('div', { class: 'rule' }, T('atlas.ingredients.picks', { rule: ing.rule })),
    (tx.sources || []).length ? h('div', { class: 'src' }, `${T('atlas.ingredients.sources')} `, ...tx.sources.flatMap((s, j) => [j ? ' · ' : '', h('a', { href: s.url, target: '_blank', rel: 'noopener' }, s.title)])) : null,
    h('div', { class: 'acts-p' }, h('button', { type: 'button', onclick: () => { setTags(ing.tags); setView('map'); toSky(); } }, T('atlas.ingredients.show_on_map')), h('button', { type: 'button', onclick: () => { setTags(ing.tags); document.getElementById('timeline').scrollIntoView(); } }, T('atlas.ingredients.show_on_timeline'))));
});
const cIng = chap('ingredients', T('atlas.ingredients.kicker'), T('atlas.ingredients.title'),
  TX.ingredients_lede || T('atlas.ingredients.lede_fallback'),
  h('div', { class: 'ingr' }, ...cards), TX.absent ? h('div', { class: 'absent', html: TX.absent }) : null);
const D = M.descriptors || {}, U = M.umap || {};
const cAbout = chap('about', T('atlas.about.kicker'), T('atlas.about.title'),
  T('atlas.about.lede'),
  h('div', { class: 'about' },
    h('div', null, h('h3', null, T('atlas.about.method')), h('ul', null,
      // a formula is not broken at its operators (design's hunt on 6315f84: "pc12 | iv25 / | on16", "|z(dens) / difference|"):
      // no-break spaces, and word joiners around a bar (a line may break after "|" even before a no-break space)
      h('li', null, T('atlas.about.descriptors', { descriptor: String(D.descriptor || '—').replace(/ \| /g, '\u00a0\u2060|\u2060\u00a0') })),
      h('li', null, T('atlas.about.distance', { distance: String(D.distance || '—').replace(/\|([^|]{1,40})\|/g, (m, x) => `|\u2060${x.replace(/ /g, '\u00a0')}\u2060|`) })),
      h('li', null, T('atlas.about.projection', { package: U.package || 'umap-learn', neighbours: U.n_neighbors, min_dist: typeof U.min_dist === 'number' ? MT_I18N.num(U.min_dist, { maximumFractionDigits: 6, useGrouping: false }) : U.min_dist, metric: U.metric, seed: U.random_state })),
      h('li', null, T('atlas.about.century_lines')),
      h('li', null, T('atlas.about.scores_sound', { engraver: M.verovio || 'Verovio', soundfont: SM.soundfont || '—', velocity: SM.velocity ?? '—' })))),
    h('div', null, h('h3', null, T('atlas.about.provenance')), h('dl', null,
      h('dt', null, T('atlas.about.training_file')), h('dd', null, T('atlas.about.training_file_value', { file: (M.train || '').split('/').slice(-3).join('/'), n: fmt(M.n_pieces), experiment: M.experiment })),
      h('dt', null, T('atlas.about.sha256')), h('dd', null, M.train_sha256 || '—'),
      h('dt', null, T('atlas.about.mapped')), h('dd', null, T('atlas.about.mapped_value', { n: fmt(M.n_mapped), unread: fmt(M.not_mapped_n ?? (M.not_mapped || []).length) })),
      h('dt', null, T('atlas.about.descriptor_code')), h('dd', null, T(D.clean === false ? 'atlas.about.descriptor_code_dirty' : 'atlas.about.descriptor_code_value', { commit: String(D.commit || '—').slice(0, 12) })),
      h('dt', null, T('atlas.about.soundfont_sha256')), h('dd', null, SM.soundfont_sha256 || '—'), h('dt', null, T('atlas.about.built')), h('dd', null, h('span', { class: 'nw' }, M.built || '—')))),
    h('div', null, h('h3', null, T('atlas.about.licences')), h('p', null, joinTok(M.licence_rule || '')), h('ul', null, ...Object.entries(M.licence_counts || {}).map(([k, v]) => h('li', null, T('atlas.about.licence_count', { cls: T(`atlas.licence_class.${k}`), n: fmt(v) })))),
      M.public_scores ? h('p', null, T('atlas.about.public_scores', { kept: fmt(M.public_scores.kept), withheld: fmt(M.public_scores.dropped_not_open) })) : null),
    h('div', null, h('h3', null, T('atlas.about.never')), h('ul', null, h('li', null, T('atlas.about.never_generated')), h('li', null, T('atlas.about.never_detectors')),
      h('li', null, T('atlas.about.never_after_1909')), h('li', null, T('atlas.about.never_ranking'))))));
const paper = h('div', { class: 'paper' }, cTl, cIng, cAbout);
// the build time on one line (design's gate on d9b2a59: "2026-11-" / "28T09:51:18Z"), the sentence around it wraps as it will
const foot = h('footer', { class: 'foot' }, ...T('atlas.foot', { build: (M.train || '').split('/').slice(-2, -1)[0] || '', built: '\u0001' }).split('\u0001')
  .flatMap((part, j) => j ? [h('span', { class: 'nw' }, M.built || ''), part] : [part]));

// ---------- mount
const redraw = () => { applyFilter(); draw(); drawRuler(); renderFacets(); renderList(); drawTimeline(); };
const seam = h('div', { class: 'seam', 'aria-hidden': 'true', html: '<svg viewBox="0 0 1000 40" preserveAspectRatio="none"><path class="st" d="M0 4H1000M0 12H1000M0 20H1000M0 28H1000M0 36H1000"/><path class="db" d="M985 0V40M991 0V40"/></svg>' });
app.replaceChildren(h('a', { class: 'skip', href: '#timeline' }, T('atlas.skip')), sky, seam, paper, foot);
// one dock for the map and the timeline (spec 3.12: the filter bar is not repeated): it stays at the foot of the window
// while either is in view, on its own night band once the map has scrolled away, and steps out after the timeline
(() => {
  const tl = document.getElementById('timeline');
  const place = () => {
    if (innerWidth < 760) { survey.classList.remove('docked', 'away'); return; }  // the phone: the dock stays in the sky, where the thumb finds it
    const sb = sky.getBoundingClientRect().bottom, vh = innerHeight, tb = tl ? tl.getBoundingClientRect().bottom : 0;
    const overPaper = sb < vh - 40, away = overPaper && tb < vh * 0.55;
    survey.classList.toggle('docked', overPaper && !away); survey.classList.toggle('away', away);
  };
  addEventListener('scroll', () => requestAnimationFrame(place), { passive: true }); addEventListener('resize', place); place();
})();
applyFilter();
addEventListener('resize', () => { sky.style.minHeight = ''; });  // a new screen size fits afresh (layoutFit grows the sky again if it must)
new ResizeObserver(() => { resize(); drawRuler(); }).observe(cv);
// the header's size too: the fit was taken before the fonts were in, with a shorter header, and kept (at 320 x 700 an
// outline then crossed "→ Experiment"); when the header changes size the fit is taken again if the cloud no longer clears it
{ let hw = 0, hh = 0; new ResizeObserver(([e]) => { const { width, height } = e.contentRect; if (width === hw && height === hh) return; const first = !hw; hw = width; hh = height; if (!first && layoutFit(true) !== false) draw(); }).observe(head); }
new ResizeObserver(() => drawTimeline()).observe(tlCanvas);
document.addEventListener('mt-theme', () => drawTimeline());  // the paper's ink and rules change with the theme (MTTheme)
// a 2D canvas Chrome restores blank after GPU memory pressure (contextrestored, design QA E6 and X5): redraw the map and
// the timeline from their data; the same when the tab is shown again
{ const again = () => { resize(); drawRuler(); drawTimeline(); };
  document.addEventListener('contextrestored', again, true);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) again(); }); }
resize(); drawRuler(); renderFacets(); drawTimeline();
// the notes are placed at their own size: once the fonts are in, measured and placed again
if (document.fonts) document.fonts.ready.then(() => { view.leanCache = null; drawOverlay(); });
// the score engraver at low priority once the reader acts (not when the visitor saves data or is on 2G)
const cn = navigator.connection || {};
// not before the reader acts (page weight, director 2026-11-27: no recording or wasm in a first load; the 7.3 MB engraver
// made the atlas's first load 2.9 MB gzipped): the first press, key, wheel or touch starts it at low priority
if (!(cn.saveData || /2g/.test(cn.effectiveType || ''))) {
  const go = () => { for (const k of ACTS) removeEventListener(k, go, true); verovio(true).catch(() => {}); }, ACTS = ['pointerdown', 'keydown', 'wheel', 'touchstart'];
  for (const k of ACTS) addEventListener(k, go, { capture: true, passive: true });
}
// B3: #timeline, #ingredients and #about are built after the data loads, so the browser's own jump on load found
// nothing; jump once they exist, and again after the fonts settle the layout (unless the reader has scrolled since)
(() => {
  const target = () => { const id = decodeURIComponent(location.hash.slice(1)); const el = id && document.getElementById(id); return el && paper.contains(el) ? el : null; };
  let user = false;  // the reader's own wheel, touch, key or click ends it (scroll anchoring moves scrollY too, so not scrollY)
  for (const k of ['wheel', 'touchstart', 'keydown', 'pointerdown']) addEventListener(k, () => { user = true; }, { once: true, passive: true });
  const jump = () => { const el = target(); if (!el || user) return; if (Math.abs(el.getBoundingClientRect().top) > 1) el.scrollIntoView({ block: 'start' }); };
  if (target()) {  // and keep it there while the page above it settles (fonts, the timeline's height), for 4 s
    requestAnimationFrame(jump); if (document.fonts) document.fonts.ready.then(() => requestAnimationFrame(jump));
    const ro = new ResizeObserver(() => requestAnimationFrame(jump)); ro.observe(paper); ro.observe(sky); setTimeout(() => ro.disconnect(), 4000);
  }
})();
window.__atlasDebug = { S, openPiece, setTags, redraw, setView, PLAY, focusStar, focusXY: () => { const r = cv.getBoundingClientRect(); return view.focus >= 0 ? [r.left + SX(view.focus), r.top + SY(view.focus)] : null; } };
})();

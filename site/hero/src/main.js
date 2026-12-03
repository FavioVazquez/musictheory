// musictheory home: the line. Scroll is the playhead; with sound on, the music carries the page forward.
// Worlds follow the art-direction bible (design lane): each era printed in its own technology; at 1909 the line
// becomes a piano roll under a green cover, runs into the vermilion double bar, and the model's slots follow.
import { Line, fetchJSON, who, titleOf, sourceLabel, licenceLabel, GAP_PX, STAFF_SPACE_VB } from './line.js';
import { ERAS, AFTER, css } from './eras.js';
import { frameTop } from './gl/frame.js';
import './vendor/mt-sound.js';   // window.MTSound: the site's one sound bus and control
import './theme/mt-theme.js';   // window.MTTheme: the site's one theme switch (design's kit, 2026-11-30, byte for byte)
import { Sound } from './audio.js';
import { t as say, td, num, upper, ROOT, LANG } from './i18n/index.js';   // the page's words by key; ROOT: the data's folder (../ from es/)

const $ = (s) => document.querySelector(s);
const root = document.documentElement;
const tier = root.dataset.tier;
const DATA = `${ROOT}data/`;
const sound = new Sound();
const Y0 = 1591, Y1 = 1909;

const el = { question: $('#question'), intro: $('#intro'), stage: $('#stage'), journey: $('#journey'), canvas: $('#gl'), dom: $('#domline'), now: $('#now'), year: $('#year'), title: $('#title'), who: $('#who'), when: $('#when'), sound: $('#sound'), l1: $('#soundL1'), l2: $('#soundL2'), ribbon: $('#ribbon'), fill: $('#ribbonFill'), dot: $('#ribbonDot'), list: $('#pieceList'), bar: $('#barLabel') };

// cut a text to at most n characters at a whole word (or, in ABC, a barline), trailing space and punctuation taken off,
// then one '…'; the CLAMP check (tools/line-check.js) holds every visible cut to this
const cutWords = (t, n) => {
  if (t.length <= n) return t;
  const head = t.slice(0, n + 1);
  let k = Math.max(head.lastIndexOf(' '), head.lastIndexOf('\n'));
  if (k < n * 0.6) k = Math.max(k, head.lastIndexOf('|'));
  if (k <= 0) k = n;
  return t.slice(0, k).replace(/[\s.,;:!?|·–—\-]+$/u, '') + '…';
};
const yearLabel = (P) => (P.kind === 'generated' ? say('line.after_1909_year') : String(P.year));
// a share-alike piece carries its credit and licence wherever its caption appears (director, 2026-11-24)
const shareAlike = (P) => /BY-SA/i.test(P.licence || '');
// the licence is set unbroken ('CC BY-SA 2.0+' split across lines: design QA M13); beside a date note that already names
// the book, the source drops the book's name (it was printed twice)
const saCredit = (P, note = '') => { if (!shareAlike(P)) return ''; let src = sourceLabel(P); const [book, ...rest] = src.split(', '); if (note && rest.length && note.includes(book)) src = rest.join(', '); return say('line.sa_credit', { source: src, licence: licenceLabel(P).replace(/ /g, '\u00a0') }); };
const dateNote = (P) => td('dateNote', P.dateNote || '');
const whenLabel = (P) => { const d = dateNote(P), c = saCredit(P, d); return d && c ? say('line.when_join', { dateNote: d, credit: c }) : d || c; };

function pieceRow(P, i) {
  const li = document.createElement('li'); li.className = 'piece' + (P.kind === 'generated' ? ' gen' : ''); li.dataset.i = i;
  li.innerHTML = `<span class="py"></span><span class="pm"><span class="pt"></span><br><span class="pc"></span><br><span class="pl"></span></span><span class="piece-btns"><button class="pbtn" type="button" aria-pressed="false"></button></span>`;
  li.querySelector('.py').textContent = yearLabel(P);
  li.querySelector('.pt').textContent = titleOf(P);
  // the credit once per row: the date note here, source and licence on the line below (design QA: the 1867 credit twice)
  li.querySelector('.pc').textContent = P.kind === 'generated' ? say('pieces.model_credit') : P.dateNote ? say('pieces.credit', { composer: who(P), dateNote: dateNote(P) }) : say('pieces.credit_nodate', { composer: who(P) });
  li.querySelector('.pl').textContent = P.kind === 'generated' ? say('pieces.model_source', { dateNote: dateNote(P), source: td('source', P.source) }) : say('pieces.source_licence', { source: sourceLabel(P), licence: licenceLabel(P).replace(/ /g, '\u00a0') });
  const b = li.querySelector('.pbtn');
  b.textContent = say('pieces.play');
  b.setAttribute('aria-label', say('pieces.play_aria', { title: titleOf(P), composer: who(P), year: yearLabel(P) }));
  return li;
}

// ---------------------------------------------------------------- static tier: a calm score with play buttons
async function staticTier(index) {
  const rows = [];
  for (const [i, meta] of index.pieces.entries()) {
    const P = await fetchJSON(`${DATA}line/${meta.n}.json`);
    const li = pieceRow(P, i);
    const sc = document.createElement('div'); sc.className = 'score'; sc.innerHTML = P.svg;
    sc.querySelector('svg').setAttribute('role', 'img');
    sc.querySelector('svg').setAttribute('aria-label', say('pieces.score_aria', { title: titleOf(P), composer: who(P) }));
    li.appendChild(sc);
    el.list.appendChild(li);
    rows.push({ P, li, sc });
  }
  let playing = null, raf = 0;
  const stop = () => { if (!playing) return; sound.hush(0.3); const b = playing.li.querySelector('.pbtn'); b.setAttribute('aria-pressed', 'false'); b.textContent = say('pieces.play'); playing.sc.querySelectorAll('g.note.on').forEach((g) => g.classList.remove('on')); playing = null; cancelAnimationFrame(raf); };
  for (const r of rows) {
    const b = r.li.querySelector('.pbtn');
    b.addEventListener('click', async () => {
      const was = playing === r; stop(); if (was) return;
      b.textContent = say('pieces.loading'); b.setAttribute('aria-pressed', 'true');
      await sound.start(); sound.setEra(r.P.era);
      const rec = { P: r.P, notes: r.P.notes.map(([id, on, off, midi, staff]) => ({ id, on, off, midi, staff })) };
      await sound.prepare(rec);
      const t0 = sound.now + 0.1;
      for (const n of rec.notes) sound.note(rec, n, t0 + n.on / 1000, (n.off - n.on) / 1000);
      playing = r; b.textContent = say('pieces.stop');
      const els = new Map([...r.sc.querySelectorAll('g.note')].map((g) => [g.getAttribute('data-id'), g]));
      const tick = () => {
        const t = (sound.now - t0) * 1000;
        for (const n of rec.notes) els.get(n.id)?.classList.toggle('on', n.on <= t && t < n.off);
        if (t > r.P.end_ms + 300) { stop(); return; }
        raf = requestAnimationFrame(tick);
      };
      raf = requestAnimationFrame(tick);
    });
  }
  addEventListener('keydown', (e) => { if (e.key === 'Escape') stop(); });
}

// ---------------------------------------------------------------- the 1909 cover's art
// The title block: the piece's title in Federant (Art Nouveau capitals) and the credit lines in Bigelow Rules,
// drawn white on black as a mask that the cover shader knocks out of the green.
let coverFonts = null;
const loadCoverFonts = () => coverFonts || (coverFonts = Promise.all([document.fonts.load('96px Federant'), document.fonts.load('40px "Bigelow Rules"')]).catch(() => {}));
function titleBlock(P, w, h, bandTop, dpr, narrow, round, topMin = null) {
  const c = document.createElement('canvas'); c.width = Math.round(w * dpr); c.height = Math.round(h * dpr);
  const g = c.getContext('2d'); g.scale(dpr, dpr); g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.textAlign = 'center';
  const title = upper(titleOf(P)), sub = upper(P.subtitle || '');
  let top = narrow ? 96 : 92; const room = Math.max(90, bandTop - 40 - top);
  let fs = Math.min(narrow ? 76 : 150, room * 0.62);
  g.font = `${fs}px Federant, serif`;
  // inside the cover's panel, whose edge stands near 0.37 of the width (design QA M3: 'MUSIC BY' clipped to 'USIC BY')
  while (g.measureText(title).width > w * (narrow ? 0.88 : 0.54) && fs > 20) { fs -= 2; g.font = `${fs}px Federant, serif`; }
  let cx = narrow ? w / 2 : w * 0.66;
  let ty = top + fs * 0.92;
  // the credit lines, set as a publisher would, just above the window
  const by = bandTop - 16, fsC = Math.round(narrow ? 18 : Math.min(34, h * 0.036));
  const l = narrow ? 22 : w * 0.41, r = narrow ? w - 22 : w - 48;
  // a short screen has no height for two rows (2026-11-28, 1280 x 720: the band starts 56 px under the bar, the title's
  // baseline fell 11 px below the credits' and 'MUSIC BY' drew under 'MAPLE LEAF RAG'): the title takes the credits' row,
  // between them, without its subtitle. Where the two rows fit, nothing changes
  g.font = `${fsC}px Federant, serif`;
  const wL = g.measureText(say('gl.cover.music_by')).width, wR = g.measureText(upper(who(P))).width;
  // from the drawn metrics, as the line check boxes them: Federant's F drops below the baseline, and the band's top moves
  // while world V rises, so a test on the caps alone let some draws touch
  const tm = g.measureText(upper(who(P))).actualBoundingBoxAscent || fsC * 0.7, cAsc = Math.max(tm, g.measureText(say('gl.cover.music_by')).actualBoundingBoxAscent || fsC * 0.7);
  g.font = `${fs}px Federant, serif`; const tDesc = g.measureText(title).actualBoundingBoxDescent || 0;
  const oneRow = !narrow && ty + tDesc > by - cAsc - 6;
  if (oneRow) {
    const x0 = l + wL + 24, x1 = r - wR - 24; fs = Math.min(fs, fsC * 1.9);
    g.font = `${fs}px Federant, serif`;
    while (g.measureText(title).width > x1 - x0 && fs > 14) { fs -= 1; g.font = `${fs}px Federant, serif`; }
    cx = (x0 + x1) / 2; ty = by;
  }
  // a short phone has no height for the title over the credits at its size (2026-11-28, 320 x 640: 'MAPLE LEAF RAG' drew over
  // 'MUSIC BY' and 'SCOTT JOPLIN'): the title starts just under the bar and takes the size that clears them, without its subtitle
  let squeezed = false;
  if (narrow && ty + tDesc > by - cAsc - 6) {
    squeezed = true; if (topMin != null) top = Math.min(top, topMin);
    fs = Math.max(20, Math.min(fs, (by - cAsc - 6 - top) / (0.92 + tDesc / fs))); ty = top + fs * 0.92;
  }
  g.font = `${fs}px Federant, serif`;
  g.fillText(title, cx, ty);
  // the subtitle only on a row of its own, clear of the credits (design's sheet of 5ca20ce, 2026-11-29: at 320 and 360 x 640
  // Solace's 'A MEXICAN SERENADE' drew on the credits' row, 'MUSIC BY A MEXICAN SERENSCOTT JOPLIN')
  let subBox = null;
  if (sub && !oneRow && !squeezed) { const fsS = Math.round(fs * 0.34), sy = ty + fs * 0.5; g.font = `${fsS}px "Bigelow Rules", sans-serif`; const ms = g.measureText(sub);
    if (sy + (ms.actualBoundingBoxDescent || 0) <= by - cAsc - 6) { g.fillText(sub, cx, sy); subBox = [cx - ms.width / 2, sy - (ms.actualBoundingBoxAscent || fsS * 0.7), cx + ms.width / 2, sy + (ms.actualBoundingBoxDescent || 0), sub.slice(0, 24)]; } }
  g.font = `${fsC}px Federant, serif`;
  g.textAlign = 'left'; g.fillText(say('gl.cover.music_by'), l, by);
  g.textAlign = 'right'; g.fillText(upper(who(P)), r, by);
  { const box = (t, x0) => { const m = g.measureText(t); return [x0, by - (m.actualBoundingBoxAscent || fsC * 0.7), x0 + m.width, by + (m.actualBoundingBoxDescent || 0), t.slice(0, 24)]; };   // the credit lines' boxes, for the line check
    g.textAlign = 'left'; c.boxes = [box(say('gl.cover.music_by'), l), box(upper(who(P)), r - g.measureText(upper(who(P))).width)];
    g.font = `${fs}px Federant, serif`; const mt = g.measureText(title);   // the title's own box, so the check can see two drawn lines meet
    c.boxes.push([cx - mt.width / 2, ty - (mt.actualBoundingBoxAscent || fs * 0.7), cx + mt.width / 2, ty + (mt.actualBoundingBoxDescent || 0), title.slice(0, 24)]); if (subBox) c.boxes.push(subBox); }
  if (round) { g.textAlign = 'center'; g.font = 'italic 15px Newsreader, serif'; g.fillText('The roundel is the music: its notes, screened at 45 degrees', round[0], round[1] + round[2] + 30); }
  return c;
}
function nightBlock(w, h, bandTop, dpr, narrow, wrapW = null) {
  const c = document.createElement('canvas'); c.width = Math.round(w * dpr); c.height = Math.round(h * dpr);
  const g = c.getContext('2d'); g.scale(dpr, dpr); g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff';
  // one stacked block, each line on its own row (owner, 2026-11-24: the two mono lines shared a baseline when the
  // space above the strip was short); the title's size is fitted so the whole block ends above the strip
  const x = narrow ? 22 : w * 0.32; let mono = narrow ? 11 : 13, top = narrow ? 96 : 104;
  const LINES = [say('samples.what_the_model_wrote'), say('gl.night.subtitle'), say('gl.night.cutoff'), say('gl.night.provenance')];
  let room = bandTop - 14 - top;                              // the block's height may not exceed this
  // every line wraps to this (on a phone the mono lines ran past the screen); beside the double bar the block reflows to
  // the width it has there (director, 2026-11-25: a heading-less sample card after a 20 px scroll back at 390)
  const maxW = Math.min(narrow ? w - 76 : w * 0.64, wrapW == null ? 1e9 : wrapW);
  // a separator stays with the word before it, so no line starts with '·' (design, 2026-11-28: the Spanish provenance
  // at 390 began its last line with one); the spaces before it are no-break spaces
  const wrap = (t0, font) => { const t = t0.replace(/ +·/g, (m) => '\u00a0'.repeat(m.length - 1) + '·'); g.font = font; const out = []; let cur = '';
    for (const word of t.split(' ')) { const tryL = cur ? `${cur} ${word}` : word; if (g.measureText(tryL).width > maxW && cur) { out.push(cur.trim()); cur = word; } else cur = tryL; }
    if (cur.trim()) out.push(cur.trim()); return out; };
  const fit = (f, gk = 1.75) => { const gap = mono * gk, sub = Math.max(12, Math.round(f * 0.3)), fonts = [`400 ${f}px Newsreader, serif`, `italic ${sub}px Newsreader, serif`, `${mono}px "Plex Mono", monospace`];
    const rows = [wrap(LINES[0], fonts[0]), wrap(LINES[1], fonts[1]), wrap(LINES[2], fonts[2]), wrap(LINES[3], fonts[2])];
    const hgt = rows[0].length * f * 1.02 + rows[1].length * sub * 1.35 + 16 + (rows[2].length + rows[3].length) * gap;
    return { f, sub, fonts, rows, hgt, gap }; };
  let L = fit(narrow ? 34 : 78);
  while (L.hgt > room && L.f > 20) L = fit(L.f - 2);
  // with the title at its smallest the mono lines close up, to 1.5x their size (design gate of 4904c9f, HE1: at 390 x 844
  // the block was 8 px taller than its room at 1.75, so the phone never had the cutoff and provenance lines)
  while (L.hgt > room && L.gap > mono * 1.5 + 0.01) L = fit(L.f, Math.max(1.5, L.gap / mono - 0.05));
  // still taller than its room at those floors (the Spanish block at 390 x 844: a subtitle row and a cutoff row more ran
  // its last line under the strip): it starts higher, to 8 px under the bar, then the mono lines close to 1.35x
  if (L.hgt > room) { const barB = Math.max(56, document.querySelector('.bar')?.getBoundingClientRect().bottom || 0), up = Math.min(top - (barB + 8), L.hgt - room);
    if (up > 0) { top -= up; room += up; } }
  while (L.hgt > room && L.gap > mono * 1.35 + 0.01) L = fit(L.f, Math.max(1.35, L.gap / mono - 0.05));
  // still taller at 1.35x (gate of f3440b2: the Spanish block at 1024 x 768, its last provenance row under the strip's
  // torn edge): the mono lines step down to the phones' 11 px, which also wraps them to fewer rows
  while (L.hgt > room && mono > 11) { mono--; L = fit(L.f, 1.35); }
  const gap = L.gap;
  const boxes = [];
  g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  const put = (t, font, yy) => { g.font = font; g.fillText(t, x, yy); const m = g.measureText(t); boxes.push([x, yy - (m.actualBoundingBoxAscent || 0), x + m.width, yy + (m.actualBoundingBoxDescent || 0), t.slice(0, 24)]); return m.width; };
  let tw = 0, y = top;
  for (const r of L.rows[0]) { y += L.f * 1.02; tw = Math.max(tw, put(r, L.fonts[0], y)); }
  y += L.sub * 0.35;
  for (const r of L.rows[1]) { y += L.sub * 1.35; tw = Math.max(tw, put(r, L.fonts[1], y)); }
  y += 16 - gap * 0.4;
  for (const r of [...L.rows[2], ...L.rows[3]]) { y += gap; tw = Math.max(tw, put(r, L.fonts[2], y)); }
  // it fits when the block ends above the strip, no word runs past the wrap, and the wrap holds 9 characters of every face
  const nine = Math.max(...L.fonts.map((f) => { g.font = f; return g.measureText('nnnnnnnnn').width; }));
  c.fitsW = tw <= maxW + 0.5 && maxW >= nine; c.fits = c.fitsW && L.hgt <= room; c.wrap = maxW; c.why = { f: L.f, gap: +L.gap.toFixed(2), hgt: Math.round(L.hgt), room: Math.round(room), top: Math.round(top), tw: Math.round(tw), maxW: Math.round(maxW), nine: Math.round(nine) };
  c.blockW = tw; c.boxes = boxes;   // the drawn lines' boxes, for the overlap check (tools/overlap.json)
  return c;
}
// the roundel's density: pitch over time, as in the design lane's halftone(), blurred
function densityOf(notes, t0, t1) {
  const nx = 140, ny = 110, G = new Float32Array(nx * ny), out = new Uint8Array(nx * ny);
  if (!notes.length) return out;
  const lo = Math.min(...notes.map((n) => n.midi)) - 4, hi = Math.max(...notes.map((n) => n.midi)) + 4;
  for (const n of notes) {
    if (n.off < t0 || n.on > t1) continue;
    const y = Math.round((1 - (n.midi - lo) / (hi - lo)) * (ny - 1));
    const xa = Math.max(0, Math.floor(((n.on - t0) / (t1 - t0)) * (nx - 1))), xb = Math.min(nx - 1, Math.ceil(((n.off - t0) / (t1 - t0)) * (nx - 1)));
    for (let x = xa; x <= xb; x++) G[y * nx + x] += 1;
  }
  const blur = (A, rx, ry) => {
    const B = new Float32Array(A.length), C = new Float32Array(A.length);
    for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { let s = 0, c = 0; for (let q = -rx; q <= rx; q++) { const xx = x + q; if (xx >= 0 && xx < nx) { s += A[y * nx + xx]; c++; } } B[y * nx + x] = s / c; }
    for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { let s = 0, c = 0; for (let q = -ry; q <= ry; q++) { const yy = y + q; if (yy >= 0 && yy < ny) { s += B[yy * nx + x]; c++; } } C[y * nx + x] = s / c; }
    return C;
  };
  const B = blur(blur(G, 5, 6), 4, 5);
  const sorted = Array.from(B).filter((v) => v > 0).sort((a, b) => a - b), mx = sorted[Math.floor(sorted.length * 0.985)] || 1;
  for (let i = 0; i < out.length; i++) out[i] = Math.round(255 * Math.min(1, Math.pow(B[i] / mx, 0.8)));
  return out;
}

// ---------------------------------------------------------------- the moving tiers (WebGL, or 2D canvas)
async function movingTier(index) {
  let W = innerWidth, H = innerHeight;
  // the line's scale comes from its ordinary systems; a taller one (a quartet, a song with lyrics) is fitted to that height
  const CAP_VB = 320, maxVbH = Math.min(CAP_VB, Math.max(...index.pieces.map((p) => p.vb[1])));
  for (const p of index.pieces) if (p.vb[1] > CAP_VB) p.scale = (p.scale || 1) * (CAP_VB / p.vb[1]);
  // each world its own composition, not one template (bible; design lane and director, c9bd54f): the part-books set
  // large to fill the stage, the copper plates small as objects on the table, the neoclassical page airy, the litho
  // card as it is; the roll worlds keep the roll's height
  const ERA_K = { 1: 1.12, 2: 0.8, 3: 0.92, 4: 1 };
  for (const p of index.pieces) if (ERA_K[p.era] && p.kind !== 'generated') p.scale = (p.scale || 1) * ERA_K[p.era];
  const k = Math.min(15 / STAFF_SPACE_VB, (H * (W < 760 ? 0.44 : 0.52)) / maxVbH); // a 15 px staff space; a system at most 60% of the screen
  // a framed world's piece (the copper plates, the neoclassical page, the litho card: eras 2-4) a little wider than the
  // screen fits neither way: held, its end at 96% of the width pushed its start and border off the left; followed, its
  // border ran just off the right (design QA of b4e82a8, 1440x900: the 1896 Marche, 0.96 of the width, at #at=1896 and
  // stop-022). Up to 1.1 screens wide it is set at 86% of the width, held whole and centred with its border; a longer
  // one (1849, 1867, 1875 at 1440) scrolls with the playhead as before, as do the part-books (era 1) and the rolls
  if (W >= 760) for (const p of index.pieces) if (p.era >= 2 && p.era <= 4 && p.kind !== 'generated') { const w = p.vb[0] * k * (p.scale || 1); if (w > W * 0.86 && (w <= W * 1.1 || p.era === 2)) p.scale = (p.scale || 1) * (W * 0.86) / w; }   /* a copper plate is an object on the table at any length (1697's seven bars: 1.19 screens) */
  const line = new Line(index, k);
  const DEBUG = new URLSearchParams(location.search).has('debug'); if (DEBUG) window.__line = line;
  const eraData = new Uint8Array(512 * 5 * 4);
  const mobile = () => W < 760;
  const bandY = () => H * (mobile() ? 0.5 : 0.46);
  const PH = () => (mobile() ? 0.26 : 0.4), PH0 = () => (mobile() ? 0.26 : 0.62);
  const PRE = () => (mobile() ? 0 : W * 0.22);   // pre-roll: the first note starts this far right of the playhead
  const start = () => line.pieces[0].map[0][1] - 2 - PRE();
  const span = () => line.total - start();
  // after the line, the pull-back into the sky and the doors: this much more scroll, the stage still held
  const skySpan = () => H * (mobile() ? 3.2 : 2.4);   // phones: a longer pull-back whose last part holds the map and doors (a swipe carried past it)
  // scroll moves the line this much faster than one pixel per pixel, so the opening's first screens already travel
  // through several worlds (director, 2026-11-24: twelve scroll steps reached only 1591 to 1611)
  const SPEED = 2.2, scrollSpan = () => span() / SPEED;
  let jTop = null, doorsBox = null, ribbonBox = null, skyClip = null, densStop = null, edgeBox = null, barItems = null, plateItems = null, rowBox = null;
  // the bar's question sits in the free span between the brand and the right group (doors or Menu, the picker, the sound
  // control), a little smaller if it must, or steps out: the picker and the longer wording (2026-11-28) put it 9-127 px
  // into the right group at 1280 and 1440 (Q-BARFIT). It is aria-hidden; the page's h1 says the same
  const fitQuestion = () => { const q = el.question; if (!q) return; q.style.fontSize = ''; q.style.left = ''; q.classList.remove('q-out');
    const b = document.querySelector('.bar .brand'), grp = [...document.querySelectorAll('.bar .doors-nav, .bar .lang-bar, .bar .menu-btn, .bar .lang-one, .bar .mt-sound-slot, .bar .mt-theme')].filter((e) => e.offsetWidth);
    if (!b || !grp.length || getComputedStyle(q).display === 'none') return;
    const L = b.getBoundingClientRect().right + 16, R = Math.min(...grp.map((e) => e.getBoundingClientRect().left)) - 16, k = (R - L) / q.scrollWidth;
    if (k < 0.86) { q.classList.add('q-out'); return; }
    if (k < 1) q.style.fontSize = `${(parseFloat(getComputedStyle(q).fontSize) * k).toFixed(2)}px`;
    q.style.left = `${((L + R) / 2).toFixed(1)}px`; };
  const layoutChanged = () => { jTop = null; doorsBox = null; ribbonBox = null; skyClip = null; edgeBox = null; barItems = null; plateItems = null; rowBox = null; };   // 2.2: the excerpts are about 1.6x longer since the owner asked for pieces long enough to hear
  const ease3 = (t) => t * t * (3 - 2 * t);
  // at the start the line waits in the right half, beside the question; the first scroll brings it under the playhead
  // first the playhead walks into the first system beside the question (the camera holds while the headline fades),
  // then the camera catches up and the playhead settles at its place
  const HOLD = 110;
  const playFrac = (pos) => {
    return PH();   // the playhead stands still; at the start the line waits to its right (a pre-roll, see start())
  };
  // the camera: each piece that fits the screen settles, centred and still, while the playhead walks across it, then
  // the camera eases on to the next (design lane, 8fcda33: pieces were caught mid-pan with clipped staves). The roll
  // worlds keep the playhead fixed (a roll passes a fixed tracker bar), as do pieces wider than the screen and phones.
  // The first piece waits beside the headline and eases to the centre as the headline goes.
  const clamp01 = (v) => Math.max(0, Math.min(1, v));
  const follows = (p) => mobile() || p.meta.era >= 5 || p.x1 - p.x0 > W * 0.9;
  const holdOf = (i, x, pos) => {
    const p = line.pieces[i];
    let c;
    // a wide earlier piece: its start held at the left edge, then followed, then its end held at the right edge
    // phones too (design QA HC9: following the playhead past a piece's end, the phone showed bare paper until the next
    // piece's cut, 'strips blank between pieces' at 1697, 1791 and 1827)
    if (follows(p) && p.meta.era < 5) c = Math.min(Math.max(x - W * PH(), p.x0 - W * 0.04), p.x1 - W * 0.96);
    else if (follows(p)) c = x - W * PH();
    else c = (p.x0 + p.x1) / 2 - W / 2;
    if (i !== 0 || mobile()) return c;
    // the opening: at the very top the first engraving waits at the right edge, beside the question, and comes in
    // as the visitor starts to scroll
    const c0 = p.x0 - W * 0.88;
    return c0 + (c - c0) * ease3(clamp01((pos - 30) / (W * 0.4)));
  };
  // no pan between pieces (design lane, 04316bf: a lone plate moving across bare paper read as half-empty frames):
  // each piece holds while the playhead walks it, and at the middle of the gap the camera cuts to the next piece's
  // settled place, where that piece fades in within about 100 ms. The roll worlds keep the following camera.
  const cutAt = (i) => (line.pieces[i].x1 + line.pieces[i + 1].x0) / 2;
  const pieceAt = (x) => { const P = line.pieces; for (let i = 0; i < P.length - 1; i++) if (x < cutAt(i)) return i; return P.length - 1; };
  const camOf = (x, pos) => holdOf(pieceAt(x), x, pos);
  const vw = new Array(line.pieces.length).fill(0);
  const weightsOf = (x, dt) => {
    const P = line.pieces, i = pieceAt(x), roll = P[i].meta.era >= 5;
    for (let j = 0; j < P.length; j++) {
      const want = j === i || (roll && P[j].meta.era >= 5) ? 1 : 0;
      vw[j] = want ? Math.min(1, vw[j] + (dt > 0.2 ? 1 : dt / 0.1)) : 0;   // in over ~100 ms, out at once: never two plates
    }
    return vw;
  };
  const firstV = line.pieces.find((p) => p.meta.era >= 5), solace = line.pieces.find((p) => p.meta.id === 'showcase/joplin-solace');
  const model = line.pieces.find((p) => p.meta.kind === 'generated');
  if (index.noModel) { const sm = document.getElementById('sequelModel'); if (sm) sm.textContent = say('sequel.no_model'); }
  const barX = solace && model ? (solace.x1 + model.x0) / 2 : null;
  const BAR_OFF = 24;   // phones: where a sample parks the bar, this far past the left edge (see the sample swap)
  { root.style.setProperty('--line-px', `${Math.ceil(scrollSpan() + skySpan() + 40)}px`); layoutChanged(); }

  // eras along the line, as a 512 x 5 data texture; worlds change in the gaps between pieces, under the playhead
  (function paintEras() {
    for (let u = 0; u < 512; u++) {
      const x = (u / 511) * line.total, p = line.at(x), q = line.pieces[p.i - 1];
      let E = ERAS[p.meta.era], F = null, t = 0;
      if (q && x < p.x0 && q.meta.era !== p.meta.era) { F = ERAS[q.meta.era]; t = ease3(Math.min(1, Math.max(0, (x - q.x1) / Math.max(1, p.x0 - q.x1)))); }
      const col = (key) => { const a = E[key] || E.paper; if (!F) return a; const b = F[key] || F.paper; return a.map((v, j) => b[j] + (v - b[j]) * t); };
      const num = (key) => (F ? F[key] + (E[key] - F[key]) * t : E[key]);
      const put = (row, rgb, al) => { const o = (row * 512 + u) * 4; eraData[o] = rgb[0] * 255; eraData[o + 1] = rgb[1] * 255; eraData[o + 2] = rgb[2] * 255; eraData[o + 3] = Math.max(0, Math.min(255, al * 255)); };
      put(0, col('paper'), num('grain')); put(1, col('paper2'), num('tech') / 6); put(2, col('ink'), 0.6); put(3, col('roll'), 0); put(4, col('slot'), 0);
    }
    // the paper's own colour changes over several hundred pixels, not at one texel (design lane: a hard seam at 1827)
    for (const row of [0, 1]) { const src = eraData.slice(row * 2048, row * 2048 + 2048), K = [1, 2, 3, 4, 3, 2, 1];
      for (let u = 0; u < 512; u++) for (let c = 0; c < 3; c++) { let acc = 0, wt = 0; for (let j = -3; j <= 3; j++) { const v = Math.min(511, Math.max(0, u + j)); acc += src[v * 4 + c] * K[j + 3]; wt += K[j + 3]; } eraData[row * 2048 + u * 4 + c] = acc / wt; } }
  })();

  // ---- the timeline: true to scale from 1591 to the 1909 double bar, then a stub of the model's ink
  const ribbonBtns = [];
  const yearToPct = (y) => (y >= 1910 ? 94 : ((y - Y0) / (Y1 - Y0)) * 88 + 1);
  for (const rec of line.pieces) {
    const li = document.createElement('li'); if (rec.meta.kind === 'generated') li.className = 'after'; else if (yearToPct(rec.meta.year) > 87) li.className = 'by-bar';   // the year next to the double bar ends left of it
    const b = document.createElement('button'); b.type = 'button'; b.textContent = rec.meta.kind === 'generated' ? say('ribbon.after_1909') : String(rec.meta.year); if (rec.meta.kind === 'generated') b.title = say('ribbon.after_1909_title');
    b.setAttribute('aria-label', say('ribbon.button_aria', { title: titleOf(rec.meta), composer: who(rec.meta), year: yearLabel(rec.meta) })); b.tabIndex = rec.i === 0 ? 0 : -1;
    b.addEventListener('click', () => jump(rec.i));
    li.style.left = `${yearToPct(rec.meta.year || 1910)}%`;
    li.appendChild(b); el.ribbon.appendChild(li); ribbonBtns.push({ li, b, rec });
  }
  // labels: the current year always, then outwards in both directions only those clear of the last one shown
  // (design lane, 181641c: 1867 and 1875 collided while 1867 was current)
  const crowd = (cur = 0) => {
    // a label needs about 46 px of its own (a four-digit year in the mono face, and its gap): measured in pixels of this ribbon
    const rw = el.ribbon.offsetWidth || innerWidth * 0.9, thr = (46 / rw) * 100 * (innerWidth < 760 ? 1.3 : 1), at = (i) => (ribbonBtns[i].li.classList.contains('by-bar') ? 90 - ((7 + (ribbonBtns[i].li.offsetWidth || 34) / 2) / rw) * 100 : parseFloat(ribbonBtns[i].li.style.left)), show = new Set([cur]);
    for (const dir of [-1, 1]) { let last = at(cur); for (let i = cur + dir; i >= 0 && i < ribbonBtns.length; i += dir) if (Math.abs(at(i) - last) >= thr) { show.add(i); last = at(i); } }
    // phones: 'after 1909' sits at the right end; a current year that would run into it is left to the year block
    // and 'after 1909' is always drawn there (style.css), so it is never 'tight': a tight label takes no taps, and the
    // ribbon took the tap meant for the way into the model's samples (design QA of 0b9e3c6)
    if (innerWidth < 760) { const last = ribbonBtns.length - 1; if (cur !== last && at(cur) > 100 - (110 / rw) * 100) show.delete(cur); show.add(last);
      // a phone draws only the first year, the current one and 'after 1909' (style.css): the first is judged against the
      // current year alone, not against the years between that a phone never draws (design gate of d00e45a: at #at=1697
      // '1591' lost its place to '1611')
      if (cur !== 0) { if (Math.abs(at(0) - at(cur)) >= thr) show.add(0); else show.delete(0); } }
    ribbonBtns.forEach(({ li }, i) => li.classList.toggle('tight', !show.has(i)));
  };
  crowd();
  const progressPct = (x) => (model && x > barX ? 89 + 7 * Math.min(1, (x - barX) / Math.max(1, model.x1 - barX)) : yearToPct(Math.min(Y1, line.yearAt(x))));

  // ---- labels on the line: year and composer above each system, pinned while the system is on screen
  // a many-voice sample is drawn as a two-staff reduction of all its voices (tools/reduce-samples.py), and says so
  const modelCaption = (m) => (m.reducedFrom ? say('line.model_caption_voices', { n: m.reducedFrom }) : say('line.model_caption'));
  const labels = line.pieces.map((rec) => {
    const d = document.createElement('div'); d.className = 'sys-label' + (rec.meta.kind === 'generated' ? ' gen' : '') + (rec.meta.era === 5 ? ' v' : '');
    d.innerHTML = '<span class="sl-y"></span><span class="sl-w"></span><span class="sl-e"></span>';
    const prevEra = line.pieces[rec.i - 1]?.meta.era;
    const ERA_NOTE = { 1: say('line.era_note.1'), 2: say('line.era_note.2'), 5: say('line.era_note.5') };
    if (prevEra !== rec.meta.era && ERA_NOTE[rec.meta.era]) d.querySelector('.sl-e').textContent = ERA_NOTE[rec.meta.era];
    d.querySelector('.sl-y').textContent = yearLabel(rec.meta); d.querySelector('.sl-w').textContent = rec.meta.kind === 'generated' ? modelCaption(rec.meta) : say('line.sys_label', { composer: who(rec.meta), title: titleOf(rec.meta) });   // a share-alike credit is carried by the year block, on screen with the caption (it was printed twice at 1867)
    el.dom.appendChild(d);
    let run = null;
    if (rec.meta.era <= 4) { run = document.createElement('div'); run.className = `run-title era${rec.meta.era}`; run.textContent = titleOf(rec.meta); run.setAttribute('aria-hidden', 'true'); el.dom.appendChild(run); }
    return { d, rec, w: 0, run, cap: prevEra !== rec.meta.era && !!ERA_NOTE[rec.meta.era] };
  });

  // ---- an unengraved stretch (more than 60 years between two pieces): a mark in the gap, honest about what is missing
  const gapAt = line.pieces.findIndex((r, i) => i > 0 && (r.meta.year || 1910) - (line.pieces[i - 1].meta.year || 1910) > 60);
  const gapMark = gapAt > 0 ? (() => { const a = line.pieces[gapAt - 1].meta.year, b = line.pieces[gapAt].meta.year; const d = document.createElement('div'); d.className = 'gap-mark'; d.innerHTML = `<span>${say('line.gap_years', { from: a + 1, to: b - 1 })}</span><span>${say('line.gap_note')}</span>`; el.dom.appendChild(d); return { d, x: (line.pieces[gapAt - 1].x1 + line.pieces[gapAt].x0) / 2 }; })() : null;
  // the timeline's density strip: how many of the atlas's scores fall in each decade
  if (index.decades) {
    const svgNS = 'http://www.w3.org/2000/svg', strip = document.createElementNS(svgNS, 'svg'); strip.setAttribute('class', 'density'); strip.setAttribute('viewBox', '0 0 100 10'); strip.setAttribute('preserveAspectRatio', 'none'); strip.setAttribute('aria-hidden', 'true');
    const mx = Math.max(...Object.values(index.decades));
    for (const [d, n] of Object.entries(index.decades)) { const y = +d; if (y < Y0 - 9 || y > Y1) continue; const r = document.createElementNS(svgNS, 'rect'); const x0 = yearToPct(Math.max(Y0, y)), x1 = yearToPct(Math.min(Y1, y + 10)); const h = 1 + 9 * Math.sqrt(n / mx); r.setAttribute('x', x0.toFixed(2)); r.setAttribute('width', Math.max(0.2, x1 - x0 - 0.15).toFixed(2)); r.setAttribute('y', (10 - h).toFixed(2)); r.setAttribute('height', h.toFixed(2)); strip.appendChild(r); }
    // the strip's fill splits at the dark ground's edge (main loop sets the offset): ink on paper, light on the dark
    strip.insertAdjacentHTML('afterbegin', '<defs><linearGradient id="densG" gradientUnits="userSpaceOnUse" x1="0" x2="100" y1="0" y2="0"><stop offset="100%" class="d-ink"/><stop offset="100%" class="d-light"/></linearGradient></defs>');
    const st = strip.querySelectorAll('stop'); densStop = { a: st[0], b: st[1], o: '' };
    document.querySelector('.ribbon-track').appendChild(strip);
  }

  // ---- the 1909 keyboard: turned to face the tracker bar, one key per pitch lane of the roll, so the hole being read
  // and the key it plays sit on one line (design lane, a7c7b05: keys and holes could not be traced)
  const keys = (() => {
    const wrap = document.createElement('div'); wrap.className = 'keys'; wrap.setAttribute('aria-hidden', 'true');
    const BLACK = new Set([1, 3, 6, 8, 10]); let built = null; const byMidi = new Map(), lit = new Set();
    el.stage.appendChild(wrap);
    function build(p) {
      wrap.textContent = ''; byMidi.clear(); lit.clear(); built = p;
      const span = Math.max(1, p.hi - p.lo), lane = p.notes[0]?.rowH || 8;
      for (let m = p.lo; m <= p.hi; m++) {
        const k = document.createElement('i'), black = BLACK.has(m % 12), n0 = p.notes.find((n) => n.rowY != null);
        if (!n0) break;
        const y = n0.rowY + ((n0.midi - m) / span) * ((p.staffBot - p.staffTop + 12)) - p.yOff;   // the lane's centre, in the piece's frame
        k.className = black ? 'kb' : 'kw';
        k.style.top = `${(y - lane * 0.5).toFixed(1)}px`; k.style.height = `${lane.toFixed(1)}px`;
        wrap.appendChild(k); byMidi.set(m, k);
      }
    }
    return { wrap, update(on, p, sx, dy, show) {
      wrap.style.opacity = show ? '1' : '0'; if (!show || !p || p.yOff == null || !p.notes.some((n) => n.rowY != null)) return;
      if (built !== p) build(p);
      wrap.style.transform = `translate3d(${(sx - 10).toFixed(1)}px,${(p.yOff + dy).toFixed(1)}px,0) translateX(-100%)`;
      for (const m of lit) if (!on.has(m)) { byMidi.get(m)?.classList.remove('on'); lit.delete(m); }
      for (const m of on) if (!lit.has(m)) { const k = byMidi.get(m); if (k) { k.classList.add('on'); lit.add(m); } }
    } };
  })();

  // ---- data: the first piece now, the rest after the first move or a moment of reading
  let view = null, firstDom = null; const pending = [];
  async function fillPiece(rec, P) {
    line.fill(rec, P);
    const yOff = bandY() - (rec.staffTop + rec.staffBot) / 2;
    rec.yOff0 = yOff;
    if (rec.i === 0 && !view) {
      firstDom = document.createElement('div'); firstDom.className = 'first-sys';
      firstDom.innerHTML = P.svg; const s = firstDom.querySelector('svg'); s.setAttribute('width', rec.w); s.setAttribute('height', rec.h);
      firstDom.style.cssText = `position:absolute;left:0;top:${yOff}px;color:${css(ERAS[rec.meta.era].ink)};transform:translate3d(${rec.x0 - camOf(start(), 0)}px,0,0)`;
      el.dom.appendChild(firstDom);
      requestAnimationFrame(() => performance.mark('first-system'));
    }
    rebuildSchedule();
    if (view) await view.addPiece(rec, yOff); else pending.push([rec, yOff]);
  }
  // ---- the model's ten samples: the final report's list (a), the first ten coherent pieces, unselected (director's
  // ruling 2026-11-25; Amendment 2: every page shows list (a) first); step through all of them (owner, 2026-11-24). Each step swaps the
  // model's piece in place (layout, engraving, roll, sound); the line before it does not move.
  const samples = index.samples || [];
  let sampleK = model ? samples.findIndex((x) => x.id === model.meta.id) : -1;
  const modelScale = model ? model.meta.scale || 1 : 1, modelH0 = model ? model.h : 1;
  // the line's length is reserved for the widest sample once, so a swap never changes the page's height (a shorter
  // line left the page scrolled past its end for a frame, and the stage let go)
  if (model && samples.length) {
    const fitW = (S) => S.vb[0] * line.k * Math.min(modelScale, modelH0 / (S.vb[1] * line.k));
    const maxW = Math.max(model.w, ...samples.filter((S) => !S.unreadable).map(fitW));
    line.total = Math.max(line.total, model.x0 + maxW);
    { root.style.setProperty('--line-px', `${Math.ceil(scrollSpan() + skySpan() + 40)}px`); layoutChanged(); }
  }
  const sampleUI = (() => {
    if (!model || samples.length < 2) return null;
    const d = document.createElement('div'); d.className = 'samples'; d.setAttribute('role', 'group'); d.setAttribute('aria-label', say('samples.group_aria'));
    d.innerHTML = `<span class="sp-head">${say('samples.what_the_model_wrote')}</span><button type="button" class="sp-prev" aria-label="${say('samples.prev_aria')}">${say('samples.prev_glyph')}</button><span class="sp-n" aria-live="polite"></span><button type="button" class="sp-next" aria-label="${say('samples.next_aria')}">${say('samples.next_glyph')}</button><span class="sp-note"><span class="sp-long">${say('samples.note_long')}</span><span class="sp-short sp-lead">${say('samples.note_short')}</span><span class="sp-link">${say('samples.note_link')}</span></span>`;
    d.style.transform = 'translate3d(-200vw,0,0)'; el.stage.appendChild(d);   // out of the screen until it is first shown
    const note0 = d.querySelector('.sp-note').innerHTML;
    // each note on the card is one whole clause from the table (the count picks the key: Spanish 'compás' / 'compases')
    const part = (long, short) => `${say('samples.part_sep')}<span class="sp-red sp-long">${long}</span><span class="sp-red sp-short">${short}</span>`;
    // the note's links take a tap only once the card has held still for 300 ms (gate of 475cce2: while the card glided in
    // after 'after 1909' a tap meant for Next landed on 'hear them and how they compare', behind it, and left the page
    // for ./experiment/): a move of more than 2 px within 300 ms, or any change of its width, note or heading, starts the
    // wait again. A slower creep (the tail of its ease in the 2D tier, a few px a second) cannot slide a link under a finger
    // in a tap's 0-160 ms, so the place it is measured from moves on every 300 ms (from one fixed place, that tail kept the
    // links off for 5 s at 1280 x 720)
    let sig = '', sx = 0, sy = 0, at = 0, stillAt = 0, live = false;
    const hold = (now) => { stillAt = now; live = false; d.classList.add('unsettled'); for (const a of d.querySelectorAll('a[href]')) a.tabIndex = -1; };
    const settle = (x, y, s, now) => {
      if (s !== sig || Math.abs(x - sx) > 2 || Math.abs(y - sy) > 2) { sig = s; sx = x; sy = y; at = now; hold(now); return; }
      if (now - at >= 300) { sx = x; sy = y; at = now; }
      if (!live && now - stillAt >= 300) { live = true; d.classList.remove('unsettled'); for (const a of d.querySelectorAll('a[href]')) a.removeAttribute('tabindex'); } };
    const off = () => { sig = ''; };
    const label = () => { d.querySelector('.sp-n').textContent = say('samples.counter', { k: sampleK + 1, n: samples.length });
      const S = samples[sampleK]; d.querySelector('.sp-note').innerHTML = note0 + (S && S.reducedFrom ? part(say('samples.reduced_long', { n: S.reducedFrom }), say('samples.reduced_short', { n: S.reducedFrom })) : '')
        // what the model wrote, said as it is (design QA of b4e82a8: sample 2 ends after two bars; sample 9's long bars)
        + (S && S.longBars ? (() => { const one = S.longBars.voices === 1, v = { voices: S.longBars.voices, ratio: S.longBars.ratio };
          return part(say(one ? 'samples.longbars_long_one' : 'samples.longbars_long_many', v), say(one ? 'samples.longbars_short_one' : 'samples.longbars_short_many', v)); })() : '')
        + (S && S.whole && !S.longBars ? (() => { const sec = S.end_ms < 10000 ? (S.end_ms / 1000).toFixed(1) : String(Math.round(S.end_ms / 1000));
          const v = { bars: S.bars, sec: LANG === 'es' ? sec.replace('.', ',') : sec };   // 9.3 / 9,3 (toFixed's digit kept)
          return part(say(S.bars === 1 ? 'samples.whole_long_one' : 'samples.whole_long_many', v), say('samples.whole_short', v)); })() : ''); ver += 1; hold(performance.now()); };
    // the card's width: the screen's, less its left; where its text then reaches down to the sound control (a note a line
    // longer: 1280 after 1909, 'this is the whole piece'), it stops left of the control and wraps taller instead, so no
    // sample's note ever runs under it (measured once per note, size and 16 px of the card's left)
    let ver = 0, fitKey = '', mwSet = '';
    const fit = (sx0, top) => { let mw = Math.round(W - sx0 - 24);
      if (!mobile()) { const key = `${ver}|${W}|${H}|${Math.round(sx0 / 16)}|${Math.round(top / 16)}`;
        if (key !== fitKey) { fitKey = key; d.classList.remove('brief'); d.style.maxWidth = `${mw}px`; mwSet = ''; const h = d.offsetHeight, sb = document.querySelector('.sound')?.getBoundingClientRect();
          const meets = !!(sb && sb.width && top - 8 + h > sb.top - 10 && sx0 + mw > sb.left - 16);
          fit.mw = meets ? Math.max(240, Math.round(sb.left - 16 - sx0)) : mw;
          // less than the card's 240 px beside the control (1280 x 720, the card beside the double bar at x 882, the control at
          // 950: design's 9ccc7dc MAJOR, the card over 'Turn the sound on'): the card keeps its width and the sound prompt
          // gives way while the card is on (.under-card; the bar's sound icon stays, as at world V's edge)
          const under = meets && sb.left - 16 - sx0 < 240; if (under) fit.mw = mw;
          el.sound.parentElement.classList.toggle('under-card', under);
          // at that width the card may then run down onto the timeline (the Spanish note, 1280 x 720: six lines over the
          // histogram and two years' buttons): it takes the phones' short notes instead (.brief)
          d.style.maxWidth = `${fit.mw}px`; mwSet = fit.mw;
          const tl = Math.min(...[document.querySelector('svg.density'), document.querySelector('.ribbon')].map((e) => { const r = e && e.getBoundingClientRect(); return r && r.height ? r.top : H; }));
          if (top - 8 + d.offsetHeight > tl - 10) d.classList.add('brief'); }
        mw = fit.mw; }
      else if (W <= 380) { const key = `m|${ver}|${W}|${H}|${Math.round(top / 8)}`;   // narrow phones: the card ends 10 px left of the dial it would cover (design's 320 triage, 2026-11-28: CARD and BLOCKED, the dial half under the card)
        if (key !== fitKey) { fitKey = key; d.style.maxWidth = `${mw}px`; mwSet = ''; const h = d.offsetHeight, sb = document.querySelector('.sound')?.getBoundingClientRect();
          fit.mw = sb && sb.width && top - 8 + h > sb.top - 10 && sx0 - 12 + mw > sb.left - 10 ? Math.max(180, Math.round(sb.left - 10 - (sx0 - 12))) : mw; }   /* the card is border-box from sx0 - 12 (its -12 px margin): mw is its whole width */
        mw = fit.mw; }
      if (mwSet !== mw) { mwSet = mw; d.style.maxWidth = `${mw}px`; } };
    label();
    const tx = document.createElement('div'); tx.className = 'sample-text'; tx.setAttribute('aria-live', 'polite'); tx.style.transform = 'translate3d(-200vw,0,0)'; el.stage.appendChild(tx);
    const showText = (S) => {
      tx.classList.toggle('on', !!S); if (!S) return;
      tx.innerHTML = `<p class="st-h">${say('samples.unreadable_head')}</p><p class="st-s">${say('samples.unreadable_long', { voices: S.voices })}</p><p class="st-m">${say('samples.unreadable_short', { voices: S.voices })}</p><pre></pre>`;   /* .st-m: the phone's shorter text, which fits the strip */
      // the opening is cut at a whole token (a space, a line end, or else a barline), never mid-word, with no trailing
      // punctuation before one '…' (director via design, 2026-11-25); screen readers get the whole opening
      const abc = S.abcHead.split('\n').filter((l) => !/^[XLKV]:/.test(l)).join('\n'), pre = tx.querySelector('pre');
      pre.setAttribute('aria-hidden', 'true'); pre.textContent = cutWords(abc, 260);
      const sr = document.createElement('span'); sr.className = 'sr-only'; sr.textContent = abc; pre.after(sr);
    };
    d.querySelector('.sp-prev').addEventListener('click', () => showSample(sampleK - 1));
    d.querySelector('.sp-next').addEventListener('click', () => showSample(sampleK + 1));
    return { d, label, showText, tx, fit, settle, off };
  })();
  let swapping = false;
  async function showSample(k) {
    if (!model || !samples.length || swapping || !root.classList.contains('line-ready')) return; swapping = true;   // not while the line is still loading
    const t0s = performance.now();
    try {
      k = (k + samples.length) % samples.length; const S = samples[k];
      sampleK = k; sampleUI?.label(); if (sky) sky.sampleK = k;
      if (S.unreadable) {   // the studio could not read this one as music: the strip is cleared and its text is shown
        if (view && view.removePiece) view.removePiece(model);
        if (sky && sky.thumbs) sky.thumbs.delete(model);
        model.notes = []; rebuildSchedule(); if (view && view.rebuildGlows) { view.rebuildGlows(); view.rebuildSlots(); }
        sampleUI?.showText(S); scrollToPos(Math.max(model.x0 + 4, model.map[0][1] - 6) - start()); resync(model.T0);   /* inside the model's piece, at its first note */ return;
      }
      sampleUI?.showText(null);
      const P = await fetchJSON(`${DATA}line/${S.n}.json`);
      const meta = model.meta; meta.vb = S.vb; meta.end_ms = S.end_ms; meta.id = S.id; meta.reducedFrom = S.reducedFrom;
      { const L = labels.find((q) => q.rec === model); if (L) { L.d.querySelector('.sl-w').textContent = modelCaption(meta); L.w = 0; } }
      // the same fit as the rest of the line: a tall sample (many voices) is fitted to the line's height
      meta.scale = Math.min(modelScale, modelH0 / (S.vb[1] * line.k));   // never taller than the first sample's strip (a 20-staff sample is fitted to it)
      model.k = line.k * meta.scale; model.w = S.vb[0] * model.k; model.h = S.vb[1] * model.k;
      model.x1 = model.x0 + model.w; model.T1 = model.T0 + S.end_ms; line.totalT = model.T1;   // line.total stays reserved
      if (view && view.removePiece) view.removePiece(model);
      if (sky && sky.thumbs) sky.thumbs.delete(model);
      model.ready = false; model.notes = []; model.inkTop = null;
      await fillPiece(model, P);
      if (view && view.rebuildGlows) { view.rebuildGlows(); view.rebuildSlots(); }
      // at its first note, or further on so the bar stands where the night's heading fits beside it (design QA HC9: the
      // heading, whole or gone, was gone in six sample states at 1440): the bar at 0.36 W - 100 px; on a phone wholly off the
      // left edge, its thick rule and the night's torn edge (drawn to bar + 15 px, torn 4.5 px either way) with them: at
      // -10 a 4.5 px vermilion sliver and the tear stood at the edge in every sample state (design gate of d00e45a), and
      // the night block sat 13 px off its 22 px place (nightOff = bar + 46 - 22)
      scrollToPos(Math.max(model.x0 + 4, model.map[0][1] - 6, barX != null ? barX + W * PH() - (mobile() ? -BAR_OFF : W * 0.36 - 100) : 0) - start()); resync(model.T0);
    } catch (e) { console.error('sample swap', e); window.__swapErr = String(e && e.stack || e); } finally { swapping = false; window.__swapMs = Math.round(performance.now() - t0s); }
  }
  // the clef column of a piece (its clefs, key and metre kept at the left edge while it plays): cut once from the
  // piece's own raster tile into a small canvas, ink and paper halo baked in. (As live SVG with drop-shadows it cost
  // about 60 ms of paint a frame: measured with ?perf.)
  function makeClefCol(rec) {
    if (rec.clefCol || rec.meta.era > 4 || !rec.notes.length || !rec.rtiles || !rec.rtiles.length) return;
    const t = rec.rtiles[0], firstX = Math.min(...rec.notes.map((n) => n.x - n.w * 0.6)) - rec.x0, cw = Math.max(30 * rec.k, firstX - 4 * rec.k);
    const r = t.canvas.width / t.w, c = document.createElement('canvas'), pad = 8;
    c.width = Math.ceil((cw + pad * 2) * r); c.height = Math.ceil(rec.h * r);
    const g = c.getContext('2d'), ink = css(ERAS[rec.meta.era].ink), paper = css(ERAS[rec.meta.era].paper);
    const glyph = document.createElement('canvas'); glyph.width = Math.ceil(cw * r); glyph.height = c.height;
    const gg = glyph.getContext('2d'); gg.drawImage(t.canvas, 0, 0, glyph.width, glyph.height, 0, 0, glyph.width, glyph.height); gg.globalCompositeOperation = 'source-in'; gg.fillStyle = ink; gg.fillRect(0, 0, glyph.width, glyph.height);
    // an opaque paper ground behind the clefs, feathered on its right over 12 px, so notes passing under do not show
    // through as ghosts (design QA HM7)
    // the ground and the halo on a canvas of their own, shown only once the piece's start has left the screen and notes
    // pass under the column; while the start is on screen the column lies over its own clefs and needs none (a flat
    // cream patch over the litho's tinted stone, design gate of 6c0e1f0)
    const cg = document.createElement('canvas'); cg.width = c.width; cg.height = c.height; const gg2 = cg.getContext('2d');
    { const gr = gg2.createLinearGradient((cw + pad - 4) * r, 0, (cw + pad * 2) * r, 0); gr.addColorStop(0, paper); gr.addColorStop(1, 'rgba(0,0,0,0)'); gg2.fillStyle = paper; gg2.fillRect(0, 0, (cw + pad - 4) * r, cg.height); gg2.fillStyle = gr; gg2.fillRect((cw + pad - 4) * r, 0, (pad + 4) * r, cg.height); }
    gg2.shadowColor = paper; gg2.shadowBlur = 5 * r; for (let k = 0; k < 3; k++) gg2.drawImage(glyph, pad * r, 0);
    g.drawImage(glyph, pad * r, 0);
    const css0 = `top:${rec.yOff0}px;width:${(cw + pad * 2).toFixed(1)}px;height:${rec.h.toFixed(1)}px;left:${-pad}px`;
    cg.className = 'clefcol clefcol-g'; cg.setAttribute('aria-hidden', 'true'); cg.style.cssText = css0;
    c.className = 'clefcol'; c.setAttribute('aria-hidden', 'true'); c.style.cssText = css0;
    el.dom.appendChild(cg); el.dom.appendChild(c); rec.clefCol = { col: c, ground: cg, w: cw };
  }
  let sched = [];
  function rebuildSchedule() { sched = line.pieces.flatMap((p) => p.notes.map((n) => ({ p, n, T: p.T0 + n.on }))).sort((a, b) => a.T - b.T); }

  // ---- state
  let lastX = null;
  let T = 0, carry = false, ctxStart = 0, Tstart = 0, cursor = 0, userUntil = 0, cur = -1, lastPlayX = null, lightS = 0, going = false;
  let lenis = null;
  if (!/[?&]nolenis\b/.test(location.search)) import('lenis').then(({ default: Lenis }) => { lenis = new Lenis({ lerp: 0.085, smoothWheel: false });   /* wheel and trackpad scroll natively (Lenis's own wheel scrolling let fixed layers jump 3 to 13 px in a frame: measured, design lane 8fcda33); Lenis only animates jumps */ });   /* ?nolenis: native scrolling, for tests */
  // layout reads are cached: reading a rect after the frame's style writes forced a full layout several times a frame
  // (measured with ?perf: 46 ms of script per frame at 1440 px before this)
  const journeyTop = () => (jTop == null ? (jTop = el.journey.getBoundingClientRect().top + scrollY) : jTop);
  let frameSY = null;
  const posNow = () => Math.max(0, Math.min(span(), ((frameSY ?? scrollY) - journeyTop()) * SPEED));
  const scrollToPos = (pos) => { const y = journeyTop() + pos / SPEED; if (lenis) lenis.scrollTo(y, { immediate: true, force: true }); else scrollTo(0, y); };

  function jump(i) {
    const p = line.pieces[i]; if (!p) return;
    // the model's music on a phone: at its first note, or further on so the double bar is wholly off the left edge (as a
    // sample swap parks it; design gate of d00e45a: the first sample, opened from the timeline, left the bar at -8 px)
    const pos = Math.max(p.map[0][1] - start() + 1, p === model && mobile() && barX != null ? barX + W * PH() + BAR_OFF - start() : -Infinity);
    if (lenis) lenis.scrollTo(journeyTop() + pos / SPEED, { duration: 1.6, easing: (t) => 1 - Math.pow(1 - t, 4), force: true }); else scrollToPos(pos);
    userUntil = performance.now() + 1700;
    resync(p.T0);
  }
  function resync(at) { sound.hush(0.12); T = at; Tstart = at; ctxStart = sound.now + 0.09; cursor = 0; while (cursor < sched.length && sched[cursor].T < at - 1) cursor++; }

  const setSoundLabel = () => {
    const v = (cur >= 0 ? line.pieces[cur].meta.era : 1) >= 5;
    el.l1.textContent = say(sound.on ? 'sound.l1_on' : 'sound.l1_off');
    el.l2.textContent = say(sound.on ? (v ? 'sound.l2_on_roll' : 'sound.l2_on') : v ? 'sound.l2_off_roll' : 'sound.l2_off');

    edgeBox = null; barItems = null; rowBox = null; frame.qW = 0;   // the label's width changed: measure the control (and the question's span) again
    setIntroLabel();
  };
  // the opening's sound invitation reads as the line's sound is heard (a function, looked up when called: setSoundLabel
  // runs from the piece's change too)
  function setIntroLabel() {
    const b = document.getElementById('introSound'), t = b && b.querySelector('span'); if (!t) return;
    if (t.dataset.off == null) t.dataset.off = t.textContent;
    const on = sound.on && !(window.MTSound && MTSound.muted);
    if (b.classList.contains('on') === on) return;
    b.classList.toggle('on', on);
    t.textContent = on ? `${say('sound.l1_on')} · ${say('sound.l2_on')}` : t.dataset.off;
  }
  async function toggleSound() {
    if (sound.on) { sound.stop(); carry = false; el.sound.setAttribute('aria-pressed', 'false'); setSoundLabel(); return; }
    el.sound.setAttribute('aria-pressed', 'true');
    await sound.start(); setSoundLabel();
    const p = line.at(start() + posNow());
    sound.setEra(p.meta.era);
    await sound.prepare(p);
    carry = true; dwellAt = performance.now();
    resync(line.tOfX(start() + posNow()));
  }
  el.sound.addEventListener('click', toggleSound);
  // the opening's sound invitation (design's ruling, 2026-11-29) is the same switch as the bar's: off, a press starts the
  // line's music; heard, it reads 'Sound on · scroll to steer, press to stop' and a press stops it; muted by the bar's
  // control or M while the line plays, it reads as off again and a press unmutes
  const introSound = document.getElementById('introSound');
  if (introSound) {
    introSound.addEventListener('click', () => { const muted = window.MTSound && MTSound.muted; if (muted) MTSound.setMuted(false); if (!sound.on || !muted) toggleSound(); });   // a press to hear is a request for sound: it unmutes too
    if (window.MTSound && MTSound.on) MTSound.on(() => setIntroLabel());
    // its one pulse (style.css) once a visit, for a reader who has not acted yet: none under reduced motion, and the
    // first press, key or wheel calms it
    let fresh = true; try { fresh = !sessionStorage.getItem('mt-intro-cue'); sessionStorage.setItem('mt-intro-cue', '1'); } catch { /* no storage: the cue each load */ }
    if (fresh && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
      introSound.classList.add('cue');
      const calm = () => { introSound.classList.remove('cue'); for (const t of ['pointerdown', 'keydown', 'wheel']) removeEventListener(t, calm, true); };
      for (const t of ['pointerdown', 'keydown', 'wheel']) addEventListener(t, calm, { capture: true, passive: true });
    }
  }
  // the site's sound control at the right end of the bar, after the doors (design spec 3.4 section 11)
  // the language picker keeps the place (design spec: /es/<path> and /<path>, the same hash, e.g. #at=1750): each code's
  // link takes the page's hash at the moment it is used; with no script it is a plain link to the twin's top
  for (const a of document.querySelectorAll('.lang-code[data-lang]:not(.lang-cur), .lang-one')) {
    const base = a.getAttribute('href'); const keep = () => a.setAttribute('href', base + location.hash);
    for (const ev of ['pointerdown', 'focus', 'click', 'mouseenter']) a.addEventListener(ev, keep);
  }
  // the Menu under 520 px: the doors in a sheet under the bar, the picker its last row; Escape and an outside tap close it,
  // focus goes into it when it opens and back to Menu when it closes
  { const btn = document.getElementById('menuBtn'), sheet = document.getElementById('menuSheet');
    if (btn && sheet) {
      const set = (open, back = true) => {
        if (open) { const b = document.querySelector('.bar').getBoundingClientRect(); sheet.style.setProperty('--menu-top', `${Math.round(b.bottom)}px`); }
        sheet.hidden = !open; btn.setAttribute('aria-expanded', String(open));
        if (open) sheet.querySelector('a')?.focus(); else if (back) btn.focus();
      };
      btn.addEventListener('click', () => set(sheet.hidden));
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !sheet.hidden) { e.stopPropagation(); set(false); } }, true);
      document.addEventListener('pointerdown', (e) => { if (!sheet.hidden && !sheet.contains(e.target) && !btn.contains(e.target)) set(false, false); }, true);
      sheet.addEventListener('click', (e) => { if (e.target.closest('a[href^="#"]')) set(false, false); });
      matchMedia('(min-width: 520px)').addEventListener('change', (e) => { if (e.matches && !sheet.hidden) set(false, false); });
    } }
  if (window.MTSound && window.MTSound.control) { const c = window.MTSound.control({ narrow: '(max-width:519px)' }); c.classList.add('mt-sound-slot');   /* one 44 px button under 520, where the doors go into the Menu (design's picker spec, 53516e2) */ { const bar = document.querySelector('.bar'); bar.insertBefore(c, bar.querySelector('.mt-theme')); }   /* before the theme switch, the bar's last control (design's theme spec, 2026-11-30) */
    window.MTSound.on((l) => { if (l === 0 && sound.on && window.MTSound.muted) { /* muted from the control: keep the line's state, the bus is silent */ } }); }

  // ---- the sky: a 2D canvas under the stage; the doors move into it (in the static tier they stay in the page)
  let sky = null, skyLoading = false, skyOn = false;
  const skyCanvas = document.createElement('canvas'); skyCanvas.className = 'sky-canvas'; skyCanvas.setAttribute('aria-hidden', 'true');
  el.stage.insertBefore(skyCanvas, el.canvas);
  const skyLayer = document.createElement('div'); skyLayer.className = 'sky-layer'; el.stage.appendChild(skyLayer);
  const doors = $('#doors');
  if (doors) {
    const copy = document.createElement('div'); copy.className = 'sky-copy';
    copy.innerHTML = `<p class="sky-h">${say('sky.heading')}</p><p class="sky-s">${say('sky.body')}</p>`;
    skyLayer.append(copy);   // the doors have their own screen after the journey (owner, 2026-11-24: the ending was cramped)
  }
  async function ensureSky() {
    if (sky || skyLoading) return; skyLoading = true;
    const { Sky } = await import('./sky.js');
    const s = new Sky(skyCanvas, line); s.resize(W, H);
    try { await s.load(`${DATA}sky.bin`, `${DATA}sky.json`, DATA); } catch (e) { console.warn('sky', e); }
    s.sampleK = sampleK; sky = s; if (DEBUG) { window.__sky = s; window.__sound = sound;
      // the level leaving the site's sound bus (after its volume and mute), for the stars check (tools/sky-clicks.mjs)
      window.__level = () => { const o = window.MTSound && MTSound.output(); if (!o) return 0; if (!o.__an) { o.__an = o.context.createAnalyser(); o.connect(o.__an); } const a = new Float32Array(o.__an.fftSize); o.__an.getFloatTimeDomainData(a); let q = 0; for (const v of a) q += v * v; return Math.sqrt(q / a.length); }; }
    const fillLand = () => { const M = s.modelPts; if (!M) return setTimeout(fillLand, 300); const ys = M.filter((m) => m.placed).map((m) => m.medianYear).sort((a, b) => a - b); if (!ys.length) return;
      const near = (y0, y1) => ys.filter((y) => y >= y0 && y < y1).length, mid = near(1750, 1880), late = near(1880, 1910), early = near(0, 1750);
      const h = document.querySelector('.sky-copy .sky-h'); if (h) h.insertAdjacentHTML('afterend', `<p class="sky-land">${say('sky.land', { mid, late, early })}${mid >= 6 ? say('sky.land_mostly') : ''}</p>`); };
    fillLand();
  }
  // ---- the stars that play (owner, 2026-11-24): hover shows what a star is; a click or tap plays its opening
  const tip = document.createElement('div'); tip.className = 'sky-tip'; tip.setAttribute('role', 'status'); el.stage.appendChild(tip);
  const noteShards = new Map();
  const starInfo = (h) => {
    const N = sky && sky.names; if (!h) return null;
    if (h.model != null) { const m = sky.modelPts[h.model]; return { t: say('sky.tip.model_title', { n: h.model + 1 }), w: say('sky.tip.model_what'), y: m.nnYears ? say('sky.tip.model_years', { min: Math.min(...m.nnYears), max: Math.max(...m.nnYears) }) : '', play: true }; }
    if (!N) return null; const i = h.i;
    return { t: N.title[i] || say('sky.tip.untitled'), w: td('composers[composer[i]] (atlas data)', N.composers[N.composer[i]] || ''), y: N.year[i] ? say('sky.tip.by_year', { year: N.year[i] }) : '', play: !!N.plays[i], open: !!N.open[i] };
  };
  // every click on the map answers (owner, 2026-11-25: most clicks did nothing): it lands on the nearest point that
  // plays within a generous radius; where none is that close, the point's card says why it is silent and offers the
  // nearest one that plays
  const playR = () => (matchMedia('(pointer: coarse)').matches ? 44 : 22);
  async function playStar(h) {
    if (!h) return;
    if (!sound.ctx || !sound.on) { await sound.start(); el.sound.setAttribute('aria-pressed', 'true'); setSoundLabel(); }
    else if (window.MTSound && MTSound.muted) MTSound.setMuted(false);   // a click to hear is a request for sound
    let notes = [];
    if (h.model != null) {
      const S = samples[h.model]; if (!S || S.unreadable) return;
      const P = await fetchJSON(`${DATA}line/${S.n}.json`); notes = P.notes.filter((x) => x[1] < 9000).map((x) => [x[1], x[2] - x[1], x[3]]);
    } else {
      const k = Math.floor(h.i / 200); if (!noteShards.has(k)) noteShards.set(k, fetchJSON(`${DATA}sky-notes/${k}.json`));
      notes = (await noteShards.get(k))[String(h.i)] || [];
    }
    if (!notes.length) return;
    { const lead = Math.min(...notes.map(([on]) => on)); if (lead > 0) notes = notes.map(([on, du, m]) => [on - lead, du, m]); }   // an opening rest is skipped: the first note sounds at once (109 stars began with 0.8 s or more of silence)
    const piece = { P: { voice: 'piano' }, notes: notes.map(([, , m]) => ({ staff: 1, midi: m })), staves: 1 };
    sound.setEra(5); await sound.prepare(piece); sound.hush(0.05);
    const t0 = sound.now + 0.06;
    for (const [on, du, m] of notes) sound.note(piece, { staff: 1, midi: m }, t0 + on / 1000, Math.min(1.6, du / 1000), 0.6);
    if (sky) { sky.playing = h; clearTimeout(playStar.t); playStar.t = setTimeout(() => { if (sky) sky.playing = null; }, Math.max(...notes.map(([on, du]) => on + du)) + 300); }
  }
  const showTip = (h, info, pin = false) => {
    if (!h || !info) { tip.classList.remove('on', 'card'); return; }
    tip.innerHTML = `<b></b><span class="tw"></span><span class="ty"></span><span class="tp"></span>`;
    tip.querySelector('b').textContent = info.t; tip.querySelector('.tw').textContent = info.w; tip.querySelector('.ty').textContent = info.y;
    tip.querySelector('.tp').textContent = say(info.play ? (h === sky?.playing ? 'sky.tip.playing' : matchMedia('(pointer: coarse)').matches ? 'sky.tip.tap' : 'sky.tip.click') : 'sky.tip.silent');
    tip.classList.toggle('model', h.model != null); tip.classList.add('on'); tip.classList.remove('card');
    if (!info.play && info.alt && pin) {   // after a click: the nearest point that plays, one tap away (the card stays until the next click)
      const b = document.createElement('button'); b.type = 'button'; b.className = 'talt'; const ai = starInfo(info.alt);
      b.textContent = ai.w ? say('sky.tip.nearest', { title: ai.t, composer: ai.w }) : say('sky.tip.nearest_nocomposer', { title: ai.t });
      b.addEventListener('click', () => { sky.hover = info.alt; showTip(info.alt, starInfo(info.alt)); playStar(info.alt); window.__skyLast = { kind: 'play', i: info.alt.i, via: 'card' }; });
      tip.appendChild(b); tip.classList.add('card');
    }
    tip.style.transform = `translate3d(${Math.min(W - 280, h.x + 14).toFixed(0)}px,${Math.max(70, h.y - 18).toFixed(0)}px,0)`;
  };
  // what a click at a point would answer with: the point that plays, or the silent point's card (with its neighbour)
  const answerAt = (x, y) => {
    const p = sky.pick(x, y, { play: playR() }); if (p) return { h: p, info: starInfo(p) };
    const h = sky.pick(x, y) || sky.near(x, y, playR()); if (!h) return null;
    const info = starInfo(h); if (info && !info.play) info.alt = sky.near(h.x, h.y, 260, (i) => sky.names && sky.names.plays[i]);
    return { h, info };
  };
  addEventListener('pointermove', (e) => { if (!sky || !skyOn || e.pointerType === 'touch') return; if (tip.classList.contains('card') || (e.target.closest && e.target.closest('a, button'))) return; const a = answerAt(e.clientX, e.clientY); sky.hover = a ? a.h : null; showTip(a && a.h, a && a.info); el.stage.style.cursor = a ? 'pointer' : ''; }, { passive: true });
  addEventListener('click', (e) => { if (!sky || !skyOn || (e.target.closest && e.target.closest('a, button, .sky-tip'))) return; const a = answerAt(e.clientX, e.clientY);
    if (!a || !a.info) { window.__skyLast = { kind: 'none' }; showTip(null); return; }
    sky.hover = a.h; showTip(a.h, a.info, true);
    if (a.info.play) { playStar(a.h); window.__skyLast = { kind: 'play', i: a.h.i, model: a.h.model }; } else window.__skyLast = { kind: 'card', i: a.h.i, alt: a.info.alt ? a.info.alt.i : null };
  });
  // each door's picture, made from the page's own material once the sky has loaded
  function doorPictures() {
    if (!doors || doorPictures.done || !sky || !sky.field || !line.pieces[0].rtiles) return; doorPictures.done = true;
    const pic = (draw) => { const c = document.createElement('canvas'); c.width = 720; c.height = 450; const g = c.getContext('2d'); draw(g, c); return c.toDataURL('image/jpeg', 0.86); };
    const p0 = line.pieces[0], t0 = p0.rtiles[0];
    // a picture's right edge falls between notes, never through one (design QA M14: the Experiment card cut its staff)
    const cut = (rec, want, maxW) => {
      // always at a barline, the one nearest the card's own shape (design QA HC6, M14: a barline anywhere past 40% left the
      // right quarter blank, and the fallback cut between notes split a beam); a measure's x is its first note's, so the
      // cut stands just left of that note's head, never through it
      const lim = Math.min(maxW, want * 2);
      const at = (rec.P.measures || []).map(([, t]) => { const x = Line.xOfT(rec, t) - rec.x0, firsts = rec.notes.filter((n) => Math.abs(n.on - t) < 2);
        return (firsts.length ? Math.min(...firsts.map((n) => n.x - rec.x0 - n.w * 0.6)) : x) - 6; }).filter((x) => x > want * 0.3 && x <= lim);
      if (at.length) return at.reduce((a, b) => (Math.abs(b - want) < Math.abs(a - want) ? b : a));
      return Math.min(lim, rec.notes.length ? Math.max(...rec.notes.map((n) => n.x - rec.x0 + n.w + 8)) : lim); };   // no barline in reach: the whole of what the tile holds
    const imgs = {
      listen: pic((g) => { g.fillStyle = css(ERAS[1].paper); g.fillRect(0, 0, 720, 450); const cw = cut(p0, p0.h * 1.1 * 680 / 450, t0.w), sc = Math.min(450 / (p0.h * 1.1), 680 / cw); g.drawImage(t0.canvas, 0, 0, cw * (t0.canvas.width / t0.w), t0.canvas.height, (720 - cw * sc) / 2, (450 - p0.h * sc) / 2, cw * sc, p0.h * sc); }),   /* centred, to the card's shape */   // fits the frame (a phone cut the score)
      explore: pic((g) => { g.fillStyle = '#0c101a'; g.fillRect(0, 0, 720, 450);   // the whole map, from its own box (a centre crop showed only a fringe once the box moved)
        const f = sky.field, d = f.width / sky.w, [bx, by, bw, bh] = sky.box(), pad = 10, sw = (bw + pad * 2) * d, sh = (bh + pad * 2) * d, sc = Math.min(700 / sw, 430 / sh);
        g.globalCompositeOperation = 'lighter'; for (let k = 0; k < 3; k++) g.drawImage(f, (bx - pad) * d, (by - pad) * d, sw, sh, (720 - sw * sc) / 2, (450 - sh * sc) / 2, sw * sc, sh * sc); g.globalCompositeOperation = 'source-over'; }),   /* drawn three times over: at card size the field's points are too faint to read */
      experiment: pic((g) => { g.fillStyle = css(ERAS[6].roll); g.fillRect(0, 0, 720, 450);   // the model's notes at full height on its roll paper
        const rt = model && model.rtiles && model.rtiles[0]; if (rt) { const cropW = cut(model, model.h * 700 / 430, rt.w), sc = Math.min(430 / model.h, 700 / cropW); const r = rt.canvas.width / rt.w; const tc = document.createElement('canvas'); tc.width = Math.ceil(cropW * r); tc.height = rt.canvas.height; const tg = tc.getContext('2d'); tg.drawImage(rt.canvas, 0, 0); tg.globalCompositeOperation = 'source-in'; tg.fillStyle = css(AFTER); tg.fillRect(0, 0, tc.width, tc.height); g.drawImage(tc, (720 - cropW * sc) / 2, (450 - model.h * sc) / 2, cropW * sc, model.h * sc); } }),
    };
    for (const a of doors.querySelectorAll('.door')) { const src = imgs[a.dataset.door]; if (!src) continue; const im = document.createElement('img'); im.className = 'door-pic'; im.alt = ''; im.src = src; im.addEventListener('load', layoutChanged, { once: true }); a.prepend(im); }   // the pictures change the doors' height: cached boxes are measured again
  }
  function skyFrame(k, v) {
    if (k > 0 || (sky && sky.k > 0) || posNow() > span() - W * 3) ensureSky();   // the sky's data (118 KB) comes as the line nears its end
    if (!skyOn && k <= 0 && !(sky && sky.k > 0)) return;
    const on = k > 0; skyOn = on; if (k > 0.3) doorPictures();
    if (sky && on) { if (!skyClip) { const b = document.querySelector('.bar'), rr = el.ribbon.getBoundingClientRect(); const cp = skyLayer.querySelector('.sky-copy'), ct = cp ? cp.getBoundingClientRect().top : rr.top; skyClip = [(b ? b.offsetHeight : 84) + 4, Math.min(rr.top, ct) - 8];
      if (cp && !cp._ro) { cp._ro = new ResizeObserver(() => { skyClip = null; }); cp._ro.observe(cp); } }   // the copy grows when 'where the model lands' is added: measured again
      sky.clip = skyClip; sky.setMaxBottom(skyClip[1] - 4); }   // above the copy too (a point sat in its first line on phones)
    root.classList.toggle('skyward', on); root.classList.toggle('sky-doors', k > 0.62);
    skyCanvas.style.visibility = on ? 'visible' : 'hidden';
    const r = sky ? sky.frame(k, v) : null;
    // the stage shrinks with the camera, then gives way to the far view
    const T = r ? `translate3d(${(r.A - v.playSX).toFixed(2)}px,${(r.OY - (v.bandC + v.dy)).toFixed(2)}px,0) scale(${r.s.toFixed(5)})` : '';
    const o = `${v.playSX.toFixed(1)}px ${(v.bandC + v.dy).toFixed(1)}px`;
    // the stage stays whole (no ghost) while it shrinks, its edges feathered into the night, then gives way at once
    const fade = on ? (k < 0.27 ? '1' : '0') : '';   // whole while it shrinks, then gone at once (design QA: a half-faded strip read as a ghost of the sample)
    const fe = on ? Math.min(1.8, k * 40).toFixed(2) : 0;   // a narrow feather (a wide one fogged the model's strip)
    const mask = on ? `linear-gradient(90deg, transparent 0, #000 ${fe}%, #000 ${100 - fe}%, transparent 100%), linear-gradient(180deg, transparent 0, #000 ${fe}%, #000 ${100 - fe}%, transparent 100%)` : '';
    for (const e of [el.canvas, el.dom]) { e.style.transformOrigin = on ? o : ''; e.style.transform = on && r ? T : ''; e.style.opacity = r ? fade : ''; e.style.maskImage = mask; e.style.webkitMaskImage = mask; e.style.maskComposite = on ? 'intersect' : ''; e.style.webkitMaskComposite = on ? 'source-in' : ''; }
    skyLayer.style.setProperty('--sky-k', k.toFixed(3));
    skyLayer.classList.toggle('copy-in', k > 0.4);   // the copy fades in on a clock once past its point, so no scroll stop holds it half-faded (design QA HC9)
  }

  const grab = () => { userUntil = performance.now() + 650; };
  addEventListener('wheel', grab, { passive: true });
  addEventListener('touchstart', grab, { passive: true });
  addEventListener('touchmove', grab, { passive: true });
  addEventListener('keydown', (e) => {
    const t = e.target; if (t.closest && t.closest('input, textarea, select')) return;
    if (['PageDown', 'PageUp', ' ', 'ArrowDown', 'ArrowUp', 'Home', 'End'].includes(e.key) && !(t.closest && t.closest('#ribbon'))) grab();
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft' || ((e.key === 'Home' || e.key === 'End') && t.closest && t.closest('#ribbon'))) {
      if (posNow() >= span() - 2 && e.key === 'ArrowRight') return;
      const i = line.at(start() + posNow()).i;
      const j = e.key === 'Home' ? 0 : e.key === 'End' ? line.pieces.length - 1 : Math.max(0, Math.min(line.pieces.length - 1, i + (e.key === 'ArrowRight' ? 1 : -1)));
      e.preventDefault(); jump(j);
      if (t.closest && t.closest('#ribbon')) ribbonBtns[j]?.b.focus();
    }
  });

  // ---- the 1909 world: the paper turns first (by position), then the cover rises (600 ms), then its type
  // the night's heading block, one canvas per wrap width (cached for this screen size), handed to the renderer
  const nightCache = new Map(), nightFull = () => (mobile() ? W - 76 : W * 0.64);
  const setNight = (wrap) => { const full = nightFull(); const key = `${W}x${H}:${wrap}`; let nb = nightCache.get(key);
    if (!nb) { nb = nightBlock(W, H, bandTopOf(solace) + dySettled() - 26, Math.min(2, devicePixelRatio || 1), mobile(), wrap >= full - 0.5 ? null : wrap); nightCache.set(key, nb); if (nightCache.size > 3) nightCache.delete(nightCache.keys().next().value); }   /* a screen-sized canvas each: three at most */
    world.nightWrap = wrap; world.nightBW = nb.blockW; world.nightFits = wrap >= full - 0.5 ? nb.fitsW : nb.fits; window.__nightBoxes = nb.boxes; window.__night = { wrap, bw: nb.blockW, fits: world.nightFits, ...nb.why };   /* at its full width the block is always drawn (its fitted size is the smallest that will do); only the reflow beside the bar may give way to the card's line (director, 2026-11-26, HE1: at 390 the height rule hid it in every state) */ view.setNightArt(nb); };
  const world = { exit: 0, night: 0, nightTitle: 0, nightArt: false, inV: false, since: -1e9, rise: 0, titleA: 0, piece: -1, densFull: null, densAt: 0, breath: 0, round: null };
  const coverRect = () => [0, 0, W, H];
  // a piece's vertical extent as its paper band holds it: in the roll worlds the notes' own extent, ledger lines
  // included (design QA HM11); the cover's credit lines and the night block are placed from the same top (design QA
  // HC2, HC11: placed from the staff, they ran under the torn edge of the taller band)
  const inkExt = (q) => { if (q.inkTop == null && q.notes && q.notes.length) { q.inkTop = Math.min(q.staffTop, ...q.notes.map((n) => n.y - 2)); q.inkBot = Math.max(q.staffBot, ...q.notes.map((n) => n.y + n.h + 2)); }
    return q.meta.era >= 5 && q.inkTop != null ? [q.inkTop, q.inkBot] : [q.staffTop, q.staffBot]; };
  const bandTopOf = (q) => q.yOff0 + inkExt(q)[0] - 14;   // the strip's top edge on screen (before the scroll's dy)
  // the screen-fixed layers (the cover's type, the night block) are laid out for the strip where it settles: on phones the
  // line rises by 0.04 of the height once past the opening (dy in frame()), 34 px at 844 (the TORN check, 390 at 1899/1909)
  const dySettled = () => (mobile() ? -0.04 * H : 0);
  async function setWorldPiece(p) {
    if (!view || !view.setCoverArt || world.piece === p.i || world.loading || p.meta.era < 5 || !p.ready) return;
    world.loading = true; world.titleA = 0;
    await loadCoverFonts();
    const [x, y, w, h] = coverRect();
    const bTop = bandTopOf(p) + dySettled() - 26 - y, bBot = p.yOff0 + inkExt(p)[1] + 14 + 26;
    const below = H - 110 - bBot;
    world.round = null; // the roundel is retired (bible amendment, b718a68): it did not read as music
    { const barB = document.querySelector('.bar')?.getBoundingClientRect().bottom || 0;
      const tb = titleBlock(p.P, w, h, bTop, Math.min(2, devicePixelRatio || 1), mobile(), world.round, barB - y + 10); window.__coverBoxes = tb.boxes || []; view.setCoverArt(tb, null); }
    world.densFull = densityOf(p.notes, 0, p.P.end_ms);
    view.setCoverArt(null, world.densFull);
    world.piece = p.i; world.loading = false;
  }

  // with sound on, each piece is heard for at least MIN_DWELL s (or to its end) before a forward scroll can leave it at
  // full speed: until then the wheel moves the line at 30% (owner, 2026-11-24: "some are too short")
  const MIN_DWELL = 10; let dwellAt = 0;
  const CAP_CLEAR = 12, RUN_GAP = 14;   // px from a caption to the frame line below it, and from a running title to its caption
  const STAFF_CLEAR = 26, TRACK_CLEAR = 30, ROLL_CLEAR = 44, HALO_CLEAR = 10;   // px from the tracker bar to text right of it; from the band's foot to text under the roll
  addEventListener('wheel', (e) => {
    if (!sound.on || e.deltaY <= 0 || cur < 0) return;
    const p = line.pieces[cur]; if (!p || T >= p.T1 - 150) return;
    if ((performance.now() - dwellAt) / 1000 >= MIN_DWELL) return;
    e.preventDefault(); scrollBy(0, e.deltaY * 0.3);
  }, { passive: false });
  function setCurrent(p) {
    if (p.i === cur) return;
    cur = p.i; dwellAt = performance.now();
    el.year.textContent = yearLabel(p.meta); el.title.textContent = titleOf(p.meta);
    el.who.textContent = p.meta.kind === 'generated' ? say('hero.now_model_who') : who(p.meta); el.when.textContent = whenLabel(p.meta);
    plateItems = null;   // the plate's lines changed width: measure them again for their ink
    el.now.classList.toggle('gen', p.meta.kind === 'generated');
    el.now.classList.remove('swap'); void el.now.offsetWidth; el.now.classList.add('swap');
    root.dataset.world = String(p.meta.era);
    el.stage.classList.toggle('past-first', p.i > 0);
    ribbonBtns.forEach(({ b }, k2) => { b.setAttribute('aria-current', String(k2 === p.i)); b.tabIndex = k2 === p.i ? 0 : -1; }); if (innerWidth < 760) crowd(p.i);   // the labels shown stay the same in every frame (design lane, 04316bf)
    setSoundLabel();
    if (sound.on) { sound.setEra(p.meta.era); sound.prepare(p); const nx = line.pieces[p.i + 1]; if (nx) sound.prepare(nx); }
  }

  // ---- the frame
  let last = performance.now(), bandS = null, trackS = 0, modernS = 0;
  // "Read in modern notation": keeps the whole strip modern; remembered on this device
  const modernBtn = document.querySelector('#modern');
  let modern = false; try { modern = localStorage.getItem('mt-modern') === '1'; } catch (e) {}
  const showModern = () => { modernBtn.setAttribute('aria-pressed', String(modern)); };
  if (modernBtn) { showModern(); modernBtn.addEventListener('click', () => { modern = !modern; try { localStorage.setItem('mt-modern', modern ? '1' : '0'); } catch (e) {} showModern(); }); }
  const chads = [];
  const t0 = last;
  // style writes only when a value changes: on a slow phone each needless write repainted the fixed chrome
  const lastW = new Map();
  const put = (node, prop, val) => { const k = node === root ? 'r' + prop : node === el.stage ? 's' + prop : prop + (node.id || node.className); const key = k + (node.__wid || (node.__wid = Math.random())); if (lastW.get(key) === val) return; lastW.set(key, val); if (prop.startsWith('--')) node.style.setProperty(prop, val); else node.style[prop] = val; };
  function frame(now) {
    const tF0 = performance.now();
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (lenis) lenis.raf(now);
    const fSY = scrollY; frameSY = fSY;   // the scroll position, read once before this frame writes any style (a read after the writes forced a full layout: 31 ms a frame)
    const user = now < userUntil;
    let playX;
    if (sound.on && carry && !user) {
      T = Tstart + (sound.now - ctxStart) * 1000;
      if (T >= line.totalT + 600) toggleSound();
      playX = line.xOfT(Math.max(Tstart, T));
      scrollToPos(playX - start());
      const horizon = T + 220;
      while (cursor < sched.length && sched[cursor].T < horizon) {
        const s = sched[cursor++];
        const when = ctxStart + (s.T - Tstart) / 1000;
        if (when >= sound.now - 0.03) sound.note(s.p, s.n, Math.max(sound.now, when), (s.n.off - s.n.on) / 1000);
      }
    } else {
      playX = start() + posNow();
      if (sound.on && lastPlayX != null && Math.abs(playX - lastPlayX) > 0.5) {
        // scrubbing: play the notes the playhead crosses, short
        const a = Math.min(lastPlayX, playX), b = Math.max(lastPlayX, playX);
        let c = 0;
        for (const s of sched) { if (s.n.x > a && s.n.x <= b) { sound.note(s.p, s.n, sound.now, 0.22, 0.45); if (++c > 10) break; } }
      }
      T = line.tOfX(playX);
      if (sound.on) { Tstart = T; ctxStart = sound.now + 0.02; cursor = 0; while (cursor < sched.length && sched[cursor].T < Tstart) cursor++; }
    }
    lastPlayX = playX;
    const pos = playX - start();
    const p = line.at(playX);
    setCurrent(p);

    let lit = 0;
    for (const q of line.pieces) {
      if (!(q.x1 > playX - W && q.x0 < playX + W)) continue;
      const tl = T - q.T0;
      for (const n of q.notes) { if (tl >= n.on && tl < n.off) { n.glow = Math.min(1, n.glow + dt * 16); lit++; } else n.glow *= Math.exp(-dt * 3.4); }
    }
    const loud = sound.on ? sound.loudness() : Math.min(1, lit / 5) * 0.6;
    lightS += (loud - lightS) * Math.min(1, dt * 5); // about 200 ms of smoothing
    put(el.stage, '--loud', (Math.round(lightS * 50) / 50).toFixed(2));   // on the stage only: on the root it invalidated the whole page's style each frame

    // into the sky the camera eases onto the model's piece, so its notes fill the strip end to end as the title lands
    const skyK0 = Math.max(0, Math.min(1, (fSY - journeyTop() - scrollSpan()) / (skySpan() * (mobile() ? 0.55 : 1))));
    const pw0 = weightsOf(playX, dt);
    // phones: the first screen is the opening alone; the first engraving comes in as it goes (design lane's 5-second test)
    const pw = mobile() && pos < H * 0.4 ? pw0.map((v, i) => (i === 0 ? v * Math.min(1, Math.max(0, (pos - 20) / (H * 0.35))) : v)) : pw0;
    const camX = (() => { const c = camOf(playX, pos); if (!model || skyK0 <= 0) return c;
      const cm = model.x1 - model.x0 > W * 0.92 ? model.x0 - W * 0.04 : (model.x0 + model.x1) / 2 - W / 2;
      return c + (cm - c) * ease3(Math.min(1, skyK0 / 0.1)); })();
    const dy = mobile() ? H * (0.12 + (-0.04 - 0.12) * ease3(Math.min(1, Math.max(0, pos / (H * 0.6))))) : 0;
    const intro = Math.min(1, (now - t0) / 2600), ease = 1 - Math.pow(1 - intro, 3);
    const front = Math.min(camX + W + 200, playX + (camX + W - playX + 200) * ease);   // inked to the screen's edge once the intro has run (design QA M10: half-inked glyphs read as fragments)
    // the headline leaves once the line has moved, and returns only at the very top
    { const on = mobile() ? H * 0.37 : 140; if (!going && pos > on) going = true; else if (going && pos < Math.min(30, on)) going = false; }   // phones: the year block waits until the opening has gone
    el.stage.classList.toggle('going', going);
    // the headline does not vanish: it lifts away while the question settles into the top bar, and stays there
    const kq = ease3(Math.min(1, Math.max(0, (pos - 6) / 150)));
    // the headline stays where it is read and is gone before the first clefs reach it: never clipped by the edge,
    // never a ghost over the incoming staves (a travelling headline was cut at the left edge)
    if (!frame.introR) { const rs = [...el.intro.children].map((c) => { const rg = document.createRange(); rg.selectNodeContents(c); return Math.max(0, ...[...rg.getClientRects()].map((q) => q.right)); }); frame.introR = Math.max(W * 0.2, ...rs); }   /* the text's own right edge, not its box */
    // the fade runs over the room the headline has at rest, at most 140 px, so at the top it is whole (gate of f3440b2: at
    // 768 x 1024 the Spanish lede ends 124 px short of the first clefs, a 140 px fade had begun at rest, opacity 0.885, and
    // the eyebrow and the doors' line read 4.33:1)
    const clefX = line.pieces[0].x0 - camX;
    if (pos <= 6) frame.introSpan = Math.max(40, Math.min(140, clefX - frame.introR - 24));
    const kh = mobile() ? Math.min(1, Math.max(0, (pos - 20) / (H * 0.35))) : 1 - Math.min(1, Math.max(0, (clefX - frame.introR - 24) / (frame.introSpan || 140)));   // phones: the line runs under the opening, so it fades with the scroll
    put(el.intro, 'opacity', (1 - kh).toFixed(2)); put(el.intro, 'transform', `translate3d(0, ${(-24 * kh).toFixed(0)}px, 0)`); put(el.intro, 'visibility', kh > 0.99 ? 'hidden' : 'visible');
    // the question steps out while the seam between the green and the night passes behind it (no word cut in two)
    if (el.question) { if (!frame.qW) { fitQuestion(); frame.qW = el.question.offsetWidth || 520; frame.qC = parseFloat(el.question.style.left) || W / 2; }
      // and gives way to a 1909 cover, whose panel edge runs under the top bar (design QA M3: half on paper, half on green)
      const bq = barX != null ? Math.abs(barX - camX - frame.qC) - frame.qW / 2 : 1e9, qa = world.inV && world.rise > 0.02 && !(barX != null && playX > barX) ? 0 : bq > 40 ? 1 : 0;   // whole or gone, never caught mid-fade (design QA M16); the CSS eases it
      put(el.question, 'opacity', mobile() ? '0' : (kq * qa).toFixed(2)); put(el.question, 'transform', `translate3d(0, ${(10 * (1 - kq)).toFixed(0)}px, 0)`); }
    const jEnd = journeyTop() + scrollSpan() + skySpan();
    const skyK = Math.max(0, Math.min(1, (fSY - journeyTop() - scrollSpan()) / (skySpan() * (mobile() ? 0.55 : 1))));   // on phones the map is reached at 55% and held
    el.stage.classList.toggle('released', fSY > jEnd); document.body.classList.toggle('released', fSY > jEnd);   // the bar turns solid as the stage scrolls away (the header comes before the stage in the page)
    const pastSky = fSY > jEnd + H - 64;   // the paper bar returns only past the stage (at 0.7 of a screen it flashed paper over the night for a frame)
    { if (doors && !doorsBox) doorsBox = { top: doors.offsetTop, h: doors.offsetHeight }; const y = fSY + 64; document.body.classList.toggle('bar-night', !!doorsBox && y > doorsBox.top && y < doorsBox.top + doorsBox.h); }   // over the doors' night the bar stays dark
    document.body.classList.toggle('past', pastSky);
    root.classList.toggle('crossed', barX != null && playX > barX);
    document.body.classList.toggle('seam', barX != null && skyK0 <= 0 && barX - camX > -40 && barX - camX < W);   // the green and the night share the screen: the bar is solid (a seam ran under the nav); not while the bar is still off the right edge (design gate of d00e45a: 1440 stop-026, the header solid navy over the green, no night on screen)
    const pct = progressPct(playX);
    // past the bar the dot runs after the double tick (the tick at 90%, 10 px wide): from 89% the ring stood against its
    // thin rule and the two read as a 'd' (design gate of d00e45a, 15 phone states after 1909)
    if (model && barX != null && playX > barX) {
      const rwd = (ribbonBox && ribbonBox.w) || el.ribbon.offsetWidth || W * 0.9, f = Math.min(1, (playX - barX) / Math.max(1, model.x1 - barX));
      const px = 0.9 * rwd + 20 + f * Math.max(0, 0.1 * rwd - 26);
      put(el.fill, 'width', `${px.toFixed(1)}px`); put(el.dot, 'left', `${px.toFixed(1)}px`);
    } else { put(el.fill, 'width', `${pct.toFixed(1)}%`); put(el.dot, 'left', `${pct.toFixed(1)}%`); }
    // the strip's band follows the piece under the playhead
    const lockP = solace && (p === model || p === solace) && solace.ready ? solace : p;   // the roll keeps Solace's height into the model
    // in the roll worlds the strip holds the notes' own extent, ledger lines included (design QA HM11: noteheads above the
    // torn edge, one touching 'MUSIC BY')
    const ext = lockP.ready ? inkExt(lockP) : [lockP.staffTop, lockP.staffBot];
    const bp = lockP.ready ? [lockP.yOff0 + ext[0] - 14, lockP.yOff0 + ext[1] + 14] : [bandY() - 120, bandY() + 120];
    bandS = bandS ? [bandS[0] + (bp[0] - bandS[0]) * Math.min(1, dt * 4), bandS[1] + (bp[1] - bandS[1]) * Math.min(1, dt * 4)] : bp;
    if (DEBUG) window.__geo = { band: [bandS[0] + dy, bandS[1] + dy], track: playX - camX, sample: sampleK, sampleId: samples[sampleK] && samples[sampleK].id, W, H };   // for tools/samples-check.mjs
    let halo = null;   // the sound dial's pulse ring at its widest, in the labels' layer (measured once a frame, when needed)
    for (const L of labels) {
      const r = L.rec; if (!L.w || L.wW !== W) { L.wW = W; L.w = L.d.offsetWidth || 240; L.h = L.d.offsetHeight || 24; }
      // right of the clef column's paper where a piece has one (design gate of 6c0e1f0, HD5: at 1440 stop-001, 002, 005 the
      // caption's start was under it): the column is its clefs' width plus 8 px of paper, then 12 px clear
      const cc = r.clefCol && r.meta.era <= 4 && !mobile() ? r.clefCol.w + 20 : 0;
      const pin = Math.max(r.x0 + Math.max(60 * k, cc), camX + Math.max(24, cc)), pinX = Math.min(pin, r.x1 - L.w - 40);
      // a caption never shares pixels with a drawn line (owner, 2026-11-25: captions sat on the frame's top rule): on a
      // framed system (worlds II to IV) it ends CAP_CLEAR above the frame's highest line, as gl/frame.js says the
      // renderer draws it, whatever its measured height; elsewhere clear of the top staff line
      const sTop = r.ready ? r.yOff0 + r.staffTop : bandY() - 120;
      let yTop = r.meta.era >= 2 && r.meta.era <= 4 ? frameTop(r.meta.era, sTop) - CAP_CLEAR - L.h : sTop - STAFF_CLEAR - L.h;   // unframed: clear of the clefs' tops (design QA M2)
      // worlds V and VI pass a fixed tracker bar under a cover's type (owner, 2026-11-25: the 1899 caption sat under the
      // cover band and behind 'MUSIC BY', the bar cut its note): the caption goes under the roll, starting right of the
      // bar. The model's own caption is not shown: its night block already says what it is (it ran over the double rule)
      let sx = pinX - camX;
      if (r.meta.era >= 5) { sx = Math.max(sx, playX - camX + TRACK_CLEAR); yTop = bandS[1] + ROLL_CLEAR; }
      let mine = r.meta.era < 5 || p === r;   // under the roll only the current piece's caption (Solace's showed under the model's strip)
      // and only while it fits left of the double bar with room for the bar's own label ('31 December 1909')
      if (mine && r.meta.era >= 5 && barX != null && r.x1 <= barX + 1) { const bsx = barX - camX; if (bsx < W && bsx < sx + L.w + 28 + (el.barW || 150)) mine = false; }
      // a label that can no longer stay whole on its own paper fades instead of being cut (design lane: "1750")
      const room = Math.max(0, Math.min(1, (sx - 4) / 36, (W - 8 - (sx + L.w)) / 36));   // whole or faded, at either edge
      const on = r.ready && r.x1 > camX && r.x0 < camX + W && r.meta.kind !== 'generated' && mine;
      L.d.style.opacity = on && room * pw[r.i] > 0.5 ? '1' : '0';   // whole or gone (its CSS transition eases it): a scroll-linked fade was caught at 2.5:1 (design QA HM5)
      // under the roll the era's note wraps short of the sound dial's pulse ring rather than run under it (1280 x 720 at 1899:
      // the dial's top 3.6 px under '...player-piano roll.', its ring through the words); judged on the note's unwrapped width
      // so it does not flip between one line and two from frame to frame
      if (on && r.meta.era >= 5) { const e = L.d.querySelector('.sl-e'); if (e && e.textContent) {
        if (!halo) { const a = el.sound.querySelector('.sound-ring')?.getBoundingClientRect(), o = el.dom.getBoundingClientRect(), R = a ? (a.width / 2 + 8) * 1.25 : 0;   /* inset -8 px, scaled to 1.25 (style.css, breathe) */
          halo = a && a.width ? { l: a.left + a.width / 2 - R - o.left, t: a.top + a.height / 2 - R - o.top } : { l: 1e9, t: 1e9 }; }
        const wide = L.full || L.w, mw = sx + wide > halo.l - HALO_CLEAR && yTop + dy + L.h > halo.t - HALO_CLEAR ? `${Math.max(160, Math.floor((halo.l - HALO_CLEAR - sx) / 8) * 8)}px` : '';
        if (L.d.style.maxWidth !== mw) { if (mw && !L.full) L.full = L.w; if (!mw) L.full = 0; L.d.style.maxWidth = mw; e.style.whiteSpace = mw ? 'normal' : ''; L.w = 0; }   /* on the label, so the note keeps its own row under the title */ } }
      if (on) L.d.style.transform = `translate3d(${sx.toFixed(1)}px,${(yTop + dy).toFixed(1)}px,0)`;
      if (L.run) {   // the event of each early piece: its title, set large, as it reaches the playhead; it lifts as the piece plays
        const into = playX - (r.map[0][1] - 40), vis = on && into > -W * 0.5 && into < r.w * 0.55;
        // the title arrives when its piece becomes the current one, the same moment the year changes (design lane)
        if (!L.runW) L.runW = L.run.offsetWidth || 400;
        // a long title is set smaller rather than run under the top-right controls, and shows only when whole
        // one place for every title: centred on the screen at one height, whatever the era's face (design lane, 04316bf)
        const sc = Math.max(0.62, Math.min(1, (W - 640) / L.runW)), rx = W / 2 - (L.runW * sc) / 2;
        // fully set or absent, and shown for as long as its piece is the one on screen
        const want = p === r && r.ready && pw[r.i] > 0.98 && (r.i > 0 || pos > 40 + W * 0.33) ? 1 : 0;   /* for the whole of its piece (design lane, c9bd54f: it dropped out over the last part) */   /* the first title waits until its piece has left the headline and settled */
        L.runA = (L.runA || 0) + (want - (L.runA || 0)) * Math.min(1, dt * 14);
        const a = L.runA < 0.02 ? 0 : L.runA > 0.98 ? 1 : L.runA;
        L.run.style.opacity = a.toFixed(3);
        if (a > 0.01) { if (!L.runH) L.runH = L.run.offsetHeight || 60;
          // the same space from title to caption on every piece (owner, 2026-11-25: Roll, Jordan had a 200 px empty
          // band under its title), never under the top bar; a title too tall for the room is set smaller (to half)
          // and absent when even half size would not fit above its caption
          const roomT = yTop + dy - RUN_GAP - 66, s2 = Math.max(0.5, Math.min(sc, roomT / L.runH)), ty = Math.max(66, yTop + dy - RUN_GAP - L.runH * s2), rx2 = W / 2 - (L.runW * s2) / 2;
          if (roomT < L.runH * 0.5) L.run.style.opacity = '0';
          L.run.style.transformOrigin = '0 0'; L.run.style.transform = `translate3d(${rx2.toFixed(1)}px,${ty.toFixed(1)}px,0) scale(${s2.toFixed(3)})`; }
      }
    }
    // the double rule says what it is: '31 December 1909' beside it, on the green side, under the roll
    if (el.bar && barX != null) { if (!el.barW) el.barW = el.bar.offsetWidth || 150; const sx = barX - camX, show = sx - 16 - el.barW > 8 && sx < W - 40 && skyK === 0;   // whole on screen (it ran off the left edge on phones)
      put(el.bar, 'opacity', show ? '1' : '0'); if (show) el.bar.style.transform = `translate3d(${(sx - 16).toFixed(1)}px,${(bandS[1] + dy + ROLL_CLEAR).toFixed(1)}px,0) translateX(-100%)`; }
    for (const q of line.pieces) { if (!q.clefCol && q.rtiles && q.meta.era <= 4 && !mobile()) makeClefCol(q); if (!q.clefCol) continue;
      // whenever the piece's own start is off the left edge and its staves still run on past the column (design QA
      // HM7: at 1849's stop only a repeat sign was left); whole or gone
      // from the moment the clef itself starts to leave the screen (design QA HC12: at half the column's width the clefs were
      // already gone, the metre still showing); the column's opaque paper covers the piece's own start under it
      // and from the moment the strip's left-edge fade (its first 15% of the width, gl/shaders.js) reaches the clefs: at the
      // piece's own start, drawn over its clefs at full ink, until it sticks at the edge (design gate of 6c0e1f0, HD3: at
      // 1440 stop-003 and stop-022 the piece began 40-60 px in, so the column was off and the fade left its clefs at 1.1:1)
      const c = q.clefCol, sx = q.x0 - camX, on = sx < W * 0.15 && q.x1 - camX > c.w + 120 && pw[q.i] > 0.5;
      c.col.style.opacity = on ? '1' : '0'; c.ground.style.opacity = on && sx < 0 ? '1' : '0';
      if (on) { const tf = `translate3d(${Math.max(0, sx).toFixed(1)}px,${dy.toFixed(1)}px,0)`; c.col.style.transform = tf; c.ground.style.transform = tf; }
    }
    if (gapMark) { const sx = gapMark.x - camX; gapMark.d.style.opacity = sx > -260 && sx < W + 260 ? '1' : '0'; gapMark.d.style.transform = `translate3d(${(sx).toFixed(1)}px,${(bandY() + dy).toFixed(1)}px,0) translate(-50%,-50%)`; }
    if (firstDom) firstDom.style.transform = `translate3d(${(line.pieces[0].x0 - camX).toFixed(1)}px,${dy.toFixed(1)}px,0)`;

    // world V: the cover rises after the paper has turned, and its type comes last
    const inV = !!firstV && playX >= firstV.x0 - GAP_PX * 0.5 - W * 0.6; // the cover belongs to 1909
    if (inV !== world.inV) { world.inV = inV; if (inV) world.since = now; }
    const sinceV = (now - world.since) / 1000;
    if (world.inV) world.rise = 1 - Math.pow(1 - Math.min(1, Math.max(0, (sinceV - 0.3) / 0.6)), 3);
    else world.rise = Math.max(0, world.rise - dt / 0.35);
    const titleTarget = world.inV && sinceV > 0.9 && world.piece === p.i && !(barX != null && barX - camX < W * 0.95) ? 1 : 0;
    world.titleA += (titleTarget - world.titleA) * Math.min(1, dt * 5);
    if (world.inV && p.meta.era >= 5) setWorldPiece(p);
    // the roundel breathes toward the density of the last four bars, by at most 0.3 of a dot
    if (view && view.setCoverArt && world.densFull && world.piece === p.i && now - world.densAt > 140) {
      world.densAt = now;
      const tl = T - p.T0, bars = p.P.measures || [], bi = bars.findIndex(([, ts]) => ts > tl);
      const from = bars[Math.max(0, (bi < 0 ? bars.length : bi) - 4)]?.[1] ?? 0;
      const recent = densityOf(p.notes.filter((n) => n.on <= tl), from, Math.max(from + 500, tl));
      const b = 0.3, out = new Uint8Array(world.densFull.length);
      for (let i = 0; i < out.length; i++) out[i] = world.densFull[i] * (1 - b) + recent[i] * b;
      view.setCoverArt(null, out);
    }
    world.breath += ((sound.on ? 1 : 0.6) - world.breath) * Math.min(1, dt * 2);
    put(el.stage, '--crank', `${Math.round(((T / 1000) * 120) % 360)}deg`);
    put(root, '--cover-rise', world.rise.toFixed(2));
    // the chrome is knocked out of the ground only where a dark ground (the green, or the night after the bar) is under it
    { const le = firstV ? (mobile() && world.rise > 0.5 ? -1e9 : firstV.x0 - GAP_PX * 0.5 - camX) : 1e9, night = world.night > 0.5, cut = barX != null ? barX - camX : night ? -1e9 : 1e9,   /* no bar on screen in the night (the pull-back, the sky): the night is everywhere, as both tiers draw it (the ribbon's first 20 px stayed ink on the navy at 2560 sky15) */ up = world.rise > 0.5 || (night && le < cut), upR = world.rise > 0.05 || (night && le < cut);   /* upR: the ribbon sits at the bottom, which the rising cover reaches first (design QA HC5: dark on the green mid-rise) */   // left of the bar the cover stays green into the night (design QA HM3: '1697' dark on it)
      const dark = (x) => (up && x > le && x < cut) || (night && x > cut + 14);
      // sample points scale with the screen (on a phone the fixed 60..420 px points sat on the wrong sides)
      const lA = Math.min(60, W * 0.08), lB = Math.min(420, W * 0.45), rA = Math.max(W - 380, W * 0.55), rB = W - Math.min(60, W * 0.08);
      root.classList.toggle('on-cover-l', (skyK > 0 && !pastSky) || (dark(lA) && dark(lB)));
      root.classList.toggle('on-cover-r', (skyK > 0 && !pastSky) || (dark(rA) && dark(rB)));
      // each bar item on its own ground (design's gate of a71a4d7, 4a, 2026-11-28: at 1920 world V's green rests at x 1792, under
      // the nav's 'Experiment' and its sound icon, while on-cover-r, which needs both sample points on the green, kept them dark,
      // 1.59:1): light ink wholly on the green or the night, dark wholly on the paper, and the paper backing 'after 1909' has
      // where the edge crosses an item. The sound icon is the site's sound control: it never gives way
      if (!barItems) barItems = [...document.querySelectorAll('.bar .brand, .bar .question, .bar .doors-nav a, .bar .lang-bar .lang-code, .bar .menu-btn, .bar .lang-one, .bar .mt-sound-slot, .bar .mt-theme')].filter((e) => e.getClientRects().length).map((e) => { const q = e.getBoundingClientRect(); return { e, l: q.left, r: q.right }; });
      for (const it of barItems) { const a = dark(it.l), b = dark(it.r), m = dark((it.l + it.r) / 2); const lit = !(skyK > 0 && !pastSky) && (a !== b || a !== m);
        it.e.classList.toggle('ink-light', (skyK > 0 && !pastSky) || (a && b && m)); it.e.classList.toggle('ink-cross', lit); }
      // the year plate's lines the same way (2026-11-28, 1280 x 720 stop-024: world V's edge at x 220, between on-cover-l's
      // sample points, left 'Maple Leaf Rag / Scott Joplin / PUBLISHED 1899' in paper ink on the green, 1.04-1.6:1)
      if (!plateItems) plateItems = [el.year, el.title, el.who, el.when].filter((e) => e && e.getClientRects().length).map((e) => { const q = e.getBoundingClientRect(); return { e, l: q.left, r: q.right }; });
      for (const it of plateItems) { const a = dark(it.l), b = dark(it.r), m = dark((it.l + it.r) / 2); const lit = !(skyK > 0 && !pastSky) && (a !== b || a !== m);
        it.e.classList.toggle('ink-light', !lit && a && b && m); it.e.classList.toggle('ink-cross', lit); }
      if (!ribbonBox) { const rr = el.ribbon.getBoundingClientRect(); ribbonBox = { l: rr.left, w: rr.width }; } const rl = ribbonBox.l, rw = ribbonBox.w;
      // a year's own ground: under the ribbon the night begins at the bar itself (the bar's 14 px column stops above it), so a
      // year centred just right of the bar is on the night (design QA HC10: '1697' dark on the navy)
      const darkL = (x) => (upR && x > le && x < cut) || (night && x > cut - 4);
      // a year on the bar's own column has no ground it can be read on (cream between the green and the night): it gives way,
      // as a crowded year does (design QA HC10 at 1440 sample-01: dark on the navy at 0b9e3c6, light on the cream at b8b2495)
      for (const { li } of ribbonBtns) { const x = rl + (parseFloat(li.style.left) / 100) * rw; li.classList.toggle('on-green', darkL(x)); li.classList.toggle('at-bar', barX != null && !li.classList.contains('after') && x > cut - 24 && x < cut + 38); }   /* never 'after 1909', the way into the samples */
      // world V's green edge passing under the chrome (director's ruling, 2026-11-27, after 1440 stop-023, where the roll's
      // edge ran through 'and let the music carry you' and 'after 1909', half the text on paper, half on the green): the
      // sound control gives way while the edge is across it; 'after 1909' stays, readable and tappable, on a paper backing
      // for the moment (no fade). The boxes are measured once per layout (and when the sound's label changes).
      if (!edgeBox) { const q = (e) => { const r = e && e.getBoundingClientRect(); return r && r.width > 0 ? [r.left, r.right] : null; };
        edgeBox = { sound: q(el.sound), after: q(ribbonBtns.find((r) => r.li.classList.contains('after'))?.b) }; }
      // the edge counts only once the green is drawn (design's sheet of 8028bfc, 21c1331, minor 1: keyed on the gap's
      // middle alone, the control gave way about 225 px of scroll before the green reached the screen, at 1440 stop-022)
      const leD = world.rise > 0.01 ? le : 1e9;
      const across = (b, m) => !!b && leD > b[0] - m && leD < b[1] + m;
      // the ribbon's dashes stop 4 px short of the green (minor 2: at 1440 stop-023 they ran about 5 px onto it)
      el.ribbonAfter = el.ribbonAfter || document.querySelector('.ribbon .ribbon-after');
      if (el.ribbonAfter && !edgeBox.track) { const tr = el.ribbonAfter.parentElement.getBoundingClientRect(), ar = el.ribbonAfter.getBoundingClientRect(); edgeBox.track = tr.right; edgeBox.dashL = ar.left; }
      // ...only while the rim is inside the dashes' span: past it the green is under all of them and they stay whole on it
      // (design's gate of a71a4d7, 2026-11-28: inside world V, 1440 stop-024, they had shrunk to nothing, leaving a solid line)
      const dashEnd = el.ribbonAfter && leD >= edgeBox.dashL - 4 && leD < edgeBox.track ? Math.max(0, edgeBox.track - (leD - 4)) : 0;
      if (el.ribbonAfter && dashEnd !== world.dashEnd) { world.dashEnd = dashEnd; el.ribbonAfter.style.right = dashEnd ? `${dashEnd.toFixed(1)}px` : ''; }
      el.sound.parentElement.classList.toggle('gives-way', across(edgeBox.sound, 16));
      // the plate, the key hint and the sound control share one row (design's sheet of 095c6fd, 2026-11-28: at 768 x 1024 and
      // 1024 x 768 the night's 'ONE OF THE FIRST TEN COHERENT PIECES...' ran through the dial, and '← → piece by piece' sat on
      // 1591's caption): where the plate reaches within 12 px of the control, the control gives way, as beside the samples
      // card (the bar's sound icon stays); the hint gives way to either
      // measured every 300 ms, not once: the plate slides in on each piece and is not laid out before the stage starts (the
      // first measure missed both, rowprobe on 6a305ef)
      { if (!rowBox || now - rowBox.at > 300) { const q = (e) => { const r = e && e.getClientRects().length ? e.getBoundingClientRect() : null; return r && r.width ? [r.left, r.top, r.right, r.bottom] : null; };
          el.hint = el.hint || document.getElementById('hint');
          // the plate's lines by their text, not their block boxes (which run the plate's whole width: at 360 x 640 a 263 px
          // title read 284, 12 px off the dial, and the control gave way to nothing)
          const qt = (e) => { if (!e || !e.getClientRects().length) return null; const g = document.createRange(); g.selectNodeContents(e); const r = [...g.getClientRects()].filter((x) => x.width > 0);
            return r.length ? [Math.min(...r.map((x) => x.left)), Math.min(...r.map((x) => x.top)), Math.max(...r.map((x) => x.right)), Math.max(...r.map((x) => x.bottom))] : null; };
          rowBox = { at: now, hint: q(el.hint), sound: q(el.sound), plate: [el.year, el.title, el.who, el.when].map(qt).filter(Boolean) }; }
        // only what shares a row with the other (on phones the control has a row of its own)
        const rightOf = (box) => { if (!box || el.now.classList.contains('aside')) return -1e9; let r = -1e9; for (const q of rowBox.plate) if (q[3] > box[1] && q[1] < box[3]) r = Math.max(r, q[2]); return r; };
        const S = rowBox.sound, H = rowBox.hint;
        el.sound.parentElement.classList.toggle('plate-wide', !!S && rightOf(S) > S[0] - 12);
        if (H) el.hint.classList.toggle('no-room', rightOf(H) > H[0] - 12 || (!!S && S[1] < H[3] && S[3] > H[1] && H[2] > S[0] - 12)); }
      for (const { li } of ribbonBtns) if (li.classList.contains('after')) li.classList.toggle('edge', across(edgeBox.after, 10));
      // the track, its fill and the density strip turn light from where the dark ground begins (design QA HM6, HM10:
      // dark on the 1899 green, light-page colours on the night); the dark ground runs to the right edge from there
      { const from = Math.min(upR ? Math.max(rl, le) : 1e9, night ? Math.max(rl, cut) : 1e9), df = Math.max(0, Math.min(rw, from - rl));
        put(el.ribbon.closest('.ribbon') || el.ribbon, '--df', `${df.toFixed(0)}px`);
        /* no ink band at the bar: across the ribbon both tiers close the bar's cream column (green and night meet), so the
           track is light from the dark ground on (84353fa's --dc ink band sat on the navy in the GL tier, 1.1:1) */ el.dot.classList.toggle('lt', rl + (pct / 100) * rw > from); if (densStop) { const o = (100 * df / rw).toFixed(2); if (densStop.o !== o) { densStop.o = o; densStop.a.setAttribute('offset', `${o}%`); densStop.b.setAttribute('offset', `${o}%`); } } } }
    // the roll's world: the tracker bar replaces the light line, and every hole that passes it drops its chad
    trackS += ((p.meta.era >= 5 && p.ready ? 1 : 0) - trackS) * Math.min(1, dt * 6);
    modernS += ((modern ? 1 : 0) - modernS) * Math.min(1, dt * 6);
    // the toggle is there only where it changes something: worlds I and II have a period engraving to swap (design QA
    // M5: at 1827 it did nothing)
    { const na = !(p.meta.era <= 2) || skyK > 0; if (modernBtn && na !== modernBtn._na) { modernBtn._na = na; modernBtn.classList.toggle('na', na); modernBtn.hidden = na; } }   /* out of the page where it would do nothing (design QA M5) */
    if (p.meta.era >= 5 && lastX != null && playX > lastX && playX - lastX < 400) {
      for (const [ni, n] of p.notes.entries()) if (ni % 3 === 0 && n.rowY != null && n.x - n.w * 0.45 > lastX && n.x - n.w * 0.45 <= playX && chads.length < 60)
        chads.push({ x: playX + 6, y: n.rowY, vx: 30 + Math.random() * 40, vy: -20 - Math.random() * 40, s: Math.max(9, n.rowH * 1.5), r: Math.random() * 6.28, vr: (Math.random() - 0.5) * 6, a: 1 });
    }
    lastX = playX;
    for (let i = chads.length - 1; i >= 0; i--) {
      const c = chads[i]; c.vy += 1500 * dt; c.x += c.vx * dt; c.y += c.vy * dt; c.r += c.vr * dt;
      if (c.y + dy > H + 30) chads.splice(i, 1); else c.a = Math.min(1, c.a);
    }
    world.exit = 0;
    const barS = barX != null ? barX - camX : 1e9, barOn = barS < W + 40;
    world.night += ((barOn ? 1 : 0) - world.night) * Math.min(1, dt * 4);
    { const left = mobile() ? 22 : W * 0.32, x0 = Math.max(left, barS + 46), avail = W - 16 - x0;
      // while the sample card is open the heading takes the width it has beside the bar (director, 2026-11-25: reflow, never
      // hold the camera against the reader's scroll), in eighths of its full width: narrower as soon as it no longer fits,
      // wider again once a step more is free; below 9 characters a line, or taller than the room above the strip, it does
      // not fit and the card carries a one-line heading. With the card closed it keeps its full width
      if (world.nightFonts && barOn && solace && solace.ready) { const full = nightFull(), step = full / 8, cur = world.nightWrap ?? full;
        const cardOn = !!model && model.ready && skyK < 0.04 && root.classList.contains('line-ready') && barS < W * (mobile() ? 0.5 : 0.75);   /* as the card's own test below */
        const want = cardOn ? Math.min(full, Math.max(step, Math.floor(avail / step) * step)) : full;
        if (Math.abs(want - cur) > 0.5 && (!cardOn || (world.nightBW || 0) >= avail || want >= cur + step)) setNight(want); }
      const whole = !!world.nightBW && world.nightFits !== false && x0 + world.nightBW < W - 16;
      world.nightWhole = whole;
      world.nightTitle += ((whole ? 1 : 0) - world.nightTitle) * Math.min(1, dt * 5); }
    world.nightOff = Math.max(0, barS + 46 - (mobile() ? 22 : W * 0.32));   // the title travels with the bar until it reaches its place
    if (barOn && view && view.setNightArt && !world.nightArt && solace && solace.ready) { world.nightArt = true; world.nightWrap = null; nightCache.clear(); loadCoverFonts().then(() => { world.nightFonts = true; setNight(nightFull()); }); }
    // the year block steps aside while the double bar passes under it
    { const bs = barX != null ? barX - camX : -1e9; el.now.classList.toggle('aside', bs > -60 && bs < W); }   // no '1909 Solace' while the model's half is on screen (it starts at bar + 15); while the bar is still off the right edge the block stays (design gate of d00e45a: 1440 stop-026 had neither)
    { const on = new Set(); if (p.meta.era === 5 && p.ready) { const tl = T - p.T0; for (const n of p.notes) if (tl >= n.on && tl < n.off) on.add(n.midi); }
      keys.update(on, p, playX - camX, dy, !mobile() && p.meta.era === 5 && p.ready && world.rise > 0.5 && !(barX != null && barX - camX < W * 0.98) && (world.tab || 0) < 0.5); }
    // the sound control's box: the night keeps its stars out of it (design gate of d00e45a: dots touched 'Turn the sound on')
    if (frame.sbT == null || now - frame.sbT > 500) { frame.sbT = now; const sb = document.getElementById('sound'), r = sb ? sb.getBoundingClientRect() : null; frame.sbox = r && r.width > 0 ? [r.left - 14, r.top - 14, r.right + 14, r.bottom + 14] : null; }
    const tbox = solace && solace.ready ? (() => { const l = (mobile() ? 22 : W * 0.32) + world.nightOff; return [l - 28, 80, l + (world.nightBW || W * 0.62) + 40, bandTopOf(solace) - 12 + dy]; })() : null;
    if (DEBUG) window.__st = { nt: +world.nightTitle.toFixed(2), night: +world.night.toFixed(2), pi: p.i, skyK, ready: model && model.ready, barS: Math.round(barX - camX), camX: Math.round(camX), playX: Math.round(playX), mx0: model && Math.round(model.x0), mx1: model && Math.round(model.x1), notes: model && model.notes.length, tiles: view && view.tiles ? view.tiles.filter((t) => t.rec === model).length : -1 };
    if (sampleUI) {
      // shown while the model's world holds the screen: on phones from the bar at mid-screen (design QA HB1: a line at 0.15 W
      // sat 8 px from where Next lands, so a 20 px drift hid the card; HC9: an empty band where the card was), the card at
      // the left with the full width, so it never squeezes beside the bar
      const bs = barX != null ? barX - camX : 1e9, base = model.ready && barX != null && skyK < 0.04 && root.classList.contains('line-ready');
      const on = base && bs < W * (mobile() ? 0.5 : 0.75);   // desktop: while the model's world is on screen (at the bar the current piece flips between Solace and the model, which made it flicker)
      sampleUI.tx.style.opacity = on ? '' : '0'; if (on) sampleUI.tx.style.transform = `translate3d(${(mobile() ? 22 : Math.max(W * 0.32, (barX != null ? barX - camX : 0) + 48, playX - camX + TRACK_CLEAR)).toFixed(1)}px,${(bandS[0] + 22 + dy).toFixed(1)}px,0)`;
      if (!on) sampleUI.off();
      if (!on && sampleUI.d.classList.contains('on')) { sampleUI.d.style.transform = 'translate3d(-200vw,0,0)'; sampleUI.tx.style.transform = 'translate3d(-200vw,0,0)'; }   // off: out of the screen, so its controls never sit over another (a stale place at 0,0 put Next under the nav's 'Experiment')
      sampleUI.d.classList.toggle('on', on); root.classList.toggle('samples-on', on); sampleUI.d.classList.toggle('headed', on && !world.nightWhole);   /* the card never goes without its heading: the night's when it is whole, else its own line */ if (on) { const sx0 = mobile() ? 22 : Math.max(W * 0.32, (barX != null ? barX - camX : 0) + 48); sampleUI.fit(sx0, bandS[1] + 48 + dy); sampleUI.d.style.transform = `translate3d(${sx0.toFixed(1)}px,${(bandS[1] + 48 + dy).toFixed(1)}px,0)`; sampleUI.settle(sx0, bandS[1] + 48 + dy, `${sampleUI.d.classList.contains('brief')}|${sampleUI.d.classList.contains('headed')}|${sampleUI.d.style.maxWidth}`, now);   /* its box (8 px of padding above) clear of the strip's torn edge (drawn 22-26 px past the band, its tear a few px more) and the brass bar (30 px) on phones too (design gate of 6c0e1f0, HD2: at 18 px the card's see-through top lay over the paper); clear of the sound control (HC7) */ } }   /* never past the right edge */   /* under the roll, on the night */
    window.__glText = { band: bandS ? [bandS[0] + dy, bandS[1] + dy] : null, night: world.nightTitle > 0.5 && world.night > 0.5 && skyK <= 0 ? (window.__nightBoxes || []).map((q) => [q[0] + (world.nightOff || 0), q[1], q[2] + (world.nightOff || 0), q[3], q[4]]) : [], cover: p.meta.era === 5 && (world.titleA || 0) > 0.5 && skyK <= 0 ? (window.__coverBoxes || []) : [] };   // the text drawn into the WebGL layers, and the strip's band, for the line check (design QA HC2, HC11)
    const cover = { tbox, sbox: frame.sbox, nightOff: world.nightOff, night: world.night, nightTitle: world.nightTitle, exit: world.exit, rect: coverRect(), left: firstV ? (mobile() && world.rise > 0.5 ? Math.min(firstV.x0 - GAP_PX * 0.5, camX - 4) : firstV.x0 - GAP_PX * 0.5) : null,   /* phones: once risen the cover fills the width (its edge ran 22 px in, under the year and the ribbon) */ round: world.round || [-1e4, -1e4, 1], rise: world.rise, titleA: world.titleA, breath: world.breath };

    if (now - (frame.visAt || 0) > 250) { frame.visAt = now; root.dataset.visible = line.pieces.filter((r) => r.x1 > camX && r.x0 < camX + W).map((r) => r.meta.id).join(' '); }
    // as the camera pulls back the roll rewinds, so the model's notes are on it again under "What the model wrote"
    const rew = model && skyK > 0 ? Math.min(1, skyK / 0.1) : 0, playR = rew ? playX + (model.x0 - 30 - playX) * (1 - Math.pow(1 - rew, 3)) : playX;
    if (view && (skyK < 0.31 || !sky)) view.frame({ weights: pw, camX, dy, playX: playR, time: (now - t0) / 1000, light: lightS, front, band: bandS, cover: skyK > 0 ? { ...cover, rise: 0 } : cover, barX: skyK > 0 ? null : barX, tracker: skyK > 0 ? 0 : trackS, rows: p.rows || 40, chads, modern: modernS, ph: Math.min(1, Math.max(0, (pos - (PRE() - W * 0.14)) / (W * 0.12))) * (mobile() ? Math.min(1, Math.max(0, (pos - 20) / (H * 0.35))) : 1) });   /* the playhead's light comes as the first notes reach it */
    skyFrame(skyK, { playX: camX + W / 2, playSX: W / 2, bandC: (bandS[0] + bandS[1]) / 2, dy });   /* the pull-back is centred on the screen (the camera has moved onto the model's piece) */
    if (window.__perf) (window.__perf.cpu || (window.__perf.cpu = [])).push(+(performance.now() - tF0).toFixed(2));   // script time of this frame (?perf)
    requestAnimationFrame(frame);
  }

  addEventListener('resize', () => { W = innerWidth; H = innerHeight; layoutChanged(); frame.qW = 0; if (view) view.resize(W, H); if (sky) sky.resize(W, H); { root.style.setProperty('--line-px', `${Math.ceil(scrollSpan() + skySpan() + 40)}px`); layoutChanged(); } });

  // ---- boot: first piece now, the renderer once the page is idle, the rest after the first move
  const first = fetchJSON(`${DATA}line/${index.pieces[0].n}.json`);
  const viewP = (async () => {
    await first;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    await new Promise((r) => (window.requestIdleCallback ? requestIdleCallback(r, { timeout: 900 }) : setTimeout(r, 300)));
    if (tier === 'gl') {
      try { const { GLView } = await import('./gl/renderer.js'); return new GLView(el.canvas, line, eraData); } catch (e) { console.warn('WebGL tier failed, using 2D', e); root.dataset.tier = '2d'; }
    }
    const { View2D } = await import('./view2d.js');
    return new View2D(el.canvas, line, eraData);
  })();
  await fillPiece(line.pieces[0], await first);
  if (document.fonts) document.fonts.ready.then(() => { frame.qW = 0; });   // the question's span is measured again once its face has loaded
  requestAnimationFrame(frame);
  const at = /#at=(\d{4}|after|bar|sky\d*)(?:-(\d+))?/.exec(location.hash); // a review link can open the line at a piece: #at=1909, #at=sky, #at=sky40, #at=after-8 (the model's eighth sample)
  view = await viewP; if (new URLSearchParams(location.search).has("debug")) window.__view = view;
  view.resize(W, H);
  for (const [rec, yOff] of pending.splice(0)) await view.addPiece(rec, yOff);
  // real paper (about 370 KB) waits for the visitor's first move, or 8 s, so the first load stays within budget
  if (view.loadMaterials) { let done = false; const go = () => { if (!done) { done = true; view.loadMaterials(mobile() || matchMedia('(pointer: coarse)').matches ? `${ROOT}materials/m/` : `${ROOT}materials/`);   /* phones: the half-size set (about 1.3 MB, not 5) */ } };
    for (const ev of ['scroll', 'wheel', 'touchstart', 'keydown']) addEventListener(ev, go, { once: true, passive: true }); setTimeout(go, 8000); }
  if (firstDom) { const fd = firstDom; firstDom = null; fd.style.transition = 'opacity 500ms'; fd.style.opacity = '0'; setTimeout(() => fd.remove(), 600); }
  // the next two pieces as soon as the page is idle; the rest once the visitor moves or after a moment of reading
  const early = line.pieces.slice(1, 3).map((rec) => [rec, fetchJSON(`${DATA}line/${rec.meta.n}.json`)]);
  for (const [rec, pr] of early) await fillPiece(rec, await pr);
  await new Promise((res) => { if (at) { res(); return; } let done = false; const go = () => { if (!done) { done = true; res(); } }; addEventListener('scroll', go, { once: true, passive: true }); addEventListener('wheel', go, { once: true, passive: true }); addEventListener('touchstart', go, { once: true, passive: true }); el.sound.addEventListener('click', go, { once: true }); setTimeout(go, 1800); });
  const rest = line.pieces.slice(3).map((rec) => [rec, fetchJSON(`${DATA}line/${rec.meta.n}.json`)]);
  for (const [rec, pr] of rest) await fillPiece(rec, await pr);
  if (at && at[1].startsWith('sky')) { await ensureSky(); const f = at[1].length > 3 ? +at[1].slice(3) / 100 : 0.999; const y = journeyTop() + scrollSpan() + skySpan() * f; if (lenis) lenis.scrollTo(y, { immediate: true, force: true }); else scrollTo(0, y); }
  else if (at && at[1] === 'bar' && barX != null) scrollToPos(barX - start() - 60);
  else if (at) { const i = line.pieces.findIndex((r) => (at[1] === 'after' ? r.meta.kind === 'generated' : String(r.meta.year) === at[1])); if (i >= 0) {
    // a deep link lands where a visitor would see the piece settled: the first piece centred after the headline,
    // a world II plate part inked and part cut, the others at their first note
    const r = line.pieces[i], first = r.map[0][1] - start();
    scrollToPos(i === 0 ? Math.max(first, mobile() ? 30 + H * 0.4 : 40 + W * 0.36) : r.meta.era === 2 ? r.x0 + (r.x1 - r.x0) * 0.42 - start() : r.meta.era === 5 ? Math.max(first - W * 0.04, r.x0 - GAP_PX * 0.5 + 4 + W * PH() - start()) : first - W * 0.04); } }
  root.classList.add('line-ready');
  if (at && at[1] === 'after' && at[2] && +at[2] - 1 !== sampleK) await showSample(+at[2] - 1);
  for (const rec of line.pieces) {
    const row = pieceRow(rec.P, rec.i); el.list.appendChild(row);
    row.querySelector('.pbtn').addEventListener('click', () => { jump(rec.i); if (!sound.on) toggleSound(); });
  }
}

addEventListener('scroll', () => { if (tier === 'static') document.body.classList.add('past'); }, { passive: true });

(async () => {
  try {
    const index = await fetchJSON(`${DATA}line.json`);
    if (tier === 'static') await staticTier(index); else await movingTier(index);
  } catch (e) {
    console.error(e);
    el.title.textContent = say('error.scores_failed'); el.who.textContent = say('error.reload');
  }
})();

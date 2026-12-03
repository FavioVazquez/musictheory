/* MTPractice (practice-core/1): the reading-practice tool's pure core (owner via the director, 2026-11-29; spec:
   handoff/plans/reading-practice-tool-spec.md). No page, no sound: positions on the staff, key signatures, the
   accidental a note shows, the level generators and the weighted mix, tap scoring, and staffSvg(), which draws one
   note on a staff from SMuFL glyphs taken out of our own Verovio engravings (practice-glyphs.json). Loaded in the page
   (window.MTPractice) and in node for the tests (module.exports).
   A note is {step: 'C'..'B', alter: -2..2, oct}; octave 4 holds middle C (C4 = MIDI 60). A staff position counts
   lines and spaces up from the bottom line (0); the top line is 8. */
(function (root) {
'use strict';
const STEPS = 'CDEFGAB', SEMI = [0, 2, 4, 5, 7, 9, 11];
const dia = n => n.oct * 7 + STEPS.indexOf(n.step);  // diatonic number: C0 = 0
const BOTTOM = { treble: { step: 'E', oct: 4 }, bass: { step: 'G', oct: 2 } };  // each clef's bottom line
const SHARPS = 'FCGDAEB', FLATS = 'BEADGCF';
// where a signature's sharps and flats sit, as notes (the standard engraved positions)
const KEYSIG = {
  treble: { sharp: ['F5', 'C5', 'G5', 'D5', 'A4', 'E5', 'B4'], flat: ['B4', 'E5', 'A4', 'D5', 'G4', 'C5', 'F4'] },
  bass: { sharp: ['F3', 'C3', 'G3', 'D3', 'A2', 'E3', 'B2'], flat: ['B2', 'E3', 'A2', 'D3', 'G2', 'C3', 'F2'] },
};
const parse = s => ({ step: s[0], alter: 0, oct: +s[s.length - 1] });

function staffPos(clef, n) { return dia(n) - dia(BOTTOM[clef]); }
// the ledger lines a note at position p needs: every even position from the staff out to it
function ledgers(p) {
  const out = [];
  for (let q = -2; q >= p; q -= 2) out.push(q);
  for (let q = 10; q <= p; q += 2) out.push(q);
  return out;
}
// a key's alterations by letter: fifths > 0 sharps, < 0 flats
function keyAlters(fifths) {
  const out = {};
  if (fifths > 0) for (const s of SHARPS.slice(0, fifths)) out[s] = 1;
  if (fifths < 0) for (const s of FLATS.slice(0, -fifths)) out[s] = -1;
  return out;
}
function keySigPositions(clef, fifths) {
  const list = fifths > 0 ? KEYSIG[clef].sharp.slice(0, fifths) : KEYSIG[clef].flat.slice(0, -fifths);
  return list.map(s => staffPos(clef, parse(s)));
}
const ACC = { '-2': 'double-flat', '-1': 'flat', 0: 'natural', 1: 'sharp', 2: 'double-sharp' };
// the sign written before a note in a key: none when the key already gives it, else the note's own (a natural when
// the key alters that letter and the note does not)
function accidentalFor(n, fifths) {
  const k = keyAlters(fifths)[n.step] || 0, a = n.alter || 0;
  return a === k ? null : ACC[a];
}
const midi = n => 12 * (n.oct + 1) + SEMI[STEPS.indexOf(n.step)] + (n.alter || 0);
// the tonic of a key: the major key a fifth up per sharp (C, G, D ...), the relative minor a minor third below
function tonic(fifths, mode = 'major') {
  let s = (fifths * 4) % 7; if (s < 0) s += 7;  // each fifth is four diatonic steps up
  if (mode === 'minor') s = (s + 5) % 7;
  const step = STEPS[s], alter = keyAlters(fifths)[step] || 0;
  return { step, alter };
}

// ---- levels (spec 1.1): N1 lines and spaces, N2 one ledger line, N3 two and three; naturals only
const RANGE = {
  treble: { N1: ['E4', 'F5'], N2: ['C4', 'A5'], N3: ['A3', 'C6'] },
  bass: { N1: ['G2', 'A3'], N2: ['E2', 'C4'], N3: ['C2', 'E4'] },
};
function levelNotes(clef, level) {
  const [lo, hi] = RANGE[clef][level].map(parse), out = [];
  for (let d = dia(lo); d <= dia(hi); d++) out.push({ step: STEPS[d % 7], alter: 0, oct: Math.floor(d / 7) });
  return out;
}
const same = (a, b) => a.step === b.step && (a.alter || 0) === (b.alter || 0) && a.oct === b.oct;
// the weighted mix (spec 1.1): each note's weight grows with its misses in the recent history and shrinks with its
// recent right answers, never under 1 nor over the rest together (so no note takes more than half the draws)
function draw(clef, level, history = [], rng = Math.random, notes = null) {
  const pool = notes || levelNotes(clef, level);
  const w = pool.map(n => {
    let x = 1;
    for (const h of history.slice(-50)) if (same(h.note, n)) x += h.ok ? -0.25 : 1.5;
    return Math.max(1, x);
  });
  const total = w.reduce((a, b) => a + b, 0);
  for (let i = 0; i < w.length; i++) w[i] = Math.min(w[i], total - w[i] || w[i]);  // at most half the weight
  const sum = w.reduce((a, b) => a + b, 0);
  let r = rng() * sum;
  for (let i = 0; i < pool.length; i++) { r -= w[i]; if (r < 0) return pool[i]; }
  return pool[pool.length - 1];
}

// ---- rhythm (spec 1.3): each written onset takes the nearest tap within 140 ms (each tap once); within 60 ms it is
// on time, else early or late by the ms; an onset no tap reaches is missed; taps left over are extra
function scoreTaps(onsets, taps, opts = {}) {
  const ON = opts.on ?? 60, NEAR = opts.near ?? 140, used = new Set();
  const notes = onsets.map(t => {
    let best = -1, bd = Infinity;
    taps.forEach((x, i) => { const d = Math.abs(x - t); if (!used.has(i) && d <= NEAR && d < bd) { bd = d; best = i; } });
    if (best < 0) return { t, kind: 'missed' };
    used.add(best); const ms = taps[best] - t;
    return { t, ms, kind: Math.abs(ms) <= ON ? 'on' : ms < 0 ? 'early' : 'late' };
  });
  return { notes, extra: taps.length - used.size };
}

// ---- drawing one note on a staff (spec 3.2), in staff spaces: S px per space, glyphs in font units (units_per_em to
// four staff spaces, SMuFL), y down from the top line. Every part carries a class and data-*, for the tests.
const GLYPH = { treble: 'E050', bass: 'E062', whole: 'E0A2', half: 'E0A3', black: 'E0A4', sharp: 'E262', flat: 'E260',
  natural: 'E261', 'double-sharp': 'E263', 'double-flat': 'E264', brace: 'E000' };
const CLEF_LINE = { treble: 2, bass: 6 };  // the line each clef's glyph origin sits on (G on the second line, F on the fourth)
// opts.grand (the grand-staff levels): both staves, treble above bass, joined by a brace and a system line; the note is
// drawn on the staff opts.clef names, the other staff empty. Each staff's lines and glyphs carry data-staff.
const GRAND_GAP = 4;  // staff spaces from the treble staff's bottom line to the bass staff's top line (middle C fits both)
function staffSvg(G, opts) {
  const clef = opts.clef || 'treble', n = opts.note, fifths = opts.fifths || 0, S = opts.space || 10, head = opts.head || 'whole';
  const grand = !!opts.grand, staves = grand ? ['treble', 'bass'] : [clef];
  const dyOf = st => (grand && st === 'bass' ? (4 + GRAND_GAP) * S : 0);
  const units = (G && G.units_per_em) || 1000, k = 4 * S / units;
  let yMin = -S * 0.5, yMax = 4.5 * S;  // the staff with half a space around it, grown by every glyph's box
  let dy = 0;  // the staff being drawn (grand: the bass staff sits below the treble one)
  const glyph = (id, x, pos, cls, extra = '') => {
    const g = G && G.glyphs && G.glyphs[GLYPH[id] || id];
    const y = dy + (8 - pos) * S / 2;
    if (g && g.bh != null) { yMin = Math.min(yMin, y - (g.y + g.bh) * k - S * 0.25); yMax = Math.max(yMax, y - g.y * k + S * 0.25); }
    return g ? `<path class="${cls}"${extra} transform="translate(${r(x)} ${r(y)}) scale(${r(k, 5)} ${r(-k, 5)})" d="${g.d}"/>` : `<g class="${cls}"${extra}/>`;
  };
  const adv = id => { const g = G && G.glyphs && G.glyphs[GLYPH[id] || id]; return (g && g.w ? g.w * k : 1.2 * S); };
  const pos = n ? staffPos(clef, n) : null;
  const x0 = grand ? S * 1.4 : 0;   // room for the brace
  let x = x0 + S * 0.6;
  const parts = [];
  // the clef and the signature on every staff, at the same x (a grand staff lines them up)
  let xs = x;
  for (const st of staves) {
    dy = dyOf(st); x = xs;
    const sa = grand ? ` data-staff="${st}"` : '';
    parts.push(glyph(st, x, CLEF_LINE[st], 'pr-clef', ` data-clef="${st}"${sa}`));
    x = xs + (grand ? Math.max(adv('treble'), adv('bass')) : adv(st)) + S * 0.8;
    const ks = keySigPositions(st, fifths), kid = fifths > 0 ? 'sharp' : 'flat';
    for (const p of ks) { parts.push(glyph(kid, x, p, 'pr-keyacc', ` data-pos="${p}"${sa}`)); x += adv(kid) + S * 0.15; }
    x += S * (ks.length ? 1.2 : 1.6);
  }
  dy = dyOf(clef);
  if (n) {
    const acc = accidentalFor(n, fifths);
    if (acc) { parts.push(glyph(acc, x, pos, 'pr-accid', ` data-accid="${acc}"`)); x += adv(acc) + S * 0.35; }
    const hw = adv(head);
    for (const p of ledgers(pos)) { const y = dy + (8 - p) * S / 2; yMin = Math.min(yMin, y - S * 0.5); yMax = Math.max(yMax, y + S * 0.5); parts.push(`<line class="pr-ledger" data-pos="${p}" x1="${r(x - S * 0.4)}" x2="${r(x + hw + S * 0.4)}" y1="${r(y)}" y2="${r(y)}"/>`); }
    parts.push(glyph(head, x, pos, 'pr-note', ` data-pos="${pos}" data-midi="${midi(n)}"${grand ? ` data-staff="${clef}"` : ''}`));
    x += hw + S * 2;
  }
  const W = opts.width ? Math.max(opts.width, x) : x + S;
  const lineSet = st => { const d = dyOf(st); return [0, 2, 4, 6, 8].map(p => { const y = d + (8 - p) * S / 2; return `<line class="pr-line" data-pos="${p}" x1="${r(x0)}" x2="${r(W)}" y1="${r(y)}" y2="${r(y)}"/>`; }).join(''); };
  let lines;
  if (grand) {
    // the bass staff's own lines (the note's staff first, so a test reading the first .pr-lines reads the note's staff),
    // the system line at the left joining both, and the brace (its glyph is one em = four spaces tall: stretched to the
    // system, a little wider)
    const top = 0, bot = dyOf('bass') + 4 * S, H = bot - top;
    yMax = Math.max(yMax, bot + S * 0.5);
    const order = clef === 'bass' ? ['bass', 'treble'] : ['treble', 'bass'];
    lines = order.map(st => `<g class="pr-lines" data-staff="${st}">${lineSet(st)}</g>`).join('') +
      `<line class="pr-line pr-sysline" x1="${r(x0)}" x2="${r(x0)}" y1="${r(top)}" y2="${r(bot)}"/>`;
    const g = G && G.glyphs && G.glyphs[GLYPH.brace];
    if (g) { const ky = H / units, kx = Math.min(2.2, ky / k) * k; parts.unshift(`<path class="pr-brace" transform="translate(${r(x0 - S * 0.25 - g.bw * kx)} ${r(bot)}) scale(${r(kx, 5)} ${r(-ky, 5)})" d="${g.d}"/>`); }
  } else lines = `<g class="pr-lines">${lineSet(clef)}</g>`;
  const y0 = yMin, h = yMax - yMin;  // every glyph whole (the treble clef rises above the staff and its tail falls below)
  return `<svg class="pr-staff" xmlns="http://www.w3.org/2000/svg" viewBox="0 ${r(y0)} ${r(W)} ${r(h)}" data-clef="${clef}"${grand ? ' data-grand=""' : ''} data-fifths="${fifths}">` +
    `${lines}${parts.join('')}</svg>`;
}
const r = (v, d = 2) => +v.toFixed(d);

const P = { STEPS, staffPos, ledgers, keyAlters, keySigPositions, accidentalFor, midi, tonic, levelNotes, draw, scoreTaps, staffSvg, RANGE };
if (typeof module !== 'undefined' && module.exports) module.exports = P;
else root.MTPractice = P;
})(typeof window !== 'undefined' ? window : this);

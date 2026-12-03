// The line's model: pieces in date order, laid end to end. One unit of x is one CSS pixel of the engraving at the
// line's scale. Time T runs over the whole line (each piece's opening, then a breath before the next).
// Every piece is laid out from the index (its engraving's size and length) before its data arrives, so the line's
// length never changes under the visitor; a piece's own time map is filled in when its notes load.

import { t as say, td } from './i18n/index.js';

export const GAP_PX = 96; // the breath between two pieces, on the line
export const GAP_MS = 1300; // the same breath in time (about one beat at the slowest tempo)
export const STAFF_SPACE_VB = 9; // Verovio at scale 40: one staff space in viewBox units

// each source's name on the page, by key (src/i18n: pieces.source.*)
const SOURCE_NAMES = {
  'pl-wnifc/humdrum-polish-scores': 'pieces.source.humdrum_polish',
  'pdmx-v9 (zenodo 15571083)': 'pieces.source.pdmx',
  'musictheory/own: Breitkopf 371 Choralgesänge, No. 1': 'pieces.source.breitkopf_own',
  'OpenScore/Lieder': 'pieces.source.openscore_lieder',
  'OpenScore/StringQuartets': 'pieces.source.openscore_quartets',
  'brinkmann/slave-songs-1867': 'pieces.source.slave_songs',
};
export const sourceLabel = (P) => (SOURCE_NAMES[P.source] ? say(SOURCE_NAMES[P.source]) : td('source', (P.source || '').split(',')[0]));
export const licenceLabel = (P) => (P.licence || '').split(' (')[0].replace(/;.*$/, '');

const formatWho = (c) => { const m = /^([^,]+),\s*(.+)$/.exec(c || ''); return m ? `${m[2]} ${m[1]}` : c || ''; };
export const who = (P) => td('composer', formatWho(P.composer));
export const titleOf = (P) => td('title', (P.title || '').replace(/^\d+\.\s*/, '').replace(/^In festo [^/]+\//, '').replace(/\s+–\s+/g, ' – '));

export async function fetchJSON(url) {
  const r = await fetch(url, { credentials: 'same-origin' });
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return r.json();
}

// measure every notehead of an engraved system, in viewBox units, by laying the SVG out once off-screen
export function measure(svgText) {
  const host = document.createElement('div');
  host.style.cssText = 'position:absolute;left:-30000px;top:0;visibility:hidden;pointer-events:none;';
  host.innerHTML = svgText;
  document.body.appendChild(host);
  const svg = host.querySelector('svg');
  const vb = svg.getAttribute('viewBox').split(/\s+/).map(Number);
  svg.setAttribute('width', vb[2]); svg.setAttribute('height', vb[3]);
  const base = svg.getBoundingClientRect();
  const sx = vb[2] / base.width, sy = vb[3] / base.height;
  const pos = new Map();
  for (const g of svg.querySelectorAll('g.note')) {
    const head = g.querySelector('g.notehead') || g;
    const r = head.getBoundingClientRect();
    if (!r.width) continue;
    // open heads (SMuFL E0A0 breve, E0A2 whole, E0A3 half): world II's cut draws their shaded rim darker (owner, 2026-11-26,
    // "open notes darker": thin raised rings read pale at phone distance; WebGL tier light map blue, 2D tier ring layers)
    const u = head.querySelector('use'), href = u ? u.getAttribute('href') || u.getAttribute('xlink:href') || '' : '';
    pos.set(g.getAttribute('data-id'), [(r.left - base.left + r.width / 2) * sx, (r.top - base.top + r.height / 2) * sy, r.width * sx, r.height * sy, /^#E0A[023]/.test(href) ? 1 : 0]);
  }
  let top = Infinity, bot = -Infinity;
  for (const s of svg.querySelectorAll('g.staff > path')) { const r = s.getBoundingClientRect(); if (r.width > 40) { top = Math.min(top, r.top - base.top); bot = Math.max(bot, r.bottom - base.top); } }
  // each staff's five lines, from the first measure (for the part-books, which split the system by staff)
  const staves = [];
  const m0 = svg.querySelector('g.measure');
  if (m0) for (const st of m0.querySelectorAll(':scope > g.staff')) {
    let t = Infinity, b = -Infinity;
    for (const pth of st.querySelectorAll(':scope > path')) { const r = pth.getBoundingClientRect(); t = Math.min(t, r.top - base.top); b = Math.max(b, r.bottom - base.top); }
    if (b > t) staves.push([t * sy, b * sy]);
  }
  host.remove();
  return { w: vb[2], h: vb[3], pos, staffTop: top * sy, staffBot: bot * sy, staves };
}

export class Line {
  constructor(index, k) {
    this.k = k; this.pieces = [];
    let x = 0, T = 0;
    for (const [i, meta] of index.pieces.entries()) {
      const kp = k * (meta.scale || 1);
      const w = meta.vb[0] * kp, h = meta.vb[1] * kp;
      const rec = { i, meta, P: meta, k: kp, x0: x, x1: x + w, w, h, T0: T, T1: T + meta.end_ms, notes: [], ready: false,
        staffTop: h * 0.12, staffBot: h * 0.88, map: [[0, x + 40 * kp], [meta.end_ms, x + w - 8 * kp]] };
      this.pieces.push(rec);
      x = rec.x1 + GAP_PX; T = rec.T1 + GAP_MS;
    }
    this.total = this.pieces.at(-1).x1; this.totalT = this.pieces.at(-1).T1;
  }

  fill(rec, P) {
    const m = measure(P.svg), k = rec.k, x0 = rec.x0;
    rec.P = P; rec.staffTop = m.staffTop * k; rec.staffBot = m.staffBot * k; rec.staves = m.staves.map(([a, b]) => [a * k, b * k]);
    const notes = [];
    for (const [id, on, off, midi, staff] of P.notes) {
      const p = m.pos.get(id); if (!p) continue;
      notes.push({ id, on, off, midi, staff, x: x0 + p[0] * k, y: p[1] * k, w: p[2] * k, h: p[3] * k, glow: 0, open: p[4] });
    }
    const firstX = new Map();
    for (const n of notes) if (!firstX.has(n.on) || firstX.get(n.on) > n.x) firstX.set(n.on, n.x);
    let run = x0;
    const pts = [...firstX.entries()].sort((a, b) => a[0] - b[0]).map(([t, x]) => [t, (run = Math.max(run, x))]);
    const startX = Math.min(x0 + 40 * k, pts.length ? pts[0][1] - 24 : x0);
    const map = [[0, startX], ...pts.filter(([t]) => t > 0), [P.end_ms, x0 + rec.w - 8 * k]];
    if (pts.length && pts[0][0] === 0) map[0] = [0, Math.min(startX, pts[0][1])];
    rec.map = map;
    // each note's end on the line, for the roll's slots
    for (const n of notes) n.x2 = Math.max(n.x + n.w * 0.6, Line.xOfT(rec, n.off) - 2);
    rec.notes = notes; rec.lo = Math.min(...notes.map((n) => n.midi)); rec.hi = Math.max(...notes.map((n) => n.midi));
    rec.ready = true;
    return rec;
  }

  static xOfT(p, t) { const m = p.map; if (t <= m[0][0]) return m[0][1]; for (let i = 1; i < m.length; i++) if (t <= m[i][0]) { const [t0, x0] = m[i - 1], [t1, x1] = m[i]; return x0 + (x1 - x0) * ((t - t0) / Math.max(1e-6, t1 - t0)); } return m.at(-1)[1]; }
  static tOfX(p, x) { const m = p.map; if (x <= m[0][1]) return 0; for (let i = 1; i < m.length; i++) if (x <= m[i][1]) { const [t0, x0] = m[i - 1], [t1, x1] = m[i]; return t0 + (t1 - t0) * ((x - x0) / Math.max(1e-6, x1 - x0)); } return m.at(-1)[0]; }

  at(x) { const ps = this.pieces; for (let i = 0; i < ps.length; i++) if (x < ps[i].x1 + GAP_PX * 0.5) return ps[i]; return ps.at(-1); }
  xOfT(T) {
    const ps = this.pieces;
    for (let i = 0; i < ps.length; i++) { const p = ps[i]; if (T <= p.T1) return T < p.T0 ? lerpGap(ps[i - 1], p, T) : Line.xOfT(p, T - p.T0); }
    return this.total;
  }
  tOfX(x) {
    const ps = this.pieces;
    for (let i = 0; i < ps.length; i++) {
      const p = ps[i], startX = p.map[0][1];
      if (x < startX) { const q = ps[i - 1]; if (!q) return -1; /* before the first note: nothing sounds yet */ const ex = q.map.at(-1)[1]; return q.T1 + (p.T0 - q.T1) * Math.max(0, Math.min(1, (x - ex) / Math.max(1, startX - ex))); }
      if (x <= p.map.at(-1)[1]) return p.T0 + Line.tOfX(p, x);
    }
    return this.totalT;
  }
  // the year under a line x, interpolated between pieces (for the timeline and the paper)
  yearAt(x) {
    const ps = this.pieces, yr = (p) => p.meta.year || 1910;
    if (x <= ps[0].x1) return yr(ps[0]);
    for (let i = 1; i < ps.length; i++) {
      if (x < ps[i].x0) { const t = (x - ps[i - 1].x1) / Math.max(1, ps[i].x0 - ps[i - 1].x1); return yr(ps[i - 1]) + (yr(ps[i]) - yr(ps[i - 1])) * t; }
      if (x <= ps[i].x1) return yr(ps[i]);
    }
    return yr(ps.at(-1));
  }
}
function lerpGap(q, p, T) {
  if (!q) return p.map[0][1];
  const ex = q.map.at(-1)[1], sx = p.map[0][1];
  return ex + (sx - ex) * ((T - q.T1) / Math.max(1, p.T0 - q.T1));
}

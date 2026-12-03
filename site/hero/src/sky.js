// After the model's piece the camera pulls back: the stage shrinks into the whole line, seen from far off as one
// thread of engraved paper, 1591 to 1909 and the model's red bars; then the thread's pieces leave it for their places
// among all 15,044 scores of the atlas (its map: what the notes do), and the line stays as a constellation through
// them. A 2D canvas under the stage; the stars are drawn once into an offscreen field.
import { ERAS, eraAt } from './eras.js';
import { t as say } from './i18n/index.js';

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const ramp = (k, a, b) => ease((k - a) / (b - a));
const rgb = (c, a = 1) => `rgba(${c.map((v) => Math.round(clamp(v) * 255)).join(',')},${a})`;
// the night after the bar (world VI's ground), and the deeper night the sky opens into
const NIGHT0 = [27 / 255, 34 / 255, 49 / 255], NIGHT1 = [12 / 255, 16 / 255, 26 / 255];
const VERMILION = [0.86, 0.32, 0.2];

export class Sky {
  constructor(canvas, line) {
    this.c = canvas; this.g = canvas.getContext('2d'); this.line = line; this.dpr = Math.min(2, devicePixelRatio || 1);
    this.pts = null; this.field = null; this.thumbs = new Map(); this.k = 0;
  }
  async load(url, metaUrl, base) {
    const [b, m] = await Promise.all([fetch(url).then((r) => r.arrayBuffer()), fetch(metaUrl).then((r) => r.json())]);
    // names (title, composer, year, open or not) and the model's ten samples placed on the map, for the stars that play
    if (base) Promise.all([fetch(`${base}sky-names.json`).then((r) => (r.ok ? r.json() : null)), fetch(`${base}sky-model.json`).then((r) => (r.ok ? r.json() : null))]).then(([nm, md]) => { this.names = nm; this.modelPts = md && md.samples; this.field = null; }).catch(() => {});
    const v = new DataView(b), n = m.n, x = new Float32Array(n), y = new Float32Array(n), yr = new Uint16Array(n), sz = new Uint8Array(n);
    for (let i = 0; i < n; i++) { x[i] = v.getUint16(i * 8, true) / 65535; y[i] = v.getUint16(i * 8 + 2, true) / 65535; yr[i] = v.getUint16(i * 8 + 4, true); sz[i] = v.getUint8(i * 8 + 6); }
    this.pts = { n, x, y, yr, sz }; this.meta = m; this.field = null;
  }
  resize(w, h) { this.w = w; this.h = h; this.c.width = Math.round(w * this.dpr); this.c.height = Math.round(h * this.dpr); this.field = null; this.dust = null; this.grid = null; }
  // the map's box on screen: wide, above the doors
  box() { const m = this.w < 760, b = m ? [this.w * 0.06, this.h * 0.11, this.w * 0.88, this.h * 0.38] : [this.w * 0.05, this.h * 0.09, this.w * 0.9, this.h * 0.6];
    if (this.maxBot != null && b[1] + b[3] > this.maxBot) { const f = Math.max(0.4, (this.maxBot - b[1]) / b[3]); b[3] *= f; b[2] *= f; b[0] = (this.w - b[2]) / 2; }   // the whole map above the copy, kept in proportion
    return b; }
  // the map ends above the sky's copy (main.js measures it): a change redraws the field and its pick grid
  setMaxBottom(y) { if (Math.abs((this.maxBot ?? -1) - y) < 1) return; this.maxBot = y; this.field = null; this.grid = null; }   /* the map fills down to the copy (no empty lower third) */
  starXY(i, f = 1) { const [bx, by, bw, bh] = this.box(), P = this.pts; const cx = this.w / 2, cy = by + bh / 2; return [cx + (bx + P.x[i] * bw - cx) * f, cy + (by + P.y[i] * bh - cy) * f]; }
  buildField() {
    const P = this.pts; if (!P) return;
    const c = document.createElement('canvas'), d = this.dpr; c.width = this.c.width; c.height = this.c.height;
    const g = c.getContext('2d'); g.scale(d, d);
    const col = {}; for (const e of [1, 2, 3, 4, 5]) col[e] = ERAS[e].paper;
    col[5] = [0.8, 0.9, 0.82];   // the last world's points read a little green, like the cover they came from
    for (let i = 0; i < P.n; i++) {
      const e = P.yr[i] ? (P.yr[i] < 1650 ? 1 : P.yr[i] < 1750 ? 2 : P.yr[i] < 1820 ? 3 : P.yr[i] < 1880 ? 4 : 5) : 3;
      const [x, y] = this.starXY(i), h = ((i * 2654435761) >>> 0) / 4294967296, r = (0.4 + 1.05 * (P.sz[i] / 255) ** 2) * Math.min(1, 0.55 + this.w / 2400);
      // the points that play read brighter and a little larger at rest, so people aim at them (owner, 2026-11-25); the
      // rest are dimmer. Until the names arrive every point is drawn the old way
      const pl = this.names ? !!this.names.plays[i] : null;
      g.fillStyle = rgb(col[e], pl === null ? 0.28 + 0.5 * h : pl ? 0.72 + 0.26 * h : 0.16 + 0.22 * h);
      g.beginPath(); g.arc(x, y, pl ? r + 0.45 : r, 0, Math.PI * 2); g.fill();
    }
    this.field = c;
  }
  // the paper a piece sits on in the far view: its world's paper; the model's on the roll it was punched into
  paperOf(rec) { return rec.meta.kind === 'generated' ? ERAS[6].roll : (ERAS[rec.meta.era] || ERAS[3]).paper; }
  // the model's tiles tinted vermilion once (its notes are the second ink); everyone else's ink as engraved
  inked(rec) {
    if (rec.meta.kind !== 'generated') return rec.rtiles;
    if (!rec.rtilesV) rec.rtilesV = rec.rtiles.map((t) => { const c = document.createElement('canvas'); c.width = t.canvas.width; c.height = t.canvas.height; const g = c.getContext('2d'); g.drawImage(t.canvas, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = rgb(VERMILION); g.fillRect(0, 0, c.width, c.height); return { ...t, canvas: c }; });
    return rec.rtilesV;
  }
  // the star under a screen point on the settled map (k >= 0.62): an atlas point, or one of the model's samples
  // { play: r } instead: the nearest point that plays within r px (a click lands on a point that answers; owner,
  // 2026-11-25), or the model's sample under the pointer
  pick(px, py, opt = {}) {
    const P = this.pts; if (!P || this.k < 0.62) return null;
    if (!this.grid) { const G = new Map(), c = 12; for (let i = 0; i < P.n; i++) { const [x, y] = this.starXY(i); const k = `${Math.floor(x / c)},${Math.floor(y / c)}`; (G.get(k) || G.set(k, []).get(k)).push(i); } this.grid = G; }
    if (opt.play) {
      if (this.modelPts) for (const [k, m] of this.modelPts.entries()) { if (!m.placed) continue; const [x, y] = this.mXY(m); if ((x - px) ** 2 + (y - py) ** 2 < 14 * 14) return { model: k, x, y }; }
      return this.near(px, py, opt.play, (i) => this.names && this.names.plays[i]);
    }
    let best = null, bd = 9 * 9;
    if (this.modelPts) for (const [k, m] of this.modelPts.entries()) { if (!m.placed) continue; const [x, y] = this.mXY(m); const d = (x - px) ** 2 + (y - py) ** 2; if (d < 14 * 14 && d < bd * 2) return { model: k, x, y }; }
    const cx = Math.floor(px / 12), cy = Math.floor(py / 12);
    for (let gx = cx - 1; gx <= cx + 1; gx++) for (let gy = cy - 1; gy <= cy + 1; gy++) for (const i of this.grid.get(`${gx},${gy}`) || []) { const [x, y] = this.starXY(i); const d = (x - px) ** 2 + (y - py) ** 2; if (d < bd) { bd = d; best = { i, x, y }; } }
    return best;
  }
  // the nearest atlas point within r px that passes ok(i)
  near(px, py, r, ok = () => true) {
    if (!this.grid) return null;
    const c = 12, n = Math.ceil(r / c), cx = Math.floor(px / c), cy = Math.floor(py / c); let best = null, bd = r * r;
    for (let gx = cx - n; gx <= cx + n; gx++) for (let gy = cy - n; gy <= cy + n; gy++) for (const i of this.grid.get(`${gx},${gy}`) || []) { if (!ok(i)) continue; const [x, y] = this.starXY(i); const d = (x - px) ** 2 + (y - py) ** 2; if (d < bd) { bd = d; best = { i, x, y }; } }
    return best;
  }
  mXY(m) { const [bx, by, bw, bh] = this.box(); return [bx + m.x * bw, by + m.y * bh]; }
  // a small picture of one piece: its paper and its ink, for the thread when the line is far off
  thumb(rec) {
    if (this.thumbs.has(rec)) return this.thumbs.get(rec);
    if (!rec.rtiles || rec.yOff == null) return null;
    const s = 0.14, top = -8, hh = rec.h + 16;   // the whole system, so no stem is pressed against the paper's edge
    const c = document.createElement('canvas'); c.width = Math.max(2, Math.ceil(rec.w * s)); c.height = Math.max(2, Math.ceil(hh * s));
    const g = c.getContext('2d');
    g.fillStyle = rgb(this.paperOf(rec)); g.fillRect(0, 0, c.width, c.height);
    for (const t of this.inked(rec)) g.drawImage(t.canvas, (t.x - rec.x0) * s, -top * s, t.w * s, t.h * s);
    const o = { c, top, hh }; this.thumbs.set(rec, o); return o;
  }
  // k: 0 at the end of the line, 1 when the doors are open. view: where the stage's camera stands now
  frame(k, { playX, playSX, bandC, dy }) {
    this.k = k;
    const g = this.g, d = this.dpr, W = this.w, H = this.h, L = this.line;
    g.setTransform(d, 0, 0, d, 0, 0);
    if (k <= 0) return null;
    if (!this.field && this.pts) this.buildField();
    const first = L.pieces[0], last = L.pieces[L.pieces.length - 1];
    const x0 = first.x0, x1 = last.x1, sF = (W * (W < 760 ? 0.9 : 0.84)) / (x1 - x0);
    // I. the pull-back: one zoom, logarithmic, around the playhead, until the whole line fits the screen
    // slow at first: the night's title block and the model's strip hold the frame while the map begins to show
    const e1 = ramp(k, 0, 0.46) ** 1.7;
    const s = Math.exp(Math.log(sF) * e1);
    const A = playSX + ((W - (x1 - x0) * sF) / 2 + (playX - x0) * sF - playSX) * e1;
    const yLine = H * (W < 760 ? 0.6 : 0.62);
    const OY = (bandC + dy) + (yLine - (bandC + dy)) * e1;
    const X = (x) => A + (x - playX) * s, Y = (y) => OY + (y - bandC) * s;
    // the ground deepens as the camera leaves
    const night = NIGHT0.map((v, i) => v + (NIGHT1[i] - v) * ramp(k, 0.28, 0.66));
    g.fillStyle = rgb(night); g.fillRect(0, 0, W, H);
    // the faint stars of the night after the bar, so the stage's edge never shows as it shrinks
    if (!this.dust) { const c = document.createElement('canvas'); c.width = this.c.width; c.height = this.c.height; const q = c.getContext('2d'); q.scale(d, d);
      for (let i = 0; i < (W * H) / 6800; i++) { const h1 = Math.random(), x = Math.random() * W, y = 90 + Math.random() * (H - 200);   /* none under the top bar or on the ribbon */ q.fillStyle = `rgba(236,227,213,${(0.25 + 0.6 * h1).toFixed(2)})`; q.beginPath(); q.arc(x, y, 0.5 + 1.2 * Math.random() ** 3, 0, 6.283); q.fill(); }
      this.dust = c; }
    { const da = 1 - ramp(k, 0.3, 0.6); if (da > 0) { g.globalAlpha = da; g.drawImage(this.dust, 0, 0, W, H); g.globalAlpha = 1; } }
    // the map, the thread and the walk stay between the top bar and the timeline (design QA M8: points through
    // 'Explore'); main.js passes both edges as this.clip
    const [cT, cB] = this.clip || [90, H - 70];
    g.save(); g.beginPath(); g.rect(0, cT, W, Math.max(0, cB - cT)); g.clip();
    // II. the stars come in as the line becomes small; the field itself recedes into place
    const fa = ramp(k, 0.06, 0.52), f = 1 + 1.4 * (1 - fa);
    if (this.field && fa > 0) {
      g.save(); g.globalAlpha = fa; const [, by, , bh] = this.box(), cx = W / 2, cy = by + bh / 2;
      g.translate(cx, cy); g.scale(f, f); g.translate(-cx, -cy); g.drawImage(this.field, 0, 0, W, H); g.restore();
      // while the field is still larger than the space between the bar and the copy it runs into the clip's edges:
      // there it fades into the night over 36 px instead of stopping on a straight line (design gate of d00e45a: 390
      // stop-027, the cloud cut flat at the top and the bottom). The thread and the points, drawn after, stay sharp
      // (only while it is scaled up: settled, it fits, and its top points sit close under the bar)
      const fe = 36, fa2 = Math.min(1, Math.max(0, (f - 1) / 0.25));
      if (fa2 > 0) for (const [y0, y1] of [[cT, cT + fe], [cB, cB - fe]]) { const gr = g.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0, rgb(night, fa2)); gr.addColorStop(1, rgb(night, 0)); g.fillStyle = gr; g.fillRect(0, Math.min(y0, y1), W, fe); }
    }
    // III. the thread: from far off the line is one hairline of light, a bead at each piece (no engraving drawn
    // here, so nothing overprints the stage's own punched roll while it shrinks)
    const e2 = ramp(k, 0.42, 0.72), threadA = ramp(k, 0.16, 0.3) * (1 - ramp(k, 0.44, 0.6));
    if (threadA > 0) {
      g.save(); g.globalAlpha = threadA; g.strokeStyle = 'rgba(255,240,210,.75)'; g.lineWidth = 1.2;
      const yl = Y(bandC); g.beginPath(); g.moveTo(Math.max(-10, X(x0)), yl); g.lineTo(Math.min(W + 10, X(x1)), yl); g.stroke();
      for (const rec of L.pieces) { const cx = X((rec.x0 + rec.x1) / 2); if (cx < -10 || cx > W + 10) continue; g.fillStyle = rec.meta.kind === 'generated' ? rgb(VERMILION) : 'rgba(255,244,222,.95)'; g.beginPath(); g.arc(cx, yl, 2, 0, 6.283); g.fill(); }
      g.restore();
    }
    // IV. the constellation: each piece leaves the thread for its own point; the line is drawn through them in date order
    const nodes = [];
    if (k > 0.42 && this.pts) {
      const solace = this.meta && this.meta.solace;
      const n = L.pieces.length;
      for (const [i, rec] of L.pieces.entries()) {
        const ai = rec.meta.atlas != null ? rec.meta.atlas : rec.meta.id === 'showcase/joplin-solace' ? solace : null;
        const from = [X((rec.x0 + rec.x1) / 2), Y(bandC)];
        // the model's piece is not in the corpus, so it has no place on the map: it waits beyond the field's edge
        const [bx, by, bw, bh] = this.box();
        const mp = rec.meta.kind === 'generated' && this.modelPts ? this.modelPts[this.sampleK ?? 0] : null;
        const to = ai != null && ai >= 0 ? this.starXY(ai, f) : mp && mp.placed ? this.mXY(mp) : [Math.min(W - 28, bx + bw + 6), by + bh * 0.52];
        const t = ease(e2 * 1.5 - (i / n) * 0.5);
        nodes.push({ x: from[0] + (to[0] - from[0]) * t, y: from[1] + (to[1] - from[1]) * t, gen: rec.meta.kind === 'generated', year: rec.meta.year, t });
      }
      g.save();
      // the walk through the map in date order: gentle curves, older steps faint and newer ones brighter, so its
      // direction reads (the map is a map of what the notes do, not of time: 1591 can sit right of 1909)
      const real = nodes.filter((p) => !p.gen);
      for (let i = 1; i < real.length; i++) {
        const a0 = real[i - 1], a1 = real[i], mx = (a0.x + a1.x) / 2, my = (a0.y + a1.y) / 2, dx = a1.x - a0.x, dy2 = a1.y - a0.y;
        const t = i / (real.length - 1); g.lineWidth = 0.7 + 0.9 * t; g.strokeStyle = rgb([0.98, 0.9, 0.7], (0.14 + 0.5 * t) * e2);
        g.beginPath(); g.moveTo(a0.x, a0.y); g.quadraticCurveTo(mx - dy2 * 0.09, my + dx * 0.09, a1.x, a1.y); g.stroke();
      }
      g.lineWidth = 1;
      const lastReal = nodes.filter((p) => !p.gen).at(-1), gen = nodes.find((p) => p.gen);
      if (gen && lastReal) { g.setLineDash([2, 4]); g.strokeStyle = rgb(VERMILION, 0.6 * e2); g.beginPath(); g.moveTo(lastReal.x, lastReal.y); g.lineTo(gen.x, gen.y); g.stroke(); g.setLineDash([]); }
      for (const p of nodes) {
        const c = p.gen ? VERMILION : [1, 0.95, 0.82];
        const glow = g.createRadialGradient(p.x, p.y, 0, p.x, p.y, 9); glow.addColorStop(0, rgb(c, 0.55 * e2)); glow.addColorStop(1, rgb(c, 0));
        g.fillStyle = glow; g.fillRect(p.x - 9, p.y - 9, 18, 18);
        g.fillStyle = rgb(c, Math.max(e2, 0.4)); g.beginPath(); g.arc(p.x, p.y, p.gen ? 3.2 : 2.3, 0, Math.PI * 2); g.fill();
      }
      // the model's ten samples, at the places their notes earn them on the map
      if (this.modelPts) for (const [k, m] of this.modelPts.entries()) { if (!m.placed) continue; const [x, y] = this.mXY(m); g.fillStyle = rgb(VERMILION, 0.85 * e2); g.beginPath(); g.arc(x, y, k === (this.sampleK ?? 0) ? 3.4 : 2.4, 0, 6.283); g.fill(); }
      for (const h of [this.hover, this.playing]) if (h) { g.strokeStyle = h === this.playing ? 'rgba(255,236,190,.95)' : 'rgba(255,244,222,.8)'; g.lineWidth = 1.2; g.beginPath(); g.arc(h.x, h.y, h === this.playing ? 7 + 2 * Math.sin(performance.now() / 160) : 6, 0, 6.283); g.stroke(); }
      // where the walk began and where it stopped
      const firstN = nodes[0], endN = lastReal;
      if (e2 > 0.6 && firstN && endN) {
        g.globalAlpha = ramp(e2, 0.6, 1); g.font = '12px "Plex Mono", ui-monospace, monospace'; g.fillStyle = 'rgba(255,244,222,.85)';
        // each label on a small patch of night, so no point of the map sits on its figures
        const tag = (t, x, y, col, right) => { g.textAlign = right ? 'right' : 'left'; const w = g.measureText(t).width, bx = right ? x - w - 4 : x - 4; g.fillStyle = rgb(night, 0.92); g.fillRect(bx, y - 11, w + 8, 15); g.fillStyle = col; g.fillText(t, x, y); g.textAlign = 'left'; };
        tag(String(firstN.year), firstN.x + 8, firstN.y - 7, 'rgba(255,244,222,.9)'); tag(String(endN.year), endN.x + 8, endN.y - 7, 'rgba(255,244,222,.9)');
        if (gen) tag(say('sky.model_tag'), gen.x - 8, gen.y - 9, rgb(VERMILION, 0.95), true);
        g.globalAlpha = 1;
      }
      g.restore();
    }
    g.restore();
    // the clip's edges fade into the ground over 40 px, so the cloud never ends in a ruled line under the bar
    // (design QA: "cut flat by a hard edge under the header")
    for (const [y0, y1] of [[cT, cT + 40], [cB, cB - 40]]) { const gr = g.createLinearGradient(0, y0, 0, y1); gr.addColorStop(0, rgb(night, 1)); gr.addColorStop(1, rgb(night, 0)); g.fillStyle = gr; g.fillRect(0, Math.min(y0, y1), W, 40); }
    return { s, A, OY, X, Y, nodes, e1, e2, fa };
  }
}

// The 2D tier: the line on a plain canvas, for devices with no hardware GPU (a software rasteriser) or no WebGL 2.
// The same engravings and the same worlds, drawn with canvas operations instead of shaders: period paper from the
// design lane's scans tinted per era, copper plates, the neoclassical rule, litho tint stones, world II's blind
// embossing ahead of the light, warm halos on sounding notes, the 1909 cover with its title and torn window, the punched
// roll with its tracker bar and chads, the red double bar, the night after it with its stars and title block. Pieces
// crossfade as on the WebGL tier. The drawing is paced so it never starves input: a frame that took long makes the
// next one wait (owner, 2026-11-24: the fallback must still be beautiful).
import { rasterize } from './raster.js';
import { ERAS, AFTER, FILL_K, PHONE_W } from './eras.js';
import { platePad, plateTop } from './gl/frame.js';

const rgb = (c, a = 1) => `rgba(${c.slice(0, 3).map((v) => Math.round(Math.max(0, Math.min(1, v)) * 255)).join(',')},${a})`;
const NIGHT = [27 / 255, 34 / 255, 49 / 255];

// filled heads at phone width (owner, 2026-11-27, "the filled rims darker is better I think"): world II's ring layers again
// at FILL_K outside the open heads' discs, drawn below PHONE_W only, as the WebGL tier's uFillK (it darkens stems, beams
// and staff lines in world II too)
const RING = 'rgba(34,24,15,.5)';   // open heads' darker rim in world II's cut (2D tier; see addPiece): over the .75 shade it lands the rim near the WebGL tier's (about 64 of 255 on the paper)
export class View2D {
  constructor(canvas, line, eraCanvas) {
    this.eraData = eraCanvas.eraData || eraCanvas; this.c = canvas; this.g = canvas.getContext('2d', { alpha: false }); this.line = line; this.eraW = 512;
    this.tiles = []; this.dpr = Math.min(1.5, devicePixelRatio || 1); this.mats = null; this.coverArt = null; this.nightArt = null;
    this.lastDraw = 0; this.drawMs = 0;
    // fine grain, and the night's stars, drawn once
    const p = document.createElement('canvas'); p.width = p.height = 192; const pg = p.getContext('2d'); const id = pg.createImageData(192, 192);
    for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 12; }
    pg.putImageData(id, 0, 0); this.grain = this.g.createPattern(p, 'repeat');
    const st = document.createElement('canvas'); st.width = st.height = 520; const sg = st.getContext('2d');
    for (let i = 0; i < 260; i++) { const h = Math.random(); sg.fillStyle = `rgba(236,227,213,${(0.22 + 0.6 * h * h).toFixed(2)})`; sg.beginPath(); sg.arc(Math.random() * 520, Math.random() * 520, 0.5 + 1.3 * Math.random() ** 3, 0, 6.283); sg.fill(); }
    this.stars = this.g.createPattern(st, 'repeat');
    // the cover's print screen: a fine dot grid
    const dt = document.createElement('canvas'); dt.width = dt.height = 6; const dg = dt.getContext('2d'); dg.fillStyle = 'rgba(0,0,0,.16)'; dg.beginPath(); dg.arc(3, 3, 1.1, 0, 6.283); dg.fill();
    this.dots = this.g.createPattern(dt, 'repeat');
  }
  eraAt(row, x) { const u = Math.max(0, Math.min(this.eraW - 1, Math.round((x / Math.max(1, this.line.total)) * (this.eraW - 1)))); const o = (row * this.eraW + u) * 4, E = this.eraData; return [E[o] / 255, E[o + 1] / 255, E[o + 2] / 255, E[o + 3] / 255]; }

  // real paper: each world's scan (its luminance detail) tinted by the world's own paper colour, as a pattern
  async loadMaterials(base) {
    const load = (f) => new Promise((res) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = base + f; });
    const names = { 1: 'laid.jpg', 2: 'plate.jpg', 3: 'wove.jpg', 4: 'plate.jpg', 5: 'cover.jpg', 6: 'cover.jpg' };
    const ims = {}; for (const f of new Set(Object.values(names))) ims[f] = await load(f);
    const mats = {};
    for (const [e, f] of Object.entries(names)) {
      const im = ims[f]; if (!im) continue;
      const n = 512, c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d');
      g.drawImage(im, 0, 0, n, n);
      const d = g.getImageData(0, 0, n, n), P = (ERAS[e] || ERAS[3]).paper;
      for (let i = 0; i < d.data.length; i += 4) { const r = 0.5 + d.data[i] / 255, k = 0.82 + 0.18 * r + (d.data[i + 2] / 255 - 0.5) * 0.05; d.data[i] = P[0] * 255 * k; d.data[i + 1] = P[1] * 255 * k; d.data[i + 2] = P[2] * 255 * k; d.data[i + 3] = 255; }
      g.putImageData(d, 0, 0); mats[e] = this.g.createPattern(c, 'repeat');
    }
    this.mats = mats;
  }
  setCoverArt(title) { if (title) this.coverArt = title; }
  setNightArt(title) { this.nightArt = title; }

  async addPiece(rec, yOff) {
    rec.yOff = yOff;
    const tiles = await rasterize(rec, this.dpr, 4096);
    rec.rtiles = tiles;
    const ink = (ERAS[rec.meta.era] || ERAS[3]).ink, gen = rec.meta.kind === 'generated';
    const tint = (src, col) => { const c = document.createElement('canvas'); c.width = src.width; c.height = src.height; const g = c.getContext('2d'); g.drawImage(src, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); return c; };
    for (const t of tiles) {
      const o = { ...t, y: yOff, rec, inked: tint(t.canvas, rgb(gen ? AFTER : ink)) };
      // world II's uninked cut: the same glyphs raised in the paper, a lit rim up-left and a shadowed rim down-right, inside
      // the face as well as under it (owner, 2026-11-26, "Paper, darker edges": the WebGL tier's darker rim; design gate of
      // 6c0e1f0, HD4: bde22ec's shadow, outside only, left the heads at 1.3-1.5:1)
      if (rec.meta.era === 2) {
        o.lit = tint(t.canvas, 'rgba(255,253,246,.95)'); o.shade = tint(t.canvas, 'rgba(48,35,23,.75)'); o.face = tint(t.canvas, rgb((ERAS[2]).paper.map((v) => v * 0.93)));
        const d = Math.max(1, Math.round(1.2 * this.dpr)), c = tint(t.canvas, 'rgba(48,35,23,.75)'), g = c.getContext('2d');   // the inner rim: the face less its copy moved up-left
        g.globalCompositeOperation = 'destination-out'; g.drawImage(t.canvas, -d, -d); o.inner = c;
        // open heads (owner, 2026-11-26, "open notes darker"): the shade and the inner rim again, darker, inside each open
        // head's disc only (the WebGL tier's ring: .72 of the glow quad, full to .6), so every other head is unchanged
        const r = this.dpr, open = (rec.notes || []).filter((n) => n.open && (n.x - t.x) * r > -60 * r && (n.x - t.x) * r < t.canvas.width + 60 * r);
        const fm = document.createElement('canvas'); fm.width = t.canvas.width; fm.height = t.canvas.height; const fg = fm.getContext('2d');
        fg.fillStyle = `rgba(0,0,0,${FILL_K})`; fg.fillRect(0, 0, fm.width, fm.height);
        if (open.length) {
          const m = document.createElement('canvas'); m.width = t.canvas.width; m.height = t.canvas.height; const mg = m.getContext('2d');
          for (const n of open) {
            mg.save(); mg.translate((n.x - t.x) * r, n.y * r); mg.scale(0.72 * Math.max(8, n.w * 1.15) * r, 0.72 * Math.max(6, n.h * 1.15) * r);
            const gr = mg.createRadialGradient(0, 0, 0, 0, 0, 1); gr.addColorStop(0.6 / 0.72, '#000'); gr.addColorStop(1, 'rgba(0,0,0,0)');
            mg.fillStyle = gr; mg.beginPath(); mg.arc(0, 0, 1, 0, Math.PI * 2); mg.fill(); mg.restore();
          }
          const inMask = (cv) => { const g2 = cv.getContext('2d'); g2.globalCompositeOperation = 'destination-in'; g2.drawImage(m, 0, 0); return cv; };
          fg.globalCompositeOperation = 'destination-out'; fg.drawImage(m, 0, 0);   // the fill stops where the open heads' own ring is
          o.ringShade = inMask(tint(t.canvas, RING));
          const ri = tint(t.canvas, RING), gi = ri.getContext('2d'); gi.globalCompositeOperation = 'destination-out'; gi.drawImage(t.canvas, -d, -d); o.ringInner = inMask(ri);
        }
        const inFill = (cv) => { const g2 = cv.getContext('2d'); g2.globalCompositeOperation = 'destination-in'; g2.drawImage(fm, 0, 0); return cv; };
        o.fillShade = inFill(tint(t.canvas, RING));
        const fi = tint(t.canvas, RING), gf = fi.getContext('2d'); gf.globalCompositeOperation = 'destination-out'; gf.drawImage(t.canvas, -d, -d); o.fillInner = inFill(fi);
      }
      this.tiles.push(o);
    }
    this.rebuildSlots();
  }
  removePiece(rec) { this.tiles = this.tiles.filter((t) => t.rec !== rec); rec.rtiles = null; }
  rebuildGlows() {}
  // the roll: every note of the ragtime world and after at its pitch row, as on the WebGL tier
  rebuildSlots() {
    for (const p of this.line.pieces) {
      if (p.yOff == null || p.meta.era < 5 || !p.notes.length) continue;
      const top = p.yOff + p.staffTop - 6, bot = p.yOff + p.staffBot + 6, span = Math.max(1, p.hi - p.lo);
      const h = Math.max(6, Math.min(11, ((bot - top) / (span + 1)) * 1.1)); p.rows = span + 1;
      for (const n of p.notes) { n.rowY = bot - ((n.midi - p.lo) / span) * (bot - top); n.rowH = h; }
    }
  }
  resize(w, h) { this.w = w; this.h = h; this.c.width = Math.round(w * this.dpr); this.c.height = Math.round(h * this.dpr); }

  frame({ weights, camX, dy = 0, playX, light, band, cover, barX, tracker = 0, chads = [] }) {
    // pacing: a software rasteriser must leave time for input, so a slow frame makes the next one wait
    const t0 = performance.now();
    if (t0 - this.lastDraw < Math.min(64, this.drawMs * 1.6)) return;
    this.lastDraw = t0;
    const g = this.g, d = this.dpr, W = this.w, H = this.h, L = this.line;
    g.setTransform(d, 0, 0, d, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    const bT = (band ? band[0] : H * 0.3) + dy, bB = (band ? band[1] : H * 0.7) + dy, sx = playX - camX;
    // paper: the era's colour along the screen, then its scan
    const grad = g.createLinearGradient(0, 0, W, 0);
    for (let i = 0; i <= 8; i++) { const c = this.eraAt(0, camX + (W * i) / 8); grad.addColorStop(i / 8, rgb(c)); }
    g.fillStyle = grad; g.fillRect(0, 0, W, H);
    const eraMid = L.at(camX + W / 2).meta.era;
    if (this.mats && this.mats[eraMid]) { g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = 0.9; g.translate(-(camX % 512), 0); g.fillStyle = this.mats[eraMid]; g.fillRect(0, 0, W + 512, H); g.restore(); }
    g.fillStyle = this.grain; g.fillRect(0, 0, W, H);
    // plates, rules and tint stones of worlds II to IV
    let lightY = null;   // the frame's outer edges round the plate under the playhead: the light stops there
    for (const p of L.pieces) {
      const e = p.meta.era, a = weights ? weights[p.i] ?? 1 : 1;
      if (e < 2 || e > 4 || p.yOff == null || a < 0.01 || p.x1 < camX || p.x0 > camX + W) continue;
      const mx = 14 * p.k, pad = platePad(e);   // the same frame as the GL tier (gl/frame.js), so captions clear it here too
      const x0 = p.x0 + mx - pad - camX, x1 = p.x1 - mx + pad - camX, y0 = plateTop(e, p.yOff + p.staffTop) + dy, y1 = p.yOff + p.staffBot + pad + 6 + dy;
      if (playX >= p.x0 && playX <= p.x1 && a > 0.5) { const o = e === 2 ? 2 : e === 3 ? 18 : 16; lightY = [y0 - o, y1 + o]; }
      g.save(); g.globalAlpha = a;
      if (e === 2) { g.fillStyle = rgb(ERAS[2].paper2, 0.22); g.fillRect(x0, y0, x1 - x0, y1 - y0); g.strokeStyle = 'rgba(60,44,28,.32)'; g.lineWidth = 1.6; g.strokeRect(x0 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4); g.strokeStyle = 'rgba(255,252,242,.5)'; g.lineWidth = 1; g.strokeRect(x0 + 1, y0 + 1, x1 - x0 - 2, y1 - y0 - 2); }
      else if (e === 3) { g.strokeStyle = rgb(ERAS[3].ink, 0.55); g.lineWidth = 0.8; g.strokeRect(x0 - 18, y0 - 18, x1 - x0 + 36, y1 - y0 + 36); }
      else { g.fillStyle = rgb(ERAS[4].paper2, 0.55); g.fillRect(x0 - 30, y0 - 30, x1 - x0 + 60, y1 - y0 + 60); g.strokeStyle = 'rgba(49,89,122,.7)'; g.lineWidth = 2.2; g.strokeRect(x0 - 16, y0 - 16, x1 - x0 + 32, y1 - y0 + 32); }
      g.restore();
    }
    // the roll (worlds V and VI) behind the playhead: roll paper, its holes lit near the tracker bar
    for (const p of L.pieces) {
      if (p.meta.era < 5 || p.yOff == null || p.x1 < camX || p.x0 > camX + W) continue;
      const a = Math.max(0, Math.min(sx, p.x1 - camX) - Math.max(0, p.x0 - camX)); if (a <= 0) continue;
      // the roll paper ends at the tracker bar: its width from the clamped left edge (from a + 48 it ran 48 px past the bar
      // once the piece's start came within 48 px of the screen's edge: the seam right of the brass rule, design gate of d00e45a)
      { const xl = Math.max(0, p.x0 - camX - 48), xr = Math.min(sx, p.x1 - camX); g.fillStyle = rgb(this.eraAt(3, playX)); g.fillRect(xl, bT - 22, Math.max(0, xr - xl), bB - bT + 44); }
      for (const n of p.notes) { if (n.rowY == null || n.x > playX) continue; const x = n.x - camX, w = Math.max(3, Math.min(n.x2 ?? n.x + 6, playX) - n.x); if (x + w < 0) continue;
        const near = Math.exp(-(playX - n.x) / 260); g.fillStyle = `rgba(${Math.round(60 + 190 * near)},${Math.round(46 + 170 * near)},${Math.round(30 + 120 * near)},.95)`;
        g.beginPath(); g.roundRect(x, n.rowY + dy - n.rowH * 0.42, w, n.rowH * 0.84, Math.min(3, n.rowH * 0.4)); g.fill(); }
    }
    // the light at the playhead
    const beam = g.createLinearGradient(sx - 70, 0, sx + 70, 0);
    beam.addColorStop(0, 'rgba(255,250,235,0)'); beam.addColorStop(0.5, `rgba(255,250,235,${0.32 + light * 0.3})`); beam.addColorStop(1, 'rgba(255,250,235,0)');
    g.fillStyle = beam; g.fillRect(sx - 70, bT - 30, 140, bB - bT + 60);
    // the engravings, each piece at its weight; world II inked behind the light and embossed ahead of it
    for (const t of this.tiles) {
      const p = t.rec, a = weights ? weights[p.i] ?? 1 : 1;
      if (a < 0.01 || t.x + t.w < camX || t.x > camX + W) continue;
      const x = t.x - camX, y = t.y + dy;
      g.globalAlpha = a;
      const leftFade = (img) => g.drawImage(img, x, y, t.w, t.h);
      if (t.lit) {
        const cut = Math.max(x, Math.min(x + t.w, sx + 58));
        g.save(); g.beginPath(); g.rect(x, y - 4, cut - x, t.h + 8); g.clip(); leftFade(t.inked); g.restore();
        g.save(); g.beginPath(); g.rect(cut, y - 4, x + t.w - cut, t.h + 8); g.clip();
        g.drawImage(t.shade, x + 0.8, y + 0.8, t.w, t.h); if (t.ringShade) g.drawImage(t.ringShade, x + 0.8, y + 0.8, t.w, t.h); if (t.fillShade && this.w < PHONE_W) g.drawImage(t.fillShade, x + 0.8, y + 0.8, t.w, t.h); g.drawImage(t.lit, x - 0.7, y - 0.7, t.w, t.h); g.drawImage(t.face, x, y, t.w, t.h); g.drawImage(t.inner, x, y, t.w, t.h); if (t.ringInner) g.drawImage(t.ringInner, x, y, t.w, t.h); if (t.fillInner && this.w < PHONE_W) g.drawImage(t.fillInner, x, y, t.w, t.h); g.restore();
      } else if (p.meta.era >= 5 && p.meta.kind !== 'generated') {
        // the roll world: what has passed the tracker bar was punched, so the engraving shows only ahead of it
        const cut = Math.max(x, Math.min(x + t.w, sx)); g.save(); g.beginPath(); g.rect(cut, y - 4, x + t.w - cut, t.h + 8); g.clip(); leftFade(t.inked); g.restore();
      } else leftFade(t.inked);
    }
    g.globalAlpha = 1;
    // sounding notes: a warm halo behind the head
    g.save(); g.globalCompositeOperation = 'multiply';
    for (const p of L.pieces) {
      if (p.yOff == null || p.x1 < camX || p.x0 > camX + W) continue;
      for (const n of p.notes) if (n.glow > 0.02) { const cx = n.x - camX, cy = p.yOff + n.y + dy, r = Math.max(n.w, n.h) * (1.2 + n.glow); const gr = g.createRadialGradient(cx, cy, 0, cx, cy, r); gr.addColorStop(0, `rgba(255,214,150,${0.55 * n.glow})`); gr.addColorStop(1, 'rgba(255,214,150,0)'); g.fillStyle = gr; g.fillRect(cx - r, cy - r, 2 * r, 2 * r); }
    }
    g.restore();
    // world V: the green cover, torn open where the strip passes, its title knocked out
    if (cover && cover.rise > 0.01 && cover.left != null) {
      const le = cover.left - camX, cut = barX != null ? barX - camX - 8 : W, lift = (1 - cover.rise) * 48;
      if (cut > le && cut > 0) {
        g.save(); g.globalAlpha = Math.min(1, cover.rise * 1.4); g.beginPath();
        g.rect(Math.max(0, le), 0, Math.min(W, cut) - Math.max(0, le), bT - 26 + lift); g.rect(Math.max(0, le), bB + 26 + lift, Math.min(W, cut) - Math.max(0, le), H);
        // across the ribbon the green runs on 26 px into the bar's column, as the GL tier (the timeline's ground has no cream seam)
        if (barX != null) g.rect(Math.max(0, le), H - 84, Math.min(W, cut + 26) - Math.max(0, le), 84);
        g.clip(); g.fillStyle = rgb(ERAS[5].accent); g.fillRect(0, 0, W, H); g.fillStyle = this.dots; g.fillRect(0, 0, W, H);
        if (this.coverArt && cover.titleA > 0.01) { g.globalAlpha = cover.titleA; g.globalCompositeOperation = 'screen'; g.drawImage(this.coverArt, 0, lift, W, H); }
        g.restore();
        g.fillStyle = 'rgba(244,238,226,.9)'; g.fillRect(Math.max(0, le), bT - 28 + lift, Math.max(0, Math.min(W, cut) - Math.max(0, le)), 2); g.fillRect(Math.max(0, le), bB + 26 + lift, Math.max(0, Math.min(W, cut) - Math.max(0, le)), 2);
      }
    }
    // the tracker bar
    if (tracker > 0.05) { g.globalAlpha = tracker; const br = g.createLinearGradient(sx - 6, 0, sx + 6, 0); br.addColorStop(0, '#6d5326'); br.addColorStop(0.5, '#e7c77d'); br.addColorStop(1, '#5b4320'); g.fillStyle = br; g.fillRect(sx - 6, bT - 30, 12, bB - bT + 60); g.globalAlpha = 1; }
    // the light line stops at the plate's frame (design gate of d00e45a: it ran about 8 px past world II's frame)
    else { const lt = lightY ? Math.max(bT - 20, lightY[0]) : bT - 20, lb = lightY ? Math.min(bB + 20, lightY[1]) : bB + 20; g.fillStyle = 'rgba(255,253,245,0.95)'; g.fillRect(sx - 1, lt, 2, Math.max(0, lb - lt)); }
    for (const c of chads) { g.save(); g.translate(c.x - camX, c.y + dy); g.rotate(c.r); g.fillStyle = 'rgba(236,224,196,.95)'; g.fillRect(-c.s * 0.35, -c.s * 0.2, c.s * 0.7, c.s * 0.4); g.restore(); }
    // world VI: the night after the double bar, its stars and its title block
    if ((barX != null && barX - camX < W) || (barX == null && cover && cover.night > 0.5)) {
      const bx = barX == null ? 0 : Math.max(0, barX - camX + 15);
      g.save(); g.beginPath(); g.rect(bx, 0, W - bx, bT - 26); g.rect(bx, bB + 26, W - bx, H);
      if (barX != null) { const bxR = Math.max(0, bx - 26); g.rect(bxR, H - 84, W - bxR, 84); }   // and the night 26 px back into it, as the GL tier
      g.clip();
      g.fillStyle = rgb(NIGHT); g.fillRect(0, 0, W, H); g.fillStyle = this.stars; g.fillRect(0, 90, W, H - 200);
      // no stars on the title block or the sound control, as the GL tier (design gate of d00e45a: a dot on the L of 'QUALITY')
      g.fillStyle = rgb(NIGHT); for (const q of [cover && cover.tbox, cover && cover.sbox]) if (q) g.fillRect(q[0], q[1], q[2] - q[0], q[3] - q[1]);
      if (this.nightArt && cover && cover.nightTitle > 0.01) { g.globalAlpha = cover.nightTitle; g.globalCompositeOperation = 'screen'; g.drawImage(this.nightArt, (cover.nightOff || 0), 0, W, H); }
      g.restore();
      if (barX != null) { const rx = barX - camX; if (this._barTopW !== W) { this._barTopW = W; const b = document.querySelector('.bar'); this._barTop = (b ? b.offsetHeight : 72) + 6; } const t = this._barTop; g.fillStyle = rgb(AFTER); g.fillRect(rx - 1, t, 2, H - 66 - t); g.fillRect(rx + 6, t, 7, H - 66 - t); }   // below the top bar, as the GL tier
    }
    this.drawMs = performance.now() - t0;
  }
}

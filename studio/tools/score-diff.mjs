// score-diff.mjs: a regression pixel-diff of a guide's engraved score (the .sm-lg-scorebox), the same page with two
// builds of the studio modules (director 2026-11-25, after 8128b56 drew every sounding note's stem as a 22 px slab):
// light theme, at 1440 and 390, as loaded and with notes lit by seeks to guide notes 2 and 4. Each changed pixel (any
// channel more than 40 apart) is counted where it lies: on a lit note in either capture (its head, stem and parts, 3 px
// around: the lit colour may change), on a stem (2 px either side: CZ4 drew stems 1.6 px), or elsewhere, which
// fails; each box takes in its drawn stroke. A diff image per state shows the changed pixels in red (lit: blue,
// stem: amber). The two captures are aligned first (design 2026-11-25: the box landing 1-2 px lower read as thousands
// of changed pixels): the whole-pixel shift, up to 3 device px across and 6 down or up, that leaves the fewest changed
// pixels; it is reported as the new capture's offset from the baseline (CSS px, + = right, down). A state with no
// score box in the baseline is n/a (counted apart, never a pass); a score box the baseline has and the new build lost
// FAILS.
// usage: node score-diff.mjs <chrome> <baseline page url> <page url> <out dir> [max pixels elsewhere, default 40]
import { chromium } from 'playwright-core';
import fs from 'node:fs';
const [exe, oldUrl, newUrl, out, maxArg] = process.argv.slice(2);
const MAX = maxArg != null ? +maxArg : 40;
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ executablePath: exe });
const VPS = [[1440, { width: 1440, height: 900 }], [390, { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true }]];
const STATES = [['loaded', null], ['guide-note-2', 1], ['guide-note-4', 3]];
const shoot = async (ctx, url, at) => {
  const p = await ctx.newPage(); await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(3500);
  const box = await p.$('.sm-lg-scorebox'); if (!box) { await p.close(); return null; }
  if (at != null) {
    const li = await p.evaluateHandle(k => { const g = document.querySelector('.sm-lg-scorebox').closest('.sm-lg'); return g ? g.querySelectorAll('button.sm-lg-li')[k] || null : null; }, at).then(h => h.asElement());
    if (!li) { await p.close(); return null; }
    await li.scrollIntoViewIfNeeded(); await li.click(); await p.waitForTimeout(900);
  }
  await box.scrollIntoViewIfNeeded(); await p.waitForTimeout(400);
  const png = await box.screenshot();
  const masks = await p.evaluate(() => {  // boxes relative to the score box, in CSS px
    const bx = document.querySelector('.sm-lg-scorebox'), r = bx.getBoundingClientRect(), rel = q => [q.left - r.left, q.top - r.top, q.right - r.left, q.bottom - r.top];
    // an element's box with its drawn stroke (getBoundingClientRect leaves the stroke out: a 22 px non-scaling stem
    // stroke has a 0 px wide box)
    const sw = e => { const cs = getComputedStyle(e); if (!cs || cs.stroke === 'none') return 0; const w = parseFloat(cs.strokeWidth) || 0, m = e.getScreenCTM && e.getScreenCTM(); return cs.vectorEffect === 'non-scaling-stroke' || !m ? w : w * Math.hypot(m.a, m.b); };
    const boxOf = e => { const q = e.getBoundingClientRect(), s = sw(e) / 2; return { left: q.left - s, top: q.top - s, right: q.right + s, bottom: q.bottom + s, width: q.width, height: q.height }; };
    const lit = [...bx.querySelectorAll('g.note.on, g.chord.on')].flatMap(g => [g, ...g.querySelectorAll('*')]).map(boxOf).filter(q => q.width || q.height).map(rel);
    const stems = [...bx.querySelectorAll('g.stem path')].map(boxOf).filter(q => q.height).map(rel);
    return { lit, stems, n_lit: bx.querySelectorAll('g.note.on').length, scroll: bx.scrollTop };
  });
  await p.close();
  return { png, masks };
};
const report = [];
for (const [w, vp] of VPS) {
  const { width, height, ...rest } = vp;
  const ctx = await b.newContext({ viewport: { width, height }, ...rest, colorScheme: 'light' });
  for (const [name, at] of STATES) {
    const A = await shoot(ctx, oldUrl, at), B = await shoot(ctx, newUrl, at);
    if (!A && !B) { report.push({ w, state: name, na: 'no score box (or guide note) in either build' }); continue; }
    if (!A) { report.push({ w, state: name, na: 'no score box (or guide note) in the baseline' }); continue; }
    if (!B) { report.push({ w, state: name, lost: 'the baseline has a score box (and guide note) here; the new build has none' }); continue; }
    const p = await ctx.newPage();
    const r = await p.evaluate(async ([a64, b64, masks, masksA, dpr]) => {
      const load = async s => { const i = new Image(); i.src = 'data:image/png;base64,' + s; await i.decode(); const c = new OffscreenCanvas(i.width, i.height), g = c.getContext('2d'); g.drawImage(i, 0, 0); return { w: i.width, h: i.height, d: g.getImageData(0, 0, i.width, i.height).data }; };
      const A = await load(a64), B = await load(b64);
      if (Math.abs(A.w - B.w) > 6 || Math.abs(A.h - B.h) > 12) return { size: [A.w, A.h, B.w, B.h] };
      const px = (I, x, y) => (y * I.w + x) * 4, diff = (x, y, dx, dy) => { const xa = x + dx, ya = y + dy; if (xa < 0 || ya < 0 || xa >= A.w || ya >= A.h) return -1; const i = px(A, xa, ya), j = px(B, x, y); return Math.max(Math.abs(A.d[i] - B.d[j]), Math.abs(A.d[i + 1] - B.d[j + 1]), Math.abs(A.d[i + 2] - B.d[j + 2])); };
      // the shift of A against B that leaves the fewest changed pixels (every 2nd pixel sampled)
      let best = [0, 0], bestN = Infinity;
      for (let dy = -6; dy <= 6; dy++) for (let dx = -3; dx <= 3; dx++) {
        let n = 0; for (let y = 0; y < B.h; y += 2) for (let x = 0; x < B.w; x += 2) if (diff(x, y, dx, dy) > 40) n++;
        if (n < bestN || (n === bestN && Math.abs(dx) + Math.abs(dy) < Math.abs(best[0]) + Math.abs(best[1]))) { bestN = n; best = [dx, dy]; }
      }
      const [sx, sy] = best;
      // the baseline's lit notes and stems count too (its lit stem may be what changed), moved into the new capture's frame
      const mv = l => l.map(([l0, t0, r0, b0]) => [l0 - sx / dpr, t0 - sy / dpr, r0 - sx / dpr, b0 - sy / dpr]);
      masks = { lit: [...masks.lit, ...mv(masksA.lit)], stems: [...masks.stems, ...mv(masksA.stems)] };
      const inside = (list, x, y, pad) => list.some(([l, t, rr, bb]) => x >= (l - pad) * dpr && x <= (rr + pad) * dpr && y >= (t - pad) * dpr && y <= (bb + pad) * dpr);
      const c = new OffscreenCanvas(B.w, B.h), g = c.getContext('2d'), o = g.createImageData(B.w, B.h);
      let lit = 0, stem = 0, other = 0; const where = [];
      for (let y = 0; y < B.h; y++) for (let x = 0; x < B.w; x++) {
        const i = px(B, x, y), d = diff(x, y, sx, sy);
        o.data[i] = o.data[i + 1] = o.data[i + 2] = 255 - Math.round((255 - B.d[i + 1]) * 0.25); o.data[i + 3] = 255;
        if (d <= 40) continue;  // d -1: off the shifted baseline's edge, not compared
        let col;
        if (inside(masks.lit, x, y, 3)) { lit++; col = [40, 90, 230]; } else if (inside(masks.stems, x, y, 2)) { stem++; col = [230, 150, 20]; } else { other++; col = [230, 30, 30]; if (where.length < 6) where.push([Math.round(x / dpr), Math.round(y / dpr)]); }
        o.data[i] = col[0]; o.data[i + 1] = col[1]; o.data[i + 2] = col[2];
      }
      g.putImageData(o, 0, 0);
      const blob = await c.convertToBlob({ type: 'image/png' }), buf = new Uint8Array(await blob.arrayBuffer());
      let s = ''; for (let k = 0; k < buf.length; k += 0x8000) s += String.fromCharCode(...buf.subarray(k, k + 0x8000));
      return { lit, stem, other, where, shift: [-sx / dpr, -sy / dpr], png: btoa(s) };
    }, [A.png.toString('base64'), B.png.toString('base64'), B.masks, A.masks, w === 390 ? 2 : 1]);
    await p.close();
    if (r.png) fs.writeFileSync(`${out}/diff-${w}-${name}.png`, Buffer.from(r.png, 'base64'));
    fs.writeFileSync(`${out}/new-${w}-${name}.png`, B.png); fs.writeFileSync(`${out}/old-${w}-${name}.png`, A.png);
    report.push({ w, state: name, lit_notes: B.masks.n_lit, scroll: [A.masks.scroll, B.masks.scroll], ...(r.size ? { size: r.size } : { shift_css_px: r.shift, changed_on_lit: r.lit, changed_on_stems: r.stem, changed_elsewhere: r.other, elsewhere_eg: r.where }) });
  }
  await ctx.close();
}
await b.close();
fs.writeFileSync(`${out}/report.json`, JSON.stringify(report, null, 1));
let fail = 0, na = 0;
for (const x of report) {
  if (x.na) { na++; console.log(`N/A  ${x.w} ${x.state}: ${x.na}`); continue; }
  const ok = !x.lost && !x.size && x.changed_elsewhere <= MAX;
  if (!ok) fail++;
  console.log(`${ok ? 'PASS' : 'FAIL'} ${x.w} ${x.state}: ${x.lost || (x.size ? `sizes differ ${x.size}` : `${x.lit_notes} lit notes; new capture offset ${x.shift_css_px.join(',')} px from the baseline (aligned); changed px: ${x.changed_on_lit} on lit notes, ${x.changed_on_stems} on stems, ${x.changed_elsewhere} elsewhere${x.elsewhere_eg.length ? ' e.g. ' + JSON.stringify(x.elsewhere_eg) : ''}`)}`);
}
const n = report.length - na;
console.log(n ? `${n - fail} of ${n} states pass (max ${MAX} px elsewhere)${na ? `; ${na} n/a` : ''}` : `n/a: nothing to compare (${na} states)`);
process.exit(fail ? 1 : 0);

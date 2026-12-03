// World V's two pixel probes (director, 2026-11-28: the 1280 x 720 defects of the dbb8117 gate). Both read the screen's
// pixels, since what the WebGL layer draws has no DOM to check.
//   sweep: the year plate's lines (year, title, composer, note) through world V's edge, scrolled in 24 px steps across
//     the stops given, not only at rest. Each line's box is cut into 8 columns; the ground of a column is the median
//     pixel there (the text covers well under half of it), and the line's settled CSS ink must reach 4.5:1 on every
//     column's ground (3:1 for the year, large type). Fails PLATE-INK with the scroll y and the line.
//   cover: world V's title block at #at=1899 and #at=1909. The drawn lines' boxes (window.__glText.cover) must not meet (COVER-MEET),
//     the light ink in the band between the bar and the strip must lie inside them (COVER-STRAY: over 3% of it outside),
//     and each line's ink (its 90th-percentile pixel) must reach 3:1 on its ground (10th percentile) (COVER-INK).
//   node tools/vprobe.mjs <url> <chrome> <out prefix> sweep <W>x<H>:<first stop>-<last stop> ...
//   node tools/vprobe.mjs <url> <chrome> <out prefix> cover <W>x<H> ...
import fs from 'node:fs';
import puppeteer from 'puppeteer-core';
const [url, exe, out, mode, ...sizes] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath: exe, headless: true, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader'] });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const dec = await b.newPage();   // decodes screenshots: a blank page draws the PNG into a canvas and returns its pixels
const pixels = async (png, rects) => dec.evaluate(async (src, rects) => {
  const im = new Image(); im.src = 'data:image/png;base64,' + src; await im.decode();
  const c = new OffscreenCanvas(im.width, im.height), g = c.getContext('2d'); g.drawImage(im, 0, 0);
  return rects.map(([x0, y0, x1, y1]) => { x0 = Math.max(0, Math.round(x0)); y0 = Math.max(0, Math.round(y0)); x1 = Math.min(im.width, Math.round(x1)); y1 = Math.min(im.height, Math.round(y1));
    if (x1 - x0 < 1 || y1 - y0 < 1) return [];
    const d = g.getImageData(x0, y0, x1 - x0, y1 - y0).data, o = []; for (let i = 0; i < d.length; i += 4) o.push([d[i], d[i + 1], d[i + 2]]); return o; });
}, png, rects);
const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
const lum = ([r, g, bl]) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(bl);
const ratio = (p, q) => { const a = lum(p), c = lum(q); return (Math.max(a, c) + 0.05) / (Math.min(a, c) + 0.05); };
const byLum = (px) => px.slice().sort((p, q) => lum(p) - lum(q));
let fails = 0; const rows = [];
for (const spec of sizes) {
  const [sz, range] = spec.split(':'); const [W, H] = sz.split('x').map(Number);
  const p = await b.newPage(); await p.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
  if (mode === 'sweep') {
    const [s0, s1] = range.split('-').map(Number);
    await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 }); await wait(4500);
    let worst = null, failsHere = 0, unstable = 0;
    for (let y = Math.round(s0 * H / 2); y <= Math.round(s1 * H / 2); y += 24) {
      await p.evaluate((y) => window.scrollTo(0, y), y); await wait(2000);
      const readLines = () => {
        const now = document.querySelector('.now'); let o = 1; for (let e = now; e && e !== document.documentElement; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return []; o *= +cs.opacity; }
        if (o < 0.5) return [];
        return [...document.querySelectorAll('.now .year, .now .what span')].map((e) => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
          return { t: e.textContent.trim().slice(0, 28), big: e.classList.contains('year'), b: [r.left, r.top, r.right, r.bottom], ink: cs.color.match(/[\d.]+/g).slice(0, 3).map(Number), cls: [...e.classList].filter((c) => c.startsWith('ink-')).join(' ') }; })
          .filter((l) => l.t && l.b[2] - l.b[0] > 4 && l.b[3] > 0 && l.b[1] < innerHeight); };
      const lines = await p.evaluate(readLines);
      if (!lines.length) continue;
      const png = await p.screenshot({ encoding: 'base64' });
      // the same frame only: the drawn edge can lag the page under a software renderer, so a frame whose lines' boxes or
      // ink classes changed while the capture was taken is set aside (counted, not judged)
      if (JSON.stringify(await p.evaluate(readLines)) !== JSON.stringify(lines)) { unstable++; continue; }
      const cols = []; for (const l of lines) { const w = (l.b[2] - l.b[0]) / 8; for (let k = 0; k < 8; k++) cols.push([l.b[0] + k * w, l.b[1], l.b[0] + (k + 1) * w, l.b[3]]); }
      const px = await pixels(png, cols);
      lines.forEach((l, i) => {
        let min = 99; for (let k = 0; k < 8; k++) { const c = px[i * 8 + k]; if (!c.length) continue; const g = byLum(c)[c.length >> 1]; min = Math.min(min, ratio(l.ink, g)); }
        const need = l.big ? 3 : 4.5; if (!worst || min < worst.min) worst = { y, t: l.t, min, cls: l.cls };
        if (min < need) { failsHere++; rows.push(`${sz} y ${y} PLATE-INK '${l.t}' ${min.toFixed(2)}:1 (needs ${need}:1) ink ${l.ink} ${l.cls || 'no ink class'}`); }
      });
    }
    fails += failsHere;
    console.log(`${sz} sweep stops ${range}: ${failsHere} fail(s), ${unstable} unstable frame(s) set aside; lowest ${worst ? `${worst.min.toFixed(2)}:1 '${worst.t}' at y ${worst.y} ${worst.cls}` : 'no plate on screen'}`);
  } else {
    // every world V piece (data/line.json, era 5) with its own cover on screen: its #at state, or else the first scroll stop
    // whose drawn cover carries its title (design's sheet of 5ca20ce: the 1909 run had read Maple Leaf Rag's cover, still
    // up on the way, so Solace's subtitle on the credits' row went unseen)
    await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 });
    const covers = await p.evaluate(async () => { const d = await (await fetch(new URL('data/line.json', location.href.replace(/es\/index\.html$|es\/$/, '')))).json();
      return (d.pieces || d).filter((q) => q.era === 5).map((q) => ({ at: String(q.year), title: String(q.title).toUpperCase().slice(0, 24) })); });
    const showing = (t) => p.evaluate((t) => ((window.__glText || {}).cover || []).some((q) => String(q[4]).toUpperCase() === t), t);
    for (const { at, title } of covers) {
      await p.goto('about:blank'); await p.goto(url + `#at=${at}`, { waitUntil: 'networkidle0', timeout: 120000 }); await wait(3000);   // a fresh load: a hash change on the loaded page jumps mid-transition
      let ok = false; for (let t = 0; t < 30 && !(ok = await showing(title)); t++) await wait(500);
      if (!ok) { await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 }); await wait(3000);
        for (let k = 10; k < 48 && !ok; k++) { await p.evaluate((y) => window.scrollTo(0, y), Math.round(k * H / 2)); await wait(1800); ok = await showing(title); } }
      if (!ok) { fails++; rows.push(`${sz} ${at} COVER-NONE '${title}' never drawn`); console.log(`${sz} ${at} cover: COVER-NONE '${title}' never drawn`); continue; }
      await wait(1500);
      const m = await p.evaluate(() => ({ cover: (window.__glText || {}).cover || [], band: (window.__glText || {}).band, barB: document.querySelector('.bar')?.getBoundingClientRect().bottom || 0 }));
      const png = await p.screenshot({ encoding: 'base64' }); fs.writeFileSync(`${out}-cover-${sz}-${at}.png`, Buffer.from(png, 'base64'));
      const here = [];
      if (!m.cover.length) here.push('COVER-NONE no drawn cover lines on screen');
      for (let i = 0; i < m.cover.length; i++) for (let j = i + 1; j < m.cover.length; j++) { const P = m.cover[i], Q = m.cover[j];
        if (P[2] > Q[0] - 2 && P[0] < Q[2] + 2 && P[3] > Q[1] - 2 && P[1] < Q[3] + 2) here.push(`COVER-MEET '${P[4]}' meets '${Q[4]}'`); }
      if (m.cover.length && m.band) {
        const y0 = Math.ceil(m.barB) + 2, y1 = Math.min(Math.floor(m.band[0]) - 8, Math.ceil(Math.max(...m.cover.map((q) => q[3]))) + 6);   // to just under the lowest drawn line: the strip's torn paper starts above the reported band
        const [all] = await pixels(png, [[0, y0, W, y1]]); const g0 = byLum(all)[all.length >> 1];
        // a row inked over half its width is the strip's torn paper edge, not lettering (it rises into the band at 1280 x 720)
        const W0 = W, rowInk = new Array(y1 - y0).fill(0); for (let k = 0; k < all.length; k++) if (ratio(all[k], g0) >= 3) rowInk[Math.floor(k / W0)]++;
        let ink = 0, outside = 0;
        for (let k = 0; k < all.length; k++) { if (rowInk[Math.floor(k / W0)] > W0 * 0.5 || ratio(all[k], g0) < 3) continue; ink++; const x = k % W, y = y0 + Math.floor(k / W);
          if (!m.cover.some((q) => x >= q[0] - 3 && x <= q[2] + 3 && y >= q[1] - 3 && y <= q[3] + 3)) outside++; }
        if (ink && outside / ink > 0.03) here.push(`COVER-STRAY ${(100 * outside / ink).toFixed(1)}% of the band's ink lies outside the drawn lines' boxes`);
        const px = await pixels(png, m.cover.map((q) => q.slice(0, 4)));
        m.cover.forEach((q, i) => { const s = byLum(px[i]); if (!s.length) return; const r = ratio(s[Math.floor(s.length * 0.9)], s[Math.floor(s.length * 0.1)]); if (r < 3) here.push(`COVER-INK '${q[4]}' ${r.toFixed(2)}:1`); });
      }
      fails += here.length; rows.push(...here.map((h) => `${sz} ${at} ${h}`));
      console.log(`${sz} ${at} cover: ${here.length ? here.join('; ') : 'ok'} (${m.cover.map((q) => `'${q[4]}' [${q.slice(0, 4).map(Math.round)}]`).join(' ')})`);
    }
    }
  await p.close();
}
fs.writeFileSync(`${out}-${mode}.txt`, rows.join('\n') + '\n');
await b.close();
console.log(`vprobe ${mode}: ${fails} fail(s)`);

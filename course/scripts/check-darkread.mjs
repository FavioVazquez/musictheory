// Q-DARKREAD and Q-ONESECTION (director 2026-11-29, design's gate of 0fbce50), in a browser on every Reading music
// page, EN and ES:
// - dark mode: a lesson's scene plates follow the mode (no light band: background luminance under 0.25, since a lesson
//   has no era paper), every piece of text in <main> (plates, studio panels, record cards) reads at 4.5:1 or better on what is behind
//   it (3:1 at 24 px and up, or 18.66 px bold), and every control there (button, [role=button]) shows its text or its
//   edge at 3:1 or better;
// - any mode: a guide's "Sections" bar is drawn only with two or more sections (one section drew a 7 px hairline over
//   about 90 px of empty paper).
//   node check-darkread.mjs BASE PREFIX...     exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...prefixes] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
let bad = 0, n = 0;
const fail = (u, w) => { bad++; console.log(`FAIL ${u} ${w}`); };
const probe = () => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
  const rgba = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const lum = ([r, g, bb]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(bb); };
  const ratio = (a, c) => { const x = lum(a), y = lum(c); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const bgOf = e => { const stack = []; for (let q = e; q; q = q.parentElement) { const c = rgba(getComputedStyle(q).backgroundColor); if (c[3] > 0) { stack.push(c); if (c[3] >= 0.99) break; } }
    let out = rgba(getComputedStyle(document.body).backgroundColor); if (out[3] < 0.99) out = [255, 255, 255, 1];
    for (const c of stack.reverse()) out = [0, 1, 2].map(i => c[i] * c[3] + out[i] * (1 - c[3])).concat(1); return out; };
  const shown = e => { const r = e.getBoundingClientRect(); if (!r.width || !r.height) return false; for (let q = e; q && q !== document.body; q = q.parentElement) { const s = getComputedStyle(q); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.05) return false; } return true; };
  const res = { plates: [], text: [], controls: [] };
  for (const p of document.querySelectorAll('main .plate')) { const c = rgba(getComputedStyle(p).backgroundColor); if (c[3] > 0) res.plates.push(+lum(c).toFixed(3)); }
  const scope = [document.querySelector('main')].filter(Boolean);   // every text on the page's reading side (plates, panels, cards)
  const seen = new Set();
  for (const root of scope) for (const e of [root, ...root.querySelectorAll('*')]) {
    if (seen.has(e)) continue; seen.add(e);
    if (!shown(e) || e.closest('svg')) continue;
    const s = getComputedStyle(e), own = [...e.childNodes].some(t => t.nodeType === 3 && t.textContent.trim());
    const ctl = e.matches('button, [role="button"]');
    if (!own && !ctl) continue;
    const bg = bgOf(e), fg = rgba(s.color), r = ratio(fg.slice(0, 3), bg.slice(0, 3));
    const px = parseFloat(s.fontSize), bold = +s.fontWeight >= 700, large = px >= 24 || (bold && px >= 18.66);
    const label = (e.textContent || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 30);
    if (own && r < (large ? 3 : 4.5)) res.text.push(`${e.tagName.toLowerCase()}.${(e.className && e.className.baseVal === undefined ? e.className : '').toString().split(' ')[0]} "${label}" ${r.toFixed(2)}:1`);
    if (ctl) { const ebg = bgOf(e), edge = rgba(s.borderTopColor), w = parseFloat(s.borderTopWidth) || 0;
      const best = Math.max(ratio(ebg.slice(0, 3), bg.slice(0, 3)), w > 0 && edge[3] > 0 ? ratio(edge.slice(0, 3), bg.slice(0, 3)) : 0, ratio(fg.slice(0, 3), ebg.slice(0, 3)) >= 4.5 && !own ? 3 : 0);
      if (best < 3 && ratio(fg.slice(0, 3), ebg.slice(0, 3)) < 3) res.controls.push(`"${label}" ${best.toFixed(2)}:1`); }
  }
  // an aid panel's drawing (director: every .vis-box, text 4.5:1, marks 3:1): its SVG text by fill, its marks (circles,
  // dots) by fill or stroke, against the box
  res.vis = [];
  for (const bx of document.querySelectorAll('main .vis-box')) {
    if (!shown(bx)) continue;
    const bg = bgOf(bx);
    for (const e of bx.querySelectorAll('svg text, svg circle')) {
      if (!shown(e)) continue;
      const s = getComputedStyle(e), isText = e.tagName.toLowerCase() === 'text';
      const paints = [s.fill, s.stroke].filter(v => v && v !== 'none').map(rgba).filter(c => c[3] > 0.2);
      if (!paints.length) continue;
      const r = Math.max(...paints.map(c => ratio(c.slice(0, 3), bg.slice(0, 3))));
      if (r < (isText ? 4.5 : 3)) res.vis.push(`${bx.parentElement.className.split(' ').pop()} ${isText ? 'text "' + e.textContent.trim().slice(0, 8) + '"' : 'mark'} ${r.toFixed(2)}:1`);
    }
  }
  res.formbars = [...document.querySelectorAll('.sm-lg-formbar')].filter(shown).map(f => f.children.length);
  return res;
};
for (const pre of prefixes) {
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, colorScheme: 'dark' });
  await ctx.addInitScript(() => { try { localStorage.setItem('mt-theme', 'dark'); } catch (e) {} });
  const p = await ctx.newPage();
  await p.goto(`${base}${pre}/reading/`, { waitUntil: 'load' });
  const lessons = await p.evaluate(() => [...new Set([...document.querySelectorAll('a[href*="reading-"]')].map(a => a.getAttribute('href').replace(/index\.html$/, '').replace(/^\.\.\//, '')))].filter(h => /^reading-\d/.test(h)));
  for (const l of lessons) {
    const u = `${pre}/${l}`;
    await p.goto(`${base}${u}`, { waitUntil: 'load' }); await p.waitForTimeout(1500);
    const mode = await p.evaluate(() => document.documentElement.dataset.mode);
    if (mode !== 'dark') { fail(u, `Q-DARKREAD: the page did not open dark (${mode})`); continue; }
    const r = await p.evaluate(probe); n++;
    const light = r.plates.filter(x => x > 0.25);
    if (light.length) fail(u, `Q-DARKREAD: ${light.length} of ${r.plates.length} scene plate(s) stay light in dark mode (luminance ${light.slice(0, 3).join(', ')})`);
    if (r.text.length) fail(u, `Q-DARKREAD: ${r.text.length} text(s) under 4.5:1 in dark: ${r.text.slice(0, 4).join('; ')}`);
    if (r.controls.length) fail(u, `Q-DARKREAD: ${r.controls.length} control(s) under 3:1 in dark: ${r.controls.slice(0, 4).join('; ')}`);
    if (r.vis.length) fail(u, `Q-DARKREAD: ${r.vis.length} aid-panel drawing(s) under contrast in dark: ${[...new Set(r.vis)].slice(0, 4).join('; ')}`);
    const one = r.formbars.filter(k => k < 2);
    if (one.length) fail(u, `Q-ONESECTION: ${one.length} Sections bar(s) drawn with fewer than 2 sections`);
  }
  await ctx.close();
}
console.log(bad ? `Q-DARKREAD/Q-ONESECTION: ${bad} finding(s)` : `Q-DARKREAD/Q-ONESECTION: ${n} Reading music page(s), dark mode reads and no one-section bar`);
await b.close();
process.exit(bad ? 1 : 0);

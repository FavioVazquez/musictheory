// Q-HSCROLL (course lane, 2026-12-01; design QA on pub-0534771, M1): no page scrolls sideways at any width from 761 to 800
// px (just above the phone breakpoint, where the full bar ran 19 px past the edge on every Spanish page at 761 and 13 px
// at 768, iPad portrait), nor at 1024. Each page loads once and is resized in place through every width.
//   node check-hscroll.mjs BASE PATH...      (PATHs as served, e.g. /listen/how-to-listen/)      exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...paths] = process.argv.slice(2);
const W = [...Array(40).keys()].map(i => 761 + i).concat([1024]);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
const ctx = await b.newContext({ viewport: { width: W[0], height: 900 } });
const p = await ctx.newPage();
let bad = 0, views = 0;
for (const path of paths) {
  await p.setViewportSize({ width: W[0], height: 900 });
  await p.goto(base + path, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  const over = [];
  for (const w of W) {
    await p.setViewportSize({ width: w, height: 900 });
    await p.waitForTimeout(25);
    const r = await p.evaluate(() => {
      const d = document.documentElement, vw = d.clientWidth, o = d.scrollWidth - vw;
      if (o <= 0) return null;
      let far = null, fr = vw;       // the element reaching furthest right, to name the cause
      const clipped = e => { for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) if (getComputedStyle(a).overflowX !== 'visible') return true; return false; };
      for (const e of document.body.querySelectorAll('*')) { const r = e.getBoundingClientRect(); if (r.width && r.right > fr + 0.5 && !clipped(e)) { fr = r.right; far = e; } }   // inside a scroller it scrolls there, not the page
      return { o, by: far ? `${far.tagName.toLowerCase()}${far.className && typeof far.className === 'string' ? '.' + far.className.trim().split(/\s+/).join('.') : ''} ends at ${Math.round(fr)}` : '' };
    });
    views++;
    if (r) over.push(`${w}: +${r.o} px (${r.by})`);
  }
  if (over.length) { bad++; console.log(`FAIL ${path}: scrolls sideways at ${over.length} width(s): ${over.slice(0, 4).join('; ')}${over.length > 4 ? '; ...' : ''}`); }
}
console.log(`Q-HSCROLL: ${paths.length} page(s), ${views} views (761-800 px and 1024), ${bad ? bad + ' page(s) scroll sideways' : 'none scrolls sideways'}`);
await b.close();
process.exit(bad ? 1 : 0);

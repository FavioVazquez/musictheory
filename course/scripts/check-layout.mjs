// check-layout.mjs: layout rules every built chapter must keep (the owner's review, 2026-11-24).
// 1. The margin budget, at 1440 x 900 and 1280 x 720: per margin unit (each story scene, and each other prose region
//    with sidenotes; page.py marks them data-mu) the overhang is the bottom of its margin content (sidenotes, floated
//    figures, the section's margin figure) minus the bottom of its own text; it fails above TOLERANCE px (default 48).
//    The page's own refinement (course.js) runs first; images are loaded and <details> opened before measuring, so the
//    check sees the page as a reader who has scrolled through it does.
// 2. The cover's timeline, at 1440 x 900, 1280 x 720 and 390 x 844: no two year labels, and no label and the cutoff
//    note ("31 December 1909 ..."), overlap; nothing on the page is wider than the viewport (the document's scroll width
//    equals the viewport's, and every label and note lies inside it).
//   node check-layout.mjs BASE_URL CHAPTER [CHAPTER ...]
//   env: PLAYWRIGHT_CORE (path to playwright-core's index.mjs), STUDIO_CHROME (a chromium headless shell), TOLERANCE
// Run it through check-layout.sh, which serves the build and finds both.
const { chromium } = await import(process.env.PLAYWRIGHT_CORE || 'playwright-core');
const [base, ...chapters] = process.argv.slice(2);
if (!base || !chapters.length) { console.error('usage: node check-layout.mjs BASE_URL CHAPTER [CHAPTER ...]'); process.exit(2); }
const TOL = +(process.env.TOLERANCE || 48);
const SIZES = [[1440, 900, true], [1280, 720, true], [390, 844, false]];   // [width, height, measure the margin budget]
const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME || undefined });
let failed = 0, checked = 0;
const fail = msg => { failed++; console.log(`FAIL ${msg}`); };
for (const ch of chapters) {
  for (const [w, h, margins] of SIZES) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: w < 500, hasTouch: w < 500 });
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(String(e)));
    await page.goto(`${base}/${ch}/index.html`, { waitUntil: 'load' });
    if (margins) await page.evaluate(async () => {
      for (const d of document.querySelectorAll('details')) d.open = true;
      for (const i of document.querySelectorAll('img[data-src]')) { i.src = i.dataset.src; delete i.dataset.src; }
      const reading = [...document.querySelectorAll('.read img')].filter(i => !i.closest('.mw'));   // the timeline strip is not measured
      reading.forEach(i => { i.loading = 'eager'; });
      const loaded = Promise.all(reading.filter(i => !i.complete).map(i => new Promise(r => { i.addEventListener('load', r); i.addEventListener('error', r); })));
      await Promise.race([loaded, new Promise(r => setTimeout(r, 15000))]);
    });
    await page.evaluate(async () => { await document.fonts.ready; dispatchEvent(new Event('resize')); });
    await page.waitForTimeout(700);
    let note = '';
    if (margins) {
      const units = await page.evaluate(() => [...document.querySelectorAll('[data-mu]')].map(u => {
        if (!u.offsetParent) return null;
        const floats = [...u.querySelectorAll('.sn, figure')].filter(e => e.offsetParent && getComputedStyle(e).float === 'right');   // the margin: right floats (a left-floated figure sits in the measure)
        const text = [...u.querySelectorAll('p, h3, h4, li, figure')].filter(e => e.offsetParent && !floats.includes(e) && !e.closest('.sn-m'));
        const blk = u.closest('.blk'), side = u.closest('.blk-head') && blk && blk.querySelector(':scope > .mg');
        if (side && side.offsetParent) floats.push(side);
        const bottom = els => Math.max(...els.map(e => e.getBoundingClientRect().bottom));
        const over = floats.length && text.length ? Math.round(bottom(floats) - bottom(text)) : 0;
        return { unit: u.dataset.mu, section: blk ? blk.id : '', level: u.dataset.muLevel, over };
      }).filter(Boolean));
      for (const u of units) {
        checked++;
        if (u.over > TOL) fail(`${ch} ${w}x${h} ${u.section}/${u.unit} level ${u.level}: margin ends ${u.over} px below the text`);
      }
      const worst = units.reduce((m, u) => Math.max(m, u.over), -Infinity);
      note = `${units.length} units, worst overhang ${Number.isFinite(worst) ? worst : 0} px, levels ${units.map(u => u.level).join('')}; `;
    }
    const cover = await page.evaluate(() => {
      const vis = e => e.offsetParent && getComputedStyle(e).visibility !== 'hidden';
      const box = (name, rs) => ({ name, l: Math.min(...rs.map(r => r.left)), r: Math.max(...rs.map(r => r.right)), t: Math.min(...rs.map(r => r.top)), b: Math.max(...rs.map(r => r.bottom)) });
      const boxes = [...document.querySelectorAll('.cv-roll .yr')].filter(vis)
        .map(e => box(`year ${e.querySelector('b') ? e.querySelector('b').textContent : '?'}`, [...e.children].map(c => c.getBoundingClientRect())));
      for (const n of document.querySelectorAll('.roll-note, .roll-note-m')) if (vis(n)) boxes.push(box('cutoff note', [...n.querySelectorAll('a')].flatMap(a => [...a.getClientRects()])));
      const overlaps = [];
      for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
        const a = boxes[i], b = boxes[j];
        if (Math.min(a.r, b.r) - Math.max(a.l, b.l) > 2 && Math.min(a.b, b.b) - Math.max(a.t, b.t) > 2) overlaps.push(`${a.name} / ${b.name}`);
      }
      const vw = document.documentElement.clientWidth;
      const outside = boxes.filter(b => b.r > vw + 1 || b.l < -1).map(b => `${b.name} (${Math.round(b.l)}..${Math.round(b.r)})`);
      return { labels: boxes.length, overlaps, outside, scrollW: document.scrollingElement.scrollWidth, vw };
    });
    checked++;
    for (const o of cover.overlaps) fail(`${ch} ${w}x${h} cover timeline: ${o} overlap`);
    for (const o of cover.outside) fail(`${ch} ${w}x${h} cover timeline: ${o} outside the ${cover.vw} px viewport`);
    if (cover.scrollW > cover.vw) fail(`${ch} ${w}x${h}: the page is ${cover.scrollW} px wide in a ${cover.vw} px viewport`);
    console.log(`${ch} ${w}x${h}: ${note}timeline ${cover.labels} labels, ${cover.overlaps.length} overlaps, width ${cover.scrollW}/${cover.vw}`
      + (errors.length ? `, page errors: ${errors.length}` : ''));
    await ctx.close();
  }
}
await browser.close();
console.log(failed ? `check-layout: ${failed} failures in ${checked} checks` : `check-layout: all ${checked} checks pass`);
process.exit(failed ? 1 : 0);

// Q-THEME (design spec 2026-11-30-spec-theme-switch.md, kit 31c7f40): one theme switch, last in the top bar of every
// course and Reading music page; a press persists across pages (EN -> ES -> EN), reload and Back; the stored theme is on
// <html> before <body> exists (no flash). The key is written by presses only, never by this probe between pages.
//   node check-theme.mjs BASE   (BASE serves /listen and /es/listen)
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const base = process.argv[2];
const PAGES = ['/listen/', '/listen/how-to-listen/', '/listen/blues-and-jazz-age/', '/listen/glossary/', '/listen/reading/',
  '/listen/reading-2-note-names/', '/listen/reading/basics/', '/es/listen/', '/es/listen/new-music-1600/', '/es/listen/reading-6-the-marks/',
  '/es/listen/reading/basics/', '/es/listen/glossary/'];   // + the basics page, EN and ES (2026-12-01)
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
let bad = 0;
const fail = (u, m) => { bad++; console.log(`FAIL ${u}: ${m}`); };
// the theme at the moment <body> first appears, recorded by an observer installed before any page script
const OBS = () => { window.__atBody = null;
  new MutationObserver((ms, o) => { if (document.body) { window.__atBody = document.documentElement.dataset.theme || null; o.disconnect(); } }).observe(document, { childList: true, subtree: true }); };
for (const width of [1440, 390]) {
  const ctx = await b.newContext({ viewport: { width, height: 900 }, colorScheme: 'light' });
  await ctx.addInitScript(OBS);
  const p = await ctx.newPage();
  const bar = () => p.evaluate(() => {
    const r = document.querySelector('header.bar .bar-r'), sw = [...document.querySelectorAll('.mt-theme')];
    const k = sw[0], box = k && k.getBoundingClientRect(), prev = k && k.previousElementSibling;
    return { n: sw.length, last: !!(r && k && r.lastElementChild === k), inBar: !!(k && k.closest('header.bar')), w: box ? Math.round(box.width) : 0,
      h: box ? Math.round(box.height) : 0, right: box ? Math.round(box.right) : 0, vw: innerWidth, prevSound: !!(prev && prev.classList.contains('mt-sound')),
      sound: !!document.querySelector('header.bar .mt-sound'), mode: document.querySelectorAll('button.mode').length,
      pressed: k && k.getAttribute('aria-pressed'), label: k && k.getAttribute('aria-label'), theme: document.documentElement.dataset.theme,
      dmode: document.documentElement.dataset.mode, atBody: window.__atBody, stored: localStorage.getItem('mt-theme') };
  });
  let want = 'light', n = 0;
  for (const [i, u] of PAGES.entries()) {
    await p.goto(base + u, { waitUntil: 'load' }); await p.waitForTimeout(500);
    const s = await bar(); n++;
    const tag = `${u} @${width}`;
    if (s.n !== 1) { fail(tag, `${s.n} theme switch(es)`); continue; }
    if (!s.inBar || !s.last) fail(tag, 'the switch is not the last control of the top bar');
    if (s.w < 44 || s.h < 44) fail(tag, `switch ${s.w}x${s.h}, not 44x44`);
    if (s.right > s.vw) fail(tag, `switch ends at ${s.right}, past the screen (${s.vw})`);
    if (s.sound && !s.prevSound) fail(tag, 'the sound control is not right before the switch');
    if (s.mode) fail(tag, `${s.mode} footer "Light / Dark" button(s) left`);
    if (s.theme !== want || s.dmode !== want) fail(tag, `theme ${s.theme}/${s.dmode}, want ${want} (carried from the press before)`);
    if (s.atBody !== want) fail(tag, `at <body> the theme was ${s.atBody}, want ${want} (a flash)`);
    if (s.pressed !== String(want === 'dark')) fail(tag, `aria-pressed ${s.pressed} in ${want}`);
    const lab = u.startsWith('/es/') ? 'Tema oscuro' : 'Dark theme';
    if (s.label !== lab) fail(tag, `label "${s.label}", want "${lab}"`);
    if (i === 0 && s.stored !== null) fail(tag, 'mt-theme was stored before any press');
    if (i % 3 === 0) {   // press on every third page; the next pages must carry it
      await p.click('.mt-theme'); want = want === 'dark' ? 'light' : 'dark';
      const t = await bar();
      if (t.theme !== want || t.stored !== want || t.pressed !== String(want === 'dark')) fail(tag, `press: theme ${t.theme}, stored ${t.stored}, pressed ${t.pressed}`);
    }
  }
  if (!(await p.$('.mt-theme'))) { await ctx.close(); continue; }   // no switch at all: reported above
  await p.reload({ waitUntil: 'load' }); let s = await bar(); if (s.theme !== want || s.atBody !== want) fail(`reload @${width}`, `theme ${s.theme}, at body ${s.atBody}, want ${want}`);
  await p.click('.mt-theme'); want = want === 'dark' ? 'light' : 'dark';
  await p.goBack({ waitUntil: 'load' }); await p.waitForTimeout(300); s = await bar();
  if (s.theme !== want) fail(`back @${width}`, `theme ${s.theme} after Back, want ${want}`);
  console.log(`@${width}: ${n} page(s) visited, 4 presses`);
  await ctx.close();
}
// a live press recolours the page's modules, no reload: the guide's drawn parts (CSS colours of its sm-* elements, the
// score's SVG paint, every canvas's pixels) differ after one press (director 2026-12-01)
for (const u of ['/listen/how-to-listen/', '/es/listen/new-music-1600/']) {
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, colorScheme: 'light' }); const p = await ctx.newPage();
  await p.goto(base + u, { waitUntil: 'load' });
  await p.evaluate(() => { const g = document.querySelector('#lg'); if (g) g.scrollIntoView(); }); await p.waitForTimeout(2500);
  const snap = () => p.evaluate(() => {
    const els = [...document.querySelectorAll('#lg [class*="sm-"], #lg svg path, #lg svg ellipse, #lg svg rect')].slice(0, 400);
    const css = els.map(e => { const c = getComputedStyle(e); return [c.color, c.backgroundColor, c.fill, c.stroke, c.borderTopColor].join('|'); });
    const cv = [...document.querySelectorAll('canvas')].filter(c => c.width && c.height).map(c => { try { return c.toDataURL().length + ':' + c.toDataURL().slice(-64); } catch (e) { return 'x'; } });
    return { n: els.length, css, cv, theme: document.documentElement.dataset.theme };
  });
  const a0 = await snap();
  await p.click('.mt-theme'); await p.waitForTimeout(800);
  const a1 = await snap();
  const changed = a0.css.filter((v, i) => v !== a1.css[i]).length, cvSame = a0.cv.filter((v, i) => v === a1.cv[i]).length;
  if (a1.theme !== 'dark') fail(u, `live press: theme ${a1.theme}`);
  if (!a0.n || changed < Math.max(1, Math.round(a0.n * 0.2))) fail(u, `live press: ${changed} of ${a0.n} guide parts changed colour without a reload`);
  if (cvSame) fail(u, `live press: ${cvSame} of ${a0.cv.length} canvas(es) kept their pixels`);
  console.log(`live ${u}: ${changed} of ${a0.n} guide parts and ${a0.cv.length - cvSame} of ${a0.cv.length} canvas(es) recoloured, no reload`);
  await ctx.close();
}
await b.close();
console.log(bad ? `Q-THEME: ${bad} finding(s)` : `Q-THEME: one switch, last in the bar, on every page visited; a press carries EN <-> ES, through reload and Back, with no flash`);
process.exit(bad ? 1 : 0);

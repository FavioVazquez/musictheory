// The home page's light/dark switch (owner via the director, 2026-11-30: a visible sun/moon switch in the top bar of
// every page, home included, EN and ES, to design's shared spec on studio's toggle: localStorage 'mt-theme', no flash).
// On each page given (the hero's index.html and es/index.html) at each size:
//   THEME-SWITCH   design's kit button (header.bar [data-mt-theme], spec 2026-11-30-spec-theme-switch.md): on screen and on
//                  top at its centre, 44 x 44 px, the bar's last control, 8 px after the sound control (+-1), named 'Dark
//                  theme' / 'Tema oscuro', aria-pressed true exactly in dark; Enter and Space toggle it
//   THEME-PRE      with 'mt-theme' stored (dark, then light), <html data-theme> already holds it when <body> enters the
//                  document (so nothing is painted in the other theme), and the page's ground
//                  follows it (dark: luminance under 0.2; light: over 0.5)
//   THEME-NOTE     the home's note (design's spec, "The page note", 48dddd7): the title 'Dark theme (the scores keep their
//                  paper)' / 'Tema oscuro (las partituras conservan su papel)', described by 'The scores keep their paper in
//                  both themes.' / 'Las partituras conservan su papel en ambos temas.'
//   THEME-BAR      in dark the bar is on the night (#15100E) with light ink, at the start and after a scroll, in the static tier too
//   THEME-SCORE    in dark, the static tier's score engravings sit on the light paper (luminance over 0.6) with dark ink
//   THEME-OS       with nothing stored, the theme follows prefers-color-scheme (as studio and course do)
//   THEME-PERSIST  a click flips the theme, stores it and updates the switch; it holds on a reload, on the other
//                  language's page, and on course pages (listen/ and one lesson), which read the same key before paint
//   CHROME=<chrome> node tools/themeprobe.mjs <base url> <W>x<H>[m] ...   (base: serve.mjs with the site root, so listen/
//   is the course; m: a phone, touch, dpr 2)
import { chromium } from 'playwright-core';
const [base, ...sizes] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const SEL = 'header.bar [data-mt-theme]';
const COURSE = ['listen/', 'listen/how-to-listen/'];
const lumOf = (s) => { const v = (s.match(/[\d.]+/g) || []).map(Number); const f = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(v[0]) + 0.7152 * f(v[1]) + 0.0722 * f(v[2]); };
// recorded by an init script: <html data-theme> at the moment the first style sheet and <body> are inserted
const watch = () => {
  window.__th = {};
  new MutationObserver((ms) => { for (const m of ms) for (const n of m.addedNodes) {
    if (n.nodeType !== 1) continue;
    const t = document.documentElement.dataset.theme || '';
    if (!('sheet' in __th) && (n.localName === 'style' || (n.localName === 'link' && /stylesheet/.test(n.rel)))) __th.sheet = t;
    if (!('body' in __th) && n.localName === 'body') __th.body = t;
  } }).observe(document, { childList: true, subtree: true });
};
const ground = () => { const c = (e) => getComputedStyle(e).backgroundColor; const bg = c(document.body); return /rgba\(.*, 0\)$|transparent/.test(bg) ? c(document.documentElement) : bg; };
let fails = 0;
for (const spec of sizes) {
  const phone = spec.endsWith('m'), [W, H] = spec.replace('m', '').split('x').map(Number);
  const opts = { viewport: { width: W, height: H }, deviceScaleFactor: phone ? 2 : 1, isMobile: phone, hasTouch: phone };
  for (const page of ['index.html', 'es/index.html']) {
    const other = page === 'index.html' ? 'es/index.html' : 'index.html', here = [], url = base + page;
    // THEME-PRE: a stored theme is on <html> before the first sheet and <body>; the ground follows it
    for (const want of ['dark', 'light']) {
      const ctx = await b.newContext({ ...opts, colorScheme: want === 'dark' ? 'light' : 'dark' });   // the OS says the opposite
      await ctx.addInitScript((w) => { try { localStorage.setItem('mt-theme', w); } catch (e) { } }, want);
      await ctx.addInitScript(watch);
      for (const u of [url, ...COURSE.map((c) => base + c)]) {
        const p = await ctx.newPage(); await p.goto(u, { waitUntil: 'load' }); await p.waitForTimeout(400);
        const r = await p.evaluate(() => ({ th: window.__th, now: document.documentElement.dataset.theme }));
        const g = await p.evaluate(ground);
        // nothing paints before <body> starts (a style sheet ahead of the theme script in <head> is not a flash: the
        // course's pages have one, fail-first run on a703304, 2026-11-30): the theme must be on <html> by then
        if (r.th.body !== want) here.push(`THEME-PRE ${u.slice(base.length) || '/'} stored ${want}: data-theme '${r.th.sheet ?? '-'}' at the first sheet, '${r.th.body ?? '-'}' at <body>, '${r.now ?? ''}' after load`);
        else if (u === url && (want === 'dark' ? lumOf(g) >= 0.2 : lumOf(g) <= 0.5)) here.push(`THEME-PRE ${page} stored ${want}: the ground is ${g} (luminance ${lumOf(g).toFixed(2)})`);
        await p.close();
      }
      await ctx.close();
    }
    // THEME-SCORE: the static tier's engravings on their own paper in dark
    { const ctx = await b.newContext({ ...opts }); await ctx.addInitScript(() => { try { localStorage.setItem('mt-theme', 'dark'); } catch (e) { } });
      const p = await ctx.newPage(); await p.goto(url + '?tier=static', { waitUntil: 'load' });
      await p.waitForSelector('.piece .score svg', { timeout: 20000 }).catch(() => null);
      const sc = await p.evaluate(() => [...document.querySelectorAll('.piece .score')].slice(0, 3).map((e) => [getComputedStyle(e).backgroundColor, getComputedStyle(e).color]));
      if (!sc.length) here.push('THEME-SCORE no static score found');
      // THEME-BAR in the static tier too, after a scroll (design's gate of 9fd9f17: the bar went navy there)
      await p.mouse.wheel(0, 1200); await p.waitForTimeout(700);
      const sb = await p.evaluate(() => getComputedStyle(document.querySelector('header.bar')).backgroundColor);
      if (sb.replace(/\s/g, '') !== 'rgb(21,16,14)') here.push(`THEME-BAR static tier, dark, after a scroll: bar ${sb} (want rgb(21, 16, 14))`);
      for (const [bg, fg] of sc) if (lumOf(bg) <= 0.6 || lumOf(fg) >= 0.1) here.push(`THEME-SCORE a static score in dark: ground ${bg}, ink ${fg}`);
      await ctx.close(); }
    // THEME-OS: nothing stored, the OS preference decides
    for (const os of ['dark', 'light']) {
      const ctx = await b.newContext({ ...opts, colorScheme: os }); const p = await ctx.newPage();
      await p.goto(url, { waitUntil: 'load' });
      const t = await p.evaluate(() => document.documentElement.dataset.theme);
      if (t !== os) here.push(`THEME-OS prefers ${os}, nothing stored: data-theme '${t ?? ''}'`);
      await ctx.close();
    }
    // THEME-SWITCH and THEME-PERSIST
    const ctx = await b.newContext({ ...opts, colorScheme: 'light' }); const p = await ctx.newPage();
    await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(1500);
    const s = await p.evaluate((sel) => {
      const e = document.querySelector(sel); if (!e) return null;
      const r = e.getBoundingClientRect(), h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      const bar = document.querySelector('header.bar'), shown = [...bar.children].filter((c) => c.getClientRects().length && getComputedStyle(c).visibility !== 'hidden' && !c.hidden && !c.classList.contains('mt-theme-note'));
      const snd = bar.querySelector('.mt-sound-slot'), sr = snd && snd.getBoundingClientRect();
      return { box: [r.left, r.top, r.width, r.height], top: !!h && (h === e || e.contains(h)), label: e.getAttribute('aria-label') || '', pressed: e.getAttribute('aria-pressed'), vis: getComputedStyle(e).visibility, op: +getComputedStyle(e).opacity, vw: innerWidth,
        title: e.getAttribute('title') || '', desc: (e.getAttribute('aria-describedby') || '').split(/\s+/).map((i) => document.getElementById(i)?.textContent || '').join(' ').trim(),
        last: shown[shown.length - 1] === e, gap: sr ? r.left - sr.right : null, lang: document.documentElement.lang };
    }, SEL);
    if (!s) here.push(`THEME-SWITCH no ${SEL}`);
    else {
      const [x, y, w, h] = s.box;
      if (Math.round(w) !== 44 || Math.round(h) !== 44 || x < 0 || y < 0 || x + w > s.vw || y + h > H || !s.top || s.vis !== 'visible' || s.op < 0.9) here.push(`THEME-SWITCH box [${s.box.map(Math.round)}], on top ${s.top}, visibility ${s.vis}, opacity ${s.op}`);
      const name = s.lang === 'es' ? 'Tema oscuro' : 'Dark theme';
      const [nt, nd] = s.lang === 'es' ? ['Tema oscuro (las partituras conservan su papel)', 'Las partituras conservan su papel en ambos temas.'] : ['Dark theme (the scores keep their paper)', 'The scores keep their paper in both themes.'];
      if (s.title !== nt || s.desc !== nd) here.push(`THEME-NOTE title '${s.title}', described by '${s.desc}' (want '${nt}', '${nd}')`);
      if (s.label !== name) here.push(`THEME-SWITCH aria-label '${s.label}' (want '${name}')`);
      if (!s.last) here.push('THEME-SWITCH not the last control shown in the bar');
      if (s.gap == null || Math.abs(s.gap - 8) > 1) here.push(`THEME-SWITCH ${s.gap == null ? 'no sound control in the bar' : `${s.gap.toFixed(1)} px after the sound control (want 8)`}`);
      if (s.pressed !== 'false') here.push(`THEME-SWITCH light: aria-pressed '${s.pressed}' (want 'false')`);
      if (phone) await p.tap(SEL); else await p.click(SEL);
      await p.waitForTimeout(300);
      const a = await p.evaluate((sel) => ({ t: document.documentElement.dataset.theme, k: localStorage.getItem('mt-theme'), pr: document.querySelector(sel).getAttribute('aria-pressed') }), SEL);
      if (a.t !== 'dark' || a.k !== 'dark' || a.pr !== 'true') here.push(`THEME-PERSIST after a click: data-theme '${a.t}', stored '${a.k}', aria-pressed '${a.pr}' (want dark, dark, true)`);
      // THEME-BAR: the bar on the night in dark, at the start and after a scroll
      // (after the bar's own transitions, 300 ms ground and 600 ms ink: a read 0.3 s after the press caught them midway)
      for (const at of [0, 1]) {
        if (at) { await p.mouse.wheel(0, 900); await p.waitForTimeout(900); } else await p.waitForTimeout(1000);
        const bb = await p.evaluate(() => { const e = document.querySelector('header.bar'), c = getComputedStyle(e); return [c.backgroundColor, getComputedStyle(e.querySelector('.brand')).color, getComputedStyle(e.querySelector('[data-mt-theme]')).color]; });
        if (lumOf(bb[0]) > 0.02 || lumOf(bb[1]) < 0.6 || lumOf(bb[2]) < 0.6) here.push(`THEME-BAR dark ${at ? 'after a scroll' : 'at the start'}: bar ${bb[0]}, brand ${bb[1]}, switch ${bb[2]}`);
      }
      for (const u of [url, base + other, ...COURSE.map((c) => base + c)]) {
        await p.goto(u, { waitUntil: 'load' });
        const t = await p.evaluate(() => document.documentElement.dataset.theme);
        if (t !== 'dark') here.push(`THEME-PERSIST ${u.slice(base.length) || '/'} after the switch: data-theme '${t ?? ''}' (want dark)`);
      }
      await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(800);
      const back = await p.evaluate((sel) => document.querySelector(sel)?.getAttribute('aria-pressed'), SEL);
      if (back !== 'true') here.push(`THEME-PERSIST back on ${page}: aria-pressed '${back}' (want true)`);
      if (phone) await p.tap(SEL); else await p.click(SEL);
      await p.waitForTimeout(300);
      const c = await p.evaluate(() => [document.documentElement.dataset.theme, localStorage.getItem('mt-theme')]);
      if (c[0] !== 'light' || c[1] !== 'light') here.push(`THEME-PERSIST a second click: data-theme '${c[0]}', stored '${c[1]}' (want light, light)`);
      await p.focus(SEL); await p.keyboard.press('Enter'); await p.waitForTimeout(200);
      const k1 = await p.evaluate(() => document.documentElement.dataset.theme);
      await p.keyboard.press('Space'); await p.waitForTimeout(200);
      const k2 = await p.evaluate(() => document.documentElement.dataset.theme);
      if (k1 !== 'dark' || k2 !== 'light') here.push(`THEME-SWITCH keys: Enter gave '${k1}' (want dark), Space '${k2}' (want light)`);
    }
    await ctx.close();
    console.log(`${spec} ${page}:${here.length ? '\n  ' + here.join('\n  ') : ' ok'}`);
    fails += here.length;
  }
}
await b.close();
console.log(`themeprobe: ${fails} fail(s)`);

// The static tier's first screen (reduced motion, or ?tier=static): the eyebrow and the whole headline under the fixed bar and
// above the fold, at load (director, 2026-12-01: the headline fully on screen below the bar at every size from 768 to 1440, both
// themes and languages, phones unchanged; on main 96ee66c the intro kept the moving tiers' translate, -54% of its height, and
// at 1440 x 900 only "jazz?" showed under the bar).
//   STATIC-HEAD  eyebrow top >= the bar's bottom, headline bottom <= the viewport's height (phones too: there it already held)
// Each line prints the eyebrow's and the headline's boxes, so two builds' phone lines can be compared for "unchanged".
//   CHROME=<chrome> node tools/staticprobe.mjs <base url> <W>x<H>[m] ...
import { chromium } from 'playwright-core';
const [base, ...sizes] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let fails = 0;
for (const theme of ['light', 'dark']) for (const lang of ['en', 'es']) for (const how of ['reduced', 'asked']) for (const spec of sizes) {
  const phone = spec.endsWith('m'), [W, H] = spec.replace('m', '').split('x').map(Number);
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: phone ? 2 : 1, isMobile: phone, hasTouch: phone, reducedMotion: how === 'reduced' ? 'reduce' : 'no-preference' });
  await ctx.addInitScript((t) => { try { localStorage.setItem('mt-theme', t); } catch (e) { } }, theme);
  const p = await ctx.newPage();
  await p.goto(`${base}${lang === 'es' ? 'es/' : ''}index.html${how === 'asked' ? '?tier=static' : ''}`, { waitUntil: 'load' });
  await p.waitForTimeout(2500);
  const r = await p.evaluate(() => {
    const q = (s) => { const e = document.querySelector(s); if (!e) return null; const x = e.getBoundingClientRect(); return [Math.round(x.top), Math.round(x.bottom), Math.round(x.left), Math.round(x.width)]; };
    return { tier: document.documentElement.dataset.tier, theme: document.documentElement.dataset.theme, scroll: scrollY, vh: innerHeight, bar: q('header.bar'), eb: q('.intro .eyebrow'), h1: q('.intro h1') };
  });
  const ebShown = r.eb && r.eb[1] > r.eb[0];
  const ok = r.tier === 'static' && r.theme === theme && r.scroll === 0 && r.h1 && (ebShown ? r.eb[0] : r.h1[0]) >= r.bar[1] - 0.5 && r.h1[1] <= r.vh + 0.5;
  if (!ok) fails++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} STATIC-HEAD ${theme} ${lang} ${how} ${spec}: tier ${r.tier}, bar ends ${r.bar && r.bar[1]}, eyebrow ${r.eb && r.eb.join(',')}, headline ${r.h1 && r.h1.join(',')} of ${r.vh}${r.scroll ? `, scrolled ${r.scroll}` : ''}`);
  await ctx.close();
}
await b.close();
console.log(`fails=${fails}`);
process.exit(fails ? 1 : 0);

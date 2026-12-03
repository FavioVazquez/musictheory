// vt-check.mjs: which view-transition names a built page carries, with and without reduced motion (the home page's doors
// morph into them). usage: node vt-check.mjs <chrome> <base url>   (serve the tree with tools/serve_range.py)
import { chromium } from 'playwright-core';
const [exe, base] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe });
for (const rm of ['no-preference', 'reduce']) {
  const ctx = await b.newContext({ reducedMotion: rm });
  for (const u of ['atlas/index.html', 'showcase/index.html']) {
    const p = await ctx.newPage();
    await p.goto(base + u, { waitUntil: 'load' }); await p.waitForTimeout(2500);
    const r = await p.evaluate(() => {
      const names = [...document.querySelectorAll('*')].map(e => [e.tagName + '.' + e.className, getComputedStyle(e).viewTransitionName]).filter(x => x[1] && x[1] !== 'none');
      const rules = [...document.styleSheets].flatMap(s => { try { return [...s.cssRules].map(r => r.cssText) } catch (e) { return [] } }).filter(t => /view-transition/.test(t) && /@/.test(t));
      return { names, rules: rules.slice(0, 4) };
    });
    console.log(rm, u, JSON.stringify(r).slice(0, 600));
  }
}
await b.close();

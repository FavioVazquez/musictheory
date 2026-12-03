// modules-check.mjs: drive the ListeningGuide demo page headless: play, check sync, take screenshots.
// usage: node modules-check.mjs <demo page url> <shots dir>
import { chromium } from 'playwright-core';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const exe = path.join(here, '..', '.browsers', 'chromium_headless_shell-1254', 'chrome-headless-shell-linux64', 'chrome-headless-shell');
const [url, shots] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const report = {};
for (const [name, opts, at] of [['guide-light', { width: 1440, height: 1300, theme: 'light' }, 20000], ['guide-dark', { width: 1440, height: 1300, theme: 'dark' }, 45000], ['guide-mobile', { width: 390, height: 1600, theme: 'light' }, 30000]]) {
  const ctx = await browser.newContext({ viewport: { width: opts.width, height: opts.height }, colorScheme: opts.theme });
  const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(String(e)));
  await page.goto(url, { waitUntil: 'load' }); await page.waitForTimeout(2500);
  const r = await page.evaluate(async at => {
    const g = window.__guides[0], wait = ms => new Promise(r => setTimeout(r, ms));
    g.seek(at); await g.play(); await wait(3000);
    const out = { guides: window.__guides.length, t: Math.round(g.time), lit: document.querySelectorAll('.sm-lg-scorebox g.note.on').length,
      now: document.querySelector('.sm-lg-now-sec').textContent, segOn: document.querySelectorAll('.sm-lg .sm-lg-seg.on').length,
      svg: !!document.querySelector('.sm-lg-scorebox svg'), listOn: document.querySelectorAll('.sm-lg-list li.on').length,
      waveDrawn: (() => { const c = document.querySelector('.sm-lg-wave'); return c && c.width > 0; })(),
      // a section row next to a note row at the same time is a doubled row (they should share one)
      doubled: [...document.querySelectorAll('.sm-lg-list')].reduce((n, L) => { const li = [...L.children]; return n + li.filter((x, i) => i && x.classList.contains('is-mom') && li[i - 1].classList.contains('is-sec') && x.querySelector('.sm-lg-ts').textContent === li[i - 1].querySelector('.sm-lg-ts').textContent).length; }, 0) };
    const n1 = [...document.querySelectorAll('.sm-lg-scorebox g.note.on')].map(e => e.dataset.id).join(); await wait(700);
    out.litMoves = [...document.querySelectorAll('.sm-lg-scorebox g.note.on')].map(e => e.dataset.id).join() !== n1;
    return out;
  }, at);
  r.errors = errs; report[name] = r;
  await page.screenshot({ path: path.join(shots, name + '.png') });
  await ctx.close();
}
console.log(JSON.stringify(report, null, 1));
await browser.close();

// explorer-check.mjs: drive the InstrumentExplorer on the modules demo page headless; screenshots.
// usage: node explorer-check.mjs <demo page url> <shots dir>
import { chromium } from 'playwright-core';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const exe = path.join(here, '..', '.browsers', 'chromium_headless_shell-1254', 'chrome-headless-shell-linux64', 'chrome-headless-shell');
const [url, shots] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const report = {};
for (const [name, w, hgt, theme] of [['explorer-light', 1440, 1500, 'light'], ['explorer-dark', 1440, 1500, 'dark'], ['explorer-mobile', 390, 1700, 'light']]) {
  const ctx = await browser.newContext({ viewport: { width: w, height: hgt }, colorScheme: theme });
  const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(String(e)));
  await page.goto(url, { waitUntil: 'load' }); await page.waitForTimeout(2000);
  report[name] = await page.evaluate(async () => {
    const wait = ms => new Promise(r => setTimeout(r, ms));
    const ex = document.getElementById('explorer'); ex.scrollIntoView();
    const band = [...ex.querySelectorAll('.sm-ie-btn')].find(b => b.textContent === 'Play the band');
    band.click(); await wait(6000);
    const lit1 = [...ex.querySelectorAll('.sm-ie-chord')].findIndex(c => c.classList.contains('on')); await wait(1600);
    const lit2 = [...ex.querySelectorAll('.sm-ie-chord')].findIndex(c => c.classList.contains('on'));
    const r = { cards: ex.querySelectorAll('.sm-ie-card').length, groups: [...ex.querySelectorAll('.sm-ie-group-h')].map(x => x.textContent),
      bandBtn: band.textContent, chordMoves: lit1 >= 0 && lit2 >= 0 && lit1 !== lit2, chips: ex.querySelectorAll('.sm-ie-chip.on').length,
      rangeKeys: ex.querySelectorAll('.sm-ie-range span.in').length, pads: ex.querySelectorAll('.sm-ie-pad').length, samplesLoaded: Object.keys(window.__studioSamples || {}).length };
    const demo = ex.querySelector('#sm-ie-cornet .sm-ie-btn.primary'); demo.click(); await wait(2500); r.demoBtn = demo.textContent; r.bandAfter = band.textContent;
    window.__explorer.stop(); ex.querySelector('.sm-ie-ens').scrollIntoView(); return r;
  });
  report[name].errors = errs;
  await page.screenshot({ path: path.join(shots, name + '.png') });
  await ctx.close();
}
console.log(JSON.stringify(report, null, 1));
await browser.close();

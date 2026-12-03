process.on('unhandledRejection', e => { console.log('unhandled', String(e).slice(0, 300)); });
process.on('exit', c => console.log('exit', c));
// thumbs.mjs: thumbnails of site pages for the home page (studio home).
// usage: node thumbs.mjs <out dir> key=url [key=url ...]   -> <out dir>/<key>.jpg (1280x800 view, saved at 640x400)
import { chromium } from 'playwright-core';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const exe = path.join(here, '..', '.browsers', 'chromium_headless_shell-1254', 'chrome-headless-shell-linux64', 'chrome-headless-shell');
const [outDir, ...jobs] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME || exe });
for (const theme of ['light']) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 0.5, colorScheme: theme, reducedMotion: 'reduce' });
  for (const j of jobs) {
    const k = j.indexOf('='), key = j.slice(0, k), url = j.slice(k + 1);
    const page = await ctx.newPage();
    try {
      await page.goto(url, { waitUntil: 'load', timeout: 60000 });
      await page.waitForTimeout(2200);
      const hash = url.includes('#') ? url.slice(url.indexOf('#') + 1) : '';
      if (hash) { await page.evaluate(id => { const e = document.getElementById(id); if (e) e.scrollIntoView(); }, hash); await page.waitForTimeout(900); }
      await page.screenshot({ path: path.join(outDir, `${key}.jpg`), type: 'jpeg', quality: 82 });
      console.log('ok', key);
    } catch (e) { console.log('failed', key, String(e).slice(0, 120)); }
    await page.close().catch(e => console.log('close failed', key, String(e).slice(0, 120)));
  }
}
await browser.close();
console.log('done', jobs.length);

// Screenshot local files with headless Chromium (puppeteer-core from design/node_modules).
//   CHROME_PATH=<chromium> node design/scripts/shoot.mjs <file> <out.png> [--w 1440] [--h 900] [--full] [--mode dark] [--dpr 1]
// Several jobs at once: pass a JSON list instead: node shoot.mjs --jobs jobs.json
// A job may also carry "url" (instead of "file"), "scroll" (px), "click" (CSS selector), "wait" (ms), "keys" (list),
// and "log": true to print the page's console and failed requests.
import puppeteer from 'puppeteer-core';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const a = process.argv.slice(2);
let jobs;
if (a[0] === '--jobs') jobs = JSON.parse(readFileSync(a[1], 'utf8'));
else {
  const o = { file: a[0], out: a[1] };
  for (let i = 2; i < a.length; i++) {
    const k = a[i].replace(/^--/, '');
    if (k === 'full') o.full = true; else o[k] = a[++i];
  }
  jobs = [o];
}
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'] });
const page = await browser.newPage();
let logging = false;
page.on('console', (m) => { if (logging) console.error(`console.${m.type()}: ${m.text()}`); });
page.on('pageerror', (e) => console.error(`pageerror: ${e.message}`));
page.on('requestfailed', (r) => { if (logging) console.error(`failed: ${r.url()} ${r.failure()?.errorText}`); });
for (const j of jobs) {
  logging = !!j.log;
  await page.setViewport({ width: +(j.w || 1440), height: +(j.h || 900), deviceScaleFactor: +(j.dpr || 1) });
  await page.emulateMediaFeatures([{ name: 'prefers-color-scheme', value: j.mode === 'dark' ? 'dark' : 'light' }, { name: 'prefers-reduced-motion', value: j.reduce ? 'reduce' : 'no-preference' }]);
  const target = j.url || pathToFileURL(resolve(j.file)).href;
  if (page.url() !== target || !j.keep) await page.goto(target, { waitUntil: 'networkidle0', timeout: 60000 });
  await page.evaluate((mode) => { if (mode) document.documentElement.dataset.mode = mode; }, j.mode || null);
  await page.evaluate(() => document.fonts.ready);
  await new Promise((r) => setTimeout(r, 150));
  if (j.before) await new Promise((r) => setTimeout(r, +j.before));
  if (j.scroll != null) { await page.evaluate((y) => window.scrollTo(0, y), +j.scroll); await new Promise((r) => setTimeout(r, 300)); }
  if (j.click) { await page.click(j.click); }
  for (const k of j.keys || []) await page.keyboard.press(k);
  if (j.wait) await new Promise((r) => setTimeout(r, +j.wait));
  if (j.eval) console.error(`eval: ${JSON.stringify(await page.evaluate(j.eval))}`);
  await page.screenshot({ path: j.out, fullPage: !!j.full });
  console.error(`shot ${j.out}`);
}
await browser.close();

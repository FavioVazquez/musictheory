// panel-check.mjs: drive one rater page end to end in headless Chromium, with the network blocked.
// usage: node panel-check.mjs <raters/R01/index.html> <shots dir> [--items N]
// Checks: no request leaves file://, every audio file loads and plays, answers survive a reload, the saved file
// holds every answer. Writes intro / item / final / thanks screenshots in light, dark and mobile.
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const exe = path.join(here, '..', '.browsers', 'chromium_headless_shell-1254', 'chrome-headless-shell-linux64', 'chrome-headless-shell');
const [pagePath, shots] = process.argv.slice(2);
const url = pathToFileURL(path.resolve(pagePath)).href;
fs.mkdirSync(shots, { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME || exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const fail = [];
const offsite = [];

async function ctxFor(theme, mobile) {
  const ctx = await browser.newContext(mobile
    ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, colorScheme: theme, acceptDownloads: true }
    : { viewport: { width: 1200, height: 860 }, colorScheme: theme, acceptDownloads: true });
  await ctx.route('**/*', r => { const u = r.request().url(); if (!u.startsWith('file:') && !u.startsWith('blob:') && !u.startsWith('data:')) { offsite.push(u); return r.abort(); } return r.continue(); });
  const page = await ctx.newPage();
  page.on('pageerror', e => fail.push('pageerror: ' + e));
  page.on('console', m => { if (m.type() === 'error') fail.push('console: ' + m.text()); });
  return { ctx, page };
}

async function listen(page) {  // jump near the end and play through, so "ended" fires
  await page.evaluate(() => new Promise(res => {
    const a = document.getElementById('audio');
    const go = () => { a.currentTime = Math.max(0, a.duration - 0.3); a.play().then(() => {}, () => {}); };
    a.addEventListener('ended', () => res(), { once: true });
    if (a.readyState >= 1) go(); else a.addEventListener('loadedmetadata', go, { once: true });
    setTimeout(res, 8000);
  }));
}

// full run, light desktop
{
  const { ctx, page } = await ctxFor('light', false);
  await page.goto(url, { waitUntil: 'load' });
  await page.screenshot({ path: `${shots}/intro-light.png`, fullPage: true });
  const n = await page.evaluate(() => JSON.parse(document.getElementById('data').textContent).items.length);
  await page.click('#start');
  // an answer without listening is refused
  await page.fill('#year', '1800');
  await page.click('#next');
  if (!(await page.isVisible('#listenerr'))) fail.push('went on without listening');
  const durations = [];
  for (let i = 0; i < n; i++) {
    const d = await page.evaluate(() => new Promise(res => {
      const a = document.getElementById('audio');
      if (a.readyState >= 1) return res(a.duration);
      a.addEventListener('loadedmetadata', () => res(a.duration), { once: true });
      a.addEventListener('error', () => res(-1), { once: true });
      setTimeout(() => res(-2), 5000);
    }));
    durations.push(d);
    if (!(d > 0)) fail.push(`item ${i + 1}: audio did not load (${d})`);
    if (i === 1) {
      await page.evaluate(() => { const a = document.getElementById('audio'); a.currentTime = Math.min(6, a.duration / 3); });
      await page.fill('#year', '1777'); await page.fill('#text', 'a slow tune in two voices, quiet');
      await page.screenshot({ path: `${shots}/item-light.png`, fullPage: true });
    }
    await listen(page);
    await page.fill('#year', String(1500 + i));
    await page.fill('#text', `answer ${i + 1}`);
    if (i === 2) {  // reload mid-way: answers and position survive
      await page.reload({ waitUntil: 'load' });
      if ((await page.textContent('#start')).indexOf('Continue') < 0) fail.push('no "continue" after reload');
      await page.click('#start');
      if ((await page.inputValue('#year')) !== String(1500 + i)) fail.push('year lost on reload');
    }
    await page.click('#next');
  }
  if (!(await page.isVisible('#final'))) fail.push('final question not shown');
  await page.fill('#about', 'how people hear old music');
  await page.screenshot({ path: `${shots}/final-light.png`, fullPage: true });
  const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#finish')]);
  const file = path.join(shots, dl.suggestedFilename());
  await dl.saveAs(file);
  await page.screenshot({ path: `${shots}/thanks-light.png`, fullPage: true });
  const ans = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (ans.items.length !== n) fail.push('saved file has the wrong number of items');
  ans.items.forEach((it, i) => { if (it.year !== 1500 + i || it.text !== `answer ${i + 1}` || !it.ended) fail.push(`item ${i + 1} saved wrong: ${JSON.stringify(it)}`); });
  if (!ans.complete || ans.about !== 'how people hear old music') fail.push('final answer or complete flag wrong');
  console.log(`items ${n}; audio durations ${Math.min(...durations).toFixed(1)}-${Math.max(...durations).toFixed(1)} s; saved ${dl.suggestedFilename()}`);
  await ctx.close();
}
// dark and mobile views
for (const [theme, mobile, tag] of [['dark', false, 'dark'], ['light', true, 'mobile'], ['dark', true, 'mobile-dark']]) {
  const { ctx, page } = await ctxFor(theme, mobile);
  await page.goto(url, { waitUntil: 'load' });
  await page.screenshot({ path: `${shots}/intro-${tag}.png`, fullPage: true });
  await page.click('#start');
  await page.waitForTimeout(300);
  await page.evaluate(() => { const a = document.getElementById('audio'); a.currentTime = Math.min(6, (a.duration || 12) / 3); });
  await page.fill('#year', '1777'); await page.fill('#text', 'a slow tune in two voices, quiet');
  await page.waitForTimeout(300);
  await page.screenshot({ path: `${shots}/item-${tag}.png`, fullPage: true });
  await ctx.close();
}
await browser.close();
if (offsite.length) fail.push('requests left file://: ' + offsite.join(', '));
console.log(fail.length ? 'FAIL\n' + fail.join('\n') : 'ok: no network, all audio loads, answers saved and restored');
process.exit(fail.length ? 1 : 0);

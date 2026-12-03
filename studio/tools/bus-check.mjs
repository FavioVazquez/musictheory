// bus-check.mjs: the page's sound bus (sound.js) in a modules demo: one sound at a time across modules (a guide, then
// the instrument explorer: the guide fades out), M mutes and persists, a hidden tab mutes and returning restores.
// usage: node bus-check.mjs <chrome> <demo base url>
import { chromium } from 'playwright-core';
const [exe, base] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(1000);
await (await p.$('.sm-lg .sm-lg-ring')).click(); await p.waitForTimeout(800);
const guidePlaying = await p.evaluate(() => !document.querySelector('.sm-lg audio').paused);
const exBtn = await p.$('.sm-ie button.sm-ie-btn');
let guideAfterExplorer = null;
if (exBtn) { await exBtn.click(); await p.waitForTimeout(600); guideAfterExplorer = await p.evaluate(() => document.querySelector('.sm-lg audio').paused ? 'paused' : 'playing'); }
await p.keyboard.press('m'); await p.waitForTimeout(150);
const afterM = await p.evaluate(() => ({ level: MTSound.level(), stored: localStorage.getItem('mt-muted'), label: document.querySelector('.mt-sound-mute')?.textContent || null }));
await p.keyboard.press('m'); await p.waitForTimeout(100);
const hide = await p.evaluate(async () => {
  Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange'));
  const hidden = MTSound.level();
  Object.defineProperty(document, 'hidden', { configurable: true, get: () => false }); document.dispatchEvent(new Event('visibilitychange'));
  return { hidden, back: MTSound.level() };
});
console.log(JSON.stringify({ guidePlaying, guideAfterExplorer, afterM, hide, errors: errs }));
await b.close();

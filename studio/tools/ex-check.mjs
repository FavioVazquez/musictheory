// ex-check.mjs: the Experiment landing in a built public tree: the first screen and its action, the ten samples
// (stepping with the arrows), the side by side (both scores and both note plots loaded), and one Play.
// usage: node ex-check.mjs <chrome> <base url> [desktop|720|phone] [screenshot dir]
import { chromium } from 'playwright-core';
const [exe, base, mode = 'desktop', shots] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const vp = mode === 'phone' ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { viewport: mode === '720' ? { width: 1280, height: 720 } : { width: 1440, height: 900 } };
const p = await (await b.newContext(vp)).newPage();
const errs = []; p.on('pageerror', e => errs.push(String(e)));
const t0 = Date.now();
await p.goto(base + 'experiment/index.html', { waitUntil: 'load' }); await p.waitForTimeout(1500);
const first = await p.evaluate(() => { const r = q => { const e = document.querySelector(q); if (!e) return null; const b = e.getBoundingClientRect(); return { top: Math.round(b.top), bottom: Math.round(b.bottom) }; }; return { vh: innerHeight, h1: r('.q h1'), go: r('.go'), goText: document.querySelector('.go')?.textContent }; });
if (shots) await p.screenshot({ path: `${shots}/ex-${mode}-first.png` });
await p.click('.go'); await p.waitForTimeout(2500);
const s4 = await p.evaluate(() => ({ step: document.querySelector('.step span')?.textContent, ends: document.querySelectorAll('.ends button').length, cur: document.querySelector('.ends button[aria-current="true"]')?.textContent,
  label: document.querySelector('.lab')?.textContent, notaL: !!document.querySelectorAll('.notation')[0]?.querySelector('svg'), notaM: !!document.querySelectorAll('.notation')[1]?.querySelector('svg') }));
if (shots) await p.screenshot({ path: `${shots}/ex-${mode}-wrote.png` });
await p.keyboard.press('ArrowRight'); await p.waitForTimeout(400); await p.keyboard.press('ArrowRight'); await p.waitForTimeout(1500);
const stepped = await p.evaluate(() => document.querySelector('.step span').textContent);
const rings = await p.$$('.sbs .ring');
await rings[1].click(); await p.waitForTimeout(3000);
const played = await p.evaluate(() => ({ now: Math.round(window.__exDebug.now), ring: document.querySelectorAll('.sbs .ring')[1].textContent, lit: document.querySelectorAll('.notation g.note.on').length }));
await p.locator('.sbs').scrollIntoViewIfNeeded();
if (shots) await p.screenshot({ path: `${shots}/ex-${mode}-sbs.png` });
console.log(JSON.stringify({ mode, load_ms: Date.now() - t0, first, s4, stepped, played, errors: errs }, null, 1));
await b.close();

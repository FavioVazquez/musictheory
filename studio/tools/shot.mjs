// shot.mjs: headless screenshots of a studio page.
// usage: node shot.mjs <page.html|url> <out.png> [--theme light|dark] [--width 1440] [--height 900] [--full] [--eval "js"] [--wait ms]
//        [--hash /p/<id>] [--press Space,ArrowRight] [--reduced-motion] [--after ms]
import { chromium } from 'playwright-core';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const exe = path.join(here, '..', '.browsers', 'chromium_headless_shell-1254', 'chrome-headless-shell-linux64', 'chrome-headless-shell');
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const [page_, out] = args;
const theme = opt('--theme', 'light');
const width = +opt('--width', 1440), height = +opt('--height', 900);
const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME || exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const ctx = await browser.newContext({ viewport: { width, height }, colorScheme: theme, deviceScaleFactor: +opt('--scale', 1), reducedMotion: args.includes('--reduced-motion') ? 'reduce' : 'no-preference' });
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', e => errors.push(String(e)));
page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
const url = /^[a-z]+:/.test(page_) ? page_ : pathToFileURL(path.resolve(page_)).href;
await page.goto(url + (opt('--hash', '') ? '#' + opt('--hash', '') : ''), { waitUntil: 'load' });
await page.waitForTimeout(+opt('--wait', 600));
for (const k of (opt('--press', '') || '').split(',').filter(Boolean)) { await page.keyboard.press(k); await page.waitForTimeout(400); }
const ev = opt('--eval', '');
if (ev) { const r = await page.evaluate(ev); if (r !== undefined) console.log('eval:', JSON.stringify(r)); await page.waitForTimeout(+opt('--after', 800)); }
await page.screenshot({ path: out, fullPage: args.includes('--full') });
console.log(errors.length ? 'page errors:\n' + errors.join('\n') : 'no page errors');
await browser.close();

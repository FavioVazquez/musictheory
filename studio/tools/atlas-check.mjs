// atlas-check.mjs: open atlas pieces in headless Chromium and report whether each engraves and plays.
// usage: node atlas-check.mjs <base url> <picks.json> [--public]
import { chromium } from 'playwright-core';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const exe = path.join(here, '..', '.browsers', 'chromium_headless_shell-1254', 'chrome-headless-shell-linux64', 'chrome-headless-shell');
const [base, picksFile, flag] = process.argv.slice(2);
const picks = JSON.parse(fs.readFileSync(picksFile, 'utf8'));
const browser = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const page = await (await browser.newContext({ viewport: { width: 1440, height: 1000 } })).newPage();
const errors = []; page.on('pageerror', e => errors.push(String(e)));
await page.goto(base + 'index.html', { waitUntil: 'load' }); await page.waitForTimeout(1500);
const check = async (i, play) => page.evaluate(async ([i, play]) => {
  window.__atlasDebug.openPiece(i);
  const t0 = performance.now();
  while (performance.now() - t0 < 30000) {
    const svg = document.querySelector('.score svg'), msg = document.querySelector('.score .msg');
    if (svg || (msg && !/Engraving/.test(msg.textContent))) break;
    await new Promise(r => setTimeout(r, 200));
  }
  const svg = document.querySelector('.score svg'), btn = document.querySelector('.play');
  const r = { i, svg: !!svg, notes: svg ? svg.querySelectorAll('g.note').length : 0, msg: (document.querySelector('.score .msg') || {}).textContent || '', playHidden: !!(btn && btn.hidden), abcHidden: !!document.querySelector('.dr-sec[hidden]') };
  if (play && btn && !btn.disabled && !btn.hidden) { btn.click(); await new Promise(r => setTimeout(r, 3500)); r.lit = document.querySelectorAll('.score g.note.on').length; r.prog = (document.querySelector('.prog i') || {}).style?.width; btn.click(); }
  return r;
}, [i, play]);
const out = [];
if (flag === '--public') { out.push({ kind: 'restricted', ...(await check(picks.restricted, false)) }); out.push({ kind: 'open', ...(await check(picks.open, true)) }); }
else {
  for (const [k, i] of picks.by_source.entries()) out.push({ kind: 'source', ...(await check(i, k < 3)) });
  for (const i of picks.fails) out.push({ kind: 'failed-engrave', ...(await check(i, false)) });
}
console.log(JSON.stringify(out));
console.log(errors.length ? 'page errors: ' + errors.join(' | ') : 'no page errors');
await browser.close();

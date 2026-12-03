// Jury references, read-only: open a public award site in headless Chromium, take a screenshot and a short scroll
// frame sequence. No logins, no form submissions, no clicks on consent banners, nothing downloaded beyond the page.
// Output goes to a git-ignored folder (jury/captures/) and is never published (owner's rule, 2026-11-24).
//   node tools/refs.mjs <out dir> <name=url> [<name=url> ...]
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { chromium } from 'playwright-core';

const [out, ...targets] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const GPU = process.env.REFS_GPU === '1';
// in the browser's own scope, with an empty font cache folder (director, 2026-11-26: Chromium's bundled fontconfig read stale
// files in ~/.cache/fontconfig, so new fonts did not draw)
const xdg = fs.mkdtempSync(path.join(os.tmpdir(), 'hero-xdg-'));
process.on('exit', () => fs.rmSync(xdg, { recursive: true, force: true }));
const browser = await chromium.launch({ env: { ...process.env, DBUS_SESSION_BUS_ADDRESS: 'disabled:', XDG_CACHE_HOME: xdg }, executablePath: process.env.CHROME, args: GPU ? ['--use-angle=gl-egl', '--ignore-gpu-blocklist', '--enable-gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const rep = [];
for (const t of targets) {
  const [name, url] = t.split('=');
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, acceptDownloads: false });
  const page = await ctx.newPage();
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForTimeout(7000);
    await page.screenshot({ path: path.join(out, `${name}-00.png`) });
    for (let i = 1; i <= 12; i++) { await page.mouse.move(720, 450); await page.mouse.wheel(0, 260); await page.waitForTimeout(330); await page.screenshot({ path: path.join(out, `${name}-${String(i).padStart(2, '0')}.png`) }); }
    rep.push({ name, url, ok: true, frames: 13 });
  } catch (e) { rep.push({ name, url, ok: false, err: String(e).slice(0, 200) }); }
  await ctx.close();
}
await browser.close();
fs.writeFileSync(path.join(out, `refs-${Date.now()}.json`), JSON.stringify(rep, null, 1));
console.log(JSON.stringify(rep));

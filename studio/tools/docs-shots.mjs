// docs-shots.mjs: the README screenshots, taken from the PUBLIC site build, plus docs/shots.json (file -> the piece
// ids it shows), which the release export requires beside any screenshot it ships (every listed piece must be open).
// usage: node docs-shots.mjs <base url of out-public/> <plan.json> <docs dir>
import { chromium } from 'playwright-core';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const exe = path.join(here, '..', '.browsers', 'chromium_headless_shell-1254', 'chrome-headless-shell-linux64', 'chrome-headless-shell');
const [base, planFile, outDir] = process.argv.slice(2);
const plan = JSON.parse(fs.readFileSync(planFile, 'utf8'));
const browser = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const shots = {}, errors = [];
for (const s of plan.shots) {
  const ctx = await browser.newContext({ viewport: { width: s.width || 1200, height: s.height || 750 }, colorScheme: s.theme || 'light', deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push(`${s.file}: ${e}`));
  await page.goto(base + s.url, { waitUntil: 'load' });
  await page.waitForTimeout(s.wait || 1800);
  if (s.eval) { await page.evaluate(s.eval); await page.waitForTimeout(s.after || 1200); }
  await page.screenshot({ path: path.join(outDir, s.file) });
  shots[s.file] = s.ids || [];
  console.log('ok', s.file, (s.ids || []).length, 'pieces');
  await ctx.close();
}
// the release contract (release/scrub.yaml screenshots): a flat map, file -> the piece ids it shows ([] for none)
fs.writeFileSync(path.join(outDir, 'shots.json'), JSON.stringify(shots, null, 1) + '\n');
console.log(errors.length ? 'page errors: ' + errors.join(' | ') : 'no page errors');
await browser.close();

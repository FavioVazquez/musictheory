// Jury frames for a long page (design lane, 2026-11-24): N frames at 1440 x 900, evenly down the whole scroll (the
// same positions as chapter-check's (d)), with the blind-gate mask injected, saved as JPEG for the critics.
//   CHROME_PATH=<chromium> node design/scripts/frames.mjs <url> <out-prefix> <mask.css> [n=12]
// Writes <out-prefix>01.jpg ... <out-prefix>NN.jpg. GPU: hardware GL, as the gate captures.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [url, prefix, maskPath, nArg] = process.argv.slice(2);
const N = +(nArg || 12);
const mask = fs.readFileSync(maskPath, 'utf8');
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const p = await browser.newPage();
await p.setViewport({ width: 1440, height: 900 });
await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 });
await p.evaluate(() => document.fonts && document.fonts.ready);
const H = await p.evaluate(() => document.documentElement.scrollHeight);
for (let y = 0; y < H; y += 700) { await p.evaluate((yy) => scrollTo(0, yy), y); await sleep(120); }
await p.evaluate(() => scrollTo(0, 0)); await sleep(800);
await p.addStyleTag({ content: mask });
const H2 = await p.evaluate(() => document.documentElement.scrollHeight);
for (let i = 0; i < N; i++) {
  const y = Math.round((H2 - 900) * i / (N - 1));
  await p.evaluate((yy) => scrollTo(0, yy), y); await sleep(700);
  await p.screenshot({ path: `${prefix}${String(i + 1).padStart(2, '0')}.jpg`, type: 'jpeg', quality: 88 });
}
console.log(`wrote ${N} frames, page height ${H2}`);
await browser.close();

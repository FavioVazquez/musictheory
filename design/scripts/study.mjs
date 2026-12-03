// Jury study captures (design lane): for internal study only, never committed (design/study/raw/ is git-ignored).
// Per site: the first screen at 1440x900 after load, a sequence of frames while scrolling, and the phone first screen.
//   CHROME_PATH=<chromium> node design/scripts/study.mjs <slug>=<url> [...]
import puppeteer from 'puppeteer-core';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const OUT = join(dirname(fileURLToPath(import.meta.url)), '..', 'study', 'raw');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const log = {};
for (const arg of process.argv.slice(2)) {
  const [slug, url] = arg.split(/=(.+)/);
  const dir = join(OUT, slug); mkdirSync(dir, { recursive: true });
  const page = await browser.newPage();
  page.setDefaultNavigationTimeout(60000);
  const t0 = Date.now(); let bytes = 0, reqs = 0;
  page.on('response', async (r) => { reqs++; try { const l = +(r.headers()['content-length'] || 0); bytes += l; } catch {} });
  try {
    await page.setViewport({ width: 1440, height: 900 });
    await page.goto(url, { waitUntil: 'domcontentloaded' });
    await sleep(1500); await page.screenshot({ path: join(dir, 'f00-1.5s.jpg'), type: 'jpeg', quality: 70 });
    await sleep(3000); await page.screenshot({ path: join(dir, 'f01-4.5s.jpg'), type: 'jpeg', quality: 70 });
    const info = await page.evaluate(() => ({ title: document.title, canvas: document.querySelectorAll('canvas').length, video: document.querySelectorAll('video').length, fonts: [...new Set([...document.querySelectorAll('h1,h2,p,a,button')].slice(0, 60).map((e) => getComputedStyle(e).fontFamily.split(',')[0].replace(/"/g, '')))].slice(0, 6), h: document.documentElement.scrollHeight }));
    for (let i = 1; i <= 10; i++) {
      await page.mouse.wheel({ deltaY: 450 }); await sleep(700);
      await page.screenshot({ path: join(dir, `s${String(i).padStart(2, '0')}.jpg`), type: 'jpeg', quality: 60 });
    }
    await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
    await page.goto(url, { waitUntil: 'domcontentloaded' }); await sleep(4000);
    await page.screenshot({ path: join(dir, 'm00.jpg'), type: 'jpeg', quality: 60 });
    log[slug] = { url, ok: true, seconds: Math.round((Date.now() - t0) / 1000), requests: reqs, kb_declared: Math.round(bytes / 1024), ...info };
  } catch (e) { log[slug] = { url, ok: false, error: String(e).slice(0, 160) }; }
  console.error(slug, log[slug].ok ? 'ok' : log[slug].error);
  await page.close();
}
writeFileSync(join(OUT, `log-${Date.now()}.json`), JSON.stringify(log, null, 1));
await browser.close();

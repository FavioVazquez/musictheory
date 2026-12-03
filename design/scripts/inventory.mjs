// Inventory of a page's interactive controls and a screenshot, to plan usability-task paths (design lane).
//   CHROME_PATH=<chromium> node design/scripts/inventory.mjs <outdir> [--mobile] <url> [<url> ...]
// Writes <outdir>/<slug>[-m].png (viewport) and <slug>[-m]-full.png (full page, capped), and prints one JSON line per
// page: title, scroll height, and each visible link/button/input with its text, role and box.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [out, ...rest] = process.argv.slice(2);
const mobile = rest.includes('--mobile');
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
for (const url of rest.filter((a) => !a.startsWith('--'))) {
  const page = await browser.newPage();
  await page.setViewport(mobile ? { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { width: 1440, height: 900 });
  await page.goto(url, { waitUntil: 'networkidle0', timeout: 120000 });
  await new Promise((r) => setTimeout(r, 2500));
  const slug = new URL(page.url()).pathname.replace(/^\/|\/$/g, '').replace(/[^a-z0-9]+/gi, '_').slice(-60) + (mobile ? '-m' : '');
  await page.screenshot({ path: `${out}/${slug}.png` });
  const info = await page.evaluate(() => {
    const vis = (e) => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0; };
    const els = [...document.querySelectorAll('a,button,input,select,[role=button],[role=slider],[role=tab],audio,summary')].filter(vis);
    return {
      title: document.title, url: location.href, scrollH: document.documentElement.scrollHeight,
      h: [...document.querySelectorAll('h1,h2,h3')].filter(vis).map((e) => e.tagName + ' ' + e.textContent.trim().slice(0, 70)).slice(0, 40),
      controls: els.slice(0, 120).map((e) => { const r = e.getBoundingClientRect(); return { tag: e.tagName.toLowerCase(), text: (e.getAttribute('aria-label') || e.textContent || e.placeholder || e.value || '').trim().replace(/\s+/g, ' ').slice(0, 60), href: e.getAttribute('href') || undefined, x: Math.round(r.x), y: Math.round(r.y + scrollY), w: Math.round(r.width), h: Math.round(r.height) }; }),
    };
  });
  const full = Math.min(info.scrollH, 12000);
  await page.setViewport({ ...page.viewport(), height: mobile ? 844 : 900 });
  await page.screenshot({ path: `${out}/${slug}-full.png`, fullPage: full === info.scrollH, clip: full === info.scrollH ? undefined : { x: 0, y: 0, width: page.viewport().width, height: full } });
  console.log(JSON.stringify({ slug, ...info }));
  await page.close();
}
await browser.close();

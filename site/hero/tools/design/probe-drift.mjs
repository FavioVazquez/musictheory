// scratch probe (design lane, 2026-11-25): HB1 on hero 8f6c4bb, what covers Next after a 20 px drift on the phone?
import puppeteer from 'puppeteer-core';
const b = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const ctx = await b.createBrowserContext(); const p = await ctx.newPage();
await p.setViewport({ width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
await p.goto('http://127.0.0.1:8963/index.html', { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(5000);
const pt = await p.evaluate(() => { const r = [...document.querySelectorAll('button')].find((e) => /^\s*What the model wrote/i.test(e.getAttribute('aria-label') || '')).getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
await p.touchscreen.tap(pt.x, pt.y); await sleep(2500);
for (const d of [0, -20, -60, 20]) {
  if (d) { await p.evaluate((d) => scrollBy(0, d), d); await sleep(1000); }
  const s = await p.evaluate(() => { const n = document.querySelector('button.sp-next'); const r = n.getBoundingClientRect(); const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); const card = n.closest('section, div'); return { y: Math.round(scrollY), next: [r.left, r.top, r.width, r.height].map(Math.round), top: t ? t.tagName + (t.id ? '#' + t.id : '') + '.' + String(t.className).slice(0, 30) : null, onNext: n.contains(t), vis: getComputedStyle(n).visibility, op: getComputedStyle(card).opacity }; });
  console.log('drift', d, JSON.stringify(s));
}
await p.screenshot({ path: process.argv[2] });
await b.close();

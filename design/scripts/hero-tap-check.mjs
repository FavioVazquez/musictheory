// Hero tap check (design lane, 2026-11-25; HC1, HB1): a real tap (touch on the phone, mouse at 1440) at the centre of
// "after 1909" must open "What the model wrote"; then Next must step the samples, also after the page drifts 20 px.
// Logs, per case: what is under the tap point, whether the samples opened, and the label after each Next.
//   CHROME_PATH=<chromium> node design/scripts/hero-tap-check.mjs <page-url> <outfile.json>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const [url, outFile] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const res = [];
for (const w of [390, 1440]) {
  for (const hash of ['', '#at=1899', '#at=1750']) {
    const ctx = await b.createBrowserContext(); const p = await ctx.newPage();
    await p.setViewport(w < 500 ? { width: w, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { width: w, height: 900 });
    await p.goto(url + hash, { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(5000);
    const state = () => p.evaluate(() => {
      const lab = [...document.querySelectorAll('*')].find((e) => /^Sample \d+ of 10$/.test(e.textContent.trim()) && e.children.length === 0);
      const r = lab ? lab.getBoundingClientRect() : null;
      const n = document.querySelector('button.sp-next'); const nr = n && n.getBoundingClientRect();
      const top = nr ? document.elementFromPoint(nr.left + nr.width / 2, nr.top + nr.height / 2) : null;
      return { label: lab ? lab.textContent.trim() : null, labelInView: !!(r && r.bottom > 0 && r.top < innerHeight && r.width > 0), nextOnTop: !!(n && top && n.contains(top)), y: Math.round(scrollY) };
    });
    const pt = await p.evaluate(() => {
      const btn = [...document.querySelectorAll('button')].find((e) => /^\s*What the model wrote/i.test(e.getAttribute('aria-label') || ''));
      const r = btn.getBoundingClientRect(); const x = r.left + r.width / 2, y = r.top + r.height / 2; const t = document.elementFromPoint(x, y);
      return { x, y, onButton: btn.contains(t), top: t ? t.tagName + (t.id ? '#' + t.id : '') + '.' + String(t.className).slice(0, 30) : null };
    });
    if (w < 500) await p.touchscreen.tap(pt.x, pt.y); else await p.mouse.click(pt.x, pt.y);
    await sleep(2500);
    const opened = await state();
    const steps = [];
    for (let k = 1; k <= 3; k++) {
      if (k === 3) { await p.evaluate(() => scrollBy(0, -20)); await sleep(800); } // HB1: an ordinary 20 px drift
      const n = await p.evaluate(() => { const n = document.querySelector('button.sp-next'); const r = n.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
      if (w < 500) await p.touchscreen.tap(n.x, n.y); else await p.mouse.click(n.x, n.y);
      await sleep(2000); steps.push(await state());
    }
    const row = { w, hash: hash || 'top', tapPoint: pt, opened, steps, url: p.url() };
    res.push(row); console.log(JSON.stringify(row));
    await ctx.close();
  }
}
fs.writeFileSync(outFile, JSON.stringify(res, null, 1));
await b.close();

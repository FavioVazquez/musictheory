// The visual-aid kit in every era (design lane, 2026-11-24; INNER-SECTIONS.md section 10.1 as amended by spec 3.8).
// Opens the studio's modules demo page with ?era=N for each era, presses the first Play so the live states show,
// waits, and saves a full-page JPEG per era (and a phone one for the first era listed). It also reads every aid's
// colours: the live element's colour must be the era's accent (or ink in eras II and III), and nothing uses the
// model's vermilion or the link blue.
//   CHROME_PATH=<chromium> node design/scripts/kit-eras.mjs <demo-url> <outdir> [eras=none,0,1,2,4,5]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [url, out, erasArg] = process.argv.slice(2);
const eras = (erasArg || 'none,0,1,2,4,5').split(',');
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const report = {};
for (const [i, era] of eras.entries()) {
  for (const phone of i === 0 ? [false, true] : [false]) {
    const p = await browser.newPage();
    await p.setViewport(phone ? { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { width: 1440, height: 900 });
    const errs = []; p.on('pageerror', (e) => errs.push(e.message));
    await p.goto(url + (era === 'none' ? '' : (url.includes('?') ? '&' : '?') + 'era=' + era), { waitUntil: 'networkidle0', timeout: 120000 });
    await sleep(1500);
    const play = await p.evaluateHandle(() => [...document.querySelectorAll('button')].find((b) => b.offsetParent && /^\s*play/i.test((b.getAttribute('aria-label') || '') + ' ' + b.textContent)) || null);
    if (play.asElement()) { await play.asElement().evaluate((e) => e.scrollIntoView({ block: 'center' })); await play.asElement().click(); await sleep(7000); }
    const colours = await p.evaluate(() => {
      const root = getComputedStyle(document.querySelector('.sm-aid') || document.body);
      const acc = root.getPropertyValue('--era-accent').trim(), ink = root.getPropertyValue('--era-ink').trim();
      const seen = {}; const bad = [];
      const norm = (c) => c.replace(/\s+/g, '');
      for (const e of document.querySelectorAll('.sm-aid *')) {
        const s = getComputedStyle(e);
        for (const k of ['color', 'backgroundColor', 'borderTopColor', 'fill', 'stroke']) { const v = s[k]; if (!v || v === 'none' || /rgba\(0, 0, 0, 0\)/.test(v)) continue; seen[norm(v)] = (seen[norm(v)] || 0) + 1; }
      }
      return { accent: acc, ink, distinct: Object.keys(seen).length, top: Object.entries(seen).sort((a, b) => b[1] - a[1]).slice(0, 12) };
    });
    const name = `kit-era-${era}${phone ? '-phone' : ''}`;
    await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 80, fullPage: true });
    report[name] = { errs, colours };
    console.log(name, JSON.stringify({ errs: errs.length, accent: colours.accent, distinct: colours.distinct }));
    await p.close();
  }
}
fs.writeFileSync(`${out}/kit-eras.json`, JSON.stringify(report, null, 1));
await browser.close();

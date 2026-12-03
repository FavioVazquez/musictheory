// Hero HD states in both render tiers, settled (design lane, 2026-11-26; director: re-gate hero 4904c9f on the HD
// states of the 6c0e1f0 sheet, both tiers, by the settle method). Each case is w:kind:arg
//   w:stop:N     load, let it start (6.5 s), scroll to y = N * innerHeight / 2 (as qa-states does)
//   w:at:YEAR    load index.html#at=YEAR
//   w:sample:K   load, tap (390) or click (1440) "What the model wrote", then Next K-1 times, 1.5 s apart
//   w:drift:D    sample 1, then scrollBy(0, D)
// The GL tier is the page's own choice with the GPU on; 2D is forced with ?tier=2d. After the action, a frame is shot
// every second; the state counts as settled once two frames a second apart differ in under 0.4% of pixels (> 24
// levels), at 4 s at the earliest, 10 s at the latest; the last frame is kept. index.json records the tier the page
// took, the settle time and the last frame-to-frame change.
//   CHROME_PATH=<chromium> node hero-hd-shots.mjs <base url> <out dir> <tiers, e.g. gl,2d> <case> ...
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const [base, out, tiersArg, ...cases] = process.argv.slice(2);
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const b = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const diff = async (p, a, c) => p.evaluate(async (a, c) => {
  const load = (s) => new Promise((r) => { const i = new Image(); i.onload = () => r(i); i.src = 'data:image/png;base64,' + s; });
  const [x, y] = await Promise.all([load(a), load(c)]);
  const cv = new OffscreenCanvas(x.width, x.height), g = cv.getContext('2d');
  g.drawImage(x, 0, 0); const d1 = g.getImageData(0, 0, x.width, x.height).data;
  g.drawImage(y, 0, 0); const d2 = g.getImageData(0, 0, x.width, x.height).data;
  let n = 0; for (let i = 0; i < d1.length; i += 4) if (Math.max(Math.abs(d1[i] - d2[i]), Math.abs(d1[i + 1] - d2[i + 1]), Math.abs(d1[i + 2] - d2[i + 2])) > 24) n++;
  return n / (d1.length / 4);
}, a, c);
const index = [];
for (const tier of tiersArg.split(',')) {
  fs.mkdirSync(`${out}/${tier}`, { recursive: true });
  for (const cs of cases) {
    const [ws, kind, arg] = cs.split(':'); const w = +ws; const mobile = w < 500;
    const name = `${w}-${kind}-${kind === 'stop' ? String(arg).padStart(3, '0') : String(arg).padStart(2, '0')}`;
    const ctx = await b.createBrowserContext(); const p = await ctx.newPage();
    await p.setViewport(mobile ? { width: w, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { width: w, height: 900 });
    const q = tier === '2d' ? '?tier=2d' : '';
    let err = null;
    try {
      await p.goto(`${base}/index.html${q}${kind === 'at' ? '#at=' + arg : ''}`, { waitUntil: 'load', timeout: 120000 });
      await sleep(6500);
      if (kind === 'stop') await p.evaluate((s) => scrollTo(0, s * innerHeight / 2), +arg);
      if (kind === 'sample' || kind === 'drift') {
        const pt = await p.evaluate(() => { const e = [...document.querySelectorAll('button')].find((e) => /^\s*What the model wrote/i.test(e.getAttribute('aria-label') || '')); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
        if (!pt) throw new Error('no "What the model wrote" button');
        if (mobile) await p.touchscreen.tap(pt.x, pt.y); else await p.mouse.click(pt.x, pt.y);
        await sleep(1500);
        for (let k = 1; k < (kind === 'sample' ? +arg : 1); k++) { await p.evaluate(() => document.querySelector('button.sp-next').click()); await sleep(1500); }
        if (kind === 'drift') { await p.evaluate((d) => scrollBy(0, d), +arg); }
      }
    } catch (e) { err = String(e).slice(0, 200); }
    let prev = null, t = 0, change = null, shot = null;
    for (t = 1; t <= 10; t++) {
      await sleep(1000);
      shot = await p.screenshot({ encoding: 'base64' });
      if (prev) { change = await diff(p, prev, shot); if (t >= 4 && change < 0.004) break; }
      prev = shot;
    }
    if (t > 10) t = 10;
    const file = `${out}/${tier}/${name}.png`;
    fs.writeFileSync(file, Buffer.from(shot, 'base64'));
    const meta = await p.evaluate(() => ({ tier: document.documentElement.dataset.tier, y: Math.round(scrollY) })).catch(() => ({}));
    const rec = { name, want: tier, ...meta, w, settled_s: t, last_change: change == null ? null : +change.toFixed(4), file, err };
    index.push(rec); console.log(JSON.stringify(rec));
    await ctx.close();
  }
}
fs.writeFileSync(`${out}/index.json`, JSON.stringify(index, null, 1));
await b.close();

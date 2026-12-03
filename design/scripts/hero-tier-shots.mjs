// Hero states in both render tiers (design lane, 2026-11-25; director: the hero's GL-tier suite found 48 ribbon-contrast
// hits on 6c0e1f0 that 2D-tier captures cannot reach). Takes the hero's own state list (its tools/lines.json: name, w,
// h, mobile, query, steps), keeps the states whose name matches a regex, and for each one, in each tier, loads the page,
// replays the state's own navigation steps (wait, clickAt, short eval such as a scroll) up to its first check step, and
// shoots. The GL tier is the page's own choice with the GPU on (the L40S); the 2D tier is forced with ?tier=2d. Each
// shot records the tier the page actually took (html[data-tier]) and the ribbon's box (nav.ribbon), for the contrast pass.
//   CHROME_PATH=<chromium> node hero-tier-shots.mjs <base url> <lines.json> <out dir> [name regex] [tiers, e.g. gl,2d]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const [base, plan, out, re = '.', tiersArg = 'gl,2d'] = process.argv.slice(2);
const states = JSON.parse(fs.readFileSync(plan, 'utf8')).filter((s) => new RegExp(re).test(s.name));
const tiers = tiersArg.split(',');
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const b = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const index = [];
for (const tier of tiers) {
  fs.mkdirSync(`${out}/${tier}`, { recursive: true });
  for (const s of states) {
    const ctx = await b.createBrowserContext(); const p = await ctx.newPage();
    await p.setViewport(s.mobile ? { width: s.w, height: s.h, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { width: s.w, height: s.h });
    const q = tier === '2d' ? '?tier=2d' : '';
    const url = `${base}/index.html${q}${s.query || ''}`;
    let err = null;
    try {
      await p.goto(url, { waitUntil: 'load', timeout: 120000 });
      for (const st of s.steps) {
        const [k, v] = Object.entries(st)[0];
        if (k === 'shot' || (k === 'eval' && (String(v).length > 300 || /__lcStep|document\.title/.test(v)))) break;  // the hero's check steps start here
        if (k === 'wait') await sleep(+v);
        else if (k === 'eval') await p.evaluate(v);
        else if (k === 'clickAt') {
          let pt = await p.evaluate(v);
          if (Array.isArray(pt)) pt = { x: pt[0], y: pt[1] };   // the hero's clickAt returns [x, y]
          if (pt) { if (s.mobile) await p.touchscreen.tap(pt.x, pt.y); else await p.mouse.click(pt.x, pt.y); }
          else err = 'clickAt found nothing';
        }
      }
      await sleep(400);
    } catch (e) { err = String(e).slice(0, 200); }
    const meta = await p.evaluate(() => { const r = document.querySelector('nav.ribbon'); const rb = r && r.getBoundingClientRect(); return { tier: document.documentElement.dataset.tier, y: Math.round(scrollY), ribbon: rb && rb.width ? [rb.left, rb.top, rb.width, rb.height].map(Math.round) : null, dpr: devicePixelRatio }; }).catch(() => ({}));
    const file = `${out}/${tier}/${s.name}.png`;
    await p.screenshot({ path: file });
    index.push({ name: s.name, want: tier, ...meta, w: s.w, h: s.h, file, err });
    console.log(tier, s.name, JSON.stringify(meta), err || '');
    await ctx.close();
  }
}
fs.writeFileSync(`${out}/index.json`, JSON.stringify(index, null, 1));
await b.close();

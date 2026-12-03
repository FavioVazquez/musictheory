// Screenshots and frame sequences of the hero, in headless Chromium (needs the sandbox off).
//   CHROME=<chrome binary> node tools/shoot.mjs <base url> <out dir> [plan.json]
// The plan is a list of jobs: { name, w, h, query, mobile, reduce, steps: [ {wait}, {scroll}, {click}, {shot}, {frames: n, every: ms, scrollBy} ] }
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { chromium } from 'playwright-core';

const [base, outDir, planPath] = process.argv.slice(2);
const plan = JSON.parse(fs.readFileSync(planPath || new URL('./shots.json', import.meta.url), 'utf8'));
fs.mkdirSync(outDir, { recursive: true });
const GPU = process.env.SHOOT_GPU === '1';
// the browser stays in the CPU-capped scope it was started in (director, 2026-11-26: given the user session bus,
// Chromium moves its main process into its own app-org.chromium.Chromium-*.scope and leaves the cap): no bus for it
// an empty font cache folder unless shoot.sh gave one (director, 2026-11-26: Chromium's bundled fontconfig read stale files
// in ~/.cache/fontconfig, so new fonts did not draw)
let xdg = process.env.XDG_CACHE_HOME;
if (!xdg || !xdg.includes('hero-xdg')) { xdg = fs.mkdtempSync(path.join(os.tmpdir(), 'hero-xdg-')); process.on('exit', () => fs.rmSync(xdg, { recursive: true, force: true })); }
const browserEnv = { ...process.env, DBUS_SESSION_BUS_ADDRESS: 'disabled:', XDG_CACHE_HOME: xdg };
const launch = () => chromium.launch({ env: browserEnv, executablePath: process.env.CHROME, args: [...(GPU ? ['--use-angle=gl-egl', '--enable-gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
let browser = await launch();
const report = [];
const shown = {}; // shots.json: each file and the piece ids it shows (art-direction bible, rule 5)
// stills hold the page's endless loops (the sound ring's breathe, the intro's scroll cue: CSS animations with infinite
// iterations) paused at their start, so two captures of one build match pixel for pixel and frame diffs show rendering
// changes only (director, 2026-11-26); finite animations keep running to their end state. job.liveLoops: leave them
const freezeLoops = (page) => page.evaluate(() => { for (const a of document.getAnimations()) { const t = a.effect && a.effect.getTiming(); if (t && t.iterations === Infinity) { a.pause(); a.currentTime = 0; } } });
const visible = (page) => page.evaluate(() => (document.documentElement.dataset.visible || [...document.querySelectorAll('.piece')].map((li) => li.dataset.i).join(' ')).split(' ').filter(Boolean));
for (const job of plan) {
  const ctx = await browser.newContext({ viewport: { width: job.w || 1440, height: job.h || 900 }, deviceScaleFactor: job.dpr || 1, isMobile: !!job.mobile, hasTouch: !!job.mobile, reducedMotion: job.reduce ? 'reduce' : 'no-preference' });
  const page = await ctx.newPage();
  if (job.init) await page.addInitScript(job.init);   // job.init: a script run before the page's own (tools/rings-check.sh seeds Math.random, so two builds draw the 2D tier's grain alike)
  const errors = [];
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errors.push(`${m.type()}: ${m.text()}`); });
  page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
  // which address answered 400 or more, and where the page went when it left (gate of 475cce2: a 2D sample state left for a
  // 404 and the console names neither)
  page.on('response', (r) => { if (r.status() >= 400) errors.push(`response ${r.status()} ${r.url()}`); });
  page.on('request', (q) => { if (q.isNavigationRequest() && q.frame() === page.mainFrame()) errors.push(`navigation ${q.url()}`); });
  if (job.throttle) { // a mid phone on a slow 4G link (Lighthouse's mobile profile)
    const cdp = await ctx.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: job.throttle.rtt ?? 150, downloadThroughput: (job.throttle.kbps ?? 1638) * 1024 / 8, uploadThroughput: 750 * 1024 / 8 });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: job.throttle.cpu ?? 4 });
  }
  const t0 = Date.now();
  // a watchdog per job: a capture that stalls (headless Chromium stopped answering at 12:00 on 2026-11-25 and the
  // plan sat there for three hours) is recorded as a failure and the plan goes on, in a fresh browser
  const budget = (job.steps || []).reduce((t, s) => t + (s.wait || 0) + (s.frames || 0) * ((s.every || 100) + 400), 0) + 90000;
  let dog; const stalled = new Promise((_, no) => { dog = setTimeout(() => no(new Error(`stalled: over ${Math.round(budget / 1000)} s`)), budget); });
  try {   // one job's failure (a click that navigated, a page that crashed) is recorded and the plan goes on
  await Promise.race([stalled, (async () => {
  await page.goto(`${job.path ? base.replace(/index\.html$/, job.path) : base}${job.query || ''}`, { waitUntil: 'load' });   // job.path: another page of the served tree (the showreel's Listen, Explore, Experiment)
  const shots = [];
  for (const s of job.steps || []) {
    if (s.wait) await page.waitForTimeout(s.wait);
    if (s.scroll != null) { await page.evaluate((y) => window.scrollTo(0, y), s.scroll); }
    if (s.wheel) { for (let i = 0; i < (s.times || 1); i++) { await page.mouse.wheel(0, s.wheel); await page.waitForTimeout(s.gap || 30); } }
    if (s.key) await page.keyboard.press(s.key);
    if (s.click) await page.click(s.click);
    if (s.clickAt) { const xy = await page.evaluate(s.clickAt); if (xy) { if (process.env.SHOOT_CLICKS) errors.push(`click [${xy.map(Math.round)}] on ${await page.evaluate(([x, y]) => { const h = document.elementFromPoint(x, y); const a = h && h.closest('a[href]'); return h ? `${h.tagName.toLowerCase()}.${[...h.classList].join('.')}${a ? ' link ' + a.getAttribute('href') : ''}` : 'nothing'; }, xy)}`); await page.mouse.click(xy[0], xy[1]); } }   // a real click at the [x, y] an expression returns (counts as a gesture)
    if (s.eval) { if (!job.liveLoops) await freezeLoops(page); await page.evaluate(s.eval); }   // paused before a measurement too, so a box measured here and the still taken later see the same frame (c097318: the scroll cue measured mid-bob, shot at 0)
    // settle (design lane's method, 2026-11-25): wait until two frames a second apart differ in under s.eps of their
    // pixels (more than 24 levels in a channel), from s.min ms and for at most s.settle ms; job._settled records the time
    if (s.settle) {
      const t1 = Date.now(); await page.waitForTimeout(s.min ?? 1200); let prev = (await page.screenshot()).toString('base64'), share = 1;
      while (Date.now() - t1 < s.settle) {
        await page.waitForTimeout(1000); const cur = (await page.screenshot()).toString('base64');
        share = await page.evaluate(async ([a, c]) => {
          const load = (x) => new Promise((r) => { const i = new Image(); i.onload = () => r(i); i.src = 'data:image/png;base64,' + x; });
          const [x, y] = await Promise.all([load(a), load(c)]); const cv = new OffscreenCanvas(x.width, x.height), g = cv.getContext('2d');
          g.drawImage(x, 0, 0); const d1 = g.getImageData(0, 0, x.width, x.height).data; g.drawImage(y, 0, 0); const d2 = g.getImageData(0, 0, x.width, x.height).data;
          let n = 0; for (let i = 0; i < d1.length; i += 4) if (Math.max(Math.abs(d1[i] - d2[i]), Math.abs(d1[i + 1] - d2[i + 1]), Math.abs(d1[i + 2] - d2[i + 2])) > 24) n++;
          return n / (d1.length / 4); }, [prev, cur]);
        prev = cur; if (share < (s.eps ?? 0.004)) break;
      }
      job._settled = { ms: Date.now() - t1, share: +share.toFixed(4) };
    }
    if (s.shot) { if (!job.liveLoops) await freezeLoops(page); const f = path.join(outDir, `${job.name}-${s.shot}.png`); await page.screenshot({ path: f, fullPage: !!s.full }); shots.push(f); shown[path.basename(f)] = await visible(page); }
    if (s.frames) {
      for (let i = 0; i < s.frames; i++) {
        if (s.scrollBy) await page.evaluate((d) => window.scrollBy(0, d), s.scrollBy);
        await page.waitForTimeout(s.every || 100);
        job._fi = (job._fi || 0) + 1; /* one running count per job, across its frame steps */ const f = path.join(outDir, `${job.name}-f${String(job._fi - 1).padStart(4, '0')}.${s.jpeg ? 'jpg' : 'png'}`); await page.screenshot(s.jpeg ? { path: f, type: 'jpeg', quality: 86 } : { path: f }); shots.push(f); shown[path.basename(f)] = await visible(page);
      }
    }
  }
  const title = await page.title();
  const metrics = await page.evaluate(() => {
    const nav = performance.getEntriesByType('navigation')[0];
    const fcp = performance.getEntriesByName('first-contentful-paint')[0];
    const fs = performance.getEntriesByName("first-system")[0]; return { firstSystem: fs ? Math.round(fs.startTime) : null, tier: document.documentElement.dataset.tier, fcp: fcp ? Math.round(fcp.startTime) : null, load: nav ? Math.round(nav.loadEventEnd) : null, ready: document.documentElement.classList.contains('line-ready'), bytes: performance.getEntriesByType('resource').reduce((a, r) => a + (r.transferSize || r.encodedBodySize || 0), 0) };
  });
  report.push({ title, job: job.name, ms: Date.now() - t0, settled: job._settled, metrics, errors: errors.slice(0, 20), shots: shots.length });
  })()]);
  } catch (e) { report.push({ title: '', job: job.name, ms: Date.now() - t0, metrics: null, errors: [...errors.slice(0, 18), `run: ${String((e && e.message) || e).split('\n')[0]}`, `url: ${page.url()}`], shots: 0 }); }
  clearTimeout(dog);
  const closed = await Promise.race([ctx.close().then(() => true, () => false), new Promise((r) => setTimeout(() => r(false), 15000))]);
  if (!closed) { await Promise.race([browser.close().catch(() => {}), new Promise((r) => setTimeout(r, 15000))]); browser = await launch(); }
}
await browser.close();
fs.writeFileSync(path.join(outDir, 'report.json'), JSON.stringify(report, null, 1));
fs.writeFileSync(path.join(outDir, 'shots.json'), JSON.stringify({ note: 'each capture and the ids of the pieces it shows (atlas ids, showcase ids, or the phase-one model sample id); all open-class', shots: shown }, null, 1));
console.log(JSON.stringify(report, null, 1));

// QA gate, part 1 and part 4b (design lane, 2026-11-25; design/critique/QA.md): capture EVERY state a reader can reach,
// and check every music strip in every capture for notes.
//   CHROME_PATH=<chromium> node design/scripts/qa-states.mjs <plan.json> <outdir>
// plan.json: { "url": "...", "widths": [1440, 390], "stops": 0.5, "states": [ { "id": "...", "hash": "#at=1827",
//   "steps": [ {"click": "<css>", "n": 1, "nth": 1, "text": "<regex>"}, {"scrollTo": "<css>"}, {"wait": 800}, {"eval": "<js>"} ] } ],
//   "prepare": [ <steps run before the scroll stops, e.g. open every fold> ] }
//   click: the nth visible match (default 1), clicked n times.
// - scroll stops: one capture every `stops` viewport heights from the top to the end of the page, at each width;
// - plan states: a fresh page per state, the hash then the steps, then a capture;
// - strips: every visible canvas, svg and element whose class names a roll, strip, staff, score, vis or plate, at least
//   120 x 24 px, is cut from the capture; its "ink" is the share of pixels that differ from its own median by more than
//   30 levels. Under 0.2% is EMPTY (a blank sample, a strip with no notes).
// Writes <outdir>/<width>/<id>.jpg and <outdir>/qa-states.json. Hardware GL.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [planPath, out] = process.argv.slice(2);
const plan = JSON.parse(fs.readFileSync(planPath, 'utf8'));
const widths = plan.widths || [1440, 390];
const stopFrac = plan.stops || 0.5;
const settle = plan.settle || 5000;
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const report = [];
const STRIP = 'canvas, svg, [class*=roll], [class*=strip], [class*=staff], [class*=score], [class*=vis-box], [class*=plate], [class*=sample]';

async function open(w) {
  // a fresh browser context per page, so nothing a state stores (the theme, the sound setting) leaks into the next
  // capture (2026-11-25: the theme toggle's dark mode carried into the following plan state through localStorage)
  const ctx = await browser.createBrowserContext();
  const p = await ctx.newPage();
  const closePage = p.close.bind(p); p.close = async () => { await closePage(); await ctx.close(); };
  const phone = w < 500;
  await p.setViewport(phone ? { width: w, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { width: w, height: 900 });
  return p;
}
async function shoot(p, w, id, meta) {
  fs.mkdirSync(`${out}/${w}`, { recursive: true });
  const file = `${out}/${w}/${id}.jpg`;
  const b64 = await p.screenshot({ encoding: 'base64', type: 'png' });
  fs.writeFileSync(file.replace(/\.jpg$/, '.png'), Buffer.from(b64, 'base64'));
  const strips = await p.evaluate(async (b64, sel) => {
    const dpr = devicePixelRatio, vw = innerWidth, vh = innerHeight;
    const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
    const cv = new OffscreenCanvas(img.width, img.height), g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
    const seen = [], res = [];
    for (const e of document.querySelectorAll(sel)) {
      const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) continue;
      if (e.closest('header, nav, .mt-sound') || (e.tagName === 'svg' && e.closest('button'))) continue;
      const r = e.getBoundingClientRect(); let l = Math.max(0, r.left), t = Math.max(0, r.top), rr = Math.min(vw, r.right), bb = Math.min(vh, r.bottom);
      // clip to every ancestor that clips its overflow: a score scrolled inside its box is measured only where it shows
      // (the studio's note, 2026-11-25: the Solace SVG's own rectangle ran above its box into page background)
      for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) {
        const as = getComputedStyle(a); if (as.overflowX === 'visible' && as.overflowY === 'visible') continue;
        const ar = a.getBoundingClientRect(); l = Math.max(l, ar.left); t = Math.max(t, ar.top); rr = Math.min(rr, ar.right); bb = Math.min(bb, ar.bottom);
      }
      if (rr - l < 120 || bb - t < 24) continue;
      if (seen.some((q) => l >= q[0] - 2 && t >= q[1] - 2 && rr <= q[2] + 2 && bb <= q[3] + 2)) continue; // inside one already measured
      seen.push([l, t, rr, bb]);
      const x0 = Math.floor(l * dpr), y0 = Math.floor(t * dpr), W = Math.floor((rr - l) * dpr), H = Math.floor((bb - t) * dpr);
      const d = g.getImageData(x0, y0, W, H).data; const n = W * H; const L = new Uint8Array(n);
      for (let i = 0; i < n; i++) L[i] = (0.2126 * d[4 * i] + 0.7152 * d[4 * i + 1] + 0.0722 * d[4 * i + 2]) | 0;
      const hist = new Uint32Array(256); for (const v of L) hist[v]++; let acc = 0, med = 0; for (let v = 0; v < 256; v++) { acc += hist[v]; if (acc >= n / 2) { med = v; break; } }
      let ink = 0; for (const v of L) if (Math.abs(v - med) > 30) ink++;
      const frac = ink / n;
      res.push({ el: e.tagName.toLowerCase() + (e.getAttribute('class') ? '.' + String(e.getAttribute('class')).split(' ')[0] : '') + (e.id ? '#' + e.id : ''), box: [Math.round(l), Math.round(t), Math.round(rr), Math.round(bb)], ink: +frac.toFixed(4), empty: frac < 0.002 });
    }
    return res;
  }, b64, STRIP);
  // plan regions: a band drawn inside a larger canvas (the home page's sample roll is in the full-screen WebGL canvas, so
  // the element check above measured the whole canvas and missed six blank samples). Regions are CSS px per width;
  // under `min` ink (default 1%) is EMPTY.
  for (const [k, R] of Object.entries((meta.inkRegions || {})[String(w)] || {})) {
    const ink = await p.evaluate(async (b64, R) => { const dpr = devicePixelRatio; const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode(); const cv = new OffscreenCanvas(img.width, img.height), g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
      const d = g.getImageData(Math.round(R[0] * dpr), Math.round(R[1] * dpr), Math.round(R[2] * dpr), Math.round(R[3] * dpr)).data; const n = d.length / 4; const L = new Uint8Array(n); for (let i = 0; i < n; i++) L[i] = (0.2126 * d[4 * i] + 0.7152 * d[4 * i + 1] + 0.0722 * d[4 * i + 2]) | 0;
      const hist = new Uint32Array(256); for (const v of L) hist[v]++; let acc = 0, med = 0; for (let v = 0; v < 256; v++) { acc += hist[v]; if (acc >= n / 2) { med = v; break; } } let c = 0; for (const v of L) if (Math.abs(v - med) > 30) c++; return c / n; }, b64, R);
    const min = (meta.inkMin || 0.01);
    strips.push({ el: `region ${k}`, box: [R[0], R[1], R[0] + R[2], R[1] + R[3]], ink: +ink.toFixed(4), empty: ink < min });
  }
  // a JPEG for the bug hunters (smaller); the PNG stays for re-checks
  const jb = await p.screenshot({ type: 'jpeg', quality: 82 }); fs.writeFileSync(file, jb);
  report.push({ id, width: w, file, ...meta, strips, empty: strips.filter((s) => s.empty) });
}
async function step(p, s) {
  // a settling wait is its own step, after the scroll or click it waits for (hero lane's rule, 2026-11-25): a wait in the
  // same step as an action would run before it, and the frame would show the previous state
  if (s.wait && Object.keys(s).length > 1) throw new Error('plan step mixes wait with an action; split it: ' + JSON.stringify(s));
  if (s.wait) await sleep(s.wait);
  if (s.scrollTo) { await p.evaluate((q) => { const e = document.querySelector(q); if (e) e.scrollIntoView({ block: 'start', behavior: 'instant' }); }, s.scrollTo); await sleep(900); }
  if (s.eval) { await p.evaluate(s.eval); await sleep(500); }
  if (s.click) {
    for (let k = 0; k < (s.n || 1); k++) {
      const h = await p.evaluateHandle((q, re, nth) => [...document.querySelectorAll(q)].filter((e) => e.offsetParent !== null && (!re || new RegExp(re, 'i').test((e.getAttribute('aria-label') || '') + ' ' + e.textContent)))[nth - 1] || null, s.click, s.text || '', s.nth || 1);
      const el = h.asElement(); if (!el) { console.log(`  no element for ${s.click} ${s.text || ''}`); break; }
      await el.evaluate((e) => e.scrollIntoView({ block: 'center', behavior: 'instant' })); await sleep(300);
      await el.click(); await sleep(s.after || 1200);
    }
  }
}
for (const w of widths) {
  // scroll stops (QA_NO_STOPS=1 skips them; QA_ONLY=<regex> limits the plan states)
  if (process.env.QA_NO_STOPS !== '1') { const p = await open(w); await p.goto(plan.url, { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(settle);
    for (const s of plan.prepare || []) await step(p, s); // e.g. open every fold, show every answer, then scroll
    const H = await p.evaluate(() => document.documentElement.scrollHeight), vh = await p.evaluate(() => innerHeight);
    const stepPx = Math.round(vh * stopFrac); let k = 0;
    for (let y = 0; y <= H - vh + stepPx - 1; y += stepPx) {
      const yy = Math.min(y, H - vh);
      await p.evaluate((v) => scrollTo({ top: v, behavior: 'instant' }), yy); await sleep(plan.stopWait || 900);
      await shoot(p, w, `stop-${String(k).padStart(3, '0')}`, { kind: 'stop', y: yy });
      k++; if (yy >= H - vh) break;
    }
    console.log(`${w}: ${k} scroll stops, page ${H} px`); await p.close(); }
  // plan states
  for (const st of plan.states || []) {
    if (process.env.QA_ONLY && !new RegExp(process.env.QA_ONLY).test(st.id)) continue;
    if (st.capture === false) continue; // sweep-only states (qa-interact), already covered by the scroll stops
    const p = await open(w); await p.goto(plan.url + (st.hash || ''), { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(st.settle || settle);
    for (const s of st.steps || []) await step(p, s);
    await shoot(p, w, st.id, { kind: 'state', hash: st.hash || '', steps: st.steps || [], inkRegions: st.inkRegions, inkMin: st.inkMin });
    await p.close();
  }
}
fs.writeFileSync(`${out}/qa-states.json`, JSON.stringify(report, null, 1));
const empties = report.flatMap((r) => r.empty.map((e) => `${r.width}/${r.id} ${e.el} [${e.box}] ink ${e.ink}`));
console.log(`${report.length} captures; ${empties.length} empty strips`); for (const e of empties.slice(0, 40)) console.log('  EMPTY ' + e);
await browser.close();

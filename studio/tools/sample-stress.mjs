// sample-stress.mjs: the Experiment page's sample roll under load (design QA E6, 2026-11-25: a roll blank twice in
// about 26 loads with five browsers on one GPU). Loads every sample `runs` times, `par` pages at once, and fails on any
// blank strip once the sample's notes are in: the sample roll, the side-by-side rolls, both engravings (a real piece
// chosen in turn on each load; design QA SX1) and the four punched rule strips.
// Every third load also clears every canvas and fires "contextrestored" on it (what Chrome does after it drops a
// canvas under GPU memory pressure): the page must draw them again. A sample with no notes must say so on its roll.
// "ink" is the share of a strip's pixels more than 30 levels from its own median (the design gate's note-pixel rule;
// under 0.2% is blank).
// usage: node sample-stress.mjs <chrome> <experiment url> [runs=30] [par=5]
import { chromium } from 'playwright-core';
const [exe, url, runsA, parA] = process.argv.slice(2);
const runs = +(runsA || 30), par = +(parA || 5);
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const ink = (page, sel) => page.evaluate(async sel => {
  const out = [];
  for (const e of document.querySelectorAll(sel)) {
    const r = e.getBoundingClientRect(); if (r.width < 40 || r.height < 12) continue;
    out.push([Math.round(r.left), Math.round(r.top + scrollY), Math.round(r.width), Math.round(r.height)]);
  }
  return out;
}, sel);
async function measure(page, boxes) {
  const res = [];
  for (const [x, y, w, h] of boxes) {
    await page.evaluate(y => window.scrollTo(0, Math.max(0, y - 200)), y);
    await page.waitForTimeout(60);
    const top = await page.evaluate(() => scrollY);
    const png = await page.screenshot({ clip: { x, y: y - top, width: w, height: h } });
    res.push(await page.evaluate(async b64 => {
      const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
      const c = new OffscreenCanvas(img.width, img.height), g = c.getContext('2d'); g.drawImage(img, 0, 0);
      const d = g.getImageData(0, 0, img.width, img.height).data, n = img.width * img.height, L = new Uint8Array(n);
      for (let i = 0; i < n; i++) L[i] = (0.2126 * d[4 * i] + 0.7152 * d[4 * i + 1] + 0.0722 * d[4 * i + 2]) | 0;
      const hist = new Uint32Array(256); for (const v of L) hist[v]++; let acc = 0, med = 0; for (let v = 0; v < 256; v++) { acc += hist[v]; if (acc >= n / 2) { med = v; break; } }
      let k = 0; for (const v of L) if (Math.abs(v - med) > 30) k++;
      return k / n;
    }, png.toString('base64')));
  }
  return res;
}
const jobs = [];
for (let r = 0; r < runs; r++) for (let k = 0; k < 10; k++) jobs.push({ r, k, lose: (r * 10 + k) % 3 === 2 });
const fails = [], counts = { loads: 0, lost: 0 };
async function worker() {
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  while (jobs.length) {
    const j = jobs.shift();
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
    try {
      await p.goto(url + '#wrote', { waitUntil: 'load' });
      await p.waitForFunction(() => window.__exDebug, null, { timeout: 20000 });
      const n = await p.evaluate(k => { window.__exDebug.openSample(k); return k; }, j.k);
      // a page from before the check (no "loaded"): 8 s for the notes, as the design gate waits
      const old = await p.evaluate(() => window.__exDebug.loaded === undefined);
      if (old) await p.waitForTimeout(8000); else await p.waitForFunction(k => window.__exDebug.loaded && window.__exDebug.cur === k, n, { timeout: 30000 });
      await p.waitForFunction(() => document.querySelectorAll('.rules canvas').length && new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(true)))), null, { timeout: 10000 });
      await p.waitForTimeout(400);
      if (j.lose) {  // what Chrome does after a GPU loss: the canvas comes back blank, then "contextrestored"
        await p.evaluate(() => { for (const c of document.querySelectorAll('canvas')) { c.width = c.width; c.dispatchEvent(new Event('contextrestored')); } });
        await p.waitForTimeout(400); counts.lost++;
      }
      // QA SX1: a real piece chosen in turn on each load; both engravings must have ink
      const realName = await p.evaluate(i => { const s = document.querySelector('.sbs select'); const o = s.options[i % s.options.length]; s.value = o.value; s.dispatchEvent(new Event('change')); return o.textContent.slice(0, 30); }, j.r * 10 + j.k);
      await p.waitForTimeout(2500);
      const roll = await ink(p, 'canvas.sroll'), rules = await ink(p, '.rules canvas'), prs = await ink(p, '.pr canvas'), notas = await ink(p, '.notation');
      const [ir] = await measure(p, roll), irules = await measure(p, rules), iprs = await measure(p, prs);
      const empty = old ? false : await p.evaluate(() => !window.__exDebug.loaded);
      const bad = [];
      if (!(ir >= 0.002)) bad.push(`sample roll ink ${ir}`);
      irules.forEach((v, i) => { if (!(v >= 0.002)) bad.push(`rule ${i + 1} strip ink ${v}`); });
      iprs.forEach((v, i) => { if (!(v >= 0.002)) bad.push(`side-by-side roll ${i + 1} ink ${v}`); });
      const inotas = await measure(p, notas);
      inotas.forEach((v, i) => { if (!(v >= 0.002)) bad.push(`${i ? 'sample' : realName} engraving ink ${v}`); });
      if (empty) bad.push('sample not loaded');
      if (errs.length) bad.push(...errs);
      if (bad.length) fails.push({ sample: j.k + 1, run: j.r + 1, lost: j.lose, bad });
      counts.loads++;
    } catch (e) { fails.push({ sample: j.k + 1, run: j.r + 1, lost: j.lose, bad: [String(e).split('\n')[0]] }); }
    await p.close();
  }
  await ctx.close();
}
await Promise.all(Array.from({ length: par }, worker));
await b.close();
console.log(JSON.stringify({ loads: counts.loads, canvases_lost_and_restored: counts.lost, runs, par, fails: fails.slice(0, 40), n_fail: fails.length }, null, 1));
process.exit(fails.length ? 1 : 0);

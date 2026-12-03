// Experiment landing feature checks for the gate (design lane, 2026-11-24; INNER-SECTIONS.md section 6 and spec 3.1):
//   X0 the first screen carries "Hear what the model wrote", and it lands on the samples
//   X1 the sample plays, Solace plays, and the side-by-side playheads move together
//   X2 step through the samples ("Sample N of 10", Previous / Next), each labelled "research output · one of ten · not picked for quality"
//   N  no failed requests (status >= 400) while the page loads and a sample plays
//   CHROME_PATH=<chromium> node design/scripts/experiment-check.mjs <experiment-url> <outdir>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [url, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const res = [];
const rec = (id, name, ok, ev) => { res.push({ id, name, status: ok ? 'PASS' : 'FAIL', ev }); console.log(`${ok ? 'PASS' : 'FAIL'} ${id} ${name}: ${ev}`); };
for (const phone of [false, true]) {
  const tag = phone ? 'phone' : 'desktop';
  const p = await browser.newPage();
  await p.setViewport(phone ? { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { width: 1440, height: 900 });
  const bad = []; p.on('response', (r) => { if (r.status() >= 400 && !/favicon/.test(r.url())) bad.push(`${r.status()} ${r.url().replace(/^https?:\/\/[^/]+/, '')}`); });
  await p.evaluateOnNewDocument(() => {
    window.__a = { started: 0, playing: 0 };
    for (const C of [window.AudioBufferSourceNode, window.AudioScheduledSourceNode]) { if (!C) continue; const P = C.prototype, st = P.start; P.start = function (...a) { window.__a.started++; return st.apply(this, a); }; }
    const p0 = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function (...a) { const r = p0.apply(this, a); r.then(() => window.__a.playing++, () => {}); return r; };
  });
  await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(2000);
  const heard = () => p.evaluate(() => window.__a.started + window.__a.playing);
  const tapOrClick = async (h) => { await h.evaluate((e) => e.scrollIntoView({ block: 'center' })); await sleep(300); if (phone) await h.tap(); else await h.click(); };
  // X0
  const act = await p.evaluateHandle(() => [...document.querySelectorAll('a, button')].find((e) => e.offsetParent && /hear what the model wrote/i.test(e.textContent)) || null);
  let x0 = { found: false };
  if (act.asElement()) {
    const top = await act.asElement().evaluate((e) => Math.round(e.getBoundingClientRect().top));
    await (phone ? act.asElement().tap() : act.asElement().click()); await sleep(1500);
    const land = await p.evaluate(() => { const w = document.querySelector('#wrote'); return w ? Math.round(w.getBoundingClientRect().top) : null; });
    x0 = { found: true, top, firstScreen: top < (phone ? 844 : 900), landsAt: land };
  }
  rec(`X0-${tag}`, 'first-screen action lands on the samples', x0.found && x0.firstScreen && x0.landsAt != null && Math.abs(x0.landsAt) < 160, JSON.stringify(x0));
  await p.screenshot({ path: `${out}/wrote-${tag}.png` });
  // X2 labels and stepping
  const label = () => p.evaluate(() => { const w = document.querySelector('#wrote') || document.body; const t = w.innerText; return { n: (t.match(/Sample \d+ of 10/) || [''])[0], lab: /research output\s*·\s*one of ten\s*·\s*not picked for quality/i.test(t) }; });
  const l0 = await label();
  const next = await p.evaluateHandle(() => [...document.querySelectorAll('button')].find((b) => b.offsetParent && /next sample/i.test(b.getAttribute('aria-label') || b.textContent)) || null);
  let l1 = null, l2 = null;
  if (next.asElement()) { await tapOrClick(next.asElement()); await sleep(1200); l1 = await label(); await tapOrClick(next.asElement()); await sleep(1200); l2 = await label(); }
  const steps = await p.evaluate(() => [...document.querySelectorAll('button')].filter((b) => /^Sample \d+ of 10$/.test((b.getAttribute('aria-label') || b.textContent).trim())).length);
  rec(`X2-${tag}`, 'step through ten samples, each labelled', !!l1 && l0.lab && l1.lab && steps === 10 && new Set([l0.n, l1.n, l2 && l2.n]).size >= 2, JSON.stringify({ start: l0, after1: l1, after2: l2, stepButtons: steps }));
  // X1 play: the sample's ring and Solace's ring; playheads together
  const rings = await p.$$('#wrote button.ring, button.ring');
  const played = [];
  for (const r of rings.slice(0, 2)) { const n0 = await heard(); await tapOrClick(r); await sleep(2500); played.push((await heard()) > n0); }
  // the playheads are drawn on canvas: read the panes' time readouts ("0:06 / 4:21") twice; together = equal and advancing
  const clocks = () => p.evaluate(() => { return [...document.body.querySelectorAll('*')].filter((e) => e.children.length === 0 && /^\d+:\d\d\s*\/\s*\d+:\d\d$/.test(e.textContent.trim()) && e.offsetParent).map((e) => e.textContent.trim().split('/')[0].trim()); });
  const heads = await clocks(); await sleep(1500); const heads2 = await clocks();
  const sec = (s) => { const [m, x] = s.split(':'); return +m * 60 + +x; };
  const moved = heads2.length >= 2 && heads2.every((x, i) => heads[i] != null && sec(x) > sec(heads[i])) && new Set(heads2).size === 1;
  await p.screenshot({ path: `${out}/playing-${tag}.png` });
  rec(`X1-${tag}`, 'the sample and Solace play; both panes\' clocks advance together', rings.length >= 2 && played.length >= 2 && played.every(Boolean) && moved, JSON.stringify({ rings: rings.length, played, heads, heads2 }));
  rec(`N-${tag}`, 'no failed requests', bad.length === 0, bad.length ? bad.join('; ') : 'none');
  await p.close();
}
fs.writeFileSync(`${out}/experiment-check.json`, JSON.stringify(res, null, 1));
await browser.close();

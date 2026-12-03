// Listen section feature checks for the gate (design lane, 2026-11-24): L1 the openings and the chapter player play,
// with Degrees and Tap; L2 scene and source deep links land below the sticky chrome. Desktop and phone.
//   CHROME_PATH=<chromium> node design/scripts/listen-check.mjs <course-root-url> <chapter-slug> <outdir>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [root, slug, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const res = [];
const rec = (id, name, ok, ev) => { res.push({ id, name, status: ok ? 'PASS' : 'FAIL', ev }); console.log(`${ok ? 'PASS' : 'FAIL'} ${id} ${name}: ${ev}`); };
async function page(phone) {
  const p = await browser.newPage();
  await p.setViewport(phone ? { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { width: 1440, height: 900 });
  await p.evaluateOnNewDocument(() => {
    window.__a = { started: 0, playing: 0 };
    for (const C of [window.AudioBufferSourceNode, window.AudioScheduledSourceNode]) { if (!C) continue; const P = C.prototype, st = P.start; P.start = function (...a) { window.__a.started++; return st.apply(this, a); }; }
    const p0 = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function (...a) { const r = p0.apply(this, a); r.then(() => window.__a.playing++, () => {}); return r; };
  });
  return p;
}
const heard = (p) => p.evaluate(() => window.__a.started + window.__a.playing);
const tap = async (p, el, phone) => { await el.evaluate((e) => e.scrollIntoView({ block: 'center' })); await sleep(250); if (phone) await el.tap(); else await el.click(); };

for (const phone of [false, true]) {
  const tag = phone ? 'phone' : 'desktop';
  // L1a: every "Hear the opening" on the index plays
  { const p = await page(phone); await p.goto(root + 'index.html', { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(2000);
    const btns = await p.$$('button, a'); const hear = [];
    for (const b of btns) { const t = await b.evaluate((e) => ((e.getAttribute('aria-label') || '') + ' ' + e.textContent).trim()); const vis = await b.evaluate((e) => !!e.offsetParent); if (vis && /hear the opening/i.test(t)) hear.push([b, t.replace(/\s+/g, ' ').slice(0, 40)]); }
    const got = [];
    for (const [b, t] of hear) { const n0 = await heard(p); await tap(p, b, phone); await sleep(phone ? 3500 : 2000); got.push(`${t}: ${(await heard(p)) > n0 ? 'plays' : 'SILENT'}`); }
    rec(`L1a-${tag}`, 'index: every "Hear the opening" plays', hear.length > 0 && got.every((g) => g.endsWith('plays')), `${hear.length} buttons; ${got.join(' | ')}`);
    await p.close(); }
  // L1b: the chapter player plays, Degrees shows digits, Tap is available
  { const p = await page(phone); await p.goto(root + slug + '/index.html', { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(2000);
    const ring = await p.evaluateHandle(() => [...document.querySelectorAll('button')].find((b) => b.offsetParent && /^(play|play the)/i.test((b.getAttribute('aria-label') || b.textContent).trim())) || null);
    let ev = 'no Play button'; let ok = false;
    if (ring.asElement()) {
      const label = await ring.asElement().evaluate((b) => (b.getAttribute('aria-label') || b.textContent).trim().slice(0, 40));
      const y = await ring.asElement().evaluate((b) => Math.round(b.getBoundingClientRect().top + scrollY));
      const n0 = await heard(p); await tap(p, ring.asElement(), phone); await sleep(phone ? 5000 : 3000); const plays = (await heard(p)) > n0;
      const deg = await p.evaluateHandle(() => [...document.querySelectorAll('button, [role=switch], input, label')].find((e) => e.offsetParent && /degrees/i.test((e.getAttribute('aria-label') || '') + e.textContent)) || null);
      let degOk = false, degInfo = ''; if (deg.asElement()) { await tap(p, deg.asElement(), phone); await sleep(2500); const d = await p.evaluate(() => { const strip = [...document.querySelectorAll('svg, canvas')].filter((e) => e.closest('[class*=lg], [class*=guide], [class*=player]')); const txt = [...document.querySelectorAll('[class*=lg] text, [class*=guide] text, [class*=player] text, [class*=deg], [data-degree]')].filter((e) => /^\s*[♭♯]?[1-7]\s*$/.test(e.textContent)); return txt.map((e) => { const b = e.getBoundingClientRect(); return { t: e.textContent.trim(), h: Math.round(b.height), fs: parseFloat(getComputedStyle(e).fontSize), op: getComputedStyle(e).opacity }; }); }); degOk = d.length > 0; degInfo = JSON.stringify(d.slice(0, 3)); }
      const tapCtl = await p.evaluate(() => [...document.querySelectorAll('button, [role=switch], input, label')].some((e) => e.offsetParent && /tap when you hear/i.test((e.getAttribute('aria-label') || '') + e.textContent)));
      ok = plays && degOk && tapCtl; ev = `"${label}" at y=${y}: ${plays ? 'plays' : 'SILENT'}; Degrees digits ${degOk} ${degInfo}; Tap control ${tapCtl}`;
    }
    await p.screenshot({ path: `${out}/player-${tag}.png` });
    rec(`L1b-${tag}`, 'chapter player plays, with Degrees and Tap', ok, ev); await p.close(); }
  // L2: deep links land below the sticky chrome
  { const p = await page(phone); const got = [];
    for (const h of ['scene-3', 'listen', 'src-4']) {
      await p.goto(root + slug + '/index.html#' + h, { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(1800);
      const r = await p.evaluate((id) => { const t = document.getElementById(id); if (!t) return null; const b = t.getBoundingClientRect(); let chrome = 0; for (const e of document.querySelectorAll('header, nav, [class*=rail], [class*=sticky]')) { const s = getComputedStyle(e); if ((s.position === 'sticky' || s.position === 'fixed') && e.getBoundingClientRect().top <= 1 && e.getBoundingClientRect().width > innerWidth * 0.5) chrome = Math.max(chrome, e.getBoundingClientRect().bottom); } return { top: Math.round(b.top), chrome: Math.round(chrome), vh: innerHeight }; }, h);
      got.push(r ? `#${h} top ${r.top} (chrome ${r.chrome}) ${r.top >= r.chrome - 2 && r.top < r.vh * 0.6 ? 'ok' : 'BAD'}` : `#${h} missing`);
    }
    rec(`L2-${tag}`, 'deep links land below the sticky chrome', got.every((g) => g.endsWith('ok')), got.join('; ')); await p.close(); }
}
await browser.close();
fs.writeFileSync(`${out}/listen-check.json`, JSON.stringify(res, null, 1));

// The Spanish home in the assembled site (director, 2026-11-29: release's trial export had no hero es/index.html). On a
// served copy of the assembled site with this dist laid over it: /es/ loads in Spanish, the EN · ES picker goes to /
// in English and back to /es/ in Spanish, every request either page makes answers below 400, and every internal link
// on both homes answers below 400.
//   node tools/esprobe.mjs <origin> <chrome> <W>x<H> ...
import puppeteer from 'puppeteer-core';
const [origin, exe, ...sizes] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath: exe, headless: true, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader'] });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let fails = 0; const say = (s) => { fails++; console.log('  FAIL ' + s); };
for (const sz of sizes) {
  const [W, H] = sz.split('x').map(Number);
  const p = await b.newPage(); await p.setViewport({ width: W, height: H });
  const bad = [];
  p.on('response', (r) => { if (r.status() >= 400) bad.push(`${r.status()} ${r.url().replace(origin, '')}`); });
  p.on('requestfailed', (q) => { const e = q.failure()?.errorText || ''; if (!/ERR_ABORTED/.test(e)) bad.push(`failed ${e} ${q.url().replace(origin, '')}`); });
  const state = () => p.evaluate(() => ({ path: location.pathname, lang: document.documentElement.lang, title: document.title.slice(0, 50), hero: !!document.getElementById('pieces-h') }));
  const pick = async () => { const sel = await p.evaluate(() => { const a = [...document.querySelectorAll('.lang-code[data-lang]:not(.lang-cur), .lang-one')].find((e) => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden'); if (!a) return null; a.setAttribute('data-esprobe', '1'); return a.getAttribute('href'); });
    if (sel == null) return null; await Promise.all([p.waitForNavigation({ waitUntil: 'networkidle0', timeout: 60000 }), p.click('[data-esprobe]')]); await wait(1500); return sel; };
  await p.goto(origin + '/es/', { waitUntil: 'networkidle0', timeout: 120000 }); await wait(2500);
  const s0 = await state(); console.log(`${sz} /es/: ${JSON.stringify(s0)}`);
  if (s0.lang !== 'es' || !s0.hero) say(`${sz} /es/ is not the Spanish home (lang ${s0.lang}, hero ${s0.hero})`);
  const h1 = await pick(); const s1 = await state(); console.log(`${sz} picker ${h1} -> ${JSON.stringify(s1)}`);
  if (h1 == null || s1.path !== '/' || s1.lang !== 'en' || !s1.hero) say(`${sz} picker from /es/ did not reach the English home`);
  const h2 = await pick(); const s2 = await state(); console.log(`${sz} picker ${h2} -> ${JSON.stringify(s2)}`);
  if (h2 == null || s2.path !== '/es/' || s2.lang !== 'es' || !s2.hero) say(`${sz} picker from / did not come back to /es/`);
  for (const home of ['/es/', '/']) {
    const links = await p.evaluate(async (home) => { const d = new DOMParser().parseFromString(await (await fetch(home)).text(), 'text/html'); const base = new URL(home, location.origin);
      return [...new Set([...d.querySelectorAll('a[href], link[href]')].map((a) => new URL(a.getAttribute('href'), base)).filter((u) => u.origin === location.origin).map((u) => u.pathname))]; }, home);
    for (const l of links) { const st = await p.evaluate(async (l) => (await fetch(l, { method: 'GET' })).status, l); if (st >= 400) bad.push(`${st} ${l} (a link on ${home})`); }
    console.log(`${sz} ${home}: ${links.length} internal links checked`);
  }
  for (const x of [...new Set(bad)]) say(`${sz} ${x}`);
  await p.close();
}
await b.close();
console.log(`esprobe: ${fails} fail(s)`);

// atlas-load.mjs: the public atlas (Explore) on the design lane's mid-phone profile (390 x 844 at 3x, touch, CPU 4x
// slower, 1.6 Mbps down, 150 ms RTT; design/scripts/perf.mjs) or on desktop (1440 x 900, or 1280 x 720 with "720").
// Measures from navigation start: the sky drawn with its count (first usable screen), bytes fetched by then; then
// types "1880s", opens the list and counts ● and ○ rows, opens the first row (its Play and sound), then a withheld one.
// usage: node atlas-load.mjs <chrome> <base url> [desktop|720] [screenshot dir]   (serve with tools/serve_range.py)
import { chromium } from 'playwright-core';
const [exe, base, mode, shots] = process.argv.slice(2);
const phone = !mode || mode === 'phone';
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const ctx = await b.newContext(phone ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true }
  : { viewport: mode === '720' ? { width: 1280, height: 720 } : { width: 1440, height: 900 } });
const p = await ctx.newPage();
const errs = []; p.on('pageerror', e => errs.push(String(e)));
const cdp = await ctx.newCDPSession(p);
await cdp.send('Network.enable');
await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
if (phone) {
  await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 750e3 / 8 });
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
}
let bytes = 0; const files = [];
cdp.on('Network.loadingFinished', e => { bytes += e.encodedDataLength; });
cdp.on('Network.responseReceived', e => files.push(e.response.url.replace(base, '')));
const t0 = Date.now();
await p.goto(base + 'atlas/index.html', { waitUntil: 'commit' });
await p.waitForFunction(() => /of 15,0\d\d in this filter/.test(document.querySelector('.results')?.textContent || ''), null, { timeout: 120000, polling: 50 });
const tReady = Date.now() - t0, bytesReady = bytes, filesReady = files.slice();
if (shots) await p.screenshot({ path: `${shots}/atlas-${mode || 'phone'}-landing.png` });
const fit = await p.evaluate(() => { const r = q => { const e = document.querySelector(q); if (!e) return null; const b = e.getBoundingClientRect(); return { top: Math.round(b.top), bottom: Math.round(b.bottom) }; };
  return { vh: innerHeight, sky: r('.sky'), search: r('.search input'), facets: r('.facets'), head: r('.atlas-head h1') }; });
await p.fill('input[aria-label="From year"]', '1880'); await p.fill('input[aria-label="To year"]', '1889'); await p.waitForTimeout(phone ? 1500 : 700);
const yearsTyped = await p.evaluate(() => document.querySelector('.range .what')?.textContent);
await p.fill('.search input', '1880s'); await p.waitForTimeout(phone ? 1500 : 500);
await (phone ? p.tap('.zoom button:text-is("List")') : p.click('.zoom button:text-is("List")')); await p.waitForTimeout(phone ? 1500 : 400);
const r = await p.evaluate(() => {
  const rows = [...document.querySelectorAll('.listview tbody tr')];
  return { results: document.querySelector('.results').textContent, what: document.querySelector('.range .what')?.textContent, rows: rows.length,
    can: rows.filter(x => x.classList.contains('can')).length, cannot: rows.filter(x => x.classList.contains('cannot')).length,
    first: rows.slice(0, 3).map(x => x.innerText.replace(/\s+/g, ' ')), heard: [...document.querySelectorAll('.facet')].find(x => /Can be heard/.test(x.textContent))?.getAttribute('aria-pressed') };
});
const tOpen = Date.now();
await p.click('.listview tbody tr');
await p.waitForSelector('.drawer:not([hidden]) .plate-title');
await p.waitForFunction(() => /Stop|Play|No sound/.test(document.querySelector('.drawer .ring')?.textContent || ''), null, { timeout: 60000 });
const tSound = Date.now() - tOpen;
await p.waitForTimeout(phone ? 3000 : 1500);
const dr = await p.evaluate(() => ({ title: document.querySelector('.drawer .plate-title').textContent, ring: document.querySelector('.drawer .ring').textContent, time: document.querySelector('.drawer .time')?.textContent,
  form: !document.querySelector('.drawer .form')?.hidden, engr: document.querySelector('.drawer .engr svg') ? 'engraved' : document.querySelector('.drawer .engr .msg')?.textContent }));
if (shots) await p.screenshot({ path: `${shots}/atlas-${mode || 'phone'}-drawer.png` });
await p.evaluate(() => document.querySelector('.drawer .card-top button').click());
await (phone ? p.tap('.facet:has-text("Can be heard")') : p.click('.facet:has-text("Can be heard")'));
await p.waitForTimeout(500);
const off = await p.evaluate(() => ({ results: document.querySelector('.results').textContent, rows: document.querySelectorAll('.listview tbody tr').length }));
await p.click('.listview tbody tr.cannot');
await p.waitForSelector('.drawer:not([hidden]) .kept', { timeout: 30000 });
const wh = await p.evaluate(() => ({ title: document.querySelector('.drawer .plate-title').textContent, kept: document.querySelector('.drawer .kept').textContent, ring: !!document.querySelector('.drawer .ring'), credit: document.querySelector('.drawer .credit').textContent.slice(0, 160) }));
if (shots) await p.screenshot({ path: `${shots}/atlas-${mode || 'phone'}-withheld.png` });
console.log(JSON.stringify({ years_typed: yearsTyped, profile: mode || 'phone', first_usable_ms: tReady, bytes_to_usable: bytesReady, files_to_usable: filesReady.length, fit, filter_1880s: r, drawer_sound_ms: tSound, drawer: dr, heard_off: off, withheld: wh, errors: errs }, null, 1));
await b.close();

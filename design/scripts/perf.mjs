// First-load weight and timing of pages, before any interaction (design lane).
//   CHROME_PATH=<chromium> node design/scripts/perf.mjs [--mobile] <url> [<url> ...]
// --mobile: Lighthouse's mobile profile (390 x 844 at 3x, 1.6 Mbps down, 750 kbps up, 150 ms RTT, CPU 4x slower).
// Prints, per page: requests, bytes by type, DOMContentLoaded, load and largest contentful paint (local server, no
// throttling: compare pages with each other, not with the field).
import puppeteer from 'puppeteer-core';

const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox'] });
const args = process.argv.slice(2), mobile = args.includes('--mobile');
for (const url of args.filter((a) => !a.startsWith('--'))) {
  const page = await browser.newPage();
  await page.setViewport(mobile ? { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { width: 1440, height: 900 });
  if (mobile) {
    const cdp = await page.createCDPSession();
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6 * 1024 * 1024 / 8, uploadThroughput: 750 * 1024 / 8 });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  }
  const by = {}; let n = 0;
  page.on('response', async (r) => {
    try { const b = await r.buffer(); const t = r.request().resourceType(); by[t] = (by[t] || 0) + b.length; n++; } catch {}
  });
  await page.evaluateOnNewDocument(() => { window.__lcp = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true }); });
  await page.goto(url, { waitUntil: 'networkidle0', timeout: 120000 });
  await new Promise((r) => setTimeout(r, 1000));
  const t = await page.evaluate(() => { const nav = performance.getEntriesByType('navigation')[0]; return { dcl: Math.round(nav.domContentLoadedEventEnd), load: Math.round(nav.loadEventEnd), lcp: Math.round(window.__lcp) }; });
  const kb = Object.fromEntries(Object.entries(by).map(([k, v]) => [k, Math.round(v / 1024)]));
  const total = Math.round(Object.values(by).reduce((a, b) => a + b, 0) / 1024);
  console.log(JSON.stringify({ profile: mobile ? 'mobile-4g' : 'desktop-local', url: url.replace(/^https?:\/\/[^/]+/, ''), requests: n, total_kb: total, kb_by_type: kb, ...t }));
  await page.close();
}
await browser.close();

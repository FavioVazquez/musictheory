// Screen-reader pass helper (design lane): what assistive tech gets from a page.
//   CHROME_PATH=<chromium> node design/scripts/a11y.mjs <url> [--wait ms] [--reduce]
// Prints the landmarks and heading outline, controls with no accessible name, images with no text alternative,
// live regions, and the first 30 stops of the Tab order with their names.
import puppeteer from 'puppeteer-core';
const [url, ...rest] = process.argv.slice(2);
const wait = +(rest[rest.indexOf('--wait') + 1] || 2500), reduce = rest.includes('--reduce');
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox'] });
const page = await browser.newPage();
await page.setViewport({ width: 1440, height: 900 });
if (reduce) await page.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
page.on('pageerror', (e) => console.log('pageerror:', e.message));
await page.goto(url, { waitUntil: 'networkidle0' });
await new Promise((r) => setTimeout(r, wait));
const snap = await page.accessibility.snapshot({ interestingOnly: true });
const lines = [], unnamed = [], live = [];
(function walk(n, d) {
  if (!n) return;
  if (['banner', 'main', 'navigation', 'contentinfo', 'region', 'complementary', 'search', 'form'].includes(n.role)) lines.push(`${'  '.repeat(d)}[${n.role}] ${n.name || ''}`);
  if (n.role === 'heading') lines.push(`${'  '.repeat(d)}h${n.level} ${n.name}`);
  if (['button', 'link', 'slider', 'textbox', 'searchbox', 'combobox', 'checkbox'].includes(n.role) && !(n.name || '').trim()) unnamed.push(n.role);
  if (n.role === 'img' && !(n.name || '').trim()) unnamed.push('img');
  if (n.role === 'status' || n.live) live.push(`${n.role}: ${(n.name || '').slice(0, 60)}`);
  for (const c of n.children || []) walk(c, d + 1);
})(snap, 0);
console.log(lines.join('\n'));
console.log('unnamed controls/images:', unnamed.length ? unnamed.join(', ') : 'none');
console.log('live regions:', live.length ? live.join(' | ') : 'none');
const order = [];
for (let i = 0; i < 30; i++) {
  await page.keyboard.press('Tab');
  order.push(await page.evaluate(() => { const e = document.activeElement; if (!e || e === document.body) return '(body)'; const n = e.getAttribute('aria-label') || e.textContent.trim().replace(/\s+/g, ' ').slice(0, 40); const r = e.getBoundingClientRect(); const vis = r.width > 0 && r.height > 0; const cs = getComputedStyle(e); return `${e.tagName.toLowerCase()} "${n}"${vis ? '' : ' (INVISIBLE)'}${cs.outlineStyle === 'none' ? ' (NO RING)' : ''}`; }));
}
console.log('tab order:', order.join(' > '));
await browser.close();

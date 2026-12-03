// Taps on Next while the sample card moves and changes (director, 2026-11-29, the gate of 475cce2: a tap meant for Next
// landed on the card's note link, 'hear them and how they compare', and left the page for ./experiment/). After
// 'after 1909' the card glides in; for <secs> s a finger aims at Next's centre as it is drawn, lands <lag> ms later
// (0-160 ms, a hand's delay) and lifts, 150 ms apart; each tap that reaches Next changes the sample, so the card re-fits
// again. Fails TAP-LEFT on any navigation off the page; counts the taps and what each landed on.
//   CHROME=<chrome> node tools/tapprobe.mjs <url> <runs> <secs> <W>x<H>[m] ...   (m: a phone, touch, dpr 2; SHOOT_GPU=1: GPU tier)
import { chromium } from 'playwright-core';
const [url, runs, secs, ...sizes] = process.argv.slice(2);
const GPU = process.env.SHOOT_GPU === '1';
const b = await chromium.launch({ executablePath: process.env.CHROME, args: [...(GPU ? ['--use-angle=gl-egl', '--enable-gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--ignore-gpu-blocklist'] });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let fails = 0, taps = 0;
for (const spec of sizes) {
  const phone = spec.endsWith('m'), [W, H] = spec.replace('m', '').split('x').map(Number);
  const on = {};
  for (let r = 0; r < +runs; r++) {
    const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: phone ? 2 : 1, isMobile: phone, hasTouch: phone });
    const p = await ctx.newPage(); const left = [];
    await p.goto(url + '?debug', { waitUntil: 'load' }); await wait(4500);
    p.on('request', (q) => { if (q.isNavigationRequest() && q.frame() === p.mainFrame()) left.push(q.url()); });
    const tap = (x, y) => (phone ? p.touchscreen.tap(x, y) : p.mouse.click(x, y));
    const a0 = await p.evaluate(() => { const e = document.querySelector('#ribbon li.after button'); if (!e) return null; const q = e.getBoundingClientRect(); return [q.left + q.width / 2, q.top + q.height / 2]; });
    if (!a0) { console.log(`${spec} run ${r}: no 'after 1909'`); await ctx.close(); continue; }
    await tap(a0[0], a0[1]); await wait(300);
    const t1 = Date.now() + +secs * 1000; let k = 0;
    while (Date.now() < t1 && !left.length) {
      const aim = await p.evaluate(() => { const e = document.querySelector('.samples.on button.sp-next'); if (!e) return null; const q = e.getBoundingClientRect(); const x = q.left + q.width / 2, y = q.top + q.height / 2; return x > 0 && y > 0 && x < innerWidth && y < innerHeight ? [x, y] : null; });
      if (!aim) { await wait(60); continue; }
      await wait([0, 40, 80, 120, 160][k++ % 5]);
      const what = await p.evaluate(([x, y]) => { const h = document.elementFromPoint(x, y); const a = h && h.closest('a[href], button'); return a ? (a.getAttribute('href') ? 'link ' + a.getAttribute('href') : 'button.' + a.className) : h ? h.tagName.toLowerCase() + '.' + [...h.classList].join('.') : 'nothing'; }, aim);
      on[what] = (on[what] || 0) + 1; taps++;
      await tap(aim[0], aim[1]); await wait(150);
    }
    if (left.length) { fails++; console.log(`${spec} run ${r}: TAP-LEFT for ${left.join(' ')} after ${k} taps`); }
    await ctx.close();
  }
  console.log(`${spec}: taps landed on ${JSON.stringify(on)}`);
}
await b.close();
console.log(`tapprobe: ${fails} fail(s), ${taps} taps`);

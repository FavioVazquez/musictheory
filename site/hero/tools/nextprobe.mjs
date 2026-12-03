// The sample stepper's Next under a real click (gate of 475cce2: in the 2D tier at 1024 x 768 one dsample state in a few
// left the page, 'Transition was skipped' and a 404, so a click meant for Next followed a link). From 'after 1909', Next
// is clicked n times as the gate's plan does (its rect's centre, 900 ms apart); before each click the element at that
// point is read. Fails NEXT-COVERED when it is not the Next button (or inside it), NEXT-LEFT when the page navigates.
//   CHROME=<chrome> node tools/nextprobe.mjs <url> <runs> <n> <W>x<H> ...    (SHOOT_GPU=1 for the GPU tier)
import { chromium } from 'playwright-core';
const [url, runs, n, ...sizes] = process.argv.slice(2);
const GPU = process.env.SHOOT_GPU === '1';
const b = await chromium.launch({ executablePath: process.env.CHROME, args: [...(GPU ? ['--use-angle=gl-egl', '--enable-gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--ignore-gpu-blocklist'] });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let fails = 0;
for (const sz of sizes) {
  const [W, H] = sz.split('x').map(Number);
  for (let r = 0; r < +runs; r++) {
    const p = await b.newPage({ viewport: { width: W, height: H } }); const left = [];
    await p.goto(url + (url.includes('?') ? '' : '?debug'), { waitUntil: 'load' }); await wait(4500);
    p.on('request', (q) => { if (q.isNavigationRequest() && q.frame() === p.mainFrame()) left.push('nav ' + q.url()); });   // after the page's own load
    p.on('response', (q) => { if (q.status() >= 400) left.push(`${q.status()} ${q.url()}`); });
    const at = (sel) => p.evaluate((sel) => { const e = document.querySelector(sel); if (!e) return null; const q = e.getBoundingClientRect(); const x = q.left + q.width / 2, y = q.top + q.height / 2;
      const h = document.elementFromPoint(x, y); const a = h && h.closest('a,button'); return { x, y, ok: !!h && (h === e || e.contains(h)), hit: h ? `${h.tagName.toLowerCase()}.${[...h.classList].join('.')} ${a ? (a.getAttribute('href') || a.className) : ''} '${(h.textContent || '').trim().slice(0, 40)}'` : 'none', counter: (document.querySelector('.sp-count, .sp-n, [class*=count]')?.textContent || '').trim().slice(0, 30) }; }, sel);
    const a0 = await at('#ribbon li.after button'); if (a0) await p.mouse.click(a0.x, a0.y); await wait(1200);
    const navs0 = left.length;
    for (let k = 1; k <= +n; k++) {
      const q = await at('button.sp-next'); if (!q) { console.log(`${sz} run ${r} click ${k}: no Next`); break; }
      if (q.x < 0 || q.y < 0 || q.x > W || q.y > H) { console.log(`${sz} run ${r} click ${k}: Next off screen at [${Math.round(q.x)}, ${Math.round(q.y)}] (${q.counter}); the click lands on nothing`); }
      else if (!q.ok) { fails++; console.log(`${sz} run ${r} click ${k}: NEXT-COVERED at [${Math.round(q.x)}, ${Math.round(q.y)}] by ${q.hit} (${q.counter})`); }
      await p.mouse.click(q.x, q.y); await wait(900);
      if (left.length > navs0) { fails++; console.log(`${sz} run ${r} click ${k}: NEXT-LEFT ${left.slice(navs0).join(' ')} (the point held ${q.hit})`); break; }
    }
    console.log(`${sz} run ${r}: ${left.length ? 'left: ' + left.join(' ') : 'stayed'}`);
    await p.close();
  }
}
await b.close();
console.log(`nextprobe: ${fails} fail(s)`);

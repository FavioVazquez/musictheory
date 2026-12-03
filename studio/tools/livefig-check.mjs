// livefig-check.mjs: an sm-livefig host page (StudioModules.LiveFig with a `studio livefig-frame` page). Checks:
// the frame page loads only as the figure nears the viewport; the bridge reports the steps; "Step 1 of N ›" runs the
// next step; the idle tour never starts (no tour after 4 s untouched, its bar hidden); the board is still at rest (the
// figure's SVG does not change over 2 s before any step); no request leaves the frame page; the frame sizes itself;
// the phone (390 px): no overflow, the step controls 44 px. Screenshots if a dir.
// usage: node livefig-check.mjs <chrome> <base url> <host page> [shots dir]
import { chromium } from 'playwright-core';
const [exe, base, page, shots] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe });
const out = {}, errs = [];
for (const [name, vp] of [['desktop', { width: 1280, height: 900 }], ['phone', { width: 390, height: 844, isMobile: true, hasTouch: true }]]) {
  const { width, height, ...rest } = vp;
  const p = await b.newPage({ viewport: { width, height }, ...rest }); p.on('pageerror', e => errs.push(name + ': ' + e)); p.on('console', m => { if (m.type() === 'error') errs.push(name + ' console: ' + m.text()); });
  const reqs = []; p.on('request', r => reqs.push(r.url().replace(base, '')));
  await p.goto(base + page, { waitUntil: 'load' }); await p.waitForTimeout(700);
  const before = reqs.filter(u => /frame\.html/.test(u)).length;
  await p.evaluate(() => document.getElementById('f').scrollIntoView({ block: 'start' }));
  for (let i = 0; i < 40 && !(await p.evaluate(() => window.__f.n > 0)); i++) await p.waitForTimeout(150);
  const fr = p.frames().find(f => /frame\.html/.test(f.url()));
  const svg = () => fr.evaluate(() => { const s = document.querySelector('#figure svg'); return s ? s.innerHTML.length + ':' + s.innerHTML.slice(-400) : ''; });
  const a = await svg(); await p.waitForTimeout(2000); const c = await svg();
  const r = { frame_requests_before_scroll: before, steps: await p.evaluate(() => window.__f.n), label: await p.evaluate(() => window.__f.lab.textContent), button: await p.evaluate(() => window.__f.next.textContent),
    still_at_rest: a === c, frame_h: await p.evaluate(() => window.__f.frame.getBoundingClientRect().height) };
  await p.click('.sm-lf-next'); await p.waitForTimeout(700);
  r.after_next = await p.evaluate(() => ({ step: window.__f.step, button: window.__f.next.textContent, label: window.__f.lab.textContent, state: window.__f.root.dataset.state }));
  await p.waitForTimeout(4200);
  r.tour = await fr.evaluate(() => ({ on: window.Figure.current.tour(), bar: getComputedStyle(document.querySelector('.fg-tour')).display }));
  r.other_requests = reqs.filter(u => !/^(fig\.html|studio-modules\/|[a-z0-9-]+\/(frame\.html|showtime\/|job\/))/.test(u) && !u.startsWith('data:'));  // the frame's own files only
  if (name === 'phone') r.layout = await p.evaluate(() => ({ page_w: document.documentElement.scrollWidth, small: [...document.querySelectorAll('.sm-lf-prev,.sm-lf-next')].filter(e => { const q = e.getBoundingClientRect(); return q.width < 43.5 || q.height < 43.5; }).length }));
  if (shots) await p.locator('#f').screenshot({ path: `${shots}/livefig-${name}.png` });
  out[name] = r;
  await p.close();
}
console.log(JSON.stringify({ ...out, errors: errs }, null, 1));
await b.close();

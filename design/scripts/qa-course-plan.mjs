// Write the QA gate's state plans for a Listen chapter (design lane, 2026-11-25; critique/QA.md). A chapter is ~28,000 px
// with dozens of folds and play controls, so its plan is generated from the page, at 1440 and 390:
//   CHROME_PATH=<chromium> node design/scripts/qa-course-plan.mjs <course-root-url> <slug> <outdir>
// Writes <outdir>/course-<slug>.json and <outdir>/course-<slug>-open.json:
//  - closed: the scroll stops as built; one state per play or toggle control (the nth visible one, clicked, then a
//    3 s wait as its own step, so the capture shows the plate, aid or demo after Play); one sweep-only state per
//    viewport down the page (capture false) so qa-interact clicks every control on screen there;
//  - open: the same stops with every fold opened, every "Show the answer" and guide "Show" shown, and each choice
//    question answered with its right option (2026-11-25: the choice feedback and guide answers were never captured).
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
const [root, slug, out] = process.argv.slice(2);
const url = `${root.replace(/\/$/, '')}/${slug}/index.html`;
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox'] });
// a control a reader plays or toggles: buttons outside the header and the sound control, except "Show the answer"
const SEL = 'button';
const census = async (w) => {
  const p = await browser.newPage();
  await p.setViewport(w < 500 ? { width: w, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { width: w, height: 900 });
  await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 });
  const r = await p.evaluate(() => {
    const kinds = {};
    for (const e of document.querySelectorAll('button')) {
      if (e.offsetParent === null || e.closest('header, nav, .mt-sound, details:not([open])') || e.classList.contains('ask-show')) continue;
      const k = e.getAttribute('class') ? 'button.' + e.getAttribute('class').trim().split(/\s+/)[0] : 'button:not([class])';
      kinds[k] = (kinds[k] || 0) + 1;
    }
    return { kinds, H: document.documentElement.scrollHeight, vh: innerHeight };
  });
  await p.close(); return r;
};
const a = await census(1440), b = await census(390);
await browser.close();
const states = [];
const kinds = { ...a.kinds }; for (const [k, n] of Object.entries(b.kinds)) kinds[k] = Math.max(kinds[k] || 0, n);
// inline clip buttons (button.hear) change little on screen: the sweep checks their sound, and they get no capture
const NOSHOT = ['button.hear'];
for (const [k, n] of Object.entries(kinds)) if (!NOSHOT.includes(k)) for (let i = 1; i <= n; i++)
  states.push({ id: `play-${k.replace(/^button[.:]?/, '').replace(/[^a-z0-9-]+/gi, '') || 'btn'}-${String(i).padStart(2, '0')}`, steps: [{ click: k, nth: i, after: 300 }, { wait: 3000 }], interact: false });
const views = Math.max(Math.ceil(a.H / a.vh), Math.ceil(b.H / b.vh));
for (let k = 0; k < views; k++) states.push({ id: `view-${String(k).padStart(3, '0')}`, steps: [{ eval: `scrollTo({ top: ${k} * innerHeight, behavior: 'instant' })` }, { wait: 900 }], capture: false });
const base = { url, widths: [1440, 390], stops: 0.5, settle: 4000 };
fs.mkdirSync(out, { recursive: true });
fs.writeFileSync(`${out}/course-${slug}.json`, JSON.stringify({ ...base, states }, null, 1));
fs.writeFileSync(`${out}/course-${slug}-open.json`, JSON.stringify({ ...base, prepare: [{ eval: "document.querySelectorAll('details').forEach((d) => { d.open = true; }); document.querySelectorAll('button.ask-show').forEach((b) => b.click()); document.querySelectorAll('.sm-lg-show').forEach((b) => b.click()); document.querySelectorAll('.choose').forEach((c) => { const r = c.querySelector('button.choose-o[data-right=\"1\"]') || c.querySelector('button.choose-o'); if (r) r.click(); })" }, { wait: 1500 }], states: [] }, null, 1));
console.log(`${slug}: ${states.filter((s) => s.capture !== false).length} play states (${JSON.stringify(kinds)}), ${views} sweep views; page ${a.H} / ${b.H} px`);

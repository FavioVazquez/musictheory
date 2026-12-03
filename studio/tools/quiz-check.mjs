// quiz-check.mjs: a ListeningGuide quiz on the demo page: tap near two of three targets, reveal, read the result.
import { chromium } from 'playwright-core';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const exe = path.join(here, '..', '.browsers', 'chromium_headless_shell-1254', 'chrome-headless-shell-linux64', 'chrome-headless-shell');
const [url, shots] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const page = await (await browser.newContext({ viewport: { width: 1440, height: 1000 } })).newPage();
const errs = []; page.on('pageerror', e => errs.push(String(e)));
await page.goto(url, { waitUntil: 'load' }); await page.waitForTimeout(2000);
const r = await page.evaluate(async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const spec = JSON.parse(JSON.stringify(window.__guides[3].spec));  // Livery Stable Blues
  spec.id += '-quiz'; spec.quiz = { prompt_html: 'Tap at each <b>break</b>: the band stops and one instrument plays alone.', targets: [10000, 14000, 18000], tolerance_ms: 400, label: 'Break!' };
  const el = document.createElement('div'); document.getElementById('guides').prepend(el);
  const g = new StudioModules.ListeningGuide(el, spec); window.QG = g; el.scrollIntoView();
  g.seek(9700); await g.play(); await wait(450); g._tap();   // ~10.15 s: within 400 ms of 10.0 s
  g.seek(13600); await wait(300); g._tap();                   // ~13.9 s: hit
  g.seek(16000); await wait(200); g._tap();                   // 16.2 s: an extra tap, no target near
  g.pause(); g._reveal();
  return { taps: g.quiz.taps.map(Math.round), result: el.querySelector('.sm-lg-q-result').textContent,
           hits: el.querySelectorAll('.sm-lg-q-target.hit').length, misses: el.querySelectorAll('.sm-lg-q-target.miss').length, tapMarks: el.querySelectorAll('.sm-lg-q-tapmark').length };
});
await page.screenshot({ path: path.join(shots, 'guide-quiz.png') });
console.log(JSON.stringify({ ...r, errors: errs }, null, 1));
await browser.close();

// Listening-guide seek check (design lane, 2026-11-25; C30): click every guide note (button.sm-lg-li) in a fresh page,
// wait, and read where the player really is. A note "lands" when the guide's time readout (.sm-lg-time) shows the
// note's own time, up to 3.5 s after it (the playing element's currentTime is logged when readable). Run it once on serve_range and once on a plain
// http.server (no Range): without Range a seek can snap back to 0:00 (C30's cause).
//   CHROME_PATH=<chromium> node design/scripts/guide-seek-check.mjs <chapter-url> <outfile.json> [width]
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [url, outFile, width = '1440'] = process.argv.slice(2);
const w = +width;
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const secs = (s) => { const m = /(\d+):(\d\d)(?:\.(\d))?/.exec(s || ''); return m ? +m[1] * 60 + +m[2] + (m[3] ? +m[3] / 10 : 0) : null; };
async function page() {
  const ctx = await browser.createBrowserContext(); const p = await ctx.newPage();
  await p.setViewport(w < 500 ? { width: w, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { width: w, height: 900 });
  await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(3000);
  return { p, ctx };
}
const first = await page();
const n = await first.p.evaluate(() => document.querySelectorAll('button.sm-lg-li').length);
await first.ctx.close();
const res = [];
for (let k = 0; k < n; k++) {
  const { p, ctx } = await page();
  const label = await p.evaluate((k) => { const b = document.querySelectorAll('button.sm-lg-li')[k]; const row = b.closest('li, .sm-lg-row, div') || b; return (row.textContent || '').trim().slice(0, 60); }, k);
  const h = await p.evaluateHandle((k) => document.querySelectorAll('button.sm-lg-li')[k], k);
  await h.asElement().evaluate((e) => e.scrollIntoView({ block: 'center' })); await sleep(300);
  await h.asElement().click(); await sleep(2500);
  const st = await p.evaluate(() => {
    const auds = [...document.querySelectorAll('audio, video')];
    const playing = auds.find((a) => !a.paused) || null;
    const seekable = playing && playing.seekable.length ? [playing.seekable.start(0), playing.seekable.end(playing.seekable.length - 1)] : null;
    const readout = [...document.querySelectorAll('.sm-lg-time')].map((e) => e.textContent.trim());
    return { playing: !!playing, t: playing ? +playing.currentTime.toFixed(2) : null, seekable, readout };
  });
  const target = secs(label);
  // judged on the guide's own readout (".sm-lg-time", "m:ss / m:ss"): the guide's audio is not always a DOM element,
  // so currentTime may be unreadable (2026-11-25: t was null on every course chapter)
  const shown = st.readout.map((r) => secs(r)).filter((v) => v != null);
  const ok = target != null && shown.some((v) => v >= Math.floor(target) - 0.5 && v <= target + 3.5);
  res.push({ k: k + 1, label, target, ...st, ok });
  console.log(`${ok ? 'OK  ' : 'MISS'} note ${k + 1} "${label.slice(0, 40)}" target ${target} -> t ${st.t} readout ${st.readout.join('|')} seekable ${JSON.stringify(st.seekable)}`);
  await ctx.close();
}
fs.writeFileSync(outFile, JSON.stringify(res, null, 1));
console.log(`${res.filter((r) => r.ok).length}/${res.length} notes land`);
await browser.close();

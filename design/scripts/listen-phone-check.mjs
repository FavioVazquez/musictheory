// Listen on the phone, spec 3.6 (INNER-SECTIONS.md section 9), at 390 x 844 @3x with touch (design lane, 2026-11-24):
//   P1 the bar's line names the experiment ("This site's experiment ...") and links to Experiment
//   P2 the cover shows at most 5 events, then a 44 px "All N turning points"; title, a play control and the events on the first screen
//   P3 the scene bar: chips 44 px high, no chip cut mid-word inside itself, the bar steps away on scroll down and returns
//      on scroll up; scroll-padding-top covers the bar
//   P4 sidenote lists are not shown under paragraphs; a closed 44 px "N notes" disclosure instead
//   P5 the staff rule carries the span and is not a control (aria-hidden, no pointer events, no pointer cursor)
//   CHROME_PATH=<chromium> node design/scripts/listen-phone-check.mjs <chapter-url> <outdir>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [url, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const res = [];
const rec = (id, name, ok, ev) => { res.push({ id, name, status: ok ? 'PASS' : 'FAIL', ev }); console.log(`${ok ? 'PASS' : 'FAIL'} ${id} ${name}: ${ev}`); };
const p = await browser.newPage();
await p.setViewport({ width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 });
await p.evaluate(() => document.fonts && document.fonts.ready); await sleep(1500);
await p.screenshot({ path: `${out}/phone-first.png` });
const vis = `(e) => { if (!e) return false; const s = getComputedStyle(e), b = e.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > 0.05 && b.width > 0 && b.height > 0; }`;
const first = await p.evaluate((visS) => {
  const vis = eval(visS);
  const line = [...document.querySelectorAll('p, div, span')].filter((e) => vis(e) && /This site.s experiment/.test(e.textContent) && e.children.length < 6).sort((a, b) => a.textContent.length - b.textContent.length)[0];
  const link = line && line.querySelector('a[href*="experiment"]');
  const yrs = [...document.querySelectorAll('.cv-years .yr')].filter(vis);
  const all = document.querySelector('.cv-all'), ab = all && all.getBoundingClientRect();
  const h1 = document.querySelector('h1'), hb = h1 && h1.getBoundingClientRect();
  const play = [...document.querySelectorAll('button')].filter((b) => vis(b) && /play|hear/i.test(b.textContent + ' ' + (b.getAttribute('aria-label') || '')) && b.getBoundingClientRect().top + scrollY < innerHeight)[0];
  return { line: line ? line.textContent.trim().slice(0, 140) : null, link: link ? link.getAttribute('href') : null, years: yrs.length, yearsTop: yrs.map((y) => Math.round(y.getBoundingClientRect().top)), all: all && vis(all) ? { text: all.textContent.trim(), h: Math.round(ab.height), top: Math.round(ab.top) } : null, h1: hb ? Math.round(hb.top) : null, play: play ? { text: play.textContent.trim().slice(0, 40), top: Math.round(play.getBoundingClientRect().top) } : null };
}, vis);
rec('P1', "the bar's line names the experiment and links to it", !!first.line && !!first.link, `${JSON.stringify(first.line)} -> ${first.link}`);
rec('P2', 'cover: at most 5 events, then a 44 px "All N turning points"; title and play on the first screen', first.years > 0 && first.years <= 5 && !!first.all && first.all.h >= 44 && first.h1 != null && first.h1 < 844 && !!first.play, JSON.stringify({ years: first.years, yearsTop: first.yearsTop, all: first.all, h1: first.h1, play: first.play }));
// P3 the scene bar
const story = await p.evaluate(() => { const s = document.querySelector('#story'); return s ? s.getBoundingClientRect().top + scrollY : 1500; });
await p.evaluate((y) => scrollTo(0, y + 200), story); await sleep(700);
const barA = await p.evaluate((visS) => {
  const vis = eval(visS); const rail = document.querySelector('.rail'); if (!rail) return null; const rb = rail.getBoundingClientRect();
  const chips = [...rail.querySelectorAll('.rail-scenes a')].filter(vis).map((a) => { const b = a.getBoundingClientRect(); return { t: a.textContent.trim().replace(/\s+/g, ' '), h: Math.round(b.height), cut: a.scrollWidth > a.clientWidth + 1, l: Math.round(b.left), r: Math.round(b.right) }; });
  return { h: Math.round(rb.height), top: Math.round(rb.top), chips, spt: getComputedStyle(document.documentElement).scrollPaddingTop };
}, vis);
for (let i = 0; i < 6; i++) { await p.evaluate(() => scrollBy(0, 120)); await sleep(120); }
await sleep(500);
const down = await p.evaluate(() => { const r = document.querySelector('.rail'); const b = r.getBoundingClientRect(); return { cls: r.className, bottom: Math.round(b.bottom) }; });
await p.screenshot({ path: `${out}/phone-scrolled-down.png` });
for (let i = 0; i < 3; i++) { await p.evaluate(() => scrollBy(0, -80)); await sleep(120); }
await sleep(500);
const up = await p.evaluate(() => { const r = document.querySelector('.rail'); const b = r.getBoundingClientRect(); return { cls: r.className, bottom: Math.round(b.bottom) }; });
const chipsOk = barA && barA.chips.length > 0 && barA.chips.every((c) => c.h >= 44 && !c.cut);
const sptOk = barA && parseFloat(barA.spt) >= barA.h - 2;
rec('P3', 'scene bar: 44 px whole chips; steps away on scroll down, returns on scroll up; scroll-padding covers it', chipsOk && down.bottom <= 2 && up.bottom > 10 && sptOk, JSON.stringify({ bar: barA && { h: barA.h, spt: barA.spt, chips: barA.chips.slice(0, 8) }, down, up }));
// P4 notes
const notes = await p.evaluate((visS) => {
  const vis = eval(visS);
  const loose = [...document.querySelectorAll('.sn-m')].filter((e) => vis(e) && !e.closest('details')).length;
  const ds = [...document.querySelectorAll('details.sn-d')].filter(vis);
  const s = ds.map((d) => ({ open: d.open, h: Math.round(d.querySelector('summary').getBoundingClientRect().height), t: d.querySelector('summary').textContent.trim() }));
  return { loose, n: ds.length, open: s.filter((x) => x.open).length, minH: Math.min(...s.map((x) => x.h)), sample: s.slice(0, 3) };
}, vis);
rec('P4', 'no loose note lists; closed 44 px "N notes" disclosures', notes.loose === 0 && notes.n > 0 && notes.open === 0 && notes.minH >= 44 && notes.sample.every((x) => /^\d+ notes?$/.test(x.t)), JSON.stringify(notes));
// P5 the staff rule
const rule = await p.evaluate((visS) => {
  const vis = eval(visS);
  const rs = [...document.querySelectorAll('.staffrule')];
  const shown = rs.filter(vis);
  const bad = shown.filter((r) => r.getAttribute('aria-hidden') !== 'true' || getComputedStyle(r).pointerEvents !== 'none' || getComputedStyle(r).cursor === 'pointer');
  const labels = [...new Set(shown.map((r) => (r.querySelector('.sr-l') || {}).textContent || ''))];
  return { all: rs.length, shown: shown.length, bad: bad.length, labels };
}, vis);
rec('P5', 'staff rule labelled with the span; not a control', rule.bad === 0 && (rule.shown === 0 || rule.labels.every((l) => l.trim().length > 0)), JSON.stringify(rule));
fs.writeFileSync(`${out}/listen-phone-check.json`, JSON.stringify(res, null, 1));
await browser.close();

// Page-wide sound control checks for the gate (design lane, 2026-11-24; INNER-SECTIONS.md section 11):
//   S1 the control sits at the end of the doors group, 24 px after it; desktop has a slider; phone target >= 44 px
//   S2 a fresh session's level is 0.7; nothing sounds before a press
//   S3 a press fades in over >= 0.5 s; a second press (pause) fades out over about 0.15 s
//   S4 one sound at a time: starting a second clip stops the first
//   S5 M toggles mute, and the level and mute survive a reload (where the mute is stored is reported, not judged: the
//      studio's sound bus moved it from localStorage 'mt-muted' to sessionStorage, mute for this session only)
//   CHROME_PATH=<chromium> node design/scripts/sound-check.mjs <page-url> <outdir>
// Fades are read from the Web Audio gain automation (setValueAtTime then linearRampToValueAtTime on the same param).
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [url, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const res = [];
const rec = (id, name, ok, ev) => { res.push({ id, name, status: ok == null ? 'INFO' : ok ? 'PASS' : 'FAIL', ev }); console.log(`${ok == null ? 'INFO' : ok ? 'PASS' : 'FAIL'} ${id} ${name}: ${ev}`); };
const hook = () => {
  window.__snd = { ramps: [], started: 0, playing: 0 };
  const P = AudioParam.prototype, sv = P.setValueAtTime, lr = P.linearRampToValueAtTime, st = P.setTargetAtTime;
  P.setValueAtTime = function (v, t) { this.__t0 = t; this.__v0 = v; return sv.call(this, v, t); };
  P.linearRampToValueAtTime = function (v, t) { window.__snd.ramps.push({ kind: 'linear', from: +(this.__v0 ?? NaN).toFixed(3), to: +v.toFixed(3), secs: +(t - (this.__t0 ?? t)).toFixed(3), at: performance.now() | 0 }); return lr.call(this, v, t); };
  P.setTargetAtTime = function (v, t, tc) { window.__snd.ramps.push({ kind: 'target', to: +v.toFixed(3), tc, at: performance.now() | 0 }); return st.call(this, v, t, tc); };
  for (const C of [window.AudioBufferSourceNode, window.AudioScheduledSourceNode]) { if (!C) continue; const Q = C.prototype, s0 = Q.start; Q.start = function (...a) { window.__snd.started++; return s0.apply(this, a); }; }
  const p0 = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function (...a) { const r = p0.apply(this, a); r.then(() => window.__snd.playing++, () => {}); return r; };
};
async function open(phone, keepStorage) {
  const ctxB = keepStorage || await browser.createBrowserContext();
  const p = await ctxB.newPage();
  await p.setViewport(phone ? { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { width: 1440, height: 900 });
  await p.evaluateOnNewDocument(hook);
  await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 });
  await sleep(1500);
  return { p, ctxB };
}
const fades = (rs) => rs.filter((r) => r.kind === 'linear' && r.secs > 0.02);

// desktop
{
  const { p, ctxB } = await open(false);
  const geo = await p.evaluate(() => {
    const c = document.querySelector('.mt-sound'); if (!c) return null;
    const doors = c.parentElement, kids = [...doors.children].filter((e) => e !== c && getComputedStyle(e).display !== 'none');
    const prev = kids.filter((e) => e.getBoundingClientRect().right <= c.getBoundingClientRect().left + 1).pop();
    const cb = c.getBoundingClientRect(), pb = prev && prev.getBoundingClientRect();
    const last = [...doors.children].pop() === c, slider = c.querySelector('input[type=range]');
    return { parent: doors.className, last, gap: pb ? Math.round(cb.left - pb.right) : null, slider: !!slider && getComputedStyle(slider).display !== 'none', w: Math.round(cb.width), h: Math.round(cb.height), text: c.innerText.trim(), vol: window.MTSound && window.MTSound.volume, muted: window.MTSound && window.MTSound.muted };
  });
  rec('S1', 'control at the end of the doors, 24 px gap, slider (desktop)', !!geo && geo.last && geo.gap != null && Math.abs(geo.gap - 24) <= 2 && geo.slider, JSON.stringify(geo));
  const before = await p.evaluate(() => ({ s: window.__snd.started, m: window.__snd.playing }));
  rec('S2', 'first level 0.7, nothing sounds before a press', !!geo && Math.abs(geo.vol - 0.7) < 1e-6 && before.s + before.m === 0, `volume ${geo && geo.vol}, sources ${before.s}, media ${before.m}`);
  const hears = await p.$$('button.hear');
  if (hears.length >= 2) {
    await hears[0].evaluate((e) => e.scrollIntoView({ block: 'center' })); await sleep(300);
    await p.evaluate(() => { window.__snd.ramps = []; });
    await hears[0].click(); await sleep(1500);
    const inR = await p.evaluate(() => window.__snd.ramps);
    const fin = fades(inR).filter((r) => r.to > r.from);
    rec('S3a', 'a press fades in over >= 0.5 s', fin.length > 0 && fin.every((r) => r.secs >= 0.5 - 1e-3), JSON.stringify(fin.slice(0, 4)));
    await p.evaluate(() => { window.__snd.ramps = []; });
    await hears[0].click(); await sleep(600);
    const outR = fades(await p.evaluate(() => window.__snd.ramps)).filter((r) => r.to < (r.from || 1));
    rec('S3b', 'a second press fades out over about 0.15 s', outR.length > 0 && outR.every((r) => Math.abs(r.secs - 0.15) <= 0.03), JSON.stringify(outR.slice(0, 4)));
    // one at a time
    await hears[0].click(); await sleep(800);
    await hears[1].evaluate((e) => e.scrollIntoView({ block: 'center' })); await sleep(300);
    await p.evaluate(() => { window.__snd.ramps = []; });
    await hears[1].click(); await sleep(1200);
    const st = await p.evaluate(() => [...document.querySelectorAll('button.hear')].slice(0, 2).map((b) => b.getAttribute('aria-pressed')));
    const oneR = await p.evaluate(() => window.__snd.ramps);
    rec('S4', 'one sound at a time (second clip stops the first, with a fade out)', st[0] === 'false' && st[1] === 'true' && fades(oneR).some((r) => r.to < 0.01 && Math.abs(r.secs - 0.15) <= 0.03), `aria-pressed ${JSON.stringify(st)}; ramps ${JSON.stringify(fades(oneR).slice(0, 4))}`);
    await hears[1].click(); await sleep(400);
  } else rec('S3', 'fades', false, `only ${hears.length} button.hear on the page`);
  await p.keyboard.press('m'); await sleep(200);
  const m1 = await p.evaluate(() => ({ muted: window.MTSound.muted, store: [...Object.keys(sessionStorage).filter((k) => /mut/i.test(k)).map((k) => 'session:' + k + '=' + sessionStorage.getItem(k)), ...Object.keys(localStorage).filter((k) => /mut/i.test(k)).map((k) => 'local:' + k + '=' + localStorage.getItem(k))].join(' '), label: document.querySelector('.mt-sound button').getAttribute('aria-label') }));
  await p.evaluate(() => window.MTSound.setVolume(0.4)); await p.keyboard.press('m'); await sleep(200);
  await p.reload({ waitUntil: 'networkidle0' }); await sleep(1000);
  const m2 = await p.evaluate(() => ({ vol: window.MTSound.volume, muted: window.MTSound.muted }));
  rec('S5', 'M mutes, level and mute survive a reload', m1.muted === true && Math.abs(m2.vol - 0.4) < 1e-6 && m2.muted === true, `after M ${JSON.stringify(m1)}; after setVolume(0.4) and M again, then reload ${JSON.stringify(m2)} (setVolume unmutes, so the second M mutes)`);
  await p.screenshot({ path: `${out}/sound-desktop.png`, clip: { x: 0, y: 0, width: 1440, height: 120 } });
  await ctxB.close();
}
// phone
{
  const { p, ctxB } = await open(true);
  const g = await p.evaluate(() => { const c = document.querySelector('.mt-sound'); if (!c) return null; const b = c.querySelector('button'), bb = b.getBoundingClientRect(), s = c.querySelector('input[type=range]'); return { w: Math.round(bb.width), h: Math.round(bb.height), slider: !!s && getComputedStyle(s).display !== 'none' && s.getBoundingClientRect().width > 0, inView: bb.right <= innerWidth && bb.left >= 0, text: c.innerText.trim() }; });
  rec('S1p', 'phone: a 44 px sound button in the bar, in view', !!g && g.w >= 44 && g.h >= 44 && g.inView, JSON.stringify(g));
  // the level on the phone: an inline slider, or the section 11 sheet opened by the chevron (or a long press on the mute button)
  let sheet = null;
  if (g && !g.slider) {
    const chev = await p.$('.mt-sound-chev');
    if (chev) await chev.tap(); else { const m = await p.$('.mt-sound-mute'); if (m) { const b = await m.boundingBox(); await p.touchscreen.touchStart(b.x + b.width / 2, b.y + b.height / 2); await sleep(700); await p.touchscreen.touchEnd(); } }
    await sleep(400);
    sheet = await p.evaluate(() => { const sh = document.querySelector('.mt-sound-sheet'); if (!sh || sh.hidden || getComputedStyle(sh).display === 'none') return { open: false }; const r = sh.querySelector('input[type=range]'), sw = sh.querySelector('[role=switch]'), rb = r && r.getBoundingClientRect(), sb = sh.getBoundingClientRect(); const doors = [...document.querySelectorAll('.doors-nav a')].map((a) => a.getBoundingClientRect()); const covers = doors.some((d) => !(d.bottom <= sb.top || d.top >= sb.bottom || d.right <= sb.left || d.left >= sb.right)); return { open: true, via: document.querySelector('.mt-sound-chev') ? 'chevron' : 'long press', sliderH: rb ? Math.round(rb.height) : 0, mute: !!sw, coversDoors: covers }; });
    if (sheet.open) { await p.keyboard.press('Escape'); await sleep(300); sheet.closedByEscape = await p.evaluate(() => { const sh = document.querySelector('.mt-sound-sheet'); return !sh || sh.hidden || getComputedStyle(sh).display === 'none'; }); }
  }
  rec('S1q', 'phone: the level is reachable (inline, or the sheet: 44 px slider, Mute switch, Escape closes, doors uncovered)', !!g && (g.slider || (!!sheet && sheet.open && sheet.sliderH >= 44 && sheet.mute && sheet.closedByEscape && !sheet.coversDoors)), g && g.slider ? 'slider shown inline' : JSON.stringify(sheet));
  await p.screenshot({ path: `${out}/sound-phone.png`, clip: { x: 0, y: 0, width: 390, height: 120 } });
  await ctxB.close();
}
fs.writeFileSync(`${out}/sound-check.json`, JSON.stringify(res, null, 1));
await browser.close();

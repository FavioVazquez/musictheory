// star-tap-check.mjs: the Explore map's stars sound when tapped on a phone (design QA X6, 2026-11-25: 16 of 16 phone taps
// were silent because an earlier page in the same browser had pressed mute, and the mute was kept across visits).
// In one phone browser profile: (1) a first page presses the sound control's mute and closes; (2) `n` bright stars are
// tapped, each in a fresh page of the same profile, and each must sound above -60 dBFS within 2.5 s (every AudioContext
// tapped by an analyser at its destination); (3) a page muted in place, then a star tapped: the control must say
// "Sound is off" with a "Turn on" button, and the button must bring the sound back.
// usage: node star-tap-check.mjs <chrome> <atlas url> [n=8]
import { chromium } from 'playwright-core';
const [exe, url, nA] = process.argv.slice(2);
const n = +(nA || 8);
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
await ctx.addInitScript(() => {
  window.__lvl = 0;
  const oc = AudioNode.prototype.connect, taps = new WeakMap();
  const tap = c => { if (taps.has(c)) return taps.get(c); const an = c.createAnalyser(), buf = new Float32Array(2048); taps.set(c, an);
    const poll = () => { try { an.getFloatTimeDomainData(buf); for (const v of buf) if (Math.abs(v) > window.__lvl) window.__lvl = Math.abs(v); } catch (e) { /* closed */ } setTimeout(poll, 30); }; poll(); return an; };
  AudioNode.prototype.connect = function (d, ...r) { const x = oc.call(this, d, ...r); try { if (d instanceof AudioDestinationNode) oc.call(this, tap(d.context)); } catch (e) { /* ignore */ } return x; };
});
const open = async () => { const p = await ctx.newPage(); await p.goto(url, { waitUntil: 'load' }); await p.waitForFunction(() => window.__atlasDebug, null, { timeout: 30000 }); await p.waitForTimeout(2500); return p; };
const out = { muted_by_earlier_page: false, taps: [], silent: 0, muted_note: null, errors: [] };
// (1) an earlier page mutes
{ const p = await open(); await p.tap('.mt-sound-mute'); await p.waitForTimeout(300); out.muted_by_earlier_page = await p.evaluate(() => window.MTSound.muted); await p.close(); }
// the stars: bright points on the map canvas, away from text and controls
const p0 = await open();
const pts = await p0.evaluate(n => {
  const c = document.querySelector('canvas.stars'), g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data, dpr = devicePixelRatio, found = [];
  const keep = [...document.querySelectorAll('.atlas-head, .survey, .bar, .leans *, .key')].map(e => e.getBoundingClientRect());
  for (let y = 0; y < c.height; y += 4) for (let x = 0; x < c.width; x += 4) { const k = (y * c.width + x) * 4; const L = 0.2126 * d[k] + 0.7152 * d[k + 1] + 0.0722 * d[k + 2];
    const px = x / dpr, py = y / dpr; if (L > 140 && !keep.some(q => px >= q.left - 4 && px <= q.right + 4 && py >= q.top - 4 && py <= q.bottom + 4)) found.push([px, py, L]); }
  found.sort((a, b) => b[2] - a[2]); const pick = []; for (const f of found) { if (pick.every(q => Math.hypot(q[0] - f[0], q[1] - f[1]) > 40)) pick.push(f); if (pick.length >= n) break; }
  return pick.map(([x, y]) => [Math.round(x), Math.round(y)]);
}, n);
await p0.close();
// (2) each star in a fresh page of the same profile
for (const [x, y] of pts) {
  const p = await open(); p.on('pageerror', e => out.errors.push(String(e)));
  await p.evaluate(() => { window.__lvl = 0; });
  await p.touchscreen.tap(x, y); await p.waitForTimeout(2500);
  const r = await p.evaluate(() => ({ lvl: window.__lvl, drawer: !document.querySelector('.drawer').hidden, muted: window.MTSound.muted }));
  const db = r.lvl > 0 ? +(20 * Math.log10(r.lvl)).toFixed(1) : null;
  out.taps.push({ x, y, db, drawer: r.drawer, muted: r.muted });
  if (!(r.lvl > 0.001)) out.silent++;
  await p.close();
}
// (3) muted in place, then a star: the control says so, and "Turn on" brings the sound back
if (pts.length) {
  const p = await open(); await p.tap('.mt-sound-mute'); await p.waitForTimeout(200);
  await p.touchscreen.tap(pts[0][0], pts[0][1]); await p.waitForTimeout(1500);
  const note = await p.evaluate(() => { const e = document.querySelector('.mt-sound-note'); return e && !e.hidden ? e.textContent : null; });
  let back = null;
  if (note) { await p.evaluate(() => { window.__lvl = 0; }); await p.tap('.mt-sound-note button'); await p.waitForTimeout(1200); back = await p.evaluate(() => ({ muted: window.MTSound.muted, lvl: window.__lvl })); }
  out.muted_note = { note, after_turn_on: back };
  await p.close();
}
await b.close();
const ok = pts.length >= Math.min(n, 4) && out.silent === 0 && out.muted_note && out.muted_note.note && out.muted_note.after_turn_on && !out.muted_note.after_turn_on.muted && out.muted_note.after_turn_on.lvl > 0.001 && !out.errors.length;
console.log(JSON.stringify({ ok, ...out }, null, 1));
process.exit(ok ? 0 : 1);

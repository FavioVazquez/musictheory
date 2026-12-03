// xray-check.mjs: an sm-xray host page (StudioModules.XRay with a `studio xray-frame` page). Checks: nothing but the
// poster loads before the press (no frame page, no clip); the press loads the frame, the film plays through the
// bus (the gain rises over 0.5 s to the level) and the drawing runs (the canvas changes); the host is a clock (time
// advances); the level and mute reach the frame; pause fades (0.15 s) and holds; a pad plays the next event of its
// kind; the phone (390 px): no overflow, 44 px targets; reduced motion: the parts list shown. Screenshots if a dir.
// usage: node xray-check.mjs <chrome> <base url of the host page dir> [shots dir]
import { chromium } from 'playwright-core';
const [exe, base, shots] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const out = {}, errs = [];
{
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } }); p.on('pageerror', e => errs.push(String(e)));
  const reqs = []; p.on('request', r => reqs.push(r.url().replace(base, '')));
  await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(800);
  out.before_press = { requests: reqs.filter(u => /frame\.html|clip\./.test(u)), state: await p.evaluate(() => window.__x.root.dataset.state) };
  if (shots) await p.screenshot({ path: `${shots}/xray-poster.png`, fullPage: true });
  await p.click('.sm-xr-big');
  const fr = () => p.frames().find(f => /frame\.html/.test(f.url()));
  for (let i = 0; i < 40 && !(fr() && await p.evaluate(() => window.__x._ready)); i++) await p.waitForTimeout(150);
  const f = fr();
  const gain = () => f.evaluate(() => { const a = document.getElementById('clip'); return a._mtGain ? +a._mtGain.gain.value.toFixed(3) : +a.volume.toFixed(3); });
  const ramp = []; for (let i = 0; i < 4; i++) { ramp.push(await gain()); await p.waitForTimeout(180); }
  const sig = () => f.evaluate(() => { const c = document.getElementById('cv'), g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data; let s = 0; for (let i = 0; i < d.length; i += 4097) s += d[i] + d[i + 3]; return s; });
  const s1 = await sig(); await p.waitForTimeout(900); const s2 = await sig();
  out.playing = { requests_after: reqs.filter(u => /frame\.html|clip\./.test(u)).length, state: await p.evaluate(() => window.__x.root.dataset.state), gain_ramp: ramp,
    host_ms: await p.evaluate(() => Math.round(window.__x.time)), frame_ms: await f.evaluate(() => Math.round(document.getElementById('clip').currentTime * 1000)), canvas_changes: s1 !== s2,
    via: await f.evaluate(() => (document.getElementById('clip')._mtGain ? 'web audio gain' : 'element volume')) };
  if (shots) await p.screenshot({ path: `${shots}/xray-playing.png`, fullPage: true });
  await p.evaluate(() => window.MTSound.setVolume(0.4)); await p.waitForTimeout(250);
  const vol = await gain();
  await p.evaluate(() => window.MTSound.setMuted(true)); await p.waitForTimeout(250);
  const muted = await gain();
  await p.evaluate(() => { window.MTSound.setMuted(false); window.MTSound.setVolume(0.7); }); await p.waitForTimeout(300);
  await p.evaluate(() => window.__x.pause()); await p.waitForTimeout(70);
  const mid = await gain(); await p.waitForTimeout(400);
  out.bridge = { at_04: vol, muted, pause_after_70ms: mid, paused: await f.evaluate(() => document.getElementById('clip').paused), host_state: await p.evaluate(() => window.__x.root.dataset.state) };
  out.pads = await p.evaluate(async () => { const x = window.__x; if (!x.pads.length) return null; const shown = getComputedStyle(x.padRow).display; const t0 = x.time; x.pad(x.pads[0]); await new Promise(r => setTimeout(r, 700)); return { pads: x.pads.map(q => q.label), shown_when_paused: shown, playing: x.playing, moved_from: Math.round(t0), to: Math.round(x.time) }; });
  await p.waitForTimeout(1200);
  out.after_pad = await p.evaluate(() => ({ playing: window.__x.playing, state: window.__x.root.dataset.state }));
  await p.close();
}
{
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }); p.on('pageerror', e => errs.push(String(e)));
  await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(600);
  await p.tap('.sm-xr-big'); await p.waitForTimeout(1500);
  out.phone = await p.evaluate(() => {
    const W = document.documentElement.clientWidth;
    const small = [...document.querySelectorAll('.sm-xr-big,.sm-xr-ring,.sm-xr-pad,.mt-sound-mute')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.width < 43.5 || r.height < 43.5); }).map(e => e.className);
    return { page_w: document.documentElement.scrollWidth, W, small_targets: small };
  });
  if (shots) await p.screenshot({ path: `${shots}/xray-phone.png`, fullPage: true });
  await p.close();
}
{
  const p = await b.newPage({ viewport: { width: 1280, height: 900 }, reducedMotion: 'reduce' }); p.on('pageerror', e => errs.push(String(e)));
  await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(500);
  out.reduced = { parts_list: await p.evaluate(() => getComputedStyle(document.querySelector('.sm-xr-parts')).display) };
  await p.close();
}
console.log(JSON.stringify({ ...out, errors: errs }, null, 1));
await b.close();

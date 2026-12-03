// Feature regression checklist for the gate (design lane, 2026-11-24). The list itself is design/critique/REGRESSION.md.
//   CHROME_PATH=<chromium> node design/scripts/regress.mjs <site-root-url> <outdir>
// <site-root-url> is the assembled site's root, e.g. http://127.0.0.1:8917/release/out/musictheory/site/
// Each check prints PASS, FAIL or NOT BUILT with its evidence; the JSON goes to <outdir>/regress.json. Hardware GL.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [root, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const home = root + 'index.html';
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required', '--ignore-gpu-blocklist', '--use-angle=gl-egl', '--enable-gpu'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const results = [];
const rec = (id, name, status, evidence) => { results.push({ id, name, status, evidence }); console.log(`${status.padEnd(9)} ${id} ${name}: ${evidence}`); };

async function page(phone = false) {
  const p = await browser.newPage();
  await p.setViewport(phone ? { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { width: 1440, height: 900 });
  await p.evaluateOnNewDocument(() => {
    window.__audio = { started: 0, playing: 0 };
    for (const C of [window.AudioBufferSourceNode, window.AudioScheduledSourceNode]) { if (!C) continue; const P = C.prototype, st = P.start; P.start = function (...a) { window.__audio.started++; return st.apply(this, a); }; }
    const p0 = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function (...a) { const r = p0.apply(this, a); r.then(() => window.__audio.playing++, () => {}); return r; };
  });
  return p;
}
const audio = (p) => p.evaluate(() => window.__audio.started + window.__audio.playing);
const go = async (p, url, wait = 7000) => { await p.goto(url, { waitUntil: 'load', timeout: 120000 }); await sleep(wait); };

// R1 the stars play: in the sky, hovering or clicking a star plays that piece
{
  const p = await page(); await go(p, home + '#at=sky', 9000);
  const shot = await p.screenshot({ encoding: 'binary' });
  const pts = await p.evaluate(async (b64) => { const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode(); const c = new OffscreenCanvas(img.width, img.height), g = c.getContext('2d'); g.drawImage(img, 0, 0); const d = g.getImageData(0, 0, img.width, img.height).data, out = []; for (let y = 120; y < img.height * 0.66; y += 7) for (let x = 60; x < img.width - 60; x += 7) { const i = (y * img.width + x) * 4; if (d[i] + d[i + 1] + d[i + 2] > 600) out.push([x, y]); } const k = Math.max(1, Math.ceil(out.length / 12)); return out.filter((_, i) => i % k === 0).slice(0, 12); }, Buffer.from(shot).toString('base64'));
  const before = await audio(p); let label = '';
  for (const [x, y] of pts) { await p.mouse.move(x, y); await sleep(400); await p.mouse.click(x, y); await sleep(900); if ((await audio(p)) > before) break; }
  label = await p.evaluate(() => [...document.querySelectorAll('[class*=hover],[class*=tip],[role=tooltip]')].filter((e) => e.offsetParent).map((e) => e.innerText.trim()).join(' | ').slice(0, 80));
  const n = (await audio(p)) - before;
  rec('R1', 'the stars play when hovered or clicked', n > 0 ? 'PASS' : 'FAIL', `${pts.length} bright stars tried; ${n} sources started${label ? '; label: ' + label : ''}`);
  await p.close();
}
// R2 the doors morph: view transitions from the home page's doors into each section
{
  const p = await page(); await go(p, home + '#at=sky', 8000);
  const homeVT = await p.evaluate(() => { const names = [...document.querySelectorAll('.door, [data-door]')].map((e) => getComputedStyle(e).viewTransitionName).filter((n) => n && n !== 'none'); const rule = [...document.styleSheets].some((s) => { try { return [...s.cssRules].some((r) => /@view-transition/.test(r.cssText) && /auto/.test(r.cssText)); } catch { return false; } }); return { names, rule }; });
  const dest = {};
  for (const d of ['listen', 'explore', 'experiment']) {
    await go(p, root + d + '/', 2500);
    dest[d] = await p.evaluate((door) => { const rule = [...document.styleSheets].some((s) => { try { return [...s.cssRules].some((r) => /@view-transition/.test(r.cssText) && /auto/.test(r.cssText)); } catch { return false; } }); const named = [...document.querySelectorAll('*')].some((e) => getComputedStyle(e).viewTransitionName === 'door-' + door); return { rule, named, path: location.pathname.replace(/^.*site\//, '') }; }, d);
  }
  const ok = homeVT.rule && homeVT.names.length >= 3 && Object.values(dest).every((v) => v.rule && v.named);
  rec('R2', 'the doors morph into their sections', ok ? 'PASS' : 'FAIL', `home: rule ${homeVT.rule}, names [${homeVT.names.join(', ')}]; ` + Object.entries(dest).map(([k, v]) => `${k} (${v.path}): rule ${v.rule}, door-${k} ${v.named}`).join('; '));
  await p.close();
}
// R3 sound starts on invitation, and never before
{
  const p = await page(); await go(p, home, 5000);
  await p.mouse.move(720, 450); for (let i = 0; i < 3; i++) { await p.mouse.wheel({ deltaY: 260 }); await sleep(400); }
  const pre = await audio(p);
  const btn = await p.$('#sound, button.sound');
  if (!btn) rec('R3', 'sound starts on invitation, never before', 'FAIL', 'no sound control');
  else { await btn.click(); await sleep(6000); const post = await audio(p); rec('R3', 'sound starts on invitation, never before', pre === 0 && post > 0 ? 'PASS' : 'FAIL', `before the invitation: ${pre} sources; 6 s after: ${post}`); }
  await p.close();
}
// R4 scroll and keyboard move the line
{
  const p = await page(); await go(p, home + '#at=1627', 7000);
  const yr = () => p.evaluate(() => (document.querySelector('#year') || {}).textContent || '');
  const y0 = await yr(); await p.keyboard.press('ArrowRight'); await sleep(2500); const y1 = await yr();
  const s0 = await p.evaluate(() => scrollY); await p.keyboard.press('PageDown'); await sleep(1500); const s1 = await p.evaluate(() => scrollY);
  await p.mouse.move(720, 450); await p.mouse.wheel({ deltaY: 520 }); await sleep(1200); const s2 = await p.evaluate(() => scrollY);
  rec('R4', 'scroll and keyboard move the line', y1 !== y0 && s1 > s0 && s2 > s1 ? 'PASS' : 'FAIL', `ArrowRight: year ${y0} -> ${y1}; PageDown: ${s0} -> ${s1}; wheel: -> ${s2}`);
  await p.close();
}
// R5 deep links land where they say, on desktop and phone
for (const phone of [false, true]) {
  const p = await page(phone); const got = [];
  for (const [h, test] of [['1909', () => (document.querySelector('#year') || {}).textContent?.trim() === '1909'], ['after', () => /What the model wrote/.test(document.body.innerText) && [...document.querySelectorAll('*')].some((e) => /^After 1909$|What the model wrote/.test(e.textContent.trim()) && e.getBoundingClientRect().top < innerHeight && e.getBoundingClientRect().bottom > 0 && e.getBoundingClientRect().height > 0)], ['sky', () => /no place on the map|placed by what their notes do/.test(document.body.innerText) || [...document.querySelectorAll('.door')].some((d) => { const b = d.getBoundingClientRect(); return b.top < innerHeight && b.bottom > 0; })]]) {
    await go(p, home + '#at=' + h, 9000); got.push(`${h} ${(await p.evaluate(test)) ? 'yes' : 'NO'}`);
  }
  rec(phone ? 'R5m' : 'R5', `deep links land (${phone ? 'phone' : 'desktop'})`, got.every((g) => g.endsWith('yes')) ? 'PASS' : 'FAIL', got.join('; '));
  await p.close();
}
// R6 step through the model's samples
{
  const p = await page(); await go(p, home + '#at=after', 8000);
  const ctl = await p.evaluate(() => [...document.querySelectorAll('button, a')].filter((e) => e.offsetParent && /next sample|another sample|sample \d+ of|samples?\s*[‹›<>←→]|[‹›←→]\s*sample/i.test((e.getAttribute('aria-label') || '') + ' ' + e.textContent)).map((e) => (e.getAttribute('aria-label') || e.textContent).trim().slice(0, 40)));
  rec('R6', "step through the model's samples", ctl.length ? 'PASS' : 'NOT BUILT', ctl.length ? ctl.join(' | ') : 'no control to step to another sample in the after-1909 world');
  await p.close();
}
// R7 Explore: the "can be heard" facet, and playable rows marked
{
  const p = await page(); await go(p, root + 'explore/', 3000);
  const r = await p.evaluate(() => { const t = (e) => ((e.getAttribute && e.getAttribute('aria-label')) || '') + ' ' + e.textContent; const facet = [...document.querySelectorAll('button, input, label, [role=switch], [role=checkbox]')].some((e) => /can be heard|playable|with sound/i.test(t(e))); const rows = document.querySelectorAll('details tr[data-i]'); const marked = rows.length && [...rows].slice(0, 30).some((r) => /[●○▶]/.test(r.textContent) || r.querySelector('[aria-label*=play i], .playable')); return { facet, rows: rows.length, marked: !!marked }; });
  rec('R7', 'Explore: "can be heard" facet and playable rows marked', r.facet && r.marked ? 'PASS' : r.facet || r.marked ? 'FAIL' : 'NOT BUILT', `facet ${r.facet}; rows marked ${r.marked}`);
  await p.close();
}
// R8 the doors respond fast (software-GL guard): a door click must navigate within 2 s
{
  const p = await page(); await go(p, home, 4000);
  const t = Date.now(); await p.click('.doors-nav a[data-door=explore]').catch(() => {});
  await p.waitForFunction(() => /explore\/?$/.test(location.pathname), { timeout: 60000, polling: 50 }).catch(() => {});
  const ms = Date.now() - t; rec('R8', 'a door click navigates within 2 s (hardware GL)', ms < 2000 ? 'PASS' : 'FAIL', `${ms} ms`);
  await p.close();
}
await browser.close();
fs.writeFileSync(`${out}/regress.json`, JSON.stringify(results, null, 1));

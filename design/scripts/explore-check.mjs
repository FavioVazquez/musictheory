// Explore section feature checks for the gate (design lane, 2026-11-24), desktop and phone:
//   E1 stars play (hover after a first gesture; click opens the drawer and plays)
//   E2 "Can be heard" on by default; rows marked ● or ○; playable first within a year
//   E3 the drawer: plate, Play ring, form fingerprint, credit line, "Show on the map"; restricted drawer says why
//   E4 the year fields and "1880s" search filter, and the count updates
//   T2 usability task 2 on the atlas itself: 1880 to 1889, list, first row, Play
//   CHROME_PATH=<chromium> node design/scripts/explore-check.mjs <atlas-url> <outdir>
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [url, out] = process.argv.slice(2);
// JURY_MASK=<mask.css>: inject the blind-gate mask and also save the jury's four states (landing, open piece, the 1880s list, a restricted piece)
const MASK = process.env.JURY_MASK ? fs.readFileSync(process.env.JURY_MASK, 'utf8') : '';
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const res = [];
const rec = (id, name, ok, ev) => { res.push({ id, name, status: ok ? 'PASS' : 'FAIL', ev }); console.log(`${ok ? 'PASS' : 'FAIL'} ${id} ${name}: ${ev}`); };
async function page(phone) {
  const p = await browser.newPage();
  await p.setViewport(phone ? { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { width: 1440, height: 900 });
  await p.evaluateOnNewDocument(() => {
    window.__a = { started: 0, playing: 0 };
    for (const C of [window.AudioBufferSourceNode, window.AudioScheduledSourceNode]) { if (!C) continue; const P = C.prototype, st = P.start; P.start = function (...a) { window.__a.started++; return st.apply(this, a); }; }
    const p0 = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function (...a) { const r = p0.apply(this, a); r.then(() => window.__a.playing++, () => {}); return r; };
  });
  await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 }); await sleep(2500);
  if (MASK) await p.addStyleTag({ content: MASK });
  return p;
}
const heard = (p) => p.evaluate(() => window.__a.started + window.__a.playing);
const byText = (p, sel, re) => p.evaluateHandle((s, r) => [...document.querySelectorAll(s)].find((e) => e.offsetParent && new RegExp(r, 'i').test(((e.getAttribute('aria-label') || '') + ' ' + e.textContent).replace(/\s+/g, ' '))) || null, sel, re.source);
const openList = async (p, phone, notes) => { const L = await byText(p, 'button', /^\s*List\s*$/); await act(p, L, phone); await sleep(1300); const n = await p.evaluate(() => document.querySelectorAll('tr[data-i]').length); if (!n) { notes.push('List did not open on ' + (phone ? 'tap' : 'click') + '; opened by a DOM click'); await L.evaluate((e) => e.click()); await sleep(1300); } };
const act = async (p, h, phone) => { const el = h.asElement ? h.asElement() : h; if (!el) return false; await el.evaluate((e) => e.scrollIntoView({ block: 'center' })); await sleep(250); if (phone) await el.tap(); else await el.click(); return true; };
const drawer = (p) => p.evaluate(() => { const d = document.querySelector('aside.drawer') && document.querySelector('aside.drawer').offsetParent ? document.querySelector('aside.drawer') : [...document.querySelectorAll('[role=dialog], aside, [class*=drawer], [class*=sheet]')].filter((e) => e.offsetParent && e.getBoundingClientRect().height > 120 && e.getBoundingClientRect().height < innerHeight * 1.2 && /licen|public domain|CC|kept off/i.test(e.textContent)).sort((a, b) => a.getBoundingClientRect().height - b.getBoundingClientRect().height)[0]; if (!d) return null; const t = d.innerText.replace(/\s+/g, ' '); return { text: t.slice(0, 220), play: [...d.querySelectorAll('button')].some((b) => /^(play|stop)/i.test((b.getAttribute('aria-label') || b.textContent).trim())), finger: !!d.querySelector('[class*=finger], [aria-label*=orm i], [class*=form]') || /form, bar against bar|fingerprint/i.test(t), credit: /licen|public domain|CC BY|CC0/i.test(t), showmap: /show on the map/i.test(t), kept: /kept off the public site/i.test(t) }; });
async function brightStars(p) {
  const shot = await p.screenshot({ encoding: 'base64' });
  return p.evaluate(async (b64) => { const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode(); const c = new OffscreenCanvas(img.width, img.height), g = c.getContext('2d'); g.drawImage(img, 0, 0); const d = g.getImageData(0, 0, img.width, img.height).data, o = []; const dpr = devicePixelRatio; for (let y = 160 * dpr; y < img.height * 0.62; y += 6 * dpr) for (let x = 40 * dpr; x < img.width - 40 * dpr; x += 6 * dpr) { const i = (Math.round(y) * img.width + Math.round(x)) * 4; if (d[i] + d[i + 1] + d[i + 2] > 620) o.push([x / dpr, y / dpr]); } const k = Math.max(1, Math.ceil(o.length / 14)); return o.filter((_, i) => i % k === 0).slice(0, 14); }, shot);
}

for (const phone of [false, true]) {
  const tag = phone ? 'phone' : 'desktop';
  // E2 facet + list marks + order
  { const p = await page(phone);
    if (MASK) await p.screenshot({ path: `${out}/landing-${tag}.png` });
    const facet = await p.evaluate(() => { const b = [...document.querySelectorAll('button, [role=switch]')].find((e) => /can be heard/i.test(e.textContent)); return b ? { text: b.textContent.replace(/\s+/g, ' ').trim(), pressed: b.getAttribute('aria-pressed') || b.getAttribute('aria-checked') } : null; });
    const notes2 = []; await openList(p, phone, notes2);
    const rows = await p.evaluate(() => [...document.querySelectorAll('tr[data-i], [role=row][data-i], li[data-i]')].filter((r) => r.offsetParent || r.closest('details[open]')).slice(0, 400).map((r) => ({ m: (r.textContent.match(/[●○]/) || ['?'])[0], y: +(r.textContent.match(/\b1[5-9]\d\d\b/) || [0])[0] })));
    let order = true; for (let i = 1; i < rows.length; i++) if (rows[i].y === rows[i - 1].y && rows[i - 1].m === '○' && rows[i].m === '●') order = false;
    const marked = rows.length > 0 && rows.every((r) => r.m !== '?');
    rec(`E2-${tag}`, '"Can be heard" on by default; rows marked; playable first', !!facet && /\bon\b/i.test(facet.text) && marked && order, `facet ${facet ? facet.text + ' (' + facet.pressed + ')' : 'missing'}; ${rows.length} rows, marked ${marked}, playable-first ${order}${notes2.length ? '; ' + notes2.join('; ') : ''}`);
    await p.close(); }
  // E4 year fields + "1880s" search, count updates
  { const p = await page(phone); const count = () => p.evaluate(() => (document.body.innerText.match(/[\d,]+ of 15,044 in this filter[^\n]*/) || ['no count'])[0]);
    const c0 = await count();
    for (const [lbl, v] of [['From year', '1880'], ['To year', '1889']]) { const e = await p.$(`input[aria-label="${lbl}"], input[placeholder="${lbl}"]`); if (!e) continue; await e.evaluate((x) => x.scrollIntoView({ block: 'center' })); await e.click({ clickCount: 3 }); await p.keyboard.down('Control'); await p.keyboard.press('KeyA'); await p.keyboard.up('Control'); await p.keyboard.type(v); await p.keyboard.press('Tab'); }
    await sleep(1500); const c1 = await count();
    await p.goto(url, { waitUntil: 'networkidle0' }); await sleep(2000);
    const s = await p.$('input[aria-label*="Search" i], input[placeholder*="Search" i], input[type=search]'); let c2 = 'no search';
    if (s) { await s.click(); await p.keyboard.type('1880s'); await p.keyboard.press('Enter'); await sleep(1500); c2 = await count(); }
    if (MASK && s) { const nl = []; await openList(p, phone, nl); await sleep(800); await p.screenshot({ path: `${out}/list1880s-${tag}.png` }); }
    rec(`E4-${tag}`, 'years and "1880s" search filter; the count updates', c1 !== c0 && /^1,1|^\d{3} of/.test(c1) && c2 !== c0, `start "${c0}" -> years "${c1}" -> search "${c2}"`);
    await p.close(); }
  // E1 stars play; E3 drawer contents (open piece)
  { const p = await page(phone);
    const pts = await brightStars(p); let hoverOk = false;
    // the first gesture: a click on empty sky, as a visitor's first click would be
    const cv = await p.evaluate(() => { const c = [...document.querySelectorAll('canvas')].sort((a, b) => b.width * b.height - a.width * a.height)[0]; if (!c) return null; const r = c.getBoundingClientRect(); return [r.x + 12, r.y + r.height - 12]; });
    if (cv) { if (phone) await p.touchscreen.tap(cv[0], cv[1]); else await p.mouse.click(cv[0], cv[1]); await sleep(600); }
    const dr0 = await drawer(p); if (dr0) { const c = await p.$('aside.drawer button'); if (c) { const close = await byText(p, 'aside.drawer button', /close/); if (close && close.asElement()) await close.asElement().click(); await sleep(400); } }
    let n0 = await heard(p);
    if (!phone) for (const [x, y] of pts) { await p.mouse.move(x - 3, y - 3); await sleep(150); await p.mouse.move(x, y); await sleep(1300); if ((await heard(p)) > n0) { hoverOk = true; break; } }
    let opened = null, clickPlays = false;
    for (const [x, y] of pts) { n0 = await heard(p); if (phone) await p.touchscreen.tap(x, y); else await p.mouse.click(x, y); await sleep(2200); const d = await drawer(p); if (d && !d.kept) { opened = d; clickPlays = (await heard(p)) > n0; break; } }
    await p.screenshot({ path: `${out}/drawer-${tag}.png` });
    rec(`E1-${tag}`, 'stars play: hover after a first gesture (desktop), click opens and plays', (phone || hoverOk) && !!opened && clickPlays, `${pts.length} stars tried; hover ${phone ? 'n/a (touch)' : hoverOk}; click opened ${!!opened}; click plays ${clickPlays}`);
    rec(`E3-${tag}`, 'drawer: plate, Play, fingerprint, credit, "Show on the map"', !!opened && opened.play && opened.finger && opened.credit && opened.showmap, opened ? `play ${opened.play}, fingerprint ${opened.finger}, credit ${opened.credit}, show-on-map ${opened.showmap}; "${opened.text.slice(0, 120)}"` : 'no drawer opened');
    await p.close(); }
  // E3r restricted drawer + T2 the 1880s task
  { const p = await page(phone);
    const facetBtn = await byText(p, 'button', /can be heard/); await act(p, facetBtn, phone); await sleep(1200);
    const notes3 = []; await openList(p, phone, notes3);
    const r = await p.evaluateHandle(() => [...document.querySelectorAll('tr[data-i], [role=row][data-i], li[data-i]')].find((x) => /○/.test(x.textContent)) || null);
    let d = null; if (r.asElement()) { await act(p, r, phone); await sleep(1800); d = await drawer(p); }
    await p.screenshot({ path: `${out}/restricted-${tag}.png` });
    rec(`E3r-${tag}`, 'restricted drawer says why, with no Play', !!d && d.kept && !d.play, d ? `kept ${d.kept}, play ${d.play}; "${d.text.slice(0, 120)}"` : 'no restricted row or drawer');
    await p.close(); }
  { const p = await page(phone); const t0 = Date.now(); let clicks = 0;
    for (const [lbl, v] of [['From year', '1880'], ['To year', '1889']]) { const e = await p.$(`input[aria-label="${lbl}"]`); if (!e) continue; await e.evaluate((x) => x.scrollIntoView({ block: 'center' })); await e.click({ clickCount: 3 }); clicks++; await p.keyboard.down('Control'); await p.keyboard.press('KeyA'); await p.keyboard.up('Control'); await p.keyboard.type(v); await p.keyboard.press('Tab'); }
    await sleep(1200); const notes4 = []; await openList(p, phone, notes4); clicks++;
    const r = await p.evaluateHandle(() => [...document.querySelectorAll('tr[data-i], [role=row][data-i], li[data-i]')].find((x) => x.offsetParent || x.closest('details[open]')) || null);
    let ev = 'no row'; let ok = false;
    if (r.asElement()) { const rowText = await r.asElement().evaluate((x) => x.textContent.replace(/\s+/g, ' ').trim().slice(0, 60)); const n0 = await heard(p); await act(p, r, phone); clicks++; await sleep(phone ? 5000 : 3000);
      if (!((await heard(p)) > n0)) { const play = await byText(p, 'aside.drawer button', /^\s*play/); if (play && play.asElement()) { await act(p, play, phone); clicks++; await sleep(3000); } }
      const snd = (await heard(p)) > n0; const in1880s = /188\d/.test(rowText); ok = snd && in1880s; ev = `row "${rowText}"; ${snd ? 'sound' : 'silent'}; in the 1880s ${in1880s}; ${clicks} clicks; ${Date.now() - t0} ms${notes4.length ? '; ' + notes4.join('; ') : ''}`; }
    rec(`T2-${tag}`, 'usability task 2 on the atlas: find and hear an 1880s piece', ok, ev); await p.close(); }
}
await browser.close();
fs.writeFileSync(`${out}/explore-check.json`, JSON.stringify(res, null, 1));

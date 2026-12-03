// QA gate, part 3 (design lane, 2026-11-25; design/critique/QA.md): the interaction sweep. In every planned state, at
// every width, it clicks (or taps, on the phone) EVERY interactive element on screen, each in a freshly loaded page,
// and records the response within 2.5 s:
//   - a DOM change (nodes, attributes or text; the sweep's own nodes excluded), a scroll, or a hash change;
//   - sound at a real level: every WebAudio node connected to a destination, and every media element through
//     captureStream, is tapped by an analyser; the peak must pass 0.001 (-60 dBFS). A source started in silence counts
//     as no sound;
//   - links to another page are not clicked: their target is fetched (off-site ones with curl), and it must answer 200;
//     a site that refuses automated clients is UNVERIFIED. Inside a closed fold only links are listed (as links).
// An element with no response is DEAD. With "canvas": {"selector", "points"} in a state, it also clicks that many
// bright points of the canvas (stars) and records sound or a DOM change for each.
//   CHROME_PATH=<chromium> node design/scripts/qa-interact.mjs <plan.json> <outdir>
// Uses the same plan file as qa-states.mjs ("url", "widths", "states" with "hash" and "steps"; "interact": false skips a
// state). Writes <outdir>/qa-interact.json.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [planPath, out] = process.argv.slice(2);
const plan = JSON.parse(fs.readFileSync(planPath, 'utf8'));
const widths = plan.widths || [1440, 390];
const settle = plan.settle || 5000;
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--use-angle=gl-egl', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const INTER = 'button, a[href], [role=button], [role=tab], [role=switch], input, select, summary, [tabindex="0"]';
// Off-site links are checked with curl, not from the page: a page's fetch() of another origin fails on CORS, so the fe2d913
// sweep called 2,851 working source links "Failed to fetch" (2026-11-25). Once per URL per run. 401, 403 and 429 (sites
// that refuse automated clients: britannica.com, loc.gov) and redirect loops (a waiting-room queue) are UNVERIFIED, for a
// person to open; anything else that is not 200 is DEAD.
import { execFile } from 'node:child_process';
const offsiteSeen = new Map();
function offsite(u) {
  if (!offsiteSeen.has(u)) offsiteSeen.set(u, new Promise((res) => execFile('curl', ['-sS', '-o', '/dev/null', '-L', '--max-redirs', '10', '--max-time', '40', '-A', 'Mozilla/5.0 (X11; Linux x86_64) link-check', '-w', '%{http_code}', u], { timeout: 60000 }, (err, out) => {
    const c = parseInt(out, 10) || 0;
    if (c >= 200 && c < 300) res(200); else if ([401, 403, 429].includes(c) || (c >= 300 && c < 400)) res(`unverified ${c}`); else res(c ? c : 'error ' + (err ? err.code : 'no answer'));
  })));
  return offsiteSeen.get(u);
}

function tapAudio() {
  window.__lvl = 0;
  const AC = window.AudioContext || window.webkitAudioContext; const taps = new WeakMap();
  const tap = (ctx) => { if (taps.has(ctx)) return taps.get(ctx); const an = ctx.createAnalyser(); an.fftSize = 2048; taps.set(ctx, an); const buf = new Float32Array(2048);
    const poll = () => { try { an.getFloatTimeDomainData(buf); let m = 0; for (let i = 0; i < buf.length; i++) { const v = Math.abs(buf[i]); if (v > m) m = v; } if (m > window.__lvl) window.__lvl = m; } catch (e) { /* closed */ } setTimeout(poll, 30); }; poll(); return an; };
  const oc = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dest, ...rest) { const r = oc.call(this, dest, ...rest); try { if (dest instanceof AudioDestinationNode) oc.call(this, tap(dest.context)); } catch (e) { /* ignore */ } return r; };
  const pl = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function (...a) { const r = pl.apply(this, a); try { if (!this.__cap && this.captureStream) { this.__cap = 1; const ctx = window.__mctx || (window.__mctx = new AC()); ctx.resume(); const src = ctx.createMediaStreamSource(this.captureStream()); oc.call(src, tap(ctx)); } } catch (e) { /* ignore */ } return r; };
  window.__mut = 0;
  addEventListener('DOMContentLoaded', () => { new MutationObserver((ms) => { for (const m of ms) { const t = m.target; if (t && t.closest && t.closest('[data-qa]')) continue; window.__mut++; } }).observe(document.documentElement, { subtree: true, childList: true, attributes: true, characterData: true }); });
}
async function open(w, url) {
  // a fresh browser context per page, so nothing a state stores (the theme, the sound setting) leaks into the next
  // capture (2026-11-25: the theme toggle's dark mode carried into the following plan state through localStorage)
  const ctx = await browser.createBrowserContext();
  const p = await ctx.newPage();
  const closePage = p.close.bind(p); p.close = async () => { await closePage(); await ctx.close(); };
  const phone = w < 500;
  await p.setViewport(phone ? { width: w, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { width: w, height: 900 });
  await p.evaluateOnNewDocument(tapAudio);
  for (let k = 0; ; k++) { try { await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 }); break; } catch (e) { if (k >= 4) throw e; await sleep(3000); } }
  return p;
}
async function toState(p, st) {
  await sleep(st.settle || settle);
  for (const s of st.steps || []) {
    // a settling wait is its own step, after the scroll or click it waits for (hero lane's rule, 2026-11-25): a wait in the
    // same step as an action would run before it, and the frame would show the previous state
    if (s.wait && Object.keys(s).length > 1) throw new Error('plan step mixes wait with an action; split it: ' + JSON.stringify(s));
    if (s.wait) await sleep(s.wait);
    if (s.scrollTo) { await p.evaluate((q) => { const e = document.querySelector(q); if (e) e.scrollIntoView({ block: 'start', behavior: 'instant' }); }, s.scrollTo); await sleep(900); }
    if (s.eval) { await p.evaluate(s.eval); await sleep(500); }
    if (s.click) for (let k = 0; k < (s.n || 1); k++) {
      const h = await p.evaluateHandle((q, re, nth) => [...document.querySelectorAll(q)].filter((e) => e.offsetParent !== null && (!re || new RegExp(re, 'i').test((e.getAttribute('aria-label') || '') + ' ' + e.textContent)))[nth - 1] || null, s.click, s.text || '', s.nth || 1);
      const el = h.asElement(); if (!el) break; await el.evaluate((e) => e.scrollIntoView({ block: 'center', behavior: 'instant' })); await sleep(300); await el.click(); await sleep(s.after || 1200);
    }
  }
}
const list = (p) => p.evaluate((sel) => {
  const vw = innerWidth, vh = innerHeight, out = [];
  const all = [...document.querySelectorAll(sel)];
  all.forEach((e, i) => {
    const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0 || e.disabled) return;
    // inside a closed fold (not its own summary): laid out but not shown, so no reader can reach it. The fe2d913 sweep
    // counted 3,980 such controls as "covered" (2026-11-25, out/_audit/qa-course-fe2d913/cover/)
    // Its links are still checked as links (the Sources lists live in folds); other folded controls are skipped
    const fold = e.closest('details:not([open])'); const folded = !!fold && !fold.querySelector(':scope > summary')?.contains(e);
    const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > vh || r.right < 0 || r.left > vw) return;
    const x = Math.min(vw - 1, Math.max(0, r.left + r.width / 2)), y = Math.min(vh - 1, Math.max(0, r.top + r.height / 2));
    const top = document.elementFromPoint(x, y); const reachable = !!top && (top === e || e.contains(top) || top.contains(e));
    const href = e.tagName === 'A' ? e.getAttribute('href') : null;
    const other = href && !href.startsWith('#') && !href.startsWith('javascript') && new URL(href, location.href).pathname !== location.pathname;
    if (folded && !other) return;
    out.push({ i, tag: e.tagName.toLowerCase(), name: ((e.getAttribute('aria-label') || e.textContent || e.value || '').trim().replace(/\s+/g, ' ')).slice(0, 60), cls: String(e.getAttribute('class') || '').split(' ')[0], box: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], reachable: folded ? null : reachable, folded, link: other ? new URL(href, location.href).href : null });
  });
  return out;
}, INTER);
const report = [];
for (const w of widths) {
  for (const st of plan.states || []) {
    if (st.interact === false) continue;
    if (process.env.QA_ONLY && !new RegExp(process.env.QA_ONLY).test(st.id)) continue; // re-run some states only
    const url = plan.url + (st.hash || '');
    const p0 = await open(w, url); await toState(p0, st); const items = await list(p0);
    // links: fetch once each
    const links = [...new Set(items.filter((x) => x.link).map((x) => x.link))];
    const linkStatus = {};
    for (const l of links) {
      if (new URL(l).origin === new URL(plan.url).origin) linkStatus[l] = await p0.evaluate(async (u) => { try { const r = await fetch(u, { method: 'GET' }); return r.status; } catch (e) { return 'error ' + e.message; } }, l);
      else linkStatus[l] = await offsite(l);
    }
    await p0.close();
    console.log(`${w} ${st.id}: ${items.length} controls`);
    for (const it of items) {
      if (it.link) { const ls = linkStatus[it.link]; const v = ls === 200 ? 'OK' : String(ls).startsWith('unverified') ? 'UNVERIFIED' : 'DEAD'; report.push({ width: w, state: st.id, ...it, response: v === 'OK' ? ['link 200'] : [], status: v, note: `link ${ls}` }); continue; }
      const p = await open(w, url); await toState(p, st);
      const h = await p.evaluateHandle((sel, i) => document.querySelectorAll(sel)[i] || null, INTER, it.i); const el = h.asElement();
      if (!el) { report.push({ width: w, state: st.id, ...it, response: [], status: 'GONE' }); await p.close(); continue; }
      const before = await p.evaluate(() => { window.__mut = 0; window.__lvl = 0; return { y: scrollY, x: scrollX, hash: location.hash, url: location.href }; });
      let clicked = true; try { if (w < 500) await el.tap(); else await el.click(); } catch (e) { clicked = false; }
      await sleep(2500);
      const after = await p.evaluate(() => ({ y: scrollY, x: scrollX, hash: location.hash, url: location.href, mut: window.__mut, lvl: window.__lvl }));
      const resp = [];
      if (after.mut > 0) resp.push(`dom ${after.mut}`);
      if (Math.abs(after.y - before.y) > 4 || Math.abs(after.x - before.x) > 4) resp.push(`scroll ${Math.round(after.y - before.y)}`);
      if (after.hash !== before.hash || after.url !== before.url) resp.push(`url ${after.url.slice(-40)}`);
      if (after.lvl > 0.001) resp.push(`sound ${(20 * Math.log10(after.lvl)).toFixed(0)} dBFS`);
      fs.writeFileSync(`${out}/qa-interact.partial.json`, JSON.stringify(report));
      report.push({ width: w, state: st.id, ...it, clicked, response: resp, status: resp.length ? 'OK' : 'DEAD', soundDb: after.lvl > 0 ? +(20 * Math.log10(after.lvl)).toFixed(1) : null });
      await p.close();
    }
    // canvas points (stars)
    if (st.canvas) {
      const p = await open(w, url); await toState(p, st);
      const shot = await p.screenshot({ encoding: 'base64' });
      const pts = await p.evaluate(async (b64, sel, n) => {
        const c = document.querySelector(sel); if (!c) return [];
        const r = c.getBoundingClientRect(); const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
        const cv = new OffscreenCanvas(img.width, img.height), g = cv.getContext('2d'); g.drawImage(img, 0, 0); const dpr = devicePixelRatio;
        const d = g.getImageData(0, 0, img.width, img.height).data, found = [];
        // keep-out boxes: every visible control and every element holding its own words, plus 4 px. (The first version
        // asked whether the element on top had any text; over the home sky that is a wrapper holding the whole caption,
        // so it found 0 stars, 2026-11-25.)
        const keep = [];
        for (const e of document.querySelectorAll('body *')) {
          const own = [...e.childNodes].some((t) => t.nodeType === 3 && t.textContent.trim());
          if (!own && !e.matches('a, button, input, select, summary, [role=button]')) continue;
          const s = getComputedStyle(e); if (s.visibility === 'hidden' || +s.opacity === 0) continue;
          for (const q of e.getClientRects()) if (q.width > 1 && q.height > 1) keep.push([q.left - 4, q.top - 4, q.right + 4, q.bottom + 4]);
        }
        const inKeep = (px, py) => keep.some((q) => px >= q[0] && px <= q[2] && py >= q[1] && py <= q[3]);
        for (let y = Math.max(0, r.top) * dpr; y < Math.min(innerHeight, r.bottom) * dpr; y += 2 * dpr) for (let x = Math.max(0, r.left) * dpr; x < Math.min(innerWidth, r.right) * dpr; x += 2 * dpr) {
          const i = 4 * (Math.floor(y) * img.width + Math.floor(x)); const L = 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2];
          // a bright point that is not under a control or text (overlay layers that pass clicks through are allowed)
          if (L > 140) { const px = x / dpr, py = y / dpr; if (!inKeep(px, py)) found.push([Math.round(px), Math.round(py), Math.round(L)]); }
        }
        found.sort((a, b) => b[2] - a[2]); const pick = []; for (const f of found) { if (pick.every((q) => Math.hypot(q[0] - f[0], q[1] - f[1]) > 40)) pick.push(f); if (pick.length >= n) break; }
        return pick;
      }, shot, st.canvas.selector, st.canvas.points || 30);
      await p.close();
      let silent = 0;
      for (const [x, y] of pts) {
        const q = await open(w, url); await toState(q, st);
        await q.evaluate(() => { window.__mut = 0; window.__lvl = 0; });
        if (w < 500) await q.touchscreen.tap(x, y); else await q.mouse.click(x, y);
        await sleep(2500);
        const a = await q.evaluate(() => ({ mut: window.__mut, lvl: window.__lvl }));
        const resp = []; if (a.lvl > 0.001) resp.push(`sound ${(20 * Math.log10(a.lvl)).toFixed(0)} dBFS`); if (a.mut > 0) resp.push(`dom ${a.mut}`);
        if (a.lvl <= 0.001) silent++;
        report.push({ width: w, state: st.id, tag: 'canvas-point', name: `point ${x},${y}`, box: [x, y, 1, 1], reachable: true, response: resp, status: a.lvl > 0.001 ? 'OK' : (resp.length ? 'SILENT' : 'DEAD') });
        await q.close();
      }
      console.log(`  ${w} ${st.id}: ${pts.length} canvas points, ${silent} silent`);
    }
  }
}
fs.writeFileSync(`${out}/qa-interact.json`, JSON.stringify(report, null, 1));
const bad = report.filter((r) => r.status !== 'OK');
console.log(`${report.length} interactions; ${bad.length} not OK`);
for (const b of bad.slice(0, 60)) console.log(`  ${b.status} ${b.width} ${b.state} ${b.tag}.${b.cls || ''} "${b.name}" [${b.box}]${b.reachable === false ? ' (covered)' : ''} ${b.note || ''}`);
await browser.close();

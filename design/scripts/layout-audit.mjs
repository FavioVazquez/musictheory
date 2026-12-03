// Layout audit for the gate (design lane, 2026-11-24): overlap and clipping of text at five widths.
//   CHROME_PATH=<chromium> node design/scripts/layout-audit.mjs <outdir> <name>=<url> [<name>=<url> ...]
// Widths: 1280 x 720 (a common laptop), 1440 x 900, 1920 x 1080, 2560 x 1440, and 390 x 844 at 3x (touch). Per state and width it:
//  - finds visible text leaves (elements whose own text nodes carry words) and headings;
//  - flags OVERLAP when two text boxes from different blocks intersect by more than 4 px both ways (skips a box
//    inside the other, and boxes that are transparent or behind an opaque sheet);
//  - flags CLIP when a text box is cut by the viewport's left/right edge, or by an ancestor with overflow other than
//    visible (scrollWidth > clientWidth + 1 or the text's box spills past the ancestor's box), or by text-overflow;
//  - flags EDGE when a text box (outside the fixed header) straddles the top or bottom of the viewport or sits within
//    12 px of it, in a state meant to be seen whole (cut off or cramped against the frame);
//  - skips transparent text (hit targets whose label is drawn elsewhere) and visually hidden text (a box 2 px or smaller, or clipped by clip / clip-path, or inside a closed <details> or [hidden]);
//  - flags TINY when visible text renders under 11 px CSS (desktop) or 12 px (phone);
//  - flags LINE when a stroke (a frame border, a rule, a staff line) lies under a text box plus 3 px, from a second
//    render with every glyph transparent (NO_LINE=1 skips it);
//  - saves a screenshot with the flagged boxes outlined, and writes <outdir>/layout-audit.json.
// GPU: hardware GL (ANGLE gl-egl), as the gate captures. A URL hash such as #at=1909 is honoured by the page itself.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [out, ...pairs] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const widths = [[1280, 720, 1], [1440, 900, 1], [1920, 1080, 1], [2560, 1440, 1], [390, 844, 3]];
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--ignore-gpu-blocklist', '--use-angle=gl-egl', '--enable-gpu', '--allow-file-access-from-files'] });
const report = [];
for (const pair of pairs) {
  const i = pair.indexOf('='); const name = pair.slice(0, i), url = pair.slice(i + 1);
  for (const [w, h, dpr] of widths) {
    const page = await browser.newPage();
    await page.setViewport({ width: w, height: h, deviceScaleFactor: dpr, isMobile: w < 500, hasTouch: w < 500 });
    await page.goto(url, { waitUntil: 'load', timeout: 120000 });
    await page.evaluate(() => document.fonts && document.fonts.ready);
    await new Promise((r) => setTimeout(r, Number(process.env.SETTLE_MS || 7000)));
    // the page's widest layout over a full scroll (lazy content can widen it below the fold; the studio found a 406 px phone page this missed), then back to the state's own position
    const widest = await page.evaluate(async () => { const y0 = scrollY, H = document.documentElement.scrollHeight; let m = document.documentElement.scrollWidth; for (let y = 0; y < H; y += Math.max(400, innerHeight)) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 120)); m = Math.max(m, document.documentElement.scrollWidth); } scrollTo(0, y0); await new Promise((r) => setTimeout(r, 400)); return m; });
    const res = await page.evaluate((phone) => {
      const vw = innerWidth, vh = innerHeight, out = [];
      const hidden = (e) => { const d = e.closest && e.closest('details:not([open])'); if (d && !e.closest('summary')) return true; if (e.closest && e.closest('[hidden]')) return true; for (let a = e; a && a.nodeType === 1; a = a.parentElement) { const s = getComputedStyle(a), b = a.getBoundingClientRect(); if ((s.clip && s.clip !== 'auto') || (s.clipPath && s.clipPath !== 'none' && /inset\(50%|rect\(0/.test(s.clipPath)) || (s.position === 'absolute' && b.width <= 2 && b.height <= 2)) return true; } return false; };
      const visible = (e) => { const s = getComputedStyle(e); if (s.visibility === 'hidden' || s.display === 'none' || hidden(e)) return false; if (/rgba\([^)]*,\s*0\)$/.test(s.color) || s.color === 'transparent') return false; /* transparent text: a hit target, not visible type */ let a = e, o = 1; while (a && a.nodeType === 1) { o *= +getComputedStyle(a).opacity; a = a.parentElement; } return o > 0.15; };
      const leaves = [];
      for (const e of document.querySelectorAll('body *')) {
        if (['SCRIPT', 'STYLE', 'SVG', 'svg', 'NOSCRIPT'].includes(e.tagName) || e.closest('svg')) continue;
        const own = [...e.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim().length > 1);
        if (!own.length || !visible(e)) continue;
        const rg = document.createRange(); let r = null;
        for (const n of own) { rg.selectNodeContents(n); const b = rg.getBoundingClientRect(); if (b.width && b.height) r = r ? { l: Math.min(r.l, b.left), t: Math.min(r.t, b.top), r: Math.max(r.r, b.right), b: Math.max(r.b, b.bottom) } : { l: b.left, t: b.top, r: b.right, b: b.bottom }; }
        if (!r || r.b < 0 || r.t > vh || r.r < 0 || r.l > vw) continue; // off screen: not this frame's problem
        const fs = parseFloat(getComputedStyle(e).fontSize);
        leaves.push({ e, r, fs, text: own.map((n) => n.textContent.trim()).join(' ').replace(/\s+/g, ' ').slice(0, 60), tag: e.tagName.toLowerCase() + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '') });
      }
      for (const L of leaves) {
        if (L.r.l < -1 || L.r.r > vw + 1) out.push({ kind: 'CLIP', what: 'viewport edge', a: L.text, tag: L.tag, box: L.r });
        for (let a = L.e.parentElement; a && a !== document.body; a = a.parentElement) {
          const s = getComputedStyle(a); if (s.overflowX === 'visible' && s.overflowY === 'visible') continue;
          const b = a.getBoundingClientRect();
          if (L.r.l < b.left - 1 || L.r.r > b.right + 1 || L.r.t < b.top - 1 || L.r.b > b.bottom + 1) { out.push({ kind: 'CLIP', what: `overflow ${s.overflowX}/${s.overflowY} on ${a.tagName.toLowerCase()}.${(a.className || '').toString().split(' ')[0]}`, a: L.text, tag: L.tag, box: L.r }); break; }
        }
        const s = getComputedStyle(L.e); if (s.textOverflow === 'ellipsis' && L.e.scrollWidth > L.e.clientWidth + 1) out.push({ kind: 'CLIP', what: 'ellipsis', a: L.text, tag: L.tag, box: L.r });
        if (!L.e.closest('header') && ((L.r.t < vh && L.r.b > vh - 12) || (L.r.t < 12 && L.r.b > 0 && getComputedStyle(L.e).position !== 'fixed'))) out.push({ kind: 'EDGE', what: L.r.b > vh ? 'cut by the bottom edge' : L.r.t < 0 ? 'cut by the top edge' : 'within 12 px of the edge', a: L.text, tag: L.tag, box: L.r });
        if (L.fs < (phone ? 12 : 11)) out.push({ kind: 'TINY', what: `${L.fs}px`, a: L.text, tag: L.tag, box: L.r });
      }
      for (let i = 0; i < leaves.length; i++) for (let j = i + 1; j < leaves.length; j++) {
        const A = leaves[i], B = leaves[j]; if (A.e.contains(B.e) || B.e.contains(A.e)) continue;
        const ox = Math.min(A.r.r, B.r.r) - Math.max(A.r.l, B.r.l), oy = Math.min(A.r.b, B.r.b) - Math.max(A.r.t, B.r.t);
        if (ox > 4 && oy > 4) {
          // the one painted on top at the overlap centre decides whether the other is actually covered by an opaque sheet
          const cx = (Math.max(A.r.l, B.r.l) + Math.min(A.r.r, B.r.r)) / 2, cy = (Math.max(A.r.t, B.r.t) + Math.min(A.r.b, B.r.b)) / 2;
          const top = document.elementFromPoint(cx, cy);
          out.push({ kind: 'OVERLAP', what: `${Math.round(ox)}x${Math.round(oy)} px`, a: A.text, b: B.text, tag: A.tag + ' / ' + B.tag, box: { l: Math.max(A.r.l, B.r.l), t: Math.max(A.r.t, B.r.t), r: Math.min(A.r.r, B.r.r), b: Math.min(A.r.b, B.r.b) }, top: top ? top.tagName.toLowerCase() : null });
        }
      }
      return { vw, vh, scrollW: document.documentElement.scrollWidth, n: leaves.length, flags: out };
    }, w < 500);
    // compare with the device width, not innerWidth: on a phone the layout viewport grows to fit a too-wide page, so innerWidth reads 406 too
    res.scrollW = Math.max(res.scrollW, widest);
    if (res.scrollW > w + 1 || res.vw > w + 1) res.flags.push({ kind: 'CLIP', what: `page wider than the screen (${Math.max(res.scrollW, res.vw)} > ${w}, widest over a full scroll)`, a: '', tag: 'html', box: { l: w, t: 0, r: Math.max(res.scrollW, res.vw), b: 1 } });
    // LINE (the owner, 2026-11-25: piece captions on the home page's era states sat on, or were struck through by, the
    // score frame's border and its rule lines; the text-against-text checks could not see it). Render the state twice,
    // as is and with every glyph transparent (and the borders of the elements that hold the text, so a pill's own border
    // or a link's own underline does not count). In the text-free render, a row or column of pixels that crosses a text
    // box (its glyph rectangles plus 3 px) and differs from that box's own ground marks a stroke under the text. Boxes on a
    // busy ground (a picture: over 45% of rows or columns differ) are skipped and counted, not flagged.
    if (process.env.NO_LINE !== '1') {
      const rects = await page.evaluate(() => {
        const vw = innerWidth, vh = innerHeight, out = [];
        const vis = (e) => { for (let a = e; a && a.nodeType === 1; a = a.parentElement) { const s = getComputedStyle(a); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false; if (a.matches('details:not([open]) > :not(summary), [hidden]')) return false; } return true; };
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let n; while ((n = walker.nextNode())) {
          const txt = n.textContent.trim(); if (txt.length < 2) continue;
          const el = n.parentElement; if (!el || el.closest('script, style, noscript') || !vis(el)) continue;
          const c = getComputedStyle(el).color; if (/rgba\([^)]*,\s*0\)$/.test(c) || c === 'transparent') continue;
          const rg = document.createRange(); rg.selectNodeContents(n);
          for (const r of rg.getClientRects()) { if (r.width < 6 || r.height < 6 || r.bottom < 0 || r.top > vh || r.right < 0 || r.left > vw) continue; out.push({ l: r.left, t: r.top, r: r.right, b: r.bottom, text: txt.slice(0, 50), tag: el.tagName.toLowerCase() + (el.getAttribute('class') ? '.' + el.getAttribute('class').split(' ')[0] : '') }); }
        }
        for (const e of document.querySelectorAll('body *')) if ([...e.childNodes].some((x) => x.nodeType === 3 && x.textContent.trim())) e.setAttribute('data-lb', '');
        return out;
      });
      const hide = await page.addStyleTag({ content: '*,*::before,*::after{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;-webkit-text-stroke:0!important;text-decoration-color:transparent!important;caret-color:transparent!important}svg text,svg tspan{fill:transparent!important;stroke:transparent!important}[data-lb]{border-color:transparent!important;outline-color:transparent!important;box-shadow:none!important}' });
      await new Promise((r) => setTimeout(r, 400));
      let b64 = null; try { b64 = await page.screenshot({ encoding: 'base64' }); } catch (e) { /* skip LINE for this state */ }
      await hide.evaluate((n) => n.remove()); await page.evaluate(() => { for (const e of document.querySelectorAll('[data-lb]')) e.removeAttribute('data-lb'); });
      if (b64) {
        const found = await page.evaluate(async (b64, rects, dpr) => {
          const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
          const cv = new OffscreenCanvas(img.width, img.height), g = cv.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
          const res = [], seen = new Set(); let busy = 0;
          for (const R of rects) {
            const x0 = Math.max(0, Math.floor((R.l - 3) * dpr)), y0 = Math.max(0, Math.floor((R.t - 3) * dpr)), x1 = Math.min(img.width, Math.ceil((R.r + 3) * dpr)), y1 = Math.min(img.height, Math.ceil((R.b + 3) * dpr));
            const W = x1 - x0, H = y1 - y0; if (W < 8 || H < 8) continue;
            const d = g.getImageData(x0, y0, W, H).data, L = new Float32Array(W * H);
            for (let i = 0; i < W * H; i++) L[i] = 0.2126 * d[4 * i] + 0.7152 * d[4 * i + 1] + 0.0722 * d[4 * i + 2];
            const sorted = Float32Array.from(L).sort(), med = sorted[sorted.length >> 1];
            const dev = (i) => Math.abs(L[i] - med) > 28;
            let rows = [], cols = [];
            for (let y = 0; y < H; y++) { let k = 0; for (let x = 0; x < W; x++) if (dev(y * W + x)) k++; if (k >= 0.55 * W) rows.push(y); }
            for (let x = 0; x < W; x++) { let k = 0; for (let y = 0; y < H; y++) if (dev(y * W + x)) k++; if (k >= 0.6 * H) cols.push(x); }
            if (rows.length > 0.45 * H || cols.length > 0.45 * W) { busy++; continue; }
            if (!rows.length && !cols.length) continue;
            const key = R.text + '|' + Math.round(R.t); if (seen.has(key)) continue; seen.add(key);
            // through: the stroke crosses the glyphs' own rectangle; touching: it lies only in the 3 px margin around it
            const m = 3 * dpr, through = rows.some((y) => y >= m && y < H - m) || cols.some((x) => x >= m && x < W - m);
            res.push({ kind: 'LINE', what: (through ? 'stroke through the text: ' : 'stroke within 3 px of the text: ') + (rows.length ? `${rows.length} px horizontal` : '') + (rows.length && cols.length ? ', ' : '') + (cols.length ? `${cols.length} px vertical` : ''), through, a: R.text, tag: R.tag, box: { l: R.l, t: R.t, r: R.r, b: R.b } });
          }
          return { res, busy };
        }, b64, rects, dpr);
        res.flags.push(...found.res); res.lineBusy = found.busy;
      }
    }
    await page.evaluate((flags) => { for (const f of flags) { const d = document.createElement('div'); d.style.cssText = `position:fixed;left:${f.box.l}px;top:${f.box.t}px;width:${Math.max(2, f.box.r - f.box.l)}px;height:${Math.max(2, f.box.b - f.box.t)}px;outline:2px solid ${f.kind === 'OVERLAP' ? '#f0f' : f.kind === 'CLIP' ? '#0cf' : '#fc0'};z-index:2147483647;pointer-events:none`; document.body.appendChild(d); } }, res.flags);
    let shot = `${out}/${name}-${w}.png`; try { await page.screenshot({ path: shot }); } catch (e) { await new Promise((r) => setTimeout(r, 1500)); try { await page.screenshot({ path: shot }); } catch (e2) { console.log(`screenshot failed: ${name} ${w}: ${e2.message}`); shot = null; } }
    report.push({ state: name, width: w, texts: res.n, lineBusy: res.lineBusy || 0, flags: res.flags.map(({ box, ...f }) => ({ ...f, box: Object.fromEntries(Object.entries(box).map(([k, v]) => [k, Math.round(v)])) })), shot });
    await page.close();
  }
}
await browser.close();
fs.writeFileSync(`${out}/layout-audit.json`, JSON.stringify(report, null, 1));
for (const r of report) { const c = {}; for (const f of r.flags) c[f.kind] = (c[f.kind] || 0) + 1; console.log(`${r.state} @${r.width}: ${r.texts} texts ${JSON.stringify(c)}`); }

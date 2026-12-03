// ink.mjs: SD1, score thumbnails readable in both themes (design's gate on studio 1badd15: in dark mode the story's
// sample cards drew their incipits black on the dark card, 1.2:1). In the page: every drawn incipit (an engraving
// in .inc, .stop-inc, .gen-inc or .hf-inc) has its noteheads and staff lines at INK_MIN or more against the ground
// behind them (the nearest background that is not transparent).
export const INK_MIN = 3;
export const LINE_MIN_PX = 0.75;  // a thumbnail's staff line as drawn, CSS px
export const THUMBS = '.inc > svg, .stop-inc > svg, .gen-inc > svg, .hf-inc > svg';

export function inkMeasure([sel, min, LINE_MIN_PX = 0.75]) {
  // any CSS colour (rgb, oklch, color-mix...) as [r, g, b, a], through a 1x1 canvas; oklch read as rgb numbers made a
  // night page's ground white (first sweep, 2026-11-26)
  const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true }), memo = new Map();
  const rgb = c => { if (!c || c === 'none') return null; if (memo.has(c)) return memo.get(c); let v = null; const m = /^rgba?\(([^)]+)\)$/.exec(String(c).trim());
    if (m) { const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat); v = [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; }
    else { cx.clearRect(0, 0, 1, 1); cx.fillStyle = 'rgba(0,0,0,0)'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; v = [d[0], d[1], d[2], d[3] / 255]; }
    memo.set(c, v); return v; };
  const lum = c => { const [r, g, b] = c.slice(0, 3).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const ground = el => { for (let e = el; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c && (c.length < 4 || c[3] > 0.5)) return c; } return [255, 255, 255]; };
  const out = { thumbs: 0, low: [], min: null };
  for (const sv of document.querySelectorAll(sel)) {
    const r = sv.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const head = sv.querySelector('g.notehead use, g.notehead path, g.note use'), line = sv.querySelector('g.staff > path');
    if (!head && !line) continue;
    const gr = ground(sv.parentElement), parts = [];
    if (head) parts.push(['notehead', rgb(getComputedStyle(head).fill)]);
    if (line) parts.push(['staff line', rgb(getComputedStyle(line).stroke)]);
    out.thumbs++;
    // design minor (011cbe7, an SD1 gap): three-staff dark thumbnails measured 1.5-3.0:1 on their staff lines, drawn so
    // thin that anti-aliasing greyed them; the colour alone read 13:1. A staff line drawn under LINE_MIN_PX fails.
    if (line) {
      const cs = getComputedStyle(line), ctm = line.getScreenCTM(), sw = parseFloat(cs.strokeWidth || '0');
      const px = cs.vectorEffect === 'non-scaling-stroke' ? sw : sw * (ctm ? Math.hypot(ctm.b, ctm.d) : 1);
      out.line_px = out.line_px == null ? px : Math.min(out.line_px, px);
      if (px < LINE_MIN_PX) out.low.push({ what: 'staff line width', px: +px.toFixed(2), card: (sv.closest('[data-id]') || sv.parentElement).getAttribute('data-id') || sv.parentElement.className });
    }
    for (const [what, c] of parts) {
      if (!c || (c.length > 3 && c[3] === 0)) continue;
      const k = ratio(c, gr); out.min = out.min == null ? k : Math.min(out.min, k);
      if (k < min) out.low.push({ what, ink: `rgb(${c.slice(0, 3).join(',')})`, ground: `rgb(${gr.slice(0, 3).join(',')})`, ratio: +k.toFixed(2), card: (sv.closest('[data-id]') || sv.parentElement).getAttribute('data-id') || sv.parentElement.className });
    }
  }
  if (out.min != null) out.min = +out.min.toFixed(2);
  return out;
}
export const inkArgs = () => [THUMBS, INK_MIN, LINE_MIN_PX];
export const inkOk = r => r.low.length === 0;

// SM2, SM3 (design's gate on 1badd15, the story): text and controls against their own ground, in either theme.
// text: the element's colour against the nearest opaque background behind it, TEXT_MIN (LARGE_MIN at 18.66 px bold or
// 24 px); a control: its background against the ground around it, CONTROL_MIN. Hidden elements are skipped.
export const UI = [
  ['text', '.st-card .sub.st-label'], ['text', '.fp-link'], ['text', '.st-badge'],  // SM9: the verdict badges
  ['control', '.pbtn'], ['control', '.card-p .play-badge'],
];
export function uiMeasure([items]) {
  // any CSS colour (rgb, oklch, color-mix...) as [r, g, b, a], through a 1x1 canvas; oklch read as rgb numbers made a
  // night page's ground white (first sweep, 2026-11-26)
  const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true }), memo = new Map();
  const rgb = c => { if (!c || c === 'none') return null; if (memo.has(c)) return memo.get(c); let v = null; const m = /^rgba?\(([^)]+)\)$/.exec(String(c).trim());
    if (m) { const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat); v = [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; }
    else { cx.clearRect(0, 0, 1, 1); cx.fillStyle = 'rgba(0,0,0,0)'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; v = [d[0], d[1], d[2], d[3] / 255]; }
    memo.set(c, v); return v; };
  const lum = c => { const [r, g, b] = c.slice(0, 3).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const ground = el => { for (let e = el; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c && (c.length < 4 || c[3] > 0.5)) return c; } return [255, 255, 255]; };
  const out = { n: 0, low: [] };
  for (const [kind, sel] of items) for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el); if (!r.width || !r.height || cs.visibility === 'hidden') continue;
    let k, min;
    if (kind === 'text') {
      const px = parseFloat(cs.fontSize), large = px >= 24 || (px >= 18.66 && +cs.fontWeight >= 700);
      k = ratio(rgb(cs.color), ground(el)); min = large ? 3 : 4.5;
    } else { k = ratio(rgb(cs.backgroundColor), ground(el.parentElement)); min = 3; }
    out.n++;
    if (k < min) out.low.push({ sel, ratio: +k.toFixed(2), min, color: kind === 'text' ? cs.color : cs.backgroundColor, ground: `rgb(${ground(kind === 'text' ? el : el.parentElement).slice(0, 3).join(',')})`, text: (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 50) });
  }
  return out;
}
export const uiArgs = () => [UI];

// SM6 (design's gate on 1badd15): figure text keeps a readable size on a phone. Each visible <text> of a figure's SVG
// (svg.fig-svg, or any svg in a figure), at its drawn size: its font-size times the SVG's scale on the screen.
export const FIG_TEXT_MIN = 9;
export function figTextMeasure([min]) {
  const out = { n: 0, small: [], minPx: null };
  for (const t of document.querySelectorAll('svg.fig-svg text, figure svg text')) {
    const r = t.getBoundingClientRect(); if (!r.width || !t.textContent.trim()) continue;
    const sv = t.ownerSVGElement, m = sv && sv.getScreenCTM(); if (!m) continue;
    const px = parseFloat(getComputedStyle(t).fontSize) * Math.hypot(m.a, m.b);
    // a figure inside a sideways scroller is read at its own size: skip it (W-WIDTH allows the scroll)
    let scroller = false; for (let e = sv.parentElement; e && e !== document.body; e = e.parentElement) { const o = getComputedStyle(e).overflowX; if ((o === 'auto' || o === 'scroll') && e.scrollWidth > e.clientWidth + 1) { scroller = true; break; } }
    if (scroller) continue;
    out.n++; out.minPx = out.minPx == null ? px : Math.min(out.minPx, px);
    if (px < min) out.small.push({ text: t.textContent.trim().slice(0, 30), px: +px.toFixed(1), figure: (sv.getAttribute('aria-label') || sv.closest('figure')?.querySelector('figcaption')?.textContent || '').slice(0, 50) });
  }
  if (out.minPx != null) out.minPx = +out.minPx.toFixed(1);
  return out;
}

// SM13 (design's gate on 1badd15, Experiment at 320: "1800s" and "1900s" read "18001900s"): axis and figure labels in
// one figure never overlap. Groups: each .cents row, and each figure SVG's <text> labels.
export function labelsMeasure() {
  const out = { groups: 0, labels: 0, hits: [] };
  const groups = [...document.querySelectorAll('.cents')].map(g => [...g.children]).concat([...document.querySelectorAll('svg.fig-svg, svg.hist')].map(s => [...s.querySelectorAll('text')]));
  for (const els of groups) {
    const bs = els.map(e => ({ e, r: e.getBoundingClientRect() })).filter(o => o.r.width && o.r.height && o.e.textContent.trim());
    if (bs.length < 2) continue;
    out.groups++; out.labels += bs.length;
    for (let i = 0; i < bs.length; i++) for (let j = i + 1; j < bs.length; j++) {
      const a = bs[i].r, b = bs[j].r;
      if (a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5) out.hits.push(`${bs[i].e.textContent.trim().slice(0, 20)} / ${bs[j].e.textContent.trim().slice(0, 20)}`);
    }
  }
  return out;
}

// SM15 (design's gate on 1badd15, the showcase at 320: the dark panel's label cut to "THE MODEL'S"): no text is cut by
// an ancestor that hides its overflow (overflow hidden or clip; a sideways scroller is allowed, W-WIDTH checks those).
export function clippedTextMeasure() {
  const out = { n: 0, cut: [] };
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  for (let t = walker.nextNode(); t; t = walker.nextNode()) {
    const el = t.parentElement; if (!el || seen.has(el) || !t.textContent.trim()) continue; seen.add(el);
    if (el.closest('svg, script, style, [aria-hidden="true"], .sr-only, .visually-hidden')) continue;
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none' || cs.textOverflow === 'ellipsis') continue;  // an ellipsis says it is cut
    const rg = document.createRange(); rg.selectNodeContents(el); const r = rg.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    out.n++;
    for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) {
      const s = getComputedStyle(a), ox = s.overflowX;
      if (ox === 'auto' || ox === 'scroll') break;  // a scroller: its content may run past it
      if (ox === 'hidden' || ox === 'clip') {
        const ar = a.getBoundingClientRect();
        if (ar.width <= 2 || ar.height <= 2) break;  // visually hidden on purpose (the story's table headers on a phone, read as labels)
        if (ar.width && (r.right > ar.right + 1 || r.left < ar.left - 1)) out.cut.push({ text: el.textContent.trim().slice(0, 40), by: (a.className && a.className.baseVal === undefined ? String(a.className) : a.tagName).slice(0, 40), past: Math.round(Math.max(r.right - ar.right, ar.left - r.left)) });
        break;
      }
    }
  }
  return out;
}

// Every coloured text and figure mark (director 2026-11-26, after SM2/SM3/SM9 slipped through a selector list): each
// visible text run (HTML colour, SVG text fill) at 4.5:1 against the ground it sits on (3:1 at 24 px, or 18.66 px bold),
// and each figure mark (a point, interval, bar or zero line in a figure's SVG) at 3:1. Gridlines and bands (gl, grid,
// band, bg, track classes) are decoration and not marks; text in an aria-hidden decoration is skipped.
export async function contrastSweep([textMin, markMin]) {
  // entrance animations and pulses settled to their end state first: a text read mid-fade measured 1:1
  const settle = document.createElement('style'); settle.textContent = '*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;animation-iteration-count:1!important;transition:none!important}';
  document.head.append(settle); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  // any CSS colour as [r, g, b, a], through a 1x1 canvas
  const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true }), memo = new Map();
  const rgb = c => { if (!c || c === 'none') return null; if (memo.has(c)) return memo.get(c); let v = null; const m = /^rgba?\(([^)]+)\)$/.exec(String(c).trim());
    if (m) { const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat); v = [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; }
    else { cx.clearRect(0, 0, 1, 1); cx.fillStyle = 'rgba(0,0,0,0)'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; v = [d[0], d[1], d[2], d[3] / 255]; }
    memo.set(c, v); return v; };
  const lum = c => { const [r, g, b] = c.slice(0, 3).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const alphaOf = el => { let a = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) a *= parseFloat(getComputedStyle(e).opacity || 1); return a; };
  const opaque = e => { const c = rgb(getComputedStyle(e).backgroundColor); return c && c[3] > 0.5 ? c : null; };
  // the ground painted under a point: the first element in the stack there (other than the element and what it holds)
  // with an opaque background; an element painted over another (a label over a panel) takes the panel's
  const ground = (el, x, y) => {
    const own = opaque(el); if (own) return own;  // a badge or a disc: its text sits on its own fill
    if (x >= 0 && y >= 0 && x < innerWidth && y < innerHeight) for (const e of document.elementsFromPoint(x, y)) { if (e === el || el.contains(e)) continue; if (e.contains(el) || !el.contains(e)) { const c = opaque(e); if (c) return c; } }
    for (let e = el; e; e = e.parentElement) { const c = opaque(e); if (c) return c; } return rgb(getComputedStyle(document.documentElement).backgroundColor) || [255, 255, 255, 1];
  };
  const mix = (fg, bg, a) => fg.slice(0, 3).map((v, i) => v * a + bg[i] * (1 - a));
  const figOf = e => { const f = e.closest('figure'), s = e.ownerSVGElement || e.closest('svg'); return ((f && f.querySelector('figcaption') && f.querySelector('figcaption').textContent) || (s && s.getAttribute('aria-label')) || '').slice(0, 40); };
  const out = { texts: 0, marks: 0, low: [] };
  const texts = [], seen = new Set(), walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let t = walker.nextNode(); t; t = walker.nextNode()) {
    const el = t.parentElement; if (!el || seen.has(el) || !t.textContent.trim()) continue; seen.add(el);
    if (el.closest('script, style, [aria-hidden="true"], .sr-only, .visually-hidden, option')) continue;
    texts.push(el);
  }
  const marks = [...document.querySelectorAll('figure svg :is(circle, rect, line, path), svg.fig-svg :is(circle, rect, line, path), .st-forest svg :is(circle, line)')]
    .filter(m => !/\b(gl|grid|band|bg|track|hit|f-band)\b/.test(m.getAttribute('class') || '') && !m.closest('defs, clipPath, mask'));
  const H = document.documentElement.scrollHeight, step = Math.max(200, innerHeight - 40), done = new Set();
  for (let y0 = 0; y0 < H; y0 += step) {
    scrollTo(0, y0); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    for (const el of texts) {
      if (done.has(el)) continue;
      const r = el.getBoundingClientRect(); if (!r.width || !r.height || r.top < 0 || r.bottom > innerHeight) continue;
      // covered here (a sticky header or chapter bar over it): measured at another scroll step instead
      const top = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), r.top + r.height / 2);
      if (!top || !(top === el || el.contains(top) || top.contains(el))) continue;
      done.add(el);
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden') continue;
      const isSvg = el instanceof SVGElement, col = rgb(isSvg ? cs.fill : cs.color); if (!col || col[3] === 0) continue;
      const bg = ground(el, r.left + r.width / 2, r.top + r.height / 2), a = alphaOf(el) * col[3], k = ratio(mix(col, bg, a), bg);
      const sv = isSvg && el.ownerSVGElement, ctm = sv && sv.getScreenCTM(), px = parseFloat(cs.fontSize) * (ctm ? Math.hypot(ctm.a, ctm.b) : 1);
      const sym = /^[\s←→↑↓·•●○◌?!…–—+−×✓✕]+$/.test(el.textContent);  // an arrow or a symbol alone reads as an icon: 3:1
      const min = sym || px >= 24 || (px >= 18.66 && +cs.fontWeight >= 700) ? 3 : textMin;
      out.texts++;
      if (k < min) out.low.push({ kind: 'text', text: el.textContent.trim().slice(0, 36), ratio: +k.toFixed(2), min, cls: String(el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className).slice(0, 30) });
    }
    for (const m of marks) {
      if (done.has(m)) continue;
      const r = m.getBoundingClientRect(); if ((!r.width && !r.height) || r.top < 0 || r.bottom > innerHeight) continue;
      const top = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), r.top + r.height / 2);
      if (top && !(top === m || m.contains(top) || top.contains(m) || top === m.ownerSVGElement || (m.ownerSVGElement && m.ownerSVGElement.contains(top)))) continue;  // covered
      done.add(m);
      const cs = getComputedStyle(m), isLine = m.tagName === 'line' || cs.fill === 'none' || cs.fill === 'transparent';
      const col = rgb(isLine ? cs.stroke : cs.fill); if (!col || col[3] === 0) continue;
      const bg = ground(m.ownerSVGElement, r.left + r.width / 2, r.top + r.height / 2), a = alphaOf(m) * parseFloat(isLine ? cs.strokeOpacity || 1 : cs.fillOpacity || 1) * col[3], k = ratio(mix(col, bg, a), bg);
      out.marks++;
      if (k < markMin) out.low.push({ kind: 'mark', tag: m.tagName, cls: (m.getAttribute('class') || '').slice(0, 30), ratio: +k.toFixed(2), min: markMin, figure: figOf(m) });
    }
  }
  scrollTo(0, 0); settle.remove();
  return out;
}

// Text-against-lines check, run in the page by tools/lines.mjs (director, 2026-11-25: a caption sat on the frame's
// top rule and the overlap check, text against text only, missed it). Step 'mark': every visible piece of DOM text
// as a box (opacity above 0.15 up the tree, so even faded text counts); its element is marked data-lc and the boxes
// go to window.__lc. Step 'hide': the marked text turns transparent (layout, backgrounds and borders unchanged; the
// selector outranks the page's own !important colours), so a
// screenshot shows only what is drawn under the text: canvas, WebGL and SVG strokes. tools/lines-report.py then fails
// any box whose area, plus a 3 px margin, holds line pixels in that screenshot.
window.__lcStep = (step) => {
  if (step === 'hide') {
    const s = document.createElement('style'); s.id = 'lc-hide';
    s.textContent = '[data-lc]:not(#lc-none):not(#lc-none){transition:none!important;color:transparent!important;text-shadow:none!important;-webkit-text-stroke:0!important;text-decoration-color:transparent!important;caret-color:transparent!important}';
    document.head.appendChild(s); return;
  }
  if (step === 'show') { document.getElementById('lc-hide')?.remove(); return; }
  const vis = (el) => {
    let op = 1;
    for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden') return 0;
      if ((cs.clip && cs.clip.startsWith('rect(0')) || (cs.overflow === 'hidden' && e.offsetWidth <= 1 && e.offsetHeight <= 1)) return 0;
      op *= parseFloat(cs.opacity);
    }
    const c = getComputedStyle(el).color;
    return /rgba\([^)]*,\s*0\)$/.test(c) || c === 'transparent' ? 0 : op;
  };
  const W = innerWidth, H = innerHeight, boxes = [];
  // text scrolling under an opaque fixed bar is covered by it: only the part below the bar's edge counts, kept clear of
  // that edge (the 3 px margin would otherwise read the bar's own edge as a line)
  const bar = document.querySelector('.bar'), bb = bar && bar.getBoundingClientRect(), bc = bar && getComputedStyle(bar).backgroundColor;
  const barTop = bb && /^rgb\(/.test(bc) ? bb.bottom : -1;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    if (!n.nodeValue.trim()) continue;
    const el = n.parentElement;
    if (!el || el.closest('svg, .visually-hidden, .pieces')) continue;
    const op = vis(el); if (op < 0.15) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    const underBar = barTop > 0 && !el.closest('.bar');
    for (const q0 of r.getClientRects()) {
      const q = { left: q0.left, right: q0.right, top: underBar ? Math.max(q0.top, barTop + 4) : q0.top, bottom: q0.bottom, width: q0.width };
      q.height = q.bottom - q.top;
      if (q.width < 2 || q.height < 2 || q.right < 0 || q.left > W || q.bottom < 0 || q.top > H) continue;
      el.setAttribute('data-lc', '');
      if (!el.__lcId) el.__lcId = ++window.__lcN || (window.__lcN = 1);
      { const cs = getComputedStyle(el); boxes.push({ t: n.nodeValue.trim().slice(0, 40), full: n.nodeValue, id: el.__lcId, c: (el.className && String(el.className)) || el.tagName.toLowerCase(), op: +op.toFixed(2), b: [q.left, q.top, q.right, q.bottom].map((v) => +v.toFixed(1)), fg: cs.color, fs: parseFloat(cs.fontSize), fw: parseInt(cs.fontWeight, 10) || 400, own: (() => { const bw = ['Top', 'Right', 'Bottom', 'Left'].map((k) => cs[`border${k}Style`] !== 'none' ? parseFloat(cs[`border${k}Width`]) || 0 : 0); if (!bw.some((v) => v > 0) && !(cs.backgroundImage !== 'none' && el.matches('.ribbon li.after.edge button')) && !el.matches('.ink-cross')) return undefined;   /* .ink-cross: the paper backing where world V's edge crosses a line (bar, plate) is its own ground */ const R = el.getBoundingClientRect(), sp = el.matches('.ink-cross') ? Math.max(0, parseFloat((cs.boxShadow.match(/(-?[\d.]+)px(?!.*px)/) || [])[1]) || 0) : 0; return [R.left - sp, R.top - sp, R.right + sp, R.bottom + sp, ...bw].map((v) => +v.toFixed(1)); })() }); }   /* a backing's box-shadow spread (its last length) is part of its ground */   /* colour and size: the contrast check (design QA HC4, HC10); own: the element's own border box and widths, which the report leaves out (a control's outline is not a line its text sits on: the scroll cue's ring, 1.6 px under its arrow's font box); also 'after 1909' on its paper backing while world V's edge crosses it, whose backing's edge against the green is its own (design's a71a4d7 gate, 4b: measure text to rim, not backing to rim) */
    }
  }
  // the stage's own layers: while the sky takes over they are whole or gone, never a half-faded strip
  const opOf = (sel) => { const e = document.querySelector(sel); return e ? +parseFloat(getComputedStyle(e).opacity).toFixed(3) : null; };
  const stage = { gl: opOf('.gl'), dom: opOf('.dom-line'), skyward: document.documentElement.classList.contains('skyward') };
  // share-alike credits on screen: each visible element whose own text names the licence
  const credits = [...new Set(boxes.filter((b) => /BY-SA/.test(b.full)).map((b) => b.id))].length;
  // the doors' pictures, with what each should show
  const doors = [...document.querySelectorAll('.door-pic')].map((im) => { const R = im.getBoundingClientRect(), fit = getComputedStyle(im).objectFit, nw = im.naturalWidth || R.width, nh = im.naturalHeight || R.height, sc = fit === 'contain' ? Math.min(R.width / nw, R.height / nh) : 1, cw = fit === 'contain' ? nw * sc : R.width, ch = fit === 'contain' ? nh * sc : R.height;
    const r = { left: R.left + (R.width - cw) / 2, top: R.top + (R.height - ch) / 2, right: R.left + (R.width + cw) / 2, bottom: R.top + (R.height + ch) / 2 };   // the picture itself, inside any letterbox
    return { door: im.closest('.door')?.dataset.door, b: [r.left, r.top, r.right, r.bottom].map((v) => +v.toFixed(1)) }; }).filter((d) => d.b[2] > 0 && d.b[0] < W && d.b[3] > 0 && d.b[1] < H);
  // non-text pieces that carry meaning, for the 3:1 check (design QA HC5, HC12): the ribbon's line, fill, after-dashes,
  // bar and dot, the clef columns kept at the strip's left edge, and the bar's sound icon (design's a71a4d7 gate, 4a; its glyph's own box: below 760 px the button is a 44 px tap target round the 20 px glyph, and the 3% tail of that box read the paper); the report measures them from the capture's pixels
  const nontext = [];
  for (const [sel, kind] of [['.ribbon-track', 'ribbon line'], ['.ribbon-fill', 'ribbon fill'], ['.ribbon-after', 'ribbon after-dashes'], ['.ribbon-bar', 'ribbon bar'], ['.ribbon-dot', 'ribbon dot'], ['.clefcol', 'clef column'], ['.bar .mt-sound-mute svg', 'nav sound icon']]) {
    for (const e of document.querySelectorAll(sel)) { const R = e.getBoundingClientRect(); let o = 1, v = true; for (let x = e; x && x !== document.documentElement; x = x.parentElement) { const cs = getComputedStyle(x); if (cs.display === 'none' || cs.visibility === 'hidden') { v = false; break; } o *= parseFloat(cs.opacity); }
      if (v && o > 0.5 && R.width >= 2 && R.height >= 1 && R.right > 0 && R.left < W && R.bottom > 0 && R.top < H) nontext.push({ kind, b: [Math.max(0, R.left), Math.max(0, R.top), Math.min(W, R.right), Math.min(H, R.bottom)].map((q) => +q.toFixed(1)) }); } }
  // text drawn into the WebGL layers (the night block, the cover's credit lines) against the strip's band (design QA HC2, HC11)
  const gl = window.__glText || {}, glHits = [];
  if (gl.band) for (const [kind, list] of [['night', gl.night || []], ['cover', gl.cover || []]]) for (const q of list) { if (q[3] > gl.band[0] - 6 && q[1] < gl.band[1] && q[2] > 0 && q[0] < W) glHits.push(`${kind} "${q[4]}" runs to y ${Math.round(q[3])}, the strip's torn edge is at ${Math.round(gl.band[0])}`); }
  // the cover's drawn lines must not meet (the night block's rows are 0.35 em apart and are checked by TORN and NIGHT-BLOCK; 2026-11-28, 1280 x 720: the cover's 'MUSIC BY' under 'MAPLE LEAF RAG')
  for (const [kind, list] of [['cover', gl.cover || []]]) for (let a = 0; a < list.length; a++) for (let b = a + 1; b < list.length; b++) { const p = list[a], q = list[b]; if (p[2] > q[0] - 2 && p[0] < q[2] + 2 && p[3] > q[1] - 2 && p[1] < q[3] + 2) glHits.push(`${kind} "${p[4]}" [${p.slice(0, 4).map(Math.round)}] meets "${q[4]}" [${q.slice(0, 4).map(Math.round)}] (drawn text on drawn text)`); }
  const barB = bb ? bb.bottom : 0, rib = document.querySelector('.ribbon'), ribT = rib && getComputedStyle(rib).display !== 'none' && rib.getBoundingClientRect().height ? rib.getBoundingClientRect().top : H;
  // drawn shapes too faint for the pixel test (the timeline's histogram bars, 22% ink): any text box within 3 px of
  // one fails (design QA HM1: 'Turn the sound on' on the bars)
  const shapes = [...document.querySelectorAll('svg.density rect')].map((r) => r.getBoundingClientRect()).filter((q) => q.width > 0 && q.height > 0 && q.bottom > 0 && q.top < H);
  const densOn = (() => { const d = document.querySelector('svg.density'); if (!d) return false; let e = d; let o = 1; for (; e && e !== document.documentElement; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return false; o *= parseFloat(cs.opacity); } return o > 0.15; })();
  const shapeHits = densOn ? boxes.filter((b) => shapes.some((q) => b.b[0] - 3 < q.right && b.b[2] + 3 > q.left && b.b[1] - 3 < q.bottom && b.b[3] + 3 > q.top)).map((b) => b.t) : [];
  // every control a visitor can see must take a tap at its centre: the topmost element there is the control or inside
  // it (director, 2026-11-25, design QA HB1: the canvas lay over 'Next' on phones)
  const blocked = [], tappable = [];
  for (const c of document.querySelectorAll('button, a[href], input, [role="button"], summary')) {
    if (c.closest('.visually-hidden')) continue;
    if (/rgba\([^)]*,\s*0\)$/.test(getComputedStyle(c).color) && !c.querySelector('svg, img')) continue;   // a label set transparent is not offered (the phone ribbon's hidden years)
    const r = c.getClientRects()[0] || c.getBoundingClientRect();   /* an inline link's first line (its box centre can fall between lines) */
    if (r.width < 4 || r.height < 4 || r.right < 0 || r.left > W || r.bottom < 0 || r.top > H) continue;
    let o = 1, vis = true; for (let e = c; e && e !== document.documentElement; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') { vis = false; break; } o *= parseFloat(cs.opacity); }
    if (!vis || o < 0.5) continue;
    const name0 = (c.getAttribute('aria-label') || c.textContent || c.tagName).trim().slice(0, 30);
    if (getComputedStyle(c).pointerEvents === 'none') { blocked.push(`${name0} takes no taps (pointer-events none)`); continue; }   /* a control drawn on screen that ignores taps is blocked too (design QA of 0b9e3c6: 'after 1909' on phones) */
    const x = Math.min(W - 1, Math.max(0, r.left + r.width / 2)), y = Math.min(H - 1, Math.max(0, r.top + r.height / 2));
    if (barTop > 0 && y < barTop && !c.closest('.bar')) continue;   // scrolled under the opaque bar: out of sight
    const top = document.elementFromPoint(x, y);
    const name = (c.getAttribute('aria-label') || c.textContent || c.tagName).trim().slice(0, 30);
    if (top && (top === c || c.contains(top))) tappable.push(name);
    if (top && top !== c && !c.contains(top)) blocked.push(`${name} under ${top.id ? '#' + top.id : top.className ? '.' + String(top.className).split(' ')[0] : (top.textContent || top.tagName).trim().slice(0, 20)}`);
  }
  // the sound control over the sample card or its caption (design QA HC7)
  const cardHits = [], snd = document.querySelector('.sound-wrap'), sr = snd && getComputedStyle(snd).opacity > 0.5 ? snd.getBoundingClientRect() : null;
  if (sr) for (const sel of ['.samples.on', '.sample-text.on']) { const e = document.querySelector(sel); if (!e) continue; const R = e.getBoundingClientRect(); if (R.width && sr.left < R.right - 1 && sr.right > R.left + 1 && sr.top < R.bottom - 1 && sr.bottom > R.top + 1) cardHits.push(`${sel} [${[R.left, R.top, R.right, R.bottom].map(Math.round)}] under the sound control [${[sr.left, sr.top, sr.right, sr.bottom].map(Math.round)}]`); }
  // DOOR-CUT (design QA HC6, director 2026-11-25): each door picture's score ends at a barline, and nothing but staff
  // lines touches its right edge (a notehead, stem or beam cut by the edge fails). Read from the picture's own pixels:
  // ink is anything 40 levels off the paper; staff lines are rows inked across most of the score; staves are runs of
  // five; a barline is a column inked over a staff's whole height in the last 30 px of the score.
  const doorCut = [];
  for (const im of document.querySelectorAll('.door-pic')) {
    if (!im.complete || !im.naturalWidth) continue;
    const name = im.closest('.door')?.dataset.door, w = im.naturalWidth, h = im.naturalHeight;
    if (name === 'explore') continue;   // the map: no score in it
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g2 = cv.getContext('2d'); g2.drawImage(im, 0, 0);
    const px = g2.getImageData(0, 0, w, h).data, paper = [px[0], px[1], px[2]];
    const ink = new Uint8Array(w * h);
    for (let i = 0; i < w * h; i++) ink[i] = Math.max(Math.abs(px[i * 4] - paper[0]), Math.abs(px[i * 4 + 1] - paper[1]), Math.abs(px[i * 4 + 2] - paper[2])) > 40 ? 1 : 0;
    const colInk = (x, y0, y1) => { let n = 0; for (let y = y0; y <= y1; y++) n += ink[y * w + x]; return n; };
    let xl = w, xr = -1;
    for (let x = 0; x < w; x++) if (colInk(x, 0, h - 1) > 0) { xl = Math.min(xl, x); xr = x; }
    if (xr < 0) continue;
    const rowsFull = []; for (let y = 0; y < h; y++) { let n = 0; for (let x = xl; x <= xr; x++) n += ink[y * w + x]; if (n > 0.5 * (xr - xl + 1)) rowsFull.push(y); }
    const lines = []; for (const y of rowsFull) { if (lines.length && y - lines[lines.length - 1][1] <= 1) lines[lines.length - 1][1] = y; else lines.push([y, y]); }
    const staves = []; for (let i = 0; i + 4 < lines.length; ) { const gaps = [1, 2, 3, 4].map((k) => lines[i + k][0] - lines[i + k - 1][0]); const g0 = gaps[0];
      if (g0 > 3 && gaps.every((q) => Math.abs(q - g0) <= 2)) { staves.push([lines[i][0], lines[i + 4][1]]); i += 5; } else i++; }
    if (!staves.length) { doorCut.push(`${name}: no staff found in the picture`); continue; }
    const onLine = (y) => lines.some(([a, b]) => y >= a - 1 && y <= b + 1);
    const missing = staves.filter(([t, b]) => { for (let x = xr; x >= Math.max(xl, xr - 30); x--) if (colInk(x, t, b) >= 0.9 * (b - t + 1)) return false; return true; });
    if (missing.length) doorCut.push(`${name}: the score does not end at a barline (${missing.length} of ${staves.length} staves have none in the last 30 px)`);
    // the edge: ink in the last 2 columns that is not a staff line, outside any barline there
    let cutRows = 0, run = 0;
    for (let y = 0; y < h; y++) { const e = ink[y * w + xr] || ink[y * w + xr - 1]; const barHere = staves.some(([t, b]) => y >= t && y <= b && Math.max(colInk(xr, t, b), colInk(xr - 1, t, b)) >= 0.9 * (b - t + 1));   // a barline on the edge, or one column in (anti-aliased)
      if (e && !onLine(y) && !barHere) { run++; cutRows = Math.max(cutRows, run); } else run = 0; }
    if (cutRows >= 3) doorCut.push(`${name}: something is cut by the picture's right edge (${cutRows} px of ink off the staff lines at x ${xr} of ${w})`);
  }
  // CLAMP (director via design, 2026-11-25: a caption cut "Howard Universit…"): visible cut text ends at a whole word,
  // with no space or punctuation before one '…', never '...', and its full text is there for screen readers (a
  // visually hidden copy beside it, an aria-label, or data-full). A browser clamp (line-clamp, text-overflow) that
  // actually clips fails outright: its ellipsis follows whatever character the line ends on.
  const clampHits = [], seenClamp = new Set();
  const shown = (e) => { const cs = getComputedStyle(e), R = e.getBoundingClientRect(); return cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity > 0.05 && R.width > 2 && R.height > 2 && R.right > 0 && R.left < W && R.bottom > 0 && R.top < H && !e.closest('.sr-only, .sm-sr'); };
  const tag = (e) => (e.id ? '#' + e.id : e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/)[0] : e.tagName.toLowerCase());
  for (const e of document.querySelectorAll('body *')) {
    if (!shown(e)) continue;
    const cs = getComputedStyle(e), lc2 = cs.webkitLineClamp || cs.getPropertyValue('-webkit-line-clamp');
    // a clamped box need not report its overflow in scrollHeight (Chromium's newer line-clamp does not), so an unclamped
    // copy at the same width is measured
    let lineClamp = false;
    if (lc2 && lc2 !== 'none' && e.parentElement) {
      const R = e.getBoundingClientRect(), c = e.cloneNode(true);
      c.style.cssText += `;-webkit-line-clamp:none;line-clamp:none;display:block;max-height:none;height:auto;position:absolute;visibility:hidden;left:0;top:0;width:${R.width}px`;
      e.parentElement.appendChild(c); lineClamp = c.getBoundingClientRect().height > R.height + 2; c.remove();
    }
    const ellip = cs.textOverflow === 'ellipsis' && cs.overflowX !== 'visible' && e.scrollWidth > e.clientWidth + 1;
    if (lineClamp || ellip) clampHits.push(`${tag(e)} is clamped by the browser (${lineClamp ? 'line-clamp ' + lc2 : 'text-overflow'}): "…${e.textContent.trim().slice(-30)}"`);
  }
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = walk.nextNode()); ) {
    const e = n.parentElement, t = n.data.replace(/\s+$/, '');
    if (!e || !/(…|\.\.\.)$/.test(t) || !shown(e) || seenClamp.has(e)) continue;
    seenClamp.add(e);
    const vis = e.textContent.replace(/\s+$/, ''), body = vis.replace(/(…|\.\.\.)$/, ''), where = `${tag(e)} "…${body.slice(-30)}…"`;
    if (/\.\.\.$/.test(vis)) { clampHits.push(`${where} ends in "..." (one "…")`); continue; }
    if (/[\s.,;:!?|·–—-]$/u.test(body)) { clampHits.push(`${where} has "${body.slice(-1).trim() || 'a space'}" before the "…"`); continue; }
    const host = e.closest('[aria-hidden="true"]') || e;
    const sib = [...(host.parentElement?.children || [])].find((c) => c !== host && c.matches('.sr-only, .sm-sr'));
    const full = (sib && sib.textContent) || host.getAttribute('aria-label') || host.dataset.full || null;
    if (!full) { if (host.getAttribute('aria-hidden') === 'true') clampHits.push(`${where} is hidden from screen readers with no full text beside it`); continue; }
    const norm = (x) => x.replace(/\s+/g, ' ').trim(), F = norm(full), B = norm(body);
    if (!F.startsWith(B)) { clampHits.push(`${where} is not the start of its full text`); continue; }
    const next = F.charAt(B.length);
    if (next && /[\p{L}\p{N}]/u.test(next) && /[\p{L}\p{N}]$/u.test(B)) clampHits.push(`${where} is cut mid-word (the full text goes on "${F.slice(B.length, B.length + 12)}")`);
  }
  // the night block's lines as drawn (window.__nightBoxes exists on older builds too), for a pixel test in the report: a
  // line half under the strip's paper (design QA HC2) shows bright paper over much of its box
  const nightBoxes = gl.night || (document.documentElement.classList.contains('crossed') && !document.documentElement.classList.contains('skyward') ? window.__nightBoxes || [] : []);
  // the sample card and its heading (director, 2026-11-25: never a card without one): the night's block drawn whole, or the
  // card's own one-line heading, on screen and not faded
  const card = document.querySelector('.samples.on'), head = card && card.querySelector('.sp-head');
  const headR = head && getComputedStyle(head).display !== 'none' ? head.getBoundingClientRect() : null;
  const cardHead = !!(headR && headR.width > 2 && headR.bottom > 0 && headR.top < H && headR.left < W && headR.right > 0 && parseFloat(getComputedStyle(card).opacity) > 0.5);
  // HD2-HD5 (design's gate of 6c0e1f0, 2026-11-25), measured from the page's debug handles (?debug: window.__line,
  // __st, __geo; present on every build since b8b2495) and read from the capture's pixels by the report:
  // CARD-TORN (HD2) the sample card's box; CLEF-EDGE (HD3) where the current piece's clefs are on screen, at the strip's
  // left edge; NOTE-INK (HD4) world II's noteheads ahead of the light; CAP-CLEF (HD5) uses the clef column boxes above.
  const dbg = { card: null, clefZone: null, notesAhead: [], notesBehind: [] };
  { const cr = card && parseFloat(getComputedStyle(card).opacity) > 0.5 ? card.getBoundingClientRect() : null;
    if (cr && cr.width > 4) { dbg.card = [cr.left, cr.top, cr.right, cr.bottom].map((v) => +v.toFixed(1)); dbg.cardBtns = [...card.querySelectorAll('button')].map((b) => b.getBoundingClientRect()).filter((q) => q.width > 0).map((q) => [q.left, q.top, q.right, q.bottom].map((v) => +v.toFixed(1))); } }
  const LN = window.__line, ST = window.__st, GEO = window.__geo;
  // NIGHT-BLOCK (design gate of 4904c9f, HE1): while the model's music is on screen the night's whole block (heading,
  // cutoff, provenance) is shown; read from ?debug's __st (nt: the block's fade, night: the night's), on every build since b8b2495
  // and the block's drawn lines where they should be, for the report to read their pixels (the title travels with the bar)
  // through the stage canvas's own transform (the sky's pull-back scales it about a point); barS: where the bar is on screen
  if (ST && ST.mx0 != null && ST.ready) { const left = W <= 760 ? 22 : W * 0.32, off = Math.max(0, ST.barS + 46 - left), gc = document.querySelector('.gl');
    const R = gc ? gc.getBoundingClientRect() : { left: 0, top: 0, width: W, height: H }, kx = R.width / W, ky = R.height / H;
    const map = (q) => [R.left + (q[0] + off) * kx, R.top + q[1] * ky, R.left + (q[2] + off) * kx, R.top + q[3] * ky, q[4]];
    dbg.night = { nt: ST.nt, night: ST.night, barS: ST.barS, modelOn: ST.mx0 - ST.camX < W && ST.mx1 - ST.camX > 0, boxes: (window.__nightBoxes || []).map(map) }; }
  if (LN && ST && GEO && ST.pi != null) {
    const p = LN.pieces[ST.pi], camX = ST.camX, track = GEO.track, mob = W <= 760;
    const dyOk = !mob || scrollY >= H * 0.6;   // phones: the strip's own rise is settled (dy = -0.04 H)
    const yOff = p && (p.yOff ?? p.yOff0);
    if (p && p.ready && yOff != null && dyOk && p.meta.era <= 4 && !document.documentElement.classList.contains('skyward')) {
      const dyy = mob ? -0.04 * H : 0, sx = p.x0 - camX;
      const firstX = p.notes.length ? Math.min(...p.notes.map((n) => n.x - n.w * 0.6)) - p.x0 : 40 * p.k, cw = Math.max(30 * p.k, firstX - 4 * p.k);
      // the clefs: at the piece's own start while it is on screen, else where the column keeps them (the left edge)
      if (!mob && sx < W * 0.15 && p.x1 - camX > cw + 120) { const x0 = Math.max(0, sx); dbg.clefZone = { b: [x0, yOff + p.staffTop + dyy, x0 + cw, yOff + p.staffBot + dyy].map((v) => +v.toFixed(1)), staves: (p.staves || []).map(([a, b]) => [+(yOff + a + dyy).toFixed(1), +(yOff + b + dyy).toFixed(1)]), sx: Math.round(sx) }; }
      if (p.meta.era === 2) for (const n of p.notes) {
        const cx = n.x - camX, cy = yOff + n.y + dyy, b = [cx - n.w / 2, cy - n.h / 2, cx + n.w / 2, cy + n.h / 2].map((v) => +v.toFixed(1));
        if (b[0] < W * 0.15 || b[2] > W * 0.85 || b[1] < 70 || b[3] > H - 4) continue;   // clear of the edges' fades (15% of the width each side) and the bar
        b.push(n.open ? 1 : 0);   // 5th: an open head (E0A0/E0A2/E0A3; tools/rings-check.py), 0 on builds before the open-heads rim
        if (cx > track + 70) dbg.notesAhead.push(b); else if (cx < track - 70) dbg.notesBehind.push(b);
      }
    }
  }
  // EDGE (director's ruling, 2026-11-27): in the edge-after / edge-sound states (tools/states.mjs) world V's edge is across
  // 'after 1909' or the sound control: where it landed (window.__edge), whether 'after 1909' takes a tap at its middle and
  // its ink, and whether the sound control is on screen at all
  const edgeTap = (() => { const b = document.querySelector('.ribbon li.after button'); const r = b && b.getBoundingClientRect(); if (!r || r.width < 4) return null;
    const top = document.elementFromPoint(Math.min(W - 1, r.left + r.width / 2), Math.min(H - 1, r.top + r.height / 2));
    return { box: [r.left, r.top, r.right, r.bottom].map((v) => +v.toFixed(1)), hit: !!top && (top === b || b.contains(top)), pe: getComputedStyle(b).pointerEvents, color: getComputedStyle(b).color }; })();
  const soundShown = (() => { const s = document.querySelector('.sound-wrap'); if (!s || !s.getBoundingClientRect().width) return false; let o = 1;
    for (let e = s; e && e !== document.documentElement; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return false; o *= parseFloat(cs.opacity); } return o >= 0.5; })();
  const edge = window.__edge && window.__st ? { ...window.__edge, le: Math.round(window.__edge.x0 - 48 - window.__st.camX), rise: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--cover-rise')) || 0 } : null;   // where the edge is now, as the shot is taken, and whether its green is drawn (--cover-rise)
  // DASH-V (design's gate of a71a4d7, 2026-11-28: inside world V, 1440 stop-024, the line after the 1909 bar went solid): the
  // ribbon's dashes (.ribbon-after) as drawn, their full span (from their left to the track's right) and where world V's
  // drawn edge is, from the page's ?debug handles (window.__line, __st) and --cover-rise
  const dash = (() => { const a = document.querySelector('.ribbon .ribbon-after'), V = ((window.__line || {}).pieces || []).find((p) => p.meta && p.meta.era >= 5);
    if (!a || !V || !window.__st) return null; const r = a.getBoundingClientRect(), tr = a.parentElement.getBoundingClientRect();
    return { l: +r.left.toFixed(1), r: +r.right.toFixed(1), track: +tr.right.toFixed(1), le: Math.round(V.x0 - 48 - window.__st.camX), rise: parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--cover-rise')) || 0 }; })();
  window.__lc = { edge, edgeTap, soundShown, dbg, dash, cardOn: !!card && parseFloat(getComputedStyle(card).opacity) > 0.5, cardHead, doorCut, clampHits, nightBoxes, cardHits, glNight: (gl.night || []).length, glBand: gl.band || null, nontext, glHits, blocked, tappable, shapeHits, W, H, dpr: devicePixelRatio, boxes: boxes.map(({ full, id, ...b }) => b), stage, credits, doors, band: [barB, ribT] };
};

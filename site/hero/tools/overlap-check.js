// Text-box overlap check, run in the page by tools/overlap.mjs: every visible piece of text (DOM text, and the lines
// the night's title block draws into its texture) as a box; reports each pair of unrelated boxes that overlap by more
// than 2 px both ways. Visible = opacity above 0.15 up the tree, not visibility:hidden, colour not transparent, and on
// screen. Returns a JSON string.
(() => {
  const vis = (el) => {
    for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.15) return false;   // faded text counts too (the model's caption, at 0.3, ran over the night's type)
      // visually hidden (a 1 px clipped box kept for screen readers) is not on screen
      if ((cs.clip && cs.clip.startsWith('rect(0')) || (cs.overflow === 'hidden' && e.offsetWidth <= 1 && e.offsetHeight <= 1)) return false;
    }
    const c = getComputedStyle(el).color;
    return !/rgba\([^)]*,\s*0\)$/.test(c) && c !== 'transparent';
  };
  const boxes = [], tiny = [];
  const W = innerWidth, H = innerHeight;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    if (!n.nodeValue.trim()) continue;
    const el = n.parentElement;
    if (!el || el.closest('svg, .visually-hidden, .pieces, .foot, .sequel, [aria-hidden="true"] .clefcol') || !vis(el)) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    for (const q of r.getClientRects()) {
      if (q.width < 2 || q.height < 2 || q.right < 0 || q.left > W || q.bottom < 0 || q.top > H) continue;
      boxes.push({ el, t: n.nodeValue.trim().slice(0, 28), l: q.left, t0: q.top, r: q.right, b: q.bottom });
      { const fs = parseFloat(getComputedStyle(el).fontSize), min = W < 500 ? 12 : 11; if (fs < min - 0.05 && !tiny.some((x) => x.el === el)) tiny.push({ el, t: n.nodeValue.trim().slice(0, 28), fs }); }   // TINY, as the design lane's audit
    }
  }
  // the night block's lines, drawn into a texture, only while it is shown
  const st = document.getElementById('stage'), nb = window.__nightBoxes, night = document.documentElement.classList.contains('crossed') && !document.documentElement.classList.contains('skyward') && !(st && st.classList.contains('released'));
  if (nb && night) for (const [l, t0, r, b, t] of nb) boxes.push({ el: null, t: 'night: ' + t, l, t0, r, b });
  // covered: at a point, some element painted above the text's own (not one of its ancestors) has an opaque ground, so
  // the text is not seen there (a door's heading scrolled under the nav's opaque bar). Elements that take no pointer
  // events are not in elementsFromPoint: text in such an element, or under such a cover, still counts
  const opaque = (e) => { const m = getComputedStyle(e).backgroundColor.match(/rgba?\(([^)]+)\)/); if (!m) return false; const v = m[1].split(/[ ,/]+/).filter(Boolean); return v.length < 4 || parseFloat(v[3]) >= 0.95; };
  // an element above it counts with its ancestors up to the first that holds the text: the nav's opaque bar takes no
  // pointer events itself (only its links do), so it is seen through the link painted over the text (c097318's spot run)
  const coverBy = (f, el) => { for (let e = f; e && !e.contains(el); e = e.parentElement) if (opaque(e)) return true; return false; };
  // every element takes part in the hit test while it runs: a cover with pointer-events: none (the nav's .bar, a sibling
  // under its own links) is otherwise missing from elementsFromPoint (dbbcbf2's spot run, 390 stop-035)
  const peAll = document.createElement('style'); peAll.textContent = '* { pointer-events: auto !important; }';
  const covered = (el, x, y) => { if (!el) return false; document.head.appendChild(peAll); const st = document.elementsFromPoint(x, y); peAll.remove(); const k = st.findIndex((f) => f === el || el.contains(f));
    return k > 0 && st.slice(0, k).some((f) => coverBy(f, el)); };   // the text's own element not hit at all (no pointer events): not known to be covered
  const hits = [];
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], c = boxes[j];
    if (a.el && c.el && (a.el === c.el || a.el.contains(c.el) || c.el.contains(a.el))) continue;
    const ox = Math.min(a.r, c.r) - Math.max(a.l, c.l), oy = Math.min(a.b, c.b) - Math.max(a.t0, c.t0);
    if (ox > 2 && oy > 2) { const x = (Math.min(a.r, c.r) + Math.max(a.l, c.l)) / 2, y = (Math.min(a.b, c.b) + Math.max(a.t0, c.t0)) / 2; if (covered(a.el, x, y) || covered(c.el, x, y)) continue; }
    if (ox > 2 && oy > 2) hits.push(`${a.t} | ${c.t} (${Math.round(ox)}x${Math.round(oy)} at ${Math.round(Math.max(a.l, c.l))},${Math.round(Math.max(a.t0, c.t0))})`);
    // near: two unrelated pieces of text on the same row closer than 6 px read as one line (design QA HC3: 'Moritz
    // Moszkowski' 2 px from 'Turn the sound on'); text in one block (a paragraph, a list) is related
    else if (a.el && c.el && oy > 0.5 * Math.min(a.b - a.t0, c.b - c.t0) && ox > -6 && ox <= 2) {
      const blk = (e) => e.closest('p, li, ol, ul, h1, h2, h3, figcaption, nav, .what, .sound-label, .sp-note, .samples');
      // text under an opaque cover is not seen (2026-11-28, 1280 x 720 stop-040: the third door's 'Experiment' scrolled under
      // the night bar, 1 px from 'EN')
      if (blk(a.el) !== blk(c.el) && !covered(a.el, (a.l + a.r) / 2, (a.t0 + a.b) / 2) && !covered(c.el, (c.l + c.r) / 2, (c.t0 + c.b) / 2)) hits.push(`NEAR ${a.t} | ${c.t} (${Math.round(-ox)} px apart at ${Math.round(Math.min(a.r, c.r))},${Math.round(Math.max(a.t0, c.t0))})`);
    }
  }
  for (const x of tiny) hits.push(`TINY ${x.fs.toFixed(1)} px: ${x.t}`);
  return JSON.stringify({ boxes: boxes.length, hits });
})()

// W-WIDTH (director 2026-11-26: the story was 483 px wide on a 390 phone; after the course's Q-WIDTH): nothing on a
// page is wider than the screen, or wider than its own container. In-page, no arguments; returns
//   { W, sw, past: [...], overgrown: [...], wide: [...] }
// sw: the page's scroll width (html and body: html clips at the viewport, so its scrollWidth alone can hide a wide body).
// past: visible elements whose right edge passes the screen edge (or left edge before 0), outside a sideways scroller;
//   drawn past it inside an ancestor that clips at the screen, only when they hold text (decoration may bleed).
// overgrown: in-flow grid and flex items wider than their container's content box (a column that grew past its track).
// spill: content wider than its own box past the screen edge (an unbreakable path in a source line).
// wide: tables wider than their wrapper, scroller or not, or whose rows the wrapper cuts off below (a table must fit the phone: a sideways-scrolling table hides
//   its last columns, which the reader never knows to scroll to).
// Each entry names the element by a short CSS path. Elements that are meant to scroll or bleed (data-bleed, the
// chapter nav strip and the samples' card rows, which are horizontal scrollers by design) are exempt only through
// their scroller: their children sit inside it.
export function widthMeasure() {
  const W = document.documentElement.clientWidth;
  const vis = e => { const s = getComputedStyle(e), b = e.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && b.width > 0 && b.height > 0 && !e.closest('[hidden], [aria-hidden="true"]'); };
  const name = e => { const p = []; for (let x = e; x && x !== document.body && p.length < 3; x = x.parentElement) { const c = typeof x.className === 'string' && x.className.trim() ? '.' + x.className.trim().split(/\s+/).slice(0, 2).join('.') : ''; p.unshift(x.tagName.toLowerCase() + (x.id ? '#' + x.id : '') + c); } return p.join(' > '); };
  const scroller = e => { for (let a = e.parentElement; a && a !== document.documentElement; a = a.parentElement) { const s = getComputedStyle(a); if (/(auto|scroll)/.test(s.overflowX) || a.hasAttribute('data-bleed')) return a; } return null; };
  const past = [], overgrown = [], wide = [];
  for (const e of document.body.querySelectorAll('*')) {
    if (e.parentElement && e.parentElement.closest('svg')) continue;  // an svg's own parts, nested svgs included, are drawn, not laid out (Chrome boxes a nested svg by its content, clipped or not: a cropped thumbnail)
    if (!vis(e) || getComputedStyle(e).position === 'fixed') continue;
    const b = e.getBoundingClientRect(), sc = scroller(e);
    // drawn past the edge but clipped by an ancestor that ends inside the screen: decoration (no text) is fine there,
    // text is not (it is cut where the reader cannot reach it)
    const clip = (() => { for (let a = e.parentElement; a && a !== document.documentElement; a = a.parentElement) { if (/(hidden|clip)/.test(getComputedStyle(a).overflowX)) { const ab = a.getBoundingClientRect(); if (ab.right <= W + 1 && ab.left >= -1) return a; } } return null; })();
    if (!sc && (b.right > W + 1 || b.left < -1) && !(clip && !e.textContent.trim())) past.push(`${name(e)} (${Math.round(b.left)}-${Math.round(b.right)})${clip ? ' cut' : ''}`);
    const p = e.parentElement, ps = p && getComputedStyle(p);
    // in-flow items only (an absolutely placed label is placed, not laid out), 2 px of tolerance (an icon's antialiasing)
    if (p && /grid|flex/.test(ps.display) && !/(auto|scroll)/.test(ps.overflowX) && !/(absolute|fixed)/.test(getComputedStyle(e).position)) {
      const pb = p.getBoundingClientRect(), inner = pb.width - parseFloat(ps.paddingLeft) - parseFloat(ps.paddingRight) - parseFloat(ps.borderLeftWidth) - parseFloat(ps.borderRightWidth);
      if (b.width > inner + 2) overgrown.push(`${name(e)} (${Math.round(b.width)} in ${Math.round(inner)})`);
    }
    if (e.tagName === 'TABLE') {
      const wr = e.parentElement, wb = wr.getBoundingClientRect();
      if (b.width > wr.clientWidth + 1 || b.right > Math.min(W, wb.right) + 1) wide.push(`${name(e)} (${Math.round(b.width)} in ${wr.clientWidth})`);
      // rows cut off inside a scrolling wrapper (overflow-x: auto also clips the height): the table is there, unread
      else for (const box of [e, wr]) {  // ...or by the table itself, restyled with a clip
        if (/(auto|scroll|hidden|clip)/.test(getComputedStyle(box).overflowY) && box.scrollHeight > box.clientHeight + 1) { wide.push(`${name(e)} (rows hidden: ${box.scrollHeight} px of content in ${box.clientHeight})`); break; }
      }
    }
  }
  // spill: content wider than its own box (a long path or token that cannot break) running past the screen edge; the
  // innermost such element is named (its ancestors spill only because it does)
  const sp = [];
  for (const e of document.body.querySelectorAll('*')) {
    if (e.closest('svg') || !vis(e) || getComputedStyle(e).overflowX !== 'visible' || scroller(e)) continue;
    const b = e.getBoundingClientRect();
    if (e.clientWidth > 0 && e.scrollWidth > e.clientWidth + 1 && b.left + e.scrollWidth > W + 1) sp.push(e);
  }
  const spill = sp.filter(e => !sp.some(x => x !== e && e.contains(x))).map(e => `${name(e)} (${e.clientWidth} wide, content ${e.scrollWidth})`);
  const sw = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);
  const uniq = a => [...new Set(a)];
  return { W, sw, past: uniq(past), overgrown: uniq(overgrown), wide: uniq(wide), spill: uniq(spill) };
}

export const widthOk = r => r.sw <= r.W + 1 && !r.past.length && !r.overgrown.length && !r.wide.length && !(r.spill || []).length;

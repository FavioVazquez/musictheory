// qa-regress.mjs: one assertion per defect of design's QA gate on studio 45d8428 (design/critique/
// 2026-11-25-qa-studio-45d8428.md), at 1440 x 900 and 390 x 844, measured in the live page (boxes, styles, scroll
// positions), so each fix keeps the check that would have caught it. Sound (X6) and blank rolls (E6) have their own
// checks: star-tap-check.mjs and sample-stress.mjs. Bare bars (E4, S7) are a unit test (the engraver).
// usage: node qa-regress.mjs <chrome> <site base url, e.g. http://127.0.0.1:8988/> [kit demo url] [reports dir]
// A site base of '-' runs the kit's checks only (a course chapter page as the kit url).
// QA_SPELL=<file> (tools/source-spellings.py) gives the source score's spelling of each note of an engraving built
// before engravings carried it, for CZ2's spelling check.
// A check with nothing to measure on the page (no strip, no card...) prints N/A with the reason and counts apart: it is
// neither a pass (which would hide a page that lost its parts) nor a fail (which would flag a page that never had them).
// With a reports dir (holding report-<version>-<experiment>/report.json): every page that shows model samples shows
// the final report's lists, in its order (prereg Amendment 2; director 2026-11-25): Experiment, the showcase and the
// phase-one page list (a) of main1909 arm A; the results story, per experiment and arm, list (a) then list (b). Only
// sample ids are compared.
import { chromium } from 'playwright-core';
import fs from 'node:fs';
import { czMeasure, czDeclared, czReady, mergeEngr, cz2Verdicts } from './cz2.mjs';
import { widthMeasure, widthOk } from './width.mjs';
import { headsSweep, headsOk, sweepArgs, NOTE_FLOOR } from './heads.mjs';
import { stripsSweep, stripsArgs, gsOk, ebOk, glOk, GS_MIN } from './strips.mjs';
import { weightPages } from './weight.mjs';
import { storyFrames } from './frame.mjs';
import { inkMeasure, inkArgs, inkOk, INK_MIN, uiMeasure, uiArgs, figTextMeasure, FIG_TEXT_MIN, labelsMeasure, clippedTextMeasure, contrastSweep } from './ink.mjs';
import { captionMeasure, transportTimes, INK as PIECE_INK, CAP_GAP, chapterBarMeasure, forestMeasure, promptInkMeasure, promptRangeMeasure, ruleTextMeasure, textPanelMeasure, thumbGapMeasure, hatchMeasure, captionBarsMeasure, cutoffLabelMeasure } from './piece.mjs';
const [exe, base, kitUrlArg, reportsDir] = process.argv.slice(2);
const kitUrl = kitUrlArg && kitUrlArg !== '-' ? kitUrlArg : null;
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const res = [];
const rec = (id, w, ok, info) => res.push({ id, w, ok: !!ok, info });
// n: how many things the check measured. None: n/a (neither a pass nor a fail, counted on its own), with the reason.
const chk = (id, w, n, ok, info, why) => n ? rec(id, w, ok, info) : res.push({ id, w, ok: null, info: why || 'nothing to measure' });
const VPS = [[1440, { width: 1440, height: 900 }], [390, { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true }]];
async function page(vp, url, wait = 3000, o = {}) {
  const { width, height, ...rest } = vp;
  const ctx = await b.newContext({ viewport: { width, height }, ...rest });
  const p = await ctx.newPage(); p._errs = []; p.on('pageerror', e => p._errs.push(String(e)));
  await p.goto(url, { waitUntil: 'load' });
  // a light page loads its thumbnails as their cards near the screen (page weight, 2026-11-27); the checks measure every
  // panel, so they load them all first, except where the lazy path itself is checked (weight.mjs LZ)
  if (!o.lazy) await p.evaluate(() => window.__studioThumbsAll ? window.__studioThumbsAll() : null).catch(() => {});
  await p.waitForTimeout(wait);
  p._close = () => ctx.close();
  return p;
}
const overlap = (a, b, pad = 0) => !(a.r + pad <= b.l || b.r + pad <= a.l || a.b + pad <= b.t || b.b + pad <= a.t);

// The instrument cards of a row (studio modules' InstrumentExplorer), measured in the page.
// director 2026-11-25 (course ch 3): the cards of a row keep one height (within 24 px) and no card holds a blank stretch
// over 96 px (a long recording credit had left its neighbour 512 px empty; a role paragraph two lines longer than its
// neighbour's is content, about 80 px); long credits are clamped. Design QA (course f560d80, the Timpani card) and
// director 2026-11-25 (ch 8, picture credits): a card's eyebrow is one line and does not repeat the group heading over
// it; the names of a row, and its actions, start at one height from the cards' tops (2 px), whatever the picture credit.
const cardMeasure = async () => {
  // every card picture loaded first (they are lazy), so its drawn top can be measured
  await Promise.all([...document.querySelectorAll('.sm-ie-img img')].map(i => { i.loading = 'eager'; return i.complete ? null : new Promise(r => { i.addEventListener('load', r, { once: true }); i.addEventListener('error', r, { once: true }); setTimeout(r, 4000); }); }));
  const out = { CARDS: [], EB: [], PIC: [], pics: 0, n: document.querySelectorAll('.sm-ie-card').length, rows: 0 };
  // design QA (course 59c5994: the harpsichord picture 10 px below its card's top): each card's picture, as drawn
  // (after object-fit and object-position), starts at the card's top, within 2 px
  for (const c of document.querySelectorAll('.sm-ie-card')) {
    const i = c.querySelector('.sm-ie-img img'); if (!i || !i.naturalWidth || !c.getClientRects().length) continue;
    const cr = c.getBoundingClientRect(), ir = i.getBoundingClientRect(), cs = getComputedStyle(i);
    let top = ir.top;
    if (cs.objectFit === 'contain' || cs.objectFit === 'scale-down') {
      const k = Math.min(ir.width / i.naturalWidth, ir.height / i.naturalHeight, cs.objectFit === 'scale-down' ? 1 : Infinity), free = ir.height - i.naturalHeight * k;
      const py = (cs.objectPosition.split(' ')[1] || '50%'), f = py.endsWith('%') ? parseFloat(py) / 100 : null;
      top += f != null ? free * f : parseFloat(py) || 0;
    }
    out.pics++;
    const off = top - cr.top; if (off > 2) out.PIC.push({ name: (c.querySelector('.sm-ie-name') || {}).textContent, drawn_top: Math.round(off), fit: cs.objectFit, pos: cs.objectPosition });
  }
  const rowsOf = cards => { const rows = new Map(); for (const c of cards) { const k = [...rows.keys()].find(t => Math.abs(t - c.top) < 4) ?? c.top; rows.set(k, [...(rows.get(k) || []), c]); } return [...rows.values()]; };
  for (const g of document.querySelectorAll('.sm-ie-group')) {
    const gh = ((g.querySelector(':scope > .sm-ie-group-h') || {}).textContent || '').trim().toLowerCase();
    const cards = [...g.querySelectorAll('.sm-ie-card')].map(c => {
      const r = c.getBoundingClientRect(), f = c.querySelector('.sm-ie-fam'), n = c.querySelector('.sm-ie-name'), a = c.querySelector('.sm-ie-acts');
      const kids = [...c.querySelectorAll('.sm-ie-body > *')].map(e => e.getBoundingClientRect()).filter(q => q.height).sort((x, y) => x.top - y.top);
      let gap = 0; for (let k = 1; k < kids.length; k++) gap = Math.max(gap, kids[k].top - kids[k - 1].bottom); if (kids.length) gap = Math.max(gap, r.bottom - 24 - kids[kids.length - 1].bottom);
      const parts = f ? f.textContent.split(' · ') : [];
      return { top: r.top, h: r.height, gap, name: n && n.textContent, fam: f && f.textContent, lines: f ? Math.round(f.getBoundingClientRect().height / parseFloat(getComputedStyle(f).lineHeight)) : 0,
        repeats: !!(gh && parts.length > 1 && parts.some(s => s.trim().toLowerCase() === gh)), nameOff: n ? n.getBoundingClientRect().top - r.top : 0, actsOff: a && a.getBoundingClientRect().height ? a.getBoundingClientRect().top - r.top : null };
    });
    for (const c of cards) if (c.lines > 1 || c.repeats) out.EB.push({ name: c.name, fam: c.fam, lines: c.lines, repeats: c.repeats });
    for (const rs of rowsOf(cards)) {
      if (rs.length < 2) continue;
      out.rows++;
      const spread = k => { const v = rs.map(c => c[k]).filter(x => x != null); return v.length > 1 ? Math.max(...v) - Math.min(...v) : 0; };
      const d = spread('h'), gap = Math.max(...rs.map(c => c.gap));
      if (d > 24 || gap > 96) out.CARDS.push({ diff: Math.round(d), gap: Math.round(gap), cards: rs.map(c => c.name) });
      if (spread('nameOff') > 2 || spread('actsOff') > 2) out.EB.push({ row: rs.map(c => c.name), names: Math.round(spread('nameOff')), actions: Math.round(spread('actsOff')) });
    }
  }
  // director 2026-11-25 (design, course ch 12 dark): a clamped credit never shows a full stop (or comma, colon,
  // semicolon) and then the ellipsis, nor "...". The studio's own cut (span.sm-cut-v) must end on a word and one "…";
  // a CSS line-clamp's ellipsis is drawn after the last character that fits, so that character is found and must not
  // be punctuation
  out.CL = []; out.clamped = 0;
  for (const el of document.querySelectorAll('.sm-clamp:not(.open)')) {
    if (!el.getClientRects().length) continue;
    const v = el.querySelector(':scope > .sm-cut-v'), r = el.getBoundingClientRect();
    let shown = null, kind = null;
    if (v) { kind = 'cut'; shown = v.textContent; }
    else if (el.scrollHeight > el.clientHeight + 2) {  // the browser's clamp: the last character drawn inside the box
      kind = 'line-clamp'; const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), nodes = []; let n; while ((n = tw.nextNode())) nodes.push(n);
      let txt = '';
      outer: for (let q = nodes.length - 1; q >= 0; q--) for (let o = nodes[q].data.length - 1; o >= 0; o--) {
        const rg = document.createRange(); rg.setStart(nodes[q], o); rg.setEnd(nodes[q], o + 1); const rs = rg.getClientRects();
        if (rs.length && rs[rs.length - 1].bottom <= r.bottom + 1 && /\S/.test(nodes[q].data[o])) { txt = nodes.slice(0, q).map(x => x.data).join('') + nodes[q].data.slice(0, o + 1); break outer; }
      }
      shown = txt.replace(/\s+$/, '') + '…';
    } else continue;
    out.clamped++;
    const tail = shown.slice(-24);
    if (/[.,;:]\s*…$/.test(shown) || shown.includes('...') || (kind === 'cut' && !shown.endsWith('…'))) out.CL.push({ kind, tail });
  }
  return out;
};
const recCards = (w, cm) => {
  // a page with no cards, or no row of two, has nothing to compare: n/a, not a pass
  chk('Cards of a row: one height (24 px), no blank stretch over 96 px', w, cm.rows, !cm.CARDS.length, cm.CARDS.slice(0, 4), 'no row of two cards');
  chk(`Card pictures start at their card's top, as drawn (${cm.pics} pictures)`, w, cm.pics, !cm.PIC.length, cm.PIC.slice(0, 4), 'no card picture');
  chk(`Clamped credits end on a word and one "…", never ".…" or "..." (${cm.clamped} clamped)`, w, cm.clamped, !cm.CL.length, cm.CL.slice(0, 4), 'no clamped credit');
  chk(`Card eyebrows one line, not the group heading again; names and actions level in a row (2 px; ${cm.n} cards, ${cm.rows} rows)`, w, cm.n, !cm.EB.length, cm.EB.slice(0, 4), 'no instrument card');
};
// ---------------- W-WIDTH (director 2026-11-26: the story was 483 px wide on a 390 phone, through every gate; the
// course's Q-WIDTH): every public studio page, folds opened, nothing wider than the screen or its own container,
// no table wider than its wrapper, no unbreakable text past the edge (tools/width.mjs). A page this tree lacks is n/a.
async function widthPages(w, vp) {
  for (const pg of ['index.html', 'atlas/index.html', 'experiment/index.html', 'showcase/index.html', 'showcase/index.html#/collection',
    'story/index.html', 'model-samples/phase-one/index.html']) {
    let p = null;
    try { p = await page(vp, base + pg, 3500); } catch { p = null; }
    const there = p && await p.evaluate(() => document.body && document.body.innerText.trim().length > 40).catch(() => false);
    if (!there) { chk(`W-WIDTH ${pg}: nothing wider than the screen or its container`, w, 0, true, null, 'no such page in this tree'); if (p) await p._close(); continue; }
    await p.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
    await p.waitForTimeout(300);
    const r = await p.evaluate(widthMeasure);
    chk(`W-WIDTH ${pg}: nothing wider than the screen or its container (page ${r.sw} px)`, w, 1, widthOk(r),
      { page: r.sw, past: r.past.slice(0, 4), overgrown: r.overgrown.slice(0, 4), wide: r.wide.slice(0, 4), spill: r.spill.slice(0, 4) });
    // SM6 (design's gate on 1badd15): figure text at a readable size where the figure is not in a sideways scroller
    const ft = await p.evaluate(figTextMeasure, [FIG_TEXT_MIN]);
    chk(`SM6 ${pg}: figure text >= ${FIG_TEXT_MIN} px as drawn (${ft.n} labels, smallest ${ft.minPx} px)`, w, ft.n, !ft.small.length, { n: ft.small.length, first: ft.small.slice(0, 4) }, 'no figure text');
    // SM13 (the same gate): a figure's labels never overlap
    const lb = await p.evaluate(labelsMeasure);
    chk(`SM13 ${pg}: figure labels clear of each other (${lb.labels} labels in ${lb.groups} figures)`, w, lb.groups, !lb.hits.length, lb.hits.slice(0, 6), 'no labelled figure');
    // SM15 (the same gate): no text cut by an ancestor that hides its overflow
    const ct = await p.evaluate(clippedTextMeasure);
    chk(`SM15 ${pg}: no text cut by its box (${ct.n} text runs)`, w, ct.n, !ct.cut.length, { n: ct.cut.length, first: ct.cut.slice(0, 4) }, 'no text');
    // SM7, SM8 (design's gate on 1badd15): the page's own routes too, every piece view (#/p/<id>) and a compare view,
    // reached in the loaded page by its hash; the bottom player stays on the screen
    if (/^(story|showcase)\/index\.html$/.test(pg)) {
      const ids = await p.evaluate(() => { const s = document.getElementById('studio-index'); return s ? JSON.parse(s.textContent).pieces.map(x => x.id) : []; });
      const routes = [...ids.map(i => `#/p/${encodeURIComponent(i)}`), ...(ids.length > 1 ? [`#/compare/${encodeURIComponent(ids[0])}/${encodeURIComponent(ids[1])}`] : [])];
      const bad = [];
      for (const rt of routes) {
        await p.evaluate(h => { location.hash = h; }, rt); await p.waitForTimeout(1200);
        const m = await p.evaluate(widthMeasure);
        const tb = await p.evaluate(() => { const t = document.querySelector('.transport'); return t ? { bottom: Math.round(t.getBoundingClientRect().bottom), vh: innerHeight } : null; });
        if (!widthOk(m) || (tb && tb.bottom > tb.vh + 1)) bad.push({ route: rt.slice(0, 70), page: m.sw, player_bottom: tb && tb.bottom, past: m.past.slice(0, 2), overgrown: m.overgrown.slice(0, 2) });
      }
      chk(`W-WIDTH ${pg} routes: every piece view and a compare view fit, the player on screen (${routes.length} routes)`, w, routes.length, !bad.length, { n: bad.length, first: bad.slice(0, 4) }, 'no pieces');
    }
    await p._close();
  }
}
// SD1 (design's gate on studio 1badd15: the story's sample cards drew black incipits on the dark card, 1.2:1): every
// score thumbnail of every public studio page, in the light and the dark theme, has its noteheads and staff lines at
// INK_MIN:1 or more against its own ground (tools/ink.mjs), folds opened
// SM1, SM4, SM5 and the unwritable-pitch view (design's gate on studio 1badd15, the results story), at 1440:
// the story carries the charter, the prompt categories and the freeze manifests; on every prompted sample's piece
// view the captions clear the notation; the shortest samples' transport never shows a time past its total; a sample
// with a pitch no notation writes shows its text and its reason, never a score
async function storyPieces(w, vp) {
  const p0 = await page(vp, base + 'story/index.html', 3500).catch(() => null);
  const D = p0 && await p0.evaluate(() => { const s = document.getElementById('studio-index'); return s ? JSON.parse(s.textContent) : null; }).catch(() => null);
  if (!D) { chk('SM1 story: charter, categories, freeze manifests', w, 0, true, null, 'no story in this tree'); if (p0) await p0._close(); return; }
  const sd = D.site.story_data || {}, pr = sd.prereg || {};
  const lack = [['charter', ((sd.intent || {}).question || []).length], ['prompt categories', (pr.categories || []).length], ['calibration_B', pr.calibration_B],
    ['hypotheses', (pr.hypotheses || []).length], ['freeze manifests', ((sd.frozen || {}).pools || []).length]].filter(x => !x[1]).map(x => x[0]);
  const shown = await p0.evaluate(() => ({ manifests: /No freeze manifests were found/.test(document.body.innerText), chips: document.querySelectorAll('.st-chip').length }));
  chk('SM1 story: charter, categories, freeze manifests (data and page)', w, 1, !lack.length && !shown.manifests && shown.chips > 0, { lack, ...shown });
  // SM12: every hypothesis card's plot on a printed, fixed scale per hypothesis; values that round to zero on zero
  await p0.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; })); await p0.waitForTimeout(300);
  const fo = await p0.evaluate(forestMeasure);
  chk(`SM12 hypothesis plots: dots on a printed scale, one scale per hypothesis (${fo.plots} plots, ${fo.dots} dots)`, w, fo.plots, !fo.bad.length && !fo.mixed.length, { bad: fo.bad.slice(0, 5), mixed: fo.mixed, scales: fo.scales });
  await p0._close();
  const pieces = D.pieces || [];
  const prompted = pieces.filter(x => x.meta && x.meta.prompt_bars && !x.meta.prompt_check && x.render && !x.render.error && !x.render.unwritable);  // app.js promptBars
  const cap = { n: 0, captions: 0, hits: [] }, pink = { bars: 0, marks: 0, bad: [] }, prng = { pages: 0, bad: [] };
  for (const x of prompted) {
    const q = await page(vp, base + 'story/index.html#/p/' + encodeURIComponent(x.id), 2500);
    await q.waitForSelector('.score svg', { timeout: 15000 }).catch(() => {});
    const r = await q.evaluate(captionMeasure, [PIECE_INK, CAP_GAP]);
    cap.n++; cap.captions += r.captions; for (const h of r.hits) cap.hits.push({ id: x.id.split('-').pop(), ...h });
    const pi = await q.evaluate(promptInkMeasure); pink.bars += pi.bars; pink.marks += pi.marks; for (const b of pi.bad.slice(0, 2)) pink.bad.push({ id: x.id.split('-').pop(), ...b });
    const pr = await q.evaluate(promptRangeMeasure); prng.pages += pr.pages; prng.bad.push(...pr.bad);
    await q._close();
  }
  chk(`ST13 a prompted piece page numbers its prompt one way: label, banner, printed bars (${prng.pages} pages)`, w, prng.pages, !prng.bad.length, { n: prng.bad.length, first: prng.bad.slice(0, 4) }, 'no prompted piece');
  chk(`ST7 prompt bars drawn quieter alike: every mark the noteheads' ink (${pink.bars} prompt bars, ${pink.marks} marks)`, w, pink.bars, !pink.bad.length, { n: pink.bad.length, first: pink.bad.slice(0, 4) }, 'no prompted piece');
  chk(`SM4 prompt captions clear the notation (${cap.n} prompted pieces, ${cap.captions} captions)`, w, cap.captions, !cap.hits.length, cap.hits.slice(0, 6), 'no prompted piece');
  const short = pieces.filter(x => x.audio && x.audio.length && x.duration && !x.render.unwritable).sort((a, b) => a.duration - b.duration).slice(0, 3);
  const tm = [];
  for (const x of short) {
    const q = await page(vp, base + 'story/index.html#/p/' + encodeURIComponent(x.id), 2500);
    const seen = [];
    await q.evaluate(async () => { const pl = window.studio && window.studio.player; if (!pl) return; await pl.ready; pl.audio.muted = true; await pl.audio.play().catch(() => {}); });
    for (let k = 0; k < 10; k++) { await q.waitForTimeout(400); const t = await q.evaluate(transportTimes); if (t) seen.push(t); }
    tm.push({ id: x.id.split('-').pop(), past: seen.filter(t => t.now > t.total).map(t => t.text).slice(0, 2), last: (seen[seen.length - 1] || {}).text });
    await q._close();
  }
  chk(`SM5 transport time never past its total (${tm.length} shortest samples, played over their end)`, w, tm.length, tm.every(t => !t.past.length), tm, 'no sample with audio');
  const unw = pieces.filter(x => x.render && x.render.unwritable);
  const uv = [];
  for (const x of unw) {
    const q = await page(vp, base + 'story/index.html#/p/' + encodeURIComponent(x.id), 2500);
    uv.push(await q.evaluate(c => ({ id: location.hash.split('-').pop(), score: !!document.querySelector('.score svg'), text: !!document.querySelector('pre.raw-abc'),
      reason: document.body.innerText.includes(c), play: !!document.querySelector('.transport .pbtn'), follow: !!document.querySelector('.transport .follow') }), x.render.unwritable.caption));
    await q._close();
  }
  chk(`Unwritable pitch: text and reason, no score (${uv.length} pieces)`, w, uv.length, uv.every(v => !v.score && v.text && v.reason && !v.follow), uv, 'no piece with an unwritable pitch');
}
// SM11 (design's gate on 1badd15, the story at 390): the chapter bar marks the chapter in view, shows its chip whole,
// and meets the header
async function storyNav(w, vp) {
  const p = await page(vp, base + 'story/index.html', 3500).catch(() => null);
  const r = p && await p.evaluate(chapterBarMeasure).catch(() => null);
  chk(`SM11 story chapter bar follows the reader (${r ? r.chapters : 0} chapters)`, w, r ? r.chapters : 0, r && !r.bad.length, r && r.bad.slice(0, 6), 'no story chapter bar');
  if (p) await p._close();
}
// V-ROW (design's dry-run 3, 2026-11-28, a major at 320 and 390): in the story's verdict card each row's label (Arm A,
// Calib. B) ends left of its value: the label's text box, not its span (the span shrank, its text ran 16 px on)
async function storyVerdictRows(w, vp) {
  const p = await page(vp, base + 'story/index.html', 3500).catch(() => null);
  if (!p) { chk('V-ROW story verdict rows: label clear of its value', w, 0, true, null, 'no story in this tree'); return; }
  const r = await p.evaluate(() => {
    const rows = [...document.querySelectorAll('.st-verdicts .v-row')], bad = [];
    for (const row of rows) {
      const lab = row.querySelector('.mono'), val = lab && lab.nextElementSibling; if (!lab || !val) continue;
      const rg = document.createRange(); rg.selectNodeContents(lab);
      const lr = Math.max(...[...rg.getClientRects()].map(q => q.right)), vl = Math.min(...[...val.getClientRects()].map(q => q.left));
      if (lr > vl - 1) bad.push({ label: lab.textContent, label_right: Math.round(lr), value_left: Math.round(vl) });
    }
    return { rows: rows.length, bad };
  });
  chk(`V-ROW story verdict rows: every label's text ends left of its value (${r.rows} rows)`, w, r.rows, !r.bad.length, r.bad.slice(0, 4), 'no verdict rows');
  await p._close();
}
// ST1 (design's gate on studio 011cbe7): the hypothesis plots' labels, estimates and ticks clear every rule by 4 px
async function storyRules(w, vp) {
  const p = await page(vp, base + 'story/index.html', 3500).catch(() => null);
  if (!p) { chk('ST1 story plots: text clear of every rule', w, 0, true, null, 'no story in this tree'); return; }
  await p.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; })); await p.waitForTimeout(300);
  const r = await p.evaluate(ruleTextMeasure, [4]);
  chk(`ST1 story plots: every text 4 px or more from any rule, bar, dot or tick (${r.plots} plots, ${r.texts} texts, ${r.rules} marks)`, w, r.plots, !r.bad.length, { n: r.bad.length, first: r.bad.slice(0, 5) }, 'no hypothesis plot');
  await p._close();
  // ST3 (the same gate): a sample shown as its text shows whole lines, on every page that shows samples
  for (const pg of ['story/index.html', 'showcase/index.html', 'model-samples/phase-one/index.html']) {
    const q = await page(vp, base + pg, 3500).catch(() => null);
    if (!q) { chk(`ST3 ${pg}: text panels show whole lines`, w, 0, true, null, 'no such page in this tree'); continue; }
    await q.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; })); await q.waitForTimeout(400);
    const t = await q.evaluate(textPanelMeasure);
    chk(`ST3 ${pg}: text panels show whole lines (${t.panels} panels, ${t.lines} lines)`, w, t.panels, !t.cut.length, t.cut.slice(0, 4), 'no sample shown as its text');
    if (pg.startsWith('showcase')) {  // ST12 (gate on 76155a5): the timeline's "the model's turn" whole on the screen
      const cl = await q.evaluate(cutoffLabelMeasure);
      chk(`ST12 ${pg}: "the model's turn" whole inside its panel and the screen`, w, cl.labels, !cl.bad.length, cl.bad, 'no timeline');
    }
    // ST5 (the same gate): a caption's swatch is drawn in its strip; no "Bars 5–5"
    const hm = await q.evaluate(hatchMeasure);
    chk(`ST5 ${pg}: a caption's swatch is drawn in its strip; no "Bars N–N" (${hm.captions} captions, ${hm.swatches} swatches)`, w, hm.captions, !hm.bad.length, hm.bad.slice(0, 4), 'no card caption');
    // director (the same gate): a caption's bar range names the bars drawn (printed numbers), from the prompt's end
    const cb = await q.evaluate(captionBarsMeasure);
    chk(`Bars ${pg}: a caption's "Bars N–M" names the bars drawn, from the prompt's end (${cb.captions} captions)`, w, cb.captions, !cb.bad.length, cb.bad.slice(0, 4), 'no card with a bar range');
    // ST4 (design's ruling 2026-11-26): staff lines 4 px apart or more in every thumbnail; captions name what is drawn
    const g = await q.evaluate(thumbGapMeasure, [4]);
    chk(`ST4 ${pg}: thumbnail staff lines 4 px apart or more, captions naming the staves and bars drawn (${g.thumbs} thumbnails, smallest gap ${g.min} px)`, w, g.thumbs, !g.low.length && !g.wrong.length, { low: g.low.length, wrong: g.wrong.length, first: [...g.low.slice(0, 3), ...g.wrong.slice(0, 3)] }, 'no score thumbnail');
    await q._close();
  }
}
async function inkPages(w, vp) {
  for (const scheme of ['light', 'dark']) for (const pg of ['index.html', 'experiment/index.html', 'showcase/index.html', 'showcase/index.html#/collection',
    'story/index.html', 'model-samples/phase-one/index.html']) {
    let p = null;
    try { p = await page({ ...vp, colorScheme: scheme }, base + pg, 3500); } catch { p = null; }
    const there = p && await p.evaluate(() => document.body && document.body.innerText.trim().length > 40).catch(() => false);
    if (!there) { chk(`SD1 ${pg} ${scheme}: score thumbnails >= ${INK_MIN}:1`, w, 0, true, null, 'no such page in this tree'); if (p) await p._close(); continue; }
    await p.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
    await p.waitForTimeout(300);
    const r = await p.evaluate(inkMeasure, inkArgs());
    chk(`SD1 ${pg} ${scheme}: score thumbnails >= ${INK_MIN}:1 (${r.thumbs} thumbnails, lowest ${r.min}:1)`, w, r.thumbs, inkOk(r), { low: r.low.length, first: r.low.slice(0, 3) }, 'no score thumbnail');
    // SM2, SM3 (the same gate): the sample label and links as text (4.5:1), the play discs as controls (3:1)
    const u = await p.evaluate(uiMeasure, uiArgs());
    chk(`SM2/SM3 ${pg} ${scheme}: labels and links 4.5:1, play discs 3:1 (${u.n} measured)`, w, u.n, !u.low.length, u.low.slice(0, 4), 'no sample label, link or play disc');
    // every coloured text and figure mark (director 2026-11-26)
    const cw = await p.evaluate(contrastSweep, [4.5, 3]);
    const byK = {}; for (const x of cw.low) { const k = `${x.kind}:${x.cls || x.tag}`; byK[k] = (byK[k] || 0) + 1; }
    chk(`Contrast ${pg} ${scheme}: every text 4.5:1 and figure mark 3:1 (${cw.texts} texts, ${cw.marks} marks)`, w, cw.texts + cw.marks, !cw.low.length, { low: cw.low.length, by: byK, first: cw.low.slice(0, 4) });
    await p._close();
  }
}
for (const [w, vp] of VPS) {
  // ---------------- Explore
  if (base !== '-') {
    const p = await page(vp, base + 'atlas/index.html');
    await p.waitForFunction(() => window.__atlasDebug, null, { timeout: 60000 });  // a loaded machine is slower than 3 s
    // B1: the list ends above the dock
    await p.evaluate(() => window.__atlasDebug.setView('list')); await p.waitForTimeout(500);
    const b1 = await p.evaluate(() => { const l = document.querySelector('.listview').getBoundingClientRect(), d = document.querySelector('.survey .dock').getBoundingClientRect(); return { list_bottom: Math.round(l.bottom), dock_top: Math.round(d.top) }; });
    rec('B1 list above the dock', w, b1.list_bottom <= b1.dock_top, b1);
    const sx3 = await p.evaluate(() => { const l = document.querySelector('.listview'), s = getComputedStyle(l); return { mask: s.maskImage || s.webkitMaskImage || 'none', bg: s.backgroundColor }; });
    rec('SX3 the list is opaque (no map through it)', w, (sx3.mask === 'none' || !sx3.mask) && !/rgba\([^)]*,\s*0(\.\d+)?\)|transparent/.test(sx3.bg), sx3);
    await p.evaluate(() => window.__atlasDebug.setView('map'));
    // X2: More filters is opaque
    const x2 = await p.evaluate(() => { document.querySelector('.more-btn').click(); const c = getComputedStyle(document.querySelector('.more')).backgroundColor; return c; });
    rec('X2 More filters opaque', w, !/rgba\([^)]*,\s*0?\.\d+\)|oklch\([^)]*\/\s*0?\.\d+\)|color-mix/.test(x2), x2);
    // B2 / X1: timeline labels never touch each other or a line
    await p.evaluate(() => document.getElementById('timeline').scrollIntoView()); await p.waitForTimeout(600);
    const tl = await p.evaluate(() => { const c = document.querySelector('.stage.tl canvas'); return c && c._qa ? c._qa : null; });
    if (!tl) rec('B2/X1 timeline labels', w, false, 'no label record on the canvas (_qa)');
    else {
      const bad = [];
      tl.labels.forEach((a, i) => tl.labels.forEach((c, j) => { if (j > i && overlap(a, c, 1)) bad.push(`${a.s} / ${c.s}`); }));
      for (const a of tl.labels) if (a.l < -0.5 || a.r > tl.W + 0.5) bad.push(`${a.s} cut by the canvas edge`);
      for (const a of tl.labels) for (const x of tl.lines) if (x > a.l + 1 && x < a.r - 1 && !a.knock) bad.push(`line ${x.toFixed(0)} through ${a.s}`);
      rec('B2/X1 timeline labels clear', w, !bad.length, bad.slice(0, 6));
    }
    // X4: no doubled title
    await p.evaluate(() => window.scrollTo(0, 0));
    const lead = await p.evaluate(() => { const i = window.__atlasDebug.PLAY && [...Array(15000).keys()].find(k => window.__atlasDebug.PLAY(k)); return i; });
    await p.evaluate(i => window.__atlasDebug.openPiece(i, { play: false }), lead); await p.waitForTimeout(1500);
    const x4 = await p.evaluate(() => { const t = document.querySelector('.plate-title'); return t ? getComputedStyle(t).textShadow : 'no title'; });
    rec('X4 title without offset shadow', w, x4 === 'none', x4);
    // X3: on the phone the chosen star is in the band above the sheet
    if (w < 500) {
      const x3 = await p.evaluate(() => { const sh = document.querySelector('.drawer .sheet').getBoundingClientRect(), f = window.__atlasDebug.focusXY && window.__atlasDebug.focusXY(); return { sheet_top: Math.round(sh.top), star: f }; });
      rec('X3 star above the sheet', w, x3.star && x3.star[1] > 56 && x3.star[1] < x3.sheet_top - 8 && x3.star[0] > 0 && x3.star[0] < 390, x3);
    }
    rec('Explore page errors', w, !p._errs.length, p._errs.slice(0, 3));
    await p._close();
    // B3: the deep links land on their sections
    for (const id of ['timeline', 'ingredients', 'about']) {
      const q = await page(vp, base + `atlas/index.html#${id}`, 2500);
      const r = await q.evaluate(id => { const e = document.getElementById(id); return { y: Math.round(scrollY), max: Math.round(document.documentElement.scrollHeight - innerHeight), top: e ? Math.round(e.getBoundingClientRect().top) : null }; }, id);
      // at its top, or as far as the page scrolls when the section is the last thing on it
      rec(`B3 #${id} scrolls on load`, w, r.top != null && r.y > 100 && (Math.abs(r.top) <= 4 || (r.y >= r.max - 2 && r.top > 0 && r.top < vp.height / 2)), r);
      await q._close();
    }
  }
  // ---------------- Experiment
  if (base !== '-') {
    const p = await page(vp, base + 'experiment/index.html#wrote', 4000);
    await p.waitForFunction(() => window.__exDebug, null, { timeout: 60000 });
    // SX8: every sample's number is on the strip (01 to 10)
    const sx8 = await p.evaluate(() => [...new Set([...document.querySelectorAll('canvas.first-cv, canvas.wake-cv, canvas.wake-mini')].flatMap(c => c._labels || []))].sort((a, b) => a - b));
    if (w > 860) rec('SX8 every sample number on the strip', w, sx8.length === 10, sx8);
    // SX7: the licence note clear of what follows it
    const sx7 = await p.evaluate(() => { const n = document.querySelector('.licnote'); if (!n) return null; const r = n.getBoundingClientRect(); const after = [...document.querySelectorAll('#wrote .r, #wrote .r *')].map(e => e.getBoundingClientRect()).filter(q => q.height && q.top >= r.top); return after.length ? Math.round(Math.min(...after.map(q => q.top)) - r.bottom) : 99; });
    if (w < 860) rec('SX7 licence note >= 16 px above the sample card', w, sx7 != null && sx7 >= 16, sx7);
    // E1: each century label under its first bar
    const e1 = await p.evaluate(() => { const hs = document.querySelector('svg.hist').getBoundingClientRect(), rects = [...document.querySelectorAll('svg.hist rect')].map(r => r.getBoundingClientRect());
      return [...document.querySelectorAll('.cents span')].map((s, k) => { const r = s.getBoundingClientRect(), bar = rects[Math.min(k * 10, rects.length - 1)]; return { lab: s.querySelector('b').textContent, lab_l: Math.round(r.left), lab_r: Math.round(r.right), bar_l: Math.round(bar.left), bar_r: Math.round(bar.right), last: k === 4 }; }); });
    const e1bad = e1.filter(x => x.last ? !(x.lab_r >= x.bar_l && x.lab_l <= x.bar_r) : !(x.lab_l <= x.bar_r && x.lab_l >= x.bar_l - 4));
    const e1ov = e1.some((x, i) => i && x.lab_l < e1[i - 1].lab_r + 4);
    rec('E1 century labels under their bars', w, !e1bad.length && !e1ov, e1bad.length ? e1bad : e1ov ? 'labels touch' : 'ok');
    // E2: the source lines on the roll can be read
    const e2 = await p.evaluate(() => { const lum = c => { const m = c.match(/[\d.]+/g).map(Number); const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
      const cv = document.createElement('canvas').getContext('2d'); const rgb = c => { cv.fillStyle = '#000'; cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); const d = cv.getImageData(0, 0, 1, 1).data; return `rgb(${d[0]},${d[1]},${d[2]})`; };
      const s = document.querySelector('.rule .how .src'), bg = getComputedStyle(document.querySelector('.rule')).backgroundColor;
      const a = lum(rgb(getComputedStyle(s).color)), c = lum(rgb(bg)); return +((Math.max(a, c) + 0.05) / (Math.min(a, c) + 0.05)).toFixed(2); });
    rec('E2 rule sources contrast >= 4.5', w, e2 >= 4.5, e2);
    // E3: no system cut by its box, for the default piece, a second piece and the sample
    for (const step of ['default', 'second piece', 'sample 7']) {
      if (step === 'second piece') await p.evaluate(() => { const s = document.querySelector('.sbs select'); s.value = s.options[1].value; s.dispatchEvent(new Event('change')); });
      if (step === 'sample 7') await p.evaluate(() => window.__exDebug.openSample(6));
      await p.waitForTimeout(3500);
      // a system's extent is its staves (text set above a staff may run past the box; a staff may not)
      const e3 = await p.evaluate(() => [...document.querySelectorAll('.notation')].map(n => { const br = n.getBoundingClientRect(); return [...n.querySelectorAll('g.system')].filter(g => getComputedStyle(g).visibility !== 'hidden').map(g => { const st = [...g.querySelectorAll('g.staff')].map(e => e.getBoundingClientRect()).filter(q => q.height); return st.length ? { top: Math.min(...st.map(q => q.top)), bottom: Math.max(...st.map(q => q.bottom)), height: Math.max(...st.map(q => q.bottom)) - Math.min(...st.map(q => q.top)) } : g.getBoundingClientRect(); }).filter(r => r.height && r.bottom > br.top && r.top < br.bottom && (r.top < br.top - 1 || r.bottom > br.bottom + 1) && r.height < br.height).length; }));
      rec(`E3 no cut system (${step})`, w, e3.every(x => x === 0), e3);
      const e3s = await p.evaluate(() => [...document.querySelectorAll('.notation')].map(n => { const br = n.getBoundingClientRect(); return [...n.querySelectorAll('g.staff')].filter(g => getComputedStyle(g).visibility !== 'hidden').map(g => g.getBoundingClientRect()).filter(r => r.height && r.bottom > br.top && r.top < br.bottom && (r.top < br.top - 1 || r.bottom > br.bottom + 1)).length; }));
      rec(`E3 no cut staff (${step})`, w, e3s.every(x => x === 0), e3s);
      // no ink below the last whole staff shown (barline stubs of hidden staves): the box's pixels under its cut are plain
      // found from the page itself: a shown system with a hidden staff; the cut is the foot of its last whole staff shown, plus 6 px
      const cuts = await p.evaluate(() => [...document.querySelectorAll('.notation')].map(n => {
        const r = n.getBoundingClientRect(); let cut = null;
        for (const sys of n.querySelectorAll('g.system')) {
          if (getComputedStyle(sys).visibility === 'hidden') continue;
          const st = [...sys.querySelectorAll('g.staff')].map(g => [g, g.getBoundingClientRect()]).filter(([, q]) => q.height);
          const shown = st.filter(([g, q]) => getComputedStyle(g).visibility !== 'hidden' && q.top >= r.top - 1 && q.bottom <= r.bottom + 1);
          const below = st.filter(([g, q]) => q.top > r.top && (getComputedStyle(g).visibility === 'hidden' || q.bottom > r.bottom + 1));
          if (shown.length && below.length) cut = Math.max(cut ?? 0, Math.max(...shown.map(([, q]) => q.bottom)) - r.top + 6);
        }
        return cut != null ? { x: r.left, y: r.top + scrollY, w: r.width, h: r.height, cut: Math.ceil(cut) } : null; }).filter(Boolean));
      const stubs = [];
      for (const c of cuts) {
        if (c.h - c.cut < 6) continue;
        await p.evaluate(y => window.scrollTo(0, Math.max(0, y - 100)), c.y); await p.waitForTimeout(150);
        const top = await p.evaluate(() => scrollY), png = await p.screenshot({ clip: { x: c.x + 2, y: c.y - top + c.cut + 2, width: c.w - 4, height: c.h - c.cut - 4 } });
        if (process.env.QA_SHOTS) (await import('node:fs')).writeFileSync(`${process.env.QA_SHOTS}/stub-${w}-${step.replace(/\W+/g, '_')}.png`, png);
        stubs.push(await p.evaluate(async b64 => { const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode(); const cv = new OffscreenCanvas(img.width, img.height), g = cv.getContext('2d'); g.drawImage(img, 0, 0); const d = g.getImageData(0, 0, img.width, img.height).data; let k = 0; const L = i => 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2], ref = L(0); for (let i = 0; i < d.length; i += 4) if (Math.abs(L(i) - ref) > 30) k++; return k; }, png.toString('base64')));
      }
      rec(`E3 no barline stubs below the last staff (${step})`, w, stubs.every(k => k === 0), { cuts: cuts.length, ink_px: stubs });
    }
    // QA SX1: every real piece chosen in Side by side shows its engraving (a blank cream box failed: all systems hidden)
    const nOpt = await p.evaluate(() => document.querySelector('.sbs select').options.length);
    const blank = [];
    for (let i = 0; i < nOpt; i++) {
      const name = await p.evaluate(i => { const s = document.querySelector('.sbs select'); s.value = s.options[i].value; s.dispatchEvent(new Event('change')); return s.options[i].textContent.slice(0, 40); }, i);
      await p.waitForTimeout(2500);
      const box = await p.$('.notation:not(.m)'); await box.scrollIntoViewIfNeeded(); await p.waitForTimeout(200);
      const png = await box.screenshot();
      const ink = await p.evaluate(async b64 => { const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode(); const c = new OffscreenCanvas(img.width, img.height), g = c.getContext('2d'); g.drawImage(img, 0, 0); const d = g.getImageData(0, 0, img.width, img.height).data; const L = i => 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]; const ref = L(0); let k = 0; for (let i = 0; i < d.length; i += 4) if (Math.abs(L(i) - ref) > 30) k++; return k / (d.length / 4); }, png.toString('base64'));
      if (!(ink >= 0.002)) blank.push(`${name}: ink ${ink.toFixed(4)}`);
    }
    rec(`SX1 every real piece's engraving has ink (${nOpt} pieces)`, w, !blank.length, blank);
    rec('Experiment page errors', w, !p._errs.length, p._errs.slice(0, 3));
    await p._close();
  }
  // ---------------- Showcase
  if (base !== '-') {
    const p = await page(vp, base + 'showcase/index.html', 4000);
    // S8: nav words on one line
    const s8 = await p.evaluate(() => [...document.querySelectorAll('.nav a')].filter(a => a.getClientRects().length > 1 || a.getBoundingClientRect().height > 44).map(a => a.textContent));
    rec('S8 nav on one line', w, !s8.length, s8);
    // SY2, design's type rule (design faeaae2): Fraunces under 48 CSS px pins "opsz" at most 24 (no automatic or higher cut)
    const sy2 = await p.evaluate(() => [...document.querySelectorAll('h1, h2, h3, h4, b, p, .title, .st-num')].filter(e => e.getBoundingClientRect().height && /Fraunces/.test(getComputedStyle(e).fontFamily.split(',')[0]) && e.textContent.trim()).map(e => { const s = getComputedStyle(e), m = /"opsz"\s+([\d.]+)/.exec(s.fontVariationSettings || ''); return { t: e.textContent.trim().slice(0, 24), px: parseFloat(s.fontSize), opsz: m ? +m[1] : null, auto: s.fontOpticalSizing !== 'none' }; }).map(x => ({ ...x, eff: x.opsz != null ? x.opsz : x.auto ? Math.min(144, Math.max(9, x.px)) : 144 })).filter(x => x.px < 48 && x.eff > 24));  // effective cut: the pinned one, else (automatic sizing) the font size
    rec('SY2 Fraunces under 48 px pins opsz <= 24 (design type rule)', w, !sy2.length, sy2.slice(0, 3));
    // SX5: the staves notes on the sample cards are legible (>= 4.5:1 against what they sit on)
    const sx5 = await p.evaluate(() => { const cv = document.createElement('canvas').getContext('2d'); const rgb = c => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = '#000'; cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data]; };
      const lum = a => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(a[0]) + 0.7152 * f(a[1]) + 0.0722 * f(a[2]); };
      const bgOf = e => { for (let x = e; x; x = x.parentElement) { const c = rgb(getComputedStyle(x).backgroundColor); if (c[3] > 200) return c; } return [255, 255, 255, 255]; };
      return [...document.querySelectorAll('.gen-card .inc-cap')].map(e => { const a = lum(rgb(getComputedStyle(e).color)), b = lum(bgOf(e)); return +((Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)).toFixed(2); }); });
    rec('SX5 staves notes >= 4.5:1', w, sx5.every(x => x >= 4.5), sx5.length ? Math.min(...sx5) : 'none');
    // S6: no theme toggle that seems to do nothing on the Experiment landing
    rec('S6 no theme toggle on the landing', w, !(await p.$('.theme-btn')), '');
    // S3 / S4: the journey's labels
    await p.evaluate(() => document.querySelector('.tl-track').scrollIntoView({ block: 'center' })); await p.waitForTimeout(800);
    const s34 = await p.evaluate(() => {
      const sc = document.querySelector('.tl-scroll').getBoundingClientRect(), line = document.querySelector('.tl-threshold').getBoundingClientRect();
      const ticks = [...document.querySelectorAll('.tl-tick span')].map(s => s.getBoundingClientRect()).filter(r => r.right > sc.left && r.left < sc.right);
      const clipped = ticks.filter(r => r.left < sc.left - 0.5 || r.right > sc.right + 0.5).length;
      const labs = [...document.querySelectorAll('.tl-stop')].map(d => { const L = d.querySelector('.lab'), r = L.getBoundingClientRect(), dr = d.getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top, b: r.bottom - parseFloat(getComputedStyle(L, '::after').height || 0), x: dr.left + dr.width / 2, txt: L.textContent }; });
      const bad = [];
      labs.forEach((a, i) => labs.forEach((c, j) => { if (j <= i) return; if (overlapB(a, c)) bad.push(`${a.txt} / ${c.txt}`); if (c.x > a.l && c.x < a.r && c.t < a.t) bad.push(`leader of ${c.txt} through ${a.txt}`); if (a.x > c.l && a.x < c.r && a.t < c.t) bad.push(`leader of ${a.txt} through ${c.txt}`); }));
      for (const a of labs) if (a.r > line.left - 4 && a.l < line.right) bad.push(`${a.txt} at the 1909 line`);
      function overlapB(a, c) { return !(a.r <= c.l || c.r <= a.l || a.b <= c.t || c.b <= a.t); }
      return { clipped, bad };
    });
    rec('S3 axis labels inside the track', w, s34.clipped === 0, s34.clipped);
    // SX6: no stop label cut at the scroller's edge as it opens, and no two stop pins overlap
    const sx6 = await p.evaluate(() => { const sc = document.querySelector('.tl-scroll').getBoundingClientRect();
      const cut = [...document.querySelectorAll('.tl-stop .lab')].map(l => [l.getBoundingClientRect(), l.textContent]).filter(([r]) => (r.left < sc.left - 0.5 && r.right > sc.left + 0.5) || (r.left < sc.right - 0.5 && r.right > sc.right + 0.5)).map(([, s]) => s);
      const pins = [...document.querySelectorAll('.tl-stop .pin')].map(p => p.getBoundingClientRect()).sort((a, b) => a.left - b.left);
      let olap = 0; for (let k = 1; k < pins.length; k++) if (pins[k].left < pins[k - 1].right + 3) olap++; return { cut, olap }; });  // pins at least 3 px apart (design: 1896 and 1899 touched)
    rec('SX6 journey: no label cut at the edge, pins at least 3 px apart', w, !sx6.cut.length && sx6.olap === 0, sx6);
    // SY3: every leader line ends within 2 px of its dot's centre (across), at the pin's top (down), as the journey opens
    const sy3 = await p.evaluate(() => [...document.querySelectorAll('.tl-stop')].map(d => { const L = d.querySelector('.lead'), P = d.querySelector('.pin'); if (!L) return { t: d.textContent, miss: 'no leader element' };
      const l = L.getBoundingClientRect(), q = P.getBoundingClientRect(); if (!l.height) return null;
      const dx = Math.abs((l.left + l.width / 2) - (q.left + q.width / 2)), dy = l.bottom - q.top; const lab = d.querySelector('.lab'), tx = [...lab.children].map(e => e.getBoundingClientRect()).filter(r => r.width), cx = l.left + l.width / 2;
      const meets = !tx.length || tx.some(r => cx >= r.left - 6 && cx <= r.right + 6);  // the leader meets its label's text (within 6 px across)
      return dx > 2 || dy < -2 || dy > q.height / 2 + 2 || !meets ? { t: lab.textContent, dx: +dx.toFixed(1), dy: +dy.toFixed(1), meets } : null; }).filter(Boolean));
    rec('SY3 journey leaders end on their dots (2 px)', w, !sy3.length, sy3.slice(0, 4));
    // SY1: the model's turn panel and its words are not cut at the scroller's left edge as it opens
    const sy1 = await p.evaluate(() => { const sc = document.querySelector('.tl-scroll').getBoundingClientRect(), u = document.querySelector('.tl-unknown').getBoundingClientRect(), l = document.querySelector('.tl-th-label').getBoundingClientRect();
      const words = document.querySelector('.tl-unknown span').getBoundingClientRect();
      return { panel_left: Math.round(u.left - sc.left), label_left: Math.round(l.left - sc.left), words_right_gap: Math.round(sc.right - words.right) }; });
    rec('SY1 journey: the model\'s turn opens whole on its left, its words inside', w, sy1.panel_left >= 24 && sy1.label_left >= 24 && sy1.words_right_gap >= 0, sy1);
    rec('S4 journey labels clear', w, !s34.bad.length, s34.bad.slice(0, 6));
    // S1: a text card shows its text
    const s1 = await p.evaluate(() => [...document.querySelectorAll('.inc-text, .gen-text')].map(e => ({ text: !!e.querySelector('pre.tx') && e.querySelector('pre.tx').textContent.trim().length > 10, said: e.textContent.slice(0, 40) })));
    rec('S1 text cards show text', w, s1.every(x => x.text), s1.length ? s1.slice(0, 4) : 'no text card on this build');  // list (a) holds only coherent pieces, so there may be none
    // S10: the last card clear of the footer
    const s10 = await p.evaluate(() => { const cards = [...document.querySelectorAll('.grid > *')], f = document.querySelector('footer.foot'); if (!cards.length || !f) return null; return Math.round(f.getBoundingClientRect().top - Math.max(...cards.map(c => c.getBoundingClientRect().bottom))); });
    rec('S10 last card >= 16 px above the footer', w, s10 != null && s10 >= 16, s10);
    rec('Showcase page errors', w, !p._errs.length, p._errs.slice(0, 3));
    await p._close();
    // S11 / S5: #collection lands with its title below the sticky header
    const q = await page(vp, base + 'showcase/index.html#/collection', 4000);
    const s11 = await q.evaluate(() => { const hd = document.querySelector('header.top').getBoundingClientRect(), k = document.querySelector('#collection .kicker').getBoundingClientRect(), t = document.querySelector('#collection .title').getBoundingClientRect(); return { header_bottom: Math.round(hd.bottom), kicker_top: Math.round(k.top), title_top: Math.round(t.top) }; });
    rec('S11 #collection below the header', w, s11.kicker_top >= s11.header_bottom + 8, s11);
    const s5 = await q.evaluate(() => { const c = document.getElementById('collection'), k = c.querySelector('.kicker'); return { rule_to_kicker: Math.round(k.getBoundingClientRect().top - c.getBoundingClientRect().top), band: Math.round(c.getBoundingClientRect().top - document.querySelector('header.top').getBoundingClientRect().bottom) }; });
    rec('S5 no empty band; kicker clear of its rule', w, s5.rule_to_kicker >= 32 && Math.abs(s5.band) <= 2, s5);
    await q._close();
  }
  // ---------------- Kit
  if (kitUrl) {
    const p = await page(vp, kitUrl, 5000);
    // the page's guides drawn first (a heavy course page can take longer than the fixed wait: ch 4 once measured nothing)
    const declared = await p.evaluate(czDeclared);
    let ready = await czReady(p, { declared });
    const kit = await p.evaluate(async () => {
      const out = {};
      // K2: no visible system cut by the score box
      out.K2 = [...document.querySelectorAll('.sm-lg-scorebox')].map(n => { const br = n.getBoundingClientRect(); return [...n.querySelectorAll('g.system')].filter(g => getComputedStyle(g).visibility !== 'hidden').map(g => g.getBoundingClientRect()).filter(r => r.height && r.height < br.height && r.bottom > br.top + 1 && r.top < br.bottom - 1 && (r.top < br.top - 1 || r.bottom > br.bottom + 1)).length; });
      // K3: no form label cut
      out.K3 = [...document.querySelectorAll('.sm-form-l, .sm-form-lab')].filter(e => getComputedStyle(e).visibility !== 'hidden' && getComputedStyle(e).display !== 'none' && e.scrollWidth > e.clientWidth + 1).map(e => e.textContent);
      // K4: a list that scrolls says so
      out.K4 = [...document.querySelectorAll('.sm-lg-list')].filter(L => L.scrollHeight > L.clientHeight + 4).map(L => ({ cue: L.classList.contains('sm-more'), more: !!(L.nextElementSibling && L.nextElementSibling.classList.contains('sm-lg-more') && !L.nextElementSibling.hidden) }));
      // K5: keyboards fit
      out.K5 = [...document.querySelectorAll('.sm-ie-kb')].filter(k => k.getBoundingClientRect().width && k.scrollWidth > k.clientWidth + 1).length;
      // K1: strip labels never overprint (every staff strip, at several moments)
      out.K1 = [];
      for (const t of document.querySelectorAll('.sm-lg-staff, .sm-kit-staff')) {
        const labs = [...t.querySelectorAll('text.slab')].map(x => { const r = x.getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top, b: r.bottom, s: x.textContent }; });
        const sv = t.getBoundingClientRect();
        labs.forEach((a, i) => labs.forEach((c, j) => { if (j > i && !(a.r <= c.l || c.r <= a.l || a.b <= c.t || c.b <= a.t)) out.K1.push(`${a.s} / ${c.s}`); }));
        for (const a of labs) if (a.r > sv.right + 1) out.K1.push(`${a.s} past the strip's edge`);
      }
      // course QA C4 + SX2 (director 2026-11-25): each "Play a note" keyboard is ONE row of whole keys (it starts and ends on
      // a white key, no dashed part-key) that holds the whole stated range (the range strip's lit keys); every key lies
      // within its scroller, and a row wider than its card says it scrolls
      out.C4 = [...document.querySelectorAll('.sm-ie-card')].map(c => {
        const lit = [...c.querySelectorAll('.sm-ie-range span.in')].map(k => +k.dataset.m), rows = c.querySelectorAll('.sm-ie-play');
        if (!lit.length || !rows.length) return null;
        const row = rows[0], sc = row.parentElement, keys = [...row.children], ms = keys.filter(k => !k.classList.contains('pad')).map(k => +k.dataset.m);
        const dashed = keys.filter(k => getComputedStyle(k).borderStyle.includes('dashed')).length;
        const over = sc.scrollWidth > sc.clientWidth + 2, cue = c.querySelector('.sm-ie-kbcue');
        const inScroll = keys.every(k => k.offsetLeft >= -1 && k.offsetLeft + k.offsetWidth <= sc.scrollWidth + 1);
        return { name: (c.querySelector('.sm-ie-name') || {}).textContent, rows: rows.length, ends_white: keys[0].classList.contains('w') && keys[keys.length - 1].classList.contains('w'), dashed,
          range: Math.min(...ms) === Math.min(...lit) && Math.max(...ms) === Math.max(...lit), reachable: inScroll, cue: !over || (cue && !cue.hidden) };
      }).filter(Boolean);
      const vis = e => e.getBoundingClientRect().width > 0;
      out.N = { strips: [...document.querySelectorAll('.sm-lg-staff, .sm-kit-staff')].filter(vis).length, boxes: [...document.querySelectorAll('.sm-lg-scorebox')].filter(vis).length,
        forms: document.querySelectorAll('.sm-form-l, .sm-form-lab').length, lists: document.querySelectorAll('.sm-lg-list').length, kbs: [...document.querySelectorAll('.sm-ie-kb')].filter(vis).length };
      // course QA C14: a strip draws notes or says it has no score
      out.C14 = [...document.querySelectorAll('.sm-lg-staff, .sm-kit-staff')].filter(s => s.getBoundingClientRect().width && !s.querySelector('ellipse.nh') && !s.querySelector('text.snone') && s.querySelector('rect.sec')).length;
      return out;
    });
    const kbOk = x => x.rows === 1 && x.ends_white && x.dashed === 0 && x.range && x.reachable && x.cue;
    chk('C4/SX2 keyboards: one row of whole keys, the whole range reachable', w, kit.C4.length, kit.C4.every(kbOk), kit.C4.filter(x => !kbOk(x)).slice(0, 4), 'no card with a range and a keyboard');
    chk('C14 strips draw notes or say "no score"', w, kit.N.strips, kit.C14 === 0, kit.C14, 'no strip');
    // CZ2 (director 2026-11-25): every drawn notehead sits where its MIDI pitch belongs under the drawn clef. The staff
    // lines carry their diatonic steps (C4 = 0), so a head's y must equal the lines' y at step(pitch); the clef matches the
    // lines (treble E4-F5, bass G2-A3, grand both) and sits on its own line (G clef on G4, F clef on F3). A strip whose
    // heads carry no pitch cannot be checked and fails. Each record tab of a course page is opened in turn.
    // every record tab, and in it every guide note's window (design QA, course 59c5994: the Maple Leaf strip was right at
    // 0:00 and wrong from guide note 3 on): the strip as first drawn, then after each guide note is clicked
    if (process.env.QA_SPELL) await p.evaluate(m => { window.__qaSpell = m; }, JSON.parse(fs.readFileSync(process.env.QA_SPELL, 'utf8')));
    // every guide strip, whatever holds it (tools/cz2.mjs: shadow roots, frames, folds, lazy and late guides); tabs are
    // the course's record tabs or any ARIA tab
    let engr = { declared };
    const measure = async at => { const r = await p.evaluate(czMeasure); engr = mergeEngr(engr, r.engr); cz.push(...r.res.map(x => ({ ...x, at }))); };
    const tabs = await p.$$('.cg-tab, [role="tab"]'), cz = [], oneOn = { n: 0, bad: [] }, nh = [], ss = [];
    for (const tb of tabs.length ? tabs : [null]) {
      if (tb) { if (!(await tb.isVisible())) continue; await tb.scrollIntoViewIfNeeded(); await tb.click(); await p.waitForTimeout(300); ready = await czReady(p, { declared }); }
      await measure('start');
      let k = 0;
      for (const li of await p.$$('button.sm-lg-li')) {
        if (!(await li.isVisible())) continue; k++;
        await li.scrollIntoViewIfNeeded(); await li.click(); await p.waitForTimeout(450);
        await measure(`guide note ${k}`);
        // one current guide note at a time (design QA, course 59c5994 ch 2: a long section's item stayed lit beside a later one)
        const lit2 = await p.evaluate(() => [...document.querySelectorAll('.sm-lg')].filter(g => g.getClientRects().length).map(g => g.querySelectorAll('.sm-lg-list li.on').length));
        oneOn.n++; if (lit2.some(c => c > 1)) oneOn.bad.push({ at: `guide note ${k}`, lit: lit2 });
      }
      // NH (course QA, design's hunt of course 15493d1: ch 4's Nachtmusik strip at 390 px merged its repeated notes):
      // each visible guide moved through its whole recording; heads that could touch stand >= NOTE_FLOOR px apart
      for (const r of await p.evaluate(headsSweep, sweepArgs())) if (!nh.some(x => x.title === r.title)) nh.push(r);
      // CR10 (design's QA of course 3ab79d7, ch 7's Mountain King): a grand staff's two staves stand >= GS_MIN spaces
      // apart, and no bar (nor the lead-in before measure 1) is empty on every staff; each guide through its recording
      for (const r of await p.evaluate(stripsSweep, stripsArgs())) if (!ss.some(x => x.title === r.title)) ss.push(r);
    }
    for (const v of cz2Verdicts(cz, engr)) chk(v.name, w, v.n, v.ok, v.n && !v.ok && !Array.isArray(v.info) ? { ...v.info, ready } : v.info, v.why);
    chk(`NH noteheads >= ${NOTE_FLOOR} px apart on the strips (whole recordings)`, w, nh.length, nh.every(headsOk), nh.map(r => ({ title: r.title, width: r.width, steps: r.steps, heads: r.heads, pairs: r.pairs, close: r.close, worst: r.worst.slice(0, 3) })), 'no strip with notes');
    const gs = ss.filter(r => r.grand);
    chk(`CR10 GS grand-staff strips: staves >= ${GS_MIN} line spaces apart (whole recordings)`, w, gs.length, gs.every(gsOk), gs.filter(r => !gsOk(r)).map(r => ({ title: r.title, ratio: r.minRatio, space: r.space })).slice(0, 6), 'no grand-staff strip');
    chk('CR10 EB strips: no bar empty on every staff, no lead-in drawn as a bar (whole recordings)', w, ss.length, ss.every(ebOk), ss.filter(r => !ebOk(r)).map(r => ({ title: r.title, empty: r.empty, first: r.first })).slice(0, 6), 'no strip with notes');
    chk('CR10 GL strips: no clef under the playhead\'s light (whole recordings)', w, ss.length, ss.every(glOk), ss.filter(r => !glOk(r)).map(r => ({ title: r.title, steps: r.glow, first_at_ms: r.glowAt })).slice(0, 6), 'no strip with notes');
    chk(`Guide list: one current item after each guide note is clicked (${oneOn.n} clicks)`, w, oneOn.n, !oneOn.bad.length, oneOn.bad.slice(0, 4), 'no guide note');
    recCards(w, await p.evaluate(cardMeasure));
    chk('K1 strip labels clear', w, kit.N.strips, !kit.K1.length, kit.K1.slice(0, 6), 'no strip');
    chk('K2 no cut system in the score box', w, kit.N.boxes, kit.K2.every(x => x === 0), kit.K2, 'no score box');
    chk('K3 form labels whole', w, kit.N.forms, !kit.K3.length, kit.K3.slice(0, 6), 'no form label');
    chk('K4 scroll cue on a scrolling list', w, kit.K4.length, kit.K4.every(x => x.cue && x.more), kit.K4, kit.N.lists ? 'no list that scrolls' : 'no list');
    chk('K5 keyboards fit', w, kit.N.kbs, kit.K5 === 0, kit.K5, 'no keyboard');
    // course QA C30 (the course's Q-NOW): a click on the 3rd and the last listening note moves the current-moment card
    // to that note, and normal playback carries the card over a moment boundary
    const guides = await p.$$('.sm-lg');
    const qnow = [];
    // which case this run tests: a server that answers byte ranges (206) or one that does not (200)
    const asrc = await p.evaluate(() => { const a = document.querySelector('.sm-lg audio'); return a ? (a.currentSrc || a.src || (a.querySelector('source') || {}).src) : null; });
    let range = 'unknown';
    if (asrc) { try { const r = await fetch(asrc, { headers: { Range: 'bytes=0-1' } }); range = r.status === 206 ? 'Range on (206)' : `Range off (${r.status})`; } catch (e) { range = 'unreachable'; } }
    for (const g of guides.slice(0, 3)) {
      const lis = await g.$$('.sm-lg-li'); if (lis.length < 3) continue;
      for (const k of [2, lis.length - 1]) {
        await lis[k].scrollIntoViewIfNeeded(); await lis[k].click(); await p.waitForTimeout(900);
        const r = await g.evaluate((root, k) => { const li = root.querySelectorAll('.sm-lg-li')[k], lab = (li.querySelector('b') || li).textContent.trim(); const now = (root.querySelector('.sm-lg-now') || {}).textContent || ''; return { lab, ok: now.includes(lab), now: now.slice(0, 50) }; }, k);
        qnow.push({ how: `click note ${k + 1}`, ...r });
      }
      const play = await g.evaluate(async root => {  // just before the 3rd note's moment, play over its boundary
        const li = root.querySelectorAll('.sm-lg-li')[2], ts = (li.textContent.match(/^\s*(\d+):(\d\d)/) || []), lab = (li.querySelector('b') || li).textContent.trim();
        const au = root.querySelector('audio'); if (!au || !ts.length) return null;
        const t2 = (+ts[1] * 60 + +ts[2]);
        root.querySelectorAll('.sm-lg-li')[1].click(); await new Promise(r => setTimeout(r, 900));
        au.currentTime = Math.max(0, t2 - 0.7); await new Promise(r => setTimeout(r, 200));
        await au.play().catch(() => {}); await new Promise(r => setTimeout(r, 1800)); au.pause();
        const after = (root.querySelector('.sm-lg-now') || {}).textContent || '';
        return { lab, ok: after.includes(lab), now: after.slice(0, 50) };
      });
      if (play) qnow.push({ how: 'play over a boundary', ...play });
    }
    chk(`C30 the current-moment card follows clicks and playback, server ${range}`, w, qnow.length, qnow.every(x => x.ok), qnow.filter(x => !x.ok).slice(0, 4), 'no guide with three notes');  // design 2026-11-25: n/a on a page with no guide (ch 13), not a FAIL
    // course QA C30b (chapter 7's Vltava, 2026-11-26): without byte ranges a long recording cannot jump until its whole
    // file has loaded (13.5 s for 9 MB); a reader who clicks a late note and presses play at once hears the start, and
    // the guide's clock and card follow what is heard, never the click: the clock within 1.5 s of the audio, 2.5 s into
    // playback. Every guide on the page, its tabs opened in turn (the C30 run above sees only the open one).
    const c30b = [];
    const nTabs = (await p.$$('.cg-tab')).length;
    for (let ti = 0; ti < Math.max(1, nTabs); ti++) {
      if (nTabs) { const t = (await p.$$('.cg-tab'))[ti]; await t.scrollIntoViewIfNeeded(); await t.click(); await p.waitForTimeout(1200); }
      for (const g of await p.$$('.sm-lg')) {
        if (!(await g.evaluate(r => r.getClientRects().length > 0))) continue;
        const lis = await g.$$('.sm-lg-li'); if (lis.length < 3) continue;
        await lis[lis.length - 1].scrollIntoViewIfNeeded(); await lis[lis.length - 1].click(); await p.waitForTimeout(150);
        c30b.push(await g.evaluate(async root => {
          const au = root.querySelector('audio'), ring = root.querySelector('.sm-lg-ring'), sec = s => { const m = /(\d+):(\d\d)/.exec(s || ''); return m ? +m[1] * 60 + +m[2] : null; };
          ring.click(); await new Promise(r => setTimeout(r, 2500));
          const clock = sec((root.querySelector('.sm-lg-time') || {}).textContent), t = au.currentTime, seekable = au.seekable.length ? +au.seekable.end(0).toFixed(0) : 0;
          if (!au.paused) ring.click();
          return { guide: ((root.querySelector('.sm-lg-title') || {}).textContent || '').slice(0, 30), clock, audio: +t.toFixed(1), seekable, ok: clock != null && Math.abs(clock - t) <= 1.5 };
        }));
      }
    }
    chk(`C30b a jump the recording cannot serve yet: the clock follows the sound (${c30b.length} guides, server ${range})`, w, c30b.length, c30b.every(x => x.ok), c30b.filter(x => !x.ok).slice(0, 4), 'no guide with three notes');
    // CZ4: every part of a guide's engraving keeps the score ink, in both themes and in every state a reader sees it:
    // as loaded, with notes lit by a seek (a guide note clicked), and with notes lit during playback (director
    // 2026-11-25: the at-rest check missed the sounding notes' stems, which 8128b56 made 22 screen px wide). In each:
    // stems and beams at least 3:1 on the score paper (sampled: a stem's median down its centre column, a beam's centre),
    // lit stems sampled apart; and every stem in view drawn 1.2 to 3 screen px wide (its stroke width, times the
    // drawing's scale unless the stroke does not scale), lit and unlit stems counted apart.
    for (const scheme of ['light', 'dark']) {
      const { width, height, ...rest } = vp; const dctx = await b.newContext({ viewport: { width, height }, ...rest, colorScheme: scheme });
      const dp = await dctx.newPage(); await dp.goto(kitUrl, { waitUntil: 'load' }); await dp.waitForTimeout(3500);
      if (!(await dp.$('.sm-lg-scorebox'))) for (const tb of await dp.$$('.cg-tab')) {  // the first record tab with an engraving
        await tb.scrollIntoViewIfNeeded(); await tb.click(); await dp.waitForTimeout(900);
        if (await dp.$('.sm-lg-scorebox')) break;
      }
      const sbox = await dp.$('.sm-lg-scorebox');  // a guide attaches its engraving once its box is near the view
      if (sbox) { await sbox.scrollIntoViewIfNeeded(); await dp.waitForFunction(() => !!document.querySelector('.sm-lg-scorebox svg g.note'), null, { timeout: 8000 }).catch(() => {}); }
      const box = await dp.$('.sm-lg-scorebox svg');
      if (!box) { for (const st of ['as loaded', 'lit by a seek', 'lit in playback']) chk(`CZ4 ${scheme}, ${st}: score ink`, w, 0, true, null, 'no engraving on this page'); await dctx.close(); continue; }
      const measure = async state => {
        await box.scrollIntoViewIfNeeded(); await dp.waitForTimeout(300);
        // the rects and the screenshot from one still score (design's kit point on 3a05248: in playback the follow moved
        // ch 10's score 28.8 px between the two, and the samples read paper): where the score moved between the read and
        // the shot, both are taken again, up to 8 times
        const still = () => dp.evaluate(() => { const bx = document.querySelector('.sm-lg-scorebox'), q = bx.querySelector('svg').getBoundingClientRect(); return [scrollX, scrollY, bx.scrollLeft, bx.scrollTop, q.x.toFixed(1), q.y.toFixed(1)].join(); });
        let info, shot, tries = 0, settled = false;
        for (; tries < 8 && !settled; tries++) {
        const s0 = await still();
        info = await dp.evaluate(() => {
          const bx = document.querySelector('.sm-lg-scorebox'), r = bx.getBoundingClientRect(), svg = bx.querySelector('svg');
          const inBox = q => q.height && q.top >= r.top && q.bottom <= r.bottom && q.left >= r.left - 1 && q.right <= r.right + 1;  // a stem's box has no width
          const shown = e => getComputedStyle(e).visibility !== 'hidden';  // not a system the box has hidden
          const stems = [...bx.querySelectorAll('g.stem path')].filter(shown).map(e => [e, e.getBoundingClientRect()]).filter(([, q]) => inBox(q));
          const lit = e => !!e.closest('g.note.on, g.chord.on');
          const widthOf = e => { const cs = getComputedStyle(e), sw = parseFloat(cs.strokeWidth), m = e.getScreenCTM(); return cs.vectorEffect === 'non-scaling-stroke' ? sw : sw * Math.hypot(m.a, m.b); };
          // the weight a stem should have: the engraving's own (its stroke-width in score units, at the drawn scale), a lit
          // stem heavier by 22 to 18, never under one device pixel (design QA, course 59c5994: a flat 1.6 px was about
          // 3.5 times the engraving's weight on a phone)
          const dev = 1 / (window.devicePixelRatio || 1), wantOf = e => { const m = e.getScreenCTM(), u = parseFloat(e.getAttribute('stroke-width')) || 18; return Math.max(u * Math.hypot(m.a, m.b) * (lit(e) ? 22 / 18 : 1), dev); };
          const W = stems.map(([e]) => [lit(e), +widthOf(e).toFixed(2), +wantOf(e).toFixed(2)]);
          const pick = (list, n) => list.filter(([, q]) => q.height >= 12).slice(0, n).map(([e, q]) => ['stem', q.x, q.y, q.width, q.height, lit(e)]);
          return { lit: bx.querySelectorAll('g.note.on').length, widths: W,
            rects: [...pick(stems.filter(([e]) => lit(e)), 10), ...pick(stems.filter(([e]) => !lit(e)), 12),
              ...[...bx.querySelectorAll('g.beam polygon')].filter(shown).map(e => e.getBoundingClientRect()).filter(inBox).slice(0, 8).map(q => ['beam', q.x, q.y, q.width, q.height, false])] };
        });
        shot = await dp.screenshot();
        settled = (await still()) === s0; if (!settled) await dp.waitForTimeout(150);
        }
        const { paper, out: con } = await dp.evaluate(async ([b64, rects]) => {
          const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode(); const k = img.width / innerWidth;
          const c = new OffscreenCanvas(img.width, img.height), g = c.getContext('2d'); g.drawImage(img, 0, 0);
          const lum = (r, gg, bb) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(gg) + 0.0722 * f(bb); };
          // the score paper: the commonest colour of the engraving's own visible area (the box, its svg and the screen
          // together), on a 3 device px grid (design, 2026-11-28: one point 3 px inside the box's corner could land on the
          // page's ground, [9,12,18] in dark, beside the paper, and a stem at about 11:1 read 1.19:1)
          const sb = document.querySelector('.sm-lg-scorebox'), bx = sb.getBoundingClientRect(), sv = sb.querySelector('svg').getBoundingClientRect();
          const ax = Math.max(bx.left, sv.left, 0), ay = Math.max(bx.top, sv.top, 0), az = Math.min(bx.right, sv.right, innerWidth), aw = Math.min(bx.bottom, sv.bottom, innerHeight);
          const area = [Math.floor(ax * k), Math.floor(ay * k), Math.max(1, Math.floor((az - ax) * k)), Math.max(1, Math.floor((aw - ay) * k))];
          const ad = g.getImageData(...area).data, tally = new Map(); let nPix = 0;
          for (let yy = 0; yy < area[3]; yy += 3) for (let xx = 0; xx < area[2]; xx += 3) { const i = (yy * area[2] + xx) * 4, key = (ad[i] << 16) | (ad[i + 1] << 8) | ad[i + 2]; tally.set(key, (tally.get(key) || 0) + 1); nPix++; }
          let best = 0, bestN = 0; for (const [key, n] of tally) if (n > bestN) { best = key; bestN = n; }
          const pd = [best >> 16 & 255, best >> 8 & 255, best & 255], Lp = lum(pd[0], pd[1], pd[2]);
          const paperArea = [+(ax).toFixed(1), +(ay).toFixed(1), +(az - ax).toFixed(1), +(aw - ay).toFixed(1)];
          // the darkest pixel of a small window: [luminance, rgb, device x, device y]
          const darkest = (cx, cy, rx, ry) => { const d = g.getImageData(cx - rx, cy - ry, 2 * rx + 1, 2 * ry + 1).data; let m = [1, [255, 255, 255], cx, cy]; for (let i = 0; i < d.length; i += 4) { const l = lum(d[i], d[i + 1], d[i + 2]); if (l < m[0]) { const j = i / 4; m = [l, [d[i], d[i + 1], d[i + 2]], cx - rx + j % (2 * rx + 1), cy - ry + Math.floor(j / (2 * rx + 1))]; } } return m; };
          const css = v => +(v / k).toFixed(1), r1 = v => +v.toFixed(1);
          const out = [];
          for (const [kind, x, y, w, h, lit] of rects) {
            let L;
            if (kind === 'stem') { const cx = Math.round((x + w / 2) * k), y0 = Math.round(y * k) + 3, y1 = Math.round((y + h) * k) - 3, v = []; for (let yy = y0; yy <= y1; yy++) v.push(darkest(cx, yy, 1, 0)); v.sort((a, b2) => a[0] - b2[0]); L = v.length ? v[Math.floor(v.length / 2)] : [1, [255, 255, 255], cx, y0]; }
            else L = darkest(Math.round((x + w / 2) * k), Math.round((y + h / 2) * k), 1, 1);
            const ratio = +((Math.max(Lp, L[0]) + 0.05) / (Math.min(Lp, L[0]) + 0.05)).toFixed(2), o = [kind + (lit ? ' lit' : ''), ratio];
            // a failing sample says where it read (design's ask, ch 10 dark in playback at 1.18:1): the element's rect and
            // the pixel taken as its ink (CSS px, rgb), the paper pixel it was set against, and a crop of the shot around it
            if (ratio < 3) {
              const cx0 = Math.max(0, Math.floor((x - 12) * k)), cy0 = Math.max(0, Math.floor((y - 12) * k)), cw = Math.min(img.width - cx0, Math.ceil((w + 24) * k)), ch = Math.min(img.height - cy0, Math.ceil((h + 24) * k));
              let crop = null;
              if (cw > 0 && ch > 0) { const cc = new OffscreenCanvas(cw, ch); cc.getContext('2d').drawImage(c, cx0, cy0, cw, ch, 0, 0, cw, ch); const bl = await cc.convertToBlob({ type: 'image/png' }), u = new Uint8Array(await bl.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode(...u.subarray(i, i + 0x8000)); crop = btoa(s); }
              o.push({ rect: [r1(x), r1(y), r1(w), r1(h)], ink: L[1], ink_at: [css(L[2]), css(L[3])], paper: pd, crop_at: [css(cx0), css(cy0)], crop });
            }
            out.push(o);
          }
          return { paper: { rgb: pd, share: +(bestN / Math.max(1, nPix)).toFixed(2), area: paperArea }, out };
        }, [shot.toString('base64'), info.rects]);
        const wl = info.widths.filter(x => x[0]).map(x => x[1]), wu = info.widths.filter(x => !x[0]).map(x => x[1]);
        const span = v => v.length ? [Math.min(...v), Math.max(...v)] : null, cMin = kind => { const v = con.filter(x => x[0] === kind).map(x => x[1]); return v.length ? Math.min(...v) : null; };
        const summary = { lit_notes: info.lit, stems: wu.length, lit_stems: wl.length, width: span(wu), lit_width: span(wl), contrast: { stem: cMin('stem'), lit_stem: cMin('stem lit'), beam: cMin('beam') }, samples: tries, paper, ...(settled ? {} : { moved: 'the score moved during every read and shot' }) };
        const fails = con.filter(x => x[2]);
        if (fails.length) {
          if (process.env.QA_SHOTS) { const fs = await import('node:fs'); fails.forEach((x, i) => { if (x[2].crop) { x[2].crop_file = `${process.env.QA_SHOTS}/cz4-${w}-${scheme}-${state.replace(/\W+/g, '_')}-${i}.png`; fs.writeFileSync(x[2].crop_file, Buffer.from(x[2].crop, 'base64')); } }); }
          summary.fail = fails.slice(0, 4).map(([kind, ratio, d]) => { const { crop, ...rest } = d; return { kind, ratio, ...rest }; });
        }
        chk(`CZ4 ${scheme}, ${state}: stems and beams 3:1 on the score paper (${con.length} sampled, ${con.filter(x => x[0] === 'stem lit').length} lit)`, w, con.length, settled && con.every(x => x[1] >= 3), summary, 'no stem or beam in view');
        const offW = info.widths.filter(([, got, want]) => Math.abs(got - want) > Math.max(0.1, want * 0.15));
        summary.want = span(info.widths.filter(x => !x[0]).map(x => x[2])); summary.lit_want = span(info.widths.filter(x => x[0]).map(x => x[2]));
        chk(`CZ4 ${scheme}, ${state}: every stem at the engraving's weight for its scale, at least 1 device px (${wu.length} stems, ${wl.length} lit)`, w, info.widths.length, !offW.length, { ...summary, off: offW.slice(0, 4) }, 'no stem in view');
        if (state !== 'as loaded' && !wl.length) chk(`CZ4 ${scheme}, ${state}: a lit stem measured`, w, 0, true, null, 'no lit note with a stem in view');
      };
      await measure('as loaded');
      const own = sel => dp.evaluateHandle(s => { const g = document.querySelector('.sm-lg-scorebox').closest('.sm-lg'), l = g ? g.querySelectorAll(s) : []; return l[1] || l[0] || null; }, sel).then(hd => hd.asElement());
      const li = await own('button.sm-lg-li');
      if (li) { await li.scrollIntoViewIfNeeded(); await li.click(); await dp.waitForTimeout(700); await measure('lit by a seek'); }
      else chk(`CZ4 ${scheme}, lit by a seek: score ink`, w, 0, true, null, 'no guide note to click');
      const ring = await dp.evaluateHandle(() => { const g = document.querySelector('.sm-lg-scorebox').closest('.sm-lg'); return g && g.querySelector('button.sm-lg-ring'); }).then(hd => hd.asElement());
      if (ring) {
        await ring.click(); await dp.waitForTimeout(1800);
        const playing = await dp.evaluate(() => !!document.querySelector('.sm-lg.playing') && document.querySelectorAll('.sm-lg-scorebox g.note.on').length > 0);
        if (playing) await measure('lit in playback'); else chk(`CZ4 ${scheme}, lit in playback: score ink`, w, 0, true, null, 'playback did not start here (no audio)');
        if (await dp.evaluate(() => !!document.querySelector('.sm-lg.playing'))) await ring.click();
      } else chk(`CZ4 ${scheme}, lit in playback: score ink`, w, 0, true, null, 'no play button');
      await dctx.close();
    }
    rec('Kit page errors', w, !p._errs.length, p._errs.slice(0, 3));
    await p._close();
  }
  // ---------------- H-LINKS (director 2026-11-26: the home's Experiment C card pointed at a page that does not exist):
  // every home card that is a link opens a page of this tree, and the element its #anchor names, in the live page
  if (base !== '-' && w === 1440) {
    const hp = await page(vp, base + 'index.html', 1500);
    const hrefs = await hp.evaluate(() => [...document.querySelectorAll('a.card')].map(a => a.getAttribute('href')));
    await hp._close();
    const bad = [];
    for (const href of hrefs) {
      const q = await page(vp, base + href, 2500);
      const ok = await q.evaluate(h => { const id = h.includes('#') ? decodeURIComponent(h.split('#')[1]) : null; const real = document.body && document.body.innerText.trim().length > 40 && !/^\s*(404|Error response)/i.test(document.title + document.body.innerText.slice(0, 40)); return real && (!id || id.startsWith('/') || !!document.getElementById(id)); }, href).catch(() => false);
      if (!ok) bad.push(href);
      await q._close();
    }
    chk(`H-LINKS: every home card opens a built page and its #anchor (${hrefs.length} cards)`, w, hrefs.length, !bad.length, bad, 'no card links');
  }
  if (base !== '-') await widthPages(w, vp);
  if (base !== '-') await inkPages(w, vp);
  if (base !== '-' && w === 1440) await storyPieces(w, vp);
  if (base !== '-' && w === 390) await storyNav(w, vp);
  if (base !== '-' && w === 390) await storyFrames(w, vp, page, base, chk);  // ST6 (design's ruling, 6430372)
  if (base !== '-') await storyRules(w, vp);
  if (base !== '-') await storyVerdictRows(w, vp);
  if (base !== '-') await weightPages(b, base, w, vp, chk, page);  // the page-weight budget (director 2026-11-27)
}
if (base !== '-') await widthPages(320, { width: 320, height: 640, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
if (base !== '-') await storyNav(320, { width: 320, height: 640, deviceScaleFactor: 2, isMobile: true, hasTouch: true });  // director 2026-11-26: 320-wide phones are real
if (base !== '-') await storyFrames(320, { width: 320, height: 640, deviceScaleFactor: 2, isMobile: true, hasTouch: true }, page, base, chk);
if (base !== '-') await storyRules(320, { width: 320, height: 640, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
if (base !== '-') for (const w2 of [320, 360]) await storyVerdictRows(w2, { width: w2, height: 640, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
if (kitUrl) {  // Q-WIDTH320 (course, from design's 2026-11-28 gate; director: a release gate): at 320, on every record tab, nothing in
  // a module runs past its container (ch 10's band explorer chord row ended at 339 px; a bare URL in a credit at 348).
  // A module is an sm- element with no sm- ancestor; what sits in a sideways scroller or a clipping box is not counted.
  const p = await page({ width: 320, height: 640, deviceScaleFactor: 2, isMobile: true, hasTouch: true }, kitUrl, 5000);
  const over = () => p.evaluate(() => {
    const roots = [...document.querySelectorAll('[class*="sm-"]')].filter(e => ![...e.classList].some(c => c.startsWith('sm-')) ? false : !(e.parentElement && e.parentElement.closest('[class*="sm-"]')) && e.getClientRects().length);
    const clipped = (e, root) => { for (let a = e.parentElement; a && a !== root.parentElement; a = a.parentElement) { const ox = getComputedStyle(a).overflowX; if (ox !== 'visible') return true; } return false; };
    const bad = [];
    for (const r of roots) {
      const cr = r.parentElement.getBoundingClientRect(), edge = Math.min(cr.right, innerWidth);
      for (const e of [r, ...r.querySelectorAll('*')]) {
        const q = e.getBoundingClientRect();
        if (!q.width || q.right <= edge + 1 || clipped(e, r) || getComputedStyle(e).position === 'fixed') continue;
        bad.push({ module: [...r.classList].find(c => c.startsWith('sm-')), el: String(e.className || e.tagName).slice(0, 30), right: Math.round(q.right), container: Math.round(edge) });
        break;
      }
    }
    return { modules: roots.length, bad };
  });
  const runs = [['as loaded', await over()]];
  for (const tb of await p.$$('.cg-tab')) { await tb.scrollIntoViewIfNeeded(); await tb.click(); await p.waitForTimeout(700); runs.push([`tab ${runs.length}`, await over()]); }
  const n = Math.max(...runs.map(([, r]) => r.modules)), bad = runs.filter(([, r]) => r.bad.length).map(([k, r]) => ({ at: k, first: r.bad.slice(0, 3) }));
  chk(`Q-WIDTH320 modules at 320: nothing in a module past its container, every record tab (${runs.length} states, ${n} modules)`, 320, n, !bad.length, bad.slice(0, 3), 'no module on this page');
  await p._close();
}
if (kitUrl) {  // the cards at a third width, where a row holds two or three (director 2026-11-25: names level at 1024)
  const p = await page({ width: 1024, height: 900 }, kitUrl, 5000);
  recCards(1024, await p.evaluate(cardMeasure));
  await p._close();
}
await b.close();
if (reportsDir && base !== '-') {
  const json = async (u, re) => { const h = await (await fetch(base + u)).text(); const m = h.match(re); return m ? JSON.parse(m[1]) : null; };
  const idx = u => json(u, /id="studio-index">([\s\S]*?)<\/script>/);
  const rep = exp => { const d = fs.readdirSync(reportsDir).find(n => n.startsWith('report-') && n.endsWith(`-${exp}`)); return d ? JSON.parse(fs.readFileSync(`${reportsDir}/${d}/report.json`, 'utf8').replace(/\b(-?Infinity|NaN)\b/g, 'null')) : null; };  // the report is Python's JSON (NaN)
  const ids = l => (l || []).map(x => x.sample_id);
  const tail = s => String(s).split('~').pop().replace(/^showcase\//, '');
  const main = rep('main1909'), listA = ids(main && main.examples.arms.A.first_by_id);
  const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
  const ex = await json('experiment/index.html', /<script[^>]*id="ex-data"[^>]*>([\s\S]*?)<\/script>/);
  const exIds = ex ? ex.samples.map(s => tail(s.id)) : [];
  rec('Experiment shows the report\'s list (a), in order', 'any', listA.length === 10 && same(exIds, listA), { page: exIds.map(s => s.slice(-7)), report: listA.map(s => s.slice(-7)) });
  const sc = await idx('showcase/index.html'), scIds = ((sc && sc.site.story && sc.site.story.generated) || []).map(tail);
  rec('Showcase shows the report\'s list (a), in order', 'any', same(scIds, listA), { page: scIds.map(s => s.slice(-7)) });
  const po = await idx('model-samples/phase-one/index.html'), poIds = po ? po.pieces.map(p => tail(p.id)) : null;
  if (poIds) rec('Phase-one page shows the report\'s list (a), in order', 'any', same(poIds, listA), { page: poIds.map(s => s.slice(-7)) });
  const st = await idx('story/index.html');
  for (const e of (st && st.site.story_data && st.site.story_data.experiments) || []) {
    const r = rep(e.key); if (!r || !e.rooms) continue;
    for (const [arm, room] of Object.entries(e.rooms)) {
      const want = [['first_by_id', 'unselected'], ['top_cooccurrence', 'hindsight']].map(([k, lab]) => ({ key: k, label: lab, ids: ids(r.examples.arms[arm] && r.examples.arms[arm][k]) })).filter(x => x.ids.length);
      const got = room.lists.map(L => ({ key: L.key, label: L.label, ids: L.items.map(i => i.sample_id) }));
      const ok = got.length === want.length && got.every((g, i) => g.key === want[i].key && g.label === want[i].label && same(g.ids, want[i].ids));
      rec(`Story ${e.key} arm ${arm}: list (a) then (b), as the report`, 'any', ok, ok ? '' : { got: got.map(g => g.key), want: want.map(g => g.key) });
    }
  }
}
const fails = res.filter(r => r.ok === false), nas = res.filter(r => r.ok === null), measured = res.length - nas.length;
for (const r of res) console.log(r.ok === null ? `N/A  ${r.w} ${r.id}  (${r.info})` : `${r.ok ? 'PASS' : 'FAIL'} ${r.w} ${r.id}${r.ok ? '' : '  ' + JSON.stringify(r.info)}`);
console.log(`${measured - fails.length} of ${measured} pass; ${nas.length} n/a (nothing to measure on this page)`);
process.exit(fails.length ? 1 : 0);

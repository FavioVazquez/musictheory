// piece.mjs: the piece view's checks from design's gate on studio 1badd15 (the results story).
// SM4: the prompt captions ("Prompt · bars 1-4", "The model continues →") clear of the notation: no caption's box meets
// a notehead, stem, ledger line, beam, accidental, articulation, slur, tie or rest of its system (screen boxes, CAP_GAP).
// SM5: the transport never shows a time past its total ("0:03 / 0:02" on short samples, whose audio runs past the
// score's last note): played over its end, the shown time stays at or under the shown total.
export const CAP_GAP = 1;
export const INK = 'g.note, g.stem, g.ledgerLines, g.beam, g.accid, g.artic, g.slur, g.tie, g.rest';

export function captionMeasure([ink, gap]) {
  const out = { captions: 0, hits: [] };
  for (const t of document.querySelectorAll('.score svg text.pm-label')) {
    const a = t.getBoundingClientRect(); if (!a.width) continue;
    out.captions++;
    const sys = t.closest('g.system');
    for (const e of sys ? sys.querySelectorAll(ink) : []) {
      const b = e.getBoundingClientRect(); if (!b.width && !b.height) continue;
      if (a.left < b.right + gap && b.left < a.right + gap && a.top < b.bottom + gap && b.top < a.bottom + gap) {
        out.hits.push({ caption: t.textContent, what: e.getAttribute('class'), dy: Math.round(b.top - a.bottom) }); break;
      }
    }
  }
  return out;
}

// the shown "<b>m:ss</b> / m:ss" of the transport, in seconds
export function transportTimes() {
  const el = document.querySelector('.transport .time'); if (!el) return null;
  const m = el.textContent.match(/(\d+):(\d\d)\s*\/\s*(\d+):(\d\d)/); if (!m) return null;
  return { now: +m[1] * 60 + +m[2], total: +m[3] * 60 + +m[4], text: el.textContent.trim() };
}

// SM11: the story's chapter bar at a phone width: after the reader reaches each chapter, the bar marks that chapter,
// its chip shows whole inside the bar, and the bar meets the header (no band between). Runs in the page (async).
export async function chapterBarMeasure() {
  const nav = document.querySelector('.st-nav'), bar = nav && nav.querySelector('.wrap'), hdr = document.querySelector('header.top');
  if (!nav || !bar) return null;
  const out = { chapters: 0, bad: [] };
  for (const ch of document.querySelectorAll('.st-chap')) {
    // the chapter's top just under the bar as it sticks (the header's height plus the bar's), not where the bar sits now
    const y = ch.getBoundingClientRect().top + scrollY - ((hdr ? hdr.offsetHeight : 0) + nav.offsetHeight) + 4;
    scrollTo(0, y); await new Promise(r => setTimeout(r, 450));
    const on = [...bar.querySelectorAll('a.on')], a = on[0], br = bar.getBoundingClientRect(), ar = a && a.getBoundingClientRect();
    const gap = hdr ? Math.round(nav.getBoundingClientRect().top - hdr.getBoundingClientRect().bottom) : 0;
    out.chapters++;
    const why = [];
    if (on.length !== 1 || a.dataset.id !== ch.id) why.push(`marks ${on.map(x => x.dataset.id).join(',') || 'none'}`);
    if (ar && (ar.left < br.left - 1 || ar.right > br.right + 1)) why.push(`chip cut (${Math.round(ar.left - br.left)}..${Math.round(ar.right - br.right)})`);
    if (Math.abs(gap) > 1) why.push(`band ${gap} px under the header`);
    if (why.length) out.bad.push({ chapter: ch.id, why: why.join('; ') });
  }
  return out;
}

// SM12: each hypothesis card's mini forest plot: every dot where its value puts it on the card's printed scale (the
// end ticks), the same scale for a hypothesis on every card, and a value that rounds to zero on the zero line
export function forestMeasure() {
  const out = { plots: 0, dots: 0, bad: [], scales: {} };
  for (const art of document.querySelectorAll('article.st-h')) {
    const sv = art.querySelector('.st-forest svg'); if (!sv) continue;
    const id = (art.querySelector('.st-hid') || {}).textContent || '?';
    const zero = sv.querySelector('line.zero'), z = zero ? +zero.getAttribute('x1') : null, W = +sv.getAttribute('viewBox').split(/\s+/)[2];
    const ticks = [...sv.querySelectorAll('text.ax')].filter(t => /^[+−-]?\d/.test(t.textContent.trim()) && t.getAttribute('text-anchor') === 'end');
    const m = ticks.length ? parseFloat(ticks[ticks.length - 1].textContent.replace('−', '-').replace('+', '')) : null;
    // the plot's declared scale (data-scale "linear:<max>" or "symlog:<c>:<max>"): positions computed the same way
    const ds = ((sv.closest('[data-scale]') || {}).dataset || {}).scale || `linear:${m}`, [kind, a1, a2] = ds.split(':');
    const lin = kind !== 'symlog', c0 = +a1, mx = lin ? +a1 : +a2, f = v => lin ? v : Math.sign(v) * Math.log10(1 + Math.abs(v) / c0);
    // "log scale" in the page's language: the note's opening words (app.story.h.h2_note: "Log scale, ..." / "Escala logarítmica, ...")
    const logW = (window.MT_I18N ? MT_I18N.t('app.story.h.h2_note').split(',')[0] : 'log scale').toLowerCase();
    if (!lin && !art.textContent.toLowerCase().includes(logW)) out.bad.push({ id, why: `a log axis not labelled "${logW}" on its card` });
    out.plots++;
    if (z == null || !m) { out.bad.push({ id, why: 'no zero line or no printed scale' }); continue; }
    // one scale per measure (design minor, 011cbe7: h2_lhl_melody_per_bar was log on the H2 cards, linear on T2)
    const key = ((art.querySelector('.st-metric') || art.querySelector('h4') || {}).textContent || id).trim();
    (out.scales[key] = out.scales[key] || new Set()).add(ds);
    for (const c of sv.querySelectorAll('circle.pt')) {
      const t = (c.querySelector('title') || {}).textContent || '', dm = t.match(/diff (-?[\d.e+-]+)/); if (!dm) continue;
      const v = parseFloat(dm[1]), want = z + Math.max(-1, Math.min(1, f(v) / f(mx))) * (W / 2 - 10), got = +c.getAttribute('cx');
      out.dots++;
      if (Math.abs(want - got) > 6.5 && Math.abs(v) <= mx) out.bad.push({ id, diff: v, scale: ds, off: Math.round(got - want) });
      if (Math.abs(v) < 0.0005 && Math.abs(got - z) > 2) out.bad.push({ id, diff: v, why: 'zero drawn off the zero line', dx: Math.round(got - z) });
    }
  }
  out.mixed = Object.entries(out.scales).filter(([, s]) => s.size > 1).map(([k, s]) => `${k}: ${[...s].join(' / ')}`);
  out.scales = Object.fromEntries(Object.entries(out.scales).map(([k, s]) => [k, [...s]]));
  return out;
}

// ST1 (design's gate on studio 011cbe7): in every hypothesis plot (.st-forest, the verdict and Calibration B), no text
// box comes within `gap` px of a rule, a bar, a dot or a tick: on the screen, as drawn (stroke and caps included). The
// text box is the whole line box of its font (ascent to descent), larger than its glyphs.
export function ruleTextMeasure([gap, sel = '.st-forest:not(.st-judge-dots) svg, svg.st-hist']) {  // and the decade chart (its cutoff label, design minor 011cbe7)
  const out = { plots: 0, texts: 0, rules: 0, bad: [] };
  const box = el => {
    const r = el.getBoundingClientRect();
    let pad = 0;
    if (el.tagName !== 'text') { const cs = getComputedStyle(el); if (cs.stroke && cs.stroke !== 'none') pad = parseFloat(cs.strokeWidth || '0') / 2 * (el.getScreenCTM() ? el.getScreenCTM().a : 1); }
    return { l: r.left - pad, r: r.right + pad, t: r.top - pad, b: r.bottom + pad };
  };
  const dist = (a, b) => Math.max(0, Math.max(a.l - b.r, b.l - a.r), Math.max(a.t - b.b, b.t - a.b));
  for (const sv of document.querySelectorAll(sel)) {
    if (!sv.getBoundingClientRect().width) continue;
    out.plots++;
    const art = sv.closest('article.st-h'), id = art && art.querySelector('.st-hid');
    const texts = [...sv.querySelectorAll('text')].filter(t => t.textContent.trim()), rules = [...sv.querySelectorAll('line, circle, path, rect')];
    out.texts += texts.length; out.rules += rules.length;
    for (const t of texts) {
      const tb = box(t);
      for (const g of rules) {
        const d = dist(tb, box(g));
        if (d < gap) { out.bad.push({ id: id ? id.textContent : '?', text: t.textContent.slice(0, 40), rule: g.getAttribute('class') || g.tagName, d: Math.round(d * 10) / 10 }); break; }
      }
    }
  }
  return out;
}

// ST3 (design's gate on studio 011cbe7): a text panel (a sample shown as its text: .inc-text / .gen-text .has-text)
// shows whole lines: no visible line runs past the panel's content box or its text box's own height
export function textPanelMeasure() {
  const out = { panels: 0, lines: 0, cut: [] };
  for (const box of document.querySelectorAll('.has-text')) {
    const br = box.getBoundingClientRect(); if (!br.height || !box.getClientRects().length) continue;
    const pre = box.querySelector('pre.tx'); if (!pre) continue;
    out.panels++;
    if (![...pre.querySelectorAll('.ln')].some(l => l.getClientRects().length)) { const card = box.closest('[data-id]'); out.cut.push({ id: card ? card.dataset.id.split('-').pop() : '?', why: 'no line of its text shown (ST3b)' }); }
    const cs = getComputedStyle(box), pr = pre.getBoundingClientRect(), bottom = Math.min(br.bottom - parseFloat(cs.paddingBottom || '0'), pr.bottom);
    for (const l of pre.querySelectorAll('.ln')) {
      if (!l.getClientRects().length) continue;
      out.lines++;
      const r = l.getBoundingClientRect();
      if (r.bottom > bottom + 0.5 && r.top < br.bottom) {
        const card = box.closest('[data-id]');
        out.cut.push({ id: card ? card.dataset.id.split('-').pop() : '?', line: l.textContent.slice(0, 20), over: Math.round(r.bottom - bottom) });
      }
    }
  }
  return out;
}

// ST4 (design's gate on studio 011cbe7; ruling 2026-11-26): every thumbnail draws its staff lines 4 CSS px apart or
// more, and its caption says the staves and bars drawn. Measured on the page, apart from the page's own fitting: the
// lines' gap on every staff of the first bar drawn; the bars and staves visible; the caption's words for them.
export function thumbGapMeasure([minGap]) {
  const out = { thumbs: 0, low: [], wrong: [], min: null };
  // the live index (window.__studioIndex: a light page fills each entry's drawings as its thumbnails load), else the page's
  let byId = null; try { byId = new Map((window.__studioIndex || JSON.parse(document.getElementById('studio-index').textContent)).pieces.map(p => [p.id, p])); } catch (e) { byId = null; }
  const range = (a, b) => a === b ? `bar ${a}` : `bars ${a}–${b}`;
  for (const sv of document.querySelectorAll('.inc > svg, .gen-inc > svg, .stop-inc > svg, .hf-inc > svg')) {
    const r = sv.getBoundingClientRect(); if (!r.width || !r.height || !sv.getClientRects().length) continue;
    const box = sv.parentElement, card = box.closest('[data-id]'), id = card ? card.dataset.id.split('-').pop() : box.className;
    // ST9, as design's probe-thumbs.mjs measures it (gate on 76155a5): bars starting inside the panel by 2 px or more; an
    // "edge" bar among them shows less than half of itself (a sliver of the next bar, which the 76155a5 crop drew and
    // counted). A bar cut at the floor (the panel's → mark) is drawn in part and is no edge bar
    const part = !!box.querySelector(':scope > .thumb-cut.right:not([hidden])');
    const starts = [...sv.querySelectorAll('g.measure')].filter(m => { const b = m.getBoundingClientRect(); return b.width && b.left < r.right - 2; });
    const edge = part ? [] : starts.filter(m => { const b = m.getBoundingClientRect(); return (Math.min(b.right, r.right) - Math.max(b.left, r.left)) / b.width < 0.5; });
    const ms = starts.filter(m => !edge.includes(m));
    if (edge.length) out.wrong.push({ id, why: `${edge.length} edge bar(s): a sliver of the next bar shows` });
    const first = ms[0] || sv; const sts = [...first.querySelectorAll('g.staff')];
    if (!part) for (const nh of sv.querySelectorAll('g.notehead')) { const b = nh.getBoundingClientRect(); if (b.width && b.left < r.right - 0.5 && b.right > r.right + 0.5) { out.wrong.push({ id, why: 'a notehead cut by the panel edge' }); break; } }
    let outside = 0;  // a staff drawn outside the panel's visible box (a blank strip whose lines measure fine: s410029 at 320)
    const gaps = sts.map(st => { const ys = [...st.querySelectorAll(':scope > path')].map(q => { const b = q.getBoundingClientRect(); return (b.top + b.bottom) / 2; }).sort((a, b) => a - b);
      if (ys.length >= 5 && (ys[0] < r.top - 0.5 || ys[4] > r.bottom + 0.5)) outside++; return ys.length >= 5 ? (ys[4] - ys[0]) / 4 : null; }).filter(g => g != null);
    if (!gaps.length) continue;
    out.thumbs++;
    const gap = Math.min(...gaps); out.min = out.min == null ? gap : Math.min(out.min, gap);
    if (gap < minGap - 0.05) out.low.push({ id, gap: +gap.toFixed(2), staves: sts.length, bars: ms.length, size: `${Math.round(r.width)}x${Math.round(r.height)}` });
    if (outside) out.low.push({ id, why: `${outside} staff drawn outside the panel`, size: `${Math.round(r.width)}x${Math.round(r.height)}` });
    const shown = box.dataset.shown; if (!shown) continue;
    const [stv, br, nb, of, printed] = shown.split('|'), ks = stv.split(',').map(Number), [a, b] = br.split('-').map(Number);
    const [pa, pb] = (printed || br).split('-');  // the bars' printed numbers (a pickup is bar 0)
    if (ks.length !== sts.length || ms.length !== b - a + 1) out.wrong.push({ id, claims: shown, drawn: `${sts.length} staves, ${ms.length} bars` });
    const host = box.parentElement, cap = [...host.querySelectorAll('.inc-cap')].filter(c => !c.hidden && c.getClientRects().length).map(c => c.textContent).join(' ').replace(/\u00a0/g, ' ').toLowerCase();
    // ST10, as design's staves-pick.py measures it (gate on 76155a5): where fewer staves than the main thumbnail's are
    // shown, no other choice of as many of the main thumbnail's staves has notes in more of the bars drawn (notes and
    // chords per staff per bar, counted in the main thumbnail's own SVG)
    const P = byId && card && byId.get(card.dataset.id);
    if (P && !P.incipit) out.wrong.push({ id, claims: shown, drawn: 'a drawing with no thumbnail data in the index' });
    if (P && P.incipit) {
      const st = P.render && P.render.incipit_staves;
      const mks = st ? (st.split(' of ')[0].includes(',') ? st.split(' of ')[0].split(',').map(Number) : Array.from({ length: +st.split(' of ')[0] }, (_, i) => i + 1)) : Array.from({ length: Math.max(1, (P.staves || []).length) }, (_, i) => i + 1);
      const idx = ks.map(k => mks.indexOf(k)), B = ms.length;
      if (ks.length < mks.length && idx.every(i => i >= 0) && B >= 1) {
        const doc = new DOMParser().parseFromString(P.incipit, 'image/svg+xml');
        const C = [...doc.querySelectorAll('g.measure')].map(m => [...m.children].filter(g => g.classList && g.classList.contains('staff')).map(g => g.querySelectorAll('g.note, g.chord').length));
        const covered = ix => C.slice(0, B).filter(bar => ix.some(i => bar[i])).length, have = covered(idx);
        const combos = (n, k, at = 0, pre = []) => k === 0 ? [pre] : Array.from({ length: n - at }, (_, j) => at + j).flatMap(i => combos(n, k - 1, i + 1, [...pre, i]));
        const best = Math.max(...combos(mks.length, idx.length).map(covered));
        if (best > have) out.wrong.push({ id, why: `staves ${ks.join(',')} have notes in ${have} of ${B} bars drawn; another choice of ${idx.length} has ${best}` });
      }
    }
    const want = [];
    // the words, in the page's language (the page's own catalogue, as app.js writes them), compared without case
    const tt = (k, v, en) => (window.MT_I18N ? MT_I18N.t(k, v) : en).toLowerCase().replace(/\s+/g, ' ');  // a no-break space reads as a space
    if (ks.length < +of) want.push(ks.length === 1 ? tt('app.staves.one', { staff: ks[0], of }, `staff ${ks[0]} of ${of}`)
      : ks.every((k, i) => k === i + 1) ? tt('app.staves.first', { n: ks.length, of }, `staves 1–${ks.length} of ${of}`)
      : tt('app.staves.some', { list: ks.slice(0, -1).join(', '), last: ks[ks.length - 1], of }, `staves ${ks.slice(0, -1).join(', ')} and ${ks[ks.length - 1]} of ${of}`));
    if (part) want.push(tt('app.thumb.part_of_bar', { bar: pa }, `part of bar ${pa}`));
    else if (b - a + 1 < +nb) want.push(pa === pb ? tt('app.range.one', { bar: pa }, `bar ${pa}`) : tt('app.range.many', { from: pa, to: pb }, `bars ${pa}–${pb}`));
    const capL = cap.toLowerCase().replace(/\s+/g, ' ');
    for (const w of want) if (!capL.includes(w)) out.wrong.push({ id, caption: cap.slice(0, 90), lacks: w });
  }
  if (out.min != null) out.min = +out.min.toFixed(2);
  return out;
}

// ST5 (design's gate on studio 011cbe7; 1badd15 items 18, 19): a caption's hatched swatch names something drawn: its
// card's strip carries the same hatch (.inc.cont::after, the swatch's own background); no caption says "Bars 5–5"
export function hatchMeasure() {
  const out = { swatches: 0, captions: 0, bad: [] };
  for (const cap of document.querySelectorAll('.inc-cap')) {
    if (!cap.getClientRects().length) continue;
    out.captions++;
    const card = cap.closest('[data-id], .card-p, .st-card'), id = card && card.dataset && card.dataset.id ? card.dataset.id.split('-').pop() : '?';
    const t = cap.textContent, m = /Bars (\d+)–(\d+)/.exec(t);
    if (m && m[1] === m[2]) out.bad.push({ id, why: `"${m[0]}"` });
    const sw = cap.querySelector('.pn-swatch'); if (!sw) continue;
    out.swatches++;
    const inc = card && card.querySelector('.inc'), want = getComputedStyle(sw).backgroundImage;
    const got = inc ? getComputedStyle(inc, '::after').backgroundImage : 'none';
    if (!inc || !inc.classList.contains('cont') || got !== want) out.bad.push({ id, why: 'swatch with no hatch in its strip' });
  }
  return out;
}

// Director (011cbe7, design's hunt): a card's "Bars N–M" names the bars drawn. Arm B's strips showed bars 5–8 (a pickup
// is bar 0) under "Bars 6–9". For every caption range (.inc-cap .rng): N is the bar number printed at the strip's start,
// M = N + (bars drawn) - 1 (caption words read as written); and the strip starts where the prompt ends (meta.prompt_bars + 1)
export function captionBarsMeasure() {
  const out = { captions: 0, bad: [] };
  let D = null; try { D = JSON.parse(document.getElementById('studio-index').textContent); } catch (e) { D = null; }
  const byId = new Map(((D && D.pieces) || []).map(p => [p.id, p]));
  // the caption's own words (any build): "Bars 6–9: the model's continuation...", or "..., bars 1–2 shown here"
  for (const rng of document.querySelectorAll('.inc-cap')) {
    if (!rng.getClientRects().length || !/\b[Bb]ars? \d/.test(rng.textContent)) continue;
    const card = rng.closest('[data-id], a.card-p, .st-card'); if (!card) continue;
    const id = card.dataset.id || decodeURIComponent((card.getAttribute('href') || '').replace(/^#\/p\//, ''));
    const sv = card.querySelector('.inc > svg'); if (!sv) continue;
    out.captions++;
    const r = sv.getBoundingClientRect();
    // ST9, as design's probe-thumbs.mjs counts bars: starting inside by 2 px, less the edge bars that show under half
    const part = !!card.querySelector('.inc > .thumb-cut.right:not([hidden])');
    const starts = [...sv.querySelectorAll('g.measure')].filter(m => { const b = m.getBoundingClientRect(); return b.width && b.left < r.right - 2; });
    const ms = part ? starts.slice(0, 1) : starts.filter(m => { const b = m.getBoundingClientRect(); return (Math.min(b.right, r.right) - Math.max(b.left, r.left)) / b.width >= 0.5; });
    const num = sv.querySelector('g.mNum'), P0 = num ? parseInt(num.textContent.trim(), 10) : NaN, P = Number.isFinite(P0) ? P0 : null;  // no number printed: no comparison
    const m = /\b[Bb]ars? (\d+)(?:–(\d+))?/.exec(rng.textContent), c1 = m ? +m[1] : null, c2 = m ? +(m[2] || m[1]) : null;
    if (/the prompt\b/.test(rng.textContent) && !/continuation/.test(rng.textContent)) continue;  // a prompt range, not the strip's
    const sid = id.split('-').pop();
    if (P != null && (c1 !== P || c2 !== P + ms.length - 1)) out.bad.push({ id: sid, caption: rng.textContent, drawn: `${P}–${P + ms.length - 1}` });
    const p = byId.get(id), nb = p && p.meta && +p.meta.prompt_bars, ib = p && p.render && p.render.incipit_bars;
    if (nb && ib && +ib.split('-')[0] !== nb + 1) out.bad.push({ id: sid, why: `strip starts at measure ${ib.split('-')[0]}, prompt has ${nb}` });
  }
  return out;
}

// ST7 (design's gate on studio 011cbe7, aa9df83): the prompt's bars drawn quieter draw every mark alike. In each
// prompt bar (g.prompt-m) every drawn mark in its layers, ties and slurs (heads, stems, beams, flags, dots...) has the
// same ink and the same effective opacity as the bar's noteheads (a playing note, .on, is skipped)
export function promptInkMeasure() {
  const out = { bars: 0, marks: 0, bad: [] };
  const eff = el => { let o = 1; for (let e = el; e && e.tagName !== 'svg'; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity || '1'); return Math.round(o * 100) / 100; };
  const ink = el => { const cs = getComputedStyle(el); return cs.fill && cs.fill !== 'none' ? cs.fill : cs.stroke; };
  for (const m of document.querySelectorAll('.score svg g.prompt-m')) {
    const head = m.querySelector('g.layer g.notehead use, g.layer g.notehead path'); if (!head || head.closest('.on')) continue;
    out.bars++;
    const want = `${ink(head)} @${eff(head)}`;
    for (const el of m.querySelectorAll(':is(g.layer, g.tie, g.slur) :is(use, path, polygon, ellipse, rect)')) {
      if (el.closest('.on') || !el.getClientRects().length) continue;
      out.marks++;
      const got = `${ink(el)} @${eff(el)}`;
      if (got !== want) { const g = el.closest('g[class]:not(.layer)'); out.bad.push({ mark: g ? g.getAttribute('class').split(' ')[0] : el.tagName, got, want }); }
    }
  }
  return out;
}

// ST12 (design's gate on studio 76155a5): the showcase timeline's "the model's turn" label stays whole on the screen:
// inside its panel and inside the part of the timeline the screen shows (it read "THE MODEL'S" at 320, "TURN" cut)
export function cutoffLabelMeasure() {
  const s = document.querySelector('.tl-unknown span'); if (!s || !s.getClientRects().length) return { labels: 0, bad: [] };
  const r = s.getBoundingClientRect(), pr = s.parentElement.getBoundingClientRect(), sc = s.closest('.tl-scroll'), vr = Math.min(innerWidth, sc ? sc.getBoundingClientRect().right : innerWidth);
  const bad = [];
  if (r.right > Math.min(pr.right, vr) + 0.5) bad.push({ text: s.textContent, right: Math.round(r.right), visible: Math.round(Math.min(pr.right, vr)) });
  if (s.scrollWidth > s.clientWidth + 1) bad.push({ text: s.textContent, scrollWidth: s.scrollWidth, clientWidth: s.clientWidth });
  return { labels: 1, bad };
}

// ST13 (design's gate on studio 76155a5): a prompted piece page numbers the prompt's bars one way: the score's label
// ("Prompt · bars 0–4"), the banner above it and the piece's own printed numbers (render.prompt_labels; a pickup is bar 0)
export function promptRangeMeasure() {
  const rng = t => { const m = /\bbars? (\d+)(?:–(\d+))?/i.exec(t || ''); return m ? `${m[1]}-${m[2] || m[1]}` : null; };
  let D = null; try { D = JSON.parse(document.getElementById('studio-index').textContent); } catch (e) { D = null; }
  const id = decodeURIComponent((location.hash.match(/#\/p\/([^/]+)/) || [])[1] || ''), P = D && D.pieces.find(x => x.id === id);
  const lab = document.querySelector('.score svg text.pm-prompt'), ban = document.querySelector('.prompt-note');
  if (!lab && !ban) return { pages: 0, bad: [] };
  const L = P && P.render && P.render.prompt_labels, want = L ? `${L[0]}-${L[1]}` : null;
  // the score's own numbers (director, 2026-11-26): a printed bar number (g.mNum) on measure i gives measure 1's number
  const ms = [...document.querySelectorAll('.score svg g.measure')], at = ms.findIndex(m => m.querySelector('g.mNum'));
  const nb = P && P.meta && +P.meta.prompt_bars, t = at >= 0 ? parseInt(ms[at].querySelector('g.mNum').textContent.trim(), 10) : NaN;
  const score = Number.isFinite(t) && nb ? `${t - at}-${t - at + nb - 1}` : null;
  const got = { label: lab && rng(lab.textContent), banner: ban && rng(ban.textContent) };
  const vals = [got.label, got.banner, want, score].filter(Boolean);
  return { pages: 1, bad: new Set(vals).size > 1 ? [{ id: id.split('-').pop(), ...got, printed: want, score }] : [] };
}

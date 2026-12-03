// cz2.mjs: CZ2, the guide strip's noteheads against their pitches and the source score's spelling (qa-regress.mjs).
//
// Every guide strip on the page is found, whatever holds it: the document, open shadow roots, same-origin frames,
// closed <details> (opened), lazy guides (each scrolled into view first) and guides a host builds late (czReady waits
// until no guide slot is empty and every strip and score box is drawn). A page that holds an engraving (a score box,
// engraved notes, or a guide score its scripts declare) but where nothing was compared FAILS ("engraving present,
// nothing compared"); n/a is kept for pages with no engraving at all (director 2026-11-25: the course's pages measured nothing until the check was pointed at #listen).
//
// czMeasure, czDeclared and czReady's page function run inside the page (Playwright's evaluate), so each is
// self-contained.

// In the page: every strip, measured. Returns { res: [one record per visible strip], engr: what engraving it holds }.
export const czMeasure = () => {
  const roots = [];
  const walk = r => {
    roots.push(r);
    for (const e of r.querySelectorAll('*')) {
      if (e.shadowRoot) walk(e.shadowRoot);
      if (e.tagName === 'IFRAME') { try { const d = e.contentDocument; if (d && d.documentElement) walk(d); } catch (_) { /* another origin */ } }
    }
  };
  walk(document);
  const all = sel => roots.flatMap(r => [...r.querySelectorAll(sel)]);
  const up = e => e.parentElement || (e.getRootNode && e.getRootNode().host) || null;  // through a shadow root to its host
  // a strip's guide: its .sm-lg, else the nearest ancestor (across shadow roots) that holds a score box
  const guideOf = sv => { const g = sv.closest('.sm-lg'); if (g) return g; for (let e = up(sv); e; e = up(e)) if (e.querySelector && e.querySelector('.sm-lg-scorebox')) return e; return null; };
  const strips = all('.sm-lg-staff, .sm-kit-staff');
  // a strip inside a closed fold is opened, so it is drawn and measured
  for (const sv of strips) for (let e = up(sv); e; e = up(e)) if (e.tagName === 'DETAILS' && !e.open) e.open = true;
  const res = []; let hidden = 0;
  for (const sv of strips) {
    if (!sv.getBoundingClientRect().width) { hidden++; continue; }
    const allH = sv.querySelectorAll('ellipse.nh'), heads = [...sv.querySelectorAll('ellipse.nh[data-m]')];
    if (!allH.length) continue;
    const gd = guideOf(sv), title = ((gd && (gd.querySelector('.sm-lg-title') || {}).textContent) || '').slice(0, 30);
    if (!heads.length) { res.push({ title, why: `${allH.length} heads with no pitch to check (no clef)` }); continue; }
    const lines = [...sv.querySelectorAll('line.ln[data-step]')].map(l => [+l.dataset.step, +l.getAttribute('y1')]);
    if (!lines.length) { res.push({ title, heads: heads.length, why: 'staff lines carry no steps', bad: ['no line.ln[data-step]'], ok: false }); continue; }
    const steps = lines.map(l => l[0]).sort((x, y) => x - y).join(','), g = sv.querySelector('g.clefs'), clef = g && g.dataset.clef;
    // each staff read from its own lines: a grand staff's treble and bass staves stand apart (CR10, five spaces), so a
    // head is read on the staff it is nearer, the treble (middle C on its ledger below) or the bass
    const fit = ls => { const [a0, y0] = ls[0], [a1, y1] = ls[ls.length - 1], b = (y1 - y0) / (a1 - a0); return { s0: a0, y0, b, yAt: s => y0 + (s - a0) * b }; };
    const byStep = lines.slice().sort((p, q) => p[0] - q[0]), hi = byStep.filter(l => l[0] > 0), lo = byStep.filter(l => l[0] < 0);
    const two = clef === 'grand' && hi.length > 1 && lo.length > 1, TR = fit(two ? hi : byStep), BA = two ? fit(lo) : TR;
    const between = two ? (TR.yAt(2) + BA.yAt(-2)) / 2 : null, staffAt = cy => (two && cy > between ? BA : TR);
    const want = { treble: '2,4,6,8,10', bass: '-10,-8,-6,-4,-2', grand: '-10,-8,-6,-4,-2,2,4,6,8,10' }[clef];
    const bad = [];
    if (steps !== want) bad.push(`clef ${clef} with lines ${steps}`);
    for (const c of sv.querySelectorAll('path.clef')) { const m = /translate\(([\d.-]+) ([\d.-]+)\)/.exec(c.getAttribute('transform') || ''); if (!m || Math.abs(+m[2] - (c.dataset.clef === 'G' ? TR.yAt(4) : BA.yAt(-4))) > 0.6) bad.push(`${c.dataset.clef} clef off its line`); }
    // The source's spelling, never read back from a drawing (director 2026-11-25: the check had read the engraving's
    // clefs with the page's own assumption and agreed with its bug): each note's pname, oct and accidental as the
    // source score gives them, from the engraving's notes (data-pname / data-oct / data-accid(.ges), which the
    // studio's engraver writes from Verovio's MEI), else from QA_SPELL (tools/source-spellings.py: the source score
    // re-engraved, its MEI spellings carried to the built ids by note order, every pitch checked).
    const AL = { n: 0, s: 1, f: -1, ss: 2, x: 2, ff: -2 }, src = new Map(), box = gd && gd.querySelector('.sm-lg-scorebox');
    if (box) for (const nt of box.querySelectorAll('g.note[data-id][data-pname][data-oct]')) {
      const a = nt.querySelector('g.accid'), acc = a && (a.getAttribute('data-accid') || a.getAttribute('data-accid.ges'));
      src.set(nt.dataset.id, [String(nt.dataset.pname).toLowerCase(), +(nt.getAttribute('data-oct.ges') || nt.dataset.oct), AL[acc] || 0]);  // the sounding octave (8va: data-oct.ges)
    }
    const given = window.__qaSpell || {};
    const NAT = [0, 2, 4, 5, 7, 9, 11], natMidi = s => (Math.floor(s / 7) + 5) * 12 + NAT[((s % 7) + 7) % 7], name = s => 'CDEFGAB'[((s % 7) + 7) % 7] + (Math.floor(s / 7) + 4);
    const H = sv.viewBox.baseVal.height; let off = 0, clamped = 0, misspelt = 0, vsSource = 0, ex = null, exS = null;
    for (const e of heads) {
      const cy = +e.getAttribute('cy'), m = +e.dataset.m;
      if (cy <= 4.01 || cy >= H - 4.01) { clamped++; continue; }
      const F = staffAt(cy), s = F.s0 + Math.round((cy - F.y0) / F.b), acc = m - natMidi(s), so = src.get(e.dataset.id) || given[e.dataset.id];
      const want = so ? (so[1] - 4) * 7 + 'cdefgab'.indexOf(so[0]) : null;
      // a head sits on a line or space its pitch can be spelt on with one accidental (two only where the source does)
      if (Math.abs(cy - F.yAt(s)) > 0.6 || Math.abs(acc) > 2 || (Math.abs(acc) === 2 && want !== s)) { off++; ex = ex || { m, cy: +cy.toFixed(1), drawn: name(s), acc }; }
      if (want == null) continue;
      vsSource++;
      // the letter against the source's; the octave is the position check's (a head against its pitch, above): an engraving
      // made before data-oct.ges gives a note under an 8va line its written octave
      if (((want - s) % 7 + 7) % 7) { misspelt++; exS = exS || { id: e.dataset.id, m, drawn: name(s), source: name(want) + ({ '-2': 'bb', '-1': 'b', 1: '#', 2: 'x' }[so[2]] || '') }; }
    }
    if (exS) ex = { ...(ex || {}), misspelt_eg: exS };
    res.push({ title, clef, heads: heads.length, vsSource, off, misspelt, clamped, ex, bad, ok: !bad.length && !off && clamped <= Math.max(1, heads.length * 0.02), spelt: !misspelt });
  }
  const engr = { score_boxes: all('.sm-lg-scorebox').length, engraved_notes: all('svg g.note').length, strips: strips.length, strips_hidden: hidden, frames: roots.filter(r => r.nodeType === 9).length - 1, shadow_roots: roots.filter(r => r.nodeType === 11).length };
  return { res, engr };
};

// In the page: how many guide scores the page's own scripts declare ("score": {"svg": ...}), inline and same-origin
// files, so a guide that never mounted still counts as an engraving present.
export const czDeclared = async () => {
  const re = /["']?score["']?\s*:\s*\{\s*["']?svg["']?\s*:/g;
  let n = 0;
  for (const s of document.querySelectorAll('script')) {
    let t = s.src ? null : s.textContent;
    if (s.src) { try { const u = new URL(s.src, location.href); if (u.origin === location.origin || u.protocol === 'file:') t = await (await fetch(u)).text(); } catch (_) { t = null; } }
    if (t) n += (t.match(re) || []).length;
  }
  return n;
};

// In node: bring every guide in (each scrolled into view, so lazy ones load) and wait until the page's strips and score
// boxes are drawn and their count has held for 600 ms, or `timeout` ms pass. Returns what was seen last.
export async function czReady(p, { timeout = 20000, declared = 0 } = {}) {
  await p.evaluate(async () => {
    const y = window.scrollY, seen = new Set();
    const walk = r => { const out = [...r.querySelectorAll('.sm-lg, .sm-lg-scorebox, [data-slot], .guide-slot')]; for (const e of r.querySelectorAll('*')) if (e.shadowRoot) out.push(...walk(e.shadowRoot)); return out; };
    for (const e of walk(document)) { if (seen.has(e)) continue; seen.add(e); e.scrollIntoView({ block: 'center' }); await new Promise(r => setTimeout(r, 120)); }
    window.scrollTo(0, y);
  });
  const t0 = Date.now(); let last = null, since = Date.now();
  for (;;) {
    const st = await p.evaluate(want => {
      const roots = [], walk = r => { roots.push(r); for (const e of r.querySelectorAll('*')) { if (e.shadowRoot) walk(e.shadowRoot); if (e.tagName === 'IFRAME') { try { const d = e.contentDocument; if (d && d.documentElement) walk(d); } catch (_) {} } } };
      walk(document);
      const all = sel => roots.flatMap(r => [...r.querySelectorAll(sel)]);
      const strips = all('.sm-lg-staff, .sm-kit-staff'), boxes = all('.sm-lg-scorebox');
      const drawn = strips.filter(s => s.querySelector('ellipse.nh, text.snone')).length;
      const boxesDone = boxes.filter(b => b.querySelector('svg g.note') || !/Loading/i.test((b.querySelector('.sm-lg-msg') || {}).textContent || '')).length;
      const expectStrip = want > 0 || boxes.length > 0 || all('svg g.note').length > 0;
      // a host's guide slot still empty (its guide not built yet)
      const has = (el, sel) => !!el.querySelector(sel) || [...el.querySelectorAll('*')].some(e => e.shadowRoot && has(e.shadowRoot, sel));
      const empty = all('.guide-slot, [data-slot="listening-guide"]').filter(s => !has(s, '.sm-lg, .sm-lg-staff, .sm-kit-staff')).length;
      return { strips: strips.length, drawn, boxes: boxes.length, boxesDone, empty_slots: empty, ready: !empty && drawn === strips.length && boxesDone === boxes.length && (!expectStrip || strips.length > 0) };
    }, declared);
    const key = JSON.stringify(st);
    if (key !== last) { last = key; since = Date.now(); }
    if (st.ready && Date.now() - since >= 600) return { ...st, waited_ms: Date.now() - t0 };
    if (Date.now() - t0 > timeout) return { ...st, waited_ms: Date.now() - t0, timed_out: true };
    await p.waitForTimeout(200);
  }
}

// The larger of each count over the windows measured.
export const mergeEngr = (a, b) => { const o = { ...(a || {}) }; for (const [k, v] of Object.entries(b || {})) o[k] = Math.max(o[k] || 0, v); return o; };

// In node: the two CZ2 verdicts from the windows measured (cz: czMeasure's records, each with `at`) and the engraving
// seen (engr: merged czMeasure engr, plus `declared`). Each verdict: { name, n, ok, info, why } for qa-regress's chk:
// n 0 is n/a (why says so), ok false a FAIL.
export function cz2Verdicts(cz, engr = {}) {
  const czBad = cz.filter(x => !x.ok), czN = cz.reduce((n, x) => n + (x.heads || 0), 0), czS = cz.reduce((n, x) => n + (x.vsSource || 0), 0);
  const pieces = [...new Set(cz.map(x => `${x.title || '?'} ${x.clef || '-'}`))].join('; ');
  const where = x => ({ title: x.title, at: x.at, heads: x.heads, vsSource: x.vsSource, off: x.off, misspelt: x.misspelt, clamped: x.clamped, ex: x.ex, bad: x.bad, why: x.why });
  const present = (engr.score_boxes || 0) + (engr.engraved_notes || 0) + (engr.declared || 0) > 0;
  const seen = { score_boxes: engr.score_boxes || 0, engraved_notes: engr.engraved_notes || 0, declared: engr.declared || 0, strips: engr.strips || 0, strips_hidden: engr.strips_hidden || 0 };
  const NOTHING = 'engraving present, nothing compared';
  const pos = { name: `CZ2 every notehead at its pitch under the drawn clef, in every guide note's window (${cz.length} strip windows, ${czN} heads: ${pieces})` };
  if (!czN && present) Object.assign(pos, { n: 1, ok: false, info: { why: NOTHING, ...seen, windows: cz.slice(0, 4).map(where) } });
  else Object.assign(pos, { n: cz.length, ok: !czBad.length, info: czBad.slice(0, 4).map(where), why: 'no engraving on the page' });
  const sp = { name: `CZ2 every notehead on the letter the source score gives it (its octave by its pitch, above), in every guide note's window (${czS} of ${czN} heads with a source spelling)` };
  if (!czS && present) Object.assign(sp, { n: 1, ok: false, info: { why: czN ? `${NOTHING} against the source spelling (no data-pname on the engraving: re-engrave, or QA_SPELL)` : NOTHING, ...seen } });
  else Object.assign(sp, { n: czS, ok: cz.every(x => x.spelt !== false), info: cz.filter(x => x.spelt === false).slice(0, 4).map(where), why: 'no engraving on the page' });
  return [pos, sp];
}

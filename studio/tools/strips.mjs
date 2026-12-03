// strips.mjs: CR10, the staff strip read as a score (design's QA of course 3ab79d7, ch 7's Mountain King strip at 1440,
// passed on by the course 2026-11-26). Two checks, design's own:
// - GS: on a grand staff the two staves stand apart as two staves: the distance between the treble's bottom line and the
//   bass's top line is at least 4 times the line spacing (the strip had them about two spaces apart, so they read as one
//   ten-line staff and the treble clef's tail ran onto the bass staff);
// - EB: no bar is empty on every staff. A bar is a stretch of staff lines between two barlines, or the stretch before
//   measure 1's barline (the lead-in: drawn with full lines and no opening barline, it read as an empty bar 1); it is
//   empty when no notehead and no sounding note's line lies in it. The faded stub a strip draws there now (class
//   "lead", no barline: design's "a faded stub") is not a staff line and not a bar;
// - GL (design, course 28c0bef: 80c1965 moved the clef to the music's start, at rest under the playhead's light, which
//   washed it out): no clef is drawn under the playhead's light.
// stripsSweep runs in the page, as heads.mjs's sweep does: every visible guide moved through its whole recording in
// steps of STEP_MS, the guide's strip measured at each step.
export const GS_MIN = 4, STEP_MS = 400;

// in the page: one strip now; first: whether the first barline drawn is measure 1's (the guide's time is before it)
export function stripMeasure(sv, first) {
  const box = sv.getBoundingClientRect(), out = { grand: false, ratio: null, empty: [], glow: false };
  if (!box.width) return out;
  const lines = [...sv.querySelectorAll('line.ln')].map(l => { const r = l.getBoundingClientRect(); return { y: (r.top + r.bottom) / 2, l: r.left, r: r.right, s: +l.dataset.step }; });
  if (lines.length < 5) return out;
  const at = s => (lines.find(x => x.s === s) || {}).y;
  const clefs = sv.querySelector('g.clefs');
  if (clefs && clefs.dataset.clef === 'grand' && at(2) != null && at(-2) != null && at(4) != null) {
    const sp = Math.abs(at(2) - at(4));
    out.grand = true; out.ratio = +((at(-2) - at(2)) / sp).toFixed(2); out.space = +sp.toFixed(2);
  }
  const host = sv.tagName.toLowerCase() === 'svg' ? sv.parentElement : sv, lt = host && host.querySelector('.sm-lg-light, .sm-kit-light'), lr = lt && lt.getBoundingClientRect();
  if (lr && lr.width) out.glow = [...sv.querySelectorAll('path.clef')].some(c => { const r = c.getBoundingClientRect(); return r.width && r.right > lr.left && r.left < lr.right; });
  const back = sv.querySelector('rect.clefback'), cr = back ? back.getBoundingClientRect() : null;
  const L = Math.max(box.left, Math.min(...lines.map(x => x.l))), R = Math.min(box.right, Math.max(...lines.map(x => x.r)));
  const left = cr && cr.right > L && cr.left <= L + 1 ? cr.right : L;  // the staff's music starts after its clef
  const bars = [...sv.querySelectorAll('line.bar')].map(b => { const r = b.getBoundingClientRect(); return (r.left + r.right) / 2; }).filter(x => x > left - 0.5 && x < R + 0.5).sort((a, b) => a - b);
  const heads = [...sv.querySelectorAll('ellipse.nh')].map(e => { const r = e.getBoundingClientRect(); return (r.left + r.right) / 2; });
  const durs = [...sv.querySelectorAll('rect.dur')].map(e => { const r = e.getBoundingClientRect(); return [r.left, r.right]; });
  const holds = (a, b) => heads.some(x => x > a && x < b) || durs.some(([u, v]) => u < b - 1 && v > a + 1);
  const segs = [];
  if (first && bars.length && bars[0] - left > 2) segs.push([left, bars[0], 'lead-in']);  // lines before measure 1's barline
  for (let i = 0; i + 1 < bars.length; i++) segs.push([bars[i], bars[i + 1], 'bar']);
  for (const [a, b, kind] of segs) if (!holds(a, b)) out.empty.push({ kind, x: +(a - box.left).toFixed(1), w: +(b - a).toFixed(1) });
  return out;
}

export async function stripsSweep([step, measureSrc]) {
  const measure = new Function(`return (${measureSrc})`)();
  const wins = [window]; for (const f of document.querySelectorAll('iframe')) { try { if (f.contentWindow && f.contentWindow.StudioModules) wins.push(f.contentWindow); } catch (e) { /* another origin */ } }
  const res = [];
  for (const w of wins) {
    const LG = w.StudioModules && w.StudioModules.ListeningGuide; if (!LG) continue;
    for (const g of LG._all) {
      if (!g.stripEl || !g.stripEl.clientWidth || !(g.strip.notes || []).length) continue;
      const start = g.time, dur = g.duration || Math.max(...g.strip.notes.map(n => n[2])), m1 = (g.strip.measures[0] || [])[2];
      const r = { title: g.spec.title || g.spec.id, width: g.stripEl.clientWidth, steps: 0, grand: false, minRatio: null, empty: 0, first: [], glow: 0, glowAt: null };
      for (let t = 0; t <= dur; t += step) {
        g.seek(t); r.steps++;
        const m = measure(g.stripEl, m1 != null && t < m1);
        if (m.grand) { r.grand = true; if (r.minRatio == null || m.ratio < r.minRatio) { r.minRatio = m.ratio; r.space = m.space; } }
        for (const e of m.empty) { r.empty++; if (r.first.length < 4) r.first.push({ at_ms: t, ...e }); }
        if (m.glow) { r.glow++; if (r.glowAt == null) r.glowAt = t; }
      }
      g.seek(start); res.push(r);
    }
  }
  return res;
}
export const stripsArgs = () => [STEP_MS, stripMeasure.toString()];
export const gsOk = r => !r.grand || r.minRatio >= GS_MIN - 0.01;
export const ebOk = r => r.steps > 0 && r.empty === 0;
export const glOk = r => r.steps > 0 && r.glow === 0;

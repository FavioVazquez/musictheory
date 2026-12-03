// heads.mjs: NH, notehead spacing on the staff strips (course QA, design's hunt of course 15493d1: in ch 4 at 390 px
// the Nachtmusik's repeated notes merged into one smear). Two noteheads at different onsets whose boxes could touch
// (they overlap vertically) stand at least NOTE_FLOOR px apart, centre to centre; heads of one chord (one onset, one x)
// are stacked, as in print, and not compared. headsSweep runs in the page: it moves every visible guide through its
// whole recording (seek in steps of STEP_MS, the strip redrawn at each) and measures every strip drawn then, the
// guide's own and any kit Strip on its clock.
export const NOTE_FLOOR = 11, STEP_MS = 400;

// in the page: the heads of every visible staff strip now, and each pair closer than the floor
export function headsMeasure(floor) {
  const out = { strips: 0, heads: 0, pairs: 0, close: [] };
  const docs = [document]; for (const f of document.querySelectorAll('iframe')) { try { if (f.contentDocument) docs.push(f.contentDocument); } catch (e) { /* another origin */ } }
  for (const doc of docs) for (const sv of doc.querySelectorAll('.sm-lg-staff, .sm-kit-staff')) {
    const box = sv.getBoundingClientRect(); if (!box.width) continue;
    const back = sv.querySelector('rect.clefback'), left = back ? back.getBoundingClientRect().right : box.left;
    const hs = [...sv.querySelectorAll('ellipse.nh')].map(e => { const r = e.getBoundingClientRect(); return { cx: (r.left + r.right) / 2, cy: (r.top + r.bottom) / 2, h: r.height, l: r.left, r: r.right, id: e.dataset.id, m: e.dataset.m }; })
      .filter(o => o.l >= left && o.r <= box.right).sort((a, b) => a.cx - b.cx);
    if (!hs.length) continue;
    out.strips++; out.heads += hs.length;
    for (let i = 0; i < hs.length; i++) for (let j = i + 1; j < hs.length && hs[j].cx - hs[i].cx < floor + 4; j++) {
      const a = hs[i], b = hs[j], dx = b.cx - a.cx;
      if (dx < 0.5 || Math.abs(b.cy - a.cy) >= (a.h + b.h) / 2) continue;  // one chord, or heads that cannot touch
      out.pairs++;
      if (dx < floor - 0.5) out.close.push({ dx: +dx.toFixed(1), dy: +(b.cy - a.cy).toFixed(1), ids: [a.id, b.id], midi: [+a.m, +b.m] });
    }
  }
  return out;
}

// in the page: every visible guide with notes moved through its recording; returns one record per guide
export async function headsSweep([floor, step, measureSrc]) {
  const measure = new Function(`return (${measureSrc})`)();
  const wins = [window]; for (const f of document.querySelectorAll('iframe')) { try { if (f.contentWindow && f.contentWindow.StudioModules) wins.push(f.contentWindow); } catch (e) { /* another origin */ } }
  const res = [];
  for (const w of wins) {
    const LG = w.StudioModules && w.StudioModules.ListeningGuide; if (!LG) continue;
    for (const g of LG._all) {
      if (!g.stripEl || !g.stripEl.clientWidth || !(g.strip.notes || []).length) continue;
      const start = g.time, dur = g.duration || Math.max(...g.strip.notes.map(n => n[2]));
      const seen = new Set(), r = { title: g.spec.title || g.spec.id, width: g.stripEl.clientWidth, steps: 0, heads: 0, pairs: 0, close: 0, worst: [] };
      for (let t = 0; t <= dur; t += step) {
        g.seek(t); r.steps++;
        const m = measure(floor); r.heads += m.heads; r.pairs += m.pairs;
        for (const c of m.close) { const k = c.ids.join(' '); if (seen.has(k)) continue; seen.add(k); r.close++; r.worst.push({ at_ms: t, ...c }); }
        r.worst.sort((a, b) => a.dx - b.dx); r.worst.length = Math.min(r.worst.length, 6);
      }
      g.seek(start); res.push(r);
    }
  }
  return res;
}
// a guide passes when the sweep saw heads and no two that could touch stood closer than the floor (close: distinct
// pairs of heads). No pair to compare is a pass: sparse music at a wide strip (course ch 0, BWV 846 at 1440) puts no
// two heads within a third and NOTE_FLOOR + 4 px of each other. No heads at all measured nothing, and fails.
export const headsOk = r => r.heads > 0 && r.close === 0;
export const sweepArgs = () => [NOTE_FLOOR, STEP_MS, headsMeasure.toString()];

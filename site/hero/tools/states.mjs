// The states and sizes every layout check runs at (tools/overlap.mjs, tools/lines.mjs), matched to the design lane's QA
// gate (design/critique/2026-11-25-qa-home-baseline.md): the line's 16 years, the bar, the sky and the doors at the five
// audit sizes; the model's ten samples and the piece list at 1440 and 390; and scroll stops every half screen height
// from the top to the end of the piece list at 1440 and 390 (mid-scroll frames, where two worlds share the screen).
export const SIZES = [[1280, 720], [1440, 900], [1920, 1080], [2560, 1440], [390, 844, true], [1024, 768], [768, 1024]];   // 1024 x 768 and 768 x 1024: design's sheet of 095c6fd (2026-11-28, the plate's row at tablet and small-laptop widths)
// 320 x 640 (design's dry-run 3, MAJOR: the year plate's title squeezed to 90 px): its own plan (LINES_320=1 node tools/lines.mjs), every
// state and stop; not yet in the full gate, whose other rules have never run at 320 (the first 320 run, 2026-11-28, listed them for design)
export const SIZES_320 = [[320, 640, true]];
const YEARS = [1591, 1611, 1627, 1656, 1668, 1697, 1750, 1778, 1791, 1827, 1849, 1867, 1875, 1896, 1899, 1909];
// edge-after, edge-sound: world V's green edge across the middle of 'after 1909' and of the sound control (director's
// ruling, 2026-11-27, after 1440 stop-023: the sound gives way, 'after 1909' stays readable and tappable)
const ALL = ['', ...YEARS.map((y) => `#at=${y}`), '#at=bar', '#at=sky15', '#at=sky', 'doors', 'edge-after', 'edge-sound'];
const TWO = [...Array.from({ length: 10 }, (_, k) => `#at=after-${k + 1}`), '#at=after-1-drift', '#at=after-1-drift-60', '#at=after-1-drift-p20', 'pieces', 'pieces-end', ...Array.from({ length: 10 }, (_, k) => `dsample-${String(k + 1).padStart(2, '0')}`)];   // dsample-NN: the design lane's own path to a sample (a click on 'after 1909', then Next N-1 times, then 5 s; its plan-home.json), as well as the deep link   // drift: a sample, then a 20 px scroll back (design QA HB1)   // every one of the model's samples (director, 2026-11-25)
export const STATES = ALL;   // at every size
export const jobsFor = ({ stops = true, sizes = SIZES } = {}) => {
  const out = [];
  for (const [w, h, mobile] of sizes) {
    const two = w === 1440 || w === 390 || w === 320 || (w === 1280 && h === 720) || w === 1024 || w === 768;   // 320: every #at state and stop (design dry-run 3); 1280 x 720, a common laptop, too (design's 9ccc7dc MAJOR: the card over the sound prompt at stop-028 was never shot)
    for (const q of [...ALL, ...(two ? TWO : [])]) out.push({ q, w, h, mobile: !!mobile });
    // scroll stops: every half screen down the page, as many as the page is long (the plan reads the length in the page)
    if (two && stops) for (let k = 0; k < 48; k++) out.push({ q: `stop-${String(k).padStart(3, '0')}`, w, h, mobile: !!mobile, stop: k });
  }
  return out;
};
// world V's green edge (the gap before its first piece, x0 - GAP_PX / 2 on screen, GAP_PX 96 in src/line.js) brought onto
// the middle of a control, from the page's ?debug handles (window.__line, __st), not from anything the edge-pass code
// sets, so a build without it reaches the same moment. The camera does not pan between pieces: it holds a piece, then
// cuts at the middle of the gap, so the edge rests (beside the last held world-IV piece, x = W/2 + its width/2 + 48)
// and then jumps to the playhead. A scan down the page by quarter screens (each probe waits until camX holds still)
// keeps the scroll position where the edge rests nearest the control's middle; whether it is across the control at
// all depends on the width (lines-report.py says so). window.__edge records it; no world V or no control: skipped.
// Only a scroll position where the green is drawn counts (the page's --cover-rise above 0.01, the same threshold main.js
// gives the edge distance since 2f72f41): a71a4d7's full suite found the seek resting on the edge's position while world
// IV still held the screen, with no green drawn, so EDGE-SOUND failed a control that rightly stayed and EDGE-TAP/READ
// passed without a drawn edge. Quarter-screen steps missed the drawn edge's passes, so the scan steps by eighths.
const EDGE_SEEK = `async (sel) => {
  const V = ((window.__line || {}).pieces || []).find((p) => p.meta && p.meta.era >= 5), c = document.querySelector(sel);
  if (!V || !c || !window.__st) { window.__past = true; return; }
  const r = c.getBoundingClientRect(), mid = (r.left + r.right) / 2, sleep = (ms) => new Promise((f) => setTimeout(f, ms));
  const rise = () => parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--cover-rise')) || 0;
  const le = async (y) => { scrollTo(0, y); let a = null, same = 0; for (let i = 0; i < 30 && same < 3; i++) { await sleep(80); const b = window.__st.camX; same = b === a ? same + 1 : 0; a = b; } return V.x0 - 48 - window.__st.camX; };
  const end = document.documentElement.scrollHeight - innerHeight; let best = null;
  for (let y = 0; y <= end; y += innerHeight / 8) {
    const x = await le(y);
    if (rise() > 0.01 && x > -40 && x < innerWidth + 40 && (!best || Math.abs(x - mid) < Math.abs(best.x - mid))) best = { y, x };
    if (best && x < best.x - innerWidth * 0.5) break;   // world V has come in and its edge is running away to the left
  }
  if (!best) { window.__past = true; return; }
  await le(best.y); await sleep(400); const q = c.getBoundingClientRect();
  window.__edge = { sel, x0: V.x0, box: [q.left, q.top, q.right, q.bottom].map((v) => Math.round(v)), y: best.y, rise: rise() };
}`;
// the steps that bring a fresh page to a state (shoot.mjs runs a step's wait BEFORE its eval: a settling wait is its own
// step after the scroll; the doors state was measured mid-scroll until 2026-11-25)
export const reach = (q) => {
  if (q.startsWith('edge-')) return [{ wait: 6500 }, { eval: `(${EDGE_SEEK})(${JSON.stringify(q === 'edge-after' ? '.ribbon li.after button' : '#sound')})` }, { settle: 10000 }];
  if (q.startsWith('stop-')) {
    const k = +q.slice(5);
    // a stop past the end of the page is skipped (the report marks it so)
    return [{ wait: 6500 }, { eval: `(() => { const y = ${k} * innerHeight / 2; window.__past = y > document.documentElement.scrollHeight - innerHeight + 1; if (!window.__past) scrollTo(0, y); })()` }, { settle: 10000 }];   // design's settle: until frames stop changing, up to 10 s (HD3: at 3 s the camera had not arrived)
  }
  const sel = q === 'doors' ? '#doors' : q === 'pieces' ? '#pieces' : q === 'pieces-end' ? '#pieces' : null;
  if (sel) return [{ wait: 6500 }, { eval: `document.querySelector('${sel}').scrollIntoView(${q === 'pieces-end' ? '{ block: "end" }' : ''})` }, { wait: 3500 }];
  if (q.startsWith('dsample-')) {   // the way into the samples by its place, not its English name (the Spanish page, 2026-11-28)
    const n = +q.slice(8), at = (sel) => `(() => { const b = ${sel}; if (!b) return null; const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`;
    const steps = [{ wait: 4500 }, { clickAt: at("document.querySelector('#ribbon li.after button')") }, { wait: 1200 }];
    for (let k = 1; k < n; k++) steps.push({ clickAt: at("document.querySelector('button.sp-next')") }, { wait: 900 });
    return [...steps, { wait: 5000 }];
  }
  // a reader's small scroll after the samples open: -20 px, -60 px and +20 px, as design's drift probe (HB1)
  { const m = q.match(/-drift(?:-(p?)(\d+))?$/); if (m) { const by = m[2] ? (m[1] ? 1 : -1) * +m[2] : -20; return [{ wait: 10000 }, { eval: `scrollBy(0, ${by})` }, { wait: 1500 }]; } }
  return [{ wait: q.includes('after-') ? 10000 : q ? 8500 : 4500 }];   // a sample other than the first is swapped in after the line is ready
};
export const queryOf = (q) => (q === 'doors' || q === 'pieces' || q === 'pieces-end' ? '#at=sky' : q.startsWith('stop-') || q.startsWith('dsample-') || q.startsWith('edge-') ? '' : q.replace(/-drift.*$/, ''));
export const jobName = (pre, w, q) => `${pre}-${w}-${(q.replace('#at=', '') || 'start')}`;

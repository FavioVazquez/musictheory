// Writes tools/samples-check.json: each of the model's ten samples opened by its deep link (#at=after-N) at 1440 and on
// a 390 px phone (owner, 2026-11-25: samples 8 and 9 showed a blank strip, and no check looked at them). Then:
//   node tools/samples-check.mjs && SHOOT_GPU=1 bash tools/shoot.sh $PWD/shots/samples-check $PWD/tools/samples-check.json
//   python3 -I tools/samples-report.py shots/samples-check      (exit 1 if a readable sample's strip has too little of
//                                                                the model's ink right of the tracker bar, or the
//                                                                unreadable one's text is missing or starts under the bar)
import fs from 'node:fs';
import path from 'node:path';

const here = path.dirname(new URL(import.meta.url).pathname);
const geo = "(() => { const g = window.__geo || {}; const t = document.querySelector('.sample-text.on'); const r = t && t.getBoundingClientRect(); const L = document.querySelector('.samples .sp-n'); document.title = JSON.stringify({ ...g, label: L && L.textContent, text: r ? [r.left, r.top, r.right, r.bottom] : null }); })()";
const jobs = [];
for (const [w, h, mobile] of [[1440, 900], [390, 844, true]]) for (let n = 1; n <= 10; n++)
  jobs.push({ name: `smp-${w}-${n}`, w, h, mobile: !!mobile, query: `?debug#at=after-${n}`, steps: [{ wait: 9500 }, { eval: geo, wait: 10, shot: 'a' }] });
fs.writeFileSync(path.join(here, 'samples-check.json'), JSON.stringify(jobs, null, 1));
console.log(`samples-check.json: ${jobs.length} jobs`);

// Writes tools/taps.json: the real-tap check (design's QA of 0b9e3c6: on phones the ribbon took the tap meant for
// 'after 1909'; elementFromPoint alone did not catch it, because the check skipped controls with pointer-events none).
// Each job opens the page, taps a control with a real mouse at its centre and records what it did: 'after 1909' must
// open the model's samples at sample 1, on a 390 px phone and at 1440, from the page top and from 1899 (where the
// current year sits beside it). Then:
//   node tools/taps.mjs && bash tools/shoot.sh $PWD/shots/taps $PWD/tools/taps.json
//   node tools/taps.mjs --report shots/taps/report.json      (exit 1 if a tap missed its control or did nothing)
import fs from 'node:fs';
import path from 'node:path';

const here = path.dirname(new URL(import.meta.url).pathname);
if (process.argv[2] === '--report') {
  let bad = 0;
  for (const j of JSON.parse(fs.readFileSync(process.argv[3], 'utf8'))) {
    let r; try { r = JSON.parse(j.title); } catch { console.log(j.job, 'no result', (j.errors || []).join(' ')); bad++; continue; }
    const ok = r.before.top === 'button' && r.after.samplesOn && /^\D*\b1\b\D+\b10\b/.test(r.after.sampleN)   /* "Sample 1 of 10", "Muestra 1 de 10" */;
    console.log(`${j.job}: under the tap ${r.before.top}; after it the samples are ${r.after.samplesOn ? 'open' : 'closed'} (${r.after.sampleN}) ${ok ? 'ok' : 'FAIL'}`);
    if (!ok) bad++;
  }
  process.exit(bad ? 1 : 0);
}
const ready = "new Promise((r) => { const f = () => (document.documentElement.classList.contains('line-ready') ? r() : setTimeout(f, 100)); f(); })";
const btn = "document.querySelector('#ribbon li.after button')";
const centre = `(() => { const b = ${btn}; if (!b) return null; const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`;
const info = `({ samplesOn: !!document.querySelector('.samples.on'), sampleN: ((document.querySelector('.samples .sp-n') || {}).textContent || ''), top: (() => { const b = ${btn}; const r = b.getBoundingClientRect(); const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return t === b || b.contains(t) ? 'button' : (t.id || t.className || t.tagName); })() })`;
const jobs = [];
for (const [w, h, mobile] of [[390, 844, true], [1440, 900, false]]) for (const at of ['', '#at=1899']) jobs.push({
  name: `tap-after-${w}-${at ? at.slice(4) : 'start'}`, w, h, mobile, query: at,
  steps: [{ wait: 3000 }, { eval: ready, wait: 2500 }, { eval: `window.__b = ${info}` }, { clickAt: centre }, { wait: 3500 },
    { eval: `document.title = JSON.stringify({ before: window.__b, after: ${info} })` }, { shot: 'a' }],
});
fs.writeFileSync(path.join(here, 'taps.json'), JSON.stringify(jobs, null, 1));
console.log(`taps.json: ${jobs.length} jobs`);

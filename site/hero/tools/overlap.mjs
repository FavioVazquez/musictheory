// Writes tools/overlap.json: the overlap check (tools/overlap-check.js), text against text, at the sizes and states
// of tools/states.mjs. Text against lines is tools/lines.mjs. Run it with tools/shoot.sh like any plan, then read the result:
//   node tools/overlap.mjs && SHOOT_GPU=1 bash tools/shoot.sh $PWD/shots/overlap $PWD/tools/overlap.json
//   node tools/overlap.mjs --report shots/overlap/report.json      (exit 1 if any state has an overlap)
import fs from 'node:fs';
import path from 'node:path';
import { jobsFor, reach, queryOf, jobName } from './states.mjs';

const here = path.dirname(new URL(import.meta.url).pathname);
if (process.argv[2] === '--report') {
  const rep = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
  let bad = 0;
  for (const j of rep) {
    let r; try { r = JSON.parse(j.title); } catch { console.log(j.job, 'no result', (j.errors || []).join(' ')); bad++; continue; }
    console.log(`${j.job}: ${r.boxes} boxes, ${r.hits.length} overlaps`); for (const h of r.hits) console.log('   ', h);
    bad += r.hits.length;
  }
  process.exit(bad ? 1 : 0);
}
const check = fs.readFileSync(path.join(here, 'overlap-check.js'), 'utf8');
const jobs = [];
for (const { q, w, h, mobile } of jobsFor({ stops: false })) jobs.push({
  name: jobName('ov', w, q), w, h, mobile, query: queryOf(q),
  steps: [...reach(q), { eval: `document.title = ${check.trim()}`, wait: 50 }],
});
fs.writeFileSync(path.join(here, 'overlap.json'), JSON.stringify(jobs, null, 1));
console.log(`overlap.json: ${jobs.length} jobs`);

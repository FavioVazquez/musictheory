// Writes tools/lines.json: the text-against-lines check (tools/line-check.js), and in the same capture the text-on-text
// check (tools/overlap-check.js), at every state and size of tools/states.mjs. Each state is shot with its text hidden ('hid') and shown ('txt'); the report fails any text box
// with line pixels under it (frame borders, rules, staff lines, notes, the double bar):
//   node tools/lines.mjs && SHOOT_GPU=1 bash tools/shoot.sh $PWD/shots/lines $PWD/tools/lines.json
//   python3 -I tools/lines-report.py shots/lines            (exit 1 if any text box sits on a line)
import fs from 'node:fs';
import path from 'node:path';
import { jobsFor, reach, queryOf, jobName, SIZES_320 } from './states.mjs';

const here = path.dirname(new URL(import.meta.url).pathname);
const src = fs.readFileSync(path.join(here, 'line-check.js'), 'utf8'), ov = fs.readFileSync(path.join(here, 'overlap-check.js'), 'utf8').trim();
const only = process.argv[2] ? new RegExp(process.argv[2]) : null;
const jobs = [];
// LINES_SIZES=360x740,375x667: a plan at other phone sizes (their #at states, no stops); LINES_320=1: the 320 plan
const extra = process.env.LINES_SIZES ? process.env.LINES_SIZES.split(',').map((d) => [...d.split('x').map(Number), true]) : null;
for (const { q, w, h, mobile } of jobsFor(extra ? { sizes: extra } : process.env.LINES_320 ? { sizes: SIZES_320 } : {})) {
  const name = jobName('ln', w, q); if (only && !only.test(name)) continue;
  jobs.push({ name, w, h, mobile, dpr: mobile ? 2 : 1, query: `?debug${queryOf(q)}`, steps: [
    ...reach(q), { wait: 800 }, { eval: `window.__ov = ${ov}` }, /* a settling wait of its own: a deep link still landing once put the doors in a 1750 overlap snapshot */ { eval: `${src}\n;window.__lcStep('mark')` }, { eval: "window.__lcStep('hide')" }, { wait: 120, shot: 'hid' },
    { eval: "window.__lcStep('show')" }, { wait: 800, shot: 'txt' }, { eval: 'document.title = window.__past ? JSON.stringify({ skip: true }) : JSON.stringify({ ...window.__lc, ov: JSON.parse(window.__ov) })' }] });
}
fs.writeFileSync(path.join(here, 'lines.json'), JSON.stringify(jobs, null, 1));
console.log(`lines.json: ${jobs.length} jobs`);

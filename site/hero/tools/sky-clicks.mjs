// Writes tools/sky-clicks.json: the stars check (owner, 2026-11-25: "when I click on most of the pieces nothing
// happens"). At the full sky, 20 random stars (seeded) are clicked with a real mouse at 1440 and on a 390 px phone, sound
// off at first; after each click the page records what answered (a star that plays, or a silent star's card) and the
// level leaving the sound bus, against the level just before the click (a star 'sounds' above 3x that and above
// 1e-3). Then:
//   node tools/sky-clicks.mjs && SHOOT_GPU=1 bash tools/shoot.sh $PWD/shots/sky-clicks $PWD/tools/sky-clicks.json
//   node tools/sky-clicks.mjs --report shots/sky-clicks/report.json     (exit 1 if a click went unanswered, or a
//                                                                       star that plays stayed silent)
import fs from 'node:fs';
import path from 'node:path';

const here = path.dirname(new URL(import.meta.url).pathname);
if (process.argv[2] === '--report') {
  let bad = 0;
  for (const j of JSON.parse(fs.readFileSync(process.argv[3], 'utf8'))) {
    let r; try { r = JSON.parse(j.title); } catch { console.log(j.job, 'no result', (j.errors || []).join(' ')); bad++; continue; }
    console.log(j.job); for (const c of r.filter((c) => typeof c.lonely === 'string')) console.log('   ', c.lonely);
    r = r.filter((c) => typeof c.lonely !== 'string');
    const play = r.filter((c) => c.kind === 'play'), card = r.filter((c) => c.kind === 'card'), none = r.filter((c) => !c.kind || c.kind === 'none'), silent = play.filter((c) => !(c.level > Math.max(1e-3, 3 * (c.base || 0))));
    console.log(`    ${r.length} clicks, ${play.length} played (${play.length - silent.length} with sound above silence), ${card.length} silent cards (${card.filter((c) => c.alt != null).length} offering a neighbour), ${none.length} unanswered`);
    for (const c of [...none, ...silent]) console.log('   ', JSON.stringify(c));
    bad += none.length + silent.length;
  }
  process.exit(bad ? 1 : 0);
}
// the bus level meter, defined here too so the same plan measures a build without the page's debug meter
const meter = "window.__level = window.__level || (() => { const o = window.MTSound && MTSound.output(); if (!o) return 0; if (!o.__an) { o.__an = o.context.createAnalyser(); o.connect(o.__an); } const a = new Float32Array(o.__an.fftSize); o.__an.getFloatTimeDomainData(a); let q = 0; for (const v of a) q += v * v; return Math.sqrt(q / a.length); })";
// a silent star with no star that plays within the click radius (where the card must answer), if the map has one
const lonely = `(() => { const s = window.__sky, R = matchMedia('(pointer: coarse)').matches ? 44 : 22; for (let i = 0; i < s.pts.n; i++) { if (s.names.plays[i]) continue; const [px, py] = s.starXY(i); if (px < 20 || py < 90 || px > innerWidth - 20 || py > innerHeight - 90) continue; const el = document.elementFromPoint(px, py); if (el && el.closest('a, button, .sky-tip, .sky-copy, .bar')) continue; if (s.near && !s.near(px, py, R, (j) => s.names.plays[j])) { window.__target = { i, plays: false, lonely: true }; return [px, py]; } } (window.__clicks = window.__clicks || []).push({ lonely: 'none: every silent star has one that plays within the radius' }); return null; })()`;
const ready = "new Promise((r) => { const f = () => (window.__sky && window.__sky.names && window.__sky.k > 0.9 ? r() : setTimeout(f, 100)); f(); })";
// star k of 20: a seeded random index whose point lies inside the map and clear of the copy and the bars
const pick = (k) => `(() => { const s = window.__sky; let x = ${(k + 1) * 2654435761 % 4294967296} >>> 0; const rnd = () => ((x = (x * 1664525 + 1013904223) >>> 0) / 4294967296);
  for (let t = 0; t < 400; t++) { const i = Math.floor(rnd() * s.pts.n), [px, py] = s.starXY(i); const el = document.elementFromPoint(px, py); if (px < 20 || py < 90 || px > innerWidth - 20 || py > innerHeight - 90 || (el && el.closest('a, button, .sky-tip, .sky-copy, .bar'))) continue; window.__target = { i, plays: !!s.names.plays[i] }; return [px, py]; } return null; })()`;
// the loudest level over 1.2 s after the click (the piano's samples load on the first one); then the sound is hushed,
// so the next click is measured from silence
const rec = "new Promise((res) => { let l = 0, n = 0; const t = setInterval(() => { l = Math.max(l, window.__level ? window.__level() : 0); if (++n >= 24) { clearInterval(t); if (window.__target) (window.__clicks = window.__clicks || []).push({ ...window.__target, ...(window.__skyLast || {}), level: +l.toFixed(5), base: +(window.__base || 0).toFixed(5) }); window.__target = null; window.__skyLast = null; if (window.__sound && window.__sound.hush) window.__sound.hush(0.02); res(); } }, 50); })";
const jobs = [];
for (const [w, h, mobile] of [[1440, 900], [390, 844, true]]) {
  const steps = [{ wait: 8500 }, { eval: ready, wait: 1500 }, { eval: meter + '; window.__clicks = []' }];
  const base = "new Promise((res) => { let l = 0, n = 0; const t = setInterval(() => { l = Math.max(l, window.__level()); if (++n >= 6) { clearInterval(t); window.__base = l; res(); } }, 50); })";
  for (let k = 0; k < 20; k++) steps.push({ eval: base, wait: 200 }, { clickAt: pick(k), wait: 10 }, { eval: rec, wait: 100 }, ...(k === 3 ? [{ wait: 10, shot: 'click' }] : []));
  // the card: a lonely silent star, then its 'hear the nearest that plays' button
  steps.push({ eval: base, wait: 200 }, { clickAt: lonely, wait: 10 }, { eval: rec, wait: 100 }, { wait: 10, shot: 'card' }, { clickAt: "(() => { const b = document.querySelector('.sky-tip .talt'); if (!b) return null; const r = b.getBoundingClientRect(); window.__target = { via: 'card' }; return [r.left + r.width / 2, r.top + r.height / 2]; })()", wait: 200 }, { eval: rec, wait: 100 });
  steps.push({ eval: 'document.title = JSON.stringify(window.__clicks)' });
  jobs.push({ name: `sky-${w}`, w, h, mobile: !!mobile, query: '?debug#at=sky', steps });
}
fs.writeFileSync(path.join(here, 'sky-clicks.json'), JSON.stringify(jobs, null, 1));
console.log(`sky-clicks.json: ${jobs.length} jobs`);

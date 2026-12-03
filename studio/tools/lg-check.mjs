// lg-check.mjs: the ListeningGuide player in a built modules demo (studio modules --demo): what each guide draws,
// then one guide played for a few seconds, then Degrees and Tap on a copy of a spec with keys and a quiz added.
// usage: node lg-check.mjs <chrome> <demo base url> <screenshot dir>
import { chromium } from 'playwright-core';
const [exe, base, shots] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(1500);
const info = await p.evaluate(() => [...document.querySelectorAll('.sm-lg')].map(g => ({ title: g.querySelector('.sm-lg-title')?.textContent, ring: g.querySelector('.sm-lg-ring-l')?.textContent,
  notes: g.querySelectorAll('.sm-lg-staff .nh').length, secs: g.querySelectorAll('.sm-lg-staff .sec').length, ticks: g.querySelectorAll('.sm-lg-staff .tick').length,
  ovl: g.querySelector('.sm-lg-ovl')?.innerText || null, form: g.querySelectorAll('.sm-lg-seg').length })));
const gs = await p.$$('.sm-lg');
const k = Math.max(0, info.findIndex(x => x.notes > 0));
const g = gs[k];
await g.scrollIntoViewIfNeeded();
await (await g.$('.sm-lg-ring')).click(); await p.waitForTimeout(6000);
const after = await g.evaluate(el => ({ ring: el.querySelector('.sm-lg-ring-l').textContent, time: el.querySelector('.sm-lg-time').textContent,
  on: el.querySelectorAll('.sm-lg-staff .nh.on').length, done: el.querySelectorAll('.sm-lg-staff .nh.done').length, cur: el.querySelector('.sm-lg-seg[aria-current]')?.textContent || null }));
await g.screenshot({ path: shots + '/lg-playing.png' });
await (await g.$('.sm-lg-ring')).click();
// a record without a synced score
const u = gs[info.findIndex(x => x.notes === 0)];
if (u) { await u.scrollIntoViewIfNeeded(); await u.screenshot({ path: shots + '/lg-unsynced.png' }); }
// Degrees and Tap: the guide's own spec, with keys and a quiz added (the demo keeps its specs in window.__lgSpecs)
const extra = await p.evaluate(async (k) => {
  const specs = (window.__guides || []).map(g => g.spec);
  const s = specs.find(x => x.score && x.score.notes && x.score.notes.length);
  if (!s) return { note: 'no spec with notes exposed by the demo', n: specs.length };
  const spec = JSON.parse(JSON.stringify(s));
  spec.id += '-check'; spec.score.keys = [[0, 'Ab', 'major']];
  const on = spec.score.notes.map(n => n[1]); spec.quiz = { prompt_html: 'Tap on each off-beat accent.', targets: on.slice(8, 14), tolerance_ms: 150, label: 'Tap' };
  const host = document.createElement('div'); host.id = 'lg-check'; document.querySelector('main').prepend(host);
  const G = new StudioModules.ListeningGuide(host, spec);
  const btns = [...host.querySelectorAll('.sm-lg-ovl button')].map(x => x.textContent);
  host.querySelector('.sm-lg-ovl button').click();  // Degrees
  G.seek(on[10] + 20); await new Promise(r => setTimeout(r, 300));
  const deg = host.querySelector('.sm-lg-staff .deg')?.textContent || null;
  host.querySelectorAll('.sm-lg-ovl button')[1].click();  // Tap
  G.quiz.taps = [on[8] + 40, on[9] + 400, on[11] - 60]; G._reveal();
  return { btns, deg, result: host.querySelector('.sm-lg-q-result').textContent, quizHidden: host.querySelector('.sm-lg-quiz').hidden,
    accents: host.querySelectorAll('.sm-lg-q-svg .acc').length, hits: host.querySelectorAll('.sm-lg-q-svg .acc.hit').length, taps: host.querySelectorAll('.sm-lg-q-svg .tap').length };
}, k);
const c = await p.$('#lg-check'); if (c) { await c.scrollIntoViewIfNeeded(); await c.screenshot({ path: shots + '/lg-degrees-tap.png' }); }
console.log(JSON.stringify({ info, after, extra, errs }, null, 1));
await b.close();

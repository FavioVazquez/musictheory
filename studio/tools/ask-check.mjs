// ask-check.mjs: listening moments that ask before they tell (listening-guide/1 annotations[].ask_html) in a modules
// demo: the answer is hidden at first, shown by "Show", and shown once the playhead passes the moment.
// usage: node ask-check.mjs <chrome> <demo base url>
import { chromium } from 'playwright-core';
const [exe, base] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe });
const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(800);
const r = await p.evaluate(async () => {
  const spec = JSON.parse(JSON.stringify(window.__guides[0].spec));
  const ms = spec.annotations.filter(a => (a.kind || 'moment') !== 'section');
  ms[1].ask_html = 'Two beats or three?'; ms[2].ask_html = 'Where is the tune?';
  spec.id += '-ask';
  const host = document.createElement('div'); document.querySelector('main').prepend(host);
  const G = new StudioModules.ListeningGuide(host, spec);
  const ans = () => [...host.querySelectorAll('.sm-lg-ans')].map(e => !e.hidden);
  const before = ans();
  host.querySelector('.sm-lg-list .sm-lg-show').click(); await new Promise(r => setTimeout(r, 50));
  const afterShow = ans();
  G.seek(ms[2].t_ms + 500); await new Promise(r => setTimeout(r, 50));
  const afterSeek = ans();
  return { asks: host.querySelectorAll('.sm-lg-list .sm-lg-ask').length, before, afterShow, afterSeek, shows_left: host.querySelectorAll('.sm-lg-list .sm-lg-show').length };
});
console.log(JSON.stringify({ ...r, errors: errs }));
await b.close();

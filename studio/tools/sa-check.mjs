// sa-check.mjs: CC BY-SA renders show their label and credit where they are shown or played: an atlas drawer for a
// Slave Songs piece, and the showcase piece pages of Roll, Jordan, Roll and T'amo mia vita.
// usage: node sa-check.mjs <chrome> <base url>
import { chromium } from 'playwright-core';
const [exe, base] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe });
const p = await b.newPage({ viewport: { width: 1440, height: 900 } }); const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(base + 'atlas/index.html', { waitUntil: 'load' }); await p.waitForTimeout(1500);
const atlas = await p.evaluate(async () => {
  const D = window.__atlasDebug; D.S.heard = false; D.redraw();
  const rows = [...document.querySelectorAll('.listview tbody tr')];
  return { ok: !!D };
});
await p.fill('.search input', 'Roll'); await p.waitForTimeout(600);
await p.click('.zoom button:text-is("List")'); await p.waitForTimeout(500);
const row = await p.evaluate(() => { const r = [...document.querySelectorAll('.listview tbody tr')].find(x => /Slave Songs/.test(x.innerText)); return r ? r.innerText.replace(/\s+/g, ' ') : null; });
if (row) { await p.click('.listview tbody tr:has-text("Slave Songs")'); await p.waitForSelector('.drawer:not([hidden]) .sa-line'); }
const drawer = row ? await p.evaluate(() => document.querySelector('.drawer .sa-line').innerText) : null;
const out = { atlas_row: row, atlas_drawer: drawer };
for (const id of ['slave-songs', 'monteverdi-tamo-mia-vita']) {
  await p.goto(base + 'showcase/index.html#/p/' + id, { waitUntil: 'load' }); await p.waitForTimeout(1500);
  out[id] = await p.evaluate(() => [...document.querySelectorAll('.sa-line')].map(e => e.innerText).slice(0, 2));
}
await p.goto(base + 'experiment/index.html', { waitUntil: 'load' }); await p.waitForTimeout(800);
out.experiment_options = await p.evaluate(() => [...document.querySelectorAll('.col-h select option')].map(o => o.textContent).filter(t => /BY-SA/.test(t)));
console.log(JSON.stringify({ ...out, errors: errs }, null, 1));
await b.close();

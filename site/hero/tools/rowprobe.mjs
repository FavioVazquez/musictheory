// The plate's row (design's sheet of 095c6fd, 2026-11-28: at 768 x 1024 and 1024 x 768 the key hint sat on 1591's caption
// and the night's mono line ran through the sound dial). At every scroll stop k * H / 2 (k = 0..last) and at #at=1591,
// a visible sound control or key hint within 4 px of one of the plate's lines on the same row fails ROW-MEET. Where
// the control gives way to the plate (.plate-wide) or the hint has no room, the stop is listed, so a change at other
// sizes shows.
//   node tools/rowprobe.mjs <url> <chrome> <last stop> <W>x<H> ...
import puppeteer from 'puppeteer-core';
const [url, exe, lastS, ...sizes] = process.argv.slice(2);
const b = await puppeteer.launch({ executablePath: exe, headless: true, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader'] });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const read = () => {
  const seen = (e) => { if (!e) return null; for (let n = e; n && n !== document.documentElement; n = n.parentElement) { const cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.05) return null; } const r = e.getBoundingClientRect(); return r.width ? [r.left, r.top, r.right, r.bottom] : null; };
  const text = (e) => { if (!seen(e)) return null; const g = document.createRange(); g.selectNodeContents(e); const r = [...g.getClientRects()].filter((x) => x.width > 0); return r.length ? [Math.min(...r.map((x) => x.left)), Math.min(...r.map((x) => x.top)), Math.max(...r.map((x) => x.right)), Math.max(...r.map((x) => x.bottom))] : null; };
  const plate = [...document.querySelectorAll('.now .year, .now .what span')].map((e) => ({ t: e.textContent.trim().slice(0, 30), b: text(e) })).filter((x) => x.b);   // by its text: the lines' block boxes run the plate's whole width
  return { plate, sound: seen(document.getElementById('sound')), hint: seen(document.getElementById('hint')), wide: !!document.querySelector('.sound-wrap.plate-wide'), noRoom: !!document.querySelector('.hint.no-room') };
};
let fails = 0;
for (const sz of sizes) {
  const [W, H] = sz.split('x').map(Number);
  const p = await b.newPage(); await p.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
  const hits = [], gave = [];
  const look = async (where) => { const m = await p.evaluate(read);
    for (const [k, o] of [['sound', m.sound], ['hint', m.hint]]) if (o) for (const l of m.plate) if (l.b[3] > o[1] && l.b[1] < o[3] && l.b[2] > o[0] - 4 && l.b[0] < o[2] + 4) hits.push(`${where} ROW-MEET ${k} [${o.map(Math.round)}] and '${l.t}' [${l.b.map(Math.round)}]`);
    if (m.wide || m.noRoom) gave.push(`${where}${m.wide ? ' sound' : ''}${m.noRoom ? ' hint' : ''}`); };
  await p.goto(url + '#at=1591', { waitUntil: 'networkidle0', timeout: 120000 }); await wait(5000); await look('#at=1591');
  await p.goto(url, { waitUntil: 'networkidle0', timeout: 120000 }); await wait(4500);
  for (let k = 0; k <= +lastS; k++) { await p.evaluate((y) => window.scrollTo(0, y), Math.round(k * H / 2)); await wait(1600); await look(`stop-${String(k).padStart(3, '0')}`); }
  fails += hits.length;
  console.log(`${sz}: ${hits.length} ROW-MEET; gives way at ${gave.length ? gave.join(', ') : 'none'}`); for (const h of hits) console.log('  ' + h);
  await p.close();
}
await b.close();
console.log(`rowprobe: ${fails} fail(s)`);

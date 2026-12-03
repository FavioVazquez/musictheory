// The Explore door's count of pieces that can be heard is the atlas's own (director, 2026-12-01: the door said "hear
// any of them", but only the openly licensed pieces play). Reads the built home pages (EN, ES) and the assembled
// site's atlas data, counts the atlas's playable pieces the way the atlas does (its play column), and fails when the
// door's number differs from that count or when the door still promises any piece.
//   node tools/doorcount.mjs <hero dist> <site root with explore/atlas-data.js>
import { readFileSync } from 'node:fs';
const [dist, site] = process.argv.slice(2);
const window = {};
new Function('window', readFileSync(`${site}/explore/atlas-data.js`, 'utf8'))(window);
const P = window.__ATLAS.points, M = window.__ATLAS.meta;
const lic = i => (P.lic_names || [])[(P.lic || [])[i]] || 'unclear';
let heard = 0;
for (let i = 0; i < P.n; i++) heard += P.play ? (P.play[i] === 1 ? 1 : 0) : (!M.public || lic(i) === 'open' ? 1 : 0);
let fails = 0;
for (const [lang, page, sep] of [['en', 'index.html', ','], ['es', 'es/index.html', '.']]) {
  const html = readFileSync(`${dist}/${page}`, 'utf8');
  const door = (html.match(/data-i18n="doors\.explore">([^<]*)</) || [])[1];
  const want = String(heard).replace(/\B(?=(\d{3})+(?!\d))/g, sep);
  const bad = !door ? 'no Explore door' : /hear any|cualquiera/i.test(door) ? 'promises any piece' : !door.includes(want) ? `no ${want}` : '';
  console.log(`${bad ? 'FAIL' : 'ok  '} DOOR-COUNT ${lang}: atlas ${heard} of ${P.n} can be heard; door "${door}"${bad ? ` (${bad})` : ''}`);
  if (bad) fails++;
}
console.log(`fails=${fails}`);
process.exit(fails ? 1 : 0);

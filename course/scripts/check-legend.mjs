// Q-READLEGEND (director 2026-11-29, ruling (c): the Reading music lessons' scores said "You don't need to read this.",
// which contradicts the track): on every Reading music page, EN and ES, in a browser with the shipped modules,
// - every guide spec with a score says legend "read" and carries no "Want to learn?" link (legend_more);
// - no guide's legend shows the listening lead (the catalogue's modules.guide.legend.lead in the page's language);
// - each scored guide's own legend (its tab opened, on a page with guide tabs) promises a tap (read_how[_nonames]) when
//   the guide has one and the tapless line (read_how_notap[_names]) when not: a tapless guide never says "tap".
//   node check-legend.mjs BASE PREFIX...     exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...prefixes] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
let bad = 0, n = 0;
const fail = (u, w) => { bad++; console.log(`FAIL ${u} Q-READLEGEND: ${w}`); };

const classifyInPage = () => {
  const T = k => (window.MT_I18N ? MT_I18N.t(k) : k);
  const KEYS = { lead: 'modules.guide.legend.lead', tap: 'modules.guide.legend.read_how', tap2: 'modules.guide.legend.read_how_nonames',
    notap: 'modules.guide.legend.read_how_notap', notap2: 'modules.guide.legend.read_how_notap_names' };
  const cat = Object.entries(KEYS).map(([c, k]) => [c, T(k).replace(/\s+/g, ' ').replace(/\{[^}]*\}/g, '').trim()])
    .filter(([, x]) => x && !x.startsWith('modules.'));
  const vis = e => {
    const r = e.getBoundingClientRect(); if (!r.width || !r.height) return false;
    for (let q = e; q && q !== document.body; q = q.parentElement) { const cs = getComputedStyle(q); if (cs.display === 'none' || cs.visibility === 'hidden') return false; }
    return true;
  };
  return [...document.querySelectorAll('.sm-lg-legend')].filter(vis).map(e => {
    const t = e.textContent.replace(/\s+/g, ' ');
    const m = cat.filter(([, x]) => t.includes(x)).sort((x, y) => y[1].length - x[1].length).map(x => x[0]);
    return { lead: m.includes('lead'), kind: (m.filter(c => c !== 'lead')[0] || '').replace(/2$/, '') };
  });
};

// Q-NOWLINE (design on ae02ae9, director 2026-11-29): before play, the shown guide's Now line (.sm-lg-now) says something
// (L4's Für Elise opened on an empty line: its "Before you play" cue sat at 0.215 s, leaving 96 px of blank paper)
const nowText = () => [...document.querySelectorAll('.sm-lg-now')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height; })
  .map(e => e.textContent.replace(/\s+/g, ' ').trim());

for (const pre of prefixes) {
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  await p.goto(`${base}${pre}/reading/`, { waitUntil: 'load' });
  const lessons = await p.evaluate(() => [...new Set([...document.querySelectorAll('a[href*="reading-"]')]
    .map(a => a.getAttribute('href').replace(/index\.html$/, '').replace(/^\.\.\//, '')))].filter(h => /^reading-\d/.test(h)));
  for (const l of lessons) {
    const u = `${pre}/${l}`;
    await p.goto(`${base}${u}`, { waitUntil: 'load' }); await p.waitForTimeout(1500);
    const specs = await p.evaluate(async () => {
      const idx = await (await fetch('specs/index.json')).json();
      return Promise.all((idx.guides || []).map(async g => {
        const s = await (await fetch('specs/' + g)).json();
        return { g, id: s.id, scored: !!(s.score && s.score.svg), legend: s.legend || null, more: !!s.legend_more, tap: !!(s.reading || {}).tap };
      }));
    });
    // a page with guide tabs shows one guide at a time: open each tab (data-sm-guide-tab is the spec's id) and class the
    // legend then shown against that spec
    const judge = [], emptyNow = [];
    const tabs = await p.$$('[data-sm-guide-tab]');
    if (tabs.length) {
      for (const tab of tabs) {
        const id = await tab.getAttribute('data-sm-guide-tab');
        await tab.click(); await p.waitForTimeout(500);
        const sp = specs.find(x => x.id === id); const lg = await p.evaluate(classifyInPage);
        if (sp && sp.scored) judge.push([sp, lg[0] || null]);
        const nw = await p.evaluate(nowText); if (sp && sp.scored && nw.length && !nw[0]) emptyNow.push(sp.g);
      }
    } else {
      const lg = await p.evaluate(classifyInPage);
      specs.filter(x => x.scored).forEach((sp, i) => judge.push([sp, lg[i] || null]));
      const nw = await p.evaluate(nowText); nw.forEach((t, i) => { if (!t) emptyNow.push((specs.filter(x => x.scored)[i] || {}).g || `guide ${i + 1}`); });
    }
    n++;
    const notRead = specs.filter(x => x.scored && x.legend !== 'read').map(x => x.g);
    const more = specs.filter(x => x.scored && x.more).map(x => x.g);
    const lead = judge.filter(([, lg]) => lg && lg.lead).length;
    const wrongTap = judge.filter(([sp, lg]) => lg && sp.tap && lg.kind !== 'tap').map(([sp, lg]) => `${sp.g}: ${lg.kind || 'no read line'}`);
    const wrongNotap = judge.filter(([sp, lg]) => lg && !sp.tap && lg.kind !== 'notap').map(([sp, lg]) => `${sp.g}: ${lg.kind || 'no read line'}`);
    const missing = judge.filter(([, lg]) => !lg).map(([sp]) => sp.g);
    if (notRead.length) fail(u, `scored guides without legend "read": ${notRead.join(', ')}`);
    if (more.length) fail(u, `"Want to learn?" link on the track's own page: ${more.join(', ')}`);
    if (lead) fail(u, `${lead} legend(s) show the listening lead`);
    if (wrongTap.length) fail(u, `guide(s) with tap whose legend does not say so: ${wrongTap.join(', ')}`);
    if (wrongNotap.length) fail(u, `tapless guide(s) whose legend promises a tap or none: ${wrongNotap.join(', ')}`);
    if (missing.length) fail(u, `scored guide(s) showing no legend: ${missing.join(', ')}`);
    if (emptyNow.length) fail(u, `Q-NOWLINE: the Now line is empty before play: ${emptyNow.join(', ')}`);
  }
  await p.close();
}
console.log(bad ? `Q-READLEGEND: ${bad} finding(s)` : `Q-READLEGEND: ${n} Reading music page(s), every scored guide's legend reads, none promises a tap it lacks`);
await b.close();
process.exit(bad ? 1 : 0);

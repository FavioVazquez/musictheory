// Q-I18N (owner 2026-11-28: every published page in English and Spanish; design's picker spec 53516e2): the browser
// half of the check, on a built tree served at BASE (the English pages at the root, the Spanish ones under es/).
//   node tools/i18n-check.mjs CHROME BASE CATALOGUE.json [OUT.json]
// CATALOGUE.json: {"en": {key: text}, "es": {key: text}} (tools/i18n_bundle.py check-table writes it).
// For each of the six pages, in each language, at 1440 and 390 and 320, as loaded and scrolled through:
// - L1 the page says its language (<html lang>) and names its twins in <head> (hreflang en, es, x-default), and the
//   twin names it back (reciprocal);
// - L2 the picker: a visible link to the other language, lang + hreflang set, that lands on the twin, keeps the hash,
//   with a target of at least 44 x 44 px; the current language marked aria-current where it is shown;
// - L3 no English on a Spanish page: no catalogue text whose Spanish differs (its longest literal run of 10+
//   characters between placeholders and tags) appears in the Spanish page's text or labels (aria-label, title, alt,
//   placeholder, aria-valuetext); quoted English that the Spanish text keeps (a title, a name) is not counted, since
//   such a run is in the Spanish catalogue text too.
const T = new URL('.', import.meta.url).pathname;
const { chromium } = await import(T + 'node_modules/playwright-core/index.mjs');
const fs = await import('node:fs');
const [exe, base, catFile, outFile] = process.argv.slice(2);
const CAT = JSON.parse(fs.readFileSync(catFile, 'utf8'));
const PAGES = ['index.html', 'story/index.html', 'showcase/index.html', 'model-samples/phase-one/index.html', 'experiment/index.html', 'atlas/index.html'];
const LANGS = ['en', 'es'];
const VPS = [[1440, { width: 1440, height: 900 }], [390, { width: 390, height: 844, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }],
  [320, { width: 320, height: 640, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }]];
// the English runs that must not appear on a Spanish page: per key whose Spanish differs, the longest literal run
const runOf = s => s.split(/\{\w+\}|<[^>]*>/).map(x => x.trim()).filter(x => x.length >= 10 && /[a-z]{3}/i.test(x)).sort((a, b) => b.length - a.length)[0];
const LEAK = [];
for (const [k, en] of Object.entries(CAT.en)) {
  const es = CAT.es[k]; if (es == null || es === en) continue;
  const r = runOf(en); if (!r || es.includes(r)) continue;
  // a key that is only a proper name ("United States") also names things in the data ("Slave Songs of the United States")
  if (r === en.trim() && k.startsWith('atlas.region.')) continue;
  LEAK.push([k, r]);
}
// L3b (Q-I18N-RENDER, director 2026-11-28, after design found "showcase" / "generated" chips and whole English sentences
// on Spanish pages that the 10-character runs above miss): a text node or label that IS an English catalogue text (3+
// characters, no placeholder or tag, its Spanish different), compared without case (CSS may set it in capitals)
const EXACT = new Map();
for (const [k, en] of Object.entries(CAT.en)) {
  const es = CAT.es[k]; if (es == null || /\{\w+\}|<[^>]*>/.test(en)) continue;
  const e = en.replace(/\s+/g, ' ').trim(), s = es.replace(/\s+/g, ' ').trim();
  if (e.length < 3 || !/[a-z]{3}/i.test(e) || e.toLowerCase() === s.toLowerCase()) continue;
  if (k.startsWith('atlas.region.')) continue;  // a place's name ("United States") also names things in the data ("Slave Songs of the United States")
  EXACT.set(e.toLowerCase(), k);
}
const res = [], rec = (id, w, ok, info) => { res.push({ id, w, ok: !!ok, info }); console.log(`${ok ? 'PASS' : 'FAIL'} ${w} ${id}${ok ? '' : '  ' + JSON.stringify(info).slice(0, 600)}`); };
const b = await chromium.launch({ executablePath: exe });
const urlOf = (lang, p) => base + (lang === 'en' ? '' : lang + '/') + p;
const heads = {};
for (const [w, vp] of VPS) for (const lang of LANGS) for (const p of PAGES) {
  const { width, height, ...rest } = vp;
  const ctx = await b.newContext({ viewport: { width, height }, ...rest }); const pg = await ctx.newPage();
  const errs = []; pg.on('pageerror', e => errs.push(String(e)));
  const r = await pg.goto(urlOf(lang, p) + '#i18n-check', { waitUntil: 'load' }).catch(e => null);
  if (!r || !r.ok()) { rec(`L1 ${lang}/${p}: the page exists`, w, false, r ? r.status() : 'no response'); await ctx.close(); continue; }
  await pg.waitForTimeout(2500);
  const head = await pg.evaluate(() => ({ lang: document.documentElement.getAttribute('lang'),
    alt: Object.fromEntries([...document.querySelectorAll('link[rel=alternate][hreflang]')].map(l => [l.hreflang, l.href])) }));
  heads[`${lang} ${p}`] = head;
  const want = LANGS.map(l => urlOf(l, p));
  rec(`L1 ${lang}/${p}: html lang ${lang}, hreflang en/es/x-default name the twins`, w,
    head.lang === lang && head.alt.en === want[0] && head.alt.es === want[1] && head.alt['x-default'] === want[0], head);
  const other = lang === 'en' ? 'es' : 'en';
  const pick = await pg.evaluate(o => {
    const vis = e => { const q = e.getBoundingClientRect(), cs = getComputedStyle(e); return q.width > 0 && q.height > 0 && cs.visibility !== 'hidden' && !e.closest('[hidden]'); };
    const links = [...document.querySelectorAll(`body a[hreflang="${o}"]`)].filter(vis);
    const cur = [...document.querySelectorAll('body [aria-current="true"][lang]')].filter(vis).map(e => e.getAttribute('lang'));
    return { n: links.length, cur, links: links.map(a => { const q = a.getBoundingClientRect(); return { href: a.href, lang: a.getAttribute('lang'), w: Math.round(q.width), h: Math.round(q.height), right: Math.round(q.right) }; }), vw: innerWidth };
  }, other);
  const twin = urlOf(other, p);
  const okLinks = pick.links.filter(l => l.href.split('#')[0] === twin && l.lang === other && l.w >= 44 && l.h >= 44 && l.right <= pick.vw + 1);
  rec(`L2 ${lang}/${p}: a visible ${other.toUpperCase()} link to the twin, lang/hreflang ${other}, 44 x 44, on screen, keeps the hash`, w,
    pick.n >= 1 && okLinks.length === pick.n && okLinks.every(l => l.href.endsWith('#i18n-check')), pick);
  if (pick.cur.length) rec(`L2 ${lang}/${p}: the current language marked (aria-current) is ${lang}`, w, pick.cur.every(x => x === lang), pick.cur);
  if (lang !== 'en') {
    await pg.evaluate(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += 700) { scrollTo(0, y); await new Promise(r => setTimeout(r, 100)); } scrollTo(0, 0); });
    await pg.waitForTimeout(600);
    const text = await pg.evaluate(() => {
      const out = [document.title];
      for (const e of document.querySelectorAll('body *')) {
        if (e.closest('script,style,template')) continue;
        for (const a of ['aria-label', 'title', 'alt', 'placeholder', 'aria-valuetext', 'aria-description']) if (e.hasAttribute(a)) out.push(e.getAttribute(a));
      }
      out.push(document.body.innerText);
      return out.join('\n').replace(/\s+/g, ' ');
    });
    const hits = LEAK.filter(([, r]) => text.includes(r.replace(/\s+/g, ' ')));
    rec(`L3 ${lang}/${p}: no English catalogue text on the page (${LEAK.length} English runs looked for)`, w, !hits.length, hits.slice(0, 8));
    // L3b: every fold and record tab opened, then every visible text node and label against the English texts
    await pg.evaluate(() => { document.querySelectorAll('details').forEach(d => { d.open = true; }); });
    for (const tab of await pg.$$('.cg-tab, [role=tab]')) { await tab.click().catch(() => {}); await pg.waitForTimeout(150); }
    await pg.waitForTimeout(400);
    const nodes = await pg.evaluate(() => {
      const out = [], vis = e => e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
      const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = tw.nextNode(); n; n = tw.nextNode()) {
        const e = n.parentElement; if (!e || e.closest('script,style,template') || !vis(e)) continue;
        const s = n.nodeValue.replace(/\s+/g, ' ').trim(); if (s) out.push(s);
      }
      for (const e of document.querySelectorAll('body [aria-label], body [title], body [alt], body [placeholder]'))
        for (const a of ['aria-label', 'title', 'alt', 'placeholder']) if (e.hasAttribute(a)) out.push(e.getAttribute(a).replace(/\s+/g, ' ').trim());
      return out;
    });
    const exact = [...new Set(nodes.filter(s => EXACT.has(s.toLowerCase())))].map(s => [EXACT.get(s.toLowerCase()), s]);
    rec(`L3b ${lang}/${p}: no text or label is an English catalogue text, folds and tabs open (${EXACT.size} English texts)`, w, !exact.length, exact.slice(0, 10));
  }
  rec(`L0 ${lang}/${p}: no page error`, w, !errs.length, errs.slice(0, 3));
  await ctx.close();
}
// reciprocity: each twin names the other (read once at 1440 above)
for (const p of PAGES) {
  const a = heads[`en ${p}`], e = heads[`es ${p}`];
  if (a && e) rec(`L1 ${p}: the twins name each other`, 'all', a.alt.es === urlOf('es', p) && e.alt.en === urlOf('en', p), { en: a.alt, es: e.alt });
}
await b.close();
const fails = res.filter(r => !r.ok).length;
console.log(`${res.length - fails} of ${res.length} pass`);
if (outFile) fs.writeFileSync(outFile, JSON.stringify(res, null, 1));
process.exit(fails ? 1 : 0);

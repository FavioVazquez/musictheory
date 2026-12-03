// Listen chapter checks the owner asked for (design lane, 2026-11-24, after "the notes end way after the text" and
// "the timeline in the first one is almost empty"). For every chapter page at 1440 x 900:
//  (a) OVERHANG: per scene (h3.scene-h up to the next) and per section (.blk), how far margin items (sidenotes .sn,
//      margin figures .mg / .mg-float, their lists .sn-m) run below the last line of the main text. Fails above 160 px
//      or 25% of the scene's text height, whichever is larger.
//      EMPTY: on the full page, stretches of more than 480 px in the main column with no visible content (fails), and in
//      the margin column (reported only: an empty margin below the story is normal).
//  (b) TIMELINE: the cover's year strip (.cv-years .yr) and the turning points (#turning, .tp): event count, span and
//      the largest empty gap as a share of the span. Fails under max(5, 60% of the pilot's count) events, or a gap over
//      max(50%, the pilot's gap + 15 points). The pilot itself is held to the floor (5 events, 50%).
//  (c) PARITY: per chapter, counts of the pilot's elements (sections, scenes, guided recordings, figures, sidenotes,
//      meanwhile items, key works, sources), listed against the pilot so missing or thin parts show.
//  (e) AIDS (spec 3.4): per scene, the visual aids and interactives (sm-* modules, guided players, inline play
//      buttons, figures with hotspots); fails when a scene has none, when fewer than one scene in three has an
//      interactive, or when the chapter has fewer than 3 interactives (players don't count). The longest stretch of the page with no aid or
//      playable clip fails above 1,800 px (two screens).
//  (d) FRAMES: 12 viewport frames evenly down the whole page (PNG) for the jury's full-scroll look at a long chapter.
//   CHROME_PATH=<chromium> [CONTEXT=<slug>,...] node design/scripts/chapter-check.mjs <course-root-url> <outdir> <pilot-slug> <slug> [<slug> ...]
//   CONTEXT names context chapters (no music of their own period): #listen, #band and recordings parity are exempt.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [root, out, pilot, ...slugs] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--use-angle=gl-egl', '--enable-gpu'] });
const sleep = (n) => new Promise((r) => setTimeout(r, n));
const all = [pilot, ...slugs.filter((s) => s !== pilot)];
const report = {};
for (const slug of all) {
  const p = await browser.newPage(); await p.setViewport({ width: 1440, height: 900 });
  await p.goto(root + slug + '/index.html', { waitUntil: 'networkidle0', timeout: 120000 });
  // load lazy images and modules: walk the page once
  const H = await p.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < H; y += 700) { await p.evaluate((yy) => scrollTo(0, yy), y); await sleep(120); }
  await p.evaluate(() => scrollTo(0, 0)); await sleep(800);
  const r = await p.evaluate(() => {
    const abs = (e) => { const b = e.getBoundingClientRect(); return { t: b.top + scrollY, b: b.bottom + scrollY, l: b.left, r: b.right, h: b.height }; };
    const vis = (e) => { const s = getComputedStyle(e); const b = e.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && b.height > 0 && b.width > 0; };
    const marginSel = '.sn, .mg, .mg-float, aside, .sn-m';
    // (a) overhang per scene
    const AID = '[class^="sm-"], [class*=" sm-"], .lg, [data-module], audio, video, button[aria-label*="Play" i], button.play, .pbtn, .demo, [class*=hotspot], figure.vis, button.hear, aside.ask, aside.choose, section.demo, showtime-xray, iframe[src*="-live.html"], iframe[src*="-figure.html"]';
    // the course's interim aids (course 06971bc text.md tokens: {{visual}} figure.vis, {{hear}}, {{ask}}, {{choose}}, {{demo}}) count until the studio's sm-* kit lands
    // spec 3.5 §12: a LiveFigure always counts as an interactive; an XRay only with its pads on (data-pads)
    const INTER = '[class*="sm-abtoggle"], [class*="sm-spotit"], [class*="sm-hotspots"], [class*=quiz], [class*=tap], figure.vis-ab, aside.ask, aside.choose, section.demo.in-scene, [class*="sm-livefig"], iframe[src*="-figure.html"], [class*="sm-xray"][data-pads]';
    const scenes = []; const hs = [...document.querySelectorAll('h3.scene-h')];
    for (let i = 0; i < hs.length; i++) {
      const h = hs[i], next = hs[i + 1]; const items = []; let n = h.nextElementSibling;
      while (n && n !== next && !(n.matches && n.matches('h3.scene-h'))) { items.push(n); n = n.nextElementSibling; }
      const text = items.filter((e) => e.matches('p, ul:not(.sn-m), ol, blockquote') && vis(e));
      if (!text.length) continue;
      const tb = Math.max(...text.map((e) => abs(e).b)), tt = abs(h).t;
      const marg = items.flatMap((e) => [...(e.matches(marginSel) ? [e] : []), ...e.querySelectorAll(marginSel)]).filter((e) => vis(e) && abs(e).l > text[0].getBoundingClientRect().right - 4);
      const mb = marg.length ? Math.max(...marg.map((e) => abs(e).b)) : tb;
      const over = Math.round(mb - tb), tol = Math.max(160, 0.25 * (tb - tt));
      const sAids = items.flatMap((e) => [...(e.matches(AID) ? [e] : []), ...e.querySelectorAll(AID)]).filter(vis).length;
      const sInter = items.flatMap((e) => [...(e.matches(INTER) ? [e] : []), ...e.querySelectorAll(INTER)]).filter(vis).length;
      scenes.push({ scene: h.textContent.trim().slice(0, 40), text_h: Math.round(tb - tt), overhang: over, tol: Math.round(tol), fail: over > tol, aids: sAids, interactives: sInter });
    }
    // per section: margin items past the section's last main-column element
    const sections = [...document.querySelectorAll('section.blk')].map((s) => {
      const main = [...s.querySelectorAll('.prose > p, .prose > ul:not(.sn-m), .blk-head, .m > p, table, .guide, .lg, [class*=player]')].filter(vis);
      const marg = [...s.querySelectorAll(marginSel)].filter(vis);
      if (!main.length || !marg.length) return null;
      const tb = Math.max(...main.map((e) => abs(e).b)), mb = Math.max(...marg.map((e) => abs(e).b));
      return { id: s.id, overhang: Math.round(mb - tb), fail: mb - tb > 240 };
    }).filter(Boolean);
    // (a') empty stretches per column on the full page
    const prose = document.querySelector('.prose'); const colR = prose ? prose.getBoundingClientRect().right : innerWidth * 0.6;
    const foot = document.querySelector('footer'); const end = foot ? abs(foot).t : document.documentElement.scrollHeight;
    const start = (document.querySelector('section.cover') ? abs(document.querySelector('section.cover')).b : 0);
    const leaves = [...document.querySelectorAll('p, li, h2, h3, figure, img, svg, canvas, table, button, .sn, audio, video, dt, dd, td, th, blockquote, figcaption')].filter((e) => vis(e) && !e.closest('header, footer, nav, .rail-scenes, [class*=rail]'));
    const gaps = (inCol) => { const iv = leaves.map(abs).filter(inCol).filter((b) => b.b > start && b.t < end).map((b) => [Math.max(b.t, start), Math.min(b.b, end)]).sort((a, b) => a[0] - b[0]); const g = []; let cur = start; for (const [t, b] of iv) { if (t - cur > 480) g.push([Math.round(cur), Math.round(t)]); cur = Math.max(cur, b); } if (end - cur > 480) g.push([Math.round(cur), Math.round(end)]); return g; };
    const mainGaps = gaps((b) => b.l < colR - 40), margGaps = gaps((b) => b.l >= colR - 4);
    // (b) timelines
    const yrs = [...document.querySelectorAll('.cv-years .yr')].map((e) => +(e.textContent.match(/1[5-9]\d\d/) || [0])[0]).filter(Boolean).sort((a, b) => a - b);
    const tps = [...document.querySelectorAll('#turning .tp, #turning li, #turning [class*=tp]')].filter(vis).map((e) => +(e.textContent.match(/1[5-9]\d\d/) || [0])[0]).filter(Boolean).sort((a, b) => a - b);
    const density = (ys) => { if (ys.length < 2) return { n: ys.length, span: 0, maxgap: 1, fail: true }; const span = ys[ys.length - 1] - ys[0] || 1; let mg = 0; for (let i = 1; i < ys.length; i++) mg = Math.max(mg, ys[i] - ys[i - 1]); return { n: ys.length, from: ys[0], to: ys[ys.length - 1], maxgap: +(mg / span).toFixed(2), fail: ys.length < 5 || mg / span > 0.35 }; };
    // (c) parity counts
    const count = (sel) => [...document.querySelectorAll(sel)].filter(vis).length;
    const parity = { sections: [...document.querySelectorAll('section.blk')].map((s) => s.id).join(' '), scenes: count('h3.scene-h'), recordings: count('#listen [role=tab], #listen .rec-tab, #listen button[aria-controls]'), figures: count('figure'), sidenotes: count('.sn'), key_works: count('#key-works li, #key-works .kw'), sources: count('#sources li, #sources tr'), words: (document.querySelector('main') || document.body).innerText.split(/\s+/).length, height: document.documentElement.scrollHeight };
    const aidY = [...document.querySelectorAll(AID)].filter((e) => vis(e) && !e.closest('header, footer, nav')).map((e) => abs(e).t).sort((a, b) => a - b);
    // the aid-gap rule covers the reading matter, not the reference matter at the end (#sources: notes, glossary, credits)
    const refEl = document.querySelector('#sources'); const aidEnd = refEl ? Math.min(end, abs(refEl).t) : end;
    let aidGap = 0, aidGapAt = 0, prev = start; for (const y of [...aidY.filter((y) => y > start && y < aidEnd), aidEnd]) { if (y - prev > aidGap) { aidGap = y - prev; aidGapAt = prev; } prev = Math.max(prev, y); }
    const interTotal = [...document.querySelectorAll(INTER)].filter((e) => vis(e) && !e.closest('header, footer, nav')).length;
    return { scenes, sections, mainGaps, margGaps, cover_years: density(yrs), turning: density(tps), parity, interactives_total: interTotal, aids_total: aidY.length, aid_gap: { px: Math.round(aidGap), at: Math.round(aidGapAt) } };
  });
  // (d) 12 frames down the page
  const H2 = await p.evaluate(() => document.documentElement.scrollHeight);
  for (let i = 0; i < 12; i++) { const y = Math.round((H2 - 900) * i / 11); await p.evaluate((yy) => scrollTo(0, yy), y); await sleep(500); await p.screenshot({ path: `${out}/${slug}-f${String(i + 1).padStart(2, '0')}.png` }); }
  report[slug] = r; await p.close();
}
await browser.close();
const P = report[pilot].parity;
const tl = (name, d, pd, isPilot) => { if (!d.n) return [`${name}: none`]; const minN = isPilot ? 5 : Math.max(5, Math.round(0.6 * (pd.n || 0))); const maxG = isPilot ? 0.5 : Math.max(0.5, (pd.maxgap || 0) + 0.15); return d.n < minN || d.maxgap > maxG ? [`${name} thin: ${d.n} events (needs ${minN}), largest gap ${Math.round(d.maxgap * 100)}% of ${d.from}-${d.to} (limit ${Math.round(maxG * 100)}%)`] : []; };
for (const [slug, r] of Object.entries(report)) {
  // A context chapter (CONTEXT=slug,slug: one that plays no music of its own period, e.g. chapter 13 after the line)
  // has no records, so no #listen, no #band and no guided recordings; those three parity items are listed as exempt,
  // not failed (course request, 2026-11-25). Every other check still applies, the aids and interactives included.
  const ctx = (process.env.CONTEXT || '').split(',').includes(slug);
  const exemptK = ctx ? ['recordings'] : [], exemptS = ctx ? ['listen', 'band'] : [];
  const thin = Object.entries(r.parity).filter(([k, v]) => typeof v === 'number' && typeof P[k] === 'number' && P[k] > 0 && v < P[k] * 0.5 && !['height', ...exemptK].includes(k)).map(([k, v]) => `${k} ${v} vs pilot ${P[k]}`);
  const missing = P.sections.split(' ').filter((s) => s && !r.parity.sections.split(' ').includes(s) && !exemptS.includes(s));
  r.parity_vs_pilot = { missing_sections: missing, thin, ...(ctx ? { exempt: ['#listen', '#band', 'recordings'], context: true } : {}) };
  const fails = [...r.scenes.filter((s) => s.fail).map((s) => `overhang ${s.overhang}px in "${s.scene}"`), ...r.sections.filter((s) => s.fail).map((s) => `section #${s.id} margin runs ${s.overhang}px past its text`), ...r.mainGaps.map((g) => `main column empty ${g[1] - g[0]}px at y ${g[0]}`), ...tl('cover timeline', r.cover_years, report[pilot].cover_years, slug === pilot), ...tl('turning points', r.turning, report[pilot].turning, slug === pilot), ...missing.map((s) => `missing section #${s} (pilot has it)`), ...thin, ...r.scenes.filter((x) => !x.aids).map((x) => `no aid in scene "${x.scene}"`), ...(r.scenes.filter((x) => x.interactives).length < Math.ceil(r.scenes.length / 3) ? [`interactives in ${r.scenes.filter((x) => x.interactives).length} of ${r.scenes.length} scenes (needs one in three)`] : []), ...(r.interactives_total < 3 ? [`${r.interactives_total} interactives in the chapter (needs at least 3, players don't count)`] : []), ...(r.aid_gap.px > 1800 ? [`${r.aid_gap.px}px with no aid or clip from y ${r.aid_gap.at}`] : [])];
  r.fails = fails;
  console.log(`${slug}: ${fails.length ? 'FAIL ' + fails.join('; ') : 'PASS'}`);
}
fs.writeFileSync(`${out}/chapter-check.json`, JSON.stringify(report, null, 1));

// The two languages' checks (owner via director, 2026-11-28; design spec 2026-11-28-spec-language-picker.md), on a built
// dist served at <base> (its root page and es/index.html):
//   Q-I18N   both pages exist; html[lang]; the hreflang alternates en, es, x-default present on each and each other's
//            twin; og:locale and og:locale:alternate; at several states of the Spanish page no English string from the
//            table is left in its visible text, its aria-label/alt/title/placeholder or its meta (and no Spanish one on the
//            English page); the picker links land on the twin with the same hash, and the twin's link comes back.
//   Q-WIDTH320  at 320 and 390, in both languages: nothing in the bar (the open Menu sheet aside) past the screen, the
//            page no wider than the screen, every bar control at least 44 x 44 px.
//   Q-MENU   under 520 px: Menu opens the sheet (aria-expanded true, focus inside it), Escape closes it and focus goes
//            back to Menu, a tap outside closes it; the sheet holds the three doors in order and the picker last.
//   CHROME=<chromium> node tools/q-i18n.mjs <base url, e.g. http://127.0.0.1:8977/> [--static]     (exit 1 on any failure;
//   --static: the pages and their heads only, no browser)
// Sandbox off, inside a scope (tools/q-i18n.sh serves a dist and runs this).
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { chromium } from 'playwright-core';
import { reach, queryOf } from './states.mjs';

const here = path.dirname(new URL(import.meta.url).pathname);
const base = (process.argv[2] || 'http://127.0.0.1:8977/').replace(/\/?$/, '/');
const EN = JSON.parse(fs.readFileSync(path.join(here, '../src/i18n/en.json'), 'utf8')).strings;
const ES = JSON.parse(fs.readFileSync(path.join(here, '../src/i18n/es.json'), 'utf8')).strings;
const xdg = fs.mkdtempSync(path.join(os.tmpdir(), 'hero-xdg-')); process.on('exit', () => fs.rmSync(xdg, { recursive: true, force: true }));
const STATIC = process.argv.includes('--static');
const browser = STATIC ? null : await chromium.launch({ env: { ...process.env, DBUS_SESSION_BUS_ADDRESS: 'disabled:', XDG_CACHE_HOME: xdg }, executablePath: process.env.CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const fails = []; const fail = (s) => { fails.push(s); console.log('  FAIL', s); };
const PAGE = { en: base, es: `${base}es/` };

// the table's words as a page shows them: tags and entities gone, {vars} cut out (each fixed run checked on its own)
const plain = (s) => s.replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&[lr]saquo;/g, '').replace(/&[a-z]+;/g, '').replace(/\s+/g, ' ').trim();
const runs = (s) => plain(s).split(/\{\w+\}/).map((x) => x.trim().replace(/^[·,;:.\s]+|[·,;:\s]+$/g, '')).filter((x) => x.length >= 4);
// the strings of one language that the other must not show: those that differ between the tables
const leakSet = (from, to) => Object.keys(from).filter((k) => plain(from[k]).toLowerCase() !== plain(to[k] || '').toLowerCase()).flatMap((k) => runs(from[k]).filter((r) => !runs(to[k] || '').includes(r)).map((r) => [k, r]));
const LEAK = { es: leakSet(EN, ES), en: leakSet(ES, EN) };
// a run found as whole words ("Experiment" is not inside "Experimento")
const esc = (x) => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const has = (all, r) => new RegExp(`(?<![\\p{L}\\p{N}])${esc(r)}(?![\\p{L}\\p{N}])`, 'u').test(all);

const collect = `(() => {
  const out = [], vis = (e) => e && e.checkVisibility ? e.checkVisibility({ checkOpacity: false, checkVisibilityCSS: true }) : true;
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = w.nextNode(); n; n = w.nextNode()) { const t = n.nodeValue.replace(/\\s+/g, ' ').trim(); if (t && n.parentElement && !n.parentElement.closest('script,style,noscript,svg') && vis(n.parentElement)) out.push(t); }
  for (const e of document.querySelectorAll('[aria-label],[alt],[title],[placeholder],[aria-valuetext]')) { if (!vis(e) && !e.closest('[role=dialog]')) continue; for (const a of ['aria-label', 'alt', 'title', 'placeholder', 'aria-valuetext']) { const v = e.getAttribute(a); if (v) out.push(v); } }
  out.push(document.title); for (const m of document.querySelectorAll('meta[name=description],meta[property^="og:"]')) out.push(m.content || '');
  return out; })()`;

async function run(job) {
  const ctx = await browser.newContext({ viewport: { width: job.w, height: job.h }, isMobile: !!job.mobile, hasTouch: !!job.mobile, deviceScaleFactor: 1 });
  const page = await ctx.newPage(); page.setDefaultTimeout(30000);
  // a script error on either page fails the run (the strings now come from the tables: a missing key or a broken template shows here)
  page.on('pageerror', (e) => fail(`PAGE-ERROR ${page.url()} at ${job.w}: ${String(e.message || e).split('\n')[0]}`));
  try { return await job.fn(page); } finally { await ctx.close(); }
}
async function steps(page, list) {
  for (const s of list) {
    if (s.eval) await page.evaluate(s.eval).catch(() => {});
    if (s.clickAt) { const p = await page.evaluate(s.clickAt).catch(() => null); if (p) await page.mouse.click(p[0], p[1]); }
    await page.waitForTimeout(Math.min(s.wait || (s.settle ? 3000 : 0), 6000));
  }
}

// ---------------------------------------------------------------- Q-I18N: the pages and their heads
console.log('Q-I18N');
// the two tables and the translator's inventory (handoff/lanes/i18n/en.json, beside the worktree's site/) hold the same keys
{ const inv = path.join(here, '../../../handoff/lanes/i18n/en.json'), ke = Object.keys(EN).sort(), ks = Object.keys(ES).sort();
  if (JSON.stringify(ke) !== JSON.stringify(ks)) fail(`Q-I18N tables: en.json and es.json keys differ: ${ke.filter((k) => !ES[k]).concat(ks.filter((k) => !EN[k])).join(', ')}`);
  if (fs.existsSync(inv)) { const ki = Object.keys(JSON.parse(fs.readFileSync(inv, 'utf8')).strings).sort(); if (JSON.stringify(ki) !== JSON.stringify(ke)) fail(`Q-I18N tables: the inventory's keys differ from en.json's: ${ki.filter((k) => !EN[k]).concat(ke.filter((k) => !ki.includes(k))).join(', ')}`); }
  console.log(`  tables: ${ke.length} keys in en.json and es.json${fs.existsSync(inv) ? ' and the inventory' : ''}`); }
const heads = {};
for (const L of ['en', 'es']) {
  const r = await fetch(PAGE[L]).catch(() => null);
  if (!r || !r.ok) { fail(`Q-I18N ${L}: ${PAGE[L]} answers ${r ? r.status : 'nothing'}`); continue; }
  const html = await r.text();
  const lang = (html.match(/<html[^>]*\blang="([^"]+)"/) || [])[1];
  if (lang !== L) fail(`Q-I18N ${L}: html lang is ${lang}`);
  const alt = Object.fromEntries([...html.matchAll(/<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"/g)].map((m) => [m[1], new URL(m[2], PAGE[L]).href]));
  for (const h of ['en', 'es', 'x-default']) if (!alt[h]) fail(`Q-I18N ${L}: no hreflang ${h}`);
  if (alt.en && alt.en !== PAGE.en) fail(`Q-I18N ${L}: hreflang en points to ${alt.en}, not ${PAGE.en}`);
  if (alt.es && alt.es !== PAGE.es) fail(`Q-I18N ${L}: hreflang es points to ${alt.es}, not ${PAGE.es}`);
  if (alt['x-default'] && alt['x-default'] !== PAGE.en) fail(`Q-I18N ${L}: x-default is not the English page`);
  const loc = (html.match(/<meta property="og:locale" content="([^"]+)"/) || [])[1], loc2 = (html.match(/<meta property="og:locale:alternate" content="([^"]+)"/) || [])[1];
  if (!loc || !loc.startsWith(L)) fail(`Q-I18N ${L}: og:locale is ${loc}`);
  if (!loc2 || loc2.startsWith(L)) fail(`Q-I18N ${L}: og:locale:alternate is ${loc2}`);
  heads[L] = { lang, alt, loc, loc2 };
  // the page's own HTML (no script run): its text, its aria-label/alt/title/content, against the other table
  const body = html.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, ' ');
  const attrs = [...body.matchAll(/\s(?:aria-label|alt|title|placeholder|content)="([^"]*)"/g)].map((m) => m[1].replace(/&amp;/g, '&'));
  const texts = [...body.replace(/<[^>]+>/g, '\n').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&[a-z]+;/g, '').split('\n').map((x) => x.replace(/\s+/g, ' ').trim()).filter(Boolean), ...attrs, (html.match(/<title[^>]*>([^<]*)/) || [])[1] || ''];
  const all = texts.join('\n'), hits = [...new Set(LEAK[L].filter(([, r]) => (r.length >= 10 ? has(all, r) : texts.some((x) => x === r))).map(([k, r]) => `${k} "${r.slice(0, 60)}"`))];
  console.log(`  ${L} static HTML: ${texts.length} strings, ${hits.length} from the other table`);
  for (const x of hits) fail(`Q-I18N ${L} static HTML: ${L === 'es' ? 'English' : 'Spanish'} left: ${x}`);
}
if (Object.keys(heads).length === 2) console.log('  pages and heads: en', JSON.stringify(heads.en.alt), '| es', JSON.stringify(heads.es.alt));

if (STATIC) { console.log(`q-i18n --static: ${fails.length} fail(s)`); process.exit(fails.length ? 1 : 0); }
// ---------------------------------------------------------------- Q-I18N: no words of the other language, at several states
const STATES = ['', '#at=1697', '#at=after-1', '#at=after-9', '#at=sky', 'doors', 'pieces'];
for (const L of heads.es ? ['es', 'en'] : []) for (const [w, h, mobile] of [[1440, 900, false], [390, 844, true]]) for (const q of STATES) {
  const seen = await run({ w, h, mobile, fn: async (page) => {
    await page.goto(`${PAGE[L]}?tier=2d${queryOf(q)}`, { waitUntil: 'load' }); await steps(page, reach(q));
    // the Menu sheet's words too, under 520 px
    if (w < 520) { await page.click('#menuBtn').catch(() => {}); await page.waitForTimeout(300); }
    return page.evaluate(collect);
  } });
  const text = seen.join('\n'), hits = [...new Set(LEAK[L].filter(([, r]) => (r.length >= 10 ? has(text, r) : seen.some((s) => s === r))).map(([k, r]) => `${k} "${r.slice(0, 60)}"`))];
  console.log(`  ${L} ${w} ${q || 'top'}: ${seen.length} strings, ${hits.length} from the other table`);
  for (const x of hits) fail(`Q-I18N ${L} ${w} ${q || 'top'}: ${L === 'es' ? 'English' : 'Spanish'} left: ${x}`);
}

// ---------------------------------------------------------------- Q-I18N: the picker lands on the twin, same hash, and back
for (const L of heads.es ? ['en', 'es'] : []) for (const [w, h, mobile, sel] of [[1440, 900, false, '.lang-bar .lang-code:not(.lang-cur)'], [390, 844, true, '.lang-one']]) {
  const r = await run({ w, h, mobile, fn: async (page) => {
    await page.goto(`${PAGE[L]}?tier=2d#at=1750`, { waitUntil: 'load' }); await page.waitForTimeout(2500);
    const a = page.locator(sel).first(); if (!(await a.count())) return { err: `no ${sel}` };
    await a.hover().catch(() => {}); await a.focus(); const href = await a.evaluate((e) => e.href);
    await Promise.all([page.waitForNavigation({ waitUntil: 'load' }), a.click()]); await page.waitForTimeout(1500);
    const there = page.url(), lang = await page.evaluate(() => document.documentElement.lang);
    const b = page.locator(sel).first(); await b.focus(); const back = await b.evaluate((e) => e.href);
    return { href, there, lang, back };
  } });
  const other = L === 'en' ? 'es' : 'en';
  if (r.err) { fail(`Q-I18N picker ${L} ${w}: ${r.err}`); continue; }
  const ok = r.there.startsWith(PAGE[other]) && new URL(r.there).hash === '#at=1750' && r.lang === other && r.back.startsWith(PAGE[L]) && new URL(r.back).hash === '#at=1750';
  console.log(`  picker ${L} ${w}: ${r.href} -> ${r.there} (lang ${r.lang}); back ${r.back} ${ok ? 'ok' : ''}`);
  if (!ok) fail(`Q-I18N picker ${L} ${w}: ${r.there} lang ${r.lang}, back ${r.back}`);
}

// ---------------------------------------------------------------- Q-WIDTH320 and Q-MENU
console.log('Q-WIDTH320 / Q-MENU');
for (const L of ['en', 'es']) for (const w of [320, 390]) {
  const r = await run({ w, h: 720, mobile: true, fn: async (page) => {
    const res = await page.goto(`${PAGE[L]}?tier=2d`, { waitUntil: 'load' }).catch(() => null); if (!res || !res.ok()) return { err: 'page did not load' };
    await page.waitForTimeout(3000);
    const bar = await page.evaluate(() => {
      const W = innerWidth, items = [];
      for (const e of document.querySelectorAll('.bar *')) { if (e.closest('.menu-sheet,.mt-sound-sheet,[role=dialog]')) continue; const q = e.getBoundingClientRect(); if (!q.width || !q.height || getComputedStyle(e).visibility === 'hidden') continue;
        const ctl = e.matches('a[href],button,[role=button],input'); if (q.right > W + 0.5 || q.left < -0.5 || ctl) items.push({ tag: e.tagName.toLowerCase(), cls: String(e.className.baseVal ?? e.className).split(' ')[0], text: (e.getAttribute('aria-label') || e.textContent || '').trim().slice(0, 24), l: Math.round(q.left), r: Math.round(q.right), w: Math.round(q.width), h: Math.round(q.height), ctl }); }
      return { W, sw: document.scrollingElement.scrollWidth, items };
    });
    const menu = {};
    const btn = page.locator('#menuBtn');
    if (await btn.count() && await btn.isVisible()) {
      await btn.click(); await page.waitForTimeout(250);
      menu.open = await page.evaluate(() => ({ hidden: document.getElementById('menuSheet').hidden, exp: document.getElementById('menuBtn').getAttribute('aria-expanded'), focusIn: document.getElementById('menuSheet').contains(document.activeElement),
        rows: [...document.querySelectorAll('#menuSheet > a, #menuSheet .lang-nav')].map((e) => e.matches('a') ? e.dataset.door : 'picker'), haspopup: document.getElementById('menuBtn').getAttribute('aria-haspopup'),
        rowH: Math.min(...[...document.querySelectorAll('#menuSheet > a, #menuSheet .lang-code')].map((e) => e.getBoundingClientRect().height)) }));
      await page.keyboard.press('Escape'); await page.waitForTimeout(200);
      menu.esc = await page.evaluate(() => ({ hidden: document.getElementById('menuSheet').hidden, exp: document.getElementById('menuBtn').getAttribute('aria-expanded'), focusBack: document.activeElement === document.getElementById('menuBtn') }));
      await btn.click(); await page.waitForTimeout(200); await page.mouse.click(Math.round(w / 2), 600); await page.waitForTimeout(200);
      menu.outside = await page.evaluate(() => document.getElementById('menuSheet').hidden);
    }
    return { bar, menu };
  } });
  if (r.err) { fail(`Q-WIDTH320 ${L} ${w}: ${r.err}`); continue; }
  const past = r.bar.items.filter((i) => i.r > r.bar.W + 0.5 || i.l < -0.5), small = r.bar.items.filter((i) => i.ctl && (i.w < 44 || i.h < 44));
  console.log(`  ${L} ${w}: page ${r.bar.sw} px; bar controls ${r.bar.items.filter((i) => i.ctl).map((i) => `${i.cls || i.tag} ${i.w}x${i.h}@${i.l}-${i.r}`).join(', ')}`);
  if (r.bar.sw > r.bar.W) fail(`Q-WIDTH320 ${L} ${w}: the page is ${r.bar.sw} px wide`);
  for (const i of past) fail(`Q-WIDTH320 ${L} ${w}: ${i.cls || i.tag} "${i.text}" runs to ${i.l}-${i.r} (screen ${r.bar.W})`);
  for (const i of small) fail(`Q-WIDTH320 ${L} ${w}: ${i.cls || i.tag} "${i.text}" is ${i.w}x${i.h} px (needs 44 x 44)`);
  const m = r.menu;
  if (!m.open) { fail(`Q-MENU ${L} ${w}: no Menu button under 520 px`); continue; }
  const order = JSON.stringify(m.open.rows) === JSON.stringify(['listen', 'explore', 'experiment', 'picker']);
  console.log(`  menu ${L} ${w}: open ${!m.open.hidden} expanded ${m.open.exp} focus in ${m.open.focusIn} rows ${m.open.rows.join(',')} (min ${m.open.rowH} px) | Escape: closed ${m.esc.hidden} focus back ${m.esc.focusBack} | outside tap closes ${m.outside}`);
  if (m.open.hidden || m.open.exp !== 'true' || !m.open.focusIn || m.open.haspopup !== 'dialog') fail(`Q-MENU ${L} ${w}: opening: ${JSON.stringify(m.open)}`);
  if (!order) fail(`Q-MENU ${L} ${w}: sheet rows ${m.open.rows.join(',')}`);
  if (m.open.rowH < 44) fail(`Q-MENU ${L} ${w}: a sheet row is ${m.open.rowH} px tall`);
  if (!m.esc.hidden || m.esc.exp !== 'false' || !m.esc.focusBack) fail(`Q-MENU ${L} ${w}: Escape: ${JSON.stringify(m.esc)}`);
  if (!m.outside) fail(`Q-MENU ${L} ${w}: an outside tap left it open`);
}
// ---------------------------------------------------------------- Q-BARFIT: the bar's question line on its one line
// (shown from 1100 px; i18n-es, 2026-11-28: 86 characters in Spanish against 81 in English): at 1100, 1280 and 1440, in
// both languages, the question keeps 16 px or more from the brand and from the right group (doors, picker, sound)
console.log('Q-BARFIT');
for (const L of ['en', 'es']) for (const w of [1100, 1280, 1440]) {
  const r = await run({ w, h: 800, mobile: false, fn: async (page) => {
    await page.goto(`${PAGE[L]}?tier=2d#at=1697`, { waitUntil: 'load' }); await page.waitForTimeout(6000);
    return page.evaluate(() => {
      const box = (e) => { const q = e.getBoundingClientRect(); return q.width ? [q.left, q.right] : null; };
      const qn = document.querySelector('.bar .question'); const cs = getComputedStyle(qn);
      const right = [...document.querySelectorAll('.bar .doors-nav a, .bar .lang-bar .lang-code, .bar .mt-sound-slot')].map(box).filter(Boolean);
      return { q: box(qn), shown: cs.display !== 'none', brand: box(document.querySelector('.bar .brand')), rightL: Math.min(...right.map((b) => b[0])), text: qn.textContent.length };
    });
  } });
  if (!r.shown || !r.q) { console.log(`  ${L} ${w}: question not shown`); continue; }
  const gl = r.q[0] - r.brand[1], gr = r.rightL - r.q[1];
  console.log(`  ${L} ${w}: question ${Math.round(r.q[0])}-${Math.round(r.q[1])} (${r.text} chars), ${Math.round(gl)} px from the brand, ${Math.round(gr)} px from the right group`);
  if (gl < 16 || gr < 16) fail(`Q-BARFIT ${L} ${w}: the question runs ${Math.round(Math.min(gl, gr))} px from its neighbours (needs 16)`);
}
await browser.close();
console.log(`q-i18n: ${fails.length} fail(s)`);
process.exit(fails.length ? 1 : 0);

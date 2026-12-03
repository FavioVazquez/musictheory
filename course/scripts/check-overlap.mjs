// Q-OVERLAP (director 2026-11-28, after 783d462's nowrap rules collided on the hub): a rendered overlap census of the hub
// and every chapter hero, at 320, 390, 1280, 1440 and 1920, in the light and dark themes, compared against a clean
// baseline build (d2f5a93's English). Each overlap is recorded by kind and by the classes of the two elements, never by
// their words, so the Spanish tree compares against the English baseline. Anything the baseline does not have fails.
//   text-text  two text nodes' line boxes overprint (by more than 1 px), neither inside the other's element
//   text-box   a text line over an image, canvas, video or play icon that is not its own ancestor
//   box-box    two such boxes overlap (by more than 1 px), neither inside the other
//   form-push  (chapters, light, 390 and 1440, whole page) a form label runs into the next block and pushes that block's
//              label down a row though it fits its own block, keyed by figure id and block
// Usage (run through check-overlap.sh, which serves the trees):
//   node check-overlap.mjs census BASE_URL PREFIX OUT.json [slug,slug,...]   PREFIX: /listen or /es/listen
//   node check-overlap.mjs compare BASELINE.json NEW.json [NEW2.json ...]    exit 1 on any new overlap
const fs = await import('node:fs');
const [mode, ...args] = process.argv.slice(2);
const WIDTHS = [320, 390, 1280, 1440, 1920], THEMES = ['light', 'dark'];

if (mode === 'compare') {
  const [basef, ...news] = args, base = JSON.parse(fs.readFileSync(basef, 'utf8'));
  let bad = 0, n = 0;
  for (const f of news) {
    const cur = JSON.parse(fs.readFileSync(f, 'utf8'));
    for (const [key, sigs] of Object.entries(cur)) {
      n++;
      const was = base[key];
      if (!was) { console.log(`SKIP ${f.split('/').pop()} ${key}: not in the baseline`); continue; }
      const extra = Object.keys(sigs).filter(s => !(s in was));
      if (extra.length) { bad++; console.log(`FAIL ${f.split('/').pop()} ${key}: ${extra.map(s => `${s} (${sigs[s]})`).slice(0, 4).join('; ')}`); }
    }
  }
  console.log(bad ? `Q-OVERLAP: ${bad} of ${n} views have overlaps the baseline does not` : `Q-OVERLAP: ${n} views, nothing the baseline does not have`);
  process.exit(bad ? 1 : 0);
}

const [baseUrl, prefix, outf, only] = args;
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
const slugs = only ? only.split(',') : [];
const pages = [['index', `${prefix}/index.html`], ...slugs.map(s => [s, `${prefix}/${s}/index.html`])];
const out = {};
const census = () => {
  const hub = !document.body.classList.contains('chapter');
  const scope = hub ? (document.querySelector('main') || document.body) : document.querySelector('section.cover');
  if (!scope) return {};
  const vis = e => { const s = getComputedStyle(e); return s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > 0.05; };
  const name = e => { for (let q = e; q && q !== document.body; q = q.parentElement) { const c = typeof q.className === 'string' ? q.className.trim().split(/\s+/)[0] : ''; if (c) return `${q.tagName.toLowerCase()}.${c}`; } return e.tagName.toLowerCase(); };
  const texts = [], rg = document.createRange(), w = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
  for (let t; (t = w.nextNode());) {
    const s = t.textContent.trim(), e = t.parentElement; if (!s || e.closest('svg, script, style, .sr-only') || !vis(e)) continue;
    const fold = e.closest('details'); if (fold && !fold.open && !e.closest('summary')) continue;   // a closed fold's content still reports boxes in Chrome
    rg.selectNodeContents(t); for (const r of rg.getClientRects()) if (r.width > 1 && r.height > 1) texts.push({ r, e, s: s.slice(0, 20) });
  }
  const boxes = [...scope.querySelectorAll('img, canvas, video, .hear-i')].filter(e => vis(e) && !(e.closest('details') && !e.closest('details').open && !e.closest('summary'))).map(e => ({ r: e.getBoundingClientRect(), e })).filter(b => b.r.width > 2 && b.r.height > 2);
  const hit = (a, b, m) => a.left < b.right - m && b.left < a.right - m && a.top < b.bottom - m && b.top < a.bottom - m;
  const sigs = {};
  const add = (k, a, b, ex) => { const pr = [name(a), name(b)].sort(); const sig = `${k} ${pr[0]} | ${pr[1]}`; if (!(sig in sigs)) sigs[sig] = ex; };
  for (let i = 0; i < texts.length; i++) {
    const A = texts[i];
    for (let j = i + 1; j < texts.length; j++) { const B = texts[j];
      if (A.e === B.e || A.e.contains(B.e) || B.e.contains(A.e)) continue;
      if (hit(A.r, B.r, 1)) add('text-text', A.e, B.e, `"${A.s}" / "${B.s}"`); }
    for (const b of boxes) if (!b.e.contains(A.e) && !A.e.contains(b.e) && hit(A.r, b.r, 1)) add('text-box', A.e, b.e, `"${A.s}"`);
  }
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], b = boxes[j]; if (a.e.contains(b.e) || b.e.contains(a.e)) continue;
    if (hit(a.r, b.r, 1)) add('box-box', a.e, b.e, '');
  }
  return sigs;
};
for (const theme of THEMES) {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(t => { try { localStorage.setItem('mt-theme', t); } catch (e) {} }, theme);
  const page = await ctx.newPage();
  for (const [slug, path] of pages) {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(baseUrl + path, { waitUntil: 'load' }); await page.waitForTimeout(900);
    const got = await page.evaluate(() => document.documentElement.dataset.mode || 'light');
    if (got !== theme) console.log(`WARN ${slug} ${theme}: page shows ${got}`);
    for (const vw of WIDTHS) {
      await page.setViewportSize({ width: vw, height: 900 }); await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(450);
      out[`${slug} @${vw} ${theme}`] = await page.evaluate(census);
      // form-push (chapters, light, 390 and 1440): a form label that runs into the next block and pushes down that block's
      // label though it fits its own block, keyed by figure and block so the Spanish compares with the English (design
      // minor on 783d462: ch 3's "Parte central, ..." pushed "Primera parte" to row 2, which the English never did)
      if (slug !== 'index' && theme === 'light' && (vw === 390 || vw === 1440)) {
        await page.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
        for (let y = 0; y < 60000; y += 900) { const H = await page.evaluate(v => { scrollTo(0, v); return document.documentElement.scrollHeight; }, y); await page.waitForTimeout(15); if (y > H) break; }
        await page.waitForTimeout(500);
        Object.assign(out[`${slug} @${vw} ${theme}`], await page.evaluate(() => { const sg = {};
          document.querySelectorAll('svg.vis-svg').forEach(sv => { const bl = [...sv.querySelectorAll('rect.fm[data-b]')], fig = sv.closest('figure'); if (!bl.length || !fig) return;
            bl.forEach((r, i) => { const nx = bl[i + 1]; if (!nx) return;
              const a = sv.querySelector(`text.fm-l[data-b="${r.dataset.b}"]`), c = sv.querySelector(`text.fm-l[data-b="${nx.dataset.b}"]`); if (!a || !c) return;
              const A = a.getBoundingClientRect(), C = c.getBoundingClientRect(), N = nx.getBoundingClientRect();
              if (A.right > N.left + 2 && C.top > A.top + 2 && C.width <= N.width - 2) sg[`form-push ${fig.id} b${r.dataset.b}`] = `"${a.textContent}" / "${c.textContent}"`; }); });
          return sg; }));
        await page.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = false; }));
        await page.reload({ waitUntil: 'load' }); await page.waitForTimeout(700);
      }
    }
  }
  await ctx.close();
}
fs.writeFileSync(outf, JSON.stringify(out, null, 1));
console.log(`census ${prefix}: ${Object.keys(out).length} views -> ${outf}`);
await browser.close();

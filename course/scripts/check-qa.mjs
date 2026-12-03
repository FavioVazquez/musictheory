// Self-checks for the classes design's QA gate found on b93f30b (design/critique/2026-11-25-qa-course-b93f30b.md), so the
// course catches them before the gate. Run through check-qa.sh, which serves the build. Every built chapter, at 1440 x 900
// and 390 x 844, with every fold opened. Each check names its QA class:
//   Q-WIDTH  C2   nothing wider than the page (the credits table included)
//   Q-WIDTH320    on a phone pass, again at 320: page no wider than the screen, no header-bar element past its edge
//   Q-PHONETEX    at 390 and 320 in light mode the kit's boxes draw on flat colour (computed --era-texture none)
//   Q-CVSPAN      at 390, 320 and 1280, 1440, 1920: the hero's count line inside its box, off the hero picture, no "·" on a wrapped line
//   Q-HUBTEXT     on the hub at 1280, 1440, 1920 no text overprints text or a play icon, and no "·" sits alone on a line
//   Q-HUBGAP      on the hub the chapter captions start within 60 px of the era line's end (1280, 1440, 1920)
//   Q-ERALABEL    the hero's year labels never overprint one another or pass the content edge (1280, 1440, 1920)
//   Q-SCORELOAD   every scored guide's score panel draws its score (no load error), every tab
//   Q-I18N-RENDER (I18N_CAT) the rendered Spanish page, folds open and every guide tab shown, shows no English catalogue string
//   Q-PLAYSTATE   at 1440, a play control shows it plays within 300 ms, moves its progress, and stops on a second press
//   Q-DFN         every defined word opens its definition (click, or tap on a phone), its glossary link resolves, Escape closes it
//   (and "no errors while used": no page or console error while the checks click, tap and key through the page)
//   Q-TEXRULE     at 1440, no paper texture's dark rule runs the height of an instrument card's text (pixel test)
//   Q-NOFAIL      no request fails (4xx/5xx or network) while a chapter loads and scrolls
//   Q-BRANDMARK   the header's brand mark (home link): double bar and staff lines at 3:1 on what is under them, both themes, hub too
//   Q-TOGGLE C15  every toggle (demo or A/B aid) changes its figure, not only the playhead
//   Q-NOTES  C7   no margin note or spread column clipped by its scene or a scrolling box
//   Q-CONTRAST C11 text at 4.5:1 or more (3:1 from 24 px, or 18.7 px bold) on its own background, light and dark
//   Q-KEYS   C4   a playable keyboard holds exactly its stated range, every key in its card (ported from studio qa-regress)
//   Q-STRIP  C14  a record strip draws notes or says it has no score (ported)
//   Q-LEDGER C19, C29 notes off the staff come with ledger lines
//   Q-HEADLABEL C21 no strip label under the fixed playhead
//   Q-ACC    C28  a drawn accompaniment is visible against its paper
//   Q-NOW    C30  a clicked listening note shows in the guide's current-moment card
//   Q-LEGEND C5   a legend names only marks the figure draws
//   Q-TINY   C6   drawn labels in the aids and demos render at 10 px or taller
//   Q-FORM   C8   every form block wider than 40 px is labelled (desktop)
//   Q-FOLD   C9   an open fold contains everything inside it (floats included)
//   Q-STRIKE C13  no text is struck through (an "off" state is dimming)
//   Q-RAIL   C12  on the desktop a plate's band does not run under the scene rail
//   Q-BAR    C1   the cover's bar line stands 8 px or more below its band
//   Q-TABS   C17  the record tabs are all in view (no hidden scroller)
//   Q-TABROW CR7  on a wide screen the record tabs sit in even columns, as many to a row as fit at 180 px; on a phone (390, 320) two even columns,
//                ceil(n/2) rows, every tab inside the strip, no overlap, no title cut
//   Q-MWROWS CR5  after "Later" to the end, every Meanwhile lane still shows a card
//   Q-FORMCUT CR6 no form-bar letter or label cut by its block, at 390 and 320
//   Q-MIDDOT       no "·" separator starts a line
//   Q-RECGAP       on a phone, 20 px or more under THE RECORD card
//   Q-LIST   C16  the listening notes list hides no note
//   Q-CROP   C10  instrument pictures are not cropped (object-fit contain)
//   Q-ROLLNOTE C20 the bar's note on a staff strip sits inside the band
//   Q-MW     C3, C18 the Meanwhile strip fades only at its right edge, and not at all on the phone
//   Q-LABELS C22, C23 drawn labels in one figure never overlap
//   Q-SPOT   C25  a tap aid has a tap control
//   Q-NOTENUM C26 a note's number never touches its text
//   Q-PLAYHEAD C27 the playhead reads at 3:1 on its drawing
//   Q-KEYROW CX2  a play keyboard is one row of whole keys (studio SX2)
//   Q-WORDBREAK CX1 no credit word broken across lines (a break at a space between words is valid, Korean included)
//   Q-KO      Korean text is in lang="ko" with word-break: keep-all (breaks only at the spaces between Korean words)
//   Q-LINELABEL CX3, CX9 no drawn line through a drawn label
//   Q-INSET CX4 a plate band starts a gutter left of the text
//   Q-MARKS  CX5  drawn marks and legend keys at 3:1 (WCAG 1.4.11), both themes
//   Q-LEGEND words CX6 no mode-bound words in legends
//   Q-SPOTPROMPT CX8 a tap aid asks its own listening target
//   Q-THUMB CX10 Meanwhile pictures uncropped
//   Q-STACK CX11 no stacked marks on a listening card (marks in rows are not stacked)
//   Q-CLIPNUM CY2 a listening card numbers its clips 1..n, one mark for each
//   Q-PGAP        a prose paragraph after another block (paragraph, notes fold, list, figure) starts 8 px or more below it
//   Q-FORMLIST    on a phone, for a chart of 8 blocks or more, and where drawn labels would take more than two rows, the form
//                 chart's labels are a list in block order, 12 px or more
//   Q-FORMPOS CX3 a form label never starts left of its own block; every block 20 px wide or more is labelled; (pushes: check-overlap.mjs)
//   Q-SPOTDUP CX8 a tap aid does not repeat its figure's Listen-for line; a tap panel on a plate has an inset
//   Q-SPOTANS CX8 with the answer showing, the tap aid draws its targets
//   Q-SPOTTHEME CX8 a tap pad is light on a light panel and dark on a dark one, in both themes
//   Q-OFFBEAT CZ1 a demo's off-beat notes and key look different from its other notes, in both themes
//   Q-MWMAT CZ3 a Meanwhile picture's mat follows its card's paper in both themes
//   Q-SCOREINK CZ4 a guide score's stems and lines keep 3:1 on its paper in both themes
//   Q-OVERDRAW CZ6 no demo note bar is drawn over a later one
//   Q-TABTOP (minor) the record tabs' titles in one row share their top line
//   Q-PROSEWIDTH no prose paragraph (6+ words) narrower than about 20 characters (10 x its font size)
//   Q-SUPINK CR8  every footnote mark at 4.5:1 on its paper, a cover's closed LOOK CLOSER text included, both themes
//   Q-DEMOCOUNT CR9 "Hear the ideas" draws as many demos as its intro says
//   Q-SEGFIT CR11 a drawn guide form-bar letter is whole with 3 px clear of its segment's edges, every tab, 1440/390/320
//   Q-PADNAME CH9-B every explorer percussion pad names its sound, never the fallback "Key 73"
//   Q-PHOTOSLOT CH9-C an explorer card with no photo leaves no empty photo-height slot (24 px or more), 1440 and 390
//   Q-SCOREPTR CH9-D a sentence that has the reader watch a score light up is followed by a drawn score, or names the listening guide
//   Q-FORMAGAIN CH9-A a form-blocks "again" tag shows whole inside its block, 2 px clear of the block's big letter, 1440/390/320
//   Q-MWCREDIT CH10-C every Meanwhile credit shows whole, inside every clipping box up to its card
//   Q-MWPLATE CH10-D a Meanwhile year plate holds its year on one line
//   Q-FLOATBOX CH10-B no ask or choose box runs under a floated figure
//   Q-FORMROW CH9-F every block of a form-blocks row lies inside its figure (no row across the side column), 1440/390/320
//   Q-RAILCOVER CR12 on a phone the scene rail never paints over the cover in view, the dates link on top
//   Q-POINTER CR14 a "Here is/are" sentence is followed by its figure; "the panel at the top of this scene" has a plate
//   Q-WVLABEL CR15 a waveform label starts or ends within 6 drawing units of its own mark
//   Q-MWEDGE CR13 every Meanwhile card in view shows its left border (pixel test), at rest and after one "Later"
//   Q-OPSZ   CR4  Bodoni Moda pins optical size 18 or lower (chapters and the index)
//   Q-IXCARD IX1  every index card's title wholly visible, above "Open the chapter", 14 px or more
//   Q-IXTICK IX2  no top-row tick line through a lower-row tick label on the index line
//   Q-SITELINKS every relative link, resolved at /listen/<chapter>/ on the release site, lands on a known root
//   Q-RAWTAG no rendered text shows a literal tag, an escaped entity or a markdown marker (pipe-table rows included, CZ11),
//            nor wiki markup: {{, }}, [[, ]] or |cc- (design, Siegel credit, 2026-11-26)
//   Q-FORMKEYS (CZ12) every lettered block of a drawn form chart shows its letter (in it, or in a row above it)
//   Q-MWHOVER (CZ13) a hovered Meanwhile card shows all its text, inside the card and the strip
//   Q-ANSWERLABELS (CZ12) every label or letter an aid's answer names is visible in the figure, at 1440 and 390
//   Q-STRIPHEADS every scored record's strip draws noteheads after a seek (0 is a fail, never n/a)
//   Q-CLAMP no text anywhere on the page is cut by CSS line-clamp; a scripted cut ends on a whole word with one "…", full text for screen readers
//   Q-ROLLINK a cover roll and a guide's strip show notes in their first window
//   (CX7, CX12 in Q-CONTRAST: see-through backgrounds composited; answers revealed; drawn text at 4.5:1)
//   Q-MARKER (ch 1 heads-up) no rendered text keeps a line-start "- " or "* " list marker
// Text crossed by lines (LINE) is design's layout-audit.mjs; the course runs it too (see TEACHING.md checks table).
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...slugs] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
// Q-I18N-RENDER: the catalogue of English a Spanish page must not show (scripts/i18n-catalogue.py), when I18N_CAT is set
const I18N_CAT = process.env.I18N_CAT ? JSON.parse((await import('node:fs')).readFileSync(process.env.I18N_CAT, 'utf8')) : null;
let fails = 0;
// the release site (release/RELEASE.md "The public site"): the course at /listen/ (each chapter at /listen/<chapter>/),
// siblings at / (home), /explore/ and /experiment/; the chapter slugs come from content/course.json
const COURSE_SLUGS = JSON.parse((await import('node:fs')).readFileSync(new URL('../content/course.json', import.meta.url), 'utf8')).chapters.map(c => c.slug);
// Q-OPSZ (CR4, design 2026-11-26, SY2 rule 4): Bodoni Moda at weight 400 loses its hairlines above optical size 18, so
// every element set in it pins "opsz" 18 or lower (a missing setting means auto, which tracks the font size)
const OPSZ_CAP = 18;
const opszProbe = () => [...document.querySelectorAll('body *')].filter(e => {
  const cs = getComputedStyle(e); if (!/Bodoni/i.test(cs.fontFamily)) return false;
  if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return false;
  const r = e.getBoundingClientRect(); if (!r.width || !r.height || cs.visibility === 'hidden') return false;
  const m = /"opsz"\s+([\d.]+)/.exec(cs.fontVariationSettings); return !m || +m[1] > 18;
}).map(e => `${(typeof e.className === 'string' && e.className ? e.className : e.tagName).slice(0, 24)} "${e.textContent.trim().slice(0, 24)}" (${getComputedStyle(e).fontVariationSettings})`).slice(0, 6);
// Q-BRANDMARK (director 2026-11-28, design's note on a517fdf): the header's brand mark is the home link's graphic, so its
// vermilion double bar and its staff lines keep 3:1 (WCAG 1.4.11) on what is painted under them, at the top of the page,
// in the theme set. What is under them is read from a screenshot of the mark's box with the mark hidden (a cover's paper
// is a picture): the bar against the box's mean colour and against its 5th and 95th percentile pixels, the staff lines
// (drawn at their opacity) against the mean. The covers of ch 1-9 keep their light paper in dark mode, and the green
// covers of ch 10-12 are dark in both themes, so a bar coloured by the theme alone fails one of them.
async function brandMark(page) {
  const info = await page.evaluate(() => { scrollTo(0, 0); const m = document.querySelector('header.bar .mark'); if (!m || !m.getBoundingClientRect().width) return null;
    const r = m.getBoundingClientRect(), st = getComputedStyle(m.querySelector('.mark-staff'));
    const o = { x: r.left, y: r.top, w: r.width, h: r.height, bar: getComputedStyle(m.querySelector('.mark-bar')).stroke, staff: st.stroke, op: +st.opacity };
    m.style.visibility = 'hidden'; return o; });
  if (!info) return ['no brand mark in the header'];
  await page.waitForTimeout(100);
  const shot = (await page.screenshot({ clip: { x: info.x, y: info.y, width: info.w, height: info.h } })).toString('base64');
  return page.evaluate(async ({ b64, info }) => {
    document.querySelector('header.bar .mark').style.visibility = '';
    const bin = atob(b64), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    const im = await createImageBitmap(new Blob([u], { type: 'image/png' })), cv = new OffscreenCanvas(im.width, im.height), cx = cv.getContext('2d'); cx.drawImage(im, 0, 0);
    const d = cx.getImageData(0, 0, im.width, im.height).data;
    const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }, L = ([r, g, b]) => 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
    const sum = [0, 0, 0], ls = []; for (let i = 0; i < d.length; i += 4) { sum[0] += d[i]; sum[1] += d[i + 1]; sum[2] += d[i + 2]; ls.push(L([d[i], d[i + 1], d[i + 2]])); }
    const n = ls.length, bg = sum.map(v => v / n); ls.sort((a, b) => a - b);
    const c1 = document.createElement('canvas'); c1.width = c1.height = 1; const k = c1.getContext('2d', { willReadFrequently: true });
    const rgb = c => { k.clearRect(0, 0, 1, 1); k.fillStyle = '#000'; k.fillStyle = c; k.fillRect(0, 0, 1, 1); return [...k.getImageData(0, 0, 1, 1).data].slice(0, 3); };
    const cr = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    const bar = L(rgb(info.bar)), staff = L(rgb(info.staff).map((v, i) => v * info.op + bg[i] * (1 - info.op)));
    const rb = Math.min(cr(bar, L(bg)), cr(bar, ls[Math.floor(n * 0.05)]), cr(bar, ls[Math.floor(n * 0.95)])), rs = cr(staff, L(bg));
    const out = [], g = bg.map(Math.round).join(',');
    if (rb < 3) out.push(`double bar ${rb.toFixed(2)}:1 (${info.bar} on ${g})`);
    if (rs < 3) out.push(`staff lines ${rs.toFixed(2)}:1 on ${g}`);
    return out;
  }, { b64: shot, info });
}
// Q-TEXRULE (design minor on d2f5a93 and 783d462): no full-height dark rule from a paper texture crosses a card's text
// (era 4's tint-stone has a dark vertical line at x 80 of its 512 px tile; each 309 px instrument card drew it from 0,0,
// so it crossed the text at x 370, 703, 1036 at 1440). Per card body (light mode, as the page opens): each pixel column's
// median luminance against the body's own median; text is a minority of any column's pixels, a rule is all of them
async function texRule(page) {
  const SEL = 'article.sm-ie-card';   // its body is display: contents; measured from its first text row down
  const n = await page.evaluate(SEL => [...document.querySelectorAll(SEL)].length, SEL), out = [];
  for (let k = 0, done = 0; k < n && done < 4; k++) {
    const b = await page.evaluate(([SEL, k]) => { const e = document.querySelectorAll(SEL)[k], r0 = e.getBoundingClientRect();
      if (r0.width < 120 || r0.height < 60 || getComputedStyle(e).visibility === 'hidden') return null;
      e.scrollIntoView({ block: 'center' }); const r = e.getBoundingClientRect(), t0 = e.querySelector('.sm-ie-body > *'), top = t0 ? Math.max(r.top, t0.getBoundingClientRect().top) : r.top;
      return { x: r.left, y: Math.max(0, top), w: r.width, h: Math.min(r.bottom - top, innerHeight - Math.max(0, top), 400), name: e.className.split(' ')[0] }; }, [SEL, k]);
    if (!b || b.h < 60) continue;
    done++; await page.waitForTimeout(150);
    const shot = (await page.screenshot({ clip: { x: b.x, y: b.y, width: b.w, height: b.h } })).toString('base64');
    const res = await page.evaluate(async b64 => {
      const bin = atob(b64), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
      const im = await createImageBitmap(new Blob([u], { type: 'image/png' })), cv = new OffscreenCanvas(im.width, im.height), cx = cv.getContext('2d'); cx.drawImage(im, 0, 0);
      const d = cx.getImageData(0, 0, im.width, im.height).data, W = im.width, H = im.height, med = a => { a.sort((p, q) => p - q); return a[a.length >> 1]; };
      const L = i => 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2], cols = [];
      for (let x = 3; x < W - 3; x++) { const c = []; for (let y = 0; y < H; y += 2) c.push(L((y * W + x) * 4)); cols.push(med(c)); }
      const all = med([...cols]), lo = Math.min(...cols);
      return { all, lo, at: cols.indexOf(lo) + 3 };
    }, shot);
    if (res.all - res.lo > 18) out.push(`${b.name} at x ${Math.round(b.x)}: a dark column at +${res.at} px (median ${Math.round(res.lo)} against ${Math.round(res.all)})`);
  }
  return out;
}
// Q-CVSPAN's probe (in the page): the hero's count line inside its box, off the hero picture, and no separator on a wrapped line
const cvspanProbe = () => {
        const s = document.querySelector('.cover .cv-span'); if (!s || !s.offsetParent) return [];
        const box = s.getBoundingClientRect(), fig = document.querySelector('.cover .cv-fig'), F = fig && fig.offsetParent ? fig.getBoundingClientRect() : null;
        const out = [], rg = document.createRange(), w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT);
        for (let t; (t = w.nextNode());) { rg.selectNodeContents(t); for (const q of rg.getClientRects()) { if (!q.width) continue;
          const word = t.textContent.trim().slice(0, 40);
          if (q.right > box.right + 1) out.push(`"${word}" ends at ${Math.round(q.right)}, its box at ${Math.round(box.right)}`);
          if (F && q.left < F.right && F.left < q.right && q.top < F.bottom && F.top < q.bottom) out.push(`"${word}" under the hero picture`); } }
        // a meta line on more than one line shows no separator (no "·" ends or starts a line: design minor, 1440)
        // each shown "·" sits on one line with the counts either side of it (its own text node, bare or in a .sep)
        const tw = document.createTreeWalker(s, NodeFilter.SHOW_TEXT), r2 = document.createRange();
        for (let t; (t = tw.nextNode());) { if (t.textContent.replace(/\s/g, '') !== '·') continue;
          r2.selectNodeContents(t); const d = [...r2.getClientRects()].find(q => q.width); if (!d) continue;
          const hold = t.parentElement.classList.contains('sep') ? t.parentElement : t;
          const a = hold.previousElementSibling, b = hold.nextElementSibling;
          const aR = a ? [...a.getClientRects()].pop() : null, bR = b ? b.getClientRects()[0] : null;
          if ((aR && Math.abs(aR.bottom - d.bottom) > 3) || (bR && Math.abs(bR.top - d.top) > 3)) { out.push('a "·" ends or starts a line'); break; } }
        return [...new Set(out)]; };
const say = (slug, w, id, ok, detail) => { if (!ok) fails++; console.log(`${ok ? 'PASS' : 'FAIL'} ${slug} @${w} ${id}${ok ? '' : ': ' + detail}`); };

for (const slug of slugs) for (const [w, hgt] of [[1440, 900], [390, 844]]) {
  const ctx = await browser.newContext({ viewport: { width: w, height: hgt } });
  const page = await ctx.newPage();
  const errs = []; page.on('pageerror', e => errs.push(String(e)));
  // every error a script raises while the checks use the page (clicks, taps, keys), not only while it loads (course review
  // re-walk M1: a tap on any defined word threw "h is not defined" and no check saw it); a failed request is Q-NOFAIL's
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) errs.push('console: ' + m.text()); });
  // Q-NOFAIL (design, dry-run 3 sweep, 2026-11-28): no request fails while the page loads and scrolls (light mode, as
  // the page opens): the aid boxes' paper texture, a url in a custom property, was resolved against the kit's
  // modules.css (studio-modules/../assets) and 404ed on every chapter
  const failed = [];
  page.on('response', r => { if (r.status() >= 400) failed.push(`${r.status()} ${r.url().replace(base, '')}`); });
  page.on('requestfailed', r => { const f = r.failure(); if (!/ERR_ABORTED/.test(f ? f.errorText : '')) failed.push(`failed ${r.url().replace(base, '')} (${f ? f.errorText : ''})`); });
  await page.goto(`${base}/${slug}/index.html`, { waitUntil: 'load' });
  await page.waitForTimeout(1200);
  await page.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
  for (let y = 0; y < 60000; y += 800) { const H = await page.evaluate(v => { scrollTo(0, v); return document.documentElement.scrollHeight; }, y); await page.waitForTimeout(20); if (y > H) break; }
  await page.waitForTimeout(800);
  say(slug, w, 'no page errors', !errs.length, errs.join(' | ').slice(0, 200));
  if (w > 1000) {   // Q-ERALABEL (design major on d2f5a93, Spanish ch 3): the hero's year labels never overprint one another
    // in a row, nor pass the content edge, at 1280, 1440 and 1920 (the longer Spanish labels ran under their neighbours)
    const eb = [], cvw = [];
    for (const vw of [1280, 1440, 1920]) {
      await page.setViewportSize({ width: vw, height: 900 }); await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(600);
      const r = await page.evaluate(() => {
        const ys = [...document.querySelectorAll('.cover .yr')].filter(y => y.offsetParent && getComputedStyle(y).visibility !== 'hidden');
        const box = y => { const rs = [y.querySelector('b'), y.querySelector('.yl')].filter(Boolean).map(e => e.getBoundingClientRect()).filter(q => q.width);
          return { l: Math.min(...rs.map(q => q.left)), r: Math.max(...rs.map(q => q.right)), t: Math.min(...rs.map(q => q.top)), b: Math.max(...rs.map(q => q.bottom)) }; };
        const name = y => y.textContent.replace(/\s+/g, ' ').trim().slice(0, 30), out = [];
        ys.forEach((a, i) => { const A = box(a), inn = a.closest('.cv-years-in').getBoundingClientRect();
          if (A.r > inn.right + 2) out.push(`"${name(a)}" ends ${Math.round(A.r - inn.right)} px past the edge`);
          ys.slice(i + 1).forEach(b => { const B = box(b);
            if (A.l < B.r - 1 && B.l < A.r - 1 && A.t < B.b - 1 && B.t < A.b - 1) out.push(`"${name(a)}" over "${name(b)}"`); }); });
        return out; });
      r.forEach(x => eb.push(`${vw}: ${x}`));
      (await page.evaluate(cvspanProbe)).forEach(x => cvw.push(`${vw}: ${x}`));
    }
    await page.setViewportSize({ width: w, height: hgt }); await page.waitForTimeout(400);
    say(slug, w, 'Q-ERALABEL', !eb.length, `${eb.length}: ${eb.slice(0, 4).join('; ')}`);
    say(slug, w, 'Q-CVSPAN', !cvw.length, `${cvw.length}: ${cvw.slice(0, 3).join('; ')}`);
  }
  if (w > 1000) { const tr = await texRule(page); say(slug, w, 'Q-TEXRULE', !tr.length, tr.join('; ')); }
  // Q-PLAYSTATE (course review A19, director 2026-11-28): every course play control shows that it plays within 300 ms
  // of a press, moves its progress while it plays, and a second press stops it. The voice-entry buttons (ch 3) set
  // "pressed" but drew no progress. Checked on every voice-entry button and the first two sound buttons in the text.
  if (w > 1000) {
    const ps = [], sel = 'button.vc-play, .prose button.hear:not(.vis-play)';
    const ids = await page.evaluate(sel => [...document.querySelectorAll(sel)].map((b, i) => { b.dataset.qaPs = String(i); return { i, vc: b.classList.contains('vc-play') }; }), sel);
    const pick = [...ids.filter(x => x.vc), ...ids.filter(x => !x.vc).slice(0, 2)];
    for (const { i } of pick) {
      const b = page.locator(`[data-qa-ps="${i}"]`);
      if (!(await b.isVisible())) continue;
      await b.scrollIntoViewIfNeeded(); await b.click(); await page.waitForTimeout(300);
      const pressed = await b.getAttribute('aria-pressed');
      let prog = 0; for (let k = 0; k < 15 && !(prog > 0); k++) { await page.waitForTimeout(100); prog = +(await b.evaluate(e => e.style.getPropertyValue('--p') || 0)); }
      await b.click(); await page.waitForTimeout(300);
      const after = await b.getAttribute('aria-pressed');
      const name = ((await b.textContent()) || '').trim().slice(0, 30);
      if (pressed !== 'true') ps.push(`"${name}": not pressed 300 ms after a press`);
      else if (!(prog > 0)) ps.push(`"${name}": no progress while playing`);
      if (after === 'true') ps.push(`"${name}": a second press did not stop it`);
    }
    say(slug, w, 'Q-PLAYSTATE', !ps.length, `${ps.length}: ${ps.slice(0, 4).join('; ')}`);
  }
  say(slug, w, 'Q-NOFAIL', !failed.length, `${failed.length} failed request(s): ${[...new Set(failed)].slice(0, 4).join('; ')}`);
  // Q-SITELINKS (CR2, design 2026-11-26): every relative link, resolved as if this page sat at /listen/<slug>/index.html
  // on the public site, lands on the home page, /explore/..., /experiment/..., the course index or a course chapter.
  // Served alone, sibling links 404 by design, so a wrong depth (../experiment/ -> /listen/experiment/) went unseen.
  if (w === 1440) {
    const bad = await page.evaluate(([slug, chapters, prefix]) => {   // prefix "/es" for the Spanish tree (release 04602ab: /es/listen/)
      const site = 'https://site.invalid', here = new URL(`${prefix}/listen/${slug}/index.html`, site), out = [];
      document.querySelectorAll('a[href]').forEach(a => {
        const h = a.getAttribute('href');
        if (!h || /^(#|[a-z][a-z0-9+.-]*:)/i.test(h)) return;                    // in-page anchors and absolute URLs
        const u = new URL(h, here), p = u.pathname.replace(/^\/es(?=\/)/, '');   // either language's tree is a known root
        const ok = p === '/' || p === '/index.html' || p.startsWith('/explore/') || p.startsWith('/experiment/') ||
          p === '/listen/' || p === '/listen/index.html' ||
          (p.startsWith('/listen/') && (chapters.includes(p.split('/')[2]) || ['assets', 'studio-modules', 'glossary', 'reading'].includes(p.split('/')[2]) || /^reading-\d+-/.test(p.split('/')[2])));   // glossary: the course glossary page (review A6); reading: the Reading music track (landing and lessons)
        if (!ok) out.push(`"${h}" -> ${p} (${(a.textContent || '').trim().slice(0, 30)})`);
      });
      return [...new Set(out)];
    }, [slug, COURSE_SLUGS, process.env.SITE_PREFIX || ""]);
    say(slug, w, 'Q-SITELINKS (CR2)', !bad.length, `${bad.length}: ${bad.slice(0, 4).join('; ')}`);
  }
  { const opsz = await page.evaluate(opszProbe);       // both widths
    say(slug, w, 'Q-OPSZ (CR4)', !opsz.length, `${opsz.length}: ${opsz.join('; ')}`); }
  // Q-PROSEWIDTH (CR3, design 2026-11-26): every visible paragraph of prose (six words or more) is at least about 20
  // characters wide (10 x its font size); the closing line once sat in one grid track, 15-80 px wide
  {
    // (the hero's meta line, stacked one count to a line when it wraps, is a list of counts, and its "Chapter 3 · 4 of 14"
    // a label: neither is prose)
    const narrow = await page.evaluate(() => [...document.querySelectorAll('main p')].filter(p => !p.matches('.cv-span.stack, .cover .cv-k')).filter(p => {
      const s = getComputedStyle(p), b = p.getBoundingClientRect(), words = (p.textContent || '').trim().split(/\s+/).length;
      return words >= 6 && s.display !== 'none' && s.visibility !== 'hidden' && b.height > 0 && b.width < 10 * parseFloat(s.fontSize);
    }).map(p => `${p.className || 'p'} ${Math.round(p.getBoundingClientRect().width)} px: "${p.textContent.trim().slice(0, 40)}"`).slice(0, 5));
    say(slug, w, 'Q-PROSEWIDTH (CR3)', !narrow.length, `${narrow.length}: ${narrow.join('; ')}`);
  }

  const r = await page.evaluate(([W]) => {
    const vis = e => { const s = getComputedStyle(e), b = e.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && +s.opacity > 0.05 && b.width > 0 && b.height > 0 && !e.closest('[hidden]'); };
    const out = {};
    // the body's width too (html clips at the viewport, so its scrollWidth hid a 539 px body), and any block cut by the
    // screen edge outside a sideways scroller (design's fe2d913 blocker: demos wider than the phone)
    const inScroller = e => { for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) { const ox = getComputedStyle(a).overflowX; if (ox === 'auto' || ox === 'scroll') return true; } return false; };
    // past the viewport, or past its own container (a grid or flex item that grew beyond its column)
    const edgeCut = [...document.querySelectorAll('main p, main h2, main h3, main h4, main figure, main section, main .demo, main .legend, main .seg, main table, main svg')].filter(e => {
      if (!vis(e) || inScroller(e) || e.closest('.cover, .plate-band, .bleed, .mw-wrap, .sm-ie-kbscroll')) return false;
      const r = e.getBoundingClientRect(), pr = e.parentElement.getBoundingClientRect();
      return r.right > W + 1 || (r.right > pr.right + 1 && getComputedStyle(e.parentElement).overflowX !== 'visible') || (r.width > pr.width + 1 && /grid|flex/.test(getComputedStyle(e.parentElement).display));
    }).map(e => (typeof e.className === 'string' && e.className ? e.className : e.tagName).toString().slice(0, 24));
    out.width = { sw: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth), cut: [...new Set(edgeCut)].slice(0, 5), wide: [...document.querySelectorAll('table')].filter(t => { if (!vis(t)) return false; const wrap = t.parentElement; return t.getBoundingClientRect().right > W + 1 || (wrap && wrap.scrollWidth > wrap.clientWidth + 1); }).map(t => t.className || t.tagName) };
    // Q-NOTES: spreads fit their column; notes not cut by a clipping ancestor
    const cut = [];
    document.querySelectorAll('.mu.spread').forEach(m => { const c = m.querySelector('.sp-in'); if (c && getComputedStyle(c).position === 'sticky' && c.scrollHeight > m.getBoundingClientRect().height + 2) cut.push(`spread ${m.dataset.mu}`); });
    document.querySelectorAll('.sn, .sp-notes li').forEach(n => {
      if (!vis(n)) return;
      const b = n.getBoundingClientRect();
      for (let a = n.parentElement; a && a !== document.body; a = a.parentElement) {
        const s = getComputedStyle(a);
        if (/(hidden|auto|scroll|clip)/.test(s.overflowY + s.overflowX)) { const ab = a.getBoundingClientRect(); if (b.bottom > ab.bottom + 1 || b.top < ab.top - 1) { cut.push(`note ${n.querySelector('.k') ? n.querySelector('.k').textContent : '?'} in ${a.className}`); break; } }
      }
    });
    out.notes = cut;
    // Q-LEGEND
    const leg = [];
    document.querySelectorAll('figure.vis').forEach(f => {
      const t = (f.querySelector('.vis-legend') || {}).textContent || '', s = f.querySelector('svg.vis-svg');
      if (!s) return;
      if (/dashed/.test(t) && !s.querySelector('.chg')) leg.push(`${f.id}: dashed`);
      if (/light bars/.test(t) && !s.querySelector('.ct-acc')) leg.push(`${f.id}: light bars`);
      if (/big dots/.test(t) && !s.querySelector('.bt.one')) leg.push(`${f.id}: big dots`);
    });
    document.querySelectorAll('.demo .legend').forEach((l, i) => {
      const s = l.parentElement.querySelector('.grid-svg'); if (!s) return;
      const shown = [...l.querySelectorAll('span')].filter(x => !x.hidden).map(x => x.textContent);
      if (shown.includes('off the beat') && !s.querySelector('.n.off')) leg.push(`demo ${i}: off the beat`);
      if (shown.includes('the part under the tune') && !s.querySelector('.n.acc')) leg.push(`demo ${i}: part under`);
    });
    out.legend = leg;
    // Q-TINY: drawn labels in aids and demos
    out.tiny = [...document.querySelectorAll('.vis-svg text, .grid-svg text')].filter(t => t.textContent.trim() && vis(t) && t.getBoundingClientRect().height < 10).map(t => t.textContent.trim()).slice(0, 6);
    // Q-FORM (desktop only)
    out.form = [];
    document.querySelectorAll('figure.vis-form svg.vis-svg').forEach(s => {
      const vb = s.viewBox.baseVal, k = s.getBoundingClientRect().width / vb.width;
      const labels = [...s.querySelectorAll('.fm-l')].filter(t => t.textContent);
      const fig = s.closest('figure'), list = fig && fig.querySelector('ol.fm-list');
      if (list) { if (list.querySelectorAll('li').length !== s.querySelectorAll('rect.fm').length) out.form.push(`${fig.id}: list rows and blocks differ`); return; }   // a listed chart names its blocks in its list (Q-FORMLIST)
      // every block wider than 40 px has a label naming it (data-b); older builds without data-b: a label at the block's start
      s.querySelectorAll('rect.fm').forEach(rc => { const x = +rc.getAttribute('x'), wd = +rc.getAttribute('width'), b = rc.getAttribute('data-b');
        const named = b != null ? labels.some(t => t.getAttribute('data-b') === b) : labels.some(t => Math.abs(+t.getAttribute('x') - x - 2) < 1);
        if (wd * k > 40 && !named) out.form.push(`${s.closest('figure').id} block at ${Math.round(x)}`); });
    });
    // Q-FOLD
    out.fold = [];
    document.querySelectorAll('details.more[open]').forEach(d => { const db = d.getBoundingClientRect(); if (!vis(d)) return; d.querySelectorAll('figure, img').forEach(x => { const b = x.getBoundingClientRect(); if (b.height && b.bottom > db.bottom + 1) out.fold.push((d.querySelector('summary') || {}).textContent); }); });
    // Q-STRIKE
    out.strike = [...document.querySelectorAll('body *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && vis(e) && (() => { for (let a = e, k = 0; a && k < 4; a = a.parentElement, k++) if (getComputedStyle(a).textDecorationLine.includes('line-through')) return true; return false; })()).map(e => e.textContent.trim().slice(0, 20)).slice(0, 6);
    // Q-RAIL
    // a plate's band (its spread shadow, cut by its clip-path) must start right of the rail's right edge
    const rail = document.querySelector('.rail-in'), rr = rail && rail.getBoundingClientRect();
    out.rail = W > 1100 && rr ? [...document.querySelectorAll('.plate')].filter(p => {
      const s = getComputedStyle(p), b = p.getBoundingClientRect();
      const spread = s.boxShadow === 'none' ? 0 : parseFloat((s.boxShadow.match(/(-?[\d.]+)px\s*$/) || [0, 0])[1]);
      let left = b.left - spread;
      const m = s.clipPath.match(/inset\(([^)]*)\)/);
      if (m) { const v = m[1].split(/\s+/).map(parseFloat); const l = v.length === 1 ? v[0] : v.length < 4 ? v[1] : v[3]; left = Math.max(left, b.left - Math.max(0, -l)); }
      return left < rr.right - 1;
    }).length : 0;
    // Q-BAR
    out.bar = [];
    document.querySelectorAll('.roll-box + .cv-barline, .roll-box + .roll-note-m').forEach(p => { if (!vis(p)) return; const gap = p.getBoundingClientRect().top - p.previousElementSibling.getBoundingClientRect().bottom; if (gap < 8) out.bar.push(Math.round(gap)); });
    // Q-TABS, Q-LIST, Q-CROP, Q-ROLLNOTE, Q-MW
    out.tabs = [...document.querySelectorAll('.cg-tabs')].filter(t => vis(t) && t.scrollWidth > t.clientWidth + 1).length;
    out.list = [...document.querySelectorAll('.sm-lg-list')].filter(l => vis(l) && l.scrollHeight > l.clientHeight + 1).length;
    out.crop = [...document.querySelectorAll('.sm-ie-img img, .sm-ie-card img')].filter(i => vis(i) && getComputedStyle(i).objectFit === 'cover').length;
    out.rollnote = [...document.querySelectorAll('.cv-roll[data-tech="staff"] .roll-note')].filter(n => { if (!vis(n)) return false; const b = n.getBoundingClientRect(), s = n.closest('.roll-box').querySelector('.roll-strip').getBoundingClientRect(); return b.top < s.top - 1 || b.bottom > s.bottom + 1; }).length;
    const mw = document.querySelector('.mw');
    out.mw = mw ? { fl: getComputedStyle(mw).getPropertyValue('--fl').trim() || '0px', mask: getComputedStyle(mw).maskImage || getComputedStyle(mw).webkitMaskImage || 'none' } : null;
    // Q-LABELS (C22, C23): drawn labels in one figure never overlap (4 px apart)
    out.labels = [];
    document.querySelectorAll('svg.vis-svg, svg.grid-svg').forEach(sv => {
      const ts = [...sv.querySelectorAll('text')].filter(t => t.textContent.trim() && vis(t)).map(t => [t.textContent.trim(), t.getBoundingClientRect()]);
      for (let i = 0; i < ts.length; i++) for (let j = i + 1; j < ts.length; j++) { const a = ts[i][1], b = ts[j][1];
        if (a.left < b.right + 4 && b.left < a.right + 4 && a.top < b.bottom - 1 && b.top < a.bottom - 1) out.labels.push(`${(sv.closest('figure, section') || {}).id || ''}: "${ts[i][0]}" / "${ts[j][0]}"`); }
    });
    // Q-SPOT (C25): a tap aid has a tap control
    out.spot = [...document.querySelectorAll('figure.vis-spot')].filter(f => vis(f) && !f.querySelector('button:not(.vis-play):not(.vis-show)')).map(f => f.id);
    // Q-NOTENUM (C26): a note's number never touches its text
    out.notenum = [];
    document.querySelectorAll('.sn, .sn-m li, .sp-notes li').forEach(n => { if (!vis(n)) return; const k = n.querySelector('.k'); const tn = [...n.childNodes].find(x => x.nodeType === 3 && x.textContent.trim()); if (!k || !tn) return; const rg = document.createRange(); rg.selectNodeContents(tn); const r1 = rg.getClientRects()[0]; if (r1 && k.getBoundingClientRect().right > r1.left - 3 && Math.abs(k.getBoundingClientRect().top - r1.top) < 8) out.notenum.push(k.textContent); });
    // Q-PLAYHEAD (C27): the playhead reads at 3:1 or more on its drawing
    out.playhead = [];
    {
      const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
      const rgb = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); return [...cx.getImageData(0, 0, 1, 1).data].slice(0, 3); };
      const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
      document.querySelectorAll('.vis-svg .vis-cur, .grid-svg .cur').forEach(l => { const box = l.closest('.vis-box, .demo, figure'); if (!box) return; let bg = 'rgb(255,255,255)'; for (let a = box; a; a = a.parentElement) { const c = getComputedStyle(a).backgroundColor; if (c && c !== 'rgba(0, 0, 0, 0)') { bg = c; break; } } const L1 = lum(rgb(getComputedStyle(l).stroke)), L2 = lum(rgb(bg)); const ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05); if (ratio < 3) out.playhead.push(`${(l.closest('figure, section') || {}).id || ''} ${ratio.toFixed(2)}`); });
    }
    // Q-COUNT: a count in words before "instruments" matches the band's chips ("Eight instruments" over 7 chips)
    out.count = [];
    { const words = 'zero one two three four five six seven eight nine ten eleven twelve'.split(' ');
      const band = document.querySelector('#band'); const chips = band ? band.querySelectorAll('.sm-ie-chips .sm-ie-chip').length : 0;
      if (band && chips) (band.innerText.match(/\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve) instruments (?:play|,)/gi) || []).forEach(m => { const n = words.indexOf(m.split(' ')[0].toLowerCase()); if (n !== chips) out.count.push(`"${m}" over ${chips} chips`); }); }
    // Q-WORDBREAK (CX1): no word of the credits table broken across lines
    out.wordbreak = [];
    document.querySelectorAll('.credits td, .credits th').forEach(td => { if (!vis(td) || out.wordbreak.length > 4) return;
      const tw = document.createTreeWalker(td, NodeFilter.SHOW_TEXT); let n;
      while ((n = tw.nextNode())) { const re = /\S+/g; let m; while ((m = re.exec(n.textContent))) { const r = document.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
        const rows = new Set([...r.getClientRects()].filter(q => q.width > 0.5).map(q => Math.round(q.top))); if (rows.size > 1) { out.wordbreak.push(m[0]); break; } } } });
    // Q-KO (director 2026-11-26): Korean text (a credit's conductor and title) sits in lang="ko" with word-break: keep-all,
    // so a line breaks only at the spaces between Korean words; with that in place a break at a space between Hangul
    // words is valid and Q-WORDBREAK still fails one inside a word
    out.ko = []; out.koN = 0;
    { const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
      while ((n = tw.nextNode())) { const p = n.parentElement; if (!p || p.closest('script, style, noscript') || !/[가-힣]/.test(n.textContent)) continue;
        out.koN++;
        const lang = ((p.closest('[lang]') || {}).lang || '').toLowerCase(), wb = getComputedStyle(p).wordBreak;
        if (!lang.startsWith('ko') || wb !== 'keep-all') out.ko.push(`"${n.textContent.trim().slice(0, 24)}" (lang ${lang || 'none'}, word-break ${wb})`); } }
    // Q-LINELABEL (CX3, CX9): no drawn line runs through a drawn label
    out.linelabel = [];
    document.querySelectorAll('svg.vis-svg, svg.grid-svg').forEach(sv => { if (!vis(sv)) return;
      // a vertical or horizontal line has a zero-width box: judge it by its extent, widened by its stroke
      const lines = [...sv.querySelectorAll('line')].filter(l => !l.matches('.vis-cur, .cur, .ct-beat') && getComputedStyle(l).display !== 'none' && getComputedStyle(l).visibility !== 'hidden').map(l => { const b = l.getBoundingClientRect(); return { left: b.left - 1, right: b.right + 1, top: b.top - 1, bottom: b.bottom + 1 }; });
      sv.querySelectorAll('text').forEach(t => { if (!t.textContent.trim() || !vis(t)) return; const r = t.getBoundingClientRect();
        const dots = [...sv.querySelectorAll('circle')].filter(c => vis(c)).map(c => c.getBoundingClientRect());   // CX9: a marker's dot on a label
        const g = { left: r.left, right: r.right, top: r.top - 1, bottom: r.bottom };   // touching counts (design CX9: the dot touches the 's')
        if (dots.some(o => o.left < g.right && o.right > g.left && o.top < g.bottom && o.bottom > g.top)) out.linelabel.push(`${(sv.closest('figure, section') || {}).id || ''}: dot on "${t.textContent.trim()}"`);
        if (lines.some(l => l.left <= r.right - 1 && l.right >= r.left + 1 && l.top <= r.bottom - 2 && l.bottom >= r.top + 2)) out.linelabel.push(`${(sv.closest('figure, section') || {}).id || ''}: "${t.textContent.trim()}"`); }); });
    // Q-INSET (CX4): a plate's band starts at least 16 px left of the text column (not at the text's own edge)
    out.inset = [];
    if (W > 1100) document.querySelectorAll('.plate').forEach(p => { const s = getComputedStyle(p), b = p.getBoundingClientRect();
      const m = s.clipPath.match(/inset\(([^)]*)\)/); let left = b.left - (s.boxShadow === 'none' ? 0 : 1e4);
      if (m) { const v = m[1].split(/\s+/).map(parseFloat); const l = v.length === 1 ? v[0] : v.length < 4 ? v[1] : v[3]; left = Math.max(left, b.left + l); }
      const textLeft = Math.min(...[...p.querySelectorAll('.plate-head, figure, .vis-target')].map(e => e.getBoundingClientRect().left).filter(x => x > 0));
      if (textLeft - left < 16) out.inset.push(`${p.dataset.scene} band ${Math.round(textLeft - left)} px from the text`); });
    // Q-LEGEND words (CX6): no mode-bound words ("dark bars", "light bars") in a legend
    out.legword = [...document.querySelectorAll('.vis-legend, .legend')].filter(l => /\b(dark|light) bars\b/i.test(l.textContent)).map(l => l.textContent.trim().slice(0, 50));
    // Q-SPOTPROMPT (CX8): a tap aid asks what its listening target says, not a fixed "Tap on every ONE"
    out.spotprompt = [...document.querySelectorAll('figure.vis-spot')].filter(f => /every ONE/.test(f.innerText) && !/ONE/.test((f.querySelector('.vis-target') || {}).textContent || '')).map(f => f.id);
    // Q-THUMB (CX10): Meanwhile pictures are not cropped to the band (heads, guitars)
    out.thumb = [...document.querySelectorAll('.mw-card .img img')].filter(i => vis(i) && getComputedStyle(i).objectFit === 'cover').length;
    // Q-STACK (CX11): a listening card's strip never stacks two marks at one place
    out.stack = [];
    document.querySelectorAll('.sp-strip').forEach(st => { const xs = [...st.querySelectorAll('.sp-mark')].map(m => [parseFloat(m.style.left), parseFloat(m.style.top) || 0]); xs.forEach(([x, t], i) => { if (xs.some(([y, u], j) => j < i && Math.abs(x - y) < 1 && t === u)) out.stack.push(`${x.toFixed(1)}%`); }); });
    // Q-OVERDRAW (CZ6): no demo note bar is drawn over a later one (overlapping boxes that start at different times)
    out.overdraw = [];
    document.querySelectorAll('.demo .grid-svg').forEach(sv => { if (!vis(sv)) return; const rs = [...sv.querySelectorAll('rect.n')].map(r => r.getBoundingClientRect());
      rs.forEach((a, i) => rs.forEach((b, j) => { if (j <= i || Math.abs(a.left - b.left) < 1) return; const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (ox > 0.5 && oy > 0.5) out.overdraw.push(`${(sv.closest('.demo').querySelector('h3, h4') || {}).textContent}: bars at ${Math.round(a.left)} and ${Math.round(b.left)} px overlap`); })); });
    out.overdraw = [...new Set(out.overdraw)];
    // Q-TABTOP: the record tabs' titles in one row start on one line (a button centred a shorter title lower)
    out.tabtop = [];
    document.querySelectorAll('.cg-tabs').forEach(tb => { const rows = {}; tb.querySelectorAll('.cg-tab').forEach(t => { const r = t.getBoundingClientRect(), b = t.querySelector('b'); if (!r.width || !b) return; (rows[Math.round(r.top)] = rows[Math.round(r.top)] || []).push(b.getBoundingClientRect().top - r.top); });
      Object.values(rows).forEach(v => { if (v.length > 1 && Math.max(...v) - Math.min(...v) > 1.5) out.tabtop.push(`titles at ${[...new Set(v.map(x => Math.round(x)))].join(', ')} px from their tab tops`); }); });
    // Q-RAWTAG: no rendered text shows a literal tag, an escaped entity or a markdown marker (design 59c5994: <em> in the guide tabs)
    out.rawtag = [];
    { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) { const t = n.nodeValue; if (!t || !/[<&*\[\]_|{}]/.test(t)) continue; const el = n.parentElement; if (!el || el.closest('script, style, noscript, code, pre, template')) continue;
        if (/<\/?[a-z][a-z0-9]*[\s>]|&(lt|gt|amp|quot|#\d+);|\*\*|\[\[|\]\]|\{\{|\}\}|\|cc-|__[A-Za-z]|\|\s*:?-{3,}:?\s*\||^\s*\|\s/i.test(t) && vis(el)) out.rawtag.push(`${el.tagName.toLowerCase()}.${(el.getAttribute('class') || '').toString().slice(0, 20)}: "${t.trim().slice(0, 50)}"`); } }
    out.rawtag = [...new Set(out.rawtag)];
    // Q-ROLLINK: a cover roll and a guide's strip show notes in their first window (design 59c5994: a roll of staff 1, silent)
    out.rollink = [];
    // ...but a cover whose Play is a record with no score draws none (director 2026-11-30: never notes that are not
    // sounding; Q-HEADSTRIP in check-signal checks its light)
    const hring = document.querySelector('.cv-play'), hg = hring && ((window.CH && CH.guides) || [])[+hring.dataset.track];
    const recCover = !!hg && !(hg.score && hg.score.notes && hg.score.notes.length);
    document.querySelectorAll('.roll-svg').forEach(sv => { if (!vis(sv)) return;
      if (recCover && sv.closest('.cv-roll')) { const k = [...sv.querySelectorAll('ellipse, circle, rect')].filter(e => !e.closest('defs, clipPath, .rlight')).length; if (k) out.rollink.push(`cover roll of a record with no score: ${k} note marks of another piece`); return; }
      const k = [...sv.querySelectorAll('ellipse, circle, rect')].filter(e => !e.closest('defs, clipPath') && !e.matches('.cb, .ca')).length; if (k < 3) out.rollink.push(`cover roll: ${k} note marks`); });
    { const gs = (window.CH && CH.guides) || [], tabs = [...document.querySelectorAll('.cg-tab')], cur = Math.max(0, tabs.findIndex(t => t.getAttribute('aria-selected') === 'true')), g = gs[cur], st = document.querySelector('.sm-lg-staff');
      if (g && g.score && g.score.notes && g.score.notes.some(n => n[1] < 6000) && st && vis(st) && !st.querySelector('ellipse.nh')) out.rollink.push(`guide strip of "${g.title}": no notes at the start`); }
    // Q-CLAMP: no text on the page is cut by CSS line-clamp (its ellipsis follows any character, or none); a cut ends on a word and one "…"
    out.clamp = [];
    document.querySelectorAll('body *').forEach(el => { if (el.closest('svg, script, style')) return; const cs = getComputedStyle(el), lc = cs.webkitLineClamp || cs.getPropertyValue('-webkit-line-clamp');
      if (!el.querySelector(':scope > .mw-cut-v, :scope > .sm-cut-v') && (!lc || lc === 'none')) return; if (!vis(el)) return;   // every element the CSS clamps, or one the script cut
      const name = `${el.tagName.toLowerCase()}.${(el.getAttribute('class') || '').split(' ')[0]} "${el.textContent.trim().slice(0, 24)}"`;
      const v = el.querySelector(':scope > .mw-cut-v, :scope > .sm-cut-v');   // the course's cut, or the studio's (4cc75f5)
      if (!v && lc && lc !== 'none' && el.scrollHeight > el.clientHeight + 2) out.clamp.push(`${name}: cut by CSS line-clamp`);
      if (v) { const tx = v.textContent; if (!/[\p{L}\p{N})\]'"’”]…$/u.test(tx)) out.clamp.push(`${name}: cut ends "${tx.slice(-6)}"`); if (!el.querySelector('.mw-sr, .sm-sr')) out.clamp.push(`${name}: no full text for screen readers`); } });
    // Q-FORMKEYS (CZ12): every block of a drawn form chart that has a letter (A-E) shows it, at every width
    out.formkeys = [];
    document.querySelectorAll('svg.vis-svg').forEach(sv => { if (!vis(sv)) return; sv.querySelectorAll('rect.fm[data-b]').forEach(r => { const m = (r.getAttribute('class') || '').match(/f-([A-E])\b/); if (!m) return;
      const rx = +r.getAttribute('x'), rw = +r.getAttribute('width');   // by data-b, else (older builds) the letter drawn inside the block
      const k = sv.querySelector(`text.fm-k[data-b="${r.dataset.b}"]`) || [...sv.querySelectorAll('text.fm-k')].find(t => +t.getAttribute('x') >= rx - 1 && +t.getAttribute('x') <= rx + rw + 1 && t.textContent.trim());
      if (!k || k.textContent.trim() !== m[1]) out.formkeys.push(`${(sv.closest('figure') || {}).id}: block ${r.dataset.b} (${m[1]}, ${Math.round(r.getBoundingClientRect().width)} px) has no letter`); }); });
    // Q-ANSWERLABELS (director, CZ12): every label of an aid's own data that its answer names, and every letter it names
    // ("lettered B", "the B blocks"), is visible in the figure
    out.anslab = [];
    document.querySelectorAll('figure.vis[data-vis]').forEach(f => { const d = ((window.CH && CH.vis) || {})[f.dataset.vis], a = f.querySelector('.vis-answer'); if (!d || !a || !vis(f)) return;
      const ans = a.textContent.replace(/[“”]/g, '"'), norm = x => x.toLowerCase().replace(/\s+/g, ' ').trim();
      const shown = [...f.querySelectorAll('svg text, .sm-form-lab, .sm-form-l, .vis-legend, .fm-list li')].filter(e => e.textContent.trim() && getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().width).map(e => norm(e.textContent));
      const labels = (d.sections || []).map(x => x.label).concat((d.marks || []).map(m => String(m[1]))).filter(Boolean);
      labels.forEach(L => { if (ans.includes('"' + L + '"') && !shown.some(x => x === norm(L) || x.includes(norm(L)))) out.anslab.push(`${f.id}: the answer names "${L}", not shown`); });
      const letters = new Set([...ans.matchAll(/\blettered ([A-E])\b|\bblocks? ([A-E])\b|\b([A-E]) blocks?\b/g)].map(m => m[1] || m[2] || m[3]));
      letters.forEach(Lt => { if (!shown.includes(norm(Lt))) out.anslab.push(`${f.id}: the answer names the letter ${Lt}, not shown`); }); });
    // Q-CLIPNUM (CY2): a listening card numbers its clips 1..n, each with its own mark
    out.clipnum = [];
    document.querySelectorAll('.sp-card').forEach(c => { const ns = [...c.querySelectorAll('.sp-clip')].map(b => +b.dataset.n), ms = [...c.querySelectorAll('.sp-mark')].map(m => +m.dataset.n);
      const ok = ns.every((n, i) => n === i + 1) && ms.length === ns.length && ns.every(n => ms.includes(n));
      if (!ok) out.clipnum.push(`${(c.querySelector('.sp-t') || {}).textContent}: list ${ns.join(',')}, marks ${ms.join(',')}`); });
    // Q-FORMPOS (CX3): a drawn form chart's label starts inside its own block (or within 6 px of it), never under an earlier one;
    // and a block 20 px wide or more carries a label
    out.formpos = [];
    // Q-FORMLIST (course review re-walk M2): on a phone, and wherever a chart has 8 blocks or more, a drawn form chart lists
    // its labels under the drawing in block order (letter, label, time), at 12 px or more: ch 4 scene 4 set 11 labels in a
    // 5-row staircase, out of order, about 9 px at 390
    out.formlist = [];
    document.querySelectorAll('svg.vis-svg').forEach(sv => { const bl = sv.querySelectorAll('rect.fm[data-b]'); if (!bl.length || !vis(sv)) return;
      const fig = sv.closest('figure'), name = fig ? fig.id : '?', ol = fig && fig.querySelector('ol.fm-list');
      // a drawn chart's labels take at most two rows; more, and a label reads as the next block's (design on 9d0ddd3: ES
      // ch 10 scene 5 at 1440, three rows, "El sonido más brillante" under block 4): such a chart lists its labels too
      if (!ol) { const ys = new Set([...sv.querySelectorAll('text.fm-l')].map(t => Math.round(t.getBBox().y))); if (ys.size > 2) { out.formlist.push(`${name}: labels in ${ys.size} rows, no list`); return; } }
      if (innerWidth >= 760 && bl.length < 8 && !ol) return;
      if (!ol) { out.formlist.push(`${name}: ${bl.length} blocks, no list of labels`); return; }
      const lis = [...ol.querySelectorAll('li')];
      if (lis.length !== bl.length) out.formlist.push(`${name}: ${lis.length} rows for ${bl.length} blocks`);
      if (lis.some((l, i) => +l.dataset.b !== i)) out.formlist.push(`${name}: rows out of block order`);
      const small = lis.filter(l => parseFloat(getComputedStyle(l.querySelector('.fm-li-l') || l).fontSize) < 12);
      if (small.length) out.formlist.push(`${name}: ${small.length} rows under 12 px`); });
    document.querySelectorAll('svg.vis-svg').forEach(sv => { const blocks = [...sv.querySelectorAll('rect.fm[data-b]')]; if (!blocks.length || !vis(sv) || (sv.closest('figure') && sv.closest('figure').querySelector('ol.fm-list'))) return;   // a listed chart's labels are its list (Q-FORMLIST)
      const fig = sv.closest('figure'), name = fig ? fig.id : '?';
      blocks.forEach(r => { const b = r.getBoundingClientRect(), labs = [...sv.querySelectorAll(`text.fm-l[data-b="${r.dataset.b}"]`)];
        labs.forEach(l => { const lb = l.getBoundingClientRect(); if (lb.left < b.left - 6 || lb.left > b.right) out.formpos.push(`${name}: "${l.textContent}" at ${Math.round(lb.left)} px, its block ${Math.round(b.left)}-${Math.round(b.right)}`); });
        if (!labs.length && b.width >= 20) out.formpos.push(`${name}: block ${r.dataset.b} (${Math.round(b.width)} px) has no label`); });
      // (a label that pushes the next block's label down a row is a regression rule: check-overlap.mjs, form-push)
    });
    // Q-PGAP (design minor on d2f5a93 and 783d462: ch 1 "Ahora una cantante de verdad", ch 4, ch 10): a prose paragraph
    // after another block (paragraph, notes fold, list, figure) starts at least 8 px below it (a .sn-d fold between two
    // paragraphs broke ".prose p + p")
    out.pgap = [];
    document.querySelectorAll('.prose p').forEach(e => { if (!vis(e)) return; let pv = e.previousElementSibling;
      while (pv && !vis(pv)) pv = pv.previousElementSibling;
      if (!pv || /^H[1-6]$|^SUMMARY$/.test(pv.tagName) || pv.closest('aside') || pv.matches('.hear, .hear-from')) return;   // a hear line leads into its paragraph
      const g = e.getBoundingClientRect().top - pv.getBoundingClientRect().bottom;
      if (g > -20 && g < 8) out.pgap.push(   // (far negative: a margin figure beside the paragraph, not above it)
        `"${e.textContent.replace(/\s+/g, ' ').trim().replace(/^\d+/, '').slice(0, 40)}" ${Math.round(g)} px under a ${pv.tagName.toLowerCase()}${pv.className ? '.' + String(pv.className).split(' ')[0] : ''}`); });
    // Q-SPOTDUP (CX8): no tap aid repeats its figure's Listen-for line; a tap panel with its own background has an inset
    out.spotdup = [];
    document.querySelectorAll('figure.vis-spot').forEach(f => { const t = (f.querySelector('.vis-target') || {}).textContent || '', p = f.querySelector('.sm-spot-prompt');
      if (p && vis(p) && t.trim() && p.textContent.trim() === t.trim()) out.spotdup.push(`${f.id}: prompt repeats the target`);
      const box = f.querySelector('.vis-box'), cs = box && getComputedStyle(box);
      if (box && f.querySelector('.sm-spot') && (cs.backgroundImage !== 'none' || !/rgba\(0, 0, 0, 0\)|transparent/.test(cs.backgroundColor)) && parseFloat(cs.paddingLeft) < 10) out.spotdup.push(`${f.id}: panel inset ${cs.paddingLeft}`); });
    // Q-MARKER: a list rendered as a paragraph keeps its "- " / "* " markers in the text
    out.marker = [];
    document.querySelectorAll('p, li, dd, figcaption, td, summary').forEach(e => { const t = e.innerText || ''; if (/(^|\n|[.:;!?]\s+)[-*]\s+\S/.test(t) && !e.closest('script, style')) out.marker.push(t.trim().slice(0, 50)); });
    // Q-KEYS (C4, ported from studio qa-regress): each keyboard holds exactly its range strip's lit keys, every key inside its card;
    // and no keyboard scrolls or runs past the page
    // a keyboard wider than its card may scroll sideways only with its cue line showing (studio SX2: one row of whole keys)
    out.keys = [...document.querySelectorAll('.sm-ie-kb.sm-ie-play')].filter(k => { if (!vis(k)) return false;
      const sc = k.closest('.sm-ie-kbscroll') || k, cue = sc.parentElement && sc.parentElement.querySelector('.sm-ie-kbcue');
      const over = sc.scrollWidth > sc.clientWidth + 1, cued = cue && !cue.hidden && vis(cue);
      return sc.getBoundingClientRect().right > W + 1 || (over && !cued); }).length;
    out.c4 = [...document.querySelectorAll('.sm-ie-card')].map(c => {
      const lit = [...c.querySelectorAll('.sm-ie-range span.in')].map(k => +k.dataset.m), keys = [...c.querySelectorAll('.sm-ie-rows span:not(.pad), .sm-ie-play span:not(.pad)')].filter(k => k.dataset.m).map(k => [+k.dataset.m, k.getBoundingClientRect()]);
      if (!lit.length || !keys.length) return null;
      const hostEl = c.querySelector('.sm-ie-kbscroll') || c.querySelector('.sm-ie-rows') || c.querySelector('.sm-ie-play'), host = hostEl.getBoundingClientRect(), ms = keys.map(k => k[0]);
      const scrolls = hostEl.matches('.sm-ie-kbscroll') && hostEl.scrollWidth > hostEl.clientWidth + 1;   // keys out of view are reachable by scrolling (with its cue)
      const outside = scrolls ? 0 : keys.filter(([, r]) => r.left < host.left - 1 || r.right > host.right + 1).length;
      return (Math.min(...ms) === Math.min(...lit) && Math.max(...ms) === Math.max(...lit) && !outside) ? null : (c.querySelector('.sm-ie-name') || {}).textContent;
    }).filter(Boolean);
    // Q-KEYROW (CX2): a "Play a note" keyboard is one row of whole keys (no wrapped, uneven rows)
    out.keyrow = [...document.querySelectorAll('.sm-ie-card')].filter(c => { const ws = [...c.querySelectorAll('.sm-ie-play span.w, .sm-ie-rows span.w')].filter(k => k.getBoundingClientRect().height);
      return ws.length && new Set(ws.map(k => Math.round(k.getBoundingClientRect().top))).size > 1; }).map(c => (c.querySelector('.sm-ie-name') || {}).textContent);
    // Q-STRIP (C14, ported): a record strip draws notes or says it has no score
    out.strip = [...document.querySelectorAll('.sm-lg-staff, .sm-kit-staff')].filter(st => st.getBoundingClientRect().width && !st.querySelector('ellipse.nh') && !st.querySelector('text.snone') && st.querySelector('rect.sec')).length;
    // Q-LEDGER (C19, C29): notes drawn a staff space or more above or below the staff come with ledger lines
    out.ledger = [...document.querySelectorAll('.sm-lg-staff, .sm-kit-staff')].filter(st => {
      const ys = [...st.querySelectorAll('line.ln')].map(l => +l.getAttribute('y1')); if (ys.length < 5) return false;
      const top = Math.min(...ys), bot = Math.max(...ys), gap = (bot - top) / 4;
      const far = [...st.querySelectorAll('ellipse.nh')].filter(e => { const y = +e.getAttribute('cy'); return y < top - gap * 0.9 || y > bot + gap * 0.9; }).length;
      return far > 0 && !st.querySelector('line.ledger');
    }).length;
    // Q-HEADLABEL (C21): no strip label sits under the fixed playhead
    out.headlabel = [];
    document.querySelectorAll('.sm-lg-strip, .sm-kit-strip').forEach(st => { const li = st.querySelector('.sm-lg-light, .sm-kit-light'); if (!li || !vis(st)) return; const lb = li.getBoundingClientRect(), x = lb.left + lb.width / 2;
      st.querySelectorAll('text.slab').forEach(t => { const r = t.getBoundingClientRect(); if (r.width && r.left < x && r.right > x) out.headlabel.push(t.textContent); }); });
    // Q-BASS (C28): a guide strip draws the whole pitch span of the record's notes in view (the march's bass too)
    out.bass = [];
    { const tabs = [...document.querySelectorAll('.cg-tab')], cur = Math.max(0, tabs.findIndex(t => t.getAttribute('aria-selected') === 'true'));
      const g = (window.CH && CH.guides || [])[cur], st = document.querySelector('.sm-lg-staff');
      const notes = g && g.score && g.score.notes || [];
      if (st && notes.length) {
        const ys = [...st.querySelectorAll('ellipse.nh')].map(e => +e.getAttribute('cy')), ln = [...st.querySelectorAll('line.ln')].map(l => +l.getAttribute('y1'));
        const early = notes.filter(n => n[1] < 12000).map(n => n[3]);
        if (ys.length > 8 && ln.length >= 5 && early.length) {
          const lys = [...new Set(ln.map(v => Math.round(v * 10) / 10))].sort((a, b) => a - b), gap = Math.min(...lys.slice(1).map((v, i) => v - lys[i]).filter(d => d > 0.5)),   /* one staff space (a grand staff has ten lines) */ drawn = (Math.max(...ys) - Math.min(...ys)) / gap, want = (Math.max(...early) - Math.min(...early)) / 3.5;
          if (want > 6 && drawn < want * 0.5) out.bass.push(`${(g.title || 'record')}: draws ${drawn.toFixed(1)} of ${want.toFixed(1)} staff spaces`);
        }
      } }
    // Q-ACC (C28): an accompaniment drawn in an aid or demo is visible (pale, but at 1.2:1 or more against its drawing paper)
    out.acc = [];
    {
      const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
      const rgb = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); return [...cx.getImageData(0, 0, 1, 1).data].slice(0, 3); };
      const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
      document.querySelectorAll('.vis-svg .ct-acc, .grid-svg .n.acc').forEach(a => { if (out.acc.length > 3) return; let bg = 'rgb(255,255,255)'; for (let e = a.closest('svg'); e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor; if (c && c !== 'rgba(0, 0, 0, 0)') { bg = c; break; } }
        const s = getComputedStyle(a), fill = s.fill && s.fill !== 'none' ? s.fill : bg; const L1 = lum(rgb(fill)), L2 = lum(rgb(bg)), ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
        const strokeOk = s.stroke && s.stroke !== 'none' && parseFloat(s.strokeWidth) >= 1 && (() => { const L3 = lum(rgb(s.stroke)); return (Math.max(L3, L2) + 0.05) / (Math.min(L3, L2) + 0.05) >= 2; })();
        if (ratio < 1.2 && !strokeOk) out.acc.push(`${(a.closest('figure, section') || {}).id || ''} ${ratio.toFixed(2)}`); });
    }
    return out;
  }, [w]);

  say(slug, w, 'Q-WIDTH (C2)', r.width.sw <= w + 1 && !r.width.wide.length && !r.width.cut.length, `page ${r.width.sw} px; ${r.width.wide.join(', ')}; cut at the edge: ${r.width.cut.join(', ')}`);
  say(slug, w, 'Q-NOTES (C7)', !r.notes.length, r.notes.slice(0, 5).join('; '));
  // Q-WIDTH320 (design, early major on ceb3dd1, 2026-11-28): at 320 the bar's doors and sound control ran 51 px past the
  // edge (page 371 px; the layout viewport widens and taps land off). On a phone pass, again at 320: the page no wider
  // than the screen, and no element of the header bar past its right edge
  if (w < 760) {
    // Q-CVSPAN (design major on 783d462): at 390 and 320 the hero's count line stays inside its box and off the hero
    // picture (each count was nowrap and ran past its 156 px box into the painting: "2 partituras tocadas por computadora")
    const cvs = [];
    for (const vw of [390, 320]) {
      await page.setViewportSize({ width: vw, height: 800 }); await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(400);
      (await page.evaluate(cvspanProbe)).forEach(x => cvs.push(`${vw}: ${x}`));
    }
    say(slug, w, 'Q-CVSPAN', !cvs.length, `${cvs.length}: ${cvs.slice(0, 3).join('; ')}`);
    // Q-PHONETEX (design major on 783d462): on a phone the kit's boxes draw on flat colour in light mode too (computed
    // --era-texture is none at 390 and 320; the phone rule lost on specificity to the light-mode era rules)
    const ptex = [];
    for (const vw of [390, 320]) {
      await page.setViewportSize({ width: vw, height: 800 }); await page.waitForTimeout(250);
      const v = await page.evaluate(() => [document.documentElement.dataset.mode || 'light', getComputedStyle(document.body).getPropertyValue('--era-texture').trim()]);
      if (v[0] !== 'dark' && v[1] && v[1] !== 'none') ptex.push(`${vw} ${v[0]}: --era-texture ${v[1].slice(0, 50)}`);
    }
    say(slug, w, 'Q-PHONETEX', !ptex.length, ptex.join('; '));
    await page.setViewportSize({ width: 320, height: 800 }); await page.waitForTimeout(500);
    const n320 = await page.evaluate(() => {
      const de = document.documentElement, sw = Math.max(de.scrollWidth, document.body.scrollWidth), cw = de.clientWidth;
      const past = [...document.querySelectorAll('header.bar *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > cw + 0.5; })
        .map(e => `${e.tagName.toLowerCase()}.${String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).split(' ')[0]} to ${Math.round(e.getBoundingClientRect().right)}`);
      return { sw, cw, past: [...new Set(past)].slice(0, 4) };
    });
    // every record tab too: a guide's credit draws only for the chosen record (ch 7, 5, 6, 10: a bare licence URL in a
    // credit could not break at 280 px and widened the page to 348 px only once its tab was chosen)
    const tabWide = [];
    const nTabs = await page.locator('.cg-tab').count();
    for (let i = 0; i < nTabs; i++) {
      const tab = page.locator('.cg-tab').nth(i);
      if (!(await tab.isVisible())) continue;
      await tab.click(); await page.waitForTimeout(350);
      const v = await page.evaluate(() => [Math.max(document.documentElement.scrollWidth, document.body.scrollWidth), document.documentElement.clientWidth,
        ((document.querySelectorAll('.cg-tab')[0] && document.querySelector('.cg-tab[aria-selected="true"] b')) || {}).textContent || '']);
      if (v[0] > v[1] + 1) tabWide.push(`tab "${String(v[2]).trim().slice(0, 24)}" ${v[0]} px`);
    }
    if (nTabs) { await page.locator('.cg-tab').first().click(); await page.waitForTimeout(300); }
    await page.setViewportSize({ width: w, height: 844 }); await page.waitForTimeout(400);
    say(slug, w, 'Q-WIDTH320', n320.sw <= n320.cw + 1 && !n320.past.length && !tabWide.length, `at 320: page ${n320.sw} px (screen ${n320.cw}); past the edge: ${n320.past.join(', ')}; ${tabWide.join('; ')}`);
  }
  say(slug, w, 'Q-LEGEND (C5)', !r.legend.length, r.legend.join('; '));
  say(slug, w, 'Q-TINY (C6)', !r.tiny.length, r.tiny.join(', '));
  if (w > 1000) say(slug, w, 'Q-FORM (C8)', !r.form.length, r.form.join('; '));
  say(slug, w, 'Q-FOLD (C9)', !r.fold.length, [...new Set(r.fold)].join('; '));
  say(slug, w, 'Q-STRIKE (C13)', !r.strike.length, r.strike.join(', '));
  if (w > 1100) say(slug, w, 'Q-RAIL (C12)', !r.rail, `${r.rail} plates without the content-edge clip`);
  say(slug, w, 'Q-BAR (C1)', !r.bar.length, `gap ${r.bar.join(', ')} px`);
  say(slug, w, 'Q-TABS (C17)', !r.tabs, 'record tabs scroll out of view');
  // Q-TABROW (CR7, design 2026-11-26): on a wide screen the record tabs sit in even columns, as many to a row as fit at
  // 180 px (a wrapping flex row went ragged: one tab per line in ch 2 and 3)
  if (w > 1000) {
    const rag = await page.evaluate(() => [...document.querySelectorAll('.cg-tabs')].filter(t => t.getBoundingClientRect().width > 0).map(t => {
      const tabs = [...t.querySelectorAll('.cg-tab')], W = t.getBoundingClientRect().width, per = Math.max(1, Math.floor((W + 22) / (180 + 22)));
      const rows = new Set(tabs.map(b => Math.round(b.getBoundingClientRect().top))).size, need = Math.ceil(tabs.length / per);
      const ws = tabs.map(b => b.getBoundingClientRect().width), uneven = Math.max(...ws) - Math.min(...ws) > 2;
      return rows !== need || uneven ? `${tabs.length} tabs in ${rows} rows (${need} expected)${uneven ? ', uneven widths' : ''}` : null;
    }).filter(Boolean));
    say(slug, w, 'Q-TABROW (CR7)', !rag.length, rag.join('; '));
  }
  // Q-TABROW on a phone (director 2026-11-27: six tabs are tightest on the smallest phones): the record tabs sit in two
  // even columns, ceil(n / 2) rows, every tab inside the strip, none overlapping another, no tab title cut; at 390 and 320
  if (w < 760) { const phoneRows = () => page.evaluate(() => [...document.querySelectorAll('.cg-tabs')].filter(t => t.getBoundingClientRect().width > 0).flatMap(t => {
      const S = t.getBoundingClientRect(), tabs = [...t.querySelectorAll('.cg-tab')].filter(b => b.getBoundingClientRect().width > 0), out = [];
      const R = tabs.map(b => b.getBoundingClientRect()), rows = new Set(R.map(r => Math.round(r.top))).size, need = Math.ceil(tabs.length / 2);
      if (tabs.length > 1 && rows !== need) out.push(`${tabs.length} tabs in ${rows} rows (${need} expected)`);
      // an odd last tab spans the strip (design on 9d0ddd3: no empty half-row under a rule; Q-ODDCELL); the others stay even
      const spans = tabs.length % 2 === 1 && Math.abs(R[R.length - 1].width - S.width) <= 2, ws = (spans ? R.slice(0, -1) : R).map(r => r.width);
      if (Math.max(...ws) - Math.min(...ws) > 2) out.push(`uneven widths ${Math.round(Math.min(...ws))}-${Math.round(Math.max(...ws))} px`);
      tabs.forEach((b, i) => { const r = R[i], tl = (b.querySelector('b') || b).textContent.trim().slice(0, 24);
        if (r.left < S.left - 1 || r.right > S.right + 1) out.push(`"${tl}" outside the strip`);
        const ti = b.querySelector('b'); if (ti && ti.scrollWidth > ti.clientWidth + 1 && getComputedStyle(ti).overflow !== 'visible') out.push(`"${tl}" cut`);
        R.forEach((q, j) => { if (j > i && r.left < q.right - 1 && q.left < r.right - 1 && r.top < q.bottom - 1 && q.top < r.bottom - 1) out.push(`"${tl}" overlaps tab ${j + 1}`); }); });
      return out; }));
    const t390 = await phoneRows(); await page.setViewportSize({ width: 320, height: 800 }); await page.waitForTimeout(500);
    const t320 = await phoneRows(); await page.setViewportSize({ width: w, height: 844 }); await page.waitForTimeout(400);
    say(slug, w, 'Q-TABROW phone (CR7, 390 and 320)', !t390.length && !t320.length, `390: ${t390.slice(0, 3).join('; ')}${t320.length ? ` | 320: ${t320.slice(0, 3).join('; ')}` : ''}`); }
  // Q-MIDDOT (design, 473ca9a sheet): a "·" separator binds to the item before it and never starts a line
  { const md = await page.evaluate(() => { const out = [], tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = tw.nextNode(); n; n = tw.nextNode()) { const s = n.textContent; if (!s.includes('·')) continue;
        const el = n.parentElement; if (!el || !el.getClientRects().length || getComputedStyle(el).visibility === 'hidden') continue;
        for (let i = s.indexOf('·'); i >= 0; i = s.indexOf('·', i + 1)) { let j = i - 1; while (j >= 0 && /\s/.test(s[j])) j--; if (j < 0) continue;
          const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); const a = r.getBoundingClientRect(); r.setStart(n, j); r.setEnd(n, j + 1); const b = r.getBoundingClientRect();
          if (a.width && b.width && a.top > b.bottom - 2) out.push(`"${s.slice(Math.max(0, i - 18), i + 12).trim()}"`); } }
      return [...new Set(out)].slice(0, 6); });
    say(slug, w, 'Q-MIDDOT (sheet)', !md.length, `${md.length} line-start "·": ${md.join('; ')}`); }
  // Q-RECGAP (design, 473ca9a sheet): on a phone the text after THE RECORD card starts 20 px or more under it
  if (w < 760) { const gap = await page.evaluate(() => [...document.querySelectorAll('.sp-card')].filter(c => c.getBoundingClientRect().height > 0).map(c => {
      const cb = c.getBoundingClientRect().bottom, sc = c.closest('section') || document.body;
      const tops = [...sc.querySelectorAll('p, h3, h4, figure, ul, ol, details')].filter(e => !c.contains(e) && e !== c && e.getBoundingClientRect().height > 0).map(e => e.getBoundingClientRect().top).filter(y => y >= cb - 1);
      if (!tops.length) return null; const g = Math.min(...tops) - cb; return g < 20 ? `${Math.round(g)} px under "${(c.querySelector('.sp-t') || c).textContent.trim().slice(0, 30)}"` : null; }).filter(Boolean));
    say(slug, w, 'Q-RECGAP (sheet)', !gap.length, gap.join('; ')); }
  // Q-FORMCUT (CR6, design 2026-11-26): no form-bar label is cut by its block: a letter or label shows whole inside its
  // block or not at all (the legend names every block); at 390 and again at 320
  if (w < 760) { const cutF = async () => page.evaluate(() => [...document.querySelectorAll('.sm-form-b')].filter(b => b.getBoundingClientRect().width > 0).flatMap(b => {
      const br = b.getBoundingClientRect();
      return [...b.querySelectorAll('.sm-form-l, .sm-form-lab')].filter(s => { const r = s.getBoundingClientRect(), cs = getComputedStyle(s); return r.width > 0 && cs.display !== 'none' && cs.visibility !== 'hidden' && s.textContent.trim(); })
        .filter(s => { const r = s.getBoundingClientRect(); return s.scrollWidth > s.clientWidth + 1 || r.left < br.left - 1 || r.right > br.right + 1; })
        .map(s => `"${s.textContent.trim().slice(0, 16)}" in a ${Math.round(br.width)} px block`); }).concat(
      [...document.querySelectorAll('svg.vis-svg text.fm-k:not(.above)')].filter(x => x.textContent.trim() && x.getBoundingClientRect().width > 0).flatMap(x => {
        const blk = x.ownerSVGElement.querySelector(`rect.fm[data-b="${x.getAttribute('data-b')}"]`); if (!blk) return [];
        const r = x.getBoundingClientRect(), br = blk.getBoundingClientRect();
        return r.left < br.left + 2 || r.right > br.right - 2 ? [`"${x.textContent.trim()}" in a ${Math.round(br.width)} px block`] : []; })));
    const f390 = await cutF();
    await page.setViewportSize({ width: 320, height: 800 }); await page.waitForTimeout(500); const f320 = await cutF(); await page.setViewportSize({ width: w, height: 844 }); await page.waitForTimeout(400);
    say(slug, w, 'Q-FORMCUT (CR6)', !f390.length && !f320.length, `390: ${f390.slice(0, 4).join('; ')}${f320.length ? ` | 320: ${f320.slice(0, 4).join('; ')}` : ''}`); }
  // Q-SEGFIT (CR11, design 2026-11-26): a listening guide's form-bar letter that is drawn shows whole with 3 px clear of
  // its segment's edges (the dividers), measured as its text box (a Range) against the segment; every guide tab, at this
  // width and, on a phone, again at 320
  { const segF = () => page.evaluate(() => { const out = [];
      document.querySelectorAll('nav.sm-lg-formbar').forEach(nb => { if (!nb.getBoundingClientRect().width) return;
        [...nb.querySelectorAll('a.sm-lg-seg')].forEach((sg, i) => { const cs = getComputedStyle(sg), sb = sg.getBoundingClientRect();
          if (sg.classList.contains('tight') || !sg.textContent.trim() || !sb.width || cs.visibility === 'hidden' || cs.color === 'rgba(0, 0, 0, 0)') return;
          const rg = document.createRange(); rg.selectNodeContents(sg); const tb = rg.getBoundingClientRect(), right = sb.right - tb.right, left = tb.left - sb.left - (i ? 1 : 0);
          if (right < 3 || (i && left < 3)) out.push(`"${sg.textContent.trim().slice(0, 12)}" ${right < 0 ? `cut by ${(-right).toFixed(1)} px` : `${Math.min(right, i ? left : 9).toFixed(1)} px clear`} in a ${sb.width.toFixed(1)} px segment`); }); });
      return out; });
    const tabs = page.locator('.cg-tab'), nt = await tabs.count(), bad = [];
    for (const vw of w < 760 ? [w, 320] : [w]) {
      if (vw !== w) { await page.setViewportSize({ width: vw, height: 800 }); await page.waitForTimeout(500); }
      for (let i = 0; i < Math.max(nt, 1); i++) {
        if (nt) { const tb = tabs.nth(i); if (!(await tb.isVisible())) continue; await tb.scrollIntoViewIfNeeded(); await tb.click(); await page.waitForTimeout(500); }
        for (const x of await segF()) bad.push(`${vw} guide ${i + 1}: ${x}`);
      }
    }
    if (w < 760) { await page.setViewportSize({ width: w, height: 844 }); await page.waitForTimeout(400); }
    if (nt) { await tabs.nth(0).click(); await page.waitForTimeout(400); }
    say(slug, w, 'Q-SEGFIT (CR11)', !bad.length, `${bad.length}: ${bad.slice(0, 5).join('; ')}`); }
  // Q-PADNAME (CH9-B, design gate on faae907, 2026-11-27): every explorer percussion pad ("Play a sound") names its
  // sound; a pad reading "Key 73" is the module's fallback for a General MIDI drum it has no name for (studio's DRUM_NAMES)
  { const pads = await page.evaluate(() => [...document.querySelectorAll('.sm-ie-pad')].map(b => b.textContent.trim()).filter(t => /^Key \d+$/.test(t)));
    say(slug, w, 'Q-PADNAME (CH9-B)', !pads.length, `${pads.length}: ${[...new Set(pads)].join(', ')}`); }
  // Q-SCOREPTR (CH9-D, design gate on faae907, 2026-11-27; the CR14 class): a prose sentence that has the reader watch a
  // score or staff ("the score lights up", "watch the lower staff") is followed by a figure that draws a score, or itself
  // names the listening guide, where the synced scores are; ch 9 promised a score beside a clip that draws none
  { const sp = await page.evaluate(() => { const out = [], drawn = e => !!(e && e.querySelector && e.querySelector('.sm-lg-scorebox svg, .sm-lg-score svg'));
      document.querySelectorAll('.prose p').forEach(p => { const tx = p.textContent.replace(/\s+/g, ' ');
        if (!/\b(score|staff)\b[^.]{0,40}\blights up\b|\bwatch the [a-z ]{0,20}\b(staff|score)\b/i.test(tx) || /listening guide/i.test(tx)) return;
        let n = p.nextElementSibling; while (n && n.matches('details.sn-d, aside')) n = n.nextElementSibling;
        if (!n) { let a = p.parentElement; while (a && !a.nextElementSibling) a = a.parentElement; n = a && a.nextElementSibling; }   // a block's last paragraph: the next block (a listening section's intro, then its guide)
        if (!drawn(n)) out.push(`"${tx.trim().slice(0, 60)}" is followed by ${n ? n.tagName.toLowerCase() + (n.querySelector('.hear') ? ' (a clip, no score)' : '') : 'nothing'}`); });
      return out; });
    say(slug, w, 'Q-SCOREPTR (CH9-D)', !sp.length, `${sp.length}: ${sp.slice(0, 3).join('; ')}`); }
  // Q-PHOTOSLOT (CH9-C, design gate on faae907, 2026-11-27; director: the module's fix, for the whole class): an explorer
  // card with no photo shows no empty slot where its neighbours' photos are (the subgrid's first row, .sm-ie-none, 24 px
  // or taller); seen on ch 9's Guitar and Claves and the known Double bass card, at 1440 and 390
  { const slots = await page.evaluate(() => [...document.querySelectorAll('.sm-ie-card')].filter(c => c.getBoundingClientRect().width).map(c => {
      const f = c.firstElementChild; if (!f || !f.matches('.sm-ie-none')) return null; const hh = f.getBoundingClientRect().height;
      return hh >= 24 ? `${(c.querySelector('.sm-ie-name') || {}).textContent || c.id}: ${hh.toFixed(0)} px empty` : null; }).filter(Boolean));
    say(slug, w, 'Q-PHOTOSLOT (CH9-C)', !slots.length, `${slots.length}: ${slots.slice(0, 5).join('; ')}`); }
  // Q-FORMAGAIN (CH9-A, design gate on faae907, 2026-11-27): in a form-blocks row (studio FormBlocks), a block's italic
  // "again" tag that is drawn shows whole inside its block and keeps 2 px clear of the block's big letter (text boxes, as
  // Ranges); seen drawn over the "A" of Amapá's two narrow strains at 1440. At this width and, on a phone, at 320 too
  { const agF = () => page.evaluate(() => { const out = [], box = e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); };
      document.querySelectorAll('.sm-form-row').forEach((row, ri) => { if (!row.getBoundingClientRect().width) return;
        [...row.querySelectorAll('.sm-form-b')].forEach((b, k) => { const ag = b.querySelector('.sm-form-again'), l = b.querySelector('.sm-form-l');
          if (!ag || !l) return; const cs = getComputedStyle(ag); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return;
          const a = box(ag), t = box(l), bb = b.getBoundingClientRect(); if (!a.width) return;
          const gap = Math.max(t.left - a.right, a.left - t.right, t.top - a.bottom, a.top - t.bottom);
          if (gap < 2) out.push(`row ${ri + 1} block ${k + 1} "${l.textContent.trim()}": "again" ${gap < 0 ? 'over' : `${gap.toFixed(1)} px from`} the letter in a ${bb.width.toFixed(0)} px block`);
          else if (a.left < bb.left - .5 || a.right > bb.right + .5 || a.top < bb.top - .5 || a.bottom > bb.bottom + .5) out.push(`row ${ri + 1} block ${k + 1}: "again" runs out of its ${bb.width.toFixed(0)} px block`); }); });
      return out; });
    const bad = [];
    for (const vw of w < 760 ? [w, 320] : [w]) {
      if (vw !== w) { await page.setViewportSize({ width: vw, height: 800 }); await page.waitForTimeout(500); }
      for (const x of await agF()) bad.push(`${vw}: ${x}`);
    }
    if (w < 760) { await page.setViewportSize({ width: w, height: 844 }); await page.waitForTimeout(400); }
    say(slug, w, 'Q-FORMAGAIN (CH9-A)', !bad.length, `${bad.length}: ${bad.slice(0, 4).join('; ')}`); }
  // Q-MWCREDIT (CH10-C, design gate on 6d4a1e4, 2026-11-27): every Meanwhile credit ("Image: ...", "Sound: ...") shows whole:
  // inside every clipping box around it, up to its card; at 1440 the Jeux d'eau card's 4-line clamp cut its Krueger credit away
  { const mc = await page.evaluate(() => { const out = [];
      document.querySelectorAll('.mw-card .mw-credit').forEach(c => { const r = c.getBoundingClientRect(), card = c.closest('.mw-card');
        if (!card.getBoundingClientRect().width) return;
        let bad = r.width < 20 || r.height < 8 ? `${r.width.toFixed(0)}x${r.height.toFixed(0)} px` : '';
        for (let e = c.parentElement; !bad && e && e !== card.parentElement; e = e.parentElement) {
          const cs = getComputedStyle(e); if (cs.overflow === 'visible' && cs.overflowY === 'visible') continue;
          const q = e.getBoundingClientRect(); if (r.top < q.top - 1 || r.bottom > q.bottom + 1 || r.left < q.left - 1 || r.right > q.right + 1) bad = `clipped by ${e.tagName.toLowerCase()}.${(e.className || '').toString().split(' ')[0]}`; }
        if (bad) out.push(`${card.id || card.querySelector('h4').textContent.slice(0, 30)}: ${bad}`); });
      return out; });
    say(slug, w, 'Q-MWCREDIT (CH10-C)', !mc.length, `${mc.length}: ${mc.slice(0, 3).join('; ')}`); }
  // Q-MWPLATE (CH10-D, design gate on 6d4a1e4, 2026-11-27): a Meanwhile card's year plate (no picture) holds its year on
  // one line; "1899 (dated 1900)" wrapped to two and the plate's staff lines ran through it
  { const mp = await page.evaluate(() => [...document.querySelectorAll('.mw-card .img.mw-yr span')].filter(s => s.getBoundingClientRect().width).map(s => {
      const lh = parseFloat(getComputedStyle(s).lineHeight) || parseFloat(getComputedStyle(s).fontSize) * 1.2, hgt = s.getBoundingClientRect().height;
      return hgt > lh * 1.5 ? `"${s.textContent}" ${hgt.toFixed(0)} px tall (${(hgt / lh).toFixed(1)} lines)` : null; }).filter(Boolean));
    say(slug, w, 'Q-MWPLATE (CH10-D)', !mp.length, `${mp.length}: ${mp.slice(0, 3).join('; ')}`); }
  // Q-TABDOT (design ch 10 minor, 2026-11-27): no record tab's line ends on a dangling "·" (a render has no year)
  { const td = await page.evaluate(() => [...document.querySelectorAll('.cg-tab span')].map(s => s.textContent.trim()).filter(x => /·$/.test(x)));
    say(slug, w, 'Q-TABDOT', !td.length, `${td.length}: ${td.slice(0, 3).join('; ')}`); }
  // Q-FLOATBOX (CH10-B, design gate on 6d4a1e4, 2026-11-27): an ask or choose box never runs under a floated figure; at
  // 1440 the La mer cover's long caption hung into the "Is there a tune…" box, whose ground and left bar ate its letters
  { const fb = await page.evaluate(() => { const out = [], figs = [...document.querySelectorAll('.fig.mg-float')].map(f => [f, f.getBoundingClientRect()]).filter(([, r]) => r.width && r.height);
      document.querySelectorAll('.ask, .choose').forEach(b => { const r = b.getBoundingClientRect(); if (!r.width) return;
        for (const [f, q] of figs) { const ox = Math.min(r.right, q.right) - Math.max(r.left, q.left), oy = Math.min(r.bottom, q.bottom) - Math.max(r.top, q.top);
          if (ox > 1 && oy > 1) out.push(`${(b.querySelector('.ask-q, .choose-q') || b).textContent.trim().slice(0, 40)} overlaps ${(f.querySelector('img') || {}).alt ? f.querySelector('img').alt.slice(0, 30) : 'a figure'} by ${ox.toFixed(0)}x${oy.toFixed(0)} px`); } });
      return out; });
    say(slug, w, 'Q-FLOATBOX (CH10-B)', !fb.length, `${fb.length}: ${fb.slice(0, 3).join('; ')}`); }
  // Q-FORMROW (CH9-F, design gate on f4a176e, 2026-11-27): every block of a form-blocks row (studio FormBlocks) lies inside
  // its own figure: Cubanita's fifteen blocks ran from the text column across footnote 31 at 1440 (the row wraps only in a
  // container under 560 px). At this width and, on a phone, at 320 too
  { const rowF = () => page.evaluate(() => { const out = [];
      document.querySelectorAll('.sm-form-row').forEach((row, ri) => { const rr = row.getBoundingClientRect(); if (!rr.width) return;
        const fig = row.closest('figure') || row.parentElement, fr = fig.getBoundingClientRect(), bs = [...row.querySelectorAll('.sm-form-b')];
        const over = bs.map((b, k) => [k, b.getBoundingClientRect()]).filter(([, r]) => r.right > fr.right + 1 || r.left < fr.left - 1);
        if (over.length || row.scrollWidth > row.clientWidth + 1) out.push(`${fig.id || fig.dataset.vis || 'row ' + (ri + 1)}: ${over.length} of ${bs.length} blocks outside the figure (${fr.left.toFixed(0)}-${fr.right.toFixed(0)} px), the row reaches ${Math.max(rr.right, ...bs.map(b => b.getBoundingClientRect().right)).toFixed(0)} px`); });
      return out; });
    const bad = [];
    for (const vw of w < 760 ? [w, 320] : [w]) {
      if (vw !== w) { await page.setViewportSize({ width: vw, height: 800 }); await page.waitForTimeout(500); }
      for (const x of await rowF()) bad.push(`${vw}: ${x}`);
    }
    if (w < 760) { await page.setViewportSize({ width: w, height: 844 }); await page.waitForTimeout(400); }
    say(slug, w, 'Q-FORMROW (CH9-F)', !bad.length, `${bad.length}: ${bad.slice(0, 4).join('; ')}`); }
  // Q-RAILCOVER (CR12, design 2026-11-26): on a phone, scrolling down in 100 px steps from the top, the scene rail never
  // paints over the cover while the cover is in view, and the cover's "All N dates" link stays on top wherever it shows
  if (w < 760) {
    await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(400); const bad = [];
    for (let y = 0; y <= 1400; y += 100) {
      await page.evaluate(v => scrollTo(0, v), y); await page.waitForTimeout(350);
      const r = await page.evaluate(() => { const rail = document.querySelector('nav.rail'), cov = document.querySelector('.cover'), lk = document.querySelector('.cv-all'), out = [];
        if (!rail || !cov) return out; const rb = rail.getBoundingClientRect(), cb = cov.getBoundingClientRect();
        if (getComputedStyle(rail).display !== 'none' && rb.bottom > 0 && cb.bottom > 0 && rb.top < cb.bottom - 1 && rb.bottom > cb.top) out.push(`rail over the cover's last ${Math.round(cb.bottom - Math.max(rb.top, cb.top))} px`);
        if (lk) { const b = lk.getBoundingClientRect(), x = b.left + b.width / 2, yy = b.top + b.height / 2;
          if (b.width && yy > 0 && yy < innerHeight) { const e = document.elementFromPoint(x, yy); if (e && e !== lk && !lk.contains(e)) out.push(`the dates link under ${e.tagName.toLowerCase()}.${(e.className || '').toString().split(' ')[0]}`); } }
        return out; });
      r.forEach(x => bad.push(`${y} px: ${x}`));
    }
    await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(300);
    say(slug, w, 'Q-RAILCOVER (CR12)', !bad.length, `${bad.length}: ${bad.slice(0, 4).join('; ')}`);
  }
  // Q-MWROWS (CR5, design 2026-11-26): after "Later" to the end, every Meanwhile lane still shows a card
  if (w > 1000) { const empty = await page.evaluate(async () => { const box = document.querySelector('.mw'), later = document.querySelector('.mw-arrows button[data-dir="1"]'); if (!box || !later) return [];
      box.scrollIntoView({ block: 'center' }); for (let k = 0; k < 14; k++) { later.click(); await new Promise(r => setTimeout(r, 450)); }
      const S = box.getBoundingClientRect(), groups = new Map();
      for (const c of box.querySelectorAll('.mw-card')) { const r = c.getBoundingClientRect(), key = Math.round(parseFloat(c.style.top) || 0); if (!groups.has(key)) groups.set(key, 0); if (r.right > S.left + 40 && r.left < S.right - 40) groups.set(key, groups.get(key) + 1); }
      const labs = [...box.querySelectorAll('.mw-lane')].map(l => [Math.round(parseFloat(l.style.top) || 0), l.textContent.trim()]);
      const out = [...groups].filter(([, n]) => !n).map(([top]) => (labs.find(([lt]) => Math.abs(lt + 26 - top) < 3) || [0, `lane at ${top}`])[1]);
      box.scrollLeft = 0; return out; });
    say(slug, w, 'Q-MWROWS (CR5)', !empty.length, `empty after "Later": ${empty.join(', ')}`); }
  // Q-MWEDGE (CR13, design 2026-11-26): every Meanwhile card wholly in the strip's view shows its left border: in a
  // screenshot the pixel column just inside or just outside its left edge reads as the border ink, not the card's fill (an
  // outer ring was clipped by the scroller where a card meets its left edge); at scroll 0 and after one "Later"
  if (w > 1000) { const bad = [];
    for (const step of [0, 1]) {
      const cards = await page.evaluate(async st => { const box = document.querySelector('.mw'), later = document.querySelector('.mw-arrows button[data-dir="1"]'); if (!box) return [];
        box.scrollLeft = 0; box.scrollIntoView({ block: 'center' }); await new Promise(r => setTimeout(r, 400));
        if (st && later) { later.click(); await new Promise(r => setTimeout(r, 1000)); }
        const S = box.getBoundingClientRect();
        return [...box.querySelectorAll('.mw-card')].map(c => { const r = c.getBoundingClientRect(); return { l: r.left, r: r.right, t: r.top, b: r.bottom, h: ((c.querySelector('h4') || {}).textContent || '').trim().slice(0, 24) }; })
          .filter(c => c.l >= S.left - 0.5 && c.r <= S.right + 0.5 && c.t >= 0 && c.b <= innerHeight && c.r - c.l > 20); }, step);
      if (!cards.length) continue;
      await page.mouse.move(2, 2); await page.waitForTimeout(300);   // no card lifted by the pointer
      const shot = (await page.screenshot()).toString('base64');
      const miss = await page.evaluate(async ({ b64, cards }) => { const bin = atob(b64), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
        const im = await createImageBitmap(new Blob([u], { type: 'image/png' })), cv = new OffscreenCanvas(im.width, im.height), cx = cv.getContext('2d'); cx.drawImage(im, 0, 0);
        const k = im.width / innerWidth, px = (x, y) => cx.getImageData(Math.floor(x * k), Math.floor(y * k), 1, 1).data;
        const d = (a, f) => Math.abs(a[0] - f[0]) + Math.abs(a[1] - f[1]) + Math.abs(a[2] - f[2]);
        return cards.filter(c => { const y = c.b - 5, f = px(c.l + 5.5, y); return d(px(c.l + 0.5, y), f) < 24 && d(px(c.l - 0.5, y), f) < 24; }).map(c => `"${c.h}" at ${Math.round(c.l)} px`); }, { b64: shot, cards });
      miss.forEach(m => bad.push(`${step ? 'after Later' : 'at rest'}: ${m}`));
    }
    await page.evaluate(() => { const box = document.querySelector('.mw'); if (box) box.scrollLeft = 0; });
    say(slug, w, 'Q-MWEDGE (CR13)', !bad.length, `${bad.length} cards with no left border: ${bad.slice(0, 4).join('; ')}`); }
  say(slug, w, 'Q-LIST (C16)', !r.list, 'notes list scrolls');
  say(slug, w, 'Q-CROP (C10)', !r.crop, `${r.crop} cropped pictures`);
  say(slug, w, 'Q-ROLLNOTE (C20)', !r.rollnote, 'roll note outside its band');
  say(slug, w, 'Q-MW (C3)', !r.mw || w > 760 || /none/.test(r.mw.mask), r.mw ? `phone strip masked: ${r.mw.mask.slice(0, 60)}` : '');
  if (w > 760 && r.mw) {   // C18: press "Later" and read whether the strip's left edge (the sticky lane titles) is under a fade
    const later = page.locator('.mw-arrows button').last();
    let c18 = 'no Later button';
    if (await later.count()) {
      await later.scrollIntoViewIfNeeded(); await later.click(); await page.waitForTimeout(900);
      c18 = await page.evaluate(() => { const m = document.querySelector('.mw'), s = getComputedStyle(m), mask = s.maskImage || s.webkitMaskImage || 'none';
        const fl = parseFloat(m.style.getPropertyValue('--fl') || s.getPropertyValue('--fl') || '0'); return mask === 'none' || !/transparent 0|rgba\(0, 0, 0, 0\) 0/.test(mask) || fl === 0 ? '' : `left fade ${fl}px over the lane titles`; });
    }
    say(slug, w, 'Q-MW (C18)', !c18, c18);
  } else say(slug, w, 'Q-MW (C18)', true, '');
  say(slug, w, 'Q-LABELS (C22)', !r.labels.length, r.labels.slice(0, 4).join('; '));
  say(slug, w, 'Q-LABELS (C23)', !r.form.length && !r.labels.length, [...r.form, ...r.labels].slice(0, 4).join('; '));
  say(slug, w, 'Q-SPOT (C25)', !r.spot.length, `tap aids without a tap control: ${r.spot.join(', ')}`);
  say(slug, w, 'Q-NOTENUM (C26)', !r.notenum.length, `note numbers touching their text: ${[...new Set(r.notenum)].slice(0, 6).join(', ')}`);
  say(slug, w, 'Q-PLAYHEAD (C27)', !r.playhead.length, r.playhead.slice(0, 4).join('; '));
  say(slug, w, 'Q-COUNT (instruments)', !r.count.length, r.count.join('; '));
  say(slug, w, 'Q-WORDBREAK (CX1)', !r.wordbreak.length, `words broken: ${r.wordbreak.join(', ')}`);
  say(slug, w, 'Q-KO (Korean)', !r.ko.length, `${r.koN} Korean text nodes; ${r.ko.length} not lang=ko with keep-all: ${r.ko.slice(0, 3).join('; ')}`);
  say(slug, w, 'Q-LINELABEL (CX3, CX9)', !r.linelabel.length, r.linelabel.slice(0, 4).join('; '));
  if (w > 1100) say(slug, w, 'Q-INSET (CX4)', !r.inset.length, r.inset.slice(0, 3).join('; '));
  say(slug, w, 'Q-LEGEND words (CX6)', !r.legword.length, r.legword.join(' | '));
  say(slug, w, 'Q-SPOTPROMPT (CX8)', !r.spotprompt.length, `tap aids with a fixed prompt: ${r.spotprompt.join(', ')}`);
  say(slug, w, 'Q-THUMB (CX10)', !r.thumb, `${r.thumb} cropped Meanwhile pictures`);
  say(slug, w, 'Q-STACK (CX11)', !r.stack.length, `stacked marks at ${r.stack.join(', ')}`);
  say(slug, w, 'Q-CLIPNUM (CY2)', !r.clipnum.length, r.clipnum.slice(0, 3).join('; '));
  say(slug, w, 'Q-ANSWERLABELS (CZ12)', !r.anslab.length, `${r.anslab.length}: ${r.anslab.slice(0, 3).join('; ')}`);
  say(slug, w, 'Q-FORMKEYS (CZ12)', !r.formkeys.length, `${r.formkeys.length}: ${r.formkeys.slice(0, 3).join('; ')}`);
  say(slug, w, 'Q-CLAMP', !r.clamp.length, `${r.clamp.length}: ${r.clamp.slice(0, 3).join('; ')}`);
  say(slug, w, 'Q-RAWTAG', !r.rawtag.length, `${r.rawtag.length}: ${r.rawtag.slice(0, 3).join('; ')}`);
  say(slug, w, 'Q-ROLLINK', !r.rollink.length, r.rollink.join('; '));
  say(slug, w, 'Q-TABTOP', !r.tabtop.length, r.tabtop.slice(0, 2).join('; '));
  say(slug, w, 'Q-OVERDRAW (CZ6)', !r.overdraw.length, `${r.overdraw.length}: ${r.overdraw.slice(0, 3).join('; ')}`);
  say(slug, w, 'Q-FORMPOS (CX3)', !r.formpos.length, `${r.formpos.length}: ${r.formpos.slice(0, 4).join('; ')}`);
  say(slug, w, 'Q-FORMLIST', !r.formlist.length, `${r.formlist.length}: ${r.formlist.slice(0, 4).join('; ')}`);
  say(slug, w, 'Q-PGAP', !r.pgap.length, `${r.pgap.length}: ${r.pgap.slice(0, 4).join('; ')}`);
  say(slug, w, 'Q-SPOTDUP (CX8)', !r.spotdup.length, r.spotdup.slice(0, 3).join('; '));
  say(slug, w, 'Q-MARKER (C24)', !r.marker.length, r.marker.slice(0, 3).join(' | '));
  say(slug, w, 'Q-KEYS (C4)', !r.keys && !r.c4.length, `${r.keys} keyboards scroll; range not whole: ${r.c4.slice(0, 4).join(', ')}`);
  say(slug, w, 'Q-KEYROW (CX2)', !r.keyrow.length, `keyboards in more than one row: ${r.keyrow.slice(0, 4).join(', ')}`);
  say(slug, w, 'Q-STRIP (C14)', !r.strip, `${r.strip} record strips draw no notes and do not say so`);
  say(slug, w, 'Q-LEDGER (C19, C29)', !r.ledger, `${r.ledger} strips draw notes off the staff with no ledger lines`);
  say(slug, w, 'Q-HEADLABEL (C21)', !r.headlabel.length, `labels under the playhead: ${r.headlabel.slice(0, 4).join(', ')}`);
  say(slug, w, 'Q-ACC (C28)', !r.acc.length && !r.bass.length, `accompaniment not visible: ${[...r.acc, ...r.bass].join('; ')}`);

  // Q-TOGGLE: every two-button toggle changes its figure (not only the playhead)
  const segs = page.locator('.seg');
  const n = await segs.count(), same = [];
  for (let i = 0; i < n; i++) {
    const seg = segs.nth(i), btn = seg.locator('button');
    if (await btn.count() < 2 || !(await seg.isVisible())) continue;
    const sig = async () => page.evaluate(k => {
      const sg = document.querySelectorAll('.seg')[k], host = sg.closest('figure, section, .demo') || sg.parentElement;
      const s = host.querySelector('svg.vis-svg, svg.grid-svg');
      if (!s) return '';
      return [...s.querySelectorAll('rect, circle, polyline, path, text')].filter(e => !e.matches('.cur, .vis-cur')).map(e => e.outerHTML.replace(/ class="[^"]*"/, '')).join('');
    }, i);
    await btn.nth(0).scrollIntoViewIfNeeded(); await btn.nth(0).click(); await page.waitForTimeout(250); const a = await sig(); await btn.nth(0).click();
    await btn.nth(1).click(); await page.waitForTimeout(250); const b = await sig(); await btn.nth(1).click();
    if (a && a === b) same.push(i);
  }
  say(slug, w, 'Q-TOGGLE (C15)', !same.length, `toggles ${same.join(', ')} draw the same figure for both versions`);

  // Q-STRIKE after an action (C13): turn one instrument off in the band explorer, then look for struck-through text
  {
    const chip = (await page.locator('.sm-ie-chip.on').count()) ? page.locator('.sm-ie-chip').nth(await page.evaluate(() => [...document.querySelectorAll('.sm-ie-chip')].findIndex(c => c.classList.contains('on')))) : page.locator('.sm-ie-chip.on');   // a fixed chip, not "the first that is on"
    if (await chip.count()) {
      await chip.scrollIntoViewIfNeeded(); await chip.click(); await page.waitForTimeout(300);
      const struck = await page.evaluate(() => [...document.querySelectorAll('.sm-ie-chip')].filter(c => { for (let a = c; a; a = a.firstElementChild) if (getComputedStyle(a).textDecorationLine.includes('line-through')) return true; return false; }).map(c => c.textContent.trim()).slice(0, 4));
      await chip.click();
      say(slug, w, 'Q-STRIKE off state (C13)', !struck.length, `struck when off: ${struck.join(', ')}`);
    }
  }
  // Q-STRIPHEADS: every record tab whose guide has a score draws noteheads on its strip after a seek into the record (a
  // scored record that draws none fails: a check with nothing to measure must not pass, director 2026-11-25)
  {
    const tabs = page.locator('.cg-tab'), nt = await tabs.count(), bad = [], seen = [], scoreBad = [];
    const scored = await page.evaluate(() => ((window.CH && CH.guides) || []).map(g => !!(g.score && g.score.notes && g.score.notes.length)));
    for (let i = 0; i < Math.max(nt, scored.length ? 1 : 0); i++) {
      if (!scored[i]) continue;
      if (nt) { const t = tabs.nth(i); if (!(await t.isVisible())) { bad.push(`tab ${i + 1} hidden`); continue; } await t.scrollIntoViewIfNeeded(); await t.click(); await page.waitForTimeout(900); }
      const li = page.locator('.sm-lg-li').nth(1);
      if (await li.count() && await li.isVisible()) { await li.scrollIntoViewIfNeeded(); await li.click(); await page.waitForTimeout(900); }
      const k = await page.evaluate(() => { const st = [...document.querySelectorAll('.sm-lg-staff')].find(x => x.getBoundingClientRect().width); return st ? st.querySelectorAll('ellipse.nh').length : -1; });
      const stop = page.locator('.sm-lg-ring[aria-pressed="true"]').first(); if (await stop.count()) await stop.click();
      seen.push(k); if (k <= 0) bad.push(`guide ${i + 1}: ${k < 0 ? 'no strip' : '0 noteheads'}`);
      // Q-SCORELOAD (design major on d2f5a93's Spanish tree, 2026-11-28): a scored guide's score panel draws the score, never
      // its error ("The score could not be loaded.": a Spanish page's wrapper key did not match the path the kit loaded it by)
      const sl = await page.evaluate(async () => { const t0 = Date.now(); let box;
        while (Date.now() - t0 < 4000) { box = [...document.querySelectorAll('.sm-lg-scorebox')].find(x => x.getBoundingClientRect().width);
          if (box && box.querySelector('svg')) return 'ok'; await new Promise(r => setTimeout(r, 200)); }
        return box ? `no score drawn (${(box.textContent || '').trim().slice(0, 40)})` : 'no score panel'; });
      if (sl !== 'ok') scoreBad.push(`guide ${i + 1}: ${sl}`);
    }
    if (nt) { await tabs.nth(0).click(); await page.waitForTimeout(500); }
    say(slug, w, 'Q-STRIPHEADS', !bad.length, `${bad.join('; ')} (heads per scored guide: ${seen.join(', ')})`);
    say(slug, w, 'Q-SCORELOAD', !scoreBad.length, scoreBad.join('; '));
    console.log(`INFO ${slug} @${w} Q-STRIPHEADS heads drawn per scored guide after a seek: ${seen.join(', ') || 'no scored guide'}`);
  }
  // Q-MWHOVER (CZ13): a hovered Meanwhile card shows all its text: the paragraph hides nothing, ends inside the card, and
  // the card stays inside the strip (desktop strip; on the phone the cards are a list with no clamp)
  {
    const cards = page.locator('.mw-card'), n = await cards.count(), bad = [];
    for (let i = 0; i < n; i++) {
      const c = cards.nth(i); if (!(await c.isVisible())) continue;
      const pos = await c.evaluate(e => getComputedStyle(e).position); if (pos !== 'absolute') break;
      await c.scrollIntoViewIfNeeded(); await c.hover(); await page.waitForTimeout(260);
      const r = await c.evaluate(e => { const p = e.querySelector('p'); if (!p) return null; const cb = e.getBoundingClientRect(), pb = p.getBoundingClientRect(), box = e.offsetParent ? e.offsetParent.getBoundingClientRect() : null;
        return { name: (e.querySelector('h4') || {}).textContent, hidden: p.scrollHeight > p.clientHeight + 1, out: pb.bottom > cb.bottom + 1, below: box ? cb.bottom > box.bottom + 1 : false }; });
      if (r && (r.hidden || r.out || r.below)) bad.push(`${r.name}: ${r.hidden ? 'text hidden' : r.out ? 'text past the card' : 'card past the strip'}`);
    }
    await page.mouse.move(1, 1);
    say(slug, w, 'Q-MWHOVER (CZ13)', !bad.length, `${bad.length}: ${bad.slice(0, 4).join('; ')}`);
  }
  // Q-NOW (C30): a click on a listening note shows that note in the guide's current-moment card
  {
    const lis = page.locator('.sm-lg-li');
    let lag = ''; const headAfter = [];
    const n = await lis.count();
    if (n > 2) {
      for (const k of [2, n - 1]) {
        const li = lis.nth(k);
        if (!(await li.isVisible())) continue;
        const want = ((await li.innerText()) || '').replace(/\s+/g, ' ').trim();
        await li.scrollIntoViewIfNeeded(); await li.click(); await page.waitForTimeout(700);
        const now = await page.evaluate(() => { const c = document.querySelector('.sm-lg-now'); return c ? c.innerText.replace(/\s+/g, ' ').trim() : ''; });
        const key = want.replace(/^(?:(?:ending|link|final|enlace|[A-Ei·x])\s+|\d+:\d+\s*)+/i, '').slice(0, 18);   // a section's form letter or role word (studio aba14e1: an unlettered block is "ending" or "link")
        if (now && key && !now.includes(key)) lag += `note ${k + 1} "${key}" -> card "${now.slice(0, 40)}"; `;
        const under = await page.evaluate(() => { const o = []; document.querySelectorAll('.sm-lg-strip').forEach(st => { const li = st.querySelector('.sm-lg-light'); if (!li) return; const lb = li.getBoundingClientRect(), x = lb.left + lb.width / 2; st.querySelectorAll('text.slab').forEach(t => { const r = t.getBoundingClientRect(); if (r.width && r.left < x && r.right > x) o.push(t.textContent); }); }); return o; });
        if (under.length) headAfter.push(...under);
        const stopBtn = page.locator('.sm-lg-ring[aria-pressed="true"]').first(); if (await stopBtn.count()) await stopBtn.click();
      }
    }
    say(slug, w, 'Q-NOW (C30)', !lag, lag);
    say(slug, w, 'Q-HEADLABEL after a seek (C21)', !headAfter.length, `labels under the playhead: ${[...new Set(headAfter)].slice(0, 4).join(', ')}`);
  }
  // Q-DEMOCOUNT (CR9, design 2026-11-26): "Hear the ideas" draws as many demos as its intro says it has
  const dc = await page.evaluate(() => { const s = document.getElementById('ideas'); if (!s) return null;
    const p = s.querySelector('.blk-head p:not(.eyebrow)'), n = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6 }[((p && p.textContent.trim().match(/^\w+/)) || [''])[0].toLowerCase()];
    const drawn = s.querySelectorAll('.demo').length; return n === undefined ? null : n === drawn ? '' : `the intro says ${n}, the section draws ${drawn}`; });
  if (dc !== null) say(slug, w, 'Q-DEMOCOUNT (CR9)', !dc, dc);
  // Q-POINTER (CR14, design 2026-11-26): a sentence that points at what follows ("Here is ...", "Here are ...", "Below ...";
  // not a walkthrough's "Here is how ..." or "Here is what ... step by step") is followed by a drawn figure, demo or clip, not by more text; one that points at
  // "the panel at the top of this scene" sits in a scene that opens with a plate holding a figure
  const ptr = await page.evaluate(() => { const out = [], starts = [...document.querySelectorAll('section.plate, h3.scene-h')].filter(e => e.matches('section.plate') || !e.closest('section.plate'));
    document.querySelectorAll('.prose p').forEach(p => { const tx = p.textContent.trim().replace(/\s+/g, ' ');
      if (/^(Here (is|are)|Below)\b/.test(tx) && !/^Here (is|are) (how|what)\b/.test(tx)) { const n = p.nextElementSibling;
        if (!n || n.matches('p, h2, h3, h4, ul, ol')) out.push(`"${tx.slice(0, 50)}" is followed by ${n ? n.tagName.toLowerCase() : 'nothing'}`); }
      if (/at the top of this scene/.test(tx)) { const st = starts.filter(s => s.compareDocumentPosition(p) & Node.DOCUMENT_POSITION_FOLLOWING).pop();
        if (!st || !st.matches('section.plate') || !st.querySelector('figure')) out.push(`"${tx.slice(0, 50)}": this scene opens with no plate figure`); } });
    return out; });
  say(slug, w, 'Q-POINTER (CR14)', !ptr.length, `${ptr.length}: ${ptr.slice(0, 3).join('; ')}`);
  // Q-WVLABEL (CR15, design 2026-11-26): every waveform label starts within 6 drawing units right of its own mark or ends
  // within 6 units left of it (a long last label never slides left, away from its mark); the k-th label belongs to the
  // k-th mark; units, not px, since the drawing scales (1440 draws a unit at about 1.6 px, 390 at about 0.6)
  const wvl = await page.evaluate(() => { const out = [];
    document.querySelectorAll('svg.vis-svg').forEach(sv => { const mk = [...sv.querySelectorAll('.wv-mk')], lb = [...sv.querySelectorAll('.wv-l')];
      const sb = sv.getBoundingClientRect(), u = sb.width / ((sv.viewBox && sv.viewBox.baseVal && sv.viewBox.baseVal.width) || sb.width || 1);   // px per unit
      lb.forEach((l, k) => { const m = mk[k]; if (!m || !u) return; const lr = l.getBoundingClientRect(), mr = m.getBoundingClientRect(); if (!lr.width || !mr.height) return;
        const x = mr.left + mr.width / 2, after = (lr.left - x) / u, before = (x - lr.right) / u;
        if (!((after >= -0.5 && after <= 6) || (before >= -0.5 && before <= 6))) out.push(`"${l.textContent.trim().slice(0, 24)}" ${after > 6 ? `starts ${after.toFixed(0)} units right of` : before > 6 ? `ends ${before.toFixed(0)} units left of` : 'runs across'} its mark`); }); });
    return out; });
  say(slug, w, 'Q-WVLABEL (CR15)', !wvl.length, `${wvl.length}: ${wvl.slice(0, 3).join('; ')}`);
  // reveal every hidden answer (asks, aids), so its label is judged too (CX12)
  await page.evaluate(() => { document.querySelectorAll('.ask-a[hidden], .vis-answer[hidden], .choose-fb[hidden]').forEach(e => { e.hidden = false; }); });
  // Q-CONTRAST in both themes
  for (const mode of ['light', 'dark']) {
    await page.evaluate(m => { document.documentElement.dataset.mode = m; if (m === 'dark') document.documentElement.dataset.theme = 'dark'; else delete document.documentElement.dataset.theme; }, mode);
    await page.waitForTimeout(1200);   // the theme change settles before colours are read
    const spot = await page.evaluate(() => {   // Q-SPOTANS and Q-SPOTTHEME (CX8)
      const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
      const L = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return d[3] < 200 ? null : (0.2126 * d[0] + 0.7152 * d[1] + 0.0722 * d[2]) / 255; };
      const under = e => { for (let a = e.parentElement; a; a = a.parentElement) { const v = L(getComputedStyle(a).backgroundColor); if (v != null) return v; } return null; };
      const ans = [], theme = [];
      document.querySelectorAll('figure.vis-spot').forEach(f => { const a = f.querySelector('.vis-answer'), sv = f.querySelector('.sm-spot-svg');
        if (a && !a.hidden && sv && !sv.querySelector('.acc')) ans.push(`${f.id}: answer shown, no targets drawn`);
        const pad = f.querySelector('.sm-spot-pad'); if (!pad || !pad.getBoundingClientRect().width) return;
        const p = L(getComputedStyle(pad).backgroundColor), u = under(pad);
        if (p != null && u != null && Math.abs(p - u) > 0.45) theme.push(`${f.id}: pad ${p.toFixed(2)} on panel ${u.toFixed(2)}`); });
      const mw = [];   // Q-MWMAT (CZ3): a Meanwhile picture's mat follows its card (no light band on a dark card)
      document.querySelectorAll('.mw-card .img img').forEach(im => { if (!im.getBoundingClientRect().width) return; const m = L(getComputedStyle(im).backgroundColor), u = under(im);
        if (m != null && u != null && Math.abs(m - u) > 0.3) mw.push(`${(im.closest('.mw-card').querySelector('.yr, .mw-y, b') || {}).textContent || im.alt.slice(0, 20)}: mat ${m.toFixed(2)} on card ${u.toFixed(2)}`); });
      const ink = [];   // Q-SCOREINK (CZ4): every stroke of a guide's engraved score keeps 3:1 on the score's paper
      const lum = v => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = v; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; if (d[3] < 200) return null; const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(d[0]) + 0.7152 * f(d[1]) + 0.0722 * f(d[2]); };
      document.querySelectorAll('.sm-lg-scorebox').forEach(bx => { const pb = lum(getComputedStyle(bx).backgroundColor); if (pb == null) return; let n = 0, all = 0;
        bx.querySelectorAll('path, line, polyline, rect, ellipse, polygon').forEach(e => { const st = getComputedStyle(e).stroke; if (!st || st === 'none' || e.closest('g.note.on, .sm-lg-mband')) return; const v = lum(st); if (v == null) return; all++;
          if ((Math.max(v, pb) + 0.05) / (Math.min(v, pb) + 0.05) < 3) n++; });
        if (n) ink.push(`${n} of ${all} strokes under 3:1 in a score`); });
      return { ans, theme, mw, ink };
    });
    say(slug, w, `Q-SPOTANS ${mode} (CX8)`, !spot.ans.length, spot.ans.join('; '));
    // Q-COVERNOTE (CH9-E, design gate on faae907, 2026-11-27): the cover roll's note (and its link) keeps 4.5:1 on its own
    // paper in both themes; Q-CONTRAST skips the cover (pictured paper), so ch 9's dark-mode note, light ink on the era's
    // light paper (about 1.1:1), went unmeasured
    const cvn = await page.evaluate(() => { const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
      const lum = v => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = v; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; if (d[3] < 200) return null; const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(d[0]) + 0.7152 * f(d[1]) + 0.0722 * f(d[2]); };
      // judged on the note's own paper only (a staff-tech roll draws one); a note set straight on the cover's pictured paper
      // has no single background colour to measure, so it is left to the eye (as Q-CONTRAST leaves the cover)
      const bg = e => { const n = e.closest('.roll-note, .roll-note-m'); return n ? lum(getComputedStyle(n).backgroundColor) : null; };
      const out = []; document.querySelectorAll('.cv-roll .roll-note, .cv-roll .roll-note a, .roll-note-m, .roll-note-m a').forEach(e => { if (!e.getBoundingClientRect().width || !e.textContent.trim()) return;
        const c = lum(getComputedStyle(e).color), b = bg(e); if (c == null || b == null) return; const r = (Math.max(c, b) + 0.05) / (Math.min(c, b) + 0.05);
        if (r < 4.5) out.push(`"${e.textContent.trim().slice(0, 28)}" ${r.toFixed(2)}:1`); }); return out; });
    say(slug, w, `Q-COVERNOTE ${mode} (CH9-E)`, !cvn.length, `${cvn.length} low: ${cvn.slice(0, 3).join('; ')}`);
    const off = await page.evaluate(() => {   // Q-OFFBEAT (CZ1): off-beat notes and their key look different from the rest
      const sig = e => { const c = getComputedStyle(e); return e instanceof SVGElement ? [c.fill, c.stroke, c.strokeWidth, c.strokeDasharray].join('|') : [c.backgroundColor, c.borderTopStyle === 'none' ? '' : c.borderTopColor + c.borderTopWidth].join('|'); }, o = [];   // what it paints
      document.querySelectorAll('.demo').forEach(dm => { const a = dm.querySelector('.grid-svg rect.n.off'), b = dm.querySelector('.grid-svg rect.n:not(.off):not(.acc)');
        if (a && b && sig(a) === sig(b)) o.push(`${(dm.querySelector('h3, h4') || {}).textContent}: off-beat notes drawn like the others`);
        const ka = dm.querySelector('.legend i.off'), kb = dm.querySelector('.legend i:not(.off):not(.acc):not(.loud)');
        if (ka && kb && sig(ka) === sig(kb)) o.push(`${(dm.querySelector('h3, h4') || {}).textContent}: off-beat key like the others`); });
      return [...new Set(o)];
    });
    say(slug, w, `Q-OFFBEAT ${mode} (CZ1)`, !off.length, off.slice(0, 3).join('; '));
    say(slug, w, `Q-SPOTTHEME ${mode} (CX8)`, !spot.theme.length, spot.theme.join('; '));
    say(slug, w, `Q-MWMAT ${mode} (CZ3)`, !spot.mw.length, `${spot.mw.length}: ${spot.mw.slice(0, 3).join('; ')}`);
    say(slug, w, `Q-SCOREINK ${mode} (CZ4)`, !spot.ink.length, spot.ink.join('; '));
    const low = await page.evaluate(() => {
      const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
      const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
      const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
      const toRgb = c => {   // any CSS colour (oklch included) to sRGB through a canvas; alpha from the computed value
        if (!c || c === 'transparent' || /rgba\([^)]*,\s*0\)$/.test(c)) return [0, 0, 0, 0];
        const a = (c.match(/\/\s*([\d.]+)(%?)\s*\)$/) || c.match(/rgba\([^,]+,[^,]+,[^,]+,\s*([\d.]+)\)/) || [0, '1'])[1];
        cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1);
        const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], parseFloat(a)];
      };
      const bgOf = e => {   // what is painted under the text's centre: the first box down the stack with a solid colour;
        // a picture or a canvas under it (a cover's paper, the roll) cannot be judged here: skipped (LINE and the gate cover it)
        // sample under the element's own first text glyphs (not 12 px in, which can land on a legend's colour key)
        const tn = [...e.childNodes].find(n => n.nodeType === 3 && n.textContent.trim().length > 1);
        const rg = document.createRange(); rg.selectNodeContents(tn); const rs = [...rg.getClientRects()].filter(q => q.width > 2);
        const b = rs[0] || e.getBoundingClientRect(), x = b.left + Math.min(b.width / 2, 20), y = b.top + b.height / 2;
        if (y < 0 || y > innerHeight || x < 0 || x > innerWidth) return 'off';
        layers = [];
        const stack = document.elementsFromPoint(x, y), at = stack.indexOf(e);
        if (at < 0) return 'off';   // fully covered at this point (a sticky bar over it)
        if (at > 0 && stack.slice(0, at).some(a => !e.contains(a) && !a.contains(e) && toRgb(getComputedStyle(a).backgroundColor)[3] > 0.5)) return 'off';   // covered here
        for (const a of stack) {
          if (a === e || e.contains(a)) { const c = toRgb(getComputedStyle(a).backgroundColor); if (c[3] > 0.99) return blend(c); if (c[3] > 0.02) layers.push(c); continue; }
          if (a.matches('img, canvas, video, svg')) return null;
          const s = getComputedStyle(a), c = toRgb(s.backgroundColor);
          if (s.backgroundImage !== 'none' && /url\(/.test(s.backgroundImage) && !(c[3] > 0.5)) return null;
          if (c[3] > 0.99) return blend(c);
          if (c[3] > 0.02) layers.push(c);    // see-through: composite over what lies below (CX7)
        }
        return blend(toRgb(getComputedStyle(document.body).backgroundColor));
      };
      let layers = [];
      const blend = base => { let out = base.slice(0, 3); for (const c of layers.reverse()) out = out.map((v, i) => c[i] * c[3] + v * (1 - c[3])); layers = []; return [...out, 1]; };
      const res = [];
      for (const e of document.querySelectorAll('body *')) {
        if (e.closest('svg, script, style, noscript, [hidden], .sr-only, details:not([open])')) continue;
        const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
        if (!own) continue;
        const s = getComputedStyle(e), b = e.getBoundingClientRect();
        if (s.visibility === 'hidden' || s.display === 'none' || +s.opacity < 0.3 || !b.width || s.color === 'rgba(0, 0, 0, 0)') continue;
        // text clipped out of view by a scrolling or clipping ancestor (a scrolled rail, a strip's hidden cards) is not shown
        let clipped = false;
        for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) {
          const as = getComputedStyle(a);
          if (/(hidden|auto|scroll|clip)/.test(as.overflowX + as.overflowY)) { const ab = a.getBoundingClientRect(); if (b.right <= ab.left + 1 || b.left >= ab.right - 1 || b.bottom <= ab.top + 1 || b.top >= ab.bottom - 1) { clipped = true; break; } }
        }
        if (clipped) continue;
        const fg = toRgb(s.color); let bg = bgOf(e);
        if (bg === 'off') { e.scrollIntoView({ block: 'center' }); bg = bgOf(e); }
        if (bg === 'off') { e.scrollIntoView({ block: 'end' }); bg = bgOf(e); }
        if (!fg || !bg || bg === 'off') continue;
        const L1 = lum(fg), L2 = lum(bg), ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
        const size = parseFloat(s.fontSize), large = size >= 24 || (size >= 18.6 && +s.fontWeight >= 600);
        if (ratio < (large ? 3 : 4.5)) res.push(`${ratio.toFixed(2)} "${e.textContent.trim().slice(0, 30)}" (${(typeof e.className === 'string' ? e.className : e.tagName).slice(0, 30)}; fg ${fg.slice(0, 3)} bg ${bg.slice(0, 3)})`);
      }
      // drawn text and marks: paper = the first solid background up from the svg (composited)
      const paperOf = sv => { layers = []; for (let a = sv; a; a = a.parentElement) { const c = toRgb(getComputedStyle(a).backgroundColor); if (c[3] > 0.99) return blend(c); if (c[3] > 0.02) layers.push(c); } return blend(toRgb(getComputedStyle(document.body).backgroundColor)); };
      const ratioOf = (f, b) => { const L1 = lum(f), L2 = lum(b); return (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05); };
      for (const sv of document.querySelectorAll('svg.vis-svg, svg.grid-svg')) {
        const b0 = sv.getBoundingClientRect(); if (!b0.width) continue;
        const paper = paperOf(sv);
        sv.querySelectorAll('text').forEach(t => { if (!t.textContent.trim()) return; const f = toRgb(getComputedStyle(t).fill); if (f && ratioOf(f, paper) < 4.5) res.push(`${ratioOf(f, paper).toFixed(2)} drawn "${t.textContent.trim().slice(0, 16)}"`); });
        sv.querySelectorAll('.ct-n, .ct-acc, rect.n, .bt, .wv, .vis-cur, .cur').forEach(m => { const cs = getComputedStyle(m); const col = (/^(line|polyline|path)$/i.test(m.tagName) || !cs.fill || cs.fill === 'none') ? cs.stroke : cs.fill; const f = toRgb(col); if (f && ratioOf(f, paper) < 3) res.push(`${ratioOf(f, paper).toFixed(2)} mark ${(m.getAttribute('class') || '').slice(0, 14)}`); });
      }
      document.querySelectorAll('.legend i, .vis-legend i').forEach(i => { const b = i.getBoundingClientRect(); if (!b.width || i.closest('[hidden]')) return; const ics = getComputedStyle(i), bg0 = toRgb(ics.backgroundColor), f = bg0 && bg0[3] > 0.02 ? bg0 : toRgb(ics.borderTopColor); const paper = paperOf(i.parentElement);   /* a hollow key: its border */ if (f && ratioOf(f, paper) < 3) res.push(`${ratioOf(f, paper).toFixed(2)} legend key ${i.className}`); });
      return [...new Set(res)];
    });
    const marks = low.filter(x => / mark | legend key /.test(x)), texts = low.filter(x => !/ mark | legend key /.test(x));
    say(slug, w, `Q-CONTRAST ${mode} (C11, CX7, CX12)`, !texts.length, `${texts.length} low: ${texts.slice(0, 4).join('; ')}`);
    say(slug, w, `Q-MARKS ${mode} (CX5)`, !marks.length, `${marks.length} marks under 3:1: ${marks.slice(0, 4).join('; ')}`);
    // Q-SUPINK (CR8, design 2026-11-26): every footnote mark is 4.5:1 or better on the paper it sits on, the closed
    // LOOK CLOSER text on a cover included (opened for the reading; Q-CONTRAST skips closed details and pictured paper).
    // The paper: the first solid background up from the mark; on a cover, the cover's own ground (--cv-ground)
    const sup = await page.evaluate(() => {
      const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
      const rgb = c => { if (!c || c === 'transparent') return null; cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return d[3] < 250 ? null : [d[0], d[1], d[2]]; };
      const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
      const ground = cov => { const p = document.createElement('i'); p.style.cssText = 'position:absolute;color:var(--cv-ground)'; cov.appendChild(p); const c = getComputedStyle(p).color; p.remove(); return rgb(c); };
      const paper = e => { for (let a = e.parentElement; a; a = a.parentElement) { if (a.classList.contains('cover')) return ground(a); const c = rgb(getComputedStyle(a).backgroundColor); if (c) return c; } return rgb(getComputedStyle(document.body).backgroundColor); };
      const shut = [...document.querySelectorAll('details.cv-look:not([open])')]; shut.forEach(d => { d.open = true; });
      const out = [];
      document.querySelectorAll('sup.c').forEach(s => { if (!s.getBoundingClientRect().width || s.closest('[hidden], details:not([open])')) return;
        const f = rgb(getComputedStyle(s.querySelector('a') || s).color), b = paper(s); if (!f || !b) return;
        const r = (Math.max(lum(f), lum(b)) + 0.05) / (Math.min(lum(f), lum(b)) + 0.05);
        if (r < 4.5) out.push(`${r.toFixed(2)} "${s.textContent.trim()}" after "${(s.previousSibling && s.previousSibling.textContent || '').trim().slice(-28)}"`); });
      shut.forEach(d => { d.open = false; });
      return out;
    });
    say(slug, w, `Q-SUPINK ${mode} (CR8)`, !sup.length, `${sup.length} marks under 4.5:1: ${sup.slice(0, 4).join('; ')}`);
    const bm = await brandMark(page);
    say(slug, w, `Q-BRANDMARK ${mode}`, !bm.length, bm.join('; '));
  }
  if (I18N_CAT) {   // Q-I18N-RENDER (director 2026-11-28): the RENDERED Spanish page, scripts run, every fold open and every
    // guide tab shown, carries no English catalogue string (course chrome, the kit's UI, the chapter's untranslated content)
    // in its visible text, aria-labels or titles; d2f5a93's /es/ pages drew their players, explorers and tabs in English
    await page.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
    const texts = [];
    // visible text and accessible names, without the source notes, the sources list, the credits table and credit lines:
    // those print SOURCES' and the cited works' titles, names and licences as written, by rule (as the static Q-I18N)
    const grab = async () => texts.push(await page.evaluate(() => {
      // ... and the source line of a record or picture (.sm-sr, .hear-from), which prints its SOURCES title
      const skip = e => e.closest('#sources, .sources, [id^="src-"], .sn, .sn-m, .sn-d, .sp-notes, table.credits, .credits-wrap, [class*="credit"], .sm-cut-v, .sm-sr, .hear-from');
      const nodes = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = w.nextNode(); n; n = w.nextNode()) { const e = n.parentElement;
        if (!e || /^(SCRIPT|STYLE)$/.test(e.tagName) || skip(e) || !(e.offsetWidth || e.offsetHeight || e.getClientRects().length)) continue;
        const t = n.textContent.trim(); if (!t) continue;
        // a title in italics or a citation, and anything in quotation marks, stays as written (quoted titles, terms)
        const titled = !!e.closest('em, i, cite, q');
        nodes.push({ t: getComputedStyle(e).textTransform === 'uppercase' ? t.toUpperCase() : t, titled }); }
      document.querySelectorAll('[aria-label],[title]').forEach(e => { if (!skip(e)) for (const a of ['aria-label', 'title']) if (e.getAttribute(a)) nodes.push({ t: e.getAttribute(a).trim(), titled: false }); });
      return nodes; }));
    await grab();
    const tabs = page.locator('.cg-tab'), nt = await tabs.count();
    for (let i = 0; i < nt; i++) { const t = tabs.nth(i); if (await t.isVisible()) { await t.click(); await page.waitForTimeout(700); await grab(); } }
    const all = texts.flat(), found = [];
    const has = (hay, n) => { for (let at = hay.indexOf(n); at >= 0; at = hay.indexOf(n, at + 1))
      if (!/[A-Za-záéíóúñüÁÉÍÓÚÑÜ]/.test(hay[at - 1] || ' ') && !/[A-Za-záéíóúñüÁÉÍÓÚÑÜ]/.test(hay[at + n.length] || ' ')) return true; return false; };
    const unquoted = t => t.replace(/"[^"]*"|“[^”]*”|«[^»]*»|‘[^’]*’/g, ' ');
    // the chrome and the kit: a label is its own text node or accessible name (case-insensitive: some are set in capitals);
    // the chapter's content: anywhere in a text node outside quotation marks and titles, as written
    const own = new Set(all.map(x => x.t.toLowerCase().replace(/[\s:·.…]+$/, '')));
    for (const en of I18N_CAT._ui || []) if (own.has(en.toLowerCase().replace(/[\s:·.…]+$/, ''))) found.push(en);
    const prose = all.filter(x => !x.titled).map(x => unquoted(x.t)).join('\n');
    for (const en of I18N_CAT[slug] || []) if (has(prose, en)) found.push(en);
    say(slug, w, 'Q-I18N-RENDER', !found.length, `${found.length} English strings: ${found.slice(0, 80).map(x => `"${x.slice(0, 40)}"`).join(', ')}`);
  }
  // Q-DFN (course review re-walk M1): every defined word opens its definition on a click (a tap on a phone), the
  // definition's glossary link lands on that term's entry, and Escape closes it
  {
    const df = [], n = await page.locator('dfn.gl > a').count(), hrefs = new Set();
    for (let i = 0; i < n; i++) {
      const a = page.locator('dfn.gl > a').nth(i);
      if (!(await a.isVisible())) continue;
      await a.scrollIntoViewIfNeeded();
      await a.click();     // a tap reaches the page as this same click (the phone pass has no touch emulation)
      await page.waitForTimeout(120);
      const pop = await page.evaluate(() => { const p = document.querySelector('.gl-pop'); if (!p) return null; const l = p.querySelector('a'); return { text: p.textContent.trim().length, href: l ? l.href : '' }; });
      const word = ((await a.textContent()) || '').trim();
      if (!pop) { df.push(`"${word}": no definition opened`); continue; }
      if (!pop.text || !pop.href) df.push(`"${word}": empty definition or no glossary link`);
      else hrefs.add(pop.href);
      await page.keyboard.press('Escape'); await page.waitForTimeout(60);
      if (await page.locator('.gl-pop').count()) df.push(`"${word}": Escape left the definition open`);
    }
    for (const u of hrefs) {      // the glossary link resolves: its page loads and has the term's id
      const ok = await page.evaluate(async u => { try { const r = await fetch(u.split('#')[0]); if (!r.ok) return `HTTP ${r.status}`; const tx = await r.text(); const id = decodeURIComponent(u.split('#')[1] || ''); return !id || tx.includes(`id="${id}"`) ? '' : `no entry #${id}`; } catch (e) { return String(e); } }, u);
      if (ok) df.push(`${u.replace(/^.*?\/listen\//, 'listen/')}: ${ok}`);
    }
    say(slug, w, 'Q-DFN', !df.length, `${df.length}: ${df.slice(0, 4).join('; ')}`);
  }
  say(slug, w, 'no errors while used', !errs.length, errs.join(' | ').slice(0, 240));
  await ctx.close();
}
// the course index (IX1, design 2026-11-26): every chapter card's title is wholly visible, above "Open the chapter"
for (const [w, hgt] of [[1440, 900], [390, 844]]) {
  const ctx = await browser.newContext({ viewport: { width: w, height: hgt } });
  const page = await ctx.newPage();
  await page.goto(`${base}/index.html`, { waitUntil: 'load' }); await page.waitForTimeout(600);
  const opsz = await page.evaluate(opszProbe);
  say('index', w, 'Q-OPSZ (CR4)', !opsz.length, `${opsz.length}: ${opsz.join('; ')}`);
  const cut = await page.evaluate(() => { const lineL = Math.min(...[...document.querySelectorAll('.world')].map(e => e.getBoundingClientRect().left).filter(x => x > 0), 1e9);
   return [...document.querySelectorAll('.card, .mcard')].filter(c => c.getBoundingClientRect().width > 0).map(c => {
    if (c.classList.contains('card') && c.getBoundingClientRect().left < lineL - 1) return `"${(c.querySelector('.card-t') || c).textContent.trim().slice(0, 28)}" (starts ${Math.round(lineL - c.getBoundingClientRect().left)} px left of the line)`;
    const t = c.querySelector('.card-t'), g = c.querySelector('.card-go'); if (!t) return null;
    const tb = t.getBoundingClientRect(), gb = g ? g.getBoundingClientRect() : null;
    const fs = parseFloat(getComputedStyle(t).fontSize), clipped = t.scrollHeight > t.clientHeight + Math.max(2, 0.3 * fs), under = gb && tb.bottom > gb.top + 1;   // descenders of a 1.04 line overhang a little
    const tiny = c.classList.contains('card') && fs < 13.5;   // IX1: titles shrunk to a 3-5 px x-height also count as cut
    return clipped || under || tiny ? `"${t.textContent.trim().slice(0, 28)}" (${clipped ? `title ${t.scrollHeight}px in ${t.clientHeight}px` : under ? 'runs under Open the chapter' : `title ${fs.toFixed(1)} px`})` : null;
  }).filter(Boolean); });
  say('index', w, 'Q-IXCARD (IX1)', !cut.length, `${cut.length} cards cut: ${cut.slice(0, 6).join('; ')}`);
  // Q-IXTICK (IX2): a top-row tick's line runs down through the lower row: it may not cross a lower-row tick's label
  const tk = await page.evaluate(() => { const T = [...document.querySelectorAll('.tick')].filter(e => e.getBoundingClientRect().width > 0)
      .map(e => ({ y: e.textContent.trim(), lv: +(e.style.getPropertyValue('--lv') || 0), r: e.getBoundingClientRect() }));
    const out = []; for (const a of T) if (a.lv === 0) for (const b of T) if (b.lv === 1 && a.r.left >= b.r.left + 6 - 1 && a.r.left <= b.r.right + 1) out.push(`${a.y} through ${b.y}`);
    return out; });
  if (w > 760) say('index', w, 'Q-IXTICK (IX2)', !tk.length, `${tk.length}: ${tk.join('; ')}`);
  if (w > 1000) {   // Q-HUBGAP (design major, dry-run 3, 2026-11-28): the chapter captions follow the era line; the rail shared
    // their grid row, so at 1440 the captions waited for the rail's end, 880 px of empty column under the line
    const gaps = [];
    const ht = [];
    for (const vw of [1280, 1440, 1920]) {
      await page.setViewportSize({ width: vw, height: 900 }); await page.waitForTimeout(400);
      // Q-HUBTEXT (design major on 783d462): no text on the hub overprints other text or a play icon, and no "·" sits on
      // a line of its own (the door labels and captions were nowrap and ran into the next column; the cards' count spans
      // took ".ch-m span { display: block }" and stacked one count and one dot to a line)
      (await page.evaluate(() => {
        const out = [], rs = [], rg = document.createRange(), w = document.createTreeWalker(document.querySelector('main') || document.body, NodeFilter.SHOW_TEXT);
        for (let t; (t = w.nextNode());) { const s = t.textContent.trim(); if (!s) continue; const e = t.parentElement;
          if (e.closest('script, style, svg, .sr-only, [aria-hidden="true"]') || getComputedStyle(e).visibility === 'hidden') continue;
          const fold = e.closest('details'); if (fold && !fold.open && !e.closest('summary')) continue;
          rg.selectNodeContents(t); const q = [...rg.getClientRects()].filter(r => r.width > 1 && r.height > 1);
          q.forEach(r => rs.push({ r, t: s.slice(0, 24), e }));
          if (s === '·' && q.length && !(t.parentElement.closest('.nw'))) { const d = q[0], h = t.parentElement.classList.contains('sep') ? t.parentElement : t;   // a dot inside its count's own span cannot leave it
            const a = h.previousElementSibling, b = h.nextElementSibling, aR = a ? [...a.getClientRects()].pop() : null, bR = b ? b.getClientRects()[0] : null;
            if ((!aR || Math.abs(aR.bottom - d.bottom) > 3) && (!bR || Math.abs(bR.top - d.top) > 3)) out.push(`a "·" alone on a line (${(e.closest('[class]') || e).className.split(' ')[0]})`);
            // ... and never starts a line: it stays with the count before it (design on ff5f2e6: "· about 30 min" on the EN captions)
            else if (aR && Math.abs(aR.bottom - d.bottom) > 3) out.push(`a "·" starts a line (${(e.closest('[class]') || e).className.split(' ')[0]})`); } }
        const icons = [...document.querySelectorAll('.hear-i')].map(i => i.getBoundingClientRect()).filter(r => r.width);
        const hit = (a, b, m) => a.left < b.right - m && b.left < a.right - m && a.top < b.bottom - m && b.top < a.bottom - m;
        for (let i = 0; i < rs.length; i++) {
          for (let j = i + 1; j < rs.length; j++) if (rs[i].e !== rs[j].e && !rs[i].e.contains(rs[j].e) && !rs[j].e.contains(rs[i].e) && hit(rs[i].r, rs[j].r, 1)) out.push(`"${rs[i].t}" over "${rs[j].t}"`);
          for (const ic of icons) if (hit(rs[i].r, ic, 0.5)) out.push(`"${rs[i].t}" over a play icon`);
        }
        return [...new Set(out)].slice(0, 6); })).forEach(x => ht.push(`${vw}: ${x}`));
      const g = await page.evaluate(() => { const l = document.querySelector('.index .line'), c = document.querySelector('.index .ch-caps');
        if (!l || !c || !c.getBoundingClientRect().height) return null; return Math.round(c.getBoundingClientRect().top - l.getBoundingClientRect().bottom); });
      if (g != null && g > 60) gaps.push(`${vw}: ${g} px`);
    }
    await page.setViewportSize({ width: w, height: hgt }); await page.waitForTimeout(400);
    say('index', w, 'Q-HUBGAP', !gaps.length, `captions start more than 60 px under the era line: ${gaps.join(', ')}`);
    say('index', w, 'Q-HUBTEXT', !ht.length, `${ht.length}: ${ht.slice(0, 5).join('; ')}`);
  }
  for (const mode of ['light', 'dark']) {   // Q-BRANDMARK on the hub, both themes
    await page.evaluate(m => { document.documentElement.dataset.mode = m; if (m === 'dark') document.documentElement.dataset.theme = 'dark'; else delete document.documentElement.dataset.theme; }, mode);
    await page.waitForTimeout(900);
    const bm = await brandMark(page);
    say('index', w, `Q-BRANDMARK ${mode}`, !bm.length, bm.join('; '));
  }
  await page.evaluate(() => { document.documentElement.dataset.mode = 'light'; delete document.documentElement.dataset.theme; });
  if (w < 760) {   // Q-WIDTH320 on the hub too (director 2026-11-28)
    await page.setViewportSize({ width: 320, height: 800 }); await page.waitForTimeout(500);
    const n = await page.evaluate(() => { const de = document.documentElement, cw = de.clientWidth;
      return { sw: Math.max(de.scrollWidth, document.body.scrollWidth), cw, past: [...new Set([...document.querySelectorAll('header.bar *, header *')]
        .filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > cw + 0.5; })
        .map(e => `${e.tagName.toLowerCase()}.${String(e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className).split(' ')[0]} to ${Math.round(e.getBoundingClientRect().right)}`))].slice(0, 4) }; });
    say('index', w, 'Q-WIDTH320', n.sw <= n.cw + 1 && !n.past.length, `at 320: page ${n.sw} px (screen ${n.cw}); past the edge: ${n.past.join(', ')}`);
  }
  await ctx.close();
}
await browser.close();
console.log(fails ? `check-qa: ${fails} failing` : 'check-qa: all checks pass');
process.exit(fails ? 1 : 0);

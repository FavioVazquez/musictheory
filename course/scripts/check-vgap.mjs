// Q-VGAP (owner bug via the director, 2026-11-28: "it has a big space between things, it's weird"): no page of the course
// has a vertical stretch of empty column. The hub's chapter list and its map shared one grid row, so the next section
// waited for the taller column and about 800 px of blank page sat beside the list.
// Every page (hub and chapters), at 1440x900, 1280x720, 1024x768, 768, 390 and 320. Content boxes, in page coordinates:
// each text line (closed folds skipped: Chrome still reports their boxes), each image, drawing, video, control, and each
// element with a visible background or border (shorter than two screens). Grouped by column: the chapter list (nav.rail
// or .rail, a chapter's scene list) is its own column, everything else in <main> is the main column. Within each column, from its first
// content to its last, a stretch over 160 px with no content box fails, unless ALLOW names it with a reason.
// Q-EDGE (design on 9d0ddd3, hub: the cutoff note was one unwrapped line right-aligned to the red rule, and below 1366 px
// its start ran off the left edge: "...riment: a computer model" at 1024): on the same views, plus the hub at 1920, 1536, 1366
// and 1280 x 800, no line of text starts left of the viewport or ends past its right edge, as seen (cut by any ancestor that clips
// its overflow). Text inside a scroller (overflow-x auto or scroll) and visually hidden text (clip, clip-path, a box of
// 1 px or less) are skipped.
// Usage: node check-vgap.mjs BASE_URL PREFIX [slug,...]   (check-vgap.sh serves the tree)   exit 1 on any stretch
const [baseUrl, prefix, only] = process.argv.slice(2);
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const browser = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
const SIZES = [[1440, 900], [1280, 720], [1024, 768], [768, 1024], [390, 844], [320, 800]], MAX = 160;
// deliberate spacing, declared: [page ('*' any), content just below, content just above, most px, reason]
const ALLOW = [
  ['*', 'p.eyebrow', 'p.rd-promise', 200, 'a Reading music lesson opens its story under the lesson head, with the same section padding as a chapter under its hero'],
  ['*', 'p.eyebrow', 'section.cover', 200, 'the story opens under the hero: its section padding (96 px) and eyebrow margin (18 px), plus at 761-1279 px the row the scene strip keeps for itself (the strip replaces the side rail there and shows once the reader scrolls past the hero): 159 px at 1024 and 768, 114 at 1440'],
];
const HUB_MORE = [[1920, 1080], [1536, 864], [1366, 768], [1280, 800]];
const pages = [['index', `${prefix}/index.html`], ...(only ? only.split(',') : []).map(s => [s, `${prefix}/${s}/index.html`])];
let bad = 0, n = 0;
let badEdge = 0;
for (const [slug, path] of pages) for (const [w, h] of (slug === 'index' ? [...HUB_MORE, ...SIZES] : SIZES)) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h } }); const page = await ctx.newPage();
  await page.goto(baseUrl + path, { waitUntil: 'load' }); await page.waitForTimeout(900);
  for (let y = 0; y < 80000; y += Math.round(h * 0.9)) { const H = await page.evaluate(v => { scrollTo(0, v); return document.documentElement.scrollHeight; }, y); await page.waitForTimeout(25); if (y > H) break; }
  await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(400);
  let edges = [];
  const gaps = await page.evaluate(([MAX, ALLOW, slug]) => {
    const main = document.querySelector('main'); if (!main) return [['no <main> on the page'], []];
    const vh = innerHeight, sy = scrollY, cols = { main: [], list: [], margin: [] };
    const shown = e => { for (let q = e; q && q !== document.body; q = q.parentElement) { const s = getComputedStyle(q); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.05) return false; } return true; };
    const closed = e => { const f = e.closest('details'); return f && !f.open && !e.closest('summary'); };
    // the chapter list or scene rail; the margin notes and margin figures (their own column: design's Q-GAP on ff5f2e6, ch 9
    // at 768: the notes beside the reading column hid 196-264 px of blank in it); a choose box is an <aside> in the main column
    const col = e => e.closest('nav.rail, .rail') ? 'list' : (e.closest('.sn, .mg') && getComputedStyle(e.closest('.sn, .mg')).float !== 'none') ? 'margin' : 'main';
    const fixedUp = e => { for (let q = e; q && q !== document.body; q = q.parentElement) if (getComputedStyle(q).position === 'fixed') return true; return false; };
    const push = (e, r, what) => { if (r.width < 1 || r.height < 1) return; cols[col(e)].push({ t: r.top + sy, b: r.bottom + sy, l: r.left, r: r.right, what }); };
    const name = e => { const c = typeof e.className === 'string' ? e.className.trim().split(/\s+/)[0] : ''; return e.tagName.toLowerCase() + (c ? '.' + c : ''); };
    const rg = document.createRange(), tw = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
    for (let t; (t = tw.nextNode());) { const e = t.parentElement; if (!t.textContent.trim() || e.closest('script, style') || closed(e) || fixedUp(e) || !shown(e)) continue;
      rg.selectNodeContents(t); for (const r of rg.getClientRects()) push(e, r, name(e)); }
    for (const e of main.querySelectorAll('*')) {
      if (closed(e) || fixedUp(e)) continue;
      const tag = e.tagName.toLowerCase(), cs = getComputedStyle(e);
      const replaced = /^(img|svg|canvas|video|iframe|input|button|select|picture|hr)$/.test(tag);
      const painted = (cs.backgroundImage !== 'none' || !/rgba\(0, 0, 0, 0\)|transparent/.test(cs.backgroundColor) || parseFloat(cs.borderTopWidth) > 0 || parseFloat(cs.borderBottomWidth) > 0 || parseFloat(cs.borderLeftWidth) > 0);
      if (!replaced && !painted) continue;
      if (e.closest('svg') && tag !== 'svg') continue;
      const r = e.getBoundingClientRect(); if (r.height > 2 * vh && !replaced) continue;
      if (!shown(e)) continue;
      push(e, r, name(e));
    }
    const out = [], edge = [], vw = document.documentElement.clientWidth;
    // what is seen of a text line: its box cut by every ancestor that clips (overflow other than visible); null when a
    // scroller holds it (its own scrolling, not the page's edge) or it is visually hidden (clip, clip-path, a 1 px box)
    const seen = (e, r) => { let L = r.left, R = r.right; for (let q = e; q && q !== document.documentElement; q = q.parentElement) { const s = getComputedStyle(q);
      if (/auto|scroll/.test(s.overflowX) || (s.clip && s.clip !== 'auto') || s.clipPath !== 'none') return null;
      const b = q.getBoundingClientRect(); if (b.width <= 1 || b.height <= 1) return null;
      if (s.overflowX !== 'visible') { L = Math.max(L, b.left); R = Math.min(R, b.right); } } return R - L >= 1 ? { left: L, right: R } : null; };
    const tw2 = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let t; (t = tw2.nextNode());) { const e = t.parentElement; if (!t.textContent.trim() || e.closest('script, style') || closed(e) || !shown(e)) continue;
      rg.selectNodeContents(t); const rs = [...rg.getClientRects()].filter(r => r.width >= 1 && r.height >= 1).map(r => seen(e, r)).filter(Boolean);
      const off = rs.find(r => r.left < -1 || r.right > vw + 1); if (!off) continue;
      edge.push(`${name(e)} "${t.textContent.trim().slice(0, 40)}" runs off the ${off.left < -1 ? 'left' : 'right'} edge (text from x ${Math.round(off.left)} to ${Math.round(off.right)}, viewport ${vw})`); }
    // Q-STRIPNOTE (design on 9d0ddd3, ch 0 and ch 9 at 1280 x 720): from 761 to 1365 px a chapter hero's cutoff note sits
    // under the strip, not on it (on the strip its box covered 81% of a staff strip's height, the staff just before the rule)
    if (innerWidth >= 761 && innerWidth <= 1365) for (const n of document.querySelectorAll('.roll-note')) { if (!shown(n)) continue; const b = n.getBoundingClientRect(); if (!b.width) continue;
      const s = n.closest('.roll-box')?.querySelector('.roll-strip')?.getBoundingClientRect();
      if (s && b.bottom > s.top && b.top < s.bottom) edge.push(`the cutoff note sits on the strip, covering ${Math.round(100 * (Math.min(b.bottom, s.bottom) - Math.max(b.top, s.top)) / s.height)}% of its height (Q-STRIPNOTE)`); }
    // Q-ODDCELL (design on 9d0ddd3, ch 5 and ch 7 at 390): the records' tab grid leaves no empty half-row under a rule (a
    // last tab alone in its row spans it)
    for (const g of document.querySelectorAll('.cg-tabs')) { if (!shown(g) || getComputedStyle(g).gridTemplateColumns.split(' ').length !== 2) continue; const kids = [...g.children].filter(k => k.getBoundingClientRect().width); if (kids.length < 2) continue;
      const last = kids[kids.length - 1].getBoundingClientRect(), gb = g.getBoundingClientRect(), mates = kids.filter(k => Math.abs(k.getBoundingClientRect().top - last.top) < 2);
      if (mates.length === 1 && gb.right - last.right > 40) edge.push(`the records' last tab sits alone in a half-empty row (Q-ODDCELL)`); }
    // Q-DOUBLERULE (design on 9d0ddd3, ch 3): two disclosures in a row share one rule, not two a few px apart
    for (const d of document.querySelectorAll('details.more + details.more')) { const a = d.previousElementSibling; const pd = d.parentElement.closest('details'); if (!shown(d) || !shown(a) || (pd && !pd.open)) continue;
      const gap = d.getBoundingClientRect().top - a.getBoundingClientRect().bottom, ab = parseFloat(getComputedStyle(a).borderBottomWidth), dt = parseFloat(getComputedStyle(d).borderTopWidth);
      if (ab > 0 && dt > 0 && gap > 0.5 && gap < 40) edge.push(`two rules ${Math.round(gap)} px apart between "${(a.querySelector('summary')?.textContent || '').trim().slice(0, 30)}" and the next fold (Q-DOUBLERULE)`); }
    // Q-YEARS (design on 709d84c: at 1024 ch 10's "1907 Scriabin's Fifth" ran into "1909 Op. 11", ch 0's "1870 Musikverein"
    // and "1887 Gramophone disc" printed over each other): in a hero's year rows no two labels' visible words touch
    const yrBoxes = [...document.querySelectorAll('.cv-years .yr')].flatMap((y, k) => [...y.querySelectorAll(':scope > b, :scope > .yl')]
      .filter(e => shown(e) && getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().width > 0).map(e => ({ k, r: e.getBoundingClientRect(), t: y.textContent.trim().slice(0, 24) })));
    const yHits = [];
    for (let a = 0; a < yrBoxes.length; a++) for (let c = a + 1; c < yrBoxes.length; c++) { const A = yrBoxes[a], C = yrBoxes[c];
      if (A.k !== C.k && A.r.left < C.r.right - 0.5 && C.r.left < A.r.right - 0.5 && A.r.top < C.r.bottom - 0.5 && C.r.top < A.r.bottom - 0.5) yHits.push(`"${A.t}" / "${C.t}"`); }
    if (yHits.length) edge.push(`year labels touch: ${[...new Set(yHits)].slice(0, 3).join('; ')} (Q-YEARS)`);
    // and no year without its words (design on 5964a9e: 13 bare years at 1024/768), and 16 px between neighbours in a row
    const bare = [...document.querySelectorAll('.cv-years .yr')].filter(y => shown(y) && getComputedStyle(y).visibility !== 'hidden' && y.querySelector(':scope > b') && (!y.querySelector(':scope > .yl') || !shown(y.querySelector(':scope > .yl')))).map(y => y.textContent.trim().slice(0, 20));
    if (bare.length) edge.push(`years shown without their words: ${bare.slice(0, 3).join('; ')} (Q-YEARS)`);
    // a right-set label right after a left-set one in the same row keeps 12 px (design's ruling on 5964a9e: closer, two captions read as one line; 28, else 20, where the layout fits) (their words face each other)
    const rowsY = {}; [...document.querySelectorAll('.cv-years .yr')].filter(y => shown(y) && getComputedStyle(y).visibility !== 'hidden' && y.getBoundingClientRect().width).forEach(y => { const r = y.getBoundingClientRect(), k = Math.round(r.top / 6); (rowsY[k] = rowsY[k] || []).push({ l: r.left, r: r.right, flip: y.classList.contains('flip'), t: y.textContent.trim().slice(0, 20) }); });
    const close = []; for (const row of Object.values(rowsY)) { row.sort((a, b) => a.l - b.l); for (let i = 1; i < row.length; i++) if (!row[i - 1].flip && row[i].flip && row[i].l - row[i - 1].r < 12) close.push(`"${row[i - 1].t}" / "${row[i].t}" ${Math.round(row[i].l - row[i - 1].r)} px`); }
    if (close.length) edge.push(`facing year labels closer than 12 px: ${close.slice(0, 3).join('; ')} (Q-YEARS)`);
    const tight = yrBoxes.filter(x => x.r.right > vw - 12 || x.r.left < 12).map(x => x.t);   // and keep 12 px from the screen's edges (design: ES ch 10 "1912 Pierrot" 4 px from the right at 1024)
    if (tight.length) edge.push(`year labels within 12 px of the screen's edge: ${[...new Set(tight)].slice(0, 3).join('; ')} (Q-YEARS)`);
    // Q-CARDGAP (design on 709d84c, ch 4, 7, 10 and 13 at 1024): text after a record card starts 16 px or more below it
    for (const cd of document.querySelectorAll('.sp-card')) { if (!shown(cd) || !cd.getBoundingClientRect().width) continue; const cb = cd.getBoundingClientRect();
      const nxt = [...main.querySelectorAll('p, h3, h4, figure, ul, ol')].filter(e => shown(e) && !cd.contains(e) && !e.contains(cd) && e.getBoundingClientRect().height && e.getBoundingClientRect().top >= cb.bottom - 1 && e.getBoundingClientRect().left < cb.right && cb.left < e.getBoundingClientRect().right).sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top)[0];
      if (nxt) { const g = nxt.getBoundingClientRect().top - cb.bottom; if (g < 16) edge.push(`text starts ${Math.round(g)} px under a record card (16 wanted, Q-CARDGAP)`); } }
    // Q-TITLEFIG (design on 709d84c at 768: the hero title's last letter over the picture or its caption): the hero title's
    // box keeps clear of the hero picture's (picture, caption and its "look closer")
    { const tl = document.querySelector('.cover .cv-title'), fg = document.querySelector('.cover .cv-fig');
      if (tl && fg && shown(fg) && fg.getBoundingClientRect().width) { const a = tl.getBoundingClientRect(), b = fg.getBoundingClientRect();
        if (a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) edge.push(`the hero title runs ${Math.round(a.right - b.left)} px onto the hero picture (Q-TITLEFIG)`); } }
    // Q-HEADBAR (design BLOCKER on e533f63: the Reading music heads drew under the bar at x 0, the titles over the brand,
    // Menu and the sound button): the page's h1 and the eyebrow above it keep clear of everything the bar shows, and of
    // the screen's first 12 px
    { const bar = document.querySelector('header.bar'), h1 = main.querySelector('h1');
      if (bar && h1 && shown(h1) && h1.getBoundingClientRect().width) { const ht = h1.getBoundingClientRect().top;
        const heads = [h1, ...[...main.querySelectorAll('.eyebrow')].filter(e => shown(e) && e.getBoundingClientRect().width && e.getBoundingClientRect().bottom <= ht + 1 && e.getBoundingClientRect().bottom > ht - 160)];
        const items = [...bar.querySelectorAll('.brand, .centre, .doors-nav a, .lang-nav, .menu-btn, .lang-one, button')].filter(e => !e.closest('.menu-sheet') && shown(e) && e.getBoundingClientRect().width);
        const hit = [];
        for (const e of heads) { const a = e.getBoundingClientRect(), what = e.tagName === 'H1' ? 'the title' : 'the eyebrow';
          if (a.left < 12) hit.push(`${what} starts at x ${Math.round(a.left)}`);
          for (const f of items) { const b = f.getBoundingClientRect();
            if (a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) hit.push(`${what} over the bar's "${(f.textContent || f.getAttribute('aria-label') || f.className).trim().slice(0, 24)}"`); } }
        if (hit.length) edge.push(`page head under the bar: ${[...new Set(hit)].slice(0, 4).join('; ')} (Q-HEADBAR)`); } }
    // Q-HUBMAP (design on 709d84c, the hub at 768: lane bars through the plate captions, clipped card titles, touching axis
    // years): at 1000 px and below the hub's map is the phone's list (no positioned card or tick shows); at every size no
    // two lines of text in the map overlap
    const line = document.querySelector('.index .line');
    if (line) {
      if (innerWidth <= 1000 && [...line.querySelectorAll('.card, .tick')].some(e => shown(e) && e.getBoundingClientRect().width)) edge.push('the hub shows the positioned map at 1000 px or below (Q-HUBMAP)');
      const tb = []; const tw3 = document.createTreeWalker(line, NodeFilter.SHOW_TEXT);
      for (let t; (t = tw3.nextNode());) { const e = t.parentElement; if (!t.textContent.trim() || !shown(e) || getComputedStyle(e).visibility === 'hidden') continue; rg.selectNodeContents(t); for (const r of rg.getClientRects()) if (r.width > 1 && r.height > 1) tb.push({ e, r, t: t.textContent.trim().slice(0, 20) }); }
      const hh = [];
      for (let a = 0; a < tb.length; a++) for (let c = a + 1; c < tb.length; c++) { const A = tb[a], C = tb[c]; if (A.e === C.e) continue;
        const vo = Math.min(A.r.bottom, C.r.bottom) - Math.max(A.r.top, C.r.top);   // two lines of one tight paragraph share a few px; words printed over words share most
        if (A.r.left < C.r.right - 1 && C.r.left < A.r.right - 1 && vo > 0.4 * Math.min(A.r.height, C.r.height)) hh.push(`"${A.t}" / "${C.t}"`); }
      if (hh.length) edge.push(`hub map text overlaps: ${hh.slice(0, 3).join('; ')} (Q-HUBMAP)`);
    }
    // Q-YEARTICK (design on 709d84c, ES ch 7 at 1024): a hero's lower year row starts where its strip ends
    for (const rb of document.querySelectorAll('.cv-roll .roll-box')) { const yr = rb.parentElement.querySelector(':scope > .cv-years:not(.cv-years-up)');
      if (!yr || !shown(yr) || !yr.getBoundingClientRect().height || innerWidth <= 760) continue;   // a phone's years are a list under the strip (CSS)
      const g = yr.getBoundingClientRect().top - rb.getBoundingClientRect().bottom; if (Math.abs(g) > 2) edge.push(`the lower year row starts ${Math.round(g)} px under its strip (Q-YEARTICK)`); }
    // Q-RDLIST (course-films via the director: the reading landing printed each lesson number twice, title and description
    // ran together): no list marker, each lesson's number once, its description on its own line under the title
    for (const li of document.querySelectorAll('.rd-lessons > li')) { if (!shown(li)) continue;
      if (getComputedStyle(li).listStyleType !== 'none' && getComputedStyle(li.parentElement).listStyleType !== 'none') edge.push('the lesson list shows list markers (Q-RDLIST)');
      const vis = [...li.querySelectorAll('*')].filter(e => shown(e) && e.getBoundingClientRect().width && !e.children.length).map(e => e.textContent).join(' ');
      const n = (vis.match(/\b\d+\b/) || [''])[0]; if (n && (vis.match(new RegExp(`(^|\\D)${n}(\\D|$)`, 'g')) || []).length > 1 && /^\s*\d+\s/.test(vis)) edge.push(`a lesson's number shows twice: "${vis.trim().slice(0, 40)}" (Q-RDLIST)`);
      const b = li.querySelector('.rd-t, b'), p = li.querySelector('.rd-p');
      if (b && p && shown(p) && p.getBoundingClientRect().top < b.getBoundingClientRect().bottom - 1) edge.push(`a lesson's description runs on from its title: "${b.textContent.slice(0, 30)}" (Q-RDLIST)`); }
    // and the years that matter stay (design's ruling): the 1909 year and any year the hero's caption names (the scenes'
    // years are kept first among the rest, as room allows)
    { const prose = [...document.querySelectorAll('.cover figcaption, .cover .cv-lede')].map(e => e.textContent).join(' ');
      const lost = [...document.querySelectorAll('.cv-years .yr.yx')].map(y => (y.querySelector('b') || {}).textContent || '').map(s => s.trim()).filter(y => y && (y === '1909' || new RegExp(`(^|\\D)${y}(\\D|$)`).test(prose)));
      if (lost.length && innerWidth > 760) edge.push(`1909 or a year the hero's caption names is hidden: ${[...new Set(lost)].slice(0, 4).join(', ')} (Q-YEARS)`); }
    // Q-YEARWRAP (design on 5964a9e: "In / C", "La / mer", "rock / and / roll"): a year label of 14 characters or fewer
    // never breaks over lines
    for (const l of document.querySelectorAll('.cv-years .yr > .yl')) { if (!shown(l) || getComputedStyle(l.parentElement).visibility === 'hidden') continue; const txt = l.textContent.trim();
      if (txt.length <= 14 && /[\s ]/.test(txt)) { rg.selectNodeContents(l); const lines = new Set([...rg.getClientRects()].filter(r => r.width > 1).map(r => Math.round(r.top))).size; if (lines > 1) edge.push(`the short year label "${txt}" breaks over ${lines} lines (Q-YEARWRAP)`); } }
    // Q-URLBREAK (design on 5964a9e: "louisarmstronghouse.or / g"): a source link's host name breaks only after a dot
    for (const a of document.querySelectorAll('.sn .s, .sn-m .s')) { if (!shown(a) || !a.getBoundingClientRect().width) continue;
      const txt = a.textContent; let prevTop = null, bad = false; const r2 = document.createRange();
      for (const node of [...a.childNodes].filter(n => n.nodeType === 3)) for (let i = 0; i < node.length; i++) { r2.setStart(node, i); r2.setEnd(node, i + 1); const rc = r2.getClientRects()[0]; if (!rc) continue;
        const top = Math.round(rc.top); if (prevTop !== null && top > prevTop + 2 && i > 0 && !'.-'.includes(node.data[i - 1])) bad = true; /* after a dot, or a hyphen (berliner-philharmoniker.de) */ prevTop = top; }
      // unless a part of the host is itself wider than the note's box (then no break can avoid it)
      if (bad) { const cx = (window.__urlcx = window.__urlcx || document.createElement('canvas').getContext('2d')); const cs = getComputedStyle(a); cx.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
        const pe = a.parentElement, ps = getComputedStyle(pe), box = pe.clientWidth - parseFloat(ps.paddingLeft) - parseFloat(ps.paddingRight), ls = parseFloat(cs.letterSpacing) || 0;   // the link's line width
        const widest = Math.max(...txt.split(/(?<=[.-])/).map(seg => cx.measureText(seg).width + ls * seg.length));
        if (widest < box - 1) edge.push(`a source link breaks inside its host name: "${txt.slice(0, 40)}" (Q-URLBREAK)`); } }
    // Q-RAILFADE (design on 5964a9e: the scene rail at 1024/768 was cut at the right with no fade): a rail that scrolls
    // sideways fades its ends
    for (const ri of document.querySelectorAll('.rail-in')) { if (!shown(ri) || ri.scrollWidth <= ri.clientWidth + 2) continue; const cs = getComputedStyle(ri);
      if ((cs.maskImage || cs.webkitMaskImage || 'none') === 'none') edge.push('the scene rail scrolls sideways with no fade at its ends (Q-RAILFADE)'); }
    // the hub's chapters in order: one rule between items, not the item's and its link's (design on 5964a9e, at 768; Q-DOUBLERULE)
    for (const li of document.querySelectorAll('.ix-order li')) { if (!shown(li) || !li.getBoundingClientRect().height) continue; const a = li.querySelector('a');
      if (a && parseFloat(getComputedStyle(li).borderTopWidth) > 0 && parseFloat(getComputedStyle(a).borderBottomWidth) > 0) { edge.push('the hub list draws two rules between chapters (Q-DOUBLERULE)'); break; } }
    // Q-ACCFONT (course review M-R5: 𝄪 and 𝄫 drew as empty boxes): every text with an accidental sign (♭ ♮ ♯ 𝄪 𝄫) is set in a
    // stack that has the "MT Accidentals" face (studio b77a119's fonts.css), and that face is on the page
    { const acc = /[♭-♯]|\ud834[\udd2a\udd2b]/; let missing = 0, sample = '';
      const tw4 = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let t; (t = tw4.nextNode());) { if (!acc.test(t.textContent)) continue; const e = t.parentElement; if (!shown(e) || e.closest('script, style, svg')) continue;
        if (!/MT Accidentals/.test(getComputedStyle(e).fontFamily)) { missing++; sample = sample || t.textContent.trim().slice(0, 30); } }
      if (missing) edge.push(`${missing} text(s) with accidental signs outside the MT Accidentals stack, e.g. "${sample}" (Q-ACCFONT)`);
      if (![...document.fonts].some(f => /MT Accidentals/.test(f.family))) { const any = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let has = false; for (let t; (t = any.nextNode());) if (acc.test(t.textContent)) { has = true; break; } if (has) edge.push('the page has accidental signs but no MT Accidentals face (Q-ACCFONT)'); } }
    // Q-HUBMAP, order (design on 5964a9e): below 1001 px the stacked map's chapters run in the list's order, 0-13, and the
    // line note that describes the wide map is hidden
    if (innerWidth <= 1000 && document.querySelector('.ix-order')) {
      const want = [...document.querySelectorAll('.ix-order a')].map(a => a.getAttribute('href'));
      const got = [...document.querySelectorAll('.line .mcard, .line .after-card.m a')].filter(a => shown(a) && a.getBoundingClientRect().height)
        .sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top).map(a => a.getAttribute('href'));
      const pos = got.map(h => want.indexOf(h)).filter(k => k >= 0);
      if (pos.some((k, j) => j && k < pos[j - 1])) edge.push(`the stacked map is out of the list's order: ${got.map(h => h.split('/')[0]).slice(0, 6).join(', ')}… (Q-HUBMAP)`);
      const ln = document.querySelector('.door-line'); if (ln && shown(ln) && ln.getBoundingClientRect().height) edge.push('the line note shows below 1001 px (Q-HUBMAP)');
    }
    // Q-SOUND (design on 5964a9e: the hub plays sound and had no control): every course page's bar has the sound control
    { const plays = document.querySelector('.hear, audio, [data-sm-guide], .cv-play, #lg'); const sc = document.querySelector('header.bar .mt-sound');   // a page that plays sound
      if (plays && (!sc || !sc.getBoundingClientRect().width)) edge.push('no sound control in the bar (Q-SOUND)'); }
    // Q-FOOTGAP (design on 9d0ddd3, the 390 hub): on a phone the footer's staff rule sits a section break (96 px or more)
    // below the page, so it reads as the page's end, not one more empty row of the list above it
    const fr = document.querySelector('.foot-rule');
    if (innerWidth <= 760 && fr && shown(fr)) { const gap = fr.getBoundingClientRect().top - main.getBoundingClientRect().bottom; if (gap < 96) edge.push(`the footer's staff rule sits ${Math.round(gap)} px under the page (96 wanted, Q-FOOTGAP)`); }
    // the hub's cutoff note starts at or right of the page margin (the About block's left edge)
    const note = document.querySelector('.dbar-k'), about = document.querySelector('.about');
    if (note && about && shown(note)) { const nl = note.getBoundingClientRect().left, al = about.getBoundingClientRect().left;
      if (nl < al - 1) edge.push(`p.dbar-k starts at x ${Math.round(nl)}, left of the page margin (${Math.round(al)})`); }
    // the hub's head: each of its columns starts with the others (design's Q-GAP on ff5f2e6: the title sat low beside a
    // taller lede, 205-343 px of blank above it at 1024 and 768)
    const intro = document.querySelector('.door .intro');
    if (intro && getComputedStyle(intro).display === 'grid') {
      const kids = [...intro.children].filter(c => shown(c) && c.getBoundingClientRect().height).map(c => ({ r: c.getBoundingClientRect(), n: c.className.split(' ')[0] }));
      const t0 = Math.min(...kids.map(k => k.r.top));
      // a column of the head's first row (a child stacked under another, on a narrow screen, is a later row)
      kids.filter(k => !kids.some(o => o !== k && o.r.bottom <= k.r.top + 2 && o.r.left < k.r.right && k.r.left < o.r.right))
        .forEach(k => { if (k.r.top - t0 > MAX) out.push(`hub head: ${Math.round(k.r.top - t0)} px empty above .${k.n}`); });
    }
    for (const [k, bx] of Object.entries(cols)) {
      if (!bx.length || k === 'margin') continue;   // the margin column is notes beside the text: it may pause
      bx.sort((a, b) => a.t - b.t);
      let end = bx[0].b, endWhat = bx[0].what;
      for (const x of bx.slice(1)) {
        // a block that spans the margin column (a scene panel) waits for the notes beside the text: where the margin
        // notes cover the stretch, that pause is the layout's, not a gap (design's Q-GAP counts it the same way)
        const mL = cols.margin.length ? Math.min(...cols.margin.map(m => m.l)) : Infinity;
        const notesEnd = Math.max(-Infinity, ...cols.margin.filter(m => m.t < x.t && m.b > end).map(m => m.b));
        if (k === 'main' && x.t - end > MAX && x.r > mL + 4 && notesEnd > end && x.t - notesEnd <= MAX) { if (x.b > end) { end = x.b; endWhat = x.what; } continue; }
        if (x.t - end > MAX) {
          const allow = ALLOW.find(([pg, below, above, most]) => (pg === '*' || pg === slug) && x.what === below && endWhat === above && x.t - end <= most);
          if (!allow) out.push(`${k} column: ${Math.round(x.t - end)} px empty from y ${Math.round(end)} (under ${endWhat}) to ${Math.round(x.t)} (${x.what})`);
        }
        if (x.b > end) { end = x.b; endWhat = x.what; }
      }
    }
    return [out, edge];
  }, [MAX, ALLOW, slug]).then(([g, e]) => { edges = e; return g; });
  n++;
  if (gaps.length) { bad++; console.log(`FAIL ${prefix}/${slug} @${w}x${h} Q-VGAP: ${gaps.slice(0, 3).join('; ')}`); }
  else console.log(`PASS ${prefix}/${slug} @${w}x${h} Q-VGAP`);
  if (edges.length) { badEdge++; console.log(`FAIL ${prefix}/${slug} @${w}x${h} Q-EDGE: ${edges.slice(0, 8).join('; ')}`); }
  await ctx.close();
}
console.log(bad ? `Q-VGAP ${prefix}: ${bad} of ${n} views have an empty stretch over ${MAX} px` : `Q-VGAP ${prefix}: ${n} views, no empty stretch over ${MAX} px`);
console.log(badEdge ? `Q-EDGE ${prefix}: ${badEdge} of ${n} views have text off the screen's edge` : `Q-EDGE ${prefix}: ${n} views, no text off the screen's edge`);
await browser.close();
process.exit(bad || badEdge ? 1 : 0);

// Q-RDCARD (the owner, 2026-11-29: "Yes, near Start here"): with the Reading music track on, the hub shows its card
// next to the Start-here card at every size, EN and ES: visible, a link to reading/, within 48 px of the Start-here card
// (stacked under it, or beside it in the same row), nothing of it clipped off the screen; and About's line that says
// "You don't need to read music" carries a link to the track.
//   node check-rdcard.mjs BASE PREFIX...     exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...prefixes] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
let bad = 0, n = 0;
const fail = (u, w) => { bad++; console.log(`FAIL ${u} Q-RDCARD: ${w}`); };
for (const pre of prefixes) for (const [w, h] of [[1920, 1080], [1680, 1050], [1440, 900], [1366, 768], [1280, 720], [1101, 800], [1024, 768], [768, 1024], [414, 896], [390, 844], [320, 800]]) {
  const p = await b.newPage({ viewport: { width: w, height: h } });
  await p.goto(`${base}${pre}/`, { waitUntil: 'load' }); await p.waitForTimeout(400);
  const r = await p.evaluate(() => {
    const R = e => { if (!e) return null; const b = e.getBoundingClientRect(); return { l: b.left, t: b.top + scrollY, r: b.right, b: b.bottom + scrollY, w: b.width, h: b.height }; };
    const card = document.querySelector('.rd-card'), start = document.querySelector('.before .splate:not(.rd-card)');
    const who = [...document.querySelectorAll('.about p')].find(p => p.querySelector('a[href*="reading/"]'));
    // nothing of the card's text runs past its frame (pub-c389ce2: the ES kicker, held to one line, overflowed by 26 px)
    const over = card ? [...card.querySelectorAll('*')].filter(e => { const r = e.getBoundingClientRect(), c = card.getBoundingClientRect(); return r.width && (r.right > c.right + 0.5 || r.left < c.left - 0.5); }).map(e => e.className || e.tagName) : [];
    // the kicker (design on c389ce2): its text stays inside the card's content box (not into the padding), and where it
    // takes two lines the break falls right after the "·" ("Optional ·" / "7 lessons"), never inside "7 lessons"
    let kin = true, kbreak = 'one line';
    const k = card && card.querySelector('.pl-k'), tn = k && [...k.childNodes].find(x => x.nodeType === 3);
    if (k && tn) {
      const cs = getComputedStyle(card), cr = card.getBoundingClientRect();
      const inner = cr.right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth);
      const rg = document.createRange(); rg.selectNodeContents(tn);
      if ([...rg.getClientRects()].some(x => x.right > inner + 0.5)) kin = false;
      const t = tn.textContent; let top0 = null;
      for (let i = 0; i < t.length; i++) {
        const r1 = document.createRange(); r1.setStart(tn, i); r1.setEnd(tn, i + 1); const b = r1.getBoundingClientRect();
        if (!b.width) continue; if (top0 === null) { top0 = b.top; continue; }
        if (b.top > top0 + 2) { kbreak = /·\s*$/.test(t.slice(0, i)) ? 'after the dot' : `inside: "${t.slice(0, i).trim()}" / "${t.slice(i).trim()}"`; break; }
      }
    }
    return { card: R(card), start: R(start), href: card && card.getAttribute('href'), vw: innerWidth, aboutLink: !!who, over, kin, kbreak };
  });
  const u = `${pre}/ @${w}`; n++;
  if (!r.card || !r.card.w) { fail(u, 'no Reading music card on the hub'); await p.close(); continue; }
  if (!/(^|\/)reading\/$/.test(r.href || '')) fail(u, `the card links ${r.href}, not reading/`);
  if (r.card.l < 0 || r.card.r > r.vw + 0.5) fail(u, 'the card runs off the screen');
  if (r.over.length) fail(u, `text runs past the card's frame: ${[...new Set(r.over)].join(', ')}`);
  if (!r.kin) fail(u, `the kicker runs into the card's padding`);
  if (r.kbreak.startsWith('inside')) fail(u, `the kicker breaks ${r.kbreak} (only after the "·")`);
  if (r.start) {
    const below = r.card.t - r.start.b, beside = Math.abs(r.card.t - r.start.t) < 24 ? Math.max(r.card.l - r.start.r, r.start.l - r.card.r) : Infinity;
    if (!((below >= 0 && below <= 48) || (beside >= 0 && beside <= 48))) fail(u, `the card is not next to Start here (${Math.round(below)} px under it)`);
  } else fail(u, 'no Start-here card to stand by');
  if (!r.aboutLink) fail(u, 'About has no line linking the track');
  await p.close();
}
console.log(bad ? `Q-RDCARD: ${bad} finding(s)` : `Q-RDCARD: ${n} view(s), the Reading music card stands by Start here and About links the track`);
await b.close();
process.exit(bad ? 1 : 0);

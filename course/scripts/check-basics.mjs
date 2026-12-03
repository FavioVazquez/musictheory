// Q-PLATESND and Q-BASICS (course lane, 2026-12-01; director: "Q-SIGNAL for plate sounds, layout"): the Reading music
// plates, on the basics page and in the lessons, EN and ES, in a browser with the shipped modules.
// - Q-PLATESND: every sounded plate (figure.rd-plate[data-src]): its Play gives real signal at the destination within
//   5 s (an analyser on every connection to the AudioContext's destination, as Q-SIGNAL measures), a second press
//   silences it within 0.6 s and puts the button back (aria-pressed false); a tap on its first drawn note sounds within
//   5 s. Muted (the bar's control): a Play asks "Sound is off" and nothing sounds until Turn on.
// - Q-BASICS: the basics page at 1440, 390 and 320: no sideways scroll of the page; every plate fits its column
//   (a wide plate scrolls inside its own box on a phone, and that box takes focus, as a region with a short label;
//   where it does not scroll it is no tab stop); Play and "See it" are 44 px targets; every caption and "See it" link is
//   inside the viewport horizontally; the page's contents list reaches every group heading; the Spanish page is in
//   Spanish (<html lang="es">) with Spanish labels on its buttons.
//   Also at 1024 and 768 (design QA on pub-0534771, M2: between 761 and 1024 a wide plate shrank to its column, labels at
//   5-7 px), and on every lesson page with plates: each plate sits in its box (.rp-box: a lesson's story column dropped
//   it, so a wide plate shrank on a phone too), and from 390 up no plate draws below its own size (its svg at least --pw
//   px wide) and no label in it is under 7.5 px tall.
//   A box that scrolls fades the edge with more to see (data-fade r / l r / l and a mask, design: Safari hides scrollbars);
//   a box that does not scroll has neither.
//   On faad292 (design): a plate may give up 2% to fit (svg at least 0.98 x --pw), so a box that scrolls must hold a plate
//   that does not fit even at 98% (p-dc-ds 649 and p-stems 652 scrolled 9-12 px in 640 at 1440); and a focused scrolling
//   box shows its ring (WCAG 2.4.7): focused from the keyboard it has an outline of 2 px or more, offset 0 or out, no mask
//   (a mask clipped the ring), and no clipping ancestor cuts into the 4 px around it.
//   node check-basics.mjs BASE PREFIX...      (BASE serves /listen and /es/listen)      exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...prefixes] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
const ON = 0.001, OFF = 0.0005, WAIT = 5000;
let bad = 0, plays = 0, taps = 0, pages = 0;
const fail = (u, w) => { bad++; console.log(`FAIL ${u}: ${w}`); };
const tap = () => {
  const taps = window.__taps = [], orig = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dst, ...r) {
    const out = orig.call(this, dst, ...r);
    if (dst instanceof AudioDestinationNode) { const c = dst.context; if (!c.__an) { c.__an = c.createAnalyser(); c.__an.fftSize = 2048; taps.push(c.__an); } orig.call(this, c.__an); }
    return out;
  };
  window.__rms = () => { let best = 0; const buf = new Float32Array(2048); for (const a of taps) { a.getFloatTimeDomainData(buf); let s = 0; for (const x of buf) s += x * x; best = Math.max(best, Math.sqrt(s / buf.length)); } return best; };
};
const until = async (p, want, ms) => {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { const r = await p.evaluate(() => window.__rms()); if (want ? r > ON : r < OFF) return Date.now() - t0; await p.waitForTimeout(40); }
  return null;
};

async function sound(pre, path) {
  const u = `${pre}${path}`;
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
  await ctx.addInitScript(tap);
  await ctx.addInitScript(() => { try { localStorage.removeItem('mt-sound-muted'); } catch (e) {} });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(base + u, { waitUntil: 'load' });
  if (await p.evaluate(() => !!window.MTSound && window.MTSound.muted)) await p.evaluate(() => window.MTSound.setMuted(false));
  const ids = await p.$$eval('figure.rd-plate[data-src]', fs => fs.map(f => f.id));
  for (const id of ids) {
    const btn = `#${id} .rp-play`;
    await p.evaluate(i => { for (let d = document.getElementById(i).closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true; }, id);   // a plate in a Deeper box: open it, as a reader does
    await p.locator(btn).scrollIntoViewIfNeeded();
    await p.click(btn);
    if (await until(p, true, WAIT) == null) fail(u, `${id}: no signal within 5 s of Play`);
    else plays++;
    await p.waitForTimeout(300);
    const pressed = await p.getAttribute(btn, 'aria-pressed');
    if (pressed === 'true') {          // still playing (a short plate may already have ended)
      await p.click(btn);
      if (await until(p, false, 600) == null) fail(u, `${id}: still sounding 0.6 s after the second press`);
    } else await until(p, false, 3000);
    if (await p.getAttribute(btn, 'aria-pressed') !== 'false') fail(u, `${id}: the button stays pressed after Stop`);
    const note = await p.$(`#${id} g.note[data-id]`);
    if (note) {
      await note.click({ force: true });
      if (await until(p, true, WAIT) == null) fail(u, `${id}: a tap on its first note gives no signal within 5 s`);
      else taps++;
      await until(p, false, 4000);
    } else fail(u, `${id}: no note to tap`);
  }
  if (ids.length) {      // muted: the bus asks first, nothing sounds
    await p.evaluate(() => window.MTSound.setMuted(true));
    const btn = `#${ids[0]} .rp-play`;
    await p.click(btn);
    await p.waitForTimeout(400);
    const ask = await p.$('.mt-sound-ask');
    if (!ask) fail(u, `muted: Play did not ask "Sound is off"`);
    if ((await p.evaluate(() => window.__rms())) > ON) fail(u, `muted: Play sounded`);
    if (ask) { await p.click('.mt-sound-ask button'); if (await until(p, true, WAIT) == null) fail(u, `muted: Turn on did not start the plate`); }
    await p.evaluate(() => window.MTSound.setMuted(false));
  }
  for (const e of errs) fail(u, `page error: ${e}`);
  pages++;
  console.log(`PAGE ${u}: ${ids.length} sounded plate(s)`);
  await ctx.close();
}

async function layout(pre, path, basics) {
  const u = `${pre}${path}`;
  for (const width of [1440, 1024, 768, 390, 320]) {
    const ctx = await b.newContext({ viewport: { width, height: 900 } });
    const p = await ctx.newPage();
    await p.goto(base + u, { waitUntil: 'load' });
    await p.evaluate(() => { for (const d of document.querySelectorAll('details')) d.open = true; });   // plates in a Deeper box
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    await p.keyboard.press('Tab');     // keyboard modality, so a script focus() matches :focus-visible as a Tab would
    const r = await p.evaluate(async ([basics, width]) => {
      const frame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const mask = e => { const c = getComputedStyle(e); return (c.maskImage && c.maskImage !== 'none') || (c.webkitMaskImage && c.webkitMaskImage !== 'none'); };
      const vw = document.documentElement.clientWidth, out = [];
      if (document.documentElement.scrollWidth > vw + 1) out.push(`the page scrolls sideways (${document.documentElement.scrollWidth} > ${vw})`);
      for (const f of document.querySelectorAll('figure.rd-plate')) {
        const box = f.querySelector('.rp-box'), svg = f.querySelector('svg.rp-svg'), fr = f.getBoundingClientRect();
        if (!box) { out.push(`${f.id}: the plate has no box (.rp-box), so a wide one cannot scroll and shrinks to its column`); continue; }
        if (fr.right > vw + 1 || fr.left < -1) out.push(`${f.id}: the figure runs outside the viewport (${Math.round(fr.left)}-${Math.round(fr.right)})`);
        const sr = svg.getBoundingClientRect(), br = box.getBoundingClientRect();
        if (sr.width > br.width + 1) {
          if (!box.classList.contains('rp-wide')) out.push(`${f.id}: the engraving (${Math.round(sr.width)} px) is wider than its box and the box does not scroll`);
          else if (box.getAttribute('tabindex') !== '0') out.push(`${f.id}: a scrolling box that takes no focus`);
          else if (box.getAttribute('role') !== 'region' || !(box.getAttribute('aria-label') || '').trim()) out.push(`${f.id}: a scrolling box without its region role and short label`);
        } else if (box.hasAttribute('tabindex')) out.push(`${f.id}: a box that does not scroll is a tab stop (design: only while it scrolls)`);
        if (box.scrollWidth > box.clientWidth + 1) {     // the scroll cue: the edge with more to see fades, and only that edge
          const seen = [];
          for (const [x, want] of [[0, 'r'], [Math.floor((box.scrollWidth - box.clientWidth) / 2), 'l r'], [box.scrollWidth, 'l']]) {
            box.scrollLeft = x; await frame();
            const got = box.getAttribute('data-fade');
            if (got !== want || !mask(box)) seen.push(`at scroll ${Math.round(box.scrollLeft)}: fade ${JSON.stringify(got)}${mask(box) ? '' : ' with no mask'}, not "${want}"`);
          }
          box.scrollLeft = 0; await frame();
          if (seen.length) out.push(`${f.id}: a scrolling box without its scroll cue: ${seen.join('; ')}`);
          const pw0 = parseFloat(getComputedStyle(svg).getPropertyValue('--pw'));
          if (pw0 && box.clientWidth >= Math.ceil(pw0 * 0.98)) out.push(`${f.id}: scrolls ${box.scrollWidth - box.clientWidth} px though it fits at 98% (${pw0} px in ${box.clientWidth}): a tab stop with nothing behind it`);
          box.focus(); await frame();
          if (!box.matches(':focus-visible')) out.push(`${f.id}: a scrolling box does not take keyboard focus (:focus-visible)`);
          else {
            const c = getComputedStyle(box), ow = parseFloat(c.outlineWidth) || 0, oo = parseFloat(c.outlineOffset) || 0, why = [];
            if (c.outlineStyle === 'none' || ow < 2) why.push(`outline ${c.outlineStyle} ${c.outlineWidth}`);
            if (oo < 0) why.push(`offset ${c.outlineOffset} (inside the box)`);
            if (mask(box)) why.push('a mask clips it');
            const b2 = box.getBoundingClientRect(), m = 4;
            for (let a = box.parentElement; a && a !== document.documentElement; a = a.parentElement) {
              const ac = getComputedStyle(a); if (ac.overflowX === 'visible' && ac.overflowY === 'visible' && ac.clipPath === 'none') continue;
              const ar = a.getBoundingClientRect();
              if (ar.left > b2.left - m + 0.5 || ar.right < b2.right + m - 0.5 || ar.top > b2.top - m + 0.5 || ar.bottom < b2.bottom + m - 0.5) { why.push(`${a.tagName.toLowerCase()}.${[...a.classList].join('.')} clips it`); break; }
            }
            if (why.length) out.push(`${f.id}: a focused scrolling box hides its ring: ${why.join('; ')}`);
          }
          box.blur(); await frame();
        } else if (box.hasAttribute('data-fade') || mask(box)) out.push(`${f.id}: a box that does not scroll is faded (the cue shows only while it scrolls)`);
        if (width >= 320) {       // M2: never below its own size, labels readable; at 320 too (design, week 1: p-staff 330 in 280 at 320, ES p-8va 338 at 375 shrank: a plate over 280 px is wide)
          const pw = parseFloat(getComputedStyle(svg).getPropertyValue('--pw'));
          if (pw && sr.width < pw * 0.98 - 0.5) out.push(`${f.id}: drawn at ${Math.round(sr.width)} px, below 98% of its own ${pw} px (shrunk to fit: labels at ${Math.round(sr.width / pw * 100)}%)`);
          let min = 1e9, by = '';
          for (const t of svg.querySelectorAll('text')) { const s = (t.textContent || '').trim(); const h = t.getBoundingClientRect().height; if (s && h && h < min) { min = h; by = s; } }
          if (min < 7.5) out.push(`${f.id}: the label "${by.slice(0, 30)}" is ${min.toFixed(1)} px tall (7.5 px at least)`);
        }
        for (const el of f.querySelectorAll('.rp-play, .rp-see')) { const h = el.getBoundingClientRect().height; if (h && h < 43.5) out.push(`${f.id}: ${el.className} is ${Math.round(h)} px tall (44 px target)`); }
        if (sr.height < 20) out.push(`${f.id}: the engraving is ${Math.round(sr.height)} px tall`);
        { const vb = svg.viewBox.baseVal, bb = svg.getBBox(), over = Math.max(vb.y - bb.y, bb.y + bb.height - vb.y - vb.height, vb.x - bb.x, bb.x + bb.width - vb.x - vb.width);
          if (vb && vb.width && over > 2) out.push(`${f.id}: draws ${Math.round(over)} units outside its viewBox (the plate file's viewBox should hold it)`); }
        for (const el of f.querySelectorAll('figcaption, .rp-see, .rp-play')) {
          const e = el.getBoundingClientRect(); if (e.right > vw + 1) out.push(`${f.id}: ${el.className || el.tagName} ends at ${Math.round(e.right)} px, past ${vw}`);
        }
      }
      if (basics) {
        const toc = [...document.querySelectorAll('.bs-toc a')].map(a => a.getAttribute('href').slice(1));
        const groups = [...document.querySelectorAll('h2.bs-g')].map(h => h.closest('section').id);
        for (const g of groups) if (!toc.includes(g)) out.push(`contents: no entry for #${g}`);
        for (const t of toc) if (!document.getElementById(t)) out.push(`contents: #${t} is on no section`);
      }
      return { out, lang: document.documentElement.lang, play: (document.querySelector('.rp-play .rp-l') || {}).textContent, n: document.querySelectorAll('figure.rd-plate').length };
    }, [basics, width]);
    for (const w of r.out) fail(`${u} @${width}`, w);
    if (basics && r.n < 40) fail(`${u} @${width}`, `only ${r.n} plates on the page`);
    if (basics && pre.startsWith('/es')) {
      if (r.lang !== 'es') fail(u, `<html lang="${r.lang}">`);
      if (r.play !== 'Reproducir') fail(u, `Play reads ${JSON.stringify(r.play)}, not "Reproducir"`);
    }
    await ctx.close();
    if (!basics && !r.n) break;          // a lesson without plates: nothing to lay out
  }
}

for (const pre of prefixes) {
  const ctx = await b.newContext(); const p = await ctx.newPage();
  await p.goto(`${base}${pre}/reading/`, { waitUntil: 'load' });
  const lessons = await p.$$eval('.rd-lessons a', as => as.map(a => a.getAttribute('href')));
  if (!(await p.$('a.bs-card'))) fail(`${pre}/reading/`, 'no card for the basics page');
  await ctx.close();
  await layout(pre, '/reading/basics/', true);
  await sound(pre, '/reading/basics/');
  for (const h of lessons) {
    const path = '/' + h.replace(/^\.\.\//, '').replace(/index\.html$/, '');
    await layout(pre, path, false);
    await sound(pre, path);
  }
}
console.log(`Q-PLATESND: ${plays} Plays and ${taps} taps sounded on ${pages} page(s); Q-BASICS: layout at 1440, 1024, 768, 390 and 320`);
console.log(bad ? `Q-PLATESND/Q-BASICS: ${bad} finding(s)` : 'Q-PLATESND/Q-BASICS: 0 findings');
await b.close();
process.exit(bad ? 1 : 0);

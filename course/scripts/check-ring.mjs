// Q-RING (course lane, 2026-12-01; design on faad292, director: a launch blocker, WCAG 2.4.7): every plate box that takes
// focus (a scrolling .rp-box, tabindex 0) shows its focus ring when focused from the keyboard, on all four sides, in the
// light and the dark theme, at 390 and 1440. On faad292 the scroll cue's mask clipped the ring away entirely (0 ring
// pixels on every side), and the fading edge would still have hidden an inset ring.
// Measured in pixels: Tab first (keyboard modality), focus the box, screenshot the box with 8 px around it, and on each
// side count the positions along it (corners left out) where a pixel 1-7 px outside the box has the ring's colour
// (outline-color as drawn); every side must show it at 90% of its positions or more. The theme is preset (localStorage
// mt-theme, before load) and asserted on <html data-theme>.
//   node check-ring.mjs BASE PATH...      (PATHs as served, e.g. /listen/reading/basics/)      exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...paths] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
const PAD = 8, NEED = 0.9;
let bad = 0, rings = 0, views = 0;
const fail = (w) => { bad++; console.log(`FAIL ${w}`); };
for (const theme of ['light', 'dark']) for (const width of [390, 1440]) {
  const ctx = await b.newContext({ viewport: { width, height: 900 }, colorScheme: theme });
  await ctx.addInitScript(t => { try { localStorage.setItem('mt-theme', t); } catch (e) { /* none */ } }, theme);
  const p = await ctx.newPage();
  for (const path of paths) {
    await p.goto(base + path, { waitUntil: 'load' });
    await p.evaluate(() => { for (const d of document.querySelectorAll('details')) d.open = true; });   // plates in a Deeper box
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    views++;
    const got = await p.evaluate(() => document.documentElement.dataset.theme || '');
    if (got !== theme) { fail(`${path} @${width} ${theme}: the page is in theme "${got}"`); continue; }
    const n = await p.evaluate(() => document.querySelectorAll('.rp-box[tabindex="0"]').length);
    for (let i = 0; i < n; i++) {
      await p.keyboard.press('Tab');
      const info = await p.evaluate(async (i) => {
        const box = document.querySelectorAll('.rp-box[tabindex="0"]')[i];
        if (!box || !box.getBoundingClientRect().width) return null;
        box.scrollIntoView({ block: 'center', behavior: 'instant' }); box.focus();
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        const r = box.getBoundingClientRect(), c = getComputedStyle(box);
        const g = document.createElement('canvas').getContext('2d'); g.fillStyle = c.outlineColor; g.fillRect(0, 0, 1, 1);
        return { id: box.closest('figure') ? box.closest('figure').id : `box ${i}`, fv: box.matches(':focus-visible'), rgb: [...g.getImageData(0, 0, 1, 1).data].slice(0, 3), x: r.left, y: r.top, w: r.width, h: r.height };
      }, i);
      if (!info) continue;
      const where = `${path} @${width} ${theme}: ${info.id}`;
      if (!info.fv) { fail(`${where}: focused, it does not match :focus-visible`); continue; }
      let tall = 900;
      if (info.h + 2 * PAD + 40 > tall) {     // a plate taller than the view (p-full-score at 390): a taller view for this one
        tall = Math.ceil(info.h + 2 * PAD + 200); await p.setViewportSize({ width, height: tall });
        Object.assign(info, await p.evaluate(async () => {
          const box = document.activeElement; box.scrollIntoView({ block: 'center', behavior: 'instant' });
          await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
          const r = box.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height };
        }));
      }
      const clip = { x: info.x - PAD, y: info.y - PAD, width: info.w + 2 * PAD, height: info.h + 2 * PAD };
      if (clip.x < 0 || clip.y < 0 || clip.x + clip.width > width || clip.y + clip.height > tall) { fail(`${where}: the box and its ring do not fit the view (${Math.round(clip.x)},${Math.round(clip.y)} ${Math.round(clip.width)}x${Math.round(clip.height)})`); if (tall !== 900) await p.setViewportSize({ width, height: 900 }); continue; }
      const png = (await p.screenshot({ clip })).toString('base64');
      const s = await p.evaluate(async ([png, rgb, PAD, w, h]) => {
        const img = new Image(); img.src = 'data:image/png;base64,' + png; await img.decode();
        const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
        const g = cv.getContext('2d'); g.drawImage(img, 0, 0);
        const d = g.getImageData(0, 0, cv.width, cv.height).data, k = img.width / (w + 2 * PAD);
        const is = (x, y) => { x = Math.round(x * k); y = Math.round(y * k); if (x < 0 || y < 0 || x >= cv.width || y >= cv.height) return false; const j = (y * cv.width + x) * 4; return Math.abs(d[j] - rgb[0]) + Math.abs(d[j + 1] - rgb[1]) + Math.abs(d[j + 2] - rgb[2]) < 60; };
        const side = (along, at) => { let hit = 0, all = 0; for (const a of along) { all++; for (let o = 1; o <= 7; o += 0.5) if (at(a, o)) { hit++; break; } } return all ? hit / all : 0; };
        const xs = [], ys = []; for (let x = PAD + 6; x < PAD + w - 6; x++) xs.push(x); for (let y = PAD + 6; y < PAD + h - 6; y++) ys.push(y);
        return { top: side(xs, (x, o) => is(x, PAD - o)), bottom: side(xs, (x, o) => is(x, PAD + h + o)), left: side(ys, (y, o) => is(PAD - o, y)), right: side(ys, (y, o) => is(PAD + w + o, y)) };
      }, [png, info.rgb, PAD, info.w, info.h]);
      rings++;
      const low = Object.entries(s).filter(([, v]) => v < NEED).map(([k, v]) => `${k} ${Math.round(v * 100)}%`);
      if (low.length) fail(`${where}: the focus ring does not show (${low.join(', ')} of the side; 90% needed)`);
      await p.evaluate(() => document.activeElement && document.activeElement.blur());
      if (tall !== 900) await p.setViewportSize({ width, height: 900 });
    }
  }
  await ctx.close();
}
await b.close();
console.log(`Q-RING: ${rings} focused plate box(es) on ${paths.length} page(s) x 390/1440 x light/dark (${views} views), ${bad} finding(s)`);
if (!rings) { console.log('Q-RING: no plate box took focus: nothing was measured'); process.exit(1); }
process.exit(bad ? 1 : 0);

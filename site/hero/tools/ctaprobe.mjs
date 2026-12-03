// The opening's sound invitation as the page's primary call to action (owner via the director, 2026-11-29: "this button
// for turn on the sound and listen should be more highlighted, it gets lost in the page and it's very important"). On the
// first screen, 5 s after load (the attention cue done), #introSound must be:
//   CTA-FILL    a solid fill (alpha >= 0.99) whose drawn pixels reach 3:1 on the ground around the button (WCAG 1.4.11)
//   CTA-TEXT    its text colour 4.5:1 on the drawn fill
//   CTA-TYPE    upright type, weight 500 or more
//   CTA-ICON    an icon (an svg at least 16 x 16 px) inside it
//   CTA-SIZE    at least 48 px tall and 200 px wide
//   CTA-FOLD    wholly on screen, and on top at its centre and four inner corners (nothing covers it)
//   CTA-FOCUS   a keyboard focus ring: an outline at least 2 px wide, 3:1 on the ground
//   CTA-CUE     one attention cue on first load: an animation on the button runs, and it ends (no infinite iteration)
//   CTA-MOTION  under prefers-reduced-motion, no animation on the button at all
//   CTA-CLICK   a click still turns the sound on (#sound aria-pressed true)
//   CTA-SYNC    then it reads as on ('·' in its text), and keeps in step with M and the dial both ways; a second press stops
//   CHROME=<chrome> node tools/ctaprobe.mjs <url> <W>x<H>[m] ...   (m: a phone, touch, dpr 2; SHOOT_GPU=1: GPU tier; THEME=dark|light)
import { chromium } from 'playwright-core';
const [url, ...sizes] = process.argv.slice(2);
const GPU = process.env.SHOOT_GPU === '1';
const b = await chromium.launch({ executablePath: process.env.CHROME, args: [...(GPU ? ['--use-angle=gl-egl', '--enable-gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
const lum = ([r, g, bl]) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(bl);
const ratio = (p, q) => { const a = lum(p), c = lum(q); return (Math.max(a, c) + 0.05) / (Math.min(a, c) + 0.05); };
const median = (px) => px.slice().sort((p, q) => lum(p) - lum(q))[px.length >> 1];
const rgb = (s) => (s.match(/[\d.]+/g) || []).map(Number);
let fails = 0;
for (const spec of sizes) {
  const phone = spec.endsWith('m'), [W, H] = spec.replace('m', '').split('x').map(Number);
  for (const motion of ['no-preference', 'reduce']) {
    const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: phone ? 2 : 1, isMobile: phone, hasTouch: phone, reducedMotion: motion });
    // THEME=dark|light: that theme stored before the first load (the theme switch, 2026-11-30: the invitation stays as prominent in both)
    if (process.env.THEME) await ctx.addInitScript((t) => { try { localStorage.setItem('mt-theme', t); } catch (e) { } }, process.env.THEME);
    const p = await ctx.newPage(); const here = [];
    await p.goto(url, { waitUntil: 'load' });
    // the cue: sample the button's animations through the first 4.5 s
    const seen = { any: false, infinite: false };
    for (let t = 0; t < 30; t++) {
      const a = await p.evaluate(() => { const e = document.getElementById('introSound'); if (!e) return []; return document.getAnimations().filter((x) => x.effect && x.effect.target === e).map((x) => ({ it: x.effect.getComputedTiming().iterations, st: x.playState })); });
      if (a.length) seen.any = true; if (a.some((x) => x.it === Infinity)) seen.infinite = true;
      await wait(150);
    }
    await wait(500);
    const m = await p.evaluate(() => {
      const e = document.getElementById('introSound'); if (!e) return null;
      const r = e.getBoundingClientRect(), cs = getComputedStyle(e), ic = e.querySelector('svg')?.getBoundingClientRect();
      const pts = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 6, r.top + r.height / 2], [r.right - 6, r.top + r.height / 2], [r.left + r.width / 2, r.top + 4], [r.left + r.width / 2, r.bottom - 4]];
      const top = pts.map(([x, y]) => { const h = document.elementFromPoint(x, y); return !!h && (h === e || e.contains(h)); });
      return { b: [r.left, r.top, r.right, r.bottom], bg: cs.backgroundColor, color: cs.color, weight: +cs.fontWeight, style: cs.fontStyle, icon: ic ? [ic.width, ic.height] : null, top, vw: innerWidth, vh: innerHeight, text: e.textContent.trim().slice(0, 40) };
    });
    if (!m) { here.push('CTA-FOLD no #introSound'); }
    else {
      const [x0, y0, x1, y1] = m.b, w = x1 - x0, h = y1 - y0;
      if (x0 < 0 || y0 < 0 || x1 > m.vw || y1 > m.vh || m.top.includes(false)) here.push(`CTA-FOLD box [${m.b.map(Math.round)}] in ${m.vw}x${m.vh}, on top ${m.top.map((t) => (t ? 1 : 0)).join('')}`);
      if (h < 48 || w < 200) here.push(`CTA-SIZE ${Math.round(w)} x ${Math.round(h)} px`);
      if (m.style !== 'normal' || m.weight < 500) here.push(`CTA-TYPE ${m.style} ${m.weight}`);
      if (!m.icon || m.icon[0] < 16 || m.icon[1] < 16) here.push(`CTA-ICON ${m.icon ? m.icon.map(Math.round).join(' x ') : 'none'}`);
      const bg = rgb(m.bg), alpha = bg.length > 3 ? bg[3] : 1;
      // the drawn fill: the median pixel of the button (the text covers well under half of it); the ground: the median of
      // a ring 6-14 px outside its box, cut to the screen
      const png = await p.screenshot({ scale: 'css' });
      const pix = await p.evaluate(async ([src, rects]) => {
        const im = new Image(); im.src = 'data:image/png;base64,' + src; await im.decode();
        const c = new OffscreenCanvas(im.width, im.height), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0);
        return rects.map(([a, bb, cc, dd]) => { a = Math.max(0, Math.round(a)); bb = Math.max(0, Math.round(bb)); cc = Math.min(im.width, Math.round(cc)); dd = Math.min(im.height, Math.round(dd)); if (cc - a < 1 || dd - bb < 1) return [];
          const d = g.getImageData(a, bb, cc - a, dd - bb).data, o = []; for (let i = 0; i < d.length; i += 4) o.push([d[i], d[i + 1], d[i + 2]]); return o; });
      }, [png.toString('base64'), [[x0 + 4, y0 + 4, x1 - 4, y1 - 4], [x0 - 14, y0 - 14, x1 + 14, y0 - 6], [x0 - 14, y1 + 6, x1 + 14, y1 + 14], [x0 - 14, y0, x0 - 6, y1], [x1 + 6, y0, x1 + 14, y1]]]);
      const fill = pix[0].length ? median(pix[0]) : null, ringPx = pix.slice(1).flat(), ground = ringPx.length ? median(ringPx) : null;
      const fr = fill && ground ? ratio(fill, ground) : 0;
      if (alpha < 0.99 || fr < 3) here.push(`CTA-FILL background ${m.bg}, drawn fill ${fill} on ground ${ground}: ${fr.toFixed(2)}:1`);
      const tr = fill ? ratio(rgb(m.color).slice(0, 3), fill) : 0;
      if (tr < 4.5) here.push(`CTA-TEXT ${m.color} on drawn fill ${fill}: ${tr.toFixed(2)}:1`);
      // focus by keyboard: Tab until the button has focus
      let focused = false; for (let t = 0; t < 30 && !focused; t++) { await p.keyboard.press('Tab'); focused = await p.evaluate(() => document.activeElement?.id === 'introSound'); }
      if (!focused) here.push('CTA-FOCUS Tab never reached it');
      else {
        const f = await p.evaluate(() => { const cs = getComputedStyle(document.getElementById('introSound')); return { st: cs.outlineStyle, w: parseFloat(cs.outlineWidth), c: cs.outlineColor, fv: document.getElementById('introSound').matches(':focus-visible') }; });
        const orr = ground ? ratio(rgb(f.c).slice(0, 3), ground) : 0;
        if (!f.fv || f.st === 'none' || f.w < 2 || orr < 3) here.push(`CTA-FOCUS outline ${f.st} ${f.w}px ${f.c} (${orr.toFixed(2)}:1 on the ground), focus-visible ${f.fv}`);
      }
      if (motion === 'reduce') { if (seen.any) here.push('CTA-MOTION an animation ran on the button under reduced motion'); }
      else { if (!seen.any) here.push('CTA-CUE no attention cue ran'); if (seen.infinite) here.push('CTA-CUE the cue loops (infinite iterations)'); }
      if (motion === 'no-preference') {
        await p.evaluate(() => document.activeElement?.blur());
        const [cx, cy] = [(x0 + x1) / 2, (y0 + y1) / 2]; if (phone) await p.touchscreen.tap(cx, cy); else await p.mouse.click(cx, cy);
        let on = false; for (let t = 0; t < 20 && !on; t++) { await wait(150); on = await p.evaluate(() => document.getElementById('sound')?.getAttribute('aria-pressed') === 'true'); }
        if (!on) here.push('CTA-CLICK the sound did not turn on');
        else {
          // in step with the bar's dial (#sound) and M, both ways (design's ruling: the on state reads 'Sound on · ...')
          const st = () => p.evaluate(() => { const e = document.getElementById('introSound'); return { on: e.classList.contains('on'), t: e.textContent.trim(), dial: document.getElementById('sound').getAttribute('aria-pressed'), muted: !!(window.MTSound && MTSound.muted) }; });
          const until = async (f) => { let s1; for (let t = 0; t < 20; t++) { s1 = await st(); if (f(s1)) return [true, s1]; await wait(150); } return [false, s1]; };
          const steps = [['the press', null, (q) => q.on && /·/.test(q.t) && !q.muted],
            ['M', () => p.keyboard.press('m'), (q) => !q.on && q.muted && !/·/.test(q.t)],
            ['M again', () => p.keyboard.press('m'), (q) => q.on && !q.muted],
            ['the dial', () => p.evaluate(() => document.getElementById('sound').click()), (q) => !q.on && q.dial === 'false'],
            ['the pill', () => p.evaluate(() => document.getElementById('introSound').click()), (q) => q.on && q.dial === 'true'],
            ['the pill again', () => p.evaluate(() => document.getElementById('introSound').click()), (q) => !q.on && q.dial === 'false']];
          for (const [name, act, ok] of steps) { if (act) await act(); const [good, q] = await until(ok); if (!good) { here.push(`CTA-SYNC after ${name}: ${JSON.stringify(q)}`); break; } }
        }
      }
      console.log(`${spec} ${motion}: '${m.text}' ${Math.round(w)} x ${Math.round(h)} px, fill ${fr.toFixed(2)}:1, text ${tr.toFixed(2)}:1, ${m.style} ${m.weight}${here.length ? '\n  ' + here.join('\n  ') : ' ok'}`);
    }
    fails += here.length;
    await ctx.close();
  }
}
await b.close();
console.log(`ctaprobe: ${fails} fail(s)`);

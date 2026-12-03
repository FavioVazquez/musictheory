// The other side of the card's 300 ms hold (tools/tapprobe.mjs): its note links must come back. From 'after 1909', the card
// left alone for 3 s with the sound off and then on must read settled (no .unsettled, links without tabindex -1) by the
// last 6 of 20 reads over 4 s and never fall back; fails SETTLE-NEVER where the links stay untappable or flicker (a card
// that moves a pixel every frame).
//   CHROME=<chrome> node tools/settleprobe.mjs <url> <W>x<H>[m] ...   (SHOOT_GPU=1: GPU tier)
import { chromium } from 'playwright-core';
const [url, ...sizes] = process.argv.slice(2);
const GPU = process.env.SHOOT_GPU === '1';
const b = await chromium.launch({ executablePath: process.env.CHROME, args: [...(GPU ? ['--use-angle=gl-egl', '--enable-gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']), '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let fails = 0;
for (const spec of sizes) {
  const phone = spec.endsWith('m'), [W, H] = spec.replace('m', '').split('x').map(Number);
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: phone ? 2 : 1, isMobile: phone, hasTouch: phone });
  const p = await ctx.newPage(); await p.goto(url + '?debug', { waitUntil: 'load' }); await wait(4500);
  await p.evaluate(() => document.querySelector('#ribbon li.after button')?.click()); await wait(3000);
  const read = () => p.evaluate(() => { const d = document.querySelector('.samples'); const links = [...d.querySelectorAll('.sp-note a[href]')].filter((a) => a.getClientRects().length);
    return { on: d.classList.contains('on'), still: !d.classList.contains('unsettled'), tabbable: links.every((a) => a.tabIndex !== -1), pe: links.map((a) => getComputedStyle(a).pointerEvents).join(','), n: links.length }; });
  for (const phase of ['sound off', 'sound on']) {
    if (phase === 'sound on') { await p.evaluate(() => document.getElementById('sound')?.click()); await wait(3000); }
    // settled from some read on and stays so: a card still gliding in (slow frames) is late, not stuck
    let ok = 0, last = null, seq = '', sx = []; for (let i = 0; i < 20; i++) { last = await read(); const y = last.on && last.still && last.tabbable && !/none/.test(last.pe); ok += y; seq += y ? '1' : '0';
      sx.push(await p.evaluate(() => document.querySelector('.samples').style.transform.replace(/translate3d\(|px|,0\)/g, ''))); await wait(200); }
    const bad = !/1{6}$/.test(seq) || /10/.test(seq); if (bad) fails++;
    console.log(`${spec} ${phase}: ${seq} (${ok} of 20)${bad ? ' SETTLE-NEVER' : ''} card at ${[...new Set(sx)].slice(0, 6).join(' ; ')}`);
  }
  await ctx.close();
}
await b.close();
console.log(`settleprobe: ${fails} fail(s)`);

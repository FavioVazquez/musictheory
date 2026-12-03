// ex-phone-dbg.mjs: which elements are wider than a 390 px phone on the Experiment landing (layout overflow check).
import { chromium } from 'playwright-core';
const [exe, base] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe });
const p = await (await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true })).newPage();
await p.goto(base + '' + (process.argv[4] || 'experiment/index.html'), { waitUntil: 'load' }); await p.waitForTimeout(2500);
const r = await p.evaluate(() => ({ vw: innerWidth, wide: [...document.querySelectorAll('body *')].filter(e => e.getBoundingClientRect().right > 392).slice(0, 8).map(e => `${e.tagName}.${(e.className && e.className.baseVal != null ? e.className.baseVal : e.className) || ''} ${Math.round(e.getBoundingClientRect().right)}`) }));
console.log(JSON.stringify(r));
await b.close();

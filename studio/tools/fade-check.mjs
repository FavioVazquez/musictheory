// fade-check.mjs: the ListeningGuide's fades in a modules demo: the gain (or volume) 50, 300, 700 and 1200 ms after
// Play (it should rise from about 0 to the bus level, 0.7 on a first visit, over 0.5 s), then 60 ms after Pause (falling, still playing) and after 400 ms
// (paused). usage: node fade-check.mjs <chrome> <demo base url>
import { chromium } from 'playwright-core';
const [exe, base] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(1000);
const level = () => p.evaluate(() => { const a = document.querySelector('.sm-lg audio'); return a._mtGain ? +a._mtGain.gain.value.toFixed(3) : +a.volume.toFixed(3); });
const g = (await p.$$('.sm-lg'))[0];
await (await g.$('.sm-lg-ring')).click();
const ramp = []; let last = 0;
for (const t of [50, 300, 700, 1200]) { await p.waitForTimeout(t - last); last = t; ramp.push(await level()); }
const via = await p.evaluate(() => document.querySelector('.sm-lg audio')._mtGain ? 'web audio gain' : 'element volume');
await (await g.$('.sm-lg-ring')).click(); await p.waitForTimeout(60);
const mid = { level: await level(), paused: await p.evaluate(() => document.querySelector('.sm-lg audio').paused) };
await p.waitForTimeout(400);
const paused = await p.evaluate(() => document.querySelector('.sm-lg audio').paused);
console.log(JSON.stringify({ via, ramp_ms_50_300_700_1200: ramp, pause_after_60ms: mid, paused_after_460ms: paused, errors: errs }));
await b.close();

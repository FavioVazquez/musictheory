// The three usability tasks through the real doors of the assembled site (design lane).
//   CHROME_PATH=<chromium> node design/scripts/tasks.mjs <home-url> <outdir> [--mobile]
// Scripted visitor: starts at the home page and uses only visible controls (the door links, the page's own inputs and
// buttons). Per step it records the clicks or taps, the scroll distance, wall time under the profile, and whether audio
// actually started (Web Audio sources started or a media element playing). It writes a screenshot per step and one
// JSON report. Hardware GL by default (as the gate captures); TASKS_GPU=0 runs software GL. --mobile is the mid-phone profile of perf.mjs: 390 x 844 at 3x, touch, CPU 4x slower, 1.6 Mbps, 150 ms RTT.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';

const [home, out, ...flags] = process.argv.slice(2);
const mobile = flags.includes('--mobile');
const tag = (mobile ? 'mobile' : 'desktop') + (process.env.TASKS_GPU === '0' ? '-swgl' : '');
fs.mkdirSync(out, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH, headless: true, args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required', '--ignore-gpu-blocklist', ...(process.env.TASKS_GPU === '0' ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : ['--use-angle=gl-egl', '--enable-gpu'])] });

async function newPage() {
  const page = await browser.newPage();
  await page.setViewport(mobile ? { width: 390, height: 844, deviceScaleFactor: 3, isMobile: true, hasTouch: true } : { width: 1440, height: 900 });
  if (mobile) {
    const cdp = await page.createCDPSession();
    await cdp.send('Network.enable');
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6 * 1024 * 1024 / 8, uploadThroughput: 750 * 1024 / 8 });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  }
  await page.evaluateOnNewDocument(() => {
    window.__audio = { started: 0, media: 0 };
    // AudioBufferSourceNode has its own start(); the others inherit AudioScheduledSourceNode's
    for (const C of [window.AudioBufferSourceNode, window.AudioScheduledSourceNode]) { if (!C) continue; const P = C.prototype, st = P.start; P.start = function (...a) { window.__audio.started++; return st.apply(this, a); }; }
    const p0 = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function (...a) { const r = p0.apply(this, a); window.__audio.media++; r.then(() => { window.__audio.playing = (window.__audio.playing || 0) + 1; }, (e) => { window.__audio.rejected = (e && e.name) || 'rejected'; }); return r; };
  });
  return page;
}

const T0 = () => performance.now();
const ms = (t) => Math.round(performance.now() - t);
const sleep = (n) => new Promise((r) => setTimeout(r, n));

function task(name) {
  const r = { task: name, profile: tag, steps: [], clicks: 0, scroll_px: 0, ok: false, friction: [] };
  r.step = async (page, what, fn) => {
    const t = T0(); let note;
    try { note = await fn(); } catch (e) { note = 'ERROR ' + e.message.split('\n')[0]; r.friction.push(`${what}: ${note}`); }
    const s = { what, ms: ms(t), url: page.url().replace(/^https?:\/\/[^/]+/, ''), note };
    const i = r.steps.length + 1; await page.screenshot({ path: `${out}/${tag}-${name}-${String(i).padStart(2, '0')}.png` }).catch(() => {});
    r.steps.push(s); return note;
  };
  return r;
}

// Visible element by text (links and buttons), scrolled into view, then clicked or tapped.
async function press(page, r, selector, text) {
  const h = await page.evaluateHandle((sel, txt) => {
    const vis = (e) => { const b = e.getBoundingClientRect(), s = getComputedStyle(e); return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && +s.opacity > 0; };
    return [...document.querySelectorAll(sel)].find((e) => vis(e) && (!txt || (e.getAttribute('aria-label') || e.textContent || '').trim().toLowerCase().includes(txt.toLowerCase()))) || null;
  }, selector, text || '');
  const el = h.asElement(); if (!el) throw new Error(`no visible ${selector} "${text || ''}"`);
  const y0 = await page.evaluate(() => scrollY);
  await el.evaluate((e) => e.scrollIntoView({ block: 'center' })); await sleep(300);
  r.scroll_px += Math.abs((await page.evaluate(() => scrollY)) - y0);
  try { if (mobile) await el.tap(); else await el.click(); }
  catch (e) {
    const what = await el.evaluate((x) => { const b = x.getBoundingClientRect(); const top = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2); return top === x || x.contains(top) ? 'nothing' : (top ? top.tagName.toLowerCase() + '.' + top.className : 'off-screen'); });
    r.friction.push(`"${text || selector}" could not be ${mobile ? 'tapped' : 'clicked'} (covered by ${what}); focused instead`);
    await el.focus();
  }
  r.clicks++; return el;
}
async function scrollTo(page, r, selector, text) {
  const y = await page.evaluate((sel, txt) => { const e = [...document.querySelectorAll(sel)].find((e) => e.textContent.includes(txt)); if (!e) return null; const y0 = scrollY; e.scrollIntoView({ block: 'start' }); return [y0, scrollY, Math.round(e.getBoundingClientRect().top + scrollY)]; }, selector, text);
  if (!y) throw new Error(`no ${selector} "${text}"`);
  r.scroll_px += Math.abs(y[1] - y[0]); await sleep(400); return `"${text}" at y=${y[2]} px`;
}
const audio = (page) => page.evaluate(() => window.__audio);
async function home0(page, r) {
  return r.step(page, 'open home', async () => { await page.goto(home, { waitUntil: 'load', timeout: 120000 }); await sleep(mobile ? 4000 : 2500); return 'loaded'; });
}
async function door(page, r, name) {
  return r.step(page, `door: ${name}`, async () => {
    let how = 'top nav';
    try { await press(page, r, '.doors-nav a, header nav a', name); }
    catch {
      how = 'menu';
      try { await press(page, r, 'button[aria-controls], .menu-toggle, button[aria-label*=enu]', ''); await sleep(500); await press(page, r, 'a', name); }
      catch { how = 'end-of-page doors'; await press(page, r, '.door, a.door', name); }
    }
    const stub = { Listen: /\/listen\/$/, Explore: null, Experiment: /\/experiment\/$/ }[name];
    await page.waitForFunction((re) => !new RegExp(re).test(location.pathname) && document.readyState !== 'loading' && [...document.querySelectorAll('h1')].some((h) => h.getBoundingClientRect().height > 0 && h.textContent.trim()), { timeout: 120000, polling: 100 }, (stub || /^$/).source);
    if (how !== 'top nav') r.friction.push(`${name} door reached via ${how}`);
    return `${how} -> ${page.url().replace(/^https?:\/\/[^/]+/, '')}`;
  });
}

const reports = [];

{ // 1. Why ragtime mattered (Listen)
  const page = await newPage(); const r = task('t1-ragtime'); const t = T0();
  await home0(page, r); await door(page, r, 'Listen');
  await r.step(page, 'read the opening', async () => {
    const v = await page.evaluate(() => { const p = [...document.querySelectorAll('p')].find((e) => e.textContent.includes('Between those two dates')); if (!p) return null; const b = p.getBoundingClientRect(); return { top: Math.round(b.top + scrollY), bottom: Math.round(b.bottom + scrollY), vh: innerHeight }; });
    if (!v) throw new Error('intro paragraph not found');
    if (v.bottom > v.vh) { r.scroll_px += v.bottom - v.vh + 40; r.friction.push(`the answer's first paragraph ends at y=${v.bottom}, below the first screen (${v.vh})`); }
    return `intro paragraph y=${v.top}-${v.bottom} (screen ${v.vh})`;
  });
  await r.step(page, 'scene 1, Ragged time', () => scrollTo(page, r, 'h3', 'Ragged time'));
  await r.step(page, 'hear a rag (Maple Leaf Rag, guided recording)', async () => {
    await press(page, r, 'button', 'Maple Leaf Rag'); await sleep(800);
    try { await press(page, r, 'button', 'Play'); } catch { r.friction.push('no separate Play button after choosing the record'); }
    await sleep(mobile ? 6000 : 3000); const a = await audio(page); if (!(a.started || a.playing)) r.friction.push('no audio started'); return `audio ${JSON.stringify(a)}`;
  });
  r.ok = !r.steps.some((s) => String(s.note).startsWith('ERROR')) && ((await audio(page)).started + ((await audio(page)).playing || 0)) > 0;
  r.total_ms = ms(t); reports.push(r); await page.close();
}

{ // 2. Find and hear an 1880s piece (Explore)
  const page = await newPage(); const r = task('t2-1880s'); const t = T0();
  await home0(page, r); await door(page, r, 'Explore');
  await r.step(page, 'set years 1880 to 1889', async () => {
    const f = await press(page, r, 'input', 'From year'); await f.evaluate((e) => { e.select && e.select(); });
    await page.keyboard.down('Control'); await page.keyboard.press('KeyA'); await page.keyboard.up('Control'); await page.keyboard.type('1880');
    const to = await press(page, r, 'input', 'To year'); await page.keyboard.down('Control'); await page.keyboard.press('KeyA'); await page.keyboard.up('Control'); await page.keyboard.type('1889'); await page.keyboard.press('Enter');
    await sleep(1500);
    const st = await page.evaluate(() => (document.body.innerText.match(/[\d,]+ of [\d,]+ pieces in the filter/) || ['no filter count shown'])[0]); if (!/^1,1\d\d of/.test(st)) r.friction.push(`filter count after typing: ${st}`); return st;
  });
  await r.step(page, 'open the list view', async () => { await press(page, r, 'summary', 'List view'); await sleep(1000);
    return await page.evaluate(() => { const d = [...document.querySelectorAll('details')].find((e) => e.open); if (!d) return 'no open list'; const rows = d.querySelectorAll('li, tr, button'); return `${rows.length} rows; first: ${(rows[0]?.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 90)}`; }); });
  await r.step(page, 'open an 1880s row and press Play (next row if silent)', async () => {
    const tries = [];
    for (let i = 1; i <= 40; i++) {
      const row = await page.evaluateHandle((k) => { const d = [...document.querySelectorAll('details')].find((e) => e.open); return d ? d.querySelectorAll('tr[tabindex]')[k - 1] : null; }, i);
      const el = row.asElement(); if (!el) break;
      const label = (await el.evaluate((e) => e.innerText.replace(/\s+/g, ' '))).slice(0, 60);
      const y0 = await page.evaluate(() => scrollY); await el.evaluate((e) => e.scrollIntoView({ block: 'center' })); await sleep(200);
      if (mobile) await el.tap(); else await el.click(); r.clicks++; await sleep(1200);
      r.scroll_px += Math.abs((await page.evaluate(() => scrollY)) - y0);
      const before = await audio(page);
      const lic = await page.evaluate(() => (document.querySelector('.dr-head')?.innerText.match(/licence: \w+/) || ['?'])[0]);
      if (!/open/.test(lic)) { tries.push(`${lic}`); continue; }
      try { await press(page, r, '.dr-head button, button', 'Play'); } catch { tries.push(`${label} (${lic}): no Play`); continue; }
      await sleep(mobile ? 6000 : 3000); const a = await audio(page);
      const ok = a.started + (a.playing || 0) > before.started + (before.playing || 0); tries.push(`${label} (${lic}): ${ok ? 'sound' : 'silent'}`);
      if (ok) break;
      if (i > 1 && !ok) {} 
    }
    const closed = tries.filter((t) => /restricted|unclear/.test(t)).length;
    if (closed) r.friction.push(`${closed} rows opened to a restricted piece with no Play before a playable one; the list does not say which rows can play`);
    return `${tries.length} rows opened; last: ${tries[tries.length - 1]}`;
  });
  const a = await audio(page); r.ok = !r.steps.some((s) => String(s.note).startsWith('ERROR')) && (a.started + (a.playing || 0)) > 0;
  if (!(a.started + (a.playing || 0))) r.friction.push('no audio started');
  r.total_ms = ms(t); reports.push(r); await page.close();
}

{ // 3. What the model made and how it compares (Experiment door, then the home page's after-1909 world)
  const page = await newPage(); const r = task('t3-model'); const t = T0();
  await home0(page, r); await door(page, r, 'Experiment');
  await r.step(page, "look for the model's pieces on the Experiment page", async () => {
    const s = await scrollTo(page, r, 'h2', 'The model knows');
    const kept = await page.evaluate(() => document.body.innerText.includes('not on this public site'));
    if (kept) r.friction.push("Experiment says the model's own pieces are not on the public site");
    return `${s}; model output on page: ${kept ? 'no (kept off the public site)' : 'yes'}`;
  });
  await r.step(page, 'back to the home page and scroll the line to "What the model wrote"', async () => {
    await page.goto(home, { waitUntil: 'load', timeout: 120000 }); await sleep(mobile ? 4000 : 2500); r.clicks++;
    let n = 0; const vis = () => page.evaluate(() => [...document.querySelectorAll('h1,h2,h3,p')].some((e) => /What the model wrote/.test(e.textContent) && (() => { const b = e.getBoundingClientRect(); return b.top < innerHeight && b.bottom > 0 && +getComputedStyle(e).opacity > 0.5; })()));
    while (n < 120 && !(await vis())) {
      if (mobile) { await page.touchscreen.touchStart(195, 700); await page.touchscreen.touchMove(195, 150); await page.touchscreen.touchEnd(); }
      else { await page.mouse.move(720, 450); await page.mouse.wheel({ deltaY: 520 }); }
      n++; r.scroll_px += mobile ? 550 : 520; await sleep(mobile ? 450 : 250);
    }
    if (!(await vis())) throw new Error(`"What the model wrote" not on screen after ${n} ${mobile ? 'swipes' : 'two-notch wheel turns'}`);
    r.friction.push(`the model's piece is ${n} ${mobile ? 'swipes' : 'two-notch wheel turns'} down the home page; the Experiment door does not lead to it`);
    return `on screen after ${n} ${mobile ? 'swipes' : 'two-notch wheel turns'}`;
  });
  await r.step(page, 'hear it', async () => {
    try { await press(page, r, 'button', 'sound'); } catch { await press(page, r, '.sound, [data-sound], button', ''); }
    await sleep(1500); let a = await audio(page);
    if (!(a.started || a.playing)) { if (mobile) { await page.touchscreen.touchStart(195, 600); await page.touchscreen.touchMove(195, 300); await page.touchscreen.touchEnd(); } else { await page.mouse.move(720, 450); await page.mouse.wheel({ deltaY: 260 }); await sleep(300); await page.mouse.wheel({ deltaY: 260 }); } r.scroll_px += 520; await sleep(mobile ? 6000 : 3000); a = await audio(page); }
    if (!(a.started || a.playing)) r.friction.push('no audio after the sound control and two scroll steps'); return `audio ${JSON.stringify(a)}`;
  });
  await r.step(page, 'compare: pull back to the map', async () => {
    let n = 0; const vis = () => page.evaluate(() => /no place on the map/.test(document.body.innerText) && [...document.querySelectorAll('p')].some((e) => /no place on the map/.test(e.textContent) && e.getBoundingClientRect().top < innerHeight && +getComputedStyle(e).opacity > 0.5));
    while (n < 60 && !(await vis())) { if (mobile) { await page.touchscreen.touchStart(195, 700); await page.touchscreen.touchMove(195, 150); await page.touchscreen.touchEnd(); } else { await page.mouse.move(720, 450); await page.mouse.wheel({ deltaY: 520 }); } n++; r.scroll_px += 520; await sleep(mobile ? 450 : 250); }
    if (!(await vis())) throw new Error(`map caption not on screen after ${n} more steps`);
    const txt = await page.evaluate(() => (document.body.innerText.match(/[^\n]*model[^\n]*map[^\n]*/i) || [''])[0].slice(0, 160));
    return `${n} more steps; map caption: "${txt}"`;
  });
  const a = await audio(page); r.ok = !r.steps.some((s) => String(s.note).startsWith('ERROR'));
  r.total_ms = ms(t); reports.push(r); await page.close();
}

await browser.close();
fs.writeFileSync(`${out}/${tag}.json`, JSON.stringify(reports, null, 1));
for (const r of reports) console.log(JSON.stringify({ task: r.task, profile: r.profile, ok: r.ok, total_ms: r.total_ms, clicks: r.clicks, scroll_px: r.scroll_px, friction: r.friction, steps: r.steps.map((s) => `${s.what} [${s.ms} ms] ${s.note}`) }));

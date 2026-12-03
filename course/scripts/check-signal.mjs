// Q-SIGNAL (owner on pub-db26f4b, director 2026-11-30): the chapter's sound is real signal at the speakers, not a moving
// clock. In a browser with the shipped modules, an analyser tapped on every connection to an AudioContext's destination
// measures what is heard. On every chapter, EN and ES, in the owner's order:
// - the hero's Play: signal within 5 s (above 0.001 RMS: Down-hearted opens on 3 s of silence, Vltava and the Mountain
//   King at about 0.002; the broken build read exactly 0); its Stop: the record pauses and the signal is gone within 0.6 s;
// - then each guide tab's ring, the same (pub-db26f4b: the guide's own one-at-a-time claim on every frame faded its
//   audio to 0 and re-armed its pause, so it played on silently, Stop did nothing, and every other player was muted);
// - then a hear button and the band (the instrument explorer) still sound: signal within 5 s of the press.
// - first of all, Q-HEADSTRIP: the cover strip runs with the hero's record and draws no notes that are not sounding
//   (see headStrip below).
//   node check-signal.mjs BASE PREFIX...     exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...prefixes] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
const ON = 0.001, OFF = 0.0005, WAIT = 5000;
let bad = 0, n = 0, G = 0, GW = 0;   // G: guides pressed, GW: guides the pages have
const fail = (u, w) => { bad++; console.log(`FAIL ${u} Q-SIGNAL: ${w}`); };
const tap = () => {
  const taps = window.__taps = [], orig = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dst, ...r) {
    const out = orig.call(this, dst, ...r);
    if (dst instanceof AudioDestinationNode) { const c = dst.context; if (!c.__an) { c.__an = c.createAnalyser(); c.__an.fftSize = 2048; taps.push(c.__an); } orig.call(this, c.__an); }
    return out;
  };
  window.__rms = () => { let best = 0; const buf = new Float32Array(2048); for (const a of taps) { a.getFloatTimeDomainData(buf); let s = 0; for (const x of buf) s += x * x; best = Math.max(best, Math.sqrt(s / buf.length)); } return best; };
  window.__playing = () => [...document.querySelectorAll('audio')].filter(a => !a.paused).length;
};
// polls until the signal is (or is not) there; returns the ms it took, or null
const until = async (p, want, ms) => {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { const r = await p.evaluate(() => window.__rms()); if (want ? r > ON : r < OFF) return Date.now() - t0; await p.waitForTimeout(50); }
  return null;
};
const pressAndStop = async (p, u, sel, what) => {
  const el = await p.$(sel); if (!el) return false;
  await el.scrollIntoViewIfNeeded(); await el.click();
  if (await until(p, true, WAIT) == null) fail(u, `${what}: no signal within 5 s of Play`);
  await p.waitForTimeout(800);
  const el2 = await p.$(sel); await el2.click();
  if (await until(p, false, 600) == null) fail(u, `${what}: still sounding 0.6 s after Stop`);
  await p.waitForTimeout(300);
  if (await p.evaluate(() => window.__playing())) fail(u, `${what}: a record plays on after Stop (silent clock)`);
  return true;
};
// Q-HEADSTRIP (owner on the preview, ES new-music-1600: "when I hit play, the score doesn't move"; director 2026-11-30, C):
// while the hero's record plays, the cover strip's light runs with it, and the strip never draws notes that are not
// sounding. The strip used to carry the first scored track's notes and follow only that track, so where the hero's track
// 1 has no score (6 chapters) it showed another piece standing still. Per chapter: Play; the light advances between
// 0.5 s and 3 s; the strip draws no notes unless the hero's own guide has a score; Stop freezes the light; a second Play
// resumes it from there.
const strip = p => p.evaluate(() => {
  const l = document.querySelector('.cv-roll .rlight'), tr = l && l.getAttribute('transform');
  const ring = document.querySelector('.cv-play'), g = ((window.CH || {}).guides || [])[ring ? +ring.dataset.track : -1];
  return { x: tr ? +tr.match(/translate\(([-\d.]+)/)[1] : null,
    notes: document.querySelectorAll('.cv-roll .roll-svg g[clip-path] > *').length,
    label: (document.querySelector('.cv-roll .roll-t') || {}).textContent, total: (document.querySelector('.cv-roll .roll-dur') || {}).textContent,
    t: (g && g.audio && [...document.querySelectorAll('audio')].find(a => !a.paused) || {}).currentTime,
    scored: !!(g && g.score && g.score.notes && g.score.notes.length) };
});
const headStrip = async (p, u) => {
  const ring = await p.$('.cv-play'); await ring.scrollIntoViewIfNeeded();
  const s0 = await strip(p);
  if (s0.notes && !s0.scored) fail(u, `Q-HEADSTRIP: the strip draws ${s0.notes} note(s) of another piece: the hero's record has no score`);
  await ring.click(); await p.waitForTimeout(500);
  const a = await strip(p); await p.waitForTimeout(2500); const b2 = await strip(p);
  if (a.x == null || b2.x == null) fail(u, 'Q-HEADSTRIP: the strip has no light while the hero plays');
  else if (b2.x - a.x <= 2) fail(u, `Q-HEADSTRIP: the strip's light stands still while the hero plays (x ${a.x} at 0.5 s, ${b2.x} at 3 s)`);
  await (await p.$('.cv-play')).click(); await p.waitForTimeout(300);
  const c = await strip(p); await p.waitForTimeout(700); const d = await strip(p);
  if (c.x != null && Math.abs(d.x - c.x) > 0.5) fail(u, `Q-HEADSTRIP: the light runs on after Stop (x ${c.x} then ${d.x})`);
  if (b2.x != null && c.x != null && b2.x - a.x > 2 && c.x < b2.x - 2) fail(u, `Q-HEADSTRIP: Stop moved the light back (x ${b2.x} to ${c.x}): it must freeze where it is`);
  await (await p.$('.cv-play')).click(); await p.waitForTimeout(1500);
  const e = await strip(p);
  if (d.x != null && e.x != null && b2.x - a.x > 2 && e.x - d.x <= 2) fail(u, `Q-HEADSTRIP: a second Play does not resume the light (x ${d.x} then ${e.x})`);
  if (e.notes && !e.scored) fail(u, `Q-HEADSTRIP: the strip draws ${e.notes} note(s) of another piece while the hero plays`);
  // a record's strip says what its light measures (design 0332c6e): the elapsed m:ss at the light, the length at the end
  if (!e.scored) {
    const sec = l => { const m = /^(\d+):(\d\d)$/.exec(l || ''); return m ? +m[1] * 60 + +m[2] : null; };
    if (sec(e.label) == null) fail(u, `Q-HEADSTRIP: a record's strip shows no elapsed time at its light (${JSON.stringify(e.label)})`);
    else if (e.t != null && Math.abs(sec(e.label) - Math.floor(e.t)) > 1) fail(u, `Q-HEADSTRIP: the elapsed time reads ${e.label} at ${e.t.toFixed(1)} s`);
    if (sec(e.total) == null) fail(u, `Q-HEADSTRIP: a record's strip shows no length (${JSON.stringify(e.total)})`);
  }
  await (await p.$('.cv-play')).click(); await until(p, false, 600); await p.waitForTimeout(300);
  HS++;
};
let HS = 0;
for (const pre of prefixes) {
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.addInitScript(tap);
  const p = await ctx.newPage();
  await p.goto(`${base}${pre}/`, { waitUntil: 'load' });
  let chapters = [];
  try { chapters = (await (await fetch(`${base}${pre}/build-manifest.json`)).json()).chapters || []; } catch (e) { /* no manifest */ }
  if (!chapters.length) chapters = await p.evaluate(() => [...new Set([...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href').replace(/index\.html$/, '')).filter(h => /^[a-z0-9-]+\/$/.test(h) && !/^(reading|glossary|media|assets)/.test(h)).map(h => h.slice(0, -1)))]);
  // the Reading music lessons play their scores through the same guides (studioGuides): every one of them too
  await p.goto(`${base}${pre}/reading/`, { waitUntil: 'load' }).catch(() => {});
  const lessons = await p.evaluate(() => [...new Set([...document.querySelectorAll('a[href*="reading-"]')].map(a => a.getAttribute('href').replace(/index\.html$/, '').replace(/^\.\.\//, '').replace(/\/$/, '')))].filter(h => /^reading-\d[\w-]*$/.test(h))).catch(() => []);
  for (const ch of [...chapters, ...lessons]) {
    const u = `${pre}/${ch}/`, bad0 = bad;
    await p.goto(`${base}${u}`, { waitUntil: 'load' }); await p.waitForTimeout(1500); n++;
    const hero = !!(await p.$('.cv-play'));
    if (hero && await p.$('.cv-roll .roll-svg')) await headStrip(p, u);
    else if (hero && await p.$('.cover:not([data-world="sky"]) .cv-roll')) fail(u, 'Q-HEADSTRIP: the hero plays a record but the cover has no strip to follow it');
    if (hero) await pressAndStop(p, u, '.cv-play', 'the hero');
    const tabs = await p.$$('[data-sm-guide-tab]'), want = await p.evaluate(() => ((window.CH || {}).guides || []).length);
    if (tabs.length !== want) fail(u, `${tabs.length} guide tab(s) for ${want} guide(s): not every guide can be pressed`);
    G += tabs.length; GW += want;
    for (let k = 0; k < tabs.length; k++) {
      const id = await tabs[k].getAttribute('data-sm-guide-tab');
      await tabs[k].scrollIntoViewIfNeeded(); await tabs[k].click(); await p.waitForTimeout(500);
      await pressAndStop(p, u, '.cg-host .sm-lg-ring', `guide ${id}`);
    }
    const hear = await p.$('button.hear[data-src]');
    if (hear) {
      await hear.scrollIntoViewIfNeeded(); await hear.click();
      if (await until(p, true, WAIT) == null) fail(u, `hear ${await hear.getAttribute('id')}: no signal within 5 s, after the guides`);
      await hear.click(); await until(p, false, 600);
    }
    const ex = await p.$('#explorer');
    if (ex) {
      await ex.scrollIntoViewIfNeeded(); await p.waitForTimeout(1200);
      const nb = Math.min(3, (await p.$$('#explorer [data-sm-play]')).length);
      for (let k = 0; k < nb; k++) {   // the k-th Play, found again each time (a pressed one turns into a Stop)
        const pl = (await p.$$('#explorer [data-sm-play]'))[k]; if (!pl || (await pl.getAttribute('aria-pressed')) === 'true') continue;
        const lab = (await pl.textContent()).trim().slice(0, 30);
        await pl.scrollIntoViewIfNeeded(); await pl.click();
        if (await until(p, true, WAIT) == null) fail(u, `the band: ${lab}: no signal within 5 s`);
        await p.waitForTimeout(300); if ((await pl.getAttribute('aria-pressed')) === 'true') await pl.click();
        await until(p, false, 600);
      }
    }
    console.log(`PAGE ${u} ${bad === bad0 ? 'PASS' : 'FAIL'}: hero ${hero ? 'yes' : 'none'}, ${tabs.length}/${want} guide(s), ${bad - bad0} finding(s)`);
  }
  await ctx.close();
}
console.log(`Q-SIGNAL: ${G} of ${GW} guides pressed on ${n} page(s); Q-HEADSTRIP: ${HS} cover strip(s) played, stopped and resumed`);
console.log(bad ? `Q-SIGNAL: ${bad} finding(s)` : `Q-SIGNAL: ${n} page(s), every Play sounds at the destination and every Stop silences it`);
await b.close();
process.exit(bad ? 1 : 0);

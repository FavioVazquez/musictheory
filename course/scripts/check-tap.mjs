// Q-TAP (course lane, 2026-12-01; the owner on Lesson 0 ES p-steps-leaps: a tap "plays multiple notes at a time and
// weird"; director: measure at the destination): a tap on a plate's note sounds that note alone. For every sounded plate
// (figure.rd-plate[data-src] with data-notes) on the pages given, every note is tapped once, the page's output is
// recorded at the AudioContext's destination (an analyser on every connection to it, as Q-SIGNAL), and its onsets are
// counted (a new attack: the level doubling back up to half its peak). One tap, one onset; a note under 0.2 s at least one. Before the fix every tap ran 150 ms (or more: a 350 ms floor) past its note's end, into the next
// note's attack, over the first note's tail. A tap is also as loud as the same note in Play: its attack within 1.5 dB.
//   node check-tap.mjs BASE PATH...      (PATHs as served)      exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...paths] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
let bad = 0, taps = 0, plates = 0;
const fail = w => { bad++; console.log(`FAIL ${w}`); };
const tap = () => {
  const taps = [], orig = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dst, ...r) {
    const out = orig.call(this, dst, ...r);
    if (dst instanceof AudioDestinationNode) { const c = dst.context; if (!c.__an) { c.__an = c.createAnalyser(); c.__an.fftSize = 1024; taps.push(c.__an); } orig.call(this, c.__an); }
    return out;
  };
  const level = () => { let best = 0; const buf = new Float32Array(1024); for (const a of taps) { a.getFloatTimeDomainData(buf); let s = 0; for (const x of buf) s += x * x; best = Math.max(best, Math.sqrt(s / buf.length)); } return best; };
  window.__rec = ms => new Promise(res => { const env = [], t0 = performance.now(); const id = setInterval(() => { env.push(level()); if (performance.now() - t0 > ms) { clearInterval(id); res(env); } }, 8); });
  // a Play's level against the record's own clock (the clip's <audio> element), to read each note's attack in Play
  window.__recClock = ms => new Promise(res => { const env = [], t0 = performance.now(); const id = setInterval(() => { const au = window.__au; env.push([au ? au.currentTime * 1000 : -1, level()]); if (performance.now() - t0 > ms) { clearInterval(id); res(env); } }, 8); });
  const hook = () => { const S = window.MTSound; if (!S || !S.playClip || S.__hooked) return; const pc = S.playClip; S.playClip = (...a) => { const c = pc(...a); window.__au = c && c.audio; return c; }; S.__hooked = true; };
  document.addEventListener('DOMContentLoaded', hook); setTimeout(hook, 0);
};
const onsets = (env, floor = 0.002, at = null) => {
  // an onset: an attack. The level at least doubling from the lowest it fell to after the last peak, after a real fall
  // (below 0.8 of that peak), back up to half the loudest level so far, AND rising at least 3x within 40 ms (5 polls of
  // 8 ms): a held piano note's own swell (its sample's beating) takes 430-470 ms to double, its fastest 40 ms rise x1.2,
  // where a real attack rises x12.6-25.6 (studio on p-dc-ds, director 2026-12-01). The first attack is the tapped note.
  let n = 0, peak = 0, lo = 0, top = 0;
  for (let i = 0; i < env.length; i++) {
    const e = env[i];
    if (!n) { if (e > floor) { n = 1; peak = lo = top = e; } continue; }
    const fast = i >= 5 && e >= 3 * Math.max(env[i - 5], 1e-6);      // tested before this poll moves the peak
    if (lo < 0.8 * peak && e >= 2 * lo && e > Math.max(floor, 0.5 * Math.max(top, e)) && fast) {
      n++;
      if (at) at.push(`${(i * 8 / 1000).toFixed(2)} s ${(env[i - 5] * 1000).toFixed(0)}->${(e * 1000).toFixed(0)} in 40 ms, top ${(top * 1000).toFixed(0)}`);
      top = Math.max(top, e); peak = lo = e;
      continue;
    }
    top = Math.max(top, e);
    if (e > peak) { peak = e; lo = e; }
    else if (e < lo) lo = e;
  }
  return n;
};
for (const path of paths) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
  await ctx.addInitScript(tap);
  await ctx.addInitScript(() => { try { localStorage.removeItem('mt-sound-muted'); } catch (e) {} });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(base + path, { waitUntil: 'load' });
  if (await p.evaluate(() => !!window.MTSound && window.MTSound.muted)) await p.evaluate(() => window.MTSound.setMuted(false));
  const figs = await p.$$eval('figure.rd-plate[data-src][data-notes]', fs => fs.map(f => ({ id: f.id, notes: JSON.parse(f.getAttribute('data-notes') || '[]') })));
  if (figs.length) {      // one Play and Stop first, as a reader's first press: the bus wires its graph to the destination
    const btn = `#${figs[0].id} .rp-play`;
    await p.evaluate(i => { for (let d = document.getElementById(i).closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true; }, figs[0].id);
    await p.locator(btn).scrollIntoViewIfNeeded(); await p.click(btn); await p.waitForTimeout(600);
    if (await p.getAttribute(btn, 'aria-pressed') === 'true') await p.click(btn);
    await p.waitForTimeout(400);
  }
  for (const f of figs) {
    plates++;
    await p.evaluate(i => { for (let d = document.getElementById(i).closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true; }, f.id);
    await p.locator(`#${f.id}`).scrollIntoViewIfNeeded();
    // the plate's Play, recorded on the record's clock: each note's attack level in Play (its first 0.3 s)
    let playAt = null;
    {
      const btn = `#${f.id} .rp-play`, dur = Math.max(...f.notes.map(x => x[2])) * 1000 + 600;
      await p.evaluate(() => window.__au = null);
      const rec = p.evaluate(ms => window.__recClock(ms), dur);
      await p.click(btn);
      const env = await rec;
      if (await p.getAttribute(btn, 'aria-pressed') === 'true') await p.click(btn);
      await p.waitForTimeout(300);
      // the note's own attack in Play: its peak in the first 0.3 s, less what was already sounding just before its onset
      // (the previous note's tail; powers add): a tap plays the note alone, so it is compared with the note alone
      playAt = n => {
        let m = 0, tail = Infinity;
        for (const [t, e] of env) {
          if (t >= n[1] * 1000 && t < n[1] * 1000 + 300) m = Math.max(m, e);
          if (t >= n[1] * 1000 - 60 && t < n[1] * 1000) tail = Math.min(tail, e);
        }
        if (!isFinite(tail)) tail = 0;
        return Math.sqrt(Math.max(m * m - tail * tail, 0));
      };
    }
    const seen = new Set(), multi = [], soft = [];
    for (const n of f.notes) {
      if (seen.has(n[0])) continue;
      seen.add(n[0]);
      const sel = `#${f.id} g.note[data-id="${n[0]}"]`;
      if (!(await p.locator(sel).count())) continue;
      await p.waitForTimeout(250);      // the last tap's tail gone
      const rec = p.evaluate(ms => window.__rec(ms), Math.round((n[2] - n[1]) * 1000) + 700);
      await p.locator(sel).first().click({ force: true });
      const env = await rec;
      taps++;
      const at = [], k = onsets(env, 0.002, at);
      // the tap as loud as the same note in Play: its attack (first 0.35 s) within 1.5 dB (studio's sound gate on cc81a3e:
      // taps were 3.5-11.6 dB under, from a 0.5 s fade-in and a 3 dB gain); not for a note in Play's own first 0.6 s
      // (the bus's fade-in) nor one under 0.2 s
      if (playAt && n[1] >= 0.6 && n[2] - n[1] >= 0.2) {
        const pl = playAt(n), tp = Math.max(0, ...env.slice(0, Math.round(350 / 8) + Math.max(0, env.findIndex(e => e > 0.002))));
        if (pl > 0.002 && tp > 0) { const db = 20 * Math.log10(tp / pl); if (Math.abs(db) > 1.5) soft.push(`${n[0]} ${db > 0 ? '+' : ''}${db.toFixed(1)} dB`); }
      }
      // a grace note or an ornament's note (under 0.2 s) plays at least 0.2 s, so the bus's fade fits: it may touch the
      // next note; it must sound
      if (k !== 1 && !(n[2] - n[1] < 0.2 && k >= 1)) multi.push(`${n[0]} (${(n[2] - n[1]).toFixed(2)} s): ${k} onsets${at.length ? ' [' + at.join(', ') + ']' : ''}`);
    }
    if (soft.length) fail(`${path} ${f.id}: ${soft.length} tap(s) not as loud as the same note in Play (1.5 dB): ${soft.slice(0, 5).join('; ')}`);
    if (multi.length) fail(`${path} ${f.id}: ${multi.length} of ${seen.size} taps are not one note: ${multi.slice(0, 4).join('; ')}`);
  }
  if (errs.length) fail(`${path}: page errors: ${errs.slice(0, 3).join(' | ')}`);
  await ctx.close();
}
await b.close();
console.log(`Q-TAP: ${taps} tap(s) on ${plates} plate(s), ${paths.length} page(s), ${bad} finding(s)`);
process.exit(bad ? 1 : 0);

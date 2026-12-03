// Q-TAP (course lane, 2026-12-01; the owner on Lesson 0 ES p-steps-leaps: a tap "plays multiple notes at a time and
// weird"; director: measure at the destination): a tap on a plate's note sounds that note alone. For every sounded plate
// (figure.rd-plate[data-src] with data-notes) on the pages given, every note is tapped once, the page's output is
// recorded at the AudioContext's destination (an analyser on every connection to it, as Q-SIGNAL), and its onsets are
// counted (a new attack: the level doubling back up to half its peak). One tap, one onset; a note under 0.2 s at least one. Before the fix every tap ran 150 ms (or more: a 350 ms floor) past its note's end, into the next
// note's attack, over the first note's tail.
// A tap is also as loud as the clip it should play (week 1, studio's rule, director 2026-12-02): its attack at the
// destination (the peak 1024-sample RMS in its first 0.35 s) against the same clip computed from the shipped file (the
// tap sprite's span, or the plate's own sound from the note's onset to max(end, onset + 0.2 s); starting TAP_PRE = 45 ms
// before the onset, a 0.03 s fade in, MTSound's 0.15 s fade out ending at the clip's end), decoded in the page and read the
// same way (studio's tapref.py, in JS). d = 20 log10(tap / ref); the page's median d (the bus level) is subtracted; a
// tap more than 1 dB off is a finding. This replaced the comparison with Play, whose own tails and fade misread notes.
//   node check-tap.mjs BASE PATH...      (PATHs as served)      exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...paths] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME });
let bad = 0, taps = 0, plates = 0;
const levels = [];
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
  // the reference: the clip a tap should play, from the file (tapref.py's clip() and peak(), in the page's decoder)
  const dec = new Map();
  window.__ref = async (src, a, z, pre) => {
    if (!dec.has(src)) dec.set(src, (async () => { const b = await (await fetch(src)).arrayBuffer(); return new OfflineAudioContext(1, 1, 48000).decodeAudioData(b); })());
    const buf = await dec.get(src), SR = buf.sampleRate, n = buf.numberOfChannels, start = Math.max(0, a - pre);
    const i0 = Math.floor(start * SR), i1 = Math.min(buf.length, Math.floor((z + 0.05) * SR)), L = Math.max(0, i1 - i0);
    const y = new Float32Array(L), ch = []; for (let c = 0; c < n; c++) ch.push(buf.getChannelData(c));
    for (let i = 0; i < L; i++) {
      let x = 0; for (let c = 0; c < n; c++) x += ch[c][i0 + i]; x /= n;
      const t = i / SR; y[i] = x * Math.min(1, Math.max(0, t / 0.03)) * Math.min(1, Math.max(0, (z - start - t) / 0.15));
    }
    const W = 1024, H = 96, from = Math.floor((a - start) * SR), to = Math.floor((a - start + 0.35) * SR);
    let best = 0;
    for (let i = from; i < Math.max(from + 1, to - W); i += H) { let s = 0; for (let k = i; k < Math.min(L, i + W); k++) s += y[k] * y[k]; best = Math.max(best, Math.sqrt(s / W)); }
    return best;
  };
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
  const figs = await p.$$eval('figure.rd-plate[data-src][data-notes]', fs => fs.map(f => ({ id: f.id, src: f.getAttribute('data-src'), notes: JSON.parse(f.getAttribute('data-notes') || '[]'),
    tsrc: f.getAttribute('data-tap-src'), tnotes: JSON.parse(f.getAttribute('data-tap-notes') || '[]') })));
  const PRE = +(process.env.TAP_PRE || 0.045), lv = [];      // [label, d] for every tap with a reference: the page's median comes off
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
    const seen = new Set(), multi = [], wrong = [];
    for (const n of f.notes) {
      if (seen.has(n[0])) continue;
      seen.add(n[0]);
      const sel = `#${f.id} g.note[data-id="${n[0]}"]`;
      if (!(await p.locator(sel).count())) continue;
      await p.waitForTimeout(250);      // the last tap's tail gone
      const rec = p.evaluate(ms => window.__rec(ms), Math.round((n[2] - n[1]) * 1000) + 700);
      // tapped at its notehead's centre, as a finger would (studio 2026-12-02: ES a4's wider g box covered a5's head, so a
      // tap there played a4): the note lit is the note tapped
      const at0 = await p.$eval(sel, g => { const h = g.querySelector('g.notehead') || g; h.scrollIntoView({ block: 'center', inline: 'center' }); const r = h.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; });
      await p.mouse.click(at0[0], at0[1]);
      await p.waitForTimeout(120);
      const lit = await p.$$eval(`#${f.id} g.note.rp-on`, gs => [...new Set(gs.map(g => g.getAttribute('data-id')))]);
      const env = await rec;
      taps++;
      if (lit.length && !(lit.length === 1 && lit[0] === n[0])) wrong.push(`${n[0]} lit ${lit.join(',')}`);
      const at = [], k = onsets(env, 0.002, at);
      // the tap as loud as its clip computed from the file (the header): its attack, from the first poll above the floor
      {
        const tn = f.tsrc && f.tnotes.find(x => x[0] === n[0]);
        const [src, a, z] = tn ? [f.tsrc, tn[1], tn[2]] : [f.src, n[1], Math.max(n[2], n[1] + 0.2)];
        const ref = await p.evaluate(([s, a, z, pre]) => window.__ref(s, a, z, pre), [src, a, z, PRE]);
        const i0 = Math.max(0, env.findIndex(e => e > 0.002)), tp = Math.max(0, ...env.slice(i0, i0 + Math.round(350 / 8) + 1));
        if (ref > 0.002 && tp > 0) lv.push([`${path} ${f.id} ${n[0]}`, 20 * Math.log10(tp / ref)]);
      }
      // a grace note or an ornament's note (under 0.2 s) plays at least 0.2 s, so the bus's fade fits: it may touch the
      // next note; it must sound
      if (k !== 1 && !(n[2] - n[1] < 0.2 && k >= 1)) multi.push(`${n[0]} (${(n[2] - n[1]).toFixed(2)} s): ${k} onsets${at.length ? ' [' + at.join(', ') + ']' : ''}`);
    }
    if (wrong.length) fail(`${path} ${f.id}: ${wrong.length} tap(s) at a notehead's centre lit another note: ${wrong.slice(0, 5).join('; ')}`);
    if (multi.length) fail(`${path} ${f.id}: ${multi.length} of ${seen.size} taps are not one note: ${multi.slice(0, 4).join('; ')}`);
  }
  if (lv.length) {
    const ds = lv.map(x => x[1]).sort((x, y) => x - y), med = ds[Math.floor(ds.length / 2)];
    const off = lv.filter(x => Math.abs(x[1] - med) > 1).map(x => `${x[0].split(' ').slice(1).join(' ')} ${x[1] - med > 0 ? '+' : ''}${(x[1] - med).toFixed(1)} dB`);
    levels.push(`${path}: ${lv.length} taps, bus ${med.toFixed(1)} dB, spread ${(ds[ds.length - 1] - ds[0]).toFixed(1)} dB`);
    if (off.length) fail(`${path}: ${off.length} of ${lv.length} tap(s) more than 1 dB from their clip computed from the file (page median ${med.toFixed(1)} dB off): ${off.slice(0, 8).join('; ')}`);
  }
  if (errs.length) fail(`${path}: page errors: ${errs.slice(0, 3).join(' | ')}`);
  await ctx.close();
}
await b.close();
if (process.env.TAP_LEVELS) for (const l of levels) console.log(`level ${l}`);
console.log(`Q-TAP: ${taps} tap(s) on ${plates} plate(s), ${paths.length} page(s), ${bad} finding(s)`);
process.exit(bad ? 1 : 0);

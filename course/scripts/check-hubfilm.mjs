// Q-HUBFILM and Q-MUTEPLAY (director 2026-11-29: the course films on the hub; "a Play while muted shows the notice, never
// silent"; the owner: the sound control "gets lost ... it's very important"), in a browser on the hub, EN and ES:
// - nothing loads or plays before the reader presses (the film's readyState 0, paused);
// - sound on: the film's play button plays it, its native controls appear, the page language's subtitles show;
// - site muted: the film's play and a "Hear the opening" show the "sound is off" notice and stay silent (paused); the
//   notice's press unmutes and plays;
// - no console error or page error.
// The notice: studio's MTSound.ask box (.mt-sound-ask, its button turns sound on) or the hub's own fallback (.snd-off).
//   node check-hubfilm.mjs BASE PREFIX...      (PREFIX: /listen, /es/listen)  exit 1 on a finding
const { chromium } = await import(process.env.PLAYWRIGHT_CORE);
const [base, ...prefixes] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: process.env.STUDIO_CHROME, args: ['--autoplay-policy=no-user-gesture-required'] });
let bad = 0;
const fail = (pre, w) => { bad++; console.log(`FAIL ${pre}/ Q-HUBFILM: ${w}`); };
for (const pre of prefixes) {
  const lang = pre.startsWith('/es') ? 'es' : 'en';
  for (const muted of [false, true]) {
    const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
    const p = await ctx.newPage(); const errs = [];
    p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    if (muted) await p.addInitScript(() => { try { sessionStorage.setItem('mt-muted', 'true'); } catch (e) {} });
    await p.goto(`${base}${pre}/`, { waitUntil: 'load' }); await p.waitForTimeout(500);
    const has = await p.evaluate(() => !!document.querySelector('.hf-video') && !!document.querySelector('.hf-play'));
    if (muted) {   // a "Hear the opening" while muted, first (it needs no film)
      const h = await p.$('.hear');
      if (h) { await h.scrollIntoViewIfNeeded(); await h.click(); await p.waitForTimeout(600);
        const d = await p.evaluate(() => ({ notice: !!document.querySelector('.snd-off, .mt-sound-ask'), pressed: [...document.querySelectorAll('.hear')].some(x => x.getAttribute('aria-pressed') === 'true') }));
        if (!d.notice || d.pressed) fail(pre, `muted: "Hear the opening" ${d.pressed ? 'started silently' : 'showed no notice'} (Q-MUTEPLAY)`);
        await p.keyboard.press('Escape'); await p.evaluate(() => { document.querySelectorAll('.snd-off, .mt-sound-ask').forEach(n => n.remove()); document.querySelectorAll('.hear[aria-pressed="true"]').forEach(x => x.click()); }); }
    }
    if (!has) { fail(pre, 'no film with a play button in the hub head'); await ctx.close(); continue; }
    const pre0 = await p.evaluate(() => { const v = document.querySelector('.hf-video'); return { paused: v.paused, ready: v.readyState, auto: v.autoplay }; });
    if (!pre0.paused || pre0.ready > 0 || pre0.auto) fail(pre, `the film loads or plays before a press (${JSON.stringify(pre0)})`);
    await p.click('.hf-play'); await p.waitForTimeout(1200);
    const a = await p.evaluate(() => { const v = document.querySelector('.hf-video'), n = document.querySelector('.snd-off, .mt-sound-ask');
      return { paused: v.paused, t: v.currentTime, controls: v.controls, notice: !!n, show: [...v.textTracks].filter(t => t.mode === 'showing').map(t => t.language) }; });
    if (!muted) {
      if (a.paused || a.t < 0.3) fail(pre, `play pressed, the film did not play (${JSON.stringify(a)})`);
      if (!a.controls) fail(pre, 'the native controls did not appear once it played');
      if (a.show.join() !== lang) fail(pre, `subtitles showing ${JSON.stringify(a.show)}, want ${lang}`);
    } else {
      if (!a.notice) fail(pre, `muted: play pressed, no "sound is off" notice (Q-MUTEPLAY)`);
      if (!a.paused) fail(pre, 'muted: the film played silently (Q-MUTEPLAY)');
      if (a.notice) { await p.click(await p.$('.mt-sound-ask button') ? '.mt-sound-ask button' : '.snd-off'); await p.waitForTimeout(1200);
        const c = await p.evaluate(() => { const v = document.querySelector('.hf-video'); return { paused: v.paused, t: v.currentTime, muted: window.MTSound && window.MTSound.muted }; });
        if (c.paused || c.t < 0.3 || c.muted) fail(pre, `the notice's press did not unmute and play (${JSON.stringify(c)}) (Q-MUTEPLAY)`); }
    }
    if (errs.length) fail(pre, `${errs.length} console/page error(s): ${errs.slice(0, 2).join(' | ').slice(0, 200)}`);
    await ctx.close();
  }
}
console.log(bad ? `Q-HUBFILM: ${bad} finding(s)` : `Q-HUBFILM: ${prefixes.length} hub(s), the film and the muted Play behave`);
await b.close();
process.exit(bad ? 1 : 0);

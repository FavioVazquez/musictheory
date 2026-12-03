// kit-check.mjs: the visual-aid kit (design spec 3.4) and the sound control (section 11) in a modules demo page.
// Checks, on the guides' own clocks: Strip and FormBlocks follow a playing guide (state, fill, live annotation),
// a repeat's arc appears once the repeat starts, SpotIt starts on its pad, takes taps and scores when the passage
// ends, the Timeline follows the page's scroll; then aids made here: an ABToggle (both versions run, the switch
// crossfades: gains swap within ~150 ms), an Ensemble (players light from their parts; a stem solos: the mix ducks
// to 0), Hotspots (a ring opens its note; a clip plays and stops at its end); the control (glyph, names, M, slider
// text). Then the phone (390 px: no aid wider than the page, targets >= 44 px) and reduced motion (lists shown).
// usage: node kit-check.mjs <chrome> <demo base url> [shots dir]
import { chromium } from 'playwright-core';
const [exe, base, shots] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe, args: ['--autoplay-policy=no-user-gesture-required'] });
const out = {};
const errs = [];
{
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } }); p.on('pageerror', e => errs.push(String(e)));
  await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(1200);
  out.aids = await p.evaluate(() => (window.__aids || []).map(a => a.constructor.name));
  // play the first guide; its Strip and FormBlocks follow
  await (await p.$('.sm-lg .sm-lg-ring')).click(); await p.waitForTimeout(1500);
  out.follow = await p.evaluate(() => {
    const g = window.__guides[0], gid = g.spec.id, mine = window.__aids.filter(a => a.clock === g);
    const st = mine.find(a => a.constructor.name === 'Strip'), fb = mine.find(a => a.constructor.name === 'FormBlocks');
    return { guide_ms: Math.round(g.time), aids_on_clock: mine.length, strip_state: st && st.root.dataset.state, strip_now: st && st.box.getAttribute('aria-valuenow'),
      form_on: fb && fb.blocks.findIndex(x => x.classList.contains('on')), form_fill: fb && +(fb.blocks.find(x => x.classList.contains('on')) || { style: { getPropertyValue: () => 0 } }).style.getPropertyValue('--fill') };
  });
  // jump to the first repeat: its arc is drawn
  out.repeat = await p.evaluate(async () => {
    const fb = window.__aids.find(a => a.constructor.name === 'FormBlocks' && a.secs.some(s => s.again != null)); if (!fb) return null;
    const k = fb.secs.findIndex(s => s.again != null); fb.clock.seek(fb.secs[k].t_ms + 300); await new Promise(r => setTimeout(r, 400));
    return { block: k, again_of: fb.secs[k].again, arcs: fb.links.querySelectorAll('path').length, label: fb.blocks[k].getAttribute('aria-label') };
  });
  out.strip_live = await p.evaluate(() => { const st = window.__aids.find(a => a.constructor.name === 'Strip' && a.clock === window.__guides[0]); return st ? st.live.textContent.slice(0, 80) : null; });
  await p.evaluate(() => window.__guides[0].pause()); await p.waitForTimeout(300);
  // SpotIt: the pad starts the passage, taps count, and the passage's end scores it
  out.spot = await p.evaluate(async () => {
    const s = window.__aids.find(a => a.constructor.name === 'SpotIt'); if (!s) return null;
    s.pad.click(); await new Promise(r => setTimeout(r, 900));
    const started = s.clock.playing;
    for (const t of s.targets.slice(0, 2)) { s.clock.seek(t); await new Promise(r => setTimeout(r, 120)); s.pad.click(); }
    const taps = s.taps.length;
    s.clock.seek(s.span[1] + 200); await new Promise(r => setTimeout(r, 400));
    const res = { started, taps, phase: s.root.dataset.phase, result: s.res.textContent, marks: s.svg.querySelectorAll('.acc').length };
    s.clock.pause(); return res;
  });
  // Timeline: no clock, so it follows the page's scroll
  out.timeline = await p.evaluate(async () => {
    const tl = window.__aids.find(a => a.constructor.name === 'Timeline'); if (!tl) return null;
    const read = () => (tl.cur ? `${tl.cur.year} ${tl.cur.label}` : null);
    tl.root.scrollIntoView({ block: 'end' }); await new Promise(r => setTimeout(r, 300)); const a = read();
    tl.root.scrollIntoView({ block: 'start' }); await new Promise(r => setTimeout(r, 300)); const c = read();
    return { events: tl.ev.length, near_bottom: a, near_top: c, light_px: parseFloat(tl.light.style.left) };
  });
  // aids made here, on the demo's own media
  out.made = await p.evaluate(async () => {
    const SM = window.StudioModules, S = window.MTSound, wait = ms => new Promise(r => setTimeout(r, ms));
    const g0 = window.__guides[0], g1 = window.__guides[1] || g0, src0 = g0.audio.getAttribute('src'), src1 = g1.audio.getAttribute('src');
    const host = n => { const el = document.createElement('div'); el.id = 'made-' + n; document.getElementById('kit').append(el); return el; };
    const gain = au => (au._mtGain ? +au._mtGain.gain.value.toFixed(3) : +au.volume.toFixed(3));
    const r = {};
    // ABToggle
    const ab = new SM.ABToggle(host('ab'), { schema: 'ab-toggle/1', id: 'ab-test', title: 'Two versions', variable: 'The recording: one / two', a: { label: 'One', src: src0 }, b: { label: 'Two', src: src1 }, sync: 'time', target_html: 'Which feels faster?', answer_html: 'The answer.' });
    ab.play(); await wait(900);
    const before = { a: gain(ab.sides[0].au), b: gain(ab.sides[1].au), b_playing: !ab.sides[1].au.paused };
    ab.flip(); await wait(200);
    const after = { a: gain(ab.sides[0].au), b: gain(ab.sides[1].au), which: ab.which, aria: ab.sw.getAttribute('aria-label') };
    ab.pause(); await wait(300);
    r.ab = { before, after, paused: ab.sides.every(s => s.au.paused) };
    // Ensemble on guide 0, with parts from its own sections (one player per section letter) and a stem
    const secs = g0.sections.length ? g0.sections : [{ t_ms: 0, end_ms: 20000, form: 'A' }];
    const letters = [...new Set(secs.map(s => s.form || 'x'))].slice(0, 4);
    const ens = new SM.Ensemble(host('ens'), { schema: 'ensemble/1', clock: g0.spec.id, title: 'Players', target_html: 'Who plays when?',
      players: letters.map((l, k) => ({ id: 'p' + k, label: `Player ${l}` })), parts: secs.map(s => [s.t_ms, s.end_ms ?? s.t_ms + 10000, 'p' + letters.indexOf(s.form || 'x')]).filter(p => p[2] !== 'p-1'),
      stems: { p0: src0 } });
    g0.seek(secs[0].t_ms + 500); g0.play(); await wait(900);
    const lit = ens.btns.filter(x => x.classList.contains('on')).map(x => x._p.label);
    ens.btns[0].click(); await wait(500);
    const solo = { main_gain: gain(g0.audio), stem_playing: !ens._stem('p0').paused, stem_gain: gain(ens._stem('p0')) };
    ens.btns[0].click(); await wait(400);
    const unsolo = { main_gain: gain(g0.audio) };
    g0.pause(); await wait(300);
    r.ens = { lit, solo, unsolo, stem_paused_after: ens._stem('p0').paused, roll_bars: ens.roll.querySelectorAll('.pt').length };
    // Hotspots on an inline image, with a clip
    const img = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500"><rect width="800" height="500" fill="#d9cfb8"/><circle cx="200" cy="200" r="60" fill="#8a7d63"/><rect x="480" y="260" width="200" height="140" fill="#6e6450"/></svg>');
    const hs = new SM.Hotspots(host('hs'), { schema: 'hotspots/1', title: 'Look here', image: { src: img, alt: 'A test image: a circle and a block' },
      spots: [{ x: 0.25, y: 0.4, label: 'The circle', text_html: 'A round thing.' }, { x: 0.72, y: 0.66, label: 'The block', text_html: 'A square thing.', clip: { src: src0, t0_ms: 2000, t1_ms: 3500 } }] });
    await wait(200);
    hs.rings[0].click(); await wait(100);
    const open1 = { note: hs.note.textContent, hidden: hs.note.hidden, expanded: hs.rings[0].getAttribute('aria-expanded') };
    hs.rings[1].click(); await wait(100);
    const playBtn = hs.note.querySelector('.sm-aid-play'); playBtn.click(); await wait(700);
    const clipAu = hs._clip && hs._clip.audio, clipPlaying = clipAu && !clipAu.paused, clipAt = clipAu && Math.round(clipAu.currentTime * 1000);
    await wait(1500);
    r.hs = { open1, ring2_note: hs.note.textContent.slice(0, 40), clip_playing: clipPlaying, clip_at_ms: clipAt, clip_stopped: clipAu ? clipAu.paused : null, clip_stop_ms: clipAu ? Math.round(clipAu.currentTime * 1000) : null, button_after: playBtn.textContent };
    // the control
    const c = document.querySelector('.mt-sound'), mb = c.querySelector('.mt-sound-mute');
    const name1 = mb.getAttribute('aria-label');
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'm', bubbles: true })); await wait(50);
    const name2 = mb.getAttribute('aria-label'), mutedClass = c.classList.contains('is-muted');
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'm', bubbles: true })); await wait(50);
    r.control = { name_on: name1, name_muted: name2, muted_class: mutedClass, valuetext: c.querySelector('.mt-sound-vol').getAttribute('aria-valuetext'), glyph_px: Math.round(mb.querySelector('svg').getBoundingClientRect().width), version: S.version };
    return r;
  });
  if (shots) { await p.locator('#kit').screenshot({ path: `${shots}/kit-desktop.png` }); }
  await p.close();
}
{  // the phone
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }); p.on('pageerror', e => errs.push(String(e)));
  await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(1200);
  out.phone = await p.evaluate(() => {
    const W = document.documentElement.clientWidth, wide = [...document.querySelectorAll('.sm-aid')].filter(e => e.getBoundingClientRect().right > W + 1).length;
    const small = [...document.querySelectorAll('.sm-form-b,.sm-tl-e,.sm-spot-pad,.sm-hs-ring,.sm-ens-p,.mt-sound-mute')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.width < 43.5 || r.height < 43.5); }).map(e => e.className);
    const fb = document.querySelector('.sm-form-row'), rows = fb ? new Set([...fb.children].map(c => c.offsetTop)).size : 0;
    return { page_w: W, scroll_w: document.documentElement.scrollWidth, aids_wider_than_page: wide, small_targets: small.slice(0, 6), form_rows: rows, chevron: getComputedStyle(document.querySelector('.mt-sound-chev')).display };
  });
  // long press on the control opens the sheet, Escape closes it
  const mb = await p.$('.mt-sound-mute'); const bb = await mb.boundingBox();
  await p.evaluate(() => { const m = document.querySelector('.mt-sound-mute'); m.dispatchEvent(new PointerEvent('pointerdown', { pointerType: 'touch', bubbles: true })); });
  await p.waitForTimeout(650);
  const sheetOpen = await p.evaluate(() => !document.querySelector('.mt-sound-sheet').hidden);
  await p.keyboard.press('Escape'); await p.waitForTimeout(100);
  out.phone.sheet = { opened_by_long_press: sheetOpen, closed_by_escape: await p.evaluate(() => document.querySelector('.mt-sound-sheet').hidden), button_px: [Math.round(bb.width), Math.round(bb.height)] };
  if (shots) { await p.locator('#kit').screenshot({ path: `${shots}/kit-phone.png` }); }
  await p.close();
}
{  // reduced motion: the still frames list every annotation
  const p = await b.newPage({ viewport: { width: 1280, height: 800 }, reducedMotion: 'reduce' }); p.on('pageerror', e => errs.push(String(e)));
  await p.goto(base + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(800);
  out.reduced = await p.evaluate(() => ({ strip_list: getComputedStyle(document.querySelector('.sm-strip-list')).display, timeline_list: getComputedStyle(document.querySelector('.sm-tl-list')).display }));
  await p.close();
}
console.log(JSON.stringify({ ...out, errors: errs }, null, 1));
await b.close();

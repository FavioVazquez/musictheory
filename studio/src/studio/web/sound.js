/* MTSound (sound/2): the page's one sound bus (director's sound rules, 2026-11-24; the control: design spec 3.4,
   section 11). Shared by every player, demo and aid on a page (studio pages and studio modules alike; the first
   script to load defines it, the others reuse it):
   - level(): the volume (first play 0.7 of full, then the visitor's choice, kept in localStorage) times mute;
   - mute with the control or the M key, kept for the tab's session only (sessionStorage): a mute from an earlier
     visit never silences a later one (design QA X6, 2026-11-25); a player started while muted makes the control say
     so ("Sound is off", with a button to turn it on); muted while the tab is hidden, restored on return only if sound
     was on;
     volume and mute changes ramp over 120 ms;
   - claim(player | stopFn): one sound at a time: starting a player fades the others out;
   - media (<audio>): play(au, {onsetMs, fadeIn}), pause(au), jumped(au): 0.5 s fade in on every start and jump (or
     opts.fadeIn seconds), 0.15 s fade out on pause and stop; duck(au, k) scales one element (crossfades, solos);
     playClip(src, t0, t1, opts), opts.fadeIn too: a clip that starts on a note's own onset (a tapped note) passes a
     short one, so its attack is heard at full level (studio sound gate on course pub-cc81a3e, 2026-12-02: with 0.5 s
     a tapped plate note sounded 3.5-11.6 dB below the same note in Play);
   - Web Audio sources (decoded buffers, synths): context() is the page's AudioContext and output() a GainNode at the
     bus level, behind a peak-only safety limiter; fadeIn(gain) and fadeOut(gain) give the same fades on any gain;
   - control({narrow, labels}): the sound control for the shared chrome (a glyph, a slider that opens beside it, a sheet
     on the phone); narrow: the media query at which it is one 44 px button opening the sheet (default '(max-width:380px)';
     the home bar passes '(max-width:519px)'); labels: a host's own words by key (as in SOUND_TEXT below). Its words come
     from the page's catalogue (MT_I18N) when there is one, else from SOUND_TEXT in the page's <html lang> (en, es).
   - ask(button, {slot, anchor}): a Play pressed while muted shows "Sound is off · Turn on" beside it (or in a host's slot,
     or over its anchor's corner) and plays only once turned on
     (resolves true; false if left muted); every [data-sm-play] / [data-mt-play] button goes through it on its own.
   - a pause on its way always lands (a second pause or another owner's claim never puts it off); a press (pointerdown,
     keydown, click) wakes the page's AudioContext in the capture phase, before any host's handler (Safari's rule).
   Sound never starts here: players start on a user gesture. */
(function () {
'use strict';
if (window.MTSound) return;
// the control's words: from the page's catalogue (web/i18n.js and the page's table, on studio and course pages), else
// from the two tables below (a page that copies sound.js alone, e.g. the home page: <html lang> "es…" picks Spanish),
// and a host's own labels win over both (control({labels: {'mute.on_aria': ...}}), keys as below). The tables are the
// catalogue's sound.* texts (src/studio/i18n/<lang>/sound.json; tests/test_sound_labels.py keeps them equal).
const SOUND_TEXT = { en: {"mute.narrow_off_aria":"Sound off: volume and mute","mute.narrow_on_aria":"Sound on: volume and mute","mute.off_aria":"Sound off, press to turn on","mute.off_title":"Sound off (M)","mute.on_aria":"Sound on, press to mute","mute.on_title":"Sound on (M)","note.off":"Sound is off","note.turn_on":"Turn on","settings.aria":"Sound settings","sheet.aria":"Sound","sheet.mute":"Mute","sheet.volume":"Volume","volume.aria":"Volume","volume.valuetext":"{pct}%","volume.valuetext_muted":"{pct}%, muted"},
  es: {"mute.narrow_off_aria":"Sonido apagado: volumen y silencio","mute.narrow_on_aria":"Sonido encendido: volumen y silencio","mute.off_aria":"Sonido apagado, pulsa para encenderlo","mute.off_title":"Sonido apagado (M)","mute.on_aria":"Sonido encendido, pulsa para silenciar","mute.on_title":"Sonido encendido (M)","note.off":"Sonido apagado","note.turn_on":"Encender","settings.aria":"Ajustes de sonido","sheet.aria":"Sonido","sheet.mute":"Silenciar","sheet.volume":"Volumen","volume.aria":"Volumen","volume.valuetext":"{pct} %","volume.valuetext_muted":"{pct} %, silenciado"} };
const T = (k, v, labels) => {
  const short = k.replace(/^sound\./, '');
  let s = labels && labels[short] != null ? String(labels[short]) : null;
  if (s == null && window.MT_I18N) return MT_I18N.t(k, v);
  if (s == null) { const l = String(window.MT_LANG || document.documentElement.getAttribute('lang') || 'en').toLowerCase(); s = (SOUND_TEXT[l.startsWith('es') ? 'es' : 'en'] || SOUND_TEXT.en)[short]; }
  if (s == null) s = SOUND_TEXT.en[short] || k;
  return v ? s.replace(/\{(\w+)\}/g, (m, n) => (v[n] != null ? String(v[n]) : m)) : s;
};
const KV = 'mt-volume', KM = 'mt-muted';
const store = k => { try { return k === KM ? sessionStorage : localStorage; } catch (e) { return null; } };  // mute: this session only
const read = (k, d) => { try { const v = store(k).getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
const save = (k, v) => { try { store(k).setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } };
try { localStorage.removeItem(KM); } catch (e) { /* private mode */ }  // a mute an earlier version kept across visits
let vol = Math.min(1, Math.max(0, +read(KV, 0.7))), muted = !!read(KM, false), hidden = document.hidden;
if (!isFinite(vol)) vol = 0.7;
const subs = new Set(), players = new Set(), controls = new Set();
// an owner: {fadeOut()} or a plain stop function (wrapped once, so the same function is the same owner)
const own = p => (typeof p === 'function' ? (p._mtP || (p._mtP = { fadeOut: p })) : p);
const level = () => (muted || hidden ? 0 : vol);
const notify = () => { for (const f of subs) { try { f(level()); } catch (e) { /* a gone player */ } } for (const c of controls) c._sync(); };
const FADE_IN = 0.5, FADE_OUT = 0.15, SWITCH = 0.12;
const S = {
  version: 'sound/2', FADE_IN, FADE_OUT, SWITCH,
  level, get volume() { return vol; }, get muted() { return muted; },
  setVolume(v) { v = +v; if (!isFinite(v)) return; vol = Math.min(1, Math.max(0, v)); if (vol > 0 && muted) muted = false; save(KV, vol); save(KM, muted); notify(); },
  setMuted(m) { muted = !!m; save(KM, muted); notify(); },
  toggle() { S.setMuted(!muted); },
  on(f) { subs.add(f); return () => subs.delete(f); },
  // one sound at a time: a player registers {fadeOut()} (or a plain stop function) and claims the bus when it starts
  claim(p) {
    p = own(p);
    if (muted) for (const c of controls) c._nudge();  // a player started while muted: the control says so
    for (const o of players) if (o !== p) { try { o.fadeOut(); } catch (e) { /* gone */ } }
    players.add(p); return p;
  },
  release(p) { players.delete(own(p)); },
};

// ---- the page's AudioContext and the bus output for Web Audio sources
const AC = window.AudioContext || window.webkitAudioContext;
let mctx = null, outG = null;
S.context = () => { if (!mctx && AC) mctx = new AC(); return mctx; };
S.output = () => {
  if (outG) return outG;
  const c = S.context(); if (!c) return null;
  const lim = c.createDynamicsCompressor();  // a peak-only safety limiter: it never acts at the calibrated level
  lim.threshold.value = -1; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.003; lim.release.value = 0.1;
  outG = c.createGain(); outG.gain.value = level(); outG.connect(lim); lim.connect(c.destination);
  subs.add(l => { const t = c.currentTime; outG.gain.cancelScheduledValues(t); outG.gain.setValueAtTime(outG.gain.value, t); outG.gain.linearRampToValueAtTime(l, t + SWITCH); });
  return outG;
};
const paramRamp = (p, from, to, secs) => {
  const c = S.context(), t = c.currentTime; p.cancelScheduledValues(t);
  p.setValueAtTime(Math.max(0.0001, from == null ? p.value : from), t); p.linearRampToValueAtTime(Math.max(0.0001, to), t + secs);
};
// any GainNode (between a source and output()): fadeIn from silence to 1 (0.5 s; with onsetMs/startMs, until 0.5 s
// past the onset), fadeOut to silence (0.15 s; resolves when done, so the caller can stop its source)
S.fadeIn = (g, opts = {}) => {
  const c = S.context(); if (c.state === 'suspended') c.resume();
  const extra = opts.onsetMs != null && (opts.startMs || 0) < opts.onsetMs ? (opts.onsetMs - (opts.startMs || 0)) / 1000 : 0;
  paramRamp(g.gain, 0, opts.to == null ? 1 : opts.to, FADE_IN + extra);
};
S.fadeOut = (g, opts = {}) => new Promise(res => { paramRamp(g.gain, null, 0, opts.secs || FADE_OUT); setTimeout(res, (opts.secs || FADE_OUT) * 1000 + 20); });

// ---- media (an <audio> or Audio): fade in on every start and jump, fade out on pause and stop, at the bus level
// times the element's duck (1 unless a crossfade or solo turned it down). Through a Web Audio gain on a served page
// (iOS ignores media volume); the element's volume on a page from disk.
const live = new Set();
const lv = au => level() * (au._mtDuck == null ? 1 : au._mtDuck);
function node(au) {
  if (au._mtTried) return au._mtGain || null;
  au._mtTried = true;
  if (location.protocol === 'file:' || !AC) return null;
  try { const c = S.context(), src = c.createMediaElementSource(au), g = c.createGain(); src.connect(g); g.connect(c.destination); au._mtGain = g; return g; } catch (e) { return null; }
}
function ramp(au, from, to, secs) {
  const g = node(au);
  if (g) { if (mctx.state === 'suspended') mctx.resume(); paramRamp(g.gain, from, to, secs); return; }
  cancelAnimationFrame(au._mtRaf); const v0 = from == null ? au.volume : from, t0 = performance.now();
  const step = () => { const k = Math.min(1, (performance.now() - t0) / (secs * 1000)); au.volume = Math.min(1, Math.max(0, v0 + (to - v0) * k)); if (k < 1) au._mtRaf = requestAnimationFrame(step); };
  step();
}
// fade in from silence; with onsetMs (the record's first musical onset, after any surface noise) the fade lasts until
// FADE_IN past it, so a band entering after hiss does not burst in
// secs: the fade's length (default FADE_IN; at least 5 ms, so a fade of 0 still ramps)
function fadeIn(au, onsetMs, secs) {
  const t = (au.currentTime || 0) * 1000, extra = onsetMs != null && t < onsetMs ? (onsetMs - t) / 1000 : 0;
  const f = typeof secs === 'number' && secs >= 0 ? Math.max(0.005, secs) : FADE_IN;
  ramp(au, 0, lv(au), f + extra);
}
// opts.owner: the host's own stop object or function, so the host never claims a second time for the same sound
// (a second claim with another owner would fade out the sound just started)
S.play = (au, opts = {}) => {  // claim the bus (others fade out), then start with a fade
  clearTimeout(au._mtPause); au._mtPause = 0;
  if (opts.owner) au._mtOwner = own(opts.owner);
  if (!au._mtOwner) au._mtOwner = { fadeOut: () => S.pause(au) };
  S.claim(au._mtOwner); live.add(au);
  fadeIn(au, opts.onsetMs, opts.fadeIn);
  return au.play();
};
// a pause on its way lands: a second pause (or a claim by another owner) while it fades does not put it off (owner
// report 2026-11-30: a host that claimed the bus on every frame held a guide at gain 0 with its clock running, and
// Stop never landed); only a play cancels it
S.pause = au => {
  live.delete(au);
  if (au.paused || au._mtPause) return;
  ramp(au, null, 0, FADE_OUT); au._mtPause = setTimeout(() => { au._mtPause = 0; au.pause(); }, FADE_OUT * 1000 + 20);
};
S.jumped = (au, opts = {}) => { if (!au.paused) fadeIn(au, opts.onsetMs, opts.fadeIn); };  // after a seek or cue jump while playing
S.duck = (au, k, secs = SWITCH) => { au._mtDuck = Math.min(1, Math.max(0, +k)); if (!au.paused) ramp(au, null, lv(au), secs); };
// a span of a recording, through the bus: fades in at t0 (0.5 s, or opts.fadeIn s), fades out so it is silent at t1, then stops.
// Returns {audio, stop(), done}; opts.onProgress(ms) while it plays, opts.onEnd() once it has stopped.
const clips = new Map();
S.playClip = (src, t0 = 0, t1 = null, opts = {}) => {
  // a small pool of elements per recording: a second clip from the same record takes an idle element, so the one
  // sounding still gets its 0.15 s fade out (course lane, sound-check S4)
  let pool = clips.get(src);
  if (!pool) { pool = []; clips.set(src, pool); if (clips.size > 12) clips.delete(clips.keys().next().value); }
  let au = pool.find(a => a.paused);
  if (!au) { au = new Audio(); au.preload = 'auto'; au.src = src; pool.push(au); if (pool.length > 3) { const k = pool.findIndex(a => a.paused && a !== au); if (k >= 0) pool.splice(k, 1); } }
  for (const ps of clips.values()) for (const a of ps) if (a !== au && !a.paused) S.pause(a);
  au._mtOwner = null;
  let raf = 0, over = false, resolve; const done = new Promise(r => { resolve = r; });
  const finish = () => { if (over) return; over = true; cancelAnimationFrame(raf); au.removeEventListener('pause', onPause); resolve(); opts.onEnd && opts.onEnd(); };
  const onPause = () => finish();
  const tick = () => {
    const ms = au.currentTime * 1000; opts.onProgress && opts.onProgress(ms);
    if (t1 != null && ms >= t1 - FADE_OUT * 1000) { S.pause(au); return; }
    if (!au.paused) raf = requestAnimationFrame(tick);
  };
  au._mtOwner = opts.owner ? own(opts.owner) : { fadeOut: () => S.pause(au) };  // this call's owner
  const go = () => { au.currentTime = Math.max(0, t0) / 1000; au.addEventListener('pause', onPause); S.play(au, { onsetMs: opts.onsetMs, fadeIn: opts.fadeIn }).then(() => { raf = requestAnimationFrame(tick); }).catch(finish); };
  if (au.readyState >= 1) go(); else au.addEventListener('loadedmetadata', go, { once: true });
  return { audio: au, done, owner: au._mtOwner, stop: () => { if (!au.paused) S.pause(au); else finish(); } };
};
subs.add(() => { for (const au of live) if (!au.paused) ramp(au, null, lv(au), SWITCH); });  // volume, mute, tab hidden
// a press wakes the page's context (Safari resumes a suspended AudioContext only inside the press itself, not after an
// await or a promise; desktop Chrome made it before any press suspended too): in the capture phase, before any host's
// handler, so every Play (guides, the band, tap-along, practice, a host's own) finds it running
const wake = () => { if (mctx && mctx.state === 'suspended') { try { mctx.resume(); } catch (e) { /* closed */ } } };
for (const k of ['pointerdown', 'keydown', 'click', 'touchend']) document.addEventListener(k, wake, true);
document.addEventListener('visibilitychange', () => { hidden = document.hidden; notify(); });
document.addEventListener('keydown', e => {
  if ((e.key === 'm' || e.key === 'M') && !e.metaKey && !e.ctrlKey && !e.altKey && !(e.target.closest && e.target.closest('input,textarea,select,[contenteditable]'))) { e.preventDefault(); S.toggle(); }
});

// ---- the control (design spec 3.4, section 11): a 20 px speaker glyph (three staff hairlines and a rounded bell) in
// the bar's ink; a 96 px hairline slider opens to its left on hover or focus. Muted: one diagonal hairline, no sound
// lines, the track at 40%. Phone: one 44 px button (a tap mutes); a long press or the chevron opens a sheet under the
// bar with a 44 px slider and a Mute switch, closed by an outside tap or Escape. At 380 px and under (the course's
// header at 320, design's gate 2026-11-28: the doors and the 70 px control ran 51 px past the screen) the chevron goes
// and the one 44 px button opens the sheet (its Mute switch mutes); the M key mutes at every width.
const NARROW_DEFAULT = '(max-width:380px)';  // a host may set its own: control({narrow: '(max-width:519px)'}) (home bar, design 53516e2)
const GLYPH = '<svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round">'
  + '<path d="M2 8.3h3.6M2 10h3.6M2 11.7h3.6"/><path d="M5.6 7.6 10.2 4.6q.9-.5.9.5v9.8q0 1-.9.5L5.6 12.4z"/>'
  + '<path class="on" d="M13.6 7.4q1.5 2.6 0 5.2"/><path class="on" d="M15.9 5.6q2.6 4.4 0 8.8"/><path class="off" d="M3.2 16.8 16.8 3.2"/></svg>';
const CSS = `.mt-sound{position:relative;display:inline-flex;align-items:center;gap:6px;color:inherit;--mt-track:currentColor}
.mt-sound *{box-sizing:border-box}
.mt-sound-mute{display:inline-grid;place-items:center;width:32px;height:32px;padding:0;border:0;border-radius:50%;background:none;color:inherit;cursor:pointer}
.mt-sound-mute svg .off{display:none}.mt-sound.is-muted .mt-sound-mute svg .off{display:inline}.mt-sound.is-muted .mt-sound-mute svg .on{display:none}
.mt-sound-vol{-webkit-appearance:none;appearance:none;width:0;opacity:0;height:20px;margin:0;background:none;color:inherit;cursor:pointer;transition:width .12s ease-out,opacity .12s ease-out}
.mt-sound:hover .mt-sound-vol,.mt-sound:focus-within .mt-sound-vol{width:96px;opacity:1}
.mt-sound-vol::-webkit-slider-runnable-track{height:1px;background:currentColor}
.mt-sound-vol::-moz-range-track{height:1px;background:currentColor}
.mt-sound-vol::-webkit-slider-thumb{-webkit-appearance:none;width:10px;height:10px;margin-top:-4.5px;border-radius:50%;border:1px solid currentColor;background:transparent}
.mt-sound-vol::-moz-range-thumb{width:10px;height:10px;border-radius:50%;border:1px solid currentColor;background:transparent}
.mt-sound.is-muted .mt-sound-vol::-webkit-slider-runnable-track{opacity:.4}.mt-sound.is-muted .mt-sound-vol::-moz-range-track{opacity:.4}
.mt-sound-chev{display:none;width:20px;height:44px;padding:0;border:0;background:none;color:inherit;cursor:pointer}
.mt-sound-chev svg{display:block;margin:auto}
.mt-sound-sheet{position:absolute;top:calc(100% + 10px);right:0;z-index:60;width:min(300px,calc(100vw - 16px));padding:12px 14px;display:flex;flex-direction:column;gap:6px;
  background:var(--paper,var(--bg,#FAF7F0));color:var(--ink,#1B1A17);box-shadow:var(--shadow-sheet,0 12px 32px -12px rgba(0,0,0,.35));border:1px solid var(--line,rgba(0,0,0,.12));font:400 .84rem var(--mono,ui-monospace,monospace)}
.mt-sound-sheet[hidden]{display:none}
.mt-sound .mt-sound-sheet input.mt-sound-vol{display:block;width:100%;opacity:1;height:44px;min-height:44px}
.mt-sound-sw{display:flex;align-items:center;justify-content:space-between;min-height:44px;padding:0;border:0;background:none;color:inherit;font:inherit;cursor:pointer}
.mt-sound-sw i{position:relative;width:36px;height:18px;border:1px solid currentColor;border-radius:9px}
.mt-sound-sw i::after{content:"";position:absolute;top:3px;left:3px;width:10px;height:10px;border-radius:50%;background:currentColor;transition:transform .12s}
.mt-sound-sw[aria-checked="true"] i::after{transform:translateX(18px)}
.mt-sound :focus-visible{outline:2px solid var(--focus,currentColor);outline-offset:2px}
.mt-sound-note{position:absolute;top:calc(100% + 8px);right:0;z-index:61;display:flex;align-items:center;gap:10px;white-space:nowrap;padding:6px 6px 6px 12px;
  background:var(--paper,var(--bg,#FAF7F0));color:var(--ink,#1B1A17);border:1px solid var(--line,rgba(0,0,0,.12));box-shadow:var(--shadow-sheet,0 12px 32px -12px rgba(0,0,0,.35));font:400 .84rem var(--mono,ui-monospace,monospace)}
.mt-sound-note[hidden]{display:none}
.mt-sound-ask{position:absolute;z-index:1000;display:flex;align-items:center;gap:10px;white-space:nowrap;padding:6px 6px 6px 12px;
  background:var(--paper,var(--bg,#FAF7F0));color:var(--ink,#1B1A17);border:1px solid var(--line,rgba(0,0,0,.12));box-shadow:var(--shadow-sheet,0 12px 32px -12px rgba(0,0,0,.35));font:400 .84rem var(--mono,ui-monospace,monospace)}
.mt-sound-ask button{min-height:32px;padding:0 10px;border:1px solid currentColor;border-radius:16px;background:none;color:inherit;font:inherit;cursor:pointer}
@media (pointer:coarse){.mt-sound-ask button{min-height:44px}}
.mt-sound-ask.mt-sound-ask-in{position:static;display:inline-flex;margin:8px 0;scroll-margin:8px;max-width:100%;white-space:normal;box-shadow:none}
.mt-sound-note button{min-height:32px;padding:0 10px;border:1px solid currentColor;border-radius:16px;background:none;color:inherit;font:inherit;cursor:pointer}
@media (pointer:coarse){.mt-sound-note button{min-height:44px}}
@media (max-width:760px),(pointer:coarse){.mt-sound-mute{width:44px;height:44px}.mt-sound>.mt-sound-vol{display:none}.mt-sound-chev{display:block}}
.mt-sound.mt-sound-narrow{gap:0}.mt-sound.mt-sound-narrow .mt-sound-mute{width:44px;height:44px}.mt-sound.mt-sound-narrow>.mt-sound-vol{display:none}.mt-sound.mt-sound-narrow .mt-sound-chev{display:none}
@media (prefers-reduced-motion:reduce){.mt-sound *{transition:none!important}}`;
function style() {
  if (document.getElementById('mt-sound-css')) return;
  const st = document.createElement('style'); st.id = 'mt-sound-css'; st.textContent = CSS; (document.head || document.documentElement).append(st);
}
S.control = (opts = {}) => {
  style();
  const labels = opts.labels || null, TL = (k, v) => T(k, v, labels);
  const NARROW = typeof matchMedia === 'function' ? matchMedia(opts.narrow || NARROW_DEFAULT) : null;  // one 44 px button at this width and under
  const el = (tag, cls, attrs) => { const e = document.createElement(tag); if (cls) e.className = cls; for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v); return e; };
  const wrap = el('div', 'mt-sound');
  const rng = () => { const r = el('input', 'mt-sound-vol', { type: 'range', min: '0', max: '1', step: '0.05', 'aria-label': TL('sound.volume.aria') }); r.addEventListener('input', () => S.setVolume(r.value)); return r; };
  const r1 = rng(), btn = el('button', 'mt-sound-mute', { type: 'button' }); btn.innerHTML = GLYPH;
  const chev = el('button', 'mt-sound-chev', { type: 'button', 'aria-label': TL('sound.settings.aria'), 'aria-expanded': 'false' });
  chev.innerHTML = '<svg viewBox="0 0 10 6" width="10" height="6" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.1"><path d="M1 1l4 4 4-4"/></svg>';
  const sheet = el('div', 'mt-sound-sheet', { role: 'dialog', 'aria-label': TL('sound.sheet.aria') }); sheet.hidden = true;
  const r2 = rng(), sw = el('button', 'mt-sound-sw', { type: 'button', role: 'switch' });
  const swl = el('span'); swl.textContent = TL('sound.sheet.mute'); sw.append(swl, el('i', null, { 'aria-hidden': 'true' }));
  sw.addEventListener('click', () => S.toggle());
  const lab = el('span'); lab.textContent = TL('sound.sheet.volume');
  sheet.append(lab, r2, sw);
  const narrow = () => !!(NARROW && NARROW.matches);  // one button: a tap opens the sheet
  const mark = () => wrap.classList.toggle('mt-sound-narrow', narrow());  // the narrow layout follows the same query
  const open = on => { sheet.hidden = !on; chev.setAttribute('aria-expanded', String(on)); if (narrow()) btn.setAttribute('aria-expanded', String(on)); if (on) r2.focus(); };
  let pressT = 0, longDone = false;
  btn.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse') return; longDone = false; clearTimeout(pressT); pressT = setTimeout(() => { longDone = true; open(true); }, 500); });
  for (const k of ['pointerup', 'pointercancel', 'pointerleave']) btn.addEventListener(k, () => clearTimeout(pressT));
  btn.addEventListener('contextmenu', e => { if (longDone) e.preventDefault(); });
  btn.addEventListener('click', e => { if (longDone) { longDone = false; e.preventDefault(); return; } if (narrow()) open(sheet.hidden); else S.toggle(); });
  chev.addEventListener('click', () => open(sheet.hidden));
  document.addEventListener('pointerdown', e => { if (!sheet.hidden && !wrap.contains(e.target)) open(false); });
  wrap.addEventListener('keydown', e => { if (e.key === 'Escape' && !sheet.hidden) { e.stopPropagation(); open(false); (narrow() ? btn : chev).focus(); } });
  const note = el('div', 'mt-sound-note', { role: 'status' }); note.hidden = true;
  const noteTxt = el('span'); noteTxt.textContent = TL('sound.note.off');
  const noteBtn = el('button', null, { type: 'button' }); noteBtn.textContent = TL('sound.note.turn_on');
  noteBtn.addEventListener('click', () => { S.setMuted(false); note.hidden = true; });
  note.append(noteTxt, noteBtn);
  let noteT = 0;
  wrap._nudge = () => { note.hidden = false; clearTimeout(noteT); noteT = setTimeout(() => { note.hidden = true; }, 6000); };
  wrap._sync = () => {
    if (!muted) note.hidden = true;
    wrap.classList.toggle('is-muted', muted);
    if (narrow()) { btn.setAttribute('aria-label', muted ? TL('sound.mute.narrow_off_aria') : TL('sound.mute.narrow_on_aria')); btn.setAttribute('aria-haspopup', 'dialog'); btn.setAttribute('aria-expanded', String(!sheet.hidden)); }
    else { btn.setAttribute('aria-label', muted ? TL('sound.mute.off_aria') : TL('sound.mute.on_aria')); btn.removeAttribute('aria-haspopup'); btn.removeAttribute('aria-expanded'); }
    btn.title = muted ? TL('sound.mute.off_title') : TL('sound.mute.on_title');
    const pct = Math.round(vol * 100), vt = muted ? TL('sound.volume.valuetext_muted', { pct }) : TL('sound.volume.valuetext', { pct });
    for (const r of [r1, r2]) { r.value = String(vol); r.setAttribute('aria-valuetext', vt); }
    sw.setAttribute('aria-checked', String(muted));
  };
  if (NARROW) { const re = () => { mark(); if (!narrow() && !sheet.hidden) open(false); wrap._sync(); }; NARROW.addEventListener ? NARROW.addEventListener('change', re) : NARROW.addListener(re); }
  wrap.append(r1, btn, chev, sheet, note); mark(); wrap._sync(); controls.add(wrap);
  return wrap;
};
// ---- ask (director via the course, 2026-11-29; the owner: the sound state "gets lost"): a Play pressed while the visitor
// has muted the site never plays silently. Beside the button that was pressed, "Sound is off" with "Turn on": turning on
// unmutes and the press goes through; Escape, a click elsewhere or 8 s leave it muted and nothing plays.
// S.ask(button) -> Promise<bool>: true at once when sound is on, else when the visitor turns it on (a host's own Play:
// `if (await MTSound.ask(btn)) play()`). The studio's players need no call: a press on a [data-sm-play] or [data-mt-play]
// button that is not already playing (aria-pressed is not "true") goes through ask() first.
// Where the box goes (design's practice gate 2026-12-03, P2-7: under the first answer it covered the answers), for a host
// whose button sits among other controls; focus returns to the button either way. Without either, under the button.
// - opts.slot (an element): the box is put inside it, in the page's flow (it floats over nothing, so it covers nothing;
//   what follows the slot moves down while it shows, so a host puts the slot where nothing under a finger moves);
// - opts.anchor (an element): over the page, inside that element's box at its top-right corner 8 px in, kept inside
//   the window (for an anchor whose corner holds nothing the reader needs).
let askEl = null, askDone = null;
const askClose = ok => { if (!askEl) return; const el = askEl, done = askDone; askEl = askDone = null; el.remove(); done && done(ok); };
S.ask = (button, opts = {}) => {
  if (!muted) return Promise.resolve(true);
  askClose(false);
  style();
  const labels = opts.labels || null, TL = (k, v) => T(k, v, labels);
  const box = document.createElement('div'); box.className = 'mt-sound-ask'; box.setAttribute('role', 'alertdialog'); box.setAttribute('aria-live', 'assertive');
  const t = document.createElement('span'); t.textContent = TL('sound.note.off'); t.id = 'mt-sound-ask-t' + Math.floor(Math.random() * 1e6); box.setAttribute('aria-labelledby', t.id);
  const b = document.createElement('button'); b.type = 'button'; b.textContent = TL('sound.note.turn_on');
  box.append(t, b);
  return new Promise(res => {
    askEl = box; askDone = res;
    b.addEventListener('click', e => { e.stopPropagation(); S.setMuted(false); askClose(true); if (button && button.focus) button.focus({ preventScroll: true }); });
    box.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); askClose(false); if (button && button.focus) button.focus({ preventScroll: true }); } });
    const slot = opts.slot && opts.slot.append ? opts.slot : null;
    if (slot) { box.classList.add('mt-sound-ask-in'); slot.append(box); } else document.body.append(box);
    const anchor = opts.anchor && opts.anchor.getBoundingClientRect ? opts.anchor : null;
    const place = () => {  // under the button (above it when there is no room), inside the window
      if (!box.isConnected || slot) return;
      if (anchor) {  // inside the anchor, top-right, 8 px in; the window wins where the two disagree
        const a = anchor.getBoundingClientRect(), aw = box.offsetWidth, ah = box.offsetHeight;
        box.style.left = `${Math.round(scrollX + Math.max(8, Math.min(a.right - 8 - aw, innerWidth - aw - 8)))}px`;
        box.style.top = `${Math.round(scrollY + Math.max(8, Math.min(a.top + 8, innerHeight - ah - 8)))}px`;
        return;
      }
      const r = button && button.getBoundingClientRect ? button.getBoundingClientRect() : { left: innerWidth / 2, right: innerWidth / 2, top: innerHeight / 2, bottom: innerHeight / 2 };
      const w = box.offsetWidth, hgt = box.offsetHeight, below = r.bottom + 8 + hgt <= innerHeight;
      box.style.left = `${Math.round(scrollX + Math.min(Math.max(8, (r.left + r.right) / 2 - w / 2), innerWidth - w - 8))}px`;
      box.style.top = `${Math.round(scrollY + (below ? r.bottom + 8 : r.top - 8 - hgt))}px`;
    };
    // in a slot, after the host's own changes of the same press have laid out: brought into view with the least scroll
    // when the flow put it outside the window (a 320 x 640 phone)
    const reveal = () => { if (!slot || askEl !== box) return; const r = box.getBoundingClientRect();
      if (r.top < 8 || r.bottom > innerHeight - 8) box.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); };
    place(); requestAnimationFrame(() => { place(); reveal(); });
    b.focus({ preventScroll: true });
    const off = e => { if (askEl === box && !box.contains(e.target)) askClose(false); };
    setTimeout(() => document.addEventListener('pointerdown', off, { capture: true }), 0);
    const T8 = setTimeout(() => { if (askEl === box) askClose(false); }, 8000);
    const unmuted = () => { if (askEl === box && !muted) askClose(true); };  // turned on another way (the bar, the M key)
    subs.add(unmuted);
    const stop = () => { document.removeEventListener('pointerdown', off, { capture: true }); clearTimeout(T8); subs.delete(unmuted); };
    const was = askDone; askDone = ok => { stop(); was(ok); };
  });
};
document.addEventListener('click', e => {
  const btn = e.target && e.target.closest && e.target.closest('[data-sm-play],[data-mt-play]');
  if (!btn || !muted || btn._mtAsk || btn.getAttribute('aria-pressed') === 'true' || btn.disabled) return;
  e.preventDefault(); e.stopImmediatePropagation();
  S.ask(btn).then(ok => { if (ok) { btn._mtAsk = true; try { btn.click(); } finally { btn._mtAsk = false; } } });
}, true);
window.MTSound = S;
})();

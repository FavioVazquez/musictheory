/* ReadingPractice (practice/1): the reading-practice panel (owner via the director, 2026-11-29; spec
   handoff/plans/reading-practice-tool-spec.md, interfaces handoff/plans/practice-interfaces.md). It joins the parts:
   MTPractice (practice-core.js: the staff, scoring), MTPracticeLevels (levels and items), MTPracticeInput (answer
   rows, keys, MIDI), MTTap (rhythm sessions) and MTSound (the page's sound bus). Mounted like every module:
     new StudioModules.ReadingPractice(el, {level: 'treble-N1', modes?: ['notes'], base?: 'studio-modules/'})
   A page link #practice=<level id> opens that level. Progress stays in this browser (localStorage 'mt-practice/1');
   nothing is sent anywhere. The MIDI keyboard is asked for only when its button is pressed; with the site muted the
   first answer asks once to turn sound on (MTSound.ask) and practice goes on either way. The look is neutral until
   design's concept call. */
(function () {
'use strict';
const SCRIPT = document.currentScript && document.currentScript.src;
const DIR = SCRIPT ? SCRIPT.replace(/[^/]*$/, '') : '';
const P = window.MTPractice, L = window.MTPracticeLevels, I = window.MTPracticeInput, TAP = window.MTTap;
const T = (k, v) => (window.MT_I18N ? MT_I18N.t(k, v) : k);
const TN = (k, n, v) => (window.MT_I18N && MT_I18N.tn ? MT_I18N.tn(k, n, v) : T(k + (n === 1 ? '.one' : '.other'), v));
const LANG = () => (window.MT_I18N && MT_I18N.lang ? MT_I18N.lang() : (String(document.documentElement.lang || 'en').startsWith('es') ? 'es' : 'en'));
const KEY = 'mt-practice/1';
const h = (tag, attrs, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') e.className = v; else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) e.append(k.nodeType ? k : document.createTextNode(String(k)));
  return e;
};
const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } };
const save = s => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* private mode */ } };
const levelNum = id => +((/-[NKR](\d)$/.exec(id) || [])[1] || 0);
// the piano (design QA on f0fe87c, P2-3): the level's range only, each white key 24 to 44 px wide, in rows when the
// range is wider than the box (cut between E and F or B and C, so no black key is split); the grand staff a bass row and
// a treble row. Rows run low to high, top to bottom.
const isBlack = m => [1, 3, 6, 8, 10].includes(((m % 12) + 12) % 12);
const KEY_MIN = 24, KEY_MAX = 44;
const whitesOf = r => { const w = []; for (let m = r.lo; m <= r.hi; m++) if (!isBlack(m)) w.push(m); return w; };
function splitRow(r, most) {
  const ws = whitesOf(r);
  if (ws.length <= most) return [r];
  const target = Math.ceil(ws.length / Math.ceil(ws.length / most)), out = [];
  let s = 0;
  while (ws.length - s > most) {
    let cut = -1;
    for (let j = s + 1; j <= Math.min(ws.length - 1, s + most); j++) {
      const pc = ws[j] % 12;
      if ((pc === 0 || pc === 5) && (cut < 0 || Math.abs(j - s - target) < Math.abs(cut - s - target))) cut = j;
    }
    if (cut < 0) cut = s + most;
    out.push({ lo: ws[s], hi: ws[cut - 1] }); s = cut;
  }
  out.push({ lo: ws[s], hi: ws[ws.length - 1] });
  return out;
}
const midiOk = () => typeof navigator !== 'undefined' && typeof navigator.requestMIDIAccess === 'function';
const fineHover = () => typeof matchMedia === 'function' && matchMedia('(hover: hover) and (pointer: fine)').matches;

class ReadingPractice {
  constructor(el, spec = {}, opts = {}) {
    this.el = el; this.spec = spec; this.opts = opts;
    this.base = spec.base || DIR;
    this.store = Object.assign({ v: 1, levels: {} }, load());
    this.modes = spec.modes || ['notes', 'keys', 'rhythm'];
    this._build();
    this.ready = this._assets().then(() => { this.setLevel(this._initialLevel(), false); if (this._hashLevel()) this._show(true); });
    // a #practice=<id> link opens that level and brings the panel into view (interfaces section 6)
    addEventListener('hashchange', () => { const id = this._hashLevel(); if (!id) return; if (id !== this.levelId) this.setLevel(id); this._show(); });
    // also when the link names the address's own hash (the level already open, or a level the menu picked): no
    // hashchange comes then, so the click itself brings the panel back (design QA on f0fe87c, P2-8)
    document.addEventListener('click', e => {
      const a = e.target && e.target.closest && e.target.closest('a[href*="#practice="]');
      if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const u = new URL(a.getAttribute('href'), location.href), m = /[#&]practice=([\w-]+)/.exec(u.hash);
      if (!m || !this._known(m[1]) || u.origin + u.pathname !== location.origin + location.pathname || u.hash !== location.hash) return;
      e.preventDefault();
      if (m[1] !== this.levelId) this.setLevel(m[1]);
      this._show();
    });
    // the piano's rows follow the box's width (a phone turned, a window resized), between answers
    if (typeof ResizeObserver === 'function') new ResizeObserver(() => {
      if (this.item && this.level && this.level.mode === 'notes' && this.store.answer === 'piano' && !this.locked && this._pianoSig !== this._pianoLayout().sig) this._answerRow();
    }).observe(this.answers);
    // the tap marks sit on the drawn bar: placed again when its width changes
    if (typeof ResizeObserver === 'function') new ResizeObserver(() => { if (this.bar && this.level && this.level.mode === 'rhythm') this._drawTaps(); }).observe(this.barBox);
  }
  _show(onLoad) {
    // on the page's first load, at once (and again once the page has loaded, in case something above it settled)
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, go = smooth => this.el.scrollIntoView({ block: 'start', behavior: smooth && !reduce ? 'smooth' : 'auto' });
    go(!onLoad);
    if (onLoad && document.readyState !== 'complete') addEventListener('load', () => setTimeout(() => go(false), 60), { once: true });
  }
  // ---- data
  async _assets() {
    const get = async f => { const r = await fetch(this.base + f); if (!r.ok) throw new Error(f); return r.json(); };
    this.glyphs = this.spec.glyphs || await get('practice-glyphs.json');
    this._rhythms = null;
  }
  async _rhythmData() { if (!this._rhythms) { const r = await fetch(this.base + 'practice-rhythms.json'); this._rhythms = await r.json(); } return this._rhythms; }
  _hashLevel() { const m = /[#&]practice=([\w-]+)/.exec(location.hash); return m && this._known(m[1]) ? m[1] : null; }
  _known(id) { try { return this.modes.includes(L.level(id).mode); } catch (e) { return false; } }
  _initialLevel() {
    return this._hashLevel() || (this._known(this.spec.level) && this.spec.level) || (this._known(this.store.last) && this.store.last) || L.LEVELS.find(x => this.modes.includes(x.mode)).id;
  }
  _lv() { const s = this.store.levels[this.levelId] || (this.store.levels[this.levelId] = { hist: [], best: 0, streak: 0 }); return s; }
  stats() {
    const s = this._lv(), pr = L.progressOf(this.levelId, s.hist);
    return Object.assign({}, pr, { tried: s.hist.length, right: s.hist.filter(x => x.ok).length, streak: s.streak || 0, best: s.best || 0 });
  }
  // ---- the frame
  _build() {
    const el = this.el; el.classList.add('pr'); el.replaceChildren();
    this.levelSel = h('select', { class: 'pr-level', onchange: () => this.setLevel(this.levelSel.value) });
    for (const mode of this.modes) {
      const g = h('optgroup', { label: T(`practice.mode.${mode}`) });
      for (const x of L.LEVELS.filter(x => x.mode === mode)) g.append(h('option', { value: x.id }, T(x.label_key)));
      this.levelSel.append(g);
    }
    this.desc = h('p', { class: 'pr-desc' });
    this.staffbox = h('div', { class: 'pr-staffbox', role: 'img', tabindex: '0', 'aria-label': T('practice.staff_aria') });
    this.q = h('p', { class: 'pr-q' });
    this.answers = h('div', { class: 'pr-answerbox' });
    this.say = h('p', { class: 'pr-say', 'aria-live': 'polite' });
    this.next = h('button', { type: 'button', class: 'pr-next pr-target', disabled: true, onclick: () => this.newItem() }, T('practice.btn.next'));
    this.kindBtn = h('button', { type: 'button', class: 'pr-kind pr-target', onclick: () => this._toggleKind() });
    this.midiBtn = h('button', { type: 'button', class: 'pr-midi pr-target', onclick: () => this._midi() }, T('practice.btn.midi'));
    this.speedSel = h('select', { class: 'pr-speed', 'aria-label': T('practice.speed.aria'), onchange: () => { this.store.speed = +this.speedSel.value; save(this.store); this._arm(); } },
      ...[0, 6, 4, 2.5].map(s => h('option', { value: String(s) }, s ? T('practice.speed.secs', { secs: window.MT_I18N && MT_I18N.num ? MT_I18N.num(s) : s }) : T('practice.speed.off'))));
    this.speedSel.value = String(this.store.speed || 0);
    // Hear and name (design QA on f0fe87c, P2-5): the mode is a switch that says its state (aria-pressed, read from the
    // store, so also after a reload); replaying the note is its own button beside the box
    this.hearBtn = h('button', { type: 'button', class: 'pr-hear pr-target', 'aria-pressed': String(!!this.store.hear), onclick: () => this._toggleHear() }, T('practice.hear.mode'));
    this.replayBtn = h('button', { type: 'button', class: 'pr-replay pr-target', onclick: () => { if (this.item && this.item.note) { this._hush(); this._sound(this.item.note, null, true); } } }, T('practice.hear.again'));
    this.hearRow = h('div', { class: 'pr-row pr-hearrow' }, this.replayBtn);
    this.hearDesc = h('p', { class: 'pr-heardesc' }, T('practice.hear.describe'));
    // the computer keyboard, said where there is one (P2-4)
    this.kbdHint = h('p', { class: 'pr-kbdhint' }, T('practice.answer.keyboard'));
    // the sound-off box's place (design QA on f0fe87c, P2-7): in the panel's flow under the answer line (studio's
    // MTSound.ask slot, 09e8515), so it covers nothing, nothing above it moves, and it is seen wherever the page is
    // scrolled (under the head it could sit above the window: studio, 2026-12-03)
    this.askSlot = h('div', { class: 'pr-askslot' });
    this.count = h('p', { class: 'pr-count' });
    this.dots = h('div', { class: 'pr-dots', 'aria-hidden': 'true' });
    this.readyEl = h('p', { class: 'pr-ready', hidden: true }, T('practice.ready'));
    this.resetBtn = h('button', { type: 'button', class: 'pr-reset pr-target', onclick: () => this.reset() }, T('practice.btn.reset'));
    // rhythm
    this.barBox = h('div', { class: 'pr-bar', role: 'img', 'aria-label': T('practice.staff_aria_rhythm') });
    this.marks = h('div', { class: 'pr-marks' });
    // the tapping, made plain (owner, 2026-12-04: "it should be more clear what you have to do ... I didn't see when I
    // tapped what was happening"): what to do, said before Start; the beat numbers lit with each click (so the count-in
    // is seen with the sound off too); a line that runs through the bar; at each tap a mark on the bar where it fell,
    // tied to its note and labelled on time, early or late; at the end every note's mark and a summary
    this.howEl = h('p', { class: 'pr-rhythmhow' });
    this.beatsEl = h('div', { class: 'pr-beats', 'aria-hidden': 'true' });
    this.tapLayer = h('div', { class: 'pr-taplayer', 'aria-hidden': 'true' });
    this.tapLive = h('p', { class: 'pr-taplive', 'aria-hidden': 'true' });
    this._taps = [];
    this.tempoSel = h('select', { class: 'pr-tempo', 'aria-label': T('practice.rhythm.tempo_aria') }, ...[60, 80, 100].map(b => h('option', { value: String(b) }, String(b))));
    this.tempoSel.value = String(this.store.tempo || 80);
    this.tempoSel.addEventListener('change', () => { this.store.tempo = +this.tempoSel.value; save(this.store); });
    this.startBtn = h('button', { type: 'button', class: 'pr-start pr-target', onclick: () => this.startRhythm() }, T('practice.btn.start'));
    this.padBtn = h('button', { type: 'button', class: 'pr-tappad pr-target', 'aria-label': T('practice.rhythm.pad_aria'), onclick: () => this.tapRhythm() }, T('practice.btn.tap'));
    this.rhythmRow = h('div', { class: 'pr-row pr-rhythmrow' }, h('label', { class: 'pr-lab' }, T('practice.rhythm.tempo'), ' ', this.tempoSel), this.startBtn, this.padBtn);
    // the timing check, once per device (spec 1.3): tap with 8 clicks; the median delay is taken off every later tap
    this.latBtn = h('button', { type: 'button', class: 'pr-latgo pr-target', onclick: () => this._latRun() }, T('practice.latency.prompt'));
    this.latSkipBtn = h('button', { type: 'button', class: 'pr-latskip pr-target', onclick: () => { this.store.latSkip = true; save(this.store); this._latView(); } }, T('practice.latency.skip'));
    this.latWhy = h('span', { class: 'pr-latwhy' }, ' ', T('practice.latency.why'));
    this.latMsg = h('p', { class: 'pr-latmsg', role: 'status' });   // announced; the answer's result stays the panel's aria-live line
    this.latBox = h('div', { class: 'pr-lat', role: 'group', 'aria-label': T('practice.latency.title') },
      h('p', { class: 'pr-lattitle' }, h('strong', null, T('practice.latency.title')), this.latWhy), h('div', { class: 'pr-row' }, this.latBtn, this.latSkipBtn), this.latMsg);
    this.noteRow = h('div', { class: 'pr-row pr-tools' }, this.kindBtn, this.midiBtn, h('label', { class: 'pr-lab' }, T('practice.speed.label'), ' ', this.speedSel), this.hearBtn);
    el.append(
      h('div', { class: 'pr-head' }, h('h3', { class: 'pr-title' }, T('practice.title')), h('label', { class: 'pr-lab' }, T('practice.ui.level_label'), ' ', this.levelSel)),
      this.desc, this.staffbox, this.hearRow, this.howEl, this.barBox, this.beatsEl, this.tapLive, this.marks, this.q, this.answers, this.kbdHint, this.rhythmRow, this.latBox,
      h('div', { class: 'pr-row' }, this.say, this.next), this.askSlot, h('div', { class: 'pr-row pr-progress' }, this.count, this.dots), this.readyEl,
      this.noteRow, h('p', { class: 'pr-foot' }, h('span', null, T('practice.ui.storage')), ' ', this.resetBtn));
    el.addEventListener('keydown', e => this._key(e));
  }
  // ---- levels and items
  setLevel(id, link = true) {
    if (!this._known(id)) return;
    this._stopSession();
    this.levelId = id; this.level = L.level(id); this.store.last = id; save(this.store);
    this.levelSel.value = id;
    this.desc.textContent = T(this.level.describe_key);
    this.el.dataset.mode = this.level.mode;
    if (link && this.spec.link !== false) history.replaceState(null, '', '#practice=' + id);
    return this.newItem();
  }
  newItem() {
    clearTimeout(this._adv); clearTimeout(this._timer);
    // the reader's focus, when it was in the panel on a control this item rebuilds or disables (design QA on f0fe87c,
    // P2-4: the answer row is new every item, and Next is disabled), comes back to the same answer, else to the box
    const was = document.activeElement, keep = was && was !== this.el && this.el.contains(was) && !/^(SELECT|INPUT|TEXTAREA)$/.test(was.tagName) ? was : null;
    this.locked = false; this.next.disabled = true; this.say.textContent = '';
    this.marks.replaceChildren();
    const mode = this.level.mode, hist = this._lv().hist;
    this.staffbox.hidden = mode === 'rhythm'; this.barBox.hidden = mode !== 'rhythm'; this.rhythmRow.hidden = mode !== 'rhythm';
    this.noteRow.hidden = mode === 'rhythm'; this.answers.hidden = mode === 'rhythm';
    for (const x of [this.howEl, this.beatsEl, this.tapLive]) x.hidden = mode !== 'rhythm';
    this.q.hidden = false;
    for (const b of [this.kindBtn, this.hearBtn]) b.hidden = mode !== 'notes';  // piano and Hear and name answer notes only
    this.midiBtn.hidden = mode === 'keys' || !midiOk();   // no MIDI button where the browser has no Web MIDI (Safari, iOS)
    this.kbdHint.hidden = mode !== 'notes' || !fineHover();
    this._latView();
    if (mode === 'rhythm') { this._hearView(); return this._newBar().then(r => { this._refocus(keep, this.startBtn); return r; }); }
    this.item = mode === 'keys' ? L.keyItem(this.levelId, hist, Math.random) : L.noteItem(this.levelId, hist, Math.random);
    const it = this.item;
    this.staffbox.innerHTML = P.staffSvg(this.glyphs, { clef: it.clef, note: mode === 'keys' ? null : it.note, fifths: it.fifths || 0, space: 14, grand: !!it.grand });
    this.staffbox.append(this.hearDesc);
    this._hearView();
    this.q.textContent = T(mode === 'keys' ? `practice.q.${it.mode}` : 'practice.q.note');
    this._answerRow();
    this._refocus(keep, this.staffbox);
    this._counts();
    if (mode === 'notes') this._pianoBuf(P.midi(it.note));      // fetched while the reader reads, so the answer sounds at once
    // by ear, the last answer's note stops before the new one sounds (P2-5: the two rang together as a chord)
    if (this.store.hear && mode === 'notes') { this._hush(); this._sound(it.note, null, true); }
    this._arm();
    return it;
  }
  _refocus(was, fallback) {
    if (!was || (was.isConnected && !was.disabled)) return;
    const d = was.dataset || {}, sel = d.step ? `[data-step="${d.step}"]` : d.midi ? `[data-midi="${d.midi}"]` : d.fifths ? `[data-fifths="${d.fifths}"]` : null;
    const same = sel && this.answers.querySelector('button' + sel);
    (same || fallback).focus({ preventScroll: true });
  }
  _hearView() {
    const on = !!this.store.hear && !!this.level && this.level.mode === 'notes';
    this.hearBtn.setAttribute('aria-pressed', String(!!this.store.hear));
    this.hearRow.hidden = !on;
    this.staffbox.classList.toggle('pr-hidden-staff', on);
    this.staffbox.setAttribute('aria-label', on ? T('practice.hear.describe') : T(this.level && this.level.mode === 'keys' ? 'practice.staff_aria_keys' : 'practice.staff_aria'));
  }
  // the level's piano: its notes' range (N4 and N5 one key wider each side, for their sharps and flats), white keys at
  // both ends, cut into rows that fit the box; sig tells a resize when the drawing must change
  _pianoLayout() {
    const lv = this.levelId.split('-')[1], rl = /N[45]/.test(lv) ? 'N3' : lv, wide = /N[45]/.test(lv) ? 1 : 0;
    const clefs = this.level.clef === 'grand' ? ['bass', 'treble'] : [this.level.clef];
    const avail = Math.max(KEY_MIN * 8, Math.floor(this.answers.clientWidth || this.el.clientWidth || 320));
    const rows = [];
    for (const c of clefs) {
      const ms = P.levelNotes(c, rl).map(n => P.midi(n));
      let lo = Math.min(...ms) - wide, hi = Math.max(...ms) + wide;
      if (isBlack(lo)) lo -= 1; if (isBlack(hi)) hi += 1;
      rows.push(...splitRow({ lo, hi }, Math.floor(avail / KEY_MIN)));
    }
    const most = Math.max(...rows.map(r => whitesOf(r).length));
    const kw = Math.max(KEY_MIN, Math.min(KEY_MAX, Math.floor(avail / most))), bw = Math.max(KEY_MIN, Math.round(kw * 0.62));
    return { rows, kw, bw, sig: rows.map(r => r.lo + '-' + r.hi).join(',') + '@' + kw };
  }
  _answerRow() {
    const it = this.item, mode = this.level.mode, onAnswer = a => this.answer(a);
    let row;
    if (mode === 'keys') row = I.answerRow('keys', { lang: LANG(), T, mode: it.mode, onAnswer });
    else {
      const kind = this.store.answer === 'piano' ? 'piano' : 'letters';
      const need = { accidental: levelNum(this.levelId) >= 4 }, names = this.store.names;   // P2-6: the ES letters choice sticks
      if (kind === 'piano') {
        const pl = this._pianoLayout(); this._pianoSig = pl.sig;
        row = I.answerRow('piano', { lang: LANG(), T, rows: pl.rows, kw: pl.kw, bw: pl.bw, fifths: it.fifths || 0, names, onAnswer });
      } else row = I.answerRow('letters', { lang: LANG(), T, need, names, onAnswer, onNames: n => { this.store.names = n; save(this.store); } });
      this.kindBtn.textContent = T(kind === 'piano' ? 'practice.answer.letters' : 'practice.answer.piano');
    }
    this.answers.replaceChildren(row);
  }
  _toggleKind() { this.store.answer = this.store.answer === 'piano' ? 'letters' : 'piano'; save(this.store); if (this.item && this.level.mode === 'notes') this._answerRow(); }
  _arm() {
    clearTimeout(this._timer);
    const s = +(this.store.speed || 0); if (!s || !this.item || this.level.mode === 'rhythm' || this.locked) return;
    this._timer = setTimeout(() => this._timeout(), s * 1000);
  }
  // ---- answering
  // the octave is named only when it counts (N2 on), for the right note and the reader's alike (design QA P3-4)
  _name(n, oct) { return I.noteName(oct ? n : Object.assign({}, n, { oct: undefined }), { lang: LANG(), T }); }
  answer(a, src) {
    if (this.locked || !this.item || this.level.mode === 'rhythm') return;
    const it = this.item, keys = this.level.mode === 'keys';
    if (!keys && a.midi != null) a = Object.assign(I.midiToNote(a.midi, it.fifths || 0, it.note), { midi: a.midi });
    const octave = !keys && a.oct != null && levelNum(this.levelId) >= 2;
    const ok = L.isRight(it, a, { octave });
    this._record(ok);
    this.locked = true; clearTimeout(this._timer);
    const rightName = keys ? I.keyName(it.fifths, it.mode, { lang: LANG(), T }) : this._name(it.note, octave);
    const yours = keys ? I.keyName(a.fifths, a.mode || it.mode, { lang: LANG(), T }) : this._name(a, octave);
    this._mark(a, ok);
    if (!keys) this._sound(it.note, ok ? null : a);
    if (ok) {
      this.say.textContent = T('practice.fb.right', { name: rightName });
      this._adv = setTimeout(() => this.newItem(), 700);
    } else {
      this.say.textContent = T('practice.fb.wrong', { right: rightName, yours });
      this.next.disabled = false;
    }
    this._counts();
  }
  _timeout() {
    if (this.locked || !this.item) return;
    this._record(false); this.locked = true;
    const keys = this.level.mode === 'keys';
    this.say.textContent = T('practice.fb.timeout', { right: keys ? I.keyName(this.item.fifths, this.item.mode, { lang: LANG(), T }) : this._name(this.item.note, levelNum(this.levelId) >= 2) });
    this._mark(null, false); this.next.disabled = false; this._counts();
  }
  _record(ok) {
    const s = this._lv();
    s.hist.push({ item: this.item, note: this.item.note, ok }); if (s.hist.length > 200) s.hist.splice(0, s.hist.length - 200);
    s.streak = ok ? (s.streak || 0) + 1 : 0; s.best = Math.max(s.best || 0, s.streak);
    save(this.store);
  }
  _mark(a, ok) {
    const it = this.item, keys = this.level.mode === 'keys';
    for (const b of this.answers.querySelectorAll('button')) {
      const isRight = keys ? +b.dataset.fifths === it.fifths && (!b.dataset.mode || b.dataset.mode === it.mode)
        : b.dataset.step ? b.dataset.step === it.note.step : b.dataset.midi ? +b.dataset.midi === P.midi(it.note) : false;
      const isYours = a && (keys ? +b.dataset.fifths === a.fifths : b.dataset.step ? b.dataset.step === a.step : b.dataset.midi ? +b.dataset.midi === (a.midi ?? P.midi(a)) : false);
      b.classList.toggle('pr-right', !!isRight && !ok);
      b.classList.toggle('pr-ok', !!isRight && ok);
      b.classList.toggle('pr-wrong', !!isYours && !isRight);
    }
  }
  _counts() {
    const st = this.stats(), n = st.last20Tried || Math.min(20, st.tried);
    this.count.textContent = [T('practice.count.right', { right: st.last20Right, n }), T('practice.count.streak', { n: st.streak }), T('practice.count.best', { n: st.best })].join(' · ');
    this.count.hidden = !st.tried;   // nothing to count before the first answer at this level (no "0 of the last 0")
    const last = this._lv().hist.slice(-20);
    this.dots.replaceChildren(...last.map(x => h('i', { class: x.ok ? 'ok' : 'no' })));
    this.readyEl.hidden = !st.ready;
  }
  reset() {
    if (!confirm(T('practice.reset.confirm'))) return;
    this.store = { v: 1, levels: {}, last: this.levelId, speed: this.store.speed, answer: this.store.answer, tempo: this.store.tempo };
    save(this.store);
    this.newItem(); this.say.textContent = T('practice.reset.done');
  }
  // ---- keys, MIDI, hearing
  _key(e) {
    if (e.target && /^(SELECT|INPUT|TEXTAREA)$/.test(e.target.tagName)) return;
    if (this.level && this.level.mode === 'rhythm') {
      // while a bar or the timing check runs, Space and Enter tap; otherwise they press the focused button (Start)
      const live = x => !!x && (x.state === 'counting' || x.state === 'tapping');
      if ((e.key === ' ' || e.key === 'Enter') && (live(this.session) || live(this.latSession))) { e.preventDefault(); this.tapRhythm(); return; }
      // after a result, Enter or Space brings the next bar (design QA on f0fe87c, P1-1), unless a button has the focus
      // (Start taps the same bar again, Next brings the next one: each answers its own key)
      if ((e.key === ' ' || e.key === 'Enter') && !this.next.disabled && !(e.target && /^(BUTTON|A)$/.test(e.target.tagName))) { e.preventDefault(); this.newItem(); }
      return;
    }
    if ((e.key === 'Enter' || e.key === ' ') && !this.next.disabled) { e.preventDefault(); this.newItem(); return; }
    if (this.level && this.level.mode === 'notes') {
      const a = I.keyToAnswer(e, { lang: LANG(), need: { accidental: levelNum(this.levelId) >= 4 } });
      if (a) { e.preventDefault(); this.answer(a); }
    }
  }
  _midi() {
    if (!this._midiIn) this._midiIn = I.midiInput(m => { if (this.level.mode === 'rhythm') this.tapRhythm(); else if (this.level.mode === 'notes') this.answer({ midi: m }); });
    this._midiIn.start().then(() => { this.say.textContent = T('practice.midi.on'); }, () => { this.say.textContent = T('practice.midi.failed'); });
  }
  _toggleHear() {
    this.store.hear = !this.store.hear; save(this.store);
    this._hearView();
    if (this.store.hear && this.item && this.level.mode === 'notes') { this._hush(); this._sound(this.item.note, null, true); }
  }
  // ---- sound: a soft plucked tone through the bus (the course's sampled piano when the module package exposes it);
  // muted, the first answer asks once (MTSound.ask) and practice goes on either way
  _sound(note, also, force) {
    const S = window.MTSound; if (!S || !note) return;
    // the reader's wrong answer sounds too, in the octave nearest the written note when it was named without one
    const near = a => { if (typeof a.oct === 'number') return P.midi(a); const m0 = P.midi(note), pc = P.midi(Object.assign({}, a, { oct: 4 })) - 60;
      let best = null; for (let o = 0; o <= 8; o++) { const m = 12 * (o + 1) + pc; if (best == null || Math.abs(m - m0) < Math.abs(best - m0)) best = m; } return best; };
    const play = () => {
      try {
        // one sound at a time on the page: a plate or a score playing fades out (MTSound.claim)
        if (S.claim) S.claim(this._owner || (this._owner = { fadeOut: () => this._hush() }));
        this._tone(P.midi(note), 0); if (also && also.step) this._tone(near(also), 0.55);
      } catch (e) { /* sound never blocks the answer */ }
    };
    if (S.muted) {
      if (this._asked) return;
      this._asked = true;
      // focus comes back to the answer pressed (else the box) after Turn on or Escape
      const pressed = this.answers.contains(document.activeElement) ? document.activeElement : this.staffbox;
      S.ask(pressed, { slot: this.askSlot }).then(on => { if (on) play(); });
      return;
    }
    play();
  }
  // the course's sampled piano: spec.samples is a folder holding index.json and 0/<midi>.mp3 (chapter 0's per-key
  // renders, studio instrument-samples: General MIDI program 0, fluidsynth, the same SoundFont as every render); the
  // nearest rendered key, retuned, at the index's own calibration (note gain 0.5 x the program's master, as the
  // Instrument Explorer plays it). Without spec.samples, or when a file does not load, the synthesized tone below.
  _pianoIndex() {
    if (!this.spec.samples) return Promise.resolve(null);
    return this._pidx || (this._pidx = fetch(this.spec.samples + 'index.json').then(r => (r.ok ? r.json() : null)).catch(() => null));
  }
  async _pianoBuf(m) {
    const idx = await this._pianoIndex(), ks = idx && idx.programs && idx.programs['0'];
    const S = window.MTSound, ac = S && S.context && S.context();
    if (!ks || !ks.length || !ac) return null;
    let k = ks[0]; for (const x of ks) if (Math.abs(x - m) < Math.abs(k - m)) k = x;
    const bufs = this._bufs || (this._bufs = new Map());
    if (!bufs.has(k)) bufs.set(k, (async () => {
      try { const r = await fetch(`${this.spec.samples}0/${k}.${idx.format === 'js' ? 'mp3' : (idx.format || 'mp3')}`); if (!r.ok) return null; return await ac.decodeAudioData(await r.arrayBuffer()); } catch (e) { return null; }
    })());
    const b = await bufs.get(k), cal = idx.calib && idx.calib['0'];
    return b ? { b, rate: 2 ** ((m - k) / 12), gain: 0.5 * (cal && cal.master ? cal.master : 0.5) } : null;
  }
  _hush() {
    const ac = window.MTSound && window.MTSound.context && window.MTSound.context();
    for (const v of this._voices || []) { try { v.g.gain.setTargetAtTime(0, ac.currentTime, 0.04); v.s.stop(ac.currentTime + 0.3); } catch (e) { /* ended */ } }
    this._voices = new Set();
  }
  _tone(m, delay) {
    const S = window.MTSound, ac = S.context(); if (!ac) return;
    if (ac.state === 'suspended' && ac.resume) ac.resume();
    const when = ac.currentTime + 0.02 + delay;
    if (!this.spec.samples) return this._synth(m, when);
    this._pianoBuf(m).then(p => {
      if (!p) return this._synth(m, when);
      const t = Math.max(when, ac.currentTime + 0.01), s = ac.createBufferSource(), g = ac.createGain();
      s.buffer = p.b; s.playbackRate.value = p.rate;
      g.gain.setValueAtTime(p.gain, t); g.gain.setTargetAtTime(0, t + 1.2, 0.12);
      s.connect(g); g.connect(S.output()); s.start(t); s.stop(t + 2.2);
      const v = { s, g }; (this._voices || (this._voices = new Set())).add(v); s.onended = () => this._voices.delete(v);
    });
  }
  _synth(m, when) {
    const S = window.MTSound, ac = S.context();
    const t = Math.max(when, ac.currentTime + 0.01), f = 440 * 2 ** ((m - 69) / 12), g = ac.createGain();
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.35, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 1.1);
    g.connect(S.output());
    const oscs = [];
    for (const [mul, amp, type] of [[1, 1, 'triangle'], [2, 0.25, 'sine'], [3, 0.08, 'sine']]) {
      const o = ac.createOscillator(), og = ac.createGain(); o.type = type; o.frequency.value = f * mul; og.gain.value = amp;
      o.connect(og).connect(g); o.start(t); o.stop(t + 1.2); oscs.push(o);
    }
    // a voice _hush can stop, as the sampled piano's are
    const v = { g, s: { stop: at => { for (const o of oscs) try { o.stop(at); } catch (e) { /* ended */ } } } };
    (this._voices || (this._voices = new Set())).add(v); oscs[0].onended = () => this._voices.delete(v);
  }
  // ---- rhythm
  async _newBar() {
    const data = await this._rhythmData(), bars = data.levels[this.level.id.replace('rhythm-', '')] || [];
    const last = this._barId; let bar;
    do { bar = bars[Math.floor(Math.random() * bars.length)]; } while (bars.length > 1 && bar.id === last);
    this.bar = bar; this._barId = bar.id; this.item = { bar: bar.id };
    this._stopView(); this._taps = []; this.tapLive.textContent = '';
    this.barBox.innerHTML = bar.svg;
    this.tapLayer.replaceChildren(); this.barBox.append(this.tapLayer); this._drawTaps();   // the marks' room, kept from the start
    // what to do, before Start; the count-in line is the status line's (practice.rhythm.count_in), so the question line
    // only carries 6/8's beat
    this.howEl.textContent = T(fineHover() ? 'practice.rhythm.how' : 'practice.rhythm.how_touch');
    this.q.textContent = bar.beatUnit === 'dotted-quarter' ? T('practice.rhythm.six_eight') : '';
    this.q.hidden = !this.q.textContent;
    this.beatsEl.replaceChildren(...Array.from({ length: bar.beatsPerBar }, (_, i) => h('span', { class: 'pr-beat', 'data-beat': i + 1 }, String(i + 1))));
    this.padBtn.disabled = true; this.startBtn.disabled = false;
    this._counts();
  }
  // the drawn bar's time line: each written event (note, rest, tied note) at its start, in quarters, and the barline at
  // the bar's end, as x in px across the bar box; a time between two is placed between them
  _barGeom() {
    const box = this.barBox.getBoundingClientRect(), svg = this.barBox.querySelector('svg.pr-rhythm, svg');
    if (!svg || !box.width || !this.bar) return null;
    const sr = svg.getBoundingClientRect(), pts = [], d = this.bar.durationsBeats || [];
    let q = 0;
    [...svg.querySelectorAll('g.note, g.rest')].forEach((g, i) => {
      const hd = g.querySelector('.notehead') || g.querySelector(':scope > use') || g, r = hd.getBoundingClientRect();
      pts.push([q, r.left + r.width / 2 - box.left]); q += d[i] || 0;
    });
    const bl = svg.querySelector('g.barLine'), br = bl && bl.getBoundingClientRect();
    pts.push([q, br && br.width ? br.left + br.width / 2 - box.left : sr.right - box.left - 4]);
    // the staff's own lines (its top and bottom) and the lowest notehead or rest: the marks go in a strip just under
    // them, so a mark's line never reads as a stem
    const lines = [...svg.querySelectorAll('g.staff > path')].map(p => p.getBoundingClientRect()).filter(r => r.width);
    const staffTop = lines.length ? Math.min(...lines.map(r => r.top)) - box.top : sr.top - box.top;
    const staffBottom = lines.length ? Math.max(...lines.map(r => r.bottom)) - box.top : sr.bottom - box.top;
    const low = Math.max(staffBottom, ...[...svg.querySelectorAll('g.note .notehead, g.rest')].map(e => e.getBoundingClientRect().bottom - box.top));
    return { pts, quarters: q, top: sr.top - box.top, bottom: sr.bottom - box.top, width: box.width, staffTop, staffBottom, strip: low + 5 };
  }
  _xAt(g, ms) {
    const barMs = this._lastBarMs || 1, q = ms / barMs * g.quarters, p = g.pts;
    if (p.length < 2) return p.length ? p[0][1] : 0;
    let i = 0; while (i < p.length - 2 && q > p[i + 1][0]) i++;
    const [q0, x0] = p[i], [q1, x1] = p[i + 1], x = x0 + (q - q0) / ((q1 - q0) || 1) * (x1 - x0);
    return Math.max(4, Math.min(g.width - 4, x));
  }
  _label(kind, ms) {
    return kind === 'on' ? T('practice.rhythm.on_time') : kind === 'missed' ? T('practice.rhythm.missed') : kind === 'extra' ? T('practice.rhythm.extra')
      : T(`practice.rhythm.${kind}`, { ms: Math.round(Math.abs(ms)) });
  }
  // the marks, in a strip just under the staff: where each tap fell, a short upright tick; where its note is, a thin
  // tick; the two joined by a bar (so how early or late it was is seen as a distance); under them a short label (on time,
  // early, late, extra; at the end also the missed notes), in rows so no two labels lie over each other (a label with no
  // room left becomes a dot on its own tick, clear of every label, and the line under the bar says the last tap in
  // full). The rows are kept from the moment the bar is drawn (design QA on d0e1ce1, P2-1: rows added mid-bar pushed
  // the Tap pad down): as many as the bar's notes need if each took the widest label, and one more, from two to four.
  _rows(g, short) {
    const probe = ['on', 'early', 'late', 'extra', 'missed'].map(k => h('span', { class: `pr-tapchip pr-tap-${k}`, style: 'visibility:hidden;left:0;top:0' }, short(k)));
    this.tapLayer.append(...probe);
    const W = Math.max(...probe.map(c => c.offsetWidth)); probe.forEach(c => c.remove());
    const kinds = this.bar.kinds || [], xs = g.pts.slice(0, -1).filter((_, i) => (kinds[i] || 'n') === 'n').map(p => Math.max(4, Math.min(g.width - 4, p[1])));
    const ends = [];
    for (const x of xs) { const l = x - W / 2; const r = ends.findIndex(e => l >= e + 3); if (r < 0) ends.push(l + W); else ends[r] = l + W; }
    return Math.max(2, Math.min(4, ends.length + 1));
  }
  _drawTaps() {
    const g = this._geom = this._barGeom(); if (!g) return;
    const short = k => k === 'on' ? T('practice.rhythm.on_time') : k === 'missed' ? T('practice.rhythm.missed') : T(`practice.rhythm.mark.${k}`);
    const items = this._taps.map(tp => ({ tp, x: this._xAt(g, tp.kind === 'missed' ? tp.n : tp.t), nx: tp.n == null ? null : this._xAt(g, tp.n) }));
    const y0 = g.strip, TICK = 12, y1 = y0 + TICK, CHIP = y1 + 4, ROWH = 22, kids = [];
    const px = v => `${v.toFixed(1)}px`;
    for (const it of items) {
      const k = it.tp.kind;
      if (k !== 'missed') kids.push(h('span', { class: `pr-tap pr-tap-${k}`, style: `left:${px(it.x)};top:${px(y0)};height:${px(TICK)}` }));
      if (it.nx != null) kids.push(h('span', { class: `pr-tapnote pr-tap-${k}`, style: `left:${px(it.nx)};top:${px(y0)};height:${px(TICK)}` }));
      if (it.nx != null && k !== 'missed') {
        const a = Math.min(it.x, it.nx), w = Math.abs(it.x - it.nx);
        if (w >= 1) kids.push(h('span', { class: `pr-tapjoin pr-tap-${k}`, style: `left:${px(a)};top:${px(y1 - 2)};width:${px(w)}` }));
      }
      it.chip = h('span', { class: `pr-tapchip pr-tap-${k}`, 'data-kind': k, style: `left:${px(it.x)};top:${px(CHIP)}` }, short(k));
      kids.push(it.chip);
    }
    this.tapLayer.replaceChildren(...kids, ...(this._head ? [this._head] : []));
    const ROWS = this._rows(g, short);
    // rows: left to right, each label in the first row where it clears the last one by 3 px
    const ends = [];
    for (const it of items.slice().sort((a, b) => a.x - b.x)) {
      const w = it.chip.offsetWidth, l = it.x - w / 2;
      let r = ends.findIndex(e => l >= e + 3);
      if (r < 0 && ends.length < ROWS) { r = ends.length; ends.push(-Infinity); }
      if (r < 0) { it.chip.classList.add('pr-tapchip-nolabel'); it.chip.style.top = px(y0 + TICK / 2 - 4.5); continue; }   // P3-13: on its tick
      ends[r] = l + w; it.chip.style.top = px(CHIP + r * ROWH);
    }
    this.barBox.style.paddingBottom = px(Math.max(10, CHIP + ROWS * ROWH + 4 - g.bottom));   // the box reaches below the last row
  }
  _stopView() {
    cancelAnimationFrame(this._raf); this._raf = 0;
    if (this._head) { this._head.remove(); this._head = null; }
    for (const b of this.beatsEl.children) b.classList.remove('pr-beat-now', 'pr-beat-in');
    this.beatsEl.classList.remove('pr-beats-in', 'pr-beats-bar');
  }
  // the line that runs through the bar while it is tapped (it waits at the bar's start during the count-in)
  _runHead(s) {
    const g = this._barGeom(); if (!g) return;
    this._head = h('span', { class: 'pr-head-line pr-head-wait', style: `top:${(g.staffTop - 6).toFixed(1)}px;height:${(g.staffBottom - g.staffTop + 12).toFixed(1)}px` });
    this.tapLayer.append(this._head);
    const step = () => {
      if (this.session !== s || !this._head || !(s.state === 'counting' || s.state === 'tapping')) return;
      const t = s.t0 == null ? -1 : performance.now() - s.t0 - s.countInMs;
      const gg = this._geom || g;
      this._head.classList.toggle('pr-head-wait', t < 0);
      this._head.style.left = `${this._xAt(gg, Math.max(0, Math.min(s.barMs, t))).toFixed(1)}px`;
      this._raf = requestAnimationFrame(step);
    };
    this._raf = requestAnimationFrame(step);
  }
  _beat(s, c) {
    const beat = s.barMs / this.bar.beatsPerBar, i = Math.round(c.t / beat), n = this.bar.beatsPerBar, inCount = i < n;
    this.beatsEl.classList.toggle('pr-beats-in', inCount); this.beatsEl.classList.toggle('pr-beats-bar', !inCount);
    [...this.beatsEl.children].forEach((b, j) => b.classList.toggle('pr-beat-now', j === i % n));
  }
  startRhythm(o = {}) {
    if (!this.bar) return Promise.resolve(null);
    this._stopSession(); this.marks.replaceChildren();
    this._taps = []; this._live = []; this.tapLayer.replaceChildren(); this.tapLive.textContent = '';
    if (this.tapLayer.parentNode !== this.barBox) this.barBox.append(this.tapLayer);
    const b = this.bar, bpm = o.bpm || +this.tempoSel.value || 80;
    const s = this.session = TAP.createSession({ bar: { onsetsBeats: b.onsetsBeats, beatsPerBar: b.beatsPerBar, beatUnit: b.beatUnit }, bpm, latencyMs: this.store.latency || 0 });
    this._lastBarMs = s.barMs;
    this._inView();
    s.on('state', st => {
      if (st === 'counting') { this.say.textContent = T('practice.rhythm.count_in'); this.padBtn.disabled = false; this.startBtn.disabled = true; this.padBtn.focus({ preventScroll: true }); }
      if (st === 'tapping') this.say.textContent = T('practice.rhythm.go');
    });
    s.on('click', c => { if (this.session === s) this._beat(s, c); });
    const done = s.start().then(res => { if (this.session === s) { this._stopView(); this._rhythmDone(res); } return res; });
    this._runHead(s);
    return done;
  }
  // on Start, the bar's top and the whole Tap pad in the window (design QA on c74fd24, P3-17: on a short phone the pad
  // was below the fold and Start left it there): the nearest scroll that shows both, below whatever stays fixed at the
  // window's top (the course's rail on phones); when both cannot fit, the pad wins. Smooth unless the reader asked for
  // reduced motion. Never on page load
  _inView() {
    const a = this.barBox.getBoundingClientRect(), b = this.padBtn.getBoundingClientRect(), vh = window.innerHeight, M = 8;
    if (!a.height || !b.height || !vh) return;
    const y0 = window.scrollY;
    const cover = () => {   // the bottom of a fixed or sticky thing over the window's top, where the bar is
      const x = Math.max(1, Math.min(window.innerWidth - 1, a.left + a.width / 2));
      for (let e = document.elementFromPoint(x, 2); e && e !== document.body; e = e.parentElement) {
        if (e.contains(this.el)) return 0;
        const p = getComputedStyle(e).position;
        if (p === 'fixed' || p === 'sticky') return Math.max(0, e.getBoundingClientRect().bottom);
      }
      return 0;
    };
    const pick = top => { const lo = b.bottom + M - vh, hi = a.top - top - M; return lo > hi ? lo : Math.max(lo, Math.min(0, hi)); };
    let dy = pick(0);
    const jump = y => window.scrollTo({ top: y, behavior: 'instant' });   // the page may scroll smoothly by CSS
    if (dy) { jump(y0 + dy); const c = cover(); jump(y0); if (c) dy = pick(c); }   // a trial, unpainted
    else { const c = cover(); if (c) dy = pick(c); }
    if (Math.abs(dy) < 1) return;
    const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: y0 + dy, behavior: reduce ? 'instant' : 'smooth' });
  }
  // a tap: given to the session at its own time, and marked on the bar at once, scored as the end of the bar scores it
  // (design QA on d0e1ce1, P3-14: two taps near one note read differently live and at the end): the taps so far against
  // the notes a tap could still reach, each note taking its nearest tap; marks already shown may change with it. A tap
  // in the count-in, before the bar, is the reader counting along: no mark (the session's own rule)
  tapRhythm() {
    if (this.latSession) return this.latSession.tap();
    const s = this.session;
    if (!s) return false;
    const at = performance.now();
    if (!s.tap(at)) return false;
    this.padBtn.classList.remove('pr-hit'); void this.padBtn.offsetWidth; this.padBtn.classList.add('pr-hit');
    const raw = at - s.t0 - s.countInMs, t = raw - (this.store.latency || 0);
    if (raw < -TAP.NEAR) return true;
    this._live.push(t);
    const res = P.scoreTaps(s.onsetsMs.filter(o => o <= t + TAP.NEAR), this._live, { on: TAP.ON, near: TAP.NEAR });
    this._taps = this._marksOf(res.notes, this._live, false);
    this._drawTaps();
    const mine = this._taps.find(m => m.kind !== 'missed' && Math.abs(m.t - t) < 0.5);
    this.tapLive.textContent = mine ? this._label(mine.kind, mine.ms) : '';
    return true;
  }
  // the marks of a scoring: each note's tap (or, with missed, "missed" at the note), and every tap that had no note
  _marksOf(notes, tapsMs, missed) {
    const left = tapsMs.slice(), out = [];
    for (const n of notes) {
      if (n.kind === 'missed') { if (missed) out.push({ t: n.t, kind: 'missed', ms: 0, n: n.t }); continue; }
      const j = left.findIndex(x => Math.abs(x - (n.t + n.ms)) < 0.5); if (j >= 0) left.splice(j, 1);
      out.push({ t: n.t + n.ms, kind: n.kind, ms: n.ms, n: n.t });
    }
    for (const x of left) if (x >= -TAP.NEAR && x <= this._lastBarMs + TAP.NEAR) out.push({ t: x, kind: 'extra', ms: 0, n: null });
    return out;
  }
  _stopSession() {
    this._stopView();
    if (this.session) { try { this.session.stop(); } catch (e) { /* done */ } this.session = null; }
    if (this.latSession) { try { this.latSession.stop(); } catch (e) { /* done */ } this.latSession = null; }
  }
  _latView() {
    const on = !!this.level && this.level.mode === 'rhythm';
    this.latBox.hidden = !on;
    if (!on || this.latSession) return;
    const has = this.store.latency != null, skipped = !!this.store.latSkip;
    this.latBtn.disabled = false;
    this.latBtn.textContent = T(has ? 'practice.latency.again' : 'practice.latency.prompt');   // P3-2: nothing checked after Skip
    this.latSkipBtn.hidden = has || skipped; this.latWhy.hidden = has || skipped;
    this.latMsg.textContent = has ? T('practice.latency.result', { ms: Math.round(this.store.latency) }) : skipped ? T('practice.latency.skipped') : '';
  }
  _latRun() {
    this._stopSession(); this.marks.replaceChildren();
    const s = this.latSession = TAP.measureLatency({ bpm: 80 });
    this._inView();
    this.latBtn.disabled = true; this.startBtn.disabled = true; this.padBtn.disabled = false;
    this.latMsg.textContent = T('practice.latency.prompt');
    this.padBtn.focus({ preventScroll: true });
    return s.start().then(ms => {
      if (this.latSession !== s) return null;       // stopped (another level, a reset)
      this.latSession = null; this.padBtn.disabled = true; this.startBtn.disabled = false;
      if (ms != null) { this.store.latency = Math.round(ms); this.store.latSkip = false; save(this.store); }
      this._latView();
      if (ms == null) this.latMsg.textContent = T('practice.latency.skipped');
      return ms;
    });
  }
  _rhythmDone(res) {
    const onPad = document.activeElement === this.padBtn;
    this.padBtn.disabled = true; this.startBtn.disabled = false;
    if (!res) return;
    // a result: Next brings another bar of the level (design QA on f0fe87c, P1-1: Next stayed disabled); the tap pad
    // the reader was on is now disabled, so the focus moves to Next
    this.next.disabled = false;
    if (onPad) this.next.focus({ preventScroll: true });
    // each mark under its own note: the struck notes of the drawn bar (a tied continuation is not struck), in order
    const heads = [...this.barBox.querySelectorAll('g.note')].filter(g => !this.barBox.querySelector(`g.tie[data-endid="#${g.getAttribute('data-id')}"]`));
    const mb = this.marks.getBoundingClientRect();
    this.marks.replaceChildren(...res.notes.map((n, k) => {
      const label = n.kind === 'on' ? T('practice.rhythm.on_time') : n.kind === 'missed' ? T('practice.rhythm.missed') : T(`practice.rhythm.${n.kind}`, { ms: Math.round(Math.abs(n.ms)) });
      const hd = heads[k] && (heads[k].querySelector('.notehead') || heads[k]), r = hd && hd.getBoundingClientRect();
      const x = r && mb.width ? (r.left + r.width / 2 - mb.left) / mb.width * 100 : 8 + 84 * k / Math.max(1, res.notes.length - 1);
      return h('span', { class: `pr-mark pr-${n.kind}`, style: `left:${x.toFixed(1)}%`, title: label, 'data-k': k }, h('span', { class: 'pr-sr' }, label));
    }));
    // on the bar, the result as scored: every note's tap (or "missed" at the note), and every tap that had no note
    this._taps = this._marksOf(res.notes, res.tapsMs || [], true); this._drawTaps(); this.tapLive.textContent = '';
    const on = res.notes.filter(n => n.kind === 'on').length, cnt = k => res.notes.filter(n => n.kind === k).length;
    const parts = ['early', 'late', 'missed'].filter(k => cnt(k)).map(k => T(`practice.rhythm.sum.${k}`, { n: cnt(k) }));
    this.say.textContent = [TN('practice.rhythm.result', res.notes.length, { on, n: res.notes.length }), ...parts].join(' · ') + (res.extra ? ' · ' + T('practice.rhythm.extra') + ' ×' + res.extra : '');
    this._record(on === res.notes.length && !res.extra);
    this._counts();
  }
}

window.StudioModules = Object.assign(window.StudioModules || {}, { ReadingPractice });
})();

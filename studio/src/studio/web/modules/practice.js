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
const PIANO = { treble: { lo: 55, hi: 86 }, bass: { lo: 36, hi: 65 } };

class ReadingPractice {
  constructor(el, spec = {}, opts = {}) {
    this.el = el; this.spec = spec; this.opts = opts;
    this.base = spec.base || DIR;
    this.store = Object.assign({ v: 1, levels: {} }, load());
    this.modes = spec.modes || ['notes', 'keys', 'rhythm'];
    this._build();
    this.ready = this._assets().then(() => { this.setLevel(this._initialLevel(), false); if (this._hashLevel()) this._show(true); });
    // a #practice=<id> link opens that level and brings the panel into view (interfaces section 6), also when the
    // link names the level already open
    addEventListener('hashchange', () => { const id = this._hashLevel(); if (!id) return; if (id !== this.levelId) this.setLevel(id); this._show(); });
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
    this.hearBtn = h('button', { type: 'button', class: 'pr-hear pr-target', onclick: () => this._toggleHear() }, T('practice.hear.switch'));
    this.count = h('p', { class: 'pr-count' });
    this.dots = h('div', { class: 'pr-dots', 'aria-hidden': 'true' });
    this.readyEl = h('p', { class: 'pr-ready', hidden: true }, T('practice.ready'));
    this.resetBtn = h('button', { type: 'button', class: 'pr-reset pr-target', onclick: () => this.reset() }, T('practice.btn.reset'));
    // rhythm
    this.barBox = h('div', { class: 'pr-bar', role: 'img', 'aria-label': T('practice.staff_aria_rhythm') });
    this.marks = h('div', { class: 'pr-marks' });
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
      this.desc, this.staffbox, this.barBox, this.marks, this.q, this.answers, this.rhythmRow, this.latBox,
      h('div', { class: 'pr-row' }, this.say, this.next), h('div', { class: 'pr-row pr-progress' }, this.count, this.dots), this.readyEl,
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
    this.locked = false; this.next.disabled = true; this.say.textContent = '';
    this.marks.replaceChildren();
    const mode = this.level.mode, hist = this._lv().hist;
    this.staffbox.hidden = mode === 'rhythm'; this.barBox.hidden = mode !== 'rhythm'; this.rhythmRow.hidden = mode !== 'rhythm';
    this.noteRow.hidden = mode === 'rhythm'; this.answers.hidden = mode === 'rhythm';
    for (const b of [this.kindBtn, this.midiBtn, this.hearBtn]) b.hidden = mode !== 'notes';  // piano, MIDI and Hear and name answer notes only
    this._latView();
    if (mode === 'rhythm') return this._newBar();
    this.item = mode === 'keys' ? L.keyItem(this.levelId, hist, Math.random) : L.noteItem(this.levelId, hist, Math.random);
    const it = this.item;
    this.staffbox.setAttribute('aria-label', T(mode === 'keys' ? 'practice.staff_aria_keys' : 'practice.staff_aria'));
    this.staffbox.innerHTML = P.staffSvg(this.glyphs, { clef: it.clef, note: mode === 'keys' ? null : it.note, fifths: it.fifths || 0, space: 14, grand: !!it.grand });
    this.staffbox.classList.toggle('pr-hidden-staff', !!this.store.hear && mode === 'notes');
    this.q.textContent = T(mode === 'keys' ? `practice.q.${it.mode}` : 'practice.q.note');
    this._answerRow();
    this._counts();
    if (mode === 'notes') this._pianoBuf(P.midi(it.note));      // fetched while the reader reads, so the answer sounds at once
    if (this.store.hear && mode === 'notes') this._sound(it.note, null, true);
    this._arm();
    return it;
  }
  _answerRow() {
    const it = this.item, mode = this.level.mode, onAnswer = a => this.answer(a);
    let row;
    if (mode === 'keys') row = I.answerRow('keys', { lang: LANG(), T, mode: it.mode, onAnswer });
    else {
      const kind = this.store.answer === 'piano' ? 'piano' : 'letters';
      const need = { accidental: levelNum(this.levelId) >= 4 };
      row = kind === 'piano' ? I.answerRow('piano', { lang: LANG(), T, range: PIANO[it.clef] || PIANO.treble, fifths: it.fifths || 0, onAnswer })
        : I.answerRow('letters', { lang: LANG(), T, need, onAnswer, onNames: n => { this.store.names = n; save(this.store); } });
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
  _name(n, oct) { return I.noteName(n, { lang: LANG(), T, octave: oct }); }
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
      if ((e.key === ' ' || e.key === 'Enter') && (live(this.session) || live(this.latSession))) { e.preventDefault(); this.tapRhythm(); }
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
    this.hearBtn.textContent = T(this.store.hear ? 'practice.hear.again' : 'practice.hear.switch');
    if (this.store.hear && this.item && this.level.mode === 'notes') this._sound(this.item.note, null, true);
    this.staffbox.classList.toggle('pr-hidden-staff', !!this.store.hear && this.level.mode === 'notes');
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
      S.ask(this.answers.querySelector('button') || this.staffbox).then(on => { if (on) play(); });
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
    for (const [mul, amp, type] of [[1, 1, 'triangle'], [2, 0.25, 'sine'], [3, 0.08, 'sine']]) {
      const o = ac.createOscillator(), og = ac.createGain(); o.type = type; o.frequency.value = f * mul; og.gain.value = amp;
      o.connect(og).connect(g); o.start(t); o.stop(t + 1.2);
    }
  }
  // ---- rhythm
  async _newBar() {
    const data = await this._rhythmData(), bars = data.levels[this.level.id.replace('rhythm-', '')] || [];
    const last = this._barId; let bar;
    do { bar = bars[Math.floor(Math.random() * bars.length)]; } while (bars.length > 1 && bar.id === last);
    this.bar = bar; this._barId = bar.id; this.item = { bar: bar.id };
    this.barBox.innerHTML = bar.svg;
    this.q.textContent = T('practice.rhythm.count_in') + (bar.beatUnit === 'dotted-quarter' ? ' ' + T('practice.rhythm.six_eight') : '');
    this.padBtn.disabled = true; this.startBtn.disabled = false;
    this._counts();
  }
  startRhythm(o = {}) {
    if (!this.bar) return Promise.resolve(null);
    this._stopSession(); this.marks.replaceChildren();
    const b = this.bar, bpm = o.bpm || +this.tempoSel.value || 80;
    const s = this.session = TAP.createSession({ bar: { onsetsBeats: b.onsetsBeats, beatsPerBar: b.beatsPerBar, beatUnit: b.beatUnit }, bpm, latencyMs: this.store.latency || 0 });
    s.on('state', st => {
      if (st === 'counting') { this.say.textContent = T('practice.rhythm.count_in'); this.padBtn.disabled = false; this.startBtn.disabled = true; this.padBtn.focus({ preventScroll: true }); }
      if (st === 'tapping') this.say.textContent = T('practice.rhythm.go');
    });
    return s.start().then(res => { this._rhythmDone(res); return res; });
  }
  tapRhythm() { if (this.latSession) return this.latSession.tap(); if (this.session) this.session.tap(); }
  _stopSession() {
    if (this.session) { try { this.session.stop(); } catch (e) { /* done */ } this.session = null; }
    if (this.latSession) { try { this.latSession.stop(); } catch (e) { /* done */ } this.latSession = null; }
  }
  _latView() {
    const on = !!this.level && this.level.mode === 'rhythm';
    this.latBox.hidden = !on;
    if (!on || this.latSession) return;
    const has = this.store.latency != null, skipped = !!this.store.latSkip;
    this.latBtn.disabled = false;
    this.latBtn.textContent = T(has || skipped ? 'practice.latency.again' : 'practice.latency.prompt');
    this.latSkipBtn.hidden = has || skipped; this.latWhy.hidden = has || skipped;
    this.latMsg.textContent = has ? T('practice.latency.result', { ms: Math.round(this.store.latency) }) : skipped ? T('practice.latency.skipped') : '';
  }
  _latRun() {
    this._stopSession(); this.marks.replaceChildren();
    const s = this.latSession = TAP.measureLatency({ bpm: 80 });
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
    this.padBtn.disabled = true; this.startBtn.disabled = false;
    if (!res) return;
    // each mark under its own note: the struck notes of the drawn bar (a tied continuation is not struck), in order
    const heads = [...this.barBox.querySelectorAll('g.note')].filter(g => !this.barBox.querySelector(`g.tie[data-endid="#${g.getAttribute('data-id')}"]`));
    const mb = this.marks.getBoundingClientRect();
    this.marks.replaceChildren(...res.notes.map((n, k) => {
      const label = n.kind === 'on' ? T('practice.rhythm.on_time') : n.kind === 'missed' ? T('practice.rhythm.missed') : T(`practice.rhythm.${n.kind}`, { ms: Math.round(Math.abs(n.ms)) });
      const hd = heads[k] && (heads[k].querySelector('.notehead') || heads[k]), r = hd && hd.getBoundingClientRect();
      const x = r && mb.width ? (r.left + r.width / 2 - mb.left) / mb.width * 100 : 8 + 84 * k / Math.max(1, res.notes.length - 1);
      return h('span', { class: `pr-mark pr-${n.kind}`, style: `left:${x.toFixed(1)}%`, title: label, 'data-k': k }, h('span', { class: 'pr-sr' }, label));
    }));
    const on = res.notes.filter(n => n.kind === 'on').length;
    this.say.textContent = TN('practice.rhythm.result', res.notes.length, { on, n: res.notes.length }) + (res.extra ? ' · ' + T('practice.rhythm.extra') + ' ×' + res.extra : '');
    this._record(on === res.notes.length && !res.extra);
    this._counts();
  }
}

window.StudioModules = Object.assign(window.StudioModules || {}, { ReadingPractice });
})();

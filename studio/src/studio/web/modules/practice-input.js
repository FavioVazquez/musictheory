/* MTPracticeInput (practice-input/1): the reading-practice tool's answer inputs (owner via the director, 2026-11-29;
   spec: handoff/plans/reading-practice-tool-spec.md 1.1-1.2 and 4; interfaces: handoff/plans/practice-interfaces.md 4).
   Loaded in the page after practice-core.js (window.MTPracticeInput) and in node for the tests (module.exports).
   - keyToAnswer(event, {lang, need: {accidental}}) -> {step, alter} | null: the computer keyboard. Letters A-G and
     digits 1-7 (= Do Re Mi Fa Sol La Si = C..B) work in both languages. Shift = sharp, Alt (Option) = flat, only when
     need.accidental; otherwise Shift is ignored (Caps-style) and Alt+key is left to the browser (null). Ctrl/Meta
     (and AltGr, which sets Ctrl), auto-repeat and every other key give null. The printed key counts (so AZERTY's A is
     A); only when Shift or Alt changed what the key prints (Shift+1 = "!", Option+E = a dead key) is its place read.
   - midiToNote(midi, fifths, written?) -> {step, alter, oct}: a played pitch spelled the way the key prefers:
     1. the key's own seven notes first (so F# major spells F as E#, C# major spells C as B#, Gb major spells B as Cb,
        Cb major spells E as Fb);
     2. other white keys natural;
     3. other black keys as sharps in sharp keys and flats in flat keys; C major uses the common chromatic names
        C# Eb F# G# Bb (as the Instrument Explorer's pcName does).
     When `written` (the note on the staff) has the same MIDI number, it comes back as written: a pitch alone cannot
     tell C natural from B# in C# major, so the panel passes the written note for the piano and MIDI answers.
   - noteName(note, {lang, names, T}): C4 / Do4, with the sign (♯ ♭ 𝄪 𝄫); names 'letters' gives letters in Spanish too.
   - answerRow(kind, opts) -> an element: 'letters' | 'piano' | 'keys'. Neutral markup, pr- classes; every control a
     <button type="button"> with an accessible name and the class pr-target (the panel gives it its 44 px).
     onAnswer gets {step, alter} (letters), {step, alter, oct, midi} (piano), {fifths, mode, step, alter} (keys: the
     tonic from MTPractice.tonic).
   - midiInput(onNote, {navigator?}) -> {supported, start(): Promise<inputs>, stop()}: Web MIDI, asked for only in
     start() (call it from the reader's press); note-on with velocity > 0 calls onNote(midiNumber).
   Strings come through T(key, vars) (opts.T, else MT_I18N.t, else none) and fall back to the module's own EN/ES words
   when T has no text (it returns the key): practice.answer.{letters,piano,keys}, practice.names.letters,
   practice.acc.{group,flat,natural,sharp}, practice.key.<fifths>.<major|minor>, and modules.note.<c..b> for solfege. */
(function (root) {
'use strict';
const STEPS = 'CDEFGAB', SEMI = [0, 2, 4, 5, 7, 9, 11];
const BLACK = new Set([1, 3, 6, 8, 10]);
const SOLFEGE = ['Do', 'Re', 'Mi', 'Fa', 'Sol', 'La', 'Si'];
const SIGN = { '-2': '𝄫', '-1': '♭', 0: '', 1: '♯', 2: '𝄪' };
const KEY_ORDER = [-7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7];  // Cb Gb Db Ab Eb Bb F C G D A E B F# C#
const WORDS = {
  en: { 'practice.answer.letters': 'Note names', 'practice.answer.piano': 'Piano keys', 'practice.answer.keys': 'Keys',
    'practice.names.letters': 'Letters', 'practice.acc.group': 'Sign', 'practice.acc.flat': 'Flat', 'practice.acc.natural': 'Natural',
    'practice.acc.sharp': 'Sharp', major: 'major', minor: 'minor' },
  es: { 'practice.answer.letters': 'Nombres de las notas', 'practice.answer.piano': 'Teclas del piano', 'practice.answer.keys': 'Tonalidades',
    'practice.names.letters': 'Letras', 'practice.acc.group': 'Alteración', 'practice.acc.flat': 'Bemol', 'practice.acc.natural': 'Becuadro',
    'practice.acc.sharp': 'Sostenido', major: 'mayor', minor: 'menor' },
};

// the pure core (practice-core.js): in the page it is loaded first; in node it sits beside this file
let coreRef = null;
const core = () => {
  if (coreRef) return coreRef;
  if (root && root.MTPractice) return (coreRef = root.MTPractice);
  if (typeof require === 'function') return (coreRef = require('./practice-core.js'));
  throw new Error('MTPracticeInput: load practice-core.js first');
};
const keyAlters = f => core().keyAlters(f);
const midiOf = n => 12 * (n.oct + 1) + SEMI[STEPS.indexOf(n.step)] + (n.alter || 0);

// ---- the page's language and words
const hasWin = typeof window !== 'undefined';
function langOf(opts) {
  let l = opts && opts.lang;
  if (!l && hasWin) l = window.MT_LANG || (typeof document !== 'undefined' && document.documentElement.getAttribute('lang'));
  return String(l || 'en').toLowerCase().startsWith('es') ? 'es' : 'en';
}
function tOf(opts) {
  if (opts && typeof opts.T === 'function') return opts.T;
  return (k, v) => (hasWin && window.MT_I18N && typeof window.MT_I18N.t === 'function' ? window.MT_I18N.t(k, v) : k);
}
// T's text for key, or the fallback when T has none (MT_I18N.t and the identity return the key itself)
const tr = (T, key, vars, fallback) => { const s = T(key, vars); return typeof s === 'string' && s && s !== key ? s : fallback; };

// ---- names
function stepName(step, opts = {}) {
  if (langOf(opts) !== 'es' || opts.names === 'letters') return step;
  return tr(tOf(opts), `modules.note.${step.toLowerCase()}`, null, SOLFEGE[STEPS.indexOf(step)]);
}
function noteName(n, opts = {}) {
  return stepName(n.step, opts) + SIGN[n.alter || 0] + (typeof n.oct === 'number' ? n.oct : '');
}
function keyName(fifths, mode, opts = {}) {
  const t = core().tonic(fifths, mode), L = langOf(opts);
  return tr(tOf(opts), `practice.key.${fifths}.${mode}`, null, `${noteName(t, opts)} ${WORDS[L][mode]}`);
}

// ---- the computer keyboard
function keyToAnswer(e, opts = {}) {
  if (!e || e.ctrlKey || e.metaKey || e.repeat) return null;
  const acc = !!(opts.need && opts.need.accidental);
  if (e.shiftKey && e.altKey) return null;
  if (e.altKey && !acc) return null;
  const k = String(e.key || '');
  let step = null, m;
  if (/^[a-g]$/i.test(k)) step = k.toUpperCase();
  else if (/^[1-7]$/.test(k)) step = STEPS[+k - 1];
  else if (e.shiftKey || e.altKey) {  // the modifier changed what the key prints: read the key's place instead
    const c = String(e.code || '');
    if ((m = /^Key([A-G])$/.exec(c))) step = m[1];
    else if ((m = /^(?:Digit|Numpad)([1-7])$/.exec(c))) step = STEPS[+m[1] - 1];
  }
  if (!step) return null;
  return { step, alter: acc ? (e.shiftKey ? 1 : e.altKey ? -1 : 0) : 0 };
}

// ---- a played pitch, spelled by the key
function midiToNote(m, fifths = 0, written = null) {
  m = Math.round(m);
  if (written && written.step && typeof written.oct === 'number' && midiOf(written) === m) return { step: written.step, alter: written.alter || 0, oct: written.oct };
  const pc = ((m % 12) + 12) % 12, ka = keyAlters(fifths);
  let step = null, alter = 0;
  for (let i = 0; i < 7 && !step; i++) { const a = ka[STEPS[i]] || 0; if ((SEMI[i] + a + 12) % 12 === pc) { step = STEPS[i]; alter = a; } }
  if (!step && SEMI.includes(pc)) step = STEPS[SEMI.indexOf(pc)];
  if (!step) {
    const sharp = fifths > 0 || (fifths === 0 && pc !== 3 && pc !== 10);  // C major: C# Eb F# G# Bb
    if (sharp) { step = STEPS[SEMI.indexOf(pc - 1)]; alter = 1; } else { step = STEPS[SEMI.indexOf(pc + 1)]; alter = -1; }
  }
  return { step, alter, oct: Math.floor((m - SEMI[STEPS.indexOf(step)] - alter) / 12) - 1 };
}

// ---- answer rows
function el(doc, tag, attrs, ...kids) {
  const e = doc.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) if (v != null && v !== false) e.setAttribute(k, v === true ? '' : String(v));
  for (const c of kids) if (c != null) e.append(c);
  return e;
}
const button = (doc, cls, attrs, ...kids) => el(doc, 'button', Object.assign({ type: 'button', class: `${cls} pr-target` }, attrs), ...kids);

function answerRow(kind, opts = {}) {
  const doc = opts.document || document, T = tOf(opts), L = langOf(opts), W = WORDS[L];
  const onAnswer = typeof opts.onAnswer === 'function' ? opts.onAnswer : () => {};
  const word = key => tr(T, key, null, W[key]);
  const row = el(doc, 'div', { class: `pr-answers pr-answers-${kind}`, role: 'group', 'aria-label': word(`practice.answer.${kind}`) });
  if (kind === 'letters') {
    let names = L === 'es' && opts.names !== 'letters' ? 'solfege' : 'letters', pending = 0;
    const accs = [];
    if (opts.need && opts.need.accidental) {
      const box = el(doc, 'div', { class: 'pr-accs', role: 'group', 'aria-label': word('practice.acc.group') });
      for (const [a, k] of [[-1, 'flat'], [0, 'natural'], [1, 'sharp']]) {
        const b = button(doc, 'pr-acc', { 'data-alter': a, 'aria-pressed': a === 0 ? 'true' : 'false', 'aria-label': word(`practice.acc.${k}`) }, a ? SIGN[a] : '♮');
        b.addEventListener('click', () => setPending(pending === a ? 0 : a));
        accs.push(b); box.append(b);
      }
      row.append(box);
    }
    const setPending = a => { pending = a; for (const b of accs) b.setAttribute('aria-pressed', String(+b.dataset.alter === a)); };
    const box = el(doc, 'div', { class: 'pr-letters' }), letters = [];
    for (const s of STEPS) {
      const b = button(doc, 'pr-letter', { 'data-value': s, 'data-step': s });
      b.addEventListener('click', () => { const a = pending; setPending(0); onAnswer({ step: s, alter: a }); });
      letters.push(b); box.append(b);
    }
    const label = () => { for (const b of letters) b.textContent = stepName(b.dataset.step, { lang: L, T, names }); };
    label(); row.append(box);
    if (L === 'es') {  // Spanish readers meet both: Do Re Mi, and the letters of chord symbols and English books
      const sw = button(doc, 'pr-names', { 'aria-pressed': String(names === 'letters') }, word('practice.names.letters'));
      sw.addEventListener('click', () => {
        names = names === 'letters' ? 'solfege' : 'letters'; sw.setAttribute('aria-pressed', String(names === 'letters')); label();
        if (typeof opts.onNames === 'function') opts.onNames(names);
      });
      row.append(sw);
    }
  } else if (kind === 'piano') {
    // opts.rows: [{lo, hi}] drawn top to bottom, low row first (a range too wide for its box comes in rows; the grand
    // staff as a bass row and a treble row), else opts.range as one row, each drawn as given (the panel starts and ends
    // a row on white keys). opts.kw / opts.bw: white and black key widths (px).
    const fifths = opts.fifths || 0, rows = opts.rows || [opts.range || { lo: 60, hi: 72 }];
    for (const r of rows) {
      const keys = el(doc, 'div', { class: 'pr-keys' });
      if (opts.kw) keys.setAttribute('style', `--kw:${opts.kw}px;--bw:${opts.bw || 24}px`);
      for (let m = r.lo; m <= r.hi; m++) {
        const n = midiToNote(m, fifths), name = noteName(n, { lang: L, T, names: opts.names });
        const b = button(doc, `pr-key ${BLACK.has(m % 12) ? 'pr-black' : 'pr-white'}`, { 'data-midi': m, 'data-value': m, 'aria-label': name },
          el(doc, 'span', { class: 'pr-keyname', 'aria-hidden': 'true' }, name));
        b.addEventListener('click', () => onAnswer(Object.assign(midiToNote(m, fifths), { midi: m })));
        keys.append(b);
      }
      row.append(keys);
    }
  } else if (kind === 'keys') {
    const mode = opts.mode === 'minor' ? 'minor' : 'major';
    for (const f of KEY_ORDER) {
      const b = button(doc, 'pr-keybtn', { 'data-value': f, 'data-fifths': f, 'data-mode': mode }, keyName(f, mode, { lang: L, T }));
      b.addEventListener('click', () => { const t = core().tonic(f, mode); onAnswer({ fifths: f, mode, step: t.step, alter: t.alter }); });
      row.append(b);
    }
  } else throw new Error(`MTPracticeInput.answerRow: unknown kind ${kind}`);
  return row;
}

// ---- a MIDI keyboard (Web MIDI)
function parseMidi(data) {
  if (!data || data.length < 3) return null;
  return (data[0] & 0xF0) === 0x90 && data[2] > 0 ? data[1] : null;  // note-on; velocity 0 is a note-off
}
function midiInput(onNote, opts = {}) {
  const nav = opts.navigator || (typeof navigator !== 'undefined' ? navigator : null);
  const supported = !!(nav && typeof nav.requestMIDIAccess === 'function');
  let access = null, on = false;
  const handler = ev => { const m = parseMidi(ev && ev.data); if (on && m != null) onNote(m); };
  const each = fn => { if (access && access.inputs) access.inputs.forEach(fn); };
  const attach = () => { if (on) each(i => { i.onmidimessage = handler; }); };  // also keyboards plugged in later
  return {
    supported,
    start() {
      if (!supported) return Promise.reject(new Error('Web MIDI is not available in this browser'));
      on = true;
      return Promise.resolve(access || nav.requestMIDIAccess({ sysex: false })).then(a => {
        access = a;
        if (!on) return 0;
        attach(); access.onstatechange = attach;
        return access.inputs ? access.inputs.size : 0;
      });
    },
    stop() {
      on = false;
      each(i => { if (i.onmidimessage === handler) i.onmidimessage = null; });
      if (access && access.onstatechange === attach) access.onstatechange = null;
    },
  };
}

const API = { keyToAnswer, midiToNote, noteName, stepName, keyName, answerRow, midiInput, parseMidi, KEY_ORDER };
if (typeof module !== 'undefined' && module.exports) module.exports = API;
else root.MTPracticeInput = API;
})(typeof window !== 'undefined' ? window : this);

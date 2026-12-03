/* MTPracticeLevels (practice-levels/1): the reading-practice levels and their items (owner via the director,
   2026-11-29; interface: handoff/plans/practice-interfaces.md section 2; levels: reading-practice-tool-spec.md 1.1,
   1.2). Pure functions over MTPractice (practice-core.js): no page, no sound. Loaded in the page
   (window.MTPracticeLevels, after practice-core.js) and in node for the tests (module.exports).
   - LEVELS: the catalogue in teaching order; the ids are stable (deep links) and never change once shipped.
   - noteItem(levelId, history, rng) -> {clef, note, fifths} (grand levels add grand: true; clef is the staff drawn on).
   - keyItem(levelId, history, rng) -> {clef, fifths, mode, answer: {step, alter}}.
   - isRight(item, answer, {octave}) and progressOf(levelId, history).
   History entries are {item, ok} or the core's {note, ok}; every draw goes through MTPractice.draw's weighted mix,
   so what the reader missed comes back sooner.
   Choices the interface left open:
   - N4 reads the N3 range with each letter natural, sharp or flat, leaving out E#, B#, Cb and Fb (white-key
     enharmonics; they come with the keys of N5);
   - N5 reads the N3 range too. Its keys come by sub-step (keyStep): 1 = one or two sharps or flats, 2 = three or four,
     3 = all 15 keys. A sub-step moves on when 18 of its last 20 answers are right (progressOf's rule); the sub-step
     reached is read back from the keys in the history (a key with 3-4 accidentals is only drawn from sub-step 2 on,
     5-7 or none only at 3), so a history cut to its last 50 answers keeps it. About 1 in 5 notes (when the key alters
     anything) is a natural against the key: a letter the key alters, written with a natural sign;
   - the key levels' mix is the same weighted draw, over the keys (a missed key comes back sooner); the clef is a coin
     toss, as is the staff of the grand levels. */
(function (root) {
'use strict';
const P = (typeof module !== 'undefined' && module.exports) ? require('./practice-core.js') : root.MTPractice;

const LEVELS = [];
const add = (id, mode, clef) => {
  const x = { id, mode };
  if (clef) x.clef = clef;
  x.label_key = 'practice.level.' + id; x.describe_key = 'practice.level.' + id + '.describe';
  LEVELS.push(x);
};
for (const c of ['treble', 'bass']) for (let i = 1; i <= 5; i++) add(`${c}-N${i}`, 'notes', c);
for (let i = 1; i <= 3; i++) add(`grand-N${i}`, 'notes', 'grand');
for (let i = 1; i <= 4; i++) add(`keys-K${i}`, 'keys');
for (let i = 1; i <= 7; i++) add(`rhythm-R${i}`, 'rhythm');
const BY = Object.fromEntries(LEVELS.map(x => [x.id, x]));
function level(id) {
  const x = BY[id];
  if (!x) throw new Error('practice: no level ' + id);
  return x;
}
const sub = id => id.split('-')[1];  // 'N1', 'K3', 'R2'

// the notes a history holds, in the core's {note, ok} form
const noteHistory = h => (h || []).map(e => (e && e.note ? e : e && e.item && e.item.note ? { note: e.item.note, ok: e.ok } : null)).filter(Boolean);

// ---- notes
function n4Notes(clef) {
  const out = [];
  for (const n of P.levelNotes(clef, 'N3')) {
    out.push(n);
    if (n.step !== 'E' && n.step !== 'B') out.push({ ...n, alter: 1 });
    if (n.step !== 'C' && n.step !== 'F') out.push({ ...n, alter: -1 });
  }
  return out;
}
const band = f => { const a = Math.abs(f); return a >= 1 && a <= 2 ? 1 : a >= 3 && a <= 4 ? 2 : 3; };
const BANDS = { 1: [-2, -1, 1, 2], 2: [-4, -3, 3, 4], 3: [-7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 7] };
// N5's sub-step from its history: the highest band seen, moved on when 18 of that band's last 20 answers are right
function keyStep(history) {
  const h = (history || []).filter(e => e && e.item && typeof e.item.fifths === 'number');
  let s = 1;
  for (const e of h) s = Math.max(s, band(e.item.fifths));
  if (s < 3) {
    const last = h.filter(e => band(e.item.fifths) === s).slice(-20);
    if (last.length >= 20 && last.filter(e => e.ok).length >= 18) s += 1;
  }
  return s;
}
const NATURAL_SHARE = 0.2;
function n5Item(clef, history, rng) {
  const keys = BANDS[keyStep(history)], fifths = keys[Math.min(keys.length - 1, Math.floor(rng() * keys.length))];
  const ka = P.keyAlters(fifths), range = P.levelNotes(clef, 'N3');
  const inKey = range.map(n => ({ ...n, alter: ka[n.step] || 0 }));
  const naturals = range.filter(n => ka[n.step]);  // letters the key alters, written natural
  const pool = naturals.length && rng() < NATURAL_SHARE ? naturals : inKey;
  return { clef, note: P.draw(clef, 'N3', noteHistory(history), rng, pool), fifths };
}
function noteItem(levelId, history = [], rng = Math.random) {
  const L = level(levelId), lv = sub(levelId);
  if (L.mode !== 'notes') throw new Error('practice: not a notes level ' + levelId);
  const h = noteHistory(history);
  if (L.clef === 'grand') {
    const clef = rng() < 0.5 ? 'treble' : 'bass';
    return { clef, note: P.draw(clef, lv, h, rng), fifths: 0, grand: true };
  }
  const clef = L.clef;
  if (lv === 'N4') return { clef, note: P.draw(clef, 'N3', h, rng, n4Notes(clef)), fifths: 0 };
  if (lv === 'N5') return n5Item(clef, history, rng);
  return { clef, note: P.draw(clef, lv, h, rng), fifths: 0 };
}

// ---- keys (spec 1.2): K1 major to three sharps or flats, K2 all 15 major, K3 the 15 relative minors, K4 mixed
const KEYS = {
  K1: [-3, -2, -1, 0, 1, 2, 3].map(f => [f, 'major']),
  K2: BANDS[3].map(f => [f, 'major']),
  K3: BANDS[3].map(f => [f, 'minor']),
};
KEYS.K4 = KEYS.K2.concat(KEYS.K3);
// a key as a token the core's weighted draw can compare: its tonic, the octave field telling the mode apart
const token = (f, m) => ({ ...P.tonic(f, m), oct: m === 'minor' ? 1 : 0 });
function keyItem(levelId, history = [], rng = Math.random) {
  const L = level(levelId);
  if (L.mode !== 'keys') throw new Error('practice: not a keys level ' + levelId);
  const keys = KEYS[sub(levelId)], pool = keys.map(([f, m]) => token(f, m));
  const h = (history || []).filter(e => e && e.item && typeof e.item.fifths === 'number' && e.item.mode)
    .map(e => ({ note: token(e.item.fifths, e.item.mode), ok: e.ok }));
  const [fifths, mode] = keys[pool.indexOf(P.draw(null, null, h, rng, pool))];
  const clef = rng() < 0.5 ? 'treble' : 'bass';
  return { clef, fifths, mode, answer: P.tonic(fifths, mode) };
}

// ---- answers: the written note (enharmonics are wrong), the octave only when asked; a key by its tonic's name, or by
// {fifths, mode} when the answer row gives that
function isRight(item, answer, opts = {}) {
  if (!item || !answer) return false;
  if (item.answer && !item.note) {
    if (typeof answer.fifths === 'number') return answer.fifths === item.fifths && (answer.mode || item.mode) === item.mode;
    if (answer.mode && answer.mode !== item.mode) return false;
    return answer.step === item.answer.step && (answer.alter || 0) === (item.answer.alter || 0);
  }
  const n = item.note;
  if (answer.step !== n.step || (answer.alter || 0) !== (n.alter || 0)) return false;
  return !opts.octave || answer.oct === n.oct;
}

// ---- progress: plain counts; ready at 20 answers with at least 18 right (90%) among the last 20
function progressOf(levelId, history = []) {
  level(levelId);
  const h = history || [], last = h.slice(-20);
  const right = h.filter(e => e && e.ok).length, last20Right = last.filter(e => e && e.ok).length;
  return { tried: h.length, right, last20Right, last20Tried: last.length, ready: last.length >= 20 && last20Right >= 18 };
}

const M = { LEVELS, level, noteItem, keyItem, isRight, progressOf, keyStep, NATURAL_SHARE };
if (typeof module !== 'undefined' && module.exports) module.exports = M;
else root.MTPracticeLevels = M;
})(typeof window !== 'undefined' ? window : this);

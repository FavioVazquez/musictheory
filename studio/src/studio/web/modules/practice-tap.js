/* MTTap (practice-tap/1): the reading-practice tool's rhythm timing (owner via the director, 2026-11-29; interfaces:
   handoff/plans/practice-interfaces.md section 3; spec 1.3). Loaded in the page (window.MTTap) and in node for the
   tests (module.exports).
   Units: a bar's onsets are written in quarter notes (onsetsBeats: a quarter = 1, an eighth = 0.5, a dotted quarter
   = 1.5), the same in every metre; the tempo (bpm) counts the bar's beat unit, a quarter or, in 6/8 felt in two, a
   dotted quarter, and beatsPerBar counts that unit (6/8: 2). Times are ms.
   Pure: onsetsMs, clickTimes, latency. In the page: createSession (count one bar in, take the taps, score them with
   MTPractice.scoreTaps) and measureLatency (tap with 8 clicks). Clicks are oscillators scheduled on the AudioContext
   (the tap-along's way, modules.js _taStart), 1320 Hz on the downbeat and 880 Hz otherwise, through MTSound.output()
   so the bus level and mute apply. A session takes an injected AudioContext (ac), clock (now, ms) and timers
   ({setTimeout, clearTimeout}) so the tests drive it with fakes. */
(function (root) {
'use strict';
const UNIT = { quarter: 1, 'dotted-quarter': 1.5, half: 2, eighth: 0.5 };  // the beat unit in quarters
const quarterMs = (bpm, unit) => 60000 / bpm / (UNIT[unit || 'quarter'] || 1);
const ON = 60, NEAR = 140;  // spec 1.3: on time within 60 ms, early or late to 140 ms (MTPractice.scoreTaps)
const LEAD = 120;           // ms between start() and the first click: room to schedule
const TAIL = 400;           // ms after the last bar before the result: a late last tap still counts
const GO = 150;             // "tapping" shows this early, so a tap a little before the first downbeat is taken
const HI = 1320, LO = 880, NOTE = 587.33;  // the click's downbeat and other beats; "Hear it" plays its notes on D5

function onsetsMs(onsetsBeats, bpm, beatUnit = 'quarter') {
  const q = quarterMs(bpm, beatUnit);
  return onsetsBeats.map(b => b * q);
}
// the clicks, ms from the count-in's first: countInBars + bars bars of beatsPerBar beats, the first of each bar down
function clickTimes({ beatsPerBar, bars = 1, countInBars = 1, bpm, beatUnit = 'quarter' }) {
  const beat = 60000 / bpm, out = [];
  void beatUnit;  // the tempo already counts the unit: one click per beat of it
  for (let i = 0; i < (countInBars + bars) * beatsPerBar; i++) out.push({ t: i * beat, down: i % beatsPerBar === 0 });
  return out;
}
// the reader's offset from the clicks: the median, clamped to +-250 ms (0 with no taps)
function latency(offsetsMs) {
  const a = (offsetsMs || []).filter(x => isFinite(x)).slice().sort((x, y) => x - y);
  if (!a.length) return 0;
  const m = a.length % 2 ? a[(a.length - 1) / 2] : (a[a.length / 2 - 1] + a[a.length / 2]) / 2;
  return Math.max(-250, Math.min(250, m)) || 0;
}

// ---- the page side
const glob = typeof globalThis !== 'undefined' ? globalThis : root;
const sound = () => (root && root.MTSound) || glob.MTSound || null;
const core = () => (root && root.MTPractice) || glob.MTPractice ||
  (typeof require === 'function' ? require('./practice-core.js') : null);
const realTimers = { setTimeout: (f, ms) => setTimeout(f, ms), clearTimeout: id => clearTimeout(id) };
const realNow = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());

// one run: plan = {clicks: [{t, down}], notes: [ms] (played with play: true), endMs, score(taps) -> result}, all ms
// from the count-in's first click. API: start(): Promise (resolves with result(), or null when stopped), tap(tMs?)
// (tMs on the now() clock, e.g. an event's timeStamp; default now()), stop(), result(), on('state'|'click', fn);
// on('state', fn) calls fn with the current state at once. state, t0 (the now() time of the first click).
function engine(o, plan) {
  const now = o.now || realNow, tm = o.timers || realTimers, subs = { state: new Set(), click: new Set() };
  let state = 'idle', t0 = null, taps = [], ids = [], nodes = [], ac = null, res = null, settle = null, promise = null;
  const emit = (ev, x) => { for (const f of subs[ev]) { try { f(x); } catch (e) { /* a gone listener */ } } };
  const set = s => { if (state !== s) { state = s; emit('state', s); } };
  const later = (atMs, fn) => ids.push(tm.setTimeout(fn, Math.max(0, atMs - now())));
  function beep(at, freq, peak, len, type) {
    const osc = ac.createOscillator(), g = ac.createGain();
    osc.type = type || 'sine'; osc.frequency.value = freq;
    g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(peak, at + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, at + len);
    osc.connect(g).connect(plan.out); osc.start(at); osc.stop(at + len + 0.02);
    nodes.push({ osc, g, at });
  }
  function begin() {
    const outLat = isFinite(ac.outputLatency) ? ac.outputLatency * 1000 : 0;  // heard this much after it is played
    const at0 = ac.currentTime + LEAD / 1000;
    t0 = now() + LEAD + outLat;
    for (const c of plan.clicks) beep(at0 + c.t / 1000, c.down ? HI : LO, 0.25, 0.06);
    if (o.play) for (const t of plan.notes) beep(at0 + t / 1000, NOTE, 0.3, 0.15, 'triangle');
    set('counting');
    for (const c of plan.clicks) later(t0 + c.t, () => emit('click', { t: c.t, down: c.down }));
    later(t0 + plan.goMs - GO, () => { if (state === 'counting') set('tapping'); });
    later(t0 + plan.endMs + TAIL, finish);
  }
  function finish() {
    if (state !== 'counting' && state !== 'tapping') return;
    if (state === 'counting') set('tapping');  // a run with no count-in still passes through tapping
    res = plan.score(taps.slice());
    set('done'); clear(); settle(res);
  }
  function clear() { for (const id of ids) tm.clearTimeout(id); ids = []; }
  const api = {
    get state() { return state; },
    get t0() { return t0; },
    clicks: plan.clicks,
    on(ev, fn) { if (subs[ev]) { subs[ev].add(fn); if (ev === 'state') fn(state); } return () => subs[ev] && subs[ev].delete(fn); },
    start() {
      if (state === 'counting' || state === 'tapping') return promise;
      clear(); taps = []; res = null; nodes = [];
      const S = sound();
      ac = o.ac || (S && S.context && S.context());
      if (!ac) return Promise.resolve(null);
      plan.out = o.output || (S && S.context && S.output && S.context() === ac && S.output()) || ac.destination;
      promise = new Promise(r => { settle = r; });
      if (ac.state === 'suspended' && ac.resume) {  // resumed inside the press; the clicks scheduled once it runs
        const go = () => { if (settle && state === 'idle') begin(); };
        Promise.resolve(ac.resume()).then(go, go);
      } else begin();
      return promise;
    },
    tap(tMs) {
      if (state !== 'counting' && state !== 'tapping') return false;
      taps.push((tMs == null ? now() : tMs) - t0);
      return true;
    },
    stop() {
      if (state !== 'counting' && state !== 'tapping') return;
      clear();
      const t = ac.currentTime;
      for (const n of nodes) if (n.at > t) { try { n.osc.stop(t); } catch (e) { /* stopped */ } try { n.g.disconnect(); } catch (e) { /* gone */ } }
      set('idle'); const s = settle; settle = null; s && s(null);
    },
    result() { return res; },
  };
  return api;
}

const seqOf = (bar, bars) => { const list = Array.isArray(bar) ? bar : [bar]; const n = bars || list.length; return Array.from({ length: n }, (_, i) => list[i % list.length]); };

// a rhythm run: bar = {onsetsBeats, beatsPerBar, beatUnit} (or a list of bars of one metre, played in turn); bars
// (default 1, or the list's length) bars after countInBars counted in. The result: MTPractice.scoreTaps on the bars'
// onsets against the taps less latencyMs, both ms from the first tapped bar's downbeat, plus {onsetsMs, tapsMs,
// latencyMs}. Taps made during the count-in more than 140 ms before its end are the reader counting along: not scored.
function createSession(o) {
  const seq = seqOf(o.bar, o.bars), first = seq[0], unit = first.beatUnit || 'quarter';
  const bpm = o.bpm || 80, countInBars = o.countInBars == null ? 1 : o.countInBars, lat = o.latencyMs || 0;
  const barMs = first.beatsPerBar * 60000 / bpm, inMs = countInBars * barMs;
  const onsets = [];
  seq.forEach((b, k) => { for (const t of onsetsMs(b.onsetsBeats, bpm, b.beatUnit || unit)) onsets.push(k * barMs + t); });
  const clicks = clickTimes({ beatsPerBar: first.beatsPerBar, bars: seq.length, countInBars, bpm, beatUnit: unit });
  const plan = {
    clicks, notes: onsets.map(t => inMs + t), goMs: inMs, endMs: inMs + seq.length * barMs,
    score(taps) {
      const tapsMs = taps.filter(t => t >= inMs - NEAR).map(t => t - inMs - lat);
      return Object.assign(core().scoreTaps(onsets, tapsMs, { on: ON, near: NEAR }), { onsetsMs: onsets.slice(), tapsMs, latencyMs: lat });
    },
  };
  const s = engine(o, plan);
  s.onsetsMs = onsets.slice(); s.countInMs = inMs; s.barMs = barMs;
  return s;
}

// the latency check (spec 1.3): `clicks` clicks (default 8) at bpm (default 80), no count-in; each click takes the
// nearest tap within 300 ms (or half a beat, if less), each tap once; the result is latency() of those offsets, or null
// when fewer than half the clicks got a tap
function measureLatency(o = {}) {
  const bpm = o.bpm || 80, n = o.clicks || 8, beat = 60000 / bpm, win = Math.min(300, beat / 2);
  const clicks = Array.from({ length: n }, (_, i) => ({ t: i * beat, down: i % 4 === 0 }));
  const plan = {
    clicks, notes: [], goMs: 0, endMs: n * beat,
    score(taps) {
      const used = new Set(), offs = [];
      for (const c of clicks) {
        let best = -1, bd = Infinity;
        taps.forEach((x, i) => { const d = Math.abs(x - c.t); if (!used.has(i) && d <= win && d < bd) { bd = d; best = i; } });
        if (best >= 0) { used.add(best); offs.push(taps[best] - c.t); }
      }
      s.offsets = offs;
      return offs.length >= Math.ceil(n / 2) ? latency(offs) : null;
    },
  };
  const s = engine(Object.assign({}, o, { play: false }), plan);
  s.offsets = [];
  return s;
}

const T = { onsetsMs, clickTimes, latency, createSession, measureLatency, UNIT, ON, NEAR };
if (typeof module !== 'undefined' && module.exports) module.exports = T;
else root.MTTap = T;
})(typeof window !== 'undefined' ? window : this);

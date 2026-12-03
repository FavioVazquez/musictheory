// Web Audio: sampled instruments (VSCO 2 CE, CC0), a generated room per era, a look-ahead scheduler and a loudness
// meter. Nothing here starts without a click: the AudioContext is created inside the sound button's handler.
import { eraAt } from './eras.js';
import { ROOT } from './i18n/index.js';

const BASE = `${ROOT}audio/`;   // ../audio/ from the Spanish page (es/)

// how each piece's parts are played. Staves are numbered from the top.
function instrumentFor(voice, staff, staves, midi) {
  if (voice === 'piano') return 'piano';
  if (voice === 'strings') {
    if (staff === staves) return midi < 40 ? 'cellos' : 'cellos';
    if (staff === 1 || staff === 2) return midi < 55 ? 'violas' : 'violins';
    return midi < 48 ? 'cellos' : 'violas';
  }
  return 'organ';
}

// a room: decaying stereo noise, darker as the tone falls, with a short pre-delay. Generated, so nothing to licence.
function roomIR(ctx, { sec, tone }) {
  const sr = ctx.sampleRate, n = Math.floor(sr * (sec + 0.2)), pre = Math.floor(sr * 0.018);
  const buf = ctx.createBuffer(2, n, sr);
  for (let c = 0; c < 2; c++) {
    const d = buf.getChannelData(c);
    let lp = 0; const a = 0.08 + tone * 0.55;
    for (let i = pre; i < n; i++) {
      const t = (i - pre) / sr;
      lp += a * ((Math.random() * 2 - 1) - lp);
      d[i] = lp * Math.pow(10, (-60 / 20) * (t / sec)) * (t < 0.06 ? t / 0.06 : 1);
    }
  }
  return buf;
}

export class Sound {
  constructor() { this.ctx = null; this.buffers = new Map(); this.loading = new Map(); this.voices = new Set(); this.rooms = []; this.level = 0; this.on = false; }

  async start() {
    if (!this.ctx) {
      // the page's one sound bus (MTSound: the site's level, mute, M key and fades); a standalone context only if absent
      const MT = window.MTSound;
      this.ctx = MT ? MT.context() : new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' });
      const ctx = this.ctx;
      this.master = ctx.createGain(); this.master.gain.value = 0;
      this.comp = ctx.createDynamicsCompressor(); this.comp.threshold.value = -14; this.comp.ratio.value = 3; this.comp.attack.value = 0.01; this.comp.release.value = 0.25;
      this.dry = ctx.createGain(); this.dry.gain.value = 0.8;
      this.analyser = ctx.createAnalyser(); this.analyser.fftSize = 1024; this.meter = new Float32Array(1024);
      this.bus = ctx.createGain();
      this.bus.connect(this.dry).connect(this.comp);
      this.comp.connect(this.master).connect(MT ? MT.output() : ctx.destination);
      this.master.connect(this.analyser);
      this.manifest = await (await fetch(BASE + 'samples.json')).json();
    }
    if (this.ctx.state !== 'running') await this.ctx.resume();
    this.on = true;
    const MT = window.MTSound;
    if (MT) { if (MT.muted) MT.setMuted(false); this._mtP = MT.claim({ fadeOut: () => this.stop() }); MT.fadeIn(this.master, { to: 0.9 }); }   // 0.5 s in, at the site's level
    else { this.master.gain.cancelScheduledValues(this.ctx.currentTime); this.master.gain.setTargetAtTime(0.9, this.ctx.currentTime, 0.25); }
  }
  stop() {
    if (!this.ctx) return;
    this.on = false;
    const MT = window.MTSound;
    if (MT) { MT.fadeOut(this.master); if (this._mtP) MT.release(this._mtP); }   // 0.15 s out
    else { this.master.gain.cancelScheduledValues(this.ctx.currentTime); this.master.gain.setTargetAtTime(0, this.ctx.currentTime, 0.12); }
    this.hush(0.3);
  }

  // one room per era, cross-faded as the line moves on
  setEra(year) {
    if (!this.ctx) return;
    const e = eraAt(year), key = e.name;
    if (this.roomKey === key) return;
    this.roomKey = key;
    const t = this.ctx.currentTime;
    for (const r of this.rooms) { r.gain.gain.setTargetAtTime(0, t, 0.8); setTimeout(() => { try { r.conv.disconnect(); r.gain.disconnect(); } catch (_) {} }, 6000); }
    const conv = this.ctx.createConvolver(); conv.buffer = roomIR(this.ctx, e.room);
    const gain = this.ctx.createGain(); gain.gain.value = 0; gain.gain.setTargetAtTime(e.room.wet, t, 0.8);
    this.bus.connect(conv).connect(gain).connect(this.comp);
    this.rooms = [{ conv, gain }];
  }

  nearest(inst, midi) {
    const list = this.manifest?.[inst] || [];
    let best = list[0], d = Infinity;
    for (const m of list) { const dd = Math.abs(m - midi) + (m < midi ? 0.25 : 0); if (dd < d) { d = dd; best = m; } }
    return best;
  }
  // fetch and decode the samples a piece needs; resolves when all are ready
  async prepare(piece) {
    if (!this.ctx || !this.manifest) return;
    const need = new Set();
    const staves = Math.max(...piece.notes.map((n) => n.staff));
    for (const n of piece.notes) { const inst = instrumentFor(piece.P.voice, n.staff, staves, n.midi); need.add(`${inst}/${this.nearest(inst, n.midi)}`); }
    if (piece.P.voice === 'strings') for (const n of piece.notes) if (n.staff === staves) need.add(`organ/${this.nearest('organ', n.midi)}`);
    await Promise.all([...need].map((k) => this.load(k)));
  }
  load(key) {
    if (this.buffers.has(key)) return Promise.resolve(this.buffers.get(key));
    if (this.loading.has(key)) return this.loading.get(key);
    const pr = fetch(`${BASE}${key}.m4a`).then((r) => r.arrayBuffer()).then((ab) => this.ctx.decodeAudioData(ab)).then((b) => {
      // skip the encoder's priming silence: start at the first audible sample
      const d = b.getChannelData(0); let s = 0; while (s < d.length && Math.abs(d[s]) < 0.002) s++;
      const rec = { b, offset: Math.max(0, s - 32) / b.sampleRate };
      this.buffers.set(key, rec); return rec;
    }).catch(() => null);
    this.loading.set(key, pr);
    return pr;
  }

  // play one note at audio time `when` for `dur` seconds
  note(piece, n, when, dur, vel = 0.7) {
    if (!this.ctx) return;
    const staves = piece.staves || (piece.staves = Math.max(...piece.notes.map((x) => x.staff)));
    const inst = instrumentFor(piece.P.voice, n.staff, staves, n.midi);
    this.voice(inst, n.midi, when, dur, vel * (inst === 'organ' ? 0.55 : inst === 'piano' ? 0.8 : 0.75));
    if (piece.P.voice === 'strings' && n.staff === staves) this.voice('organ', n.midi, when, dur, vel * 0.28);
  }
  voice(inst, midi, when, dur, vel) {
    const s = this.nearest(inst, midi), rec = this.buffers.get(`${inst}/${s}`);
    if (!rec) { this.load(`${inst}/${s}`); return; }
    const ctx = this.ctx, src = ctx.createBufferSource(); src.buffer = rec.b;
    src.playbackRate.value = Math.pow(2, (midi - s) / 12);
    const g = ctx.createGain(); const atk = inst === 'organ' ? 0.035 : inst === 'piano' ? 0.004 : 0.06, rel = inst === 'organ' ? 0.22 : inst === 'piano' ? 0.45 : 0.32;
    const end = when + Math.max(0.08, dur);
    g.gain.setValueAtTime(0, when); g.gain.linearRampToValueAtTime(vel, when + atk);
    g.gain.setValueAtTime(vel, end); g.gain.setTargetAtTime(0, end, rel / 3);
    // a little stereo place by register, as if the parts stood in a row
    const pan = ctx.createStereoPanner ? ctx.createStereoPanner() : null;
    if (pan) { pan.pan.value = Math.max(-0.5, Math.min(0.5, (midi - 62) / 40)); src.connect(g).connect(pan).connect(this.bus); } else src.connect(g).connect(this.bus);
    src.start(when, rec.offset); src.stop(end + rel * 2);
    const v = { src, g }; this.voices.add(v); src.onended = () => this.voices.delete(v);
  }
  hush(t = 0.08) {
    if (!this.ctx) return;
    const now = this.ctx.currentTime;
    for (const v of this.voices) { try { v.g.gain.cancelScheduledValues(now); v.g.gain.setTargetAtTime(0, now, t / 3); v.src.stop(now + t * 2); } catch (_) {} }
  }

  // loudness 0..1 from the master bus, smoothed
  loudness() {
    if (!this.analyser || !this.on) return 0;
    this.analyser.getFloatTimeDomainData(this.meter);
    let s = 0; for (let i = 0; i < this.meter.length; i++) s += this.meter[i] * this.meter[i];
    const rms = Math.sqrt(s / this.meter.length), db = 20 * Math.log10(rms + 1e-6);
    const v = Math.max(0, Math.min(1, (db + 42) / 34));
    this.level += (v - this.level) * (v > this.level ? 0.35 : 0.06);
    return this.level;
  }
  get now() { return this.ctx ? this.ctx.currentTime : performance.now() / 1000; }
}

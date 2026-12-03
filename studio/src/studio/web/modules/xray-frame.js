/* xray-frame.js: the runtime of an sm-xray frame page (studio/src/studio/xray.py writes the page; design spec 3.5,
   section 12). It stands in for showtime's stage, gives xray.js and the mechanism the hooks they call (ST.info,
   onSeek, waitFor, progress, ease), serves the job's three files from the page's inline JSON (no request, works from
   disk), and draws each frame on the clip's own clock: while playing, the clip's presented frame; paused, the frame
   the clip is seeked to. The film's sound goes through the page's MTSound (0.5 s in, 0.15 s out, the level and mute
   the host forwards). The bridge (postMessage with the host, type "mt-xray"):
     host -> frame: {cmd: "play" | "pause" | "seek", t (ms)} and {cmd: "level", volume, muted}
     frame -> host: {ev: "ready", duration_ms, width, height}, {ev: "state", playing, t (ms)}, {ev: "error", message} */
(function () {
'use strict';
const B = window.__XRAY_FRAME, SND = window.MTSound;
// the site's look over showtime's own palette, as the drawing is painted (showtime's code is not changed): its
// colours mapped to the era's ink, paper and accent (or the night), and its strip legend's "red" read as "lit"
(function recolor(M) {
  if (!M) return;
  const RGB = new Map(M.rgb.map(([a, b]) => [a.join(','), b.join(',')])), HEX = {};
  for (const [k, v] of Object.entries(M.hex || {})) HEX[k.toLowerCase()] = v;
  const map = v => {
    if (typeof v !== 'string') return v;
    const hx = HEX[v.trim().toLowerCase()]; if (hx) return hx;
    return v.replace(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/gi, (m, r, g, b) => { const t = RGB.get(`${r},${g},${b}`); return t ? m.slice(0, m.indexOf('(') + 1) + t : m; });
  };
  const P = CanvasRenderingContext2D.prototype;
  for (const prop of ['fillStyle', 'strokeStyle', 'shadowColor']) {
    const d = Object.getOwnPropertyDescriptor(P, prop);
    Object.defineProperty(P, prop, { configurable: true, enumerable: d.enumerable, get: d.get, set(v) { d.set.call(this, map(v)); } });
  }
  const acs = CanvasGradient.prototype.addColorStop; CanvasGradient.prototype.addColorStop = function (o, c) { return acs.call(this, o, map(c)); };
  for (const fn of ['fillText', 'strokeText', 'measureText']) {
    const f = P[fn]; P[fn] = function (t, ...a) { return f.call(this, typeof t === 'string' ? t.replace(/\bRED = /g, 'LIT = ').replace(/\bred = /g, 'lit = ') : t, ...a); };
  }
})(B.cmap);
window.CUE = { scan: -1, scan_end: 0, labels: -1, endcard: 1e9 };  // the page shows the inside at once: no scan, no end card
// the job's files, from the page (xray.js fetches xray.json, showtime.json and notes.json, nothing else)
window.fetch = u => {
  const k = String(u).split('?')[0].split('/').pop();
  if (Object.prototype.hasOwnProperty.call(B.json, k)) {
    const v = B.json[k];
    return Promise.resolve(new Response(v == null ? 'null' : JSON.stringify(v), { status: v == null ? 404 : 200, headers: { 'Content-Type': 'application/json' } }));
  }
  return Promise.reject(new Error('the X-ray frame page makes no requests'));
};
const seekers = [], waits = [];
const clamp01 = k => Math.max(0, Math.min(1, k));
window.ST = {
  info: () => ({ width: B.W, height: B.H, fps: B.fps, duration: B.duration }),
  onSeek: f => { seekers.push(f); },
  waitFor: (p, what) => { waits.push(Promise.resolve(p).catch(e => { post({ ev: 'error', message: `${what}: ${e && e.message || e}` }); throw e; })); },
  progress: (t, a, b, ease) => { const k = b <= a ? (t >= b ? 1 : 0) : clamp01((t - a) / (b - a)); return ease ? ease(k) : k; },
  ease: { inOutCubic: k => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2), inOutSine: k => -(Math.cos(Math.PI * k) - 1) / 2,
          outCubic: k => 1 - Math.pow(1 - k, 3), inOutQuad: k => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2) },
};
const post = m => { try { parent.postMessage({ type: 'mt-xray', ...m }, '*'); } catch (e) { /* no host */ } };
let clip, clipx, OFF = 0, LAST = 0, playing = false, lastF = -1;
const filmT = ct => Math.max(0, ct - OFF);
const frameOf = ct => Math.max(0, Math.min(LAST, Math.floor((ct - OFF) * B.fps + 0.01)));
function draw(ct) {
  const f = frameOf(ct);
  if (Math.abs(clipx.currentTime - clip.currentTime) > 0.08) clipx.currentTime = clip.currentTime;
  if (f !== lastF) { lastF = f; for (const s of seekers) s(f / B.fps, f); }
  post({ ev: 'state', playing: !clip.paused, t: Math.round(filmT(ct) * 1000) });
}
function loop(now, md) {
  if (clip.paused) return;
  draw(md && typeof md.mediaTime === 'number' ? md.mediaTime : clip.currentTime);
  if (clip.requestVideoFrameCallback) clip.requestVideoFrameCallback(loop); else requestAnimationFrame(loop);
}
function fit() {  // the film's stage, scaled to the frame's width
  const st = document.getElementById('stage'), k = (document.documentElement.clientWidth || B.W) / B.W;
  st.style.transform = `scale(${k})`;
}
window.__xrayStart = () => {
  clip = document.getElementById('clip'); clipx = document.getElementById('clipx');
  fit(); addEventListener('resize', fit);
  clip.addEventListener('play', () => { playing = true; clipx.play().catch(() => {}); if (clip.requestVideoFrameCallback) clip.requestVideoFrameCallback(loop); else requestAnimationFrame(loop); });
  clip.addEventListener('pause', () => { playing = false; clipx.pause(); draw(clip.currentTime); });
  clip.addEventListener('ended', () => { post({ ev: 'ended', t: Math.round(filmT(clip.currentTime) * 1000) }); });
  clip.addEventListener('seeked', () => { clipx.currentTime = clip.currentTime; draw(clip.currentTime); });
  Promise.all(waits).then(() => {
    OFF = parseFloat(clip.getAttribute('data-offset')) || B.off || 0;  // xray.js sets it from "xray".offset_frames
    const ready = () => {
      LAST = Math.max(0, Math.floor((clip.duration - OFF) * B.fps));
      draw(clip.currentTime);
      post({ ev: 'ready', duration_ms: Math.round(filmT(clip.duration) * 1000), width: B.W, height: B.H });
    };
    if (clip.readyState >= 1) ready(); else clip.addEventListener('loadedmetadata', ready, { once: true });
  }).catch(() => {});
  addEventListener('message', e => {
    const m = e.data; if (!m || m.type !== 'mt-xray' || e.source !== parent) return;
    if (m.cmd === 'level') { if (typeof m.volume === 'number' && Math.abs(m.volume - SND.volume) > 1e-6) SND.setVolume(m.volume); if (typeof m.muted === 'boolean' && m.muted !== SND.muted) SND.setMuted(m.muted); }
    else if (m.cmd === 'play') { if (clip.ended) clip.currentTime = OFF; SND.play(clip).catch(err => post({ ev: 'error', message: String(err) })); }
    else if (m.cmd === 'pause') SND.pause(clip);
    else if (m.cmd === 'seek') { clip.currentTime = OFF + Math.max(0, m.t || 0) / 1000 + 0.5 / B.fps; SND.jumped(clip); }
  });
};
})();

/* livefig-frame.js: the mount of an sm-livefig frame page (studio/src/studio/livefig.py writes the page; design spec
   3.5, section 12.2): showtime's Figure.mount in the house style, the idle tour off and the board still at rest
   (its reduced mode), and the bridge with the host (postMessage, type "mt-livefig"):
     host -> frame: {cmd: "step", i}
     frame -> host: {ev: "ready" | "step", step, steps, labels}
   The page's own #embed mode posts {type: "showtime-xray:size", height} for the frame's height. */
(function () {
'use strict';
const B = window.__LIVEFIG, SC = window.SCENE;
const T = (k, v) => MT_I18N.t(k, v);  // livefig.py writes web/i18n.js and this page's few words before this script
if (!SC) return;
const I = SC.interactive || (SC.interactive = {});
I.tour = [];  // the idle tour would loop visibly (spec 10.1, 12.2): off
// reduced: showtime's still mode: the tour never starts and the board stays at rest; a step the reader runs shows its
// settled state (showtime has no "move only while a step runs" mode: its live loops run whenever the clock does)
const F = window.Figure && window.Figure.mount(SC, { theme: B.theme, look: B.look, reduced: true });
const steps = () => I.steps || [];
const labels = () => steps().map((s, k) => String(s.kicker || s.label || s.title || s.id || T('modules.lf.step_n', { n: k + 1 })).replace(/\*/g, ''));
const post = m => { try { parent.postMessage({ type: 'mt-livefig', ...m }, '*'); } catch (e) { /* no host */ } };
let last = null;
const tick = () => {
  const s = F && F.S ? F.S.step : 0;
  if (s !== last) { post({ ev: last == null ? 'ready' : 'step', step: s, steps: steps().length, labels: labels() }); last = s; }
};
tick(); setInterval(tick, 200);
addEventListener('message', e => {
  const m = e.data; if (!m || m.type !== 'mt-livefig' || e.source !== parent) return;
  if (m.cmd === 'step' && F && steps().length) F.enter(Math.max(0, Math.min(steps().length - 1, m.i | 0)));
});
})();

/* Reading music plates (the basics page and the lessons): their sound (course lane, 2026-12-01; spec reading-basics-spec.md section 6).
   Play: the plate's own sound, whole, through the site's sound bus (MTSound.playClip: one sound at a time, fades, the
   bar's volume; muted, the bus's own "Sound is off · Turn on" asks first, through data-mt-play). A second press stops.
   Tap a note: that note's span of the same sound, as a reading guide's tap does, its head marked while it sounds.
   Figures carry data-src (media/ID.mp3) and data-notes ([[id, t0 s, t1 s], ...], the plate's JSON). */
(function () {
  'use strict';
  // a wide plate's box scrolls sideways only on a narrow screen: there it is a focusable region named "Score, scrolls
  // sideways"; where it fits (a desktop, or a closed Deeper box) it is no tab stop at all (design 2026-12-01)
  // While it scrolls, data-fade names the edge(s) with more to see ("r", "l", "l r"), and the CSS fades that edge out over
  // 24 px: Safari on a Mac hides scrollbars, and a scrolling plate looked cut off (design 2026-12-01)
  var boxes = document.querySelectorAll('.rp-box.rp-wide');
  function fade(box) {
    var max = box.scrollWidth - box.clientWidth, x = box.scrollLeft, f = [];
    if (max > 1) { if (x > 1) f.push('l'); if (x < max - 1) f.push('r'); }
    if (f.length) box.setAttribute('data-fade', f.join(' ')); else box.removeAttribute('data-fade');
  }
  function fit(box) {
    if (box.scrollWidth > box.clientWidth + 1) {
      box.setAttribute('tabindex', '0'); box.setAttribute('role', 'region');
      var l = box.getAttribute('data-scroll-label');
      if (l) { box.setAttribute('aria-label', l); box.removeAttribute('aria-labelledby'); }
    } else {
      box.removeAttribute('tabindex'); box.removeAttribute('role'); box.removeAttribute('aria-label'); box.removeAttribute('aria-labelledby');
    }
    fade(box);
  }
  if (boxes.length) {
    for (var k = 0; k < boxes.length; k++) {
      fit(boxes[k]);
      boxes[k].addEventListener('scroll', function (e) { fade(e.currentTarget); }, { passive: true });
    }
    if (window.ResizeObserver) {
      var ro = new ResizeObserver(function (es) { for (var i = 0; i < es.length; i++) fit(es[i].target); });
      for (var m = 0; m < boxes.length; m++) ro.observe(boxes[m]);
    } else window.addEventListener('resize', function () { for (var i = 0; i < boxes.length; i++) fit(boxes[i]); });
  }
})();
(function () {
  'use strict';
  var S = window.MTSound;
  if (!S || !S.playClip) return;
  var cur = null;   // {fig, clip}

  function notes(fig) {
    if (!fig._n) { try { fig._n = JSON.parse(fig.getAttribute('data-notes') || '[]'); } catch (e) { fig._n = []; } }
    return fig._n;
  }
  function mark(fig, id) {
    var on = fig.querySelectorAll('.rp-on');
    for (var i = 0; i < on.length; i++) on[i].classList.remove('rp-on');
    if (!id) return;
    var els = fig.querySelectorAll('g.note[data-id="' + id + '"]');
    for (var j = 0; j < els.length; j++) els[j].classList.add('rp-on');
  }
  function reset(fig) {
    var b = fig.querySelector('.rp-play');
    if (b) b.setAttribute('aria-pressed', 'false');
    fig.classList.remove('is-playing');
    mark(fig, null);
  }
  function stop() {
    if (!cur) return;
    var c = cur; cur = null;
    try { c.clip.stop(); } catch (e) { /* gone */ }
    reset(c.fig);
  }
  function play(fig, t0, t1, id, src) {
    stop();
    var me = { fig: fig };
    // a tap's note starts at once (fadeIn 0.03 s, studio's playClip option): the bus's 0.5 s fade-in left a short tapped
    // note 3.5-11.6 dB under the same note in Play (studio's sound gate on cc81a3e); a Play keeps the bus's fade
    me.clip = S.playClip(src || fig.getAttribute('data-src'), t0, t1, {
      fadeIn: id ? 0.03 : undefined,
      onEnd: function () { if (cur === me) cur = null; reset(fig); }
    });
    cur = me;
    if (id) mark(fig, id);
    else { fig.querySelector('.rp-play').setAttribute('aria-pressed', 'true'); fig.classList.add('is-playing'); }
  }

  // a tap a little off the notehead (a finger, a thin stem) still finds its note: the nearest within 10 px
  function near(t, e) {
    var svg = t.closest('figure.rd-plate[data-src] svg.rp-svg'); if (!svg) return null;
    var best = null, bd = 1e9, gs = svg.querySelectorAll('g.note[data-id]');
    for (var i = 0; i < gs.length; i++) {
      var r = gs[i].getBoundingClientRect();
      var dx = Math.max(r.left - e.clientX, 0, e.clientX - r.right), dy = Math.max(r.top - e.clientY, 0, e.clientY - r.bottom);
      var d = Math.max(dx, dy);
      if (d <= 10 && d < bd) { bd = d; best = gs[i]; }
    }
    return best;
  }
  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var btn = t.closest('.rp-play');
    if (btn) {
      var fig = btn.closest('figure.rd-plate');
      if (cur && cur.fig === fig && btn.getAttribute('aria-pressed') === 'true') { stop(); return; }
      play(fig, 0, null, null);     // muted: MTSound's capture handler asked first (data-mt-play)
      return;
    }
    var g = t.closest('figure.rd-plate[data-src] g.note[data-id]') || near(t, e);
    if (!g) return;
    var f = g.closest('figure.rd-plate'), id = g.getAttribute('data-id'), ns = notes(f), n = null;
    // the note alone from the plate's tap sprite (each note rendered on its own, at the plate's gain), when it has one
    var ts = f.getAttribute('data-tap-src');
    if (ts) {
      if (!f._t) { try { f._t = JSON.parse(f.getAttribute('data-tap-notes') || '[]'); } catch (x) { f._t = []; } }
      for (var j = 0; j < f._t.length; j++) if (f._t[j][0] === id) {
        var tn = f._t[j];
        S.ask(g).then(function (ok) { if (ok) play(f, tn[1] * 1000, tn[2] * 1000, id, ts); });
        return;
      }
    }
    for (var i = 0; i < ns.length; i++) if (ns[i][0] === id) { n = ns[i]; break; }
    if (!n) return;
    // the note alone: the clip ends at the note's own end, its fade out (MTSound's 0.15 s) inside the note. A plate's notes
    // touch, so the 0.35 s floor and the 150 ms after the end played the next note's attack over this one's tail (the owner
    // on Lesson 0 ES p-steps-leaps, director 2026-12-01; Q-TAP counts the onsets at the destination)
    // A grace note or an ornament's quick note (under 0.2 s) keeps 0.2 s, so the fade fits and it sounds at all.
    var a = n[1] * 1000, b = Math.max(n[2] * 1000, a + 200);
    S.ask(g).then(function (ok) { if (ok) play(f, a, b, id); });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && cur) stop(); });
})();

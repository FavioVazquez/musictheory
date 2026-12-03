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
    if (max > 1) { if (x > 0.5) f.push('l'); if (x < max - 0.5) f.push('r'); }   // a 9 px scroll (p-dots 289 in 280 at 320) shows both at 1 px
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
  // a tapped note plays from the decoded file on the bus's Web Audio output, not by seeking an <audio> (studio's tap-level
  // finding, 2026-12-02): Chrome lands a deep seek a little off (taps from 13 s on came out 1.0-2.7 dB under), and a fade
  // in starting on the onset cost fast attacks 1.5-2.5 dB. The clip starts PRE = 45 ms before the onset (a tap sprite has
  // at least 0.1 s of silence before each note), so its 0.03 s fade in is over before the attack, and it ends at the
  // note's end with MTSound's 0.15 s fade out inside it. Q-TAP holds every tap to this clip computed from the file.
  var PRE = 0.045, FI = 0.03, FO = S.FADE_OUT || 0.15, dec = {};
  function load(src) {
    if (!dec[src]) dec[src] = fetch(src).then(function (r) { return r.arrayBuffer(); }).then(function (b) {
      return new Promise(function (res, rej) { S.context().decodeAudioData(b, res, rej); });
    });
    return dec[src];
  }
  function tapClip(src, a, z, onEnd) {      // a, z in seconds; returns {stop()}
    var c = S.context(), out = S.output(), over = false, node = null, g = null, owner = null;
    var end = function () { if (over) return; over = true; S.release(owner); onEnd(); };
    var me = {
      stop: function () {
        if (over) return;
        if (g) { var t = c.currentTime; g.gain.cancelScheduledValues(t); g.gain.setValueAtTime(g.gain.value, t); g.gain.linearRampToValueAtTime(0, t + FO); }
        var nd = node; setTimeout(function () { try { if (nd) nd.stop(); } catch (e) { /* gone */ } }, FO * 1000 + 30);
        end();
      }
    };
    owner = S.claim({ fadeOut: me.stop });
    if (c.state !== 'running') c.resume();
    load(src).then(function (buf) {
      if (over) return;
      var t0 = Math.max(0, a - PRE), dur = Math.max(0.1, Math.min(z, buf.duration) - t0), s = c.currentTime + 0.02;
      g = c.createGain(); g.connect(out);
      node = c.createBufferSource(); node.buffer = buf; node.connect(g);
      g.gain.setValueAtTime(0, s); g.gain.linearRampToValueAtTime(1, s + FI);
      g.gain.setValueAtTime(1, s + Math.max(FI, dur - FO)); g.gain.linearRampToValueAtTime(0, s + dur);
      node.onended = end;
      node.start(s, t0, dur);
    }, end);
    return me;
  }
  function play(fig, t0, t1, id, src) {
    stop();
    var me = { fig: fig }, done = function () { if (cur === me) cur = null; reset(fig); };
    // a tap: its note alone, from the decoded file (above); a Play: the whole sound through the bus's clip, its fade kept
    if (id) me.clip = tapClip(src || fig.getAttribute('data-src'), t0 / 1000, t1 / 1000, done);
    else me.clip = S.playClip(src || fig.getAttribute('data-src'), t0, t1, { onEnd: done });
    cur = me;
    if (id) mark(fig, id);
    else { fig.querySelector('.rp-play').setAttribute('aria-pressed', 'true'); fig.classList.add('is-playing'); }
  }

  // the note a tap means (studio on ES basics p-accidentals, 2026-12-02: a tap on a5's head hit a bare path, and a4's
  // g.note box, wider for its longer ES label, covered a5's head, so a4 played): every note is measured by its notehead's
  // box (its g's box when it has no head), within 10 px, and a tie goes to the nearest head centre. A tap on a head plays
  // that head's note; with no head within 10 px, the nearest note by its whole box (a stem, an accidental, a label).
  // course.js's score excerpts pick the same way (its pick()).
  function pick(t, e, root) {
    var h = t.closest('g.notehead'), own = h && h.closest('g.note[data-id]');
    if (own && root.contains(own)) return own;
    var gs = root.querySelectorAll('g.note[data-id]');
    // first by heads; with no head within 10 px, by whole notes (a tap on a stem's middle, a label, a group's centre)
    function near(byHead) {
      var best = null, bd = 1e9, bc = 1e9;
      for (var i = 0; i < gs.length; i++) {
        var hd = gs[i].querySelector('g.notehead'), r = ((byHead && hd) || gs[i]).getBoundingClientRect();
        if (!r.width && !r.height) continue;
        var d = Math.max(Math.max(r.left - e.clientX, 0, e.clientX - r.right), Math.max(r.top - e.clientY, 0, e.clientY - r.bottom));
        if (d > 10) continue;
        var hr = (hd || gs[i]).getBoundingClientRect(), c = Math.hypot(e.clientX - (hr.left + hr.right) / 2, e.clientY - (hr.top + hr.bottom) / 2);
        if (d < bd - 0.5 || (d <= bd + 0.5 && c < bc)) { bd = d; bc = c; best = gs[i]; }
      }
      return best;
    }
    return near(true) || near(false);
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
    var svg = t.closest('figure.rd-plate[data-src] svg.rp-svg');
    var g = svg && pick(t, e, svg);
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

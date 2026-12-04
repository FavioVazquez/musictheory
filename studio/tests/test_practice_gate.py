"""Reading practice, design's QA gate on f0fe87c (design/critique/2026-12-03-qa-practice-f0fe87c.md, design 5026d2d): one
check per finding, in a headless browser on test_practice_panel's page (EN and ES, the catalogue's strings):
- P1-1 rhythm: after a result, Next is on and brings a bar (and Enter, with no session live and focus off a button);
- P2-1 piano marks: a marked black key (right or yours) differs from an unmarked one and shows its name; a marked white
  key stays light (it never reads as a black key);
- P2-2 piano in dark: the keys keep their colours (white keys light, black keys dark), as the staff keeps its paper;
- P2-3 piano range: the board holds the level's range only; at 1440, 390 and 320 no row is wider than the panel, no
  white key is under 24 px, every note of the level has its key in view; the grand staff draws a bass row and a
  treble row;
- P2-4 keyboard: after an answer by Enter on a letter (right: the next note comes; wrong: Enter for Next) focus stays in
  the panel and the next typed letter counts; on a desktop the keyboard line shows under the answers, on a phone not;
- P2-5 Hear and name: its switch says its state (aria-pressed) also after a reload; "Hear the note again" replays and
  leaves the mode on; the box says what to do; the answer's note is hushed before the next prompt sounds;
- P2-6 ES: "Letras" sticks on the next note, for the letters and the piano;
- P2-7 muted: the "Sound is off" chip covers no control and not the answer line;
- P2-8 a #practice= link to the level already open brings the panel back into view;
- chips (found in the shots of b19c6cb): two marked neighbour keys (F#4/G#4, C5/D5) keep their names apart, EN+ES, 1440/390/320;
- P3: no octave on the right name below N2 (the reader's has none either); no MIDI button without Web MIDI; after Skip
  the timing button keeps "Tap with the clicks"."""
import json
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest

from studio import i18n
from test_practice_panel import CHROME, NEEDS, PLAYWRIGHT, _site

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio', '--autoplay-policy=no-user-gesture-required'] });
const base = process.argv[2], out = {};
const put = (k, ok, d) => { (out[k] = out[k] || []).push({ ok: !!ok, d }); };
const lum = c => { const m = (c.match(/[\d.]+/g) || []).map(Number); if (/oklch/.test(c)) return m[0] > 1 ? m[0] / 100 : m[0];
  const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
async function page(lang, w, opts = {}) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 }, isMobile: w < 800, hasTouch: w < 800, colorScheme: opts.theme || 'light', reducedMotion: 'reduce' });
  await ctx.addInitScript(() => { window.__vis = e => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden'; });
  await ctx.addInitScript(o => { try { if (!sessionStorage.getItem('__fresh')) { localStorage.clear(); sessionStorage.setItem('__fresh', '1'); } localStorage.setItem('mt-theme', o.theme || 'light'); } catch (e) {}
    if (o.noMidi) { try { delete Navigator.prototype.requestMIDIAccess; } catch (e) {} navigator.requestMIDIAccess = undefined; }
    else navigator.requestMIDIAccess = () => Promise.resolve({ inputs: new Map(), onstatechange: null }); }, opts);
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('dialog', d => d.accept());
  await p.goto(`${base}${lang}.html`, { waitUntil: 'load' }); await p.waitForTimeout(700);
  if (opts.theme === 'dark') await p.evaluate(() => document.documentElement.setAttribute('data-theme', 'dark'));
  return { ctx, p, errs };
}
const ev = (p, f, a) => p.evaluate(f, a);
// the page may scroll smoothly (the site's scroll-behavior): wait until scrollY holds for 250 ms (at most 4 s)
const settle = async p => { let y = -1, same = 0; for (let i = 0; i < 80 && same < 5; i++) { await p.waitForTimeout(50); const n = await p.evaluate(() => scrollY); same = n === y ? same + 1 : 0; y = n; } };
const tried = p => ev(p, () => window.__p.stats().tried);

// ---- EN 1440, desktop
{
  const { ctx, p, errs } = await page('en', 1440);
  // P1-1: a rhythm result, then Next
  await ev(p, () => window.__p.setLevel('rhythm-R1')); await p.waitForTimeout(300);
  const r1 = await ev(p, async () => { const P = window.__p; const res = await P.startRhythm({ bpm: 300 }); const nx = document.querySelector('#p .pr-next');
    return { res: !!res, nextOn: !nx.disabled }; });
  put('P1-1', r1.res && r1.nextOn, { after_result: r1 });
  if (r1.nextOn) {
    await p.locator('#p .pr-next').click(); await p.waitForTimeout(300);
    const r2 = await ev(p, () => { const P = window.__p; return { bar: !!document.querySelector('#p .pr-bar svg'), start: !document.querySelector('#p .pr-start').disabled, say: document.querySelector('#p .pr-say').textContent }; });
    put('P1-1', r2.bar && r2.start && !r2.say, { after_next: r2 });
    await ev(p, () => window.__p.startRhythm({ bpm: 300 }));
    await ev(p, () => { const s = document.querySelector('#p .pr-staffbox'); document.querySelector('#p').focus(); document.activeElement.blur(); });
    await ev(p, () => document.querySelector('#p .pr-desc').setAttribute('tabindex', '-1'));
    await p.locator('#p .pr-desc').focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(300);
    put('P1-1', await ev(p, () => !document.querySelector('#p .pr-start').disabled && document.querySelector('#p .pr-next').disabled && !document.querySelector('#p .pr-say').textContent), 'Enter with no session live brings a new bar');
  }
  // P3-2: after Skip, the timing button keeps "Tap with the clicks"
  await p.locator('#p .pr-latskip').click(); await p.waitForTimeout(100);
  put('P3-2', true, await ev(p, () => document.querySelector('#p .pr-latgo').textContent));
  // P2-4: focus after answers by Enter, and the next typed letter
  await ev(p, () => window.__p.setLevel('treble-N1')); await p.waitForTimeout(200);
  let it = await ev(p, () => window.__p.item.note);
  await p.locator(`#p .pr-letter[data-step="${it.step}"]`).focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(1000);
  let f = await ev(p, () => ({ inside: document.querySelector('#p').contains(document.activeElement), tag: document.activeElement.tagName }));
  it = await ev(p, () => window.__p.item.note); let t0 = await tried(p);
  await p.keyboard.press(it.step.toLowerCase()); await p.waitForTimeout(200);
  put('P2-4', f.inside && (await tried(p)) === t0 + 1, { right_then_type: f });
  await p.waitForTimeout(900);
  it = await ev(p, () => window.__p.item.note); const wrong = 'CDEFGAB'[('CDEFGAB'.indexOf(it.step) + 2) % 7];
  await p.locator(`#p .pr-letter[data-step="${wrong}"]`).focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(200);
  await p.keyboard.press('Enter'); await p.waitForTimeout(300);
  f = await ev(p, () => ({ inside: document.querySelector('#p').contains(document.activeElement), tag: document.activeElement.tagName, cls: document.activeElement.className }));
  it = await ev(p, () => window.__p.item.note); t0 = await tried(p);
  await p.keyboard.press(it.step.toLowerCase()); await p.waitForTimeout(200);
  put('P2-4', f.inside && (await tried(p)) === t0 + 1, { wrong_next_type: f });
  put('P2-4', await ev(p, k => [...document.querySelectorAll('#p *')].some(e => __vis(e) && e.children.length === 0 && e.textContent.trim() === k), %(kbd_en)s), 'keyboard line shown on a desktop');
  // P3-4: no octave on the right name at N1
  await p.waitForTimeout(900);
  it = await ev(p, () => window.__p.item.note);
  await p.locator(`#p .pr-letter[data-step="${'CDEFGAB'[('CDEFGAB'.indexOf(it.step) + 3) % 7]}"]`).click(); await p.waitForTimeout(150);
  const say = await ev(p, () => document.querySelector('#p .pr-say').textContent);
  put('P3-4', !/\d/.test(say), say);
  // P2-5: Hear and name
  await p.locator('#p .pr-next').click(); await p.waitForTimeout(200);
  await p.locator('#p .pr-hear').click(); await p.waitForTimeout(200);
  let hr = await ev(p, () => { const P = window.__p, rp = document.querySelector('#p .pr-replay'), box = document.querySelector('#p .pr-staffbox');
    return { hear: !!P.store.hear, pressed: document.querySelector('#p .pr-hear').getAttribute('aria-pressed'), replay: rp && __vis(rp) ? rp.textContent : null, boxText: box.innerText.trim() }; });
  put('P2-5', hr.hear && hr.pressed === 'true' && hr.replay === %(again_en)s && hr.boxText === %(describe_en)s, { on: hr });
  await ev(p, () => { const P = window.__p; P.__log = []; const s = P._sound.bind(P), hu = P._hush.bind(P); P._sound = (...a) => { P.__log.push('sound'); return s(...a); }; P._hush = () => { P.__log.push('hush'); return hu(); }; });
  if (hr.replay) await p.locator('#p .pr-replay').click(); await p.waitForTimeout(150);
  hr = await ev(p, () => ({ hear: !!window.__p.store.hear, log: window.__p.__log.slice(), hidden: document.querySelector('#p .pr-staffbox').classList.contains('pr-hidden-staff') }));
  put('P2-5', hr.hear && hr.hidden && hr.log.includes('sound'), { replay: hr });
  await ev(p, () => { window.__p.__log = []; }); it = await ev(p, () => window.__p.item.note);
  await p.locator(`#p .pr-letter[data-step="${it.step}"]`).click(); await p.waitForTimeout(1000);
  hr = await ev(p, () => window.__p.__log.slice());
  put('P2-5', hr.join(',') === 'sound,hush,sound', { answer_then_prompt: hr });
  await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(700);
  hr = await ev(p, () => { const rp = document.querySelector('#p .pr-replay'); return { hear: !!window.__p.store.hear, pressed: document.querySelector('#p .pr-hear').getAttribute('aria-pressed'), replay: !!rp && __vis(rp), hidden: document.querySelector('#p .pr-staffbox').classList.contains('pr-hidden-staff') }; });
  put('P2-5', hr.hear && hr.pressed === 'true' && hr.replay && hr.hidden, { after_reload: hr });
  await p.locator('#p .pr-hear').click(); await p.waitForTimeout(150);
  hr = await ev(p, () => { const rp = document.querySelector('#p .pr-replay'); return { hear: !!window.__p.store.hear, pressed: document.querySelector('#p .pr-hear').getAttribute('aria-pressed'), replay: !!rp && __vis(rp), hidden: document.querySelector('#p .pr-staffbox').classList.contains('pr-hidden-staff') }; });
  put('P2-5', !hr.hear && hr.pressed === 'false' && !hr.replay && !hr.hidden, { off: hr });
  // P2-7: muted, the chip covers no control and not the answer line
  // (also with the page scrolled so the staff box is at the window's top and the head above it: studio 2026-12-03 found
  // a box placed under the head off screen there; the page gets room below so it can scroll that far)
  await ev(p, () => { const d = document.createElement('div'); d.style.height = '2000px'; document.body.append(d); });
  for (const [w, scrolled] of [[1440, false], [390, false], [320, false], [1440, true], [390, true], [320, true]]) {
    await p.setViewportSize({ width: w, height: w > 800 ? 900 : 640 }); await ev(p, () => { window.__p._asked = false; MTSound.setMuted(true); window.__p.setLevel('treble-N1', false); }); await p.waitForTimeout(200);
    await ev(p, s => { scrollTo(0, s ? scrollY + document.querySelector('#p .pr-staffbox').getBoundingClientRect().top : 0); }, scrolled); await p.waitForTimeout(100);
    it = await ev(p, () => window.__p.item.note);
    await p.locator(`#p .pr-letter[data-step="${'CDEFGAB'[('CDEFGAB'.indexOf(it.step) + 2) % 7]}"]`).click(); await p.waitForTimeout(300);
    const cov = await ev(p, () => { const c = document.querySelector('.mt-sound-ask'); if (!c) return { chip: false };
      const r = c.getBoundingClientRect(), hit = e => { const q = e.getBoundingClientRect(); return q.width && q.height && !(q.right <= r.left || q.left >= r.right || q.bottom <= r.top || q.top >= r.bottom); };
      const under = [...document.querySelectorAll('#p button, #p select, #p .pr-say')].filter(e => __vis(e) && !c.contains(e) && hit(e)).map(e => e.className || e.tagName);
      return { chip: true, under, inView: r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth, y: [Math.round(r.top), Math.round(r.bottom)] }; });
    put('P2-7', cov.chip && !cov.under.length && cov.inView, { w, scrolled, cov });
    await p.keyboard.press('Escape'); await ev(p, () => MTSound.setMuted(false)); await p.waitForTimeout(100);
  }
  await p.setViewportSize({ width: 1440, height: 900 });
  // P2-1 and P2-2 (light): piano marks
  const marks = async (theme) => {
    await ev(p, () => { const P = window.__p; P.store.answer = 'piano'; P.setLevel('treble-N4', false); P.item = { clef: 'treble', note: { step: 'F', alter: 1, oct: 4 }, fifths: 0 }; P._answerRow(); });
    await p.locator('#p .pr-key[data-midi="68"]').click(); await p.waitForTimeout(150);
    const blk = await ev(p, () => { const sig = m => { const k = document.querySelector(`#p .pr-key[data-midi="${m}"]`), s = getComputedStyle(k), n = k.querySelector('.pr-keyname');
      return { bg: s.backgroundColor, sh: s.boxShadow, ol: s.outlineStyle + s.outlineWidth, name: n ? getComputedStyle(n).display !== 'none' && n.getClientRects().length > 0 : false, cls: k.className }; };
      return { right: sig(66), yours: sig(68), plain: sig(70), whiteBg: getComputedStyle(document.querySelector('#p .pr-key[data-midi="67"]')).backgroundColor, blackBg: getComputedStyle(document.querySelector('#p .pr-key[data-midi="70"]')).backgroundColor }; });
    const differs = a => (a.bg !== blk.plain.bg || a.sh !== blk.plain.sh || a.ol !== blk.plain.ol) && a.name;
    put('P2-1', differs(blk.right) && differs(blk.yours), { theme, black: blk });
    put('P2-2', lum(blk.whiteBg) > lum(blk.blackBg) + 0.3, { theme, white: blk.whiteBg, black: blk.blackBg });
    await ev(p, () => { const P = window.__p; P.item = { clef: 'treble', note: { step: 'C', alter: 0, oct: 5 }, fifths: 0 }; P.locked = false; P._answerRow(); });
    await p.locator('#p .pr-key[data-midi="76"]').click(); await p.waitForTimeout(150);
    const wht = await ev(p, () => ({ right: getComputedStyle(document.querySelector('#p .pr-key[data-midi="72"]')).backgroundColor, plain: getComputedStyle(document.querySelector('#p .pr-key[data-midi="74"]')).backgroundColor, black: getComputedStyle(document.querySelector('#p .pr-key[data-midi="70"]')).backgroundColor }));
    put('P2-1', lum(wht.right) > lum(wht.black) + 0.3, { theme, white_marked: wht });
  };
  await marks('light');
  await ev(p, () => { document.documentElement.setAttribute('data-theme', 'dark'); });
  await ctx.close();
  const d = await page('en', 1440, { theme: 'dark' }); const pd = d.p;
  {
    const p = pd;
    await ev(p, () => { const P = window.__p; P.store.answer = 'piano'; P.setLevel('treble-N4', false); P.item = { clef: 'treble', note: { step: 'F', alter: 1, oct: 4 }, fifths: 0 }; P._answerRow(); });
    await p.locator('#p .pr-key[data-midi="68"]').click(); await p.waitForTimeout(150);
    const c = await ev(p, () => ({ white: getComputedStyle(document.querySelector('#p .pr-key[data-midi="67"]')).backgroundColor, black: getComputedStyle(document.querySelector('#p .pr-key[data-midi="70"]')).backgroundColor, ink: getComputedStyle(document.body).color }));
    put('P2-2', lum(c.white) > lum(c.black) + 0.3, { theme: 'dark', c });
  }
  await d.ctx.close();
  put('errors', !errs.length, errs.slice(0, 3));
}

// ---- P2-3: the piano's range and fit, at three widths
for (const w of [1440, 390, 320]) {
  const { ctx, p, errs } = await page('en', w);
  for (const lv of ['treble-N1', 'bass-N1', 'treble-N3', 'treble-N4', 'bass-N5', 'grand-N2']) {
    const r = await ev(p, lv => { const P = window.__p; P.store.answer = 'piano'; P.setLevel(lv, false);
      const rows = [...document.querySelectorAll('#p .pr-keys')], ab = document.querySelector('#p .pr-answerbox').getBoundingClientRect(), pr = document.querySelector('#p').getBoundingClientRect();
      const L = MTPracticeLevels.level(lv), sub = lv.split('-')[1], rl = /N[45]/.test(sub) ? 'N3' : sub, clefs = L.clef === 'grand' ? ['bass', 'treble'] : [L.clef];
      const want = []; for (const c of clefs) for (const n of MTPractice.levelNotes(c, rl)) { const m = MTPractice.midi(n); want.push(m); if (/N[45]/.test(sub)) want.push(m - 1, m + 1); }
      const have = new Set([...document.querySelectorAll('#p .pr-key[data-midi]:not(.pr-pad)')].map(k => +k.dataset.midi));
      const missing = want.filter(m => !have.has(m) && ![1, 3, 6, 8, 10].includes(((m % 12) + 12) % 12) || (!have.has(m) && [1, 3, 6, 8, 10].includes(((m % 12) + 12) % 12)));
      const whites = [...document.querySelectorAll('#p .pr-key.pr-white:not(.pr-pad)')].map(k => k.getBoundingClientRect().width);
      const ask = document.querySelector(`#p .pr-key[data-midi="${MTPractice.midi(P.item.note)}"]`), ar = ask && ask.getBoundingClientRect();
      const lo = Math.min(...want), hi = Math.max(...want), extra = [...have].filter(m => m < lo - 2 || m > hi + 2);
      return { rows: rows.length, over: rows.map(x => x.scrollWidth - x.clientWidth).filter(x => x > 1), outside: rows.map(x => x.getBoundingClientRect()).filter(q => q.right > pr.right + 1 || q.left < pr.left - 1).length,
        minWhite: Math.min(...whites), missing: [...new Set(missing)].slice(0, 6), extra: extra.length, askIn: !!ar && ar.left >= pr.left - 1 && ar.right <= pr.right + 1 }; }, lv);
    const ok = !r.over.length && !r.outside && r.minWhite >= 24 - 0.5 && !r.missing.length && !r.extra && r.askIn && (lv !== 'grand-N2' || r.rows >= 2);
    put('P2-3', ok, { w, lv, r });
  }
  put('errors', !errs.length, errs.slice(0, 3));
  await ctx.close();
}

// ---- ES: P2-6, and P2-8 on EN below
{
  const { ctx, p, errs } = await page('es', 390);
  await ev(p, () => window.__p.setLevel('treble-N1', false)); await p.waitForTimeout(200);
  await p.locator('#p .pr-names').click(); await p.waitForTimeout(100);
  const after = await ev(p, () => [...document.querySelectorAll('#p .pr-letter')].map(x => x.textContent).join(' '));
  await ev(p, () => window.__p.newItem()); await p.waitForTimeout(100);
  const next = await ev(p, () => [...document.querySelectorAll('#p .pr-letter')].map(x => x.textContent).join(' '));
  await ev(p, () => { window.__p.store.answer = 'piano'; window.__p.newItem(); });
  const piano = await ev(p, () => [...document.querySelectorAll('#p .pr-key.pr-white .pr-keyname')].map(x => x.textContent).slice(0, 3).join(' '));
  put('P2-6', after === 'C D E F G A B' && next === 'C D E F G A B' && /^[A-G]\d/.test(piano), { after, next, piano });
  put('P2-4', !(await ev(p, k => [...document.querySelectorAll('#p *')].some(e => __vis(e) && e.children.length === 0 && e.textContent.trim() === k), %(kbd_es)s)), 'no keyboard line on a phone');
  put('errors', !errs.length, errs.slice(0, 3));
  await ctx.close();
}
{
  const { ctx, p, errs } = await page('en', 1440);
  await ev(p, () => { const a = document.createElement('a'); a.id = 'lk'; a.href = '#practice=bass-N1'; a.textContent = 'bass'; const sp = document.createElement('div'); sp.style.height = '4000px';
    const below = document.createElement('div'); below.style.height = '4000px'; document.body.prepend(a, sp); document.body.append(below); });   // room below, so the panel can reach the top
  await p.locator('#lk').click(); await settle(p);
  const t1 = await ev(p, () => ({ top: Math.round(document.querySelector('#p').getBoundingClientRect().top), level: window.__p.levelId }));
  await ev(p, () => scrollTo(0, 0)); await p.waitForTimeout(100);
  await p.locator('#lk').click(); await settle(p);
  const t2 = await ev(p, () => ({ top: Math.round(document.querySelector('#p').getBoundingClientRect().top), level: window.__p.levelId }));
  put('P2-8', t1.level === 'bass-N1' && Math.abs(t1.top) < 120 && t2.level === 'bass-N1' && Math.abs(t2.top) < 120, { t1, t2 });
  put('errors', !errs.length, errs.slice(0, 3));
  await ctx.close();
}
{
  const { ctx, p } = await page('en', 1440, { noMidi: true });
  await ev(p, () => window.__p.setLevel('treble-N1', false));
  put('P3-5', !(await ev(p, () => __vis(document.querySelector('#p .pr-midi')))), 'no MIDI button without Web MIDI');
  await ctx.close();
}
// chips: the right key's name and yours never lie over each other, on two neighbouring black keys (F#4 / G#4) and two
// neighbouring white keys (C5 / D5), in EN and ES (the longer "Sol♯4"), at 1440, 390 and 320; each chip in the window
for (const lang of ['en', 'es']) {
  const { ctx, p } = await page(lang, 1440);
  for (const w of [1440, 390, 320]) {
    await p.setViewportSize({ width: w, height: 900 }); await p.waitForTimeout(150);
    for (const [step, alter, oct, yours] of [['F', 1, 4, 68], ['C', 0, 5, 74]]) {
      await ev(p, n => { const P = window.__p; P.store.answer = 'piano'; P.setLevel('treble-N4', false); P.item = { clef: 'treble', note: n, fifths: 0 }; P.locked = false; P._answerRow(); }, { step, alter, oct });
      await p.waitForTimeout(100);
      await p.locator(`#p .pr-key[data-midi="${yours}"]`).click(); await p.waitForTimeout(150);
      const c = await ev(p, () => { const r = [...document.querySelectorAll('#p .pr-key:is(.pr-right,.pr-wrong) .pr-keyname')].map(n => n.getBoundingClientRect());
        const hit = r.length === 2 && !(r[0].right <= r[1].left || r[1].right <= r[0].left || r[0].bottom <= r[1].top || r[1].bottom <= r[0].top);
        return { n: r.length, hit, inView: r.every(q => q.left >= 0 && q.right <= innerWidth), r: r.map(q => [Math.round(q.left), Math.round(q.top), Math.round(q.right), Math.round(q.bottom)]) }; });
      put('chips', c.n === 2 && !c.hit && c.inView, { lang, w, note: step + (alter ? '#' : '') + oct, c });
    }
  }
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


@pytest.fixture(scope="module")
def got(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("gate")
    site = _site(tmp)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(site)))
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    probe = PROBE
    for k, v in {"pw": str(PLAYWRIGHT), "chrome": str(CHROME), "again_en": i18n.t("practice.hear.again", "en"),
                 "describe_en": i18n.t("practice.hear.describe", "en"), "kbd_en": i18n.t("practice.answer.keyboard", "en"),
                 "kbd_es": i18n.t("practice.answer.keyboard", "es")}.items():
        probe = probe.replace(f"%({k})s", json.dumps(v, ensure_ascii=False))
    f = tmp / "g.mjs"
    f.write_text(probe, encoding="utf-8")
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/"], capture_output=True, text=True, timeout=900)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-3000:]
    return json.loads(r.stdout)


def _bad(got, k):
    return [x["d"] for x in got.get(k, [{"ok": False, "d": "not measured"}]) if not x["ok"]]


@NEEDS
@pytest.mark.parametrize("finding", ["P1-1", "P2-1", "P2-2", "P2-3", "P2-4", "P2-5", "P2-6", "P2-7", "P2-8", "P3-4", "P3-5"])
def test_design_gate_finding_is_fixed(got, finding):
    assert not _bad(got, finding), _bad(got, finding)


@NEEDS
def test_after_skip_the_timing_button_still_asks_to_tap(got):
    assert [x["d"] for x in got["P3-2"]] == [i18n.t("practice.latency.prompt", "en")]


@NEEDS
def test_two_marked_neighbour_keys_keep_their_names_apart(got):
    assert not _bad(got, "chips"), _bad(got, "chips")


@NEEDS
def test_no_page_errors(got):
    assert not _bad(got, "errors"), _bad(got, "errors")

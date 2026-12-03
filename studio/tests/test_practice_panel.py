"""Reading practice, the panel (practice.js, ReadingPractice; spec handoff/plans/reading-practice-tool-spec.md, interfaces
handoff/plans/practice-interfaces.md): the whole flow in a headless browser, on a page that loads the practice files
with the catalogue's English and Spanish, at 1440, 390 and 320 px, light and dark:
- a note is drawn where its item says (data-pos of the drawn head = MTPractice.staffPos), and there is ink on screen;
- a right answer (a letter button, or the computer key) says so, counts it and brings the next note; a wrong one says
  the right name and yours, marks the right button, waits for Next;
- the MIDI keyboard is asked for only when its button is pressed, never on load;
- muted, the first answer asks to turn sound on once (MTSound.ask); left muted, practice goes on and does not ask again;
- progress survives a reload and "Reset my progress" clears it; nothing is requested from anywhere but the page's own
  files;
- a deep link (#practice=bass-N2) opens that level; the key-signature mode offers the 15 keys and takes the right one;
- the rhythm mode draws a bar, counts in, takes taps and marks every written note;
- the staff has an accessible name, feedback is in a live region, every button has a name, text is 4.5:1 or more."""
import json
import shutil
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from studio import i18n

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "src/studio/web"
MOD = WEB / "modules"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
FILES = ["practice-core.js", "practice-levels.js", "practice-tap.js", "practice-input.js", "practice.js"]

NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")), reason="needs node, playwright-core and the headless shell")


def _site(tmp: Path) -> Path:
    site = tmp / "site"
    (site / "m").mkdir(parents=True)
    for f in ["practice-glyphs.json", "practice-rhythms.json", "OFL-Leipzig.txt", "practice.css", "tokens.css", *FILES]:
        if (MOD / f).exists():
            shutil.copy2(MOD / f, site / "m" / f)
    shutil.copy2(WEB / "i18n.js", site / "m" / "i18n.js")
    shutil.copy2(WEB / "sound.js", site / "m" / "sound.js")
    tables = {lg: {k: v for k, v in i18n.catalog(lg).items() if k.split(".")[0] in ("practice", "sound", "modules")} for lg in ("en", "es")}
    (site / "m" / "tables.js").write_text("MT_I18N.add(" + json.dumps(tables, ensure_ascii=False) + ");", encoding="utf-8")
    for lang in ("en", "es"):
        scripts = "".join(f'<script src="m/{f}"></script>' for f in ["i18n.js", "tables.js", "sound.js", *FILES])
        (site / f"{lang}.html").write_text(f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<link rel="stylesheet" href="m/tokens.css"><link rel="stylesheet" href="m/practice.css"></head>
<body style="margin:0;padding:12px"><div id="p"></div>{scripts}
<script>window.__p = new StudioModules.ReadingPractice(document.getElementById('p'), {{ level: 'treble-N1', base: 'm/' }});</script></body></html>""", encoding="utf-8")
    return site


PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio', '--autoplay-policy=no-user-gesture-required'] });
const base = process.argv[2], out = [];
const lum = c => { const m = (c.match(/[\d.]+/g) || []).map(Number); const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
for (const [lang, w, hh, theme] of [['en', 1440, 900, 'light'], ['es', 1440, 900, 'light'], ['en', 390, 844, 'light'], ['es', 390, 844, 'dark'], ['en', 320, 640, 'dark'], ['es', 320, 640, 'light']]) {
  const ctx = await b.newContext({ viewport: { width: w, height: hh }, isMobile: w < 800, hasTouch: w < 800, colorScheme: theme });
  await ctx.addInitScript(() => { window.__midiAsked = 0; navigator.requestMIDIAccess = () => { window.__midiAsked++; return Promise.resolve({ inputs: new Map(), onstatechange: null }); }; });
  const foreign = []; ctx.on('request', r => { if (!r.url().startsWith(base) && !r.url().startsWith('data:')) foreign.push(r.url()); });
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('dialog', d => d.accept());
  const R = { lang, w, theme };
  await p.goto(`${base}${lang}.html`, { waitUntil: 'load' }); await p.waitForTimeout(900);
  const state = () => p.evaluate(() => { const P = window.__p; const n = document.querySelector('#p .pr-staff .pr-note');
    return { level: P.levelId, item: P.item, drawnPos: n ? +n.getAttribute('data-pos') : null, wantPos: P.item && P.item.note ? MTPractice.staffPos(P.item.clef, P.item.note) : null,
      say: (document.querySelector('#p [aria-live]') || {}).textContent || '', tried: P.stats().tried, right: P.stats().right, nextOn: !!document.querySelector('#p .pr-next:not([disabled])') }; });
  let s = await state();
  R.drawn = s.drawnPos != null && s.drawnPos === s.wantPos;
  R.midiOnLoad = await p.evaluate(() => window.__midiAsked);
  // ink: the staff box is not blank
  const box = await p.locator('#p .pr-staffbox').boundingBox();
  if (box) { const shot = await p.screenshot({ clip: box }); R.inkBytes = shot.length; }
  // a right answer by letter button
  const letter = st => p.evaluate(st => { const b = [...document.querySelectorAll('#p .pr-letter')].find(x => x.dataset.step === st); b.click(); return !!b; }, st);
  await letter(s.item.note.step); await p.waitForTimeout(150); let s2 = await state();
  R.right = { say: s2.say, tried: s2.tried, right: s2.right };
  await p.waitForTimeout(1200); s = await state(); R.advanced = s.tried === 1 && s.drawnPos === s.wantPos;
  // a wrong answer
  const wrongStep = 'CDEFGAB'[( 'CDEFGAB'.indexOf(s.item.note.step) + 2) % 7];
  await letter(wrongStep); await p.waitForTimeout(200); s2 = await state();
  R.wrong = { say: s2.say, nextOn: s2.nextOn, marked: await p.evaluate(st => !!document.querySelector(`#p .pr-letter.pr-right[data-step="${st}"]`), s.item.note.step) };
  await p.locator('#p .pr-next').click(); await p.waitForTimeout(300); s = await state();
  // the computer key
  await p.locator('#p .pr-staffbox').click(); await p.keyboard.press(s.item.note.step.toLowerCase()); await p.waitForTimeout(200); s2 = await state();
  R.keyboard = s2.right === s.right + 1;
  // MIDI only on its press
  await p.waitForTimeout(1200);
  await p.locator('#p .pr-midi').click(); await p.waitForTimeout(200);
  R.midiAfterPress = await p.evaluate(() => window.__midiAsked);
  // muted: ask once, then go on
  await p.evaluate(() => MTSound.setMuted(true)); s = await state();
  await letter(s.item.note.step); await p.waitForTimeout(300);
  R.askShown = await p.evaluate(() => !!document.querySelector('.mt-sound-ask'));
  await p.keyboard.press('Escape'); await p.waitForTimeout(1300); s = await state(); const before = s.tried;
  await letter(s.item.note.step); await p.waitForTimeout(300);
  R.mutedGoesOn = (await state()).tried === before + 1 && !(await p.evaluate(() => !!document.querySelector('.mt-sound-ask')));
  await p.evaluate(() => MTSound.setMuted(false));
  // progress survives a reload, reset clears it
  const triedBefore = (await state()).tried;
  await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(800);
  R.kept = (await state()).tried === triedBefore;
  await p.locator('#p .pr-reset').click(); await p.waitForTimeout(300);
  R.reset = (await state()).tried === 0;
  // deep link
  await p.goto(`${base}${lang}.html#practice=bass-N2`, { waitUntil: 'load' }); await p.reload({ waitUntil: 'load' }); await p.waitForTimeout(800);
  s = await state(); R.deep = s.level === 'bass-N2' && s.item.clef === 'bass' && s.drawnPos === s.wantPos;
  // the key-signature mode
  await p.evaluate(() => window.__p.setLevel('keys-K2')); await p.waitForTimeout(300);
  const ks = await p.evaluate(() => { const P = window.__p; const bs = [...document.querySelectorAll('#p .pr-keybtn')]; const a = P.item.answer;
    const want = bs.find(x => +x.dataset.fifths === P.item.fifths); const n = bs.length; want.click(); return { n, staff: !!document.querySelector('#p .pr-staff .pr-keyacc, #p .pr-staff[data-fifths="0"]') }; });
  await p.waitForTimeout(150); s = await state();
  R.keys = { n: ks.n, staff: ks.staff, right: s.right === 1 };
  // rhythm: a bar, a count-in, taps on every onset, every note marked
  await p.evaluate(() => window.__p.setLevel('rhythm-R1')); await p.waitForTimeout(400);
  R.rhythm = await p.evaluate(async () => {
    const P = window.__p; const bar = document.querySelector('#p .pr-bar svg'); if (!bar) return { bar: false };
    const done = P.startRhythm({ bpm: 120 }); const S = P.session; while (S.t0 == null) await new Promise(r => setTimeout(r, 10));
    for (const t of S.onsetsMs) { const at = S.t0 + S.countInMs + t; const wait = at - performance.now(); if (wait > 0) await new Promise(r => setTimeout(r, wait)); P.tapRhythm(); }
    const res = await done; const marks = document.querySelectorAll('#p .pr-mark').length;
    return { bar: true, n: S.onsetsMs.length, marks, on: res.notes.filter(x => x.kind === 'on').length };
  });
  // accessibility and contrast
  R.a11y = await p.evaluate(() => {
    const st = document.querySelector('#p .pr-staffbox'), live = document.querySelector('#p [aria-live]');
    const unnamed = [...document.querySelectorAll('#p button')].filter(b => !(b.getAttribute('aria-label') || b.textContent.trim())).length;
    return { staffName: st && st.getAttribute('aria-label'), live: !!live, unnamed };
  });
  R.contrast = await p.evaluate(() => {
    const lum = c => { const m = (c.match(/[\d.]+/g) || []).map(Number); const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
    const bgOf = e => { while (e) { const c = getComputedStyle(e).backgroundColor; if (!/rgba\(0, 0, 0, 0\)|transparent/.test(c)) return c; e = e.parentElement; } return 'rgb(255,255,255)'; };
    let worst = 99;
    for (const e of document.querySelectorAll('#p button, #p [aria-live], #p .pr-count, #p .pr-desc')) { if (!e.textContent.trim() || !e.getClientRects().length) continue;
      const a = lum(getComputedStyle(e).color), c = lum(bgOf(e)); worst = Math.min(worst, (Math.max(a, c) + 0.05) / (Math.min(a, c) + 0.05)); }
    return +worst.toFixed(2);
  });
  R.overflow = await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
  R.errs = errs.slice(0, 3); R.foreign = foreign.slice(0, 3);
  out.push(R); await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


@pytest.fixture(scope="module")
def got(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("panel")
    site = _site(tmp)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(site)))
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    f = tmp / "p.mjs"
    f.write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/"], capture_output=True, text=True, timeout=900)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-3000:]
    return json.loads(r.stdout)


def _t(k, lang, **v):
    s = i18n.t(k, lang)
    for a, b in v.items():
        s = s.replace("{" + a + "}", str(b))
    return s


@NEEDS
def test_the_panel_draws_and_answers(got):
    bad = []
    for x in got:
        lang = x["lang"]
        if x["errs"] or not x["drawn"] or (x.get("inkBytes") or 0) < 2000:
            bad.append(("draw", x["lang"], x["w"], x["errs"], x["drawn"], x.get("inkBytes")))
        if not (x["right"]["tried"] == 1 and x["right"]["right"] == 1 and _t("practice.fb.right", lang, name="").split("{")[0].strip(": ") in x["right"]["say"]):
            bad.append(("right", lang, x["w"], x["right"]))
        if not x["advanced"]:
            bad.append(("advance", lang, x["w"]))
        if not (x["wrong"]["nextOn"] and x["wrong"]["marked"] and _t("practice.fb.wrong", lang, right="", yours="").split(":")[0] in x["wrong"]["say"]):
            bad.append(("wrong", lang, x["w"], x["wrong"]))
        if not x["keyboard"]:
            bad.append(("keyboard", lang, x["w"]))
    assert not bad, json.dumps(bad, ensure_ascii=False)


@NEEDS
def test_midi_only_on_a_press_and_muted_asks_once(got):
    bad = [(x["lang"], x["w"], x["midiOnLoad"], x["midiAfterPress"], x["askShown"], x["mutedGoesOn"]) for x in got
           if x["midiOnLoad"] != 0 or x["midiAfterPress"] != 1 or not x["askShown"] or not x["mutedGoesOn"]]
    assert not bad, bad


@NEEDS
def test_progress_links_keys_and_privacy(got):
    bad = [(x["lang"], x["w"], x["kept"], x["reset"], x["deep"], x["keys"], x["foreign"]) for x in got
           if not (x["kept"] and x["reset"] and x["deep"] and x["keys"]["n"] == 15 and x["keys"]["staff"] and x["keys"]["right"]) or x["foreign"]]
    assert not bad, bad


@NEEDS
def test_rhythm_counts_in_and_marks_every_note(got):
    bad = [(x["lang"], x["w"], x["rhythm"]) for x in got if not (x["rhythm"].get("bar") and x["rhythm"]["marks"] == x["rhythm"]["n"] and x["rhythm"]["on"] >= x["rhythm"]["n"] - 1)]
    assert not bad, bad


@NEEDS
def test_accessible_and_readable(got):
    bad = [(x["lang"], x["w"], x["theme"], x["a11y"], x["contrast"], x["overflow"]) for x in got
           if not x["a11y"]["staffName"] or not x["a11y"]["live"] or x["a11y"]["unnamed"] or x["contrast"] < 4.5 or x["overflow"]]
    assert not bad, bad

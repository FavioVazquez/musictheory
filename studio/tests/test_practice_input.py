"""Reading practice (owner via the director, 2026-11-29; spec: handoff/plans/reading-practice-tool-spec.md, interfaces:
handoff/plans/practice-interfaces.md section 4): the answer inputs, src/studio/web/modules/practice-input.js
(window.MTPracticeInput), checked against hand tables written apart from the code:
- keyToAnswer: letters A-G, digits 1-7 = Do..Si (C..B) in both languages, Shift = sharp, Alt = flat where the level
  needs accidentals; Ctrl/Meta, auto-repeat and every other key give null;
- midiToNote: a played pitch spelled the way the key prefers (the key's own notes first: E# in F# major, Cb in Gb major;
  other black keys as sharps in sharp keys and flats in flat keys; C major: C# Eb F# G# Bb; other white keys natural);
- note names by language (letters / solfege) and parseMidi / midiInput (Web MIDI only on start(); note-on with
  velocity > 0; supported false where the API is missing), in node;
- answerRow in the headless shell: 7 letter buttons (Do..Si in Spanish, with a switch to letters), one piano key per
  MIDI number in the range named by its note, 15 key buttons in circle-of-fifths order; real buttons, a click answers.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "src/studio/web/modules/practice-core.js"
INPUT = ROOT / "src/studio/web/modules/practice-input.js"
CHROME = Path(os.environ["MT_CHROME"]) if os.environ.get("MT_CHROME") else ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs node")


def run(js: str):
    """Evaluate js in node with the input module loaded as I; returns what the script returns, as JSON."""
    prog = f"const I = require({json.dumps(str(INPUT))});\nconst out = (() => {{ {js} }})();\nconsole.log(JSON.stringify(out === undefined ? null : out));"
    r = subprocess.run(["node", "-e", prog], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def run_async(js: str):
    prog = f"const I = require({json.dumps(str(INPUT))});\n(async () => {{ {js} }})().then(o => console.log(JSON.stringify(o)), e => {{ console.error(e); process.exit(1); }});"
    r = subprocess.run(["node", "-e", prog], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def test_the_input_module_loads():
    assert INPUT.exists(), INPUT
    got = run("return Object.keys(I).sort();")
    for k in ("keyToAnswer", "midiToNote", "answerRow", "midiInput", "parseMidi", "noteName", "KEY_ORDER"):
        assert k in got, (k, got)


# ---- keyToAnswer: (event fields, need accidental) -> {step, alter} or None
EV = lambda key, code=None, **mods: dict({"key": key, "code": code or ""}, **mods)  # noqa: E731
LETTERS = [("a", "KeyA", "A"), ("b", "KeyB", "B"), ("c", "KeyC", "C"), ("d", "KeyD", "D"), ("e", "KeyE", "E"), ("f", "KeyF", "F"), ("g", "KeyG", "G")]
DIGITS = [("1", "C"), ("2", "D"), ("3", "E"), ("4", "F"), ("5", "G"), ("6", "A"), ("7", "B")]  # Do Re Mi Fa Sol La Si


def key_cases():
    cases = []
    for lang in ("en", "es"):
        for k, code, step in LETTERS:
            cases.append((EV(k, code), lang, False, {"step": step, "alter": 0}))
            cases.append((EV(k.upper(), code), lang, False, {"step": step, "alter": 0}))  # Caps Lock
            cases.append((EV(k.upper(), code, shiftKey=True), lang, True, {"step": step, "alter": 1}))
            cases.append((EV(k.upper(), code, shiftKey=True), lang, False, {"step": step, "alter": 0}))  # Shift ignored
            cases.append((EV(k, code, altKey=True), lang, True, {"step": step, "alter": -1}))
        for d, step in DIGITS:
            cases.append((EV(d, "Digit" + d), lang, False, {"step": step, "alter": 0}))
            cases.append((EV(d, "Numpad" + d), lang, True, {"step": step, "alter": 0}))
            cases.append((EV(d, "Digit" + d, altKey=True), lang, True, {"step": step, "alter": -1}))
    # what a modifier turns the key into on real layouts: the physical code is read instead
    cases += [
        (EV("!", "Digit1", shiftKey=True), "es", True, {"step": "C", "alter": 1}),   # US Shift+1
        (EV("&", "Digit7", shiftKey=True), "en", True, {"step": "B", "alter": 1}),   # US Shift+7
        (EV("´", "KeyE", altKey=True), "en", True, {"step": "E", "alter": -1}),      # macOS Option+E (dead key)
        (EV("∫", "KeyB", altKey=True), "en", True, {"step": "B", "alter": -1}),      # macOS Option+B
        (EV("¡", "Digit1", altKey=True), "es", True, {"step": "C", "alter": -1}),    # macOS Option+1
        (EV("Dead", "KeyE", altKey=True), "es", True, {"step": "E", "alter": -1}),
    ]
    # nothing to answer
    cases += [
        (EV("c", "KeyC", ctrlKey=True), "en", True, None),
        (EV("C", "KeyC", ctrlKey=True, shiftKey=True), "en", True, None),
        (EV("a", "KeyA", metaKey=True), "en", False, None),
        (EV("1", "Digit1", metaKey=True), "es", True, None),
        (EV("e", "KeyE", ctrlKey=True, altKey=True), "es", True, None),  # AltGr on Windows
        (EV("C", "KeyC", shiftKey=True, altKey=True), "en", True, None),  # sharp and flat at once
        (EV("b", "KeyB", altKey=True), "en", False, None),                # Alt left to the browser when no accidentals
        (EV("c", "KeyC", repeat=True), "en", False, None),                # a held key answers once
        (EV("h", "KeyH"), "en", False, None), (EV("H", "KeyH", shiftKey=True), "en", True, None),
        (EV("8", "Digit8"), "es", False, None), (EV("0", "Digit0"), "en", False, None), (EV("9", "Numpad9"), "en", True, None),
        (EV("Enter", "Enter"), "en", False, None), (EV(" ", "Space"), "en", False, None), (EV("Shift", "ShiftLeft", shiftKey=True), "en", True, None),
        (EV("ArrowLeft", "ArrowLeft"), "en", False, None), (EV("x", "KeyX"), "es", False, None),
        (EV("*", "Digit8", shiftKey=True), "en", True, None),             # Shift+8: no eighth step
        (EV("q", "KeyA"), "en", False, None),                             # AZERTY: the letter printed counts, not the place
    ]
    return cases


def test_key_to_answer():
    cases = key_cases()
    got = run("return " + json.dumps([[e, l, a] for e, l, a, _ in cases]) + ".map(([e, lang, acc]) => I.keyToAnswer(e, { lang, need: { accidental: acc } }));")
    bad = [(c[0], c[1], c[2], c[3], g) for c, g in zip(cases, got) if g != c[3]]
    assert not bad, json.dumps(bad, ensure_ascii=False, indent=0)
    assert len(cases) == 138  # 2 languages x (7 letters x 5 + 7 digits x 3) + 6 layout cases + 20 nulls


def test_key_to_answer_defaults():
    """No options: no accidentals needed (Shift ignored, Alt left alone); no event: null."""
    got = run("return [I.keyToAnswer({key: 'D', code: 'KeyD', shiftKey: true}), I.keyToAnswer({key: 'd', code: 'KeyD', altKey: true}), I.keyToAnswer({key: '5', code: 'Digit5'}), I.keyToAnswer(null)];")
    assert got == [{"step": "D", "alter": 0}, None, {"step": "G", "alter": 0}, None]


# ---- midiToNote: pitch class -> spelling, per key (fifths). Written by hand from the scales.
SPELL = {
    0: ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"],     # C major: the common chromatic names
    2: ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"],     # D major: sharps
    -3: ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"],    # Eb major: flats
    -6: ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "Cb"],   # Gb major: Cb (its 4th) for B
    6: ["C", "C#", "D", "D#", "E", "E#", "F#", "G", "G#", "A", "A#", "B"],    # F# major: E# (its 7th) for F
    7: ["B#", "C#", "D", "D#", "E", "E#", "F#", "G", "G#", "A", "A#", "B"],    # C# major: B# for C, E# for F
    -7: ["C", "Db", "D", "Eb", "Fb", "F", "Gb", "G", "Ab", "A", "Bb", "Cb"],  # Cb major: Fb for E, Cb for B
    1: ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"],     # G major
    -1: ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"],    # F major
}
NOTE = lambda s, octave: {"step": s[0], "alter": s.count("#") - s.count("b"), "oct": octave}  # noqa: E731


def test_midi_to_note_spelling_by_key():
    js = "const r = {}; for (const f of " + json.dumps(list(SPELL)) + ") r[f] = []; for (const f in r) for (let m = 60; m < 72; m++) r[f].push(I.midiToNote(m, +f)); return r;"
    got = run(js)
    for f, names in SPELL.items():
        want = []
        for pc, s in enumerate(names):
            octave = 4 - (1 if s == "B#" else 0) + (1 if s == "Cb" else 0)  # B#3 sounds as C4; Cb5 sounds as B4
            want.append(NOTE(s, octave))
        assert got[str(f)] == want, (f, [g["step"] + "#" * max(g["alter"], 0) + "b" * max(-g["alter"], 0) + str(g["oct"]) for g in got[str(f)]])


def test_midi_to_note_octaves_and_round_trip():
    """C4 = 60; every MIDI number 21-108 in every key spells a note whose MIDI number is the same."""
    got = run("return [I.midiToNote(21, 0), I.midiToNote(108, 0), I.midiToNote(59, 0), I.midiToNote(71, -6), I.midiToNote(48, 7), I.midiToNote(64, -7)];")
    assert got == [NOTE("A", 0), NOTE("C", 8), NOTE("B", 3), NOTE("Cb", 5), NOTE("B#", 2), NOTE("Fb", 4)]
    js = """const S = [0, 2, 4, 5, 7, 9, 11], bad = [];
      for (let f = -7; f <= 7; f++) for (let m = 21; m <= 108; m++) { const n = I.midiToNote(m, f);
        if (12 * (n.oct + 1) + S['CDEFGAB'.indexOf(n.step)] + n.alter !== m || Math.abs(n.alter) > 1) bad.push([f, m, n]); }
      return bad;"""
    assert run(js) == []


def test_midi_to_note_prefers_the_written_note():
    """A third argument, the note on the staff: when the pitch played is that note's pitch, it comes back as written
    (C natural against C# major's B#; a written D# in C major, where the plain spelling is Eb)."""
    got = run("""return [I.midiToNote(60, 7, {step: 'C', alter: 0, oct: 4}), I.midiToNote(63, 0, {step: 'D', alter: 1, oct: 4}),
      I.midiToNote(62, 0, {step: 'D', alter: 1, oct: 4}), I.midiToNote(60, 0, {step: 'C', alter: 0, oct: 5})];""")
    assert got == [NOTE("C", 4), NOTE("D#", 4), NOTE("D", 4), NOTE("C", 4)]


def test_note_names_by_language():
    """Letters in English, Do..Si in Spanish (or letters when asked), the accidental as a sign, the octave when given;
    names come through T when it has them, else from the module's own table."""
    js = """const N = (s, a, o) => ({ step: s, alter: a, oct: o }), out = {};
      out.en = [N('C', 0, 4), N('F', 1, 4), N('B', -1, 3), N('E', 1, 5), N('C', -1, 5), N('G', 2, 4), N('A', -2, 2)].map(n => I.noteName(n, { lang: 'en' }));
      out.es = [N('C', 0, 4), N('F', 1, 4), N('B', -1, 3), N('G', 0, 2), N('D', 0, null)].map(n => I.noteName(n, { lang: 'es' }));
      out.esLetters = I.noteName(N('B', -1, 3), { lang: 'es', names: 'letters' });
      out.noOct = I.noteName({ step: 'E', alter: -1 }, { lang: 'en' });
      out.viaT = I.noteName(N('D', 0, 4), { lang: 'es', T: k => (k === 'modules.note.d' ? 'RE' : k) });
      return out;"""
    got = run(js)
    assert got["en"] == ["C4", "F♯4", "B♭3", "E♯5", "C♭5", "G𝄪4", "A𝄫2"]
    assert got["es"] == ["Do4", "Fa♯4", "Si♭3", "Sol2", "Re"]
    assert got["esLetters"] == "B♭3" and got["noOct"] == "E♭" and got["viaT"] == "RE4"


def test_key_order_is_the_circle_of_fifths():
    assert run("return I.KEY_ORDER;") == list(range(-7, 8))  # Cb Gb Db Ab Eb Bb F C G D A E B F# C#


# ---- MIDI input
def test_parse_midi():
    cases = [([0x90, 60, 100], 60), ([0x93, 72, 1], 72), ([0x90, 60, 0], None), ([0x80, 60, 64], None), ([0xB0, 64, 127], None),
             ([0xF8], None), ([0x9F, 21, 30], 21), ([], None), ([0x90, 60], None)]
    got = run("return " + json.dumps([c for c, _ in cases]) + ".map(d => I.parseMidi(new Uint8Array(d)));")
    assert got == [w for _, w in cases]


def test_midi_input_unsupported_in_node():
    got = run_async("""const seen = []; const m = I.midiInput(n => seen.push(n));
      let err = null; try { await m.start(); } catch (e) { err = String(e.message || e); } m.stop();
      return { supported: m.supported, err: !!err, seen };""")
    assert got == {"supported": False, "err": True, "seen": []}


def test_midi_input_with_a_fake_device():
    """Access is asked for only on start(); note-ons with velocity > 0 reach onNote, from inputs present at start and
    plugged in later; stop() detaches every input."""
    got = run_async("""let asked = 0; const inputs = new Map(); const mk = id => ({ id, onmidimessage: null });
      inputs.set('a', mk('a'));
      const access = { inputs, onstatechange: null };
      const nav = { requestMIDIAccess: o => { asked++; return Promise.resolve(access); } };
      const seen = []; const m = I.midiInput(n => seen.push(n), { navigator: nav });
      const before = asked; await m.start();
      const send = (id, d) => inputs.get(id).onmidimessage && inputs.get(id).onmidimessage({ data: new Uint8Array(d) });
      send('a', [0x90, 64, 90]); send('a', [0x90, 64, 0]); send('a', [0x80, 64, 40]);
      inputs.set('b', mk('b')); access.onstatechange && access.onstatechange({ port: inputs.get('b') });
      send('b', [0x91, 67, 50]);
      m.stop(); send('a', [0x90, 70, 90]); send('b', [0x90, 71, 90]);
      return { supported: m.supported, before, asked, seen, detached: !inputs.get('a').onmidimessage && !inputs.get('b').onmidimessage };""")
    assert got == {"supported": True, "before": 0, "asked": 1, "seen": [64, 67], "detached": True}


# ---- answerRow in the headless shell
PROBE = r"""
import { chromium } from %(pw)s;
import { readFileSync } from 'node:fs';
const [core, input] = [process.argv[2], process.argv[3]];
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio'] });
const out = {};
for (const lang of ['en', 'es']) {
  const p = await b.newPage({ viewport: { width: 390, height: 800 } }); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.setContent(`<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><style>.pr-target{min-height:44px;min-width:44px}</style></head><body><main id="m"></main></body></html>`);
  await p.addScriptTag({ content: readFileSync(core, 'utf8') }); await p.addScriptTag({ content: readFileSync(input, 'utf8') });
  out[lang] = await p.evaluate(async () => {
    const I = window.MTPracticeInput, m = document.getElementById('m'), got = [];
    const desc = row => [...row.querySelectorAll('button')].map(b => ({ name: b.getAttribute('aria-label') || b.textContent.trim(), cls: b.className,
      type: b.type, tag: b.tagName, h: Math.round(b.getBoundingClientRect().height), v: b.dataset.value || null, pressed: b.getAttribute('aria-pressed') }));
    const R = {};
    const letters = I.answerRow('letters', { onAnswer: a => got.push(a) }); m.append(letters);
    R.letters = desc(letters); R.lettersRole = letters.getAttribute('role'); R.lettersLabel = letters.getAttribute('aria-label');
    letters.querySelectorAll('button.pr-letter')[4].click();
    const sw = letters.querySelector('button.pr-names'); if (sw) { sw.click(); R.lettersAfterSwitch = desc(letters); }
    letters.querySelectorAll('button.pr-letter')[6].click();
    const acc = I.answerRow('letters', { onAnswer: a => got.push(a), need: { accidental: true } }); m.append(acc);
    R.accButtons = [...acc.querySelectorAll('button.pr-acc')].map(b => b.getAttribute('aria-label') || b.textContent);
    acc.querySelector('button.pr-acc[data-alter="1"]').click(); acc.querySelectorAll('button.pr-letter')[3].click();
    acc.querySelectorAll('button.pr-letter')[3].click();  // the sign is used once, then back to natural
    const piano = I.answerRow('piano', { onAnswer: a => got.push(a), range: { lo: 60, hi: 72 } }); m.append(piano);
    R.piano = desc(piano);
    piano.querySelector('button[data-midi="61"]').click(); piano.querySelector('button[data-midi="72"]').click();
    const piano2 = I.answerRow('piano', { onAnswer: a => got.push(a), range: { lo: 66, hi: 70 }, fifths: -6 }); m.append(piano2);
    R.piano2 = desc(piano2);
    const keys = I.answerRow('keys', { onAnswer: a => got.push(a) }); m.append(keys); R.keys = desc(keys);
    keys.querySelectorAll('button')[13].click();
    const minor = I.answerRow('keys', { onAnswer: a => got.push(a), mode: 'minor' }); m.append(minor); R.minor = desc(minor).map(x => x.name);
    minor.querySelectorAll('button')[0].click();
    const viaT = I.answerRow('keys', { onAnswer: () => {}, T: (k, v) => (k === 'practice.key.0.major' ? 'KEY-ZERO' : k) }); R.viaT = desc(viaT).map(x => x.name).slice(6, 9);
    R.got = got;
    return R;
  });
  out[lang].errs = errs; await p.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


@pytest.fixture(scope="module")
def page(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("pinput")
    f = tmp / "p.mjs"
    f.write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    r = subprocess.run(["node", str(f), str(CORE), str(INPUT)], capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


BROWSER = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and INPUT.exists()), reason="needs the headless shell, playwright-core and practice-input.js")


@BROWSER
@pytest.mark.parametrize("lang", ["en", "es"])
def test_answer_row_buttons_are_real_and_named(page, lang):
    R = page[lang]
    assert not R["errs"], R["errs"]
    for row in ("letters", "piano", "piano2", "keys"):
        for b in R[row]:
            assert b["tag"] == "BUTTON" and b["type"] == "button" and b["name"], (row, b)
            assert "pr-target" in b["cls"].split() and b["h"] >= 44, (row, b)
    assert R["lettersRole"] == "group" and R["lettersLabel"]


@BROWSER
@pytest.mark.parametrize("lang", ["en", "es"])
def test_letters(page, lang):
    R = page[lang]
    names = [b["name"] for b in R["letters"] if "pr-letter" in b["cls"].split()]
    if lang == "en":
        assert names == list("CDEFGAB")
        assert not any("pr-names" in b["cls"].split() for b in R["letters"])  # the switch is for solfege only
        assert R["got"][:2] == [{"step": "G", "alter": 0}, {"step": "B", "alter": 0}]
    else:
        assert names == ["Do", "Re", "Mi", "Fa", "Sol", "La", "Si"]
        sw = [b for b in R["letters"] if "pr-names" in b["cls"].split()]
        assert len(sw) == 1 and sw[0]["pressed"] == "false"
        after = [b["name"] for b in R["lettersAfterSwitch"] if "pr-letter" in b["cls"].split()]
        assert after == list("CDEFGAB")
        assert [b["pressed"] for b in R["lettersAfterSwitch"] if "pr-names" in b["cls"].split()] == ["true"]
        assert R["got"][:2] == [{"step": "G", "alter": 0}, {"step": "B", "alter": 0}]
    assert len(R["accButtons"]) == 3
    assert R["got"][2:4] == [{"step": "F", "alter": 1}, {"step": "F", "alter": 0}]


@BROWSER
@pytest.mark.parametrize("lang", ["en", "es"])
def test_piano(page, lang):
    R = page[lang]
    keys = [(b["name"], "pr-black" in b["cls"].split()) for b in R["piano"]]
    en = ["C4", "C♯4", "D4", "E♭4", "E4", "F4", "F♯4", "G4", "G♯4", "A4", "B♭4", "B4", "C5"]
    es = ["Do4", "Do♯4", "Re4", "Mi♭4", "Mi4", "Fa4", "Fa♯4", "Sol4", "Sol♯4", "La4", "Si♭4", "Si4", "Do5"]
    assert [k[0] for k in keys] == (en if lang == "en" else es)
    assert [k[1] for k in keys] == [False, True, False, True, False, False, True, False, True, False, True, False, False]
    assert [b["v"] for b in R["piano"]] == [str(m) for m in range(60, 73)]
    assert R["got"][4:6] == [{"step": "C", "alter": 1, "oct": 4, "midi": 61}, {"step": "C", "alter": 0, "oct": 5, "midi": 72}]
    # in Gb major the black keys are flats
    assert [b["name"] for b in R["piano2"]] == (["G♭4", "G4", "A♭4", "A4", "B♭4"] if lang == "en" else ["Sol♭4", "Sol4", "La♭4", "La4", "Si♭4"])


@BROWSER
@pytest.mark.parametrize("lang", ["en", "es"])
def test_keys(page, lang):
    R = page[lang]
    names = [b["name"] for b in R["keys"]]
    en = ["C♭ major", "G♭ major", "D♭ major", "A♭ major", "E♭ major", "B♭ major", "F major", "C major", "G major", "D major",
          "A major", "E major", "B major", "F♯ major", "C♯ major"]
    es = ["Do♭ mayor", "Sol♭ mayor", "Re♭ mayor", "La♭ mayor", "Mi♭ mayor", "Si♭ mayor", "Fa mayor", "Do mayor", "Sol mayor", "Re mayor",
          "La mayor", "Mi mayor", "Si mayor", "Fa♯ mayor", "Do♯ mayor"]
    assert names == (en if lang == "en" else es)
    assert [b["v"] for b in R["keys"]] == [str(f) for f in range(-7, 8)]
    assert R["minor"][0] == ("A♭ minor" if lang == "en" else "La♭ menor") and R["minor"][7] == ("A minor" if lang == "en" else "La menor")
    assert R["minor"][14] == ("A♯ minor" if lang == "en" else "La♯ menor")
    assert R["got"][6:8] == [{"fifths": 6, "mode": "major", "step": "F", "alter": 1}, {"fifths": -7, "mode": "minor", "step": "A", "alter": -1}]
    assert R["viaT"][1] == "KEY-ZERO"

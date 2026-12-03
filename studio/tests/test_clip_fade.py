"""A clip's fade in is the host's to choose (director 2026-12-02, after studio's sound gate on course pub-cc81a3e: a tapped
plate note, a clip starting on the note's own onset, sounded 3.5-11.6 dB below the same note in Play, because every clip
faded in over 0.5 s). MTSound.playClip(src, t0, t1, {fadeIn}) and MTSound.play(au, {fadeIn}) fade in over fadeIn
seconds; without it the fade stays 0.5 s (every other player unchanged).
On a blank page with web/sound.js alone and a 3 s tone, the element's gain on the bus (its share of the bus level, its
gain at 0.9 s) and the level at the destination (an AnalyserNode tap), 120 ms into the sound. Fail-first: on main
8e3fd8a's sound.js the {fadeIn: 0.03} clip is still at a third of its level at 120 ms, as the default one is."""
import json
import math
import os
import shutil
import struct
import subprocess
import threading
import wave
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SOUND = Path(os.environ.get("MT_SOUND_JS", str(ROOT / "src/studio/web/sound.js")))
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"

NEEDS = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")),
                           reason="needs node, playwright-core and the headless shell")

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>t</title></head><body>
<audio id="au" src="tone.wav" preload="auto"></audio><script src="sound.js"></script></body></html>"""

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.addInitScript(() => {  // every AudioContext's destination also feeds an AnalyserNode
  const AC = window.AudioContext; window.__ctxs = [];
  window.AudioContext = function (...a) { const c = new AC(...a); window.__ctxs.push(c); c.__an = c.createAnalyser(); c.__an.fftSize = 512; return c; };
  window.AudioContext.prototype = AC.prototype;
  const conn = AudioNode.prototype.connect;
  AudioNode.prototype.connect = function (dst, ...r) { if (dst instanceof AudioDestinationNode && this.context.__an) conn.call(this, this.context.__an); return conn.call(this, dst, ...r); };
});
await p.goto(process.argv[2], { waitUntil: 'load' });
const out = { errs };
// one case: start the sound, then read the gain and the destination's level 120 ms after the element plays, and at 0.9 s
const run = (how) => p.evaluate(async how => {
  const rms = () => { let m = 0; for (const c of window.__ctxs) { const d = new Float32Array(512); c.__an.getFloatTimeDomainData(d); let s = 0; for (const x of d) s += x * x; m = Math.max(m, Math.sqrt(s / 512)); } return m; };
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  let au, stop;
  if (how.clip) { const c = MTSound.playClip('tone.wav', 200, 2500, how.opts); au = c.audio; stop = c.stop; }
  else { au = document.getElementById('au'); au.currentTime = 0.2; MTSound.play(au, how.opts).catch(() => {}); stop = () => MTSound.pause(au); }
  await new Promise(r => { if (!au.paused && au.currentTime > 0.2) r(); else au.addEventListener('playing', r, { once: true }); });
  await sleep(120);
  const g = () => (au._mtGain ? au._mtGain.gain.value : au.volume);
  const early = { gain: g(), rms: rms() };
  await sleep(780);
  const late = { gain: g(), rms: rms() };
  stop(); await sleep(400);
  return { early, late, paused: au.paused };
}, how);
out.clip_default = await run({ clip: true, opts: {} });
out.clip_short = await run({ clip: true, opts: { fadeIn: 0.03 } });
out.clip_zero = await run({ clip: true, opts: { fadeIn: 0 } });
out.play_short = await run({ clip: false, opts: { fadeIn: 0.03 } });
out.play_default = await run({ clip: false, opts: {} });
console.log(JSON.stringify(out)); await b.close();
"""


def _tone(path: Path, secs: float = 3.0, rate: int = 22050):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(2 * math.pi * 440 * i / rate))) for i in range(int(secs * rate))))


class _H(SimpleHTTPRequestHandler):
    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, BrokenPipeError):
            pass

    def log_message(self, *a, **k):
        pass


@pytest.fixture(scope="module")
def got(tmp_path_factory):
    site = tmp_path_factory.mktemp("fade")
    (site / "index.html").write_text(PAGE, encoding="utf-8")
    shutil.copyfile(SOUND, site / "sound.js")
    _tone(site / "tone.wav")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(site)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    f = site / "p.mjs"
    f.write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/index.html"], capture_output=True, text=True, timeout=120)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def _share(case):
    return case["early"]["gain"] / case["late"]["gain"]


@NEEDS
@pytest.mark.parametrize("case", ["clip_short", "clip_zero", "play_short"])
def test_a_short_fade_is_at_full_level_at_once(got, case):
    c = got[case]
    assert not got["errs"], got["errs"]
    assert c["late"]["gain"] > 0.05 and c["late"]["rms"] > 1e-3, c       # it plays, at the bus level
    assert _share(c) > 0.95, c                                           # full level 120 ms in
    assert c["early"]["rms"] > 0.8 * c["late"]["rms"], c                 # and so at the destination
    assert c["paused"], c                                                # its stop still lands


@NEEDS
@pytest.mark.parametrize("case", ["clip_default", "play_default"])
def test_without_it_the_fade_stays_half_a_second(got, case):
    c = got[case]
    assert c["late"]["gain"] > 0.05 and c["paused"], c
    assert 0.1 < _share(c) < 0.7, c                                      # still rising 120 ms in (0.5 s ramp)
    assert c["early"]["rms"] < 0.75 * c["late"]["rms"], c

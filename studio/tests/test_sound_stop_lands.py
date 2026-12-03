"""Stop always lands, and a press wakes the page's sound (owner report 2026-11-30: a Play that ran silent and a Stop that
did nothing, on every chapter's head; director: the hardening, and Safari's rule that a suspended AudioContext resumes
only inside the press itself).
- MTSound.pause(au) a second time while its pause is on the way does not put the pause off: the element is paused
  within the 0.15 s fade (+ a margin), even when a host calls pause, or claims the bus with another owner, on every
  frame (the course's head player did, and the element played on at gain 0 with its clock running);
- a Play after a pause still cancels the pending pause (the sound goes on);
- an AudioContext made before any press (the page's, MTSound.context()) is resumed inside the very next press
  (pointerdown, keydown or click, in the capture phase, before any host's handler or await), so a player that routes an
  <audio> into it is never silent because the context slept.
On a blank page with web/sound.js alone and a 3 s tone. Fail-first: on cd90df5's sound.js the element plays on for the
whole second and the context is never resumed by a press."""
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
<button id="other" type="button">not a player</button><audio id="au" src="tone.wav" preload="auto"></audio>
<script src="sound.js"></script></body></html>"""

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(process.argv[2], { waitUntil: 'load' });
await p.evaluate(() => new Promise(r => { const a = document.getElementById('au'); if (a.readyState >= 1) r(); else a.addEventListener('loadedmetadata', r, { once: true }); }));
const out = { errs };
// 1. a context asleep before any press (Safari makes one suspended outside a press; the headless shell ignores
// --autoplay-policy, so it is put to sleep here), then a press on something that is not a player
out.wake = await p.evaluate(async () => { const c = MTSound.context(); await c.suspend(); window.__calls = []; const r = c.resume.bind(c);
  c.resume = () => { window.__calls.push(window.event ? window.event.type : null); return r(); }; return { before: c.state }; });
await p.click('#other'); await p.waitForTimeout(300);
Object.assign(out.wake, await p.evaluate(() => ({ after: MTSound.context().state, calls: window.__calls })));
// 2. play, then pause on every frame for a second (a host re-claiming or stopping each tick)
out.repeat = await p.evaluate(async () => {
  const a = document.getElementById('au'); await MTSound.play(a).catch(() => {}); await new Promise(r => setTimeout(r, 400));
  const t0 = performance.now(); let at = null;
  await new Promise(r => { const f = () => { if (a.paused && at == null) at = performance.now() - t0; if (performance.now() - t0 > 1000) return r(); MTSound.pause(a); requestAnimationFrame(f); }; f(); });
  return { pausedAt: at, paused: a.paused };
});
// 3. play, then another owner claims the bus on every frame (the course's head player before its fix)
out.claim = await p.evaluate(async () => {
  const a = document.getElementById('au'); a.currentTime = 0; await MTSound.play(a).catch(() => {}); await new Promise(r => setTimeout(r, 400));
  const other = { fadeOut() {} }; const t0 = performance.now(); let at = null;
  await new Promise(r => { const f = () => { if (a.paused && at == null) at = performance.now() - t0; if (performance.now() - t0 > 1000) return r(); MTSound.claim(other); requestAnimationFrame(f); }; f(); });
  MTSound.release(other);
  return { pausedAt: at, paused: a.paused };
});
// 4. a Play right after a pause still goes on
out.replay = await p.evaluate(async () => {
  const a = document.getElementById('au'); a.currentTime = 0; await MTSound.play(a).catch(() => {}); await new Promise(r => setTimeout(r, 300));
  MTSound.pause(a); await new Promise(r => setTimeout(r, 50)); await MTSound.play(a).catch(() => {}); await new Promise(r => setTimeout(r, 600));
  const g = a._mtGain ? a._mtGain.gain.value : null; const res = { paused: a.paused, gain: g }; MTSound.pause(a); return res;
});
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
    site = tmp_path_factory.mktemp("stop")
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


@NEEDS
def test_a_repeated_pause_still_lands(got):
    r = got["repeat"]
    assert not got["errs"] and r["paused"] and r["pausedAt"] is not None and r["pausedAt"] < 400, got


@NEEDS
def test_a_claim_on_every_frame_still_stops_the_other_sound(got):
    r = got["claim"]
    assert r["paused"] and r["pausedAt"] is not None and r["pausedAt"] < 400, got  # never playing on at gain 0


@NEEDS
def test_a_play_after_a_pause_goes_on(got):
    r = got["replay"]
    assert r["paused"] is False and (r["gain"] is None or r["gain"] > 0.05), got


@NEEDS
def test_a_press_wakes_a_sleeping_context(got):
    w = got["wake"]
    assert w["before"] == "suspended", w
    assert w["after"] == "running" and any(t in ("pointerdown", "mousedown", "keydown", "click", "touchend") for t in w["calls"]), w

"""Where MTSound.ask's box goes (design's practice gate 2026-12-03, P2-7: the "Sound is off · Turn on" box, placed under
the first answer, covered the answer line at 1440 and two answer buttons at 390 and 320; director: an option the caller
can pass, every existing caller unchanged).
- ask(button, {slot}) puts the box inside the slot, in the flow: it covers no answer and the answers above the slot do
  not move; Turn on resolves true and gives focus back to the button; a slot below the window is scrolled into view;
- ask(button, {anchor}) puts the box inside the anchor, at its top-right corner 8 px in, inside the window, over no
  answer button; Turn on resolves true and gives focus back to the button; Escape resolves false and stays muted;
- with the anchor scrolled partly out of view, the box stays inside the window;
- without an anchor, unchanged: ask(button) and a muted press on a [data-mt-play] player put the box under the button,
  centred on it, inside the window (the place course players, listening guides and plates get today).
On a blank page with web/sound.js alone (a practice-like panel: a staff box, seven answers, a line), at 1440, 390 and
320 px. MT_SOUND_JS runs another sound.js (main's before the change: the slot and anchor cases fail, the unchanged ones pass)."""
import json
import os
import shutil
import subprocess
import threading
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
WIDTHS = (1440, 390, 320)

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>t</title><style>
body{margin:0;font:16px sans-serif}.pad{height:300px}
.panel{max-width:590px;margin:0 auto;padding:0 16px}
.staff{height:180px;border:1px solid #999}
.ans{display:grid;grid-template-columns:repeat(auto-fill,minmax(72px,1fr));gap:8px;margin-top:12px}
.ans button{min-height:44px}.line{margin-top:8px;min-height:24px}
</style></head><body><div class="pad"></div>
<div class="panel"><div class="staff" id="staff"></div>
<div class="ans" id="ans"><button>C</button><button>D</button><button>E</button><button>F</button><button>G</button>
<button>A</button><button>B</button></div><p class="line" id="line">Not quite: that was C5</p><div id="slot"></div>
<button id="player" type="button" data-mt-play aria-pressed="false">Play</button></div>
<div class="pad" style="height:1600px"></div><script src="sound.js"></script></body></html>"""

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const out = {};
for (const w of %(widths)s) {
  const p = await b.newPage({ viewport: { width: w, height: 800 }, reducedMotion: 'reduce' }); const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(process.argv[2], { waitUntil: 'load' });
  await p.evaluate(() => { MTSound.setMuted(true); document.getElementById('staff').scrollIntoView({ block: 'center' }); });
  const R = el => { const r = el.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; };
  const snap = () => p.evaluate(() => {
    const R = el => { const r = el.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; };
    const box = document.querySelector('.mt-sound-ask');
    return { box: box ? R(box) : null, inSlot: !!document.querySelector('#slot > .mt-sound-ask'), staff: R(document.getElementById('staff')), first: R(document.querySelector('#ans button')),
             player: R(document.getElementById('player')), line: R(document.getElementById('line')),
             answers: [...document.querySelectorAll('#ans button')].map(R), win: { w: innerWidth, h: innerHeight } };
  });
  const run = async (how, finish) => {
    const before = await snap();
    await p.evaluate(how => { const first = document.querySelector('#ans button');
      window.__res = undefined; window.__p = how === 'plain' ? MTSound.ask(first)
        : how === 'slot' ? MTSound.ask(first, { slot: document.getElementById('slot') })
        : MTSound.ask(first, { anchor: document.getElementById('staff') });
      window.__p.then(v => { window.__res = v; }); }, how);
    await p.waitForTimeout(150); const s = await snap(); s.answersBefore = before.answers;
    if (finish === 'on') await p.click('.mt-sound-ask button'); else await p.keyboard.press('Escape');
    await p.waitForTimeout(100);
    Object.assign(s, await p.evaluate(() => { const first = document.querySelector('#ans button');
      return { res: window.__res, focusBack: document.activeElement === first, muted: MTSound.muted, gone: !document.querySelector('.mt-sound-ask') }; }));
    await p.evaluate(() => MTSound.setMuted(true));
    return s;
  };
  const o = { errs };
  o.plain = await run('plain', 'esc');
  o.anchorOn = await run('anchor', 'on');
  o.anchorEsc = await run('anchor', 'esc');
  o.slotOn = await run('slot', 'on');
  o.slotEsc = await run('slot', 'esc');
  // a player pressed while muted: the box under the player (no anchor reaches this path)
  await p.click('#player'); await p.waitForTimeout(150); o.player = await snap(); await p.keyboard.press('Escape'); await p.waitForTimeout(100);
  // the anchor scrolled partly above the window: the box stays inside the window
  await p.evaluate(() => { const s = document.getElementById('staff'); scrollBy(0, s.getBoundingClientRect().top + 60); });
  o.scrolled = await run('anchor', 'esc');
  // the slot below the window (the answers at the window's foot): the box is brought into view
  await p.evaluate(() => { const a = document.getElementById('ans'); scrollBy(0, a.getBoundingClientRect().bottom - innerHeight + 4); });
  o.slotLow = await run('slot', 'esc');
  out[w] = o; await p.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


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
    site = tmp_path_factory.mktemp("ask")
    (site / "index.html").write_text(PAGE, encoding="utf-8")
    shutil.copyfile(SOUND, site / "sound.js")
    cache = tmp_path_factory.mktemp("xdg")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(site)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    f = site / "p.mjs"
    f.write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME)))
                 .replace("%(widths)s", json.dumps(list(WIDTHS))), encoding="utf-8")
    env = dict(os.environ, XDG_CACHE_HOME=str(cache), DBUS_SESSION_BUS_ADDRESS="disabled:")
    try:
        r = subprocess.run(["node", str(f), f"http://127.0.0.1:{httpd.server_address[1]}/index.html"],
                           capture_output=True, text=True, timeout=180, env=env)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def _inside(a, w, slack=0.5):
    return a["l"] >= 8 - slack and a["t"] >= 8 - slack and a["r"] <= w["w"] - 8 + slack and a["b"] <= w["h"] - 8 + slack


def _meets(a, b):
    return a["l"] < b["r"] and b["l"] < a["r"] and a["t"] < b["b"] and b["t"] < a["b"]


def _under(box, btn, win):
    """Where ask() puts the box without an anchor: 8 px under the button, centred on it, clamped into the window."""
    w = box["r"] - box["l"]
    left = min(max(8, (btn["l"] + btn["r"]) / 2 - w / 2), win["w"] - w - 8)
    return abs(box["l"] - round(left)) <= 1 and abs(box["t"] - round(btn["b"] + 8)) <= 1


@NEEDS
@pytest.mark.parametrize("w", WIDTHS)
def test_an_anchored_ask_sits_inside_its_anchor_over_no_answer(got, w):
    o = got[str(w)]
    assert not o["errs"], o["errs"]
    s = o["anchorOn"]
    box, st = s["box"], s["staff"]
    assert box, s
    assert abs(box["r"] - (st["r"] - 8)) <= 1 and abs(box["t"] - (st["t"] + 8)) <= 1, (w, box, st)  # top-right, 8 px in
    assert box["l"] >= st["l"] - 0.5 and box["b"] <= st["b"] + 0.5, (w, box, st)                   # inside the staff box
    assert _inside(box, s["win"]), (w, box, s["win"])
    assert not any(_meets(box, a) for a in s["answers"]) and not _meets(box, s["line"]), (w, box)


@NEEDS
@pytest.mark.parametrize("w", WIDTHS)
def test_an_anchored_ask_answers_and_gives_focus_back(got, w):
    on, esc = got[str(w)]["anchorOn"], got[str(w)]["anchorEsc"]
    assert on["res"] is True and on["muted"] is False and on["gone"] and on["focusBack"], on
    assert esc["res"] is False and esc["muted"] is True and esc["gone"] and esc["focusBack"], esc


@NEEDS
@pytest.mark.parametrize("w", WIDTHS)
def test_an_anchor_partly_out_of_view_keeps_the_box_in_the_window(got, w):
    s = got[str(w)]["scrolled"]
    assert s["staff"]["t"] < 0 and s["box"] and _inside(s["box"], s["win"]), s


@NEEDS
@pytest.mark.parametrize("w", WIDTHS)
def test_without_an_anchor_the_box_is_where_it_always_was(got, w):
    o = got[str(w)]
    p, pl = o["plain"], o["player"]
    assert p["box"] and _under(p["box"], p["first"], p["win"]) and _inside(p["box"], p["win"]), p
    assert p["res"] is False and p["muted"] is True and p["gone"] and p["focusBack"], p
    assert pl["box"] and _under(pl["box"], pl["player"], pl["win"]) and _inside(pl["box"], pl["win"]), pl


@NEEDS
@pytest.mark.parametrize("w", WIDTHS)
def test_a_slotted_ask_sits_in_the_flow_and_moves_nothing_above(got, w):
    o = got[str(w)]
    for k in ("slotOn", "slotEsc"):
        s = o[k]
        assert s["box"] and s["inSlot"] and _inside(s["box"], s["win"]), (w, k, s)
        assert not any(_meets(s["box"], a) for a in s["answers"]) and not _meets(s["box"], s["line"]), (w, k, s["box"])
        assert s["answers"] == s["answersBefore"], (w, k)  # the answers stay under the finger
    on, esc = o["slotOn"], o["slotEsc"]
    assert on["res"] is True and on["muted"] is False and on["gone"] and on["focusBack"], on
    assert esc["res"] is False and esc["muted"] is True and esc["gone"] and esc["focusBack"], esc


@NEEDS
@pytest.mark.parametrize("w", WIDTHS)
def test_a_slot_below_the_window_is_brought_into_view(got, w):
    s = got[str(w)]["slotLow"]
    assert s["box"] and s["inSlot"] and _inside(s["box"], s["win"]), s

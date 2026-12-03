"""Reading practice, the rhythm track's timing (handoff/plans/practice-interfaces.md section 3; spec 1.3):
src/studio/web/modules/practice-tap.js (window.MTTap), checked in node against hand tables written apart from the code:
- onsetsMs: a bar's onsets, written in quarter notes (onsetsBeats; a quarter = 1, an eighth = 0.5), to ms at a tempo
  that counts the bar's beat unit (a quarter, or a dotted quarter in 6/8 felt in two);
- clickTimes: the count-in and the bars' clicks, the downbeats marked;
- latency: the median offset, clamped to +-250 ms;
- a session driven by a fake AudioContext, a fake clock and fake timers: the clicks it schedules (1320 Hz on the
  downbeat, 880 Hz otherwise, through MTSound.output()), the states in order, the taps scored by MTPractice.scoreTaps
  after the latency is taken off; measureLatency over 8 clicks.
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TAP = ROOT / "src/studio/web/modules/practice-tap.js"

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs node")

# a fake AudioContext, clock and timers: time moves only when the test says so
FAKES = r"""
const clock = { ms: 1000 };
const now = () => clock.ms;
const timers = { q: [], id: 0,
  setTimeout(fn, ms) { const id = ++this.id; this.q.push({ id, at: clock.ms + Math.max(0, ms || 0), fn }); return id; },
  clearTimeout(id) { this.q = this.q.filter(x => x.id !== id); } };
// move the clock to ms, firing every timer due on the way, in time order
function advance(ms) {
  for (;;) {
    timers.q.sort((a, b) => a.at - b.at || a.id - b.id);
    const x = timers.q[0];
    if (!x || x.at > ms) break;
    timers.q.shift(); clock.ms = Math.max(clock.ms, x.at); x.fn();
  }
  clock.ms = Math.max(clock.ms, ms);
}
function fakeAc() {
  const param = v => ({ value: v, setValueAtTime() {}, exponentialRampToValueAtTime() {}, linearRampToValueAtTime() {}, cancelScheduledValues() {} });
  const ac = { oscs: [], gains: [], destination: { name: 'destination' }, state: 'running',
    get currentTime() { return clock.ms / 1000; }, resume() { return Promise.resolve(); },
    createOscillator() { const o = { frequency: param(440), type: 'sine', to: null, startAt: null, stopAt: null,
      connect(n) { o.to = n; return n; }, start(t) { o.startAt = t; }, stop(t) { o.stopAt = t; }, disconnect() {} }; ac.oscs.push(o); return o; },
    createGain() { const g = { gain: param(1), to: null, connect(n) { g.to = n; return n; }, disconnect() {} }; ac.gains.push(g); return g; } };
  return ac;
}
"""


def run(js: str):
    """Run async js in node with MTTap loaded as T (and the fakes above); returns what it returns, as JSON."""
    prog = (f"const T = require({json.dumps(str(TAP))});\n{FAKES}\n"
            f"(async () => {{ {js} }})().then(o => console.log(JSON.stringify(o)), e => {{ console.error(e && e.stack || e); process.exit(1); }});")
    r = subprocess.run(["node", "-e", prog], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout)


def test_the_module_loads():
    assert TAP.exists(), TAP
    got = run("return Object.keys(T).sort();")
    for k in ("onsetsMs", "clickTimes", "latency", "createSession", "measureLatency"):
        assert k in got, (k, got)


def test_onsets_ms():
    # 4/4: quarter, eighth, eighth, quarter, quarter (written in quarters: 0, 1, 1.5, 2, 3)
    bar = [0, 1, 1.5, 2, 3]
    got = run(f"const b = {json.dumps(bar)}; return [T.onsetsMs(b, 60, 'quarter'), T.onsetsMs(b, 120, 'quarter')];")
    assert got == [[0, 1000, 1500, 2000, 3000], [0, 500, 750, 1000, 1500]]
    # 6/8 in two: quarter-eighth, three eighths (0, 1, 1.5, 2, 2.5 quarters); the tempo counts dotted quarters, so at
    # 60 a dotted quarter is 1000 ms, an eighth 333.33 ms
    bar = [0, 1, 1.5, 2, 2.5]
    got = run(f"const b = {json.dumps(bar)}; return [T.onsetsMs(b, 60, 'dotted-quarter'), T.onsetsMs(b, 120, 'dotted-quarter')].map(a => a.map(x => Math.round(x * 100) / 100));")
    assert got == [[0, 666.67, 1000, 1333.33, 1666.67], [0, 333.33, 500, 666.67, 833.33]]
    # the unit defaults to a quarter
    assert run("return T.onsetsMs([0, 2], 60);") == [0, 2000]


def test_click_times():
    got = run("return T.clickTimes({ beatsPerBar: 4, bars: 1, countInBars: 1, bpm: 60, beatUnit: 'quarter' });")
    assert [c["t"] for c in got] == [0, 1000, 2000, 3000, 4000, 5000, 6000, 7000]
    assert [c["down"] for c in got] == [True, False, False, False, True, False, False, False]
    got = run("return T.clickTimes({ beatsPerBar: 3, bars: 2, countInBars: 1, bpm: 120, beatUnit: 'quarter' });")
    assert [c["t"] for c in got] == [0, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000]
    assert [i for i, c in enumerate(got) if c["down"]] == [0, 3, 6]
    # 6/8 felt in two: two clicks a bar, one per dotted quarter
    got = run("return T.clickTimes({ beatsPerBar: 2, bars: 1, countInBars: 1, bpm: 60, beatUnit: 'dotted-quarter' });")
    assert [c["t"] for c in got] == [0, 1000, 2000, 3000]
    assert [c["down"] for c in got] == [True, False, True, False]
    # no count-in
    got = run("return T.clickTimes({ beatsPerBar: 2, bars: 2, countInBars: 0, bpm: 100 });")
    assert [c["t"] for c in got] == [0, 600, 1200, 1800] and [c["down"] for c in got] == [True, False, True, False]


def test_latency():
    got = run("return [T.latency([10, 20, 30, 1000]), T.latency([5, 100, 30]), T.latency([40]), T.latency([]),"
              " T.latency([300, 400, 500]), T.latency([-400, -300, -500]), T.latency([-20, -40, -30])];")
    assert got == [25, 30, 40, 0, 250, -250, -30]


# the bar every session test taps: 4/4 quarter, two eighths, quarter, quarter (onsets 0, 1, 1.5, 2, 3 quarters)
BAR = {"onsetsBeats": [0, 1, 1.5, 2, 3], "beatsPerBar": 4, "beatUnit": "quarter"}
WANT_MS = [0, 1000, 1500, 2000, 3000]  # at 60


def session_js(extra_opts: str, tap_shift: int, explicit: bool = False) -> str:
    """A session on BAR at 60 with one count-in bar; taps at each onset + tap_shift (the clock moved there and tap()
    called with no time, or tap(t) with the time); then the clock runs past the end."""
    tap = "s.tap(t);" if explicit else "advance(t); s.tap();"
    return f"""const ac = fakeAc(); const states = [], clicks = [];
      const s = T.createSession({{ bar: {json.dumps(BAR)}, bpm: 60, countInBars: 1, ac, now, timers {extra_opts} }});
      s.on('state', x => states.push(x)); s.on('click', c => clicks.push(c));
      const p = s.start();
      const t0 = s.t0, bar0 = t0 + 4000;
      for (const o of {json.dumps(WANT_MS)}) {{ const t = bar0 + o + {tap_shift}; {tap} }}
      advance(t0 + 20000);
      const res = await p;
      return {{ states, clicks, res, same: JSON.stringify(res) === JSON.stringify(s.result()),
        oscs: ac.oscs.map(o => ({{ f: o.frequency.value, at: Math.round((o.startAt * 1000 - t0) * 1000) / 1000 }})),
        dest: ac.gains.every(g => g.to === ac.destination || ac.gains.includes(g.to)) }};"""


def test_session_taps_on_the_onsets():
    got = run(session_js("", 0))
    assert got["states"] == ["idle", "counting", "tapping", "done"]
    assert [n["kind"] for n in got["res"]["notes"]] == ["on"] * 5 and got["res"]["extra"] == 0
    assert [round(n["ms"]) for n in got["res"]["notes"]] == [0] * 5
    # onsets and taps in the result: ms from the first tapped bar's downbeat
    assert got["res"]["onsetsMs"] == WANT_MS and [round(t) for t in got["res"]["tapsMs"]] == WANT_MS
    assert got["same"], "start() resolves with result()"
    # one bar counted in, one bar tapped: 8 clicks a second apart, 1320 Hz on each downbeat, 880 Hz otherwise,
    # scheduled on the AudioContext at the clock's count-in start
    assert [o["f"] for o in got["oscs"]] == [1320, 880, 880, 880, 1320, 880, 880, 880]
    assert [o["at"] for o in got["oscs"]] == [0, 1000, 2000, 3000, 4000, 5000, 6000, 7000]
    assert [c["t"] for c in got["clicks"]] == [0, 1000, 2000, 3000, 4000, 5000, 6000, 7000]
    assert [c["down"] for c in got["clicks"]] == [True, False, False, False, True, False, False, False]
    assert got["dest"]


def test_session_late_taps_and_the_latency():
    got = run(session_js("", 80))
    assert [n["kind"] for n in got["res"]["notes"]] == ["late"] * 5
    assert [round(n["ms"]) for n in got["res"]["notes"]] == [80] * 5
    got = run(session_js(", latencyMs: 80", 80, explicit=True))
    assert [n["kind"] for n in got["res"]["notes"]] == ["on"] * 5
    assert [round(n["ms"]) for n in got["res"]["notes"]] == [0] * 5
    assert [round(t) for t in got["res"]["tapsMs"]] == WANT_MS  # the latency taken off
    assert got["res"]["latencyMs"] == 80


def test_session_misses_and_extras():
    js = f"""const ac = fakeAc(); const s = T.createSession({{ bar: {json.dumps(BAR)}, bpm: 60, ac, now, timers }});
      const p = s.start(); const b = s.t0 + 4000;
      for (const t of [0, 500, 1000, 2000, 3000]) s.tap(b + t);  // 1500 missed, 500 extra
      advance(s.t0 + 20000); return await p;"""
    got = run(js)
    assert [n["kind"] for n in got["notes"]] == ["on", "on", "missed", "on", "on"] and got["extra"] == 1


def test_session_two_bars_and_six_eight():
    # bars: 2 repeats the bar; 6/8 in two at 60 to the dotted quarter: count-in 2000 ms, then the onsets
    bar = {"onsetsBeats": [0, 1, 1.5, 2, 2.5], "beatsPerBar": 2, "beatUnit": "dotted-quarter"}
    js = f"""const ac = fakeAc(); const s = T.createSession({{ bar: {json.dumps(bar)}, bars: 2, bpm: 60, ac, now, timers }});
      const p = s.start(); advance(s.t0 + 20000); const r = await p;
      return {{ on: r.onsetsMs.map(x => Math.round(x)), n: ac.oscs.length, f: ac.oscs.map(o => o.frequency.value),
        kinds: r.notes.map(n => n.kind) }};"""
    got = run(js)
    assert got["on"] == [0, 667, 1000, 1333, 1667, 2000, 2667, 3000, 3333, 3667]
    assert got["n"] == 6 and got["f"] == [1320, 880, 1320, 880, 1320, 880]
    assert got["kinds"] == ["missed"] * 10


def test_session_sounds_through_the_bus():
    # without an injected ac, the page's MTSound.context() and MTSound.output() are used
    js = f"""const ac = fakeAc(), bus = {{ name: 'bus' }};
      globalThis.MTSound = {{ context: () => ac, output: () => bus }};
      const s = T.createSession({{ bar: {json.dumps(BAR)}, bpm: 60, now, timers }});
      const p = s.start(); advance(s.t0 + 20000); await p;
      const ends = ac.gains.filter(g => !ac.gains.includes(g.to)).map(g => g.to && g.to.name);
      return {{ n: ac.oscs.length, ends: [...new Set(ends)] }};"""
    got = run(js)
    assert got == {"n": 8, "ends": ["bus"]}


def test_hear_it_plays_the_bar_with_the_click():
    # play: true ("Hear it", spec 1.3): the clicks, and a tone on each written onset after the count-in
    js = f"""const ac = fakeAc(); const s = T.createSession({{ bar: {json.dumps(BAR)}, bpm: 60, play: true, ac, now, timers }});
      const p = s.start(); const t0 = s.t0; advance(t0 + 20000); await p;
      const ats = ac.oscs.filter(o => o.frequency.value !== 1320 && o.frequency.value !== 880).map(o => Math.round(o.startAt * 1000 - t0));
      return {{ n: ac.oscs.length, ats }};"""
    got = run(js)
    assert got == {"n": 8 + 5, "ats": [4000, 5000, 5500, 6000, 7000]}


def test_session_stop():
    js = f"""const ac = fakeAc(); const states = [];
      const s = T.createSession({{ bar: {json.dumps(BAR)}, bpm: 60, ac, now, timers }});
      s.on('state', x => states.push(x)); const p = s.start();
      advance(s.t0 + 1500); const at = clock.ms; s.stop(); advance(s.t0 + 20000);
      const r = await p; return {{ states, r, silent: ac.oscs.filter(o => o.startAt * 1000 > at).every(o => o.stopAt * 1000 <= at + 1) }};"""
    got = run(js)
    # stopped while counting in: back to idle, no result, every click still to come silenced
    assert got["states"] == ["idle", "counting", "idle"] and got["r"] is None and got["silent"]


def test_measure_latency():
    # 8 clicks at 60: the reader taps 30-50 ms after each (median 40); one wild tap does not move it
    js = """const ac = fakeAc(); const s = T.measureLatency({ bpm: 60, clicks: 8, ac, now, timers });
      const states = []; s.on('state', x => states.push(x));
      const p = s.start(); const off = [30, 40, 50, 40, 35, 45, 40, 250];
      off.forEach((d, i) => s.tap(s.t0 + i * 1000 + d));
      advance(s.t0 + 20000); const r = await p;
      return { r, states, n: ac.oscs.length };"""
    got = run(js)
    assert got["r"] == 40 and got["n"] == 8 and got["states"] == ["idle", "counting", "tapping", "done"]
    # too few taps to tell: null
    js = """const ac = fakeAc(); const s = T.measureLatency({ bpm: 60, clicks: 8, ac, now, timers });
      const p = s.start(); s.tap(s.t0 + 20); s.tap(s.t0 + 1020); advance(s.t0 + 20000); return { r: await p };"""
    assert run(js) == {"r": None}

"""Design's gate on studio 1badd15, the results story: the honesty items (director 2026-11-26: a test for each).
SM10, each arm's comparison is labelled from the arm's own reference (arm C: the selected held-out pool);
SM12, the hypothesis plots use a fixed scale per primary metric from the protocol (shares ±1, H2 ±2 per bar), never
the card's own largest value; SM14, a score with a repeat says how many bars are written; SM5, the player's length
covers its audio; and a value that rounds to zero is printed without a sign."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
APP = (ROOT / "src/studio/web/app.js").read_text(encoding="utf-8")
NODE = bool(shutil.which("node"))


def js(names: list[str], expr: str):
    """Evaluate expr in node with the named one-line definitions from app.js (const x = ... / function x(...) {...}),
    after the page's T() over the English catalogue (app.js reads its words through it)."""
    from studio import i18n
    table = json.dumps(i18n.js_table("en", ("app",)), ensure_ascii=False)
    src = [f"const TABLE = {table};",
           "const T = (k, v) => v ? TABLE[k].replace(/\\{(\\w+)\\}/g, (m, n) => (v[n] != null ? String(v[n]) : m)) : TABLE[k];"]
    for n in names:
        m = re.search(rf"^(?:const {n} = .*|function {n}\(.*\}})$", APP, re.M)
        assert m, n
        src.append(m.group(0))
    r = subprocess.run(["node", "-e", "\n".join(src) + f"\nconsole.log(JSON.stringify({expr}));"], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


@pytest.mark.skipif(not NODE, reason="needs node")
def test_each_arm_is_labelled_by_its_reference():
    got = js(["refName"], "['heldout_sel (selected held-out pool)', 'training corpus', '', null, 'heldout_sel'].map(refName)")
    assert got == ["selected held-out pool", "training corpus", "training corpus", "training corpus", "heldout sel"]
    # the hypothesis card and the report figure take the label from the arm, never a fixed "vs training corpus"
    assert "label: 'vs training corpus'" not in APP and "cmpLine('vs training corpus'" not in APP
    assert "hcard(x, a.confirmatory, isV2 ? p1Hyp(e, a.arm, x.id) : null, isRepl(e, a.arm, x.id), a.reference)" in APP


def test_the_arm_c_reports_compare_with_the_held_out_pool():
    """The reports themselves: arm C's reference is the selected held-out pool, every other arm's the training corpus."""
    from studio import site
    for k, d in site.STORY_REPORTS.items():
        f = d / "report.json"
        if not f.exists():
            pytest.skip(f"{k}: report not on this machine")
        arms = json.loads(f.read_text())["primary"]
        arms = arms.get("arms", arms)
        for a, v in arms.items():
            if isinstance(v, dict) and "reference" in v:
                assert ("held-out" in v["reference"]) == (a == "C"), (k, a, v["reference"])


def test_the_plots_use_a_fixed_scale_from_the_protocol():
    seg = APP[APP.index("const FOREST_SCALE = "):APP.index("const cmpLine = ")]
    # shares on their full range, ±1; H2 (syncopations per bar, no bound) on a fixed symmetric-log axis to ±100
    assert "const FOREST_SCALE = { H2: { log: 0.1, max: 100, ticks: [0.1, 1, 10, 100] } };" in seg
    # the scale follows the measure (design minor, 011cbe7: Calibration B's T2 measures h2_lhl_melody_per_bar)
    assert "const forestScale = (key, metric) => FOREST_SCALE[isH2(key, metric) ? 'H2' : key] || { max: 1, ticks: [1] };" in seg
    assert "const isH2 = (key, metric) => key === 'H2' || /^h2_/.test(metric || '');" in seg
    assert "Math.max(1e-12, ...vals" not in seg and "vals.map(Math.abs)" not in seg  # no scale from the card's own values
    assert "(!sc.log ? [-m, 0, m] :" in seg and "log scale" in seg  # the scale's ends and zero are printed; the log axis says so
    assert "const est = `${sgn(c.diff)} [${sgn(c.ci_lo)}, ${sgn(c.ci_hi)}]${off ? ' · ' + T('app.story.forest.off_scale') : ''}`;" in seg  # each row prints its estimate and interval
    from studio import i18n
    assert i18n.t("app.story.forest.off_scale") == "off scale"
    assert "forest(rows, armConf === false ? null : sup, x.id, x.metric || x.name)" in APP


@pytest.mark.skipif(not NODE, reason="needs node")
def test_zero_has_no_sign():
    got = js(["num", "sgn"], "[-0.0003, -0.0012, 0.0004, 0.137, -2, 0].map(v => sgn(v))")
    assert got == ["0", "−0.001", "0", "+0.137", "−2", "0"]


def test_the_player_covers_its_audio():
    assert "get dur() { const a = this.audio.duration; return Math.max(this.entry.duration || 0, Number.isFinite(a) ? a * 1000 : 0); }" in APP
    assert "${fmt(Math.min(t, player.dur))}</b> / ${fmt(player.dur)}" in APP


def test_a_repeat_says_how_many_bars_are_written(tmp_path):
    from studio.engrave import engrave
    from studio.load import load_path
    # sample 1's shape (interleaved voice lines, no header, a closing repeat), read as the build reads a sample
    (tmp_path / "s.abc").write_text("X:1\n[V:1]f3 c c A G A B|\n[V:1]B3 c g c2 B|\n[V:1]d2 c B2 A:|\n", encoding="utf-8")
    eng = engrave(load_path(tmp_path / "s.abc", tolerant=True))
    assert (eng.n_written, len(eng.measures)) == (3, 6)  # three bars written, six played
    js_ = (ROOT / "src/studio/web/experiment.js").read_text(encoding="utf-8")
    from studio import i18n
    assert "barsTxt(p)" in js_ and "'experiment.bars.repeats.other'" in js_
    assert i18n.t("experiment.bars.repeats.other", written=3, played=6) == "3 bars (6 as played, with repeats)"
    page = (ROOT / "src/studio/page.py").read_text(encoding="utf-8")
    assert 'rinfo["bars_written"] = eng.n_written' in page

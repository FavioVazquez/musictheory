"""tools/score-diff.mjs (design 2026-11-25): the two captures are aligned before pixels are compared (a score box
landing 1-2 px lower is not a change), a real mark off the lit notes and stems still fails, and a page with no score
box in the baseline is n/a, never counted as a pass."""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
TOOL = ROOT / "tools/score-diff.mjs"
OK = shutil.which("node") and CHROME.exists() and (ROOT / "tools/node_modules/playwright-core").exists()


def page(pad=0, extra=""):
    staff = "".join(f'<line x1="10" x2="390" y1="{y}" y2="{y}" stroke="#222" stroke-width="1"/>' for y in (40, 50, 60, 70, 80))
    notes = "".join(f'<g class="note"><ellipse cx="{x}" cy="60" rx="5" ry="4" fill="#222"/><g class="stem"><path d="M{x + 4} 60V30" stroke="#222" stroke-width="1.5"/></g></g>'
                    for x in (60, 120, 180, 240, 300))
    return ("<!doctype html><meta charset=utf-8><body style='margin:0;background:#fff'><div class='sm-lg'>"
            f"<div class='sm-lg-scorebox' style='width:400px;height:120px;overflow:hidden'><svg width='400' height='120' style='display:block;margin-top:{pad}px'>"
            f"{staff}{notes}{extra}</svg></div></div>")


@pytest.mark.skipif(not OK, reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_aligned_passes_a_real_mark_fails_and_no_baseline_is_na(tmp_path):
    (tmp_path / "base.html").write_text(page(), encoding="utf-8")
    (tmp_path / "shifted.html").write_text(page(pad=2), encoding="utf-8")
    (tmp_path / "marked.html").write_text(page(pad=2, extra='<rect x="330" y="90" width="30" height="12" fill="#c00"/>'), encoding="utf-8")
    (tmp_path / "none.html").write_text("<!doctype html><body><p>No score.</p>", encoding="utf-8")

    def run(a, b):
        r = subprocess.run(["node", str(TOOL), str(CHROME), (tmp_path / a).as_uri(), (tmp_path / b).as_uri(), str(tmp_path / f"out-{a}-{b}")],
                           capture_output=True, text=True, timeout=300, cwd=ROOT / "tools")
        return r.returncode, r.stdout

    code, out = run("base.html", "shifted.html")
    assert code == 0, out
    assert "offset 0,2 px from the baseline" in out and "0 elsewhere" in out, out
    assert "2 of 2 states pass" in out and "4 n/a" in out, out  # no guide notes: the lit states are n/a
    code, out = run("base.html", "marked.html")
    assert code == 1 and "FAIL" in out, out
    code, out = run("none.html", "base.html")
    assert code == 0 and "n/a: nothing to compare (6 states)" in out and "PASS" not in out, out
    code, out = run("base.html", "none.html")
    assert code == 1 and "the new build has none" in out, out

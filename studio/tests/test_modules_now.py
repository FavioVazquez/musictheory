"""The listening guide's current-section box says it is the playing position (design on the course's 9d0ddd3,
2026-11-29: in ch 8 "Old Folks at Home" the boxed "A  The tune" under the Sections row, "Same letter, same tune.", read
as a key listing only A). The box now starts with "Now" (modules.guide.now_label, in the page's language) before the
section's letter and name; with no section current it keeps its idle line, without the label.
Rendered from the course's built american-roots chapter ($MT_COURSE_OUT, else skipped), at 1440, 390 and 320 x 900: at
0:00 and mid-recording the box reads label, letter, name, on one line where they fit, inside the guide and the viewport."""
import json
import os
import shutil
import subprocess
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from studio import i18n
from studio import modules as MO

ROOT = Path(__file__).resolve().parents[1]
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
from _course_out import course_out  # noqa: E402
OUT = course_out()
CH = OUT / "american-roots"

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s });
const out = {};
for (const w of [1440, 390, 320]) {
  const ctx = await b.newContext({ viewport: { width: w, height: 900 }, isMobile: w < 800 }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto(process.argv[2] + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(3000);
  const read = () => p.evaluate(() => [...window.__guides].filter(g => g.sections && g.sections.some(a => a.form)).map(g => {
    const s = g.nowSec, kids = [...s.children], vw = document.documentElement.clientWidth, gr = g.root.getBoundingClientRect();
    return { id: g.spec.id, kids: kids.map(k => ({ cls: k.className, t: k.textContent.trim(), ...(r => ({ l: r.left, r: r.right, top: r.top }))(k.getBoundingClientRect()) })), vw, gl: gr.left, gr: gr.right };
  }));
  const at0 = await read();
  await p.evaluate(() => { for (const g of window.__guides) if (g.sections && g.sections.length > 1) { const a = g.sections[1]; g.seek(a.t_ms + 1000); g._tick(); } });
  await p.waitForTimeout(500);
  out[w] = { at0, mid: await read(), errs };
  await ctx.close();
}
console.log(JSON.stringify(out)); await b.close();
"""


@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (CH / "specs" / "index.json").exists()),
                    reason="needs node, playwright-core, the headless shell and a built course chapter ($MT_COURSE_OUT/american-roots)")
@pytest.mark.parametrize("lang", ["en", "es"])
def test_current_section_box_says_now(tmp_path, lang):
    ch = tmp_path / "ch"
    shutil.copytree(CH / "specs", ch / "specs")
    (ch / "media").symlink_to(CH / "media")
    order = json.loads((ch / "specs" / "index.json").read_text(encoding="utf-8"))
    order.pop("explorer", None)
    (ch / "specs" / "index.json").write_text(json.dumps(order), encoding="utf-8")
    out = tmp_path / "demo"
    MO.demo(out, ch, samples=False, lang=lang)
    (tmp_path / "probe.mjs").write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(out)))
    httpd.RequestHandlerClass.log_message = lambda *a, **k: None
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(tmp_path / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/"], capture_output=True, text=True, timeout=300)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout)
    now = i18n.t("modules.guide.now_label", lang)
    bad = []
    for w, v in got.items():
        if v["errs"]:
            bad.append((w, "page errors", v["errs"][:2]))
        guides = v["at0"] + v["mid"]
        if not any(g["kids"] and g["kids"][0]["cls"] == "sm-lg-now-l" for g in guides):
            bad.append((w, "no guide with sections shows the label", [g["kids"][:1] for g in guides][:3]))
        for when in ("at0", "mid"):
            for g in v[when]:
                k = g["kids"]
                if not k or k[-1]["t"] == i18n.t("modules.guide.now_idle", lang):
                    if any(x["cls"] == "sm-lg-now-l" for x in k):
                        bad.append((w, when, g["id"], "the label on the idle line"))
                    continue
                if k[0]["cls"] != "sm-lg-now-l" or k[0]["t"] != now:
                    bad.append((w, when, g["id"], "the box does not start with the label", k))
                    continue
                for x in k:
                    if x["l"] < max(0, g["gl"]) - 0.5 or x["r"] > min(g["vw"], g["gr"]) + 0.5:
                        bad.append((w, when, g["id"], "past the guide or the viewport", x))
                if len(k) == 3 and k[2]["l"] - k[0]["l"] < 200 and abs(k[0]["top"] - k[1]["top"]) > 4:
                    bad.append((w, when, g["id"], "label and letter on different lines", k))
    assert not bad, "\n".join(map(str, bad))

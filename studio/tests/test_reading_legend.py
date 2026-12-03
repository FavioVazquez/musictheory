"""A Reading music score's legend reads as the reading track's (director 2026-11-29, a Monday MUST-FIX: its lessons
said "You don't need to read this", and the last line linked back to the track the reader is in): a guide whose spec
has legend "read" shows modules.guide.legend.read_lead and read_how, never the listening lead, and no legend_more link
even when the spec carries one; a listening guide on the same page keeps its legend and its link. English and Spanish,
on the course's built how-to-listen chapter ($MT_COURSE_OUT), its Bach guide set to read and its Stars and Stripes guide
left as it is. MT_REVIEW_SHIPPED=1 serves the package the course shipped (the fail-first run; $MT_READING_SITE)."""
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
from _course_out import course_out

ROOT = Path(__file__).resolve().parents[1]
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
CH = course_out() / "how-to-listen"
SHIPPED = Path(os.environ.get("MT_READING_SITE", str(ROOT.parents[1] / "upbeat-mcclintock-aa1753/course/work/readtest5/site"))) / "listen/how-to-listen/studio-modules"

PROBE = r"""
import { chromium } from %(pw)s;
const b = await chromium.launch({ executablePath: %(chrome)s, args: ['--mute-audio'] });
const p = await b.newPage({ viewport: { width: 1440, height: 900 } }); const errs = []; p.on('pageerror', e => errs.push(String(e)));
await p.goto(process.argv[2] + 'index.html', { waitUntil: 'load' }); await p.waitForTimeout(2500);
const r = await p.evaluate(() => [...StudioModules.ListeningGuide._all].map(g => { const l = g.root.querySelector('.sm-lg-legend');
  return { id: g.spec.id, legend: g.spec.legend || null, text: l ? l.textContent : null, more: !!(l && l.querySelector('.sm-lg-legend-more')) }; }));
console.log(JSON.stringify({ errs, guides: r })); await b.close();
"""


class _H(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = path.split("?")[0]
        if os.environ.get("MT_REVIEW_SHIPPED"):
            for name in ("modules.js", "modules.css", "tokens.css"):
                if p.endswith("/" + name) and (SHIPPED / name).exists():
                    return str(SHIPPED / name)
        return super().translate_path(path)

    def log_message(self, *a, **k):
        pass


@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node") and (CH / "specs" / "index.json").exists()),
                    reason="needs node, playwright-core, the headless shell and a built course chapter ($MT_COURSE_OUT/how-to-listen)")
@pytest.mark.parametrize("lang", ["en", "es"])
@pytest.mark.parametrize("mode", ["read", "read-notap", "read-names", "listen"])
def test_a_reading_score_says_read_along(tmp_path, lang, mode):
    ch = tmp_path / "ch"
    shutil.copytree(CH / "specs", ch / "specs")
    (ch / "media").symlink_to(CH / "media")
    order = json.loads((ch / "specs" / "index.json").read_text(encoding="utf-8"))
    order.pop("explorer", None)
    (ch / "specs" / "index.json").write_text(json.dumps(order), encoding="utf-8")
    f = ch / "specs" / "guide-bach-prelude.json"  # the chapter's synced score
    g = json.loads(f.read_text(encoding="utf-8"))
    g["legend_more"] = {"href": "../reading/index.html"}
    if mode.startswith("read"):
        g["legend"] = "read"
        # read: Note names and tap; read-notap: neither (lesson 6's pedal clips); read-names: Note names without tap
        g["reading"] = {"read": {"names": True, "tap": "record"}, "read-notap": {}, "read-names": {"names": True}}[mode]
    f.write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    out = tmp_path / "demo"
    MO.demo(out, ch, samples=False, lang=lang)
    (tmp_path / "probe.mjs").write_text(PROBE.replace("%(pw)s", json.dumps(str(PLAYWRIGHT))).replace("%(chrome)s", json.dumps(str(CHROME))), encoding="utf-8")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(_H, directory=str(out)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        r = subprocess.run(["node", str(tmp_path / "probe.mjs"), f"http://127.0.0.1:{httpd.server_address[1]}/"], capture_output=True, text=True, timeout=300)
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout)
    assert not got["errs"], got["errs"]
    lead, rlead, rhow = (i18n.t(f"modules.guide.legend.{k}", lang) for k in ("lead", "read_lead", "read_how"))
    x = next((x for x in got["guides"] if x["id"] == "bach-prelude"), None)
    assert x and x["text"], got
    if mode == "read":  # the reading track's lines, never the listening lead, and no link back to the track
        assert lead not in x["text"] and rlead in x["text"] and rhow in x["text"] and not x["more"], x
    elif mode.startswith("read"):  # a tapless reading guide never promises a tap (EN "tap", ES "toca"), nor Note names it lacks
        tap_word = {"en": "tap", "es": "toca"}[lang]
        names_word = i18n.t("modules.read.names", lang)
        assert lead not in x["text"] and rlead in x["text"] and tap_word not in x["text"].lower() and not x["more"], x
        assert (names_word in x["text"]) == (mode == "read-names"), x
    else:  # a listening chapter keeps its legend and its link
        assert lead in x["text"] and rlead not in x["text"] and x["more"], x

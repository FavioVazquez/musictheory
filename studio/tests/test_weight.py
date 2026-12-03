"""Page weight (director 2026-11-27, after design's archive build of 5e8a638 found the story page at 10.4 MB, over the
export's 10 MB per file; its first load was 0.96 MB gzipped, 0.71 of it the cards' thumbnail drawings). A light page
keeps each card's drawings (incipit, incipit_alt) in thumbs/<n>.js, out of its index, and loads them as the card nears
the screen; a single-file page keeps them in its index. tools/weight.mjs holds the budget checks qa-regress runs (PW1
first load <= 600 KB gzipped, PW2 no page data file over 5 MB raw, LZ every panel drawn once walked through)."""
import base64
import dataclasses
import gzip
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from studio import page
from studio.load import load_path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
BROWSER = bool(shutil.which("node")) and CHROME.exists() and PLAYWRIGHT.exists()
SF = any((page.synth.ROOT / "soundfonts").glob("*.sf[23]"))


def _index(html: str) -> dict:
    return json.loads(html.split('id="studio-index">')[1].split("</script>")[0].replace("<\\/", "</"))


@pytest.fixture(scope="module")
def piece():
    if not SF:
        pytest.skip("no SoundFont")
    return page.build_piece(load_path(FIX / "interleaved.abc"), {"title": "Fixture"}, pid="fixture", log=lambda *a: None)


def test_light_page_keeps_drawings_out_of_its_index(tmp_path, piece):
    assert piece.incipit.startswith("<svg")
    out = page.write_page([piece], tmp_path / "x.html", mode="gallery")
    e = _index(out.read_text(encoding="utf-8"))["pieces"][0]
    assert "incipit" not in e and "incipit_alt" not in e and e["thumb"] == "x_files/thumbs/0.js"
    js = (tmp_path / "x_files" / "thumbs" / "0.js").read_text(encoding="utf-8")
    assert js.startswith('__studioThumb(0,"')
    th = json.loads(gzip.decompress(base64.b64decode(js.split('"')[1])))
    assert th["incipit"] == piece.incipit and th["incipit_alt"] == piece.incipit_alt
    one = page.write_page([piece], tmp_path / "one.html", mode="gallery", single_file=True)
    e1 = _index(one.read_text(encoding="utf-8"))["pieces"][0]
    assert e1["incipit"] == piece.incipit and "thumb" not in e1  # one file carries everything, as before
    # a text card (no drawing) has no thumbnail script
    t = dataclasses.replace(piece, id="text", incipit="", incipit_alt=[])
    out2 = page.write_page([t], tmp_path / "t.html", mode="gallery")
    assert "thumb" not in _index(out2.read_text(encoding="utf-8"))["pieces"][0] and not list((tmp_path / "t_files" / "thumbs").glob("*.js"))


@pytest.mark.skipif(not BROWSER, reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_thumbnails_load_as_cards_near_the_screen(tmp_path, piece):
    many = [dataclasses.replace(piece, id=f"f{i:02d}", meta={**piece.meta, "title": f"Fixture {i}"}) for i in range(40)]
    out = page.write_page(many, tmp_path / "index.html", mode="gallery")
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const p = await b.newPage({{ viewport: {{ width: 1440, height: 900 }} }});
const got = [];
p.on('request', r => {{ if (/thumbs\\/\\d+\\.js$/.test(r.url())) got.push(r.url().split('/').pop()); }});
await p.goto('file://' + {json.dumps(str(out))}, {{ waitUntil: 'load' }}); await p.waitForTimeout(1200);
const laid = () => p.evaluate(() => {{ const L = e => e.getClientRects().length > 0;
  return {{ waiting: [...document.querySelectorAll('[data-thumb-wait]')].filter(L).length, drawn: [...document.querySelectorAll('.inc > svg')].filter(L).length }}; }});
const first = {{ requests: got.length, ...(await laid()) }};
await p.evaluate(async () => {{ for (let y = 0; y < document.body.scrollHeight; y += 700) {{ window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }} }});
await p.waitForTimeout(1200);
const walked = {{ requests: got.length, ...(await laid()) }};
const p2 = await b.newPage({{ viewport: {{ width: 1440, height: 900 }} }});
await p2.goto('file://' + {json.dumps(str(out))}, {{ waitUntil: 'load' }}); await p2.waitForTimeout(300);
await p2.evaluate(() => window.__studioThumbsAll());
await p2.waitForTimeout(300);
const all = await p2.evaluate(() => ({{ loaded: window.__studioIndex.pieces.filter(e => e.incipit).length,
  waiting: document.querySelectorAll('[data-thumb-wait]').length, drawn: document.querySelectorAll('.inc > svg').length }}));
await b.close(); console.log(JSON.stringify({{ first, walked, all }}));
""", encoding="utf-8")
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=180)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    f, w, a = got["first"], got["walked"], got["all"]
    assert 0 < f["requests"] < 40 and f["drawn"] == f["requests"], got  # only the cards near the screen, each drawn
    assert w["requests"] == 40 and w["waiting"] == 0 and w["drawn"] == 40, got  # walked through: every card drawn
    assert a == {"loaded": 40, "waiting": 0, "drawn": 40}, got  # the checks' hook loads and draws them all


def test_weight_budget_over_a_tree(tmp_path):
    from studio import site
    big = site.PAGE_DATA_MAX + 1
    for rel, n in [("story/index.html", big), ("story/thumbs/0.js", 1000), ("story/audio/1-0.ogg", big),
                   ("story/audio/2-0.ogg", site.MAX_FILE + 1), ("atlas/vendor/v.js", big), ("story/assets/f.woff2", 1000)]:
        f = tmp_path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"\0" * n)
    bad, notes = site.weight_problems(tmp_path)
    assert [b.split(":")[0] for b in bad] == ["story/audio/2-0.ogg", "story/index.html"]  # page data over 5 MB; a recording over 10
    assert [x.split(":")[0] for x in notes] == ["atlas/vendor/v.js", "story/audio/1-0.ogg"]  # exempt, named

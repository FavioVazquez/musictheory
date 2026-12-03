"""The Spanish atlas (design's gate on d9b2a59, 2026-11-28): the map shows in Spanish every century label and lean-in note
the English map shows, each leader starting at its own note, nothing overlapping; the studio's own words in the drawer's
credit line (source citations, a share-alike "typeset by", curated dates, the engraver) come from the catalogue; the
build time stays on one line.

The unit tests need nothing. test_the_maps_in_both_languages splices this tree's atlas.js and atlas.css into a copy of
both atlas pages of an i18n build (MT_I18N_BOTH, default out/.out-i18n-both; skipped when there is none) and measures
them in headless Chromium at 1440 x 900 (design's gate size) and 1920 x 1080, light and dark."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from studio import atlas as A
from studio import theme as TH
from studio import i18n

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "src/studio/web"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
BUILD = Path(os.environ.get("MT_I18N_BOTH", ROOT / "out/.out-i18n-both"))

# the English citations as the page showed them before they were keyed (atlas.cite.*): English must not change
CITES_EN = {
    "ccarh/essen-folksong-collection": "Essen Folksong Collection (CCARH, GitHub)",
    "pl-wnifc/humdrum-polish-scores": "Polish scores in Humdrum (pl-wnifc, GitHub)",
    "pl-wnifc/humdrum-chopin-first-editions": "Chopin first editions in Humdrum (pl-wnifc, GitHub)",
    "music21-corpus/oneills1850": "O’Neill’s 1850 melodies (music21 corpus)",
    "music21-corpus/airdsAirs": "Aird’s Airs (music21 corpus)",
    "music21-corpus/ryansMammoth": "Ryan’s Mammoth Collection (music21 corpus)",
    "benory/1520s-project-scores": "The 1520s Project scores (GitHub)",
    "OpenScore/Lieder": "OpenScore Lieder corpus (GitHub)",
    "OpenScore/StringQuartets": "OpenScore string quartets corpus (GitHub)",
    "TassoInMusicProject/tasso-scores": "Tasso in Music Project scores (GitHub)",
    "DDMAL/Flexible_harmonic_chorale_annotations": "Bach chorales, flexible harmonic annotations (DDMAL, GitHub)",
    "fosfrancesco/asap-dataset": "ASAP dataset (GitHub)",
    "brinkmann/slave-songs-1867": "Slave Songs of the United States, 1867, digital edition by Marcus Brinkmann, 2007",
    "SEILSdataset/SEILSdataset": "SEILS dataset (GitHub)",
    "pdmx-v9 (zenodo 15571083)": "PDMX, version 9 (Zenodo record 15571083)",
    "humdrum-tools/bach-wtc": "Bach wtc (humdrum-tools, GitHub)",
    "musedata/humdrum-haydn-quartets": "Haydn quartets (musedata, GitHub)",
    "music21-corpus/newOne": "NewOne (music21 corpus)",
    "local-only": "local-only",
}


def test_citations_read_as_before_in_english_and_come_from_the_catalogue():
    for src, text in CITES_EN.items():
        assert A.source_cite(src) == text, src
    assert set(A.SOURCE_CITE) <= set(CITES_EN)
    for src in A.SOURCE_CITE:  # each keyed citation is the catalogue's, in both languages
        assert A.cite_key(src) in i18n.catalog("en") and A.cite_key(src) in i18n.catalog("es"), src
        assert A.source_cite(src, "xx").startswith("⟦"), src  # the pseudo-language marks it: it is translated


def test_the_studio_words_in_a_credit_are_translated_and_the_names_are_not():
    lic = ("Creative Commons Attribution-ShareAlike 3.0 (Unported), CC BY-SA 3.0, https://creativecommons.org/licenses/by-sa/3.0/ : "
           "typeset by Björn Sothmann for the Mutopia Project (Mutopia-2010/05/17-1772).")
    assert A.share_alike(lic)["credit"] == "typeset by Björn Sothmann for the Mutopia Project"
    xx = A.share_alike(lic, "xx")["credit"]
    assert xx.startswith("⟦") and "Björn Sothmann" in xx and "Mutopia Project" in xx
    # the page's data, built in English, written again in the page's language
    pts = {"sources": ["OpenScore/Lieder", "craigsapp/joplin", "elsewhere"],
           "source_cites": [A.source_cite("OpenScore/Lieder"), A.source_cite("craigsapp/joplin"), "a citation the data carries"],
           "sa_labels": [A.share_alike(lic), A.share_alike("CC BY-SA 2.0+ (Marcus Brinkmann 2007 digital edition)")],
           "tag_names": [], "regions": [], "composers": [], "licenses": []}
    en, _ = A.page_words(pts, {}, "en")
    assert en["source_cites"] == pts["source_cites"] and en["sa_labels"] == pts["sa_labels"]
    xx, _ = A.page_words(pts, {}, "xx")
    assert xx["source_cites"][0].startswith("⟦") and xx["source_cites"][1].startswith("⟦") and "joplin" in xx["source_cites"][1].lower()
    assert xx["source_cites"][2] == "a citation the data carries"
    assert xx["sa_labels"][0]["credit"].startswith("⟦") and "Björn Sothmann" in xx["sa_labels"][0]["credit"]
    assert xx["sa_labels"][1]["credit"] == "Marcus Brinkmann 2007 digital edition"  # the licence text's own words


def test_the_engraver_line_and_the_curated_dates_are_keyed():
    assert i18n.t("atlas.meta.verovio", "en", version="6.4.1") == "verovio 6.4.1 (JS toolkit, LGPL-3.0)"
    for lang in i18n.LANGS:  # the drawer shows the part before " (": the name and version
        assert i18n.t("atlas.meta.verovio", lang, version="6.4.1").startswith("verovio 6.4.1 ("), lang
    js = (WEB / "atlas.js").read_text(encoding="utf-8")
    for k in ("atlas.dated.first_edition", "atlas.dated.first_edition_note", "atlas.dated.fact_checked"):
        assert f"'{k}'" in js and k in i18n.catalog("es"), k
    assert i18n.t("atlas.dated.first_edition_note", "en", note=i18n.t("atlas.dated.fact_checked", "en", date="2026-11-21")) \
        == "publication year of the first edition (fact-checked 2026-11-21)"  # the data's English, as the page showed it


def test_new_keys_wait_for_spanish_in_the_context_file():
    ctx = json.loads((i18n.DIR / "context" / "atlas.json").read_text(encoding="utf-8"))
    en, es = i18n.catalog("en"), i18n.catalog("es")
    keys = [A.cite_key(s) for s in A.SOURCE_CITE] + ["atlas.cite.github", "atlas.cite.music21", "atlas.cite.typeset_by",
                                                       "atlas.meta.verovio", "atlas.dated.first_edition",
                                                       "atlas.dated.first_edition_note", "atlas.dated.fact_checked"]
    for k in keys:
        assert k in ctx, k
        if es[k] == en[k]:  # a placeholder is marked until i18n-es writes the Spanish
            assert "NEEDS SPANISH" in ctx[k], k


# ---------- the maps, measured
MEASURE = r"""
import { chromium } from '__PW__';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [root, exe] = process.argv.slice(2);
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  fs.readFile(p, (e, b) => { if (e) { r.writeHead(404); r.end(); return; }
    r.writeHead(200, { 'content-type': p.endsWith('.html') ? 'text/html' : p.endsWith('.js') ? 'text/javascript' : p.endsWith('.css') ? 'text/css' : 'application/octet-stream' }); r.end(b); }); });
await new Promise(res => srv.listen(0, '127.0.0.1', res));
const base = `http://127.0.0.1:${srv.address().port}/`, out = {};
const browser = await chromium.launch({ executablePath: exe });
try {
  // design's gate sizes (1440 x 900, 1920 x 1080, both schemes) and the laptop sizes of its 6315f84 sweep, light only
  const sizes = [[1440, 900], [1920, 1080], [390, 844], [320, 700], [1024, 768], [1024, 900], [1280, 720], [1280, 900], [1536, 864], [1920, 900], [320, 640], [360, 640]];
  for (const [W, H] of sizes) for (const scheme of ['light', 'dark']) for (const [lang, rel] of [['en', 'atlas/'], ['es', 'es/atlas/']]) {
    if ((W < 760 || ![1440, 1920].includes(W) || (W === 1920 && H !== 1080)) && scheme === 'dark') continue;
    const ctx = await browser.newContext({ viewport: { width: W, height: H }, colorScheme: scheme });
    const page = await ctx.newPage(), errs = []; page.on('pageerror', e => errs.push(String(e)));
    await page.goto(base + rel + 'index.html', { waitUntil: 'load' }); await page.waitForTimeout(2500);
    out[`${W}x${H}-${scheme}-${lang}`] = await page.evaluate(() => {
      const R = e => { const b = e.getBoundingClientRect(); return { l: b.left, t: b.top, r: b.right, b: b.bottom }; };
      const sv = document.querySelector('.overlay').getBoundingClientRect();
      const lines = e => { const b = e.getBoundingClientRect(), lh = parseFloat(getComputedStyle(e).lineHeight) || 20; return Math.round(b.height / lh); };
      const dl = document.querySelector('#about dl');
      return {
        cent: [...document.querySelectorAll('.overlay .cent-lab')].map(e => ({ text: e.textContent, ...R(e) })),
        notes: [...document.querySelectorAll('.leans .lean')].map(e => ({ text: e.textContent, ...R(e) })),
        leaders: [...document.querySelectorAll('.overlay .lean-leader')].map(e => { const n = e.getAttribute('d').match(/-?[\d.]+/g).map(Number); return [n[0] + sv.left, n[1] + sv.top, n[2] + sv.left, n[3] + sv.top]; }),
        zones: [...document.querySelectorAll('.atlas-head, .survey, .bar')].map(e => ({ text: e.className, ...R(e) })),
        // the bar's centred line and what sits beside it (shown only: hidden it has no box)
        bar: [...document.querySelectorAll('.bar .question, .bar .brand, .bar .bar-r')].filter(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden').map(e => ({ text: e.className, ...R(e) })),
        pad: parseFloat(getComputedStyle(document.querySelector('.atlas-head')).left),
        // the map's own ink (stars, outlines: the canvas) under the header's text: bright canvas pixels inside the line
        // boxes of its words (not the paragraphs' wider boxes; design's gate on 955eff3: at 320 x 640 the map was drawn
        // over the intro)
        inkOverHead: (() => { const cv = document.querySelector('canvas.stars'), g = cv.getContext('2d'), cr = cv.getBoundingClientRect(), k = cv.width / cr.width; let n = 0;
          const tw = document.createTreeWalker(document.querySelector('.atlas-head'), NodeFilter.SHOW_TEXT);
          for (let t; (t = tw.nextNode());) { if (!t.data.trim() || !t.parentElement.getClientRects().length || t.parentElement.closest('.subnav')) continue;
            const rg = document.createRange(); rg.selectNodeContents(t);
            for (const r of rg.getClientRects()) {
              const x = Math.max(0, Math.round((r.left - cr.left) * k)), y = Math.max(0, Math.round((r.top - cr.top) * k)), w = Math.round(r.width * k), hh = Math.round(r.height * k);
              if (w < 1 || hh < 1) continue; const d = g.getImageData(x, y, w, hh).data;
              for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 40 && d[i] + d[i + 1] + d[i + 2] > 380) n++; } }
          return n; })(),
        // each "->", "CC BY-SA n.n" and formula ("iv25 | on16", "|z(dens) difference|") on the page, by the lines its
        // characters sit on
        joins: (() => { const out = [], tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
          for (let n; (n = tw.nextNode());) {
            if (!n.parentElement || !n.parentElement.getClientRects().length) continue;
            const raw = n.data, re2 = /-\u2060?>|CC[ \u00a0]BY-\u2060?SA[ \u00a0]\d\.\d|iv25[ \u00a0\u2060]+\|[ \u00a0\u2060]+on16|\|\u2060?[^|\s\u2060][^|]{1,38}\|/g;
            for (let mm; (mm = re2.exec(raw));) { const r = document.createRange(); r.setStart(n, mm.index); r.setEnd(n, mm.index + mm[0].length);
              const tops = new Set([...r.getClientRects()].filter(x => x.width > 0).map(x => Math.round(x.top))); out.push({ text: mm[0], lines: tops.size }); } }
          return out; })(),
        tabs: [...document.querySelectorAll('.subnav a')].filter(e => e.offsetParent).map(e => ({ text: e.textContent, rects: e.getClientRects().length })),
        built: [...document.querySelectorAll('.nw')].map(e => ({ text: e.textContent, rects: e.getClientRects().length })),
        dlOver: dl ? dl.scrollWidth - dl.clientWidth : 0,
        pageOver: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      };
    });
    out[`${W}x${H}-${scheme}-${lang}`].errs = errs;
    await ctx.close();
  }
} finally { await browser.close(); srv.close(); }
console.log(JSON.stringify(out));
"""


def _splice(build: Path, out: Path) -> None:
    """Both atlas pages as write_page writes them, with this tree's atlas.js, atlas.css and catalogue; the data files
    linked from the build."""
    from studio.page import WEB as W  # noqa: PLC0415
    for lang, rel in (("en", "atlas"), ("es", "es/atlas")):
        src, dst = build / rel, out / rel
        dst.mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            if f.name != "index.html":
                (dst / f.name).symlink_to(f.resolve())
        html = (W / "atlas.html").read_text(encoding="utf-8")
        html = (html.replace("{{lang}}", i18n.html_lang(lang)).replace("{{title}}", i18n.t("atlas.page.title", lang))
                .replace("{{noscript}}", i18n.t("atlas.page.noscript", lang)))
        html = html.replace("/*FONTS*/", A.ATLAS_FONT_CSS).replace("/*CSS*/", (W / "atlas.css").read_text(encoding="utf-8") + "\n" + TH.css())
        # the theme switch and favicon as atlas.write_page puts them (design's kits; the theme spec 2026-11-30)
        fav = TH.favicon_links("assets/") if hasattr(TH, "favicon_links") else ""  # each commit group stands alone
        html = html.replace("/*THEME_HEAD*/", TH.head() + "\n" + fav).replace("/*THEME_BTN*/", TH.template(lang))
        js = (("window.__ATLAS_SHARED=\"../../atlas/\";\n" if lang != "en" else "")
              + i18n.js_prelude(lang, ("atlas", "sound", "lang")) + "\n" + (W / "sound.js").read_text(encoding="utf-8") + "\n"
              + (W / "langbar.js").read_text(encoding="utf-8") + "\n" + TH.js() + "\n" + (W / "atlas.js").read_text(encoding="utf-8"))
        # the site build's hreflang links, which the bar's EN · ES picker reads (without them the bar has no picker and
        # is narrower than the published one)
        alts = re.findall(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', (src / "index.html").read_text(encoding="utf-8"))
        html = html.replace("</title>", "</title>\n" + "\n".join(alts), 1)
        (dst / "index.html").write_text(html.replace("/*JS*/", js.replace("</script", "<\\/script")), encoding="utf-8")


def _overlap(a, b, pad=0.0):
    return not (a["r"] <= b["l"] - pad or a["l"] >= b["r"] + pad or a["b"] <= b["t"] - pad or a["t"] >= b["b"] + pad)


@pytest.mark.skipif(not ((BUILD / "atlas/index.html").exists() and (BUILD / "es/atlas/index.html").exists()),
                    reason="needs an i18n build with both atlas pages (MT_I18N_BOTH)")
@pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")),
                    reason="needs node, playwright-core and the headless shell (studio/tools)")
def test_the_maps_in_both_languages(tmp_path):
    _splice(BUILD, tmp_path / "site")
    script = tmp_path / "measure.mjs"
    script.write_text(MEASURE.replace("__PW__", PLAYWRIGHT.as_posix()), encoding="utf-8")
    res = subprocess.run(["node", str(script), str(tmp_path / "site"), str(CHROME)], capture_output=True, text=True, timeout=600)
    assert res.returncode == 0, res.stderr[-2000:]
    m = json.loads(res.stdout.strip().splitlines()[-1])
    lead = lambda n: n["text"].split()[0]  # noqa: E731  (a note's first count is the same in both languages)
    cent = lambda c: c["text"].rstrip("s")  # noqa: E731  ("1900s" / "1900")
    bad = []  # every failure, not the first only

    def check(ok, *why):
        if not ok:
            bad.append(why)
    for key, v in m.items():
        check(not v["errs"], key, "page errors", v["errs"])
        check(v["pageOver"] <= 0 and v["dlOver"] <= 0, key, "page or provenance list overflows", v["pageOver"], v["dlOver"])
        check(v["built"] and all(b["rects"] == 1 and "T" in b["text"] for b in v["built"]), key, "build time not one line", v["built"])  # one line
        # a joined token stays on one line ("nc -> restringido", "CC BY-SA 2.0"; design's hunt on 6315f84)
        check(not [j for j in v["joins"] if j["lines"] > 1], key, "a joined token split", [j for j in v["joins"] if j["lines"] > 1][:3])
        check(v["inkOverHead"] <= 30, key, "the map drawn under the header's text", v["inkOverHead"], "bright canvas pixels")
        if key.startswith(("390", "320", "360")):
            continue
        # the bar's line never runs under the brand or the doors (design's gate on 6315f84: at 1024 and 1280
        # "31 DeceListen 1909Explore"): 24 px clear of both, or not shown
        q = [b for b in v["bar"] if "question" in b["text"]]
        for b in v["bar"]:
            if q and b is not q[0]:
                check(not _overlap(q[0], b, 24), key, "the bar's line runs into", b["text"], q[0], b)
        check(all(t["rects"] == 1 for t in v["tabs"]), key, "a tab split over two lines", v["tabs"])
        # each leader ends on its note's box (its near edge), within a pixel; a note inside the page's margin
        check(len(v["leaders"]) == len(v["notes"]), key, "leaders", len(v["leaders"]), len(v["notes"]))
        for (x0, y0, x1, y1), n in zip(v["leaders"], v["notes"]):
            dx = n["l"] - x1 if x1 < n["l"] else x1 - n["r"] if x1 > n["r"] else 0
            dy = n["t"] - y1 if y1 < n["t"] else y1 - n["b"] if y1 > n["b"] else 0
            check(max(dx, dy) <= 1, key, "a leader off its note", n["text"], (x1, y1), n)
            check(n["l"] + 7 >= v["pad"] - 1, key, "a note's text in the page's margin", n["text"][:40], n["l"], v["pad"])  # .lean pads 7 px
        boxes = v["cent"] + v["notes"]
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                check(not _overlap(a, b), key, "labels or notes overlap", a["text"], b["text"])
            for z in v["zones"]:
                check(not _overlap(a, z), key, "a label or note on a panel", a["text"], z["text"])
    # every century label English shows, Spanish shows (the labels are the map's key; design's gate on 6315f84: at 1024
    # and 1920 x 900 the Spanish top-right cluster had no "1800"/"1900"); every note too at design's gate sizes (notes
    # may differ by fit at the laptop sizes)
    for key in m:
        if key.endswith("-en") and not key.startswith(("390", "320", "360")):
            en, es = m[key], m[key[:-3] + "-es"]
            check({cent(c) for c in en["cent"]} <= {cent(c) for c in es["cent"]}, key, "century labels", [c["text"] for c in en["cent"]], [c["text"] for c in es["cent"]])
            if key.startswith(("1440x900", "1920x1080")):
                check({lead(n) for n in en["notes"]} <= {lead(n) for n in es["notes"]}, key, "notes", [n["text"][:30] for n in en["notes"]], [n["text"][:30] for n in es["notes"]])
    assert not bad, f"{len(bad)} failures:\n" + "\n".join(f"{b[0]}: {b[1]}: {str(b[2:])[:220]}" for b in bad)

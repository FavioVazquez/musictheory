"""The v2 result banner (studio/result_banner.py; director 2026-12-01): off by default, so a build without the flag
writes the Experiment page and the studio index exactly as before; with MT_RESULT_BANNER=placeholder both pages carry
the banner, EN and ES, marked PLACEHOLDER; a real fields file shows it only for the strongest verdict and is refused when
it is the placeholder or malformed. The file's shape is the writeup lane's emitter's (writeup/tools/emit_banner.py on
claude/writeup-results-v2-draft 6aacbd7: verdict, line_en, line_es, results_href, results_href_es, PLACEHOLDER). Fail-first: main e9bfb29 has no result_banner module and no banner on either page.

The page tests write the two pages from a built public site ($MT_RB_SITE, default out-public: its atlas and showcase,
linked, never copied or changed) into a temporary tree."""
import json
import os
from html import escape
from pathlib import Path

import pytest

from studio import experiment as X
from studio import home as H
from studio import result_banner as RB

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("MT_RB_SITE", str(ROOT / "out-public")))
NEEDS = pytest.mark.skipif(not (SITE / "showcase" / "index.html").exists() or not (SITE / "atlas" / "atlas-data.js").exists(),
                           reason="needs a built public site ($MT_RB_SITE)")
MARKS = ('class="rb"', "rb-line", "result-banner", ".rb-in", "MT_RESULT_BANNER")


def _fields(tmp_path, **kw):
    d = json.loads(RB.PLACEHOLDER.read_text(encoding="utf-8"))
    d["PLACEHOLDER"] = False
    d["results_href"] = RB.REPO + "blob/main/writeup/public/STATUS.md"  # a page that is on main today
    d["results_href_es"] = RB.REPO + "blob/main/writeup/public/STATUS.es.md"
    d.update(kw)
    f = tmp_path / "fields.json"
    f.write_text(json.dumps(d), encoding="utf-8")
    return f


def _pages(tmp_path, monkeypatch, flag):
    if flag is None:
        monkeypatch.delenv(RB.ENV, raising=False)
    else:
        monkeypatch.setenv(RB.ENV, str(flag))
    out = tmp_path / "site"
    out.mkdir()
    for d in ("showcase", "atlas", "story"):
        if (SITE / d).exists():
            (out / d).symlink_to(SITE / d)
    pages = {}
    for lang in ("en", "es"):
        o = out if lang == "en" else out / "es"
        if lang == "es":
            o.mkdir()
            for d in ("showcase", "atlas"):
                (o / d).symlink_to(SITE / "es" / d)
        X.write(o, log=lambda *a: None, lang=lang)
        pages[f"experiment-{lang}"] = (o / "experiment" / "index.html").read_text(encoding="utf-8")
        site = H.public_site(json.loads(H.SITE.read_text(encoding="utf-8")), True, lang)
        pages[f"index-{lang}"] = H.render(site, [SITE], SITE / "home" / "thumbs", o / "index.html", lang)
    return pages


def test_the_flag_is_off_by_default(monkeypatch):
    monkeypatch.delenv(RB.ENV, raising=False)
    assert RB.load() is None
    for v in ("", "0", "off"):
        assert RB.load(v) is None


def test_the_placeholder_is_the_strongest_verdict_and_says_it_is_a_placeholder():
    d = RB.load("placeholder", log=lambda *a: None)
    assert d and d["PLACEHOLDER"] is True and d["verdict"] == RB.STRONGEST
    assert d["line_en"].startswith("[Placeholder") and d["line_es"].startswith("[Marcador")
    for lang in ("en", "es"):
        h = RB.html(d, lang, RB.href(d, lang))
        assert RB.TAG in h and "data-placeholder" in h
    assert RB.href(d, "es").endswith(".es.md") and not RB.href(d, "en").endswith(".es.md")


def test_on_reads_the_default_path_and_stops_when_it_is_missing(tmp_path, monkeypatch):
    assert RB.FIELDS.name == "result-banner.json" and RB.FIELDS.parent == RB.PLACEHOLDER.parent
    monkeypatch.setattr(RB, "FIELDS", _fields(tmp_path))
    assert RB.load("1", log=lambda *a: None)["verdict"] == RB.STRONGEST
    monkeypatch.setattr(RB, "FIELDS", tmp_path / "not-yet.json")  # before writeup's emitter has written it
    with pytest.raises(SystemExit):
        RB.load("1", log=lambda *a: None)


def test_only_the_strongest_verdict_shows_a_banner(tmp_path):
    assert RB.load(str(_fields(tmp_path)), log=lambda *a: None)["verdict"] == RB.STRONGEST
    for v in ("proto-features", "no-elevation", "pending"):  # the emitter leaves the lines empty then
        assert RB.load(str(_fields(tmp_path, verdict=v, line_en="", line_es="")), log=lambda *a: None) is None


@pytest.mark.parametrize("bad", [{"verdict": "jazz"}, {"results_href": "../x.html"}, {"results_href_es": "https://x.org/a.html"},
                                 {"results_href": "/story/index.html"}, {"line_en": "<b>x</b>"}, {"line_es": "x" * 600},
                                 {"line_en": ""}, {"PLACEHOLDER": True}, {"PLACEHOLDER": None}])
def test_a_malformed_or_placeholder_fields_file_is_refused(tmp_path, bad):
    with pytest.raises(SystemExit):
        RB.load(str(_fields(tmp_path, **bad)), log=lambda *a: None)


def test_a_results_page_not_yet_in_the_checkout_stops_a_real_build(tmp_path):
    missing = RB.REPO + "blob/main/writeup/public/NO-SUCH-PAGE.md"
    with pytest.raises(SystemExit):
        RB.load(str(_fields(tmp_path, results_href=missing)), log=lambda *a: None)
    assert RB.load("placeholder", log=lambda *a: None)  # the placeholder build only warns


def test_a_page_under_the_site_root_is_a_results_href_too(tmp_path):
    d = RB.load(str(_fields(tmp_path, results_href="story/index.html#verdict", results_href_es="story/index.html#verdict")),
                log=lambda *a: None)
    assert RB.href(d, "es") == "story/index.html#verdict"


@NEEDS
def test_without_the_flag_neither_page_has_a_banner(tmp_path, monkeypatch):
    for name, p in _pages(tmp_path, monkeypatch, None).items():
        assert not [m for m in MARKS if m in p], name


@NEEDS
def test_with_the_placeholder_both_pages_carry_it_in_their_language(tmp_path, monkeypatch):
    d = json.loads(RB.PLACEHOLDER.read_text(encoding="utf-8"))
    pages = _pages(tmp_path, monkeypatch, "placeholder")
    for lang in ("en", "es"):
        idx, ex = pages[f"index-{lang}"], pages[f"experiment-{lang}"]
        # the index: the band first in <main>, before the hero, its link to the results page from this page
        main = idx[idx.index("<main>"):]
        assert main.index('<aside class="rb"') < main.index('<section class="hero">'), lang
        assert f'href="{escape(RB.href(d, lang))}"' in main and escape(d[f"line_{lang}"]) in main and RB.TAG in main
        assert ".rb-in" in idx[:idx.index("</head>")]
        # the Experiment page: its CSS, and the script that puts the band under the bar, after the page's own script
        assert ".rb-in" in ex[:ex.index("</head>")]
        js = ex[ex.index("<script>"):]
        assert js.index("const B = ") > js.index("app.replaceChildren("), lang
        assert escape(d[f"line_{lang}"]) in js and "#app > header.bar" in js and json.dumps(RB.href(d, lang)) in js

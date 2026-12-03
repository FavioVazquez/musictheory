"""One favicon on every studio page (design's spec design/critique/2026-11-30-spec-favicon.md; the files in web/favicon/
copied byte for byte from design). On a built public site ($MT_THEME_SITE, default out-public), every page, EN and ES:
exactly the spec's three links, right after the theme's head script, each resolving to a file in the page's own assets/
whose sha256 is the spec's; no other icon link. Fail-first: the launch build (c7a157a7) links no favicon at all."""
import hashlib
import os
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("MT_THEME_SITE", str(ROOT / "out-public")))
SHA = {"favicon.svg": "6226002b6f1d7f1ff57ef12d162e65a249f90856286f06ce24467d189567da75",
       "favicon-32.png": "ca9782267fb2179472567904a9c832f1571485a89a5a0d826cc09bb43c9911f1",
       "apple-touch-icon.png": "30be38e8d77ea00c02fb0a62d6b283eb7942340190dd5392cf6b6f2cde69f000"}
PAGES = ["index.html", "experiment/index.html", "atlas/index.html", "showcase/index.html", "story/index.html",
         "model-samples/phase-one/index.html"]
ALL = PAGES + ["es/" + p for p in PAGES]
LINK = re.compile(r'<link rel="(icon|apple-touch-icon)"[^>]*>')

NEEDS = pytest.mark.skipif(not all((SITE / p).exists() for p in ALL), reason="needs a built public site ($MT_THEME_SITE)")


def test_the_kit_files_are_designs():
    for f, sha in SHA.items():
        assert hashlib.sha256((ROOT / "src/studio/web/favicon" / f).read_bytes()).hexdigest() == sha, f


@NEEDS
@pytest.mark.parametrize("page", ALL)
def test_every_page_links_the_favicon(page):
    html = (SITE / page).read_text(encoding="utf-8")
    head = html[:html.find("</head>")]
    links = LINK.findall(head)
    assert len(links) == 3, (page, links)
    hrefs = re.findall(r'<link rel="(?:icon|apple-touch-icon)" href="([^"]+)"', head)
    assert [Path(h).name for h in hrefs] == ["favicon.svg", "favicon-32.png", "apple-touch-icon.png"], (page, hrefs)
    assert head.find("mt-theme") < head.find('rel="icon"'), page  # right after the theme's head script
    for h in hrefs:
        f = (SITE / page).parent / h
        assert f.is_file(), (page, h)
        assert hashlib.sha256(f.read_bytes()).hexdigest() == SHA[f.name], (page, h)

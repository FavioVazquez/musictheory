"""The musictheory home page: three doors (Listen, Explore, Experiment), every page with a line and a thumbnail.

Content comes from studio/site/home.json. A page is "ready" when its file exists under one of the roots given (the
site root, studio/out/, or a checkout of it), "pending" otherwise, or what its entry says ("preview" for pages
filled with fixture data). Every link is relative to the page itself, and the page names no host, port, absolute
path or infrastructure, so the same tree can be published as it is (e.g. GitHub Pages).
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
from pathlib import Path

from . import i18n
from . import result_banner as RB
from . import theme as TH
from .i18n import t, tn

SITE = Path(__file__).resolve().parents[2] / "site" / "home.json"


def status_labels(lang: str = "en") -> dict[str, str]:
    """A card's status pill, by status code (the codes, not the words, drive the page)."""
    return {"ready": t("home.status.ready", lang), "preview": t("home.status.preview", lang),
            "pending": t("home.status.pending", lang), "withheld": t("home.status.withheld", lang)}


STATUS = status_labels("en")
FORBIDDEN = re.compile(r"(https?://(127\.|localhost|0\.0\.0\.0|[^\"' ]*:\d{2,5}/)|file://|/home/|/tmp/|\bec2\b|:8917\b)", re.I)


def href_file(href: str) -> str:
    """A card's page file: its href without the #anchor or ?query (a card may open a section of a page)."""
    return re.split(r"[#?]", href, maxsplit=1)[0]


def anchor_in(text: str, anchor: str) -> bool:
    """Whether a built page holds an element with this id: in its HTML, or in the markup or element calls its data and
    script build at load (id="x", id=\\"x\\" inside JSON, id: 'x' in an element call)."""
    a = re.escape(anchor)
    return bool(re.search(rf"""\bid=(?:\\?["']){a}(?:\\?["'])|\bid['"]?\s*:\s*['"]{a}['"]""", text))


def card_links(out: Path) -> list[str]:
    """Every card link of a built home page (out/index.html) that does not resolve: its page is missing from the tree,
    or the page holds no element with its #anchor. Pending and withheld cards are not links."""
    bad = []
    t = (out / "index.html").read_text(encoding="utf-8")
    for href in re.findall(r'<a class="card" href="([^"]+)"', t):
        href = html.unescape(href)
        f = out / href_file(href)
        if not f.is_file():
            bad.append(f"home card {href}: no such page in the tree")
        elif "#" in href and not anchor_in(f.read_text(encoding="utf-8"), href.split("#", 1)[1]):
            bad.append(f"home card {href}: the page has no element #{href.split('#', 1)[1]}")
    return bad


def status_of(page: dict, roots: list[Path]) -> str:
    if page.get("withheld"):
        return "withheld"
    if page.get("status") in STATUS and page["status"] != "ready":
        return page["status"]
    return "ready" if any((r / href_file(page["href"])).is_file() for r in roots) else "pending"


def _e(s: str) -> str:
    return html.escape(str(s), quote=True)


def _lang_bar(lang: str) -> str:
    """The EN · ES picker and, under 520 px, the Menu (web/langbar.js, design's spec 53516e2) in the home bar: its doors are
    the nav's links, the picker goes before the theme switch (design's kit, web/theme/)."""
    from .page import WEB  # noqa: PLC0415

    js = (i18n.js_prelude(lang, ("lang",)) + "\n" + (WEB / "langbar.js").read_text(encoding="utf-8")
          + "\nMTLang.bar({brand: document.querySelector('header.top .brand'), doors: document.querySelector('header.top nav'),"
          " sound: document.querySelector('header.top .mt-theme')});\n")
    return js.replace("</script", "<\\/script")


def render(site: dict, roots: list[Path], thumbs: Path, out: Path, lang: str = "en") -> str:
    labels = status_labels(lang)
    rel_thumbs = thumbs.relative_to(out.parent) if thumbs.is_relative_to(out.parent) else None  # links stay relative
    doors_html, nav, cards_total = [], [], {k: 0 for k in STATUS}
    for n, door in enumerate(site["doors"], 1):
        cards = []
        for p in door["pages"]:
            st = status_of(p, roots)
            cards_total[st] += 1
            tf = thumbs / f"{p.get('thumb', '')}.jpg"
            img = (f'<img src="{_e((rel_thumbs / tf.name).as_posix())}" alt="" loading="lazy" width="640" height="400">'
                   if rel_thumbs is not None and tf.is_file() and st not in ("pending", "withheld")
                   else f'<div class="ph ph-{_e(door["key"])}" aria-hidden="true"><span>{_e(p["title"][:1])}</span></div>')
            # design (1badd15 item 30, again on 011cbe7): the status pill sat on the picture and covered its heading
            # ("Phase one") at 390 and 320; it now heads the card's text, off the picture
            inner = (f'<div class="thumb">{img}</div>'
                     f'<div class="body"><span class="pill {st}">{labels[st]}</span><h3>{_e(p["title"])}</h3><p>{_e(p["desc"])}</p></div>')
            if st in ("pending", "withheld"):
                cards.append(f'<div class="card pending" aria-disabled="true">{inner}</div>')
            else:
                cards.append(f'<a class="card" href="{_e(p["href"])}">{inner}</a>')
        ready = sum(1 for p in door["pages"] if status_of(p, roots) not in ("pending", "withheld"))
        total = len(door["pages"])
        count = (t("home.door.ready_count.other", lang, ready=ready, total=total) if total != 1
                 else t("home.door.ready_count.one", lang, ready=ready, total=total))
        nav.append(f'<a class="door door-{_e(door["key"])}" href="#{_e(door["key"])}"><span class="dn">{n:02d}</span>'
                   f'<b>{_e(door["title"])}</b><span class="dk">{_e(door["kicker"])}</span>'
                   f'<span class="db">{_e(door["blurb"])}</span>'
                   f'<span class="dc">{count}</span></a>')
        doors_html.append(
            f'<section class="sec" id="{_e(door["key"])}"><div class="wrap"><header class="sec-head">'
            f'<div class="num">{n:02d}</div><div><div class="kicker">{_e(door["kicker"])}</div>'
            f'<h2>{_e(door["title"])}</h2><p>{_e(door["blurb"])}</p></div></header>'
            f'<div class="grid">{"".join(cards)}</div></div></section>')
    built = dt.date.today().isoformat()
    web = Path(__file__).parent / "web"
    css = (web / "tokens.css").read_text(encoding="utf-8") + "\n" + (web / "home.css").read_text(encoding="utf-8")
    from .page import FONTS  # noqa: PLC0415
    withheld = t("home.footer.withheld", lang, n=cards_total["withheld"]) if cards_total["withheld"] else ""
    footer = t("home.footer.text", lang, site=_e(site["title"]), ready=tn("home.footer.ready", cards_total["ready"], lang),
               preview=cards_total["preview"], pending=tn("home.footer.pending", cards_total["pending"], lang),
               withheld=withheld, built=built,
               extra=_e(site.get("footer_extra", "")))
    fonts = "\n".join(f'@font-face{{font-family:"{fam}";src:url(home/assets/{f}) format("woff2");font-weight:{w};'
                      f'font-display:swap}}' for fam, f, w in FONTS)
    rb = RB.load()  # the v2 result banner: off unless MT_RESULT_BANNER is set (then only for the strongest verdict)
    rb_css = "\n" + RB.css() if rb else ""
    rb_html = RB.html(rb, lang, RB.href(rb, lang)) + "\n" if rb else ""
    doc = f"""<!doctype html>
<html lang="{i18n.html_lang(lang)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{TH.head()}
{TH.favicon_links("home/assets/")}
<title>{t("home.title", lang, site=_e(site["title"]), heading=_e(site["heading"]))}</title>
<meta name="description" content="{_e(site["lede"][:180])}">
<style>{fonts}
{css}
{TH.css()}{rb_css}</style>
</head>
<body>
<header class="top"><div class="wrap"><a class="brand" href="index.html">{_e(site["title"])}</a>
<nav aria-label="{_e(t("home.nav.aria", lang))}">{"".join(f'<a href="#{_e(d["key"])}">{_e(d["title"])}</a>' for d in site["doors"])}</nav>
{TH.button(lang)}
</div></header>
<script>{_lang_bar(lang)}</script>
<main>
{rb_html}<section class="hero"><div class="wrap">
<div class="kicker">{_e(site["title"])}</div>
<h1>{_e(site["heading"])}</h1>
<p class="lede">{_e(site["lede"])}</p>
<div class="doors">{"".join(nav)}</div>
</div></section>
{"".join(doors_html)}
</main>
<footer><div class="wrap">{footer}</div></footer>
<script>{TH.js()}</script>
</body>
</html>
"""
    bad = FORBIDDEN.findall(doc)
    if bad:
        raise SystemExit(f"home: the page names infrastructure or an absolute path: {bad[:3]}")
    return doc


def public_site(site: dict, with_model_samples: bool, lang: str = "en") -> dict:
    """The home page of a --public build: model-output pages are withheld, or (opted in) linked under
    model-samples/; pages with a public description use it."""
    site = json.loads(json.dumps(site))
    for door in site["doors"]:
        for p in door["pages"]:
            if p.get("public_desc"):
                p["desc"] = p["public_desc"]
            if p.get("model_output"):
                if with_model_samples:
                    p["href"] = "model-samples/" + p["href"]
                    p["desc"] = t("home.public.desc_model_samples", lang, desc=p["desc"])
                else:
                    p["withheld"] = True
                    p["desc"] = t("home.public.desc_withheld", lang, desc=p["desc"])
    site["footer_extra"] = " · " + t("home.footer.public_build", lang)
    return site


def write(out: Path, roots: list[Path], thumbs: Path | None = None, site_path: Path = SITE,
          public: bool = False, with_model_samples: bool = False, lang: str = "en") -> Path:
    from .page import FONTS, WEB  # noqa: PLC0415

    site = i18n.localize("c_home", json.loads(site_path.read_text(encoding="utf-8")), lang)
    if public:
        site = public_site(site, with_model_samples, lang)
    out.parent.mkdir(parents=True, exist_ok=True)
    a = out.parent / "home" / "assets"
    a.mkdir(parents=True, exist_ok=True)
    for _, f, _w in FONTS:
        (a / f).write_bytes((WEB / "fonts" / f).read_bytes())
    for lic in (WEB / "fonts").glob("OFL-*.txt"):  # each font ships with its licence beside it
        (a / lic.name).write_bytes(lic.read_bytes())
    TH.favicon(a)  # design's favicon, the index's own copy
    thumbs = thumbs or out.parent / "home" / "thumbs"
    out.write_text(render(site, roots, thumbs, out, lang), encoding="utf-8")
    return out


def thumb_jobs(site_path: Path = SITE) -> list[dict]:
    """[{key, href}] for every page that has a thumbnail key (the screenshot tool's input)."""
    site = json.loads(site_path.read_text(encoding="utf-8"))
    return [{"key": p["thumb"], "href": p["href"]} for d in site["doors"] for p in d["pages"] if p.get("thumb")]

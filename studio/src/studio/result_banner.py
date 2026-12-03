"""The v2 result banner on the Experiment door and the studio index (director 2026-12-01, for the owner: "if the
model 'invents' jazz... we need to be sure that it's being highlighted").

Behind a build flag, off by default: with MT_RESULT_BANNER unset (or "", "0", "off") nothing here runs, and the pages are
byte for byte what they were before this module existed. With it on, the banner shows the writeup lane's locked verdict
line and links to the results page, in the page's language and in both themes. The home hero reads the same flag and
the same file (one source for both banners):

- MT_RESULT_BANNER=1 (or "on"): studio/site/result-banner.json, the file the writeup lane's emitter writes
  (writeup/tools/emit_banner.py --out studio/site/result-banner.json, on Thursday 3 December).
- MT_RESULT_BANNER=<path>: a file of that shape somewhere else.
- MT_RESULT_BANNER=placeholder: studio/site/result-banner.placeholder.json, for layout and screenshots until then. Its
  lines say they are placeholders and the banner carries a visible PLACEHOLDER tag. Never shipped: a file with
  "PLACEHOLDER": true is refused unless the flag says placeholder.

The banner appears only for the strongest v2 verdict, the P1 section 10.1 wording kept by v2 (docs/v2/PREREGISTRATION.md
section 10.1): "post-1909-like music in the sense pre-registered here", given only when all six success criteria S1-S6
hold. For "proto-features", "no-elevation" or "pending" the build writes no banner. Display only: the lines are the
writeup lane's locked wording, shown as they are; this module computes no statistic and decides no verdict.

The file (the writeup lane's emitter, director 2026-12-01):
  verdict          "post-1909-like" | "proto-features" | "no-elevation" | "pending"
  line_en, line_es the banner's line per language, plain text (empty unless the verdict is the strongest)
  results_href     the results page for English pages, results_href_es for Spanish ones: the project's repository on
                   GitHub, or a page relative to the site root
  PLACEHOLDER      true only in the placeholder file
The eyebrow and the link's text are the studio's (i18n result_banner.*).
"""

from __future__ import annotations

import json
import os
import re
from html import escape
from pathlib import Path

from .i18n import t

ENV = "MT_RESULT_BANNER"
SITE = Path(__file__).resolve().parents[2] / "site"
REPO_ROOT = Path(__file__).resolve().parents[3]  # the checkout the build runs from
FIELDS = SITE / "result-banner.json"
PLACEHOLDER = SITE / "result-banner.placeholder.json"
WEB = Path(__file__).parent / "web"
STRONGEST = "post-1909-like"
TIERS = ("post-1909-like", "proto-features", "no-elevation", "pending")
REPO = "https://github.com/FavioVazquez/musictheory/"
# a page under the site root: no scheme, host, "..", leading slash or query; an optional #anchor
PAGE = re.compile(r"[a-z0-9][a-z0-9_\-]*(?:/[a-z0-9][a-z0-9_.\-]*)*\.html(?:#[A-Za-z0-9_\-]+)?")
URL = re.compile(re.escape(REPO) + r"(?:blob|tree)/main/[A-Za-z0-9_./\-]+(?:#[A-Za-z0-9_\-]+)?")
MAX_LINE = 560  # the locked line: the verdict quoted word for word (in Spanish with its gloss), the second attempt,
# the calibration caveat and the limiter; writeup's worst case is about 377 characters in English, 520 in Spanish
TAG = "PLACEHOLDER"  # the placeholder build's mark (never shipped, so not translated)


def _off(v: str | None) -> bool:
    return (v or "").strip().lower() in ("", "0", "off", "no", "false")


def load(flag: str | None = None, log=print) -> dict | None:
    """The banner's fields when the flag is on and the verdict is the strongest, else None. Exits on a malformed file,
    a placeholder given as the real fields (or the other way round), or an unknown verdict."""
    v = os.environ.get(ENV) if flag is None else flag
    if _off(v):
        return None
    v = v.strip()
    ph = v.lower() == "placeholder"
    path = PLACEHOLDER if ph else FIELDS if v.lower() in ("1", "on", "yes", "true") else Path(v)
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise SystemExit(f"result banner: cannot read {path}: {e}")
    if d.get("PLACEHOLDER") is not ph:
        raise SystemExit(f"result banner: {path} has PLACEHOLDER {d.get('PLACEHOLDER')!r}; "
                         f"{ENV}=placeholder takes the placeholder file only, any other value a file with PLACEHOLDER false")
    if d.get("verdict") not in TIERS:
        raise SystemExit(f"result banner: verdict {d.get('verdict')!r} is not one of {TIERS}")
    if d["verdict"] != STRONGEST:
        log(f"result banner: verdict {d['verdict']!r} is not the strongest; no banner")
        return None
    for lang in ("en", "es"):
        s = d.get(f"line_{lang}")
        if not isinstance(s, str) or not s.strip() or len(s) > MAX_LINE or re.search(r"[<>\n]|https?:", s):
            raise SystemExit(f"result banner: line_{lang} must be one line of plain text, at most {MAX_LINE} characters")
        k = "results_href" if lang == "en" else "results_href_es"
        h = d.get(k)
        if not isinstance(h, str) or not (PAGE.fullmatch(h) or URL.fullmatch(h)):
            raise SystemExit(f"result banner: {k} {h!r} is neither a page under the site root nor this repository on GitHub")
    # the results page must exist before the banner links to it (design 92b63b7: RESULTS-v2.md answered 404 in every
    # placeholder shot): a link into this repository on GitHub needs its file on main in this checkout
    for k in ("results_href", "results_href_es"):
        m = URL.fullmatch(d[k])
        if m and not (REPO_ROOT / d[k][len(REPO):].split("/", 2)[2].split("#")[0]).is_file():
            if not ph:
                raise SystemExit(f"result banner: {k} points at {d[k]}, which is not in this checkout: "
                                 "publish the results page first")
            log(f"result banner: {k} points at a page not in this checkout yet (placeholder build only)")
    if ph:
        log("result banner: PLACEHOLDER lines (not a result); never ship this build")
    return d


def css() -> str:
    return (WEB / "result-banner.css").read_text(encoding="utf-8").rstrip("\n")


def href(d: dict, lang: str) -> str:
    return d["results_href_es" if lang == "es" else "results_href"]


def html(d: dict, lang: str, link: str) -> str:
    """The banner as markup (the studio index writes it as is; the Experiment page's script puts it under its bar)."""
    lang = "es" if lang == "es" else "en"
    ph = d.get("PLACEHOLDER") is True
    k = t("result_banner.kicker", lang)
    return (f'<aside class="rb" aria-label="{escape(k)}"{" data-placeholder" if ph else ""}><div class="rb-in">'
            f'<p class="rb-k"><svg class="rb-db" viewBox="0 0 8 14" aria-hidden="true"><path d="M1.5 0v14"/>'
            f'<path class="w" d="M5.5 0v14"/></svg><span>{escape(k)}</span>'
            f'{f"""<span class="rb-ph">{TAG}</span>""" if ph else ""}</p>'
            f'<p class="rb-line">{escape(d[f"line_{lang}"])}</p>'
            f'<a class="rb-go" href="{escape(link)}">{escape(t("result_banner.go", lang))}'
            f'<span aria-hidden="true"> →</span></a></div></aside>')


def experiment_js(d: dict, lang: str) -> str:
    """The Experiment page's banner, a script put after the page's own: the same markup, right under the bar. A results
    page under the site root is reached from where the page's showcase folder is (D.showcase_base: ../showcase/ in the
    studio tree, showcase/ once the release places it under experiment/, with the story beside it), as the page's
    other links are; a GitHub address is used as it is."""
    data = json.dumps({"html": html(d, lang, "#"), "href": href(d, lang)}, ensure_ascii=False).replace("</", "<\\/")
    return ("(() => {\n'use strict';\n"
            f"const B = {data};\n"
            "const D = JSON.parse(document.getElementById('ex-data').textContent);\n"
            "const sb = D.showcase_base || '../showcase/', root = sb.endsWith('showcase/') ? sb.slice(0, -9) : '../';\n"
            "const tp = document.createElement('template'); tp.innerHTML = B.html;\n"
            "const el = tp.content.firstElementChild;\n"
            "el.querySelector('.rb-go').setAttribute('href', /^https:/.test(B.href) ? B.href : root + B.href);\n"
            "const bar = document.querySelector('#app > header.bar');\n"
            "if (bar) bar.after(el); else document.getElementById('app').prepend(el);\n"
            "})();")

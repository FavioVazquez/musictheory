"""The Experiment landing (design spec 3.1, section 6): experiment/index.html of the public site, in six screens:
the question over the corpus's stars and the vermilion double bar; the cutoff (the corpus by decade against the
empty night after 1909); the four rules as a punched roll; what the model wrote (the ten phase-one samples, one open
at a time, stepped with arrows, side by side with a real piece on one time axis); where the experiment stands (phase
one, v2, Experiment C: studio.stages, site/stages.json); three ways on.

Display only. Everything comes from the built public tree: the atlas's own data (years, note counts, licence
classes) and the showcase page's index (the samples and the open pieces with their scores, notes and audio, read at
run time from showcase/pieces and showcase/audio, never copied). The order of the samples is their sample_id order,
never a ranking.
"""

from __future__ import annotations

import base64
import gzip
import json
import math
import re
from html import escape
from pathlib import Path

from . import i18n, stages
from . import result_banner as RB
from . import theme as TH
from .i18n import t
from .page import WEB, _js_json, repo_paths

DEFAULT_PIECE = "joplin-solace"


def rules(lang: str = "en") -> list[tuple[str, str, str, str]]:
    """The four rules (the charter, docs/INTENT.md), worded by the design lane (INNER-SECTIONS.md section 6 mock):
    per rule its title, what it says, how it is checked, and where the charter says it."""
    return [
        (t("experiment.rule1.title", lang), t("experiment.rule1.body", lang), t("experiment.rule1.how", lang), t("experiment.rule1.source", lang)),
        (t("experiment.rule2.title", lang), t("experiment.rule2.body", lang), t("experiment.rule2.how", lang), t("experiment.rule2.source", lang)),
        (t("experiment.rule3.title", lang), t("experiment.rule3.body", lang), t("experiment.rule3.how", lang), t("experiment.rule3.source", lang)),
        (t("experiment.rule4.title", lang), t("experiment.rule4.body", lang), t("experiment.rule4.how", lang), t("experiment.rule4.source", lang)),
    ]


# the English texts, for the callers and checks that read them (the page itself takes them in its own language)
QUESTION = t("experiment.question")
SAMPLE_LABEL = t("experiment.sample.label")
PROVENANCE = t("experiment.sample.provenance")
RULES = rules()


def _read_js_object(path: Path, prefix: str) -> dict:
    s = path.read_text(encoding="utf-8")
    return json.loads(s[s.index(prefix) + len(prefix):].rstrip().rstrip(";"))


def _page_index(html: Path) -> dict:
    t = html.read_text(encoding="utf-8")
    return json.loads(t.split('id="studio-index">')[1].split("</script>")[0])


def corpus_data(atlas: Path) -> dict:
    """The corpus as screens 1 and 2 draw it: per piece its year and note count (stars), per decade a count, and the
    licence counts. From the atlas's own atlas-data.js."""
    P = _read_js_object(atlas / "atlas-data.js", "window.__ATLAS=")["points"]
    years, notes, lic = P["year"], P.get("notes") or [None] * P["n"], P.get("lic") or []
    stars = []
    for y, n in zip(years, notes):
        if y is None:
            continue
        stars += [int(y), int(round(math.log(max(7, n or 7)) * 100))]
    dec: dict[int, int] = {}
    for y in years:
        if y is not None:
            d = max(1500, y // 10 * 10)
            dec[d] = dec.get(d, 0) + 1
    names = P.get("lic_names") or []
    by = {k: sum(1 for x in lic if names[x] == k) for k in names}
    return {"n": P["n"], "open": by.get("open", 0), "restricted": P["n"] - by.get("open", 0), "decades": dec,
            "stars": base64.b64encode(gzip.compress(json.dumps(stars, separators=(",", ":")).encode(), 9, mtime=0)).decode()}


def pieces_data(showcase: Path) -> tuple[list[dict], list[dict]]:
    """(samples in the page's own order, the open pieces a visitor may set beside them), from the showcase index."""
    idx = _page_index(showcase / "index.html")
    gen_order = ((idx.get("site") or {}).get("story") or {}).get("generated") or []
    by = {p["id"]: p for p in idx.get("pieces") or []}
    def row(p):
        m = p.get("meta") or {}
        return {"id": p["id"], "title": m.get("title") or p["id"], "composer": m.get("composer"), "year": m.get("year"),
                "src": p.get("src"), "audio": [a.get("src") for a in p.get("audio") or []][:1], "duration": p.get("duration"),
                "n_notes": p.get("n_notes"), "n_measures": p.get("n_measures"), "source": m.get("source"),
                "render": {k: v for k, v in (p.get("render") or {}).items() if k == "bars_written"},  # SM14: bars as written
                "license": m.get("license"), "label": m.get("label"),
                "sa_label": m.get("sa_label"), "sa_credit": m.get("sa_credit"), "sa_url": m.get("sa_url"),
                "quiet": any((a.get("loudness") or {}).get("peak_limited") for a in (p.get("audio") or [])[:1])}
    samples = [row(by[i]) for i in gen_order if i in by]
    real = [row(p) for p in idx.get("pieces") or [] if (p.get("meta") or {}).get("kind") != "generated" and p.get("src")]
    real.sort(key=lambda r: (r["id"] != DEFAULT_PIECE, -(r["year"] or 0)))
    return samples, real


def sample_rolls(showcase: Path, samples: list[dict], cap: int = 2400) -> list[list[int]]:
    """Per sample, its notes for the growing roll right of the line (design spec 3.9 item 7: the model's own notes, its
    phase-one samples, in vermilion): flat [on, dur, pitch, ...] in tenths of a second, read from the showcase's own
    piece files (pieces/<n>.js); at most `cap` notes a sample (evenly thinned), so the page stays light."""
    out = []
    for p in samples:
        notes = []
        f = showcase / str(p.get("src") or "")
        if f.is_file():
            m = re.search(r'__studioPiece\(\d+,"([^"]+)"\)', f.read_text(encoding="utf-8"))
            if m:
                pl = json.loads(gzip.decompress(base64.b64decode(m.group(1))))
                notes = [(int(n[1]), int(n[2]), int(n[3])) for n in pl.get("notes") or []]
        if len(notes) > cap:
            step = len(notes) / cap
            notes = [notes[int(i * step)] for i in range(cap)]
        flat = []
        for on, off, pitch in notes:
            flat += [round(on / 100), max(1, round((off - on) / 100)), pitch]
        out.append(flat)
    return out


def write(out: Path, log=print, lang: str = "en") -> Path | None:
    """experiment/index.html in the public tree `out` (needs out/atlas and out/showcase), its texts in `lang`. With no
    samples on the showcase (built with --model-samples none) it is not written: the release then redirects to the
    showcase."""
    if not (out / "showcase" / "index.html").exists() or not (out / "atlas" / "atlas-data.js").exists():
        log("experiment: no showcase or atlas in this tree; landing not written")
        return None
    samples, real = pieces_data(out / "showcase")
    d = out / "experiment"
    if not samples:
        if (d / "index.html").exists():
            (d / "index.html").unlink()
        log("experiment: no model samples on the showcase; landing not written")
        return None
    data = {"question": t("experiment.question", lang), "label": t("experiment.sample.label", lang),
            "provenance": t("experiment.sample.provenance", lang), "rules": rules(lang),
            "corpus": corpus_data(out / "atlas"), "samples": samples, "real": real, "default": DEFAULT_PIECE,
            "rolls": sample_rolls(out / "showcase", samples),
            # where the showcase's files are from this page: ../showcase/ in the studio tree; the release places the
            # showcase under experiment/ and sets this to showcase/ (a scrub replace rule), so no probe 404s
            "showcase_base": "../showcase/",
            # relative to the showcase folder the page finds at run time (showcase/ in the assembled site, where the
            # release moves showcase/ and story/ under experiment/; ../showcase/ in the studio tree)
            "links": {"showcase": "index.html", "story": "../story/index.html" if (out / "story" / "index.html").exists() else None,
                      "compare": "index.html#/compare/{a}/{b}"}}
    # where the experiment stands (site/stages.json): the results story is "Research notes" on this page
    # (page links are relative to the showcase folder, like links above; the page re-bases them as it does those)
    data["stages"] = stages.page_data(stages.load(lang=lang), {"story": data["links"]["story"]}, heading="h3", lang=lang)
    data = repo_paths(data)
    d.mkdir(parents=True, exist_ok=True)
    (d / "assets").mkdir(exist_ok=True)
    for f in ("newsreader-latin-opsz-normal.woff2", "newsreader-latin-opsz-italic.woff2", "ibm-plex-mono-latin-400-normal.woff2",
              "OFL-newsreader.txt", "OFL-ibm-plex-mono.txt"):
        (d / "assets" / f).write_bytes((WEB / "fonts" / "atlas" / f).read_bytes())
    TH.favicon(d / "assets")  # design's favicon, this page's own copy
    fonts = "\n".join(f'@font-face{{font-family:"{fam}";src:url(assets/{f}) format("woff2");font-weight:{w};font-style:{st};font-display:swap}}'
                      for fam, f, w, st in [("Newsreader", "newsreader-latin-opsz-normal.woff2", "200 800", "normal"),
                                            ("Newsreader", "newsreader-latin-opsz-italic.woff2", "200 800", "italic"),
                                            ("IBM Plex Mono", "ibm-plex-mono-latin-400-normal.woff2", "400", "normal")])
    html = (WEB / "experiment.html").read_text(encoding="utf-8")
    # the page's own texts first (before the CSS, data and script go in, so nothing there is read as a placeholder)
    html = (html.replace("/*LANG*/", i18n.html_lang(lang)).replace("/*TITLE*/", escape(t("experiment.page.title", lang), quote=False))
            .replace("/*NOSCRIPT*/", escape(t("experiment.page.noscript", lang), quote=False)))
    rb = RB.load(log=log)  # the v2 result banner: off unless MT_RESULT_BANNER is set (then only for the strongest verdict)
    html = html.replace("/*FONTS*/", fonts).replace("/*CSS*/", (WEB / "experiment.css").read_text(encoding="utf-8") + "\n" + TH.css()
                                                    + ("\n" + RB.css() if rb else ""))
    html = html.replace("/*THEME_HEAD*/", TH.head() + "\n" + TH.favicon_links("assets/")).replace("/*THEME_BTN*/", TH.template(lang))  # the one theme switch (design's kit)
    # the strings (MT_I18N and this page's table) first, then the sound bus, then the page
    js = (i18n.js_prelude(lang, ("experiment", "sound", "lang")) + "\n" + (WEB / "sound.js").read_text(encoding="utf-8") + "\n"
          + (WEB / "langbar.js").read_text(encoding="utf-8") + "\n" + TH.js() + "\n" + (WEB / "experiment.js").read_text(encoding="utf-8")
          + ("\n" + RB.experiment_js(rb, lang) if rb else ""))
    html = html.replace("/*DATA*/", _js_json(data)).replace("/*JS*/", js.replace("</script", "<\\/script"))
    (d / "index.html").write_text(html, encoding="utf-8")
    log(f"experiment: landing with {len(samples)} samples and {len(real)} pieces to set beside them")
    return d / "index.html"

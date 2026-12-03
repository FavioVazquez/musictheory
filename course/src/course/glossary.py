"""The course-wide glossary page (course review A6, A7): every term of every chapter's chapter.json "glossary", plus the
review's band-A additions (content/glossary.json; Spanish in i18n/es/glossary-additions.es.json), on one page per
language at out/glossary/index.html (the site's /listen/glossary/ and /es/listen/glossary/).

    terms(lang, slugs=None)            [{id, term, html, plain, chapters, aliases, source, untranslated}], sorted for lang
    dfn_index(lang, slugs=None)        {lowercased plain term: (id, plain definition)}, with variant and plural keys
    write_page(out_dir, lang, slugs=None) -> out_dir/glossary/index.html

A term's id is an ASCII slug of its English wording, so the English and Spanish pages share anchors
(/listen/glossary/#cadence and /es/listen/glossary/#cadence). Chapters are deduplicated by that id; the first chapter's
wording is kept (the chapters word a term identically in English by rule; the Spanish varies in places, so every
Spanish wording of a term is kept as an alias for dfn_index). Citation markers ([[source-id]]) are dropped: this page
has no sources list.

Chrome strings come from i18n.T; a key missing there (glossary.* until it is merged into ui-en.json) falls back to
i18n/<lang>/glossary-ui-<lang>.json if that file exists, then i18n/glossary-ui-en.json.
"""
from __future__ import annotations

import html
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

from . import i18n

COURSE = i18n.COURSE
CONTENT = COURSE / "content"
TEMPLATE = CONTENT / "_template" / "glossary.html"
ADDITIONS = CONTENT / "glossary.json"
FOLDER = "glossary"                      # the page's folder in both languages
CITE = re.compile(r"\[\[[\w ,.-]+\]\]")
SITE_NOTE = re.compile(r"\b(this site|este sitio)\b", re.I)   # "(on this site)" is a label, not a variant name


# ---------------------------------------------------------------- text helpers
def slug(term: str) -> str:
    """the stable ASCII anchor of an English term: "Idée fixe" -> "idee-fixe", "32-bar song form (AABA)" ->
    "32-bar-song-form-aaba" """
    s = unicodedata.normalize("NFKD", plain(term)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def plain(h: str) -> str:
    """text without tags, citation markers or entities, spaces collapsed"""
    s = re.sub(r"<[^>]+>", "", CITE.sub("", h))
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def sort_key(term: str):
    """alphabetical, ignoring case and accents (Spanish: "Ópera" files under O)"""
    s = unicodedata.normalize("NFKD", plain(term))
    return "".join(c for c in s if not unicodedata.combining(c)).casefold()


def _cap(term: str) -> str:
    return term[:1].upper() + term[1:]


# ---------------------------------------------------------------- chrome strings
@lru_cache(maxsize=None)
def _ui_extra(lang: str) -> dict:
    p = i18n.I18N / ("glossary-ui-en.json" if lang == "en" else f"{lang}/glossary-ui-{lang}.json")
    return json.loads(p.read_text()) if p.exists() else {}


def T(key: str, lang: str = "en", **kw) -> str:
    """i18n.T, falling back to the glossary's own chrome files for a key ui-en.json does not have yet"""
    try:
        return i18n.T(key, lang, **kw)
    except KeyError:
        s = _ui_extra(lang).get(key) or _ui_extra("en").get(key)
        if s is None:
            raise KeyError(f"no chrome string {key!r} in i18n/ui-en.json or i18n/glossary-ui-en.json") from None
        for k, v in kw.items():
            s = s.replace("{" + k + "}", str(v))
        return s


def Th(key: str, lang: str = "en", **html_kw) -> str:
    """T for HTML: escaped, then each {placeholder} filled with a value that is already HTML"""
    s = i18n.esc_text(T(key, lang))
    for k, v in html_kw.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def fill_template(tpl: str, lang: str) -> str:
    """i18n.fill_template with the glossary's fallback T"""
    def one(mo):
        kind, key, args = mo.groups()
        kw = dict(a.split("=", 1) for a in args.split("|")[1:])
        if kind == "TJ":
            return json.dumps(T(key, lang, **kw), ensure_ascii=False)[1:-1].replace("'", "\\'").replace("</", "<\\/")
        return Th(key, lang, **kw)
    tpl = i18n.HEADER_RX.sub(i18n._header, tpl)     # the shared course header (_header.html)
    return i18n.TPL.sub(one, tpl.replace("{{LANG}}", lang))


# ---------------------------------------------------------------- the terms
def chapters(slugs=None) -> list[tuple[int, str]]:
    """[(number, slug)] in course order: the chapters in content/course.json that have a chapter.json and, unless slugs
    names them, belong to this build (page.in_build: committed, or listed in $COURSE_CHAPTERS), so every chapter link
    on the page reaches a built chapter"""
    course = json.loads((CONTENT / "course.json").read_text())
    out = []
    for c in course["chapters"]:
        if not (CONTENT / c["slug"] / "chapter.json").exists():
            continue
        if slugs is not None:
            if c["slug"] not in set(slugs):
                continue
        else:
            from .page import in_build
            if not in_build(c["slug"]):
                continue
        out.append((c["number"], c["slug"]))
    return out


def _additions(lang: str) -> list[dict]:
    if not ADDITIONS.exists():
        return []
    adds = json.loads(ADDITIONS.read_text()).get("additions", [])
    tr = {}
    if lang != "en":
        p = i18n.I18N / lang / f"glossary-additions.{lang}.json"
        tr = json.loads(p.read_text()) if p.exists() else {}
    out = []
    for a in adds:
        t = tr.get(a["id"]) or {}
        out.append(dict(a, term=t.get("term") or a["term"], html=t.get("html") or a["html"],
                        untranslated=lang != "en" and not (t.get("term") and t.get("html"))))
    return out


def terms(lang: str = "en", slugs=None) -> list[dict]:
    """every term once, in lang, sorted alphabetically for lang:
    {id, term, html, plain, chapters: [numbers], aliases: [other wordings], source: "chapter"|"addition",
    untranslated: bool (lang != "en" and the definition is still the English one)}"""
    by_id: dict[str, dict] = {}
    for number, s in chapters(slugs):
        d = json.loads((CONTENT / s / "chapter.json").read_text())
        loc = i18n.localize(d, i18n.load(lang, s)) if lang != "en" else d
        for g, gl in zip(d.get("glossary", []), loc.get("glossary", [])):
            tid = slug(g["term"])
            e = by_id.get(tid)
            if e is None:
                h = CITE.sub("", gl["html"]).strip()
                by_id[tid] = e = dict(id=tid, term=gl["term"], html=h, plain=plain(h), chapters=[], aliases=[],
                                      source="chapter",
                                      untranslated=lang != "en" and plain(gl["html"]) == plain(g["html"]))
            if number not in e["chapters"]:
                e["chapters"].append(number)
            if gl["term"] != e["term"] and gl["term"] not in e["aliases"]:
                e["aliases"].append(gl["term"])
    for a in _additions(lang):
        if a["id"] in by_id:       # a chapter defines it already: the chapter's wording stays
            continue
        h = a["html"].strip()
        by_id[a["id"]] = dict(id=a["id"], term=_cap(a["term"]), html=h, plain=plain(h), chapters=[], aliases=[],
                              source="addition", untranslated=a["untranslated"])
    return sorted(by_id.values(), key=lambda e: (sort_key(e["term"]), e["id"]))


# ---------------------------------------------------------------- the definition index (hover / tap definitions)
def _plural(phrase: str, lang: str) -> str | None:
    """a simple plural: English pluralises the last word ("blue note" -> "blue notes"); Spanish only single words
    ("cadencia" -> "cadencias", "acorde" -> "acordes", "canción" -> "canciones")"""
    if lang == "es":
        if " " in phrase or not phrase:
            return None
        w = phrase
        if w[-1] in "aeiouáéó":
            return w + "s"
        if w[-1] == "z":
            return w[:-1] + "ces"
        if re.search(r"[áéíóú][ns]$", w):        # compás -> compases, canción -> canciones
            return unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", w[:-1])
                                                        if c != "\u0301")) + w[-1] + "es"
        if w[-1] in "sx":
            return None
        return w + "es"
    head, _, last = phrase.rpartition(" ")
    if not last or last[-1] in "s." or not last.isalpha():
        return None
    if re.search(r"(x|z|ch|sh)$", last):
        p = last + "es"
    elif re.search(r"[^aeiou]y$", last):
        p = last[:-1] + "ies"
    else:
        p = last + "s"
    return f"{head} {p}" if head else p


def _variants(term: str) -> list[str]:
    """"Upbeat (pickup)" -> ["upbeat", "pickup"]; "Bridges (on this site)" -> ["bridges"]"""
    m = re.match(r"^(.*?)\s*\(([^()]*)\)\s*(.*)$", term)
    if not m:
        return []
    out = [(m.group(1) + " " + m.group(3)).strip()]
    if not SITE_NOTE.search(m.group(2)):
        out += [x.strip() for x in m.group(2).split(",")]
    return [x for x in out if x]


def index_with_collisions(lang: str = "en", slugs=None) -> tuple[dict, list]:
    """dfn_index plus [(key, kept id, dropped id)] for the keys two terms claim (the first claim wins: exact terms
    before parenthesis variants, variants before plurals)"""
    idx: dict[str, tuple[str, str]] = {}
    clashes = []
    ts = terms(lang, slugs)

    def put(k, e, exact):
        k = plain(k).lower()
        if not k:
            return
        if k in idx:
            if idx[k][0] != e["id"] and exact:
                clashes.append((k, idx[k][0], e["id"]))
            return
        idx[k] = (e["id"], e["plain"])
    names = {e["id"]: [e["term"], *e["aliases"]] for e in ts}
    for e in ts:
        for n in names[e["id"]]:
            put(n, e, True)
    variants = {e["id"]: [v for n in names[e["id"]] for v in _variants(plain(n))] for e in ts}
    for e in ts:
        for v in variants[e["id"]]:
            put(v, e, True)
    for e in ts:
        for k in [*names[e["id"]], *variants[e["id"]]]:
            p = _plural(plain(k).lower(), lang)
            if p and "(" not in p:
                put(p, e, False)
    return idx, clashes


def dfn_index(lang: str = "en", slugs=None) -> dict[str, tuple[str, str]]:
    """{lowercased plain term: (id, plain definition)} for every term, its other wordings, the names in its
    parenthesis ("Upbeat (pickup)": "upbeat", "pickup") and simple plurals"""
    return index_with_collisions(lang, slugs)[0]


def own_index(lang: str, chapter: str, idx: dict, src=None) -> dict[str, tuple[str, str]]:
    """the keys of one chapter's own glossary terms (its wordings and their variants), each to its own entry: laid over
    dfn_index for that chapter, so a word two terms share resolves to the one the chapter defines (i18n-es 2026-12-01:
    in Spanish "clave" is both the Cuban rhythm, ch 13, and the clef, ch 0; the rhythm took the key, and ch 0's bold
    **clave** showed the rhythm's definition). src: the folder the page was built from (a Reading lesson builds from
    the reading track's generated content, where its own glossary is), else content/CHAPTER"""
    p = (Path(src) if src else CONTENT / chapter) / "chapter.json"
    if not p.exists():
        return {}
    d = json.loads(p.read_text())
    loc = i18n.localize(d, i18n.load(lang, chapter)) if lang != "en" else d
    by_id = {v[0]: v for v in idx.values()}
    by_id.update({e["id"]: (e["id"], e["plain"]) for e in terms(lang) if e["id"] not in by_id})   # an id that lost every key
    out = {}
    for g, gl in zip(d.get("glossary", []), loc.get("glossary", [])):
        e = by_id.get(slug(g["term"]))
        if not e:
            continue
        for k in [plain(gl["term"]), *_variants(plain(gl["term"]))]:
            if k.strip():
                out[k.strip().lower()] = e
    return out


# ---------------------------------------------------------------- the page
def lang_bits(lang: str) -> dict:
    """page.lang_bits("glossary") for lang (it reads page.LANG, the build's one language, so it is set for the call):
    the English page's twin is ../../es/listen/glossary/, the Spanish page's ../../../listen/glossary/"""
    from . import page
    was = page.LANG
    page.LANG = lang
    try:
        return page.lang_bits(FOLDER)
    finally:
        page.LANG = was


def _dl(ts: list[dict], lang: str, slugs) -> str:
    where = dict(chapters(slugs))
    rows = []
    for e in ts:
        dd = e["html"]
        if e["chapters"]:
            links = ", ".join(f'<a href="../{where[n]}/index.html">{n}</a>' for n in e["chapters"])
            key = "glossary.in_chapter" if len(e["chapters"]) == 1 else "glossary.in_chapters"   # ES "Capítulo: 12" (design on 709d84c)
            dd += f'\n  <span class="gl-in">{Th(key, lang, list=links)}</span>'
        rows.append(f'<dt id="{e["id"]}">{html.escape(e["term"], quote=False)}</dt>\n<dd>{dd}</dd>')
    return "\n".join(rows)


def write_page(out_dir: Path, lang: str, slugs=None) -> Path:
    """out_dir/glossary/index.html from content/_template/glossary.html; out_dir is the language's Listen hub (out/,
    or the Spanish tree's)"""
    ts = terms(lang, slugs)
    # a term the course adds (no chapter defines it) lists the chapters whose reading text uses it, by any of its
    # wordings (design on 9d0ddd3: 27 entries had no "In chapter" line, Chord and Home note among them, both used in
    # ch 2); the site's own words ("Deeper (on this site)") name parts of every page and list none
    from . import dfn
    site_ids = {a["id"] for a in _additions("en") if "(on this site)" in a["term"]}
    words = {}
    for k, (gid, _) in dfn_index(lang, slugs).items():
        words.setdefault(gid, []).append(k)
    texts, linked = {}, {}
    for n, s in chapters(slugs):
        f = Path(out_dir) / s / "index.html"
        if f.exists():
            raw = f.read_text(errors="replace")
            read = " ".join(dfn._regions(raw)[1::2])
            texts[n] = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|svg)\b.*?</\1>", " ", read, flags=re.S))))
            linked[n] = set(re.findall(r'href="\.\./glossary/#([\w-]+)"', raw))
    for e in ts:
        if not e["chapters"] and e["id"] not in site_ids:
            # its wordings in the reading text, or a first-use link to it (dfn's patterns: the Spanish says "notas ligadas",
            # not "Ligadura de prolongación", so the words alone missed ch 12's tie and the triplets; Q-GLIN on the ship pair)
            rx = re.compile(r"(?<![\w-])(?:" + "|".join(sorted(map(re.escape, words.get(e["id"], [])), key=len, reverse=True)) + r")(?![\w-])", re.I)
            e["chapters"] = [n for n in sorted(texts) if (words.get(e["id"]) and rx.search(texts[n])) or e["id"] in linked.get(n, ())]
    page = fill_template(TEMPLATE.read_text(), lang)
    fields = dict(lang_bits(lang), DESCRIPTION=i18n.esc_text(T("glossary.intro", lang)), TERMS=_dl(ts, lang, slugs),
                  N_TERMS=str(len(ts)))
    for k, v in fields.items():
        page = page.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Z_]+(?::[\w.]+)?[^}]*\}\}", page)
    if left:
        raise SystemExit(f"glossary template: unfilled {sorted(set(left))}")
    dst = Path(out_dir) / FOLDER / "index.html"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(page)
    return dst

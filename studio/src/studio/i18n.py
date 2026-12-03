"""The studio's strings in two languages (owner, 2026-11-28, relayed by the director: every published page in English,
as now, and in Spanish, with an EN · ES picker; Spanish mirrors each page under /es/).

Every string a reader sees (text, titles and meta, aria-label, alt, captions, drawer lines) lives in a keyed catalogue:
src/studio/i18n/<lang>/<namespace>.json, one flat {key: text} object per namespace, keys `<namespace>.<name>`.
English is the source; es comes back from the i18n-es lane with the same keys (tools/i18n_bundle.py writes the one
en.json it is sent and splits the es.json it returns). Not translated, so never keyed: piece titles, composers, record
labels, licence names and texts, URLs, and the atlas's per-piece metadata from its sources.

A text may hold {name} placeholders (filled by t(..., name=value)) and inline HTML (<em>, <a href>); a translation
keeps both. Python reads it with t(key, lang); a page's script with MT_I18N.t(key) (web/i18n.js), from the table the
build writes into the page (js_table) or, for the studio modules a course page installs, the table the bundle carries.

`xx` is a pseudo-language for the checks: every English text with each run of text between tags wrapped in ⟦ ⟧, so
a page built in xx shows at once any text that did not come from the catalogue (Q-I18N)."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

DIR = Path(__file__).resolve().parent / "i18n"
LANGS = ("en", "es")
PSEUDO = "xx"
# an inline HTML tag a text may carry (not "->", "p (a > b)" or a literal "<id>" / "<seed>" in prose)
_TAG = re.compile(r"(</?(?:a|abbr|b|br|cite|code|em|i|kbd|mark|q|s|small|span|strong|sub|sup|time|u|wbr)(?:\s[^<>]*)?/?>)")
_PH = re.compile(r"\{(\w+)\}")


# a key whose code passes more values than its English uses, so a translation may pick another (Spanish writes a
# century as "s. XIX": experiment.js passes {century} 1800 and {roman} XIX)
OPTIONAL_PLACEHOLDERS: dict[str, set[str]] = {"experiment.cutoff.century": {"century", "roman"}}


def placeholders_agree(key: str, en: str, other: str) -> bool:
    """other uses the English text's placeholders, except a key's optional ones, which it may use or not."""
    opt = OPTIONAL_PLACEHOLDERS.get(key, set())
    a, b = set(_PH.findall(en)), set(_PH.findall(other))
    return a - opt <= b <= a | opt


def pseudo(s: str) -> str:
    """Each run of text outside tags wrapped in ⟦ ⟧ (placeholders stay inside, so a filled value is marked too)."""
    return "".join(x if (i % 2 or not x.strip()) else "⟦" + x + "⟧" for i, x in enumerate(_TAG.split(s)))


@lru_cache(maxsize=None)
def catalog(lang: str = "en") -> dict[str, str]:
    """The whole catalogue for a language: every namespace file merged (a key in two files is an error). A language
    other than en falls back to nothing: a missing key is reported by t() and by the checks, never filled silently."""
    src = "en" if lang == PSEUDO else lang
    out: dict[str, str] = {}
    for f in sorted((DIR / src).glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        ns = f.stem
        for k, v in d.items():
            if k.startswith("_"):
                continue
            if not k.startswith(ns + "."):
                raise ValueError(f"{f.name}: key {k!r} is not in namespace {ns!r}")
            if k in out:
                raise ValueError(f"{f.name}: key {k!r} is defined twice")
            if not isinstance(v, str):
                raise ValueError(f"{f.name}: {k!r} is not a string")
            out[k] = v
    if lang == PSEUDO:
        out = {k: pseudo(v) for k, v in out.items()}
    return out


class MissingKey(KeyError):
    pass


def t(key: str, lang: str = "en", /, **kw) -> str:
    """The text for key in lang, with {name} placeholders filled from kw (a placeholder with no value stays as is)."""
    cat = catalog(lang)
    if key not in cat:
        raise MissingKey(f"i18n: no {lang} text for {key!r}")
    s = cat[key]
    return _PH.sub(lambda m: str(kw[m.group(1)]) if m.group(1) in kw else m.group(0), s) if kw else s


def tn(key: str, count, lang: str = "en", /, **kw) -> str:
    """key.one or key.other by the plural rule for count (English and Spanish: only 1 is "one"); {n} is the count
    unless kw gives it."""
    one = isinstance(count, (int, float)) and abs(count) == 1
    return t(key + (".one" if one else ".other"), lang, **({"n": count} | kw))


def js_table(lang: str, prefixes: tuple[str, ...]) -> dict[str, str]:
    """The keys a page's script needs (those under the given namespaces), for MT_I18N.add({lang: table})."""
    return {k: v for k, v in catalog(lang).items() if k.split(".", 1)[0] in prefixes}


def js_prelude(lang: str, prefixes: tuple[str, ...]) -> str:
    """web/i18n.js and the page's table, to go first in a page's script."""
    web = Path(__file__).resolve().parent / "web"
    table = json.dumps({lang: js_table(lang, prefixes)}, ensure_ascii=False, separators=(",", ":"))
    return (web / "i18n.js").read_text(encoding="utf-8") + f"\nMT_I18N.add({table}, {json.dumps(lang)});\n"


def html_lang(lang: str) -> str:
    """<html lang> for a page in lang ("xx" stays "xx", so a pseudo-language page's script reads its own table)."""
    return lang if lang in ("es", PSEUDO) else "en"


# ---------------------------------------------------------------- content files
# The texts in the studio's content files are keyed where they stand: a namespace per file, a key per translated field,
# its path through the file (a list item by its "key" or "id" when it has one, else its index). The files stay the
# English source; i18n/en/c_<name>.json is written from them (tools/i18n_bundle.py; a test fails when it drifts), and
# localize() puts a language's texts back into a copy of the data at build time. Fields not listed are not translated:
# titles of works, composers, catalogue numbers, sources and their titles, licences, publishers, URLs, ids.
ROOT = Path(__file__).resolve().parents[2]
CONTENT: dict[str, tuple[str, tuple[str, ...], bool]] = {
    # namespace: (file under studio/, translated field paths ("[]" for every item), jsonl)
    "c_home": ("site/home.json", ("heading", "lede", "doors[].title", "doors[].kicker", "doors[].blurb",
                                  "doors[].pages[].title", "doors[].pages[].desc", "doors[].pages[].public_desc"), False),
    "c_stages": ("site/stages.json", ("kicker", "title", "lede", "stages[].name", "stages[].state_label", "stages[].status",
                                      "stages[].body[]", "stages[].facts[].label", "stages[].facts[].text",
                                      "stages[].facts[].source", "stages[].now.text", "note"), False),
    "c_showcase": ("showcase/site.json", ("title", "heading_html", "kicker", "lede", "cutoff_label", "page_title",
                                          "compare_title", "compare_lede", "footer_html", "nav_home", "collection_title",
                                          "collection_lede", "story.kicker", "story.heading_html", "story.lede[]",
                                          "story.tour_label", "story.journey_kicker", "story.journey_title",
                                          "story.journey_lede", "story.threshold_label", "story.unknown_label",
                                          "story.stops[].era", "story.stops[].short", "story.stops[].ingredient",
                                          "story.threshold.kicker", "story.threshold.title", "story.threshold.body[]",
                                          "story.threshold.panel_label", "story.threshold.ghosts[]",
                                          "story.threshold.panel_note", "story.threshold.body_generated[]",
                                          "story.threshold.generated_note", "story.threshold.link_label",
                                          "story.honest.kicker", "story.honest.title", "story.honest.items[].title",
                                          "story.honest.items[].body"), False),
    "c_cards": ("showcase/showcase.jsonl", ("subtitle", "year_source", "forces", "note", "render.label", "composer",
                                            "render.alt[].label", "excerpt"), True),
    "c_atlastext": ("src/studio/atlas_text.json", ("ingredients_lede", "ingredients.*.title", "ingredients.*.subtitle",
                                                   "ingredients.*.paragraphs[]", "ingredients.*.note", "absent"), False),
}
# where a content text quotes another lane's words (release supplies the Spanish of writeup/public/STATUS.md)
CONTENT_CONTEXT = {
    "c_stages": "Quotes or condenses writeup/public/STATUS.md; the release lane supplies STATUS.es, keep the wording consistent with it.",
}


def _item_id(x, i: int) -> str:
    if isinstance(x, dict):
        for k in ("key", "id"):
            if isinstance(x.get(k), str):
                return x[k]
    return str(i)


def _walk(obj, steps: list[str], path: str, visit):
    """visit(key_path, container, index) for each value a field path reaches."""
    head, rest = steps[0], steps[1:]
    many = head.endswith("[]")
    name = head[:-2] if many else head
    if name == "*":
        targets = [(k, obj, k) for k in obj] if isinstance(obj, dict) else []
    else:
        targets = [(name, obj, name)] if isinstance(obj, dict) and name in obj else []
    for seg, cont, idx in targets:
        val = cont[idx]
        if many:
            if not isinstance(val, list):
                continue
            for i, item in enumerate(val):
                p = f"{path}.{seg}.{_item_id(item, i)}" if path else f"{seg}.{_item_id(item, i)}"
                if rest:
                    _walk(item, rest, p, visit)
                elif isinstance(item, str):
                    visit(p, val, i)
        else:
            p = f"{path}.{seg}" if path else seg
            if rest:
                _walk(val, rest, p, visit)
            elif isinstance(val, str):
                visit(p, cont, idx)


def _records(ns: str) -> list:
    rel, _fields, jsonl = CONTENT[ns]
    text = (ROOT / rel).read_text(encoding="utf-8")
    if not jsonl:
        return [json.loads(text)]
    return [json.loads(line) for line in text.splitlines() if line.strip() and line.lstrip()[0] == "{"]


def content_keys(ns: str, data=None) -> dict[str, str]:
    """{key: English text} for a content namespace, from its file (or from data, the same shape, already loaded)."""
    _rel, fields, jsonl = CONTENT[ns]
    recs = _records(ns) if data is None else (data if jsonl else [data])
    out: dict[str, str] = {}
    for r in recs:
        base = (ns + "." + r["id"]) if jsonl else ns
        for f in fields:
            def visit(p, cont, idx):
                k = base + "." + p
                if k in out:
                    raise ValueError(f"content key {k!r} reached twice")
                out[k] = cont[idx]
            _walk(r, f.split("."), "", visit)
    return out


def localize(ns: str, data, lang: str):
    """A copy of a content file's data (one record, or the list of jsonl records) with its texts in lang."""
    if lang == "en":
        return data
    import copy  # noqa: PLC0415
    _rel, fields, jsonl = CONTENT[ns]
    data = copy.deepcopy(data)
    for r in (data if jsonl else [data]):
        base = (ns + "." + r["id"]) if jsonl else ns
        for f in fields:
            def visit(p, cont, idx):
                cont[idx] = t(base + "." + p, lang)
            _walk(r, f.split("."), "", visit)
    return data


# ---------------------------------------------------------------- quoted texts
# Texts a page quotes from files other lanes own (an eval report's sections, docs/INTENT.md, prereg.json): read at
# build time, so their English is the file's. A writer that quotes one calls quote(key, english, lang): in English it
# returns the text as read; in another language the translation of that key, provided the catalogue's English for it is
# still the text the file holds now (a quoted file that changed after translation fails the build, never shows a stale
# translation). Each quoting module lists what it quotes in a function the bundle tool calls (QUOTED: namespace ->
# "module:function" returning {key: english}), so the catalogue's q_<name>.json is written from the files themselves.
QUOTED: dict[str, str] = {"q_story": "studio.story:quoted_texts"}


class StaleQuote(ValueError):
    pass


def quote(key: str, english: str, lang: str = "en", /, **kw) -> str:
    if lang == "en":
        return english
    cat_en = catalog("en")
    if key not in cat_en:
        raise MissingKey(f"i18n: quoted text {key!r} is not in the catalogue: run tools/i18n_bundle.py content")
    if cat_en[key] != english:
        raise StaleQuote(f"i18n: {key!r} changed in its source since the catalogue was written: re-run "
                         f"tools/i18n_bundle.py content and have it translated again")
    return t(key, lang, **kw)


def quoted_keys(ns: str) -> dict[str, str]:
    import importlib  # noqa: PLC0415
    mod, fn = QUOTED[ns].split(":")
    return getattr(importlib.import_module(mod), fn)()

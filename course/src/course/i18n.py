"""Languages (director 2026-11-28, owner: an English and a Spanish version of every published page).

English is the source: content/<slug>/text.md and chapter.json, content/course.json, and the chrome strings the build
writes (i18n/ui-en.json). A translation is a file of the same keys (scripts/extract-en.py makes the English one; the
i18n-es lane returns i18n/es/<slug>.es.json, course.es.json and ui-es.json). The keys follow the content's structure,
so localize() and localize_text() put each translation back exactly where its English came from; a key with no
translation keeps its English (Q-I18N names it).

    walk(x)                  {key: English} for a chapter.json / course.json value (the extractor's walk)
    localize(x, tr)          the same value with every translated string replaced
    paragraphs(text)         [(key, paragraph)] for a text.md, in order, every paragraph keyed text.<block>.<n>
    localize_text(text, tr)  text.md with every translated paragraph replaced (blocks, tokens and blank lines kept)
    load(lang, name)         {key: text} for "<name>.<lang>.json" (name: a chapter slug, "course" or "ui")
    T(key, lang, **kw)       one chrome string, placeholders filled ({n}, {title} ...); falls back to English
"""
from __future__ import annotations

import copy
import json
import re
from functools import lru_cache
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent.parent
I18N = COURSE / "i18n"
LANGS = ("en", "es")

SKIP = {"id", "img", "source", "block", "k", "lane", "family", "gm_program", "url", "render", "svg", "sync", "piece",
        "parts", "keys", "ensemble", "range_cite", "gate_exception", "loudness_exception", "changes", "how", "hear",
        "cover_hear", "composer", "number", "span", "start", "end", "t", "t0", "t1",
        "targets", "tolerance_ms", "tempo", "beats", "beat_group", "program", "melody", "accomp", "envelope", "name_id",
        "pos", "range", "held", "meanwhile_from", "meanwhile_to", "voice", "show_accents", "slug", "score_source",
        "form_label", "form_role", "chord_jobs", "kind", "score_kind", "fit", "y",   # codes the build or the kit maps (course review A1, A2, A4)
        "films"}   # course.json's films: file paths, URLs, licence and SOURCES titles; the hub's words are chrome strings
IDS = {"tracks", "meanwhile", "meanwhile_lanes", "sources", "demos", "instruments"}   # list items keyed by their id
TOKEN_ONLY = re.compile(r"^\{\{(demo|hear|visual|ask|choose)\b[^|{}]*\}\}$")


def has_words(s):
    return bool(re.search(r"[A-Za-z]{2,}", s))


def _skip(k, v, path):
    return (k in SKIP and not (k == "span" and isinstance(v, str))) or (k == "name" and len(path) >= 2 and path[-2] == "pair")


def _visit(x, path, fn):
    """call fn(key, value, setter) for every translatable string in x, keyed as the extractor keys it"""
    if isinstance(x, dict):
        for k, v in list(x.items()):
            if _skip(k, v, path):
                continue
            if isinstance(v, str):
                if has_words(v):
                    fn(".".join(path + [k]), v, lambda s, d=x, kk=k: d.__setitem__(kk, s))
            else:
                _visit(v, path + [k], fn)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            if isinstance(v, dict) and path and path[-1] in IDS and "id" in v:
                _visit(v, path + [str(v["id"])], fn)
            elif isinstance(v, list):          # page.stats: [number, "label"]
                js = [j for j, s in enumerate(v) if isinstance(s, str)]
                if js and has_words(v[js[-1]]):
                    fn(".".join(path + [str(i)]), v[js[-1]], lambda s, lst=v, j=js[-1]: lst.__setitem__(j, s))
            elif isinstance(v, str):
                if has_words(v):
                    fn(".".join(path + [str(i)]), v, lambda s, lst=x, j=i: lst.__setitem__(j, s))
            else:
                _visit(v, path + [str(i)], fn)


def walk(x):
    out = {}
    _visit(x, [], lambda k, v, _set: out.__setitem__(k, v))
    return out


def localize(x, tr):
    """a deep copy of x with every string whose key is in tr replaced by its translation"""
    y = copy.deepcopy(x)
    if tr:
        _visit(y, [], lambda k, v, set_: set_(tr[k]) if tr.get(k) else None)
    return y


def _lines(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S).splitlines()


def paragraphs(text):
    """[(key or None, [line indexes])] for every paragraph of every block, numbered as the extractor numbers them;
    key is None for a paragraph with nothing to translate (a bare token, citations only)"""
    lines = _lines(text)
    out, cur, n, buf = [], None, {}, []

    def flush():
        if cur is not None and buf:
            para = "\n".join(lines[i] for i in buf).strip()
            k = n.get(cur, 0)
            n[cur] = k + 1
            keep = not (TOKEN_ONLY.match(para) or not has_words(re.sub(r"\{\{\w+[^|}]*|\[\[[^\]]*\]\]|img:[\w-]+", "", para)))
            out.append((f"text.{cur}.{k}" if keep else None, list(buf)))
        buf.clear()
    for i, line in enumerate(lines):
        if line.startswith("@@ "):
            flush()
            cur = line[3:].strip()
        elif not line.strip():
            flush()
        elif cur is not None:
            buf.append(i)
    flush()
    return lines, out


def text_keys(text):
    lines, ps = paragraphs(text)
    return {k: "\n".join(lines[i] for i in idx).strip() for k, idx in ps if k}


def localize_text(text, tr):
    """text.md with each keyed paragraph replaced by its translation; block lines, blank lines and untranslated
    paragraphs stay as they are"""
    lines, ps = paragraphs(text)
    if not tr:
        return "\n".join(lines) + "\n"
    out = list(lines)
    for k, idx in ps:
        if k and tr.get(k):
            out[idx[0]] = tr[k]
            for i in idx[1:]:
                out[i] = None
    return "\n".join(x for x in out if x is not None) + "\n"


@lru_cache(maxsize=None)
def load(lang, name):
    """the translation file for a chapter slug, "course" or "ui"; {} for English or a missing file"""
    if lang == "en":
        if name == "ui":
            return json.loads((I18N / "ui-en.json").read_text())
        return {}
    p = I18N / lang / (f"ui-{lang}.json" if name == "ui" else f"{name}.{lang}.json")   # the i18n-es lane's names
    d = json.loads(p.read_text()) if p.exists() else {}
    # the translator's shorter variants for the keys that fill a tight slot (tabs, form-bar labels, era-line ticks, cue
    # titles, play labels): <name>.<lang>.short.json; the page uses them, as the English uses its own short labels
    # (the chrome's own short variants, ui-<lang>.short.json, are too terse for roomy places: used per slot, not here)
    sp = I18N / lang / f"{name}.{lang}.short.json"
    if name != "ui" and sp.exists():
        d = {**d, **{k: v for k, v in json.loads(sp.read_text()).items() if v}}
    return d


@lru_cache(maxsize=None)
def load_extra(lang):
    """i18n/<lang>/ui-<lang>.extra.json: chrome keys added after the translator's ui-<lang>.json (plural singulars, the
    quiet note's whole sentences), for the translator to confirm; {} for English or a missing file"""
    p = I18N / lang / f"ui-{lang}.extra.json"
    return json.loads(p.read_text()) if lang != "en" and p.exists() else {}


def T(key, lang="en", **kw):
    """a chrome string in lang (falls back to ui-<lang>.extra.json, then English), with {placeholders} filled"""
    s = load(lang, "ui").get(key) or load_extra(lang).get(key) or load("en", "ui").get(key)
    if s is None:
        raise KeyError(f"no chrome string {key!r} in i18n/ui-en.json")
    for k, v in kw.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def plural(base, n, lang="en", **kw):
    """T(base_one) when n == 1, else T(base_other), with {n} filled; a base with no _other form (index.count_*) is
    itself the plural"""
    key = f"{base}_one" if n == 1 else f"{base}_other"
    if key not in load("en", "ui"):
        key = base
    return T(key, lang, n=n, **kw)


def esc_text(s):
    """HTML-escape a chrome string for text or a double-quoted attribute (& < > "); an apostrophe stays as it is, as
    the templates always wrote it"""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def Th(key, lang="en", **html_kw):
    """T for HTML: the string escaped (esc_text), then each {placeholder} filled with a value that is already HTML"""
    s = esc_text(T(key, lang))
    for k, v in html_kw.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def years(a, b, lang="en", compact=False):
    """a year range: "1600 to 1650" (years.range), or "1600–1650" (years.range_compact)"""
    return T("years.range_compact" if compact else "years.range", lang, **{"from": a, "to": b})


TPL = re.compile(r"\{\{(T|TJ):([\w.]+)((?:\|\w+=[^|}]*)*)\}\}")


def fill_template(tpl, lang="en"):
    """A page template's chrome: {{LANG}} -> lang; {{T:key}} -> Th(key) (HTML text or attribute); {{TJ:key}} -> the string
    for a single-quoted JS literal; "|name=value" after the key fills a placeholder with value as it is"""
    def one(mo):
        kind, key, args = mo.groups()
        kw = dict(a.split("=", 1) for a in args.split("|")[1:])
        if kind == "TJ":
            return json.dumps(T(key, lang, **kw), ensure_ascii=False)[1:-1].replace("'", "\\'").replace("</", "<\\/")
        return Th(key, lang, **kw)
    tpl = HEADER_RX.sub(_header, tpl)
    return TPL.sub(one, tpl.replace("{{LANG}}", lang))


HEADER_RX = re.compile(r"\{\{HEADER((?:\|[a-z]+=[^|}]*)*)\}\}")


def _reading_on():
    return bool(json.loads((Path(__file__).resolve().parents[2] / "content" / "course.json").read_text()).get("reading"))


def _header(mo):
    """the shared course header (content/_template/_header.html): up = the path to the course root ("" on the hub, "../"
    one level down); current = the door marked aria-current; centre = "chapter" (the page fills {{CENTRE}}) or "years"
    (director 2026-11-28: one template, so the glossary page can never miss a door again)"""
    kw = dict(a.split("=", 1) for a in mo.group(1).split("|")[1:])
    part = (Path(__file__).resolve().parents[2] / "content" / "_template" / "_header.html").read_text()
    part = re.sub(r"<!--.*?-->\n", "", part, count=1, flags=re.S)
    cur = kw.get("current", "listen")
    return (part.replace("{{UP}}", kw.get("up", ""))
                .replace("{{CUR_LISTEN}}", ' aria-current="page"' if cur == "listen" else "")
                .replace("{{CUR_GLOSSARY}}", ' aria-current="page"' if cur == "glossary" else "")
                # the Reading music door, only while the track ships (content/course.json "reading": true)
                .replace("{{READING_DOOR}}", ('<a class="rd-door" href="' + kw.get("up", "") + 'reading/"' + (' aria-current="page"' if cur == "reading" else "")
                                              + '>{{T:chrome.door_reading}}</a>') if _reading_on() else "")
                .replace("{{HEADER_CENTRE}}", "{{CENTRE}}" if kw.get("centre") == "chapter" else "{{T:years.range|from=1591|to=1909}}")
                .rstrip("\n"))

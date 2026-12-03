"""Every string a reader sees in the course's content, keyed, for translation (director 2026-11-28: an English and a
Spanish version of every published page; one translator, the i18n-es lane, returns es.json with the same keys).

Writes course/i18n/en.json:
  {"_about": {...}, "course": {...}, "<slug>": {"<key>": "<English>", ...}, ...}
Keys follow the content's own structure, so the build can put a translation back where the English came from:
  text.<block>.<n>         the n-th paragraph (blank-line separated) of a text.md block, markdown and tokens as written
  page.<field>, page.stats.<i>, page.era_line.<i>, page.hero.alt ...
  tracks.<track id>.<field>, tracks.<id>.sections.<i>.label, tracks.<id>.cues.<i>.text, tracks.<id>.quiz.prompt_html ...
  band.instruments.<id>.<field>, band.presets.<i>.label, demos.<id>.pair.<i>.label, meanwhile.<id>.text,
  meanwhile_lanes.<id>.label, glossary.<i>.term, key_works.<i>.note, turning_points.<i>.text, sources.<id>.text ...
Left out: ids, file and media ids, source ids, URLs, times, numbers, form letters, performer and composer names and
years (names are not translated), check-only fields (gate_exception, loudness_exception, changes, voices.how).
The page chrome the build writes (headings like "Listen", button labels, aria-labels) is in course/i18n/ui-en.json,
extracted from the templates separately.
Usage (from course/): .venv/bin/python scripts/extract-en.py [--out i18n/en.json]
"""
import json
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
CONTENT = COURSE / "content"

SKIP = {"id", "img", "source", "block", "k", "lane", "family", "gm_program", "url", "render", "svg", "sync", "piece",
        "parts", "keys", "ensemble", "range_cite", "gate_exception", "loudness_exception", "changes", "how", "hear",
        "cover_hear", "composer", "number", "span", "start", "end", "t", "t0", "t1",
        "targets", "tolerance_ms", "tempo", "beats", "beat_group", "program", "melody", "accomp", "envelope", "name_id",
        "pos", "range", "held", "meanwhile_from", "meanwhile_to", "voice", "show_accents", "slug", "score_source",
        "form_label", "form_role", "chord_jobs", "kind", "score_kind"}   # codes the build or the kit maps (course review A1, A2, A4)
# a list item's own key: its "id" if it has one, else its position
IDS = {"tracks", "meanwhile", "meanwhile_lanes", "sources", "demos", "instruments"}


def has_words(s):
    return bool(re.search(r"[A-Za-z]{2,}", s))


def walk(x, path, out):
    if isinstance(x, dict):
        for k, v in x.items():
            if (k in SKIP and not (k == "span" and isinstance(v, str))) or (k == "name" and len(path) >= 2 and path[-2] == "pair"):   # a demo variant's name is its id
                continue
            walk(v, path + [k], out)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            if isinstance(v, dict) and path and path[-1] in IDS and "id" in v:
                walk(v, path + [str(v["id"])], out)
            elif isinstance(v, list):          # page.stats: [number, "label"]
                strs = [s for s in v if isinstance(s, str)]
                if strs and has_words(strs[-1]):
                    out[".".join(path + [str(i)])] = strs[-1]
            else:
                walk(v, path + [str(i)], out)
    elif isinstance(x, str) and has_words(x):
        out[".".join(path)] = x


LABEL = re.compile(r"(^page\.stats\.|^page\.era_line\.|\.sections\.\d+\.(label|short)$|\.presets\.\d+\.label$|"
                   r"^band\.instruments\.[^.]+\.(name|group|range_text)$|\.cues\.\d+\.title$|\.quiz\.label$|"
                   r"^meanwhile_lanes\.|hear_label$|play_label$|go_label$|^demos\.[^.]+\.pair\.\d+\.label$|"
                   r"\.real\.label$|^bridges\.\d+\.kicker$|^page\.kicker$|span_text$|^glossary\.\d+\.term$)")


def hint(key, val):
    if LABEL.search(key):
        return "label"
    if "[[" in val:
        return "fact"
    return None


TOKEN_ONLY = re.compile(r"^\{\{(demo|hear|visual|ask|choose)\b[^|{}]*\}\}$")


def text_blocks(slug):
    p = CONTENT / slug / "text.md"
    if not p.exists():
        return {}
    text = re.sub(r"<!--.*?-->", "", p.read_text(), flags=re.S)
    out, cur, paras, buf = {}, None, {}, []

    def flush():
        if cur is not None and buf:
            paras.setdefault(cur, []).append("\n".join(buf).strip())
        buf.clear()
    for line in text.splitlines():
        if line.startswith("@@ "):
            flush()
            cur = line[3:].strip()
            paras.setdefault(cur, [])
        elif not line.strip():
            flush()
        elif cur is not None:
            buf.append(line)
    flush()
    for b, ps in paras.items():
        for n, para in enumerate(ps):
            # skip a paragraph with nothing to translate: a bare token ({{demo x}}), or only citations and image ids;
            # a token's head (kind, track, times) is not text, but its captions after "|" are
            if TOKEN_ONLY.match(para) or not has_words(re.sub(r"\{\{\w+[^|}]*|\[\[[^\]]*\]\]|img:[\w-]+", "", para)):
                continue
            out[f"text.{b}.{n}"] = para
    return out


def main(argv):
    dst = COURSE / (argv[argv.index("--out") + 1] if "--out" in argv else "i18n/en.json")
    course = json.loads((CONTENT / "course.json").read_text())
    res = {"_about": {
        "what": "Every string a reader sees in the course content (14 chapters and the course index), English, keyed.",
        "keys": "Keep every key. Return es.json with the same keys and the Spanish text as values.",
        "markup": ("Keep as written: {{...}} token syntax and everything in it before the first '|' (track ids, times, "
                   "demo names, visual kinds); translate the text after each '|'. Keep [[source-id]] citations, "
                   "img:<id> references, HTML tags and entities, **bold** and *italic* markers, '### N.' heading "
                   "markers, ':::more' fold markers and '- ' list markers. Line breaks inside a paragraph may change."),
        "do_not_translate": ("Titles of works, names of people, bands, labels and catalogue/matrix numbers, licence "
                             "strings, quoted documents and source titles (sources.* keys are citation texts: keep "
                             "titles and publishers, translate only connecting words such as 'accessed')."),
        "made": "course/scripts/extract-en.py",
    }}
    cj = {}
    walk({k: v for k, v in course.items()}, [], cj)
    res["course"] = cj
    n = 0
    for c in course["chapters"]:
        slug = c["slug"]
        d = {}
        d.update(text_blocks(slug))
        walk(json.loads((CONTENT / slug / "chapter.json").read_text()), [], d)
        res[slug] = d
        n += len(d)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    # one file per chapter (and the index) with per-key hints for the translator: "label" where the text must fit a
    # short slot (tabs, chips, buttons, form-bar labels, era-line ticks), "fact" where it carries a citation
    per = dst.parent / "en"
    per.mkdir(exist_ok=True)
    for slug, d in res.items():
        if slug == "_about":
            continue
        (per / f"{slug}.en.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
        hints = {k: h for k, v in d.items() if (h := hint(k, v))}
        (per / f"{slug}.hints.json").write_text(json.dumps(hints, ensure_ascii=False, indent=1) + "\n")
    (per / "_about.json").write_text(json.dumps(res["_about"], ensure_ascii=False, indent=1) + "\n")
    words = sum(len(re.findall(r"[A-Za-z']+", v)) for s, d in res.items() if s != "_about" for v in d.values())
    print(f"wrote {dst.relative_to(COURSE)}: {n + len(cj)} strings, about {words} words")


if __name__ == "__main__":
    main(sys.argv[1:])

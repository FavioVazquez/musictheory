"""Q-I18N (director 2026-11-28: an English and a Spanish version of every published page).

Data (no build needed):
  - every English key (scripts/extract-en.py walk of the content; i18n/ui-en.json) has a non-empty Spanish value in
    i18n/es/ (<slug>.es.json, course.es.json, ui-es.json);
  - a translated value keeps the English one's hear/visual/demo token heads (kind, track, times, demo names), its
    [[citations]] and img: ids, and its {placeholders}.
Built pages (OUT, the English tree, published at /listen/; OUT_ES, the Spanish tree, at /es/listen/, release 04602ab):
  - every English page has a Spanish twin, and each language's picker links to the other's twin (same page, the hash
    kept), with <html lang>, hreflang alternates (en, es, x-default) and og:locale;
  - no English left in a Spanish page's visible text: a sentence-like run of common English words (the, and, of, with,
    to, is ...) outside names and titles. Allowed: the text of the chapter's titles, names, credits and quotations as
    listed in the English source (anything that is a key's English value AND its Spanish value, i.e. kept by rule).
Usage: check-i18n.py OUT OUT_ES | check-i18n.py --data-only    Exit 1 on any finding.
"""
import html
import posixpath
from html.parser import HTMLParser
import json
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(COURSE / "src"))
from course import i18n  # noqa: E402

HEAD = re.compile(r"\{\{((?:hear|visual|demo)\b[^|}]*)")
CITE = re.compile(r"\[\[[^\]]*\]\]")
IMG = re.compile(r"img:[\w-]+")
PITCH = re.compile(r"(?<![\w/])[A-G][♭♯#b]?-?\d(?!\w)")                     # a letter pitch with its octave (G3, B♭3)
PRANGE = re.compile(r"(?<![\w/])[A-G][♭♯#b]?\d\s*(?:-|–|a|hasta)\s*[A-G][♭♯#b]?\d(?!\w)|\bhasta\s+[A-G][♭♯#b]?\d(?!\w)")
PH = re.compile(r"\{[a-z_]+\}")
EN_WORDS = {"the", "and", "of", "with", "to", "is", "are", "was", "were", "this", "that", "it", "in", "on", "for",
            "from", "by", "at", "as", "an", "be", "has", "have", "its", "his", "her", "their", "which", "when", "where",
            "what", "listen", "hear", "play", "plays", "played", "one", "two", "three", "you", "your"}


def data_findings():
    out = []
    course = json.loads((COURSE / "content" / "course.json").read_text())
    names = ["course"] + [c["slug"] for c in course["chapters"]]
    for name in names:
        if name == "course":
            en = i18n.walk(course)
        else:
            en = {**i18n.text_keys((COURSE / "content" / name / "text.md").read_text()),
                  **i18n.walk(json.loads((COURSE / "content" / name / "chapter.json").read_text()))}
        es = i18n.load("es", name)
        for k, v in en.items():
            t = es.get(k)
            if not t:
                out.append(f"{name}: {k}: no Spanish")
                continue
            for what, rx in (("token heads", HEAD), ("citations", CITE), ("images", IMG)):
                # a wave mark's label (@5.3:band_in) is text and is translated; its time is not
                norm = (lambda xs: sorted(re.sub(r"(@\d+(?:\.\d+)?):\S+", r"\1", x).strip() for x in xs)) if what == "token heads" else sorted
                if norm(rx.findall(v)) != norm(rx.findall(t)):
                    out.append(f"{name}: {k}: {what} differ ({rx.findall(v)[:2]} vs {rx.findall(t)[:2]})")
            # Spanish names pitches in solfège with the octave (Sol3, Si♭3), as the kit's keyboard captions do (design
            # major on 783d462: "G3 a A6" above the kit's "Sol3 a La6" on every band card). A range always; a single
            # pitch in a range_text; chord symbols (C7, G) stay letters, so only ranges and range_text are checked
            if name != "course" and (k.endswith("range_text") and PITCH.search(t) or PRANGE.search(t)):
                out.append(f"{name}: {k}: letter pitch names in Spanish ({(PRANGE.search(t) or PITCH.search(t)).group(0)})")
    uen = i18n.load("en", "ui")
    ues = {**i18n.load_extra("es"), **i18n.load("es", "ui")}   # ui-es.extra.json: keys added after the translation, until the translator folds them in
    for k, v in uen.items():
        if not ues.get(k):
            out.append(f"ui: {k}: no Spanish")
        elif sorted(PH.findall(v)) != sorted(PH.findall(ues[k])):
            out.append(f"ui: {k}: placeholders differ ({PH.findall(v)} vs {PH.findall(ues[k])})")
        # a no-break space the English keeps before a separator ("1909 · ...": the date never ends a line alone) is
        # kept in Spanish too (i18n-es SHIP check P3: it was lost in a retyped bar.note; week 1)
        elif " ·" in v and " ·" not in ues[k]:
            out.append(f"ui: {k}: the English keeps a no-break space before '·', the Spanish does not")
    return out, len(names)


SKIP_CLASS = {"credits", "credits-wrap", "sn", "sn-m", "sn-d", "sp-notes"}   # sp-notes: a record card's source notes
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class _Text(HTMLParser):
    """the page's visible text, without scripts, styles and drawings, and without the source notes, the sources list
    and the credits table: those print SOURCES' titles, creators and licence evidence and the cited works' titles,
    which stay as written by rule (director's i18n spec: names, titles, licences and quoted documents)"""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        hide = tag in ("script", "style", "svg") or a.get("id") == "sources" or bool(SKIP_CLASS & set((a.get("class") or "").split()))
        self.skip.append((tag, hide or (bool(self.skip) and self.skip[-1][1])))

    def handle_endtag(self, tag):   # pop back to the matching open tag (an unclosed <p> or <li> must not shift the state)
        if tag in VOID or not any(t == tag for t, _ in self.skip):
            return
        while self.skip:
            if self.skip.pop()[0] == tag:
                break

    def handle_data(self, d):
        if not (self.skip and self.skip[-1][1]):
            self.out.append(d)


def visible_text(page):
    # the sources section and the credits table are whole blocks: dropped before parsing (a stray unclosed tag inside
    # them would otherwise end the skipped subtree early)
    page = re.sub(r'<section[^>]*\bid="sources".*?</section>', " ", page, flags=re.S)
    page = re.sub(r'<table[^>]*class="[^"]*\bcredits\b.*?</table>', " ", page, flags=re.S)
    page = re.sub(r'<li id="src-\d+">.*?</li>', " ", page, flags=re.S)     # the numbered sources list
    t = _Text()
    t.feed(page)
    return " ".join(t.out)


def kept_by_rule():
    """strings left in English on purpose: a key whose Spanish value equals its English (names, titles, credits)"""
    keep = set()
    course = json.loads((COURSE / "content" / "course.json").read_text())
    for c in course["chapters"]:
        es = i18n.load("es", c["slug"])
        en = {**i18n.text_keys((COURSE / "content" / c["slug"] / "text.md").read_text()),
              **i18n.walk(json.loads((COURSE / "content" / c["slug"] / "chapter.json").read_text()))}
        keep |= {v for k, v in en.items() if es.get(k) == v}
    return keep


_PERF = None


def performers_en():
    """every track performer whose Spanish differs from its English (each chapter's content against its Spanish)"""
    global _PERF
    if _PERF is None:
        _PERF = set()
        for c in json.loads((COURSE / "content" / "course.json").read_text())["chapters"]:
            en = i18n.walk(json.loads((COURSE / "content" / c["slug"] / "chapter.json").read_text()))
            es = i18n.load("es", c["slug"])
            _PERF |= {v for k, v in en.items() if k.startswith("tracks.") and k.endswith(".performer") and es.get(k) and es[k] != v}
    return _PERF


def site_path(page, root, prefix):
    return posixpath.join(prefix, page.relative_to(root).as_posix())


def page_findings(out_dir, es_dir):
    out = []
    keep = [re.sub(r"<[^>]+>", " ", html.unescape(k)) for k in kept_by_rule()]
    en_pages = sorted(p for p in out_dir.glob("*/index.html") if not p.parent.name.startswith("zz-"))
    en_pages += sorted(out_dir.glob("reading/*/index.html"))     # "Reading music: the basics", two folders down (2026-12-01)
    en_pages.append(out_dir / "index.html")
    for p in en_pages:
        rel = p.relative_to(out_dir)
        twin = es_dir / rel
        if not twin.exists():
            out.append(f"{rel}: no Spanish twin at {es_dir.name}/{rel}")
            continue
        sites = {p: site_path(p, out_dir, "listen"), twin: site_path(twin, es_dir, "es/listen")}
        for page, lang, other in ((p, "en", twin), (twin, "es", p)):
            s = page.read_text(errors="replace")
            if not re.search(rf'<html[^>]*\blang="{lang}"', s):
                out.append(f"{sites[page]}: <html lang> is not {lang}")
            for hl in ("en", "es", "x-default"):
                if not re.search(rf'<link rel="alternate" hreflang="{hl}" href="[^"]+"', s):
                    out.append(f"{sites[page]}: no hreflang {hl} alternate")
            if f'og:locale" content="{"es_ES" if lang == "es" else "en_US"}"' not in s:
                out.append(f"{sites[page]}: og:locale missing or wrong")
            tm = re.search(r"<title>([^<]*)</title>", s)
            if tm and re.match(r"(Play|Reproduce|Escucha) ", html.unescape(tm.group(1))):
                out.append(f"{sites[page]}: <title> is a play label ({tm.group(1)[:50]!r}), not the page's title")
            olang = "es" if lang == "en" else "en"
            links = re.findall(rf'<a[^>]+hreflang="{olang}"[^>]*href="([^"]+)"|<a[^>]+href="([^"]+)"[^>]*hreflang="{olang}"', s)
            hrefs = [a or b for a, b in links]
            if not hrefs:
                out.append(f"{sites[page]}: no picker link to {olang}")
            for h in hrefs:
                tgt = posixpath.normpath(posixpath.join(posixpath.dirname(sites[page]), h.split("#")[0]))
                if h.split("#")[0].endswith("/") or not h.split("#")[0]:
                    tgt = posixpath.join(tgt, "index.html")
                if tgt != sites[other]:
                    out.append(f"{sites[page]}: picker link {h} lands on /{tgt}, not its twin /{sites[other]}")
        # a borrowed record's source line (.hear-from) names its record in the page's language: the lending chapter's
        # Spanish performer, not its English one (design minor on 783d462: "conducted by", "(violin)" on ch 6, 9, 11, 13)
        for fr in re.findall(r'<span class="hear-from[^"]*">(.*?)</span>', twin.read_text(errors="replace"), re.S):
            frt = html.unescape(re.sub(r"<[^>]+>", "", fr))
            for en_perf in performers_en():
                if en_perf in frt:
                    out.append(f"es/listen/{rel}: borrowed record line in English: {en_perf[:60]!r}")
        # a band's chord row writes flats and sharps as signs, in both trees (design minor on 783d462: "Bb7 Eb7", ch 8, 11)
        for tree, page in (("listen", p), ("es/listen", twin)):
            dj = page.parent / "data.js"
            if dj.exists():
                m = re.search(r'"band":\{"chords":(\[[^\]]*\])', dj.read_text(errors="replace"))
                bad_ch = [c for c in json.loads(m.group(1)) if re.match(r"^[A-G][b#]", c)] if m else []
                if bad_ch:
                    out.append(f"{tree}/{rel.parent}: chord symbols with a plain b or #: {sorted(set(bad_ch))}")
        # English left in the Spanish page
        txt = visible_text(twin.read_text(errors="replace"))
        txt = re.sub(r'"[^"\n]{0,200}"|“[^”\n]{0,200}”|«[^»\n]{0,200}»', " ", txt)   # quoted titles and quotations stay as written
        for k in keep:
            if len(k) > 3:
                txt = txt.replace(k, " ")
        for sent in re.split(r"(?<=[.!?:;])\s+|\n", txt):
            w = re.findall(r"[A-Za-z']+", sent.lower())
            hits = [x for x in w if x in EN_WORDS]
            if len(w) >= 5 and len(hits) >= 3 and len(hits) / len(w) >= 0.3:
                out.append(f"es/listen/{rel}: English text: {sent.strip()[:90]!r}")
    return out, len(en_pages)


def main(argv):
    data_only = "--data-only" in argv
    args = [a for a in argv if not a.startswith("--")]
    bad, n = data_findings()
    print(f"{'ok  ' if not bad else 'FAIL'} Q-I18N data: {n} files, {len(bad)} finding(s)")
    if not data_only:
        out_dir = Path(args[0]) if args else COURSE / "out"
        es_dir = Path(args[1]) if len(args) > 1 else out_dir.parent / (out_dir.name + "-es")
        pb, m = page_findings(out_dir, es_dir)
        print(f"{'ok  ' if not pb else 'FAIL'} Q-I18N pages: {m} English pages, {len(pb)} finding(s)")
        bad += pb
    for b in bad[:200]:
        print("FAIL", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])

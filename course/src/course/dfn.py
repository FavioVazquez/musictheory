"""Hover and tap definitions in the prose (course review A7, director 2026-11-28).

A bold term in the prose (**timbre**) becomes <dfn class="gl" title="definition"><a href="../glossary/#id">timbre</a></dfn>
when the course glossary has it; the first plain use of each A-list word (chord, bar, home chord, root, movement) in a
chapter gets the same treatment, unbolded. course.js shows the definition on tap. The glossary index comes from
glossary.dfn_index(lang): {lowercased term: (id, plain definition)}.
"""
import html
import re

A_LIST = {"en": ["home chord", "home note", "chord", "bar", "root", "movement"],
          "es": ["acorde de casa", "nota de casa", "acorde", "compás", "fundamental", "movimiento"]}
# the score words a first-timer meets with no help in chapters 1-13 (director 2026-12-01, the course lane's survey): the
# first use of each in a chapter's prose links to its entry, as an A-list word does. (index key, pattern): the patterns
# keep to the musical sense where the word has an everyday one ("a flat disc", "the Clef Club", "a theme tied to a
# character", "the thread that ties the places together" stay plain). Spanish patterns come with the i18n-es wording.
A_PATTERNS = {"en": [("staff", r"(?<!long )(?<!his )[Ss]taff|[Ss]taves"), ("clef", r"[Cc]lefs?(?! Club)"), ("bar line", r"[Bb]ar[ -]lines?"),
                     ("time signature", r"[Tt]ime signatures?"), ("key signature", r"[Kk]ey signatures?"),
                     ("sharp", r"(?<=[A-G] )sharp|(?<=[A-G]-)sharp|(?<=one )sharp|[Ss]harps"),
                     ("flat", r"(?<=[A-G] )flat|(?<=[A-G]-)flat|(?<=one )flat|(?<=more )flat|[Ff]lats"),
                     ("dot", r"[Dd]otted(?= (?:rhythms?|eighths?|quarters?|halfs?|notes?|crotchets?|quavers?))"),
                     ("triplet", r"[Tt]riplets?"), ("tie", r"tied(?= across| over)|ties(?= the sixteenth)"),
                     ("slur", r"[Ss]lurs?")],
              # Spanish (i18n-es 2026-12-01, i18n/course/dfn-es-patterns-2026-12-01.md, checked on every ES chapter string):
              # "sostenido" held, "tiene sus bemoles", the Cuban clave, el tresillo 3+3+2, "ligado a un personaje" stay plain
              "es": [
                     ("pentagrama", r"[Pp]entagramas?"),
                     ("id:clef", r"[Cc]laves?(?= de (?:sol|fa|do)\b)"),
                     ("barra de compás", r"[Bb]arras? de compás"),
                     ("indicación de compás", r"[Ii]ndicaci(?:ón|ones) de compás"),
                     ("armadura", r"[Aa]rmaduras?"),
                     ("sostenido", r"(?:(?<=\bdo )|(?<=\bre )|(?<=\bmi )|(?<=\bfa )|(?<=\bsol )|(?<=\bla )|(?<=\bsi )|(?<=\bun )|(?<=\bUn ))sostenido|(?:(?<=\bdos )|(?<=\btres )|(?<=\bcuatro )|(?<=\bcinco )|(?<=\bseis )|(?<=\bsiete ))sostenidos"),
                     ("bemol", r"(?:(?<=\bdo )|(?<=\bre )|(?<=\bmi )|(?<=\bfa )|(?<=\bsol )|(?<=\bla )|(?<=\bsi )|(?<=\bun )|(?<=\bUn ))bemol|(?<!tiene )(?<!tiene sus )bemoles"),
                     ("puntillo", r"[Pp]untillos?"),
                     ("tres notas en el tiempo de dos", r"[Tt]resillos|(?<=cerca de un )tresillo"),
                     ("ligadura de prolongación", r"[Ll]igaduras? de prolongación|ligad[ao]s(?= a través)|liga(?= la semicorchea)"),
                     ("ligadura de expresión", r"[Ll]igaduras? de expresión")]}
TAG = re.compile(r"(<[^>]+>)")
# the reading regions: <main>, less the chapter's own glossary list, the sources, a record card's source notes (titles
# such as "Eine kleine Nachtmusik (1st movement)": design on 0fbce50) and the credits
KEEP_OUT = re.compile(r'(<dl class="glossary">.*?</dl>|<ol[^>]*class="[^"]*\bsources\b[^"]*"[^>]*>.*?</ol>|<ul class="sp-notes">.*?</ul>|<table class="credits">.*?</table>)', re.S)


def _regions(page):
    """[outside, inside, outside, inside, ...]: inside is the reading text in <main>"""
    a, b = page.find("<main"), page.rfind("</main>")
    if a < 0 or b < 0:
        return [page, ""]
    out, body = [page[:a]], KEEP_OUT.split(page[a:b])
    for i, x in enumerate(body):
        if i % 2:
            out[-1] += x
        else:
            out += [x, ""]
    out[-1] += page[b:]
    return out
SKIP_IN = ("a", "dfn", "button", "summary", "h1", "h2", "h3", "h4", "script", "style", "svg", "figcaption", "code")


def _variants(term):
    t = term.lower().strip()
    out = [t]
    if t.endswith("s"):
        out.append(t[:-1])
    if t.endswith("es"):
        out.append(t[:-2])
    return out


def _dfn(word, entry, href):
    gid, plain = entry
    return (f'<dfn class="gl" title="{html.escape(plain, quote=True)}" data-gl="{gid}">'
            f'<a href="{href}#{gid}">{word}</a></dfn>')


def apply(page, index, href="../glossary/", lang="en"):
    """page: the chapter's HTML; index: glossary.dfn_index(lang). Returns (page, n_bold, n_first)."""
    index = dict(index)
    for k, v in list(index.items()):     # "major and minor": each side names the entry too
        for sep in (" and ", " y "):
            if sep in k:
                for part in k.split(sep):
                    index.setdefault(part.strip(), v)
    def look(word):
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", word))
        for v in _variants(plain):
            if v in index:
                return index[v]
        return None
    n_b = 0

    def bold(m):
        nonlocal n_b
        e = look(m.group(1))
        if not e:
            return m.group(0)
        n_b += 1
        return _dfn(m.group(1), e, href)
    # only in the reading text (_regions)
    parts = _regions(page)
    for i in range(1, len(parts), 2):
        parts[i] = re.sub(r"<strong>([^<]{2,60})</strong>", bold, parts[i])
    page = "".join(parts)
    # the first plain use of each A-list word in the chapter's prose, outside links, buttons and headings
    n_f = 0
    # A-list words match in any case; the score-word patterns are case-sensitive (their note-letter lookbehinds) and may
    # follow a hyphen ("E-flat")
    # (the score words first, so "bar line" is linked whole before the A-list's "bar" looks)
    for word, rx in ([(w, re.compile(rf"(?<!\w)({p})(?![\w-])")) for w, p in A_PATTERNS.get(lang, [])]
                     + [(w, re.compile(rf"(?<![\w-])({re.escape(w)})(?![\w-])", re.I)) for w in A_LIST.get(lang, [])]):
        if word.startswith("id:"):      # "id:clef": by id; an id that lost every key to another term (ES "clave", the
            # Cuban rhythm) still links, from the glossary itself (i18n-es 98b61dd: no ES page had a pattern-made clef link)
            e = next((v for v in index.values() if v[0] == word[3:]), None)
            if e is None:
                from . import glossary as _g
                e = next(((t["id"], t["plain"]) for t in _g.terms(lang) if t["id"] == word[3:]), None)
        else:
            e = index.get(word)
        if not e or f'data-gl="{e[0]}"' in page:
            continue
        parts = _regions(page)
        done = False
        for i in range(1, len(parts), 2):
            if done:
                break
            toks, stack = TAG.split(parts[i]), []
            for j, tk in enumerate(toks):
                if tk.startswith("<"):
                    m = re.match(r"<(/?)(\w+)", tk)
                    if m and m.group(2).lower() in SKIP_IN and not tk.endswith("/>"):
                        if m.group(1):
                            if stack and stack[-1] == m.group(2).lower():
                                stack.pop()
                        else:
                            stack.append(m.group(2).lower())
                    continue
                if stack or "{{" in tk:
                    continue
                mm = rx.search(tk)
                if mm:
                    toks[j] = tk[:mm.start()] + _dfn(mm.group(1), e, href) + tk[mm.end():]
                    done = True
                    n_f += 1
                    break
            parts[i] = "".join(toks)
        page = "".join(parts)
    return page, n_b, n_f

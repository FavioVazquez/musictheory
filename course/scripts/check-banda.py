"""Q-BANDA (course review Band A, director 2026-11-28): the newcomer's way through the page, checked on built trees.

Per chapter, in each tree given (English, Spanish):
  - every synced score's guide spec says what kind of score it is (score_kind piano|ensemble: the kit's legend, A1),
    and an ensemble score names its staves if it has more than one (score.staves, A15);
  - "strains" labels the form row only on marches, rags and tangos: tracks whose own sections or cues name strains
    (A2; the kit says "Sections" otherwise);
  - every chord in a band explorer's grid has its job (home, away, ...), words like "Whole-tone" excepted (A4);
  - no main-layer question or note asks the reader to look at a staff (A5): "staff" only inside the parenthesis for
    readers ("If you read music, ...");
  - the hero shows where the chapter sits: a row of 14 dots, this one lit, read out as "5th of 14 chapters", links the chapters before and after, and lists three
    things it teaches you to hear (orientation);
  - every bold term in the prose is a <dfn> with a definition (A7), once DFN=1 is set.
The hub: the "About this course" block, the "start here" line, the chapters in order (A8).
Q-DOORS: every course page (hub, chapters, glossary) lists the same doors in its bar and Menu sheet, in both trees.
Q-NAVTITLE (director 2026-11-29, the ES reading preview's "Lección 2: Names for the notes"): on every Reading music page
each prev/next label names the linked lesson by that page's own title (its h1), in the page's language.
Q-RAWMD (course review on the reading preview, 2026-11-29): no page shows raw Markdown link syntax ("[text](href)") in its
text.
Q-GLIN (design on 9d0ddd3): every glossary entry but the site's own words ("... (on this site)") says where the course
uses it ("In chapter ...").
Q-SCOREJS (release 2026-11-29): every score a chapter's data names is the shipped .svg.js wrapper (a plain -score.svg
does not ship; the kit fetched it first, a 404, then fell back), and every score reference, ../ included, resolves to a
shipped file (give the Spanish tree in the site layout, es/listen beside listen, as release exports it).
Usage: check-banda.py OUT [OUT_ES]     exit 1 on any finding
"""
import json
import os
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
EMPHASIS = {"one", "two", "three", "four", "or", "and", "uno", "dos", "tres", "cuatro", "o", "y", "no number", "sin número"}   # counting emphasis; figured-bass labels
STRAIN_RX = re.compile(r"\bstrains?\b|\bsecci[oó]n(es)?\b", re.I)


def read_ch(dj):
    return json.loads(dj.read_text().split("\n", 1)[0].removeprefix("window.CH=").rstrip(";"))


def strain_tracks():
    """track ids whose own (English) sections, cues or quiz name strains"""
    out = set()
    for cj in (COURSE / "content").glob("*/chapter.json"):
        if cj.parent.name.startswith(("zz", "_")):
            continue
        for t in json.loads(cj.read_text()).get("tracks", []):
            blob = json.dumps([s["label"] for s in t.get("sections", [])] + [c.get("text", "") + c.get("title", "") for c in t.get("cues", [])] + [t.get("quiz", "")])
            if re.search(r"\bstrains?\b", blob, re.I):
                out.add((cj.parent.name, t["id"]))
    return out


def chapter_findings(tree, lang):
    out = []
    strains = strain_tracks()
    for page in sorted(tree.glob("*/index.html")):
        slug = page.parent.name
        if slug.startswith(("zz-", "reading")) or slug == "glossary":   # a Reading music lesson has its own rules (check-reading.py)
            continue
        html = page.read_text(errors="replace")
        sd = page.parent / "specs"
        for g in sorted(sd.glob("guide-*.json")) if sd.exists() else []:
            sp = json.loads(g.read_text())
            if sp.get("score"):
                k = sp.get("score_kind") or sp["score"].get("kind")
                if k not in ("piano", "ensemble"):
                    out.append(f"{lang} {slug}: {sp['id']}: synced score without score_kind (A1)")
                elif k == "ensemble" and not sp["score"].get("staves"):
                    out.append(f"{lang} {slug}: {sp['id']}: ensemble score without staff names (A15)")
            fl = sp.get("form_label")
            if fl == "strains" and (slug, sp["id"]) not in strains:
                out.append(f"{lang} {slug}: {sp['id']}: form row says strains, but the track never names a strain (A2)")
            if fl and fl != "strains" and STRAIN_RX.search(fl):
                out.append(f"{lang} {slug}: {sp['id']}: form_label {fl!r} as text (use the code \"strains\")")
            for a in sp.get("annotations", []):
                for f in ("html", "ask_html"):
                    v = re.sub(r"\((?:If you read music|Si lees música)[^)]*\)", "", a.get(f) or "")
                    if re.search(r"\b(staff|staves|pentagrama)\b", v, re.I):
                        out.append(f"{lang} {slug}: {sp['id']}: a main-layer note asks for a staff: {v[:70]!r} (A5)")
        ex = sd / "explorer.json"
        if ex.exists():
            e = json.loads(ex.read_text())
            for c in e.get("ensemble_demo", {}).get("chords", []):
                if re.match(r"^[A-G][♭♯#b]?(?:m|maj|dim|aug|sus|\d|/|\s|$)", c["label"]) and not c.get("job"):   # a chord symbol, not a word ("Black keys")
                    out.append(f"{lang} {slug}: chord {c['label']} at {c['t_ms']} ms without its job (A4)")
                    break
        dots = re.search(r'<span class="ch-dots" role="img" aria-label="([^"]+)">(.*?)</span>', html)
        if not dots or dots.group(2).count("<i") != 14 or dots.group(2).count('class="on"') != 1 or not re.search(r"\d", dots.group(1)):
            out.append(f"{lang} {slug}: hero has no row of 14 chapter dots with this one lit and a spoken label")
        if 'class="ch-pn"' not in html:
            out.append(f"{lang} {slug}: no links to the chapters before and after")
        n_learn = len(re.findall(r"<li>", (re.search(r'<div class="ch-learn">(.*?)</div>', html, re.S) or [None, ""])[1]))
        if n_learn != 3:
            out.append(f"{lang} {slug}: {n_learn} outcomes under 'learn to hear' (3 wanted)")
        if os.environ.get("DFN") == "1":
            # a term is a bold word or two of letters; counting emphasis ("one", "two") and notation figures are not
            bare = [b for b in re.findall(r"<strong>([^<]{2,40})</strong>", re.sub(r'<dl class="glossary">.*?</dl>', "", html, flags=re.S))
                    if re.fullmatch(r"[^\W\d_]+(?:[\s-][^\W\d_]+)?", b.strip()) and b.strip().lower() not in EMPHASIS]
            if bare:
                out.append(f"{lang} {slug}: {len(bare)} bold term(s) without <dfn>: {bare[:3]} (A7)")
    hub = (tree / "index.html").read_text(errors="replace")
    # on a phone the chapters in order come right after the way in, before the About block (design on ff5f2e6: the list
    # sat about 1,100 px down at 390, after all of About)
    if 'class="ix-order"' in hub and 'class="about"' in hub and hub.index('class="ix-order"') > hub.index('class="about"'):
        out.append(f"{lang} hub: the chapters in order come after the About block (A8: near the top)")
    for need, what in (('class="about"', "the About this course block"), ('class="door-start"', "the start-here line"),
                       ('class="ix-order"', "the chapters in order")):
        if need not in hub:
            out.append(f"{lang} hub: no {what} (A8)")
    return out


def navtitle_findings(tree, lang):
    import html as _h
    import posixpath
    plain = lambda x: re.sub(r"\s+", " ", _h.unescape(re.sub(r"<[^>]+>", "", x))).strip()
    out = []
    for page in sorted(tree.glob("reading-*/index.html")):
        s = page.read_text(errors="replace")
        for nav in re.findall(r'<nav class="(?:ch-pn|wide next-ch)[^"]*".*?</nav>', s, re.S):
            for href, inner in re.findall(r'<a[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', nav, re.S):
                tgt = (page.parent / href).resolve()
                if not tgt.exists() or not tgt.parent.name.startswith("reading-"):
                    continue
                h1 = re.search(r'<h1[^>]*id="ch-title"[^>]*>(.*?)</h1>', tgt.read_text(errors="replace"), re.S)
                label = plain(re.sub(r"<small[^>]*>.*?</small>", "", inner, flags=re.S))
                if h1 and plain(h1.group(1)) not in label:
                    out.append(f"{lang} {page.parent.name}: nav label {label[:60]!r} does not carry {tgt.parent.name}'s title {plain(h1.group(1))[:50]!r} (Q-NAVTITLE)")
    return out


def rawmd_findings(tree, lang):
    out = []
    for page in sorted(tree.glob("*/index.html")):
        t = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", page.read_text(errors="replace"), flags=re.S)
        t = re.sub(r"<[^>]+>", " ", t)
        hits = re.findall(r"(?<!!)\[[^\[\]\n]{1,80}\]\([^()\s]{1,200}\)", t)
        if hits:
            out.append(f"{lang} {page.parent.name}: raw Markdown link(s) {hits[:2]} (Q-RAWMD)")
    return out


def glin_findings(tree, lang):
    g = tree / "glossary" / "index.html"
    if not g.exists():
        return [f"{lang}: no glossary page"]
    site = {a["id"] for a in json.loads((COURSE / "content" / "glossary.json").read_text())["additions"] if "(on this site)" in a["term"]}
    no = [m.group(2) for m in re.finditer(r'<dt id="([^"]+)">([^<]+)</dt>\s*<dd>(.*?)</dd>', g.read_text(), re.S)
          if m.group(1) not in site and 'class="gl-in"' not in m.group(3)]
    return [f"{lang} glossary: {len(no)} entries say no chapter: {no[:6]} (Q-GLIN)"] if no else []


def scorejs_findings(tree, lang):
    out = []
    for dj in sorted(tree.glob("*/data.js")) + sorted(tree.glob("*/specs/*.json")):
        ch = dj.parent if dj.name == "data.js" else dj.parent.parent
        for src in re.findall(r'"svg":\s*"([^"]*score[^"]*)"', dj.read_text(errors="replace")):
            if not src.endswith(".svg.js"):
                out.append(f"{lang} {dj.relative_to(tree)}: score {src!r} is not the .svg.js wrapper (Q-SCOREJS)")
            elif not os.path.isfile(os.path.normpath(os.path.join(ch, src))):   # a Spanish page's ../../../listen/...: give the site layout's es/listen
                out.append(f"{lang} {dj.relative_to(tree)}: score {src!r} does not resolve to a shipped file (Q-SCOREJS)")
    return out


DOORS = ["/listen/index.html", "/explore/", "/experiment/", "/listen/glossary/"]


def door_findings(tree, lang, prefix):
    """Q-DOORS (director 2026-11-28, after the glossary page missed its door): every course page's header bar and Menu
    sheet list the same doors, resolved to the same site paths, in both languages"""
    import posixpath
    out = []
    pages = [tree / "index.html"] + sorted(tree.glob("*/index.html"))
    for page in pages:
        rel = page.relative_to(tree).as_posix()
        here = posixpath.join(prefix, rel)
        html = page.read_text(errors="replace")
        for where, rx in (("bar", r'<nav class="doors-nav".*?</nav>'), ("menu", r'<div class="menu-sheet".*?<nav[^>]*>.*?</nav>')):
            m = re.search(rx, html, re.S)
            if not m:
                out.append(f"{lang} {rel}: no {where} doors")
                continue
            got = [posixpath.normpath(posixpath.join(posixpath.dirname(here), h)) + ("/" if h.endswith("/") else "")
                   for h in re.findall(r'<a[^>]*href="([^"]+)"', m.group(0))]
            got = [g.replace("/es/listen/", "/listen/").replace("/es/explore/", "/explore/").replace("/es/experiment/", "/experiment/") for g in got]
            want = DOORS + (["/listen/reading/"] if (os.environ["COURSE_READING"] == "1" if os.environ.get("COURSE_READING") in ("0", "1") else json.loads((COURSE / "content" / "course.json").read_text()).get("reading")) else [])   # the Reading music door while the track ships
            if got != want:
                out.append(f"{lang} {rel}: {where} doors {got} (want {want})")
    return out


def main(argv):
    trees = [(Path(a), lang) for a, lang in zip(argv, ("en", "es"))]
    bad = []
    for tree, lang in trees:
        bad += chapter_findings(tree, lang)
        bad += scorejs_findings(tree, lang)
        bad += glin_findings(tree, lang)
        bad += rawmd_findings(tree, lang)
        bad += navtitle_findings(tree, lang)
        bad += door_findings(tree, lang, "/listen" if lang == "en" else "/es/listen")
    print(f"{'ok  ' if not bad else 'FAIL'} Q-BANDA: {len(trees)} tree(s), {len(bad)} finding(s)")
    for b in bad[:80]:
        print("FAIL", b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])

"""The Reading music track: an optional companion to Listen (/listen/reading/ and /listen/reading-<n>-<slug>/).

Content (reading lane): content/reading/reading.json (the track: landing fields, lesson order, "ship" list, "ui"
strings), content/reading/text.md (landing blocks), content/reading/<n>-<slug>/{lesson.json, text.md}
(handoff/plans/reading-music-WRITER-BRIEF.md). Templates: content/_template/lesson.html (chapter.html with the cover
replaced by <!--LESSON_HEAD-->) and content/_template/reading.html (the landing page).

Route A (course lane, 2026-11-29): each shipped lesson is built AS a chapter at depth 1, so every path, token,
citation, credit, data.js, es-share rule and check works as for a chapter. This module turns lesson.json + text.md
into chapter-shaped content under work/reading-content/reading-<n>-<slug>/ and runs the chapter build on it with
COURSE_CONTENT pointing there (hooks H1-H5 in build.py / page.py: content dir, data["nav"], optional meanwhile,
data["template"], token hooks). Then it writes the lesson head into each page and builds the landing page.

    python -m course.reading            # builds into $COURSE_OUT (default out/), language $COURSE_LANG
    reading.build_track(out, lang)      # what build.py --index calls when course.json has "reading": true

Only lessons named in reading.json "ship" are built: an unfinished or held lesson (e.g. Chopin waiting for the
owner's ear) is simply not listed, so no page, link or landing entry exists for it.
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]
CONTENT = COURSE / "content" / "reading"
TEMPLATES = COURSE / "content" / "_template"
GEN = COURSE / "work" / "reading-content"
PREFIX = "reading-"          # lesson slugs on the site: reading-1-the-staff, ...

# blocks the chapter page knows, by the reading names (TEACHING rule 8 and 13, adapted)
RENAME = {"read-aloud": "think-aloud", "now-you-can-read": "now-you-can-hear"}
PRACTICE = re.compile(r"\{\{practice\s+(find|name|tap|read)\s+([^\s|}]+)((?:\s+[^\s|}]+)*)\s*\|([^}]*)\}\}")
SPAN = re.compile(r"^(?:bars:)?\d+(?:\.\d+)?-\d+(?:\.\d+)?$")


def esc(s):
    return html.escape(str(s), quote=True)


def track(lang=None):
    """reading.json as the build uses it. Held lessons (reading.json "held": e.g. Chopin, waiting for the owner's ear)
    are built only with READING_PREVIEW=1 (a preview build for design and course-review). As soon as any held lesson is
    shipped (listed in "ship", or previewed), the page takes the "with_held" fields (description, promise, intro_block),
    so turning the held lessons on is a data change only: add their slugs to "ship"."""
    tr = json.loads((CONTENT / "reading.json").read_text())
    if lang and lang != "en":       # translate first (keys follow reading.json's paths), then merge the variant
        from . import i18n
        en = tr
        tr = i18n.localize(tr, i18n.load(lang, "reading"))
        # slugs are never translated: a translation file that carries them by position (ship.0 ...) would drop or
        # shift a lesson when one is inserted (lesson 0, 2026-12-01: the ES build lost it), so the lists stay English
        for k in ("lessons", "ship", "held"):
            if k in en:
                tr[k] = en[k]
    ship = list(tr.get("ship", []))
    if os.environ.get("READING_PREVIEW") == "1":
        ship += [s for s in tr.get("held", []) if s not in ship]
    tr["ship"] = ship
    if any(s in ship for s in tr.get("held", [])) and tr.get("with_held"):
        tr["page"] = {**tr["page"], **tr["with_held"]}
    return tr


def lesson_dirs(tr=None):
    """the shipped lessons, in order: [(n, slug, dir)]"""
    tr = tr or track()
    ship = set(tr.get("ship", []))
    out = []
    for item in tr["lessons"]:
        if item["slug"] in ship and (CONTENT / item["slug"] / "lesson.json").exists():
            out.append((item["n"], item["slug"], CONTENT / item["slug"]))
    return out


def numbered(items):
    """how many lessons count in "Lesson n of m": lesson 0 (Start here) comes before lesson 1 and is not counted"""
    return sum(1 for n, _, _ in items if n)


def blocks_of(text):
    out, cur, name = {}, [], None
    for line in text.splitlines():
        m = re.match(r"^@@ (\S+)\s*$", line)
        if m:
            if name is not None:
                out[name] = "\n".join(cur).strip("\n")
            name, cur = m.group(1), []
        elif name is not None:
            cur.append(line)
    if name is not None:
        out[name] = "\n".join(cur).strip("\n")
    return out


def practice_tokens(body, ui):
    """{{practice ...}} rounds as the course's own tokens, until studio's note features carry them natively:
       read TRACK SPAN | question | opt* | opt | feedback   -> choose (silent), then a hear button to check by ear
       find|name|tap TRACK SPAN | prompt | answer            -> a hear button, then ask with the answer hidden"""
    def one(m):
        kind, ref, rest = m.group(1), m.group(2), [p.strip() for p in m.group(4).split("|")]
        spans = [a for a in m.group(3).split() if SPAN.match(a)]
        if not spans:
            raise SystemExit(f"practice round without a time span: {m.group(0)[:80]}")
        span = spans[0]
        if kind == "read":
            if len(rest) < 3:
                raise SystemExit(f"practice read needs a question, options and feedback: {m.group(0)[:80]}")
            return (f"{{{{choose {' | '.join(rest)}}}}}\n\n"
                    f"{{{{hear {ref} {span} | {ui.get('practice_hear_check', 'Now hear it')}}}}}")
        if len(rest) < 2:
            raise SystemExit(f"practice {kind} needs a prompt and an answer: {m.group(0)[:80]}")
        return (f"{{{{hear {ref} {span} | {ui.get('practice_hear', 'Play it')}}}}}\n\n"
                f"{{{{ask {rest[0]} | {rest[1]}}}}}")
    return PRACTICE.sub(one, body)


def chapter_text(text, ui, basics_line=""):
    """text.md in the chapter dialect: reading blocks renamed, practice appended to the closing block. basics_line: the
    pointer to "Reading music: the basics" (course lane, 2026-12-01), added to the closing block while that page ships,
    so the lessons' own text never has to change for it"""
    b = blocks_of(text)
    if basics_line and "now-you-can-read" in b:
        b["now-you-can-read"] = b["now-you-can-read"].rstrip() + "\n\n" + basics_line
    if "practice" in b:
        head = ui.get("practice_heading", "Practice")
        close = b.get("now-you-can-read", "")
        b["now-you-can-read"] = close + f"\n\n### {head}\n\n" + practice_tokens(b.pop("practice"), ui)
    lines = []
    for k, v in b.items():
        lines.append(f"@@ {RENAME.get(k, k)}")
        lines.append(v)
        lines.append("")
    if "listen-intro" not in b:
        lines += ["@@ listen-intro", ui.get("listen_intro", "The pieces of this lesson, whole, with the score lit as they play."), ""]
    return "\n".join(lines)


def chapter_data(les, n, slug, nav, ui, total):
    pg = dict(les["page"])
    pg.setdefault("kicker", ui.get("kicker", "Reading music · Lesson {n}").replace("{n}", str(n)))
    pg.setdefault("story_heading", ui.get("story_heading", "The lesson"))
    pg.setdefault("listen_heading", ui.get("listen_heading", "The pieces, whole"))
    pg.setdefault("think_heading", ui.get("think_heading", "Read along"))
    pg.setdefault("close_heading", ui.get("close_heading", "Now you can read"))
    pg.setdefault("deeper_heading", ui.get("deeper_heading", "Deeper"))
    tracks = []
    for t in les.get("tracks", []):
        t = {k: v for k, v in t.items() if k != "render_pending"}
        feats = t.pop("features", None)
        if feats is not None:   # studio 867cb67: ListeningGuide spec "reading": {names, tap: record|render, slow}
            t["reading"] = {"names": "names" in feats, "slow": "slow" in feats,
                            **({"tap": "render" if t.get("render") else "record"} if "tap" in feats else {})}
            if "tap" in feats:   # studio 35d79d7: the reading legend ("Read along." ... "tap a note to hear it"), only
                t["legend"] = "read"   # where a tap sounds the note (without tap, a tap seeks: the listening legend)
        q = t.get("quiz") or {}
        if q.get("type") == "tapalong":     # studio's spec (2026-11-29): {"kind": "tap_along", "staff", "bars": [a, b]}
            a, _, b = str(q["bars"]).partition("-")
            t["quiz"] = {**{k: v for k, v in q.items() if k not in ("type", "bars")},
                         "kind": "tap_along", "bars": [int(a), int(b or a)]}
        t.setdefault("sections", [])
        t.setdefault("cues", [])
        tracks.append(t)
    data = {
        "id": PREFIX + slug, "number": les.get("number", f"R{n}"), "template": "lesson.html",
        "page": pg, "tracks": tracks, "demos": les.get("demos", []), "deeper": les.get("deeper", []),
        "glossary": les.get("glossary", []), "sources": les.get("sources", []), "nav": nav,
        "reading": {"n": n, "of": total, "slug": slug},
    }
    return data


def _nav(items, i, ui, lang="en"):
    """prev/next for lesson i: the landing page before lesson 1; nothing after the last. The other lessons' titles in
    the page's language (i18n-es on readtest2: "Lección 2: Names for the notes" kept the English title)"""
    lab = ui.get("lesson_link", "Lesson {n}: {title}")
    plain = lambda t: re.sub(r"<[^>]+>", "", t)

    def link(j):
        n, slug, d = items[j]
        les = json.loads((d / "lesson.json").read_text())
        if lang and lang != "en":
            from . import i18n
            les = i18n.localize(les, i18n.load(lang, PREFIX + slug))
        title = les["page"]["title"]
        return {"href": f"../{PREFIX}{slug}/index.html", "label": lab.replace("{n}", str(n)).replace("{title}", plain(title))}
    nav = {"prev": {"href": "../reading/index.html", "label": ui.get("all_lessons", "All lessons")} if i == 0 else link(i - 1),
           "aria": ui.get("nav_aria", "The lessons before and after this one")}
    if i + 1 < len(items):
        nav["next"] = link(i + 1)
    return nav


def lesson_head(les, n, total, ui):
    pg = les["page"]
    kick = ui.get("lesson_of", "Reading music · Lesson {n} of {m}").replace("{n}", str(n)).replace("{m}", str(total))
    if n == 0 and ui.get("lesson_zero"):   # lesson 0, the first look at a page (owner 2026-12-01): "Start here"
        kick = ui["lesson_zero"]
    back = ui.get("all_lessons", "All lessons")
    return (f'<header class="rd-lesson-head wide" aria-labelledby="ch-title">'
            f'<p class="eyebrow mono"><a href="../reading/index.html">{esc(back)}</a> · {esc(kick)}</p>'
            f'<h1 id="ch-title" class="rd-title">{pg["title"]}</h1>'
            f'<p class="rd-promise">{esc(pg.get("promise", ""))}</p></header>')


SRC_LINK = re.compile(r"(\.\./(?:\.\./)?)([\w-]+)/text\.md(#[\w-]+)?")


def site_links(text):
    """Links in a lesson's text.md are written source-relative, so they also open in the repository view:
    ../4-keys/text.md (another lesson) and ../../how-to-listen/text.md (a chapter). On the site (Route A depth) they
    become ../reading-4-keys/index.html and ../how-to-listen/index.html (release, 2026-11-29). A translation that
    still carries a page link keeps it: those already work on the site."""
    def page(m):
        up, slug, anchor = m.group(1), m.group(2), m.group(3) or ""
        if up == "../" and (CONTENT / slug / "lesson.json").exists():
            return f"../{PREFIX}{slug}/index.html{anchor}"
        if up == "../" and slug == "basics" and (CONTENT / slug / "page.json").exists():
            return f"../reading/basics/index.html{anchor}"     # basics.SLUG, as reading's basics_line links it
        if up == "../../" and (COURSE / "content" / slug / "text.md").exists():
            return f"../{slug}/index.html{anchor}"
        raise SystemExit(f"link {m.group(0)!r}: no lesson or chapter of that name")
    return SRC_LINK.sub(page, text)


DRILLS = re.compile(r"\{\{drills\s+([^|}]+)((?:\|[^|}]*)+)\}\}")


def practice_built():
    """the practice tool is in this build (as basics.practice_on, read from the modules the lesson pages copy): asked
    for (PRACTICE=1) and studio's practice.js in the module package"""
    mods = Path(os.environ.get("STUDIO_MODULES", COURSE / "work" / "modules" / "studio-modules"))
    return os.environ.get("PRACTICE") == "1" and (mods / "practice.js").exists()


def lesson_drills(text, on):
    """{{drills LEAD | ID text | ID text ...}} in a lesson (reading-music 2026-12-02, the basics page's token): with the
    practice tool in the build, LEAD and links to the basics page's panel at each level (#practice=ID); without it,
    nothing (as on the basics page: no trace of a tool the build does not have)"""
    def one(m):
        items = [x.strip() for x in m.group(2).split("|")[1:] if x.strip()]
        links = []
        for it in items:
            did, _, t = it.partition(" ")
            if not re.fullmatch(r"[a-z]+-[A-Z]\d+", did) or not t.strip():
                raise SystemExit(f"drills: bad item {it!r} in {m.group(0)[:80]}")
            links.append(f"[{t.strip()}](../reading/basics/index.html#practice={did})")
        if not links:
            raise SystemExit(f"drills needs a lead and at least one 'ID text': {m.group(0)[:80]}")
        return f"{m.group(1).strip()} " + ", ".join(links) + "." if on else ""
    return DRILLS.sub(one, text)


def generate(lang="en"):
    """work/reading-content/<site slug>/{chapter.json, text.md} for every shipped lesson; returns the site slugs"""
    tr = track(lang)
    ui = tr.get("ui", {})
    items = lesson_dirs(tr)
    if GEN.exists():
        shutil.rmtree(GEN)
    slugs = []
    from . import basics as _bs
    line = ""
    if _bs.ships(tr):    # the reading lane's words (reading.json ui basics_line, basics_link), the link the build's
        if not (ui.get("basics_line") and ui.get("basics_link")):
            raise SystemExit("reading.json ui: basics_line and basics_link are needed while the basics page ships")
        line = f'{ui["basics_line"]} [{ui["basics_link"]}](../reading/basics/index.html)'
    drills_on = _bs.ships(tr) and practice_built()     # the lessons' {{drills}} lead to the basics page's panel

    for i, (n, slug, d) in enumerate(items):
        les = json.loads((d / "lesson.json").read_text())
        text = (d / "text.md").read_text()
        left = re.compile(r"\{\{(?:hear|practice\s+\w+|visual\s+(?!highlight\b)\w+)\s[^}|]*\bbars:\d")
        if left.search(text) or re.search(r"\"t[01]?\":\s*\"(?:bar:|end)", json.dumps(les)):
            raise SystemExit(f"{slug}: bar references left; convert them to seconds first (scripts/check-reading.py --final)")
        if lang and lang != "en":
            # translate the lesson's OWN text first: its keys are text.<block>.<n> of the lesson's blocks (read-aloud,
            # now-you-can-read, practice ...); chapter_text renames and merges blocks, after which the build's own
            # localize_text could no longer find them (course-review M-R2, 2026-11-29: those blocks stayed English)
            from . import i18n
            text = i18n.localize_text(text, i18n.load(lang, PREFIX + slug))
        g = GEN / (PREFIX + slug)
        g.mkdir(parents=True)
        (g / "chapter.json").write_text(json.dumps(chapter_data(les, n, slug, _nav(items, i, ui, lang), ui, numbered(items)),
                                                   ensure_ascii=False, indent=1) + "\n")
        (g / "text.md").write_text(chapter_text(lesson_drills(site_links(text), drills_on), ui, line))
        slugs.append(PREFIX + slug)
    return slugs


def build_track(out=None, lang=None):
    """Generate, build each lesson as a chapter, put the lesson heads in, write the landing page."""
    out = Path(out or os.environ.get("COURSE_OUT") or COURSE / "out")
    lang = lang or os.environ.get("COURSE_LANG", "en")
    slugs = generate(lang)
    env = dict(os.environ, COURSE_CONTENT=str(GEN), COURSE_OUT=str(out), COURSE_LANG=lang,
               PYTHONPATH=str(COURSE / "src"))
    tr = track(lang)
    ui = tr.get("ui", {})
    items = lesson_dirs(tr)
    for (n, slug, d), site in zip(items, slugs):
        subprocess.run([sys.executable, "-m", "course.build", site], check=True, cwd=COURSE, env=env)
        page = out / site / "index.html"
        les = json.loads((d / "lesson.json").read_text())
        if lang != "en":
            from . import i18n
            les = i18n.localize(les, i18n.load(lang, site))
        s = page.read_text()
        if "<!--LESSON_HEAD-->" not in s:
            raise SystemExit(f"{page}: no <!--LESSON_HEAD--> marker (template lesson.html)")
        page.write_text(s.replace("<!--LESSON_HEAD-->", lesson_head(les, n, numbered(items), ui), 1))
    # director 2026-11-29: a held lesson (e.g. Chopin before the owner's OK) ships NO file, not even unlinked: files in
    # the export are public by URL. Remove any held lesson's folder a previous preview build left in this tree.
    for s in tr.get("held", []):
        if s not in tr["ship"]:
            stale = out / (PREFIX + s)
            if stale.exists():
                shutil.rmtree(stale)
                print(f"reading: removed held lesson {stale} (not shipped)")
    write_landing(out, lang, items)
    # "Reading music: the basics" (course lane, 2026-12-01): one reference page beside the lessons, while it ships
    from . import basics as _bs
    if _bs.ships(tr):
        print("wrote", _bs.build_page(out, lang, items))
    elif (out / _bs.SLUG).exists():      # held: no file of it in the tree (director 2026-11-29, as for held lessons)
        shutil.rmtree(out / _bs.SLUG)
        print(f"reading: removed {out / _bs.SLUG} (the basics page is not shipped)")
    return slugs


def basics_card(tr, lang):
    """the landing's card for "Reading music: the basics", above the lessons (spec section 2), while it ships"""
    from . import basics as _bs
    from .i18n import Th
    if not _bs.ships(tr):
        return ""
    return (f'<div class="m bs-card-wrap"><a class="splate rd-card bs-card" data-world="site" href="basics/index.html">'
            f'<span class="pl-k">{Th("basics.card_k", lang)}</span><span class="pl-t">{Th("basics.card_t", lang)}</span>'
            f'<span class="rd-card-d">{Th("basics.card_d", lang)}</span><span class="card-go">{Th("basics.card_go", lang)}</span></a></div>')


def write_landing(out, lang, items):
    os.environ["COURSE_LANG"] = lang
    from . import i18n
    from .build import md_blocks, md_html
    from .page import lang_bits
    tr = track(lang)
    text = (CONTENT / "text.md").read_text()
    if lang != "en":
        text = i18n.localize_text(text, i18n.load(lang, "reading"))
    ui, pg = tr.get("ui", {}), tr["page"]
    b = md_blocks(text)
    no_img = lambda *a, **k: ""
    lab = ui.get("lesson_link", "Lesson {n}: {title}")
    rows = []
    for n, slug, d in items:
        les = json.loads((d / "lesson.json").read_text())
        if lang != "en":
            les = i18n.localize(les, i18n.load(lang, PREFIX + slug))
        lp = les["page"]
        title = re.sub(r"<[^>]+>", "", lp["title"])
        # one number per item (the "Lesson N: " label; no list counter, no separate number), title and description as
        # separate block elements (films and director 2026-11-29: the number printed twice, the text ran together)
        rows.append(f'<li class="rd-item"><h3 class="rd-t"><a href="../{PREFIX}{slug}/index.html">'
                    f'{esc(lab.replace("{n}", str(n)).replace("{title}", title))}</a></h3>'
                    f'<p class="rd-p">{esc(lp.get("promise", ""))}</p></li>')
    page = i18n.fill_template((TEMPLATES / "reading.html").read_text(), lang)
    fields = dict(lang_bits("reading"), CENTRE=esc(pg.get("kicker", "")))
    for k, v in fields.items():
        page = page.replace("{{" + k + "}}", v)
    plain = re.sub(r"<[^>]+>", "", pg["title"])
    rep = {"PLAIN_TITLE": esc(plain), "DESCRIPTION": esc(pg["description"]), "HREFLANG": fields["HREFLANG"],
           # no line break at the eyebrow's dot (design gate on 0fbce50: ES "ESCUCHAR · / COMPLEMENTO OPCIONAL" at 360-390)
           "KICKER": esc(pg.get("kicker", "")).replace(" · ", "&nbsp;·&nbsp;"), "TITLE": pg["title"],
           "INTRO": md_html(b[pg.get("intro_block", "landing-intro")], no_img)[0],
           "WHY": md_html(b[pg.get("why_block", "landing-why")], no_img)[0],
           "LESSONS_HEADING": esc(ui.get("lessons_heading", "The lessons")), "LESSONS": "\n".join(rows),
           "BASICS_CARD": basics_card(tr, lang),
           "FOOTER_SOURCES": esc(ui.get("footer_sources", ""))}
    for k, v in rep.items():
        page = page.replace(f"%%{k}%%", v)
    left = re.findall(r"\{\{[A-Z_]+(?::[\w.]+)?[^}]*\}\}|%%[A-Z_]+%%", page)
    if left:
        raise SystemExit(f"reading.html: unfilled {sorted(set(left))}")
    dst = out / "reading" / "index.html"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(page)
    return dst


if __name__ == "__main__":
    if sys.argv[1:2] == ["--generate"]:
        print("\n".join(generate(os.environ.get("COURSE_LANG", "en"))))
    else:
        print("\n".join(build_track()))

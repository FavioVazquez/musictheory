"""The course's page presentation: the chapter page (content/_template/chapter.html) and the Listen index
(content/_template/index.html), in the design lane's system (design/INNER-SECTIONS.md, spec 3: the shared chrome, the
reading grid, the era worlds; §9 must-fix decisions). build.py prepares the data and media; this module turns them into
HTML. Shared site assets (fonts, papers, the line's openings) come from course/assets/site/ (prepare.py there) and are
copied to out/assets/, with their provenance in content/_assets/ASSETS.tsv."""
from __future__ import annotations

import html
import json
import math
import os
import random
import re
import shutil
from pathlib import Path

from .i18n import T, Th, esc_text, fill_template, plural, years

LANG = os.environ.get("COURSE_LANG", "en")   # the language of the chrome the build writes (i18n/ui-en.json, ui-<lang>.json)
COURSE = Path(__file__).resolve().parents[2]
WEB = COURSE / "src" / "web"
OUT = Path(os.environ.get("COURSE_OUT") or COURSE / "out")
SITE = COURSE / "assets" / "site"
CUTOFF = 1909
BAR_NOTE = T("bar.note", LANG)   # design spec 3.6: the line says what the model is before a page names it


SKY_NOTE = T("bar.note_sky", LANG)


def bar_note(href):
    """The bar's line with its last words linked to Experiment (spec 3.6)."""
    return f'{esc(BAR_NOTE)} <a href="{href}">{Th("bar.see_what_it_wrote", LANG)}</a>'
NUMBER_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()
esc = html.escape


_IN_BUILD = {}


def in_build(slug):
    """Whether a chapter belongs to this build, so pages may link to it: listed in $COURSE_CHAPTERS (comma-separated)
    when set, else its content/<slug>/chapter.json is committed (drafts in the worktree are never linked)."""
    if slug not in _IN_BUILD:
        env = os.environ.get("COURSE_CHAPTERS")
        cj = COURSE / "content" / slug / "chapter.json"
        if env:
            _IN_BUILD[slug] = slug in {x.strip() for x in env.split(",")}
        elif not cj.exists():
            _IN_BUILD[slug] = False
        else:
            import subprocess
            r = subprocess.run(["git", "ls-files", "--error-unmatch", str(cj)], cwd=COURSE, capture_output=True)
            _IN_BUILD[slug] = r.returncode == 0
    return _IN_BUILD[slug]


def check_links(out, strict=True):
    """Every link from a course page to a chapter folder must reach a chapter built in this output (out/<slug>/
    index.html). strict: fail the build; otherwise warn (a chapter built alone, before its neighbours)."""
    chapters = {c["slug"] for c in course_index()["chapters"]}
    root, bad = out.resolve(), []
    for f in [out / "index.html", *sorted(out.glob("*/index.html"))]:
        if not f.exists():
            continue
        for m in re.finditer(r'href="([^"#?]+)', f.read_text()):
            h = m.group(1)
            if re.match(r"[a-z]+:", h):
                continue
            try:
                rel = (f.parent / h).resolve().relative_to(root)
            except ValueError:
                continue                       # outside the course (the site's other sections)
            if rel.parts and rel.parts[0] in chapters and not (out / rel.parts[0] / "index.html").exists():
                bad.append(f"{f.relative_to(out)} -> {h}")
    if bad:
        msg = "links to chapters not in this build: " + "; ".join(bad[:12])
        if strict:
            raise SystemExit(msg)
        print("warning: " + msg)


def ordinal(n, lang):
    """1st, 2nd, 3rd, 4th ... (English); 1.º, 2.º ... (Spanish)"""
    if lang == "es":
        return f"{n}.º"
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def position_dots(num):
    """where the chapter sits in the course (course review re-walk): a row of one dot per chapter, this one lit, read
    out as "5th of 14 chapters" ("Chapter 4 of 13" and "Chapter 4 · 5 of 14" both read as contradictions)"""
    nums = sorted(c["number"] for c in course_index()["chapters"])
    if num not in nums:
        return ""
    pos = nums.index(num) + 1
    dots = "".join(f'<i{" class=\"on\"" if k == pos else ""}></i>' for k in range(1, len(nums) + 1))
    return (f' <span class="ch-dots" role="img" aria-label="{Th("chapter.position_aria", LANG, ordinal=ordinal(pos, LANG), total=len(nums))}">'
            f'{dots}</span>')


def course_index():
    """content/course.json, in the page's language (i18n: course.<lang>.json; chapter titles, spans, the index's words)"""
    from . import i18n as _i18n
    c = json.loads((COURSE / "content" / "course.json").read_text())
    return _i18n.localize(c, _i18n.load(LANG, "course")) if LANG != "en" else c


# ---------------------------------------------------------------- worlds
def world_of(number, span):
    """The chapter's world: "site" (chapter 0, no period), "sky" (after the line: the night ground of the home page's
    sky, star ink, never the model's vermilion), else the era by the start year (I <= 1650, II <= 1750, III <= 1820,
    IV <= 1880, V after)."""
    if number == 0 or not span:
        return "site"
    a = span[0]
    if a >= 1925:
        return "sky"
    return "1" if a <= 1650 else "2" if a <= 1750 else "3" if a <= 1820 else "4" if a <= 1880 else "5"


def span_of(c):
    m = re.match(r"(\d{4})\D+(\d{4})", c.get("span", ""))
    return (int(m.group(1)), int(m.group(2))) if m else None


def hub_films(out: Path, idx: dict) -> tuple[str, str]:
    """The course films on the hub (owner 2026-11-29: "here before the Listen word the short video could make sense";
    director, design's ruling and release's spec the same day). content/course.json "films":
      {"short": {VARIANT: {file, poster, vtt: {en, es}, duration, width, height}}, "long": {VARIANT: {href, poster,
       duration, size}}, "credits": URL}
    VARIANT "reading" while the Reading music track ships (the reading-r2 cut), else "plain" (x11). Files are work/ paths,
    copied to media/films/ under release's names (course-short.mp4, course-short.en.vtt, course-short.es.vtt; posters
    course-short-poster.jpg, course-long-thumb.jpg); the Spanish hub links the English tree's copies (es-share). The long
    film stays off the site: its card links the GitHub Release asset. Never autoplays: preload none, sound only on the
    reader's press, following the site's mute (Q-AUTOPLAY, Q-FILM)."""
    films = idx.get("films") or {}
    if not films:
        return "", ""
    var = "reading" if idx.get("reading") else "plain"
    dst = out / "media" / "films"
    shutil.rmtree(dst, ignore_errors=True)
    dst.mkdir(parents=True)

    def put(rel, name):
        src = COURSE / rel
        if not src.is_file():
            raise SystemExit(f"films: {rel} not found (content/course.json films)")
        shutil.copy(src, dst / name)
        return f"media/films/{name}"

    short_html = long_html = ""
    # the narration's disclosure (release; design: its own line, the link visible as written, breaking only after a dot
    # or a slash), under the short film and on the long film's card
    st = films.get("showtime", "https://github.com/FavioVazquez/showtime")
    shown = re.sub(r"([./])", r"\1<wbr>", re.sub(r"^https?://", "", st))
    voice = f'<span class="hf-voice">{T("index.film_voice", LANG, showtime=f"<a href={chr(34)}{esc(st)}{chr(34)}>{shown}</a>")}</span>'
    s = (films.get("short") or {}).get(var)
    if s:
        tracks = "".join(
            f'<track kind="subtitles" src="{put(s["vtt"][lg], f"course-short.{lg}.vtt")}" srclang="{lg}" '
            f'label="{esc(T("index.film_track_" + lg, LANG))}"{" default" if lg == LANG else ""}>' for lg in ("en", "es"))
        dur = s["duration"]
        poster = put(s["poster"], "course-short-poster.jpg")
        short_html = (f'<figure class="hub-film" data-film>'
                      f'<div class="hf-frame"><video class="hf-video" preload="none" playsinline '
                      f'poster="{poster}" width="{s["width"]}" height="{s["height"]}" aria-label="{esc(T("index.film_label", LANG, duration=dur))}">'
                      f'<source src="{put(s["file"], "course-short.mp4")}" type="video/mp4">{tracks}</video>'
                      f'<button class="hf-play" type="button" aria-label="{esc(T("index.film_play", LANG, duration=dur))}">'
                      f'<span class="hf-disc" aria-hidden="true"></span></button></div>'
                      f'<figcaption><span class="hf-cap mono">{Th("index.film_caption", LANG, duration=dur)}</span>'
                      f'<span class="hf-credit"><span class="hf-lic">{T("index.film_credit", LANG, credits=esc(films.get("credits", "")))}</span>'
                      f'{voice}</span></figcaption></figure>')   # the catalogue strings carry their own <a> (trusted)
    lf = (films.get("long") or {}).get(var)
    if lf:
        href = esc(lf["href"])
        long_html = (f'<div class="film-card">'
                     f'<a class="fc-pic" href="{href}" rel="noopener" tabindex="-1" aria-hidden="true">'
                     f'<img class="fc-img" src="{put(lf["poster"], "course-long-thumb.jpg")}" alt="" width="320" height="180" loading="lazy" decoding="async"></a>'
                     f'<span class="fc-txt"><a class="fc-t" href="{href}" rel="noopener">{Th("about.film_title", LANG, duration=lf["duration"])}</a>'
                     f'<span class="fc-go mono">{Th("about.film_go", LANG, size=lf.get("size", ""))}</span>{voice}</span></div>')   # a div: the disclosure carries its own link
    return short_html, long_html


def crosses(span):
    return bool(span) and span[0] < CUTOFF < span[1]


def copy_site_assets(out_root: Path):
    """out/assets/: fonts (with their OFL files), papers, the course stylesheet for pages outside a chapter, and the favicon."""
    dst = out_root / "assets"
    for sub in ("fonts", "papers"):
        shutil.rmtree(dst / sub, ignore_errors=True)
        shutil.copytree(SITE / sub, dst / sub)
    shutil.copy(WEB / "course.css", dst / "course.css")
    for f in sorted((WEB / "favicon").iterdir()):   # the site's one favicon (design spec 2026-11-30-spec-favicon.md), byte for byte
        shutil.copy(f, dst / f.name)


def split_title(title_html):
    """("From ragtime", "to jazz") from "From ragtime <em>to jazz</em>"; a title without <em> stays one line."""
    m = re.match(r"(.*?)<em>(.*?)</em>(.*)$", title_html.strip(), re.S)
    if not m:
        return [re.sub(r"<[^>]+>", "", title_html).strip()]
    lines = [m.group(1).strip(), (m.group(2) + m.group(3)).strip()]
    return [re.sub(r"<[^>]+>", "", x) for x in lines if x]


def mark_svg():
    return ('<svg class="mark" viewBox="0 0 28 20" aria-hidden="true"><path d="M1 4H27M1 8H27M1 12H27M1 16H27" '
            'class="mark-staff"/><path d="M19 1V19M21.5 1V19" class="mark-bar"/></svg>')


RING = ('<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19.25"/>'
        '<path d="M13 18.5v3M16.5 14v12M20 11v18M23.5 15.5v9M27 18v4"/></svg>')


RING_GO = ('<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19.25"/>'
           '<path d="M20 12v15M14 21.5l6 6 6-6"/></svg>')


def torn_clip(seed, amp=3.2, h=None):
    """A torn paper lip top and bottom, as a CSS clip-path polygon (x in %, y in px from each edge)."""
    rnd = random.Random(seed)
    top, bot = [], []
    x = 0.0
    while x < 100:
        top.append(f"{x:.2f}% {2.5 + (rnd.random() - 0.5) * amp:.1f}px")
        bot.append(f"{x:.2f}% calc(100% - {2.5 + (rnd.random() - 0.5) * amp:.1f}px)")
        x += 0.35 + rnd.random() * 0.5
    top.append("100% 2.5px")
    bot.append("100% calc(100% - 2.5px)")
    return "polygon(" + ",".join(top + bot[::-1]) + ")"


# ---------------------------------------------------------------- chapter page
def lang_bits(slug=None):
    """The language picker for this page (design spec 2026-11-28-spec-language-picker.md; release 04602ab): English at
    /listen/<slug>/, Spanish at /es/listen/<slug>/ (the hub: /listen/, /es/listen/), linked relatively so the site works
    under any prefix. Returns the template fields: LANG_NAV ("EN · ES" in the bar, 520 px and up), LANG_ONE (the other
    language's code alone, under 520 px), LANG_PAIR (the sheet's last row) and HREFLANG (head alternates, og:locale)."""
    up = "../" * (slug.count("/") + 1) if slug else ""      # reading/basics sits two folders down
    href = {"en": (f"{up}../../listen/{slug}/" if slug else "../../listen/") if LANG == "es" else "./",
            "es": "./" if LANG == "es" else (f"{up}../es/listen/{slug}/" if slug else "../es/listen/")}
    other = "es" if LANG == "en" else "en"
    code = {"en": "EN", "es": "ES"}

    def pair(cls):
        cur = f'<span aria-current="true" lang="{LANG}">{code[LANG]}</span>'
        oth = f'<a href="{href[other]}" hreflang="{other}" lang="{other}" data-twin>{code[other]}</a>'
        dot = '<span class="dot" aria-hidden="true">·</span>'
        items = [cur, dot, oth] if LANG == "en" else [oth, dot, cur]
        return f'<nav class="{cls}" aria-label="{esc(T("nav.lang_aria", LANG))}">{"".join(items)}</nav>'
    name = {"es": "Español (Spanish)", "en": "English (inglés)"}[other]     # the spec's bilingual accessible names
    return {
        "LANG_NAV": pair("lang-nav"),
        "LANG_ONE": f'<a class="lang-one" href="{href[other]}" hreflang="{other}" lang="{other}" aria-label="{name}" data-twin>{code[other]}</a>',
        "LANG_PAIR": pair("ms-lang"),
        "HREFLANG": (f'<link rel="alternate" hreflang="en" href="{href["en"]}">\n<link rel="alternate" hreflang="es" href="{href["es"]}">\n'
                     f'<link rel="alternate" hreflang="x-default" href="{href["en"]}">\n'
                     f'<meta property="og:locale" content="{"es_ES" if LANG == "es" else "en_US"}">\n'
                     f'<meta property="og:locale:alternate" content="{"en_US" if LANG == "es" else "es_ES"}">'),
    }



def scores_ptr(data):
    """"New to scores? Start here": one line on a chapter's first score (the cover's strip when its record has a score,
    else the listening guide's intro), linking to Reading music Lesson 0; with the track off, to chapter 0's scene 7,
    "What the page shows". None on a page with no score, nor on a Reading music page (director 2026-12-01)."""
    if not any(t.get("score") or t.get("render") for t in data.get("tracks", [])) or str(data.get("id", "")).startswith("reading"):
        return ""
    if course_index().get("reading"):
        return f'<p class="scores-ptr mono">{T("chapter.scores_ptr", LANG, href="../reading-0-the-page/")}</p>'
    if data.get("id") == "how-to-listen":
        return f'<p class="scores-ptr mono">{T("chapter.scores_ptr_off", LANG, href="#scene-7")}</p>'
    return f'<p class="scores-ptr mono">{T("chapter.scores_ptr_off", LANG, href="../how-to-listen/#scene-7")}</p>'

def assemble_page(data, blocks):
    """The chapter page from content/_template/chapter.html and chapter.json "page" (content/SCHEMA.md). Prose stays
    as {{MD:block}} and images as {{IMG:id|alt}} placeholders for the passes that follow; <!--sn--> ... <!--/sn-->
    marks the prose that gets sidenotes in finish_page."""
    pg, num = data["page"], data["number"]
    # a page that is not one of course.json's chapters (a Reading music lesson, "R1"...: reading lane, Route A) brings its
    # own template, prev/next (data["nav"]) and no Meanwhile; the chapter-only parts (position dots, the course's
    # before/after chapters) are left out
    is_ch = any(c["number"] == num for c in course_index()["chapters"])
    tpl = fill_template((COURSE / "content" / "_template" / data.get("template", "chapter.html")).read_text(), LANG)
    has = lambda k: bool(data.get(k))
    span = tuple(pg["span"]) if pg.get("span") else None
    world = world_of(num, span)
    plain = re.sub(r"<[^>]+>", "", pg["title"])
    centre = pg.get("span_text") or (years(span[0], span[1], LANG) if span and world not in ("site", "sky") else pg["kicker"])

    # scenes: the story blocks' "### N. Title" headings
    scenes = []
    story_blocks = sorted((k for k in blocks if re.fullmatch(r"story-\d+", k)), key=lambda k: int(k.split("-")[1]))
    for k in story_blocks:
        scenes += [(int(n), t.strip()) for n, t in re.findall(r"^###\s+(\d+)\.\s+(.+)$", blocks[k], re.M)]
    # cover
    counts = [years(span[0], span[1], LANG) if span and world != "site" else pg["kicker"]]
    if scenes:
        counts.append(plural("cover.count_lessons", len(scenes), LANG))
    if data.get("minutes"):     # course review A10: the measured time
        counts.append(T("cover.minutes", LANG, n=data["minutes"]))
    if has("tracks"):
        yr = lambda t: int((re.search(r"\d{4}", str(t.get("year") or "")) or [0])[0] if re.search(r"\d{4}", str(t.get("year") or "")) else 0)
        rec = sum(1 for t in data["tracks"] if not t.get("render") and 0 < yr(t) < 1926)     # "old": made before 1926
        mod = sum(1 for t in data["tracks"] if not t.get("render")) - rec                     # reader pass: a 2012 record is not old
        ren = len(data["tracks"]) - rec - mod
        if rec:
            counts.append(plural("cover.count_old_recordings", rec, LANG))
        if mod:
            counts.append(plural("cover.count_modern_recordings", mod, LANG))
        if ren:
            counts.append(plural("cover.count_rendered_scores", ren, LANG))
    lines = split_title(pg["title"])
    longest = max(len(x) for x in lines)
    word = max(len(w) for x in lines for w in x.split())
    title = " ".join(f"<span>{esc(x)}</span>" for x in lines)
    fig = ""
    hero = pg.get("hero")
    if pg.get("roundel"):
        r = pg["roundel"]
        fig = (f'<figure class="cv-fig roundel-fig"><div class="roundel">{{{{IMG:{r["img"]}|{r["alt"]}}}}}'
               '<svg viewBox="0 0 236 236" aria-hidden="true"><circle cx="118" cy="118" r="116.5"/><circle class="in" cx="118" cy="118" r="110.5"/></svg>'
               f'</div><figcaption class="mono">{r["caption"]}</figcaption></figure>')
    elif hero:
        # spec 3.7: the caption in Newsreader, ranged left, at most three lines; the "Look at ..." note folds under it
        # (a Hotspots aid once the picture's rings are placed)
        # the split phrase is cover.look_at without its {rest} (" Look at ", Spanish " Mira ")
        cap, _, look = hero["caption"].partition(" " + T("cover.look_at", LANG).replace("{rest}", "").strip() + " ")
        look_html = (f'<details class="cv-look"><summary>{Th("cover.look_closer", LANG)}</summary><p>{Th("cover.look_at", LANG, rest=look)}</p></details>'
                     if look else "")
        fig = (f'<figure class="cv-fig print-fig">{{{{IMG:{hero["img"]}|{hero["alt"]}}}}}'
               f'<figcaption>{cap}</figcaption>{look_html}</figure>')
    credit = (f'<div class="cv-credit"><p class="cv-by">{Th("cover.music_by_label", LANG)}</p><p class="cv-names">{esc(pg["music_by"])}</p></div>'
              if pg.get("music_by") else "")
    if has("tracks"):
        t0 = data["tracks"][0]
        # English only: a leading "The" of the title is lowercased after "Play"
        label = pg.get("play_label") or T("cover.play_track", LANG, title=re.sub(r"^The ", "the ", t0["title"]) if LANG == "en" else t0["title"])
        label_plain = html.unescape(re.sub(r"<[^>]+>", "", label))     # the title may carry <em>: shown as italics, the data label plain
        action = (f'<div class="cv-act"><button class="ring cv-play" type="button" data-track="0" aria-pressed="false" '
                  f'data-label="{esc(label_plain)}">{RING}<span class="ring-l">{label}</span></button>'
                  f'<p class="cv-act-k mono">{Th("cover.rendered_by", LANG, composer=esc(t0.get("composer", ""))) if t0.get("render") else Th("common.name_year", LANG, name=esc(t0["performer"]), year=esc(str(t0["year"])))}{Th("common.sep", LANG)}'
                  f'<a href="#listen">{Th("cover.guide_link", LANG)}</a></p></div>')
    elif pg.get("cover_hear"):     # no records of its own: a borrowed clip opens the page (token pass renders it)
        first = f"#scene-{scenes[0][0]}" if scenes else "#story"
        action = (f'<div class="cv-act cv-act-hear">{{{{hear {pg["cover_hear"]} | {esc(pg.get("cover_hear_label", T("common.play", LANG)))}}}}}'
                  f'<p class="cv-act-k mono"><a href="{first}">{esc(pg.get("go_label", T("cover.begin_story", LANG)))} ↓</a></p></div>')
    else:
        first = f"#scene-{scenes[0][0]}" if scenes else "#story"
        action = (f'<div class="cv-act"><a class="ring cv-go" href="{first}">{RING_GO}<span class="ring-l">'
                  f'{esc(pg.get("go_label", T("cover.begin_story", LANG)))}</span></a></div>')
    era_line = pg.get("era_line", [])
    picks = {round(i * (len(era_line) - 1) / 4) for i in range(5)} if len(era_line) > 5 else set(range(len(era_line)))
    yrs = "".join(f'<span class="yr mono{" ph" if k in picks else ""}" style="--x:{e["pos"]}%"><b>{e["year"]}</b>'   # ph: on the phone's cover
                  f'<span class="yl">{esc(e["label"])}</span></span>' for k, e in enumerate(era_line))
    yrs_all = (f'<button class="cv-all" type="button" aria-expanded="false">{Th("cover.all_dates", LANG, n=len(era_line))}</button>'
               if len(era_line) > 5 else "")
    roll = ""
    synced = any(t.get("score") or t.get("render") for t in data.get("tracks", []))
    # a chapter with records but no synced score (blues-and-jazz-age) gets the strip too: staff, era band and a light that
    # runs with the hero's record (course.js coverRoll; director 2026-11-30)
    if world != "sky" and (synced or data.get("tracks")):
        bar = note_m = ""
        if crosses(span):
            p = (CUTOFF - span[0]) / (span[1] - span[0]) * 100
            side = " left" if p > 75 else ""   # near the strip's right end the note sits left of the bar, right-aligned
            bar = (f'<span class="roll-bar" style="--x:{p:.2f}%" aria-hidden="true"></span>'
                   f'<p class="roll-note mono{side}" style="--x:{p:.2f}%">{bar_note("../../experiment/")}</p>')
            note_m = f'<p class="roll-note-m mono">{bar_note("../../experiment/")}</p>'   # the phone's, under the strip
        else:      # the span ends before the line: the bar's line still says what the model is (spec 3.6)
            note_m = f'<p class="cv-barline mono">{bar_note("../../experiment/")}</p>'
        tech = "roll" if world == "5" else "staff"
        t1 = (data.get("tracks") or [{}])[0]
        rec_attr = "" if (t1.get("score") or t1.get("render")) else " data-rec"   # the cover's Play is a record with no score: a time-only strip (CSS height, course.js coverRoll)
        # the years: one row under the strip, or (course.js) two, the second set above the strip
        ptr = scores_ptr(data) if (t1.get("score") or t1.get("render")) else ""   # the chapter's first score is this strip
        roll = (f'<div class="cv-roll" data-tech="{tech}" data-from="{span[0] if span else ""}" data-to="{span[1] if span else ""}"'
                f'{f" data-bar={CUTOFF}" if bar else ""}{rec_attr}>'
                '<div class="cv-years cv-years-up" aria-hidden="true"><div class="cv-years-in"></div></div>'
                f'<div class="roll-box"><div class="roll-strip" style="clip-path:{torn_clip((num if isinstance(num, int) else 0) + 11) if tech == "roll" else "none"}"><svg class="roll-svg" aria-hidden="true"></svg></div>'
                f'<div class="roll-layer"><div class="roll-in">{bar}</div></div></div>{note_m}'
                f'<div class="cv-years"><div class="cv-years-in">{yrs}</div>{yrs_all}</div>{ptr}</div>')
    elif yrs:      # no roll (no synced score): the bar's line still says what the model is (spec 3.6), above the years
        line = (f'<p class="cv-barline mono">{bar_note("../../experiment/")}</p>' if world != "sky" else
                f'<p class="cv-barline mono">{esc(SKY_NOTE)} <a href="../../experiment/">{Th("bar.see_what_it_wrote", LANG)}</a></p>')
        roll = ('<div class="cv-roll" data-tech="none"><div class="cv-years cv-years-up" aria-hidden="true"><div class="cv-years-in"></div></div>'
                f'{line}<div class="cv-years"><div class="cv-years-in">{yrs}</div>{yrs_all}</div></div>')
    cover = f'''<section class="cover" data-world="{world}"{f' data-era="{world}"' if world.isdigit() else ""} aria-labelledby="ch-title">
  <div class="cv-in">
    <p class="cv-k">{Th("chapter.label", LANG, n=num) + position_dots(num) if is_ch else esc(pg.get("kicker", ""))}</p>
    <p class="cv-span mono">{f'<span class="sep">{T("common.sep", LANG).replace(" ·", "&nbsp;·")}</span>'.join(f'<span class="nw">{x}</span>' for x in counts)}</p>
    <div class="cv-title-block">
      <h1 class="cv-title{" long" if longest > 20 else ""}" id="ch-title" style="--n:{min(longest, 24)};--nw:{word}">{title}</h1>
    </div>
    {fig}
    {credit}
    {action}
  </div>
  {roll}
</section>'''

    # the reading grid
    S = lambda k: Th(k, LANG)     # a chrome string as HTML, in the page's language
    # a Reading music lesson's closing block is "Now you can read" (design on 0fbce50: its eyebrow and the rail said
    # "Now you can hear" over the heading "Now you can read")
    close_k = "section.close_read" if str(data.get("id", "")).startswith("reading") else "section.close"
    sec_names = ([("how", S("section.how"))] if "how-it-works" in blocks else []) + [("story", S("section.story"))]
    if "think-aloud" in blocks:
        sec_names.append(("think", S("section.think")))
    if has("turning_points"):
        sec_names.append(("turning", S("section.turning")))
    if has("tracks"):
        sec_names.append(("listen", S("section.listen")))
    in_scene = set(re.findall(r"\{\{demo\s+([\w-]+)\}\}", "\n".join(blocks.values())))   # demos placed in a scene
    left = [d for d in data.get("demos", []) if d.get("id") not in in_scene]
    if has("demos") and left:      # every demo placed in a scene (reading L4, L5): no section, so no rail entry to it
        sec_names.append(("ideas", S("section.ideas")))
    if has("band"):
        sec_names.append(("band", S("section.band")))
    if "now-you-can-hear" in blocks:
        sec_names.append(("close", S(close_k)))
    if data.get("meanwhile_lanes"):
        sec_names.append(("meanwhile", S("section.meanwhile")))
    if has("deeper"):
        sec_names.append(("deeper", S("section.deeper")))
    if has("key_works"):
        sec_names.append(("key-works", S("section.key_works")))
    sec_names.append(("sources", S("section.sources")))
    rail = ((f'<p class="rail-k mono">{S("rail.scenes")}</p><ol class="rail-scenes">' +
             "".join(f'<li><a href="#scene-{n}"><span class="n">{n}</span><span class="t">{esc(t)}</span></a></li>'
                     for n, t in scenes) + "</ol>") if scenes else "")
    rail += ('<ol class="rail-secs mono">' + "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in sec_names[1:]) + "</ol>")

    rule = f'<div class="staffrule" aria-hidden="true"><span class="sr-l mono">{esc(pg.get("kicker", ""))}</span></div>'   # spec 3.6

    def head(kicker, h2, intro=""):
        return (f'<div class="m blk-head"><p class="eyebrow mono">{kicker}</p><h2>{h2}</h2>'
                + (f"<!--sn-->{intro}<!--/sn-->" if intro else "") + "</div>")

    def sec(sid, kicker, h2, body, intro="", aside=""):
        return (f'<section class="blk" id="{sid}" aria-labelledby="{sid}-h">\n{rule}\n'
                + head(kicker, h2, intro).replace("<h2>", f'<h2 id="{sid}-h">', 1) + aside + "\n" + body + "\n</section>")

    margin_hero = ""
    if pg.get("roundel") and hero:
        margin_hero = (f'<figure class="mg fig hero-fig">{{{{IMG:{hero["img"]}|{hero["alt"]}}}}}'
                       f'<figcaption>{hero["caption"]}</figcaption></figure>')
    # where you are (course review A8 and the orientation plan): what this chapter teaches you to hear, from its own
    # scenes (page.outcomes, fact-checked against them), and the chapters before and after it
    idx_ch = sorted(course_index()["chapters"], key=lambda c: c["number"])
    me = next((i for i, c in enumerate(idx_ch) if c["number"] == num), None)
    nav_pn = ""
    if not is_ch and data.get("nav"):   # a lesson's own before/after (data["nav"] = {"prev": {href, label}, "next": ...})
        pn = [f'<a class="pn-{k}" rel="{k}" href="{esc(v["href"])}">{esc(v["label"])}</a>' for k, v in
              ((k, data["nav"].get(k)) for k in ("prev", "next")) if v]
        nav_pn = f'<nav class="ch-pn" aria-label="{esc(data["nav"]["aria"]) if data["nav"].get("aria") else Th("chapter.pn_aria", LANG)}">{"".join(pn)}</nav>' if pn else ""
    if me is not None and is_ch:
        pn = []
        if me > 0:
            c = idx_ch[me - 1]
            pn.append(f'<a class="pn-prev" rel="prev" href="../{c["slug"]}/index.html">{Th("chapter.prev", LANG, n=c["number"], title=esc(c["title"]))}</a>')
        if me < len(idx_ch) - 1:
            c = idx_ch[me + 1]
            pn.append(f'<a class="pn-next" rel="next" href="../{c["slug"]}/index.html">{Th("chapter.next", LANG, n=c["number"], title=esc(c["title"]))}</a>')
        nav_pn = f'<nav class="ch-pn" aria-label="{Th("chapter.pn_aria", LANG)}">{"".join(pn)}</nav>' if pn else ""
    learn = ""
    if pg.get("outcomes"):
        learn = (f'<div class="ch-learn"><p class="ch-learn-k">{Th("chapter.learn_heading", LANG)}</p><ul>'
                 + "".join(f"<li>{esc(o)}</li>" for o in pg["outcomes"]) + "</ul></div>")
    story = (f'<section class="blk" id="story" aria-labelledby="story-h">\n'
             f'<div class="m blk-head"><p class="eyebrow mono">{S("section.story")}</p><h2 id="story-h">{esc(pg["story_heading"])}</h2>'
             f'<!--sn-->{{{{MD:hero|lede}}}}{{{{MD:story-intro}}}}<!--/sn-->{learn}{nav_pn}</div>{margin_hero}\n'
             f'{rule}\n'
             f'<div class="m story"><!--story--><!--sn-->' + "".join(f"{{{{MD:{k}}}}}" for k in story_blocks)
             + "<!--/sn--><!--/story--></div>\n</section>")
    turning = ""
    if has("turning_points"):
        items = "".join(f'<li class="tp"><span class="tp-y mono">{esc(str(t["year"]))}</span><h3>{t["title"]}</h3><p>{t["text"]}</p></li>'
                        for t in data["turning_points"])
        turning = sec("turning", S("section.turning"), pg.get("turning_heading", S("heading.turning_default")),
                      f'<ol class="wide turning">{items}</ol>')
    listen = ""
    if has("tracks"):
        note = esc(pg.get("listen_note", T("listen.note_default", LANG)))
        t1 = data["tracks"][0]      # no score on the cover's strip: the chapter's first score is in the guide
        gptr = "" if (t1.get("score") or t1.get("render")) else scores_ptr(data)
        listen = sec("listen", S("section.listen"), esc(pg["listen_heading"]),
                     '<div class="wide guide-slot" id="lg" data-slot="listening-guide"></div>\n'
                     f'<p class="m note mono">{note}</p>', "{{MD:listen-intro}}" + gptr)
    ideas = ""
    if has("demos") and left:
        demos = ""
        for d in left:
            attrs = ""
            if d.get("pair"):
                attrs = (f' data-pair="{",".join(v["name"] for v in d["pair"])}"'
                         f' data-labels="{"|".join(esc(v["label"]) for v in d["pair"])}"')
            demos += (f'<div class="demo"{attrs}><h3>{esc(d["title"])}</h3>{{{{MD:{d["block"]}}}}}{d.get("html", "")}</div>\n')
        intro = f'<p>{esc(pg.get("ideas_intro", ""))}</p>' if pg.get("ideas_intro") else ""
        ideas = sec("ideas", S("section.ideas"), esc(pg["ideas_heading"]), f'<div class="wide demos">\n{demos}</div>', intro)
    band = ""
    if has("band"):
        note = f'<p class="m note mono">{esc(pg["band_note"])}</p>' if pg.get("band_note") else ""
        band = sec("band", S("section.band"), esc(pg["band_heading"]),
                   f'<div class="wide explorer-slot" id="explorer" data-slot="instrument-explorer"></div>\n{note}', "{{MD:band-intro}}")
    bridges = ""
    if has("bridges"):
        bridges = '<div class="m bridges"><!--sn-->' + "".join(
            f'<details class="bridge more"><summary><span class="eyebrow mono">{esc(b["kicker"])}</span> <span class="bridge-t">{esc(b["title"])}</span></summary>{{{{MD:{b["block"]}}}}}</details>\n'
            for b in data["bridges"]) + "<!--/sn--></div>"
    meanwhile = ""
    if data.get("meanwhile_lanes"):
      label = esc(T("meanwhile.timeline_aria", LANG, **{"from": data["meanwhile_from"], "to": data["meanwhile_to"]}))
      meanwhile = sec("meanwhile", S("section.meanwhile"), esc(pg["meanwhile_heading"]),
                    f'''<div class="bleed mw-wrap" id="meanwhile-strip">
  <div class="mw-arrows mono"><button type="button" data-dir="-1" aria-label="{S("meanwhile.earlier_aria")}">{S("meanwhile.earlier")}</button><button type="button" data-dir="1" aria-label="{S("meanwhile.later_aria")}">{S("meanwhile.later")}</button></div>
  <div class="mw" tabindex="0" aria-label="{label}"></div>
</div>
{bridges}''', "{{MD:meanwhile-intro}}")
    deeper = ""
    if has("deeper"):
        # each box carries its block id, so a link can land on it (the basics page's "See it in lesson N": #deeper-clefs);
        # course.js opens the box a link lands on
        items = "".join(f'<details class="deep" id="{esc(x["block"])}"><summary>{esc(x["title"])}</summary><!--sn-->{{{{MD:{x["block"]}}}}}<!--/sn--></details>\n'
                        for x in data["deeper"])
        deeper = sec("deeper", S("section.deeper"), esc(pg.get("deeper_heading", T("heading.deeper_default", LANG))), f'<div class="m">{items}</div>',
                     f"<p>{S('deeper.intro')}</p>")
    works = ""
    if has("key_works"):
        # design spec 3.7: the page ends on music: the works the course can play come first, each with a 10-15 s clip
        # (key_works[].hear = "TRACK a-b" or "ch:SLUG/TRACK a-b", rendered by the build's token pass); the rest fold
        def row(w):
            clip = (f' {{{{hear {w["hear"]} | {esc(w.get("hear_label", T("common.hear_it", LANG)))}}}}}' if w.get("hear") else "")
            return (f'<li><b>{w["work"]}</b><span class="kw-who mono">{Th("common.name_year", LANG, name=esc(w["who"]), year=esc(str(w["year"])))}</span>'
                    f'<span class="kw-note">{w.get("note", "")}{clip}</span></li>')
        playing = [w for w in data["key_works"] if w.get("hear")]
        rest = [w for w in data["key_works"] if not w.get("hear")]
        body = f'<ul class="wide key-works">{"".join(row(w) for w in (playing or rest))}</ul>'
        if playing and rest:
            body += (f'<details class="more wide"><summary>{Th("works.more_to_look_up", LANG, n=len(rest))}</summary>'
                     f'<ul class="key-works">{"".join(row(w) for w in rest)}</ul></details>')
        works = sec("key-works", S("section.key_works_eyebrow"), esc(pg.get("works_heading", T("section.key_works", LANG))), body)

    chs = course_index()["chapters"]
    k = next((i for i, c in enumerate(chs) if c["slug"] == data["id"]), None)

    def link(step, word):
        """The nearest built chapter in that direction (an unbuilt one is skipped, never shown as a dead end); a lesson's
        from data["nav"]"""
        if k is None:
            v = (data.get("nav") or {}).get("prev" if step < 0 else "next")
            return f'<a href="{esc(v["href"])}"><small class="mono">{word}</small><b>{esc(v["label"])}</b></a>' if v else "<span></span>"
        i = k + step
        while 0 <= i < len(chs) and not in_build(chs[i]["slug"]):
            i += step
        if not 0 <= i < len(chs):
            return "<span></span>"
        c = chs[i]
        ys = re.fullmatch(r"(\d{4})–(\d{4})", c["span"])     # course.json "1600–1650" reads "1600 to 1650"
        return (f'<a href="../{c["slug"]}/index.html"><small class="mono">{word}</small><b>{Th("nav.chapter_link", LANG, n=c["number"], title=esc(c["title"]))}</b>'
                f'<span class="mono">{esc(years(ys.group(1), ys.group(2), LANG) if ys else c["span"])}</span></a>')
    fill = {
        "PLAIN_TITLE": esc(T("meta.chapter_title", LANG, title=plain, kicker=pg["kicker"])), "DESCRIPTION": esc(pg["description"]), "NUMBER": str(num),
        "ERA_ATTR": f' data-era="{data["era"]}"' if data.get("era") is not None else "",   # spec 3.8: the page on its era
        "WORLD": world, "CENTRE": esc(centre), "COVER": cover, "RAIL": rail, "STORY": story, "TURNING": turning,
        "LISTEN": listen, "IDEAS": ideas, "BAND": band, "MEANWHILE": meanwhile, "DEEPER": deeper, "KEY_WORKS": works,
        "PREV_NEXT": (lambda a, b: f'<nav class="wide next-ch{" lone" if "<span></span>" in (a, b) else ""}" aria-label="{esc((data.get("nav") or {}).get("aria") or "") or S("nav.chapters_aria")}">{a}{b}</nav>')(link(-1, S("nav.before")), link(1, S("nav.next"))),
        "RULE": rule, **lang_bits(data["id"]),
        "END_EXPERIMENT": Th("chapter.end_experiment", LANG, experiment_link=f'<a href="../../experiment/">{S("chrome.door_experiment")}</a>'),
    }
    # TEACHING.md: chapter 0's front door, the think-aloud, the closing "now you can hear" (before the timeline)
    if "how-it-works" in blocks:
        fill["STORY"] = sec("how", S("section.how_eyebrow"), esc(pg.get("how_heading", T("section.how", LANG))), "", "{{MD:how-it-works}}") + "\n" + fill["STORY"]
    if "think-aloud" in blocks:
        fill["STORY"] += "\n" + sec("think", S("section.think"), esc(pg.get("think_heading", T("heading.think_default", LANG))), "", "{{MD:think-aloud}}")
    if "now-you-can-hear" in blocks:
        fill["BAND"] += "\n" + sec("close", S(close_k), esc(pg.get("close_heading", T("heading.close_default", LANG))), "", "{{MD:now-you-can-hear}}")
    for key, val in fill.items():
        tpl = tpl.replace("{{" + key + "}}", val)
    left = [x for x in re.findall(r"\{\{([A-Z_]+)\}\}", tpl) if x not in ("SOURCES", "GLOSSARY", "CREDITS")]
    if left:
        raise SystemExit(f"template placeholders left unfilled: {left}")
    copy_site_assets(OUT)
    return tpl


def _host(url):
    m = re.match(r"https?://([^/]+)", url or "")
    return m.group(1).removeprefix("www.") if m else (url or "")


def _figs_into_prose(body):
    """A prose block with a figure column (<div class="two">) becomes one prose column with each figure floated into
    the margin beside the first paragraph that names its subject (else spread evenly through the block)."""
    def one(mo):
        prose, figs = mo.group(1), re.findall(r'<figure class="fig">.*?</figure>', mo.group(2), re.S)
        paras = list(re.finditer(r"<p[^>]*>.*?</p>", prose, re.S))
        if not paras:
            return f'<div class="prose">{prose}{"".join(figs)}</div>'
        slots, last = {}, 0
        for k, f in enumerate(figs):
            alt = (re.search(r'alt="([^"]*)"', f) or [None, ""])[1]
            words = [w for w in re.findall(r"[A-Z][\w'-]{3,}", html.unescape(alt))
                     if w not in ("Portrait", "Photograph", "First", "Victor", "Scott", "James", "The")]
            hit = next((i for i, p in enumerate(paras) if i >= last and any(w in re.sub(r"<[^>]+>", "", p.group(0)) for w in words)), None)
            if hit is None:
                hit = max(last, min(len(paras) - 1, round(k * len(paras) / max(1, len(figs)))))
            last = hit
            slots.setdefault(hit, []).append(f.replace('<figure class="fig">', '<figure class="fig mg-float">', 1))
        out, pos = [], 0
        for i, p in enumerate(paras):
            out.append(prose[pos:p.start()])
            out.append("".join(slots.get(i, [])))
            out.append(p.group(0))
            pos = p.end()
        out.append(prose[pos:])
        return '<div class="prose">' + "".join(out) + "</div>"
    return re.sub(r'<div class="two"><div class="prose">(.*?)</div><div class="figs">(.*?)</div></div>', one, body, flags=re.S)


# The margin budget (the owner, 2026-11-24: notes must not run on far below their text). Each scene, and each other
# prose region with sidenotes, is a margin unit that contains its own floats; its margin may end at most 48 px below
# its text (scripts/check-layout.mjs fails above that). The level is decided here from text length against margin
# content, estimated at 1280 px (the narrower desktop, so the worse case), and course.js only steps it up if the real
# layout still overhangs: 0 everything in the margin; 1 figures move into the measure (floated left, text beside); 2 sidenotes compact
# to one line each (the full note on hover or focus); 3 sidenotes fold into the Sources list (the in-text number links
# there, and the phone's lists under each paragraph stay).
_TXT_CPL, _TXT_LH, _PGAP, _HEAD_H = 62, 28.0, 18.0, 114.0     # measure: characters a line, line height, gaps, a scene heading
_SN_CPL, _SN_LH, _SN_GAP, _SN_COMPACT = 36, 18.0, 16.0, 26.0  # margin: a sidenote's characters a line, line height, gap
_FIG_M, _FIG_IN, _CAP_M, _CAP_IN = 230.0, 330.0, 32, 66       # a figure in the margin / inline, caption characters a line


def _plain(h):
    return html.unescape(re.sub(r"<[^>]+>", "", h))


def _overhang(body, level):
    """Estimated px by which the margin of one unit ends below its text, at the given level."""
    yt = ym = 0.0
    started = False
    for mo in re.finditer(r'(<p[\s>].*?</p>)|(<figure class="fig mg-float">.*?</figure>)|(<h3[\s>].*?</h3>)', body, re.S):
        p, fig, h3 = mo.groups()
        if h3:
            yt += _HEAD_H if started else 0.0
        elif fig:
            cap = len(_plain(re.search(r"<figcaption>(.*?)</figcaption>", fig, re.S).group(1))) if "<figcaption>" in fig else 0
            if level >= 1:
                pass   # floated left in the measure: the text runs beside it, so the text column barely grows
            else:
                ym = max(ym, yt) + _FIG_M + math.ceil(cap / _CAP_M) * 19.5 + 40
        else:
            notes = [int(x) for x in re.findall(r'<span class="sn" data-len="(\d+)"', p)]   # set by finish_page
            start, started = yt, True
            for n in notes:
                if level < 3:
                    ym = max(ym, start) + (_SN_COMPACT if level == 2 else math.ceil(n / _SN_CPL) * _SN_LH + _SN_GAP)
            tl = re.match(r'<p[^>]*data-tl="(\d+)"', p)
            yt += math.ceil((int(tl.group(1)) if tl else len(_plain(p))) / _TXT_CPL) * _TXT_LH + _PGAP
    return ym - yt


def _margin_level(body):
    for level in (0, 1, 2):
        if _overhang(body, level) <= -12:      # a little room for the estimate's error
            return level
    return 3


def _unit(name, body, cls="mu", shown=None):
    lv = _margin_level(body)
    return f'<div class="{cls}" data-mu="{name}" data-mu-level="{lv}" data-mu-base="{lv}">{body if shown is None else shown}</div>'


def _mmss(t):
    t = max(0, int(round(t)))           # as the clip buttons print it (tokens._mmss)
    return f"{t // 60}:{t % 60:02d}"


def _listen_card(body, data):
    """A scene with no picture: its listening card for the figure column (spec 3.13): the record, and a strip of the
    whole record with each of the scene's clips where it falls (each mark plays its clip through the text's button)."""
    clips = re.findall(r'<button type="button" class="hear" id="(h\d+)" data-src="((?:\.\./[a-z0-9-]+/)?media/[^"/]+)\.mp3" data-t0="([\d.]+)" '
                       r'data-t1="([\d.]+)">.*?<span class="hear-l">(.*?)</span>', body, re.S)
    tracks = {f"media/{t['id']}": t for t in data.get("tracks", [])} | dict(data.get("_ext_tracks") or {})   # own and borrowed records
    clips = [c for c in clips if c[1] in tracks]
    if not clips:
        return ""
    tid = max(dict.fromkeys(c[1] for c in clips), key=lambda k: sum(c[1] == k for c in clips))
    t, seen, mine = tracks[tid], set(), []
    for c in clips:   # one line per distinct clip, under the label it first had (reader pass: the card named the later one)
        if c[1] == tid and (c[2], c[3]) not in seen:
            seen.add((c[2], c[3])); mine.append(c)
    secs = t.get("sections") or []
    dur = float(t.get("duration") or 0) or max([float(x["t1"]) for x in secs if isinstance(x, dict) and "t1" in x] + [float(c[3]) for c in mine])   # the file's length, as the clip chips print it
    lanes, marks, items = [], [], []
    for n, (hid, _, a, b, label) in enumerate(mine, 1):   # QA CY2: every clip its own number and mark; marks that would overlap take rows
        a, b = float(a), float(b)
        lane = next((i for i, end in enumerate(lanes) if end < a - dur * 0.01), None)
        if lane is None:
            lanes.append(b); lane = len(lanes) - 1
        else:
            lanes[lane] = b
        marks.append(f'<button type="button" class="sp-mark" data-hear="{hid}" data-n="{n}" '
                     f'style="left:{100 * a / dur:.2f}%;width:{max(0.8, 100 * (b - a) / dur):.2f}%;top:{lane * 12}px" '
                     f'aria-label="{Th("card.mark_aria", LANG, n=n, label=esc(_plain(label)), start=_mmss(a), end=_mmss(b))}"></button>')
        items.append(f'<li><button type="button" class="sp-clip" data-hear="{hid}" data-n="{n}"><span class="sp-n mono">{n}</span>'
                     f'<span class="sp-l">{label}</span><span class="sp-tt mono">{_mmss(a)}</span></button></li>')
    who = ", ".join(x for x in (t.get("performer"), str(t.get("year") or "")) if x and x != "render")   # a render's performer says so
    return (f'<figure class="sp-card"><p class="sp-k mono">{Th("card.record_kicker", LANG)}</p><p class="sp-t">{t["title"]}</p>'
            f'<p class="sp-w">{esc(who)}</p>'
            f'<div class="sp-strip" style="height:{12 * len(lanes) + 2}px" role="group" aria-label="{Th("card.strip_aria", LANG)}">'
            f'{"".join(marks)}</div><p class="sp-ends mono"><span>0:00</span><span>{_mmss(dur)}</span></p>'
            f'<ol class="sp-clips">{"".join(items)}</ol>'
            f'<figcaption>{Th("card.caption", LANG, duration=_mmss(dur))}</figcaption></figure>')


def _spread(body, data):
    """Spec 3.13: from 1280 px a scene is a spread, its main figure (the picture, else the listening card) in a sticky
    column on the right with the scene's notes under it. The column stays where the figure is first named, so the phone
    reads it in the text; the card and the notes list show only in the spread."""
    lis = re.findall(r'(<li><span class="k">(\d+)</span>.*?</li>)', "".join(re.findall(r'<ul class="sn-m">(.*?)</ul>', body, re.S)), re.S)
    notes = "".join(li for li, _ in sorted(lis, key=lambda x: int(x[1])))   # in number order
    nl = f'<ul class="sp-notes">{notes}</ul>' if notes else ""
    # the first picture outside any fold (a closed fold does not render, and would leave the column empty)
    fm = next((m for m in re.finditer(r'<figure class="fig mg-float">.*?</figure>', body, re.S)
               if body.count("<details", 0, m.start()) == body.count("</details>", 0, m.start())), None)
    if fm:
        fig = fm.group(0).replace('<figure class="fig mg-float">', '<figure class="fig mg-float sp-fig">', 1)
        return body.replace(fm.group(0), f'<aside class="sp-col"><div class="sp-in">{fig}{nl}</div></aside>', 1)
    card = _listen_card(body, data)
    if not (card or nl):
        return None
    return f'<aside class="sp-col sp-only"><div class="sp-in">{card}{nl}</div></aside>' + body


def finish_page(page, data, order, by_id):
    """Last pass over a chapter page once citations are numbered (order: source id -> number; by_id: source id ->
    {"text", "url"}). Presentation only: each source becomes a sidenote in the margin beside the paragraph that first
    cites it (and a short list under that paragraph on small screens; the numbered list at the bottom stays), scene
    headings get their anchors, and figure columns float into the margin."""
    num2sid = {n: sid for sid, n in order.items()}
    placed = set()

    def text(n):
        s = by_id[num2sid[n]]
        url = s.get("url")
        # a break only after a dot of the host name (design on 5964a9e: "geschichtewiki.wien.gv / .at")
        return s["text"], (f'<a class="s" href="{esc(url)}">{esc(_host(url)).replace(".", ".<wbr>")}</a>' if url else "")

    def para(pm):
        attrs, inner = pm.group(1), pm.group(2)
        nums = [int(x) for x in re.findall(r'href="#src-(\d+)"', inner)]
        new = [n for n in dict.fromkeys(nums) if n not in placed and n in num2sid]
        if not new:
            return pm.group(0)
        placed.update(new)
        side = "".join(f'<span class="sn" data-len="{len(_plain(text(n)[0] + " " + text(n)[1]))}" role="note" tabindex="0">'
                       f'<span class="k">{n}</span>{text(n)[0]} {text(n)[1]}</span>' for n in new)
        small = (f'<details class="sn-d"><summary>{esc_text(plural("notes.count", len(new), LANG))}</summary>'   # the phone: closed (spec 3.6)
                 '<ul class="sn-m">' + "".join(f'<li><span class="k">{n}</span>{text(n)[0]} {text(n)[1]}</li>' for n in new)
                 + "</ul></details>")
        return f'<p{attrs} data-tl="{len(_plain(inner))}">{side}{inner}</p>{small}'

    count = iter(range(1, 1000))

    def region(mo):
        body = _figs_into_prose(mo.group(1))
        return _unit(f"r{next(count)}", re.sub(r"<p((?:\s[^>]*)?)>(.*?)</p>", para, body, flags=re.S))
    page = re.sub(r"<!--sn-->(.*?)<!--/sn-->", region, page, flags=re.S)

    def story(mo):
        """The story's prose regrouped by scene: one margin unit per scene, so a scene's notes stay beside it."""
        inner = re.sub(r'<h3 class="title sub">(\d+)\.\s*(.*?)</h3>',
                       lambda h: f'<h3 class="scene-h" id="scene-{h.group(1)}"><span class="scene-n">{h.group(1)}.</span> {h.group(2)}</h3>',
                       mo.group(1))
        # only the prose and unit wrappers are divs in here, and a Reading music plate's box (figure.rd-plate > div.rp-box,
        # its scroller: without it a wide plate in a lesson shrank to its column, labels at 5 px on a phone; design QA M2)
        boxes = []
        inner = re.sub(r'<div class="rp-box[^"]*"[^>]*>.*?</div>', lambda m: boxes.append(m.group(0)) or f"\u0000B{len(boxes) - 1}\u0000",
                       inner, flags=re.S)
        inner = re.sub(r"<div[^>]*>|</div>", "", inner)
        inner = re.sub(r"\u0000B(\d+)\u0000", lambda m: boxes[int(m.group(1))], inner)
        out = []
        for k, part in enumerate(re.split(r'(?=<h3 class="scene-h")', inner)):
            if not part.strip():
                continue
            m = re.search(r'id="(scene-\d+)"', part)
            sid = m.group(1) if m else f"story-{k}"
            hm = re.search(r'<h3 class="scene-h" id="(scene-(\d+))"><span class="scene-n">\d+\.</span> (.*?)</h3>', part)
            fm = re.search(r'<figure class="vis[^"]*".*?</figure>', part, re.S)
            if hm and fm:     # the plate leaves the prose column: close the story column, set the plate, reopen
                era = f' data-era="{data["era"]}"' if data.get("era") is not None else ""
                plate = (f'<section class="plate wide" data-scene="{hm.group(1)}"{era} aria-labelledby="{hm.group(1)}">'
                         f'<div class="plate-head"><span class="plate-n" aria-hidden="true">{hm.group(2)}</span>'
                         f'<span class="plate-staff short" aria-hidden="true"></span>'
                         f'<h3 class="scene-h plate-h" id="{hm.group(1)}"><span class="scene-n">{hm.group(2)}.</span> {hm.group(3)}</h3>'
                         f'<span class="plate-staff" aria-hidden="true"></span></div><div class="plate-band" aria-hidden="true"></div>'
                         f'{fm.group(0)}</section>')
                rest = part.replace(fm.group(0), "", 1).replace(hm.group(0), "", 1)
                sp = _spread(rest, data)
                out.append(f'</div>{plate}<div class="m story{" sp-row" if sp else ""}">'
                           + _unit(sid, rest, "prose scene mu" + (" spread" if sp else ""), sp))
            else:
                out.append(_unit(sid, part, "prose scene mu"))
        return "".join(out)
    page = re.sub(r"<!--story-->(.*?)<!--/story-->", story, page, flags=re.S)
    page = page.replace('<h3 class="title sub">', '<h3 class="sub">')
    # images in the reading grid load as they come near (course.js swaps data-src in), so the phone's first load
    # carries only the cover's picture; the browser's own lazy loading fetches far too early for that budget
    cut = page.find('<div class="read">')
    if cut > 0:
        page = page[:cut] + re.sub(r'<img src="(media/[^"]+)"',
                                   r'<img src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" data-src="\1"', page[cut:])
    return page


# ---------------------------------------------------------------- the index: engraved openings
WORLDS = [(n, T(f"world.{n}.name", LANG), a, b) for n, a, b in ((1, 1590, 1650), (2, 1650, 1750), (3, 1750, 1820),
                                                                 (4, 1820, 1880), (5, 1880, 1909))]
PLATE_NAMES = {n: T(f"world.{n}.plate", LANG) for n in range(1, 6)}    # HTML (world 1 carries <i>)
# the home page's line: each world's opening piece (index2.py WORLD_PIECES in the design lane's mock); the notes
# below are claims checked against the data in _check_marks before they are printed
WORLD_PIECES = {
    1: dict(i=0, staves=[2], t_end=8470, title="Regnum mundi", who="Iacobus Gallus", year=1591, mark=0,
            note=T("world.1.note", LANG)),
    2: dict(i=3, staves=[1], t_end=7090, title="O Dulcissime", who="Philipp Friedrich Buchner", year=1656, mark=1636,
            note=T("world.2.note", LANG)),
    3: dict(i=7, staves=[1], t_end=2222, title="A Favorite Glee", who="Thomas Arne", year=1778, mark=None, note=None),
    4: dict(i=9, staves=[1, 2], t_end=6875, title="Die Liebe des Nächsten", who="Ludwig van Beethoven", year=1827, mark=0,
            note=T("world.4.note", LANG)),
    5: dict(i=14, staves=[1], t_end=5625, title="Maple Leaf Rag", who="Scott Joplin", year=1899, mark=1406,
            note=T("world.5.note", LANG)),
}
GM = {"organ": 19, "piano": 0, "strings": 48}
# desktop line: knots (year, position in a 1152-wide line), as the mock
DK = [(1590, 0), (1650, 140), (1750, 280), (1820, 420), (1880, 560), (1909, 860), (1934, 1152)]   # the After 1909 block holds cards
DW = 1152.0
KEYS = {"C": [], "F": ["B"], "Bb": ["B", "E"], "Eb": ["B", "E", "A"], "Ab": ["B", "E", "A", "D"], "G": [], "D": []}
SHARPS = {"G": ["F"], "D": ["F", "C"]}
LETTERS = "CDEFGAB"
NATPC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
FLAT_Y = {"B": 34, "E": 37, "A": 33, "D": 36}
INK = {1: "oklch(19% 0.015 60)", 2: "oklch(22% 0.02 50)", 3: "oklch(17% 0.01 260)", 4: "oklch(20% 0.02 50)", 5: "oklch(20% 0.02 160)"}


def f(x):
    return ("%.2f" % x).rstrip("0").rstrip(".")


def dpos(y):
    for (y0, p0), (y1, p1) in zip(DK, DK[1:]):
        if y0 <= y <= y1:
            return p0 + (y - y0) / (y1 - y0) * (p1 - p0)
    return 0.0 if y < DK[0][0] else DK[-1][1]


def dpc(y):
    return dpos(y) / DW * 100


def _piece(i):
    return json.loads((SITE / "openings" / f"{i}.json").read_text())


def _check_marks():
    """The notes on the line are claims: check each against the data before it is printed."""
    p = _piece(3)
    first = {}
    for _, a, b, m, s in p["notes"]:
        first[s] = min(first.get(s, 1e9), a)
    means = {s: sum(n[3] for n in p["notes"] if n[4] == s) / sum(1 for n in p["notes"] if n[4] == s) for s in first}
    assert sorted(first, key=lambda s: first[s]) == sorted(first, key=lambda s: means[s]), "O Dulcissime: entries"
    p = _piece(9)
    ch = sorted(n[3] for n in p["notes"] if n[1] == 0)
    assert len(ch) == 7 and {m % 12 for m in ch} == {3, 7, 10}, "Die Liebe des Nächsten: opening chord"
    p = _piece(14)
    q = 60000 / p["qbpm"]
    bar1 = p["measures"][1][1]
    oc = sorted(n[3] for n in p["notes"] if n[1] == 1406 and n[4] == 1)
    assert oc[-1] - oc[0] == 12 and abs((1406 - bar1) - (q + q / 4)) < 3, "Maple Leaf Rag: the octave after the beat"
    assert len({n[4] for n in _piece(0)["notes"]}) == 4, "Regnum mundi: four voices"


class _Engraver:
    """One treble staff in band coordinates (bottom line at y0, gap g), in the world's notation (index2.py, the mock)."""

    def __init__(self):
        self.gly = json.loads((SITE / "openings" / "glyphs.json").read_text())
        self.y0, self.g = 92, 7
        self.s = self.g / 250.0

    def y(self, d):
        return self.y0 - (d - 30) * self.g / 2

    def glyph(self, code, x, y, s, fill):
        return f'<path d="{self.gly[code]}" transform="translate({f(x)} {f(y)}) scale({s:.4f} {-s:.4f})" fill="{fill}"/>'

    @staticmethod
    def spell(m, key):
        flats = KEYS.get(key, [])
        pc = m % 12
        up = next((l for l in LETTERS if NATPC[l] == (pc + 1) % 12), None)
        nat = [l for l in LETTERS if NATPC[l] == pc]
        if up and up in flats:
            L, octv, acc = up, (m + 1) // 12 - 1, None
        elif nat and nat[0] not in flats:
            L, octv, acc = nat[0], m // 12 - 1, None
        elif nat:
            L, octv, acc = nat[0], m // 12 - 1, "E261"
        else:
            L = next(l for l in LETTERS if NATPC[l] == (pc - 1) % 12)
            octv, acc = (m - 1) // 12 - 1, ("E262" if L not in SHARPS.get(key, []) else None)
        return octv * 7 + LETTERS.index(L), acc

    @staticmethod
    def snapq(q):
        return min([4, 3, 2, 1.5, 1, 0.75, 0.5, 0.375, 0.25, 0.125], key=lambda v: abs(v - q))

    def rest(self, q, x, ink):
        q = self.snapq(q)
        code, d = ("E4E3", 38) if q >= 4 else ("E4E4", 34) if q >= 2 else ("E4E5", 34)
        return self.glyph(code, x, self.y(d), self.s, ink)

    def engrave(self, p, staves, t_end, w, era, mark_t=None, x_start=None, light_x=None):
        """(svg body, ring (x, y) or None, [(onset ms, x)]) for the opening up to t_end ms across width w."""
        key, q_ms, ink = p["key"], 60000.0 / p["qbpm"], INK[era]
        lw = {1: 0.9, 2: 0.8, 3: 0.5, 4: 0.85, 5: 0.75}[era]
        out = []
        staff_from = light_x if era == 5 and light_x else (0 if era == 5 else 6)
        for k in range(5):
            yy = self.y0 - k * self.g
            out.append(f'<line x1="{f(staff_from)}" x2="{f(w - 4)}" y1="{f(yy)}" y2="{f(yy)}" stroke="{ink}" stroke-width="{lw}" opacity="0.8"/>')
            if era == 1:   # type-set staff: a lighter join every few staff spaces
                x = 14 + (k * 7) % 11
                while x < w - 8:
                    out.append(f'<rect x="{f(x)}" y="{f(yy - 0.8)}" width="1" height="1.6" fill="oklch(91% 0.03 82)" opacity="0.9"/>')
                    x += 21 + ((k * 13 + int(x)) % 8)
        x = 9
        if era != 5:
            out.append(self.glyph("E050", x, self.y(32), self.s, ink))
            x += 22
            for i, L in enumerate(KEYS.get(key, [])):
                out.append(self.glyph("E260", x + i * 6, self.y(FLAT_Y[L]), self.s, ink))
            x += 6 * len(KEYS.get(key, [])) + 6
        if x_start is not None:
            x = x_start
        on = {}
        for _, a, b, m, st in p["notes"]:
            if st in staves and a < t_end:
                on.setdefault(a, []).append((m, b))
        evs = [(a, max(b for _, b in on[a]) - a, sorted({m for m, _ in on[a]})) for a in sorted(on)]
        items, t = [], 0
        rests = era != 5
        for a, dur, ps in evs:
            if rests and a - t >= q_ms * 0.9:
                items.append(("rest", t, a - t, None))
            items.append(("note", a, dur, ps))
            t = max(t, a + dur)
        if rests and t_end - t >= q_ms * 0.9:
            items.append(("rest", t, t_end - t, None))
        items.sort(key=lambda it: it[1])
        ws = [6 + 9 * math.sqrt(max(0.125, self.snapq(it[2] / q_ms))) for it in items]
        kx = (w - 10 - x) / sum(ws)
        xs = []
        for wi in ws:
            xs.append(x)
            x += wi * kx
        placed = list(zip(items, xs))
        ring, tx = None, []
        if era in (2, 3, 4, 5):
            for _, mt in p["measures"][1:]:
                if mt >= t_end:
                    break
                nxt = [xx for (it, xx) in placed if it[1] >= mt - 1]
                if nxt:
                    bx = nxt[0] - 3.5
                    if era == 5 and light_x and bx < light_x:
                        continue
                    out.append(f'<line x1="{f(bx)}" x2="{f(bx)}" y1="{f(self.y0 - 4 * self.g)}" y2="{f(self.y0)}" stroke="{ink}" stroke-width="{lw + 0.1}"/>')
        hw = 8.3 * self.g / 7
        for (kind, a, dur, ps), xx in placed:
            q = self.snapq(dur / q_ms)
            if kind == "rest":
                if era == 1:
                    out.append(f'<rect x="{f(xx + 2)}" y="{f(self.y(35) - 3.5)}" width="1.8" height="3.5" fill="{ink}"/>')
                else:
                    out.append(self.rest(dur / q_ms, xx, ink))
                continue
            tx.append((a, xx + hw / 2))
            sp = [self.spell(m, key) for m in ps]
            ds = [s_[0] for s_ in sp]
            if era == 5 and light_x and xx < light_x:   # behind the light: punched slots
                for d in ds:
                    yy, ln = self.y(d), max(3.5, min(9, q * 10))
                    out.append(f'<rect x="{f(xx)}" y="{f(yy - 1.5)}" width="{f(ln)}" height="3" rx="1" fill="oklch(26% 0.025 70)"/>'
                               f'<rect x="{f(xx)}" y="{f(yy + 1.5)}" width="{f(ln)}" height="0.6" fill="oklch(96% 0.02 85)" opacity="0.8"/>')
                if mark_t is not None and abs(a - mark_t) < 2:
                    ring = (xx + 3, (self.y(min(ds)) + self.y(max(ds))) / 2)
                continue
            for d in ds:
                for ld in list(range(40, d + 1, 2)) + list(range(28, d - 1, -2)):
                    out.append(f'<line x1="{f(xx - 2.5)}" x2="{f(xx + hw + 2.5)}" y1="{f(self.y(ld))}" y2="{f(self.y(ld))}" stroke="{ink}" stroke-width="{lw}"/>')
            for d, (dd, acc) in zip(ds, sp):
                if acc:
                    out.append(self.glyph(acc, xx - 7, self.y(d), self.s * 0.9, ink))
            up = (sum(ds) / len(ds)) < 34 and era != 5
            if era == 1:   # lozenge heads, hollow for the long values; a stem below the semibreve
                for d in ds:
                    yy, cx = self.y(d), xx + 4
                    out.append(f'<path d="M{f(cx - 3.6)} {f(yy)} L{f(cx)} {f(yy - 3.3)} L{f(cx + 3.6)} {f(yy)} L{f(cx)} {f(yy + 3.3)} Z" '
                               f'fill="{"none" if q >= 2 else ink}" stroke="{ink}" stroke-width="1.1"/>')
                    if q < 4:
                        out.append(f'<line x1="{f(cx)}" x2="{f(cx)}" y1="{f(yy - 3.3)}" y2="{f(yy - 3.3 - 3 * self.g)}" stroke="{ink}" stroke-width="0.9"/>')
                if mark_t is not None and abs(a - mark_t) < 2:
                    ring = (xx + 4, self.y(ds[0]))
                continue
            headg = "E0A2" if q >= 4 else ("E0A3" if q >= 2 else "E0A4")
            for d in ds:
                out.append(self.glyph(headg, xx, self.y(d), self.s, ink))
                if q in (3, 1.5, 0.75, 0.375):
                    dy = self.y(d) - (self.g / 2 if d % 2 == 0 else 0)
                    out.append(f'<circle cx="{f(xx + hw + 2.4)}" cy="{f(dy)}" r="0.95" fill="{ink}"/>')
            if q < 4:
                if up:
                    sx, ya, yb = xx + hw - 0.45, self.y(min(ds)), self.y(max(ds)) - 3.5 * self.g
                else:
                    sx, ya, yb = xx + 0.45, self.y(max(ds)), self.y(min(ds)) + 3.5 * self.g
                if era == 2:   # the burin: a stem that swells and tapers
                    out.append(f'<path d="M{f(sx - 0.35)} {f(ya)} Q{f(sx - 0.75)} {f((ya + yb) / 2)} {f(sx)} {f(yb)} '
                               f'Q{f(sx + 0.75)} {f((ya + yb) / 2)} {f(sx + 0.35)} {f(ya)} Z" fill="{ink}"/>')
                else:
                    out.append(f'<line x1="{f(sx)}" x2="{f(sx)}" y1="{f(ya)}" y2="{f(yb)}" stroke="{ink}" stroke-width="{0.5 if era == 3 else 0.85}"/>')
                fl = {0.75: ("E240", "E241"), 0.5: ("E240", "E241"), 0.375: ("E242", "E243"), 0.25: ("E242", "E243"),
                      0.125: ("E242", "E243")}.get(q)
                if fl:
                    g_ = fl[0] if up else fl[1]
                    out.append(self.glyph(g_, sx - 0.4, yb, self.s, ink))
                    if q == 0.125:
                        out.append(self.glyph(g_, sx - 0.4, yb + (self.g * 0.75 if up else -self.g * 0.75), self.s, ink))
            if mark_t is not None and abs(a - mark_t) < 2:
                ring = (xx + hw / 2, (self.y(min(ds)) + self.y(max(ds))) / 2)
        return "".join(out), ring, tx


def _world_svg(eng, n):
    cfg = WORLD_PIECES[n]
    p = _piece(cfg["i"])
    a, b = dpos(WORLDS[n - 1][2]), dpos(WORLDS[n - 1][3])
    w = b - a
    light, extra, defs, lightsvg = None, "", "", ""
    if n == 5:   # behind the light the line is already a roll
        light = dpos(1902) - a
        extra = (f'<rect x="0" y="48" width="{f(light)}" height="56" fill="url(#rollp)" opacity="0.9"/>'
                 f'<rect x="0" y="48" width="{f(light)}" height="0.8" fill="oklch(96% 0.02 85)"/><rect x="0" y="103.2" width="{f(light)}" height="0.8" fill="oklch(96% 0.02 85)"/>')
        defs = ('<defs><pattern id="rollp" patternUnits="userSpaceOnUse" width="220" height="220"><image href="assets/papers/roll-paper.jpg" width="220" height="220"/></pattern></defs>')
        lightsvg = (f'<g class="still-light"><rect x="{f(light - 16)}" y="36" width="32" height="96" fill="url(#lift)"/>'
                    f'<rect x="{f(light - 1)}" y="36" width="2" height="96" fill="oklch(99% 0.01 90)"/></g>')
    body, ring, tx = eng.engrave(p, cfg["staves"], cfg["t_end"], w, n, mark_t=cfg["mark"], x_start=(10 if n == 5 else None), light_x=light)
    rings = f'<circle cx="{f(ring[0])}" cy="{f(ring[1])}" r="9" fill="none" stroke="oklch(20% 0.02 260)" stroke-width="0.8"/>' if ring and cfg["note"] else ""
    move = (f'<g class="move-light" opacity="0"><rect x="-16" y="36" width="32" height="96" fill="url(#lift)"/>'
            f'<rect x="-1" y="36" width="2" height="96" fill="oklch(99% 0.01 90)"/></g>')
    label = T("index.opening_aria", LANG, title=cfg["title"], who=cfg["who"], year=cfg["year"])
    data_tx = ",".join(f"{int(t)}:{f(x)}" for t, x in tx)
    return (f'<svg class="inc" viewBox="0 36 {f(w)} 96" role="img" aria-label="{esc(label)}" data-tx="{data_tx}" data-w="{f(w)}">'
            f'{defs}{extra}{body}{lightsvg}{rings}{move}</svg>')


def _opening_audio(n, out):
    """out/assets/openings/<slug>.mp3: the world's opening rendered from its notes (FluidSynth, MuseScore_General, the
    course's band.py helpers); cached in work/site/openings/. Returns (relative url, seconds)."""
    cfg = WORLD_PIECES[n]
    p = _piece(cfg["i"])
    import unicodedata
    plain = unicodedata.normalize("NFKD", f'{cfg["title"]} {cfg["year"]}').encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")
    end_ms = p.get("end_ms") or max(x[2] for x in p["notes"])
    secs = end_ms / 1000 + 1.6
    cache = COURSE / "work" / "site" / "openings" / f"{slug}.mp3"
    if not cache.exists():
        from .band import encode, render, write_midi
        from .build import soundfont
        sf2 = soundfont()
        if not sf2:
            raise SystemExit("the MuseScore_General SoundFont is needed once to render the line's openings (set COURSE_SF)")
        cache.parent.mkdir(parents=True, exist_ok=True)
        notes = [[x[1] / 1000, max(0.05, (x[2] - x[1]) / 1000), int(x[3]), 76] for x in p["notes"] if x[1] < end_ms]
        mid, wav = cache.with_suffix(".mid"), cache.with_suffix(".wav")
        write_midi(mid, notes, GM.get(p.get("voice"), 0), tempo=60, end_beats=secs)
        x, sr = render(mid, wav, sf2, secs)
        fade = int(sr * 1.2)
        x[-fade:] *= __import__("numpy").linspace(1, 0, fade)[:, None]
        encode(x, sr, cache)
        mid.unlink()
        wav.unlink(missing_ok=True)
    dst = out / "assets" / "openings" / f"{slug}.mp3"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(cache, dst)
    return f"assets/openings/{slug}.mp3", round(secs, 2)


def build_index():
    """out/index.html, the Listen landing (site/listen/): the line from 1591 to the double bar, each world with its
    real opening engraved in the world's notation and playable, the built chapters as plates on their worlds (a
    chapter that crosses 1909 as two plates around the bar), chapters 0 and 13 before and after the line."""
    idx = course_index()
    out = OUT
    out.mkdir(exist_ok=True)
    mods = Path(os.environ.get("STUDIO_MODULES", COURSE / "work" / "modules" / "studio-modules"))
    shutil.rmtree(out / "studio-modules", ignore_errors=True)
    # modules.js too: the hub's sound control and its one sound bus (MTSound; design on 5964a9e)
    # the practice bundle (studio's practice*.js/css/json) only when this build has the tool and its page: the Reading
    # music track on, its basics page shipped, on unless PRACTICE=0, practice.js in the package (basics.practice_ships)
    practice = False
    if course_index().get("reading"):
        from . import reading as _rd, basics as _bs
        practice = _bs.practice_ships(True, _rd.track(LANG))
    skip = ("SPEC.md", "modules.css", ".claude") + (() if practice else ("practice*",))
    shutil.copytree(mods, out / "studio-modules", ignore=shutil.ignore_patterns(*skip))
    (out / "course.css").unlink(missing_ok=True)   # the index's stylesheet lives in assets/ now
    shutil.rmtree(out / "assets" / "openings", ignore_errors=True)
    copy_site_assets(out)
    film_short, film_long = hub_films(out, idx)   # the course films (owner 2026-11-29)
    _check_marks()
    eng = _Engraver()

    built = []
    for c in idx["chapters"]:
        cj = COURSE / "content" / c["slug"] / "chapter.json"
        if cj.exists() and in_build(c["slug"]) and (out / c["slug"] / "index.html").exists():
            d = json.loads(cj.read_text())
            if LANG != "en":      # the card's promise and title in the page's language (i18n: <slug>.<lang>.json)
                from . import i18n as _i18n
                d = _i18n.localize(d, _i18n.load(LANG, c["slug"]))
            sp = tuple(d["page"]["span"]) if d["page"].get("span") else span_of(c)
            n_rec = len(d.get("tracks", []))
            n_ins = len((d.get("band") or {}).get("instruments", []))
            text = "\n".join((COURSE / "content" / c["slug"] / "text.md").read_text().splitlines())
            n_sc = len(re.findall(r"^###\s+\d+\.\s", text, re.M))
            dj = out / c["slug"] / "data.js"      # the chapter's measured time (course review A10), from its built data
            mins = json.loads(dj.read_text().split("\n", 1)[0].removeprefix("window.CH=").rstrip(";")).get("minutes") if dj.exists() else None
            # each count whole, its separator inside it: Chrome breaks a line between an inline-block and the no-break space
            # after it, so a "·" held by &nbsp; could still start a line (design on ff5f2e6: "· about 30 min")
            sep_t = T("common.sep", LANG).strip()
            parts_c = [x for x in (plural("index.count_scenes", n_sc, LANG) if n_sc else "",
                                                            plural("index.count_recordings", n_rec, LANG) if n_rec else "",
                                                            plural("index.count_instruments", n_ins, LANG) if n_ins else "",
                                                            T("index.minutes", LANG, n=mins) if mins else "") if x]
            counts = " ".join(f'<span class="nw">{esc(x)}' + (f'<span class="sep">\u00a0{sep_t}</span>' if i < len(parts_c) - 1 else "") + "</span>"
                              for i, x in enumerate(parts_c))
            built.append(dict(c=c, d=d, span=sp, world=world_of(c["number"], sp), counts=counts, mins=mins,
                              lines=split_title(c.get("card_title") or d["page"]["title"])))   # card_title: a shorter title for the index card (IX1)
    mins_all = [b["mins"] for b in built if b.get("mins")]
    on_line = [b for b in built if b["world"] not in ("site", "sky")]
    before = [b for b in built if b["world"] == "site"]
    after = [b for b in built if b["world"] == "sky"]

    def spantext(b, compact=False):
        """"1600 to 1650" (compact: "1600–1650") on the line, else the chapter's own span ("Prelude", "After 1925")"""
        return years(b["span"][0], b["span"][1], LANG, compact) if b["span"] and b["world"] not in ("site", "sky") else esc(b["c"]["span"])

    # spec 3.2: one row of chapter cards under the line. A chapter that starts before 1909 gets ONE card, set wholly
    # before the bar; its true span is drawn on the line as a band that crosses the bar where it does. Chapters after
    # 1909 sit in the "After 1909" block, on the same row. Phone: one column, each card after the world it starts in.
    TOP, BAND, CAPA, CARD = 40, 150, 110, 140     # CAPA: a two-line opening caption clears the chapter spans (LINE)
    xb = dpos(CUTOFF)
    pre = sorted([b for b in on_line if b["span"][0] < CUTOFF], key=lambda b: b["span"][0])
    post = sorted([b for b in on_line if b["span"][0] >= CUTOFF], key=lambda b: b["span"][0]) + sorted(after, key=lambda b: b["c"]["number"])

    def fit(words, w, face, kicker="", box_h=46.0):
        """A card title's size: the largest that sets it in one to three balanced lines inside the card (judged at
        1440 px, where a unit of the line is a pixel; cqi keeps it in proportion at other widths). The title shares the
        140 px card with the kicker (13 px mono, about 7.8 px a character, 16.25 px a line) and "Open the chapter": a
        kicker that wraps leaves the title less height (design IX1, 2026-11-26)."""
        k = 0.7 if face == "5" else 0.56
        ws, wc, best = words.split(), max(40.0, w - 24), 0.0
        per, lines, cur = max(1, int(wc / 7.8)), 1, 0
        for word in kicker.split():
            if cur and cur + 1 + len(word) > per:
                lines, cur = lines + 1, len(word)
            else:
                cur += (1 if cur else 0) + len(word)
        box_h = min(box_h, 140 - 23 - 12 - 18 - lines * 16.25 - 4)
        for nl in (1, 2, 3):
            if nl > len(ws):
                break
            longest = min(max(len(" ".join(ws[a:b])) for a, b in zip((0,) + cut, cut + (len(ws),)))
                          for cut in __import__("itertools").combinations(range(1, len(ws)), nl - 1))
            best = max(best, min(wc / (longest * k), box_h / (nl * 1.06)))
        fs = min(26.0, best)
        return f"min(26px, {fs / wc * 100:.2f}cqi)"

    lanes_end, span_html = [], []
    for b in sorted(on_line, key=lambda b: b["span"][0]):
        x0, x1 = dpos(b["span"][0]), dpos(b["span"][1])
        lane = next((i for i, e in enumerate(lanes_end) if x0 >= e + 6), len(lanes_end))
        lanes_end[lane:lane + 1] = [x1]
        span_html.append(f'<span class="cspan" data-world="{b["world"]}" style="--a:{x0 / DW * 100:.3f}%;--b:{x1 / DW * 100:.3f}%;--lane:{lane}" '
                         f'title="{Th("chapter.label_span_title", LANG, n=b["c"]["number"], span=spantext(b))}"></span>')
    spans_top = TOP + BAND + 12 + CAPA
    cards_top = spans_top + len(lanes_end) * 8 + 10
    W, lim, n_pre = 205.0, xb - 14, len(pre)
    if n_pre:
        W = min(W, (lim - 10 * (n_pre - 1)) / n_pre)
    # design IX1 (2026-11-26): a card narrower than 150 units cuts its title, so the cards share as few staggered rows as
    # give each card at least 150 units (one row while it fits); a card's neighbours in its row are `rows` apart, the
    # rows offset by a fraction of a step, in chapter order, and no card starts left of the line or ends past the bar
    rows, Ls, Rs = 1, [dpos(b["span"][0]) for b in pre], []
    if n_pre and W < 150:
        for rows in (2, 3, 4):
            k = -(-n_pre // rows)
            W = min(205.0, (lim - 10 * (k - 1 + (rows - 1) / rows)) / (k + (rows - 1) / rows))
            if W >= 150:
                break
        step = W + 10
        Ls = [(i // rows) * step + (i % rows) * step / rows for i in range(n_pre)]
        Rs = [x + W for x in Ls]
    else:
        Rs = [x + W for x in Ls]
        for i in range(1, n_pre):
            if Ls[i] < Rs[i - 1] + 10:
                Ls[i], Rs[i] = Rs[i - 1] + 10, Rs[i - 1] + 10 + W
        if n_pre and Rs[-1] > lim:
            Rs[-1], Ls[-1] = lim, lim - W
            for i in range(n_pre - 2, -1, -1):
                if Rs[i] > Ls[i + 1] - 10:
                    Rs[i], Ls[i] = Ls[i + 1] - 10, Ls[i + 1] - 10 - W
    cards_d, cards_m, caps, world_first = [], {}, [], {}
    for b, x0, x1 in zip(pre, Ls, Rs):
        n = b["c"]["number"]
        words = " ".join(b["lines"])
        kick = Th("chapter.label_span", LANG, n=n, span=spantext(b, compact=True))
        cards_d.append(f'<a class="card" data-world="{b["world"]}" data-era="{b["world"]}" href="{b["c"]["slug"]}/index.html" '
                       f'style="--a:{x0 / DW * 100:.3f}%;--b:{x1 / DW * 100:.3f}%;--row:{pre.index(b) % rows}"><span class="card-k mono">{kick}</span>'
                       f'<span class="card-t" style="font-size:{fit(words, x1 - x0, b["world"], kick)}">{esc(words)}</span>'
                       f'<span class="card-go">{Th("index.open_chapter", LANG)}</span></a>')
        start_world = next((w for w, _, y0, y1 in WORLDS if y0 <= b["span"][0] < y1), 5)
        world_first[start_world] = min(world_first.get(start_world, 99), n)
        # --o: the stacked map's order below 1001 px, the chapters 0-13 like the list above it (design on 5964a9e)
        cards_m.setdefault(start_world, []).append(
            f'<a class="mcard" data-world="{b["world"]}" data-era="{b["world"]}" style="--o:{n * 10}" href="{b["c"]["slug"]}/index.html">'
            f'<span class="card-k mono">{Th("chapter.label_span", LANG, n=n, span=spantext(b))}</span><span class="card-t">{esc(words)}</span>'
            f'<span class="card-go">{Th("index.open_chapter", LANG)}</span></a>')

    def after_entries():
        return "".join(f'<a class="ac-e" href="{b["c"]["slug"]}/index.html"><span class="card-k mono">'
                       f'{Th("chapter.label_span", LANG, n=b["c"]["number"], span=spantext(b, True))}</span><b>{esc(b["c"]["title"])}</b>'
                       f'<span class="card-go">{Th("index.open_chapter", LANG)}</span></a>' for b in post)   # compact span, as the other cards (re-walk nit)
    after_card = (f'<div class="after-card" style="--a:calc({xb / DW * 100:.3f}% + 12px)">{after_entries()}</div>' if post else "")
    after_m = f'<div class="after-card m">{after_entries()}</div>' if post else ""
    for b in before + on_line + after:
        counts_html = f"<span>{b['counts']}</span>" if b["counts"] else ""   # each count escaped and kept whole (.nw)
        caps.append((b["c"]["number"], f'<div class="ch-cap"><p class="ch-k mono">{Th("chapter.label_span", LANG, n=b["c"]["number"], span=spantext(b))}</p>'
                     f'<p class="ch-p">{esc(b["d"]["page"].get("promise", ""))}</p><p class="ch-m mono">{counts_html}</p>'
                     f'<a class="ch-go" href="{b["c"]["slug"]}/index.html">{Th("index.open_chapter", LANG)}</a></div>'))
    has_cards = bool(pre or post)
    # the lean-in notes fill the stretch of the line left of the first card, when it is wide enough for a measure
    lean_room = (Ls[0] - 28) if pre else DW * 0.5
    lean_inline = lean_room >= 330
    card_h = max((CARD * rows + 10 * (rows - 1)) if pre else 0, 24 + 84 * len(post))   # the After 1909 card grows with its entries
    line_h = (cards_top + card_h + 8) if has_cards else (spans_top + 4)
    bar_h = 32 + (cards_top + card_h if has_cards else spans_top + len(lanes_end) * 10)
    if lean_inline:
        line_h = max(line_h, spans_top + 270)

    worlds_html = []
    lean = []
    for n, name, y0, y1 in WORLDS:
        cfg = WORLD_PIECES[n]
        A, B = dpos(y0), dpos(y1)
        url, secs = _opening_audio(n, out)
        hear = (f'<button class="hear" type="button" data-src="{url}" data-world="{n}" aria-pressed="false">{RING}'
                f'<span class="hear-l">{Th("index.hear_opening", LANG)}</span><span class="hear-t">{Th("common.name_year", LANG, name=esc(cfg["title"]), year=cfg["year"])}</span></button>')
        cap = (f'<div class="cap"><span class="cap-d mono">{esc_text(years(y0, y1, LANG))}</span>{hear}'
               + (f'<p class="lean m-only">{esc(cfg["note"])}</p>' if cfg["note"] else "") + "</div>")
        if cfg["note"]:
            lean.append(f'<li><span class="lean-w">{Th("index.lean_item", LANG, world=esc(name), title=esc(cfg["title"]), year=cfg["year"])}</span> {esc(cfg["note"])}</li>')
        extra = '<span class="fleuron" aria-hidden="true">&#x2766;</span>' if n == 3 else ""
        worlds_html.append(
            f'<div class="world w{n}" data-era="{n}" style="--a:{A / DW * 100:.3f}%;--b:{B / DW * 100:.3f}%;--ar:{f(B - A)} / 96;--o:{world_first.get(n, 99) * 10 - 5}">'
            f'<div class="band"><p class="wname">{PLATE_NAMES[n]}</p>{_world_svg(eng, n)}{extra}</div>{cap}</div>'
            + "".join(cards_m.get(n, [])))
    a6 = dpc(CUTOFF)
    w6 = (f'<p class="mbar">{bar_note("../experiment/")}</p>'
          f'<div class="world w6" style="--a:{a6:.3f}%;--b:100%"><div class="band"><p class="wname">{Th("index.after_1909", LANG)}'
          '</p></div></div>' + after_m)   # course review A8: the course's zone, not the experiment's (no "in Experiment")
    # ticks: the worlds' starts and the built chapters' ends, on two levels where two would touch (8 px or more apart,
    # judged at 1280 px, where a unit of the line is 0.885 px)
    cand = [1591, 1650, 1750, 1820, 1880] + sorted({y for b in on_line for y in b["span"] if y != CUTOFF})
    chy = {y for b in on_line for y in b["span"]}
    lv_end, tick_html, low = [-1e9, -1e9], [], []      # low: the lower row's label spans
    for y in sorted(set(cand)):
        x = dpos(y)
        if abs(x - xb) < 12:
            continue
        # a level-0 tick's line runs down through the lower row (design IX2): never through a lower-row label
        lv = next((k for k in (0, 1) if x >= lv_end[k] + 9 / 0.885 and (k == 1 or not any(a0 - 2 <= x <= a1 + 2 for a0, a1 in low))), None)
        if lv is None:
            continue
        lv_end[lv] = x + 46 / 0.885
        if lv == 1:
            low.append((x, x + 46 / 0.885))
        tick_html.append(f'<span class="tick mono{" ch" if y in chy else ""}" style="--a:{dpc(y):.3f}%;--lv:{lv}">{y}</span>')
    tick_html = "".join(tick_html)

    def side_plate(b, where):
        n = b["c"]["number"]
        return (f'<a class="splate" data-world="{b["world"]}" href="{b["c"]["slug"]}/index.html">'
                f'<span class="pl-k">{where}</span><span class="pl-k">{Th("chapter.label", LANG, n=n)}</span><span class="pl-t">{esc(b["c"]["title"])}</span>'
                f'<span class="card-go">{Th("index.open_chapter", LANG)}</span></a>')
    nb = lambda t: t.replace(" ", "\u00a0")
    def rail_item(b):
        num = nb(Th("chapter.label", LANG, n=b["c"]["number"]))
        return (f'<li><a class="rail-n" href="{b["c"]["slug"]}/index.html"><span class="mono">{num}<span class="sep">{Th("common.sep", LANG)}</span>'
                f'<span class="yrs">{nb(spantext(b))}</span></span>'
                f'<b>{esc(b["c"]["title"])}</b></a></li>')
    rail = "".join(rail_item(b) for b in sorted(built, key=lambda b: b["c"]["number"]))
    page = fill_template((COURSE / "content" / "_template" / "index.html").read_text(), LANG)
    # the Reading music track's numbers, from what ships (lesson 8 made "7 lessons" wrong): its lesson count, in figures
    # on the card and in words in About; and whether its basics page ships (a second link beside the track's)
    rd_n, rd_words, rd_basics = 0, "", False
    if course_index().get("reading"):
        from . import reading as _rd, basics as _bs
        _tr = _rd.track(LANG)
        rd_n, rd_basics = len(_rd.lesson_dirs(_tr)), _bs.ships(_tr)
        rd_words = T("num.words", LANG).split(",")[rd_n] if rd_n < 13 else str(rd_n)
    fill = {**lang_bits(None),
        "DESCRIPTION": esc(idx["subtitle"]),
        "LEDE": esc(idx.get("lede", T("index.lede_default", LANG))),
        "BEFORE": "".join(side_plate(b, Th("index.before_the_line", LANG)) for b in before),
        "RAIL": rail or f'<li class="mono">{Th("index.rail_empty", LANG)}</li>',
        "ABOUT_TIME": Th("about.time", LANG, lo=min(mins_all or [0]), hi=max(mins_all or [0])) if mins_all else "",
        "ORDER": rail,     # course review A8: the chapters in order where the side list is hidden (under 1280 px)
        # the Reading music track's way in, beside the glossary's, only while the track ships (content/course.json "reading")
        "READING_LINK": (f'<p class="rd-all"><a href="reading/">{Th("index.reading_link", LANG)}</a></p>'
                         + (f'<p class="rd-all bs-all"><a href="reading/basics/">{Th("index.basics_link", LANG)}</a></p>' if rd_basics else "")
                         ) if course_index().get("reading") else "",
        # the owner, 2026-11-29 ("Yes, near Start here"): a Reading music card beside the Start-here card, and About's
        # "You don't need to read music" line points to the track; only while the track ships (flag off: as before)
        "READING_CARD": (f'<a class="splate rd-card" data-world="site" href="reading/"><span class="pl-k">{Th("index.reading_card_k", LANG, n=rd_n)}</span>'
                         f'<span class="pl-t">{Th("index.reading_card_t", LANG)}</span><span class="rd-card-d">{Th("index.reading_card_d", LANG)}</span>'
                         f'<span class="card-go">{Th("index.reading_card_go", LANG)}</span></a>') if course_index().get("reading") else "",
        "ABOUT_WHO": T("about.who_reading", LANG, n=rd_words) if course_index().get("reading") else Th("about.who", LANG),   # about.who_reading carries its own <a> (trusted catalogue)
        "TICKS": tick_html, "WORLDS": "".join(worlds_html) + w6, "PLATES": "".join(span_html) + "".join(cards_d) + after_card,
        "CAPS": "".join(c for _, c in sorted(caps)), "BAR": f"{a6:.3f}%", "LINE_H": f"{line_h}px", "BAR_H": f"{bar_h}px",
        "LEAN": "".join(lean), "HAS_PLATES": "1" if has_cards else "0", "BAR_NOTE": bar_note("../experiment/"),
        "LEAN_INLINE": (f'<div class="lean-in" style="--w:{lean_room / DW * 100:.2f}%"><p class="eyebrow mono">{Th("index.lean_in", LANG)}</p>'
                        f'<ul class="lean-list">{"".join(lean)}</ul></div>') if lean_inline else "",
        "LEANS_CLASS": "leans in-line" if lean_inline else "leans",
        "SPANS_TOP": f"{spans_top}px", "CARDS_TOP": f"{cards_top}px",
        "HUB_FILM": film_short, "LONG_FILM": film_long,
    }
    for k, v in fill.items():
        page = page.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{([A-Z_]+)\}\}", page)
    if left:
        raise SystemExit(f"index placeholders left unfilled: {left}")
    (out / "index.html").write_text(page)
    from .build import leak_check, write_site_rows
    if LANG == "en":      # SOURCES describes the English tree; the Spanish one shares its files (release 04602ab)
        write_site_rows(out)
    leak_check(out / "index.html")
    check_links(out)
    print(f"wrote out/index.html ({len(built)} of {len(idx['chapters'])} chapters built)")

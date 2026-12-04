"""Reading music: the basics (/listen/reading/basics/, spec handoff/plans/reading-basics-spec.md sections 2 and 6).

One reference page, no story: content/reading/basics/{page.json, text.md} (reading lane) in the lessons' block format,
with two tokens of its own (course lane, 2026-12-01):

    {{plate ID | see=../<lesson>/text.md#scene-N | caption}}
        a figure: the plate's engraving (content/reading/basics/plates/ID.svg, ID.es.svg in Spanish) inlined so its ink
        follows the theme (currentColor), its caption, a Play button when the plate has a sound (ID.json + ID.ogg,
        shipped as media/ID.mp3, loudness matched like every clip), tap a note to hear it (the note's span of the same
        sound, as a reading guide's tap does), and "See it in lesson N, scene M" when see= names a lesson scene.
    {{drills LEAD | ID text | ...}}
        studio's practice tool: renders NOTHING while the build has no practice tool (agreed with reading-music and
        design, 2026-12-01; page.json "practice"); with it (on unless PRACTICE=0, and the modules' practice.js), LEAD and a list of
        links to #practice=ID.

Built by reading.build_track when reading.json "ship" lists "basics". Citations [[id]] number in order of use against
page.json "sources"; the credits list every plate's parent SOURCES row (plates.sources.json); the sound files get
derived SOURCES rows (id reading/basics/media/ID.mp3) from the English build, as a chapter's media do.
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]
CONTENT = COURSE / "content" / "reading"
BASICS = CONTENT / "basics"
PLATES = BASICS / "plates"
SLUG = "reading/basics"            # under the Listen hub: out/reading/basics/index.html
NAME = "reading-basics"            # its i18n file: i18n/<lang>/reading-basics.<lang>.json (i18n-es lane)
TOKEN = re.compile(r"\{\{(plate|drills)\s+(.*?)\}\}", re.S)
SEE = re.compile(r"^\.\./([\w-]+)/text\.md#((scene)-(\d+)|[\w-]+)$")

esc = lambda s: html.escape(str(s), quote=True)


def ships(tr):
    return "basics" in tr.get("ship", []) and (BASICS / "page.json").exists()


PRACTICE_PANEL = '<div class="m practice-wrap"><div class="practice-panel" id="practice"></div></div>'
PRACTICE_HEAD = (
    ('<link rel="stylesheet" href="../../assets/course.css">',
     '<link rel="stylesheet" href="../../studio-modules/practice.css">'),
    ('<script src="plates.js"></script>',
     '<script src="../../studio-modules/practice.js"></script>\n'
     '<script>(function(){var el=document.getElementById("practice");'
     'if(el&&window.StudioModules&&StudioModules.ReadingPractice)'
     'window.__practice=new StudioModules.ReadingPractice(el,{base:"../../studio-modules/",samples:"../../how-to-listen/samples/"});})();</script>'),
)


def practice_flag():
    """the practice tool is ON by default (owner 2026-12-03 via the director: "Neutral look now", from the second
    update); PRACTICE=0 builds without it. page.py's hub copy reads the same switch."""
    return os.environ.get("PRACTICE", "1") != "0"


def practice_on(out=None):
    """the practice tool is in this build: the switch is on and studio's practice.js is in the module package the hub
    copies (STUDIO_MODULES, else work/modules). Read from the package, not the hub's copy (out/studio-modules): a full
    build makes the Reading track before build_index copies the modules, so the hub's copy is not there yet. `out` is
    kept for the caller and unused."""
    mods = Path(os.environ.get("STUDIO_MODULES", COURSE / "work" / "modules" / "studio-modules"))
    return practice_flag() and (mods / "practice.js").exists()


def practice_ships(reading_on, tr):
    """the hub copies the practice bundle (page.py build_index): only when its one page is built, i.e. the Reading music
    track is on (course.json "reading"), its basics page ships (reading.json "ship"), and practice_on(). Course lane
    2026-12-03: a READING=off twin must not carry practice* as dead files (Q-NOREAD looks only for reading paths)."""
    return bool(reading_on) and ships(tr) and practice_on()


def _scope_ids(seg, suffix):
    """ids defined in seg, and every reference to them inside it (href, url(), <style> selectors), get suffix"""
    ids = set(re.findall(r'(?<![\w-])id="([^"]+)"', seg))
    if not ids:
        return seg
    seg = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m.group(1) + re.sub(
        r"#([\w-]+)", lambda k: f"#{k.group(1)}{suffix}" if k.group(1) in ids else k.group(0), m.group(2)) + m.group(3), seg, flags=re.S)
    seg = re.sub(r'(?<![\w-])id="([^"]+)"', lambda m: f'id="{m.group(1)}{suffix}"', seg)
    seg = re.sub(r'((?:xlink:)?href)="#([^"]+)"', lambda m: f'{m.group(1)}="#{m.group(2)}{suffix}"' if m.group(2) in ids else m.group(0), seg)
    return re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{m.group(1)}{suffix})" if m.group(1) in ids else m.group(0), seg)


def _split_stacked(s):
    """a plate made of engravings stacked in one outer <svg> (p-timesigs, p-double) repeats Verovio's ids in each: the
    second and later engravings get their ids scoped (-s2, -s3 ...), so the inlined page has every id once"""
    allids = re.findall(r'(?<![\w-])id="([^"]+)"', s)
    if len(allids) == len(set(allids)):     # already unique (plates.py scopes them since reading ef49814)
        return s
    out, depth, pos, k, start = [], 0, 0, 0, None
    for m in re.finditer(r"<svg\b|</svg>", s):
        if m.group(0) == "</svg>":
            depth -= 1
            if depth == 1 and start is not None:
                seg = s[start:m.end()]
                out.append(_scope_ids(seg, f"-s{k}") if k > 1 else seg)
                pos, start = m.end(), None
            continue
        depth += 1
        if depth == 2:
            k += 1
            out.append(s[pos:m.start()])
            start = m.start()
    out.append(s[pos:])
    return "".join(out) if k > 1 else s


def plate_svg(pid, lang, cap_id):
    """the plate's SVG for inlining: ids prefixed with the plate id (54 plates share Verovio's id seed), Verovio's
    <desc> dropped, labelled by its caption"""
    p = PLATES / f"{pid}.{lang}.svg" if lang != "en" else None
    if not (p and p.exists()):
        p = PLATES / f"{pid}.svg"
    if not p.exists():
        raise SystemExit(f"basics: no plate {pid!r} ({p.relative_to(COURSE)})")
    s = re.sub(r"<\?xml[^>]*\?>\s*", "", p.read_text())
    s = re.sub(r"<desc>.*?</desc>", "", s, flags=re.S)
    s = _split_stacked(s)
    # every id scoped by the plate (idempotent: plates.py has scoped them itself since reading ef49814); data-id is left
    # as it is, since a tap matches it with the plate's JSON note ids
    ids = set(re.findall(r'(?<![\w-])id="([^"]+)"', s))
    sc = lambda x: x if x.startswith(f"{pid}-") else f"{pid}-{x}"
    s = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m.group(1) + re.sub(
        r"#([\w-]+)", lambda k: f"#{sc(k.group(1))}" if k.group(1) in ids else k.group(0), m.group(2)) + m.group(3), s, flags=re.S)
    s = re.sub(r'(?<![\w-])id="([^"]+)"', lambda m: f'id="{sc(m.group(1))}"', s)
    s = re.sub(r'((?:xlink:)?href)="#([^"]+)"', lambda m: f'{m.group(1)}="#{sc(m.group(2))}"' if m.group(2) in ids else m.group(0), s)
    s = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{sc(m.group(1))})" if m.group(1) in ids else m.group(0), s)
    if not s.lstrip().startswith("<svg"):
        raise SystemExit(f"basics: {p.name} does not start with <svg")
    w = re.search(r'<svg[^>]*\swidth="([\d.]+)', s)
    s = s.replace("<svg ", f'<svg class="rp-svg" aria-labelledby="{cap_id}" focusable="false" '
                  f'style="--pw:{w.group(1) if w else 300}" ', 1)
    return s


class Page:
    def __init__(self, out_dir, lang, lessons, ui, srcs_parent, practice, note=None):
        self.out, self.lang, self.ui, self.practice = out_dir, lang, ui, practice
        self.note = note                       # a chapter build's provenance callback (lessons); None: self.prov
        self.lessons = lessons                 # lesson folder slug -> number (shipped lessons only)
        self.parents = srcs_parent             # plate id -> parent SOURCES id
        self.slots, self.used, self.prov, self.sounded = [], [], {}, {}
        self.drills = 0
        self.drills_off = 0                    # {{drills}} tokens rendered as nothing (no practice tool in the build)

    def T(self, key, **kw):
        from .i18n import Th
        return Th(key, self.lang, **kw)

    def see_link(self, see):
        m = SEE.match(see)
        if not m or m.group(1) not in self.lessons:
            raise SystemExit(f"basics: see={see!r} names no shipped lesson scene")
        n, anchor = self.lessons[m.group(1)], m.group(2)
        href = f"../../reading-{m.group(1)}/index.html#{anchor}"
        label = (self.T("basics.see_scene", n=n, m=m.group(4)) if m.group(3) else self.T("basics.see_lesson", n=n))
        return f'<a class="rp-see" href="{esc(href)}">{label}</a>'

    def plate(self, body):
        parts = [x.strip() for x in body.split("|")]
        pid, rest = parts[0], parts[1:]
        if not re.fullmatch(r"p-[\w-]+", pid):
            raise SystemExit(f"basics: bad plate id in {{{{plate {body}}}}}")
        see = [x[4:].strip() for x in rest if x.startswith("see=")]
        cap = [x for x in rest if not x.startswith("see=")]
        if len(cap) != 1 or not cap[0]:
            raise SystemExit(f"basics: plate {pid} needs exactly one caption: {{{{plate {body}}}}}")
        if pid not in self.parents:
            raise SystemExit(f"basics: plate {pid} has no parent in plates.sources.json")
        from .tokens import _md
        k = self.used.count(pid)
        self.used.append(pid)
        fid = pid if not k else f"{pid}-{k + 1}"
        cap_id = f"{fid}-cap"
        svg = plate_svg(pid, self.lang, cap_id)
        if k:      # the same plate twice: the second copy's ids stay unique
            svg = svg.replace(f'"{pid}-', f'"{fid}-').replace(f"#{pid}-", f"#{fid}-")
        acts, data = [], ""
        info = PLATES / f"{pid}.json"
        if info.exists() and (PLATES / f"{pid}.ogg").exists():
            j = json.loads(info.read_text())
            src = self.sound(pid)
            # the notes a tap can reach: those drawn in the engraving (sound-only rows, the lead sheet's chords and an
            # ornament's expansion, have no head to tap); a repeated id (a road map plays a bar twice) keeps its first span
            drawn = set(re.findall(r'data-id="([^"]+)"', svg))
            notes, seen = [], set()
            for n in j.get("notes", []):
                if n[0] in drawn and n[0] not in seen:
                    seen.add(n[0])
                    notes.append([n[0], round(n[1] / 1000, 3), round(n[2] / 1000, 3)])
            self.sounded[pid] = j
            data = f' data-src="{esc(src)}" data-notes="{esc(json.dumps(notes, separators=(",", ":")))}"'
            # a tap plays the note alone from the plate's tap sprite (studio 95e511f: every note rendered on its own, at
            # the plate's own gain), when there is one made from these very notes; else plates.js plays the note's span
            # of the plate's sound, ending at the note's own end
            tsrc = self.tap_sound(pid, j)
            if tsrc:
                taps = [[t[0], round(t[1], 3), round(t[2], 3)] for t in j["tap"] if t[0] in drawn]
                data += f' data-tap-src="{esc(tsrc)}" data-tap-notes="{esc(json.dumps(taps, separators=(",", ":")))}"'
            # its own classes, not .hear: a lesson's course.js binds every button.hear as a clip of its own
            acts.append(f'<button type="button" class="rp-play" data-mt-play aria-pressed="false">'
                        f'<span class="rp-i" aria-hidden="true"></span><span class="rp-l">{self.T("basics.play")}</span></button>')
        if see:
            if not self.lessons:
                raise SystemExit(f"basics: plate {pid} in a lesson takes no see= (it sits in the lesson it would link to)")
            acts.append(self.see_link(see[0]))
        tap = f'<span class="rp-tap">{self.T("basics.tap_hint")}</span>' if data else ""
        pw = re.search(r'--pw:([\d.]+)', svg)
        # wider than the narrowest phone's column (280 px at 320; design, week 1: at 340 p-staff 330 shrank into 280 at
        # 320 and ES p-8va 338 at 375): on a phone it scrolls in its box, so the box takes focus (keyboard).
        # These static attributes are the no-script fallback; plates.js keeps the tab stop and the role only while the box
        # really scrolls, and names it with the short data-scroll-label (design 2026-12-01: no dead tab stops on a desktop)
        wide = (f' rp-wide" tabindex="0" role="region" aria-labelledby="{cap_id}" data-scroll-label="{esc(self.T("basics.scroll_label"))}'
                if pw and float(pw.group(1)) > 280 else "")
        return (f'<figure class="rd-plate" id="{fid}" data-plate="{pid}"{data}>'
                f'<div class="rp-box{wide}">{svg}</div>'
                f'<figcaption id="{cap_id}"><span class="rp-cap">{_md(cap[0])}</span>'
                f'{f"<span class=rp-acts>{chr(10).join(acts)}{tap}</span>" if acts else ""}</figcaption></figure>')

    def tap_sound(self, pid, j):
        """media/ID.tap.mp3 from the plate's tap sprite (ID.tap.ogg), transcoded with NO gain: the sprite already sounds
        as the same note in Play (within 0.26 dB, studio), and no loudness step of its own (they measure -25.1 to -19.7
        LUFS). The plate's own gain is not it either: the plate's render is stereo and its mono MP3 needs +3 dB to keep its
        level, the sprite is mono, so that gain set every tap 3 dB over (studio's sound gate on cc81a3e). None when there
        is no sprite, or it was made from other notes (tap_src)."""
        import hashlib
        import subprocess
        spr = PLATES / f"{pid}.tap.ogg"
        if not (spr.exists() and j.get("tap")):
            return None
        if j.get("tap_src") != hashlib.sha256(json.dumps(j["notes"]).encode()).hexdigest()[:16]:
            print(f"note: {pid}: its tap sprite was made from other notes (tap_src): taps play the plate's own sound")
            return None
        dst = self.out / "media" / f"{pid}.tap.mp3"
        # the MP3 keeps the sprite's level (Q-TAPMP3, week 1): a plain transcode came out 0.45 dB under the sprite on
        # every note (studio, 2026-12-02), so the transcode is measured against the sprite and that offset taken back
        # out; every note's attack within 0.25 dB of the sprite's, or the build stops
        from course import taplevel
        enc = lambda gain: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(spr), "-ac", "1", "-ar", "44100"]
                                          + (["-af", f"volume={gain:.3f}dB"] if gain else []) + ["-b:a", "128k", str(dst)], check=True)
        if not dst.exists() or taplevel.problems(spr, dst, j["tap"]):
            enc(0)
            off = taplevel.median_db(taplevel.note_db(spr, dst, j["tap"]))
            if abs(off) > 0.02:
                enc(-off)
            bad = taplevel.problems(spr, dst, j["tap"])
            if bad:
                dst.unlink()
                raise SystemExit(f"basics: {pid}.tap.mp3 is off its sprite by more than {taplevel.LIMIT_DB} dB (Q-TAPMP3): {'; '.join(bad[:5])}")
        how = "plate tap sprite (each note rendered alone), transcoded, its level matched to the sprite"
        if self.note:
            self.note(dst.name, [self.parents[pid]], how)
        else:
            self.prov[dst.name] = ([self.parents[pid]], how)
        return f"media/{dst.name}"

    def drill(self, body):
        if not self.practice:
            self.drills_off += 1
            return ""          # agreed 2026-12-01 (reading-music, design): no practice tool in the build, no trace on the page
        parts = [x.strip() for x in body.split("|")]
        lead, items = parts[0], parts[1:]
        if not lead or not items:
            raise SystemExit(f"basics: drills needs a lead and at least one 'ID text': {{{{drills {body}}}}}")
        lis = []
        for it in items:
            did, _, text = it.partition(" ")
            if not re.fullmatch(r"[a-z]+-[A-Z]\d+", did) or not text.strip():
                raise SystemExit(f"basics: bad drill item {it!r}")
            lis.append(f'<li><a href="#practice={esc(did)}">{esc(text.strip())}</a></li>')
        self.drills += 1
        return f'<aside class="drills"><p class="drills-lead">{esc(lead)}</p><ul>{"".join(lis)}</ul></aside>'

    def sound(self, pid):
        """media/ID.mp3 from the plate's own render (ID.ogg), mono 44.1 kHz, loudness matched like every clip"""
        from .build import encode_excerpt
        dst = self.out / "media" / f"{pid}.mp3"
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            encode_excerpt(PLATES / f"{pid}.ogg", dst, fade=False)
        how = "plate sound, re-encoded from the plate's own render"
        if self.note:
            self.note(dst.name, [self.parents[pid]], how)
        else:
            self.prov[dst.name] = ([self.parents[pid]], how)
        return f"media/{dst.name}"

    def extract(self, md):
        def sub(mo):
            h = self.plate(mo.group(2).strip()) if mo.group(1) == "plate" else self.drill(mo.group(2).strip())
            self.slots.append(h)
            return f"\u0000B{len(self.slots) - 1}\u0000"
        return TOKEN.sub(sub, md)

    def restore(self, h):
        h = re.sub(r"<p(?: class=\"[^\"]*\")?>\u0000B(\d+)\u0000</p>", lambda m: self.slots[int(m.group(1))], h)
        return re.sub(r"\u0000B(\d+)\u0000", lambda m: self.slots[int(m.group(1))], h)


def parents_map():
    return {k: v for k, v in json.loads((BASICS / "plates.sources.json").read_text()).items() if not k.startswith("_")}


def lesson_hook(out, lang, note):
    """a Reading music lesson's chapter build: {{plate ID | caption}} (reading lane, 781c234: no see=, the plate sits in
    the lesson it would link to) through the chapter's token pass, its sound in the lesson's media/ with its provenance.
    Returns the Page, whose .used says whether the page needs plates.js."""
    from .tokens import TOKEN_HOOKS
    pg = Page(out, lang, {}, {}, parents_map(), False, note=note)
    TOKEN_HOOKS["plate"] = lambda tk, bid, body, ctx: (pg.plate(body), True)
    TOKEN_HOOKS["drills"] = lambda tk, bid, body, ctx: (pg.drill(body), True)
    return pg


def render_block(bid, md, pg, md_html):
    """one text.md block: "### " a group heading (h2, the page's contents), "#### " an entry (h3); the rest the
    course's Markdown, tokens put back afterwards. Returns (html, group title or None)."""
    out, buf, group, k = [], [], None, 0

    def flush():
        if buf:
            out.append(pg.restore(md_html(pg.extract("\n\n".join(buf)), lambda *a, **kw: "")[0]))
            buf.clear()
    for para in re.split(r"\n\s*\n", md.strip()):
        head = para.strip()
        if head.startswith("#### ") or head.startswith("### "):
            flush()
            line, _, rest = head.partition("\n")
            lvl = 3 if line.startswith("#### ") else 2
            txt = line[lvl + 2:].strip()
            from .tokens import _md
            if lvl == 2:
                group = txt
                out.append(f'<h2 class="bs-g" id="{bid}-h">{_md(txt)}</h2>')
            else:
                k += 1
                out.append(f'<h3 class="bs-e" id="{bid}-{k}">{_md(txt)}</h3>')
            if rest.strip():
                buf.append(rest.strip())
        else:
            buf.append(para)
    flush()
    return "\n".join(out), group


def build_page(out, lang, items):
    """out/reading/basics/index.html (and media/) for this language; returns the page path"""
    from . import i18n
    from .build import md_blocks, md_html, sources_csv, write_derived_rows, _host, src_link, ko, PUBLISHABLE
    from .page import lang_bits
    from .reading import track
    tr = track(lang)
    page_json = json.loads((BASICS / "page.json").read_text())
    text = (BASICS / "text.md").read_text()
    if lang != "en":
        t = i18n.load(lang, NAME)
        page_json = i18n.localize(page_json, t)
        text = i18n.localize_text(text, t)
    parents = parents_map()
    dst_dir = out / SLUG
    if dst_dir.exists():
        shutil.rmtree(dst_dir)
    dst_dir.mkdir(parents=True)
    lessons = {slug: n for n, slug, d in items}
    pg = Page(dst_dir, lang, lessons, tr.get("ui", {}), parents, practice_on(out))
    blocks = md_blocks(text)
    sections, toc = [], []
    for bid, md in blocks.items():
        if bid == "hero":
            continue
        h, group = render_block(bid, md, pg, md_html)
        if not h.strip():
            continue
        if group:
            toc.append(f'<li><a href="#{bid}">{re.sub(r"<[^>]+>", "", group)}</a></li>')
        sections.append(f'<section class="blk bs-sec" id="{bid}"><div class="m prose">{h}</div></section>')
    body = "\n".join(sections)
    if pg.practice:     # the panel the drills' #practice=ID links open (reading-music 2026-12-02): one, in the section of
        i = body.rfind('<aside class="drills">')        # the last drills list, after its prose (outside the prose styles)
        k = body.find("</div></section>", i)
        if i < 0 or k < 0:
            raise SystemExit("basics: practice is on but no drills list to put the panel after")
        k += len("</div>")
        body = body[:k] + PRACTICE_PANEL + body[k:]
    hero = md_html(blocks.get("hero", ""), lambda *a, **k: "")[0]

    # citations: [[id,...]] numbered in order of first use, page top to bottom
    by_id = {x["id"]: x for x in page_json.get("sources", [])}
    order = {}

    def cite(mo):
        nums = []
        for sid in mo.group(1).split(","):
            sid = sid.strip()
            if sid not in by_id:
                raise SystemExit(f"basics: unknown source id {sid!r}")
            order.setdefault(sid, len(order) + 1)
            nums.append(order[sid])
        return '<sup class="c">' + ",".join(f'<a href="#src-{n}">{n}</a>' for n in nums) + "</sup>"
    rx = re.compile(r"\[\[([\w ,.-]+)\]\]")
    hero, body = rx.sub(cite, hero), rx.sub(cite, body)
    sources = "\n".join(
        f'<li id="src-{n}">{by_id[sid]["text"]}'
        f'{src_link(by_id[sid].get("url"))}</li>'
        for sid, n in sorted(order.items(), key=lambda kv: kv[1]))

    # credits: the parent row of every plate on the page (engravings inlined, sounds in media/)
    srcs_en = sources_csv()
    srcs = srcs_en
    if lang != "en":
        t = i18n.load(lang, "sources")
        srcs = {k: {**r, **{f: t[f"{k}.{f}"] for f in ("title", "creator", "date", "licence") if t.get(f"{k}.{f}")}}
                for k, r in srcs_en.items()}
    rows = []
    for sid in sorted({parents[p] for p in pg.used}, key=lambda s: list(srcs).index(s) if s in srcs else 1e9):
        r = srcs.get(sid)
        if not r:
            raise SystemExit(f"basics: plate parent {sid!r} has no SOURCES.csv row")
        if r.get("licence_class") not in PUBLISHABLE:
            raise SystemExit(f"basics: {sid}: licence {r.get('licence')!r} is not publishable")
        link = (f'<a href="{esc(r["source_url"])}">{esc(_host(r["source_url"]))}</a>' if r.get("source_url") else "")
        rows.append(f'<tr><td>{ko(esc(r["title"]))}</td><td>{ko(esc(r["creator"]))}</td><td>{esc(r["date"])}</td>'
                    f'<td>{ko(esc(r["licence"]))}</td><td>{link}</td></tr>')

    pj = page_json
    tpl = i18n.fill_template((COURSE / "content" / "_template" / "basics.html").read_text(), lang)
    fields = dict(lang_bits(SLUG), CENTRE=esc(tr["page"].get("kicker", "")))
    for k, v in fields.items():
        tpl = tpl.replace("{{" + k + "}}", v)
    rep = {"PLAIN_TITLE": esc(pj.get("plain_title") or re.sub(r"<[^>]+>", "", pj["title"])),
           "DESCRIPTION": esc(pj["description"]), "HREFLANG": fields["HREFLANG"],
           "KICKER": esc(tr["page"].get("kicker", "")).replace(" · ", "&nbsp;·&nbsp;"), "TITLE": pj["title"],
           "HERO": hero, "TOC": "\n".join(toc), "BODY": body, "SOURCES": sources, "CREDITS": "\n".join(rows),
           "N_SOURCES": str(len(order)),
           "FOOTER_SOURCES": esc(tr.get("ui", {}).get("footer_sources", ""))}
    for k, v in rep.items():
        tpl = tpl.replace(f"%%{k}%%", v)
    if pg.practice:     # studio's practice bundle: its stylesheet after the course's, its script after the plates'
        for a, b in PRACTICE_HEAD:
            if tpl.count(a) != 1:
                raise SystemExit(f"basics: practice: the template has {tpl.count(a)} of {a!r}, want 1")
            tpl = tpl.replace(a, a + "\n" + b)
    left = re.findall(r"\{\{[A-Za-z_]+(?::[\w.]+)?[^}]*\}\}|%%[A-Z_]+%%", tpl)
    if left:
        raise SystemExit(f"basics: unfilled {sorted(set(left))[:8]}")
    if "\u0000" in tpl:
        raise SystemExit("basics: a token placeholder was left in the page")
    unused = sorted(set(by_id) - set(order))
    if unused:
        print("basics: sources not cited (left out of the list):", ", ".join(unused))
    shutil.copy(COURSE / "src" / "web" / "plates.js", dst_dir / "plates.js")
    (dst_dir / "index.html").write_text(tpl)
    if lang == "en":      # SOURCES describes the English files; the Spanish page shares them (es-share)
        write_derived_rows(SLUG, dst_dir, pg.prov, srcs_en)
    n_snd = len(pg.sounded)
    print(f"basics ({lang}): {len(pg.used)} plates, {n_snd} with sound, {len(order)} sources, "
          f"{len(rows)} credit rows")
    print(f"basics ({lang}): drills " + (f"on: {pg.drills} rendered" if pg.practice else
          f"off: {pg.drills_off} {{{{drills}}}} token(s) rendered as nothing (no practice tool in this build)"))
    return dst_dir / "index.html"

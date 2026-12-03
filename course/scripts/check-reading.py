"""Q-READING: the Reading music track's content rules (course/content/reading/), checked on the source files.

    python3 -I scripts/check-reading.py [READING_DIR] [--final] [--only SLUG ...]

READING_DIR defaults to course/content/reading. Each lesson is a folder <n>-<slug>/ with text.md and lesson.json
(handoff/plans/reading-music-WRITER-BRIEF.md). The track's rules are TEACHING.md's, adapted (reading-music PLAN §7):

  R-SCENES   4 to 5 story scenes (story-1 .. story-N), each opening "### N. Title". lesson.json "max_scenes" may
             raise the 5 (director 2026-12-01: only lesson 0, 6 scenes after the pedagogy brief's outline).
  R-SOUND    sound, then name, then sign: in every scene the first new term (bold) comes after the scene's first
             sound or aid token (hear, visual, demo, choose/ask after a hear).
  R-TERMS    at most 2 new bold terms per scene; every bold term has a glossary entry in lesson.json. A lesson may
             raise the limit with lesson.json "max_new_terms" (director 2026-12-01: only lesson 0, the whole page as
             a map, where one scene names a note's head, stem, flag, beam and rest together; set 6 there).
  R-PACE     at most 150 words of main text before a scene's first hear/see/do token and between two of them
             (folds ":::more" ... ":::" and headings not counted).
  R-AID      every scene has at least one {{visual ...}}; every visual has a listening target after its first "|".
  R-INTERACT at least 3 interactive moments per lesson: choose, ask, demo, visual ab/spot/highlight, a tapalong quiz,
             practice rounds.
  R-CLOSE    a now-you-can-read block with exactly 3 "- " items; a read-aloud block; a practice block with 2-8
             {{practice}} rounds, plus 3-10 more after a "### Read it cold" heading (the capstone's cold read).
  R-REFS     every hear/visual/practice TRACK is a track id in lesson.json, a demo-NAME of lesson.json demos, or a
             ch:SLUG/TRACK of a course chapter; every [[cite]] id is in sources; numeric hear spans last 3-15 s.
  R-RENDER   a track with "render" names "score played by computer" in its rec line.
  R-DEEPER   every @@ deeper-* block is listed in lesson.json "deeper" (else it never renders), and every listed one exists.
  R-BASICS   the basics page (basics/): every {{plate}} is defined in plates.md and captioned, every see= link points at a
             scene or listed Deeper block that exists, every [[cite]] is in page.json; lesson plate placeholders name real plates;
             a lesson's {{plate ID | caption}} names a real plate (EN and ES svg), has a caption and no see=, and is a
             paragraph of its own (fail-first on a copy: unknown plate, see= in a lesson, inline token give 5 findings).
  R-PATHS    no machine path (/home/..., .claude/worktrees/<name>, /tmp/claude...) in any file of a lesson folder.
  R-LINKS    every relative link is source-relative, ../<lesson>/text.md, ../basics/text.md (the basics page) or
             ../../<chapter>/text.md, or a #anchor, so it
             opens in the repository too; reading.site_links turns it into the page link (Route A). Fails first on page
             links (../how-to-listen/index.html, ../reading-4-keys/index.html: dead in the repository view).
  R-BARS     with --final: no "bars:" span or "bar:" cue left (they must be converted to seconds first).
  R-SRCLINK  with --out BUILT_TREE: no lesson page links a source text.md (site_links missed it).
  R-HELD     with --out BUILT_TREE: no page, media file or reference of a held lesson (reading.json "held" not in
             "ship"): its page slug, track sources and render/score folders (director 2026-11-29: until the owner's OK the
             public build carries no Chopin file, not even unlinked). Not for a READING_PREVIEW tree.

Exit 1 on any finding. Proof of failing first: scripts/check-reading.py on handoff fixtures (see the lane's notes).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
TOKEN = re.compile(r"\{\{(hear|visual|demo|choose|ask|practice)\b([^}]*)\}\}")
BOLD = re.compile(r"\*\*([^*]+)\*\*")
CITE = re.compile(r"\[\[([\w ,.-]+)\]\]")     # the build's own citation pattern (build.py)
WORD = re.compile(r"[A-Za-zÀ-ÿ0-9'’♯♭-]+")
MACHINE_PATH = re.compile(r"/home/[\w.-]+|\.claude/worktrees/[\w-]+|/tmp/claude[\w/-]*")
INTERACTIVE = ("choose", "ask", "demo")
# a bar span still to be converted to seconds (a highlight's "bars:A-B" is a score span and stays)
LEFT_BARS = re.compile(r"\{\{(?:hear|practice\s+\w+|visual\s+(?!highlight\b)\w+)\s[^}|]*\bbars:\d")


def blocks(text):
    out, cur, name = {}, [], None
    for line in text.splitlines():
        m = re.match(r"^@@ (\S+)\s*$", line)
        if m:
            if name:
                out[name] = "\n".join(cur)
            name, cur = m.group(1), []
        else:
            cur.append(line)
    if name:
        out[name] = "\n".join(cur)
    return out


def strip_folds(body):
    return re.sub(r"^:::more.*?^:::\s*$", "", body, flags=re.S | re.M)


def chapter_tracks():
    ids = {}
    for f in (COURSE / "content").glob("*/chapter.json"):
        try:
            d = json.load(open(f))
        except Exception:  # noqa: BLE001
            continue
        ids[f.parent.name] = {t["id"] for t in d.get("tracks", [])}
    return ids


def check_lesson(ldir, final, chapters):
    fs = []
    name = ldir.name
    tx, lj = ldir / "text.md", ldir / "lesson.json"
    if not tx.exists() or not lj.exists():
        return [f"{name}: text.md or lesson.json missing"]
    text = re.sub(r"<!--.*?-->", "", tx.read_text(), flags=re.S)     # as build.md_blocks: comments are not shipped
    les = json.load(open(lj))
    b = blocks(text)
    tracks = {t["id"]: t for t in les.get("tracks", [])}
    demos = {v["name"] for d in les.get("demos", []) for v in d.get("pair", []) if "name" in v}
    gloss = set()
    for g in les.get("glossary", []):     # "Upbeat (pickup)" answers to "upbeat" and "pickup" too
        t = re.sub(r"\s+", " ", g["term"].lower()).strip()
        gloss.add(t)
        gloss.update(x.strip() for x in re.split(r"[()]", t) if x.strip())
    sources = {s["id"] for s in les.get("sources", [])}

    scenes = sorted((k for k in b if re.fullmatch(r"story-\d+", k)), key=lambda k: int(k.split("-")[1]))
    top = int(les.get("max_scenes", 5))   # 5, or the lesson's own documented limit (lesson 0: 6, the brief's outline)
    if not 4 <= len(scenes) <= top:
        fs.append(f"R-SCENES {name}: {len(scenes)} scenes (want 4-{top})")
    n_inter = 0
    for k in scenes:
        body = strip_folds(b[k])
        first = body.strip().splitlines()[0] if body.strip() else ""
        if not re.match(rf"^### {k.split('-')[1]}\. \S", first):
            fs.append(f"R-SCENES {name}/{k}: does not open with '### {k.split('-')[1]}. Title'")
        toks = list(TOKEN.finditer(body))
        bolds = list(BOLD.finditer(body))
        if len(bolds) > int(les.get("max_new_terms", 2)):   # 2, or the lesson's own documented limit (lesson 0)
            fs.append(f"R-TERMS {name}/{k}: {len(bolds)} new bold terms ({', '.join(x.group(1) for x in bolds)})")
        for x in bolds:
            if re.sub(r"\s+", " ", x.group(1).strip().lower()) not in gloss:
                fs.append(f"R-TERMS {name}/{k}: bold term '{x.group(1)}' has no glossary entry")
        sound = [t for t in toks if t.group(1) in ("hear", "visual", "demo")]
        if bolds and (not sound or bolds[0].start() < sound[0].start()):
            fs.append(f"R-SOUND {name}/{k}: '{bolds[0].group(1)}' is named before the scene's first sound or aid")
        if not any(t.group(1) == "visual" for t in toks):
            fs.append(f"R-AID {name}/{k}: no {{{{visual}}}} aid")
        # pacing: words of prose between tokens (headings removed)
        prose = re.sub(r"^###.*$", "", body, flags=re.M)
        pos = 0
        for t in list(TOKEN.finditer(prose)) + [None]:
            seg = prose[pos:t.start()] if t else prose[pos:]
            n = len(WORD.findall(re.sub(r"\[\[[^\]]*\]\]", "", seg)))
            if n > 150 and t is not None:
                fs.append(f"R-PACE {name}/{k}: {n} words before a token")
            elif n > 150 and t is None and pos == 0:
                fs.append(f"R-PACE {name}/{k}: {n} words and no token")
            if t:
                pos = t.end()
        n_inter += sum(1 for t in toks if t.group(1) in INTERACTIVE)
        n_inter += sum(1 for t in toks if t.group(1) == "visual" and re.match(r"\s*(ab|spot|highlight)\b", t.group(2)))

    for need in ("hero", "story-intro", "read-aloud", "now-you-can-read", "practice"):
        if need not in b:
            fs.append(f"R-CLOSE {name}: block @@ {need} missing")
    listed = [x.get("block") for x in les.get("deeper", [])]   # a Deeper block not listed here never renders
    for k in b:
        if k.startswith("deeper-") and k not in listed:
            fs.append(f"R-DEEPER {name}: block @@ {k} is not in lesson.json \"deeper\" (it would not render)")
    for k in listed:
        if k not in b:
            fs.append(f"R-DEEPER {name}: lesson.json \"deeper\" lists {k}, which text.md does not have")
    if "now-you-can-read" in b:
        items = [ln for ln in b["now-you-can-read"].splitlines() if ln.startswith("- ")]
        if len(items) != 3:
            fs.append(f"R-CLOSE {name}: now-you-can-read has {len(items)} items (want 3)")
    if "practice" in b:
        main, _, cold = b["practice"].partition("### Read it cold")   # the track's capstone: a cold read (owner 2026-11-29)
        rounds = [t for t in TOKEN.finditer(main) if t.group(1) == "practice"]
        if not 2 <= len(rounds) <= 8:   # (owner 2026-11-29: every taught topic practised)
            fs.append(f"R-CLOSE {name}: practice has {len(rounds)} rounds (want 2-8)")
        cold_rounds = [t for t in TOKEN.finditer(cold) if t.group(1) == "practice"]
        if cold and not 3 <= len(cold_rounds) <= 10:
            fs.append(f"R-CLOSE {name}: the cold read has {len(cold_rounds)} rounds (want 3-10)")
        n_inter += len(rounds) + len(cold_rounds)
    n_inter += sum(1 for t in tracks.values() if (t.get("quiz") or {}).get("type") == "tapalong")
    if n_inter < 3:
        fs.append(f"R-INTERACT {name}: {n_inter} interactive moments (want 3+)")

    for t in TOKEN.finditer(text):
        kind, args = t.group(1), t.group(2).split("|")[0].split()
        if kind == "visual" and len(args) >= 2:
            ref = args[1]
            if "|" not in t.group(2):
                fs.append(f"R-AID {name}: visual without a listening target: {t.group(0)[:60]}")
        elif kind in ("hear", "practice") and args:
            ref = args[0] if kind == "hear" else (args[1] if len(args) > 1 else "")
        else:
            continue
        if ref.startswith("demo-"):
            if ref[5:] not in demos:
                fs.append(f"R-REFS {name}: {ref} is not a demo variant in lesson.json")
        elif ref.startswith("ch:"):
            slug, _, tid = ref[3:].partition("/")
            if tid not in chapters.get(slug, set()):
                fs.append(f"R-REFS {name}: {ref} is not a course chapter track")
        elif ref and ref not in tracks and not ref.startswith(("staff", "bars", "keysig", "clef")):
            fs.append(f"R-REFS {name}: track '{ref}' not in lesson.json")
        span = args[1] if kind == "hear" and len(args) > 1 else next(
            (a for a in args[2:] if re.fullmatch(r"[\d.]+-[\d.]+", a)), None) if kind == "practice" else None
        if span:     # practice rounds become hear buttons (reading.py), so the same 3-15 s rule holds
            m = re.fullmatch(r"([\d.]+)-([\d.]+)", span)
            if m:
                d = float(m.group(2)) - float(m.group(1))
                if not 3 <= d <= 15.05:
                    fs.append(f"R-REFS {name}: {kind} {ref} {span} lasts {d:.1f} s (want 3-15)")
    def strings(x):
        if isinstance(x, str):
            yield x
        elif isinstance(x, dict):
            for v in x.values():
                yield from strings(v)
        elif isinstance(x, list):
            for v in x:
                yield from strings(v)
    for c in CITE.findall(text + "\n".join(strings(les))):
        for cid in c.split(","):
            if cid.strip() and cid.strip() not in sources:
                fs.append(f"R-REFS {name}: citation [[{cid.strip()}]] not in sources")
    for tid, t in tracks.items():
        if t.get("render") and "score played by computer" not in (t.get("rec") or "").lower():
            fs.append(f"R-RENDER {name}: track {tid} is a render but its rec line doesn't say 'score played by computer'")
    # R-LINKS (Route A: lessons at /listen/reading-<n>-<slug>/): a relative link goes to ../<chapter>/index.html,
    # ../reading-<lesson>/index.html or a #scene anchor on the page; anything else is dead on the site
    lessons_here = {p.name for p in ldir.parent.iterdir() if p.is_dir() and re.match(r"\d+-", p.name)}
    for href in re.findall(r'(?:\]\(|href=")([^)"\s]+)', text):
        if href.startswith(("#", "http://", "https://", "mailto:")):
            continue
        m = re.fullmatch(r"(\.\./(?:\.\./)?)([\w-]+)/text\.md(#[\w-]+)?", href)
        ok = bool(m) and ((m.group(1) == "../" and m.group(2) in lessons_here)
                          or (m.group(1) == "../" and m.group(2) == "basics"
                              and (ldir.parent / "basics" / "page.json").exists())
                          or (m.group(1) == "../../" and m.group(2) in chapters
                              and (COURSE / "content" / m.group(2) / "text.md").exists()))
        if not ok:
            fs.append(f"R-LINKS {name}: link '{href}' (want ../<lesson>/text.md or ../../<chapter>/text.md: "
                      f"source-relative, so it opens in the repository; the generator writes the page link)")
    # R-PATHS: no machine path or worktree name in any file of the lesson (notes too: the folder is public source)
    for f in sorted(ldir.rglob("*")):
        if f.is_file() and f.suffix in (".md", ".json", ".ly", ".txt"):
            for m in MACHINE_PATH.finditer(f.read_text(errors="replace")):
                fs.append(f"R-PATHS {name}/{f.relative_to(ldir)}: '{m.group(0)}' (write it repo-relative)")
    if final:
        if LEFT_BARS.search(text):
            fs.append(f"R-BARS {name}: bars: spans left in text.md")
        if re.search(r'"t":\s*"bar:', json.dumps(les)):
            fs.append(f"R-BARS {name}: bar: cues left in lesson.json")
    return fs


def held_markers(root):
    """for every held lesson not shipped (reading.json "held" minus "ship"): the strings that must not occur in a public
    build: its page slug, its tracks' source ids, and the folder names of its renders and scores"""
    tr = json.loads((root / "reading.json").read_text())
    marks = {}
    shipped = set(tr.get("ship", []))
    keep = set()      # sources a shipped lesson also uses are allowed
    for s in shipped:
        lj = root / s / "lesson.json"
        if lj.exists():
            keep |= {t.get("source") for t in json.load(open(lj)).get("tracks", [])}
    for s in tr.get("held", []):
        if s in shipped:
            continue
        ms = {"reading-" + s}
        lj = root / s / "lesson.json"
        if lj.exists():
            for t in json.load(open(lj)).get("tracks", []):
                if t.get("source") and t["source"] not in keep:
                    ms.add(t["source"])
                for pth in (t.get("render"), (t.get("score") or {}).get("svg"), (t.get("score") or {}).get("sync")):
                    if pth and "work/reading/" in pth:
                        ms.add(pth.split("work/reading/")[1].split("/")[0])
        marks[s] = ms
    return marks


def check_landing(out):
    """R-LAND: the landing's lesson list shows one number per item and the title and description as separate elements
    (films and director 2026-11-29: the number printed twice, title and description ran together): no <ol> counter
    (unless list-style:none), no separate number element, exactly one heading (the "Lesson N: title" link) and one <p>
    per item"""
    fs = []
    for land in sorted(out.rglob("reading/index.html")):
        rel = str(land.relative_to(out))
        s = land.read_text(errors="replace")
        m = re.search(r'<(ol|ul)\b([^>]*\brd-lessons\b[^>]*)>(.*?)</\1>', s, re.S)
        if not m:
            fs.append(f"R-LAND {rel}: no lesson list (class rd-lessons)")
            continue
        if m.group(1) == "ol" and "list-style:none" not in m.group(2).replace(" ", ""):
            fs.append(f"R-LAND {rel}: the lesson list is a numbered <ol>: its counter adds a second number")
        items = re.findall(r"<li\b[^>]*>(.*?)</li>", m.group(3), re.S)
        if not items:
            fs.append(f"R-LAND {rel}: the lesson list has no items")
        for i, it in enumerate(items, 1):
            if re.search(r'class="[^"]*\brd-n\b', it):
                fs.append(f"R-LAND {rel}: item {i} has a separate number element")
            nh = len(re.findall(r"<h[2-4]\b", it))
            npar = len(re.findall(r"<p\b", it))
            if nh != 1 or npar != 1:
                fs.append(f"R-LAND {rel}: item {i} has {nh} heading(s) and {npar} paragraph(s) (want 1 and 1)")
    return fs


def check_out(out, root):
    """R-HELD: no held lesson's page, media or reference anywhere in a built (public) tree; R-LAND (check_landing)"""
    fs = check_landing(out)
    marks = held_markers(root)
    allm = {m: s for s, ms in marks.items() for m in ms}
    for p in out.rglob("*"):
        rel = str(p.relative_to(out))
        for m, s in allm.items():
            if m in rel:
                fs.append(f"R-HELD {s}: built file {rel} (held lesson, not shipped)")
        if p.is_file() and p.suffix in (".html", ".js", ".json", ".css", ".txt", ".csv", ".xml"):
            text = p.read_text(errors="replace")
            for m, s in allm.items():
                if m in text:
                    fs.append(f"R-HELD {s}: '{m}' referenced in {rel}")
            # R-SRCLINK: a lesson page links pages, never the source text.md (course lane 42b9f03: the build localized
            # the ES lesson text after site_links, and ../4-keys/text.md shipped on the Spanish pages)
            if p.suffix == ".html" and "/reading-" in "/" + rel:
                for h in re.findall(r'href="([^"#]*text\.md[^"]*)"', text):
                    fs.append(f"R-SRCLINK {rel}: source link '{h}' on a built page (want the page link)")
    return fs


def main(argv):
    if "--out" in argv:     # check a BUILT tree for held lessons (public builds; skip it for a READING_PREVIEW tree)
        i = argv.index("--out")
        out = Path(argv[i + 1])
        rest = argv[:i] + argv[i + 2:]
        root = Path(rest[0]) if rest else COURSE / "content" / "reading"
        fs = check_out(out, root)
        for f in fs[:50]:
            print("  " + f)
        print(f"check-reading --out {out}: {len(fs)} findings (R-HELD, R-LAND, R-SRCLINK)")
        return 1 if fs else 0
    final = "--final" in argv
    only = set()
    args = [a for a in argv if a != "--final"]
    if "--only" in args:
        i = args.index("--only")
        only, args = set(args[i + 1:]), args[:i]
    root = Path(args[0]) if args else COURSE / "content" / "reading"
    chapters = chapter_tracks()
    lessons = sorted(p for p in root.iterdir() if p.is_dir() and re.match(r"\d+-", p.name))
    findings, n = [], 0
    for ld in lessons:
        if only and ld.name not in only:
            continue
        n += 1
        f = check_lesson(ld, final, chapters)
        findings += f
        print(f"{'PASS' if not f else 'FAIL'}  {ld.name}" + (f" ({len(f)} findings)" if f else ""))
    if (root / "basics").is_dir() and not only:
        f = check_basics(root)
        findings += f
        print(f"{'PASS' if not f else 'FAIL'}  basics" + (f" ({len(f)} findings)" if f else ""))
    for f in findings:
        print("  " + f)
    print(f"check-reading: {n} lessons, {len(findings)} findings{' (final)' if final else ''}")
    return 1 if findings else 0


PLATE_TOKEN = re.compile(r"\{\{plate\s+([\w-]+)\s*\|([^}]*)\}\}")
PLATE_NOTE = re.compile(r"<!--\s*plate:\s*([^>]*?)\s*-->")


def check_basics(root):
    """R-BASICS: the basics page (reading/basics/). Every {{plate ID | see=... | caption}} names a plate defined in
    plates.md and has a caption; every see= is ../<lesson>/text.md#scene-N (N <= the lesson's scenes) or
    #deeper-<id> (a block the lesson has and lists); every [[cite]] is in page.json sources; every
    <!-- plate: ... --> placeholder left in a lesson names a plate in plates.md."""
    fs, b = [], root / "basics"
    plates = set(re.findall(r"^\*\*(p-[\w-]+)\*\*", (b / "plates.md").read_text(), re.M))
    text = re.sub(r"<!--.*?-->", "", (b / "text.md").read_text(), flags=re.S)   # the header comment shows a sample token
    page = json.loads((b / "page.json").read_text())
    sources = {s["id"] for s in page.get("sources", [])}
    lessons = {p.name: p for p in root.iterdir() if p.is_dir() and re.match(r"\d+-", p.name)}
    blocks = {}
    for name, p in lessons.items():
        les = json.loads((p / "lesson.json").read_text())
        ids = set(re.findall(r"^@@ ([\w-]+)", (p / "text.md").read_text(), re.M))
        listed = {x.get("block") for x in les.get("deeper", [])}
        blocks[name] = {k for k in ids if not k.startswith("deeper-") or k in listed}
    seen = 0
    for m in PLATE_TOKEN.finditer(text):
        seen += 1
        pid, parts = m.group(1), [x.strip() for x in m.group(2).split("|")]
        if pid not in plates:
            fs.append(f"R-BASICS plate {pid} is not defined in plates.md")
        see = [x for x in parts if x.startswith("see=")]
        caps = [x for x in parts if x and not x.startswith("see=")]
        if not caps:
            fs.append(f"R-BASICS plate {pid}: no caption")
        for s in see:
            lm = re.fullmatch(r"see=\.\./([\w-]+)/text\.md#(scene-(\d+)|deeper-[\w-]+)", s)
            if not lm or lm.group(1) not in lessons:
                fs.append(f"R-BASICS plate {pid}: {s} is not ../<lesson>/text.md#scene-N or #deeper-<id>")
                continue
            target = f"story-{lm.group(3)}" if lm.group(3) else lm.group(2)
            if target not in blocks[lm.group(1)]:
                fs.append(f"R-BASICS plate {pid}: {s} points at a block {lm.group(1)} does not have (or does not list)")
    if seen == 0:
        fs.append("R-BASICS no {{plate}} in basics/text.md")
    for c in re.finditer(r"\[\[([^\]]+)\]\]", text):
        for cid in c.group(1).split(","):
            if cid.strip() not in sources:
                fs.append(f"R-BASICS citation [[{cid.strip()}]] not in basics/page.json sources")
    for name, p in lessons.items():
        for m in PLATE_NOTE.finditer((p / "text.md").read_text()):
            for pid in [x.strip() for x in m.group(1).split(",") if x.strip()]:
                if pid not in plates:
                    fs.append(f"R-BASICS {name}: placeholder names plate {pid}, not in plates.md")
        # a plate in a lesson (course lane's token, 2026-12-01): {{plate ID | caption}}, its own paragraph, no see= (it
        # sits in the lesson it would link to), drawn in both languages
        lt = (p / "text.md").read_text()
        for m in PLATE_TOKEN.finditer(lt):
            pid, parts = m.group(1), [x.strip() for x in m.group(2).split("|") if x.strip()]
            if pid not in plates:
                fs.append(f"R-BASICS {name}: plate {pid} is not defined in plates.md")
            if any(x.startswith("see=") for x in parts):
                fs.append(f"R-BASICS {name}: plate {pid} has a see= link (a lesson's plate needs none)")
            if not [x for x in parts if not x.startswith("see=")]:
                fs.append(f"R-BASICS {name}: plate {pid}: no caption")
            for suf in (".svg", ".es.svg"):
                if not (b / "plates" / f"{pid}{suf}").exists():
                    fs.append(f"R-BASICS {name}: plate {pid}: basics/plates/{pid}{suf} missing")
            before, after = lt[:m.start()], lt[m.end():]
            if not (before.endswith("\n\n") and (after.startswith("\n\n") or after.startswith("\n@@") or not after.strip())):
                fs.append(f"R-BASICS {name}: plate {pid} is not a paragraph of its own")
    return fs


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

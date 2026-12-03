"""The teaching rubric's scriptable checks (course/TEACHING.md, "Checks the build runs") on built chapters.

    PYTHONPATH=src .venv/bin/python scripts/check-teaching.py [--strict] [OUT_DIR] [slug ...]

Reads out/<slug>/index.html and data.js plus content/<slug>/chapter.json. Prints, per chapter, each check as
meets / FIX with the evidence. With --strict it exits 1 when a hard check fails (the build gate once every chapter is
revised); judgement items (sound words, feeling words, reading grade) are reported, never failed.
"""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
WORDS_MAX = 150           # rules 14 and the cycle: main-text words between two things to hear, see or do
TERMS_MAX = 2             # rule 2: new bold terms per scene
INTERACTIVES_MIN = 3      # rule 16
EARLIER_LINKS_MIN = 2     # link step
GRADE_MAX = 10.0          # plain text: about grade 9, reported above 10
SOUND_WORDS = re.compile(r"\b(bright|brighter|dark(?:er)? tone|smooth|smoother|warm|warmer|mellow|harsh|brassy|"
                         r"cuts? through|piercing|sweet(?:er)?|rich(?:er)? tone|hollow|reedy|buzz(?:es|y)?|thin(?:ner)? sound|"
                         r"punchy|crisp|muddy|lush)\b", re.I)
FEELING_WORDS = re.compile(r"\b(means|expresses|is (?:sad|happy|joyful|tragic|angry)|sounds (?:sad|happy|angry))\b", re.I)
NOTATION = re.compile(r"\b(?:bar|bars|measure) \d+\b|\b[A-G][#b♯♭]?(?:maj7|m7|dim|aug|7)\b|\b(?:ii|iii|IV|V7|vi|vii°)\b")
TOKENS = {"hear", "ask", "choose", "vis", "demo"}      # the hear / see / do elements


def classes(attrs):
    return set((dict(attrs).get("class") or "").split())


class Walk(HTMLParser):
    """Linear walk of a chapter page: scene boundaries, tokens, main-text words, bold terms, figures, links."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.events = []          # (kind, value, section, scene)
        self.stack = []           # (tag, skip, token)
        self.section = None
        self.scene = None
        self.cap = None

    def skipping(self):
        return any(s for _, s, _ in self.stack)

    def in_token(self):
        return any(t for _, _, t in self.stack)

    def handle_starttag(self, tag, attrs):
        a, c = dict(attrs), classes(attrs)
        if tag in ("br", "img", "input", "meta", "link", "hr", "source"):
            if tag == "img" and not self.skipping():
                self.events.append(("img", a.get("alt", ""), self.section, self.scene))
            return
        if tag == "section" and a.get("id") and "blk" in c:
            self.section = a["id"]
            self.scene = None
        if a.get("data-mu", "").startswith("scene-"):
            self.scene = a["data-mu"]
        elif a.get("data-scene", "").startswith("scene-"):      # a scene's staff plate (design spec 3.7)
            self.scene = a["data-scene"]
        skip = tag in ("script", "style", "nav", "header", "footer") or bool(c & {"sn", "sn-m", "sources", "rail", "more", "sp-notes", "sp-card", "hear-from"})   # a fold is optional reading; the spread column repeats notes and clips (spec 3.13)
        token = None
        if tag == "button" and "hear" in c:
            token = "hear"
        elif tag == "aside" and c & {"ask", "choose"}:
            token = "ask" if "ask" in c else "choose"
        elif tag == "figure" and "vis" in c:
            token = "vis-ab" if c & {"vis-ab", "vis-spot", "vis-voices"} else "vis"     # A/B, SpotIt and the voices aid (each entry plays alone) are interactive
        elif tag == "section" and {"demo", "in-scene"} <= c:
            token = "demo"
        if token and not self.in_token() and not self.skipping():
            self.events.append(("token", token, self.section, self.scene))
        if tag == "strong" and not self.skipping() and not self.in_token():
            self.events.append(("bold-start", "", self.section, self.scene))
        if tag == "a" and a.get("href") and not self.skipping():
            self.events.append(("link", a["href"], self.section, self.scene))
        if tag == "figure" and "fig" in c:
            self.cap = ""
        if tag == "p":
            self.events.append(("para", "", self.section, self.scene))
        self.stack.append((tag, skip, token))

    def handle_endtag(self, tag):
        while self.stack:
            t, _, _ = self.stack.pop()
            if t == "strong" and not self.skipping() and not self.in_token():
                self.events.append(("bold-end", "", self.section, self.scene))
            if t == "figure" and self.cap is not None:
                self.events.append(("figcap", self.cap, self.section, self.scene))
                self.cap = None
            if t == tag:
                break

    def handle_data(self, d):
        if self.cap is not None and any(t == "figcaption" for t, _, _ in self.stack):
            self.cap += d          # captions count even inside a fold (rule 17 holds for every image)
            return
        if self.skipping():
            return
        if self.in_token():
            return
        if any(t in ("p", "li", "strong", "em", "h3") for t, _, _ in self.stack):
            self.events.append(("text", d, self.section, self.scene))


def syllables(w):
    w = w.lower().strip(".,;:!?\"'()")
    if not w:
        return 0
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups) - (1 if w.endswith("e") and len(groups) > 1 else 0)
    return max(1, n)


def grade(text):
    sents = [s for s in re.split(r"[.!?]+\s", text) if s.strip()]
    words = re.findall(r"[A-Za-z][A-Za-z'’-]*", text)
    if not sents or not words:
        return 0.0, 0.0
    syl = sum(syllables(w) for w in words)
    return 0.39 * len(words) / len(sents) + 11.8 * syl / len(words) - 15.59, len(words) / len(sents)


def glossary_all():
    out = {}
    for cj in sorted(COURSE.glob("content/*/chapter.json")):
        if cj.parent.name.startswith(("_", "zz-")):
            continue
        d = json.loads(cj.read_text())
        for g in d.get("glossary", []):
            out.setdefault(g["term"].lower(), {})[cj.parent.name] = re.sub(r"<[^>]+>|\[\[[^\]]*\]\]", "", g["html"]).strip()
    return out


def story_text_all(w):
    return " ".join(e[1] for e in w.events if e[0] == "text" and e[2] in ("story", "how", "think", "close"))


def check(out, slug, numbers):
    page = (out / slug / "index.html").read_text()
    cj = json.loads((COURSE / "content" / slug / "chapter.json").read_text())
    w = Walk()
    w.feed(page)
    res = []       # (hard, rule, ok, note)

    def r(hard, rule, ok, note=""):
        res.append((hard, rule, ok, note))

    scenes = []
    for e in w.events:
        if e[3] and e[2] == "story" and (not scenes or scenes[-1] != e[3]):
            if e[3] not in scenes:
                scenes.append(e[3])
    gl = set()
    for g in cj.get("glossary", []):          # "Pulse (beat)", "Chord and harmony": every name in the entry counts
        gl |= {x.strip() for x in re.split(r"[(),/]| and | or ", g["term"].lower()) if x.strip()} | {g["term"].lower()}

    def in_gl(t):
        t = t.lower().strip()
        return any(v in gl for v in (t, t[:-1] if t.endswith("s") else t, t[:-2] if t.endswith("es") else t))
    gl_all = glossary_all()
    # per scene: sound, visual, words between tokens, bold terms
    for sc in scenes:
        ev = [e for e in w.events if e[3] == sc and e[2] == "story"]
        toks = [e[1] for e in ev if e[0] == "token"]
        hears = sum(t in ("hear", "demo") for t in toks)
        visuals = sum(t in ("vis", "vis-ab", "demo") for t in toks)
        run, worst, first_hear_seen, bold, terms, term_before_sound = 0, 0, False, None, [], []
        for e in ev:
            if e[0] == "token":
                worst, run = max(worst, run), 0
                if e[1] in ("hear", "demo", "vis-ab"):   # an A/B, tap or voices aid plays its sound (rule 1 counts it)
                    first_hear_seen = True
            elif e[0] == "text":
                run += len(e[1].split())
                if bold is not None:
                    bold += e[1]
            elif e[0] == "bold-start":
                bold = ""
            elif e[0] == "bold-end" and bold is not None:
                terms.append(bold.strip())
                if not first_hear_seen:
                    term_before_sound.append(bold.strip())
                bold = None
        worst = max(worst, run)
        n = sc.split("-")[1]
        r(True, f"scene {n}: a sound control", hears > 0, f"{hears} hear")
        r(True, f"scene {n}: a visual aid (rule 15)", visuals > 0, f"{visuals} visual")
        r(True, f"scene {n}: <= {WORDS_MAX} words between hear/see/do (rule 14)", worst <= WORDS_MAX, f"longest run {worst} words")
        terms = list(dict.fromkeys(terms))   # a term bolded twice is one term
        r(True, f"scene {n}: <= {TERMS_MAX} new bold terms (rule 2)", len(terms) <= TERMS_MAX, ", ".join(terms) or "none")
        missing = [t for t in terms if not in_gl(t)]
        r(True, f"scene {n}: bold terms in the glossary", not missing, ", ".join(missing))
        r(True, f"scene {n}: terms come after a sound (rule 1)", not term_before_sound, ", ".join(dict.fromkeys(term_before_sound)))
    # chapter level
    toks = [e for e in w.events if e[0] == "token"]
    inter_scenes = {e[3] for e in toks if e[1] in ("vis-ab", "demo") and e[2] == "story"}
    need = -(-len(scenes) // 3)
    r(True, "an interactive aid in at least one scene in three (spec 3.4)", len(inter_scenes) >= need, f"{len(inter_scenes)} of {len(scenes)} scenes, need {need}")
    inter = sum(e[1] in ("ask", "choose", "demo", "vis-ab") for e in toks)
    r(True, f">= {INTERACTIVES_MIN} interactive moments beyond the players (rule 16)", inter >= INTERACTIVES_MIN, f"{inter}")
    first_scene_i = next((i for i, e in enumerate(w.events) if e[3]), len(w.events))
    early = [e for e in w.events[:first_scene_i] if e[0] == "token" and e[1] == "hear"]
    r(True, "a sound control on the first screen (before scene 1)", bool(early), f"{len(early)}")
    think = [e for e in toks if e[2] == "think"]
    r(True, "think-aloud block with sound (rule 8)", bool(think), f"{len(think)} tokens in #think")
    close = re.search(r'<section class="blk" id="close".*?</section>', page, re.S)
    items = re.findall(r"<li>(.*?)</li>", close.group(0), re.S) if close else []
    linked = [i for i in items if 'class="hear"' in i or 'href="#' in i]
    r(True, '"now you can hear" with exactly 3 linked items (rule 13)', len(items) == 3 and len(linked) == 3,
      f"{len(items)} items, {len(linked)} with a sound or link" if close else "no #close block")
    whole = any(t.get("whole") for t in cj.get("tracks", [])) or bool(re.search(r"whole hearing|straight through|from start to finish", page, re.I))
    r(True, "a whole hearing (rule 9)", whole)
    me = numbers.get(slug, 0)
    hrefs = [e[1] for e in w.events if e[0] == "link"]
    other = {m.group(1) for h in hrefs for m in [re.match(r"\.\./([\w-]+)/", h)] if m and m.group(1) in numbers}
    by_num = {v: k for k, v in numbers.items()}     # "chapter 3" in the prose counts too, linked or not (unbuilt chapters stay text)
    other |= {by_num[int(n)] for n in re.findall(r"\b[Cc]hapters? (\d{1,2})\b", story_text_all(w)) if int(n) in by_num and int(n) != me}
    earlier = {s for s in other if numbers[s] < me}
    if me < EARLIER_LINKS_MIN:      # chapters 0 and 1 have fewer than two chapters before them: forward links count
        earlier = other
    r(True, f">= {EARLIER_LINKS_MIN} links to {'earlier' if me >= EARLIER_LINKS_MIN else 'other'} chapters", len(earlier) >= EARLIER_LINKS_MIN,
      ", ".join(sorted(earlier)))
    caps = [e[1] for e in w.events if e[0] == "figcap" and e[2] in ("story", "how", "think")]
    nolook = [c.strip()[:50] for c in caps if not re.search(r"\blook (at|for)\b", c, re.I)]
    r(True, "every story image says what to look at (rule 17)", not nolook, f"{len(nolook)} of {len(caps)} without 'Look at'")
    r(True, "nothing autoplays (rule 12)", " autoplay" not in page)
    # a clip button ends a sentence or stands on its own line, never mid-clause (director 2026-11-24): what follows an
    # inline button in its paragraph is nothing, a full stop, or a new sentence
    mid = []
    for para in re.findall(r"<p\b[^>]*>(.*?)</p>", page, re.S):
        for m in re.finditer(r'<button type="button" class="hear"[^>]*>.*?<span class="hear-l">(.*?)</span>.*?</button>', para, re.S):
            rest = re.sub(r'^\s*<span class="hear-from[^"]*">.*?</span>(?=\s|<|$)', "", para[m.end():], count=1, flags=re.S)   # a borrowed clip's source line
            after = re.sub(r"<[^>]+>", "", rest).lstrip()
            if after and not (after[0] in ".!?" or after[0].isupper() or after[0] == "\u201c"):
                mid.append(m.group(1)[:40])
    r(True, "clip buttons end a sentence, never mid-clause", not mid, "; ".join(mid))
    tasks = [t["id"] for t in cj.get("tracks", []) if not (t.get("quiz") or any(c.get("ask") for c in t.get("cues", [])))]
    held = [f'{t["id"]} (quiz held: {t["quiz"]["held"]})' for t in cj.get("tracks", []) if (t.get("quiz") or {}).get("held")]
    r(True, "every guided record has a task or a hidden-answer question (rule 7)", not tasks, ", ".join(tasks) + ("; " if tasks and held else "") + "; ".join(held))
    # design 15493d1 (Spring re-timed, quiz left on the old clock): in the SHIPPED data, a quiz about form taps the starts
    # of sections (measured on the audio, MEASURE.md; design checked them on the served file), so each
    # target sits within 0.3 s of a section's start or a cue (returns, a section or chorus that begins, a variation, the trio)
    FORMQ = re.compile(r"return|begin|chorus|variation|breakstrain|trio|\bthe B\b", re.I)
    off = []
    try:   # the shipped data (window.CH in data.js): the targets, sections and cues the page actually uses
        shipped = json.loads((out / slug / "data.js").read_text().split("\n", 1)[0].split("=", 1)[1].rstrip().rstrip(";")).get("tracks", [])   # line 1 window.CH (line 2 window.UI)
    except (OSError, ValueError, IndexError):
        shipped = cj.get("tracks", [])
    for t in shipped:
        q = t.get("quiz") or {}
        if not q.get("targets") or not FORMQ.search(q.get("label", "")):
            continue
        starts = [x["t0"] for x in t.get("sections", [])] + [c["t"] for c in t.get("cues", [])]
        off += [f'{t["id"]} {x / 1000:g} s ({min(abs(x / 1000 - s0) for s0 in starts):.2f} s from a section start or cue)'
                for x in q["targets"] if starts and min(abs(x / 1000 - s0) for s0 in starts) > 0.3]
    r(True, "a form quiz taps section starts (each target within 0.3 s of a section start or cue)", not off, "; ".join(off))
    # director 2026-11-26: a second, independent source for those times, bound to the audio. Each recorded (not rendered)
    # track with a form quiz has content/<slug>/measured/<track>.json (scripts/measure-events.py): measured onsets on the
    # source file, with that file's sha256. The record's sha256 must equal the source's (else the audio changed and the
    # times were not re-measured), and each shipped target must sit within 0.3 s of a measured event.
    import csv as _csv
    srcs_ = {x["id"]: x for x in _csv.DictReader(open(COURSE / "assets" / "SOURCES.csv", newline="", encoding="utf-8"))}
    by_id = {x["id"]: x for x in cj.get("tracks", [])}
    unmeasured = []
    for t in shipped:
        q, ct = t.get("quiz") or {}, by_id.get(t.get("id"), {})
        if not q.get("targets") or not FORMQ.search(q.get("label", "")) or ct.get("render"):
            continue
        rp = COURSE / "content" / slug / "measured" / f'{t["id"]}.json'
        if not rp.exists():
            unmeasured.append(f'{t["id"]}: no measured record'); continue
        rec = json.loads(rp.read_text())
        want = srcs_.get(ct.get("source"), {}).get("sha256")
        if rec.get("source") != ct.get("source") or rec.get("sha256") != want:
            unmeasured.append(f'{t["id"]}: record is for {rec.get("source")} {str(rec.get("sha256"))[:12]}, the track plays {ct.get("source")} {str(want)[:12]} (re-measure)'); continue
        ev = [e["t"] for e in rec.get("events", []) if e.get("t") is not None]
        unmeasured += [f'{t["id"]} {x / 1000:g} s: no measured event within 0.3 s' for x in q["targets"]
                       if not ev or min(abs(x / 1000 - e) for e in ev) > 0.3]
    r(True, "form quizzes: the record matches the shipped audio (sha256); targets agree with an independent map within 0.3 s", not unmeasured, "; ".join(unmeasured))
    diff = sorted(g["term"] for g in cj.get("glossary", []) if len(set(gl_all.get(g["term"].lower(), {}).values())) > 1)
    r(False, "glossary definitions identical across chapters (rule 2)", not diff, ", ".join(diff[:8]) + (" ..." if len(diff) > 8 else ""))
    # judgement, reported
    story_text = " ".join(e[1] for e in w.events if e[0] == "text" and e[2] in ("story", "how", "think", "close"))
    paras, cur = [], []
    for e in w.events:
        if e[2] not in ("story", "how", "think"):
            continue
        if e[0] == "para":
            paras.append(cur)
            cur = []
        cur.append(e)
    paras.append(cur)
    sw = [m.group(0) for p in paras if not any(e[0] == "token" and e[1] in ("hear", "demo") for e in p)
          for m in SOUND_WORDS.finditer(" ".join(e[1] for e in p if e[0] == "text"))]
    r(False, "sound words sit with a sound control (rule 3)", not sw, ", ".join(sorted(set(sw))))
    fw = sorted({m.group(0) for m in FEELING_WORDS.finditer(story_text)})
    r(False, "no fixed meanings (rule 4)", not fw, ", ".join(fw))
    nt = sorted({m.group(0) for m in NOTATION.finditer(story_text)})
    r(False, "no notation in the main text (rule 10)", not nt, ", ".join(nt))
    g, sl = grade(story_text)
    r(False, f"reading grade <= {GRADE_MAX:g}", g <= GRADE_MAX, f"grade {g:.1f}, {sl:.0f} words a sentence")
    return res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    strict = "--strict" in sys.argv
    out = Path(args[0]) if args and Path(args[0]).is_dir() else COURSE / "out"
    # the chapters only: a Reading music lesson (reading-N-..., and the basics hub reading/) also has an index.html and a
    # data.js, but no content/SLUG/chapter.json; on a reading-on tree the check stopped at reading-0-the-page (FileNotFoundError
    # after 11 of 14 chapters, hidden by the chain's grep; week 1). A lesson is checked by check-reading.
    slugs = [a for a in args if not Path(a).is_dir()] or sorted(p.name for p in out.iterdir() if (p / "index.html").exists() and (p / "data.js").exists()
                                                                and (COURSE / "content" / p.name / "chapter.json").exists())
    numbers = {}
    for cj in COURSE.glob("content/*/chapter.json"):
        try:
            numbers[cj.parent.name] = json.loads(cj.read_text()).get("number", 0)
        except Exception:
            pass
    hard_fail = 0
    for slug in slugs:
        res = check(out, slug, numbers)
        bad = [x for x in res if not x[2]]
        print(f"== {slug}: {len(res) - len(bad)}/{len(res)} meet" + (f"; {sum(x[0] for x in bad)} hard to fix" if bad else ""))
        for hard, rule, ok, note in res:
            if not ok:
                print(f"  {'FIX ' if hard else 'note'} {rule}" + (f": {note}" if note else ""))
        hard_fail += sum(x[0] for x in bad)
    if strict and hard_fail:
        raise SystemExit(f"check-teaching: {hard_fail} hard check(s) fail")


if __name__ == "__main__":
    main()

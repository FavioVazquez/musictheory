"""Q-TOKENS (course lane, 2026-12-01; director: "a new check that every token resolves"): on a built tree (EN or ES),
every page's visible HTML holds no token text, and every Reading music plate resolved into what it promises.

    python3 -I scripts/check-tokens.py SITE_DIR [SITE_DIR ...]      exit 1 on a finding

For every index.html under SITE_DIR (scripts and styles left out of the text scan):
  T1 no "{{", "}}", "%%NAME%%" or placeholder character (\\x00) is left: a token or template field nobody filled
  T2 every figure.rd-plate holds one inline <svg> labelled by its caption (aria-labelledby = the figcaption's id),
     and a non-empty caption
  T3 a sounded plate (data-src) points at a file that exists, its data-notes parse, every note id is a g.note[data-id]
     inside that figure, and it has its Play button; a page with plates loads a plates.js that exists (the Spanish
     page's points at the English copy)
  T4 every "See it in lesson N" link (a.rp-see) and the lessons' basics line reach an existing page, and an #anchor
     reaches an element with that id there
  T5 ids are unique on every page that has plates (54 inlined engravings share Verovio's id seed)
  T6 every in-page link (href="#x") reaches an element with that id on the same page (the rail's "Hear the ideas" on
     reading L4/L5 pointed at a section the page never drew: every demo sat in a scene; i18n-es 2026-12-01)
  In T4 and T6 a #practice=ID link is the practice panel's address, not an element id (the panel reads the hash; the
  update-2 pair, 2026-12-04, is the first to ship them): it passes when ID is one of studio's practice levels and the
  page it points at carries the panel (an element id="practice" and the practice.js script).
A fail-first copy: --selftest builds eight broken copies of the first page with plates and expects each to fail.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path


class Doc(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.ids, self.skip = [], Counter(), 0
        self.figs, self.fig, self.links = [], None, []
        self.depth = 0
        self.scripts = []
        self.hashes = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.skip += 1
        if tag == "script" and a.get("src"):
            self.scripts.append(a["src"])
        if a.get("id"):
            self.ids[a["id"]] += 1
        cls = (a.get("class") or "").split()
        if tag == "figure" and "rd-plate" in cls:
            self.fig = {"id": a.get("id"), "src": a.get("data-src"), "notes": a.get("data-notes"), "svg": [],
                        "cap_id": None, "cap": "", "play": 0, "note_ids": set(), "in_cap": False}
            self.depth = 0
        if self.fig is not None:
            if tag == "figure":
                self.depth += 1
            if tag == "svg":
                self.fig["svg"].append(a.get("aria-labelledby"))
            if tag == "figcaption":
                self.fig["cap_id"] = a.get("id")
                self.fig["in_cap"] = True
            if tag == "button" and "rp-play" in cls:
                self.fig["play"] += 1
            if tag == "g" and "note" in cls and a.get("data-id"):
                self.fig["note_ids"].add(a["data-id"])
        if tag == "a" and (a.get("href") or "").startswith("#") and len(a["href"]) > 1:
            self.hashes.add(a["href"][1:])
        if tag == "a" and a.get("href") and ("rp-see" in cls or "basics/index.html" in a["href"]):
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1
        if self.fig is not None:
            if tag == "figcaption":
                self.fig["in_cap"] = False
            if tag == "figure":
                self.depth -= 1
                if self.depth == 0:
                    self.figs.append(self.fig)
                    self.fig = None

    def handle_data(self, d):
        if not self.skip:
            self.text.append(d)
            if self.fig is not None and self.fig["in_cap"]:
                self.fig["cap"] += d


def parse(p: Path) -> Doc:
    d = Doc()
    d.feed(p.read_text(errors="replace"))
    return d


_cache = {}


def doc_of(p: Path) -> Doc:
    if p not in _cache:
        _cache[p] = parse(p)
    return _cache[p]


def ids_of(p: Path):
    return doc_of(p).ids


# studio's practice levels, as practice-levels.js builds LEVELS: treble and bass N1-N5, grand N1-N3, keys K1-K4,
# rhythm R1-R7 (studio 8c4acec). A change there that adds levels shows here as a T4/T6 finding on the new links.
PRACTICE_LEVEL = re.compile(r"practice=(?:(?:treble|bass)-N[1-5]|grand-N[1-3]|keys-K[1-4]|rhythm-R[1-7])")


def has_panel(d: Doc) -> bool:
    return d.ids.get("practice", 0) > 0 and any(x.split("?")[0].endswith("practice.js") for x in d.scripts)


def practice_link_ok(anchor: str, d: Doc) -> bool:
    """a #practice=ID link (anchor without the #) to the page parsed as d: a known level, and the panel on that page"""
    return bool(PRACTICE_LEVEL.fullmatch(anchor)) and has_panel(d)


def check_page(p: Path, root: Path):
    out = []
    rel = p.relative_to(root)
    raw = p.read_text(errors="replace")
    d = parse(p)
    text = "".join(d.text)
    for pat, what in ((r"\{\{[^}]{0,60}", "token text {{"), (r"[^}]{0,30}\}\}", "token text }}"),
                      (r"%%[A-Z_]+%%", "an unfilled %%FIELD%%")):
        for m in re.finditer(pat, text):
            out.append(f"T1 {rel}: {what}: {m.group(0).strip()[:70]!r}")
            break
    if "\x00" in raw:
        out.append(f"T1 {rel}: a token placeholder character is left in the page")
    for f in d.figs:
        fid = f["id"] or "?"
        if len(f["svg"]) < 1:
            out.append(f"T2 {rel}#{fid}: no inline engraving")
        elif f["svg"][0] != f["cap_id"] or not f["cap_id"]:
            out.append(f"T2 {rel}#{fid}: the engraving is not labelled by its caption ({f['svg'][0]!r} vs {f['cap_id']!r})")
        if not f["cap"].strip():
            out.append(f"T2 {rel}#{fid}: empty caption")
        if f["src"]:
            if not Path(os.path.normpath(p.parent / f["src"])).is_file():   # lexical: the ES tree's ../../../listen/ links
                out.append(f"T3 {rel}#{fid}: sound {f['src']} not found")
            try:
                notes = json.loads(f["notes"] or "")
            except ValueError:
                notes = None
                out.append(f"T3 {rel}#{fid}: data-notes do not parse")
            if notes is not None:
                if not notes:
                    out.append(f"T3 {rel}#{fid}: a sounded plate with no notes to tap")
                miss = sorted({n[0] for n in notes} - f["note_ids"])
                if miss:
                    out.append(f"T3 {rel}#{fid}: note ids not in its engraving: {miss[:6]}")
                if any(not (0 <= n[1] < n[2]) for n in notes):
                    out.append(f"T3 {rel}#{fid}: a note whose times do not run forward")
            if f["play"] != 1:
                out.append(f"T3 {rel}#{fid}: {f['play']} Play buttons (one expected)")
    for h in d.links:
        path, _, anchor = h.partition("#")
        tgt = Path(os.path.normpath(p.parent / path))      # lexical, so a site of symlinked trees resolves as served
        if tgt.is_dir():
            tgt = tgt / "index.html"
        if not tgt.is_file():
            out.append(f"T4 {rel}: link {h} reaches no page")
        elif anchor.startswith("practice="):
            if not practice_link_ok(anchor, doc_of(tgt)):
                out.append(f"T4 {rel}: link {h}: not a practice level, or that page has no practice panel")
        elif anchor and anchor not in ids_of(tgt):
            out.append(f"T4 {rel}: link {h}: no element #{anchor} on that page")
    dead = sorted(h for h in d.hashes if h not in d.ids and not (h.startswith("practice=") and practice_link_ok(h, d)))
    if dead:
        out.append(f"T6 {rel}: in-page link(s) with no target: {['#' + h for h in dead[:6]]}")
    if d.figs:
        player = [x for x in d.scripts if x.split("?")[0].endswith("plates.js")]
        if not player:
            out.append(f"T3 {rel}: plates on the page but no plates.js script")
        elif not Path(os.path.normpath(p.parent / player[0].split("?")[0])).is_file():
            out.append(f"T3 {rel}: the plates player {player[0]} is not found")
        dup = sorted(k for k, n in d.ids.items() if n > 1)
        if dup:
            out.append(f"T5 {rel}: {len(dup)} ids used more than once, e.g. {dup[:5]}")
    return out, len(d.figs), sum(1 for f in d.figs if f["src"])


def run(root: Path):
    finds, pages, figs, snd = [], 0, 0, 0
    for p in sorted(root.rglob("index.html")):
        if any(part.startswith("zz-") for part in p.relative_to(root).parts):
            continue
        f, n, s = check_page(p, root)
        finds += f
        pages += 1
        figs += n
        snd += s
    return finds, pages, figs, snd


def selftest(root: Path):
    """eight broken copies of the first page with plates: a token left as text, a sound file gone, a see= anchor that
    does not exist; each must give a finding"""
    first = next((p for p in sorted(root.rglob("index.html")) if 'class="rd-plate"' in p.read_text(errors="replace")), None)
    if not first:
        print("selftest: no page with plates")
        return 1
    ok = True
    for name, want, edit in (
            ("token", "T1", lambda s: s.replace("</main>", "<p>{{plate p-x | left}}</p></main>", 1)),
            ("sound", "T3", lambda s: re.sub(r'data-src="media/([\w-]+)\.mp3"', r'data-src="media/\1-gone.mp3"', s, count=1)),
            ("anchor", "T4", lambda s: re.sub(r'(class="rp-see" href="[^"#]+#)[\w-]+', r"\1scene-99", s, count=1)),
            ("player", "T3", lambda s: s.replace('src="plates.js"', 'src="plates-gone.js"', 1)),
            ("in-page", "T6", lambda s: s.replace("</main>", '<p><a href="#nowhere-x">x</a></p></main>', 1)),
            ("dup-id", "T5", lambda s: s.replace("</main>", '<p id="bs-toc-h">x</p></main>', 1)),
            ("practice", "T4", lambda s: s.replace("</main>", '<p><a href="../basics/index.html#practice=treble-N9">x</a></p></main>', 1)),
            ("practice-here", "T6", lambda s: s.replace("</main>", '<p><a href="#practice=rhythm-R9">x</a></p></main>', 1))):
        with tempfile.TemporaryDirectory() as t:
            dst = Path(t) / first.relative_to(root)
            dst.parent.mkdir(parents=True)
            for q in first.parent.iterdir():          # the page's own folder, files only (media/ linked)
                (dst.parent / q.name).symlink_to(q.resolve()) if q.is_dir() else shutil.copy(q, dst.parent / q.name)
            for lesson in root.glob("reading-*"):      # see= targets
                (Path(t) / lesson.relative_to(root)).parent.mkdir(parents=True, exist_ok=True)
                (Path(t) / lesson.relative_to(root)).symlink_to(lesson.resolve())
            s = first.read_text()
            b = edit(s)
            if b == s:
                print(f"selftest {name}: the edit found nothing to break (skipped)")
                continue
            dst.unlink()
            dst.write_text(b)
            base, _, _ = check_page(first, root)
            f = [x for x in check_page(dst, Path(t))[0] if x.startswith(want) and x not in base]
            print(f"selftest {name}: {len(f)} new {want} finding(s){'' if f else ' -- EXPECTED ONE'}" + (f": {f[0][:110]}" if f else ""))
            ok &= bool(f)
    return 0 if ok else 1


def main():
    args = sys.argv[1:]
    if args[:1] == ["--selftest"]:
        sys.exit(selftest(Path(args[1])))
    bad = 0
    for a in args:
        root = Path(a)
        finds, pages, figs, snd = run(root)
        for f in finds[:40]:
            print(f"FAIL {f}")
        print(f"Q-TOKENS {root}: {pages} pages, {figs} plates ({snd} with sound), {len(finds)} finding(s)")
        bad += len(finds)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

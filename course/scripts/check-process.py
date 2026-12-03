"""Q-PROCESS (design CH7-B, gate on f4a176e, 2026-11-27): no working note reaches a reader. Ch 7's credits table printed
the Tristan row's title "... (owner's blind pick, 2026-11-27)", and ch 9's Claves caption "(from the Wikimedia Commons file
page; a 2000 x 1660 copy of the 3,250 x 2,697 original)": process notes kept in the public title field of a media list.
Such notes go on a "#" comment line above the row in scripts/media/<chapter>.tsv (sources.py skips them).

Reads each built chapter's page text (index.html without scripts and styles) and the strings of its data.js, and reports
every match of the working-note wording below; the guide specs (specs/*.json) are read the same way. A check-only field
(INTERNAL) in a shipped data file is a finding by itself. Captions and descriptive fields (DESC) are also held to DESCNOTE: no "file page",
pixel size or "copy of the <size>" there (design 2026-11-27; the credits and sources tables keep that provenance). The course's licence statements ("checked on the Commons file page",
"used in good faith", "plain gain only") and recording dates are reader-facing provenance and are not matched.
Usage: check-process.py OUT [slug ...]   (every chapter folder in OUT by default). Exit 1 on any finding.
"""
import html
import json
import re
import sys
from pathlib import Path

NOTE = re.compile(r"\bowner\b|\bowner's|blind (?:pick|map|page)|\bpick page\b|\bruling\b|browser download|"
                  r"\b\d[\d,]* ?[x×] ?\d[\d,]* copy\b|\bdirector:|\bcourse lane\b|\bdesign gate\b|(?-i:\bTODO\b)|"
                  # design, f4a176e sheet: build notes in credits (a LilyPond command, "render or align", "if fetched")
                  r"(?<![\w\\])\\[a-z]{2,}\b|\brender or align\b|\bif fetched\b|\bread through the\b|\bpage [^.;]{0,40}\bis dead\b", re.I)


# design (2026-11-27): "file page", a pixel size and "copy of the <size>" are provenance, kept in the credits and sources
# tables, but not in what a reader takes as description: captions, pill labels, card names and sub-lines
DESCNOTE = re.compile(r"\bfile page\b|\b\d[\d,]* ?[x×] ?\d[\d,]*\b|\bcopy of the [\d,]+", re.I)
DESC = {"label", "caption", "name", "alt", "img_alt", "short", "sub", "subtitle", "title"}


def described(d):
    """Captions (figcaption) on the page and the descriptive fields (DESC) of data.js and the guide specs."""
    page = (d / "index.html").read_text(errors="replace")
    for m in re.finditer(r"<figcaption\b[^>]*>(.*?)</figcaption>", page, flags=re.S | re.I):
        yield "caption", html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))
    def walk(x, key=None):
        if isinstance(x, str):
            if key in DESC:
                yield key, html.unescape(re.sub(r"<[^>]+>", " ", x))
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in INTERNAL:
                    yield from walk(v, k)
        elif isinstance(x, list):
            for v in x:
                yield from walk(v, key)
    files = [d / "data.js"] + (sorted((d / "specs").glob("*.json")) if (d / "specs").is_dir() else [])
    for f in files:
        if not f.exists():
            continue
        raw = f.read_text(errors="replace")
        m = re.search(r"=\s*(\{.*\})\s*;?\s*$", raw, flags=re.S) if f.suffix == ".js" else None
        try:
            yield from walk(json.loads(m.group(1) if m else raw))
        except (AttributeError, json.JSONDecodeError):
            pass


# fields chapter.json carries for the build's own checks (check-gate, the loudness pass); a reader sees the fixed
# quiet-note sentence, not the exception's reason. They must not ship at all (design, gate on 022400b, 2026-11-27: four
# data.js files carried "owner's ear (gate-ear page ...)" and owner_heard, unrendered but public): any of these keys in a
# built data.js or spec is a finding of its own, and their strings are matched like any other.
INTERNAL = {"gate_exception", "loudness_exception"}


def internal_keys(x, path=""):
    """Every INTERNAL key in a parsed data file, with where it sits."""
    if isinstance(x, dict):
        for k, v in x.items():
            if k in INTERNAL:
                yield f"{path}.{k}" if path else k
            yield from internal_keys(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from internal_keys(v, f"{path}[{i}]")


def shipped_internal(d):
    files = [d / "data.js"] + (sorted((d / "specs").glob("*.json")) if (d / "specs").is_dir() else [])
    for f in files:
        if not f.exists():
            continue
        raw = f.read_text(errors="replace")
        m = re.search(r"=\s*(\{.*\})\s*;?\s*$", raw, flags=re.S) if f.suffix == ".js" else None
        try:
            data = json.loads(m.group(1) if m else raw)
        except (AttributeError, json.JSONDecodeError):
            if any(k in raw for k in INTERNAL):
                yield f"{f.relative_to(d)}: internal field in an unparsed file"
            continue
        for where in internal_keys(data):
            yield f"{f.relative_to(d)}: internal field shipped: {where}"


def texts(d):
    page = (d / "index.html").read_text(errors="replace")
    page = re.sub(r"<script\b.*?</script>|<style\b.*?</style>", " ", page, flags=re.S | re.I)
    yield "page", html.unescape(re.sub(r"<[^>]+>", " ", page))
    def strings(data):
        out = []
        def walk(x):
            if isinstance(x, str):
                out.append(html.unescape(re.sub(r"<[^>]+>", " ", x)))
            elif isinstance(x, dict):
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(data)
        return "\n".join(out)
    dj = d / "data.js"
    if dj.exists():
        raw = dj.read_text(errors="replace")
        m = re.search(r"=\s*(\{.*\})\s*;?\s*$", raw, flags=re.S)
        try:
            yield "data.js", strings(json.loads(m.group(1)))
        except (AttributeError, json.JSONDecodeError):
            yield "data.js", raw
    for f in sorted((d / "specs").glob("*.json")) if (d / "specs").is_dir() else []:   # the studio guides render these
        try:
            yield f"specs/{f.name}", strings(json.loads(f.read_text()))
        except json.JSONDecodeError:
            yield f"specs/{f.name}", f.read_text(errors="replace")


def main():
    out = Path(sys.argv[1])
    slugs = sys.argv[2:] or sorted(p.parent.name for p in out.glob("*/index.html") if not p.parent.name.startswith("zz-"))
    bad = 0
    for slug in slugs:
        hits = []
        for where, t in texts(out / slug):
            t = re.sub(r"\s+", " ", t)
            for m in NOTE.finditer(t):
                hits.append(f"{where}: ...{t[max(0, m.start() - 90):m.end() + 40].strip()}...")
        for where, t in described(out / slug):
            t = re.sub(r"\s+", " ", t)
            for m in DESCNOTE.finditer(t):
                hits.append(f"{where} (description): ...{t[max(0, m.start() - 90):m.end() + 40].strip()}...")
        hits += list(shipped_internal(out / slug))
        for h in dict.fromkeys(hits):
            print(f"FAIL {slug} {h}")
        print(f"{'ok  ' if not hits else 'FAIL'} {slug}: {len(set(hits))} working notes in the page")
        bad += len(set(hits))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()

"""Q-PROCTAG (director 2026-11-28, after design's gate on ceb3dd1): every use of a processed recording shows its processing
where it plays, in visible text. A processed source is one listed in scripts/processed.tsv; its tag is
course.processed.tag() ("surface noise filtered", "surface noise filtered, voice lifted", "noise-reduced", "noise-reduced and filtered").
  - an explorer card's real clip: its visible line (specs/explorer.json recording.label, drawn first, above the clamp)
    starts with the tag;
  - a guided track: its credit (data.js tracks[].rec, drawn with the record) says the method (course.processed.RX);
  - a clip borrowed from another chapter (ch:SLUG/TRACK in text.md, a Meanwhile card): its source line ("from chapter N
    · ...") carries the tag.
Uses are found in the content (chapter.json sources, text.md ch: tokens), the visible text in the built OUT tree.
Usage: check-proctag.py OUT [slug ...] [--lang es]   Exit 1 on any finding. (--lang: the tree's language, tags and credits in it)
"""
import html
import json
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(COURSE / "src"))
from course.processed import RXS, tag, tag_text  # noqa: E402


def load_js(p):
    return json.loads(p.read_text().split("\n", 1)[0].removeprefix("window.CH=").rstrip().rstrip(";"))   # line 2 is window.UI


def main(argv):
    lang = argv[argv.index("--lang") + 1] if "--lang" in argv else "en"
    argv = [a for i, a in enumerate(argv) if a != "--lang" and (i == 0 or argv[i - 1] != "--lang")]
    RX = RXS[lang]
    shown = lambda src: (tag_text(src, lang) or "").lower()   # the tag as the page shows it in this language
    out = Path(argv[0])
    slugs = argv[1:] or sorted(p.parent.name for p in out.glob("*/index.html") if not p.parent.name.startswith("zz-"))
    content = {p.parent.name: json.loads(p.read_text()) for p in (COURSE / "content").glob("*/chapter.json")
               if not p.parent.name.startswith("zz-")}
    bad, n = [], 0
    for slug in slugs:
        cj, d = content.get(slug), out / slug
        if cj is None or not (d / "index.html").exists():
            continue
        js = load_js(d / "data.js") if (d / "data.js").exists() else {}
        ex = json.loads((d / "specs" / "explorer.json").read_text()) if (d / "specs" / "explorer.json").exists() else {}
        recs = {i["id"]: (i.get("recording") or {}) for i in ex.get("instruments", [])}
        for i in (cj.get("band") or {}).get("instruments", []):
            t = tag((i.get("real") or {}).get("source"))
            if t:
                n += 1
                lab = recs.get(i["id"], {}).get("label", "")
                if not lab.lower().startswith(shown((i.get("real") or {}).get("source"))):
                    bad.append(f"{slug}: explorer card {i['id']}: visible line {lab[:60]!r} does not start with {t!r}")
        built = {t["id"]: t for t in js.get("tracks", [])}
        for t in cj.get("tracks", []):
            tg = tag(t.get("source"))
            if tg:
                n += 1
                rec = html.unescape(re.sub(r"<[^>]+>", " ", built.get(t["id"], {}).get("rec", "")))
                if not RX[tg].search(rec):
                    bad.append(f"{slug}: track {t['id']}: its credit does not say {tg!r}")
        page = (d / "index.html").read_text(errors="replace")
        for m in re.finditer(r'data-src="\.\./([a-z0-9-]+)/media/([\w-]+)\.mp3"', page):
            src_slug, tid = m.groups()
            st = next((x for x in (content.get(src_slug) or {}).get("tracks", []) if x["id"] == tid), None)
            tg = tag(st and st.get("source"))
            if not tg:
                continue
            n += 1
            after = page[m.end():m.end() + 1500]
            fr = re.search(r'<span class="hear-from[^"]*">(.*?)</span>\s*(?:</|<button|$)', after, re.S)
            text = html.unescape(re.sub(r"<[^>]+>", " ", fr.group(1))) if fr else ""
            if shown(st and st.get("source")) not in text.lower():
                bad.append(f"{slug}: borrowed clip ch:{src_slug}/{tid}: source line {text.strip()[:70]!r} does not carry {tg!r}")
        for mw in js.get("meanwhile", []):
            c = mw.get("clip") or {}
            mm = re.match(r"\.\./([a-z0-9-]+)/media/([\w-]+)\.mp3$", c.get("src", ""))
            if not mm:
                continue
            st = next((x for x in (content.get(mm.group(1)) or {}).get("tracks", []) if x["id"] == mm.group(2)), None)
            tg = tag(st and st.get("source"))
            if tg:
                n += 1
                if shown(st and st.get("source")) not in str((c.get("from") or {}).get("rec", "")).lower():
                    bad.append(f"{slug}: meanwhile {mw.get('id')}: borrowed clip's source line does not carry {tg!r}")
    for b in bad:
        print("FAIL", b)
    print(f"{'ok  ' if not bad else 'FAIL'} check-proctag: {n} processed use(s), {len(bad)} without their tag")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1:])

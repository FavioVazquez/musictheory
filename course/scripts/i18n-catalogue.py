"""The English a Spanish page must not show, for check-qa's rendered Q-I18N (director 2026-11-28: d2f5a93's /es/ pages
rendered their players, explorers, tabs and wave marks in English, which a static check of the HTML could not see).

Writes a JSON catalogue {"_ui": [...], "<slug>": [...]}: every English string whose Spanish differs, as plain text:
  _ui       the chrome (i18n/ui-en.json against ui-es.json; the literal pieces around {placeholders}, 6 characters or more)
            and the studio modules' English UI strings (STUDIO_UI below, until the kit ships its catalogue as data)
  <slug>    the chapter's content values (less SOURCES' titles, creators and licences, shown as written by rule) (i18n/en/<slug>.en.json against its Spanish): labels and short texts, markup and
            token heads stripped, 6 to 90 characters, so a value left in English anywhere on the page is found verbatim
Usage: i18n-catalogue.py OUT.json
"""
import json
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(COURSE / "src"))
from course import i18n  # noqa: E402

# the studio kit's visible English UI (design's hunt on d2f5a93, 2026-11-28; the kit reads <html lang> and carries its
# own catalogue): checked until the kit's catalogue can be read from the installed modules
STUDIO_UI = ["Full credit", "Play a note", "scroll sideways for every key", "Hear it on record", "Play the band", "Presets",
             "Who plays", "Listening notes", "No score for this record", "Tap when you hear it", "The score could not be loaded.",
             "Loading the score", "Show the answers", "Start again", "your taps", "the targets", "Score, following the recording",
             "play a sound"]


def plain(s):
    s = re.sub(r"\{\{\w+[^|}]*\|?", " ", s)          # a token's head
    s = re.sub(r"\[\[[^\]]*\]\]|img:[\w-]+|<[^>]+>|\*\*|[*_]{1,2}(?=\w)|(?<=\w)[*_]{1,2}|\}\}|###\s*\d+\.\s*", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def pieces(en, es):
    if en == es:
        return []
    return [p.strip() for p in re.split(r"\{[a-z_]+\}", en) if len(p.strip()) >= 6]


def sources_text():
    """SOURCES' titles, creators and licences: shown as written in credits by rule (names, titles, licences)"""
    import csv
    out = []
    for r in csv.DictReader(open(COURSE / "assets" / "SOURCES.csv", newline="", encoding="utf-8")):
        out += [r.get("title", ""), r.get("creator", ""), r.get("licence", "")]
    return "\n".join(out).lower()


def main(dst):
    src = sources_text()
    out = {"_ui": sorted({p for k, v in i18n.load("en", "ui").items() for p in pieces(v, i18n.T(k, "es"))} | set(STUDIO_UI))}
    course = json.loads((COURSE / "content" / "course.json").read_text())
    for c in course["chapters"]:
        en = json.loads((COURSE / "i18n" / "en" / f"{c['slug']}.en.json").read_text())
        es = i18n.load("es", c["slug"])
        vals = set()
        kept = "\n".join(plain(v) for v in es.values())   # an English term the Spanish itself uses ("Spanish tinge") is kept on purpose
        for k, v in en.items():
            t = es.get(k)
            if not t or plain(t) == plain(v) or k.startswith("sources."):
                continue
            for part in re.split(r"(?<=[.!?;:])\s+|\s+\|\s+", plain(v)):   # sentences, and the parts of a choose
                part = part.strip(" .,;:")
                if 6 <= len(part) <= 90 and re.search(r"[A-Za-z]{3}", part) and part not in plain(t) and part.lower() not in src and part not in kept:
                    vals.add(part)
        out[c["slug"]] = sorted(vals)
    Path(dst).write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"wrote {dst}: {len(out['_ui'])} chrome and kit strings, {sum(len(v) for k, v in out.items() if k != '_ui')} content strings")


if __name__ == "__main__":
    main(sys.argv[1])

"""Q-STAVES (director 2026-11-29: every published page in Spanish; course review readtest5 found "Violin 1", "Cello" on the
Spanish reading lessons' K. 525): no Spanish score shows an English staff name.

For every guide spec with a score in the Spanish tree, the names a reader sees are the spec's score.staves when the
spec has them (the studio modules relabel the first system with them, or hide its labels for them when the counts
differ, and name every later system), else the engraving's own labels. Any of those that is an English instrument name fails. Labels in the score's
own language (the 1808 print's "Violino I.", "Corni in Es.") are not English and pass.
  check-staves.py ES_TREE EN_TREE        (the published pair; the Spanish specs point at the English tree's media)
Exit 1 on an English staff name."""
import json, re, sys
from pathlib import Path

es, en = Path(sys.argv[1]), Path(sys.argv[2])
ENGLISH = re.compile(r"\b(Violins?|Cellos?|Flutes?|Clarinets?|Bassoons?|Horns?|Trumpets?|Voice|Double [Bb]ass|Bass|"
                     r"Harpsichord|Organ|Strings|[Rr]ight hand|[Ll]eft hand|Drums?|Guitar|Cornet)\b")
LABEL = re.compile(r'<g[^>]*class="label"[^>]*>(.*?)</g>', re.S)


def svg_of(spec_path, src):
    p = src.split("/listen/", 1)[1] if "/listen/" in src else f"{spec_path.parent.parent.name}/{src}"
    f = en / p
    m = re.search(r'\)\((".*?"),(".*")\);\s*$', f.read_text(), re.S) if f.is_file() else None
    return json.loads(m.group(2)) if m else None


bad, n = [], 0
for sp in sorted(es.glob("*/specs/guide-*.json")):
    sc = json.loads(sp.read_text()).get("score") or {}
    if not sc.get("svg"):
        continue
    svg = svg_of(sp, sc["svg"])
    if svg is None:
        bad.append(f"{sp.relative_to(es)}: score {sc['svg']} not found in the English tree"); continue
    n += 1
    labels = [re.sub(r"<[^>]+>", "", g).strip() for g in LABEL.findall(svg)]
    labels = [x for x in labels if x]
    staves = [s.get("name", "") if isinstance(s, dict) else str(s) for s in (sc.get("staves") or [])]
    shown = staves if staves else labels   # with score.staves the modules relabel system 1, or hide its labels for the names when the counts differ (Corelli's Follia)
    shorts = [s.get("short", "") for s in (sc.get("staves") or []) if isinstance(s, dict)] if shown is staves else []
    eng = [x for x in shown + shorts if ENGLISH.search(x) or re.search(r"\b[rl]\.h\.", x)]
    if eng:
        bad.append(f"{sp.relative_to(es)}: English staff names {eng[:6]} ({'score.staves' if shown is staves else 'the engraving, no score.staves'})")
print(f"{'ok  ' if not bad else 'FAIL'} Q-STAVES: {n} Spanish score(s), {len(bad)} with English staff names")
for b in bad[:40]:
    print("FAIL", b)
sys.exit(1 if bad else 0)

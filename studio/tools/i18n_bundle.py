"""The studio's catalogue, in and out (director 2026-11-28: en.json to the i18n-es lane, es.json back with the same keys).
usage:
  python -I tools/i18n_bundle.py content            write src/studio/i18n/en/c_*.json from the content files
  python -I tools/i18n_bundle.py bundle OUTDIR      write OUTDIR/en.json (every key, sorted) and OUTDIR/en.context.json
                                                    (where each text appears, its placeholders, length limits)
  python -I tools/i18n_bundle.py check-table OUT    write OUT: {"en": catalogue, "es": catalogue} for tools/i18n-check.mjs
  python -I tools/i18n_bundle.py split ES_JSON      split a returned es.json into src/studio/i18n/es/<namespace>.json
                                                    (fails on a missing or extra key, or a placeholder or tag not kept)"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from studio import i18n  # noqa: E402

PH = re.compile(r"\{\w+\}")
TAG = i18n._TAG


def content() -> None:
    (i18n.DIR / "en").mkdir(parents=True, exist_ok=True)
    for ns in i18n.CONTENT:
        f = i18n.DIR / "en" / f"{ns}.json"
        f.write_text(json.dumps(i18n.content_keys(ns), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {f.relative_to(i18n.ROOT)}")
    for ns in i18n.QUOTED:
        f = i18n.DIR / "en" / f"{ns}.json"
        f.write_text(json.dumps(dict(sorted(i18n.quoted_keys(ns).items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {f.relative_to(i18n.ROOT)} (quoted)")
    i18n.catalog.cache_clear()


# page groups for the translator (i18n-es translates them in parallel): a key's group by its namespace, the showcase
# file's story.* texts with the story
GROUPS = {"home": ("home", "c_home"), "experiment": ("experiment", "stages", "c_stages"),
          "story": ("story", "q_story"), "showcase": ("page", "site", "c_showcase", "c_cards"),
          "app": ("app",), "atlas": ("atlas", "c_atlastext"), "shared": ("sound", "modules")}
FACT = ("c_stages", "q_story", "story", "stages")


def group_of(k: str) -> str:
    ns = k.split(".", 1)[0]
    if k.startswith("c_showcase.story."):
        return "story"
    return next((g for g, nss in GROUPS.items() if ns in nss), "other")


def hint_of(k: str, note: str) -> str | None:
    ns, low = k.split(".", 1)[0], note.lower()
    if ns in FACT or k.startswith("experiment.rule") or "quotes" in low:
        return "fact"
    if "button" in low:
        return "button"
    if any(w in low for w in ("max ~", "max. ", "at most", "characters", "chip", " tab", "narrow", "label")):
        return "label"
    return None


def bundle(out: Path) -> None:
    cat = i18n.catalog("en")
    ctx: dict[str, str] = {}
    for f in sorted((i18n.DIR / "context").glob("*.json")):
        ctx.update({k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items() if not k.startswith("_")})
    notes = {}
    for k, v in cat.items():
        ns = k.split(".", 1)[0]
        n = [x for x in (ctx.get(k), i18n.CONTENT_CONTEXT.get(ns)) if x]
        if ns in i18n.CONTENT:
            n.insert(0, f"From {i18n.CONTENT[ns][0]}.")
        ph = sorted(set(PH.findall(v)))
        if ph:
            n.append("Keep the placeholders " + ", ".join(ph) + " as they are.")
        if TAG.search(v):
            n.append("Keep the HTML tags and their attributes; translate only the text between them.")
        h = hint_of(k, " ".join(n))
        if h:
            n.insert(0, f"[{h}]")
        if n:
            notes[k] = " ".join(n)
    unknown = set(ctx) - set(cat)
    if unknown:
        raise SystemExit(f"context for keys that do not exist: {sorted(unknown)[:5]}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "en.json").write_text(json.dumps(dict(sorted(cat.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / "en.context.json").write_text(json.dumps(dict(sorted(notes.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    groups: dict[str, dict] = {}
    for k in sorted(cat):
        groups.setdefault(group_of(k), {})[k] = cat[k]
    for g, d in groups.items():
        (out / f"en.{g}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        (out / f"en.{g}.context.json").write_text(json.dumps({k: notes[k] for k in d if k in notes}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("groups: " + ", ".join(f"{g} {len(d)}" for g, d in groups.items()))
    print(f"wrote {out / 'en.json'}: {len(cat)} keys, {sum(len(v.split()) for v in cat.values())} words; {len(notes)} notes")


def split(es_path: Path) -> None:
    en, es = i18n.catalog("en"), json.loads(es_path.read_text(encoding="utf-8"))
    es = {k: v for k, v in es.items() if not k.startswith("_")}
    bad = [f"missing {k}" for k in en if k not in es] + [f"extra {k}" for k in es if k not in en]
    for k in set(en) & set(es):
        if not i18n.placeholders_agree(k, en[k], es[k]):
            bad.append(f"placeholders differ in {k}")
        if [re.sub(r"\s.*", "", x) for x in TAG.findall(en[k])] != [re.sub(r"\s.*", "", x) for x in TAG.findall(es[k])]:
            bad.append(f"tags differ in {k}")
    if bad:
        raise SystemExit(f"{len(bad)} problem(s): " + "; ".join(bad[:20]))
    by_ns: dict[str, dict] = {}
    for k in en:
        by_ns.setdefault(k.split(".", 1)[0], {})[k] = es[k]
    (i18n.DIR / "es").mkdir(parents=True, exist_ok=True)
    for ns, d in by_ns.items():
        (i18n.DIR / "es" / f"{ns}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(by_ns)} namespaces, {len(en)} keys")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "content":
        content()
    elif cmd == "bundle":
        bundle(Path(sys.argv[2]))
    elif cmd == "check-table":
        Path(sys.argv[2]).write_text(json.dumps({lg: i18n.catalog(lg) for lg in i18n.LANGS}, ensure_ascii=False), encoding="utf-8")
    elif cmd == "split":
        split(Path(sys.argv[2]))
    else:
        raise SystemExit(__doc__)

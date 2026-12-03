"""Shared listening modules (web/modules/: ListeningGuide; InstrumentExplorer next), packaged for other lanes.

    uv run studio modules --out DIR [--demo COURSE_CHAPTER_DIR]

writes DIR/studio-modules/ (tokens.css, modules.css, modules.js, fonts with their licences) and, with --demo, a demo
page DIR/index.html that runs every listening-guide/1 spec of a course chapter (its specs/index.json order), with the
chapter's media copied beside it. Interface: web/modules/SPEC.md.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

from . import i18n
from . import theme as TH
from .i18n import t
from .page import FONTS, WEB, _font_css

MOD = WEB / "modules"


def package(out: Path) -> Path:
    d = out / "studio-modules"
    (d / "fonts").mkdir(parents=True, exist_ok=True)
    # the design lane's tokens (spec 3) + the studio supplement, without their @font-face rules (they point into the
    # design lane's font folders); fonts.css below declares the faces shipped here, the era faces are the host's
    tok = re.sub(r"@font-face\s*\{[^}]*\}\s*", "", (MOD / "tokens.css").read_text(encoding="utf-8"))
    (d / "tokens.css").write_text(tok, encoding="utf-8")
    shutil.copy2(MOD / "modules.css", d / "modules.css")
    # the strings first (web/i18n.js and the sound and modules tables in every language the catalogue has; the page's
    # <html lang> or window.MT_LANG picks one, SPEC.md "Language"), then the page's sound bus (web/sound.js), so a course
    # page gets the same volume, mute and fades, then the modules
    (d / "modules.js").write_text(bundle_head() + (WEB / "sound.js").read_text(encoding="utf-8") + "\n" + (MOD / "modules.js").read_text(encoding="utf-8"), encoding="utf-8")
    shutil.copy2(MOD / "SPEC.md", d / "SPEC.md")
    shutil.copy2(MOD / "OFL-Leipzig.txt", d / "OFL-Leipzig.txt")  # the clef outlines in modules.js come from Leipzig (SIL OFL 1.1)
    # the reading-practice tool (2026-11-29): a bundle of its own, so a page that does not practise loads nothing more;
    # its strings in every catalogue language, then its parts in load order; the glyph and rhythm files carry Leipzig
    # outlines and sit beside OFL-Leipzig.txt (release's guard, 396c41f)
    ptab = {lang: i18n.js_table(lang, ("practice",)) for lang in i18n.LANGS}
    ptab = {k: v for k, v in ptab.items() if v or k == "en"}
    (d / "practice.js").write_text(f"MT_I18N.add({json.dumps(ptab, ensure_ascii=False, separators=(',', ':'))});\n" + "\n".join(
        (MOD / f).read_text(encoding="utf-8") for f in PRACTICE_JS), encoding="utf-8")
    for f in ("practice.css", "practice-glyphs.json", "practice-rhythms.json"):
        shutil.copy2(MOD / f, d / f)
    for old in (d / "fonts").glob("*"):
        old.unlink()  # only files this writer owns
    faces = [("Newsreader", "newsreader-latin-opsz-normal.woff2", "200 800", "normal", "newsreader"),
             ("Newsreader", "newsreader-latin-opsz-italic.woff2", "200 800", "italic", "newsreader"),
             ("IBM Plex Mono", "ibm-plex-mono-latin-400-normal.woff2", "400", "normal", "ibm-plex-mono")]
    for _fam, f, _w, _st, lic in faces:  # each face with its OFL licence beside it
        shutil.copy2(WEB / "fonts" / "atlas" / f, d / "fonts" / f)
        shutil.copy2(WEB / "fonts" / "atlas" / f"OFL-{lic}.txt", d / "fonts" / f"OFL-{lic}.txt")
    # ♭♮♯𝄪𝄫 from Noto Music (OFL; web/fonts/music/SOURCE.md), first in every token stack, limited to those five
    # (course review M-R5: 𝄪 and 𝄫 drew as empty boxes in the Latin subsets)
    for f in ("noto-music-accidentals.woff2", "OFL-noto-music.txt", "SOURCE.md"):
        shutil.copy2(WEB / "fonts" / "music" / f, d / "fonts" / (f if f != "SOURCE.md" else "SOURCE-noto-music.md"))
    (d / "fonts.css").write_text("\n".join(
        ['@font-face{font-family:"MT Accidentals";src:url(fonts/noto-music-accidentals.woff2) format("woff2");'
         'unicode-range:U+266D-266F,U+1D12A-1D12B;font-display:swap}'] +
        [f'@font-face{{font-family:"{fam}";src:url(fonts/{f}) format("woff2");font-weight:{w};font-style:{st};font-display:swap}}'
         for fam, f, w, st, _l in faces]) + "\n", encoding="utf-8")
    return d


I18N_NS = ("sound", "modules")
PRACTICE_JS = ("practice-core.js", "practice-levels.js", "practice-tap.js", "practice-input.js", "practice.js")  # the practice bundle, in load order


def bundle_head() -> str:
    """web/i18n.js and MT_I18N.add({en: ..., es: ...}) with the sound and modules strings, es only when the catalogue has
    it; no language named, so the host page's <html lang> (or window.MT_LANG) decides."""
    tables = {lang: i18n.js_table(lang, I18N_NS) for lang in i18n.LANGS}
    tables = {k: v for k, v in tables.items() if v or k == "en"}
    table = json.dumps(tables, ensure_ascii=False, separators=(",", ":"))
    return (WEB / "i18n.js").read_text(encoding="utf-8") + f"\nMT_I18N.add({table});\n"


AID_MODULES = ("Strip", "FormBlocks", "Timeline", "ABToggle", "Ensemble", "SpotIt", "Hotspots")


def kit_from_guides(guides: list[dict], lang: str = "en") -> list[dict]:
    """The kit's aids built from the guides' own data, each on its guide's clock: a Strip and FormBlocks per guide
    (with sections), a SpotIt per quiz, and one Timeline of the guides' composed and recorded years (no clock: it
    follows the page's scroll). Nothing is invented; an aid without data is left out."""
    aids, events = [], []
    for g in guides:
        gid, ann = g.get("id"), g.get("annotations") or []
        secs = [a for a in ann if a.get("kind") == "section"]
        dur = (g.get("audio") or {}).get("duration_ms")
        if secs or (g.get("score") or {}).get("notes"):
            aids.append({"module": "Strip", "spec": {"schema": "strip/1", "clock": gid, "title": t("modules.kit.strip_title", lang, title=g.get('title', '')),
                                                      "annotations": ann, "score": {k: v for k, v in (g.get("score") or {}).items() if k in ("notes", "measures")},
                                                      "duration_ms": dur, "era": g.get("era")}})
        if secs:
            aids.append({"module": "FormBlocks", "spec": {"schema": "form-blocks/1", "clock": gid, "title": t("modules.kit.form_title", lang, title=g.get('title', '')),
                                                          "sections": secs, "duration_ms": dur, "era": g.get("era")}})
        qs = g.get("quiz")
        for q in (qs if isinstance(qs, list) else [qs] if qs else []):
            if q.get("targets"):
                aids.append({"module": "SpotIt", "spec": {"schema": "spot-it/1", "clock": gid, "title": t("modules.kit.spot_title", lang, title=g.get('title', '')),
                                                          "prompt_html": q.get("prompt_html"), "targets": q["targets"], "tolerance_ms": q.get("tolerance_ms", 400),
                                                          "label": q.get("label", t("modules.tap.label", lang)), "era": g.get("era")}})
        for key in ("composed", "recorded"):
            y = str(g.get(key) or "")[:4]
            if y.isdigit():
                events.append({"year": int(y), "label": t(f"modules.kit.event_{key}", lang, title=g.get('title', ''))})
    if len(events) >= 2:
        aids.append({"module": "Timeline", "spec": {"schema": "timeline/1", "title": t("modules.kit.timeline_title", lang), "events": events}})
    return aids


def chapter_aids(specs: Path, order) -> list[dict]:
    """Aids the chapter lists itself: specs/index.json "aids": [{"module": "Timeline", "file": "timeline-x.json"}]."""
    out = []
    for x in (order.get("aids") or []) if isinstance(order, dict) else []:
        f = specs / str(x.get("file", ""))
        if x.get("module") in AID_MODULES and f.is_file():
            out.append({"module": x["module"], "spec": json.loads(f.read_text(encoding="utf-8"))})
    return out


def demo(out: Path, chapter: Path, samples: bool = True, lang: str = "en") -> Path:
    """A page with every listening guide of a course chapter, built from its specs as they are (the page's own words in
    lang; the modules follow its <html lang>)."""
    specs = chapter / "specs"
    order = json.loads((specs / "index.json").read_text(encoding="utf-8")) if (specs / "index.json").exists() else {}
    names = [x if isinstance(x, str) else x.get("guide") or x.get("file") for x in (order.get("guides") or [])] if isinstance(order, dict) else []
    files = [specs / (n if n.endswith(".json") else f"guide-{n}.json") for n in names if n] or sorted(specs.glob("guide-*.json"))
    guides = []
    for f in files:
        if f.exists():
            g = json.loads(f.read_text(encoding="utf-8"))
            if str(g.get("schema", "")).startswith("listening-guide/1"):
                guides.append(g)
    explorer = None
    ex_name = order.get("explorer") if isinstance(order, dict) else None
    if ex_name and (specs / ex_name).exists():
        explorer = json.loads((specs / ex_name).read_text(encoding="utf-8"))
        if samples:  # the explorer's sounds, through the studio's fluidsynth path
            from . import instruments as I  # noqa: PLC0415
            from .synth import find_soundfont  # noqa: PLC0415
            I.write(out / "samples", find_soundfont("MuseScore_General"), I.keys_from_spec(explorer),
                    demos=I.demos_from_spec(explorer), ensemble=I.ensemble_from_spec(explorer))  # calibrated: solo and band
    aids = kit_from_guides(guides, lang) + chapter_aids(specs, order)
    media = chapter / "media"
    if media.is_dir():
        shutil.copytree(media, out / "media", dirs_exist_ok=True)
    package(out)
    data = json.dumps(guides, ensure_ascii=False).replace("</", "<\\/")
    exdata = json.dumps(explorer, ensure_ascii=False).replace("</", "<\\/")
    aiddata = json.dumps(aids, ensure_ascii=False).replace("</", "<\\/")
    html = f"""<!doctype html>
<html lang="{i18n.html_lang(lang)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{TH.head()}
<title>{t("modules.demo.page_title", lang)}</title>
<link rel="stylesheet" href="studio-modules/fonts.css"><link rel="stylesheet" href="studio-modules/tokens.css"><link rel="stylesheet" href="studio-modules/modules.css">
<style>body{{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans)}}main{{max-width:var(--wrap);margin:0 auto;padding:var(--s-7) var(--gutter);display:flex;flex-direction:column;gap:var(--s-7)}}#kit{{display:flex;flex-direction:column;gap:var(--s-6)}}
.demo-h h1{{font:600 clamp(2rem,4vw,3rem)/1.05 var(--serif);margin:var(--s-2) 0}}.demo-h p{{color:var(--ink-2);max-width:70ch}}.k{{font:500 .8125rem var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--ink-2)}}
.theme{{position:fixed;top:6px;right:6px;z-index:6;color:var(--ink)}}
{TH.css()}
.eras{{position:fixed;top:56px;right:14px;z-index:5;display:flex;gap:4px;align-items:center;font:400 .8125rem var(--mono);background:var(--raise);border:1px solid var(--line-2);border-radius:999px;padding:4px 8px}}
.eras button{{min-width:32px;min-height:32px;border:0;border-radius:999px;background:none;color:var(--ink);font:inherit;cursor:pointer}}.eras button[aria-pressed="true"]{{background:var(--ink);color:var(--bg)}}
body[data-era]{{background:var(--era-paper);color:var(--era-ink)}}</style>
</head><body>
<div class="theme">{TH.button(lang)}</div>
<nav class="eras" aria-label="{t("modules.demo.era_aria", lang)}"><span>{t("modules.demo.era", lang)}</span></nav>
<main><header class="demo-h"><div class="k">{t("modules.demo.kicker", lang)}</div><h1>ListeningGuide</h1>
<p>{t("modules.demo.lede", lang)}</p></header>
<div id="guides"></div><section id="kit" aria-label="{t("modules.demo.kit_aria", lang)}"><div class="k">{t("modules.demo.kit_kicker", lang)}</div></section><div id="explorer"></div></main>
<script src="studio-modules/modules.js"></script>
<script>
document.querySelector('.demo-h').prepend(MTSound.control());  // the page's sound control, as a host's chrome shows it
// the era picker (spec 3.8 check: each aid in eras 0, I, IV, V and one of II or III, where the accent is the ink); ?era=N
(() => {{
  const nav = document.querySelector('.eras'), ERAS = [['', 'none'], ['0', '0'], ['1', 'I'], ['2', 'II'], ['4', 'IV'], ['5', 'V']];
  // the picker overrides each aid's own era (its spec's), so every aid can be judged in every era; "none" restores them
  const own = el => (el.dataset.specEra ??= el.dataset.era ?? '');
  const set = e => {{
    if (e) document.body.dataset.era = e; else delete document.body.dataset.era;
    for (const el of document.querySelectorAll('.sm-aid[data-era], .sm-aid, .sm-lg-strip')) {{ const o = own(el), v = e || o; if (v) el.dataset.era = v; else delete el.dataset.era; }}
    for (const b of nav.querySelectorAll('button')) b.setAttribute('aria-pressed', String(b.dataset.e === e));
  }};
  for (const [e, l] of ERAS) {{ const b = document.createElement('button'); b.type = 'button'; b.dataset.e = e; b.textContent = l; b.setAttribute('aria-label', e ? MT_I18N.t('modules.demo.era_n', {{ era: l }}) : MT_I18N.t('modules.demo.no_era')); b.onclick = () => set(e); nav.append(b); }}
  setTimeout(() => set(new URLSearchParams(location.search).get('era') || ''));  // after the aids below are built
}})();
const GUIDES = {data};
const box = document.getElementById('guides');
window.__guides = GUIDES.map(g => {{ const el = document.createElement('div'); box.append(el); return new StudioModules.ListeningGuide(el, g); }});
const AIDS = {aiddata};  // [{{module, spec}}]: each aid follows its guide's clock (spec.clock = the guide's id)
const kit = document.getElementById('kit');
window.__aids = AIDS.map(x => {{ const el = document.createElement('div'); el.className = 'demo-aid'; kit.append(el); el.dataset.module = x.module; return new StudioModules[x.module](el, x.spec); }});
const EX = {exdata};
window.__explorer = EX ? new StudioModules.InstrumentExplorer(document.getElementById('explorer'), EX) : null;
</script>
<script>{TH.js()}</script></body></html>
"""
    (out / "index.html").write_text(html, encoding="utf-8")
    return out / "index.html"


def spec_problems(specs: Path) -> list[str]:
    """The course review's Band A fields (director 2026-11-28; agreed with the course 2026-11-28) in a chapter's specs
    folder, as a data check: every guide with a synced score names its kind (score_kind "piano" | "ensemble", for the
    legend's second line); a form_label is the code "strains" (the kit's word in the page's language) or absent ("Sections"),
    never the English word; every chord symbol of the explorer's band demo has its job (shown big, the symbol beneath);
    a cell named in words is not a symbol and needs none."""
    if not specs.is_dir() or not any(specs.glob("*.json")):
        return [f"{specs}: no specs folder with JSON specs to check"]
    out, ch = [], f"{specs.resolve().parent.name}/"
    for f in sorted(specs.glob("guide-*.json")):
        g = json.loads(f.read_text(encoding="utf-8"))
        if not str(g.get("schema", "")).startswith("listening-guide/1"):
            continue
        sc = g.get("score") or {}
        if sc.get("svg") and (g.get("score_kind") or sc.get("kind")) not in ("piano", "ensemble"):
            out.append(f"{ch}{f.stem}: a synced score with no score_kind (piano or ensemble): its legend has one line of two")
        fl = g.get("form_label")
        if fl is not None and fl != "strains":
            out.append(f"{ch}{f.stem}: form_label {fl!r}: send the code \"strains\" (marches, rags, danzones) or nothing (\"Sections\")")
    ex = specs / "explorer.json"
    if ex.exists():
        e = json.loads(ex.read_text(encoding="utf-8"))
        # a cell named in words ("Whole-tone", "Black keys": course ch 10, 2026-11-28) is not a chord symbol: no job needed
        symbol = lambda x: re.fullmatch(r"[A-G][♯♭#b]?\S{0,8}", str(x or "").strip()) is not None  # noqa: E731
        bare = [c.get("label", "") for c in (e.get("ensemble_demo") or {}).get("chords") or [] if symbol(c.get("label")) and not str(c.get("job") or "").strip()]
        if bare:
            out.append(f"{ch}explorer: {len(bare)} chord cell(s) with no job label ({', '.join(bare[:6])})")
    return out

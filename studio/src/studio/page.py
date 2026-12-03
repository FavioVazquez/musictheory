"""Build pieces (engraving + audio) and write single-file offline HTML pages (piece, gallery, compare).

Single-file export (fonts and audio embedded as base64) follows the approach described in showtime (github.com/FavioVazquez/showtime, MIT)
skills/showtime/references/html-export.md. Heavy per-piece data (score SVG, note list) is gzip+base64 so a
gallery of a dozen pieces stays a few MB and only the opened piece is decoded.
"""

from __future__ import annotations

import base64
import datetime as dt
import gzip
import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import synth
from . import theme as TH
from .i18n import LANGS, PSEUDO, catalog, html_lang, js_prelude, t, tn
from . import engrave as engrave_mod
from .engrave import engrave
from .load import Source, load_path, load_text

WEB = Path(__file__).parent / "web"
CACHE = synth.ROOT / "out" / ".cache"

MIME = {"opus": "audio/ogg; codecs=opus", "mp3": "audio/mpeg"}
SUFFIX = {"opus": ".ogg", "mp3": ".mp3"}


@dataclass
class Piece:
    id: str
    meta: dict
    svg: str
    incipit: str
    notes: list
    measures: list
    staves: list[dict]
    duration: int
    abc: str | None
    audio: list[dict]               # {label, mime, data(bytes)}
    render: dict = field(default_factory=dict)
    incipit_alt: list = field(default_factory=list)  # fewer-staves thumbnails (engrave, design ST4): {staves, svg}

    def index_entry(self) -> dict:
        return {"id": self.id, "meta": self.meta, "duration": self.duration, "staves": self.staves,
                "n_notes": len(self.notes), "n_measures": len(self.measures), "incipit": self.incipit,
                **({"incipit_alt": self.incipit_alt} if self.incipit_alt else {}),
                # the recording's own length (design minor, 011cbe7: the card said 0:04 where the player said 0:09, the
                # render's tail of padding and release): the card shows what the player plays
                **({"audio_ms": ogg_ms(self.audio[0]["data"])} if self.audio and self.audio[0].get("data", b"")[:4] == b"OggS" else {}),
                "audio": [{"label": a["label"], "mime": a["mime"], "loudness": a.get("loudness")} for a in self.audio], "render": self.render,
                # a piece not readable as music shows the start of its text on its card (design QA S1)
                **({"abc_head": "\n".join([ln[:80] for ln in self.abc.splitlines() if ln.strip()][:7])} if (self.render.get("error") or self.render.get("unwritable")) and self.abc else {})}

    def payload(self) -> dict:
        return {"svg": self.svg, "notes": self.notes, "measures": self.measures, "abc": self.abc}


def _slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower() or "piece"


def _title_from_id(pid: str) -> str:
    """Corpus ABC carries no title (docs/ARCHITECTURE.md); "src:kernData/Chorales_Bach_073" -> "Chorales Bach 073"."""
    tail = re.split(r"[:/]", str(pid))[-1]
    tail = re.sub(r"\.(krn|abc|xml|musicxml|mxl|mei|mid)$", "", tail)
    return re.sub(r"[_\s]+", " ", tail).strip() or str(pid)


def check_site(site: dict, pieces: list) -> list[str]:
    """Warnings for story ids that name no piece in this build (they are skipped on the page)."""
    ids = {p.id for p in pieces}
    st = (site or {}).get("story") or {}
    out = [f"story stop {x.get('id')!r} is not in this build" for x in st.get("stops", []) if x.get("id") not in ids]
    out += [f"story.generated {g!r} is not in this build" for g in st.get("generated", []) if g not in ids]
    out += [f"story.hero_pieces {g!r} is not in this build" for g in st.get("hero_pieces", []) if g not in ids]
    return out


def _programs(staves, spec) -> dict[int, int]:
    """staff n -> GM program. spec: None | "violin" | 40 | ["voice", "piano", "piano"] | {"1": "oboe"}."""
    progs: dict[int, int] = {}
    for s in staves:
        p = synth.program_for(s.label, -1)
        if p < 0:
            p = s.program if s.program is not None else 0
        progs[s.n] = p
    if spec is None:
        return progs
    if isinstance(spec, (str, int)):
        return {s.n: synth.resolve_program(spec) for s in staves}
    if isinstance(spec, list):
        for s, x in zip(staves, spec):
            progs[s.n] = synth.resolve_program(x)
        return progs
    if isinstance(spec, dict):
        for k, x in spec.items():
            progs[int(k)] = synth.resolve_program(x)
        return progs
    raise ValueError(f"bad instruments spec: {spec!r}")


def _instrument(p: int, lang: str = "en", form: str = "name") -> str:
    """A GM program as a page names it: form "name" in a sound or staff label ("English Horn"), "lower" after a staff's
    arrow ("english horn"); a program the studio has no name for is "GM <n>"."""
    n = synth.GM_NAMES.get(p)
    return t(f"page.instrument.{n.replace(' ', '_')}.{form}", lang) if n else t("page.instrument.gm_program", lang, n=p)


def _sound_label(progs: dict[int, int], lang: str = "en") -> str:
    # one name per program (a program's name is unique), the first three, in staff order; an unnamed program reads
    # "Gm <n>" here, as it always has (the label was title-cased as a whole)
    return t("page.sound.join", lang).join(_instrument(p, lang) if p in synth.GM_NAMES else _instrument(p, lang).title()
                                           for p in list(dict.fromkeys(progs.values()))[:3])


def _audio(notes, progs, duration, fmt, sf, reverb) -> tuple[bytes, dict | None]:
    sf_path = synth.find_soundfont(sf)
    key = hashlib.sha256(json.dumps([notes, sorted(progs.items()), duration, fmt, sf_path.name, reverb, "48k",
                                     synth.engine_name(), 5, synth.TARGET_LUFS, synth.MAX_TRUE_PEAK]).encode()).hexdigest()[:24]
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / f"{key}{SUFFIX[fmt]}"
    if out.exists() and out.stat().st_size > synth.MAX_AUDIO_BYTES:
        out.unlink()  # cached before the size cap: render again within it
    lj = Path(str(out) + ".loudness.json")
    if out.exists() and lj.exists() and json.loads(lj.read_text()).get("true_peak", -99) > synth.MAX_TRUE_PEAK + 0.05:
        out.unlink()  # cached before the codec-overshoot trim: render again
    if not out.exists():
        tmp = out.with_suffix(f".{os.getpid()}.part" + SUFFIX[fmt])  # one temp per worker: parallel builds
        synth.render_audio(notes, progs, duration, tmp, sf=sf, fmt=fmt, reverb=reverb)
        side = Path(str(tmp) + ".loudness.json")
        if side.exists():
            side.rename(str(out) + ".loudness.json")
        tmp.rename(out)
    lj = Path(str(out) + ".loudness.json")
    return out.read_bytes(), (json.loads(lj.read_text()) if lj.exists() else None)


def ogg_ms(data: bytes) -> int | None:
    """An Ogg Opus stream's length in ms: the last page's granule position less the pre-skip, at 48 kHz (RFC 7845)."""
    i, h = data.rfind(b"OggS"), data.find(b"OpusHead")
    if i < 0 or h < 0 or len(data) < i + 14 or len(data) < h + 12:
        return None
    gran, skip = int.from_bytes(data[i + 6:i + 14], "little"), int.from_bytes(data[h + 10:h + 12], "little")
    return max(0, round((gran - skip) / 48)) if 0 < gran < 1 << 62 else None


def build_piece(src: Source, meta: dict, *, pid: str | None = None, render: dict | None = None,
                audio_fmt: str = "opus", soundfont: str | None = None, log=print, lang: str = "en") -> Piece:
    """Engrave + synthesize one piece. ``render`` keys: instruments, tempo_bpm, tempo_scale, measures, alt,
    reverb (dry|room|hall|church), font, lyrics (default true), words (text directions, default true), harmony (chord symbols, default false), label,
    incipit_from (first bar of the card thumbnail)."""
    r = dict(render or {})
    font = r.get("font", "Leipzig")
    scale = float(r.get("tempo_scale", 1.0))
    ekw = dict(font=font, measures=r.get("measures"), harmony=bool(r.get("harmony", False)),
               lyrics=bool(r.get("lyrics", True)), words=bool(r.get("words", True)),
               incipit_from=int(r.get("incipit_from", 1)),
               # a model sample's card shows its first three staves, readable at card size (design QA S7)
               incipit_max_staves=int(r.get("incipit_max_staves", 3 if meta.get("kind") == "generated" or meta.get("sample_id") else 0)) or None)
    # a pitch no notation writes (engrave.unwritable): the score is not drawn, its text is shown; the audio stays
    unw = engrave_mod.unwritable(src)
    if unw:
        ekw["draw"] = False
    eng = engrave(src, tempo_scale=scale, **ekw)
    if not eng.notes and not unw:
        raise ValueError("no playable notes in the score")
    if r.get("tempo_bpm") and eng.tempo_bpm:
        scale = float(r["tempo_bpm"]) / eng.tempo_bpm * scale
        eng = engrave(src, tempo_scale=scale, **ekw)
    meta = dict(meta)
    real_title = eng.title if eng.title and not eng.title.lower().startswith("music21") else ""
    meta.setdefault("title", real_title or _title_from_id(pid or meta.get("id") or "Untitled"))
    if eng.composer and eng.composer.lower() != "music21":
        meta.setdefault("composer", eng.composer)
    pid = pid or meta.get("id") or _slug(f"{meta.get('composer', '')}-{meta['title']}")
    reverb = r.get("reverb", "room")
    if reverb not in synth.REVERB:
        raise ValueError(f"reverb must be one of {', '.join(synth.REVERB)}")
    progs = _programs(eng.staves, r.get("instruments"))
    renders = [{"label": r.get("label") or _sound_label(progs, lang), "progs": progs}]
    for alt in r.get("alt", []):
        renders.append({"label": alt.get("label") or "", "progs": _programs(eng.staves, alt.get("instruments"))})
        if not renders[-1]["label"]:
            renders[-1]["label"] = _sound_label(renders[-1]["progs"], lang)
    audio = []
    for rr in renders if eng.notes else []:
        log(f"  synth {pid}: {rr['label']} ({eng.duration_ms / 1000:.0f}s)")
        data, loud = _audio(eng.audio_notes, rr["progs"], eng.duration_ms, audio_fmt, soundfont, reverb)
        audio.append({"label": rr["label"], "mime": MIME[audio_fmt], "data": data, "loudness": loud})
    def _label(s):  # unnamed staves (MIDI, bare ABC) take their instrument's name
        if s.label:
            return s.label
        p = progs.get(s.n, 0)
        return _instrument(p, lang) if p in synth.GM_NAMES else t("page.staff.n", lang, n=s.n)

    staves = [{"n": s.n, "label": _label(s), "instrument": _instrument(progs.get(s.n, 0), lang, "lower")} for s in eng.staves]
    rinfo = {"tempo_bpm": eng.tempo_bpm,
             "origin": t(f"page.origin.{src.origin.replace('-', '_')}", lang) if src.origin in ORIGINS else src.origin,
             "soundfont": synth.find_soundfont(soundfont).stem, "reverb": reverb, "engine": synth.engine_name()}
    if src.fixes:
        rinfo["fixes"] = [repair_note(x, lang) for x in src.fixes]
    if unw:
        rinfo["unwritable"] = dict(unw, caption=unwritable_caption(unw, lang))
    if eng.n_written and eng.n_written != len(eng.measures):  # design SM14 (1badd15): "20 bars" under a 10-bar score with a repeat
        rinfo["bars_written"] = eng.n_written
    if eng.incipit_bars and eng.incipit_bars.split("-")[0] != "1":
        rinfo["incipit_bars"] = eng.incipit_bars  # the card shows these bars (a prompted sample's continuation)
    if eng.incipit_staves:
        rinfo["incipit_staves"] = eng.incipit_staves  # the card shows only the first staves
    for k in ("incipit_labels", "prompt_labels", "incipit_counts"):  # the bars' printed numbers: captions name what is drawn (director, 011cbe7)
        if eng.extra.get(k):
            rinfo[k] = eng.extra[k]
    dur = eng.duration_ms
    if unw and audio:  # design ST3 (011cbe7): card 6 read "0:00" (the engraver's 333 ms) over a 7 s recording; with no
        dur = max(dur, *[ogg_ms(a["data"]) or 0 for a in audio])  # score drawn, its length is the recording's
    return Piece(id=pid, meta=meta, svg=eng.svg, incipit=eng.incipit, notes=eng.notes, measures=eng.measures,
                 staves=staves, duration=dur, abc=src.abc, audio=audio, render=rinfo, incipit_alt=eng.incipit_alt)


# how a score reached the engraving (the piece's "Encoding" line), by Source.origin
ORIGINS = ("abc", "abc-interleaved", "kern", "musicxml", "mei", "midi", "lilypond")


FONTS = [("Fraunces", "fraunces.woff2", "100 900"), ("Inter", "inter.woff2", "100 900"),
         ("JetBrains Mono", "jetbrains-mono.woff2", "100 800")]


def _font_css(prefix: str | None = None) -> str:
    """@font-face rules: fonts embedded as data URIs, or (prefix) loaded from files next to the page."""
    css = []
    for fam, f, w in FONTS:
        src = f"{prefix}{f}" if prefix is not None else \
            "data:font/woff2;base64," + base64.b64encode((WEB / "fonts" / f).read_bytes()).decode()
        css.append(f'@font-face{{font-family:"{fam}";src:url({src}) format("woff2");font-weight:{w};font-display:swap}}')
    return "\n".join(css)


# Absolute paths never reach a page: a path inside the repository becomes repository-relative (a worktree's prefix
# is dropped too), a scratch path becomes "tmp/...", and any other home path keeps only its last two parts.
_REPO_PATH = re.compile(r"/(?:home|Users)/[^\s\"'<>]*?/musictheory/(?:\.claude/worktrees/[^/\s\"'<>]+/)?")
_TMP_PATH = re.compile(r"/tmp/claude-\d+/(?:[^/\s\"'<>]+/)*")
_HOME_PATH = re.compile(r"/(?:home|Users)/[^\s\"'<>]+")


def repo_paths(obj):
    """obj with every absolute path in its strings rewritten (recursive; dict keys untouched)."""
    if isinstance(obj, str):
        if "/" not in obj:
            return obj
        s = _REPO_PATH.sub("", obj)
        s = _TMP_PATH.sub("tmp/", s)
        return _HOME_PATH.sub(lambda m: "/".join(m.group(0).rstrip("/").split("/")[-2:]), s)
    if isinstance(obj, dict):
        return {k: repo_paths(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [repo_paths(v) for v in obj]
    return obj


def _js_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _gz_b64(obj) -> str:
    return base64.b64encode(gzip.compress(json.dumps(obj, separators=(",", ":")).encode(), 9)).decode()


def _payload_b64(p: Piece) -> str:
    return _gz_b64(p.payload())


def write_page(pieces: list[Piece], out: Path, *, site: dict | None = None, mode: str = "gallery",
               single_file: bool = False, lang: str = "en", shared_audio: str | None = None) -> Path:
    """Write the page. Default: a light ``out`` HTML file (index, styles, app) plus, next to it, ``assets/``
    (fonts), ``pieces/<n>.js`` (score + notes, loaded on demand by a script tag, so it also works from file://),
    ``thumbs/<n>.js`` (the card's thumbnail drawings, incipit and incipit_alt, loaded as the card nears the screen:
    page weight, director 2026-11-27; they were 0.71 of the story's 0.96 MB gzipped first load) and
    ``audio/<n>-<k>.ogg``. ``single_file``: everything embedded in one HTML file. ``shared_audio`` (a language's twin
    page, owner 2026-11-28: every page in English and Spanish): the folder of the English page, relative to this one
    (``../../story/``); the audio is that page's (checked: the same piece's take, the same format and length to 20 ms;
    a missing or different file stops the build),
    and is not copied, so the Spanish tree carries no second copy of the recordings."""
    site = dict(site or {})
    site.setdefault("mode", mode)
    site.setdefault("generated", dt.date.today().isoformat())
    title = site.get("page_title") or (pieces[0].meta.get("title") if mode == "piece" else site.get("title")) or t("page.html.title_fallback", lang)
    out.parent.mkdir(parents=True, exist_ok=True)
    entries = [p.index_entry() for p in pieces]
    # index.html owns its folder; any other name gets a sibling "<stem>_files/" folder so pages never collide
    rel = "" if out.name == "index.html" else f"{out.stem}_files/"
    if not single_file:
        d = out.parent / rel if rel else out.parent
        for sub in ("pieces", "thumbs", "assets") + (() if shared_audio else ("audio",)):
            (d / sub).mkdir(parents=True, exist_ok=True)
        for old in list((d / "pieces").glob("*.js")) + list((d / "thumbs").glob("*.js")) + list((d / "audio").glob("*.ogg")) + list((d / "audio").glob("*.mp3")):
            old.unlink()  # only files this writer owns
        for _, f, _w in FONTS:
            (d / "assets" / f).write_bytes((WEB / "fonts" / f).read_bytes())
        for lic in (WEB / "fonts").glob("OFL-*.txt"):  # each font ships with its licence beside it
            (d / "assets" / lic.name).write_bytes(lic.read_bytes())
        TH.favicon(d / "assets")  # design's favicon, this page's own copy
        for i, (p, e) in enumerate(zip(pieces, entries)):
            (d / "pieces" / f"{i}.js").write_text(f'__studioPiece({i},"{_payload_b64(p)}");\n', encoding="utf-8")
            e["src"] = f"{rel}pieces/{i}.js"
            if e.get("incipit"):  # the drawings leave the index; the card loads them (app.js loadThumb)
                th = {"incipit": e.pop("incipit"), "incipit_alt": e.pop("incipit_alt", None) or []}
                (d / "thumbs" / f"{i}.js").write_text(f'__studioThumb({i},"{_gz_b64(th)}");\n', encoding="utf-8")
                e["thumb"] = f"{rel}thumbs/{i}.js"
            for k, (a, ea) in enumerate(zip(p.audio, e["audio"])):
                ext = ".mp3" if "mpeg" in a["mime"] else ".ogg"
                if shared_audio:
                    # the same piece's take, rendered from the same notes: an encode is not byte-stable (the Ogg
                    # stream's serial number is random), so the twin must exist, in the same format, as long to 20 ms
                    twin = (d / shared_audio / "audio" / f"{i}-{k}{ext}").resolve()
                    tb = twin.read_bytes() if twin.exists() else b""
                    same = tb == a["data"] or (ext == ".ogg" and ogg_ms(tb) is not None and ogg_ms(a["data"]) is not None
                                               and abs(ogg_ms(tb) - ogg_ms(a["data"])) <= 20)
                    if not same:
                        raise SystemExit(f"shared audio: {twin} is missing or is not this page's piece {i} take {k} "
                                         f"({ogg_ms(tb) if tb else 'missing'} ms vs {ogg_ms(a['data'])} ms)")
                    ea["src"] = f"{shared_audio}audio/{i}-{k}{ext}"
                else:
                    (d / "audio" / f"{i}-{k}{ext}").write_bytes(a["data"])
                    ea["src"] = f"{rel}audio/{i}-{k}{ext}"
    index = repo_paths({"site": site, "pieces": entries})
    parts = [
        "<!doctype html>", f'<html lang="{html_lang(lang)}">', "<head>", '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        TH.head(),  # the theme before the first paint (design's kit, web/theme/head.html): 'mt-theme', else the OS
        "" if single_file else TH.favicon_links(rel + "assets/"),  # design's favicon, right after the theme's head
        f"<title>{t('page.html.title', lang, title=_esc(title))}</title>",
        '<meta name="generator" content="musictheory studio">',
        f'<meta http-equiv="refresh" content="{int(site["refresh_s"])}">' if site.get("refresh_s") else "",
        f"<style>{_font_css(None if single_file else rel + 'assets/')}\n{(WEB / 'app.css').read_text()}\n{TH.css()}</style>",
        "</head>", "<body>", '<div id="app"></div>', TH.template(lang),
        f'<script type="application/json" id="studio-index">{_js_json(index)}</script>',
        # the app runs as soon as the small index is parsed; heavy data follows (single file) or loads on demand
        f"<script>{js_prelude(lang, ('app', 'sound', 'lang'))}</script>",  # MT_I18N and the page's texts, before sound.js and app.js
        f"<script>{(WEB / 'sound.js').read_text()}</script>",  # the page's sound bus (volume, mute, fades, one sound at a time)
        f"<script>{(WEB / 'langbar.js').read_text()}</script>",  # the EN · ES picker and the Menu under 520 px (design 53516e2)
        f"<script>{TH.js()}</script>",  # MTTheme, the one switch (design's kit, web/theme/mt-theme.js), before app.js builds the bar
        f"<script>{(WEB / 'app.js').read_text()}</script>",
    ]
    if single_file:
        for i, p in enumerate(pieces):
            parts.append(f'<script type="application/octet-stream" id="piece-{i}">{_payload_b64(p)}</script>')
            for k, a in enumerate(p.audio):
                parts.append(f'<script type="application/octet-stream" id="audio-{i}-{k}">{base64.b64encode(a["data"]).decode()}</script>')
    parts += ["</body>", "</html>"]
    out.write_text("\n".join(parts), encoding="utf-8")
    return out


def _esc(s: str) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def source_from_record(rec: dict, base: Path) -> Source:
    """A gallery record names its score by ``abc`` (inline text, corpus records), ``path`` (relative to the
    JSONL's folder), ``music21`` (a path inside music21's bundled corpus) or ``sample_id`` (generations index:
    ``<sample_id>.abc`` next to the index)."""
    from .pools import guard_path, refuse_unseen

    refuse_unseen([rec], rec.get("id") or rec.get("sample_id") or "a record")
    if rec.get("path"):
        p = Path(rec["path"])
        p = p if p.is_absolute() else (base / p)
        guard_path(p)
        return load_path(p)
    if rec.get("music21"):
        import music21

        return load_path(Path(music21.__file__).parent / "corpus" / rec["music21"])
    if rec.get("abc"):
        return load_text(rec["abc"], ".abc")
    if rec.get("sample_id"):  # model output: read tolerantly (repair.py), every change listed on the page
        guard_path(base / f"{rec['sample_id']}.abc")
        return load_path(base / f"{rec['sample_id']}.abc", tolerant=rec.get("tolerant", True))
    raise ValueError(f"record {rec.get('id') or rec.get('sample_id')}: needs abc, path, music21 or sample_id")


META_SKIP = {"abc", "path", "music21", "render"}
SAMPLE_KEYS = ("checkpoint", "arm", "prompt_id", "temperature", "seed")


# generations index (model lane, mtmodel/sample.py): fields shown as details, in this order
SAMPLE_DETAIL_KEYS = ("arm", "prompt_id", "prompt_category", "prompt_bars", "prompt_source_id", "temperature",
                      "top_k", "top_p", "min_p", "seed", "train_seed", "n_new_tokens", "stopped_at_eos")
SAMPLE_HIDDEN = {"checkpoint", "checkpoint_sha256", "checkpoint_select_metric", "checkpoint_best_val", "mode",
                 "max_total_tokens", "max_new_tokens", "n_prompt_tokens", "checkpoint_name", "checkpoint_step"}


def unwritable_caption(u: dict, lang: str = "en") -> str:
    """engrave.unwritable's caption (a pitch no notation writes) in lang; in English, engrave's own sentence."""
    where = t("page.unwritable.where_first", lang) if u.get("first") else t("page.unwritable.where_bar", lang, bar=u["bar"])
    note = tn(f"page.unwritable.note_{u['direction']}", u["octaves"], lang)
    more = u.get("more") or 0
    return (t("page.unwritable.caption", lang, where=where, note=note) if not more
            else tn("page.unwritable.caption_more", more, lang, where=where, note=note))


# repair.py's notes (what the reader is told was done to an ABC text so it could be drawn), by kind: in English the note
# as repair writes it, in another language the same facts from the catalogue (page.fix.*)
_FIXES = [
    (re.compile(r"No L: \(unit note length\) line: used the ABC 2\.1 default L:(?P<unit>\S+?)(?P<nm> \(no meter given\))?\.$"),
     lambda m, lang: t("page.fix.no_l_nometer" if m["nm"] else "page.fix.no_l", lang, unit=m["unit"])),
    (re.compile(r"No K: \(key\) line, which ABC requires: read as K:C, no key signature; every accidental is drawn as written\.$"),
     lambda m, lang: t("page.fix.no_k", lang)),
    (re.compile(r"Skipped (?P<n>\d+) lines? with no voice marker \(lines? (?P<lines>.+)\)\.$"),
     lambda m, lang: tn("page.fix.skipped", int(m["n"]), lang, lines=m["lines"])),
    (re.compile(r"Hid (?P<n>\d+) voices? that never sounds? \(only rests or empty bars\): (?P<voices>.+)\.$"),
     lambda m, lang: tn("page.fix.hid", int(m["n"]), lang, voices=m["voices"])),
    (re.compile(r"Filled (?P<n>\d+) missing voice bars? with hidden rests so that every voice keeps the same bar count on each line .*\.$"),
     lambda m, lang: tn("page.fix.filled", int(m["n"]), lang)),
    (re.compile(r"Closed (?P<n>\d+) voice bars? that had no bar line at the end of its line\.$"),
     lambda m, lang: tn("page.fix.closed", int(m["n"]), lang)),
    (re.compile(r"Blanked (?P<n>\d+) bars? that no ABC reader can parse; each shows as an empty bar: (?P<list>.+)\.$"),
     lambda m, lang: tn("page.fix.blanked", int(m["n"]), lang, bars=m["list"])),
]


def repair_note(note: str, lang: str = "en") -> str:
    if lang == "en":
        return note
    for rx, fn in _FIXES:
        m = rx.match(note)
        if m:
            return fn(m, lang)
    return note


def checkpoint_name(name: str, lang: str = "en") -> str:
    """A run's checkpoint name in lang where the catalogue has it (page.meta.checkpoint.<name>: "best"), else as it is."""
    from .i18n import catalog  # noqa: PLC0415

    k = f"page.meta.checkpoint.{name}"
    return t(k, lang) if k in catalog(lang) else name


def meta_from_record(rec: dict, lang: str = "en") -> dict:
    meta = {k: v for k, v in rec.items() if k not in META_SKIP}
    if "sample_id" in rec:
        meta.setdefault("id", rec["sample_id"])
        meta.setdefault("kind", "generated")
        meta.setdefault("title", rec["sample_id"])
        meta.setdefault("composer", t("page.meta.composer_model", lang))
        details = dict(meta.get("details") or {})
        ck = rec.get("checkpoint_name") or (Path(str(rec.get("checkpoint", ""))).stem or None)
        if ck:
            ckn = checkpoint_name(ck, lang)  # "best" is the run's word: in the page's language
            details["checkpoint"] = t("page.meta.checkpoint_step", lang, name=ckn, step=rec["checkpoint_step"]) if rec.get("checkpoint_step") is not None else ckn
        for k in SAMPLE_DETAIL_KEYS:
            if rec.get(k) is not None:
                details[k] = rec[k]
        for k in set(SAMPLE_DETAIL_KEYS) | SAMPLE_HIDDEN:
            if k not in ("prompt_bars", "prompt_source_id", "arm", "temperature", "prompt_category"):
                meta.pop(k, None)
        meta["details"] = details
    return meta


# the reason a page gives for a text it could not engrave, in words (design 1badd15 wave 1: the pages showed the
# reader's raw exceptions, "ValueError: ...", "AttributeError: 'Opus' object ...", and the ABC padding's own marker).
# The exception itself stays in the build log.
# The words are the catalogue's page.error.<code>.
PLAIN_ERRORS = [
    (r"no playable notes", "no_notes"),
    (r"Bad chord indicator|no closing bracket", "chord_bracket"),
    (r"no active default note length", "no_note_length"),
    (r"MeterException|time signature|partition by", "time_signature"),
    (r"TimeoutError|timed out|took too long", "timeout"),
    (r"Verovio could not load", "verovio_load"),
]


def plain_error_code(error: str) -> str:
    for pat, code in PLAIN_ERRORS:
        if re.search(pat, error or "", re.I):
            return code
    return "abc_reader"


def plain_error(error: str, lang: str = "en") -> str:
    return t(f"page.error.{plain_error_code(error)}", lang)


def plain_error_all(error: str) -> set[str]:
    """plain_error's words for error in every language the catalogue holds (for a check that reads a built page,
    whatever its language)."""
    key = f"page.error.{plain_error_code(error)}"
    return {c[key] for c in (catalog(x) for x in (*LANGS, PSEUDO)) if key in c}


def text_piece(meta: dict, abc: str | None, error: str, lang: str = "en") -> "Piece":
    """A record that could not be engraved or played. Kept on the page (with its text and the reason, in words:
    plain_error), never silently dropped: generated samples are shown unfiltered (docs/INTENT.md rules 4-5)."""
    error = plain_error(error, lang)
    meta = dict(meta)
    meta.setdefault("title", meta.get("id", "untitled"))
    return Piece(id=meta.get("id") or "untitled", meta=meta, svg="", incipit="", notes=[], measures=[], staves=[],
                 duration=0, abc=abc, audio=[], render={"error": error})

"""sm-xray frame pages (design spec 3.5, section 12): a showtime X-ray job made into one offline page that the
StudioModules.XRay host module frames after a press.

    uv run studio xray-frame --job JOB_DIR --out OUT_DIR --id NAME [--era N | --night] [--showtime DIR]

The page holds the clip, showtime's own X-ray drawing (templates/xray/xray.js and the job's mechanism, MIT, vendored
at third_party/showtime@2efdb115bec3) and the job's xray.json / showtime.json / notes.json inline. It does not load
showtime's stage.js (in render mode that replaces Date, performance.now, requestAnimationFrame and Math.random for
the whole page): a small stand-in (web/modules/xray-frame.js) gives xray.js the hooks it calls (ST.info, onSeek,
waitFor, progress, ease), serves the three files from the inline JSON (so the page works from disk and makes no
request), and draws each frame on the clip's own presented frame. The page carries the studio's sound bus, so the
film's sound has the site's level, mute and fades; the host talks to it by postMessage (the bridge, spec 12.3).

The showtime files ship as separate, byte-identical copies of the vendored open-source showtime (and its LICENSE),
under <id>/showtime/<the same path as in its skill dir>; verify() checks each against it. Only that copy is accepted
as the source (never any other copy of showtime). The site's look (the era's paper, ink and accent, or the
night) is applied by the frame's own runtime: it maps showtime's palette colours as they are drawn on the canvas and
reads its strip legend's "red" as "lit". showtime's code is not changed. Job content (xray.json, showtime.json,
notes.json, a mechanism the hero lane wrote) ships inline or under <id>/job/ and is checked for private names.

Honesty (spec 12.5): a job without a passing receipt (<job>/xray/verify.json: status PASS, every event on its frame,
audio within 20 ms) is refused unless allow_unverified is set (development pages only, labelled so). The credit and
the "generic mechanism" line come from showtime.json; the prompt and commands (showtime.json "xray".made) and source
paths are not copied.
"""

from __future__ import annotations

import hashlib
import html
import json
import math
import re
import unicodedata
import shutil
import subprocess
from pathlib import Path

from . import i18n
from .i18n import t
from .page import WEB

MAX_CLIP_BYTES = 4_000_000     # spec 12.5: an X-ray's clip is at most 4 MB
MAX_POSTER_BYTES = 150_000     # and its poster at most 150 KB
MAX_LAG_MS = 20.0              # the receipt: audio within 20 ms
SHOWTIME_DIR = "showtime@2efdb115bec3"

# design/tokens.css (spec 3.8): the era worlds' paper, ink and accent, oklch (L %, C, h)
ERA_OKLCH = {
    0: {"paper": (93, 0.022, 80), "ink": (21, 0.018, 55), "accent": (40, 0.06, 55)},
    1: {"paper": (91, 0.03, 82), "ink": (19, 0.015, 60), "accent": (48, 0.15, 25)},
    2: {"paper": (93, 0.02, 85), "ink": (22, 0.02, 50), "accent": (22, 0.02, 50)},
    3: {"paper": (96, 0.008, 90), "ink": (17, 0.01, 260), "accent": (17, 0.01, 260)},
    4: {"paper": (90, 0.035, 80), "ink": (20, 0.02, 50), "accent": (45, 0.07, 245)},
    5: {"paper": (91, 0.015, 72), "ink": (20, 0.02, 160), "accent": (36, 0.085, 157)},
}
NIGHT = {"paper": (16, 0.025, 255), "ink": (93, 0.035, 85), "accent": (93, 0.035, 85)}  # the sky ground and star ink


def oklch_rgb(L: float, C: float, h: float) -> list[int]:
    """oklch (L in %, C, h in degrees) to sRGB 0-255 (Björn Ottosson's OKLab matrices), clipped to the gamut."""
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l_ = (L / 100) + 0.3963377774 * a + 0.2158037573 * b
    m_ = (L / 100) - 0.1055613458 * a - 0.0638541728 * b
    s_ = (L / 100) - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    lin = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
           -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
           -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
    enc = lambda v: 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055  # noqa: E731
    return [int(round(255 * min(1.0, max(0.0, enc(v))))) for v in lin]


# showtime's own palettes (templates/xray/xray.js THEMES): the frame maps their colours to the site's as drawn
SHOWTIME_PALETTE = {
    "light": {"l": [24, 62, 120], "i": [18, 30, 52], "bg": [244, 240, 231], "h": [214, 40, 57], "hotink": "#a81b2b", "muted": "#465267"},
    "dark": {"l": [143, 211, 255], "i": [233, 243, 255], "bg": [7, 11, 22], "h": [255, 74, 61], "hotink": "#ff7468", "muted": "#a9bdd6"},
}


def theme(era: int | None = None, night: bool = False) -> tuple[str, str, dict]:
    """(our name, showtime's base theme, the colour map): showtime's lines and text to the era's ink, its paper to the
    era's paper, its acting red to the era's accent (in eras II and III the accent is the ink); the night: star ink on
    the sky ground. The map is applied by xray-frame.js as the drawing is painted."""
    if night:
        P, name, base = NIGHT, "night", "dark"
    else:
        e = int(era if era is not None else 5)
        P, name, base = ERA_OKLCH[e], f"era{e}", "light"
    ink, paper, acc = oklch_rgb(*P["ink"]), oklch_rgb(*P["paper"]), oklch_rgb(*P["accent"])
    hx = lambda c: "#" + "".join(f"{v:02x}" for v in c)  # noqa: E731
    mid = [round(i * .62 + p * .38) for i, p in zip(ink, paper)]
    S = SHOWTIME_PALETTE[base]
    cmap = {"rgb": [[S["l"], ink], [S["i"], ink], [S["bg"], paper], [S["h"], acc]],
            "hex": {S["hotink"]: hx(acc), S["muted"]: hx(mid)}, "accent": acc, "ink": ink, "paper": paper}
    return name, base, cmap


# private names (hashed)
PRIVATE_HASHES = frozenset({
    "77e8502ea31cf6aee1096d99bc5a673ec494a2a85ee62f0e9c77f2b50d1a8bdb",
    "01f3c2eaed4a1fe7cc94ffff101993da43bacee851dc1bbbcf70f1f6f1af848d",
    "87ab025623fd4215b55fc091f90767f7c5beb08a590dd42b37c6d58f0e4422be",
})
HOME_PATH = re.compile(r"/home/[^/\s\"'<>]+/|(?<![\w.~/])~/")  # any absolute home path, whoever's
_TOKEN = re.compile(r"[a-z0-9]+(?:&[a-z0-9]+)?")


def _normal(text: str) -> str:
    return unicodedata.normalize("NFKC", html.unescape(text or "")).lower()


def private_names(text: str, hashes: frozenset | set | None = None) -> list[str]:
    """Private names in text that ships: a token (lower-case, NFKC, HTML entities decoded; words and the x&y form)
    whose sha256 is in the hashed list, or any home path. Returns what matched ([] when clean)."""
    H = PRIVATE_HASHES if hashes is None else hashes
    t = _normal(text)
    found = {w for w in set(_TOKEN.findall(t)) if hashlib.sha256(w.encode("utf-8")).hexdigest() in H}
    if HOME_PATH.search(t):
        found.add("a home path")
    return sorted(found)


def _vendored() -> Path:
    here = Path(__file__).resolve()
    for root in here.parents:
        c = root / "third_party" / SHOWTIME_DIR / "skills" / "showtime"
        if c.is_dir():
            return c.resolve()
    try:  # a worktree: the main checkout (git's common dir's parent) has third_party
        common = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=here.parent, capture_output=True, text=True, check=True).stdout.strip()
        c = (here.parent / common).resolve().parent / "third_party" / SHOWTIME_DIR / "skills" / "showtime"
        if c.is_dir():
            return c.resolve()
    except (OSError, subprocess.CalledProcessError):
        pass
    raise FileNotFoundError(f"third_party/{SHOWTIME_DIR} not found")


def find_showtime(explicit: str | Path | None = None) -> Path:
    """The vendored open-source showtime skill dir (third_party/<SHOWTIME_DIR>/skills/showtime). An explicit path is
    accepted only when it is that same copy: never any other copy of showtime (director, 2026-11-24)."""
    v = _vendored()
    if explicit is not None and Path(explicit).resolve() != v:
        raise ValueError(f"--showtime must be the vendored open-source copy third_party/{SHOWTIME_DIR}/skills/showtime, not {explicit}")
    return v


def certificate(path: Path, what: str) -> dict:
    """Code the hero lane wrote (a mechanism, a scene) ships only with its provenance certificate (director,
    2026-11-24): {"written_in": its worktree path or sha, "originality_check": "pass", "checked_at": a date-u stamp},
    from an originality check (no code copied from non-open sources) before the hand-over. It is checked here and never copied."""
    if not Path(path).is_file():
        raise ValueError(f"{what}: no provenance certificate ({Path(path).name}): code the hero lane wrote ships only with one")
    try:
        c = json.loads(Path(path).read_text(encoding="utf-8"))
    except ValueError as e:
        raise ValueError(f"{what}: the provenance certificate is not JSON ({e})") from None
    ok = (isinstance(c, dict) and str(c.get("written_in") or "").strip() and c.get("originality_check") == "pass"
          and re.match(r"\d{4}-\d{2}-\d{2}", str(c.get("checked_at") or "")))
    if not ok:
        raise ValueError(f"{what}: the provenance certificate needs written_in, originality_check \"pass\" and checked_at (a date): {c}")
    return c


def vendored_twin(f: Path, ST: Path, globs: list[str]) -> Path | None:
    """The vendored showtime file with the same bytes as f (a job carrying showtime's own template or library file)."""
    b = Path(f).read_bytes()
    for g in globs:
        for v in sorted(ST.glob(g)):
            if v.is_file() and v.read_bytes() == b:
                return v
    return None


def receipt(job: Path, allow_unverified: bool = False, lang: str = "en") -> dict:
    """The job's verify result, as showtime wrote it, checked against spec 12.5 (the line the page shows for a
    development page without one in lang; showtime's own line is the job's, as written)."""
    v = job / "xray" / "verify.json"
    if not v.exists():
        if allow_unverified:
            return {"line": t("modules.xray.receipt_unverified", lang), "verified": False}
        raise ValueError(f"{job}: no xray/verify.json: run `showtime xray verify` (a film without a passing receipt does not ship)")
    r = json.loads(v.read_text(encoding="utf-8"))
    lag = r.get("audio_lag_ms")
    ok = (r.get("status") == "PASS" and r.get("marker") and r.get("events") and r.get("on_frame") == r.get("events")
          and lag is not None and abs(float(lag)) <= MAX_LAG_MS)
    if not ok and not allow_unverified:
        raise ValueError(f"{job}: the receipt does not pass (status {r.get('status')}, {r.get('on_frame')} of {r.get('events')} on frame, "
                         f"audio {lag} ms): {r.get('line')}")
    return {"line": r.get("line") or "", "verified": bool(ok), "events": r.get("events"), "on_frame": r.get("on_frame"), "audio_lag_ms": lag}


def _clip(job: Path, cfg: dict) -> Path:
    for c in [job / "media" / "clip.webm", job / "media" / "clip.mp4", *sorted((job / "media").glob("*.webm")), *sorted((job / "media").glob("*.mp4"))]:
        if c.exists():
            return c
    raise FileNotFoundError(f"{job}: no media/clip.webm or .mp4")


def _mechanism(job: Path, showtime: Path, name: str | None) -> Path:
    if (job / "mechanism.js").exists() and not name:
        return job / "mechanism.js"
    p = showtime / "library" / "xray" / str(name or "") / "mechanism.js"
    if not name or not p.exists():
        raise FileNotFoundError(f"no mechanism.js in {job} and no library mechanism {name!r}")
    return p


def _ship(src: Path, ST: Path, d: Path) -> str:
    """Copy one vendored showtime file byte for byte to d/showtime/<its path in the skill dir>; returns that path."""
    rel = Path(src).resolve().relative_to(ST)
    dst = d / "showtime" / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    return f"showtime/{rel.as_posix()}"


def frame(job: Path, out: Path, ident: str, *, era: int | None = 5, night: bool = False, showtime: str | Path | None = None,
          mechanism: str | None = None, poster: Path | None = None, offset_s: float = 0.0, allow_unverified: bool = False,
          lang: str = "en") -> dict:
    """Write out/<ident>/ (frame.html, the clip, the poster, the showtime files byte for byte, the fonts) and return
    the host spec (xray/1) for it; the words the studio adds (the page's title, the fallbacks below) in lang."""
    job, ST = Path(job), find_showtime(showtime)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", ident):
        raise ValueError("id: lower-case letters, digits and hyphens")
    xr = json.loads((job / "xray.json").read_text(encoding="utf-8"))
    show = json.loads((job / "showtime.json").read_text(encoding="utf-8"))
    cfg = dict(show.get("xray") or {})
    rec = receipt(job, allow_unverified, lang)
    clip = _clip(job, cfg)
    if clip.stat().st_size > MAX_CLIP_BYTES:
        raise ValueError(f"{clip.name}: {clip.stat().st_size} bytes, over the {MAX_CLIP_BYTES} byte budget (trim and re-encode)")
    mech = _mechanism(job, ST, mechanism or ((cfg.get("made") or {}).get("mechanism")))
    xjs = ST / "templates" / "xray" / "xray.js"
    for base, P in SHOWTIME_PALETTE.items():  # the colour map is written against these: a newer showtime must be re-checked
        if f"l: [{', '.join(map(str, P['l']))}]" not in xjs.read_text(encoding="utf-8"):
            raise ValueError(f"xray.js: the {base} palette moved (re-check the vendored version)")
    d = out / ident
    if d.exists():
        shutil.rmtree(d / "showtime", ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(clip, d / ("clip" + clip.suffix))
    post = None
    if poster:
        if Path(poster).stat().st_size > MAX_POSTER_BYTES:
            raise ValueError(f"{poster}: over the {MAX_POSTER_BYTES} byte poster budget")
        shutil.copy2(poster, d / ("poster" + Path(poster).suffix))
        post = "poster" + Path(poster).suffix
    for f in ("ibm-plex-mono-latin-400-normal.woff2", "OFL-ibm-plex-mono.txt"):
        shutil.copy2(WEB / "fonts" / "atlas" / f, d / f)
    shutil.copyfile(ST.parents[1] / "LICENSE", d / "LICENSE-showtime.txt")  # MIT: the notice travels with the code
    shipped = [_ship(xjs, ST, d)]
    # a mechanism that is showtime's own (a library one, or the template's) ships byte for byte as that file; one the
    # hero lane wrote is job content: checked for private names and shipped only with its provenance certificate
    twin = vendored_twin(mech, ST, ["library/xray/*/mechanism.js", "templates/xray/mechanism.js"])
    if twin is not None:
        shipped.append(_ship(twin, ST, d)); mech_src = shipped[-1]
    else:
        mtxt = mech.read_text(encoding="utf-8")
        if private_names(mtxt):
            raise ValueError(f"{mech}: private names in the mechanism: {private_names(mtxt)}")
        certificate(job / "mechanism-provenance.json", f"{job}: the mechanism")
        (d / "job").mkdir(exist_ok=True)
        (d / "job" / "mechanism.js").write_text(mtxt, encoding="utf-8"); mech_src = "job/mechanism.js"
    # what the page needs of the job, without the prompt, commands or local paths
    cfg.pop("made", None)
    name, base, cmap = theme(era, night)
    cfg["theme"] = base
    show_pub = {k: v for k, v in show.items() if k in ("title", "width", "height", "fps", "duration", "poster")}
    show_pub["xray"] = cfg
    src = dict(xr.get("source") or {})
    src["file"] = "clip" + clip.suffix
    src.pop("sha256", None)
    xr_pub = {**xr, "source": src}
    notes = json.loads((job / "notes.json").read_text(encoding="utf-8")) if (job / "notes.json").exists() else None
    W, H, fps = int(show.get("width") or 1920), int(show.get("height") or 1080), float(show.get("fps") or 30)
    dur = float(show.get("duration") or (xr.get("source") or {}).get("duration") or 0)
    boot = {"W": W, "H": H, "fps": fps, "duration": dur, "off": float(offset_s), "cmap": cmap,
            "json": {"xray.json": xr_pub, "showtime.json": show_pub, "notes.json": notes}}
    bad = private_names(json.dumps(boot, ensure_ascii=False))
    if bad:
        raise ValueError(f"{job}: private names in the job's data: {bad}")
    esc = lambda s: re.sub(r"</(script)", r"<\\/\1", s, flags=re.I)  # noqa: E731  (only a closing script tag ends an inline script)
    html = f"""<!doctype html>
<html lang="{i18n.html_lang(lang)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'unsafe-inline'; font-src 'self'; media-src 'self'; img-src 'self' data:">
<title>{esc(t('modules.xray.page_title', lang, title=str(show.get('title') or t('modules.xray.title_default', lang))))}</title>
<!-- showtime's X-ray drawing ({shipped[0]} and the mechanism), MIT: see LICENSE-showtime.txt; byte-identical to the
     open-source showtime at 2efdb115bec3. Framed by the studio's sm-xray module. -->
<style>
@font-face{{font-family:"IBM Plex Mono";src:url(ibm-plex-mono-latin-400-normal.woff2) format("woff2");font-weight:400 600;font-display:block}}
html,body{{margin:0;background:transparent;overflow:hidden}}
.stage{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:hidden;transform-origin:0 0;font-family:"IBM Plex Mono",monospace}}
video{{position:absolute;left:0;top:0;object-fit:fill}}
.scan,.xbody{{position:absolute;inset:0}}
#cv{{position:absolute;left:0;top:0;width:100%;height:100%}}
/* the film's own titles, counters, end card and sync marker are the host's to show (in HTML, at the site's sizes) */
.brand,.tag,.hud,.end,#xmark{{display:none!important}}
</style></head><body>
<div class="stage" id="stage">
  <video id="clip" src="clip{clip.suffix}" playsinline preload="auto"></video>
  <div class="scan" id="scan"><div class="xbody" id="xbody"><video id="clipx" class="xv" src="clip{clip.suffix}" muted playsinline preload="auto"></video></div></div>
  <canvas id="cv"></canvas>
  <div class="brand" id="brand"></div><div class="tag" id="brand-tag"></div>
  <div class="hud" id="hud"><div class="card"><b id="nk">0</b><span id="noun"></span></div><div class="card paper" id="textcard"><b id="pp"></b><span id="textlabel"></span></div></div>
  <div class="end" id="end"><h2 id="end-h"></h2><p id="end-measured"></p><div class="receipt" id="receipt"></div><p id="end-drawn"></p></div>
  <div id="xmark"></div>
</div>
<script>window.__XRAY_FRAME = {esc(json.dumps(boot, ensure_ascii=False))};</script>
<script>{esc(i18n.js_prelude(lang, ('sound',)) + (WEB / 'sound.js').read_text(encoding='utf-8'))}</script>
<script>{esc((WEB / 'modules' / 'xray-frame.js').read_text(encoding='utf-8'))}</script>
<script src="{shipped[0]}"></script>
<script src="{mech_src}"></script>
<script>window.__xrayStart();</script>
</body></html>
"""
    (d / "frame.html").write_text(html, encoding="utf-8")
    (d / "showtime-files.json").write_text(json.dumps({"vendored": f"third_party/{SHOWTIME_DIR}/skills/showtime", "files": shipped,
                                                       "license": "LICENSE-showtime.txt"}, indent=1), encoding="utf-8")
    # each event's film time, as xray.js works it out: the clip's frame when the film runs at the clip's rate (else
    # floor(t * fps)) plus "xray".offset_frames; its kind (showtime.json "xray".kinds, skips left out) and band
    sfps, off = float((xr.get("source") or {}).get("fps") or fps), int(round(float(cfg.get("offset_frames") or 0)))
    kinds = {int(k): v for k, v in (cfg.get("kinds") or {}).items()}
    skip = {int(i) for i in cfg.get("skip") or []}
    events = []
    for i, e in enumerate(xr.get("events") or []):
        if i in skip:
            continue
        fr = (math.floor(float(e.get("t", 0)) * fps + 1e-9) if abs(sfps - fps) > 0.01 else int(e.get("frame", 0))) + off
        events.append([int(round(fr / fps * 1000)), str(kinds.get(i, "event")), str(e.get("band") or "")])
    spec = {"schema": "xray/1", "id": ident, "title": show.get("title") or t("modules.xray.title_default", lang), "frame": f"{ident}/frame.html",
            "width": W, "height": H, "duration_ms": int(round(dur * 1000)), "events": events,
            "receipt": rec["line"], "verified": rec["verified"], "credit_html": _esc(cfg.get("credit") or ""),
            "drawn": cfg.get("drawn") or t("modules.xray.drawn_default", lang),
            "theme": name}
    if post:
        spec["poster"] = {"src": f"{ident}/{post}", "alt": t("modules.xray.poster_alt", lang, title=show["title"]) if show.get("title") else t("modules.xray.poster_alt_untitled", lang)}
    (d / "xray-spec.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
    return spec


def verify_tree(out: Path) -> list[str]:
    """Every showtime file under out (any path with a /showtime/ part under a frame page's dir) byte-matches the
    vendored open-source copy; every frame page and job file (frame.html, *-spec.json, showtime-files.json, job/*)
    carries no private name; each frame dir ships showtime's LICENSE. Used by site.verify()."""
    bad = []
    try:
        ST = _vendored()
    except FileNotFoundError:
        return [f"showtime: the vendored copy third_party/{SHOWTIME_DIR} is not here to check against"]
    lic = (ST.parents[1] / "LICENSE").read_bytes()
    dirs = {f.parent for f in out.rglob("frame.html") if (f.parent / "xray-spec.json").exists() or (f.parent / "livefig-spec.json").exists()}
    for d in sorted(dirs):
        rel = d.relative_to(out)
        if not (d / "LICENSE-showtime.txt").exists() or (d / "LICENSE-showtime.txt").read_bytes() != lic:
            bad.append(f"{rel}: LICENSE-showtime.txt missing or not showtime's")
        for f in sorted((d / "showtime").rglob("*")) if (d / "showtime").is_dir() else []:
            if f.is_dir():
                continue
            v = ST / f.relative_to(d / "showtime")
            if not v.is_file() or v.read_bytes() != f.read_bytes():
                bad.append(f"{f.relative_to(out)}: not byte-identical to the vendored showtime")
        for f in [d / "frame.html", *d.glob("*-spec.json"), d / "showtime-files.json", *sorted((d / "job").rglob("*") if (d / "job").is_dir() else [])]:
            if f.is_file():
                names = private_names(f.read_text(encoding="utf-8", errors="replace"))
                if names:
                    bad.append(f"{f.relative_to(out)}: private names {names}")
    return bad


def _esc(s: str) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

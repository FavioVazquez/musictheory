"""sm-livefig frame pages (design spec 3.5, section 12): a showtime live figure (an isometric process that the reader
steps through, hovers and tunes) made into one offline page, in the house style, that StudioModules.LiveFig frames
as it nears the viewport.

    uv run studio livefig-frame --scene SCENE.js --out OUT_DIR --id NAME [--era N | --night] [--showtime DIR]

The page holds showtime's figure runtime unchanged (runtime/diagram.js, figure-film.js, figure.js and their CSS,
MIT, vendored at third_party/showtime@2efdb115bec3), the scene, the site's faces (IBM Plex Mono for labels,
Newsreader for notes) as data URLs, and a Content-Security-Policy that allows no request. Our mount (spec 12.2):
the idle tour off (it would loop visibly), the board still at rest (only a step the reader runs moves anything), the
era's paper and ink or the night ground and star ink, no shadows, glows or blooms, and showtime's "hot" tone in the
era's accent (vermilion only as the night's "model" tone, for what the model made). The bridge (postMessage, type
"mt-livefig"): host -> frame {cmd: "step", i}; frame -> host {ev: "ready" | "step", step, steps, labels}; the page's
own {type: "showtime-xray:size", height} (its #embed mode) sizes the frame.
"""

from __future__ import annotations

import base64
import json
import re
from pathlib import Path

from . import i18n
from .i18n import t
from .page import WEB
from .xray import ERA_OKLCH, NIGHT, _ship, certificate, find_showtime, oklch_rgb, private_names

AFTER_OKLCH = (56, 0.19, 33)  # tokens.css --color-after: the model's vermilion


def _hex(rgb) -> str:
    return "#" + "".join(f"{max(0, min(255, int(round(v)))):02x}" for v in rgb)


def _mix(a, b, t: float) -> list[float]:  # t of a, 1 - t of b
    return [x * t + y * (1 - t) for x, y in zip(a, b)]


def look(era: int | None = 5, night: bool = False) -> tuple[str, dict]:
    """(showtime base theme, a `look` over it): the era's paper and ink (or the night), faces stepped from the paper,
    no shadow, glow or bloom, the hot tone in the accent, labels in Plex Mono and notes in Newsreader."""
    P = NIGHT if night else ERA_OKLCH[int(era if era is not None else 5)]
    ink, paper, acc = oklch_rgb(*P["ink"]), oklch_rgb(*P["paper"]), oklch_rgb(*P["accent"])
    dark = night
    lift = (lambda t: _mix([255, 255, 255], paper, t)) if not dark else (lambda t: _mix(ink, paper, t))
    sink = (lambda t: _mix(ink, paper, t)) if not dark else (lambda t: _mix([0, 0, 0], paper, t))
    faces = {"top": _hex(lift(.35 if not dark else .10)), "left": _hex(paper), "right": _hex(sink(.08)), "recess": _hex(sink(.05)),
             "deep": _hex(sink(.12)), "blade": _hex(lift(.5 if not dark else .14))}
    flat = lambda t0, t1, t2: {"top": _hex(lift(t0)), "left": _hex(sink(t1)), "right": _hex(sink(t2))}  # noqa: E731
    acc_tone = {"tint": _hex(_mix(acc, paper, .22)), "flow": _hex(acc), "air": _hex(_mix(acc, paper, .7)), "tag": _hex(acc),
                "tagInk": _hex(paper), "face": _hex(_mix(acc, paper, .12))}
    mute = {"tint": _hex(sink(.1)), "flow": _hex(_mix(ink, paper, .55)), "air": _hex(_mix(ink, paper, .45)), "tag": _hex(_mix(ink, paper, .7)),
            "tagInk": _hex(paper), "face": _hex(sink(.06))}
    ink_tone = {**acc_tone, "flow": _hex(ink), "tag": _hex(ink), "air": _hex(_mix(ink, paper, .6)), "tint": _hex(sink(.14))}
    L = {"ground": _hex(paper), "ink": _hex(ink), "detail": _hex(_mix(ink, paper, .5)), "hatch": _hex(_mix(ink, paper, .38)),
         "grid": _hex(_mix(ink, paper, .1)), "floorInk": _hex(ink), "faces": faces,
         "plateFaces": flat(.25, .04, .1), "coolFaces": flat(.2, .06, .12), "padFaces": flat(.1, .06, .12), "wallFaces": flat(.3, .03, .06),
         "floorFaces": flat(.15, .05, .1), "roofFaces": flat(.2, .06, .11), "plank": _hex(sink(.1)), "ghost": _hex(_mix(ink, paper, .45)),
         "shadow": "rgba(0,0,0,0)", "shadowBlur": 0, "glassGlow": False, "bloomOpacity": 0,
         "leader": _hex(ink), "dotFill": _hex(paper), "labelPlate": _hex(paper), "labelPlateOpacity": 0.9,
         "labelInk": _hex(ink), "subInk": _hex(_mix(ink, paper, .78)), "veil": _hex(paper),
         "font": {"label": "IBM Plex Mono", "sub": "Newsreader", "mono": "IBM Plex Mono"},
         "tones": {"hot": acc_tone, "warm": acc_tone, "cold": ink_tone, "ok": ink_tone, "mute": mute}}
    if night:
        aft = oklch_rgb(*AFTER_OKLCH)
        L["tones"]["model"] = {"tint": _hex(_mix(aft, paper, .25)), "flow": _hex(aft), "air": _hex(_mix(aft, paper, .7)), "tag": _hex(aft),
                               "tagInk": _hex(paper), "face": _hex(_mix(aft, paper, .15))}
    return ("dark" if night else "light"), L


def _font(path: Path, family: str, style: str = "normal", weight: str = "400") -> str:
    b = base64.b64encode(path.read_bytes()).decode()
    return f'@font-face{{font-family:"{family}";src:url(data:font/woff2;base64,{b}) format("woff2");font-style:{style};font-weight:{weight};font-display:block}}'


def frame(scene: Path, out: Path, ident: str, *, era: int | None = 5, night: bool = False, showtime: str | Path | None = None,
          lang: str = "en") -> dict:
    """Write out/<ident>/frame.html (and the fonts' licences) and return the host spec (livefig/1); the words the studio
    adds (the page's title, a step's fallback name, "what to try") in lang. The scene's own words are the scene's."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", ident):
        raise ValueError("id: lower-case letters, digits and hyphens")
    ST = find_showtime(showtime)
    R = ST / "runtime"
    src = Path(scene).read_text(encoding="utf-8")
    if "SCENE" not in src:
        raise ValueError(f"{scene}: no SCENE (a showtime diagram scene defines var SCENE = {{...}})")
    if private_names(src):
        raise ValueError(f"{scene}: private names in the scene: {private_names(src)}")
    try:  # a scene from showtime's own examples is showtime's; one the hero lane wrote needs its provenance certificate
        Path(scene).resolve().relative_to(ST)
    except ValueError:
        certificate(Path(scene).parent / "scene-provenance.json", f"{scene}: the scene")
    base, L = look(era, night)
    d = out / ident
    d.mkdir(parents=True, exist_ok=True)
    fonts = WEB / "fonts" / "atlas"
    for f in ("OFL-ibm-plex-mono.txt", "OFL-newsreader.txt"):
        (d / f).write_bytes((fonts / f).read_bytes())
    (d / "LICENSE-showtime.txt").write_bytes((R.parents[2] / "LICENSE").read_bytes())  # MIT: the notice travels with the copied code
    import shutil as _sh  # noqa: PLC0415
    _sh.rmtree(d / "showtime", ignore_errors=True)
    shipped = {n: _ship(R / n, ST, d) for n in ("diagram.css", "figure.css", "diagram.js", "figure-film.js", "figure.js")}  # byte for byte
    (d / "job").mkdir(exist_ok=True)
    (d / "job" / "scene.js").write_text(src, encoding="utf-8")
    css = "\n".join([_font(fonts / "ibm-plex-mono-latin-400-normal.woff2", "IBM Plex Mono", weight="400 600"),
                     _font(fonts / "newsreader-latin-opsz-normal.woff2", "Newsreader", weight="200 800")])
    esc = lambda s: re.sub(r"</(script)", r"<\\/\1", s, flags=re.I)  # noqa: E731  (only a closing script tag ends an inline script)
    # the page's own chrome (figure.css --fg-*: white ground, blue for what is selected, warm for a rise) in the era's
    # paper, ink and accent; no shadow, small corners, the site's faces
    P = NIGHT if night else ERA_OKLCH[int(era if era is not None else 5)]
    inkc, pap, acc = oklch_rgb(*P["ink"]), oklch_rgb(*P["paper"]), oklch_rgb(*P["accent"])
    m = lambda t: _hex(_mix(inkc, pap, t))  # noqa: E731
    paper, ink, accent = _hex(pap), _hex(inkc), _hex(acc)
    house = (f".fg-tour{{display:none!important}} html,body,:root[data-theme] body{{background:{paper};color:{ink}}}"
             f":root[data-theme] .fg.fg{{--fg-bg:{paper};--fg-soft:{m(.06)};--fg-line:{m(.2)};--fg-line2:{m(.32)};--fg-ink:{ink};--fg-ink2:{m(.78)};"
             f"--fg-ink3:{m(.64)};--fg-blue:{accent};--fg-blue-ink:{accent};--fg-blue-soft:{_hex(_mix(acc, pap, .12))};--fg-warm:{accent};--fg-ok:{ink};"
             "font-family:'IBM Plex Mono',monospace}"
             ".fg .fg-fig,.fg .fg-card{border-radius:2px}.fg .fg-card{box-shadow:none}"
             ".fg .fg-card .v,.fg kbd,.fg .fg-ro *{font-family:'IBM Plex Mono',monospace}"
             ".fg .fg-step .t,.fg .fg-rail h1,.fg .fg-sub{font-family:'Newsreader',serif;letter-spacing:0}"
             ".fg-brand{display:none}")
    boot = {"theme": base, "look": L}
    # web/i18n.js and the one text the mount writes (a step with no name of its own), in the page's language
    words = (WEB / "i18n.js").read_text(encoding="utf-8") + "\nMT_I18N.add(" + json.dumps({lang: {"modules.lf.step_n": t("modules.lf.step_n", lang)}}, ensure_ascii=False) + f", {json.dumps(lang)});\n"
    html = f"""<!doctype html>
<html lang="{i18n.html_lang(lang)}" data-theme="{base}" data-st-live>
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; font-src data:; img-src 'self' data:">
<title>{t('modules.lf.page_title', lang)}</title>
<!-- showtime live figure (showtime/runtime/diagram.js, figure-film.js, figure.js and their CSS, MIT: see
     LICENSE-showtime.txt), byte-identical to the open-source showtime at 2efdb115bec3; mounted in the house style by
     the studio's sm-livefig frame (idle tour off, era paper and ink). The scene is job/scene.js. -->
<link rel="stylesheet" href="{shipped['diagram.css']}"><link rel="stylesheet" href="{shipped['figure.css']}">
<style>{esc(css)}
{house}</style>
<script src="{shipped['diagram.js']}"></script>
<script src="{shipped['figure-film.js']}"></script>
<script src="{shipped['figure.js']}"></script>
</head><body>
<div id="figure"></div>
<script src="job/scene.js"></script>
<script>window.__LIVEFIG = {esc(json.dumps(boot, ensure_ascii=False))};</script>
<script>{esc(words + (WEB / 'modules' / 'livefig-frame.js').read_text(encoding='utf-8'))}</script>
</body></html>
"""
    (d / "frame.html").write_text(html, encoding="utf-8")
    (d / "showtime-files.json").write_text(json.dumps({"vendored": "third_party/showtime@2efdb115bec3/skills/showtime", "files": list(shipped.values()),
                                                       "license": "LICENSE-showtime.txt"}, indent=1), encoding="utf-8")
    steps = re.findall(r"\bsteps\s*:", src)
    spec = {"schema": "livefig/1", "id": ident, "frame": f"{ident}/frame.html#embed", "theme": f"night" if night else f"era{era}",
            "try_html": t("modules.lf.try", lang), "has_steps": bool(steps)}
    (d / "livefig-spec.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
    return spec

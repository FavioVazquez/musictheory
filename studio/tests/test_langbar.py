"""The language picker (web/langbar.js; design's picker spec 2026-11-28, director: under 520 px the doors go into a Menu
sheet in both languages, the URL decides the language). At 520 px and up "EN · ES" after the doors, before the sound
control: the page's code aria-current="true" in weight 600, the other a plain <a lang hreflang href> link to the twin
page with the current hash, each code box at least 44 x 44. Under 520: [mark] [Menu] ... [the other code] [sound], every
target 44 px; Menu opens a sheet with the doors (44 px rows, the current one aria-current="page") and the full picker;
Escape closes it and focus returns to Menu; nothing in the bar runs past a 320 px screen in either language.

test_the_bar_on_each_kind_of_bar builds the three kinds of bar (atlas, experiment, the app pages' header) as their pages
do, with each page's own CSS and the catalogue's words. test_the_real_pages splices this tree's scripts and tables into
an English i18n build of the studio pages (MT_I18N_BUILD, default out/.out-i18n-en; skipped when there is none) and
checks the five pages at 1440, 390 and 320 in both languages."""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from studio import i18n

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "src/studio/web"
CHROME = ROOT / ".browsers/chromium_headless_shell-1254/chrome-headless-shell-linux64/chrome-headless-shell"
PLAYWRIGHT = ROOT / "tools/node_modules/playwright-core/index.mjs"
needs = pytest.mark.skipif(not (CHROME.exists() and PLAYWRIGHT.exists() and shutil.which("node")),
                           reason="needs node, playwright-core and the headless shell (studio/tools)")
rd = lambda n: (WEB / n).read_text(encoding="utf-8")  # noqa: E731


def test_the_lang_namespace_says_what_the_spec_says():
    en, es = i18n.js_table("en", ("lang",)), i18n.js_table("es", ("lang",))
    assert set(en) == set(es)
    assert en["lang.nav_aria"] == es["lang.nav_aria"] == "Language · Idioma"
    assert (en["lang.code.en"], en["lang.code.es"]) == (es["lang.code.en"], es["lang.code.es"]) == ("EN", "ES")
    assert en["lang.to_other_aria"] == "Español (Spanish)" and es["lang.to_other_aria"] == "English (inglés)"
    assert en["lang.menu"] == "Menu" and es["lang.menu"] == "Menú"
    used = set(re.findall(r"T\('(lang\.[a-z_.]+)'", rd("langbar.js"))) | {"lang.code.en", "lang.code.es"}
    assert used <= set(en), used - set(en)


def test_the_freeze_prefix_is_the_builds_own():
    """app.js strips the build's "not frozen:" (pools.freeze_status, page.pools.freeze.*) by the page language's key,
    not by English text: the key must be the start of those messages in every language."""
    for lang in i18n.LANGS:
        p = i18n.t("app.pools.freeze_prefix", lang)
        for k in ("no_manifest", "not_committed", "changed"):
            assert i18n.t(f"page.pools.freeze.{k}", lang, file="x.json").startswith(p), (lang, k)


# the checks one page runs (in the browser): the bar at this width, then the Menu and the hash
CHECK = r"""
async function check(p, W) {
  const r = await p.evaluate(() => {
    const vis = e => { if (!e) return false; const s = getComputedStyle(e), b = e.getBoundingClientRect(); return s.display !== 'none' && s.visibility !== 'hidden' && b.width > 0 && b.height > 0; };
    const box = e => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
    const bar = document.querySelector('header.bar, header.top'), W = document.documentElement.clientWidth;
    const pick = [...bar.querySelectorAll('.mt-lang-pick')].find(e => !e.closest('.mt-lang-sheet'));
    const other = bar.querySelector('.mt-lang-other'), menu = bar.querySelector('.mt-lang-menu-btn');
    const past = [...bar.querySelectorAll('*')].filter(e => vis(e) && !e.closest('[hidden],.mt-lang-sheet,.mt-sound-sheet,.mt-sound-note') && e.getBoundingClientRect().right > W + 0.5).map(e => e.tagName + '.' + e.className);
    const targets = [...bar.querySelectorAll('.mt-lang-pick a, .mt-lang-other, .mt-lang-menu-btn, .mt-sound-mute')].filter(e => vis(e) && !e.closest('.mt-lang-sheet')).map(e => [e.className || e.textContent, ...box(e).slice(2)]);
    return { W, past, targets, lang: document.documentElement.lang,
      pick: vis(pick) ? { aria: pick.getAttribute('aria-label'), dot: pick.querySelector('.mt-lang-dot').getAttribute('aria-hidden'),
        codes: [...pick.querySelectorAll('a')].map(a => ({ t: a.textContent, cur: a.getAttribute('aria-current'), lang: a.lang, hl: a.hreflang, href: a.getAttribute('href'), box: box(a), fw: getComputedStyle(a).fontWeight })) } : null,
      other: vis(other) ? { t: other.textContent, aria: other.getAttribute('aria-label'), lang: other.lang, hl: other.hreflang, href: other.getAttribute('href'), box: box(other) } : null,
      menu: vis(menu) ? { t: menu.textContent, box: box(menu), popup: menu.getAttribute('aria-haspopup'), exp: menu.getAttribute('aria-expanded') } : null,
      doorsShown: [...bar.querySelectorAll('.doors-nav a, .nav-links a')].filter(a => vis(a) && !a.closest('.mt-lang-sheet')).length };
  });
  if (r.menu) {
    await p.click('.mt-lang-menu-btn'); await p.waitForTimeout(150);
    r.open = await p.evaluate(() => { const s = document.querySelector('.mt-lang-sheet'), b = s.getBoundingClientRect();
      return { hidden: s.hidden, left: Math.round(b.left), right: Math.round(b.right), inSheet: s.contains(document.activeElement), exp: document.querySelector('.mt-lang-menu-btn').getAttribute('aria-expanded'),
        role: s.getAttribute('role'), rows: [...s.querySelectorAll('.mt-lang-doors a')].map(a => [Math.round(a.getBoundingClientRect().height), a.getAttribute('aria-current')]),
        pick: [...s.querySelectorAll('.mt-lang-pick a')].map(a => [a.textContent, a.getAttribute('aria-current'), Math.round(a.getBoundingClientRect().height)]) }; });
    await p.keyboard.press('Escape'); await p.waitForTimeout(100);
    r.esc = await p.evaluate(() => ({ hidden: document.querySelector('.mt-lang-sheet').hidden, focus: document.activeElement.className, exp: document.querySelector('.mt-lang-menu-btn').getAttribute('aria-expanded') }));
    await p.click('.mt-lang-menu-btn'); await p.waitForTimeout(100);
    await p.mouse.click(5, 790); await p.waitForTimeout(100);  // a tap outside
    r.outside = await p.evaluate(() => document.querySelector('.mt-lang-sheet').hidden);
  }
  await p.evaluate(() => { location.hash = '#at=1750'; }); await p.waitForTimeout(100);
  r.hashHref = await p.evaluate(() => [...document.querySelectorAll('.mt-lang-pick a:not([aria-current]), .mt-lang-other')].map(a => a.getAttribute('href')));
  return r;
}
"""


def _run(tmp_path, jobs: list[tuple[str, str, int]], timeout=300) -> dict:
    """jobs: (name, file, width); returns {name@width: check result} (and the page errors)."""
    (tmp_path / "run.mjs").write_text(f"""
import {{ chromium }} from {json.dumps(str(PLAYWRIGHT))};
{CHECK}
const b = await chromium.launch({{ executablePath: {json.dumps(str(CHROME))} }});
const out = {{}};
for (const [name, file, w] of {json.dumps(jobs)}) {{
  const ctx = await b.newContext({{ viewport: {{ width: w, height: 800 }}, isMobile: w < 520, hasTouch: w < 520 }});
  const p = await ctx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(String(e))); p.on('console', m => {{ if (m.type() === 'error' && /i18n|MTLang|langbar/.test(m.text())) errs.push(m.text()); }});
  await p.goto('file://' + file + '#x=1'); await p.waitForTimeout(name.startsWith('real') ? 1200 : 200);
  const r = await check(p, w); r.errors = errs; out[name + '@' + w] = r; await ctx.close();
}}
console.log(JSON.stringify(out)); await b.close();
""", encoding="utf-8")
    env = dict(os.environ, DBUS_SESSION_BUS_ADDRESS="disabled:", XDG_CACHE_HOME=str(tmp_path / "xdg"))
    r = subprocess.run(["node", str(tmp_path / "run.mjs")], capture_output=True, text=True, timeout=timeout, env=env)
    assert r.returncode == 0, r.stderr[-3000:]
    return json.loads(r.stdout)


def _assert_bar(key: str, g: dict, lang: str, twin: str, doors: int):
    other = "es" if lang == "en" else "en"
    assert not g["errors"], (key, g["errors"])
    assert g["lang"] == lang and not g["past"], (key, g["past"])
    for name, w, h in g["targets"]:  # the sound control is 32 px on a desktop (spec 3.4) and 44 on the phone
        assert (w >= 44 and h >= 44) or (name == "mt-sound-mute" and g["W"] >= 520), (key, name, w, h)
    if g["W"] >= 520:
        pk = g["pick"]
        assert pk and pk["aria"] == "Language · Idioma" and pk["dot"] == "true" and not g["other"] and not g["menu"], (key, g)
        assert g["doorsShown"] == doors, key
        (en, es) = pk["codes"]
        assert (en["t"], en["lang"], en["hl"], es["t"], es["lang"], es["hl"]) == ("EN", "en", "en", "ES", "es", "es"), key
        cur, oth = (en, es) if lang == "en" else (es, en)
        assert cur["cur"] == "true" and oth["cur"] is None and cur["fw"] == "600" and oth["fw"] == "400", key
        assert oth["href"] == twin + "#x=1", (key, oth["href"])
        a, b = en["box"], es["box"]
        assert a[0] + a[2] <= b[0], (key, "the code boxes overlap", a, b)
    else:
        o, m = g["other"], g["menu"]
        assert not g["pick"] and o and m and g["doorsShown"] == 0, (key, g)
        assert o["t"] == other.upper() and o["lang"] == o["hl"] == other and o["href"] == twin + "#x=1", (key, o)
        assert o["aria"] == ("Español (Spanish)" if lang == "en" else "English (inglés)"), key
        assert m["t"] == ("Menu" if lang == "en" else "Menú") and m["popup"] == "dialog" and m["exp"] == "false", (key, m)
        op = g["open"]
        assert not op["hidden"] and op["inSheet"] and op["exp"] == "true" and op["role"] == "dialog", (key, op)
        assert op["left"] >= 0 and op["right"] <= g["W"], (key, "the sheet runs off the screen", op)
        assert len(op["rows"]) == doors and all(hh >= 44 for hh, _ in op["rows"]) and [c for _, c in op["rows"]].count("page") == 1, (key, op["rows"])
        assert [(t, c) for t, c, _ in op["pick"]] == [("EN", "true" if lang == "en" else None), ("ES", "true" if lang == "es" else None)], (key, op["pick"])
        assert g["esc"] == {"hidden": True, "focus": "mt-lang-menu-btn", "exp": "false"}, (key, g["esc"])
        assert g["outside"] is True, key
    assert g["hashHref"] and all(h == twin + "#at=1750" for h in g["hashHref"]), (key, g["hashHref"])


def _synthetic(tmp_path, kind: str, lang: str) -> tuple[Path, str]:
    """A page with the bar the host builds (atlas.js, experiment.js, app.js header()), its CSS and words."""
    t = lambda k, **kw: i18n.t(k, lang, **kw)  # noqa: E731
    twin = "../es/page.html" if lang == "en" else "../page.html"
    d = tmp_path / ("es" if lang == "es" else "en") / kind
    d.mkdir(parents=True)
    head = (f'<link rel="alternate" hreflang="en" href="{"page.html" if lang == "en" else twin}">'
            f'<link rel="alternate" hreflang="es" href="{twin if lang == "en" else "page.html"}">')
    if kind in ("atlas", "experiment"):
        ns, css = kind, rd(f"{kind}.css")
        door = {"atlas": ("atlas.bar.listen", "atlas.bar.explore", "atlas.bar.experiment"),
                "experiment": ("experiment.nav.listen", "experiment.nav.explore", "experiment.nav.experiment")}[kind]
        cur = 1 if kind == "atlas" else 2
        body = ("<header class=bar><a class=brand href='../index.html'><svg class=mark viewBox='0 0 28 20' aria-hidden=true><path d='M0 4h28M0 8h28M0 12h28M0 16h28'/></svg><span>musictheory</span></a>"
                "<div class=bar-r><nav class=doors-nav>" + "".join(f"<a href='#d{i}'{' aria-current=page' if i == cur else ''}>{t(k)}</a>" for i, k in enumerate(door))
                + "</nav></div></header>")
        mount = ("const bar = document.querySelector('.bar'), snd = MTSound.control({narrow: '(max-width:519px)'}); bar.querySelector('.bar-r').append(snd);"
                 "MTLang.bar({brand: bar.querySelector('.brand'), doors: bar.querySelector('.doors-nav'), sound: snd, narrow: '(max-width:519px)'});")
        ndoors, pre = 3, i18n.js_prelude(lang, (ns, "sound", "lang"))
    else:
        css = rd("app.css")
        body = ("<header class=top><div class=wrap><a class=brand href='#/'><svg viewBox='0 0 24 24'></svg><b>musictheory</b><span>studio</span></a>"
                f"<nav class=nav><span class=nav-links><a href='#/' aria-current=page>{i18n.t('c_showcase.nav_home', lang)}</a><a href='#/collection'>{t('app.nav.collection')}</a>"
                f"<a href='#/compare/a/b'>{t('app.nav.compare')}</a></span></nav></div></header>")
        mount = ("const nav = document.querySelector('.nav'), snd = MTSound.control({narrow: '(max-width:519px)'}); nav.append(snd);"
                 "const th = document.createElement('button'); th.className = 'icon-btn theme-btn'; th.setAttribute('aria-label', 'theme'); nav.append(th);"
                 "MTLang.bar({brand: document.querySelector('.top .brand'), doors: document.querySelector('.nav-links'), sound: snd, narrow: '(max-width:519px)'});")
        ndoors, pre = 3, i18n.js_prelude(lang, ("app", "sound", "lang"))
    f = d / "page.html"
    f.write_text(f"<!doctype html><html lang={lang}><head><meta charset=utf-8><meta name=viewport content='width=device-width'>{head}<style>{css}</style></head>"
                 f"<body>{body}<main style='height:2000px'></main><script>{pre}\n{rd('sound.js')}\n{rd('langbar.js')}</script><script>{mount}</script></body></html>", encoding="utf-8")
    return f, twin


@needs
def test_the_bar_on_each_kind_of_bar(tmp_path):
    jobs, want = [], {}
    for kind in ("atlas", "experiment", "app"):
        for lang in ("en", "es"):
            f, twin = _synthetic(tmp_path, kind, lang)
            for w in (1440, 390, 320):
                jobs.append((f"{kind}-{lang}", str(f), w))
                want[f"{kind}-{lang}@{w}"] = (lang, twin)
    got = _run(tmp_path, jobs)
    for key, (lang, twin) in want.items():
        _assert_bar(key, got[key], lang, twin, 3)


# ---- the real pages: this tree's scripts and tables spliced into an English i18n build (the build writes the /es/
# tree and the head's alternate links; here the splice stands in for it)
BUILD = Path(os.environ.get("MT_I18N_BUILD", ROOT / "out/.out-i18n-en"))
PAGES = {"atlas": "atlas", "experiment": "experiment", "story": "app", "showcase": "app", "model-samples/phase-one": "app"}


def _splice(out: Path):
    for page, kind in PAGES.items():
        src = BUILD / page / "index.html"
        s0 = src.read_text(encoding="utf-8")
        depth = page.count("/") + 1
        for lang in ("en", "es"):
            d = out / page if lang == "en" else out / "es" / page
            d.mkdir(parents=True, exist_ok=True)
            for f in src.parent.iterdir():
                if f.name != "index.html":
                    (d / f.name).symlink_to(f.resolve())
            to_en = "index.html" if lang == "en" else "../" * (depth + 1) + page + "/index.html"
            to_es = "index.html" if lang == "es" else "../" * depth + "es/" + page + "/index.html"
            links = f'<link rel="alternate" hreflang="en" href="{to_en}">\n<link rel="alternate" hreflang="es" href="{to_es}">\n'
            s = s0.replace('<html lang="en">', f'<html lang="{lang}">', 1).replace("</head>", links + "</head>", 1)

            def sub(s, start, new):
                m = next(m for m in re.finditer(r"<script>(.*?)</script>", s, re.S) if m.group(1).startswith(start))
                return s[:m.start()] + "<script>" + new + "</script>" + s[m.end():]
            if kind == "app":
                s = sub(s, "/* MT_I18N", i18n.js_prelude(lang, ("app", "sound", "lang")))
                s = sub(s, "/* MTSound", rd("sound.js") + "\n" + rd("langbar.js"))
                s = sub(s, "/* musictheory studio", rd("app.js"))
                css = rd("app.css")
            else:
                s = sub(s, "/* MT_I18N", i18n.js_prelude(lang, (kind, "sound", "lang")) + "\n" + rd("sound.js") + "\n" + rd("langbar.js") + "\n" + rd(f"{kind}.js"))
                css = rd(f"{kind}.css")
            k = s.find(css.split("\n", 1)[0])
            assert k >= 0, page
            s = s[:k] + css + s[s.find("</style>", k):]
            (d / "index.html").write_text(s, encoding="utf-8")
            yield f"real-{page}-{lang}", d / "index.html", (to_es if lang == "en" else to_en), (3 if kind != "app" else None)


@needs
@pytest.mark.skipif(not (BUILD / "story/index.html").exists(), reason="no English i18n build of the studio pages (MT_I18N_BUILD)")
def test_the_real_pages(tmp_path):
    jobs, want = [], {}
    for name, f, twin, doors in _splice(tmp_path / "site"):
        for w in (1440, 390, 320):
            jobs.append((name, str(f), w))
            want[f"{name}@{w}"] = (name.rsplit("-", 1)[1], twin, doors)
    got = _run(tmp_path, jobs, timeout=600)
    for key, (lang, twin, doors) in want.items():
        g = got[key]
        n = doors if doors is not None else (g["doorsShown"] if g["W"] >= 520 else len(g.get("open", {}).get("rows", [])))
        _assert_bar(key, g, lang, twin, n)

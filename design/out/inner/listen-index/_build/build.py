# Builds the two Listen stills (index and chapter 11) as static HTML.
# Run: python3 -I build.py   (writes into design/out/inner/listen-index and listen-chapter)
import json, os, random

D = '<repo>/design'
OUT_I = D + '/out/inner/listen-index/index.html'
OUT_C = D + '/out/inner/listen-chapter/index.html'
MLR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mlr.json')))
NOTES = MLR['notes']  # [id, t0, t1, midi, staff]

def f(x):
    return ('%.2f' % x).rstrip('0').rstrip('.')

# ---------------------------------------------------------------- shared chrome
def head(title, centre_line, extra_css, on_green=False):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="../../../tokens.css">
<style>
@font-face {{ font-family: "Newsreader"; font-style: italic; src: url("fonts/newsreader-latin-opsz-italic.woff2") format("woff2"); font-weight: 200 800; font-display: swap; }}
{BASE_CSS}
{extra_css}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<header class="bar{' on-green' if on_green else ''}">
  <a class="brand" href="../../../" aria-label="musictheory, the home page">
    <svg class="mark" viewBox="0 0 28 20" aria-hidden="true"><path d="M1 4H27M1 8H27M1 12H27M1 16H27" class="mark-staff"/><path d="M19 1V19M21.5 1V19" class="mark-bar"/></svg>
    <span>musictheory</span>
  </a>
  <p class="question">{centre_line}</p>
  <nav class="doors-nav" aria-label="The three parts of the site">
    <a href="../listen-index/" aria-current="page">Listen</a>
    <a href="../explore/">Explore</a>
    <a href="../experiment/">Experiment</a>
  </nav>
</header>
'''

FOOT = '''<footer class="foot">
  <div class="foot-rule" aria-hidden="true"><span class="foot-staff"></span><span class="foot-bar"></span></div>
  <div class="foot-cols">
    <div>
      <h2 class="foot-k">Sources and licences</h2>
      <p>{src}</p>
    </div>
    <div>
      <h2 class="foot-k">How it was made</h2>
      <p>Type: Newsreader, IBM Plex Mono, EB Garamond, IM Fell English, Bodoni Moda, Abril Fatface, Federant and Bigelow Rules (SIL OFL). Papers cut from open-access scans of period objects.</p>
    </div>
    <div>
      <h2 class="foot-k">The cutoff</h2>
      <p>Nothing after 31 December 1909.</p>
      <button class="mode" type="button">Light / Dark</button>
    </div>
  </div>
</footer>
'''

BASE_CSS = r'''
*, *::before, *::after { box-sizing: border-box; }
:root { --col: calc((min(100vw, var(--container)) - 2 * var(--gutter) - 11 * var(--gap-columns)) / 12); --g: oklch(36% 0.085 157); --g2: oklch(30% 0.07 158); --knock: oklch(91% 0.015 72); }
html { background: var(--color-paper); }
body { margin: 0; color: var(--color-ink); font-family: var(--font-body); font-size: var(--text-md); line-height: 1.55; font-optical-sizing: auto; -webkit-font-smoothing: antialiased; overflow-x: clip;
  background: linear-gradient(oklch(97% 0.005 250 / 0.9), oklch(97% 0.005 250 / 0.9)), url("../../materials/3/wove-paper/albedo.jpg") 0 0 / 720px, var(--color-paper); }
a { color: inherit; text-decoration-thickness: 1px; text-underline-offset: 0.2em; }
p a, .sn a, .cred a { text-decoration-color: color-mix(in oklab, var(--color-accent) 70%, transparent); }
p a:hover { color: var(--color-accent); }
:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 3px; border-radius: 2px; }
h1, h2, h3, p { margin: 0; text-wrap: pretty; }
h1, h2, h3 { font-weight: 380; font-variation-settings: "opsz" 72; text-wrap: balance; }
.skip { position: absolute; left: var(--gutter); top: -60px; z-index: 50; background: var(--color-ink); color: var(--color-paper); padding: 8px 14px; }
.skip:focus { top: 12px; }
.mono { font-family: var(--font-figure); font-size: var(--text-xs); letter-spacing: 0.04em; }
.grid { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: var(--gap-columns); max-width: var(--container); margin: 0 auto; padding: 0 var(--gutter); }

/* the bar: the hero's, unchanged in structure (mark, brand, centre line, doors) */
.bar { position: absolute; inset: 0 0 auto 0; z-index: 30; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; padding: 24px var(--gutter); color: var(--color-ink); }
.brand { justify-self: start; display: inline-flex; gap: 10px; align-items: center; text-decoration: none; font-size: 1.15rem; font-weight: 560; letter-spacing: -0.01em; }
.mark { width: 28px; height: 20px; }
.mark-staff { stroke: currentColor; stroke-width: 1; fill: none; opacity: 0.55; }
.mark-bar { stroke: var(--color-after); stroke-width: 1.6; }
.question { font-style: italic; font-size: 1.02rem; color: var(--color-ink-2); white-space: nowrap; }
.doors-nav { justify-self: end; display: flex; gap: clamp(14px, 2.4vw, 34px); font-size: 1.05rem; }
.doors-nav a { text-decoration: none; position: relative; padding: 6px 0; }
.doors-nav a::after { content: ""; position: absolute; left: 0; right: 0; bottom: 2px; height: 1px; background: currentColor; transform: scaleX(0); transform-origin: left; transition: transform 380ms var(--ease-out); }
.doors-nav a:hover::after, .doors-nav a:focus-visible::after, .doors-nav a[aria-current="page"]::after { transform: scaleX(1); }
.bar.on-green { color: var(--knock); }
.bar.on-green .question { color: color-mix(in oklab, var(--knock) 88%, transparent); }
.bar.on-green .mark-staff { opacity: 0.7; }

/* footer: one staff rule closed by the double bar, three columns of Plex Mono */
.foot { max-width: var(--container); margin: 0 auto; padding: 0 var(--gutter) 56px; }
.foot-rule { display: flex; align-items: stretch; height: 21px; }
.foot-staff { flex: 1; background: repeating-linear-gradient(to bottom, var(--color-staff) 0 1px, transparent 1px var(--staff-gap)); height: 21px; }
.foot-bar { width: 10px; margin-left: 0; border-left: 1.5px solid var(--color-after); box-shadow: inset -5px 0 0 var(--color-after); position: relative; }
.foot-bar::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: transparent; }
.foot-cols { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--gap-columns); padding-top: 28px; font-family: var(--font-figure); font-size: var(--text-xs); letter-spacing: 0.04em; line-height: 1.6; color: var(--color-muted); }
.foot-k { font-family: var(--font-figure); font-size: var(--text-xs); font-weight: 400; font-variation-settings: normal; letter-spacing: 0.08em; text-transform: uppercase; color: var(--color-ink); margin-bottom: 8px; }
.mode { margin-top: 14px; font: inherit; color: var(--color-ink); background: none; border: 0; padding: 4px 0; border-bottom: 1px solid var(--color-staff); cursor: pointer; }
@media (max-width: 1100px) { .question { display: none; } .bar { grid-template-columns: 1fr auto; } }
@media (max-width: 760px) {
  :root { --gutter: 20px; --gap-columns: 16px; }
  .bar { padding: 16px var(--gutter); }
  .brand span { display: none; }
  .doors-nav { gap: 16px; font-size: 0.98rem; }
  .foot-cols { grid-template-columns: 1fr; gap: 20px; }
}
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }
'''

# ---------------------------------------------------------------- music helpers
LETTER = {0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 4, 7: 4, 8: 5, 9: 5, 10: 6, 11: 6}  # flat spelling (A-flat major)
def diat(m):
    return (m // 12 - 1) * 7 + LETTER[m % 12]

BARS = [1.138, 2.171, 3.193, 4.296, 5.364, 6.42, 7.407, 8.371, 9.36, 10.36, 11.35]

def roll_holes(notes, x_of, y_of, now_x, r=1.5, step=3.6, printed_h=2.6, ink='var(--era-ink)', slot='var(--era-slot)', rim='oklch(78% 0.045 80)', axis='x'):
    """Perforation chains behind the light, printed marks ahead of it."""
    out = []
    for _, t0, t1, m, st in notes:
        a, b = x_of(t0), x_of(t1)
        c = y_of(m)
        if b - a < step:
            b = a + step
        # split at the light: punched before it, printed after it
        if a < now_x:
            end = min(b - 1.2, now_x)
            n = max(1, int((end - a) / step) + 1)
            for k in range(n):
                p = a + r + k * step
                if p > end + r:
                    break
                cx, cy = (p, c) if axis == 'x' else (c, p)
                out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r + 0.7)}" fill="{rim}"/><circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{slot}"/>')
        if b > now_x:
            s = max(a, now_x + 1.5)
            w = b - 1.2 - s
            if w > 0.8:
                if axis == 'x':
                    out.append(f'<rect x="{f(s)}" y="{f(c - printed_h / 2)}" width="{f(w)}" height="{f(printed_h)}" fill="{ink}" opacity="0.78"/>')
                else:
                    out.append(f'<rect x="{f(c - printed_h / 2)}" y="{f(s)}" width="{f(printed_h)}" height="{f(w)}" fill="{ink}" opacity="0.78"/>')
    return ''.join(out)

def torn_edge(width, y, amp, seed, step=6):
    rnd = random.Random(seed)
    pts = []
    x = 0
    while x <= width:
        pts.append((x, y + (rnd.random() - 0.5) * amp + (rnd.random() - 0.5) * amp * 0.5))
        x += step * (0.6 + rnd.random() * 0.8)
    pts.append((width, y))
    return pts

# ---------------------------------------------------------------- index page
# The line: the hero's strip in miniature. Each world has one length of line; the world under the light opens.
WORLDS = [  # (n, name, years, start, end)
    (1, 'Part-books', 1590, 1650),
    (2, 'The copper plate', 1650, 1750),
    (3, 'The neoclassical plate', 1750, 1820),
    (4, 'The lithographed cover', 1820, 1880),
    (5, 'The ragtime cover and the roll', 1880, 1909),
    (6, 'After 1909', 1909, 1926),
]
# desktop: fractions of the strip (strip = column 3 to the right edge of the page)
_v = 400 / 29.0
DK = [(1590, 0), (1650, 128), (1750, 256), (1820, 384), (1880, 512), (1909, 912), (1926.4, 912 + 17.4 * _v)]
DW = 1152.0
# phone: the line runs down the page; the chapter's own span opens most
MK = [(1590, 0), (1650, 60), (1750, 120), (1820, 180), (1880, 240), (1895, 316), (1909, 516), (1917, 630), (1926, 700)]
MH = 700.0
DESK = {1: (0, 128), 2: (128, 256), 3: (256, 384), 4: (384, 512), 5: (512, 912), 6: (912, 1152)}
MOB = {1: (0, 60), 2: (60, 120), 3: (120, 180), 4: (180, 240), 5: (240, 516), 6: (516, 700)}

def pos(year, table, total):
    knots = DK if table is DESK else MK
    for (y0, p0), (y1, p1) in zip(knots, knots[1:]):
        if y0 <= year <= y1:
            return p0 + (year - y0) / (y1 - y0) * (p1 - p0)
    return knots[-1][1]

def pc(year, table, total):
    return f(pos(year, table, total) / total * 100) + '%'

def index_staff_svg(vertical=False):
    """Maple Leaf Rag's opening on chapter 11's stretch of the line: holes behind the light, print ahead."""
    table, total = (MOB, MH) if vertical else (DESK, DW)
    a = pos(1895, table, total)
    bar = pos(1909, table, total)
    L = bar - a  # length along the line
    x0 = pos(1899, table, total) - a
    now = pos(1902, table, total) - a
    t_end = 5.1
    pxs = (L - 6 - x0) / (t_end - 0.888)
    notes = [n for n in NOTES if n[1] < t_end]
    if not vertical:
        H = 50
        def y_of(m):
            return 42 - (min(max(m, 36), 80) - 36) / 44 * 36
        body = mini_roll(notes, lambda t: x0 + (t - 0.888) * pxs, y_of, now)
        return f'<svg class="st-notes st-d" viewBox="0 0 {f(L)} {H}" style="left:{pc(1895, table, total)};width:{f(L / total * 100)}%" aria-hidden="true">{body}</svg>'
    else:
        Wd = 41
        def y_of(m):  # across the staff: low on the left
            return 4 + (min(max(m, 36), 80) - 36) / 44 * 33
        body = mini_roll(notes, lambda t: x0 + (t - 0.888) * pxs, y_of, now, axis='y')
        return f'<svg class="st-notes st-m" viewBox="0 0 {Wd} {f(L)}" style="top:{pc(1895, table, total)};height:{f(L / total * 100)}%" aria-hidden="true">{body}</svg>'

def mini_roll(notes, x_of, y_of, now, axis='x'):
    out = []
    for _, t0, t1, m, st in notes:
        if st == 2 and m > 50:  # keep the bass line and the melody; the chords would fill the staff
            continue
        a = x_of(t0); w = max(2.2, (x_of(t1) - a) - 0.9); c = y_of(m)
        if a + w <= now:
            r = (a, c - 1.1, w, 2.2, 'oklch(26% 0.02 70)', '1')
        elif a >= now:
            r = (a, c - 1.1, w, 2.2, 'oklch(20% 0.02 260)', '0.55')
        else:
            continue
        x, y, ww, hh, col, op = r
        if axis == 'y':
            x, y, ww, hh = c - 1.1, a, 2.2, w
        out.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(ww)}" height="{f(hh)}" rx="0.6" fill="{col}" opacity="{op}"/>')
    return ''.join(out)

def span_style(y0, y1):
    return (f'--a:{pc(y0, DESK, DW)};--b:{pc(y1, DESK, DW)};'
            f'--ma:{pc(y0, MOB, MH)};--mb:{pc(y1, MOB, MH)}')

def world_style(n):
    a, b = DESK[n]
    ma, mb = MOB[n]
    return f'--a:{f(a / DW * 100)}%;--b:{f(b / DW * 100)}%;--ma:{f(ma / MH * 100)}%;--mb:{f(mb / MH * 100)}%'

INDEX_CSS = r'''
main { position: relative; }
.door { padding-top: 132px; }
.intro { align-items: end; }
.door-k { grid-column: 3 / 7; font-size: clamp(3.4rem, 1.4rem + 3.4vw, 5.2rem); line-height: 0.9; letter-spacing: -0.03em; }
.door-d { grid-column: 8 / 12; font-size: var(--text-lg); line-height: 1.45; color: var(--color-ink-2); max-width: 26rem; padding-bottom: 6px; }

.index { margin-top: 88px; align-items: start; }
.rail { grid-column: 1 / 3; position: sticky; top: 96px; padding-top: 20px; }
.rail-k { color: var(--color-muted); text-transform: uppercase; letter-spacing: 0.08em; }
.rail ol { list-style: none; margin: 14px 0 0; padding: 0; }
.rail-n { display: inline-block; font-size: 4rem; line-height: 0.95; font-weight: 380; font-variation-settings: "opsz" 72; letter-spacing: -0.03em; text-decoration: none; padding-bottom: 6px; border-bottom: 1px solid currentColor; }
.rail-t { display: block; margin-top: 12px; font-size: var(--text-sm); line-height: 1.35; }
.rail-s { display: block; margin-top: 4px; color: var(--color-muted); }
.rail-more { margin-top: 26px; padding-top: 12px; border-top: 1px solid var(--color-rule); color: var(--color-muted); max-width: 11rem; }

/* the line */
.line { grid-column: 3 / -1; margin-right: calc(-1 * var(--gutter) - max(0px, (100vw - var(--container)) / 2)); position: relative; height: 560px; }
.tick { position: absolute; top: 0; left: var(--a); padding-left: 7px; color: var(--color-muted); line-height: 1; white-space: nowrap; }
.tick::before { content: ""; position: absolute; left: 0; top: 0; height: 30px; width: 1px; background: color-mix(in oklab, var(--color-ink) 35%, transparent); }
.tick.ch { color: var(--color-ink); }
.staff { position: absolute; left: 0; width: var(--bar); top: 36px; height: 33px; background: repeating-linear-gradient(to bottom, color-mix(in oklab, var(--color-ink) 52%, transparent) 0 1px, transparent 1px 8px); }
.staff::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 1px; background: color-mix(in oklab, var(--color-ink) 70%, transparent); }
.st-notes { position: absolute; top: 28px; height: 50px; overflow: visible; }
.st-m { display: none; }

.world { position: absolute; top: 84px; height: 190px; left: var(--a); width: calc(var(--b) - var(--a)); }
.band { position: absolute; inset: 0; overflow: hidden; box-shadow: var(--shadow-sheet); }
.band + .band { display: none; }
.wname { position: absolute; left: 14px; top: 16px; right: 12px; line-height: 1.12; }
.cap { position: absolute; left: 0; right: 14px; top: calc(100% + 26px); }
.cap-n { font-size: var(--text-sm); line-height: 1.3; display: block; }
.cap .mono { display: block; margin-top: 6px; color: var(--color-ink-2); }
.cap .prep { margin-top: 2px; color: var(--color-muted); }

/* I. laid paper, black type set in letterspaced capitals */
.w1 .band { background: url("../../materials/1/laid-paper/albedo.jpg") 0 0 / 520px, var(--era-paper); }
.w1 .wname { font-family: "EB Garamond", serif; font-size: 13px; letter-spacing: 0.16em; color: var(--era-ink); }
.w1 .wname i { display: block; margin-top: 8px; font-size: 14px; letter-spacing: 0.01em; line-height: 1.35; color: color-mix(in oklab, var(--era-ink) 80%, transparent); }
/* II. plate paper with the plate mark pressed in */
.w2 .band { background: url("../../materials/2/plate-paper/albedo.jpg") 0 0 / 560px, var(--era-paper); }
.w2 .band::before { content: ""; position: absolute; inset: 10px 10px 12px 10px; background: oklch(20% 0.02 60 / 0.05); box-shadow: inset 1px 1px 0 oklch(20% 0.02 60 / 0.18), inset -1px -1px 0 oklch(99% 0.01 90 / 0.7), 1px 1px 0 oklch(99% 0.01 90 / 0.65), -1px -1px 0 oklch(20% 0.02 60 / 0.08); }
.w2 .wname { left: 22px; top: 24px; font-family: "IM Fell English", serif; font-size: 19px; line-height: 1.05; color: var(--era-ink); }
/* III. wove paper, cold black, a thin rule and symmetry */
.w3 .band { background: linear-gradient(oklch(96% 0.008 90 / 0.72), oklch(96% 0.008 90 / 0.72)), url("../../materials/3/wove-paper/albedo.jpg") 0 0 / 600px, var(--era-paper); }
.w3 .band::before { content: ""; position: absolute; inset: 9px; border: 0.5px solid color-mix(in oklab, var(--era-ink) 70%, transparent); }
.w3 .wname { left: 12px; right: 12px; top: 28px; text-align: center; font-family: "Bodoni Moda", serif; font-variation-settings: "opsz" 96; font-size: 16px; line-height: 1.15; color: var(--era-ink); }
.w3 .wname::after { content: "\2766"; display: block; margin-top: 10px; font-size: 13px; }
/* IV. buff tint stone, Prussian stone out of register under the key black */
.w4 .band { background: url("../../materials/4/tint-stone-edge/albedo.jpg") 38% 30% / 560px, var(--era-paper); }
.w4 .band::before { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 58%; background: var(--era-accent); opacity: 0.9; transform: translate(1.5px, 1px); mask: url("../../materials/4/crayon-grain/ink.png") 30% 70% / 420px luminance; -webkit-mask: url("../../materials/4/crayon-grain/ink.png") 30% 70% / 420px; -webkit-mask-source-type: luminance; mask-mode: luminance; }
.w4 .wname { font-family: "Abril Fatface", serif; font-size: 15px; line-height: 1.08; color: var(--era-ink); text-shadow: 1.5px 1px 0 color-mix(in oklab, var(--era-accent) 45%, transparent); }
/* V. the cover's paper, its one green */
.w5 .band { background: url("../../materials/5/cover-paper/albedo.jpg") 0 0 / 640px, var(--era-paper); }
.w5 .band::before { content: ""; position: absolute; inset: 9px; border: 1.5px solid color-mix(in oklab, var(--era-accent) 85%, transparent); }
.w5 .cap { right: auto; width: 190px; }
.w5 .wname { left: 22px; top: 22px; font-family: "Bigelow Rules", sans-serif; font-size: 22px; line-height: 1; width: 9.5em; color: var(--era-accent); letter-spacing: 0.01em; }
/* VI. after the bar: the night the line pulls back into */
.w6 .band { background: radial-gradient(1.2px 1.2px at 22% 70%, var(--sky-star) 50%, transparent 51%), radial-gradient(1px 1px at 61% 84%, var(--sky-star) 50%, transparent 51%), radial-gradient(1.4px 1.4px at 83% 62%, var(--sky-star) 50%, transparent 51%), radial-gradient(0.9px 0.9px at 92% 90%, var(--sky-star) 50%, transparent 51%), radial-gradient(1px 1px at 72% 16%, var(--sky-star) 50%, transparent 51%), var(--sky-ground); box-shadow: none; }
.w6 .wname { left: auto; right: 18px; top: auto; bottom: 16px; text-align: right; font-family: var(--font-body); font-size: var(--text-sm); color: var(--sky-star); }
.w6 .wname .mono { display: block; margin-top: 4px; color: color-mix(in oklab, var(--sky-star) 70%, transparent); }
.w6 .wname a { text-decoration-color: color-mix(in oklab, var(--sky-star) 50%, transparent); }

/* chapter 11: a green cover lying on world V, lifted under the light, crossing the double bar */
.plate { position: absolute; top: 84px; height: 190px; left: var(--a); width: calc(var(--b) - var(--a)); z-index: 4; transform: translateY(-10px); box-shadow: var(--shadow-lift), 0 1px 2px oklch(20% 0.02 160 / 0.25);
  display: grid; grid-template-columns: var(--cut) 1fr; text-decoration: none; color: var(--knock); overflow: hidden;
  background-color: var(--g); background-image: radial-gradient(var(--g2) 0.75px, transparent 1.15px), radial-gradient(var(--g2) 0.75px, transparent 1.15px); background-size: 4px 4px; background-position: 0 0, 2px 2px; }
.plate::before { content: ""; position: absolute; inset: 0; background: url("../../materials/5/cover-paper/albedo.jpg") 0 0 / 420px; mix-blend-mode: multiply; opacity: 0.55; pointer-events: none; }
.plate > * { position: relative; }
.pl-l { padding: 14px 0 0 16px; display: flex; flex-direction: column; }
.pl-r { padding: 86px 0 0 18px; }
.pl-k { font-family: "Bigelow Rules", sans-serif; font-size: 21px; line-height: 1; letter-spacing: 0.02em; }
.pl-t { font-family: "Federant", serif; font-size: 35px; line-height: 0.98; margin-top: 14px; display: block;
  background: url("../../materials/5/cover-paper/albedo.jpg") 20% 30% / 300px; -webkit-background-clip: text; background-clip: text; color: transparent; }
.pl-r .pl-t { margin-top: 0; }
.pl-c { font-family: "Bigelow Rules", sans-serif; font-size: 17px; line-height: 1; letter-spacing: 0.02em; margin-top: auto; padding-bottom: 16px; opacity: 0.92; }

/* the double bar: thin then thick, the one vermilion on the line */
.dbar { position: absolute; left: var(--bar); top: -40px; height: 340px; width: 9px; margin-left: -8px; z-index: 6; border-left: 1.5px solid var(--color-after); }
.dbar::after { content: ""; position: absolute; right: 0; top: 0; bottom: 0; width: 5px; background: var(--color-after); }
.dbar-k { position: absolute; right: calc(100% - var(--bar)); top: -34px; margin-right: 18px; color: var(--color-ink); white-space: nowrap; line-height: 1; }

/* the playhead: light, not colour */
.playhead { position: absolute; left: var(--a); top: 16px; height: 270px; width: 2px; margin-left: -1px; z-index: 5; background: var(--playhead-core); box-shadow: -1px 0 0 oklch(20% 0.02 60 / 0.07), 1px 0 0 oklch(20% 0.02 60 / 0.07); }
.playhead::before { content: ""; position: absolute; top: 0; bottom: 0; left: -15px; width: 32px; background: linear-gradient(90deg, transparent, oklch(99% 0.01 90 / 0.30) 45%, oklch(99% 0.01 90 / 0.30) 55%, transparent); }

/* the chapter under the light: its promise, span and listening */
.ch-cap { position: absolute; left: var(--a); right: calc(var(--gutter) + max(0px, (100vw - var(--container)) / 2)); top: 300px; }
.ch-k { color: var(--color-ink); text-transform: uppercase; letter-spacing: 0.08em; }
.ch-p { margin-top: 10px; font-size: var(--text-md); line-height: 1.5; max-width: 25rem; }
.ch-m { margin-top: 12px; color: var(--color-ink-2); }
.ch-m span { display: block; }
.ch-m span + span { margin-top: 4px; }
.ch-go { display: inline-block; margin-top: 16px; font-size: var(--text-md); text-decoration-color: color-mix(in oklab, var(--color-accent) 70%, transparent); }

.after-line { height: 120px; }

@media (max-width: 760px) {
  .door { padding-top: 92px; }
  .intro { display: block; }
  .door-k { font-size: 3.1rem; }
  .door-d { font-size: 1rem; margin-top: 12px; }
  .index { display: block; margin-top: 30px; }
  .rail { display: none; }
  .line { margin-right: calc(-1 * var(--gutter)); height: 776px; }
  .tick { top: var(--ma); left: 0; padding: 0; font-size: 0.6875rem; transform: translateY(-50%); }
  .tick::before { display: none; }
  .staff { left: 50px; top: 0; width: 33px; height: var(--mbar); background: repeating-linear-gradient(to right, color-mix(in oklab, var(--color-ink) 52%, transparent) 0 1px, transparent 1px 8px); }
  .staff::before { width: auto; right: 0; height: 1px; bottom: auto; }
  .st-d { display: none; }
  .st-m { display: block; left: 46px; width: 41px; }
  .world, .plate { left: 96px; right: 0; width: auto; top: var(--ma); height: calc(var(--mb) - var(--ma)); }
  .plate { grid-template-columns: 1fr; grid-template-rows: var(--mcut) 1fr; transform: translateX(-8px); }
  .pl-r { padding: 14px 0 0 16px; }
  .pl-l { padding-right: 16px; }
  .pl-c { padding-bottom: 14px; }
  .wname { top: 11px; white-space: nowrap; }
  .wname br, .w1 .wname i, .w3 .wname::after, .w4 .band::before { display: none; }
  .w1 .wname { font-size: 12px; top: 14px; }
  .w2 .band::before { inset: 5px; }
  .w2 .wname { left: 16px; top: 10px; font-size: 17px; }
  .w3 .band::before { inset: 5px; }
  .w3 .wname { text-align: left; left: 16px; right: auto; top: 12px; font-size: 14px; }
  .w4 .wname { left: 16px; font-size: 14px; top: 12px; }
  .w5 .band::before { inset: 5px; }
  .w5 .wname { top: 14px; left: 16px; width: auto; font-size: 20px; }
  .w6 .wname { top: auto; bottom: 14px; }
  .cap, .w5 .cap { top: 36px; left: 16px; right: 8px; width: auto; transform: none; }
  .cap-n { display: none; }
  .cap .mono { display: inline; margin: 0; font-size: 0.625rem; color: var(--era-ink); opacity: 0.78; }
  .cap .prep::before { content: " · "; }
  .w5 .cap { top: 44px; }
  .dbar { left: 46px; right: 0; top: var(--mbar); width: auto; height: 11px; margin: -10px 0 0; border-left: 0; border-top: 1.5px solid var(--color-after); }
  .dbar::after { left: 0; right: 0; top: auto; bottom: 0; width: auto; height: 5px; }
  .dbar-k { display: none; }
  .playhead { left: 46px; right: 0; top: var(--ma); width: auto; height: 2px; margin: -1px 0 0; box-shadow: 0 -1px 0 oklch(20% 0.02 60 / 0.07), 0 1px 0 oklch(20% 0.02 60 / 0.07); }
  .playhead::before { left: 0; right: 0; top: -15px; bottom: auto; width: auto; height: 32px; background: linear-gradient(180deg, transparent, oklch(99% 0.01 90 / 0.30) 45%, oklch(99% 0.01 90 / 0.30) 55%, transparent); }
  .ch-cap { position: absolute; left: 0; right: var(--gutter); top: calc(100% + 34px); }
  .ch-p { max-width: none; }
  .after-line { height: 330px; }
  .door-k { font-size: 2.8rem; }
  .door { padding-top: 84px; }
}
'''

def build_index():
    ticks = [(1591, ''), (1650, ''), (1750, ''), (1820, ''), (1880, ''), (1895, ' ch'), (1917, ' ch')]
    tick_html = ''.join(f'<span class="tick mono{c}" style="{span_style(y, y)}">{y}</span>' for y, c in ticks)
    bar = pos(1909, DESK, DW) / DW * 100
    mbar = pos(1909, MOB, MH) / MH * 100
    a, b = pos(1895, DESK, DW), pos(1917, DESK, DW)
    ma, mb = pos(1895, MOB, MH), pos(1917, MOB, MH)
    cut = (pos(1909, DESK, DW) - a) / (b - a) * 100
    mcut = (pos(1909, MOB, MH) - ma) / (mb - ma) * 100

    names = {
        1: 'PART-BOOKS<i>canto, alto, tenore, basso</i>',
        2: 'The Copper <br>Plate',
        3: 'The <br>Neoclassical <br>Plate',
        4: 'The <br>Lithographed <br>Cover',
        5: 'The Ragtime Cover and the Roll',
    }
    worlds = []
    for n, name, y0, y1 in WORLDS:
        if n == 6:
            worlds.append(f'''<div class="world w6" data-era="6" style="{world_style(6)}"><div class="band"><p class="wname">After 1909<span class="mono">in <a href="../experiment/">Experiment</a></span></p></div></div>''')
            continue
        cap = f'<p class="cap"><span class="cap-n">{name}</span><span class="mono">{y0} to {y1}</span>' + ('' if n == 5 else '<span class="mono prep">chapter in preparation</span>') + '</p>'
        worlds.append(f'''<div class="world w{n}" data-era="{n}" style="{world_style(n)}"><div class="band"><p class="wname">{names[n]}</p></div>{cap}</div>''')

    plate = f'''<a class="plate" data-era="5" href="../listen-chapter/" style="{span_style(1895, 1917)};--cut:{f(cut)}%;--mcut:{f(mcut)}%" aria-label="Chapter 11, From ragtime to jazz, 1895 to 1917">
      <span class="pl-l"><span class="pl-k">CHAPTER 11</span><span class="pl-t">FROM<br>RAGTIME</span><span class="pl-c">SIX SCENES, TWENTY-TWO YEARS</span></span>
      <span class="pl-r"><span class="pl-t">TO<br>JAZZ</span></span>
    </a>'''

    body = head('Listen · musictheory', '1591 to 1909', INDEX_CSS) + f'''
<main id="main">
  <section class="door" aria-labelledby="listen-h">
    <div class="intro grid">
      <h1 class="door-k" id="listen-h">Listen</h1>
      <p class="door-d">A listening course through the music the model learned from, one stretch of the line at a time.</p>
    </div>
    <div class="index grid">
      <nav class="rail" aria-label="Chapters">
        <p class="rail-k mono">Chapters</p>
        <ol>
          <li><a class="rail-n" href="../listen-chapter/" aria-current="true">11</a><span class="rail-t">From ragtime to jazz</span><span class="rail-s mono">1895 to 1917</span></li>
        </ol>
        <p class="rail-more mono">The other chapters are in preparation.</p>
      </nav>
      <div class="line" style="--bar:{f(bar)}%;--mbar:{f(mbar)}%">
        <h2 class="visually-hidden" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">The line, 1591 to 1909, with its chapters</h2>
        {tick_html}
        <span class="dbar-k mono">31 December 1909</span>
        <div class="staff" aria-hidden="true"></div>
        {index_staff_svg(False)}
        {index_staff_svg(True)}
        {''.join(worlds)}
        {plate}
        <span class="dbar" aria-hidden="true"></span>
        <span class="playhead" style="{span_style(1902, 1902)};--ma:{pc(1905, MOB, MH)}" aria-hidden="true"></span>
        <div class="ch-cap" style="{span_style(1895, 1917)}">
          <p class="ch-k mono">Chapter 11</p>
          <p class="ch-p">Between 1899 and 1917 American popular music learned to rag, to sing the blues and to improvise together, and the music the world would call jazz came into being.</p>
          <p class="ch-m mono"><span>1895 to 1917</span><span>6 scenes · 4 recordings · 8 instruments</span></p>
          <a class="ch-go" href="../listen-chapter/">Open the chapter</a>
        </div>
      </div>
    </div>
  </section>
  <div class="after-line"></div>
</main>
''' + FOOT.format(src='Papers: laid paper, Bibliothèque Sainte-Geneviève (PD); plate paper, Rijksmuseum (CC0); wove paper and the 1899 cover stock, Washington University (PDM); tint stone, Library of Congress (no known restrictions).') + '</body>\n</html>\n'
    open(OUT_I, 'w').write(body)

# ---------------------------------------------------------------- chapter page
def header_roll_svg(mobile=False):
    """The roll strip under the cover: the chapter's span 1895 to 1917, Maple Leaf Rag (1899) punched at its year."""
    if not mobile:
        W, H = 1440, 132
        x_of_year = lambda y: 64 + (y - 1895) / 22 * (1376 - 64)
        t_end, pxs = 9.3, 52
        r, step, ph = 1.55, 3.7, 2.7
    else:
        W, H = 390, 104
        x_of_year = lambda y: 20 + (y - 1895) / 22 * (370 - 20)
        t_end, pxs = 5.1, 33
        r, step, ph = 1.05, 2.6, 1.9
    x0 = x_of_year(1899)
    x_of = lambda t: x0 + (t - 0.888) * pxs
    now_t = 4.25 if not mobile else 3.2
    now = x_of(now_t)
    top, bot = 16, H - 16
    y_of = lambda m: bot - (m - 32) / 60 * (bot - top)
    notes = [n for n in NOTES if n[1] < t_end]
    holes = roll_holes(notes, x_of, y_of, now, r=r, step=step, printed_h=ph, ink='oklch(20% 0.02 160)', slot='oklch(26% 0.03 155)', rim='oklch(76% 0.05 80)')
    e1 = torn_edge(W, 3, 3.2, 11, step=5)
    e2 = torn_edge(W, H - 3, 3.2, 23, step=5)
    path = 'M' + ' L'.join(f'{f(x)},{f(y)}' for x, y in e1) + ' L' + ' L'.join(f'{f(x)},{f(y)}' for x, y in reversed(e2)) + ' Z'
    lip1 = 'M' + ' L'.join(f'{f(x)},{f(y)}' for x, y in e1)
    lip2 = 'M' + ' L'.join(f'{f(x)},{f(y)}' for x, y in e2)
    bar = x_of_year(1909)
    # light on the roll: 2 px of the era's lightest paper, a soft lift either side
    light = (f'<rect x="{f(now - 16)}" y="0" width="32" height="{H}" fill="url(#lift)" clip-path="url(#rollclip{int(mobile)})"/>'
             f'<rect x="{f(now - 1)}" y="0" width="2" height="{H}" fill="oklch(99% 0.01 90)" clip-path="url(#rollclip{int(mobile)})"/>')
    return f'''<svg class="roll {'roll-m' if mobile else 'roll-d'}" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">
  <defs>
    <clipPath id="rollclip{int(mobile)}"><path d="{path}"/></clipPath>
    <pattern id="rollpaper{int(mobile)}" patternUnits="userSpaceOnUse" width="330" height="330"><image href="../../materials/pbr/roll-paper/albedo.jpg" width="330" height="330"/></pattern>
    <linearGradient id="lift" x1="0" x2="1"><stop offset="0" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/><stop offset="0.45" stop-color="oklch(99% 0.01 90)" stop-opacity="0.34"/><stop offset="0.55" stop-color="oklch(99% 0.01 90)" stop-opacity="0.34"/><stop offset="1" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/></linearGradient>
  </defs>
  <path d="{path}" fill="oklch(86% 0.04 85)"/>
  <path d="{path}" fill="url(#rollpaper{int(mobile)})" opacity="0.55"/>
  <path d="{lip1}" fill="none" stroke="oklch(95% 0.02 85)" stroke-width="1.2"/>
  <path d="{lip2}" fill="none" stroke="oklch(95% 0.02 85)" stroke-width="1.2"/>
  <g>{holes}</g>
  {light}
  <g class="roll-bar"><rect x="{f(bar - 6)}" y="0" width="1.5" height="{H}" fill="var(--color-after)"/><rect x="{f(bar - 2.5)}" y="0" width="5" height="{H}" fill="var(--color-after)"/></g>
</svg>'''

def player_svg():
    """The line in miniature: one staff strip on the era's paper, the light at 35 %, notes inked behind it."""
    W, H = 640, 84
    gap = 6
    bottom = 58  # y of the bottom staff line (E4)
    step = gap / 2
    now_t = 4.62
    px = 70.0
    now = W * 0.35
    t0 = now_t - now / px
    y_of = lambda d: bottom - (d - 30) * step
    parts = []
    # staff
    for k in range(5):
        y = bottom - k * gap
        parts.append(f'<line x1="0" x2="{W}" y1="{y}" y2="{y}" stroke="oklch(20% 0.02 160 / 0.55)" stroke-width="0.8"/>')
    # bar lines
    for bt in BARS:
        x = (bt - t0) * px
        if 4 < x < W - 4:
            parts.append(f'<line x1="{f(x - 3)}" x2="{f(x - 3)}" y1="{bottom - 4 * gap}" y2="{bottom}" stroke="oklch(20% 0.02 160 / 0.7)" stroke-width="0.9"/>')
    # noteheads (the melody staff), ledger lines above the staff
    for _, a, b, m, st in NOTES:
        if st != 1 or m < 60:
            continue
        x = (a - t0) * px + 4
        if x < -4 or x > W + 4:
            continue
        d = diat(m)
        y = y_of(d)
        inked = a <= now_t
        op = '1' if inked else '0.26'
        col = 'oklch(20% 0.02 160)'
        led = ''
        if d >= 40:
            for ld in range(40, d + 1, 2):
                ly = y_of(ld)
                led += f'<line x1="{f(x - 5.2)}" x2="{f(x + 5.2)}" y1="{f(ly)}" y2="{f(ly)}" stroke="{col}" stroke-width="0.8" opacity="{op}"/>'
        parts.append(led + f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="3.3" ry="2.35" transform="rotate(-20 {f(x)} {f(y)})" fill="{col}" opacity="{op}"/>')
    # the light
    parts.append(f'<rect x="{f(now - 16)}" y="0" width="32" height="{H}" fill="url(#plift)"/><rect x="{f(now - 1)}" y="0" width="2" height="{H}" fill="oklch(99% 0.01 90)"/>')
    return f'''<svg class="pl-staff" viewBox="0 0 {W} {H}" preserveAspectRatio="xMinYMid slice" aria-hidden="true">
  <defs><linearGradient id="plift" x1="0" x2="1"><stop offset="0" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/><stop offset="0.45" stop-color="oklch(99% 0.01 90)" stop-opacity="0.42"/><stop offset="0.55" stop-color="oklch(99% 0.01 90)" stop-opacity="0.42"/><stop offset="1" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/></linearGradient></defs>
  {''.join(parts)}
</svg>'''

def form_strip():
    secs = MLR['sections']
    dur = MLR['duration']
    now_t = 4.62
    out = []
    for s in secs:
        w = (s['t1'] - s['t0']) / dur * 100
        lab = '' if s['k'] in ('i', 'x') else s['k']
        cur = s['t0'] <= now_t < s['t1']
        out.append(f'<a href="#" style="width:{f(w)}%"' + (' aria-current="true"' if cur else '') + f' aria-label="{s["label"]}">{lab}</a>')
    return '<nav class="pl-form mono" aria-label="Jump to a strain">' + ''.join(out) + '</nav>'

CHAPTER_CSS = r'''
main { position: relative; }
/* the header band: world V's cover, one printer's green, a halftone screen */
.cover { position: relative; color: var(--knock); padding: 112px 0 0; overflow: hidden;
  background-color: var(--g); background-image: radial-gradient(var(--g2) 0.8px, transparent 1.25px), radial-gradient(var(--g2) 0.8px, transparent 1.25px); background-size: 4px 4px; background-position: 0 0, 2px 2px; }
.cover::before { content: ""; position: absolute; inset: 0; background: url("../../materials/5/cover-paper/albedo.jpg") 0 0 / 760px; mix-blend-mode: multiply; opacity: 0.5; pointer-events: none; }
.cover > * { position: relative; }
.cv-top { align-items: baseline; }
.cv-k { grid-column: 1 / 7; font-family: "Bigelow Rules", sans-serif; font-size: 30px; line-height: 1; letter-spacing: 0.02em; }
.cv-span { grid-column: 9 / 13; justify-self: end; color: color-mix(in oklab, var(--knock) 88%, transparent); }
.cv-main { margin-top: 18px; align-items: start; }
.cv-title { grid-column: 1 / 10; font-family: "Federant", serif; font-weight: 400; font-variation-settings: normal; font-size: clamp(3.6rem, 1rem + 7.6vw, 8.9rem); line-height: 0.92; letter-spacing: 0.005em;
  background: url("../../materials/5/cover-paper/albedo.jpg") 0 0 / 900px; -webkit-background-clip: text; background-clip: text; color: transparent; text-wrap: nowrap; }
.cv-title span { display: block; }
.cv-title span + span { padding-left: 0.62em; }
.cv-fig { grid-column: 10 / 13; justify-self: end; margin: 4px 0 0; width: 236px; text-align: center; }
.roundel { position: relative; width: 236px; height: 236px; margin: 0 auto; }
.roundel img { position: absolute; inset: 8px; width: calc(100% - 16px); height: calc(100% - 16px); object-fit: cover; object-position: 50% 22%; clip-path: circle(50%); filter: url(#duo); }
.roundel svg { position: absolute; inset: 0; }
.cv-fig figcaption { margin-top: 10px; color: color-mix(in oklab, var(--knock) 86%, transparent); font-size: 0.75rem; }
.cv-credit { margin-top: 26px; align-items: baseline; }
.cv-by { grid-column: 1 / 3; font-family: "Bigelow Rules", sans-serif; font-size: 36px; line-height: 1; }
.cv-names { grid-column: 3 / 13; justify-self: end; text-align: right; font-family: "Bigelow Rules", sans-serif; font-size: 36px; line-height: 1; letter-spacing: 0.01em; }
.cv-roll { position: relative; margin-top: 34px; }
.roll { display: block; width: 100%; height: 132px; filter: drop-shadow(0 10px 14px oklch(14% 0.02 160 / 0.35)); }
.roll-m { display: none; }
.cv-years { position: relative; height: 86px; max-width: var(--container); margin: 0 auto; }
.yr { position: absolute; top: 12px; left: var(--x); padding-left: 8px; color: color-mix(in oklab, var(--knock) 92%, transparent); white-space: nowrap; line-height: 1.35; }
.yr::before { content: ""; position: absolute; left: 0; top: -12px; height: 30px; width: 1px; background: color-mix(in oklab, var(--knock) 60%, transparent); }
.yr b { display: block; font-weight: 400; color: var(--knock); }
.yr.end { padding-left: 0; padding-right: 8px; transform: translateX(-100%); text-align: right; }
.yr.end::before { left: auto; right: 0; }
.roll-note { position: absolute; left: var(--x); bottom: calc(100% + 86px); margin-left: 14px; color: oklch(24% 0.03 70); line-height: 1.3; white-space: nowrap; }
.roll-note b { font-weight: 400; color: oklch(20% 0.02 160); }

/* the reading grid on site paper */
.read { padding-top: 96px; align-items: start; }
.scenes { grid-column: 1 / 3; grid-row: 1 / span 20; position: sticky; top: 96px; align-self: start; padding-top: 4px; }
.scenes-k { color: var(--color-muted); text-transform: uppercase; letter-spacing: 0.08em; }
.scenes ol { list-style: none; margin: 18px 0 0; padding: 0; display: grid; gap: 14px; }
.scenes a { display: grid; grid-template-columns: 2.1rem 1fr; align-items: baseline; text-decoration: none; color: var(--color-muted); }
.scenes .n { font-size: 1.9rem; line-height: 1; font-variation-settings: "opsz" 72; font-weight: 380; }
.scenes .t { font-size: var(--text-sm); line-height: 1.3; }
.scenes a[aria-current] { color: var(--color-ink); }
.scenes a[aria-current] .n { text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 0.18em; }
.measure { grid-column: 3 / 9; }
.margin { grid-column: 9 / 12; }
.eyebrow { color: var(--color-muted); text-transform: uppercase; letter-spacing: 0.08em; }
.story-h { margin-top: 14px; font-size: var(--text-section); line-height: 1.04; letter-spacing: -0.02em; }
.lede { margin-top: 22px; font-size: var(--text-lg); line-height: 1.5; color: var(--color-ink-2); }
.staffrule { height: 21px; margin: 52px 0 46px; background: repeating-linear-gradient(to bottom, var(--color-staff) 0 1px, transparent 1px var(--staff-gap)); grid-column: 3 / 12; }
.scene-h { font-size: var(--text-xl); line-height: 1.15; letter-spacing: -0.01em; margin-bottom: 18px; }
.measure p + p, .measure .sn-m + p { margin-top: 1em; }
.measure strong { font-weight: 560; }
sup.c { font-family: var(--font-figure); font-size: 0.66em; letter-spacing: 0.02em; line-height: 0; vertical-align: 0.55em; margin-left: 1px; }
sup.c a { text-decoration: none; color: var(--color-accent); }
/* sidenotes: the course's numbered sources, in the margin column */
.sn { float: right; clear: right; width: calc(3 * var(--col) + 2 * var(--gap-columns)); margin-right: calc(-1 * (3 * var(--col) + 3 * var(--gap-columns))); margin-top: 0.3em; margin-bottom: 18px; font-size: var(--text-sm); line-height: 1.4; color: var(--color-ink-2); position: relative; padding-left: 26px; }
.sn .k { position: absolute; left: 0; top: 0.12em; font-family: var(--font-figure); font-size: var(--text-xs); color: var(--color-ink); }
.sn .s { display: block; margin-top: 2px; font-family: var(--font-figure); font-size: 0.75rem; letter-spacing: 0.04em; color: var(--color-muted); }
.fig { float: right; clear: right; width: calc(3 * var(--col) + 2 * var(--gap-columns)); margin: 6px calc(-1 * (3 * var(--col) + 3 * var(--gap-columns))) 22px 0; }
.fig img { display: block; width: 100%; height: auto; box-shadow: var(--shadow-sheet); }
.fig figcaption, .cred { margin-top: 10px; font-family: var(--font-figure); font-size: var(--text-xs); letter-spacing: 0.04em; line-height: 1.5; color: var(--color-muted); }
.fig figcaption b { display: block; font-family: var(--font-body); font-size: var(--text-sm); font-weight: 400; letter-spacing: 0; color: var(--color-ink-2); margin-bottom: 4px; }
.sn-m { display: none; }
.fig-cover { width: calc(2.5 * var(--col) + 2 * var(--gap-columns)); margin-top: 4px; margin-right: calc(-1 * (3 * var(--col) + 3 * var(--gap-columns)) + 0.5 * var(--col)); }
.cv-fig figcaption { white-space: nowrap; }

/* the player: the line in miniature */
.player { margin-top: 44px; clear: none; }
.pl-head { display: grid; grid-template-columns: auto 1fr auto; align-items: center; gap: 18px; }
.ring { display: inline-flex; align-items: center; gap: 12px; border: 0; background: none; padding: 0; font: inherit; color: var(--color-ink); cursor: pointer; }
.ring svg { width: 40px; height: 40px; overflow: visible; }
.ring circle { fill: none; stroke: currentColor; stroke-width: 1; }
.ring .sw { stroke: currentColor; stroke-width: 1.6; stroke-linecap: round; }
.ring-l { font-size: var(--text-md); font-weight: 520; }
.pl-what { line-height: 1.25; }
.pl-what b { font-weight: 400; font-size: var(--text-md); }
.pl-what .mono { display: block; color: var(--color-muted); margin-top: 2px; }
.pl-time { color: var(--color-ink-2); }
.pl-strip { position: relative; margin-top: 16px; height: 84px; overflow: hidden; box-shadow: var(--shadow-sheet);
  background: url("../../materials/5/cover-paper/albedo.jpg") 0 0 / 640px, var(--era-paper); }
.pl-staff { display: block; width: 100%; height: 84px; }
.pl-form { display: flex; margin-top: 10px; color: var(--color-muted); }
.pl-form a { text-decoration: none; padding-top: 6px; border-top: 1px solid var(--color-rule); white-space: nowrap; overflow: hidden; }
.pl-form a + a { padding-left: 4px; }
.pl-form a[aria-current] { color: var(--color-ink); border-top-color: var(--color-ink); }
.player .cred { margin-top: 14px; }
.end-space { height: 96px; }

@media (max-width: 760px) {
  .cover { padding-top: 84px; }
  .cv-top, .cv-main, .cv-credit { display: block; }
  .cv-k { font-size: 24px; }
  .cv-main { position: static; }
  .cv-title span + span { display: block; }
  .cv-span { display: block; justify-self: start; margin-top: 8px; max-width: 14rem; text-align: left; font-size: 0.75rem; line-height: 1.45; }
  .cv-main { display: grid; grid-template-columns: 1fr 120px; gap: 12px; margin-top: 18px; }
  .cv-title { grid-column: 1 / -1; font-size: 3.55rem; white-space: normal; text-wrap: wrap; }
  .cv-title span { display: inline; }
  .cv-title span + span { padding-left: 0; }
  .cv-fig { position: absolute; top: 80px; right: var(--gutter); width: 96px; margin: 0; }
  .roundel { width: 96px; height: 96px; }
  .cv-fig figcaption { white-space: normal; line-height: 1.35; margin-top: 6px; }
  .roundel img { inset: 5px; width: calc(100% - 10px); height: calc(100% - 10px); }
  .cv-fig figcaption { font-size: 0.625rem; }
  .cv-by { font-size: 26px; }
  .cv-names { font-size: 26px; text-align: left; margin-top: 6px; }
  .cv-credit { margin-top: 22px; }
  .roll-note { bottom: calc(100% + 50px); margin-left: 10px; font-size: 0.625rem; white-space: normal; width: 7.6rem; }
  .roll-d { display: none; }
  .roll-m { display: block; height: 104px; }
  .cv-roll { margin-top: 24px; }
  .cv-years { height: 74px; }
  .yr { font-size: 0.6875rem; }
  .yr.hide-m { display: none; }
  .read { display: block; padding-top: 0; }
  .scenes { position: sticky; top: 0; z-index: 20; margin: 0 calc(-1 * var(--gutter)); padding: 12px var(--gutter) 10px; background: color-mix(in oklab, var(--color-paper) 94%, transparent); border-bottom: 1px solid var(--color-rule); }
  .scenes-k { display: none; }
  .scenes ol { margin: 0; display: flex; gap: 0; justify-content: space-between; }
  .scenes a { display: block; }
  .scenes .t { display: none; }
  .scenes .n { font-size: 1.5rem; padding: 0 6px; }
  .measure { margin-top: 36px; }
  .story-h { font-size: 2.1rem; }
  .lede { font-size: 1.08rem; }
  .staffrule { margin: 36px 0 32px; }
  .sn, .fig { float: none; width: auto; margin: 0; }
  .sn { display: none; }
  .sn-m { display: block; margin-top: 14px; padding-left: 0; list-style: none; font-size: 0.875rem; line-height: 1.4; color: var(--color-ink-2); }
  .sn-m li { padding-left: 22px; position: relative; margin-top: 6px; }
  .sn-m li span { position: absolute; left: 0; font-family: var(--font-figure); font-size: 0.75rem; color: var(--color-ink); }
  .fig { margin: 28px 0 0; }
  .fig.small-m { width: 62%; }
  .pl-head { grid-template-columns: auto 1fr; }
  .pl-time { grid-column: 2; }
  .end-space { height: 72px; }
}
'''

def build_chapter():
    yr = lambda y: f(64 + (y - 1895) / 22 * (1376 - 64) - 64)  # inside the container (padding 64)
    x_of_year = lambda y: (y - 1895) / 22
    years = [
        (1895, 'cinema', ''),
        (1899, 'Maple Leaf Rag', ''),
        (1903, 'the blues at Tutwiler', ' hide-m'),
        (1912, 'Memphis Blues', ' hide-m'),
        (1917, 'first jazz record', ' end'),
    ]
    def yr_style(y):
        return f'--x:calc({f(x_of_year(y) * 100)}% * 1)'
    yhtml = ''.join(f'<span class="yr mono{c} y{y}" style="{yr_style(y)}"><b>{y}</b>{t}</span>' for y, t, c in years)
    cut_note = f'<p class="roll-note mono" style="--x:{f(x_of_year(1909) * 100)}%"><b><span class="dm">31 December </span>1909</b> the model\'s corpus ends here</p>'

    joplin_filter = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="duo" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0.193 0.651 0.066 0 0.000 0.127 0.427 0.043 0 0.282 0.143 0.481 0.049 0 0.157 0 0 0 1 0"/><feComponentTransfer><feFuncR type="linear" slope="1.08" intercept="-0.02"/><feFuncG type="linear" slope="1.08" intercept="-0.02"/><feFuncB type="linear" slope="1.08" intercept="-0.02"/></feComponentTransfer></filter></svg>'''

    scenes = ['Ragged time', 'The King of Ragtime', 'Orchestras in syncopation', 'The blues gets written down', 'New Orleans', '1917: jass on record']
    rail = ''.join(f'<li><a href="#scene-{i + 1}"' + (' aria-current="true"' if i == 0 else '') + f'><span class="n">{i + 1}</span><span class="t">{t}</span></a></li>' for i, t in enumerate(scenes))

    sn = {
        1: ('Library of Congress, "History of Ragtime" (Ragtime collection essay).', 'loc.gov'),
        2: ('Britannica, "Cakewalk".', 'britannica.com'),
        3: ('Britannica, "Bert Williams".', 'britannica.com'),
        4: ('"Bert Williams", Wikipedia.', 'en.wikipedia.org'),
    }
    def side(k):
        t, s = sn[k]
        return f'<span class="sn" id="src-{k}" role="note"><span class="k">{k}</span>{t}<a class="s" href="#">{s}</a></span>'
    def mnotes(ks):
        return '<ul class="sn-m">' + ''.join(f'<li><span>{k}</span>{sn[k][0]} <a href="#">{sn[k][1]}</a></li>' for k in ks) + '</ul>'

    sup = lambda *ks: '<sup class="c">' + ','.join(f'<a href="#src-{k}">{k}</a>' for k in ks) + '</sup>'

    p1 = ('In the 1890s pianists in the saloons, dance halls and parlours of Missouri and the Mississippi valley were playing a new kind of music. '
          f'{side(1)}'
          'The left hand kept a march\'s steady beat: bass note, chord, bass note, chord. The right hand played across it, landing between the beats and pushing ahead of them. '
          f'People called it "ragged time", and soon <strong>ragtime</strong>.{sup(1)} '
          f'{side(2)}'
          'It arrived with a dance craze, the <strong>cakewalk</strong>, a high-stepping couples\' dance that began on plantations as a send-up of white ballroom manners.'
          f'{sup(2)} It spread through sheet music: the first published piano rags appeared in 1897, beginning with W. H. Krell\'s "Mississippi Rag".{sup(1)}')
    p2 = (f'{side(3)}{side(4)}'
          'On the stage, ragtime songs shared the bill with the "coon song", a hugely popular comic genre built on racial caricature. '
          f'Bert Williams, the leading Black comedian of the day, became a star within that theatre.{sup(3, 4)}')

    ring = ('<button class="ring" type="button" aria-pressed="true"><svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19.5"/>'
            '<path class="sw" d="M13 18.5v3"/><path class="sw" d="M16.5 14v12"/><path class="sw" d="M20 11v18"/><path class="sw" d="M23.5 15.5v9"/><path class="sw" d="M27 18v4"/></svg>'
            '<span class="ring-l">Stop</span></button>')

    body = head('From ragtime to jazz, 1895 to 1917 · Listen · musictheory', '1895 to 1917', CHAPTER_CSS, on_green=True) + f'''
{joplin_filter}
<main id="main">
  <section class="cover" data-era="5" aria-labelledby="ch-h">
    <div class="cv-top grid">
      <p class="cv-k">CHAPTER 11</p>
      <p class="cv-span mono">1895 to 1917 · six scenes · four records</p>
    </div>
    <div class="cv-main grid">
      <h1 class="cv-title" id="ch-h"><span>FROM RAGTIME</span> <span>TO JAZZ</span></h1>
      <figure class="cv-fig">
        <div class="roundel"><img src="media/joplin.jpg" alt="Scott Joplin, a halftone portrait" width="760" height="1000"><svg viewBox="0 0 236 236" aria-hidden="true"><circle cx="118" cy="118" r="116.5" fill="none" stroke="oklch(91% 0.015 72)" stroke-width="1.5"/><circle cx="118" cy="118" r="110.5" fill="none" stroke="oklch(91% 0.015 72 / 0.6)" stroke-width="0.75"/></svg></div>
        <figcaption class="mono"><span class="dm">Scott </span>Joplin, <span class="dm">published in </span>1907</figcaption>
      </figure>
    </div>
    <div class="cv-credit grid">
      <p class="cv-by">MUSIC BY</p>
      <p class="cv-names">SCOTT JOPLIN, JAMES REESE EUROPE, W. C. HANDY AND THE ORIGINAL DIXIELAND JASS BAND</p>
    </div>
    <div class="cv-roll">
      {header_roll_svg(False)}
      {header_roll_svg(True)}
      <div class="cv-years-wrap grid"><div class="cv-years" style="grid-column:1/-1;width:100%">{cut_note}{yhtml}</div></div>
    </div>
  </section>

  <div class="read grid">
    <nav class="scenes" aria-label="The six scenes">
      <p class="scenes-k mono">Scenes</p>
      <ol>{rail}</ol>
    </nav>
    <div class="measure">
      <p class="eyebrow mono">The story</p>
      <h2 class="story-h">Six scenes, twenty-two years</h2>
      <p class="lede">Jazz had no single inventor. It grew from music that already existed (marches, rags, hymns, spirituals, dance tunes and the blues) in the hands of musicians who heard them all.</p>
    </div>
    <div class="staffrule" aria-hidden="true"></div>
    <article class="measure" id="scene-1" aria-labelledby="s1-h">
      <h3 class="scene-h" id="s1-h">1. Ragged time</h3>
      <p>{p1}</p>
      {mnotes([1, 2])}
      <p>{p2}</p>
      {mnotes([3, 4])}

      <div class="player" role="group" aria-label="Player: Maple Leaf Rag, United States Marine Band, 1906">
        <figure class="fig fig-cover small-m"><img src="media/mlr-cover.jpg" alt="The first edition cover of Maple Leaf Rag: the title in ornamented capitals over two couples dancing" width="819" height="1000">
          <figcaption><b>"Maple Leaf Rag", first edition, 1899.</b>John Stark &amp; Son · Library of Congress · public domain</figcaption></figure>
        <div class="pl-head">
          {ring}
          <p class="pl-what"><b>Maple Leaf Rag</b><span class="mono">Scott Joplin, 1899 · U.S. Marine Band, 1906</span></p>
          <p class="pl-time mono">0:04 / 1:55</p>
        </div>
        <div class="pl-strip" data-era="5">{player_svg()}</div>
        {form_strip()}
        <p class="cred"><a href="#">Victor 4911, matrix B-3887</a> · public domain · score engraved from the first edition (Mutopia Project)</p>
      </div>
    </article>
  </div>
  <div class="end-space"></div>
</main>
''' + FOOT.format(src='Recordings and images: public domain (US, published before 1931; Library of Congress, National Jukebox). Every fact on the page is checked against its numbered source.') + '</body>\n</html>\n'
    open(OUT_C, 'w').write(body)


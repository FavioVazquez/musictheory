"""WCAG contrast of the token pairs that carry text or marks, per board and mode (design lane).
   python3 -I design/scripts/contrast.py design/boards/*/tokens.css"""
import math, re, sys

def oklch_to_srgb(L, C, h):  # returns linear sRGB, clamped to [0, 1]
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b; m_ = L - 0.1055613458 * a - 0.0638541728 * b; s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return [min(1, max(0, v)) for v in (r, g, bb)]

def lum(rgb): return sum(w * c for w, c in zip((0.2126, 0.7152, 0.0722), rgb))  # rgb is linear-light already (gamut-clamped)
def ratio(x, y):
    a, b = lum(x), lum(y); return (max(a, b) + 0.05) / (min(a, b) + 0.05)

def blocks(css):
    root = re.search(r":root\s*\{(.*?)\n\}", css, re.S).group(1)
    dark = re.search(r'\[data-mode="dark"\]\s*\{(.*?)\n\}', css, re.S).group(1)
    parse = lambda t: {k: tuple(float(v) for v in (L, C, H)) for k, L, C, H in re.findall(r"--(color-[\w-]+):\s*oklch\(([\d.]+)%\s+([\d.]+)\s+([\d.]+)\)", t)}
    light = parse(root); d = dict(light); d.update(parse(dark))
    return {"light": light, "dark": d}

PAIRS = [("color-ink", "color-paper", 4.5), ("color-ink-2", "color-paper", 4.5), ("color-muted", "color-paper", 4.5), ("color-muted", "color-paper-2", 4.5),
         ("color-accent-ink", "color-accent", 4.5), ("color-accent", "color-paper", 3.0), ("color-focus", "color-paper", 3.0),
         ("color-field-ink", "color-field", 4.5), ("color-field-muted", "color-field", 4.5), ("color-accent-ink", "color-signal", 4.5), ("color-signal", "color-field", 3.0),
         ("color-hole", "color-field", 3.0), ("color-contour", "color-paper", 3.0), ("color-staff", "color-paper", 1.0)]
bad = 0
for f in sys.argv[1:]:
    for mode, t in blocks(open(f).read()).items():
        for fg, bg, need in PAIRS:
            if fg in t and bg in t:
                r = ratio(oklch_to_srgb(t[fg][0] / 100, t[fg][1], t[fg][2]), oklch_to_srgb(t[bg][0] / 100, t[bg][1], t[bg][2]))
                flag = "ok" if r >= need else "LOW"; bad += r < need
                print(f"{f.split('/')[-2]:9} {mode:5} {fg:18} on {bg:14} {r:5.2f} (need {need}) {flag}")
print("pairs below threshold:", bad)

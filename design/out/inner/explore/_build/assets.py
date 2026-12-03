# Builds the pre-rendered layers for the Explore still: star fields, nebula contours, the visitor's line, the
# survey histogram, the era IV paper and tint stone, the world III paper, the cropped Roll, Jordan, Roll plate,
# the player strip. Run: python3 -I assets.py OUTDIR
import json, math, sys, re, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
import contourpy
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
D = '<repo>/design'
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
A = lambda f: os.path.join(OUT, 'assets', f)

atlas = json.load(open(os.path.join(HERE, 'atlas.json')))
P = atlas['points']
N = P['n']
X = np.array(P['x']); Y = np.array(P['y']); YR = np.array(P['year']); NOTES = np.array(P['notes']); LIC = np.array(P['lic'])

def oklch(L, C, h):
    h = math.radians(h); a = C * math.cos(h); b = C * math.sin(h)
    l_ = L + 0.3963377774 * a + 0.2158037573 * b; m_ = L - 0.1055613458 * a - 0.0638541728 * b; s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    rgb = [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s]
    enc = lambda c: 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return tuple(int(round(255 * min(1, max(0, enc(c))))) for c in rgb)
hexc = lambda t: '#%02x%02x%02x' % t
STAR = oklch(0.93, 0.035, 85)
NEB = {'n1': oklch(0.62, 0.08, 200), 'n2': oklch(0.64, 0.09, 150), 'n3': oklch(0.70, 0.09, 75), 'n4': oklch(0.74, 0.15, 350)}
ERA4_INK = oklch(0.20, 0.02, 50); ERA4_PAPER = oklch(0.90, 0.035, 80); ERA4_BUFF = oklch(0.84, 0.05, 75)
ERA3_INK = oklch(0.17, 0.01, 260); ERA3_PAPER = oklch(0.96, 0.008, 90)

LAYOUTS = {
    'desk': dict(W=1440, H=900, box=(72, 150, 1296, 530), rmin=0.42, rmax=1.75),
    'phone': dict(W=390, H=844, box=(14, 262, 362, 202), rmin=0.32, rmax=1.25),
}
def to_px(lay, i):
    bx, by, bw, bh = lay['box']; return bx + X[i] * bw, by + Y[i] * bh

t = np.log(NOTES / NOTES.min()) / np.log(NOTES.max() / NOTES.min())
hashj = ((np.arange(N, dtype=np.uint64) * np.uint64(2654435761)) % np.uint64(4294967296)).astype(np.float64) / 4294967296.0

def radii(lay):
    return lay['rmin'] + (lay['rmax'] - lay['rmin']) * t ** 1.35

# ---- star field (transparent PNG at 2x, analytic anti-aliased discs, "over" compositing) ----
def star_png(name, lay, scale=2):
    W, H = lay['W'] * scale, lay['H'] * scale
    a = np.zeros((H, W), np.float64)
    r_all = radii(lay) * scale
    for i in range(N):
        px, py = to_px(lay, i); px *= scale; py *= scale; r = r_all[i]
        alpha = 0.34 + 0.5 * hashj[i]
        x0, x1 = int(math.floor(px - r - 1)), int(math.ceil(px + r + 1)); y0, y1 = int(math.floor(py - r - 1)), int(math.ceil(py + r + 1))
        x0c, y0c = max(0, x0), max(0, y0); x1c, y1c = min(W, x1 + 1), min(H, y1 + 1)
        if x0c >= x1c or y0c >= y1c: continue
        gx, gy = np.meshgrid(np.arange(x0c, x1c) + 0.5, np.arange(y0c, y1c) + 0.5)
        dist = np.hypot(gx - px, gy - py)
        if r < 0.7:   # a sub-pixel star: spread its area over the pixel it falls in, so it stays faint, not jagged
            cov = np.clip(1 - dist, 0, 1) * (math.pi * r * r) / 1.0
        else:
            cov = np.clip(r - dist + 0.5, 0, 1)
        s = np.clip(cov * alpha, 0, 1)
        sub = a[y0c:y1c, x0c:x1c]; a[y0c:y1c, x0c:x1c] = sub + s * (1 - sub)
    img = np.zeros((H, W, 4), np.uint8); img[..., 0], img[..., 1], img[..., 2] = STAR
    img[..., 3] = np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(img, 'RGBA').save(A(name), optimize=True)

# ---- nebulae: per century group, the line that holds 50 % and 85 % of its pieces ----
GROUPS = [('n1', '1500s and 1600s', (1500, 1699)), ('n2', '1700s', (1700, 1799)), ('n3', '1800s', (1800, 1899)), ('n4', '1900 to 1909', (1900, 1909))]
def nebulae(lay, cell, sigma_px):
    W, H = lay['W'], lay['H']
    gw, gh = int(W / cell) + 1, int(H / cell) + 1
    paths = []; labels = []
    for key, label, (a, b) in GROUPS:
        m = (YR >= a) & (YR <= b)
        pts = np.array([to_px(lay, i) for i in np.nonzero(m)[0]])
        h, _, _ = np.histogram2d(pts[:, 1], pts[:, 0], bins=[gh, gw], range=[[0, gh * cell], [0, gw * cell]])
        z = ndimage.gaussian_filter(h, sigma_px / cell)
        zs = np.sort(z.ravel())[::-1]; cs = np.cumsum(zs) / zs.sum()
        gx = (np.arange(gw) + 0.5) * cell; gy = (np.arange(gh) + 0.5) * cell
        cg = contourpy.contour_generator(gx, gy, z)
        best = None
        for frac, cls in ((0.85, 'outer'), (0.5, 'inner')):
            lvl = zs[np.searchsorted(cs, frac)]
            for line in cg.lines(lvl):
                if len(line) < 4: continue
                per = np.sum(np.hypot(*np.diff(line, axis=0).T))
                if per < (110 if lay['W'] > 600 else 40): continue
                d = 'M' + ' L'.join('%.1f %.1f' % (x, y) for x, y in line[::1])
                paths.append((key, cls, d))
                if cls == 'inner' and (best is None or per > best[0]):
                    top = line[np.argmin(line[:, 1])]; best = (per, top)
        labels.append((key, label, [float(best[1][0]), float(best[1][1])] if best else None, int(m.sum())))
    return paths, labels

# ---- the visitor's line from the home page (line.json nodes, in date order; Solace from sky.json) ----
line = json.load(open(os.path.join(D, 'out/_b_c9bd54f/site/hero/public/data/line.json')))
nodes = []
for pc in line['pieces']:
    ai = pc.get('atlas')
    if pc.get('kind') == 'generated': continue
    if ai is None and pc.get('id') == 'showcase/joplin-solace': ai = 5666
    if ai is None: continue
    nodes.append((ai, pc.get('year'), pc.get('title')))

def line_svg(lay):
    pts = [to_px(lay, ai) for ai, _, _ in nodes]
    out = []
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; dx, dy = x1 - x0, y1 - y0
        cx, cy = mx - dy * 0.09, my + dx * 0.09
        k = i / (len(pts) - 1)
        out.append('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f" stroke-opacity="%.2f" stroke-width="%.2f"/>' % (x0, y0, cx, cy, x1, y1, 0.10 + 0.22 * k, 0.6 + 0.4 * k))
    dots = ''.join('<circle cx="%.1f" cy="%.1f" r="1.6"/>' % p for p in pts)
    return '<g class="vline">' + ''.join(out) + '</g><g class="vline-nodes">' + dots + '</g>', [[float(a), float(b)] for a, b in pts]

def lit_svg(lay, mask):
    r = radii(lay)
    return ''.join('<circle cx="%.1f" cy="%.1f" r="%.2f"/>' % (*to_px(lay, i), r[i] + 0.5) for i in np.nonzero(mask)[0])

# ---- the survey histogram: pieces per year, 1500 to 1909, square-root heights (the hero's ribbon) ----
def histogram(x0, x1, hmax, lo, hi):
    yrs = np.arange(1500, 1910); cnt = np.array([(YR == y).sum() for y in yrs])
    w = (x1 - x0) / len(yrs); mx = cnt.max(); rin, rout = [], []
    for y, c in zip(yrs, cnt):
        if c == 0: continue
        hgt = max(1.0, hmax * math.sqrt(c / mx)); xx = x0 + (y - 1500) * w
        s = '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/>' % (xx + 0.35, -hgt, max(0.6, w - 0.7), hgt)
        (rin if lo <= y <= hi else rout).append(s)
    return ''.join(rout), ''.join(rin), w

# ---- paper: era IV from the margin of the 1852 Sarony & Major sheet (tint-stone-edge pack) ----
def era4_paper():
    src = np.asarray(Image.open(os.path.join(D, 'out/materials/4/tint-stone-edge/albedo.jpg')).convert('RGB')).astype(np.float64)
    strip_top = src[4:104, :, :]                      # the sheet's margin above the key rule: plain paper
    strip_left = np.rot90(src[110:1024, 6:146, :], 1)  # the margin left of the rule, turned to run across
    strip_left = np.array(Image.fromarray(strip_left.astype(np.uint8)).resize((1024, 140), Image.LANCZOS)).astype(np.float64)
    strips = [strip_top, strip_left[:, ::-1], strip_top[::-1], strip_left[::-1], strip_top[:, ::-1], strip_left]
    out = strips[0]
    for s in strips[1:]:
        ov = 24; wgt = np.linspace(0, 1, ov)[:, None, None]
        blend = out[-ov:] * (1 - wgt) + s[:ov] * wgt
        out = np.concatenate([out[:-ov], blend, s[ov:]], 0)
    out = out[:576]
    # divide out the scanner's slow light, keep the fibre; re-centre on the measured paper colour of the pack
    low = ndimage.gaussian_filter(out, (40, 40, 0))
    fine = out / np.maximum(low, 1)
    target = np.array(ERA4_PAPER, np.float64)
    res = np.clip(fine * target, 0, 255).astype(np.uint8)
    Image.fromarray(res).save(A('paper-4.jpg'), quality=84, optimize=True)
    return res

def tint_stone(w, h, name, seed=7):
    # a buff tint stone under the key: soft, uneven edge broken by the crayon grain (tone prints where grain < t)
    grain = np.asarray(Image.open(os.path.join(D, 'out/materials/4/crayon-grain/grain.webp')).convert('L').resize((w, h))).astype(np.float64) / 255
    rng = np.random.default_rng(seed)
    noise = ndimage.gaussian_filter(rng.standard_normal((h, w)), 9); noise /= np.abs(noise).max()
    yy, xx = np.mgrid[0:h, 0:w]
    inset = 7 + 5 * noise
    dx = np.minimum(xx, w - 1 - xx) - inset; dy = np.minimum(yy, h - 1 - yy) - inset
    dist = np.minimum(dx, dy)                         # px inside the stone's edge
    t = np.clip(dist / 14, 0, 1)                      # tone ramps up over 14 px from the edge
    ink = (grain < (t * 0.95 + 0.02)).astype(np.float64)
    ink = ndimage.gaussian_filter(ink, 0.6)
    alpha = np.clip(ink * (0.55 + 0.25 * t), 0, 1)
    img = np.zeros((h, w, 4), np.uint8); img[..., 0], img[..., 1], img[..., 2] = ERA4_BUFF
    img[..., 3] = (alpha * 255).astype(np.uint8)
    Image.fromarray(img, 'RGBA').save(A(name), optimize=True)

def era3_paper():
    src = Image.open(os.path.join(D, 'out/materials/3/wove-paper/albedo.jpg')).convert('RGB').resize((640, 640), Image.LANCZOS)
    arr = np.asarray(src).astype(np.float64); low = ndimage.gaussian_filter(arr, (50, 50, 0))
    fine = arr / np.maximum(low, 1); fine = 1 + (fine - 1) * 0.38      # wove paper is smooth: keep a third of the tooth
    res = np.clip(fine * np.array(ERA3_PAPER, np.float64), 0, 255).astype(np.uint8)
    Image.fromarray(res).save(A('paper-3.jpg'), quality=84, optimize=True)

# ---- the plate: Verovio's engraving of Roll, Jordan, Roll (showcase piece 3), cropped to its opening bars ----
def plate_svg():
    d = json.load(open(os.path.join(HERE, 'p3.json')))
    s = d['svg']
    ET.register_namespace('', 'http://www.w3.org/2000/svg'); ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
    root = ET.fromstring(s)
    ns = '{http://www.w3.org/2000/svg}'
    systems = [g for g in root.iter(ns + 'g') if g.get('class') == 'system']
    parent = {c: p for p in root.iter() for c in p}
    for sysg in systems[1:]: parent[sysg].remove(sysg)
    ms = [g for g in systems[0].iter(ns + 'g') if (g.get('class') or '').startswith('measure')]
    for m in ms[4:]: parent[m].remove(m)
    # the repeat sign's end-bar sits in the next measure; close the crop with the barline of measure 5
    root.set('viewBox', '14 22 417 72'); root.set('width', '417'); root.set('height', '72')
    root.set('color', hexc(ERA4_INK)); root.set('fill', hexc(ERA4_INK))
    for sv in root.iter(ns + 'svg'):
        if sv.get('class') == 'definition-scale':
            sv.set('width', '880'); sv.set('height', '254'); sv.set('color', hexc(ERA4_INK))
    out = ET.tostring(root, encoding='unicode')
    open(A('roll-jordan-opening.svg'), 'w').write(out)
    return d

# ---- the player strip: the line in miniature (one staff, the notes inking as they sound, the playhead as light) ----
DMAJ = {61: (0, 1), 62: (1, 1), 64: (2, 1), 66: (3, 1), 67: (4, 1), 69: (5, 1), 71: (6, 1), 72: (0, 2), 73: (0, 2), 74: (1, 2), 76: (2, 2), 78: (3, 2)}
def strip_svg(d, at_s, w=204, h=34, pxs=26, head=0.36, era_ink=ERA4_INK):
    gap = 4.0; bottom = 23.0   # five lines at gap 4: 7 .. 23
    lines = ''.join('<path d="M0 %.1f H%d"/>' % (bottom - k * gap, w) for k in range(5))
    xph = w * head
    notes = []
    for _id, on, off, midi, _v in d['notes']:
        x = xph + (on / 1000 - at_s) * pxs
        if x < -4 or x > w + 4: continue
        letter, octv = DMAJ.get(midi, (0, 1))
        dn = (3 + octv) * 7 + letter       # diatonic number, C4 = 28
        pos = dn - 30                       # E4 on the bottom line = 0
        y = bottom - pos * gap / 2
        ln = max(2.2, (off - on) / 1000 * pxs - 1.4)
        sounded = on / 1000 <= at_s
        cls = 'n-on' if sounded else 'n-off'
        lg = ''
        if pos <= -2: lg = '<path class="ledger" d="M%.1f %.1f h7"/>' % (x - 3.5, bottom + gap)
        notes.append('%s<ellipse class="%s" cx="%.1f" cy="%.1f" rx="2.3" ry="1.65" transform="rotate(-20 %.1f %.1f)"/>' % (lg, cls, x, y, x, y))
    bars = []
    for _id, _n, ms_ in d['measures']:
        x = xph + (ms_ / 1000 - at_s) * pxs
        if 0 <= x <= w: bars.append('<path class="barline" d="M%.1f %.1f V%.1f"/>' % (x, bottom - 4 * gap, bottom))
    lift = '<rect class="lift" x="%.1f" y="0" width="16" height="%d" fill="url(#lift)"/>' % (xph - 8, h)
    core = '<rect class="core" x="%.1f" y="1" width="2" height="%d"/>' % (xph - 1, h - 2)
    return ('<svg class="strip" viewBox="0 0 %d %d" width="%d" height="%d" aria-hidden="true">'
            '<defs><linearGradient id="lift" x1="0" x2="1"><stop offset="0" stop-color="var(--lift)" stop-opacity="0"/><stop offset=".5" stop-color="var(--lift)" stop-opacity="1"/><stop offset="1" stop-color="var(--lift)" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<mask id="fadem"><rect width="%d" height="%d" fill="url(#fade)"/></mask></defs>'
            '%s<g mask="url(#fadem)"><g class="staff">%s</g>%s%s</g>%s</svg>') % (w, h, w, h, w, h, lift, lines, ''.join(bars), ''.join(notes), core)

if __name__ == '__main__':
    res = {}
    for k, lay in LAYOUTS.items():
        if not os.path.exists(A('stars-%s.png' % k)) or os.environ.get('REDO'):
            star_png('stars-%s.png' % k, lay)
        cell = 3 if k == 'desk' else 2
        res[k] = {}
        res[k]['neb'], res[k]['labels'] = nebulae(lay, cell, 13 if k == 'desk' else 6)
        res[k]['vline'], res[k]['vpts'] = line_svg(lay)
        res[k]['lit_open_1860'] = lit_svg(lay, (YR >= 1860) & (YR < 1870) & (LIC == 0))
        res[k]['lit_all_1790'] = lit_svg(lay, (YR >= 1790) & (YR < 1800))
    era4_paper(); era3_paper()
    tint_stone(712, 300, 'tint-4.png')
    d = plate_svg()
    res['strip'] = strip_svg(d, 21.0)
    json.dump({'nodes': nodes, 'res': res}, open(os.path.join(HERE, 'layers.json'), 'w'))
    print('ok', {k: len(res[k]['neb']) for k in LAYOUTS}, [(l[0], l[1], None if l[2] is None else [round(float(v)) for v in l[2]], l[3]) for l in res['desk']['labels']])

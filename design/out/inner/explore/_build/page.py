# Writes index.html (Roll, Jordan, Roll open) and restricted.html (Haydn, Symphonie Nr. 104 open) from the layers.
import json, os, sys, html, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assets import P, YR, LIC, LAYOUTS, to_px, radii, histogram, strip_svg, oklch, hexc
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
L = json.load(open(os.path.join(HERE, 'layers.json')))
R = L['res']
fmt = lambda n: f'{n:,}'
esc = html.escape
N = P['n']
n_open = int((LIC == 0).sum())
n_named = sum(1 for c in P['composers'] if not c.startswith('Anonym'))
n_src = len(P['sources'])
d3 = json.load(open(os.path.join(HERE, 'p3.json')))

RULER_W = 1347.84; HB = 54; HMAX = 40
def xr(y): return (y - 1500) * RULER_W / 410
def pct(x): return '%.3f%%' % (x / RULER_W * 100)

def ruler(lo, hi):          # hi is exclusive: the handles sit on the year boundaries lo and hi
    rout, rin, w = histogram(0, RULER_W, HMAX, lo, hi - 1)
    ticks = []
    for y in range(1500, 1910, 10):
        big = y % 50 == 0
        ticks.append('<path class="tick%s" d="M%.2f %d V%d"/>' % (' big' if big else '', xr(y), HB, HB + (7 if big else 3)))
    xa, xb = xr(lo), xr(hi)
    light = '<rect class="span-light" x="%.2f" y="%d" width="%.2f" height="%d"/>' % (xa, HB - HMAX - 6, xb - xa, HMAX + 6)
    def handle(x):
        return ('<path class="handle-rule" d="M%.2f %d V%d"/>' % (x, HB - HMAX - 8, HB - 4) +
                '<rect class="handle-tab" x="%.2f" y="%d" width="7" height="13" rx="1"/>' % (x - 3.5, HB - 5) +
                '<rect class="handle-hi" x="%.2f" y="%d" width="7" height="1" />' % (x - 3.5, HB - 5) +
                '<rect class="handle-lo" x="%.2f" y="%d" width="7" height="1.5" />' % (x - 3.5, HB + 6.5) +
                '<path class="handle-lo" d="M%.2f %d v7" stroke="var(--brass-2)" stroke-width="0.8"/>' % (x - 1, HB - 2) +
                '<path class="handle-lo" d="M%.2f %d v7" stroke="var(--brass-2)" stroke-width="0.8"/>' % (x + 1, HB - 2))
    endx = xr(1910)
    svg = ('<svg class="hist" viewBox="0 0 %.2f 72" preserveAspectRatio="none" aria-hidden="true">' % RULER_W +
           light + '<g class="out" transform="translate(0 %d)">%s</g><g class="in" transform="translate(0 %d)">%s</g>' % (HB, rout, HB, rin) +
           '<path class="base" d="M0 %d H%.2f"/>' % (HB + 0.5, endx) + ''.join(ticks) +
           '<path class="endstop" d="M%.2f %d V%d"/><path class="endstop thick" d="M%.2f %d V%d"/>' % (endx - 4, HB - 10, HB + 8, endx - 0.5, HB - 10, HB + 8) +
           handle(xa) + handle(xb) + '</svg>')
    labels = ''.join('<span style="left:%s">%d</span>' % (pct(xr(y)), y) for y in range(1500, 1851, 50))
    labels += '<span class="end" style="left:100%">1909</span>'
    return svg, labels, xa, xb

def neb_svg(k):
    return ''.join('<path class="%s %s" d="%s"/>' % (cls, key, d) for key, cls, d in R[k]['neb'])

def neb_labels(k, cls):
    out = []
    for key, label, pos, n in R[k]['labels']:
        if not pos: continue
        x, y = pos
        out.append('<span class="neb-label %s %s" style="left:%.1fpx;top:%.1fpx">%s</span>' % (key, cls, x, y, esc(label)))
    return ''.join(out)

def marker(k, i, lay, leader_to=None, vertical=False):
    x, y = to_px(lay, i)
    g = '<circle class="mark-ring" cx="%.1f" cy="%.1f" r="7.5"/>' % (x, y)
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        g += '<path class="mark-tick" d="M%.1f %.1f L%.1f %.1f"/>' % (x + dx * 10, y + dy * 10, x + dx * 15, y + dy * 15)
    if leader_to is not None:
        if vertical: g += '<path class="leader" d="M%.1f %.1f V%.1f"/>' % (x, y + 17, leader_to)
        else: g += '<path class="leader" d="M%.1f %.1f H%.1f"/>' % (x + 17, y, leader_to)
    return g, x, y

def overlay(k, lit_key, mark_i, leader_to, vertical=False, extra=''):
    lay = LAYOUTS[k]
    m, mx, my = marker(k, mark_i, lay, leader_to, vertical)
    m = extra + m
    return ('<svg class="overlay %s" viewBox="0 0 %d %d" preserveAspectRatio="none" aria-hidden="true">' % ('desk-only' if k == 'desk' else 'phone-only', lay['W'], lay['H']) +
            '<g class="neb">%s</g>%s<g class="lit">%s</g>%s</svg>') % (neb_svg(k), R[k]['vline'], R[k][lit_key], m), mx, my

import math
from assets import X as AX, Y as AY, LAYOUTS as LAY
S_ = np.array(P['source']); M_ = np.array(P['metre']); C_ = np.array(P['composer'])
TAGS = P['tag_names']
def tagmask(n): k = TAGS.index(n); return np.array([k in t for t in P['tags']])
def near(j, r): return np.hypot(AX - AX[j], AY - AY[j]) < r
def src(n): return S_ == P['sources'].index(n)

# ---- the decade ring: ten year segments, thickness = the year's count, the bright inner part can be heard ----
def decade_ring(lo, piece_i, piece_label, R0=27, TMAX=27, cx=82, cy=82):
    counts = [int((YR == y).sum()) for y in range(lo, lo + 10)]
    heard = [int(((YR == y) & (LIC == 0)).sum()) for y in range(lo, lo + 10)]
    mx = max(counts); seg = 36; gap = 2.2
    def arc(r0, r1, a0, a1):
        a0r, a1r = math.radians(a0 - 90), math.radians(a1 - 90)
        p0 = (cx + r0 * math.cos(a0r), cy + r0 * math.sin(a0r)); p1 = (cx + r1 * math.cos(a0r), cy + r1 * math.sin(a0r))
        p2 = (cx + r1 * math.cos(a1r), cy + r1 * math.sin(a1r)); p3 = (cx + r0 * math.cos(a1r), cy + r0 * math.sin(a1r))
        return 'M%.2f %.2f L%.2f %.2f A%.2f %.2f 0 0 1 %.2f %.2f L%.2f %.2f A%.2f %.2f 0 0 0 %.2f %.2f Z' % (*p0, *p1, r1, r1, *p2, *p3, r0, r0, *p0)
    out = ['<circle class="dr-base" cx="%d" cy="%d" r="%d"/>' % (cx, cy, R0)]
    labels = []
    for k, (c, h) in enumerate(zip(counts, heard)):
        a0, a1 = k * seg + gap / 2, (k + 1) * seg - gap / 2
        t = max(0.8, TMAX * c / mx); th = t * h / c if c else 0
        if c - h > 0: out.append('<path class="dr-rest" d="%s"/>' % arc(R0 + th, R0 + t, a0, a1))
        if h > 0: out.append('<path class="dr-heard" d="%s"/>' % arc(R0, R0 + th, a0, a1))
        am = math.radians((k + 0.5) * seg - 90); rl = R0 + TMAX + 10
        labels.append((cx + rl * math.cos(am), cy + rl * math.sin(am), "%02d" % ((lo + k) % 100), c))
    # the chosen piece: a point on its year's segment, at the segment's middle (the build gives the year, not the day)
    k = int(YR[piece_i]) - lo; am = math.radians((k + 0.5) * seg - 90)
    t = TMAX * counts[k] / mx; rp = R0 + t / 2
    px_, py_ = cx + rp * math.cos(am), cy + rp * math.sin(am)
    a0r = math.radians(-90)
    out.append('<path class="dr-bound" d="M%.2f %.2f L%.2f %.2f"/>' % (cx, cy - R0 + 5, cx, cy - R0 - TMAX - 4))
    out.append('<circle class="dr-piece" cx="%.2f" cy="%.2f" r="3.2"/><circle class="dr-piece-ring" cx="%.2f" cy="%.2f" r="6.5"/>' % (px_, py_, px_, py_))
    lab = ''.join('<text x="%.1f" y="%.1f">%s</text>' % (x, y + 4, s) for x, y, s, c in labels)
    svg = ('<svg class="decade-ring" viewBox="0 0 %d %d" width="%d" height="%d" aria-hidden="true">%s<g class="dr-labels">%s</g>'
           '<text class="dr-centre" x="%d" y="%d">%ds</text></svg>') % (2 * cx, 2 * cy, 2 * cx, 2 * cy, ''.join(out), lab, cx, cy + 5, lo)
    return svg, counts, heard

def ring_figure(lo, piece_i):
    svg, counts, heard = decade_ring(lo, piece_i, '', R0=48, TMAX=46, cx=132, cy=132)
    y = int(YR[piece_i]); c = counts[y - lo]
    n_ss = int(((YR == y) & src('brinkmann/slave-songs-1867')).sum())
    cap = (f'<b>The {lo}s, year by year.</b>'
           f'<span>Each segment is as thick as</span><span>its year&rsquo;s count; the bright</span><span>part can be heard.</span>'
           f'<span>{y} holds {c}, {n_ss} from Slave</span><span>Songs; the ringed point is</span><span>Roll, Jordan, Roll.</span>')
    return f'''<figure class="decade dock desk-only" aria-label="The {lo}s, year by year">
  <figcaption class="mono">{cap}</figcaption>
  {svg}
</figure>''', counts

def lower_left():
    return '''<div class="lowleft desk-only">
  <div class="key mono" aria-label="Map key">
    <ul>
      <li><svg viewBox="0 0 22 10"><path class="k-n1" d="M1 8 C6 1 16 1 21 8"/></svg>1500s, 1600s</li>
      <li><svg viewBox="0 0 22 10"><path class="k-n2" d="M1 8 C6 1 16 1 21 8"/></svg>1700s</li>
      <li><svg viewBox="0 0 22 10"><path class="k-n3" d="M1 8 C6 1 16 1 21 8"/></svg>1800s</li>
      <li><svg viewBox="0 0 22 10"><path class="k-n4" d="M1 8 C6 1 16 1 21 8"/></svg>1900s</li>
    </ul>
    <p>Each coloured line holds most of a century&rsquo;s pieces.<br>Closer stars sound more alike.</p>
    <p><svg viewBox="0 0 22 10" style="vertical-align:-1px"><path d="M1 7 Q11 0 21 5" stroke="var(--ink-1)" stroke-opacity=".6"/></svg> The line you came by, 1591 to 1909.</p>
  </div>
</div>'''

# ---- lean in: sampling marks on real clusters (every count read from atlas-data.js here) ----
def leanin(state):
    marks = []
    ch = tagmask('chorale'); bach = ch & (C_ == P['composers'].index('Bach, Johann Sebastian'))
    marks.append((89, [f'{int(ch.sum())} chorales, {int(bach.sum())} by Bach:', f'{int((ch & near(89, 0.06)).sum())} in one knot, found', 'by their notes alone'], (446, 512, 'r', 't')))
    rag = tagmask('rag'); jop = rag & (C_ == P['composers'].index('Joplin, Scott')); mar = tagmask('march')
    marks.append((5651, [f'{int(rag.sum())} rags, {int(jop.sum())} by Joplin:', f'{int((rag & near(5651, 0.03)).sum())} here among {int((mar & near(5651, 0.03)).sum())} marches'], (420, 430, 'r', 'b')))
    ts = src('TassoInMusicProject/tasso-scores'); comp = {P['composers'][c] for c in C_[ts]}
    named = len([c for c in comp if not c.lower().startswith('anonym')])
    marks.append((366, [f'{int(ts.sum())} madrigals on Tasso,', f'one poet, {named} composers:', f'{int((ts & near(366, 0.06)).sum())} gather here'], (624, 334, 'l', 'b')))
    b = src('benory/1520s-project-scores'); b21 = b & (M_ == P['metres'].index('2/1'))
    if state == 'rings': marks.append((1095, [f'{int(b.sum())} pieces of the 1520s,', f'{int(b21.sum())} in 2/1, the long notes', f'of their day; {int((b & near(1095, 0.06)).sum())} share this cloud'], (936, 427, 'r', 'b')))
    ry_ = src('music21-corpus/ryansMammoth'); reel = ry_ & tagmask('reel'); hp = ry_ & tagmask('hornpipe')
    marks.append((9319, [f'{int(ry_.sum())} tunes, Ryan&rsquo;s', f'Mammoth ({int(YR[ry_].min())}): {int(reel.sum())}', f'reels, {int(hp.sum())} hornpipes;', f'{int((ry_ & near(9319, 0.06)).sum())} make this island'], (640, 598, 'l', 't')))
    m68 = M_ == P['metres'].index('6/8'); n68 = m68 & near(7609, 0.06)
    o = int((n68 & src('music21-corpus/oneills1850')).sum()); a = int((n68 & src('music21-corpus/airdsAirs')).sum())
    marks.append((7609, [f'{fmt(int(m68.sum()))} pieces in 6/8;', f'{int(n68.sum())} crowd this end: {o} from', f'O&rsquo;Neill, {a} from Aird'], (956, 150, 'l', 'b')))
    if state != 'roll':
        isl = AX > 0.97; n98 = int((isl & (M_ == P['metres'].index('9/8'))).sum())
        marks.append((5803, [f'{int(isl.sum())} tunes alone at the', 'edge of the map:', f'{"every one" if n98 == int(isl.sum()) else str(n98)} in 9/8'], (1340, 248, 'r', 'b')))
    lay = LAY['desk']; rings = []; notes = []
    for i, lines, (ax, ay, ha, va) in marks:
        x, y = to_px(lay, i)
        rings.append('<circle class="lean-ring" cx="%.1f" cy="%.1f" r="11"/>' % (x, y))
        # a hairline from the ring's edge to the note's corner
        dx, dy = ax - x, ay - y; dd = math.hypot(dx, dy) or 1
        rings.append('<path class="lean-leader" d="M%.1f %.1f L%.1f %.1f"/>' % (x + dx / dd * 11, y + dy / dd * 11, ax, ay))
        # across, a share of the sky's width, so a note stays with its ring when the stars scale with the viewport
        st = ('right:%.3f%%;' % ((1440 - ax) / 14.4)) if ha == 'r' else ('left:%.3f%%;' % (ax / 14.4))
        st += ('bottom:%.0fpx;' % (900 - ay)) if va == 'b' else ('top:%.0fpx;' % ay)
        body = '<b>%s</b>' % lines[0] + ''.join('<span>%s</span>' % l for l in lines[1:])
        notes.append('<p class="lean mono %s" style="%s">%s</p>' % ('ha-r' if ha == 'r' else 'ha-l', st, body))
    return ''.join(rings), ''.join(notes), len(marks)

def fingerprint_block():
    import fingerprint as FP
    S, bars = FP.ssm(d3); runs = FP.repeats(S); lab, segs = FP.letters(len(S), runs)
    svg = FP.svg(S, segs, w=204)
    form = ' '.join(s[0] for s in segs)
    lags = sorted({r[0] for r in runs})
    return f'''<div class="form">
      {svg}
      <p class="form-note mono">Form, bar against bar: darker where two of its {len(S)} bars share pitches and rhythm. The two lines are repeats {lags[0] if len(lags) == 1 else ""} bars apart: each strain is sung twice, {form}.</p>
    </div>'''

def drawer_roll(k):
    strip = R['strip']
    form = fingerprint_block()
    return f'''<aside class="drawer" data-era="4" aria-label="Piece: Roll, Jordan, Roll">
  <article class="sheet">
    <div class="card-top mono"><span>SPIRITUAL &middot; VOICE &middot; D MAJOR &middot; 2/4</span><a href="#map">Close</a></div>
    <div class="plate">
      <p class="plate-sub">Slave Songs of the United States, no. 1</p>
      <h2 class="plate-title">Roll, Jordan, Roll</h2>
      <img class="engr" src="assets/roll-jordan-opening.svg" width="417" height="72" alt="The opening bars of Roll, Jordan, Roll, engraved: D major, two-four time.">
    </div>
    <div class="player">
      <button class="ring" type="button" aria-pressed="true"><svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19.5"/><rect x="15.5" y="15.5" width="9" height="9"/></svg><span>Stop</span></button>
      {strip}
      <span class="time mono"><b>0:21</b> / 1:03</span>
    </div>
    {form}
    <p class="meta mono">Traditional &middot; 1867 &middot; Slave Songs &middot; public domain</p>
    <p class="credit mono"><a href="https://archive.org/details/slavesongsofunit00alle/">A. Simpson &amp; Co., 1867</a> &middot; transcription CC BY-SA 2.0+, M. Brinkmann 2007 &middot; Verovio 6.4.1</p>
    <p class="acts mono"><a href="#map">Show on the map</a><a href="../experiment/showcase/#slave-songs">Open in the showcase</a></p>
  </article>
</aside>'''

# the restricted plate: a staff blind-embossed with the clef, D major, 2/2 and the opening bar lines; no notes
def blind_svg():
    s = d3['svg']
    gclef = re.search(r'<g id="E050-[^"]+"><path transform="scale\(1,-1\)" d="([^"]+)"', s).group(1)
    sharp = re.search(r'<g id="E262-[^"]+"><path transform="scale\(1,-1\)" d="([^"]+)"', s).group(1)
    two = re.search(r'<g id="E082-[^"]+"><path transform="scale\(1,-1\)" d="([^"]+)"', s).group(1)
    W, H = 388, 96; top = 30; gap = 9
    def layer(cls, dx, dy, fill_cls):
        o = f'<g transform="translate({dx} {dy})">'
        o += ''.join(f'<path class="{cls}" d="M18 {top + k * gap:.1f} H{W - 14}" stroke-width="1.1"/>' for k in range(5))
        for bx in (138, 222, 306, W - 14):
            o += f'<path class="{cls}" d="M{bx} {top} V{top + 4 * gap}" stroke-width="1.1"/>'
        sc = gap / 250
        o += f'<g transform="translate(26 {top + 3 * gap}) scale({sc:.4f} {sc:.4f})"><path class="{fill_cls}" d="{gclef}" transform="scale(1,-1)"/></g>'
        for sx, sy in ((60, top + 0 * gap), (70, top + 1.5 * gap)):
            o += f'<g transform="translate({sx} {sy}) scale({sc:.4f} {sc:.4f})"><path class="{fill_cls}" d="{sharp}" transform="scale(1,-1)"/></g>'
        for ty in (top + 1 * gap, top + 3 * gap):
            o += f'<g transform="translate(88 {ty}) scale({sc:.4f} {sc:.4f})"><path class="{fill_cls}" d="{two}" transform="scale(1,-1)"/></g>'
        return o + '</g>'
    plate = (f'<rect class="lo" x="2.5" y="2.5" width="{W - 5}" height="{H - 5}" stroke-width="1.2"/>'
             f'<path class="hi" d="M3.5 {H - 3} H{W - 3} V3.5" stroke-width="1.2"/>')
    return (f'<svg viewBox="0 0 {W} {H}" aria-hidden="true">' + plate + layer('hi', -0.7, -0.7, 'hi-f') + layer('lo', 0.8, 0.8, 'lo-f') + layer('face-s', 0, 0, 'face') + '</svg>')

def drawer_haydn(k):
    i = 6280
    lic = P['licenses'][P['license'][i]].split(';')[0]
    return f'''<aside class="drawer" data-era="3" aria-label="Piece: Symphonie Nr. 104, restricted">
  <article class="sheet wove">
    <div class="card-top mono"><span>&#9675; {int(P['voices'][i])} PARTS &middot; D MAJOR &middot; 2/2 &middot; {int(P['bars'][i])} BARS</span><a href="#map">Close</a></div>
    <p class="plate-sub" style="margin-top:14px">Haydn, Franz Joseph</p>
    <h2 class="plate-title bodoni">Symphonie Nr. 104</h2>
    <div class="plate blind">{blind_svg()}</div>
    <p class="kept">Score kept off the public site: research-only licence</p>
    <p class="meta mono">Haydn &middot; 1795 &middot; MuseData &middot; research only</p>
    <p class="credit mono"><a href="{P['source_urls'][P['source'][i]]}">musedata/humdrum-haydn-symphonies</a>, file sym104d &middot; CCARH MuseData licence: academic research, single user, no commercial derivatives</p>
    <p class="acts mono"><a href="#map">Show on the map</a></p>
  </article>
</aside>'''

def page(state):
    if state == 'roll':
        lo, hi, heard, mark_i, lit = 1860, 1870, True, 14972, 'lit_open_1860'
        title = 'Explore: Roll, Jordan, Roll (1867) on the map of 15,044 pieces'
        drawer = drawer_roll('desk')
    elif state == 'rings':
        lo, hi, heard, mark_i, lit = 1860, 1870, True, 14972, 'lit_open_1860'
        title = 'Explore: the 1860s, year by year, on the map of 15,044 pieces'
        drawer, _ = ring_figure(lo, mark_i)
    else:
        lo, hi, heard, mark_i, lit = 1790, 1800, False, 6280, 'lit_all_1790'
        title = 'Explore: Symphonie Nr. 104 (1795), a research-only piece, on the map of 15,044 pieces'
        drawer = drawer_haydn('desk')
    inr = (YR >= lo) & (YR < hi)
    n_range = int(inr.sum()); n_range_open = int((inr & (LIC == 0)).sum())
    n_res = n_range_open if heard else n_range
    hsvg, hlabels, xa, xb = ruler(lo, hi)
    lean_svg, lean_html, n_marks = leanin(state)
    tether = ''
    if state == 'rings':   # the ring hangs from the two handles: the zoom from the span to its years
        rcx, rcy, rr = 1394 - 132, 740 - 132, 94
        for ang, hx in ((-0.42, xa), (0.42, xb)):
            tether += '<path class="tether" d="M%.1f %.1f L%.1f %.1f"/>' % (rcx + rr * math.sin(ang), rcy + rr * math.cos(ang), 46.08 + hx, 752)
    ov_d, mdx, mdy = overlay('desk', lit, mark_i, (1394 - 448) if state == 'roll' else None, extra='<g class="lean">%s</g>%s' % (lean_svg, tether))
    ov_p, mpx, mpy = overlay('phone', lit, mark_i, 478, vertical=True)
    vd = R['desk']['vpts']; vp = R['phone']['vpts']
    yr_m = int(YR[mark_i])
    lede = 'Each star is one piece the model learned from, placed by what its notes do: stars that sit close share pitch, step, rhythm and density, and the date plays no part.'
    heard_cls = 'on' if heard else 'off'
    heard_v = 'on' if heard else 'off'
    lit_note = (f'Lit: {fmt(n_res)} pieces, {lo} to {hi}, that can be heard.' if heard else f'Lit: {fmt(n_res)} pieces, {lo} to {hi}.')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="The world of 1909: every piece the model learned from, 15,044 of them, as a sky of stars placed by what their notes do.">
<link rel="stylesheet" href="../../../tokens.css">
<link rel="stylesheet" href="explore.css">
</head>
<body>
<a class="skip" href="#survey">Skip to the filters</a>
<header class="bar">
  <a class="brand" href="../../_b_c9bd54f/site/hero/index.html" aria-label="musictheory, home">
    <svg class="mark" viewBox="0 0 28 20" aria-hidden="true"><path d="M1 4H27M1 8H27M1 12H27M1 16H27" class="mark-staff"/><path d="M19 1V19M21.5 1V19" class="mark-bar"/></svg>
    <span>musictheory</span>
  </a>
  <p class="question">15,044 pieces, all before 31 December 1909</p>
  <nav class="doors-nav" aria-label="The three parts of the site">
    <a href="../listen/">Listen</a>
    <a href="./" aria-current="page">Explore</a>
    <a href="../experiment/">Experiment</a>
  </nav>
</header>

<main>
<section class="sky" id="map" aria-label="Map of {fmt(N)} pieces placed by pitch, interval, rhythm and density">
  <div class="field" aria-hidden="true">
    <picture><source media="(max-width: 600px)" srcset="assets/stars-phone.png"><img class="stars" src="assets/stars-desk.png" alt="" width="1440" height="900"></picture>
    {ov_d}
    {ov_p}
  </div>
  <div class="desk-only">{lean_html}
    <span class="star-label mono" style="left:{((mdx - 15) if state != 'haydn' else (mdx + 16)) / 14.4:.3f}%;top:{(mdy - 36) if state != 'haydn' else (mdy + 4):.0f}px">{yr_m}</span>
  </div>
  <div class="phone-only" aria-hidden="true">
    <span class="star-label mono" style="left:{mpx + 14:.0f}px;top:{(mpy - 26) if state != 'haydn' else (mpy + 6):.0f}px">{yr_m}</span>
  </div>

  <div class="atlas-head">
    <nav class="subnav mono" aria-label="In this section"><a href="#map" aria-current="true">01 The map</a><a href="#timeline">02 Timeline</a><a href="#ingredients">03 Ingredients</a><a href="#about">04 About</a></nav>
    <h1>The world of 1909</h1>
    <p class="lede">{lede}</p>
    <p class="count mono">{fmt(N)} pieces <span>&middot;</span> {fmt(n_open)} can be heard</p>
    <p class="count mono phone-only readout">The {lo}s <span>&middot;</span> {fmt(n_res)} <span>of</span> {fmt(N)} <span>&middot;</span> <a href="#survey">Filters</a></p>
  </div>

  {lower_left()}

  <div class="survey" id="survey" role="search" aria-label="Find and filter pieces">
    <div class="search-row">
      <label class="search"><span class="visually-hidden">Search the map</span><input type="search" placeholder="Title, composer or year"></label>
      <span class="results mono"><b style="font-weight:400">{fmt(n_res)}</b> <span>of</span> {fmt(N)}</span>
    </div>
    <div class="ruler" aria-label="Years, 1500 to 1909, with the number of pieces in each year">
      {hsvg}
      <div class="range mono" style="right:calc(100% - {pct(xa)} + 6px)"><span class="what">The {lo}s: <b>{fmt(n_range)}</b> pieces{', <b>' + fmt(n_range_open) + '</b> can be heard' if heard else ''}</span><label><span class="visually-hidden">From year</span><input value="{lo}" inputmode="numeric" aria-label="From year"></label></div>
      <div class="range mono" style="left:calc({pct(xb)} + 6px)"><label><span class="visually-hidden">To year</span><input value="{hi}" inputmode="numeric" aria-label="To year"></label></div>
      <div class="labels mono" aria-hidden="true">{hlabels}</div>
    </div>
    <div class="facets">
      <div class="facet-words">
        <a class="facet" href="#repertoire">Repertoire <span class="v">all 21 tags</span></a>
        <a class="facet" href="#region">Region <span class="v">all {len(P['regions'])}</span></a>
        <a class="facet" href="#source">Source <span class="v">all {n_src}</span></a>
        <a class="facet {heard_cls}" href="#heard" role="switch" aria-checked="{'true' if heard else 'false'}"><span class="dot" aria-hidden="true">{'&#9679;' if heard else '&#9675;'}</span>Can be heard <span class="v">{heard_v}</span></a>
      </div>
      <div class="zoom mono"><span class="views"><a href="#map" aria-current="true">Map</a><a href="#list">List</a></span><span aria-label="Zoom the map" class="zw"><a href="#in">In</a><a href="#out">Out</a><a href="#reset">Reset</a></span></div>
    </div>
  </div>

  {drawer}
</section>
</main>

<footer class="foot">
  <svg class="staff-rule" viewBox="0 0 1000 22" preserveAspectRatio="none" aria-hidden="true">
    <path d="M0 1.5H992M0 6.5H992M0 11.5H992M0 16.5H992M0 21.5H992"/>
    <path class="db1" d="M993.5 1V22"/><path class="db2" d="M998 1V22"/>
  </svg>
  <div class="foot-cols">
    <div><h3>Sources and licences</h3><p>{n_src} source collections. {fmt(n_open)} pieces are open and can be heard and read here; {fmt(N - n_open)} are research-only, so their scores stay off the public site.</p></div>
    <div><h3>How it was made</h3><p>Placed by note descriptors (pitch classes, intervals, onsets, density), UMAP seed 20261124. Data build v1.4.2, 24 November 2026. No model output on this page.</p></div>
    <div><h3>The cutoff</h3><p>Nothing after 31 December 1909.</p><button class="mode" type="button">Light / Dark</button></div>
  </div>
</footer>
</body>
</html>
'''

open(os.path.join(OUT, 'index.html'), 'w').write(page('roll'))
open(os.path.join(OUT, 'restricted.html'), 'w').write(page('haydn'))
open(os.path.join(OUT, 'rings.html'), 'w').write(page('rings'))
print('written')

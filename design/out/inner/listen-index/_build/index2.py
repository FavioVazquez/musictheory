# Round 2 of the Listen index: the line carries real music. Run through build_all.py.
import json, re, glob, math

LINE = D + '/out/_b_c9bd54f/site/hero/public/data/line/'
GLY = {}
for _p in glob.glob(LINE + '*.json'):
    for k, dd in re.findall(r'<g id="(E[0-9A-F]{3})-[^"]*">\s*<path transform="scale\(1,-1\)" d="([^"]+)"', json.load(open(_p))['svg']):
        GLY[k] = dd

def piece(i):
    return json.load(open(LINE + f'{i}.json'))

KEYS = {'C': [], 'F': ['B'], 'Bb': ['B', 'E'], 'Eb': ['B', 'E', 'A'], 'Ab': ['B', 'E', 'A', 'D']}
LETTERS = 'CDEFGAB'
NATPC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
FLAT_Y = {'B': 34, 'E': 37, 'A': 33, 'D': 36}  # treble key-signature positions (diatonic numbers)

def spell(m, key):
    """(diatonic number, accidental glyph or None, letter, alteration) for midi m in a flat key."""
    flats = KEYS[key]
    pc = m % 12
    up = LETTERS[(LETTERS.index([l for l in LETTERS if NATPC[l] == (pc + 1) % 12][0]))] if (pc + 1) % 12 in NATPC.values() else None
    nat = [l for l in LETTERS if NATPC[l] == pc]
    if up and up in flats:  # a flat of the key
        L = up; octv = (m + 1) // 12 - 1; acc = None; alt = -1
    elif nat and nat[0] not in flats:
        L = nat[0]; octv = m // 12 - 1; acc = None; alt = 0
    elif nat:
        L = nat[0]; octv = m // 12 - 1; acc = 'E261'; alt = 0  # natural against the key
    else:
        L = [l for l in LETTERS if NATPC[l] == (pc - 1) % 12][0]; octv = (m - 1) // 12 - 1; acc = 'E262'; alt = 1
    return octv * 7 + LETTERS.index(L), acc, L, alt

def glyph(code, x, y, s, fill, extra=''):
    return f'<path d="{GLY[code]}" transform="translate({f(x)} {f(y)}) scale({s:.4f} {-s:.4f})" fill="{fill}"{extra}/>'

def snapq(q):
    vals = [4, 3, 2, 1.5, 1, 0.75, 0.5, 0.375, 0.25, 0.125]
    return min(vals, key=lambda v: abs(v - q))

class Staff:
    """One treble staff in band coordinates: bottom line at y0, gap g."""
    def __init__(self, y0=92, g=7):
        self.y0, self.g = y0, g
        self.s = g / 250.0
    def y(self, d):
        return self.y0 - (d - 30) * self.g / 2

def events(p, staves, t_end, top_only=False):
    """Group the chosen staves' notes by onset: [(t0, dur_ms, [midis])]."""
    on = {}
    for _, a, b, m, st in p['notes']:
        if st in staves and a < t_end:
            on.setdefault(a, []).append((m, b))
    out = []
    for a in sorted(on):
        ms = on[a]
        b = max(x[1] for x in ms)
        pitches = sorted(set(x[0] for x in ms))
        if top_only:
            pitches = [pitches[-1]]
        out.append((a, b - a, pitches))
    return out

def layout(evs, x0, x1, t_end, q_ms, rests=True):
    """Engraver's spacing: each slot gets a + b*sqrt(duration in quarters). Rests fill gaps of a beat or more."""
    items = []
    t = 0
    for a, dur, ps in evs:
        if rests and a - t >= q_ms * 0.9:
            items.append(('rest', t, a - t, None))
        items.append(('note', a, dur, ps))
        t = max(t, a + dur)
    if rests and t_end - t >= q_ms * 0.9:
        items.append(('rest', t, t_end - t, None))
    items.sort(key=lambda it: it[1])
    w = [6 + 9 * math.sqrt(max(0.125, snapq(it[2] / q_ms))) for it in items]
    k = (x1 - x0) / sum(w)
    xs, x = [], x0
    for wi in w:
        xs.append(x); x += wi * k
    return list(zip(items, xs)), k

def draw_rest(q, x, st, ink):
    q = snapq(q)
    if q >= 4:
        return glyph('E4E3', x, st.y(38), st.s, ink)
    if q >= 2:
        return glyph('E4E4', x, st.y(34), st.s, ink)
    return glyph('E4E5', x, st.y(34), st.s, ink)

def engrave(p, staves, t_end, w, era, mark_t=None, x_start=None, top_only=False, light_x=None):
    """Return (svg body, ring (x, y) or None). era: 1 lozenge, 2 copper, 3 clean, 4 litho, 5 roll."""
    st = Staff()
    key = p['key']
    q_ms = 60000.0 / p['qbpm']
    ink = {1: 'oklch(19% 0.015 60)', 2: 'oklch(22% 0.02 50)', 3: 'oklch(17% 0.01 260)', 4: 'oklch(20% 0.02 50)', 5: 'oklch(20% 0.02 160)'}[era]
    out = []
    lw = {1: 0.9, 2: 0.8, 3: 0.5, 4: 0.85, 5: 0.75}[era]
    # staff lines (world I: type pieces with a 1 px lighter join every three to four staff spaces)
    sx0 = 0 if era == 5 else 6
    staff_from = (light_x if era == 5 and light_x else sx0)
    for k in range(5):
        yy = st.y0 - k * st.g
        out.append(f'<line x1="{f(staff_from)}" x2="{f(w - 4)}" y1="{f(yy)}" y2="{f(yy)}" stroke="{ink}" stroke-width="{lw}" opacity="0.8"/>')
        if era == 1:
            x = 14 + (k * 7) % 11
            while x < w - 8:
                out.append(f'<rect x="{f(x)}" y="{f(yy - 0.8)}" width="1" height="1.6" fill="oklch(91% 0.03 82)" opacity="0.9"/>')
                x += 21 + ((k * 13 + int(x)) % 8)
    x = 9
    if era != 5:
        out.append(glyph('E050', x, st.y(32), st.s, ink))
        x += 22
        for i, L in enumerate(KEYS[key]):
            out.append(glyph('E260', x + i * 6, st.y(FLAT_Y[L]), st.s, ink))
        x += 6 * len(KEYS[key]) + 6
    if x_start is not None:
        x = x_start
    evs = events(p, staves, t_end, top_only)
    placed, k = layout(evs, x, w - 10, t_end, q_ms, rests=(era != 5))
    ring = None
    # bar lines (not in the part-books)
    if era in (2, 3, 4) or (era == 5):
        for _, mt in p['measures'][1:]:
            if mt >= t_end:
                break
            nxt = [xx for (it, xx) in placed if it[1] >= mt - 1]
            if nxt:
                bx = nxt[0] - 3.5
                if era == 5 and light_x and bx < light_x:
                    continue
                out.append(f'<line x1="{f(bx)}" x2="{f(bx)}" y1="{f(st.y0 - 4 * st.g)}" y2="{f(st.y0)}" stroke="{ink}" stroke-width="{lw + 0.1}"/>')
    for (kind, a, dur, ps), xx in placed:
        q = snapq(dur / q_ms)
        if kind == 'rest':
            if era == 1:  # a minim rest: a short stroke above the middle line
                out.append(f'<rect x="{f(xx + 2)}" y="{f(st.y(35) - 3.5)}" width="1.8" height="3.5" fill="{ink}"/>')
            else:
                out.append(draw_rest(dur / q_ms, xx, st, ink))
            continue
        sp = [spell(m, key) for m in ps]
        ds = [s_[0] for s_ in sp]
        hw = 8.3 * st.g / 7
        if era == 5 and light_x and xx < light_x:
            # behind the light: punched slots, one per pitch, the length of the note's space
            for d in ds:
                yy = st.y(d)
                ln = max(3.5, min(9, q * 10))
                out.append(f'<rect x="{f(xx)}" y="{f(yy - 1.5)}" width="{f(ln)}" height="3" rx="1" fill="oklch(26% 0.025 70)"/><rect x="{f(xx)}" y="{f(yy + 1.5)}" width="{f(ln)}" height="0.6" fill="oklch(96% 0.02 85)" opacity="0.8"/>')
            if mark_t is not None and abs(a - mark_t) < 2:
                ring = (xx + 3, (st.y(min(ds)) + st.y(max(ds))) / 2)
            continue
        # ledger lines
        for d in ds:
            for ld in list(range(40, d + 1, 2)) + list(range(28, d - 1, -2)):
                ly = st.y(ld)
                out.append(f'<line x1="{f(xx - 2.5)}" x2="{f(xx + hw + 2.5)}" y1="{f(ly)}" y2="{f(ly)}" stroke="{ink}" stroke-width="{lw}"/>')
        # accidentals
        for d, (dd, acc, L, alt) in zip(ds, sp):
            if acc:
                out.append(glyph(acc, xx - 7, st.y(d), st.s * 0.9, ink))
        up = (sum(ds) / len(ds)) < 34 and era != 5
        if era == 1:
            # lozenge heads: hollow for semibreve and minim, filled below; the minim gets a stem
            for d in ds:
                yy = st.y(d); cx = xx + 4
                fill = 'none' if q >= 2 else ink
                out.append(f'<path d="M{f(cx - 3.6)} {f(yy)} L{f(cx)} {f(yy - 3.3)} L{f(cx + 3.6)} {f(yy)} L{f(cx)} {f(yy + 3.3)} Z" fill="{fill}" stroke="{ink}" stroke-width="1.1"/>')
                if q < 4:
                    out.append(f'<line x1="{f(cx)}" x2="{f(cx)}" y1="{f(yy - 3.3)}" y2="{f(yy - 3.3 - 3 * st.g)}" stroke="{ink}" stroke-width="0.9"/>')
            if mark_t is not None and abs(a - mark_t) < 2:
                ring = (xx + 4, st.y(ds[0]))
            continue
        head = 'E0A2' if q >= 4 else ('E0A3' if q >= 2 else 'E0A4')
        for d in ds:
            out.append(glyph(head, xx, st.y(d), st.s, ink))
            if q in (3, 1.5, 0.75, 0.375):
                dy = st.y(d) - (st.g / 2 if d % 2 == 0 else 0)
                out.append(f'<circle cx="{f(xx + hw + 2.4)}" cy="{f(dy)}" r="0.95" fill="{ink}"/>')
        if q < 4:
            if up:
                sx = xx + hw - 0.45; ya = st.y(min(ds)); yb = st.y(max(ds)) - 3.5 * st.g
            else:
                sx = xx + 0.45; ya = st.y(max(ds)); yb = st.y(min(ds)) + 3.5 * st.g
            if era == 2:  # the burin: a stem that swells and tapers
                out.append(f'<path d="M{f(sx - 0.35)} {f(ya)} Q{f(sx - 0.75)} {f((ya + yb) / 2)} {f(sx)} {f(yb)} Q{f(sx + 0.75)} {f((ya + yb) / 2)} {f(sx + 0.35)} {f(ya)} Z" fill="{ink}"/>')
            else:
                out.append(f'<line x1="{f(sx)}" x2="{f(sx)}" y1="{f(ya)}" y2="{f(yb)}" stroke="{ink}" stroke-width="{0.5 if era == 3 else 0.85}"/>')
            fl = {0.75: ('E240', 'E241'), 0.5: ('E240', 'E241'), 0.375: ('E242', 'E243'), 0.25: ('E242', 'E243'), 0.125: ('E242', 'E243')}.get(q)
            if fl:
                g_ = fl[0] if up else fl[1]
                out.append(glyph(g_, sx - 0.4, yb, st.s, ink))
                if q == 0.125:  # a third flag for the thirty-second
                    out.append(glyph(g_, sx - 0.4, yb + (st.g * 0.75 if up else -st.g * 0.75), st.s, ink))
        if mark_t is not None and abs(a - mark_t) < 2:
            ring = (xx + hw / 2, (st.y(min(ds)) + st.y(max(ds))) / 2)
    return ''.join(out), ring

# ---- geometry (desktop strip, px at 1440; column 3 to the page edge = 1152)
DK = [(1590, 0), (1650, 160), (1750, 320), (1820, 480), (1880, 640), (1909, 940), (1930.7, 1152)]
DESK = {1: (0, 160), 2: (160, 320), 3: (320, 480), 4: (480, 640), 5: (640, 940), 6: (940, 1152)}
DW = 1152.0
BAND_TOP, BAND_H = 40, 176
PLATE_TOP, PLATE_H = 128, 140   # within the band; the plate hangs below it

def dpos(y):
    for (y0, p0), (y1, p1) in zip(DK, DK[1:]):
        if y0 <= y <= y1:
            return p0 + (y - y0) / (y1 - y0) * (p1 - p0)
    return DK[-1][1]

def dpc(y):
    return f(dpos(y) / DW * 100) + '%'

WORLD_PIECES = {
    1: dict(i=0, era=1, staves=[2], t_end=8470, title='Regnum mundi', who='Iacobus Gallus', year=1591,
            mark=0, note='The top of four voices, in lozenge heads; each voice had its own book.'),
    2: dict(i=3, era=2, staves=[1], t_end=7090, title='O Dulcissime', who='Philipp Friedrich Buchner', year=1656,
            mark=1636, note='Three voices enter lowest first; the top voice comes in last, here.'),
    3: dict(i=7, era=3, staves=[1], t_end=2222, title='A Favorite Glee', who='Thomas Arne', year=1778, mark=None, note=None),
    4: dict(i=9, era=4, staves=[1, 2], t_end=6875, title='Die Liebe des Nächsten', who='Ludwig van Beethoven', year=1827,
            mark=0, note='It opens on one seven-note chord, E-flat major, across both hands.'),
    5: dict(i=14, era=5, staves=[1], t_end=5625, title='Maple Leaf Rag', who='Scott Joplin', year=1899,
            mark=1406, note='This octave lands a sixteenth after the beat: “between the beats” (scene 1).'),
}

def check_marks():
    """The notes on the line are claims; check each against the data before it is printed."""
    p = piece(3)
    first = {}
    for _, a, b, m, s in p['notes']:
        first[s] = min(first.get(s, 1e9), a)
    order = sorted(first, key=lambda s: first[s])
    means = {s: sum(n[3] for n in p['notes'] if n[4] == s) / sum(1 for n in p['notes'] if n[4] == s) for s in first}
    assert order == sorted(first, key=lambda s: means[s]) and order[-1] == 1, (order, means)  # lowest enters first, top last
    p = piece(9)
    ch = sorted(n[3] for n in p['notes'] if n[1] == 0)
    assert len(ch) == 7 and set(m % 12 for m in ch) == {3, 7, 10}, ch  # E-flat, G, B-flat
    staves0 = set(n[4] for n in p['notes'] if n[1] == 0)
    assert len(staves0) >= 2, staves0
    p = piece(14)
    q = 60000 / p['qbpm']; bar1 = p['measures'][1][1]
    oc = sorted(n[3] for n in p['notes'] if n[1] == 1406 and n[4] == 1)
    assert oc[-1] - oc[0] == 12, oc
    assert abs((1406 - bar1) - (q + q / 4)) < 3, (1406 - bar1, q)  # a sixteenth after beat 2
    p = piece(0)
    assert len(set(n[4] for n in p['notes'])) == 4
    print('marks checked against the data')

def world_svg(n, mobile=False):
    cfg = WORLD_PIECES[n]
    p = piece(cfg['i'])
    a, b = DESK[n]
    w = b - a
    light = None
    extra = ''
    if n == 5:
        light = dpos(1902) - a
        # behind the light the line is already a roll: buff roll paper, no staff
        extra = (f'<rect x="0" y="48" width="{f(light)}" height="56" fill="url(#rollp)" opacity="0.9"/>'
                 f'<rect x="0" y="48" width="{f(light)}" height="0.8" fill="oklch(96% 0.02 85)"/><rect x="0" y="103.2" width="{f(light)}" height="0.8" fill="oklch(96% 0.02 85)"/>')
    body, ring = engrave(p, cfg['staves'], cfg['t_end'], w, cfg['era'], mark_t=cfg['mark'], x_start=(10 if n == 5 else None), top_only=False, light_x=light)
    rings = ''
    if ring:
        rings = f'<circle cx="{f(ring[0])}" cy="{f(ring[1])}" r="9" fill="none" stroke="oklch(20% 0.02 260)" stroke-width="0.8"/>'
    lightsvg = ''
    if n == 5:
        lightsvg = (f'<rect x="{f(light - 16)}" y="26" width="32" height="96" fill="url(#lift5)"/>'
                    f'<rect x="{f(light - 1)}" y="26" width="2" height="96" fill="oklch(99% 0.01 90)"/>')
    defs = ('<defs><pattern id="rollp" patternUnits="userSpaceOnUse" width="220" height="220"><image href="../../materials/pbr/roll-paper/albedo.jpg" width="220" height="220"/></pattern>'
            '<linearGradient id="lift5" x1="0" x2="1"><stop offset="0" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/><stop offset="0.45" stop-color="oklch(99% 0.01 90)" stop-opacity="0.5"/><stop offset="0.55" stop-color="oklch(99% 0.01 90)" stop-opacity="0.5"/><stop offset="1" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/></linearGradient></defs>') if n == 5 else ''
    label = f'The opening of {cfg["title"]}, {cfg["who"]}, {cfg["year"]}'
    return f'<svg class="inc" viewBox="0 36 {f(w)} 96" role="img" aria-label="{label}">{defs}{extra}{body}{lightsvg}{rings}</svg>'

INDEX_CSS2 = r'''
main { position: relative; }
.door { padding-top: 132px; }
.intro { align-items: end; }
.door-k { grid-column: 3 / 7; font-size: clamp(3.4rem, 1.4rem + 3.4vw, 5.2rem); line-height: 0.9; letter-spacing: -0.03em; }
.door-d { grid-column: 8 / 12; font-size: var(--text-lg); line-height: 1.45; color: var(--color-ink-2); max-width: 26rem; padding-bottom: 6px; }
.mono-l { font-family: var(--font-figure); font-size: 0.875rem; letter-spacing: 0.03em; line-height: 1.45; color: var(--color-ink-2); }

.index { margin-top: 104px; align-items: start; }
.rail { grid-column: 1 / 3; position: sticky; top: 96px; padding-top: 30px; }
.rail-k { text-transform: uppercase; letter-spacing: 0.08em; }
.rail ol { list-style: none; margin: 14px 0 0; padding: 0; }
.rail-n { display: inline-block; font-size: 4rem; line-height: 0.95; font-weight: 380; font-variation-settings: "opsz" 72; letter-spacing: -0.03em; text-decoration: none; padding-bottom: 6px; border-bottom: 1px solid currentColor; }
.rail-t { display: block; margin-top: 12px; font-size: var(--text-sm); line-height: 1.35; }
.rail-s { display: block; margin-top: 4px; }
.rail-more { margin-top: 26px; padding-top: 12px; border-top: 1px solid var(--color-rule); max-width: 11rem; }

.line { grid-column: 3 / -1; margin-right: calc(-1 * var(--gutter) - max(0px, (100vw - var(--container)) / 2)); position: relative; height: 640px; }
.tick { position: absolute; top: 0; left: var(--a); padding-left: 7px; line-height: 1; white-space: nowrap; }
.tick::before { content: ""; position: absolute; left: 0; top: 0; height: 40px; width: 1px; background: color-mix(in oklab, var(--color-ink) 35%, transparent); }
.tick.ch { color: var(--color-ink); }

.world { position: absolute; top: 40px; left: var(--a); width: calc(var(--b) - var(--a)); }
.band { position: relative; height: 176px; overflow: hidden; box-shadow: var(--shadow-sheet); }
.inc { position: absolute; left: 0; top: 40px; width: 100%; height: 96px; overflow: visible; }
.wname { position: absolute; left: 14px; top: 14px; right: 12px; line-height: 1.1; }
/* the captions read as one table: every column's blocks sit on the same rows */
.cap { margin-top: 22px; padding-right: 16px; display: grid; grid-template-columns: minmax(0, 1fr); grid-template-rows: var(--r-name) var(--r-years) var(--r-note) var(--r-hear) auto; }
.line { --r-name: 48px; --r-years: 30px; --r-note: 98px; --r-hear: 74px; }
@media (max-width: 1439px) { .line { --r-hear: 96px; --r-name: 72px; } .hear-l { white-space: normal; } }
.cap-n { font-size: var(--text-md); line-height: 1.25; display: block; }
.cap-d { display: block; }
.lean { margin: 0; position: relative; font-family: var(--font-body); font-style: italic; font-size: var(--text-sm); line-height: 1.35; letter-spacing: 0; color: var(--color-ink); }
.lean::before { content: ""; position: absolute; left: -19px; top: 0.22em; width: 14px; height: 14px; background: radial-gradient(circle, transparent 5.9px, var(--color-ink) 6.1px 6.8px, transparent 7px); }
.hear { display: grid; grid-template-columns: 26px 1fr; column-gap: 9px; row-gap: 3px; align-content: start; align-items: center; text-decoration: none; }
.hear svg { width: 26px; height: 26px; }
.hear-t { grid-column: 1 / -1; font-size: var(--text-sm); line-height: 1.3; color: var(--color-ink-2); }
.hear svg circle { fill: none; stroke: currentColor; stroke-width: 1; }
.hear svg path { stroke: currentColor; stroke-width: 1.4; stroke-linecap: round; }
.hear-l { white-space: nowrap; font-size: var(--text-sm); line-height: 1.2; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 0.2em; text-decoration-color: color-mix(in oklab, var(--color-accent) 70%, transparent); }
.prep { display: block; }
.prep-i { display: none; }

.w1 .band { background: url("../../materials/1/laid-paper/albedo.jpg") 0 0 / 520px, var(--era-paper); }
.w1 .wname { font-family: "EB Garamond", serif; font-size: 13px; letter-spacing: 0.16em; color: var(--era-ink); }
.w1 .wname i { margin-left: 6px; font-size: 14px; letter-spacing: 0.01em; color: color-mix(in oklab, var(--era-ink) 80%, transparent); }
.w2 .band { background: url("../../materials/2/plate-paper/albedo.jpg") 0 0 / 560px, var(--era-paper); }
.w2 .band::before { content: ""; position: absolute; inset: 8px 8px 10px 8px; background: oklch(20% 0.02 60 / 0.05); box-shadow: inset 1px 1px 0 oklch(20% 0.02 60 / 0.18), inset -1px -1px 0 oklch(99% 0.01 90 / 0.7), 1px 1px 0 oklch(99% 0.01 90 / 0.65), -1px -1px 0 oklch(20% 0.02 60 / 0.08); }
.w2 .wname { left: 18px; top: 16px; font-family: "IM Fell English", serif; font-size: 18px; color: var(--era-ink); }
.w3 .band { background: linear-gradient(oklch(96% 0.008 90 / 0.72), oklch(96% 0.008 90 / 0.72)), url("../../materials/3/wove-paper/albedo.jpg") 0 0 / 600px, var(--era-paper); }
.w3 .band::before { content: ""; position: absolute; inset: 7px; border: 0.5px solid color-mix(in oklab, var(--era-ink) 70%, transparent); }
.w3 .wname { left: 10px; right: 10px; top: 16px; text-align: center; font-family: "Bodoni Moda", serif; font-variation-settings: "opsz" 96; font-size: 15px; color: var(--era-ink); }
.w3 .fleuron { position: absolute; left: 0; right: 0; bottom: 18px; text-align: center; font-family: "Bodoni Moda", serif; font-size: 13px; color: var(--era-ink); }
.w4 .band { background: url("../../materials/4/tint-stone-edge/albedo.jpg") 38% 30% / 560px, var(--era-paper); }
.w4 .band::before { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 30%; background: var(--era-accent); opacity: 0.9; transform: translate(1.5px, 1px); -webkit-mask: url("../../materials/4/crayon-grain/ink.png") 30% 70% / 420px; -webkit-mask-source-type: luminance; mask: url("../../materials/4/crayon-grain/ink.png") 30% 70% / 420px luminance; }
.w4 .wname { font-family: "Abril Fatface", serif; font-size: 15px; color: var(--era-ink); text-shadow: 1.5px 1px 0 color-mix(in oklab, var(--era-accent) 45%, transparent); }
.w5 .band { background: url("../../materials/5/cover-paper/albedo.jpg") 0 0 / 640px, var(--era-paper); }
.w5 .band::before { content: ""; position: absolute; inset: 8px; border: 1.5px solid color-mix(in oklab, var(--era-accent) 85%, transparent); }
.w5 .wname { left: 20px; top: 18px; font-family: "Bigelow Rules", sans-serif; font-size: 22px; line-height: 1; color: var(--era-accent); letter-spacing: 0.01em; }
.w5 .cap { width: var(--capw); padding-right: 8px; }
.w6 .band { background: radial-gradient(1.2px 1.2px at 22% 30%, var(--sky-star) 50%, transparent 51%), radial-gradient(1px 1px at 61% 44%, var(--sky-star) 50%, transparent 51%), radial-gradient(1.4px 1.4px at 83% 62%, var(--sky-star) 50%, transparent 51%), radial-gradient(0.9px 0.9px at 92% 20%, var(--sky-star) 50%, transparent 51%), radial-gradient(1px 1px at 72% 86%, var(--sky-star) 50%, transparent 51%), var(--sky-ground); box-shadow: none; }
.w6 .wname { left: auto; right: 16px; top: 16px; text-align: right; font-family: var(--font-body); font-size: var(--text-sm); color: var(--sky-star); }
.w6 .wname span { display: block; margin-top: 4px; font-family: var(--font-figure); font-size: 0.875rem; color: color-mix(in oklab, var(--sky-star) 82%, transparent); }
.w6 .wname a { text-decoration-color: color-mix(in oklab, var(--sky-star) 50%, transparent); }

.plate { position: absolute; top: calc(40px + 128px); height: 140px; left: var(--a); width: calc(var(--b) - var(--a)); z-index: 4; transform: translateY(-6px); box-shadow: var(--shadow-lift), 0 1px 2px oklch(20% 0.02 160 / 0.25);
  display: grid; grid-template-columns: var(--cut) 1fr; text-decoration: none; color: var(--knock); overflow: hidden;
  background-color: var(--g); background-image: radial-gradient(var(--g2) 0.75px, transparent 1.15px), radial-gradient(var(--g2) 0.75px, transparent 1.15px); background-size: 4px 4px; background-position: 0 0, 2px 2px; }
.plate::before { content: ""; position: absolute; inset: 0; background: url("../../materials/5/cover-paper/albedo.jpg") 0 0 / 420px; mix-blend-mode: multiply; opacity: 0.55; pointer-events: none; }
.plate > * { position: relative; }
.pl-l { padding: 12px 0 0 14px; display: flex; flex-direction: column; }
.pl-r { padding: 52px 0 0 min(14px, 0.97vw); }
.pl-k { font-family: "Bigelow Rules", sans-serif; font-size: min(19px, 1.32vw); line-height: 1; letter-spacing: 0.02em; }
.pl-t { font-family: "Federant", serif; font-size: min(27px, 1.875vw); line-height: 0.98; margin-top: 12px; display: block;
  background: url("../../materials/5/cover-paper/albedo.jpg") 20% 30% / 300px; -webkit-background-clip: text; background-clip: text; color: transparent; }
.pl-r .pl-t { margin-top: 0; }
.pl-bar { display: none; }

.dbar { position: absolute; left: var(--bar); top: -40px; height: 360px; width: 9px; margin-left: -8px; z-index: 6; border-left: 1.5px solid var(--color-after); }
.dbar::after { content: ""; position: absolute; right: 0; top: 0; bottom: 0; width: 5px; background: var(--color-after); }
.dbar-k { position: absolute; right: calc(100% - var(--bar)); top: -34px; margin-right: 18px; color: var(--color-ink); white-space: nowrap; line-height: 1; }

.ch-cap { position: absolute; left: var(--a); right: calc(var(--gutter) + max(0px, (100vw - var(--container)) / 2)); top: 340px; }
.ch-k { color: var(--color-ink); text-transform: uppercase; letter-spacing: 0.08em; }
.ch-p { margin-top: 10px; font-size: var(--text-md); line-height: 1.5; max-width: 25rem; }
.ch-m { margin-top: 12px; }
.ch-m span { display: block; }
.ch-m span + span { margin-top: 2px; }
.ch-go { display: inline-block; margin-top: 14px; font-size: var(--text-md); text-decoration-color: color-mix(in oklab, var(--color-accent) 70%, transparent); }
.after-line { height: 96px; }

@media (max-width: 760px) {
  .door { padding-top: 84px; }
  .intro { display: block; }
  .door-k { font-size: 2.8rem; }
  .door-d { font-size: 1rem; margin-top: 12px; }
  .index { display: block; margin-top: 30px; }
  .rail, .tick, .dbar, .dbar-k { display: none; }
  .line { height: auto; margin-right: 0; display: flex; flex-direction: column; }
  .world { position: relative; top: auto; left: auto; width: auto; margin-right: calc(-1 * var(--gutter)); }
  .world + .world { margin-top: 26px; }
  .band { height: 150px; }
  .inc { top: 26px; left: auto; right: 4px; width: auto; height: 124px; aspect-ratio: var(--ar); }
  .w5 .inc { left: 0; right: 0; width: 100%; height: 116px; aspect-ratio: auto; top: 34px; }
  .wname { top: 12px; white-space: nowrap; }
  .w1 .wname i, .w3 .fleuron, .w4 .band::before { display: none; }
  .w2 .band::before { inset: 5px; }
  .w2 .wname { left: 14px; top: 12px; font-size: 16px; }
  .w3 .band::before { inset: 5px; }
  .w3 .wname { text-align: left; left: 14px; right: auto; font-size: 14px; }
  .w5 .wname { font-size: 19px; top: 14px; }
  .cap, .w5 .cap { width: auto; margin-top: 12px; padding-right: var(--gutter); display: grid; grid-template-columns: 1fr; grid-template-rows: none; }
  .lean { padding-left: 22px; }
  .lean::before { left: 0; }
  .lean-empty { display: none; }
  .cap-n { display: none; }
  .cap-d { margin-top: 0; }
  .prep-i { display: inline; }
  .cap-d .prep-i::before { content: " · "; }
  .prep { display: none; }
  .lean { margin-top: 8px; }
  .hear { margin-top: 10px; }
  .w6 { order: 3; }
  .plate { position: relative; top: auto; left: auto; width: auto; height: 236px; order: 2; margin: 26px 6px 0 18px; transform: none; grid-template-columns: 1fr; grid-template-rows: var(--mcut) 1fr; overflow: visible; }
  .plate::before { overflow: hidden; }
  .pl-r { padding: 16px 0 0 16px; }
  .pl-t { font-size: 40px; }
  .pl-k { font-size: 24px; }
  .pl-l { padding: 16px 0 0 16px; }
  .pl-bar { display: block; position: absolute; left: calc(-18px - var(--gutter)); right: calc(-6px - var(--gutter)); top: var(--mcut); height: 9px; margin-top: -5px; border-top: 1.5px solid var(--color-after); z-index: 3; }
  .pl-bar::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 5px; background: var(--color-after); }
  .world.w6 { margin-top: -64px; }
  .w6 .band { height: 128px; }
  .w6 .wname { top: auto; bottom: 14px; }
  .ch-cap { position: static; order: 4; margin-top: 30px; }
  .ch-p { max-width: none; }
  .after-line { height: 64px; }
  .world.w5 { order: 1; }
}
'''

HEAR_RING = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19"/><path d="M13 18.5v3M16.5 14v12M20 11v18M23.5 15.5v9M27 18v4"/></svg>'

def build_index2():
    check_marks()
    names = {
        1: 'PART-BOOKS<i>canto</i>',
        2: 'The Copper Plate',
        3: 'The Neoclassical Plate',
        4: 'The Lithographed Cover',
        5: 'The Ragtime Cover and the Roll',
    }
    ticks = [(1591, ''), (1650, ''), (1750, ''), (1820, ''), (1880, ''), (1895, ' ch'), (1917, ' ch')]
    tick_html = ''.join(f'<span class="tick mono-l{c}" style="--a:{dpc(y)}">{y}</span>' for y, c in ticks)
    bar = dpos(1909) / DW * 100
    a, b = dpos(1895), dpos(1917)
    cut = (dpos(1909) - a) / (b - a) * 100
    worlds = []
    for n in range(1, 7):
        A, B = DESK[n]
        st = f'--a:{f(A / DW * 100)}%;--b:{f(B / DW * 100)}%'
        if n == 6:
            worlds.append(f'<div class="world w6" data-era="6" style="{st}"><div class="band"><p class="wname">After 1909<span>in <a href="../experiment/">Experiment</a></span></p></div></div>')
            continue
        cfg = WORLD_PIECES[n]
        y0, y1 = [(w[2], w[3]) for w in WORLDS if w[0] == n][0]
        svg = world_svg(n)
        ar = f'{f(B - A)} / 96'
        lean = f'<p class="lean">{cfg["note"]}</p>' if cfg['note'] else '<span class="lean-empty" aria-hidden="true"></span>'
        prep = '' if n == 5 else '<span class="prep mono-l">chapter in preparation</span>'
        prep_i = '' if n == 5 else '<span class="prep-i">chapter in preparation</span>'
        extra = '<span class="fleuron" aria-hidden="true">&#x2766;</span>' if n == 3 else ''
        cap = (f'<div class="cap"><span class="cap-n">{WORLDS[n - 1][1]}</span><span class="cap-d mono-l">{y0} to {y1}{prep_i}</span>{lean}'
               f'<a class="hear" href="#">{HEAR_RING}<span class="hear-l">Hear the opening</span><span class="hear-t">{cfg["title"]}, {cfg["year"]}</span></a>{prep}</div>')
        p_style = f';--capw:{f((dpos(1895) - A) / (B - A) * 100)}%' if n == 5 else ''
        worlds.append(f'<div class="world w{n}" data-era="{n}" style="{st}{p_style};--ar:{ar}"><div class="band"><p class="wname">{names[n]}</p>{svg}{extra}</div>{cap}</div>')

    plate = f'''<a class="plate" data-era="5" href="../listen-chapter/" style="--a:{dpc(1895)};--b:{dpc(1917)};--cut:{f(cut)}%;--mcut:62%" aria-label="Chapter 11, From ragtime to jazz, 1895 to 1917">
      <span class="pl-l"><span class="pl-k">CHAPTER 11</span><span class="pl-t">FROM<br>RAGTIME</span></span>
      <span class="pl-r"><span class="pl-t">TO<br>JAZZ</span></span>
      <span class="pl-bar" aria-hidden="true"></span>
    </a>'''

    body = head('Listen · musictheory', '1591 to 1909', INDEX_CSS2) + f'''
<main id="main">
  <section class="door" aria-labelledby="listen-h">
    <div class="intro grid">
      <h1 class="door-k" id="listen-h">Listen</h1>
      <p class="door-d">A listening course through the music the model learned from, one stretch of the line at a time.</p>
    </div>
    <div class="index grid">
      <nav class="rail" aria-label="Chapters">
        <p class="rail-k mono-l">Chapters</p>
        <ol>
          <li><a class="rail-n" href="../listen-chapter/" aria-current="true">11</a><span class="rail-t">From ragtime to jazz</span><span class="rail-s mono-l">1895 to 1917</span></li>
        </ol>
        <p class="rail-more mono-l">The other chapters are in preparation.</p>
      </nav>
      <div class="line" style="--bar:{f(bar)}%">
        {tick_html}
        <span class="dbar-k mono-l">31 December 1909</span>
        {''.join(worlds)}
        {plate}
        <span class="dbar" aria-hidden="true"></span>
        <div class="ch-cap" style="--a:{dpc(1895)}">
          <p class="ch-k mono-l">Chapter 11</p>
          <p class="ch-p">Between 1899 and 1917 American popular music learned to rag, to sing the blues and to improvise together, and the music the world would call jazz came into being.</p>
          <p class="ch-m mono-l"><span>1895 to 1917</span><span>6 scenes · 4 recordings · 8 instruments</span></p>
          <a class="ch-go" href="../listen-chapter/">Open the chapter</a>
        </div>
      </div>
    </div>
  </section>
  <div class="after-line"></div>
</main>
''' + FOOT.format(src='Scores on the line: Polish music in Humdrum (CC BY 4.0), OpenScore Lieder (CC0), PDMX (CC BY 4.0); engraving glyphs from Verovio. Papers: Bibliothèque Sainte-Geneviève (PD), Rijksmuseum (CC0), Washington University (PDM), Library of Congress (no known restrictions).') + '</body>\n</html>\n'
    open(OUT_I, 'w').write(body)

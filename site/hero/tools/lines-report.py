"""Text against lines: reads a tools/lines.json capture (report.json, and each job's '-hid.png', the state with its
text hidden; '-txt.png', shown, tells which text is on screen at all) and fails every text box whose area, plus a
3 px margin, holds line pixels.

Line pixel: differs from the local background (a 21 px median of the same screenshot, so a 1-3 px stroke or a note
head vanishes from it while paper grain, plate tone and soft shading stay) by more than DIFF in any channel, and lies
on a straight run of at least RUN such pixels across or down (a rule, a staff line, a stem, a note head). Band
edge: the background itself spans more than BAND in luminance across the box (text half on one ground, half on another). Paper
fibres and grain are lower in contrast and shorter than that; the thresholds were set on the 2026-11-25 captures, where
every caption on a frame rule failed and plain paper passed.

  python3 -I tools/lines-report.py shots/lines [--json out.json]     exit 1 if any box fails
"""
import json
import sys
from pathlib import Path
# the modern-notation toggle's label in each language (src/i18n/*.json hero.modern_toggle), as the control names read
_T = {l: json.loads((Path(__file__).resolve().parents[1] / 'src' / 'i18n' / f'{l}.json').read_text())['strings'] for l in ('en', 'es')}
TOGGLE_NAMES = [t['hero.modern_toggle'] for t in _T.values()]
STEPPER_NAMES = [{t['samples.next_aria'], t['samples.prev_aria']} for t in _T.values()]   # the stepper in either language (2026-11-28: Spanish read as 'not tappable')
CUTOFF_NAMES = [t['gl.night.cutoff'].split('·')[0].strip().upper() for t in _T.values()]   # '31 DECEMBER 1909', '31 DE DICIEMBRE DE 1909'
AFTER_NAMES = [t['ribbon.after_1909'] for t in _T.values()]   # 'after 1909', 'tras 1909'

import numpy as np
from PIL import Image, ImageFilter

DIFF, RUN, MARGIN, CTX, BAND = 52, 9, 3, 12, 60


def runs(mask, axis):
    """Longest run of True along an axis, per row (axis=1) or column (axis=0)."""
    m = mask if axis == 1 else mask.T
    best = np.zeros(m.shape[0], dtype=int)
    cur = np.zeros(m.shape[0], dtype=int)
    for j in range(m.shape[1]):
        cur = np.where(m[:, j], cur + 1, 0)
        best = np.maximum(best, cur)
    return int(best.max()) if best.size else 0


def shown(txt, hid, box, dpr):
    """Whether the text is on screen at all: its box differs between the shot with text and the shot without (text
    behind an opaque layer, such as the sky's copy under the doors, does not)."""
    x0, y0, x1, y1 = [int(round(v * dpr)) for v in box]
    a = np.asarray(txt.crop((x0, y0, x1, y1)), dtype=np.int16); b = np.asarray(hid.crop((x0, y0, x1, y1)), dtype=np.int16)
    return a.size > 0 and int(np.abs(a - b).max()) > 40


def lum(rgb):
    """WCAG relative luminance of an sRGB colour (0-255)."""
    c = np.asarray(rgb, dtype=float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (np.maximum(la, lb) + 0.05) / (np.minimum(la, lb) + 0.05)


def _srgb_from_linear(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(c, 1 / 2.4) - 0.055) * 255


def css_rgba(s):
    """A computed CSS colour as (r, g, b, a), 0-255. Chrome reports colours defined in oklch as lab(); both, and
    oklab()/oklch(), are converted to sRGB (CSS Color 4: Lab is D50, adapted to sRGB's D65 by Bradford)."""
    import math, re as _re
    m = _re.match(r'(rgba?|lab|oklab|oklch)\(([^)]*)\)', (s or '').strip())
    if not m:
        return None
    parts = [x for x in _re.split(r'[ ,/]+', m.group(2).strip()) if x]
    num = lambda x, scale=1.0: float(x[:-1]) / 100 * scale if x.endswith('%') else float(x)
    a = num(parts[3]) if len(parts) > 3 else 1.0
    if m.group(1).startswith('rgb'):
        return (num(parts[0], 255), num(parts[1], 255), num(parts[2], 255), a)
    if m.group(1) == 'lab':
        L, A, B = num(parts[0], 100), num(parts[1], 125), num(parts[2], 125)
        fy = (L + 16) / 116; fx = fy + A / 500; fz = fy - B / 200
        f = lambda t: t ** 3 if t ** 3 > 216 / 24389 else (116 * t - 16) / (24389 / 27)
        X, Y, Z = 0.96422 * f(fx), 1.0 * (fy ** 3 if L > 8 else L / (24389 / 27)), 0.82521 * f(fz)
        M = np.array([[0.9555766, -0.0230393, 0.0631636], [-0.0282895, 1.0099416, 0.0210077], [0.0122982, -0.0204830, 1.3299098]])
        X, Y, Z = M @ np.array([X, Y, Z])
        lin = np.array([[3.2404542, -1.5371385, -0.4985314], [-0.9692660, 1.8760108, 0.0415560], [0.0556434, -0.2040259, 1.0572252]]) @ np.array([X, Y, Z])
        r, g, b = _srgb_from_linear(lin)
        return (float(r), float(g), float(b), a)
    L = num(parts[0], 1.0)
    if m.group(1) == 'oklch':
        C, h = num(parts[1], 0.4), math.radians(float(parts[2].replace('deg', '')))
        A, B = C * math.cos(h), C * math.sin(h)
    else:
        A, B = num(parts[1], 0.4), num(parts[2], 0.4)
    l_, m_, s_ = L + 0.3963377774 * A + 0.2158037573 * B, L - 0.1055613458 * A - 0.0638541728 * B, L - 0.0894841775 * A - 1.2914855480 * B
    l, mm, ss = l_ ** 3, m_ ** 3, s_ ** 3
    lin = np.array([4.0767416621 * l - 3.3077115913 * mm + 0.2309699292 * ss, -1.2684380046 * l + 2.6097574011 * mm - 0.3413193965 * ss, -0.0041960863 * l - 0.7034186147 * mm + 1.7076147010 * ss])
    r, g, b = _srgb_from_linear(lin)
    return (float(r), float(g), float(b), a)


def contrast_checks(lc, txt, hid):
    """Measured contrast (director, 2026-11-25, after design's QA of 0b9e3c6: HC4, HC5, HC10, HC12). Text: its colour,
    with its opacity, against the median of what is drawn under it (the shot with the text hidden), 4.5:1, or 3:1 at
    24 px and up (18.66 px bold). Non-text pieces that carry meaning (the ribbon's line, fill, dashes, bar and dot; the
    clef columns): their own pixels against the ground just below them (the clefs: against their paper), 3:1."""
    out, d = [], lc.get('dpr', 1)
    H = np.asarray(hid, dtype=np.int16); T = np.asarray(txt, dtype=np.int16)
    for b in lc.get('boxes', []):
        fg = css_rgba(b.get('fg'))
        if not fg:
            continue
        x0, y0, x1, y1 = [int(round(v * d)) for v in b['b']]
        reg = H[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
        if reg.size == 0:
            continue
        # each glyph-wide segment (the box's height) against its own ground: a label that crosses two grounds is judged
        # on each (HC10: '1697' half on the bar's cream column, half on the navy; the box's median was the cream)
        a = fg[3] * b.get('op', 1); big = b.get('fs', 16) >= 24 or (b.get('fs', 16) >= 18.66 and b.get('fw', 400) >= 700)
        need = 3.0 if big else 4.5
        Tr = T[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
        seg = max(4, y1 - y0); worst = None
        for sx in range(0, reg.shape[1], seg):
            part, tp = reg[:, sx:sx + seg].reshape(-1, 3), Tr[:, sx:sx + seg].reshape(-1, 3)
            if part.size == 0 or part.shape[0] < 0.3 * reg.shape[0] * seg or not (np.abs(tp - part).sum(axis=1) > 30).any():
                continue   # a sliver, or no glyph drawn there
            bg = np.median(part, axis=0); eff = np.array(fg[:3]) * a + bg * (1 - a); r = float(ratio(eff, bg))
            if worst is None or r < worst[0]:
                worst = (r, eff, bg)
        if worst and worst[0] < need:
            r, eff, bg = worst
            out.append(f"CONTRAST {b['t'][:30]!r} {r:.2f}:1 (needs {need}:1): {tuple(int(v) for v in eff)} on {tuple(int(v) for v in bg)}")
    for n in lc.get('nontext', []):
        x0, y0, x1, y1 = [int(round(v * d)) for v in n['b']]
        if x1 - x0 < 2 or y1 <= y0:
            continue
        if n['kind'] in ('clef column', 'nav sound icon'):   # its ink against its own ground (the icon: design's a71a4d7 gate, 4a, 3:1 at every edge rest)
            own = T[y0:y1, x0:x1].reshape(-1, 3); bg = np.median(own, axis=0)
            r = float(np.percentile(ratio(own.astype(float), bg), 97))
            if r < 3.0:
                out.append(f"NONTEXT {n['kind']} at {n['b']} {r:.2f}:1 against its ground (needs 3:1)")
            continue
        # a ribbon piece crosses several grounds (the cream, the green, the night): each 24 px of it against the ground just below it;
        # the line and fill leave out the columns under the dot and the bar, drawn over them with checks of their own (the fill's
        # last 3 px under the dot's light ring read as a light fill on the paper, 1280 at 1668 and 1697; the bar's foot below
        # the line read as its ground, 1440 sample-05)
        under = [(int(round(m['b'][0] * d)) - 1, int(round(m['b'][2] * d)) + 1) for m in lc.get('nontext', []) if m['kind'] in ('ribbon dot', 'ribbon bar')] if n['kind'] in ('ribbon line', 'ribbon fill') else []
        worst = None
        for sx in range(x0, x1, int(24 * d)):
            ex = min(x1, sx + int(24 * d))
            cols = [c for c in range(sx, ex) if not any(a0 <= c < a1 for a0, a1 in under)]
            if len(cols) < 2:
                continue
            own = T[y0:max(y0 + 1, y1)][:, cols].reshape(-1, 3)
            ring = T[min(T.shape[0] - 1, y1 + int(2 * d)):min(T.shape[0], y1 + int(6 * d))][:, cols].reshape(-1, 3)
            if own.size == 0 or ring.size == 0:
                continue
            bg = np.median(ring, axis=0)
            r = float(np.percentile(ratio(own.astype(float), bg), 90))
            if worst is None or r < worst[0]:
                worst = (r, round(sx / d), tuple(int(v) for v in bg))
        if worst and worst[0] < 3.0:
            out.append(f"NONTEXT {n['kind']} {worst[0]:.2f}:1 at x {worst[1]} against {worst[2]} (needs 3:1)")
    for t in lc.get('glHits', []):
        out.append(f'GL-OVERLAP {t}' if 'drawn text on drawn text' in t else f'TORN drawn text under the strip edge: {t}')
    for t in lc.get('cardHits', []):
        out.append(f'CARD {t}')
    for t in lc.get('clampHits', []):
        out.append(f'CLAMP {t}')
    for t in lc.get('doorCut', []):
        out.append(f'DOOR-CUT {t}')
    # pixels: a night line (white on the navy) whose box is more than 45% bright paper runs under the strip (design QA HC2)
    for q in lc.get('nightBoxes', []):   # a night line that starts with a separator (design, 2026-11-28: '· NO ELEGIDO POR SU CALIDAD' at 390)
        if str(q[4]).lstrip().startswith('·'):
            out.append(f'NIGHT-DOT night line "{q[4]}" starts with a separator')
    for q in lc.get('nightBoxes', []):
        x0, y0, x1, y1 = [int(round(v * d)) for v in q[:4]]
        reg = np.asarray(hid.convert('L'), dtype=np.int16)[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
        if reg.size and (reg > 170).mean() > 0.45:   # white strokes alone fill a quarter to a third of a line box
            out.append(f'TORN night line "{q[4]}" is {round(100 * (reg > 170).mean())}% bright paper (under the strip edge)')
    return out


def state_checks(job, lc, txt):
    """What a state must show (design QA HC9): every sample state its night heading; every scroll stop a strip with
    notes on it (design's rule: under 0.2% ink, pixels more than 30 levels from the strip's median, is empty)."""
    out = []
    # every sample state, and any state with the card on: the night's heading whole, or the card's own (director, 2026-11-25)
    # the heading is drawn whenever the renderer has both the night and its title over 0.5, as the sky comes in too (2026-11-28,
    # 1280 x 720 stop-032: stars behind the line, the heading on screen, glNight empty because it is listed only for skyK 0)
    ntd = (lc.get('dbg') or {}).get('night') or {}
    drawn = (ntd.get('nt') or 0) > 0.5 and (ntd.get('night') or 0) > 0.5
    if ('-dsample-' in job or '-after-' in job or lc.get('cardOn')) and 'glNight' in lc and lc['glNight'] == 0 and not drawn and not lc.get('cardHead'):
        out.append('HEADING the sample card has no heading: the night\'s "What the model wrote" is not on screen and the card\'s own line is off')
    # the night's whole block while the model's music is on screen and the stage is up (design gate of 4904c9f, HE1: at 390
    # it never showed); a scroll back of 20-60 px may trade it for the card's own line (bde22ec's drift)
    # read from the capture: every line of the block (heading, 'it heard nothing written after 1909', the cutoff, the
    # provenance) has its letters on screen, brighter than the night round it (director, 2026-11-26). Only while the bar
    # stands more than 24 px into the screen, beside the card, may the card's own line stand in (a 20 px scroll back puts it
    # 51 px in at 390; at the landing it is 7 px in or less). Older captures: the bar is where the block was pushed to
    nt = (lc.get('dbg') or {}).get('night')
    if nt:
        bS = nt.get('barS')
        if bS is None:
            x0b = min([q[0] for q in nt.get('boxes') or []] or [0]); bS = x0b - 46 if x0b > (22 if lc.get('W', 1440) <= 760 else lc.get('W', 1440) * 0.32) + 0.5 else -1e9
        nt['near'] = bS > 24
    if nt and nt['modelOn'] and nt['night'] > 0.5 and lc.get('stage', {}).get('gl', 1) > 0.5 and not (nt['near'] and lc.get('cardHead')):
        dd = lc.get('dpr', 1); A = np.asarray(txt.convert('L'), dtype=np.int16); gone = []
        for q in nt.get('boxes') or []:
            x0, y0, x1, y1 = [int(round(v * dd)) for v in q[:4]]
            reg = A[max(0, y0 - 1):max(0, y1 + 1), max(0, x0):max(0, min(A.shape[1], x1))]
            if reg.size == 0 or x1 > A.shape[1] + 2 * dd or (reg > np.median(A[max(0, y0 - 8 * dd):max(1, y0 - 2 * dd), max(0, x0):max(1, x1)]) + 60).mean() < 0.03:
                gone.append(q[4])
        if nt['nt'] < 0.9 or not nt.get('boxes') or gone:
            out.append(f"NIGHT-BLOCK the model's music is on screen without the night's whole block: fade {nt['nt']}, lines not drawn {gone or 'all' if not nt.get('boxes') else gone}")
        # the cutoff stated on the night itself, whether or not the bar is on screen (director, 2026-11-26: on phones the
        # sample states park the bar off the left edge)
        cut = [q for q in nt.get('boxes') or [] if any(c in str(q[4]).upper() for c in CUTOFF_NAMES)]   # in either language (2026-11-28: every Spanish night read as having no cutoff)
        if nt.get('boxes') and (not cut or any(q[4] in gone for q in cut)):
            out.append("NIGHT-BLOCK the cutoff line ('31 December 1909') is not drawn on the night")
    b = lc.get('glBand'); d = lc.get('dpr', 1)
    if '-stop-' in job and b and lc.get('stage', {}).get('gl', 1) > 0.5 and not lc.get('stage', {}).get('skyward'):
        a = np.asarray(txt.convert('L'), dtype=np.int16)
        y0, y1 = int((b[0] + 18) * d), int((b[1] - 18) * d)
        if 0 <= y0 < y1 <= a.shape[0] and y1 - y0 > 30:
            crop = a[y0:y1]
            ink = float((np.abs(crop - np.median(crop)) > 30).mean())
            if ink < 0.002:
                out.append(f'STRIP-EMPTY the strip between y {round(b[0])} and {round(b[1])} holds {100 * ink:.2f}% ink (a blank strip)')
            # and the strip's width: a strip that is bare paper over most of the screen still holds a few per cent of ink in
            # its last staff lines (design QA HC9c, 390 stop-008 on 0b9e3c6: 2.9% ink, 23% of the width), so the share of
            # columns with any ink is held to half the screen
            cols = (np.abs(crop - np.median(crop)) > 30).mean(axis=0) > 0.004
            if cols.mean() < 0.5:
                out.append(f'STRIP-EMPTY the strip between y {round(b[0])} and {round(b[1])} has ink across {100 * cols.mean():.0f}% of the width (bare paper over the rest)')
    return out


def page_checks(job, lc, txt, hid):
    """The checks on the page as a whole (director, 2026-11-25, after design's QA of e59eb12): a stale stage during the
    sky's transition, a share-alike credit printed twice, an empty band on screen, door pictures that miss their
    subject. Returns a list of failure strings."""
    out, d = [], lc.get('dpr', 1)
    st = lc.get('stage') or {}
    for k in ('gl', 'dom'):
        v = st.get(k)
        if v is not None and st.get('skyward') and 0.03 < v < 0.95:
            out.append(f'STALE the stage layer {k} at opacity {v} during the sky (a half-faded strip)')
    if '-after-' in job and 'tappable' in lc and not any(names <= set(lc['tappable']) for names in STEPPER_NAMES):
        out.append('STEPPER the model is on screen but Next/Previous sample are not both visible and tappable (design QA HB1)')
    # the modern-notation toggle: a visible, tappable control in worlds I and II (the years 1591 to 1750), and out of
    # the page elsewhere (design QA M5)
    import re as _re
    m = _re.search(r'-(\d{4})$', job)
    if m and 'tappable' in lc:
        has = any(any(n in t for n in TOGGLE_NAMES) for t in lc['tappable'])   # in either language (2026-11-28: the Spanish label failed this as 'not tappable')
        if int(m.group(1)) <= 1750 and not has:
            out.append('TOGGLE "Read in modern notation" is not a tappable control in a world I-II state')
        if int(m.group(1)) > 1750 and has:
            out.append('TOGGLE "Read in modern notation" is offered where it changes nothing')
    for t in lc.get('blocked', []):
        out.append(f'BLOCKED a visible control does not take a tap: {t}')
    for t in lc.get('shapeHits', []):
        out.append(f'SHAPE text on the timeline histogram: {t!r}')
    if lc.get('credits', 0) > 1:
        out.append(f"CREDIT a share-alike credit printed {lc['credits']} times on one screen")
    # an empty band: the longest run of rows between the bar and the timeline with nothing on them (row spread under 4)
    a = np.asarray(txt.convert('L'), dtype=np.int16)
    t0, t1 = int(lc.get('band', [0, a.shape[0]])[0] * d) + 2, int(lc.get('band', [0, a.shape[0]])[1] * d) - 2
    if t1 - t0 > 40:
        flat = (a[t0:t1].max(axis=1) - a[t0:t1].min(axis=1)) < 4
        run = best = 0
        for f in flat:
            run = run + 1 if f else 0; best = max(best, run)
        if best > 0.34 * a.shape[0]:
            out.append(f'EMPTY a band of {round(best / d)} px with nothing on it ({round(100 * best / a.shape[0])}% of the screen)')
    # the doors' pictures
    rgb = np.asarray(txt.convert('RGB'), dtype=np.int16)
    for p in lc.get('doors', []):
        x0, y0, x1, y1 = [int(round(v * d)) for v in p['b']]
        if x0 < 0 or y0 < 0 or x1 > rgb.shape[1] or y1 > rgb.shape[0] or x1 - x0 < 40 or y1 - y0 < 40:
            continue   # only a picture wholly on screen is judged
        crop = rgb[y0:y1, x0:x1]; L = crop.mean(axis=2)
        if p['door'] == 'explore':   # the map: its stars spread over most of the picture
            # the whole map is fitted into the card, so it fills the card along one side (0.75) and at least 0.45 of the other:
            # on a phone's card (354x221) it is 0.55-0.60 wide and 0.83-0.85 tall, on desktop 0.95 wide and 0.63 tall. Until
            # 2026-11-27 the width alone had to reach 0.6, which a phone's card met only when the nav's light type lay inside
            # its box (390 stop-035 on b4e82a8: 0.98 wide); 0db9761's longer line put it wholly on screen at stop-036 (0.55)
            ys, xs = np.nonzero(L > 120)
            sx, sy = ((xs.max() - xs.min()) / L.shape[1], (ys.max() - ys.min()) / L.shape[0]) if len(xs) else (0, 0)
            if len(xs) < 0.004 * L.size or max(sx, sy) < 0.75 or min(sx, sy) < 0.45:
                out.append(f"DOOR explore's picture does not show the map ({len(xs)} bright px)")
        else:   # a staff: nothing but staff lines may reach the right edge (no glyph or beam cut through)
            ink = L < (L.max() - 60)
            rows = ink.mean(axis=1) > 0.55   # the staff lines
            edge = ink[:, -int(round(8 * d)):-int(round(2 * d))][~rows]   # the card's 2 px border is left out (4 device px at DPR 2)
            if edge.sum() > 6:
                out.append(f"DOOR {p['door']}'s picture cuts a glyph at its right edge ({int(edge.sum())} px)")
            # and the score fills its card: no side of it left blank (design QA HC6: the right quarter of the Listen card)
            cols = np.nonzero(ink.mean(axis=0) > 0.01)[0]
            if cols.size:
                lb, rb = cols.min() / ink.shape[1], 1 - (cols.max() + 1) / ink.shape[1]
                if max(lb, rb) > 0.16:
                    out.append(f"DOOR {p['door']}'s picture leaves {round(100 * max(lb, rb))}% of its {'left' if lb > rb else 'right'} side blank")
    return out


def hd_checks(job, lc, txt, hid):
    """Design's gate of 6c0e1f0 (2026-11-25), HD2-HD5, from the page's geometry (lc['dbg'], ?debug) and the capture's
    pixels (the shot with text hidden, so only what is drawn counts)."""
    out, d, g = [], lc.get('dpr', 1), lc.get('dbg') or {}
    L = lum(np.asarray(hid, dtype=float))
    # SLIVER (design gate of d00e45a; director, 2026-11-26): on a phone no sliver of the 1909 double bar's vermilion rule
    # stands at the left edge: a run of vermilion columns from x 0, under 8 px wide, over half the screen's height between
    # the bars, fails (the sample states parked the bar at -11 px, leaving 4.5 px of its thick rule and the night's tear)
    if lc.get('W', 1440) <= 760:
        R = np.asarray(hid.convert('RGB'), dtype=np.int16)[int(90 * d):int((lc.get('H', 844) - 70) * d), :int(12 * d)]
        red = (np.abs(R[..., 0] - 204) < 34) & (np.abs(R[..., 1] - 55) < 34) & (np.abs(R[..., 2] - 25) < 34)
        cols = red.mean(axis=0) >= 0.5 if R.size else np.zeros(0, bool)
        run = int(np.argmin(cols)) if cols.size and not cols.all() else int(cols.size)
        if cols.size and cols[0] and run < 8 * d:
            out.append(f"SLIVER a {run / d:.1f} px sliver of the double bar's vermilion rule stands at the left edge (x 0-{run / d:.1f}, {red[:, 0].mean() * 100:.0f}% of the height)")
    def crop(b, pad=0):
        x0, y0, x1, y1 = [int(round(v * d)) for v in (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad)]
        return L[max(0, y0):max(0, y1), max(0, x0):max(0, x1)], (x0, y0, x1, y1)
    # CARD-TORN (HD2): the card sits wholly on the night. Under its see-through fill the strip's paper reads far lighter
    # than the navy: any row band of 3 px in its box whose median is 2x the luminance of the card's own lower half fails
    if g.get('card'):
        c, _ = crop([g['card'][0] + 10, g['card'][1] + 1, g['card'][2] - 10, g['card'][3] - 1])
        if c.shape[0] > 12 and c.shape[1] > 20:
            rows = np.median(c, axis=1); base = float(np.median(rows[len(rows) // 2:]))
            sm = np.convolve(rows, np.ones(3) / 3, mode='valid')
            over = np.nonzero(sm > 2 * base + 0.01)[0]
            if over.size:
                out.append(f"CARD-TORN the sample card at y {g['card'][1]:.0f}-{g['card'][3]:.0f} lies over the strip's paper for {round(over.size / d)} px of its height (rows from y {g['card'][1] + over.min() / d:.0f}; luminance {float(sm.max()):.3f} against its own {base:.3f})")
            # and nothing runs down behind it (the double bar's red lines at a 20 px drift, the brass bar): a column whose
            # median colour stands 30 levels off the card's own
            C = np.asarray(hid, dtype=np.int16)[int(round((g['card'][1] + 1) * d)):int(round((g['card'][3] - 1) * d)), int(round((g['card'][0] + 10) * d)):int(round((g['card'][2] - 10) * d))]
            if C.size:
                C = C.astype(float); cy0, cx0 = (g['card'][1] + 1) * d, (g['card'][0] + 10) * d
                for q in g.get('cardBtns', []):   # the card's own buttons (a hovered one is filled) are not what runs behind it
                    C[max(0, int(q[1] * d - cy0) - 2):max(0, int(q[3] * d - cy0) + 2), max(0, int(q[0] * d - cx0) - 2):max(0, int(q[2] * d - cx0) + 2)] = np.nan
                cm = np.nanmedian(C, axis=0); cm = np.where(np.isnan(cm), np.nanmedian(cm, axis=0), cm); own = np.median(cm, axis=0); off = np.abs(cm - own).max(axis=1) > 30
                if off.sum() >= 2:
                    xs = np.nonzero(off)[0]
                    out.append(f"CARD-TORN something runs behind the sample card: {round(off.sum() / d)} px of columns (x {g['card'][0] + 10 + xs.min() / d:.0f}-{g['card'][0] + 10 + xs.max() / d:.0f}) stand off its fill {tuple(int(v) for v in own)}")
    # CLEF-EDGE (HD3): where the current piece's clefs are on screen at the strip's left edge (its own start, or the
    # column that keeps them), each staff's clef zone holds ink at 3:1 against its paper (darkest 2% against the 90th
    # percentile). The left edge's fade put them at about 1.1:1 on 6c0e1f0.
    z = g.get('clefZone')
    if z:
        worst = None
        for (t, b) in (z.get('staves') or [[z['b'][1], z['b'][3]]]):
            c, _ = crop([z['b'][0], t - 4, z['b'][2], b + 4])
            if c.size < 50:
                continue
            paper, ink = float(np.percentile(c, 90)), float(np.percentile(c, 2))
            r = (paper + 0.05) / (ink + 0.05)
            worst = r if worst is None else min(worst, r)
        if worst is not None and worst < 3.0:
            out.append(f"CLEF-EDGE the clefs at the strip's left edge (x {z['b'][0]:.0f}-{z['b'][2]:.0f}, the piece starts at x {z['sx']}) read at {worst:.2f}:1 against their paper (needs 3:1)")
    # NOTE-INK (HD4): world II's noteheads ahead of the light, 3:1 against the paper around them (the head's 10th
    # percentile, staff-line rows left out but for the head's own rim on them, against the 90th percentile of a box 10 px
    # wider)
    def head_ratio(b):
        c, (x0, y0, x1, y1) = crop(b)
        if c.shape[0] < 3 or c.shape[1] < 3:
            return None
        ring, _ = crop(b, 10)
        paper = float(np.percentile(ring, 90))
        # a staff-line row is dark over most of a flanking window on both sides (3-24 px out); one column 8 px out on each
        # side (until 2026-11-26) also took the shaded rims of a beamed run's neighbouring heads at the same pitch for a
        # line, and so dropped the head's own shaded rim (164a76f's suite: 1.45-2.57:1 on heads that read 3:1 and more)
        wl = L[:, max(0, x0 - int(24 * d)):max(0, x0 - int(3 * d))]
        wr = L[:, min(L.shape[1], x1 + int(3 * d)):min(L.shape[1], x1 + int(24 * d))]
        def line_row(y):
            return all(w.shape[1] >= 4 and float(np.mean(w[y] < 0.8 * paper)) >= 0.6 for w in (wl, wr))
        on_line = np.array([line_row(y0 + i) for i in range(c.shape[0])], dtype=bool)
        if int((~on_line).sum()) < 2:
            return None
        # the head's own rim on a staff line's row (director's ruling, 2026-11-27): under the "Paper, darker edges" look a
        # head is an opaque light disc with a dark shaded rim at its lower left, and a head resting on a line has that rim
        # on the line's row, as dark as the line (0.18-0.19 on 060f954), so dropping the whole row left only the disc
        # (1.13-1.68:1 on heads that read 2.8:1 with the row: 1280/1440 #at=1697, 1280/1920 #at=1668). On a line's row
        # the pixels kept are the dark ones inside the head's ellipse that join, through dark pixels inside it, a dark
        # pixel of the head's own on a row off the line: the rim's crescent runs on above or below the line, the line
        # itself is hidden under the disc, and a ghost head (no rim off the line) keeps nothing of the line.
        h, w = c.shape
        yy, xx = np.mgrid[0:h, 0:w]
        ell = ((xx + 0.5 - w / 2) / (w / 2)) ** 2 + ((yy + 0.5 - h / 2) / (h / 2)) ** 2 <= 1.0
        dark = c < 0.8 * paper
        rim = dark & ell & ~on_line[:, None]
        grow = dark & ell
        while True:
            p = np.pad(rim, 1)
            nxt = grow & (p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[:-2, :-2] | p[:-2, 2:] | p[2:, :-2] | p[2:, 2:])
            if (nxt == rim).all():
                break
            rim = nxt
        px = np.concatenate([c[~on_line].ravel(), c[on_line[:, None] & rim]])
        ink = float(np.percentile(px, 10))
        return (paper + 0.05) / (ink + 0.05)
    for kind, key in (('ahead of', 'notesAhead'), ('behind', 'notesBehind')):
        rs = [r for r in (head_ratio(b) for b in g.get(key, [])) if r is not None]
        # the bar (director's ruling, 2026-11-26, under the owner's HD4 look "Paper, darker edges"): the median at 3:1 per
        # state is the hard rule (WCAG's non-text contrast bar; lowest median over 95d53b1's 28 states with heads ahead 3.11).
        # The per-head floor is a regression guard at 1.75, not a contrast bar: under this look open half-note heads are thin
        # raised rings (2.2-2.4 at 1280 #at=1750) and a head sitting on a staff line has its shaded rim on the line's row,
        # which is left out above (1.81 at 1920 #at=1668); a head that goes ghost (bde22ec 390 stop-006: 1.07) still fails it.
        # bde22ec's faint paper fails the median in both widths (2.21 at 1440 #at=1656, 1.42 at 390 stop-006).
        FLOOR = 1.75
        if rs and kind == 'ahead of' and (np.median(rs) < 3.0 or min(rs) < FLOOR):
            low = [r for r in rs if r < 3.0]
            out.append(f"NOTE-INK world II noteheads {kind} the light: median {np.median(rs):.2f}:1 (needs 3:1), lowest {min(rs):.2f}:1 (guard {FLOOR}:1); {len(low)} of {len(rs)} under 3:1")
        if rs:
            lc.setdefault('_noteInk', {})[key] = [round(float(np.median(rs)), 2), round(float(min(rs)), 2), len(rs)]
    # CAP-CLEF (HD5): no text under a clef column's paper (its last 12 px are the feather into the strip)
    for n in lc.get('nontext', []):
        if n['kind'] != 'clef column':
            continue
        cb = [n['b'][0], n['b'][1], n['b'][2] - 12, n['b'][3]]
        for b in lc.get('boxes', []):
            q = b['b']
            if q[0] < cb[2] - 1 and q[2] > cb[0] + 1 and q[1] < cb[3] - 1 and q[3] > cb[1] + 1:
                out.append(f"CAP-CLEF {b['t'][:40]!r} starts under the clef column's paper (text x {q[0]:.0f}-{q[2]:.0f}, column to x {cb[2]:.0f})")
    # EDGE (director's ruling, 2026-11-27, after 1440 stop-023, where world V's green edge ran through the sound's label and
    # 'after 1909'): in the edge-after / edge-sound states (tools/states.mjs) the edge is across the control's middle.
    # At a width where the edge never rests across the control (it rests at W/2 + the last world-IV piece's width/2 + 48)
    # nothing is checked; the json's 'edge' says where it rests. EDGE-SOUND the sound control gives way: it is not on
    # screen while the edge is across it. EDGE-TAP 'after 1909' stays and takes a tap at its middle. EDGE-READ its ink
    # reads 4.5:1 against both the darkest and the lightest of the ground under its text (the 5th and 95th percentiles,
    # 1 px out; the shot with text hidden), so neither the paper nor the green under it may be the wrong one.
    # DASH-V (design's gate of a71a4d7, 2026-11-28): the ribbon's dashes keep their whole span on the green, and stop
    # short of world V's rim (4 px or more on the paper side) only while the rim is inside that span
    ds = lc.get('dash')
    if ds and ds.get('rise', 0) > 0.01 and ds['track'] - ds['l'] > 8:
        if ds['le'] < ds['l'] - 4 and ds['r'] < ds['track'] - 2:
            out.append(f"DASH-V the ribbon's dashes end at x {ds['r']:.0f}, not the track's end ({ds['track']:.0f}), while world V's green (from x {ds['le']}) is under all of them: on the green they are gone")
        elif ds['l'] <= ds['le'] <= ds['track'] and ds['r'] > ds['le'] - 4 + 0.5:
            out.append(f"DASH-V the ribbon's dashes run to x {ds['r']:.0f}, onto world V's rim at x {ds['le']} (they stop 4 px short of it)")
    if '-edge-' in job:
        e = lc.get('edge')
        if not e:
            out.append("EDGE the state never reached world V's edge (no window.__edge)")
            return out
        if e.get('rise', 0) <= 0.01:   # a71a4d7's suite: the edge's position with no green drawn tests nothing (tools/states.mjs)
            out.append(f"EDGE the state rests where world V's green is not drawn (rise {e.get('rise')}): nothing crosses the control")
            return out
        bx = e['box']
        lc.setdefault('_edge', {})['at'] = [e['le'], bx[0], bx[2]]
        if not bx[0] - 4 <= e['le'] <= bx[2] + 4:
            return out   # at this width the edge never rests across this control (the report's json keeps where it rests)
        lc['_edge']['across'] = True
        if e['sel'] == '#sound':
            if lc.get('soundShown'):
                out.append(f"EDGE-SOUND the sound control stays on screen while world V's edge (x {e['le']}) passes under it (x {bx[0]}-{bx[2]}): it gives way")
        else:
            t = lc.get('edgeTap')
            if not t or not t['hit'] or t['pe'] == 'none':
                out.append(f"EDGE-TAP 'after 1909' takes no tap at its middle while world V's edge passes under it ({t and ('pointer-events ' + t['pe'] if t['pe'] == 'none' else 'covered')})")
            fg = css_rgba(t and t['color'])
            if t and fg and fg[3] > 0:
                c, _ = crop([b['b'] for b in lc.get('boxes', []) if b['t'].strip() in AFTER_NAMES][0] if any(b['t'].strip() in AFTER_NAMES for b in lc.get('boxes', [])) else t['box'], 1)   # the text's own box (the button's runs up over the ribbon's line)
                if c.size:
                    ink = float(lum(np.array(fg[:3], dtype=float)))
                    rs = [(max(ink, g) + 0.05) / (min(ink, g) + 0.05) for g in (float(np.percentile(c, 5)), float(np.percentile(c, 95)))]
                    lc.setdefault('_edge', {})['after'] = [round(r, 2) for r in rs]
                    if min(rs) < 4.5:
                        out.append(f"EDGE-READ 'after 1909' reads {rs[0]:.2f}:1 on the darkest of its ground and {rs[1]:.2f}:1 on the lightest while world V's edge passes under it (needs 4.5:1 on both)")
    return out


def check_box(img, box, dpr, own=None):
    W, H = img.size
    x0, y0, x1, y1 = [v * dpr for v in box]
    m, c = MARGIN * dpr, CTX * dpr
    # the region checked, and around it the context the background is estimated from
    rx0, ry0, rx1, ry1 = max(0, int(x0 - m)), max(0, int(y0 - m)), min(W, int(x1 + m + 1)), min(H, int(y1 + m + 1))
    if rx1 - rx0 < 2 or ry1 - ry0 < 2:
        return None
    cx0, cy0, cx1, cy1 = max(0, rx0 - c), max(0, ry0 - c), min(W, rx1 + c), min(H, ry1 + c)
    crop = img.crop((cx0, cy0, cx1, cy1))
    bg = np.asarray(crop.filter(ImageFilter.MedianFilter(21)), dtype=np.int16)
    px = np.asarray(crop, dtype=np.int16)
    diff = np.abs(px - bg).max(axis=2)
    sub = diff[ry0 - cy0:ry1 - cy0, rx0 - cx0:rx1 - cx0]
    # a band edge under the text: the background itself changes across the box (a panel's edge, a strip's edge, the
    # double bar's grounds), which a median keeps and the stroke test cannot see
    lum = (bg[..., 0] * 3 + bg[..., 1] * 6 + bg[..., 2]) / 10
    lsub = lum[ry0 - cy0:ry1 - cy0, rx0 - cx0:rx1 - cx0]
    if own:   # the text sits on its own element's ground (a backing): the band test reads that ground's inside only
        ox0, oy0, ox1, oy1 = own[:4]
        Yb, Xb = np.mgrid[ry0:ry1, rx0:rx1] / dpr
        # inset by the median's radius too (10 device px): within it the filter mixes the ground outside the backing into
        # the backing's own (2026-11-28: the plate's '1899' and 'tras 1909' at 1920 read 'band edge' on a plain backing)
        k = 2 + 10 / dpr
        ins = (Xb >= ox0 + k) & (Xb <= ox1 - k) & (Yb >= oy0 + k) & (Yb <= oy1 - k)
        if not ins.any():
            ins = (Xb >= ox0 + 2) & (Xb <= ox1 - 2) & (Yb >= oy0 + 2) & (Yb <= oy1 - 2)
        lval = lsub[ins] if ins.any() else lsub
    else:
        lval = lsub
    if lval.size and float(np.percentile(lval, 98) - np.percentile(lval, 2)) > BAND:
        ys, xs = np.nonzero(np.abs(lsub - np.median(lsub)) > BAND / 2)
        return {'run_x': 0, 'run_y': 0, 'band': round(float(np.percentile(lsub, 98) - np.percentile(lsub, 2))), 'px': int(len(xs)), 'at': [round((rx0 + int(xs.min() if len(xs) else 0)) / dpr), round((ry0 + int(ys.min() if len(ys) else 0)) / dpr)]}
    mask = sub > DIFF
    if own:   # the text's own element's border (its ring, its pill), with its antialiasing, is not a line under it
        ox0, oy0, ox1, oy1, bt, br, bb, bl = own
        Y, X = np.mgrid[ry0:ry1, rx0:rx1] / dpr
        inside = (X >= ox0 - 1) & (X <= ox1 + 1) & (Y >= oy0 - 1) & (Y <= oy1 + 1)
        pad = (X >= ox0 + bl + 2) & (X <= ox1 - br - 2) & (Y >= oy0 + bt + 2) & (Y <= oy1 - bb - 2)   # 2 px: a round ring curves in (1.5 px at 7 px off a 30 px ring's centre)
        mask &= ~(inside & ~pad)
    if not mask.any():
        return None
    h, v = runs(mask, 1), runs(mask, 0)
    if max(h, v) < RUN * dpr:
        return None
    ys, xs = np.nonzero(mask)
    return {'run_x': h, 'run_y': v, 'px': int(mask.sum()), 'at': [round((rx0 + int(xs.min())) / dpr), round((ry0 + int(ys.min())) / dpr)]}


def main():
    a = sys.argv[1:]
    out = Path(a[0])
    rep = json.loads((out / 'report.json').read_text())
    results, bad = [], 0
    for j in rep:
        try:
            lc = json.loads(j['title'])
        except Exception:
            print(j['job'], 'no result', ' '.join(j.get('errors') or [])); bad += 1; continue
        if lc.get('skip'):
            continue   # a scroll stop past the end of the page
        img = Image.open(out / f"{j['job']}-hid.png").convert('RGB')
        txt = Image.open(out / f"{j['job']}-txt.png").convert('RGB')
        hits, off = [], 0
        for b in lc['boxes']:
            if not shown(txt, img, b['b'], lc.get('dpr', 1)):
                off += 1; continue
            r = check_box(img, b['b'], lc.get('dpr', 1), b.get('own'))
            if r:
                hits.append({**b, **r})
        extra = page_checks(j['job'], lc, txt, img) + contrast_checks(lc, txt, img) + state_checks(j['job'], lc, txt) + hd_checks(j['job'], lc, txt, img)
        for e in extra:
            hits.append({'c': 'PAGE', 't': e, 'b': [], 'run_x': 0, 'run_y': 0, 'at': []})
        results.append({'job': j['job'], 'boxes': len(lc['boxes']), 'hits': hits, 'noteInk': lc.get('_noteInk'), 'edge': lc.get('_edge')})
        print(f"{j['job']}: {len(lc['boxes'])} text boxes ({off} not on screen), {len(hits)} on a line")
        for h in hits:
            if h['c'] == 'PAGE':
                print(f"    {h['t']}"); continue
            print(f"    {h['c'][:28]:28s} {h['t'][:40]!r} box {h['b']} {'band edge ' + str(h['band']) if h.get('band') else 'run ' + str(h['run_x']) + 'x' + str(h['run_y'])} at {h['at']}")
        bad += len(hits)
        ov = lc.get('ov') or {}
        for h in ov.get('hits', []):
            print(f"    TEXT ON TEXT {h}")
        bad += len(ov.get('hits', []))
        results[-1]['text_on_text'] = ov.get('hits', [])
    if '--json' in a:
        Path(a[a.index('--json') + 1]).write_text(json.dumps(results, indent=1, ensure_ascii=False))
    print(f"{len(results)} states, {sum(len(r['hits']) for r in results)} text boxes on a line, {sum(len(r.get('text_on_text', [])) for r in results)} text on text")
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

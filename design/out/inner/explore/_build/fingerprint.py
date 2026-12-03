# Form fingerprint of Roll, Jordan, Roll (showcase piece 3), bar against bar, from the piece's own notes and bars.
#
# Data: p3.json decoded from release/.../experiment/showcase/pieces/3.js (keys notes, measures). notes are
# [id, on_ms, off_ms, midi, voice]; measures are [id, bar number, start_ms] in playing order, repeats written out
# (36 bars as heard: 9 + 9 + 9 + 9). A bar holds the notes whose onset falls in [its start, next bar's start).
#
# Similarity of bars i and j (0..1):
#   pitch  = cosine of the two bars' duration-weighted histograms over exact MIDI pitch
#   rhythm = cosine of the two bars' onset vectors on a sixteenth-note grid (231 ms at crotchet = 65), 8 slots,
#            positions counted from the bar's start; the pickup bars are counted from their end, so an upbeat
#            lines up with the end of a full bar
#   s      = sqrt(pitch * rhythm)  (two bars must share both pitches and rhythm to score high)
# Ink: cell opacity = 0.06 + 0.94 * s ** 1.6 (a faint floor so the triangle reads whole; pale where bars merely
# resemble each other).
#
# Labels (rule, read from the matrix, not from the score): a repeat is a run of at least 4 consecutive cells on
# one diagonal (lag L) with s >= 0.95. Bars covered by the first cell of a run and its copy get the same letter;
# see letters() for how runs become segments. For this piece the rule finds two runs, both at lag 9: bars 1-9
# return as 10-18, and bars 19-27 return as 28-36 (the second run is found from bar 18, the cadence bar that ends
# every strain, which the first run already covers, so it is trimmed); the mean
# similarity at lag 18 (strain against strain) is 0.30, under the threshold, so the strains read A A B B.
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

def bars_of(d):
    ms = d['measures']; notes = d['notes']; end = max(n[2] for n in notes)
    starts = [m[2] for m in ms] + [end]
    return [(starts[k], starts[k + 1], [n for n in notes if starts[k] <= n[1] < starts[k + 1]]) for k in range(len(ms))]

def features(bars, bar_ms=1846.0, slots=8):
    P, R = [], []
    step = bar_ms / slots
    for a, b, ns in bars:
        p = np.zeros(128); r = np.zeros(slots)
        short = (b - a) < bar_ms * 0.9
        for _id, on, off, midi, _v in ns:
            p[midi] += off - on
            pos = (on - a) if not short else bar_ms - (b - on)
            r[min(slots - 1, max(0, int(round(pos / step))))] = 1
        P.append(p); R.append(r)
    return np.array(P), np.array(R)

def cos(A):
    n = np.linalg.norm(A, axis=1, keepdims=True); n[n == 0] = 1; U = A / n
    return U @ U.T

def ssm(d):
    bars = bars_of(d); P, R = features(bars)
    return np.sqrt(np.clip(cos(P), 0, 1) * np.clip(cos(R), 0, 1)), bars

def repeats(S, thr=0.95, minrun=4):
    n = len(S); runs = []
    for L in range(1, n):
        i = 0
        while i + L < n:
            if S[i, i + L] >= thr:
                j = i
                while j + L < n and S[j, j + L] >= thr: j += 1
                if j - i >= minrun: runs.append((L, i, j - 1))
                i = j
            else: i += 1
    return runs

def letters(n, runs):
    # segments start where a run or its copy starts; a later run is first trimmed so it starts after the bars an
    # earlier run or copy already covers (here run 2 begins one bar early, because every strain ends on the same
    # cadence bar, D held for a crotchet); a segment lasts until the next start; a run and its copy share a letter
    covered = set(); starts = {}
    for k, (L, i, j) in enumerate(sorted(runs, key=lambda r: r[1])):
        while i in covered and i <= j: i += 1
        if i > j: continue
        letter = chr(65 + len(set(starts.values())))
        starts[i] = letter; starts[i + L] = letter
        covered.update(range(i, j + 1)); covered.update(range(i + L, j + L + 1))
    b = sorted(starts)
    if not b or b[0] != 0: starts[0] = '?'; b = sorted(starts)
    segs = [(starts[x], x, (b[k + 1] - 1) if k + 1 < len(b) else n - 1) for k, x in enumerate(b)]
    lab = [None] * n
    for L_, a, e in segs:
        for q in range(a, e + 1): lab[q] = L_
    return lab, segs

def svg(S, segs, w=232, ink='var(--era-ink)'):
    # the upper triangle turned 45 degrees: the piece runs left to right along the base, a repeat at lag L
    # shows as a line of dark cells parallel to the base, L half-cells up
    n = len(S); c = w / n; h = c / 2   # each cell is a diamond c wide and c tall; height of the triangle = w / 2
    H = w / 2
    cells = []
    for i in range(n):
        for j in range(i + 1, n):
            a = 0.06 + 0.94 * S[i, j] ** 1.6   # every cell printed, so the triangle reads as one shape
            cx = (i + j + 1) / 2 * c; cy = H - (j - i) * c / 2
            cells.append('<path d="M%.2f %.2f l%.2f %.2f l%.2f %.2f l%.2f %.2f z" fill-opacity="%.2f"/>' % (cx, cy - h, h, h, -h, h, -h, -h, a))
    base = '<path class="fp-base" d="M0 %.2f H%.2f"/>' % (H + 0.5, w)
    labs = ''.join('<text x="%.1f" y="%.1f">%s</text>' % ((s + e + 1) / 2 * c, H + 13, L) for L, s, e in segs)
    ticks = ''.join('<path class="fp-tick" d="M%.2f %.2f v4"/>' % (s * c, H + 1) for L, s, e in segs[1:])
    return ('<svg class="fingerprint" viewBox="0 -1 %.1f %.1f" width="%.0f" height="%.0f" role="img" aria-label="Form of the piece, bar against bar: %s">'
            '<g class="fp-cells">%s</g>%s%s<g class="fp-labs">%s</g></svg>') % (w, H + 18, w, H + 19, ' '.join(s[0] for s in segs), ''.join(cells), base, ticks, labs)

if __name__ == '__main__':
    d = json.load(open(os.path.join(HERE, 'p3.json')))
    S, bars = ssm(d); runs = repeats(S)
    lab, segs = letters(len(S), runs)
    print('runs', runs); print('labels', ''.join(lab)); print('segs', segs)
    print('lag18 mean', np.mean([S[i, i + 18] for i in range(18)]).round(2), 'A vs B mean', S[:9, 18:27].mean().round(2))
    json.dump({'svg': svg(S, segs), 'runs': runs, 'segs': segs}, open(os.path.join(HERE, 'fingerprint.json'), 'w'))

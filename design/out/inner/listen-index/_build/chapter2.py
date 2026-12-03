import os
# Round 2 of the chapter page: listening overlays in the player, readable credits. Run through build_all.py.
exec(open(os.path.expandvars('$TMPDIR/mock-listen/analyse.py')).read().split("if __name__ == '__main__':")[0])

NOW_T, PX, PW = 4.62, 90.0, 640
T0 = NOW_T - PW * 0.35 / PX

def degree(m):
    d, acc, L, alt = spell(m, 'Ab')
    keyalt = -1 if L in KEYS['Ab'] else 0
    rel = alt - keyalt
    n = (LETTERS.index(L) - LETTERS.index('A')) % 7 + 1
    return ('♯' if rel > 0 else '♭' if rel < 0 else '') + str(n)

def check_key():
    """Krumhansl-Kessler correlation over the opening's pitch classes: the key must come out as A-flat major."""
    maj = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
    mi = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]
    h = [0.0] * 12
    for _, a, b, m, s in N:
        h[m % 12] += b - a
    def corr(x, y):
        mx, my = sum(x) / 12, sum(y) / 12
        return sum((p - mx) * (q - my) for p, q in zip(x, y)) / (sum((p - mx) ** 2 for p in x) * sum((q - my) ** 2 for q in y)) ** 0.5
    best = max(((corr(h, prof[-t:] + prof[:-t]), t, kind) for t in range(12) for prof, kind in ((maj, 'major'), (mi, 'minor'))))
    assert best[1] == 8 and best[2] == 'major', best
    print('key from the data: A-flat major, r = %.2f' % best[0])

def player_svg():
    """The line in miniature, with Degrees on: the scale degree over each melody note that has just sounded."""
    W, H = PW, 96
    gap = 6
    bottom = 70
    step = gap / 2
    now = W * 0.35
    y_of = lambda d: bottom - (d - 30) * step
    parts = []
    for k in range(5):
        y = bottom - k * gap
        parts.append(f'<line x1="0" x2="{W}" y1="{y}" y2="{y}" stroke="oklch(20% 0.02 160 / 0.55)" stroke-width="0.8"/>')
    for bt in beats(12)[::2]:
        x = (bt - T0) * PX
        if 4 < x < W - 4:
            parts.append(f'<line x1="{f(x - 3)}" x2="{f(x - 3)}" y1="{bottom - 4 * gap}" y2="{bottom}" stroke="oklch(20% 0.02 160 / 0.7)" stroke-width="0.9"/>')
    col = 'oklch(20% 0.02 160)'
    for _, a, b, m, st in NOTES:
        if st != 1 or m < 60:
            continue
        x = (a - T0) * PX + 4
        if x < -4 or x > W + 4:
            continue
        d = diat(m)
        y = y_of(d)
        op = '1' if a <= NOW_T else '0.26'
        led = ''
        if d >= 40:
            for ld in range(40, d + 1, 2):
                ly = y_of(ld)
                led += f'<line x1="{f(x - 5.2)}" x2="{f(x + 5.2)}" y1="{f(ly)}" y2="{f(ly)}" stroke="{col}" stroke-width="0.8" opacity="{op}"/>'
        parts.append(led + f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="3.3" ry="2.35" transform="rotate(-20 {f(x)} {f(y)})" fill="{col}" opacity="{op}"/>')
    # Degrees: only near the light, only what has sounded
    for a, b, m, octv in melody():
        if not (NOW_T - 0.8 <= a <= NOW_T):
            continue
        x = (a - T0) * PX + 4
        top = min(y_of(diat(m)), bottom - 4 * gap) - 9
        fade = 0.45 + 0.55 * (1 - (NOW_T - a) / 0.8)
        parts.append(f'<text x="{f(x)}" y="{f(top)}" text-anchor="middle" font-family="IBM Plex Mono" font-size="11" fill="{col}" opacity="{f(fade)}">{degree(m)}</text>')
    parts.append(f'<rect x="{f(now - 16)}" y="0" width="32" height="{H}" fill="url(#plift)"/><rect x="{f(now - 1)}" y="0" width="2" height="{H}" fill="oklch(99% 0.01 90)"/>')
    return f'''<svg class="pl-staff" viewBox="0 0 {W} {H}" preserveAspectRatio="xMinYMid slice" aria-hidden="true">
  <defs><linearGradient id="plift" x1="0" x2="1"><stop offset="0" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/><stop offset="0.45" stop-color="oklch(99% 0.01 90)" stop-opacity="0.42"/><stop offset="0.55" stop-color="oklch(99% 0.01 90)" stop-opacity="0.42"/><stop offset="1" stop-color="oklch(99% 0.01 90)" stop-opacity="0"/></linearGradient></defs>
  {''.join(parts)}
</svg>'''

SAMPLE_TAPS = [3.50, 3.95, 4.75, 5.36, 6.07]  # an illustrative visitor, not a measurement

def tap_strip():
    acc = offbeat_accents(T0, T0 + PW / PX)
    W, H = PW, 54
    X = lambda t: (t - T0) * PX + 4
    parts = [f'<line x1="0" x2="{W}" y1="27" y2="27" stroke="var(--color-staff)" stroke-width="1"/>']
    for bt in beats(12):
        x = X(bt) - 4
        if 0 < x < W:
            parts.append(f'<line x1="{f(x)}" x2="{f(x)}" y1="24" y2="30" stroke="var(--color-staff)" stroke-width="1"/>')
    for t in acc:
        x = X(t)
        parts.append(f'<rect x="{f(x - 0.75)}" y="8" width="1.5" height="17" fill="var(--color-ink)"/>')
    hits = 0
    for t in SAMPLE_TAPS:
        x = X(t)
        near = min(abs(t - a) for a in acc)
        hit = near <= 0.1
        hits += hit
        parts.append(f'<circle cx="{f(x)}" cy="38" r="3.2" fill="none" stroke="var(--color-ink-2)" stroke-width="1.1"/>' + (f'<line x1="{f(x)}" x2="{f(x)}" y1="30" y2="34.8" stroke="var(--color-ink-2)" stroke-width="1"/>' if hit else ''))
    svg = f'<svg class="tap-svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMinYMid slice" aria-hidden="true">{"".join(parts)}</svg>'
    return svg, len(acc), hits

def toggles():
    return ('<div class="pl-ovl mono-l" role="group" aria-label="Listening overlays">'
            '<button type="button" aria-pressed="true">Degrees</button><span aria-hidden="true">·</span>'
            '<button type="button" aria-pressed="false">Chords</button><span aria-hidden="true">·</span>'
            '<button type="button" aria-pressed="true">Tap when you hear it</button></div>')

CHAPTER_CSS += r'''
.mono-l { font-family: var(--font-figure); font-size: 0.875rem; letter-spacing: 0.03em; line-height: 1.45; color: var(--color-ink-2); }
.cv-credit { display: flex; align-items: baseline; gap: 20px; max-width: var(--container); }
.cv-by { font-size: 40px; flex: none; }
.cv-names { font-family: var(--font-body); font-size: 1.6rem; line-height: 1.25; letter-spacing: 0; font-weight: 400; text-align: left; }
.cv-span, .yr, .cv-fig figcaption { font-size: 0.875rem; }
.fig figcaption, .cred, .pl-what .mono { font-size: 0.875rem; color: var(--color-ink-2); }
.pl-ovl { display: flex; gap: 10px; align-items: baseline; margin-top: 14px; }
.pl-ovl button { font: inherit; letter-spacing: inherit; background: none; border: 0; padding: 2px 0; color: var(--color-ink-2); cursor: pointer; border-bottom: 1px solid transparent; }
.pl-ovl button[aria-pressed="true"] { color: var(--color-ink); border-bottom-color: var(--color-ink); }
.pl-ovl button[aria-pressed="false"] { color: var(--color-muted); }
.pl-strip { height: 96px; }
.pl-staff { height: 96px; }
.tap { margin-top: 10px; }
.tap-k { display: flex; justify-content: space-between; gap: 16px; }
.tap-k b { font-weight: 400; color: var(--color-ink); }
.tap-svg { display: block; width: 100%; height: 54px; margin-top: 4px; }
.tap-legend { display: flex; flex-wrap: wrap; gap: 4px 22px; }
.tap-legend span { position: relative; padding-left: 16px; }
.tap-legend .a::before { content: ""; position: absolute; left: 4px; top: 0.15em; width: 1.5px; height: 0.95em; background: var(--color-ink); }
.tap-legend .t::before { content: ""; position: absolute; left: 0; top: 0.3em; width: 9px; height: 9px; background: radial-gradient(circle, transparent 3.1px, var(--color-ink-2) 3.3px 4.3px, transparent 4.5px); }
.tap-note { margin-top: 6px; }
@media (min-width: 1600px) { .cv-main { margin-top: 32px; } }
@media (min-width: 761px) and (max-width: 1439px) { .yr.y1912 { padding-left: 0; padding-right: 8px; transform: translateX(-100%); text-align: right; } .yr.y1912::before { left: auto; right: 0; } }
@media (max-width: 760px) {
  .cv-credit { display: block; }
  .cv-names { font-size: 1.2rem; text-align: left; }
  .yr { font-size: 0.75rem; }
  .cv-fig .dm { display: none; }
  .cv-fig figcaption { font-size: 0.75rem; }
  .roll-note { font-size: 0.75rem; width: 7.4rem; line-height: 1.3; }
  .roll-note .dm { display: none; }
  .cv-span { font-size: 0.75rem; }
  .cv-by { font-size: 28px; }
  .pl-ovl { flex-wrap: wrap; }
  .tap-k { display: block; }
  .tap-k b, .tap-k span { display: block; }
}
'''

_src = open(os.path.expandvars('$TMPDIR/mock-listen/build.py')).read()
_src = _src[_src.index('def build_chapter():'):]
def _rep(a, b):
    global _src
    assert _src.count(a) == 1, a[:60]
    _src = _src.replace(a, b)
_rep('<p class="cv-names">SCOTT JOPLIN, JAMES REESE EUROPE, W. C. HANDY AND THE ORIGINAL DIXIELAND JASS BAND</p>',
     '<p class="cv-names">Scott Joplin, James Reese Europe, W. C. Handy and the Original Dixieland Jass Band</p>')
_rep('''        <div class="pl-strip" data-era="5">{player_svg()}</div>
        {form_strip()}''', '''        <div class="pl-strip" data-era="5">{player_svg()}</div>
        {toggles()}
        <div class="tap" aria-label="Tap when you hear it: a sample result">
          <p class="tap-k mono-l"><b>Sample result, not yours yet</b><span>{tap_hits} of 5 taps within 0.1 s of an accent</span></p>
          {tap_svg}
          <p class="tap-legend mono-l"><span class="a">{n_acc} off-beat accents in this stretch</span><span class="t">taps (sample)</span></p>
          <p class="tap-note mono-l">Accents: melody octaves struck between the beats, from Joplin's notes timed to the record.</p>
        </div>
        {form_strip()}''')
_rep("    body = head('From ragtime", "    tap_svg, n_acc, tap_hits = tap_strip()\n    body = head('From ragtime")
exec(_src)
check_key()

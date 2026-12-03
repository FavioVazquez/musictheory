"""Chapter 2 explorer piece: "Menuet for the Little Violins", a minuet in G major written for the course, for a small
band of about 1690: violin, oboe, viola, cello and harpsichord.

Two strains of eight bars (A: bars 1-8, B: bars 9-16), in 3/4 at a dancing pace. The layout teaches three things:
- the minuet's step: one strong beat per bar, the cello marking it with a long note on beat 1;
- the trio-sonata texture: two treble lines (violin and oboe) over a bass (cello) with chords filled in by the
  harpsichord; the oboe mostly runs a third or sixth under the violin and crosses above it on the last chords;
- the hemiola at each cadence (bars 7-8 and 15-16): three half notes across two bars (beats 1, 3 and 2), so the
  last two bars of each strain feel like one slow bar of three before the dance comes home to G.

Original music, not copied from any score. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 120            # quarter notes per minute: a minuet step takes two bars (3 seconds)
BARS = 16
BEATS_PER_BAR = 3

# bars 7 and 15 change chord on beat 3 (the hemiola); the label names both chords
CHORDS = ["G", "D", "G", "C", "G", "D", "C D", "G", "D", "A7", "D", "D7", "G", "C", "G D7", "G"]

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range; parts() is checked against them
RANGES = {"violin": (55, 93), "oboe": (58, 91), "viola": (48, 93), "cello": (36, 81), "harpsichord": (31, 84)}

# the two cadence bars of each strain, written as three half notes over two bars: (first bar index from 0)
HEMIOLA_BARS = (6, 14)


def line(bars, vel):
    """[[(length, midi or None), ...] per bar] -> [(beat, length, midi, vel)]; None is a rest; a length > the rest of
    the bar ties over the barline (the hemiola's middle half note)."""
    out, t = [], 0.0
    for bar in bars:
        for length, midi in bar:
            if midi is not None:
                out.append((t, length, midi, vel))
            t += length
    return out


# ---- violin: the tune ----
VIOLIN = [
    [(2, 74), (1, 79)],                    # 1  G   d'' g''
    [(1, 78), (.5, 76), (.5, 78), (1, 74)],  # 2  D   f#'' e'' f#'' d''
    [(1, 71), (1, 72), (1, 74)],           # 3  G   b' c'' d''
    [(2, 76), (1, 72)],                    # 4  C   e'' c''
    [(1, 74), (.5, 71), (.5, 72), (1, 74)],  # 5  G   d'' b' c'' d''
    [(1, 69), (.5, 71), (.5, 72), (1, 69)],  # 6  D   a' b' c'' a'
    [(2, 72), (2, 69)],                    # 7-8 hemiola: c'' (C), a' tied over the barline (D) ...
    [(2, 67)],                             #      ... g' (G): three half notes across two bars
    [(2, 81), (1, 78)],                    # 9  D   a'' f#''
    [(1, 79), (.5, 76), (.5, 78), (1, 79)],  # 10 A7  g'' e'' f#'' g''
    [(1, 78), (1, 74), (1, 69)],           # 11 D   f#'' d'' a'
    [(2, 72), (1, 69)],                    # 12 D7  c'' (the seventh, falling to b') a'
    [(1, 71), (1, 74), (1, 79)],           # 13 G   b' d'' g''
    [(1, 76), (.5, 72), (.5, 74), (1, 76)],  # 14 C   e'' c'' d'' e''
    [(2, 74), (2, 69)],                    # 15-16 hemiola: d'' (G), a' tied over (D7) ...
    [(2, 67)],                             #      ... g' (G)
]

# ---- oboe: the second treble, a third or sixth under the violin; it crosses above on the final chord ----
OBOE = [
    [(2, 71), (1, 74)],                    # 1  b' d''
    [(1, 69), (.5, 72), (.5, 69), (1, 66)],  # 2  a' c'' a' f#'
    [(1, 67), (1, 69), (1, 71)],           # 3  g' a' b'
    [(2, 72), (1, 67)],                    # 4  c'' g'
    [(1, 71), (.5, 67), (.5, 69), (1, 71)],  # 5  b' g' a' b'
    [(1, 66), (.5, 67), (.5, 69), (1, 66)],  # 6  f#' g' a' f#'
    [(2, 64), (2, 66)],                    # 7-8 hemiola: e', f#' tied over ...
    [(2, 71)],                             #      ... b' (above the violin's g')
    [(2, 78), (1, 74)],                    # 9  f#'' d''
    [(1, 76), (.5, 73), (.5, 74), (1, 76)],  # 10 e'' c#'' d'' e''
    [(1, 74), (1, 69), (1, 66)],           # 11 d'' a' f#'
    [(2, 69), (1, 66)],                    # 12 a' f#'
    [(1, 67), (1, 71), (1, 74)],           # 13 g' b' d''
    [(1, 72), (.5, 69), (.5, 71), (1, 72)],  # 14 c'' a' b' c''
    [(2, 71), (2, 66)],                    # 15-16 hemiola: b', f#' tied over ...
    [(2, 71)],                             #      ... b'
]

# ---- viola: the middle of the chord ----
VIOLA = [
    [(2, 67), (1, 62)], [(2, 62), (1, 60)], [(2, 62), (1, 55)], [(2, 64), (1, 55)],
    [(2, 62), (1, 59)], [(2, 62), (1, 60)], [(2, 55), (2, 57)], [(2, 55)],
    [(2, 62), (1, 57)], [(2, 64), (1, 61)], [(2, 57), (1, 62)], [(2, 66), (1, 62)],
    [(2, 62), (1, 59)], [(2, 64), (1, 60)], [(2, 62), (2, 60)], [(2, 59)],
]

# ---- cello: the bass, a long note on each downbeat (the dancer's step) ----
CELLO = [
    [(2, 55), (1, 43)],                    # 1  G3 G2
    [(2, 50), (1, 54)],                    # 2  D3 F#3
    [(1, 55), (1, 54), (1, 52)],           # 3  G3 F#3 E3
    [(2, 48), (1, 52)],                    # 4  C3 E3
    [(2, 43), (1, 47)],                    # 5  G2 B2
    [(2, 50), (1, 54)],                    # 6  D3 F#3
    [(2, 48), (2, 50)],                    # 7-8 hemiola: C3, D3 tied over ...
    [(2, 43)],                             #      ... G2
    [(2, 50), (1, 57)],                    # 9  D3 A3
    [(2, 45), (1, 49)],                    # 10 A2 C#3
    [(2, 50), (1, 54)],                    # 11 D3 F#3
    [(2, 50), (1, 48)],                    # 12 D3 C3
    [(2, 47), (1, 43)],                    # 13 B2 G2
    [(2, 48), (1, 52)],                    # 14 C3 E3
    [(2, 50), (2, 50)],                    # 15-16 hemiola: D3, D3 tied over ...
    [(2, 43)],                             #      ... G2
]

# ---- harpsichord: the continuo, chords in the right hand over the bass in the left ----
CHORD_NOTES = {"G": (59, 62, 67), "D": (57, 62, 66), "C": (55, 60, 64), "A7": (55, 61, 64), "D7": (57, 60, 66)}


def harpsichord():
    out = []
    for b, name in enumerate(CHORDS):
        t = b * BEATS_PER_BAR
        names = name.split()
        if b in HEMIOLA_BARS:                       # chord 1 on beats 1-2, chord 2 from beat 3 tied into the next bar
            for n in CHORD_NOTES[names[0]]:
                out.append((t, 2, n, 64))
            for n in CHORD_NOTES[names[1]]:
                out.append((t + 2, 2, n, 64))
        elif b - 1 in HEMIOLA_BARS:                 # the bar after: the home chord on beats 2-3
            for n in CHORD_NOTES[names[0]]:
                out.append((t + 1, 2, n, 64))
        else:                                       # a half-note chord, then the chord again on beat 3
            for n in CHORD_NOTES[names[0]]:
                out.append((t, 2, n, 62))
                out.append((t + 2, 1, n, 56))
    out += [(b, d, m - 12 if m - 12 >= RANGES["harpsichord"][0] else m, 66) for b, d, m, _ in line(CELLO, 0)]
    return sorted(out)


def parts():
    p = {
        "violin": line(VIOLIN, 88),
        "oboe": line(OBOE, 78),
        "viola": line(VIOLA, 70),
        "cello": line(CELLO, 80),
        "harpsichord": harpsichord(),
    }
    total = BARS * BEATS_PER_BAR
    for name, notes in p.items():
        lo, hi = RANGES[name]
        for beat, length, midi, _ in notes:
            assert lo <= midi <= hi, (name, beat, midi)
            assert beat + length <= total + 1e-9, (name, beat)
    for name in ("violin", "oboe", "viola", "cello"):
        assert abs(sum(len_ for bar in globals()[name.upper()] for len_, _ in bar) - total) < 1e-9, name
    return p


if __name__ == "__main__":
    for k, v in parts().items():
        print(k, len(v), "notes", min(n[2] for n in v), "-", max(n[2] for n in v))

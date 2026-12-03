"""Chapter 12 explorer piece: "Gennett Street Blues", a twelve-bar blues in B-flat written for the course, for a band
of about 1923 (cornet, clarinet, trombone, saxophone, piano, banjo, tuba, drums) with a blues singer.

The layout teaches call and response: the voice sings in bars 1-2, 5-6 and 9-10 (lines A, A again, B: the AAB of a
blues lyric) and the cornet answers in bars 3-4, 7-8 and 11-12. The clarinet weaves above, the saxophone holds the
chord's third and seventh, the trombone slides underneath, and the rhythm section (banjo, tuba, piano, drums) keeps a
two-beat bass under four strummed beats. Eighth notes are written swung (long-short, 2:1, the triplet lilt).

Original music, not copied from any recording. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 108            # quarter notes per minute: an easy blues walk
BARS = 12
BEATS_PER_BAR = 4

# I I I I  IV IV I I  V IV I V (the turnaround bar 12 on F7 leads back to the top when the piece loops)
CHORDS = ["B♭7", "B♭7", "B♭7", "B♭7", "E♭7", "E♭7", "B♭7", "B♭7", "F7", "E♭7", "B♭7", "F7"]

# chord tones as pitch classes: root, third, fifth, seventh (B-flat = 10, E-flat = 3, F = 5)
TONES = {"B♭7": (10, 2, 5, 8), "E♭7": (3, 7, 10, 1), "F7": (5, 9, 0, 3)}

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range; parts() is checked against them
RANGES = {
    "cornet": (52, 82), "clarinet": (50, 94), "trombone": (40, 77), "saxophone": (49, 80), "piano": (21, 108),
    "banjo": (48, 88), "tuba": (26, 67), "voice": (53, 77),
}

SW = 2 / 3             # swung off-beat: the second eighth of a beat starts two thirds of the way through it


def s(beat):
    """Swing a straight-eighth position: x.5 -> x.667 (other positions unchanged)."""
    whole = int(beat)
    return whole + SW if abs(beat - whole - 0.5) < 1e-9 else beat


def near(pc, lo, hi):
    """Lowest MIDI note with pitch class pc in [lo, hi]."""
    return next(n for n in range(lo, hi + 1) if n % 12 == pc)


def seq(notes, vel):
    """[(beat, length, midi)] in straight eighths -> swung (beat, length, midi, vel)."""
    out = []
    for b, d, n in notes:
        b2, e2 = s(b), s(b + d) if (b + d) % 1 else b + d
        out.append((round(b2, 4), round(max(0.12, e2 - b2), 4), n, vel))
    return out


# ---- the singer: three lines, A A B. The blue third (D-flat, a half step under D) is bent up to D on B-flat chords ----

def voice():
    line_a = [(0, 1, 70), (1, .5, 68), (1.5, 1.5, 65), (3, .25, 61), (3.25, 1.75, 62),   # Bb Ab F, Db bending to D
              (5, .5, 61), (5.5, 2, 58)]                                                  # Db falling to Bb
    line_a2 = [(16, 1, 70), (17, .5, 67), (17.5, 1.5, 65), (19, 2, 61),                    # over Eb7 the Db is the chord's 7th:
               (21, .5, 61), (21.5, 2, 58)]                                                 # no bend this time
    line_b = [(32, 1, 72), (33, .5, 70), (33.5, 1.5, 69), (35, 1, 65),                     # C Bb A F over F7
              (36, 1, 67), (37, .5, 65), (37.5, 1.5, 63), (39, 1, 61),                      # G F Eb Db over Eb7
              (40, .25, 61), (40.25, 1.75, 62), (42, 2, 58)]                                # Db bent to D, home on Bb
    return seq(line_a, 84) + seq(line_a2, 86) + seq(line_b, 88)


# ---- the cornet answers in the gaps (bars 3-4, 7-8, 11-12) ----

def cornet():
    ans1 = [(8, .5, 65), (8.5, .5, 68), (9, .5, 70), (9.5, .5, 72), (10, .25, 73), (10.25, .75, 74),
            (11, 1, 74), (12, .5, 72), (12.5, .5, 70), (13, 1, 68), (14, 2, 70)]
    ans2 = [(24, .5, 74), (24.5, .5, 72), (25, .5, 70), (25.5, .5, 68), (26, 1, 65), (27, 1, 67),
            (28, .5, 68), (28.5, .5, 67), (29, 1, 65), (30, 2, 62)]
    ans3 = [(42, .5, 70), (42.5, .5, 73), (43, 1, 74), (44, .5, 72), (44.5, .5, 70), (45, 1, 65),
            (46, .5, 69), (46.5, .5, 72), (47, 1, 75)]                                     # A and Eb: F7 leads home
    return seq(ans1, 96) + seq(ans2, 94) + seq(ans3, 98)


# ---- clarinet: long high notes under the voice, a soft running line under the cornet ----

def clarinet():
    out = []
    for bar, ch in enumerate(CHORDS):
        b0 = bar * 4
        r, t, f, sv = TONES[ch]
        third, seventh = near(t, 74, 86), near(sv, 74, 86)
        if bar in (0, 1, 4, 5, 8, 9):                  # singer's bars: stay out of the way, hold the third and seventh
            out += [(b0, 2, third, 62), (b0 + 2, 2, seventh, 60)]
        else:                                         # answer bars: a soft arpeggio above the cornet
            tones = sorted(near(pc, 77, 89) for pc in (r, t, f, sv))
            run = tones + tones[::-1] if bar % 2 == 0 else tones[::-1] + tones
            out += seq([(b0 + i * .5, .5, n) for i, n in enumerate(run[:8])], 66)
    return out


# ---- saxophone: the chord's third and seventh, legato, in the middle register (the 1920s "sweet" sax role) ----

def saxophone():
    out = []
    for bar, ch in enumerate(CHORDS):
        b0 = bar * 4
        _, t, _, sv = TONES[ch]
        out += [(b0, 2, near(sv, 55, 66), 66), (b0 + 2, 2, near(t, 55, 66), 64)]
    return out


# ---- trombone: tailgate lines, a slide (grace note a whole step below) into the chord tone in the answer bars ----

def trombone():
    out = []
    for bar, ch in enumerate(CHORDS):
        b0 = bar * 4
        r, t, f, sv = TONES[ch]
        root, third, fifth = near(r, 41, 52), near(t, 45, 56), near(f, 45, 56)
        if bar in (2, 6, 10):
            out += [(b0, .25, fifth - 2, 78), (b0 + .25, 1.75, fifth, 88), (b0 + 2, .25, root + 10, 80),
                    (b0 + 2.25, 1.75, root + 12 if root + 12 <= 60 else root, 90)]
        elif bar in (3, 7, 11):
            out += seq([(b0, 1, near(sv, 46, 58)), (b0 + 1, 1, fifth), (b0 + 2, 1, third), (b0 + 3, 1, root)], 84)
        else:
            out += [(b0, 2, third, 74), (b0 + 2, 2, root, 72)]
    return out


# ---- rhythm section ----

def banjo():
    out = []
    for bar, ch in enumerate(CHORDS):
        r, t, f, sv = TONES[ch]
        voicing = sorted([near(r, 55, 66), near(t, 57, 68), near(f, 60, 71), near(sv, 62, 73)])
        for beat in range(4):
            acc = 86 if beat in (1, 3) else 76
            out += [(bar * 4 + beat + k * .02, .4, n, acc - 2 * k) for k, n in enumerate(voicing)]
    return out


def tuba():
    out = []
    for bar, ch in enumerate(CHORDS):
        r, _, f, _ = TONES[ch]
        out += [(bar * 4, 1.6, near(r, 34, 45), 96), (bar * 4 + 2, 1.6, near(f, 31, 42), 90)]
    return out


def piano():
    out = []
    for bar, ch in enumerate(CHORDS):
        b0 = bar * 4
        r, t, f, sv = TONES[ch]
        root, fifth = near(r, 34, 45), near(f, 38, 49)
        mid = sorted([near(t, 52, 63), near(f, 53, 64), near(sv, 55, 66)])
        out += [(b0, .9, root, 86), (b0, .9, root + 12, 76), (b0 + 2, .9, fifth, 82), (b0 + 2, .9, fifth + 12, 72)]
        out += [(b0 + b, .6, n, 70) for b in (1, 3) for n in mid]
    return out


def drums():
    # General MIDI percussion: 36 bass drum, 38 snare, 76/77 wood blocks, 55 splash (a choked cymbal), 56 cowbell
    out = []
    for bar in range(BARS):
        b0 = bar * 4
        out += [(b0, .5, 36, 92), (b0 + 2, .5, 36, 88)]
        out += [(b0 + 1, .4, 76, 84), (b0 + 3, .4, 76, 84), (round(b0 + 3 + SW, 4), .25, 77, 64)]
        if bar in (3, 7):                              # a press roll leading into the next line
            out += [(b0 + 2 + i * .25, .25, 38, 50 + 5 * i) for i in range(8)]
    out += [(47, .5, 55, 96)]                          # cymbal choke on the last beat of the turnaround
    return out


def parts():
    p = {"cornet": cornet(), "clarinet": clarinet(), "trombone": trombone(), "saxophone": saxophone(),
         "piano": piano(), "banjo": banjo(), "tuba": tuba(), "drums": drums(), "voice": voice()}
    end = BARS * BEATS_PER_BAR
    for name, notes in p.items():
        lo, hi = RANGES.get(name, (0, 127))
        for b, d, n, v in notes:
            assert 0 <= b < end and b + d <= end + 1e-6, (name, b, d)
            assert name == "drums" or lo <= n <= hi, (name, b, n)
            assert 1 <= v <= 127
    return p


if __name__ == "__main__":
    for k, v in parts().items():
        print(f"{k:10s} {len(v):4d} notes, MIDI {min(n for _, _, n, _ in v)}-{max(n for _, _, n, _ in v)}")

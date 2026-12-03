"""Chapter 1 explorer piece: "Lament on a falling bass", sixteen bars in D minor written for the course, for a
continuo group of about 1620 (bass viol, theorbo, harpsichord, chamber organ) with a soprano, violin, cornett and
sackbut.

The bass is a ground: four notes falling by step, D C B-flat A, one per bar, played four times (the descending
tetrachord of many laments of the period). The layout teaches the bass first: the continuo plays the ground alone
(bars 1-4), the voice enters over it (bars 5-8, holding D over the C of bar 6 before falling to C: a dissonance
resolved), the violin and organ join (bars 9-12, the violin in thirds and sixths below the voice) and the cornett and
sackbut join for the last time round (bars 13-16, the cornett a third under the voice, the sackbut on the inner
chord tones). The A-major chord of bar 16 leads back to D minor when the piece loops.

Original music, not copied from any piece of the period. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 100            # quarter notes per minute: a slow triple time, one bar of three beats every 1.8 s
BARS = 16
BEATS_PER_BAR = 3

GROUND = [50, 48, 46, 45]                     # D3 C3 B-flat2 A2: one note per bar
CHORDS = ["Dm", "C", "B♭", "A"] * 4

# chord voicings in the middle register (harpsichord right hand, organ), one per bar of the ground
VOICING = {"Dm": (62, 65, 69), "C": (60, 64, 67), "B♭": (58, 62, 65), "A": (57, 61, 64)}

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range; parts() is checked against them
RANGES = {
    "voice": (60, 81), "violin": (55, 105), "cornett": (57, 81), "sackbut": (40, 77),
    "viol": (38, 62), "theorbo": (31, 59), "harpsichord": (36, 89), "organ": (36, 84),
}


def viol():
    """The ground itself, every bar: the bass viol plays the line the whole group rests on."""
    return [(3 * b, 3, GROUND[b % 4], 78) for b in range(BARS)]


def theorbo():
    """The ground an octave lower on the long open bass strings, then the chord broken upwards (beats 2 and 3),
    an octave below the harpsichord's chords."""
    out = []
    for b in range(BARS):
        c = [n - 12 for n in VOICING[CHORDS[b]]]
        out += [(3 * b, 3, GROUND[b % 4] - 12, 74), (3 * b + 1, 1, c[0], 60), (3 * b + 1.5, 0.5, c[1], 58),
                (3 * b + 2, 1, c[2], 58)]
    return out


def harpsichord():
    """The bass in the left hand; the chord in the right, struck on beat 1 and again on beat 3 (a sarabande-like lilt)."""
    out = []
    for b in range(BARS):
        c = VOICING[CHORDS[b]]
        out.append((3 * b, 2, GROUND[b % 4], 66))
        out += [(3 * b, 2, n, 60) for n in c] + [(3 * b + 2, 1, n, 52) for n in c]
    return out


def organ():
    """Held chords and the bass from bar 9: the church colour under the second half."""
    out = []
    for b in range(8, BARS):
        c = VOICING[CHORDS[b]]
        out += [(3 * b, 3, GROUND[b % 4], 52)] + [(3 * b, 3, n, 46) for n in c]
    return out


VOICE = [
    # bars 5-8: enters on A, rises to D; holds the D over the C of bar 6 (a dissonance) and falls to C
    (12, 1, 69), (13, 3, 74), (16, 2, 72), (18, 1.5, 74), (19.5, 0.5, 72), (20, 1, 70), (21, 2, 69),
    # bars 9-12: higher, a falling line in each bar, a half close on C-sharp
    (24, 1, 77), (25, 1, 76), (26, 1, 74), (27, 1.5, 79), (28.5, 0.5, 77), (29, 1, 76),
    (30, 1, 77), (31, 1, 74), (32, 1, 70), (33, 1, 76), (34, 2, 73),
    # bars 13-16: up to the top A, then down to the last A
    (36, 1, 77), (37, 2, 81), (39, 1, 79), (40, 1, 76), (41, 1, 72),
    (42, 1.5, 74), (43.5, 0.5, 72), (44, 1, 70), (45, 3, 69),
]


def voice():
    return [(b, d, n, 84) for b, d, n in VOICE]


def violin():
    """Bars 9-12 in thirds and sixths under the voice; bars 13-16 a slow line a tenth above the bass."""
    line = [(24, 1, 69), (25, 1, 69), (26, 1, 65), (27, 1.5, 76), (28.5, 0.5, 74), (29, 1, 72),
            (30, 1, 74), (31, 1, 70), (32, 1, 65), (33, 1, 73), (34, 2, 69),
            (36, 3, 65), (39, 3, 64), (42, 3, 62), (45, 3, 61)]
    return [(b, d, n, 70) for b, d, n in line]


def cornett():
    """The last time round, a third under the voice (the voice-like brass of the period)."""
    line = [(36, 1, 74), (37, 2, 77), (39, 1, 76), (40, 1, 72), (41, 1, 69),
            (42, 1.5, 70), (43.5, 0.5, 69), (44, 1, 67), (45, 3, 64)]
    return [(b, d, n, 74) for b, d, n in line]


def sackbut():
    """The last time round, an inner part on the chord tones: A, E, D, E."""
    return [(36, 3, 57, 66), (39, 3, 52, 66), (42, 3, 50, 66), (45, 3, 52, 66)]


def parts():
    p = {"voice": voice(), "violin": violin(), "cornett": cornett(), "sackbut": sackbut(),
         "viol": viol(), "theorbo": theorbo(), "harpsichord": harpsichord(), "organ": organ()}
    for k, notes in p.items():
        lo, hi = RANGES[k]
        bad = [n for n in notes if not lo <= n[2] <= hi]
        assert not bad, f"{k}: notes outside {lo}-{hi}: {bad[:3]}"
        assert all(0 <= b and b + d <= BARS * BEATS_PER_BAR + 1e-9 for b, d, _, _ in notes), k
    return p


if __name__ == "__main__":
    for k, v in parts().items():
        print(f"{k:12s} {len(v):3d} notes")

"""Chapter 4 explorer piece: "A Minuet for the Course", an eight-bar minuet in D major written for the course, for a
Classical orchestra of eleven: violin, viola, cello, flute, oboe, clarinet, bassoon, natural horn, natural trumpet,
timpani and fortepiano.

It is one period: a four-bar question that stops on the chord of A (the dominant, bar 4: an open ending) and a
four-bar answer that starts the same way and closes on D (the home chord, bar 8). The violin carries the tune; in the
answer the oboe doubles it and the flute plays it an octave higher, so you hear the same tune grow brighter. The cello
plays the bass on each downbeat (the bassoon joins it in the answer); the viola fills beats two and three, the
"pah-pah" of a minuet; the clarinet holds soft middle notes. The horn and trumpet play only notes of their harmonic
series in D, as valveless instruments did, and the timpani are tuned to D and A, the home note and the fifth. The
fortepiano plays an Alberti bass (lowest, highest, middle, highest) under the answer.

Original music, not copied from any piece or recording. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 132            # quarter notes per minute: a moderate minuet, 44 bars a minute
BARS = 8
BEATS_PER_BAR = 3

# question: home, away, home, open (on the dominant); answer: home, the fourth chord, the dominant seventh, home
CHORDS = ["D", "A7", "D", "A", "D", "G", "A7", "D"]

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range
RANGES = {
    "violin": (55, 105), "viola": (48, 93), "cello": (36, 81), "flute": (59, 98), "oboe": (58, 91),
    "clarinet": (50, 94), "bassoon": (34, 75), "horn": (35, 77), "trumpet": (54, 84), "timpani": (36, 61),
    "fortepiano": (29, 89),
}

# the harmonic series on D (D2 = 38): the only open notes of a natural horn or trumpet crooked in D
D_SERIES = {38, 50, 57, 62, 66, 69, 72, 74, 76, 78, 81}

_MELODY = [
    # bar 1 (D): up the home chord
    (0, 1, 69, 88), (1, 1, 74, 90), (2, 1, 78, 94),
    # bar 2 (A7)
    (3, 1, 76, 88), (4, 1, 79, 90), (5, 1, 73, 86),
    # bar 3 (D)
    (6, 1, 74, 88), (7, 1, 78, 90), (8, 1, 81, 96),
    # bar 4 (A): the question stops on E, over the dominant; a pickup A leads into the answer
    (9, 2, 76, 92), (11, 1, 69, 80),
    # bar 5 (D): the answer starts like the question
    (12, 1, 74, 90), (13, 1, 78, 92), (14, 1, 81, 94),
    # bar 6 (G)
    (15, 1, 79, 90), (16, 1, 83, 96), (17, 1, 79, 88),
    # bar 7 (A7)
    (18, 1, 78, 90), (19, 1, 76, 88), (20, 1, 73, 86),
    # bar 8 (D): home
    (21, 3, 74, 94),
]


def violin():
    return list(_MELODY)


def oboe():
    # doubles the violin in the answer (bars 5-8), from the pickup on
    return [(b, d, n, v - 6) for b, d, n, v in _MELODY if b >= 11]


def flute():
    # an echo of the question's last notes in bar 4, then the answer an octave above the violin
    echo = [(10, 0.5, 88, 70), (10.5, 0.5, 85, 70)]
    return echo + [(b, d, n + 12, v - 10) for b, d, n, v in _MELODY if b >= 12]


def clarinet():
    # soft held middle notes, one per bar: F#, G, F#, E, F#, G, E, F#
    notes = [66, 67, 66, 64, 66, 67, 64, 66]
    return [(bar * 3, 3, n, 60) for bar, n in enumerate(notes)]


def viola():
    # beats two and three of every bar: the "pah-pah" of the minuet
    pairs = {"D": (57, 62), "A7": (55, 61), "A": (57, 61), "G": (55, 59)}
    out = []
    for bar, ch in enumerate(CHORDS[:-1]):
        for beat in (1, 2):
            out += [(bar * 3 + beat, 0.8, n, 64) for n in pairs[ch]]
    return out + [(21, 3, 57, 66), (21, 3, 62, 66)]


def cello():
    # the bass on each downbeat: D, A, D, A, D, G, A, D
    roots = [50, 45, 50, 45, 50, 43, 45, 38]
    out = [(bar * 3, 1, n, 86) for bar, n in enumerate(roots[:-1])]
    return out + [(21, 3, 38, 90)]


def bassoon():
    # rests through the question except a three-note climb into bar 5, then doubles the cello an octave up
    climb = [(9, 1, 45, 72), (10, 1, 47, 74), (11, 1, 49, 76)]
    return climb + [(b, d, n + 12, v - 8) for b, d, n, v in cello() if b >= 12]


def horn():
    # natural horn in D: held D or A (harmonics 4 and 3), the pillars of the harmony
    notes = [62, 57, 62, 57, 62, 62, 57, 62]
    return [(bar * 3, 3, n, 70) for bar, n in enumerate(notes)]


def trumpet():
    # natural trumpet in D: a call on the first downbeat, the open A of the question, a fanfare into the close
    return [(0, 1, 74, 92), (9, 2, 69, 88), (18, 1, 69, 86), (19, 1, 69, 86), (20, 1, 76, 88), (21, 3, 74, 96)]


def timpani():
    # tuned to D and A: downbeats of bars 1, 4 and 7, a roll on A into the last bar, D to end
    hits = [(0, 1, 50, 96), (9, 1, 45, 90), (18, 1, 45, 90)]
    roll = [(20 + i * 0.25, 0.25, 45, 70 + i * 4) for i in range(4)]
    return hits + roll + [(21, 2, 50, 104)]


def fortepiano():
    # an Alberti bass under the answer: lowest, highest, middle, highest, in eighth notes
    shapes = {"D": (50, 57, 54), "G": (43, 50, 47), "A7": (45, 55, 49)}
    out = []
    for bar in range(4, 7):
        lo, hi, mid = shapes[CHORDS[bar]]
        seq = [lo, hi, mid, hi, mid, hi]
        out += [(bar * 3 + i * 0.5, 0.5, n, 62 + (6 if i == 0 else 0)) for i, n in enumerate(seq)]
    return out + [(21, 3, n, 70) for n in (38, 50, 54, 57)]


def parts():
    return {
        "violin": violin(), "viola": viola(), "cello": cello(), "flute": flute(), "oboe": oboe(),
        "clarinet": clarinet(), "bassoon": bassoon(), "horn": horn(), "trumpet": trumpet(), "timpani": timpani(),
        "fortepiano": fortepiano(),
    }


if __name__ == "__main__":
    # self-check: every note inside its instrument's range and the eight bars; brass only on the harmonic series in D
    end = BARS * BEATS_PER_BAR
    for name, notes in parts().items():
        lo, hi = RANGES[name]
        for b, d, n, v in notes:
            assert lo <= n <= hi, (name, b, n)
            assert 0 <= b and b + d <= end + 1e-9, (name, b, d)
            assert 1 <= v <= 127, (name, b, v)
            if name in ("horn", "trumpet"):
                assert n in D_SERIES, (name, b, n)
        print(f"{name:10s} {len(notes):3d} notes, lowest {min(n for _, _, n, _ in notes)}, "
              f"highest {max(n for _, _, n, _ in notes)}")

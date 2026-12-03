"""Chapter 0 explorer piece: "First Hearing", an eight-bar tune in C major written for the course, for a small
orchestra of ten: violin, cello, flute, oboe, clarinet, bassoon, French horn, trumpet, timpani and piano.

The layout is made for learning instruments by sound. The violin sings the first phrase (bars 1-4) and the oboe answers
with the second (bars 5-8), so the same kind of tune is heard in two colours. The flute adds a short run at the end of
bar 4 and a high descant over the oboe; the clarinet keeps a soft broken-chord murmur in the middle; the cello (with
the bassoon joining it in bars 5-8) plays the bass; the horn holds one quiet note per bar; the trumpet sounds a call in
bar 1 and leads the close; the timpani mark the strong beats with the home note (C) and the fifth below it (G); the
piano plays the off-beat chords. Solo any one of them, or take one out, and you hear its job.

Original music, not copied from any piece or recording. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 96             # quarter notes per minute: a calm walking pace
BARS = 8
BEATS_PER_BAR = 4

# home, away, further, home; then the answer: a minor-key turn, away, further, home
CHORDS = ["C", "F", "G7", "C", "Am", "F", "G7", "C"]

# chord tones (MIDI, in the clarinet's middle register) for the broken-chord murmur
_ARP = {"C": (60, 64, 67, 72), "F": (60, 65, 69, 72), "G7": (59, 62, 65, 67), "Am": (57, 60, 64, 69)}

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range (Vienna Symphonic Library Academy)
RANGES = {
    "violin": (55, 105), "cello": (36, 81), "flute": (59, 98), "oboe": (58, 91), "clarinet": (50, 94),
    "bassoon": (34, 75), "horn": (35, 77), "trumpet": (54, 84), "timpani": (36, 61), "piano": (21, 108),
}


def violin():
    # The first phrase: climbs the home chord, steps down, turns on the chord of G7 and settles on E.
    return [
        (0, 1, 72, 88), (1, 1, 76, 90), (2, 1.5, 79, 96), (3.5, 0.5, 76, 84),
        (4, 1.5, 77, 92), (5.5, 0.5, 76, 84), (6, 1, 74, 86), (7, 1, 72, 84),
        (8, 1, 71, 86), (9, 1, 74, 88), (10, 1, 79, 94), (11, 1, 77, 88),
        (12, 3, 76, 90),
    ]


def oboe():
    # The answer: starts on E, falls through A minor, rises to F, and comes home to C.
    return [
        (16, 1, 76, 88), (17, 1, 72, 86), (18, 1.5, 69, 90), (19.5, 0.5, 71, 82),
        (20, 1, 72, 88), (21, 1, 69, 86), (22, 2, 77, 94),
        (24, 1, 74, 88), (25, 1, 77, 90), (26, 1, 76, 88), (27, 1, 74, 86),
        (28, 4, 72, 92),
    ]


def flute():
    # A quick run down at the end of bar 4 (handing over to the oboe), then a high descant over the answer.
    run = [(13, 0.5, 88, 78), (13.5, 0.5, 86, 76), (14, 0.5, 84, 78), (14.5, 0.5, 83, 76), (15, 1, 79, 82)]
    descant = [(16, 2, 84, 72), (18, 2, 81, 70), (20, 2, 81, 72), (22, 2, 84, 74),
               (24, 2, 83, 74), (26, 2, 86, 76), (28, 4, 84, 78)]
    return run + descant


def clarinet():
    # Soft broken chords in eighth notes, up and down, one chord per bar (the last bar holds).
    out = []
    for bar, ch in enumerate(CHORDS[:-1]):
        a = _ARP[ch]
        seq = [a[0], a[1], a[2], a[3], a[2], a[1], a[0], a[1]]
        out += [(bar * 4 + i * 0.5, 0.5, n, 60 + (6 if i % 2 == 0 else 0)) for i, n in enumerate(seq)]
    return out + [(28, 4, 64, 62)]


def cello():
    # The bass: the root of each chord on beat 1, another chord note on beat 3; a step up into the last bar.
    line = [(48, 43), (41, 48), (43, 50), (48, 43), (45, 52), (41, 48), (43, 47)]
    out = []
    for bar, (a, b) in enumerate(line):
        out += [(bar * 4, 2, a, 86), (bar * 4 + 2, 2, b, 80)]
    return out + [(28, 4, 36, 88)]


def bassoon():
    # Silent for the first phrase except a three-note climb into bar 5; then it doubles the cello's bass.
    lead_in = [(13, 1, 43, 74), (14, 1, 45, 76), (15, 1, 47, 78)]
    return lead_in + [(b, d, n, v - 6) for b, d, n, v in cello() if b >= 16]


def horn():
    # One soft held note per bar, moving as little as possible: E, F, D, E, E, F, F, E.
    notes = [64, 65, 62, 64, 64, 65, 65, 64]
    return [(bar * 4, 4, n, 66) for bar, n in enumerate(notes)]


def trumpet():
    # A call in bar 1 (short-short-long, the notes of the home chord) and the close in bars 7-8.
    return [
        (0, 0.75, 67, 92), (0.75, 0.25, 67, 84), (1, 1, 72, 94), (2, 2, 76, 96),
        (24, 1, 67, 88), (25, 1, 71, 88), (26, 1, 74, 92), (27, 1, 71, 86), (28, 4, 72, 98),
    ]


def timpani():
    # The home note C (C3) and the G below it (G2) on strong beats; a short roll on G leads into the last chord.
    hits = [(0, 1, 48, 96), (8, 1, 43, 90), (10, 1, 43, 84), (12, 1, 48, 92), (24, 1, 43, 90)]
    roll = [(27 + i * 0.25, 0.25, 43, 70 + i * 3) for i in range(4)]
    return hits + roll + [(28, 2, 48, 104)]


def piano():
    # Off-beat chords on beats 2 and 4 of every bar (the last bar: one held chord).
    voicing = {"C": (60, 64, 67), "F": (60, 65, 69), "G7": (59, 62, 65), "Am": (60, 64, 69)}
    out = []
    for bar, ch in enumerate(CHORDS[:-1]):
        for beat in (1, 3):
            out += [(bar * 4 + beat, 0.5, n, 62) for n in voicing[ch]]
    return out + [(28, 4, n, 70) for n in (48, 60, 64, 67, 72)]


def parts():
    return {
        "violin": violin(), "cello": cello(), "flute": flute(), "oboe": oboe(), "clarinet": clarinet(),
        "bassoon": bassoon(), "horn": horn(), "trumpet": trumpet(), "timpani": timpani(), "piano": piano(),
    }


if __name__ == "__main__":
    # self-check: every note inside its instrument's range and inside the eight bars
    end = BARS * BEATS_PER_BAR
    for name, notes in parts().items():
        lo, hi = RANGES[name]
        for b, d, n, v in notes:
            assert lo <= n <= hi, (name, b, n)
            assert 0 <= b and b + d <= end + 1e-9, (name, b, d)
            assert 1 <= v <= 127, (name, b, v)
        print(f"{name:9s} {len(notes):3d} notes, lowest {min(n for _, _, n, _ in notes)}, "
              f"highest {max(n for _, _, n, _ in notes)}")

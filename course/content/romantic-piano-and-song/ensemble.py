"""Chapter 6 explorer piece: "A Dance, a Song and a Dream for the Course", twelve bars in 3/4 written for the course,
for a Paris piano of about 1840, a low male voice and the orchestra of the Symphonie fantastique's years: violin,
viola, cello, double bass, flute, oboe, cor anglais, clarinet, bassoon, valved horn, ophicleide, timpani, piano
and voice.

Bars 1-4, the dance: the piano's right hand plays a tune of its own in A minor (not Chopin's notes) with the loudest
note of each bar on the second beat, as a mazurka often leans; the left hand strikes a bare fifth, A and E, on every
downbeat, and the cello, bassoon and double bass hold the same low notes under it (a pedal point, a drone).
Bars 5-8, the song: the voice sings a four-bar phrase in C major over the piano, bass note on the beat and soft
chords after it. Bars 9-12, the dream: flute and violin play a long-breathed tune, the cor anglais shadows its fall
below, the valved horn slides through two notes a natural horn in C could not play open, the ophicleide (played by
a General MIDI tuba as a stand-in) holds the bass, and the timpani, tuned to C and G, roll into the last chord.

Original music, not copied from any piece or recording. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 120            # quarter notes per minute: 40 bars of 3/4 a minute
BARS = 12
BEATS_PER_BAR = 3

# dance (A minor over a drone), song (C major), dream (C major)
CHORDS = ["Am", "E", "Am", "E", "C", "Am", "G7", "C", "C", "F", "G7", "C"]

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range
RANGES = {
    "violin": (55, 105), "viola": (48, 93), "cello": (36, 81), "bass": (28, 67), "flute": (59, 98),
    "oboe": (58, 91), "cor-anglais": (52, 81), "clarinet": (50, 94), "bassoon": (34, 75), "horn": (35, 77),
    "ophicleide": (26, 67), "timpani": (36, 61), "piano": (21, 105), "voice": (40, 67),
}

# the harmonic series on C (C2 = 36): the open notes of a natural horn crooked in C; the valved horn leaves it
C_SERIES = {36, 48, 55, 60, 64, 67, 70, 72, 74, 76, 79, 82, 84}

# bars 1-4: the dance tune, loudest note on beat 2 of each bar (velocity 100 against 70-74)
_DANCE = [
    (0.0, 0.75, 69, 70), (0.75, 0.25, 71, 70), (1.0, 1.0, 72, 100), (2.0, 1.0, 76, 72),     # bar 1 (Am)
    (3.0, 0.75, 74, 70), (3.75, 0.25, 72, 70), (4.0, 1.0, 71, 100), (5.0, 1.0, 69, 72),     # bar 2 (E)
    (6.0, 0.75, 72, 70), (6.75, 0.25, 74, 70), (7.0, 1.0, 76, 100), (8.0, 1.0, 81, 74),     # bar 3 (Am)
    (9.0, 1.0, 80, 72), (10.0, 1.0, 76, 100), (11.0, 1.0, 69, 70),                         # bar 4 (E)
]

# bars 5-8: the song, a four-bar phrase in a low male range, ending on the home note
_SONG = [
    (12.0, 1.0, 55, 80), (13.0, 1.0, 60, 82), (14.0, 1.0, 62, 80),      # bar 5 (C)
    (15.0, 2.0, 64, 84), (17.0, 1.0, 62, 80),                          # bar 6 (Am)
    (18.0, 1.0, 65, 82), (19.0, 1.0, 64, 80), (20.0, 1.0, 62, 80),      # bar 7 (G7)
    (21.0, 3.0, 60, 82),                                               # bar 8 (C)
]

# bars 9-12: the dream tune (violin at this pitch, flute an octave higher)
_DREAM = [
    (24.0, 1.5, 72, 84), (25.5, 0.5, 76, 84), (26.0, 1.0, 79, 88),      # bar 9 (C)
    (27.0, 2.0, 81, 92), (29.0, 1.0, 79, 86),                          # bar 10 (F)
    (30.0, 1.0, 77, 84), (31.0, 1.0, 76, 82), (32.0, 1.0, 74, 80),      # bar 11 (G7)
    (33.0, 3.0, 72, 84),                                               # bar 12 (C)
]

_DREAM_ROOTS = [36, 41, 43, 36]          # C2 F2 G2 C2


def violin():
    return list(_DREAM)


def viola():
    # soft inner notes under the dream
    return [(24 + 3 * i, 3, n, 52) for i, n in enumerate((55, 57, 55, 55))]


def cello():
    # the drone (A2, held through the dance), long roots under the song, then the dream's roots an octave up
    out = [(0, 12, 45, 52)]
    out += [(12 + 3 * i, 3, n, 50) for i, n in enumerate((48, 45, 43, 48))]
    return out + [(24 + 3 * i, 3, r + 12, 54) for i, r in enumerate(_DREAM_ROOTS)]


def bass():
    # the drone an octave below the cello, then the dream's roots
    return [(0, 12, 33, 46)] + [(24 + 3 * i, 3, r, 56) for i, r in enumerate(_DREAM_ROOTS)]


def flute():
    return [(b, d, n + 12, v - 6) for b, d, n, v in _DREAM]


def oboe():
    # held notes in the middle of the dream's chords
    return [(24 + 3 * i, 3, n, 50) for i, n in enumerate((64, 65, 65, 64))]


def cor_anglais():
    # shadows the dream tune's fall, a sixth below, in bars 11-12
    return [(30, 1, 65, 70), (31, 1, 64, 68), (32, 1, 62, 66), (33, 3, 60, 66)]


def clarinet():
    return [(24 + 3 * i, 3, n, 50) for i, n in enumerate((60, 60, 59, 60))]


def bassoon():
    # the drone's E3 through the dance, then the dream's roots an octave up
    return [(0, 12, 52, 48)] + [(24 + 3 * i, 3, n, 56) for i, n in enumerate((48, 53, 55, 48))]


def horn():
    # valved horn: E4 and F4, then D4, C#4, D4 (C#4 and D4 are not open notes of a natural horn in C), C4 to end
    return [(24, 3, 64, 66), (27, 3, 65, 66), (30, 1, 62, 64), (31, 1, 61, 64), (32, 1, 62, 64), (33, 3, 60, 66)]


def ophicleide():
    # the bass of the dream (a General MIDI tuba plays it: no ophicleide sound exists in the set)
    return [(24 + 3 * i, 3, r, 70) for i, r in enumerate(_DREAM_ROOTS)]


def timpani():
    # tuned to C and G: strokes on the dream's downbeats, a roll on G, C to finish
    roll = [(31.5 + i * 0.25, 0.25, 43, 58 + i * 4) for i in range(6)]
    return [(24, 1, 36, 80), (27, 1, 36, 70), (30, 1, 43, 78)] + roll + [(33, 1.5, 36, 90)]


def piano():
    out = []
    # the dance: the tune, and a bare fifth A2-E3 on each downbeat (the drone)
    out += list(_DANCE)
    for bar in range(4):
        out += [(bar * 3, 3, 45, 62), (bar * 3, 3, 52, 58)]
    # the song: bass note on the beat, soft chords on beats 2 and 3
    song = [(48, (60, 64, 67)), (45, (60, 64, 69)), (43, (59, 62, 65)), (48, (60, 64, 67))]
    for i, (lo, ch) in enumerate(song):
        b = 12 + 3 * i
        out.append((b, 1, lo, 64))
        out += [(b + k, 1, n, 50) for k in (1, 2) for n in ch]
    # the dream: one soft C-major chord under the last bar
    out += [(33, 3, n, 58) for n in (36, 48, 60, 64, 67)]
    return out


def voice():
    return list(_SONG)


def parts():
    return {
        "violin": violin(), "viola": viola(), "cello": cello(), "bass": bass(), "flute": flute(), "oboe": oboe(),
        "cor-anglais": cor_anglais(), "clarinet": clarinet(), "bassoon": bassoon(), "horn": horn(),
        "ophicleide": ophicleide(), "timpani": timpani(), "piano": piano(), "voice": voice(),
    }


if __name__ == "__main__":
    # self-check: every note inside its instrument's range and the twelve bars; the dance's loudest note on beat 2;
    # the valved horn plays at least one note outside the harmonic series on C (the point of valves)
    end = BARS * BEATS_PER_BAR
    for name, notes in parts().items():
        lo, hi = RANGES[name]
        for b, d, n, v in notes:
            assert lo <= n <= hi, (name, b, n)
            assert 0 <= b and b + d <= end + 1e-9, (name, b, d)
            assert 1 <= v <= 127, (name, b, v)
        print(f"{name:12s} {len(notes):3d} notes, lowest {min(n for _, _, n, _ in notes)}, "
              f"highest {max(n for _, _, n, _ in notes)}")
    for bar in range(4):
        notes = [x for x in _DANCE if bar * 3 <= x[0] < bar * 3 + 3]
        assert max(notes, key=lambda x: x[3])[0] == bar * 3 + 1, bar
    assert any(n not in C_SERIES for _, _, n, _ in horn())
    print("dance accents on beat 2: ok; valved horn leaves the harmonic series: ok")

"""Chapter 5 explorer piece: "A Storm and a Song for the Course", eight bars in C minor written for the course, for
Beethoven's orchestra of about 1808 and a song at the piano: violin, viola, cello, double bass, flute, oboe, clarinet,
bassoon, natural horn, natural trumpet, timpani, piano and a low male voice.

Bars 1-4, the storm: the violin plays a short-short-short-long figure of its own (not Beethoven's notes) twice, a
step apart, over string tremolo and a pounding bass; the woodwinds answer it; the horn and trumpet play only notes of
the harmonic series on C, as valveless instruments did; the timpani are tuned to C and G. Bars 5-8, the song: the
voice sings a four-bar phrase over the piano, whose left hand keeps a broken-octave tremolo (as in the Pathetique's
Allegro, scene 4) and whose right hand strikes soft chords; the strings fall to long notes; the piece closes in
C major.

Original music, not copied from any piece or recording. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 112            # quarter notes per minute: 28 bars a minute
BARS = 8
BEATS_PER_BAR = 4

# storm: home, dominant, home, the sixth chord; song: the fourth chord, dominant, dominant seventh, home (major)
CHORDS = ["Cm", "G", "Cm", "Ab", "Fm", "G", "G7", "C"]

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range
RANGES = {
    "violin": (55, 105), "viola": (48, 93), "cello": (36, 81), "bass": (28, 67), "flute": (59, 98),
    "oboe": (58, 91), "clarinet": (50, 94), "bassoon": (34, 75), "horn": (35, 77), "trumpet": (54, 84),
    "timpani": (36, 61), "piano": (24, 96), "voice": (40, 67),
}

# the harmonic series on C (C2 = 36): the only open notes of a natural horn or trumpet crooked in C
C_SERIES = {36, 48, 55, 60, 64, 67, 70, 72, 74, 76, 79, 82, 84}

# bars 1-4, the violin's figure: three quick notes and a long one, twice, then a falling answer
_STORM = [
    # bar 1 (Cm): rest, quick G G G, long C
    (0.5, 0.5, 67, 96), (1.0, 0.5, 67, 96), (1.5, 0.5, 67, 96), (2.0, 2.0, 72, 100),
    # bar 2 (G): rest, quick A-flat x3, long B
    (4.5, 0.5, 68, 96), (5.0, 0.5, 68, 96), (5.5, 0.5, 68, 96), (6.0, 2.0, 71, 100),
    # bar 3 (Cm): climbing
    (8.0, 1.0, 72, 96), (9.0, 1.0, 75, 98), (10.0, 1.0, 79, 102), (11.0, 1.0, 84, 106),
    # bar 4 (Ab): falling to rest
    (12.0, 1.0, 80, 100), (13.0, 1.0, 77, 96), (14.0, 2.0, 72, 90),
]

# bars 5-8, the voice: a four-bar phrase in a low male range, ending on the home note in major
_SONG = [
    (16.0, 1.5, 53, 80), (17.5, 0.5, 56, 80), (18.0, 1.0, 60, 84), (19.0, 1.0, 58, 80),      # bar 5 (Fm)
    (20.0, 2.0, 55, 82), (22.0, 1.0, 59, 80), (23.0, 1.0, 62, 84),                          # bar 6 (G)
    (24.0, 1.5, 65, 86), (25.5, 0.5, 62, 80), (26.0, 1.0, 59, 78), (27.0, 1.0, 55, 76),      # bar 7 (G7)
    (28.0, 4.0, 48, 80),                                                                     # bar 8 (C)
]

_ROOTS = [36, 43, 36, 44, 41, 43, 43, 36]      # C2 G2 C2 Ab2 F2 G2 G2 C2


def violin():
    # the storm's figure; in the song a long soft note per bar
    held = [(16 + 4 * i, 4, n, 56) for i, n in enumerate((68, 67, 65, 64))]
    return list(_STORM) + held


def viola():
    # tremolo: the chord's middle note repeated in sixteenths through the storm; long notes in the song
    mids = [63, 62, 63, 63]
    out = []
    for bar, n in enumerate(mids):
        out += [(bar * 4 + k * 0.25, 0.25, n, 70) for k in range(16)]
    return out + [(16 + 4 * i, 4, n, 52) for i, n in enumerate((60, 62, 62, 60))]


def cello():
    # the root on every beat in the storm (eighth notes, pounding); held roots in the song
    out = []
    for bar in range(4):
        out += [(bar * 4 + k * 0.5, 0.5, _ROOTS[bar] + 12, 84) for k in range(8)]
    return out + [(16 + 4 * i, 4, _ROOTS[4 + i] + 12, 56) for i in range(4)]


def bass():
    # doubles the cello an octave lower (sounding), on the beats only
    out = []
    for bar in range(4):
        out += [(bar * 4 + k, 1, _ROOTS[bar], 84) for k in range(4)]
    return out + [(16 + 4 * i, 4, _ROOTS[4 + i], 54) for i in range(4)]


def flute():
    # answers the violin's long notes from above, then the last note an octave up in the song's close
    return [(2.5, 1.5, 84, 78), (6.5, 1.5, 83, 78), (11.0, 1.0, 91, 84), (28.0, 4.0, 84, 60)]


def oboe():
    # doubles the climb of bar 3 and the fall of bar 4
    return [(b, d, n, v - 14) for b, d, n, v in _STORM if 8 <= b < 16]


def clarinet():
    # soft held middle notes, one per bar, all through
    notes = [63, 62, 63, 60, 60, 62, 65, 64]
    return [(bar * 4, 4, n, 58) for bar, n in enumerate(notes)]


def bassoon():
    # doubles the cello's roots on beats one and three in the storm; a rising line under the song's bar 7
    out = [(bar * 4 + k, 2, _ROOTS[bar] + 12, 72) for bar in range(4) for k in (0, 2)]
    return out + [(24, 1, 43, 60), (25, 1, 47, 60), (26, 1, 50, 60), (27, 1, 53, 60), (28, 4, 48, 62)]


def horn():
    # natural horn in C: the long notes of the storm on G and C, a held G under the song, C to end
    return [(2, 2, 67, 86), (6, 2, 67, 86), (8, 4, 60, 82), (12, 4, 60, 76), (20, 8, 55, 54), (28, 4, 60, 64)]


def trumpet():
    # natural trumpet in C: punches on the storm's long notes, a fanfare into the last bar
    return [(2, 1, 72, 96), (6, 1, 67, 96), (11, 1, 72, 100), (26, 1, 67, 70), (27, 1, 72, 74), (28, 4, 72, 80)]


def timpani():
    # tuned to C and G: the storm's downbeats, a roll on G before the end, C to finish
    hits = [(0, 1, 48, 96), (2, 1, 48, 100), (4, 1, 43, 96), (6, 1, 43, 100), (8, 1, 48, 96), (12, 1, 48, 92)]
    roll = [(26 + i * 0.25, 0.25, 43, 60 + i * 3) for i in range(8)]
    return hits + roll + [(28, 2, 48, 90)]


def piano():
    # the song's accompaniment: left hand a broken-octave tremolo on each root, right hand soft chords on the beat
    out = []
    chords = {"Fm": (60, 65, 68), "G": (59, 62, 67), "G7": (59, 62, 65), "C": (60, 64, 67)}
    for i in range(4):
        bar = 4 + i
        lo = _ROOTS[bar]
        if bar < 7:
            out += [(bar * 4 + k * 0.5, 0.5, lo if k % 2 == 0 else lo + 12, 58) for k in range(8)]
            out += [(bar * 4 + k, 1, n, 54) for k in range(4) for n in chords[CHORDS[bar]]]
        else:
            out += [(28, 4, n, 62) for n in (lo, lo + 12) + chords["C"]]
    return out


def voice():
    return list(_SONG)


def parts():
    return {
        "violin": violin(), "viola": viola(), "cello": cello(), "bass": bass(), "flute": flute(), "oboe": oboe(),
        "clarinet": clarinet(), "bassoon": bassoon(), "horn": horn(), "trumpet": trumpet(), "timpani": timpani(),
        "piano": piano(), "voice": voice(),
    }


if __name__ == "__main__":
    # self-check: every note inside its instrument's range and the eight bars; brass only on the harmonic series in C
    end = BARS * BEATS_PER_BAR
    for name, notes in parts().items():
        lo, hi = RANGES[name]
        for b, d, n, v in notes:
            assert lo <= n <= hi, (name, b, n)
            assert 0 <= b and b + d <= end + 1e-9, (name, b, d)
            assert 1 <= v <= 127, (name, b, v)
            if name in ("horn", "trumpet"):
                assert n in C_SERIES, (name, b, n)
        print(f"{name:10s} {len(notes):3d} notes, lowest {min(n for _, _, n, _ in notes)}, "
              f"highest {max(n for _, _, n, _ in notes)}")

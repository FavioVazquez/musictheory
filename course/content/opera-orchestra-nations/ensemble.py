"""Chapter 7 explorer piece: "A Scene for the Course", sixteen short bars written for the course, for an orchestra of
about 1880 and two opera voices: violin, viola, cello, double bass, flute, oboe, cor anglais, clarinet, bassoon, valved
horn, trumpet, trombone, tuba, timpani, harp, tenor and soprano.

Bars 1-8, in D minor: the cello and double bass play a habanera bass (a long note, a short one, two even notes: dum,
da-dum dum, as in scene 4) under a tune of the cor anglais; the harp plucks each chord upward; the clarinet and viola
hold soft middle notes; the tuba enters in bar 5. Bars 9-16, in D major: the tenor sings a four-bar phrase, then the
soprano sings the same phrase an octave higher (as in scene 1) and closes it; the violins tremble on the chord; the
valved horn plays a line with notes outside one harmonic series (C sharp), which a natural horn could not play
cleanly; trombones and tuba hold the chords; the flute doubles the soprano an octave up; trumpet and timpani mark the
close.

Original music, not copied from any piece or recording. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 72             # quarter notes per minute, the habanera's slow two
BARS = 16
BEATS_PER_BAR = 2

CHORDS = ["Dm", "Dm", "A7", "A7", "A7", "A7", "Dm", "Dm",
          "D", "D", "A7", "A7", "D", "D", "A7", "D"]

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range
RANGES = {
    "violin": (55, 105), "viola": (48, 93), "cello": (36, 81), "bass": (28, 67), "flute": (59, 98),
    "oboe": (58, 91), "coranglais": (52, 81), "clarinet": (50, 94), "bassoon": (34, 75), "horn": (35, 77),
    "trumpet": (54, 84), "trombone": (40, 77), "tuba": (26, 67), "timpani": (36, 61), "harp": (23, 102),
    "tenor": (46, 72), "soprano": (60, 84),
}

# per chord: habanera bass (root, fifth, third, fifth), harp arpeggio, low root
_BASS = {"Dm": (50, 57, 53, 57), "D": (50, 57, 54, 57), "A7": (45, 52, 49, 52)}
_HARP = {"Dm": (62, 65, 69), "D": (62, 66, 69), "A7": (61, 64, 67)}
_ROOT = {"Dm": 38, "D": 38, "A7": 33}          # D2, A1


def _bar(i):
    return i * BEATS_PER_BAR


def cello():
    # the habanera bass in every bar: a dotted eighth, a sixteenth, two eighths
    out = []
    for i, ch in enumerate(CHORDS):
        r, f, t, f2 = _BASS[ch]
        b = _bar(i)
        out += [(b, 0.75, r, 84), (b + 0.75, 0.25, f, 72), (b + 1.0, 0.5, t, 76), (b + 1.5, 0.5, f2, 76)]
    return out


def bass():
    # the root on each downbeat, a beat long
    return [(_bar(i), 1, _ROOT[ch], 80) for i, ch in enumerate(CHORDS)]


def harp():
    # each chord plucked upward on the second beat
    out = []
    for i, ch in enumerate(CHORDS):
        a, b_, c = _HARP[ch]
        b = _bar(i) + 1
        out += [(b, 0.25, a, 70), (b + 0.25, 0.25, b_, 70), (b + 0.5, 0.5, c, 74)]
    return out


def coranglais():
    # the tune of bars 1-8, in D minor
    return [(0, 1, 69, 86), (1, 0.5, 65, 82), (1.5, 0.5, 64, 80), (2, 2, 62, 84),
            (4, 1, 64, 84), (5, 1, 67, 86), (6, 2, 64, 82),
            (8, 1, 73, 90), (9, 1, 69, 86), (10, 1, 67, 84), (11, 1, 64, 82),
            (12, 1, 65, 84), (13, 1, 64, 80), (14, 2, 62, 82)]


def clarinet():
    # soft held middle notes in bars 1-8
    return [(0, 4, 65, 54), (4, 8, 64, 54), (12, 4, 65, 54)]


def viola():
    # a held A under bars 1-8, then the chord's middle note in eighths (a soft pulse) in bars 9-16
    out = [(0, 16, 57, 50)]
    mids = {"D": 62, "A7": 61}
    for i in range(8, 16):
        n = mids[CHORDS[i]]
        out += [(_bar(i) + k * 0.5, 0.5, n, 52) for k in range(4)]
    return out


def tuba():
    # enters in bar 5 under the cor anglais; the root on each downbeat to the end
    return [(_bar(i), 1.5, _ROOT[ch], 72) for i, ch in enumerate(CHORDS) if i >= 4]


_PHRASE = [(0, 1, 57), (1, 1, 62), (2, 1.5, 66), (3.5, 0.5, 64), (4, 1, 64), (5, 1, 67), (6, 2, 64)]


def tenor():
    # bars 9-12: the phrase, ending on E over the A7 chord
    return [(16 + b, d, n, 84) for b, d, n in _PHRASE]


def soprano():
    # bars 13-16: the same phrase an octave higher, its last note changed to close on D
    first = [(24 + b, d, n + 12, 84) for b, d, n in _PHRASE[:-1]]
    return first + [(30, 2, 74, 86)]


def flute():
    # doubles the soprano an octave higher in bars 13-16
    return [(b, d, n + 12, v - 20) for b, d, n, v in soprano()]


def violin():
    # bars 9-16: a soft tremolo on a high chord note, sixteenths
    tops = {"D": 74, "A7": 73}
    out = []
    for i in range(8, 16):
        out += [(_bar(i) + k * 0.25, 0.25, tops[CHORDS[i]], 50) for k in range(8)]
    return out


def oboe():
    # holds the A above middle C through bars 9-16, then the last bar's F sharp
    return [(16, 14, 69, 52), (30, 2, 66, 56)]


def bassoon():
    # doubles the bass an octave higher on the downbeats of bars 9-16
    return [(_bar(i), 1, _ROOT[CHORDS[i]] + 12, 66) for i in range(8, 16)]


def horn():
    # valved horn: a line in bars 9-16 with C sharp (61), outside the harmonic series a natural horn in D plays
    return [(16, 4, 57, 70), (20, 2, 55, 70), (22, 2, 61, 74), (24, 2, 57, 70), (26, 2, 66, 72), (28, 2, 64, 72),
            (30, 2, 62, 76)]


def trombone():
    # held chords on the downbeats of bars 9-16 (root and fifth)
    out = []
    for i in range(8, 16):
        r = _ROOT[CHORDS[i]] + 12
        out += [(_bar(i), 2, r, 62), (_bar(i), 2, r + 7, 60)]
    return out


def trumpet():
    # a call into the close
    return [(28, 1, 69, 80), (29, 1, 73, 84), (30, 2, 74, 90)]


def timpani():
    # tuned to D and A: downbeats of bars 8 and 12, a roll on A in bar 15, D to end
    roll = [(28 + i * 0.25, 0.25, 45, 56 + i * 4) for i in range(8)]
    return [(14, 1, 50, 84), (22, 1, 45, 84)] + roll + [(30, 2, 50, 96)]


def parts():
    return {
        "violin": violin(), "viola": viola(), "cello": cello(), "bass": bass(), "flute": flute(), "oboe": oboe(),
        "coranglais": coranglais(), "clarinet": clarinet(), "bassoon": bassoon(), "horn": horn(),
        "trumpet": trumpet(), "trombone": trombone(), "tuba": tuba(), "timpani": timpani(), "harp": harp(),
        "tenor": tenor(), "soprano": soprano(),
    }


if __name__ == "__main__":
    # self-check: every note inside its instrument's range and the sixteen bars
    end = BARS * BEATS_PER_BAR
    assert len(CHORDS) == BARS
    for name, notes in parts().items():
        lo, hi = RANGES[name]
        for b, d, n, v in notes:
            assert lo <= n <= hi, (name, b, n)
            assert 0 <= b and b + d <= end + 1e-9, (name, b, d)
            assert 1 <= v <= 127, (name, b, v)
        print(f"{name:10s} {len(notes):3d} notes, lowest {min(n for _, _, n, _ in notes)}, "
              f"highest {max(n for _, _, n, _ in notes)}")

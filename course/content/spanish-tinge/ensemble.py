"""Chapter 9 explorer piece: "Habanera for Three Cities", sixteen bars in 2/4 written for the course, for the dance
bands of the chapter cut down to the instruments the page can show: a choro group (flute, cavaquinho, guitar), a
tango band (bandoneón, violin), the piano, and two Cuban percussion instruments (güiro, claves).

Bars 1-8: the flute has the tune over the guitar's habanera bass (a long note, a short one, then two even notes:
pulses 1, 4, 5 and 7 of eight); the piano holds the bass note and strikes chords on pulses 5 and 7; the cavaquinho
strums on the cinquillo (pulses 1, 3, 4, 6, 7); the bandoneón holds soft chords; the claves play the tresillo
(pulses 1, 4, 7) and the güiro scrapes long and short.
Bars 9-16: the violin takes the tune and the bandoneón answers it in the gaps; everything else goes on.
Key D minor; chords Dm Dm A7 A7 A7 A7 Dm Dm | Gm Gm Dm Dm A7 A7 Dm Dm.

Original music, not copied from any piece or recording. Notes are sounding pitch (MIDI numbers: middle C = 60); the
percussion parts use General MIDI drum keys (73 short güiro, 74 long güiro, 75 claves).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat, one beat
= one quarter note (two beats to a 2/4 bar; one pulse = a sixteenth = 0.25 beat).
"""
from __future__ import annotations

TEMPO = 72             # quarter notes per minute: a 2/4 bar every 1.67 s, "very slow march time" as in Joplin's Solace
BARS = 16
BEATS_PER_BAR = 2

CHORDS = ["Dm", "Dm", "A7", "A7", "A7", "A7", "Dm", "Dm", "Gm", "Gm", "Dm", "Dm", "A7", "A7", "Dm", "Dm"]

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range; None = unpitched. The cavaquinho's
# is a playing check only: chapter.json shows no range for it (no published top note)
RANGES = {"flute": (59, 98), "violin": (55, 105), "bandoneon": (36, 93), "cavaquinho": (62, 86),
          "guitar": (40, 83), "piano": (21, 108), "guiro": None, "claves": None}

# per chord: guitar bass (root, fifth, octave), piano chord, cavaquinho chord, bandoneón chord
VOICING = {
    "Dm": dict(bass=(50, 57, 62), piano=(62, 65, 69), cavaco=(69, 74, 77), band=(57, 62, 65)),
    "A7": dict(bass=(45, 52, 57), piano=(61, 64, 67), cavaco=(67, 73, 76), band=(55, 61, 64)),
    "Gm": dict(bass=(43, 50, 55), piano=(62, 67, 70), cavaco=(67, 70, 74), band=(55, 58, 62)),
}

_FLUTE = [   # bars 1-8 (beats 0-16)
    (0, .75, 81, 84), (.75, .25, 82, 80), (1, .5, 81, 82), (1.5, .5, 77, 80),       # bar 1
    (2, 1.5, 74, 82), (3.5, .5, 76, 78),                                           # bar 2
    (4, .75, 77, 82), (4.75, .25, 76, 78), (5, .5, 73, 80), (5.5, .5, 76, 78),     # bar 3
    (6, 1.5, 81, 86), (7.5, .5, 79, 80),                                           # bar 4
    (8, .75, 77, 82), (8.75, .25, 79, 78), (9, .5, 81, 82), (9.5, .5, 79, 80),     # bar 5
    (10, .5, 76, 80), (10.5, .5, 73, 78), (11, 1, 69, 80),                         # bar 6
    (12, .75, 74, 82), (12.75, .25, 76, 78), (13, .5, 77, 80), (13.5, .5, 76, 78), # bar 7
    (14, 2, 74, 82),                                                               # bar 8
]
_VIOLIN = [  # bars 9-16 (beats 16-32)
    (16, .75, 79, 84), (16.75, .25, 81, 80), (17, .5, 82, 84), (17.5, .5, 79, 80), # bar 9
    (18, 1.5, 74, 82), (19.5, .5, 77, 78),                                         # bar 10
    (20, .75, 81, 84), (20.75, .25, 79, 80), (21, .5, 77, 80), (21.5, .5, 74, 78), # bar 11
    (22, 1.5, 69, 80), (23.5, .5, 74, 78),                                         # bar 12
    (24, .75, 76, 82), (24.75, .25, 77, 78), (25, .5, 79, 82), (25.5, .5, 76, 78), # bar 13
    (26, .5, 73, 80), (26.5, .5, 76, 80), (27, 1, 81, 86),                         # bar 14
    (28, .75, 77, 82), (28.75, .25, 76, 78), (29, .5, 73, 80), (29.5, .5, 76, 78), # bar 15
    (30, 2, 74, 84),                                                               # bar 16
]


def flute():
    return list(_FLUTE)


def violin():
    return list(_VIOLIN)


def guitar():
    """The habanera bass: root (pulses 1-3), fifth (pulse 4), octave (5-6), fifth (7-8)."""
    out = []
    for bar, ch in enumerate(CHORDS):
        r, f, o = VOICING[ch]["bass"]
        b0 = 2 * bar
        out += [(b0, .75, r, 84), (b0 + .75, .25, f, 72), (b0 + 1, .5, o, 76), (b0 + 1.5, .5, f, 74)]
    return out


def piano():
    """The bass note an octave down, held through pulses 1-4; chords on pulses 5 and 7."""
    out = []
    for bar, ch in enumerate(CHORDS):
        r = VOICING[ch]["bass"][0] - 12
        b0 = 2 * bar
        out.append((b0, 1, r, 70))
        out += [(b0 + 1, .45, n, 60) for n in VOICING[ch]["piano"]]
        out += [(b0 + 1.5, .45, n, 56) for n in VOICING[ch]["piano"]]
    return out


def cavaquinho():
    """Strummed chords, high, on the cinquillo: pulses 1, 3, 4, 6, 7 (beats 0, .5, .75, 1.25, 1.5)."""
    out = []
    for bar, ch in enumerate(CHORDS):
        b0 = 2 * bar
        for off, ln, v in ((0, .5, 64), (.5, .25, 54), (.75, .5, 58), (1.25, .25, 54), (1.5, .5, 58)):
            out += [(b0 + off, ln, n, v) for n in VOICING[ch]["cavaco"]]
    return out


def bandoneon():
    """Bars 1-8: soft chords held a bar each; bars 9-16: short answers where the violin holds a note."""
    out = []
    for bar in range(8):
        out += [(2 * bar, 2, n, 50) for n in VOICING[CHORDS[bar]]["band"]]
    answers = [  # (beat, length, midi): in bars 10, 12, 14, 16
        (18.5, .25, 62), (18.75, .25, 65), (19, .5, 69),
        (22.5, .25, 65), (22.75, .25, 64), (23, .5, 62),
        (27.25, .25, 64), (27.5, .25, 67), (27.75, .25, 69),
        (30.5, .5, 69), (31, .5, 65), (31.5, .5, 62),
    ]
    out += [(b, ln, p, 72) for b, ln, p in answers]
    return out


def guiro():
    """A long scrape on each beat, two short ones between (GM 74 long, 73 short)."""
    out = []
    for bar in range(BARS):
        b0 = 2 * bar
        out += [(b0, .5, 74, 62), (b0 + .5, .25, 73, 50), (b0 + .75, .25, 73, 50),
                (b0 + 1, .5, 74, 62), (b0 + 1.5, .25, 73, 50), (b0 + 1.75, .25, 73, 50)]
    return out


def claves():
    """The tresillo: pulses 1, 4 and 7 of every bar (beats 0, .75, 1.5)."""
    out = []
    for bar in range(BARS):
        b0 = 2 * bar
        out += [(b0, .25, 75, 92), (b0 + .75, .25, 75, 88), (b0 + 1.5, .25, 75, 88)]
    return out


def parts():
    return {"flute": flute(), "violin": violin(), "bandoneon": bandoneon(), "cavaquinho": cavaquinho(),
            "guitar": guitar(), "piano": piano(), "guiro": guiro(), "claves": claves()}


def _check():
    p = parts()
    assert len(CHORDS) == BARS
    for name, notes in p.items():
        rng = RANGES[name]
        for b, ln, m, v in notes:
            if rng:
                assert rng[0] <= m <= rng[1], (name, b, m)
            else:
                assert m in (73, 74, 75), (name, b, m)
            assert 0 <= b and b + ln <= BARS * BEATS_PER_BAR + 1e-9, (name, b, ln)
            assert 1 <= v <= 127, (name, b, v)
    return True


if __name__ == "__main__":
    print("ok" if _check() else "fail", {k: len(v) for k, v in parts().items()})

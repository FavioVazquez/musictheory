"""Chapter 3 explorer piece: "Ritornello in D", twelve bars in D major written for the course, for a Baroque orchestra
of nine: violin, cello, harpsichord, oboe, bassoon, flute, natural trumpet, timpani and organ.

The piece is a small concerto movement, laid out so that each instrument's job can be heard:
- bars 1-4, the ritornello (tutti, loud): violin and oboe play the tune in unison, the trumpet plays a fanfare on the
  notes its valveless tube allows, the timpani beat the home note (D) and the A a fourth below it, and the continuo
  (cello, bassoon, harpsichord, with the organ holding chords) drives the bass in repeated eighth notes;
- bars 5-8, the episode (soft): the violin turns soloist and runs in sixteenth notes over the continuo alone, the
  trumpet and drums fall silent, and the flute (bar 6) and the oboe (bar 8) echo the violin's figures more softly;
- bars 9-12, the ritornello returns, with the flute joining the tune, and the timpani roll into the last chord.

Original music, not copied from any piece or recording. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 96             # quarter notes per minute: a brisk Allegro
BARS = 12
BEATS_PER_BAR = 4

# ritornello (1-4), solo episode moving to A major (5-8), ritornello again (9-12)
CHORDS = ["D", "A", "D", "A D", "Bm", "E", "A", "E A", "D", "A", "D", "A D"]

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range
RANGES = {
    "violin": (55, 105), "cello": (36, 81), "harpsichord": (29, 89), "oboe": (58, 91), "bassoon": (34, 75),
    "flute": (59, 98), "trumpet": (62, 86), "timpani": (36, 61), "organ": (36, 84),
}

LOUD, ACC, SOFT = 100, 70, 54     # tutti, accompaniment, echo: the dynamics change in steps (terraced)

# MIDI pitches
D3, Fs3, G3, A3, A2, Cs3, E3, E2, B2, Gs3 = 50, 54, 55, 57, 45, 49, 52, 40, 47, 56

# the ritornello tune (bars 1-4), violin; the oboe doubles it
TUNE = [
    (0, .5, 74), (.5, .5, 74), (1, .5, 78), (1.5, .5, 81), (2, 1, 86), (3, .5, 81), (3.5, .5, 78),
    (4, .5, 79), (4.5, .5, 78), (5, .5, 76), (5.5, .5, 74), (6, 1, 73), (7, 1, 69),
    (8, .25, 74), (8.25, .25, 76), (8.5, .25, 78), (8.75, .25, 79), (9, .25, 81), (9.25, .25, 83), (9.5, .25, 81),
    (9.75, .25, 79), (10, .5, 78), (10.5, .5, 81), (11, .5, 86), (11.5, .5, 78),
    (12, .5, 76), (12.5, .5, 79), (13, .5, 73), (13.5, .5, 76), (14, 2, 74),
]

# the continuo bass, bars 1-4 (repeated eighths) and bars 5-8 (walking quarters)
BASS_RIT = ([(i * .5, .5, n) for i, n in enumerate([D3, D3, A2, A2, Fs3, Fs3, D3, D3])]
            + [(4 + i * .5, .5, n) for i, n in enumerate([A2, A2, Cs3, Cs3, E3, E3, A2, A2])]
            + [(8 + i * .5, .5, n) for i, n in enumerate([D3, D3, Fs3, Fs3, G3, G3, A3, A3])]
            + [(12 + i * .5, .5, A2) for i in range(4)] + [(14, 2, D3)])
BASS_EPI = ([(16 + i, 1, n) for i, n in enumerate([B2, D3, Fs3, D3])]
            + [(20 + i, 1, n) for i, n in enumerate([E3, Gs3, B2, E3])]
            + [(24 + i, 1, n) for i, n in enumerate([A2, Cs3, E3, Cs3])]
            + [(28, 1, E3), (29, 1, E2), (30, 2, A2)])

# the solo violin's sixteenth-note figures in the episode (bars 5-8); bar 6 and bar 8 leave room for the echoes
SOLO = {
    16: [71, 74, 78, 83, 78, 74, 71, 74, 78, 83, 86, 83, 78, 74, 71, 66],          # bar 5, B minor, two beats each half
    20: [76, 80, 83, 88, 83, 80, 76, 80],                                            # bar 6, E major (first half only)
    24: [81, 85, 88, 85, 81, 76, 73, 76, 81, 80, 78, 76, 74, 73, 71, 69],            # bar 7, A major
}
ECHO_FLUTE = [(22 + i * .25, .25, n, SOFT) for i, n in enumerate([76, 80, 83, 88, 83, 80, 76, 80])]  # bar 6, 2nd half
ECHO_OBOE = [(28 + i * .25, .25, n, SOFT) for i, n in enumerate([81, 80, 78, 76, 74, 73, 71, 69])]   # bar 8, 1st half

CHORD_TONES = {"D": (66, 69, 74), "A": (64, 69, 73), "Bm": (66, 71, 74), "E": (64, 68, 71), "E7": (62, 68, 71)}


def _shift(notes, by, vel):
    return [(b + by, d, n, vel) for b, d, n in notes]


def violin():
    out = _shift(TUNE, 0, LOUD)
    for start, figs in SOLO.items():
        out += [(start + i * .25, .25, n, 90) for i, n in enumerate(figs)]
    out += [(30, .5, 68, 90), (30.5, .5, 71, 90), (31, 1, 69, 92)]                  # bar 8: the solo's cadence on A
    return out + _shift(TUNE, 32, LOUD)


def oboe():
    # doubles the tune in both ritornellos, but plays the run in bar 3 as plain eighth notes
    plain = [n for n in TUNE if not (8 <= n[0] < 10)] + [(8, .5, 74), (8.5, .5, 78), (9, .5, 81), (9.5, .5, 79)]
    return _shift(plain, 0, LOUD - 6) + ECHO_OBOE + _shift(plain, 32, LOUD - 6)


def flute():
    # the echo in the episode, then the tune in the second ritornello only, so the return sounds fuller
    return ECHO_FLUTE + _shift(TUNE, 32, LOUD - 10)


def trumpet():
    # only notes of the D harmonic series: A4, D5, E5, F#5, A5, D6
    fanfare = [(0, 1, 74), (1, .5, 74), (1.5, .5, 78), (2, 1, 81), (3, 1, 78),
               (4, 1, 76), (5, 1, 81), (6, 1, 76), (7, 1, 69),
               (8, .5, 74), (8.5, .5, 78), (9, .5, 81), (9.5, .5, 86), (10, 1, 81), (11, 1, 78),
               (12, 1, 76), (13, 1, 81), (14, 2, 74)]
    return _shift(fanfare, 0, LOUD) + _shift(fanfare, 32, LOUD)


def timpani():
    beat = [(0, 1, D3), (1, 1, A2), (2, 1, D3), (3, 1, A2), (4, 1, A2), (6, 1, A2),
            (8, 1, D3), (9, 1, A2), (10, 1, D3), (11, 1, A2), (12, 1, A2), (13, 1, A2)]
    out = _shift(beat, 0, 92) + [(14, 2, D3, 96)] + _shift(beat, 32, 92)
    out += [(46 + i * .125, .125, D3, 70 + 2 * i) for i in range(8)] + [(47, 1, D3, 104)]  # the roll into the last chord
    return out


def cello():
    return _shift(BASS_RIT, 0, 86) + _shift(BASS_EPI, 0, ACC + 6) + _shift(BASS_RIT, 32, 88)


def bassoon():
    return _shift(BASS_RIT, 0, 76) + _shift(BASS_EPI, 0, ACC) + _shift(BASS_RIT, 32, 78)


def harpsichord():
    # the continuo player: the bass in the left hand, short chords in the right, every beat in the ritornellos and
    # on beats 1 and 3 in the episode
    rit = ["D"] * 4 + ["A"] * 4 + ["D"] * 4 + ["A", "A", "D", "D"]
    out = []
    for start in (0, 32):
        out += _shift(BASS_RIT, start, 74)
        for i, ch in enumerate(rit):
            out += [(start + i, .9, n, 66) for n in CHORD_TONES[ch]]
    out += _shift(BASS_EPI, 0, 64)
    for b, ch in [(16, "Bm"), (18, "Bm"), (20, "E"), (22, "E"), (24, "A"), (26, "A"), (28, "E7"), (30, "A")]:
        out += [(b, 1.8, n, 58) for n in CHORD_TONES[ch]]
    return out


def organ():
    # held chords under the two ritornellos, as the organ would sustain the harmony in a church performance
    held = [(0, "D"), (2, "D"), (4, "A"), (6, "A"), (8, "D"), (10, "D"), (12, "A"), (14, "D")]
    voicing = {"D": (62, 66, 69), "A": (61, 64, 69)}
    out = []
    for start in (0, 32):
        for b, ch in held:
            out += [(start + b, 2, n, 56) for n in voicing[ch]]
    return out


def parts():
    return {"violin": violin(), "cello": cello(), "harpsichord": harpsichord(), "oboe": oboe(), "bassoon": bassoon(),
            "flute": flute(), "trumpet": trumpet(), "timpani": timpani(), "organ": organ()}


if __name__ == "__main__":
    total = BARS * BEATS_PER_BAR
    for name, notes in parts().items():
        lo, hi = RANGES[name]
        bad = [n for n in notes if not lo <= n[2] <= hi or n[0] < 0 or n[0] + n[1] > total + 1e-9]
        print(f"{name:12s} {len(notes):4d} notes, MIDI {min(n[2] for n in notes)}-{max(n[2] for n in notes)}"
              + (f"  OUT OF RANGE/TIME: {bad[:3]}" if bad else ""))

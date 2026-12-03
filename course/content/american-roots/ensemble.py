"""Instrument explorer piece for chapter 8: one sixteen-bar march strain in B-flat, 2/4, written for the course in the
style of an American brass band of about 1890 (with the piccolo and clarinet of Sousa's concert band).

Not a copy of any march: an original tune on a common plan (two eight-bar phrases, the first ending on the dominant,
the second on the tonic). Each instrument does the job it did in a band of the time:
  cornet       the tune
  piccolo      a high, decorated line above the tune (an obbligato)
  clarinet     the tune an octave higher, then running figures
  althorn      the after-beats: short chords on the off-beats ("pah")
  euphonium    a countermelody in the tenor register
  trombone     sustained harmony, with a slide into the final cadence
  tuba         the bass on the beats ("oom")
  snare        the march rhythm in eighths and sixteenths
  bassdrum     the beat, with a cymbal crash at the phrase ends

Pitches are sounding (concert) MIDI numbers. Beats are quarter notes; a 2/4 bar has two beats.
Each part is a list of (beat, length in beats, MIDI pitch, velocity).
"""
from __future__ import annotations

TEMPO = 120          # quarter notes per minute: a quick-step march, one bar per second
BARS = 16
BEATS_PER_BAR = 2

# One chord per bar (B-flat major): first phrase ends on the dominant (bar 8), second on the tonic (bar 16).
CHORDS = ["Bb", "Bb", "F7", "Bb", "Eb", "Bb", "C7", "F7",
          "Bb", "Bb", "F7", "Bb", "Eb", "Bb", "F7", "Bb"]

# root, third, fifth, seventh (or doubled root) as pitch classes
PCS = {"Bb": [10, 2, 5, 10], "Eb": [3, 7, 10, 3], "F7": [5, 9, 0, 3], "C7": [0, 4, 7, 10]}
SCALE = {10, 0, 2, 3, 5, 7, 9}   # B-flat major


def near(pc, lo, hi):
    """All MIDI notes with pitch class pc in [lo, hi]."""
    return [n for n in range(lo, hi + 1) if n % 12 == pc]


def first(pc, lo, hi):
    return near(pc, lo, hi)[0]


# The tune (solo cornet), bar by bar: (beat in bar, length, pitch)
TUNE = [
    [(0, .75, 74), (.75, .25, 72), (1, .5, 70), (1.5, .5, 74)],     # 1  Bb
    [(0, 1, 77), (1, .5, 77), (1.5, .5, 79)],                      # 2  Bb
    [(0, .75, 77), (.75, .25, 75), (1, .5, 72), (1.5, .5, 69)],    # 3  F7
    [(0, 1.5, 70), (1.5, .5, 65)],                                 # 4  Bb
    [(0, .75, 75), (.75, .25, 74), (1, .5, 72), (1.5, .5, 79)],    # 5  Eb
    [(0, 1, 77), (1, .5, 74), (1.5, .5, 70)],                      # 6  Bb
    [(0, .75, 79), (.75, .25, 76), (1, .5, 72), (1.5, .5, 76)],    # 7  C7
    [(0, 1.5, 77), (1.5, .5, 72)],                                 # 8  F7 (half close)
    [(0, .75, 74), (.75, .25, 72), (1, .5, 70), (1.5, .5, 74)],    # 9  Bb
    [(0, 1, 77), (1, .5, 77), (1.5, .5, 79)],                      # 10 Bb
    [(0, .75, 81), (.75, .25, 79), (1, .5, 77), (1.5, .5, 75)],    # 11 F7
    [(0, 1, 74), (1, .5, 70), (1.5, .5, 74)],                      # 12 Bb
    [(0, .75, 79), (.75, .25, 77), (1, .5, 75), (1.5, .5, 72)],    # 13 Eb
    [(0, .75, 77), (.75, .25, 74), (1, 1, 70)],                    # 14 Bb
    [(0, .5, 72), (.5, .5, 75), (1, .5, 74), (1.5, .5, 72)],       # 15 F7
    [(0, 1.5, 70)],                                                # 16 Bb (full close)
]


def cornet():
    out = []
    for bar, notes in enumerate(TUNE):
        for b, d, n in notes:
            accent = 100 if b == 0 else 90
            out.append((bar * 2 + b, d * .92, n, accent))
    return out


def clarinet():
    # First phrase: the tune an octave up. Second phrase: running sixteenths on the chord, back to the tune at the end.
    out = []
    for bar, notes in enumerate(TUNE):
        if bar < 8 or bar >= 14:
            out += [(bar * 2 + b, d * .9, n + 12, 82) for b, d, n in notes]
        else:
            tones = sorted(n for pc in set(PCS[CHORDS[bar]]) for n in near(pc, 77, 91))
            run = tones[:8] if bar % 2 == 0 else list(reversed(tones))[:8]
            out += [(bar * 2 + i * .25, .24, n, 78 + (8 if i % 4 == 0 else 0)) for i, n in enumerate(run)]
    return out


def piccolo():
    # Obbligato: held high notes with a trill-like turn where the tune moves, flourishes where the tune rests.
    out = []
    for bar, ch in enumerate(CHORDS):
        b0 = bar * 2
        tones = sorted(n for pc in set(PCS[ch]) for n in near(pc, 86, 98))
        if bar in (3, 7, 11, 15):          # the tune holds: a quick run up the chord
            out += [(b0 + i * .25, .23, n, 80) for i, n in enumerate(tones[:8])]
        else:
            top = tones[-1] if bar % 2 else tones[-2]
            upper = top + 2 if (top + 2) % 12 in SCALE else top + 1     # upper neighbour in B-flat major
            out += [(b0, 1, top, 74), (b0 + 1, .25, upper, 70),
                    (b0 + 1.25, .25, top, 70), (b0 + 1.5, .5, tones[-3], 72)]
    out.append((32, .5, 94, 84))           # final B-flat
    return out


def althorn():
    # After-beats: two-note chords on the "and" of each beat, the "pah" of oom-pah.
    out = []
    for bar, ch in enumerate(CHORDS):
        pcs = PCS[ch]
        lo, hi = first(pcs[1], 57, 68), first(pcs[2], 60, 72)
        voicing = sorted({lo, hi})
        for off in (.5, 1.5):
            out += [(bar * 2 + off, .3, n, 66) for n in voicing]
    return out


def euphonium():
    # Countermelody in the tenor register: moves when the tune holds, holds when the tune moves.
    line = [
        [(0, 1, 62), (1, 1, 65)], [(0, 2, 62)], [(0, 1, 60), (1, 1, 63)], [(0, .5, 62), (.5, .5, 60), (1, 1, 58)],
        [(0, 1, 58), (1, 1, 55)], [(0, 1, 62), (1, 1, 65)], [(0, 1, 64), (1, .5, 60), (1.5, .5, 64)],
        [(0, .5, 65), (.5, .5, 63), (1, .5, 62), (1.5, .5, 60)],
        [(0, 1, 62), (1, 1, 65)], [(0, 2, 62)], [(0, 1, 63), (1, 1, 60)], [(0, .5, 58), (.5, .5, 60), (1, 1, 62)],
        [(0, 1, 63), (1, 1, 67)], [(0, 1, 65), (1, 1, 62)], [(0, .5, 60), (.5, .5, 63), (1, 1, 57)], [(0, 1.5, 58)],
    ]
    return [(bar * 2 + b, d * .95, n, 80) for bar, notes in enumerate(line) for b, d, n in notes]


def trombone():
    # Sustained harmony: the chord's third or seventh for a whole bar, a slide up into the last chord.
    out = []
    for bar, ch in enumerate(CHORDS):
        pcs = PCS[ch]
        n = first(pcs[3] if ch in ("F7", "C7") else pcs[2], 50, 61)
        if bar == 15:
            out.append((30, 1.5, 53, 92, 5))     # 5th field: slide up into the note (semitones)
        else:
            out.append((bar * 2, 1.9, n, 74))
    return out


def tuba():
    # The bass on the beats: root on beat 1, fifth on beat 2 ("oom"); a walk up into bars 5 and 13.
    out = []
    for bar, ch in enumerate(CHORDS):
        pcs = PCS[ch]
        root, fifth = first(pcs[0], 34, 45), first(pcs[2], 36, 48)
        if bar in (3, 11):
            out += [(bar * 2, .45, root, 98), (bar * 2 + 1, .45, root + 2, 90), (bar * 2 + 1.5, .45, root + 4, 90)]
        elif bar == 15:
            out += [(30, 1.5, 34, 100)]
        else:
            out += [(bar * 2, .45, root, 98), (bar * 2 + 1, .45, fifth, 92)]
    return out


SNARE, BASS_DRUM, CRASH = 38, 36, 49   # General MIDI percussion keys (channel 10)


def snare():
    # Eighth notes with a sixteenth-note pickup into each second beat; a short roll to end each phrase.
    out = []
    for bar in range(BARS):
        b0 = bar * 2
        if bar in (7, 15):
            out += [(b0 + i * .125, .12, SNARE, 60 + i * 4) for i in range(8)] + [(b0 + 1, .5, SNARE, 100)]
        else:
            out += [(b0, .25, SNARE, 96), (b0 + .5, .25, SNARE, 70), (b0 + .75, .25, SNARE, 64),
                    (b0 + 1, .25, SNARE, 88), (b0 + 1.5, .25, SNARE, 70)]
    return out


def bassdrum():
    # On the beats, louder on beat 1; a cymbal crash with the bass drum at the start and at each phrase end.
    out = []
    for bar in range(BARS):
        b0 = bar * 2
        out += [(b0, .5, BASS_DRUM, 104), (b0 + 1, .5, BASS_DRUM, 86)]
        if bar in (0, 8, 15):
            out.append((b0, 1, CRASH, 96))
    return out


def parts():
    return {
        "cornet": cornet(), "piccolo": piccolo(), "clarinet": clarinet(), "althorn": althorn(),
        "euphonium": euphonium(), "trombone": trombone(), "tuba": tuba(), "snare": snare(), "bassdrum": bassdrum(),
    }


if __name__ == "__main__":
    p = parts()
    end = BARS * BEATS_PER_BAR
    for name, notes in p.items():
        assert notes, name
        assert all(0 <= n[0] < end + 1 for n in notes), name
        print(f"{name:10s} {len(notes):4d} notes, pitches {min(n[2] for n in notes)}-{max(n[2] for n in notes)}")

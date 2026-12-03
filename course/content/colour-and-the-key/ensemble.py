"""Chapter 10 explorer piece: "Six Notes and Five Black Keys", eight bars in 4/4 written for the course, for flute,
harp, celesta and piano (a colour orchestra of about 1905, cut down to the instruments the chapter can show).

Bars 1-4, the whole-tone scale (C D E F# G# A#): the piano holds a low B-flat under everything, as Debussy does in
"Voiles", and rocks between two soft chords built only of whole steps; the flute plays a slow tune on the six notes,
the celesta doubles it an octave higher, and the harp sweeps up the scale in each bar.
Bars 5-8, the black keys (C# D# F# G# A#): the flute answers on the five black keys, the harp sweeps up them, the
piano plays chords that keep one shape (a bare fifth and its octave) and slide in parallel, and the celesta ends with
a high run on the black keys.

Original music, not copied from any piece or recording. Notes are sounding pitch (MIDI numbers: middle C = 60).
`parts()` returns {instrument id: [(beat, length in beats, midi, velocity), ...]}, beat 0 = the first downbeat.
"""
from __future__ import annotations

TEMPO = 60             # quarter notes per minute: one 4/4 bar every four seconds
BARS = 8
BEATS_PER_BAR = 4

CHORDS = ["Whole-tone", "Whole-tone", "Whole-tone", "Whole-tone", "Black keys", "Black keys", "Black keys",
          "Black keys"]

# usual sounding ranges (MIDI), the same as chapter.json band.instruments[].range
RANGES = {"flute": (59, 98), "harp": (23, 102), "celesta": (60, 108), "piano": (21, 108)}

WHOLE_TONE = {0, 2, 4, 6, 8, 10}      # pitch classes C D E F# G# A#
BLACK_KEYS = {1, 3, 6, 8, 10}         # pitch classes C# D# F# G# A#

# bars 1-4: the flute's whole-tone tune
_WT_TUNE = [
    (0, 1, 76, 78), (1, 1, 74, 76), (2, 2, 72, 78),       # bar 1: E D C
    (4, 1, 74, 76), (5, 1, 76, 78), (6, 2, 78, 82),       # bar 2: D E F#
    (8, 1, 80, 84), (9, 1, 78, 80), (10, 2, 76, 78),      # bar 3: G# F# E
    (12, 1, 74, 76), (13, 1, 72, 74), (14, 2, 70, 76),    # bar 4: D C A#
]
# bars 5-8: the flute's black-key answer
_BK_TUNE = [
    (16, 1, 78, 78), (17, 1, 80, 80), (18, 2, 82, 84),    # bar 5: F# G# A#
    (20, 1, 80, 80), (21, 1, 78, 78), (22, 2, 75, 76),    # bar 6: G# F# D#
    (24, 1, 73, 76), (25, 1, 75, 78), (26, 2, 78, 80),    # bar 7: C# D# F#
    (28, 4, 73, 76),                                      # bar 8: C#
]


def flute():
    return _WT_TUNE + _BK_TUNE


def celesta():
    # the whole-tone tune an octave higher, then a high run on the black keys in bar 8
    out = [(b, ln, p + 12, v - 16) for b, ln, p, v in _WT_TUNE]
    run = [87, 90, 92, 94, 97, 99, 102, 104]              # D#6 F#6 G#6 A#6 C#7 D#7 F#7 G#7
    return out + [(28 + 0.5 * i, 0.5, p, 56) for i, p in enumerate(run)]


def harp():
    up_wt = [58, 60, 62, 64, 66, 68, 70, 72]              # A#3 up the whole-tone scale, in eighths
    up_bk = [54, 56, 58, 61, 63, 66, 68, 70]              # F#3 up the black keys
    out = []
    for bar in range(8):
        notes = up_wt if bar < 4 else up_bk
        out += [(4 * bar + 0.5 * i, 0.5, p, 58) for i, p in enumerate(notes)]
    return out


def piano():
    out = [(0, 16, 34, 56)]                               # the low B-flat, held through bars 1-4
    for bar in range(4):                                  # two chords of whole steps, rocking (C E G#, D F# A#)
        out += [(4 * bar, 2, n, 48) for n in (60, 64, 68)]
        out += [(4 * bar + 2, 2, n, 48) for n in (62, 66, 70)]
    # bars 5-8: one chord shape (a fifth and its octave) sliding on the black keys
    roots = [(16, 2, 54), (18, 2, 56), (20, 2, 54), (22, 2, 51), (24, 2, 49), (26, 2, 51), (28, 4, 54)]
    for b, ln, r in roots:
        out += [(b, ln, n, 54) for n in (r, r + 7, r + 12)]
    return out


def parts():
    return {"flute": flute(), "harp": harp(), "celesta": celesta(), "piano": piano()}


def _check():
    p = parts()
    for name, notes in p.items():
        lo, hi = RANGES[name]
        for b, ln, m, v in notes:
            assert lo <= m <= hi, (name, b, m)
            assert 0 <= b and b + ln <= BARS * BEATS_PER_BAR + 1e-9, (name, b, ln)
            pcs = WHOLE_TONE if b < 16 else BLACK_KEYS
            assert m % 12 in pcs, (name, b, m)
    return True


if __name__ == "__main__":
    print("ok" if _check() else "fail", {k: len(v) for k, v in parts().items()})

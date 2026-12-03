# MEASURE: Reading music, lesson 5 (BWV 846, track `bwv846`)

Written 2026-11-29. Every time in `text.md` and `lesson.json` is in seconds of Kimiko Ishizaka's recording as played
(`rec-ishizaka-wtc1-p1`, start 0.0, no excerpt window), the same clock as chapter 0's `bach-prelude`. No new audio
analysis was run: every number is read from the shipped note-by-note sync,
`course/work/how-to-listen/bwv846/sync.json` (617 notes, 35 bars; method and checks in
`course/content/how-to-listen/MEASURE.md`, "Score sync for the Bach prelude", added 2026-11-24). Read from the course
lane's copy at `course/work/how-to-listen/bwv846/sync.json`.

Rows are `measures: [id, bar, on_s]` and `notes: [id, on_s, off_s, midi, staff]` (staff 1 = upper, right hand; staff 2 =
lower, left hand). Note names and octaves come from the engraving source `wtk1-prelude1.ly` (Mutopia 5, right hand
written out an octave up as the sync's render input), checked against the sync's MIDI numbers (middle C = C4 = 60).

Clock times in visible text are whole-second m:ss, rounded to the nearest second (review 2026-11-29); the seconds in
`hear` tokens and cues keep the sync's precision.

## Bar starts (measures rows)

| Bar | on_s | id | Bar | on_s | id |
|---|---|---|---|---|---|
| 1 | 1.451 | x129633w | 19 | 79.372 | tviha5x |
| 2 | 5.747 | n1ju0e86 | 20 | 83.754 | j13g6 |
| 3 | 9.979 | dd1z6e7 | 21 | 88.126 | d1ibtixn |
| 4 | 14.298 | tq3auu3 | 22 | 92.514 | ty2nqke |
| 5 | 18.617 | jvfsiu4 | 23 | 97.007 | p17u723g |
| 6 | 22.866 | z14vvkcu | 24 | 101.802 | i182plz9 |
| 7 | 27.138 | tlcafky | 25 | 106.313 | y1uu3a69 |
| 8 | 31.440 | j10t0gje | 26 | 110.678 | oqvpy7p |
| 9 | 35.712 | z2ktkzc | 27 | 115.090 | eaoi9u0 |
| 10 | 40.060 | pi3p07d | 28 | 119.513 | u1k1245t |
| 11 | 44.350 | j9sj4o8 | 29 | 123.884 | s15vt3ri |
| 12 | 48.646 | zjurfi | 30 | 128.348 | j1jeiew8 |
| 13 | 53.000 | x16o4z48 | 31 | 132.795 | z9ylsmb |
| 14 | 57.377 | njc3syp | 32 | 137.224 | pl03xmf |
| 15 | 61.771 | h1t6fntq | 33 | 141.816 | j90x53h |
| 16 | 66.142 | x1k8gm1u | 34 | 146.355 | yj2ogng |
| 17 | 70.496 | n1bnuq4 | 35 | 151.911 | nhehpdn |
| 18 | 74.896 | d1pgb0t8 | end of track | 162.92 | chapter 0 section t1 |

## Hear clips (start-end, what bounds them)

Clip starts sit 0.1-0.25 s before the first bar's start, so the first note is not clipped; ends sit on the next bar's
start (rounded to 0.01 s) or just before it.

| Clip | Bars | Start from | End from |
|---|---|---|---|
| 1.2-9.98 | 1-2 | bar 1 at 1.451 | bar 3 at 9.979 |
| 1.2-5.75 | 1 | bar 1 at 1.451 | bar 2 at 5.747 |
| 61.6-66.14 | 15 | bar 15 at 61.771 | bar 16 at 66.142 |
| 61.6-70.5 | 15-16 | bar 15 at 61.771 | bar 17 at 70.496 |
| 35.5-44.35 | 9-10 | bar 9 at 35.712 | bar 11 at 44.350 |
| 1.2-14.3 | 1-3 | bar 1 at 1.451 | bar 4 at 14.298 |
| 5.6-14.3 | 2-3 | bar 2 at 5.747 | bar 4 at 14.298 |
| 87.9-101.7 | 21-23 | bar 21 at 88.126 | bar 24 at 101.802 (ends 0.1 s before, so bar 24's G is not heard) |
| 137.0-151.85 | 32-34 | bar 32 at 137.224 | bar 35 at 151.911 (ends before the final chord) |
| 132.6-141.8 | 31-32 | bar 31 at 132.795 | bar 33 at 141.816 |
| 146.2-160 | 34-35 | bar 34 at 146.355 | the held chord rings out; chapter 0 plays the same span as 146.36-158; the track ends at 162.92 |
| 44.2-57.38 | 11-13 | bar 11 at 44.350 | bar 14 at 57.377 |
| 57.38-70.5 | 14-16 | bar 14 at 57.377 | bar 17 at 70.496 |
| 70.5-83.75 | 17-19 | bar 17 at 70.496 | bar 20 at 83.754 |
| whole | 1-35 | 0 | end (2:43 = 162.92 s) |

Practice spans (`bars:`, converted by the course lane): `find bars:1-3` = bar 1 at 1.451 to bar 4 at 14.298, 12.85 s
(was bars 1-4, 17.2 s, over the 15 s rule; changed 2026-11-29); `name bars:15-17` 61.771-74.896 = 13.13 s;
`tap bars:5-7` and `read bars:33-33` as before.

All clips are 4.5-14.9 s (rule: 3-15 s).

## Times named in the text and cues (notes rows)

| Text | Value | Row |
|---|---|---|
| "a C at 0:01" (scene 1), bar 1's first note, middle C, lower staff | 1.451 | lxw0ha9 1.451-3.617 midi 60 staff 2 |
| "four notes rise above it" | 1.759 E4 (staff 2), 2.038 G4, 2.276 C5, 2.537 E5 (staff 1) | d1xzea06, l1pihqlv, maygntu, o92n1ti |
| "At 0:04 the pattern starts again from the same C" | 3.617 | md3ajka 3.617-5.747 midi 60 staff 2 |
| "first note of bar 1 in the lower staff (0:01)" (scene 2) | 1.451 | lxw0ha9 (as above) |
| "first note of bar 15 in the upper staff (1:02)", middle C, right hand | 62.311 | v1twsgva 62.311-62.578 midi 60 staff 1 (bar 15's third note: E3 61.771, G3 62.026, then C4) |
| bar 16's lowest right-hand note, A3 | 66.705 | l1bbh1b4 midi 57 staff 1 |
| "At bar 10, at 0:40, the lowest note drops to a D" (and the hear label "drops at 0:40") | 40.060 | measures pi3p07d; notes in bar 10 start with D3 (midi 50, staff 2) |
| "at 0:06 (bar 2) and 0:10 (bar 3)" (scene 3 choose) | 5.747, 9.979 | measures |
| "at 0:06 and 0:11, just after each bar line" (scene 3 contour: the right hand's new notes) | 6.281, 10.530 | b178hg8v 6.281-6.513 midi 69 (A4) staff 1; r1spfi7w 10.53-10.786 midi 67 (G4) staff 1 |
| "F at 1:28, F♯ at 1:33, A♭ at 1:37" (bars 21-23) | 88.126, 92.514, 97.007 | measures; lowest notes F2 (41), F♯2 (42), A♭2 (44), staff 2 |
| "bar 33, at 2:22" | 141.816 | measures j90x53h |
| "In bar 34, at 2:26 ... Ishizaka slows down" | 146.355 | measures yj2ogng; bar 34 lasts 151.911 - 146.355 = 5.56 s against 4.23-4.80 s for bars 1-33 (chapter 0 MEASURE) |
| bars 24-31 lowest note G2 | 101.802-137.224 | lowest note of every bar 24-31 is midi 43 (staff 2) |
| bar 32 low C (C2) | 137.224 | h1r7rgxd midi 36 staff 2; C2 again at 139.476, 141.816, 146.355, 151.911 |
| bar 35 final chord | 151.911 | z9ki0e2, b19ksw9v, c1mpqcgz (E4 G4 C5), ggaorhg, e1untrhh (C2 C3) |
| read-aloud bass notes | bar 11 G3, 12 G3, 13 F3, 14 F3, 15 E3, 16 E3, 17 D3, 18 G2, 19 C3 | lowest staff-2 note of each bar (from bar starts above) |

Cue times in lesson.json: 0.0 (before play), 1.451, 5.747, 18.617, 40.06, 62.311, 79.372, 101.802, 137.224, 141.816,
151.911, each a measures row or a notes row above (bar 5 at 18.617: its top note A5, midi 81, staff 1, first at 19.708,
row asgd1wo).

## Tap-along targets (for studio and check-reading)

The track quiz is `tapalong`, staff 2, bars 1-4; the practice round taps staff 2, bars 5-7. Studio derives the targets
from the sync. **The sync has one row per drawn notehead, so the tied quarter note of the left hand's upper voice
(e'8. ~ e'4 in the source) appears as its own row although it is not struck.** Those rows must not become targets.
Expected targets (struck notes only), 16 per range:

- Bars 1-4: 1.451, 1.759, 3.617, 3.942, 5.747, 6.014, 7.854, 8.139, 9.979, 10.269, 12.127, 12.428, 14.298, 14.565,
  16.457, 16.742. Not targets (tie continuations): 2.537, 4.708, 6.786, 8.911, 11.064, 13.201, 15.377, 17.537.
- Bars 5-7 (practice span 18.617-31.44, 12.8 s; bars 5-8 would be 17.1 s, over the 15 s clip limit): 18.617, 18.895,
  20.753, 21.037, 22.866, 23.156, 25.008, 25.321, 27.138, 27.417, 29.315, 29.600. Not targets: 19.708, 21.838, 23.951,
  26.105, 28.247, 30.401.

## The demo (pattern-or-chord)

Not measured: written for the lesson from bars 1-4 of the source at the source's `\tempo 4=60`, 16 beats. "broken" plays
each half bar as the source does (bass half note, second note a sixteenth later held 1.75 beats, then the right hand's
three notes twice as sixteenths); "block" strikes the same five notes together on each half bar, held two beats. Pitches:
bar 1 C4 E4 G4 C5 E5; bar 2 C4 D4 A4 D5 F5; bar 3 B3 D4 G4 D5 F5; bar 4 C4 E4 G4 C5 E5.

## Re-engraving check (2026-11-29, studio sha 0328c52)

Studio re-engraved bwv846 (`studio/out/reading/bwv846/index/score.svg`,
build.json studio_sha 0328c52). No time in the lesson changed: every time still comes from the course lane's sync.json
above; the studio's `../sync.json` gives the same times (its first note row: 1.451 s, midi 60, staff 2, as in the course lane's row lxw0ha9). What was checked
in the new score.svg, for the text only:
- time signature: two g.meterSig (system 1, both staves), glyph E08A (common time, C);
- stems, bars 1-32, lower staff: 64 half notes (layer 2) all stems down; 128 upper-voice notes (layer 1: 64 dotted
  eighths, 64 tied quarters) all stems up (stem path's far end below or above the notehead's y);
- bar 35: two g.fermata (one per staff, glyph E4C1, under the notes) and one g.arpeg before the upper chord;
- unchanged: 35 measures, 12 systems with a brace each, bar numbers 4, 7, ... 34.
The track's `score.svg`/`sync` paths in lesson.json still point at chapter 0's older engraving (no fermata, 4/4 as
numbers, crossed stems) until the coordinator switches them; the new text describes the 0328c52 engraving.

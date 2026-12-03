# MEASURE: Reading music, lesson 1 (the staff)

Written 2026-11-29 (reading-music lane, lesson writer).

## k265 (render of course/content/reading/scores/k265-theme.ly; render_pending)

No time in seconds is cited for this track yet: the studio has not made the render. Every place is given in written
bars of the .ly, 1-24, and the course lane converts them to seconds from the render's notes.json (`measures`:
[id, bar label, onset ms]) before the build.

How the bars were read: the .ly was parsed with the studio's own reader (studio/src/studio/lily.py, `to_score`,
music21) on 2026-11-29; it passes every bar check and gives 24 written bars per staff, 48 when the two
`\repeat volta 2` blocks are written out as the render will play them. Written bar N maps to played measures as follows:

| Written bars | Played the first time as measures | Played again as measures |
|---|---|---|
| 1-8 | 1-8 | 9-16 |
| 9-24 | 17-32 | 33-48 |

Every `bars:A-B` and `bar:N` in this lesson means the FIRST time through (left column → middle column). Uses:

| Where | Token | Played measures (first time) |
|---|---|---|
| story-1, story-2 (x2), story-3, story-4, read-aloud, now-you-can-read, practice (find) | bars:1-4 | 1-4 |
| story-3 (x2), read-aloud, now-you-can-read, practice (find) | bars:5-8 | 5-8 |
| story-4, story-5 | bars:1-8 | 1-8 (stop before the repeat) |
| story-5 (x2), now-you-can-read | bars:17-24 | 25-32 |
| read-aloud, practice (read) | bars:9-12 | 17-20 |
| practice (read) | bars:1-2 | 1-2 |
| read-aloud (whole hearing) | no span: the whole track | 1-48 |
| cues | bar:1, bar:2, bar:3, bar:5, bar:8, bar:9, bar:17 | 1, 2, 3, 5, 8, 17, 25 |

Clip lengths: the .ly has no tempo mark (neither source has one), so the render tempo is the studio's. At a
quarter note of 100 a bar lasts 1.2 s: bars:1-4 = 4.8 s, bars:1-8 and bars:17-24 = 9.6 s, the whole track (48 bars)
= 57.6 s. bars:1-4 (8 beats) stays at or over the 3 s floor for a clip up to a quarter of 160; beside bars:5-8 in
story-3, where comparison clips want 5 s or more, both need a quarter of 96 or slower. bars:1-2 (practice read, 4
beats) is played only after the reader has read the bars silently; it lasts 2.4 s at 100.

## Borrowed clip

| Where | Token | Source of the times |
|---|---|---|
| story-3 | `ch:how-to-listen/blue-danube 0.67-5.75` | course/content/how-to-listen/text.md, story-3 ("Strauss's climb is made of leaps: {{hear blue-danube 0.67-5.75 ...}}"), times as measured for chapter 0 (see course/content/how-to-listen/MEASURE.md) |

## Seconds (2026-11-29, reading lane)
Converted from studio 0328c52 k265-theme/index/notes.json (quarter = 92; played order 1-8, 1-8, 9-24, 9-24; written bars, first pass) with handoff/lanes/reading-music-work/resolve-bars.py (repeat-aware). Bar starts: 1 0.0, 2 1.304, 3 2.609, 5 5.217, 8 9.130 (bar 8 ends 10.435, where the repeat starts), 9 20.870, 13 26.087, 17 31.304; bars 17-24 end 41.739. A 4-bar clip is 5.2 s. Practice read widened from bars 1-2 (2.6 s) to bars 1-3 (3.9 s) for the 3 s clip minimum.

## Intervals in the theme (deeper-intervals, added 2026-11-29, week-1 basics; not in Monday's content)

From studio's k265-theme.musicxml (bars 1-8, staff 1, treble clef, 2/4, no key signature): C5 C5 | G5 G5 | A5 A5 |
G5 G5 | F5 F5 | E5 E5 | D5 D5. E5 | C5. Moves: C5-G5 (bar 1 to 2) = fifth, space (third space) to space (above the top
line); G5-A5, A5-G5, G5-F5, F5-E5, E5-D5, D5-E5 = seconds; E5-C5 (bar 7 to 8) = third, top space to third space;
the rest are repeated notes. The same notes are in claims.md "What the score shows" [peters-6695, bnf-copy].
No times are cited (Deeper has no clips).

## Practice round 5: the interval D to G, bars 12-13 (added 2026-11-29, course-review WEEK1-REVIEW M2)

- studio's k265-theme.musicxml, staff 1: bar 12 D5 quarter, D5 quarter; bar 13 G5 quarter, G5 quarter (bars 9-16 of
  the theme; the Deeper box names only C-G into bar 2 and E-C into bar 8). Treble positions: D5 fourth line, G5 the
  space just above the top line: line to space, D E F G = a fourth.
- Times from studio 0328c52 k265-theme/index/notes.json `measures` (first pass of bars 9-24): bar 11 23.478, bar 12
  24.783, bar 13 26.087, bar 14 27.391. Clip 23.478-27.391 (bars 11-13, 3.9 s).

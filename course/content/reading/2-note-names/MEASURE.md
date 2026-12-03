# MEASURE: Reading music, Lesson 2

Written 2026-11-29. Every time or bar span the lesson cites, and where it comes from.

## Track `bwv846` (Ishizaka, recorded 2014, released 2015; synced to Mutopia 5)

Source file: `course/work/how-to-listen/bwv846/sync.json`
(the same sync chapter 0's track `bach-prelude` uses; method "chroma-dtw+onsets", rec_span 1.451-155.055 s).
Bar starts are its `measures` rows `[id, bar, on_s]`:

| Bar | Row | on_s |
|---|---|---|
| 1 | `x129633w` | 1.451 |
| 2 | `n1ju0e86` | 5.747 |
| 3 | `dd1z6e7` | 9.979 |
| 4 | `tq3auu3` | 14.298 |
| 5 | `jvfsiu4` | 18.617 |
| 13 | `x16o4z48` | 53.000 |
| 14 | `njc3syp` | 57.377 |

Uses:
- `{{hear bwv846 1.45-14.3 | Bach, bars 1 to 3 …}}`: bar 1 start 1.451 to bar 4 start 14.298 (12.85 s).
- Choose feedback "Bar 4 brings it back to C, at 0:14.3": bar 4 start 14.298.
- `{{hear bwv846 53-57.38 | Bach, bar 13 …}}`: bar 13 start 53.000 to bar 14 start 57.377 (4.38 s).
- Cues `t` 1.451, 5.747, 9.979, 14.298, 53.0: the bar starts above.
- `{{visual highlight bwv846 bars:1-4 | …}}` (story-4): lights bars 1-4 on the score, 1.451 to 18.617 s (bar 5 start).
  It replaced a `staff:2` highlight after the 2026-11-29 notation review (bar 4 opens the engraving's second system,
  so "these four bars" did not match a whole lit staff).
- `{{visual highlight bwv846 bars:13-13 | …}}` (story-4): bar 13, 53.000 to 57.377 s.

Lower-staff note rows that back the note claims (`notes`: `[id, on_s, off_s, midi, staff]`, staff 2):
- bar 1: `lxw0ha9` 1.451 C4 (60); `d1xzea06` 1.759 E4 (64), tied on as `fyfmsv3` 2.537; second half `md3ajka` 3.617 C4;
- bar 2: `bvigl2g` 5.747 C4 (60); `t4dz5o0` 6.014 D4 (62);
- bar 3: `r142xmyh` 9.979 B3 (59); `j1owotsi` 10.269 D4 (62);
- bar 4: `hnfw2k6` 14.298 C4 (60); `z1ouw2k8` 14.565 E4 (64);
- bar 13: `l1y85ech` 53.000 F3 (53); `dw13xf1` 53.307 A3 (57), tied on as `frwdta7` 54.12; second half `m1ripu35` 55.182 F3, `hmgxr0x` 55.49 A3.

## Track `ode` (render pending: spans in bars)

No audio yet, so every span is in bars of our setting (`course/content/reading/scores/ode-theme.ly`, 16 bars, `\time 4/4`;
Beethoven prints C; the engraving prints C or 4/4, check the render; tempo half note = 80 as in Beethoven's print, so one bar = 1.5 s at the printed tempo). The reading lane
converts bars to seconds from the render's notes.json `measures` before the build.

| Where | Token | Bars | Length at half = 80 |
|---|---|---|---|
| story-1 | hear | 1-4 | 6 s |
| story-1 | visual highlight | bars:1-1 | (lights bar 1) |
| story-1 | hear | 1-4 | 6 s |
| story-2 | hear | 1-2 | 3 s |
| story-2 | visual highlight | clef | (lights the clef) |
| story-2 | hear | 1-4 | 6 s |
| story-3 | hear | 3-4 | 3 s |
| story-3 | visual highlight | bars:3-3 | (lights bar 3) |
| story-3 | hear | 5-8 | 6 s |
| story-3 | hear | 12-13 | 3 s |
| read-aloud | hear | 1-8 | 12 s |
| read-aloud | hear | 9-12 | 6 s |
| read-aloud | hear | 12-16 | 7.5 s |
| read-aloud | hear | 1-16 | 24 s (the whole hearing) |
| practice | find | 1-4 | |
| practice | name | 9-9 | |
| practice | read | 12-12 | |
| lesson.json | sections t0/t1 | bar:1, bar:5, bar:9, bar:13, end | |
| lesson.json | cues t | bar:1, bar:3, bar:8, bar:9, bar:12, bar:15 | |

The three-second clips (bars 1-2, 3-4, 12-13) sit at the course's 3 s floor; if the render is faster than half = 80,
widen them by a bar (1-3, 3-5, 11-13) rather than dropping below 3 s.

## Bach practice span
- `{{practice name bwv846 bars:3-3 | …}}`: bar 3, 9.979-14.298 s (rows above); the answer note is `r142xmyh` B3.

## Seconds (2026-11-29, reading lane)
Converted from studio 0328c52 ode-theme/index/notes.json (half = 80: 1.5 s a bar; bar N starts at 1.5*(N-1) s; 24.0 s) and the BWV 846 sync.json, with handoff/lanes/reading-music-work/resolve-bars.py. Widened for the 3 s clip minimum: practice name bar 9 -> bars 9-10 (12-15 s), practice read bar 12 -> bars 12-13 (16.5-19.5 s). The whole hearing is a hear token without a span (the whole 24 s track), like lesson 1s. Studio prints the C sign for the Ode (0328c52).

## Landmarks, memory phrases and the bar 21 round (added 2026-11-29, week-1 basics; not in Monday's content)

- story-4, appended: `{{hear bwv846 53-57.38 | Bach, bar 13 again …}}` = the same clip as story-4's bar 13 hear (bar 13
  start 53.000 to bar 14 start 57.377). Its claim (A held two steps above F, on the top line) is the existing bar 13
  row above (l1y85ech F3, dw13xf1 A3 tied on).
- practice, appended (fifth round; intro now says "Five short rounds"): `{{practice read bwv846 88.1-92.5 | Bar 21 …}}`.
  Sync (course/work/how-to-listen/bwv846/sync.json, sha256 09a44b402709…): bar 21 = measure z1hex2nh, 88.126 to bar 22
  start 92.514. Lower staff: n1ba5vj F2 (MIDI 41) 88.126-90.326 and o1fhjg2j F2 90.326; f65a86 F3 (MIDI 53) 88.398,
  tied to hhghidx 89.223 (after a sixteenth rest); j1v1qnm4 F3 90.610.
- score.svg (course/work/how-to-listen/bwv846/index/score.svg, sha256 73fd01593a68…): bar 21 lower-staff lines at y
  32475, 32655, 32835, 33015, 33195 (top A3 ... bottom G2); F2 head y 33285 = the space just below the bottom line;
  F3 head y 32655 = the fourth line (between the clef's dots). The line containing bars 19-21 starts with a bass clef
  (E062, j16hrpg9) in the lower staff and has no clef change through bar 21. Studio's MusicXML (bwv846.musicxml) bar 21
  staff 2: F2 half x2 (voice 3), F3 dotted eighth tied to a quarter after a sixteenth rest x2 (voice 2).
- Distractors: E (two steps below G, one too far), D (the same place read in the treble clef).

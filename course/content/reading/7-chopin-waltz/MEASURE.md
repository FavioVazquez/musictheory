# MEASURE: Reading music, lesson 7 (Chopin, Waltz Op. 64 No. 2, track `waltz`)

Written 2026-11-29; re-checked against studio 414579c (corrected engraving and sync) the same day: see the last
section. Every time in `text.md` and `lesson.json` is in seconds of Olga Gurevich's recording as played
(`rec-chopin-op64-2-gurevich`, start 0.0, no excerpt window). No new audio analysis was run: every number is read from
studio's note-by-note sync, `studio/out/reading/waltz-op64-2/sync.json`
(studio 414579c, **in seconds**, sha256 c0260a71cdcc1673a8a79c7ad6a8fffcc592f9bd8cd5b7284440b7c34760cb66; it replaces
studio 0c40c80, sha256 32043e2f…d615, whose bar-line times it keeps; an earlier copy was in milliseconds; every value
here was re-read from the 414579c file, and the ids below are its ids). Its rows are `measures: [id, bar, on_s]` and
`notes: [id, on_s, off_s, midi, staff]` (staff 1 = upper, right hand; staff 2 = lower, left hand). 194 measure rows,
bar 0 (pickup) to bar 193; last note off 227.393 s.

Note names, octaves, accidentals and octave signs come from studio's engraving
`waltz-op64-2/index/score.svg` (studio 414579c, sha256 1a73d197a40ba04cafd0415739e8131ba5fa883f75c55f8385d83e6534c990b0,
Verovio 6.4.1; replaces studio 6c0423c): each `g.note` carries `data-pname`/`data-oct`
(written) and, under an 8va, `data-oct.ges` (sounding); each `g.accid` carries `data-accid` (printed) or
`data-accid.ges` (from the key signature). Notes were joined to the sync by id and checked against the sync's MIDI
numbers (C4 = 60): every name below agrees with its MIDI number (F𝄪4 = 67, D♭2 = 37, C♯7 = 97, ...). Rhythm values
come from `index/notes.json` (the engraving's render, 500 ms per quarter in Tempo giusto) and from the drawn beams,
rests and dots. The parsing scripts were scratch files, not kept.

Clock times in visible text are whole-second m:ss, rounded to the nearest second (half up: 116.500 → 1:57); the
seconds in `hear` tokens and cues keep the sync's precision.

## Bar starts used (measures rows)

| Bar | on_s | id | Bar | on_s | id |
|---|---|---|---|---|---|
| 0 (pickup) | 0.215 | bvdwnw3 | 66 | 77.357 | e1ein4n0 |
| 1 | 0.766 | y1vzxpsz | 67 | 78.803 | l134t9z7 |
| 2 | 2.543 | fuxtyq2 | 68 | 79.926 | w1v8gnll |
| 3 | 3.901 | p19fpocf | 69 | 81.241 | b1wqk7rz |
| 4 | 5.312 | tpbew63 | 96 | 113.168 | t1vvdnro |
| 5 | 6.960 | r4m7d8k | 97 | 114.231 | ocnw3w |
| 32 | 44.797 | e898lo3 | 98 | 116.500 | o117lo9u |
| 33 | 47.409 | ggrmzcg | 99 | 118.329 | jckeu5p |
| 36 | 50.933 | wkw978d | 100 | 119.501 | w1a0y5p |
| 37 | 51.891 | g2zhc11 | 128 | 143.453 | c1h8iy6 |
| 40 | 54.642 | p7vaig9 | 129 | 144.573 | u6hspwi |
| 45 | 58.921 | enq0w4u | 130 | 147.023 | y1hob4na |
| 47 | 60.621 | mhkdm3n | 132 | 150.140 | (row) |
| 48 | 61.515 | e17mx2cj | 133 | 151.586 | (row) |
| 49 | 62.560 | h19zt0hj | 161 | 193.004 | r1v4j0ab |
| 51 | 64.221 | (row) | 162 | 195.878 | xf1pzb4 |
| 61 | 71.924 | i4tdpy3 | 164 | 198.577 | (row) |
| 63 | 73.619 | p6undna | 165 | 199.593 | (row) |
| 64 | 74.745 | h1nptgb9 | 191 | 221.542 | m1ch2fs5 |
| 65 | 76.423 | isjmedp | 193 | 224.148 | d1rqjjwk |

These agree with the section starts in the Chopin brief (0.215, 0.766, 47.409, 62.560, 76.423, 109.778, 116.500,
132.452, 147.023, 195.878, 210.901, 224.148; last note off 227.393).

## Hear clips (start-end, what bounds them)

Starts sit 0.1-0.2 s before the first bar's start (or at 0); ends sit on or just before the next bar's start.

| Clip | Bars | Start from | End from | Length |
|---|---|---|---|---|
| 0-6.9 | 0-4 | track start; pickup at 0.215 | bar 5 at 6.960 | 6.9 |
| 0.6-6.9 | 1-4 | bar 1 at 0.766 | bar 5 at 6.960 | 6.3 |
| 221.4-227.4 | 191-193 | bar 191 at 221.542 | last note off 227.393 | 6.0 |
| 0-3.85 | 0-2 | track start | bar 3 at 3.901 | 3.85 |
| 47.3-51.85 | 33-36 | bar 33 at 47.409 | bar 37 at 51.891 | 4.55 |
| 58.8-62.5 | 45-48 | bar 45 at 58.921 | bar 49 at 62.560 | 3.7 |
| 73.5-79.9 | 63-67 | bar 63 at 73.619 | bar 68 at 79.926 | 6.4 |
| 76.3-79.9 | 65-67 | bar 65 at 76.423 | bar 68 at 79.926 | 3.6 |
| 113-119.45 | 96-99 | bar 96 at 113.168 | bar 100 at 119.501 | 6.45 |
| 76.3-81.2 | 65-68 | bar 65 at 76.423 | bar 69 at 81.241 | 4.9 |
| 144.4-151.5 | 129-132 | bar 129 at 144.573 | bar 133 at 151.586 | 7.1 |
| 192.9-199.6 | 161-164 | bar 161 at 193.004 | bar 165 at 199.593 | 6.7 |
| 60.5-64.2 | 47-50 | bar 47 at 60.621 | bar 51 at 64.221 | 3.7 |
| 71.8-78.75 | 61-66 | bar 61 at 71.924 | bar 67 at 78.803 | 6.95 |
| 143.3-150.1 | 128-131 | bar 128 at 143.453 | bar 132 at 150.140 | 6.8 |
| whole | 0-193 | 0 | end of recording, 230.1 s (3:50; the FLAC's length in the studio spec, row H) | |

Practice spans: `tap staff=1 50.85-54.6` = bars 36-39 (bar 36 at 50.933, bar 40 at 54.642; 3.75 s);
`find 0-3.85` = bars 0-2; `read 76.3-79.9` = bars 65-67; `name 77.2-81.2` = bars 66-68 (bar 66 at 77.357, bar 69
at 81.241; 4.0 s). All clips are 3.6-7.1 s (rule: 3-15 s). No `bars:` span is used anywhere.

## Times named in the text and cues (notes rows)

| Text | Value | Row(s) |
|---|---|---|
| "The low C♯ at 0:01" (scene 1), bar 1 bass C♯2 | 0.766 | qoh7g65 midi 37 staff 2 |
| "the low D♯ at 0:03", bar 2 bass D♯2 | 2.543 | yupqxl9 midi 39 staff 2 |
| bar 1 chords (beats 2, 3): G♯3 C♯4 E4 | 0.946, 1.968 | midi 56, 61, 64 staff 2 (s1ikn791, v1txvguv, xj5q3sz; zjvff01, c1loo87k, eo2zret) |
| bar 0 pickup G♯4 (right hand alone) | 0.215 | szmrlyf midi 68 staff 1; lower staff: one quarter rest (score.svg) |
| bar 1 right hand G♯4 + E5 | 0.766 | ld8vgjr 68, odv9aoz 76 (the G♯4 is tied from the pickup: g.tie in bar 0) |
| bar 2 right hand F𝄪4 + D♯5, "at 0:03" | 2.543 | s1qizkre 67 (data-accid x), v162ai7j 75 |
| "At 3:44" (scene 2): last bar, C♯7 (8va) and C♯3 | 224.148 | measures j1e3ejwg; staff 1 midi 97 (written C♯6, oct.ges 7), staff 2 midi 49 |
| "the chord after them, G♯ and E, fills in the C-sharp minor chord of bar 1" (last attack, beat 2 of bar 193) | 225.321 | staff 2 midi 56, 64 |
| "G♯ at 0:47 ... D♯ at 0:51" (scene 3 contour) | 47.409, 50.933 | first staff-1 notes of bars 33 (midi 80) and 36 (midi 75) |
| "a C♯ at 1:02, the highest note in the waltz" | 61.515 | bar 48 staff 1 midi 97; the maximum MIDI number of the whole sync; also at 74.745, 131.483, 144.573, 209.972, 224.148 (bars 64, 113, 129, 177, 193) |
| "After the high C♯ (1:15)" (scene 4 ask) | 74.745 | bar 64 staff 1 midi 97 |
| "a single F at 1:16" | 76.423 | bar 65 staff 1 midi 65 (F4), the only note of bar 65 |
| "the left hand's first low note at 1:17", D♭2 | 77.357 | bar 66 staff 2 midi 37 (written D♭2: pname d, accid.ges f) |
| bar 66 chord A♭3 D♭4 F4 | 78.478 | midi 56, 61, 65 staff 2 |
| "a G with a natural sign (1:56)" | 115.949 | bar 97 last staff-1 note midi 67 (data-accid n) |
| "G♯ (1:57)" | 116.500 | bar 98 first staff-1 note midi 68 |
| "the same G♯ pickup at 2:27" | 146.837 | bar 129 staff 1 midi 68, beat 3 |
| "bar 130 is bar 1 again" (2:27) | 147.023 | measures w1ka2ks1 |
| "And at 3:16?" (bar 162) | 195.878 | measures dxlvlr5 |
| "the low note at 1:17" / practice "D♭ at 1:17" | 77.357 | as above |
| bar 68 D♭3 (practice name) | 79.926 | staff 2 midi 49, with A3 (57, data-accid n) |

Practice `tap staff=1 50.85-54.6` answer says "two to every beat", not "of the left hand": bars 37-39 left hand has a
bass note and one chord, so it rests on a beat (bar 37 F♯2 51.891, chord 52.227; bar 38 G♯2 52.843, chord 53.156;
bar 39 G♯1 53.772, chord 54.352).

Cue times in lesson.json: 0.0 (before play), 0.766, 2.543, 47.409, 60.621, 62.56, 76.423, 77.357, 116.5, 147.023,
195.878, 224.148: each a measures row above.

Score keys in lesson.json (`score.keys`, in milliseconds as chapter.json uses them): 0 C♯ minor; 76423 (bar 65, the
five-flat key signature) D♭ major; 116500 (bar 98, four sharps again) C♯ minor.

Sections (lesson.json): A 0.0-47.409 (bars 0-32), B 47.409-76.423 (33-64), C 76.423-116.5 (65-97), B 116.5-147.023
(98-129), A 147.023-195.878 (130-161), B 195.878-230.1 (162-193). Each boundary is a measures row; the last ends at the
recording's length.

## How the form was read (score.svg + sync, compared bar by bar)

For each bar and staff, the chords in onset order (MIDI sets) were compared between bar ranges:
- bars 1-9 = bars 17-25 in the right hand; bars 10-16 and 26-32 differ (the tune's two halves end differently): A is
  one 16-bar tune stated twice, varied (bars 1-16, 17-32).
- bars 1-30 = bars 130-159 exactly (both staves); bars 31-32 and 160-161 differ in the right hand (161 leads into B).
- bars 34-63 = bars 99-128 exactly (both staves); bar 33/98 differ in the right hand's first note (G♯5 / G♯4: 98 comes
  straight from the five-flat section); 64/129 differ (129 has the G♯ pickup into A).
- bars 33-64 = bars 162-193 in the right hand (bar 193, like bar 64, holds only the high C♯); the left hand differs
  only in bars 163 (a three-note chord, as the 1847 print has it) and 193 (the last bar).
- bars 33-48 = bars 49-64 in the right hand except bar 48/64 (64 stops after two beats).
- bars 65-97: a new key signature (five flats, mid-line at bar 65, after the double bar line closing bar 64); 66-80 and
  82-96 are two statements of one tune, varied; the four sharps return at bar 98 after the double bar line closing
  bar 97.
So: A (0-32) B (33-64) C (65-97) B (98-129) A (130-161) B (162-193), as Wikipedia gives it (A B C B A B).

## Score facts checked in score.svg (studio 6c0423c; re-checked in 414579c, changes marked "414579c")

- time signature: two g.meterSig in bar 0 (glyphs E083 "3" over E084 "4"), none later.
- key signatures (414579c): four sharps (E262 ×4) at every system start from bar 0 to bar 61 and from bar 98 on;
  at bar 65, mid-system, four naturals (E261 ×4, cancelling F♯ C♯ G♯ D♯) then five flats (E260 ×5), on both staves;
  five flats at the system starts 68, 76, 84, 91; at the end of the system 91-97, after bar 97's double bar line
  (barLine x 19001-19100, keySig x 19203-20572), the courtesy signature: five naturals (E261 ×5) then four sharps,
  on both staves; bar 98 opens the next system with four sharps (no naturals). The 6c0423c engraving drew no
  cancelling naturals; the text now reads them in scene 4 (prose and keysig highlight answer), the read-aloud and
  the cues at 76.423 and 116.5.
- double bar lines (barLine with 6 paths) at the end of bars 64, 97 and 193 only. No repeat signs (no g.repeat, no
  dots; barLine elements otherwise single).
- systems (414579c; the line breaks moved): open at bars 0, 7, 14, 20, 27, 34, 41, 47, 54, 61, 68, 76, 84, 91, 98,
  104, 110, 116, 122, 128, 135, 141, 147, 153, 160, 166, 172, 178, 184, 190 (30 systems); a g.mNum number on every
  line except the first (bar 0's mNum is empty). Bar 128 opens a line (bar 129 no longer does). Line 61-67 holds the
  mid-line key change at bar 65; the change at bar 98 falls at a line break (bar 98 opens line 98-103); the four
  lines starting at 68, 76, 84, 91 open with five flats. (6c0423c: lines opened at 69, 77, 85, 92, 99, ..., 129, ...,
  191, and bar 98's change was mid-line.)
- octave signs: g.octave = glyph E510 (a plain "8", no "va"), a dashed line (stroke-dasharray) and a short hook at the
  end (polyline), over bars 47-48, 63-64, 112-113, 128-129, 176-177,
  192-193 (414579c: each in one piece, on one line; in 6c0423c the 128-129 sign crossed a line break and its second
  piece was drawn "(8)"); notes under them carry data-oct.ges one higher (bar 47: written D♯5 E5 E♯5 F♯5 F𝄪5 G♯5, sounding MIDI
  87-92; bar 48 written C♯6, sounding 97; bar 48's G♯4 on beat 3 has no oct.ges, so it is outside the sign).
  Corrected 2026-11-29: an earlier line here said "8" + "va".
- beams: from bar 33 each right-hand bar of six eighth notes is one g.beam of 6 noteheads (bars 33-36, 46, 47, 62, 97,
  98 checked; the render gives 250 ms = an eighth note each).
- bar 64 is two beats long (C♯7 quarter + quarter rest; left hand C♯3, chord); bar 65 one beat (F4 quarter; left hand
  quarter rest) (render: bar 64 95000-96000 ms, bar 65 96000-96500 ms). The last bar, 193, is also two beats in the
  render (287000-288000 ms): C♯6 (sounding C♯7) and C♯3 on beat 1 (224.148 s), the last attack G♯3 + E4 on beat 2
  (225.321 s). Hence "every full bar" in scene 1.
- pickup: bar 0 right hand G♯4 quarter, left hand quarter rest (E4E5); tie from bar 0's G♯4 into bar 1.
- bar 1-4 left hand: bass quarter note on beat 1 (C♯2, D♯2, G♯2, C♯3), chords on beats 2 and 3 (bars 1-3 three
  notes, bar 4 two: G♯3+D♯4, G♯3+C♯4). C♯2 sits on the second ledger line below the bass staff.
- tuplets: bar 85 g.tuplet with number glyph E888 (8) over an 8-note beam (render 187.5 ms each = the bar's 1500 ms);
  bar 86 number E883 (3) over A♭4 G4 G♭4 (render 167 ms each = one quarter).
- grace notes (small noteheads, scale 0.54, all found): B4 in bars 3, 4, 19, 20, 132, 133, 148, 149 and G♯4 in bars
  7, 8, 23, 24, 136, 137, 152, 153 (render 29 ms, flag and a slash through the stem, before beat 2's chord; sync e.g.
  4.377, 5.700, 10.072, 11.366 s); bar 89 a group of three, C5 D♭5 E♭5 (no flag or slash; render 83 ms each from beat 1;
  sync 105.603, 105.622, 105.703 s). All now cited in deeper-tuplets.
- mordents: g.mordent with glyph E56C (SMuFL short trill = upper mordent, a short squiggle, no vertical line) in bars
  30, 81 and 159, placed over bar 30's F♯4 (42.272 s), bar 81's D♭5 (95.295 s) and bar 159's F♯4 (190.171 s) (mordent
  x = notehead x - 104 in all three). No E56D (lower mordent). Cited in deeper-tuplets.
- spellings cited: B♯3 bar 3 (left hand chord, accid.ges/printed s, MIDI 60); bar 14 right hand F𝄪5 (printed x, 79),
  F♯5 (printed s, 78), F♯5, E♯5 (printed s, 77), E♯5, E♮5 (printed n, 76); B𝄫5 bar 79 (data-accid ff, 81); F♭5 bars
  96 and 97 (data-accid f, 76); G4 natural bar 97 last note (67).
- editorial readings: bar 94 lower staff G4 natural on beat 1 (printed n, with E4 D♭5; 110.782 s) and beat 3 (accid.ges
  n, with B♭4 E5; 112.083 s); bar 97 last note G4 (printed n, 115.949 s); bar 190 left hand beat 3 A3 D4 A4 (221.217
  s), the same as bars 45, 61, 110, 126, 174 (both staves identical in all six bars).
- highest note C♯7 (MIDI 97, six times); lowest G♯1 (MIDI 32, bars 39, 55, 104, 120, 168, 184; not cited).

## Tap-along targets (for studio and check-reading)

Track quiz: `tapalong`, staff 2, bars 1-4. No ties in staff 2 in bars 1-4, so every onset is a target, 12:
0.766, 0.946, 1.968, 2.543, 2.972, 3.431, 3.901, 4.435, 4.894, 5.312, 5.764, 6.316.
Note: Gurevich's beat 2 in bar 1 comes only 0.18 s after the bass (0.946), and beat 3 a full second later (1.968):
the sync shows her pushing and pulling the time (rubato, lesson 6). Studio's tolerance should allow for it.

Practice `tap staff=1 50.85-54.6` (bars 36-39), 24 targets, no ties:
50.933 51.113 51.275 51.438 51.577 51.746 | 51.891 52.088 52.227 52.373 52.524 52.674 |
52.843 52.988 53.156 53.299 53.441 53.586 | 53.772 53.923 54.068 54.213 54.352 54.503.
Why not bar 33: when the practice was set (sync 0c40c80) the last four onsets in bar 35 were 56 ms apart, a sync
artefact (also in bars 43 and 59). Sync 414579c re-times bar 35 evenly (49.952, 50.115, 50.279, 50.442, 50.606,
50.770), as well as bars 43 and 59; bars 36-39 were not re-timed (all 24 targets above re-read in 414579c, unchanged)
and stay evenly spaced (0.139-0.197 s). The practice keeps bars 36-39.

## Re-checked for studio 414579c (corrected engraving and sync, 2026-11-29)

Files: score.svg sha256 `1a73d197…4c990b0`, sync.json sha256 `c0260a71…760cb66` (both match build.json `files`;
`sync_checks`: 980 score onsets, 897 matched, as before). Parsed with scratch scripts (not kept).

- Bar starts: all 40 rows of the table above equal the new measures rows (0 differences); ids replaced by the new ones.
- Notes: every note time in "Times named in the text and cues", the tap-along and practice targets, the bar 37-39 left
  hand, the grace notes (4.377, 5.700, 10.072, 11.366; 105.603, 105.622, 105.703), the mordents (42.272, 95.295,
  190.171), bar 94 (110.782, 112.083) and bar 190 (221.217) was found in the new notes rows at the same time, MIDI
  number and staff. No time this lesson cites for a single note lies in an evened bar (`checks.evened_bars` 10, 35,
  43, 59, 108, 116, 124, 143, 144, 164, 172, 180, 185, 188), so no time token changed. Spans that touch evened bars:
  `hear 47.3-51.85` and `contour 47.3-51.85 staff=1` (bars 33-36, include 35: its first note is the bar start 49.952;
  the contour answer names bar starts only), `practice tap 50.85-54.6` (starts in bar 35 after its last onset 50.770;
  targets in bars 36-39 only), `hear 192.9-199.6` (end moved from 199.5 so bar 164's last note, from 199.424, is heard to the bar line) (bars 161-164, includes 164: its last right-hand onset is now
  199.424, inside the clip; bar 165 starts at 199.593). All still cover their labels.
- Unchanged and re-read: 2 g.meterSig (bar 0); double bar lines at the end of bars 64 and 97, final bar line at 193;
  6 g.octave E510; one 6-note g.beam in bars 33-36, 46, 47, 62, 97, 98; g.tuplet E888 in bar 85 and E883 in bar 86;
  g.mordent E56C in bars 30, 81, 159; spellings F𝄪4 (bar 2), bar 14's F𝄪5 F♯5 F♯5 E♯5 E♯5 E♮5, B♯3 (bar 3), B𝄫5 (79),
  F♭5 (96, 97), G♮4 (97 last note; 94 lower staff beats 1 and 3); bar 47 data-oct.ges 6, bar 48's C♯6 oct.ges 7 and
  its G♯4 without.
- Changed in the engraving and used in the text: the cancelling naturals (bar 65: four, before the five flats; end of
  the line before bar 98: five, before the four sharps) and the line breaks (bar 128, not 129, opens a line; bar 98
  opens a line). Text changed: scene 4 keysig highlight answer and a new three-sentence paragraph before the bars
  96-99 clip; read-aloud landmarks ("the two key changes, each after a double bar line (bar 65, inside a line; bar 98,
  announced at the end of the line before)"), third step ("then naturals and five flats inside a line") and fourth step ("The line that starts at bar 128 opens with a climb
  under an octave sign, up to the high C♯ of bar 129"); cues 76.423 and 116.5.

## Clef change in bar 13 (added 2026-11-29, director: no lesson explained a clef change inside a staff)

Read from studio 414579c score.svg (sha256 1a73d197…) and sync.json (sha256 c0260a71…), and the engraving's MusicXML
(studio's waltz-op64-2.musicxml); the shipped engraving (course pub-e533f63) has the same clefs in measure isyaydf.

| What | Value | Row |
|---|---|---|
| bar 12 start (clip start 16.53 = 0.03 s before it) | 16.562 | measures, bar 12 |
| bar 13 start, low D♯3 (lower staff) | 17.804 | measures isyaydf; notes nt49sxn |
| chord B3, D♯4, G♯4, B4 after the small treble clef | 18.280 | notes q3i0za4, snb8p0i, uw35jzq, wuyxx4z |
| bar 14 start | 19.104 | measures |
| bar 15 start (clip end 20.2, before it) | 20.259 | measures |

Order in the lower staff of bar 13 (score.svg): note D♯3, clef (E07A, small G clef), chord, quarter rest, clef (E07C,
small F clef). Other changes in the lower staff: bars 76, 77, 78, 79, 91, 97 and 142 (scripts: handoff/lanes/
reading-music-work/find-clefs.py). Ledger lines: in bass clef B3 sits above the top line, D♯4 needs 1, G♯4 3, B4 4; in
treble clef B3 hangs under the middle-C ledger line (1), D♯4 under the bottom line, G♯4 on line 2, B4 on line 3.

## Read it cold, bars 69-76 (added 2026-11-29, owner: a reader must be able to read a score they have not seen)

Bars chosen because no lesson text names them (grep of lessons 6-7 for bar numbers). Same sync (sha256 c0260a71…)
and engraving (414579c) as above; notes from the MusicXML (dump: handoff/lanes/reading-music-work/dump-bars.py).

| Clip | Bars | Start (bar start - 0.03) | End (before) |
|---|---|---|---|
| 81.21-84.5 | 69-71 | bar 69 at 81.241 | bar 72 at 84.538 |
| 84.51-87.95 | 72-74 | bar 72 at 84.538 | bar 75 at 87.986 |
| 85.45-88.95 | 73-75 | bar 73 at 85.478 | bar 76 at 89.037 |
| 86.9-90.8 | 74-76 | bar 74 at 86.930 | bar 77 at 90.825 |

- Bar 69, right hand: C5, B♭4, F4, quarter notes (notes n179jwex 81.241, o1mnfp1m 81.554, q1fyh4bf 81.879); no flat
  printed on the B (score.svg: accid.ges only; the bar's one printed accidental is the left hand's D natural).
- Bar 72, right hand: F5 quarter (tied from bar 71), E♭5 dotted quarter (g114ffp0 84.973), D♭5 eighth (ib2n3w8 85.352).
- Bar 73, left hand: E♭3 quarter, then E3 with a printed natural (e1z0tiqi 86.570); the bar's only printed accidental.
- Bar 73, right hand: six eighth notes C5, D♭5, F5, E♭5, C5, B♭4 (notes o1psjqq8 85.478, p7ovtv5 85.847, r10jd8l5
  86.216, sqknuxb 86.401, v1t2qhdq 86.570, wdas1np 86.727); MusicXML type eighth for all six.
- Bar 74, left hand: lowest note F3, a half note (second voice; note ouqxs6z 86.930), on the bass staff's fourth line.
- Bars 74-76: a diminuendo hairpin from bar 74 (MusicXML wedge on staff 1) to bar 76 (wedge stop); score.svg has a
  hairpin starting in bar 74's measure.

## Bars 3-4: sixteenth rest and stub beam (added 2026-11-29, course-review TRANSFER.md should-fix 6a)

- Bar 3 at 3.901, bar 5 at 6.960 (clip 3.87-6.9). Right hand, bar 3 (MusicXML, one voice): eighth rest; F♯4+G♯4 eighth
  (4.209); grace B4; F♯4+A4 eighth (4.435); sixteenth rest; F♯4+G♯4 sixteenth (4.766); F♯4+D♯5 quarter (4.894). Bar 4
  the same to beat 3 (E4+C♯5 quarter). Beams: begin on the first chord, continue, end on the sixteenth with a backward hook.
- score.svg, bar 3 staff 1: rest glyphs E4E6 (eighth) and E4E7 (sixteenth); one beam group of two polygons (full + stub).

## Seconds on one stem (bars 3-4) and two voices (bars 9-10) (added 2026-11-29, course-review should-fix 6b/6c)

- Bar 3 staff 1, score.svg: F♯4 head (f1obzumt) at x 8812, G♯4 head (jzpvicc) at x 9020, same chord: side by side.
- Bar 9 at 12.579, bar 13 at 17.804 (clip 12.55-17.75). MusicXML bar 9 staff 1: voice 1 A4 half, G♯4 quarter tie-start;
  voice 2 B♯3 (printed sharp) + F♯4 dotted half. Bar 10: voice 1 six eighths (G♯4 tie-stop, G♯4, G♯4, A4, A4, A♯4);
  voice 2 E4 dotted half. score.svg bar 9 staff 1: two layers, one dot, a tie.

## Read it cold, corrections after course-review (TRANSFER.md f14dff7, 2026-11-29)

- Bar 72 (MusicXML): F5 quarter tie-stop (beat 1), E♭5 dotted quarter (beat 2 to the middle of beat 3), D♭5 eighth (second
  half of beat 3). The earlier answer said the eighth "fills the bar's third beat": wrong, fixed.
- Hairpins: MusicXML wedge diminuendo starts in bar 74 (staff 1), stops in bar 76; score.svg draws it across bars 74-75 to the
  end of the line (system break before bar 76) and its continuation on the next line. The round now asks about bars 74-75.
- Bar 73 options now differ by position (E third space, C second space, G fourth space of the bass staff).
- Bar 76 (new round; clip 89.0-92.58, bar 76 at 89.037, bar 78 at 91.225, bar 79 at 92.613): RH F5, E♭5, D♭6 quarters
  (D♭6 tied into bar 77); score.svg bar 76 staff 1: two ledger lines above the staff (y 61826, 62006); no octave sign.

## Read it cold, round 8: two voices in bar 27 (added 2026-11-29, director: practise what story-1 teaches)

- Bar 27 at 37.222, bar 30 at 41.407 (clip 37.19-41.37). MusicXML bar 27 staff 1: voice 1 D♯5 half, C♯5 quarter tie-start
  (into bar 28); voice 2 E4 dotted half. Sync: x192hxbs D♯5 37.222, e20xxy1 E4 37.222, a1s08d3k C♯5 38.098.
- score.svg bar 27 staff 1 stems: D♯5 head y 22775, stem 22747 to 22235 (up); C♯5 head y 22865, stem to 22295 (up);
  E4 head y 23315, stem 23340 to 23795 (down). Treble: D5 fourth line, C5 third space, E4 bottom line.
- Unseen: the lesson walks bars 9-12 (bar 25 repeats bar 9; bar 27 has different notes).

## Read it cold, rounds 9-10: both staves together (bar 81), a whole bar's notes and lengths (bar 82)

Added 2026-11-29 (director: no round read both staves at once, none a whole bar). Read from the engraving's MusicXML
(studio's waltz-op64-2.musicxml), score.svg (sha256 1a73d197…) and sync.json (sha256 c0260a71…).

- Key: five flats from bar 65 (fifths -5), no key change through bar 96; no octave sign in bars 77-84 (octave-shift only
  in 47-48, 63-64, 112-113, 128-129, 176-177, 192-193). Lower staff: small F clef (E07C, bcqhhwl) at the end of bar 79,
  in force through bar 84. Bars 76-83 share one line (system starts at bar 76).
- Bar 81 (measure vjctafm, starts 94.900; bar 82 starts 96.229). MusicXML staff 1 beat 1: F5 eighth; staff 2 beat 1:
  D♭3 quarter (no accidental printed: data-accid.ges f). Sync: i1u9mjz3 F5 94.900, tnpi9ca C♯3/D♭3 (MIDI 49) 94.900.
  score.svg: both heads at x 13817; F5 y 62186 = top treble line (lines 62186-62906); D♭3 y 64346 = middle bass line
  (lines 63986-64706). Distractors: F over D (key signature missed); A♭ over B♭ (each staff read in the other clef:
  bass top line A, treble middle line B, both flat in this key). Clip 94.89-97.95 (bar 81, bar 82 and bar 83's
  first beat; check-reading wants 3 s or more).
- Bar 82 (measure i14fy9mg, 96.229-97.332). MusicXML staff 1: A♭4 quarter (slur end), quarter rest, F5 quarter tie-start
  (slur start); bar 83 staff 1: F5 half tie-stop, E♭5 quarter. score.svg: A♭4 w862od2 y 62636 (second space, between
  G line 62726 and B line 62546; accid.ges f), rest yt218ak glyph E4E5 (quarter rest), F5 a1wr4oqp y 62186 (top line),
  tie c1asobp0 from a1wr4oqp to b1eznvty (bar 83, E0A3 half-note head). Sync: w862od2 96.229-96.597, a1wr4oqp
  96.965, b1eznvty 97.332-98.894 (the tied half), next note E♭5 98.894 (tied into bar 84). Clip 96.2-99.4 (bar 84 starts 99.439).
- Unseen: no lesson walks bars 80-84. Deeper names bar 79's B𝄫, bars 85-86, and bar 81 only for its mordent (over the
  third right-hand note, D♭5 k1ceuh1a, so it gives neither round away); story-3's clef sentence names bars 76-79 only.
- course-review 3148bdf nits (taken): round 9 asks about "the very start of the bar" (the right hand plays F then C
  within beat 1 over the held D♭); round 10's third option is now "A♭ for one beat, a beat of rest, then F for one
  beat" (a missed tie), replacing the missed-key option (the key is tested in round 9 and bar 69).

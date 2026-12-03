# How the times and signs were measured (Reading music, lesson 0, 2026-12-01)

v2 (diagram first, brief order): the scenes teach from the basics page's plates (content/reading/basics/plates.md;
their own timings are in basics/plates/<id>.json). Clips: k265 0-5.217 (bars 1-4), 5.217-10.435 (bars 5-8), 0-10.435
(bars 1-8), the whole theme; cues at 9.13 (bar 8) and 20.87 (bar 9): the render's own clock, one bar = 1.304 s, as
lesson 1 (../1-the-staff/MEASURE.md). elise 0-5.016, 0-6.426, 0-10.937, 19.557-25.304, the whole section (below).
The waltz track of the first version is no longer used; its notes below are kept for p-top-of-page.

No audio was analysed for this lesson. Every time is a bar onset from the note-level sync files the track already
uses (read-only, in the course lane's work tree `course/work/`), and every sign is read off the two engravings.

## elise (Für Elise, as in lesson 4)

Sync: `work/reading/fur-elise/sync.json` (Sebastian Steppeler's recording, Mutopia 931 engraving), measure rows
`[id, label, s]` in played order. The engraving (`work/reading/fur-elise/index/score.svg`) has three systems: the
pickup and bars 1-8 (ending 1), bars 9 (ending 2) to 16, bars 17-24; it prints bar numbers 9 and 17. Bar map as in
`../4-keys/MEASURE.md` (pickup = bar 0; first ending bar 8, second ending bar 9; second strain bars 10-22, endings 23
and 24).

| Bar (played) | Onset s | Used for |
|---|---|---|
| 0 (pickup) | 0.215 | clips from 0 |
| 1 | 0.702 | |
| 2 | 2.148 | scene 2 clip 2.148-6.426 |
| 4 | 5.016 | clip end 0-5.016 |
| 5 | 6.426 | clip end 0-6.426, 2.148-6.426 |
| 6 | 7.819 | clip 7.819-12.341 (bars 6-8, then the repeat) |
| 8 (ending 1) | 10.646 | cue "The repeat sign" |
| 0 (second time) | 10.937 | clip end 0-10.937 (the first system) |
| 1 (second time) | 12.341 | clip end 7.819-12.341 |
| 6 (second time) | 19.557 | clip 19.557-25.304 |
| 9 (ending 2, second system) | 22.564 | cue "Down to the second line" |
| 11 | 25.304 | clip end 19.557-25.304 |
| 17 (third system) | 32.984 | cue "The third line" |
| 10 (second time) | 43.148 | cue "Back to bar 10" |
| 24 (ending 2) | 60.598 | cue "Bracket 2: the end" |

Track end 62.343 s as in lesson 4. Note: around the first repeat the sync file runs ahead of the audio (bar 8's A
is given 10.646-10.937 s, the repeated pickup's first E 10.937-12.109 s); the audio holds the A, so the text claims
only what is heard (a held note, then the opening again).

Signs read off the engraving (score.svg and a 1400 px raster, 2026-12-01): treble clef over bass clef with a brace;
3/8 on both staves; *pp* under the first notes on both staves; no key signature and no tempo word in this engraving;
bar 1 and bar 5, lower staff: a whole-bar rest (a block hanging from the fourth line); bars 2-4, 6-7: the lower staff
starts with a low note and climbs (16ths), then 16th and eighth rests; pickup and bar 1, top staff: sixteenths with
two beams; bar 8, top staff: a quarter-note A (stem, no flag or beam) under bracket 1, then a repeat bar line (two
dots, thin and thick line); bar 9 under bracket 2 at the start of system 2; repeat start (dots) at bar 10; lower
staff changes to treble clef at the end of bar 13 and back to bass at the end of bar 16; bar 23 under bracket 1 with
a repeat bar line, bar 24 under bracket 2.

## waltz (Chopin, Op. 64 No. 2, as in lesson 6)

Sync: `work/reading/waltz-op64-2/sync.json` (Olga Gurevich's recording). Pickup 0.215 s, bar 1 0.766, bar 5 6.96:
clip 0-6.96 is the pickup and bars 1-4. Signs read off the engraving: four sharps after each clef on both staves and
at the start of every system; 3/4; *Tempo giusto.* above the first note (six tempo words in the piece, lesson 6);
left hand, bars 1-4: a low note on beat 1, then two chords (two or three notes stacked) on beats 2 and 3.

# How the times and bars were measured (Reading music, lesson 4, 2026-11-29)

No audio was analysed for this lesson. Every time comes from an existing note-level timing file (read-only, in the
course lane's work tree `course/work/`);
every bar and note from the score sources.

## elise (Für Elise, clips converted to seconds)

Studio's render is `work/reading/fur-elise` (engraving and timing read 2026-11-29 from
`studio/out/reading/fur-elise/index/`:
`score.svg`, Verovio 6.4.1, and `notes.json`, measure rows `[id, label, ms]` in played order, note rows
`[id, on_ms, off_ms, midi, staff]`). Every elise clip, practice span and cue was first written in bars and has been
converted to seconds from that timing (see "Seconds" below); only the highlight spans (`{{visual highlight elise
bars:A-B}}`) stay in bars.

### Bar map (the studio engraving's numbering)

The lesson's bar numbers are the ones the reader sees in the studio engraving. It prints bar numbers 9 and 17 at the
start of its second and third systems (`g.mNum`). It counts differently from Mutopia 931's own PDF
(`fur_Elise_WoO59-let.pdf`, LilyPond 2.18, which counts **both** endings of the first repeat as bar 8): here the first
ending is bar 8 (a short 2/8 bar, ending bracket "1", `rptend` bar line) and the second ending is bar 9 (bracket "2"),
so the second strain is bars 10-22 (`rptstart` bar line at bar 10) and its endings are bars 23 and 24. (An earlier
draft of this lesson used Mutopia's count; every number from its bar 9 up went up by one on 2026-11-29. Wikipedia's
analysis numbers the F major section from bar 23 with yet another count; the lesson does not use that number.) The
pickup is written `bar 0` in tokens; notes.json labels it '0'.

The render plays A, A, B, B: measure labels in notes.json run 0-8, 0-7, 9, 10-22, 23, 10-22, 24. Bars 8 and 9 each
sound once (8 the first time, 9 the second); bars 10-22 sound twice.

| Bar | Top staff (pitch from notes.json MIDI, sign from score.svg `g.accid`) | Used in |
|---|---|---|
| 0 (pickup, 1/8) | E5 D♯5(♯) | scenes 1, 3; practice 1 |
| 1 | E5 D♯5(♯) E5 B4 D5(♮) C5 | scenes 1-3; practice 2; now-you-can-read |
| 2 | A4 (8th), r16, C4 E4 A4 | |
| 3 | B4 (8th), r16, E4 G♯4(♯) B4 | practice 3 |
| 4 | C5 (8th), r16, E4 E5 D♯5(♯) | read-aloud |
| 5 | = bar 1 | scene 5 |
| 6 | = bar 2 | |
| 7 | B4 (8th), r16, E4 C5 B4 | |
| 8 | ending 1: A4 (quarter), repeat dots (2/8) | scene 5 visual, read-aloud |
| 9 | ending 2: A4, r16, B4, then C5 D5 (lead-in); bar number 9 printed | deeper-pickup |
| 10-13 | E5. G4 F5 E5 / D5. F4 E5 D5 / C5. E4 D5 C5 / B4 r E4 E5 r | |
| 14 | r E5 E6 r r D♯5(♯); lower staff (treble clef) E5 D♯5(♯) E5 | scene 2 clip |
| 15 | E5 (8th), r16, D♯5(♯) E5 D♯5: two D♯s, one sharp, before the first (as Mutopia's PDF writes it). Lower staff (in treble clef from the clef change at the end of bar 13 to the one in bar 16): D♯5(♯) at 26.875 s, then E5; so the bar holds three D♯s and two sharps, one per staff (top staff D♯s 27.292 and 27.708 s; score.svg measure w1rp3ts8: two `data-accid="s"`, the second top-staff D♯ only `data-accid.ges`) | scene 2 visual; practice 4; track cue |
| 16 | = bar 1 | scene 2 clip |
| 17 | = bar 2; bar number 17 printed | scene 2 clip |
| 18-22 | = bars 3-7 | |
| 23 | ending 1: A4, r16, B4 C5 D5, repeat dots | |
| 24 | ending 2: A4, r16, chords C5 (E4 F4 E4 G4 below); lower staff B♭3 twice, a flat drawn on the first only | track cue |

### Every `bars:` use as first drafted (now converted; see "Seconds")

text.md:
- `{{hear elise bars:0-3}}` ×4 (scene 1 twice, scene 3 twice)
- `{{hear elise bars:1-4}}` ×2 (scene 2; now-you-can-read)
- `{{hear elise bars:14-17}}` (scene 2)
- `{{hear elise bars:5-8}}` ×2 (scene 5; now-you-can-read): the first time through, ending 1
- `{{hear elise bars:0-8}}` (scene 5): pickup to ending 1
- `{{hear elise bars:0-4}}`, `{{hear elise bars:4-8}}` (read-aloud): bar 8 = ending 1
- `{{visual highlight elise bars:1-1}}`, `bars:15-15`, `bars:8-8` (scenes 2, 2, 5)
- `{{practice name elise bars:0-1}}`, `{{practice name elise bars:1-1}}`, `{{practice read elise bars:3-3}}`,
  `{{practice read elise bars:15-15}}`
lesson.json elise cues: `"t": "bar:0"` ×2, `bar:1`, `bar:3`, `bar:8`, `bar:15`, `bar:24`.

Because the render plays the repeats, every clip above means the first pass through those bars.

### Clip lengths (from notes.json, first pass)

Measure starts (ms): bar 0 0, 1 417, 4 4167, 5 5417, 8 9167, then the repeat's bar 0 at 10000; bar 14 25417, bar 18
30417. A bar of 3/8 lasts 1250 ms (an eighth note 417 ms, the edition's `\tempo 4 = 72`). Clips: bars 0-3 4.2 s
(0-4167); 1-4 5.0 s (417-5417); 14-17 5.0 s (25417-30417); 5-8 4.6 s (5417-10000; bar 8 = ending 1, two eighths);
0-4 5.4 s; 4-8 5.8 s (4167-10000); 0-8 10.0 s. All within 3-15 s.

## Demo elise-dsharp (lesson.json "demos")

Written from the same source, pickup to bar 8 ending 1, beat = eighth note, tempo 132, beat_group 3. Two silent beats
first so the pickup falls on the last beat of a bar (as chapter 2's lament-bass demo does); 27 beats = 12.3 s. Left
hand from the lower staff (A2 E3 A3 / E2 E3 G♯3), lengths held to the edition's pedal releases (Ped. for 2.75 eighth
beats in bars 2-4 and 6-7; no pedal in ending 1). The only difference between the two variants: MIDI 75 (D♯5) → 74
(D5) at demo beats 2.5, 3.5, 14.5, 15.5 (the pickup's, bar 1's, bar 4's and bar 5's D♯). Not yet rendered or heard;
loudness match is by construction (same velocities, 72 melody, 56 left hand).

## k525 (Eine kleine Nachtmusik, render: real seconds)

From `classical-style/ekn-allegro/index/notes.json` (ms; measure rows `[id, bar, onset]`):
- measures: bar 5 6857, bar 6 8571, bar 7 10286, bar 8 12000, bar 9 13714 → clip `6.857-13.714` (bars 5-8, 6.9 s)
- staff 1 note rows: G5 (79) 7286-7929; F♯5 (78) 9000-9643; G5 (79) 10714-11357; F♯5 (78) 12429-13071 (the four
  dotted quarters; every other staff-1 note in bars 5-8 lasts 214 ms or less) → "0:07.3, 0:09.0, 0:10.7, 0:12.4",
  quiz targets 9000 and 12429. Each long F♯ is preceded by a short F♯ (78) 214 ms long: 8786-9000 and 12214-12429
  (also 10071-10286 and 13500-13714), so the quiz prompt says "the long, held F♯" (notation review, 2026-11-29).
  tolerance_ms 150 (was 300): the windows 8850-9150 and 12279-12579 hold the long F♯s' onsets and leave out every short
  F♯ onset (8786 and 12214 fall 64 and 65 ms before them), so a tap on the short F♯ is not counted (re-review item 14)
- cue t 6.857 (bar 5), 9.0 (the first long F♯)
- Pitch spelling from Mutopia 900 `violin1.ly`: `fis8) fis4.` in bars 6 and 8 under `\key g \major`.

## nocturne (Lévy, real seconds)

From `romantic-piano-and-song/nocturne/sync.json` (seconds; measure rows `[id, bar, on_s]`, note rows
`[id, on_s, off_s, midi, staff]`):
- measures: '0' (pickup) 1.138, '1' 2.043, '2' 9.143, '3' 16.242; rec_span starts at 1.138, so the clip start 1.0 is
  just before the first note
- staff 1 rows: B♭4 (70) 1.138-2.043; G5 (79) 2.043; F5 4.65; G5 5.207; F5 5.695; E♭5 (75) 7.256-8.551; B♭4 (70)
  8.551-9.143; G5 9.143; C5 10.362; C6 11.064; G5 12.33; B♭5 (82) 12.893-14.396; A♭5 (80) 14.396-15.685; G5 15.685
- clip `1.0-15.68` (14.7 s): pickup to the end of the A♭5, stopping before the G5 attack at 15.685 (was `1.0-15.69`,
  which let 5 ms of the G5 in; changed after the re-review, 2026-11-29)
- clip `1.0-9.6` (8.6 s; scene 4's last clip and now-you-can-read): pickup, bar 1, and bar 2's ONE. Bar 2 starts at
  9.143 with G5 (79, staff 1) and C2 (36, staff 2); the next onset is 10.025 (staff 2: G3 55 and E4 64, the E♮ the
  scene 4 keysig answer names), so 9.6 holds the ONE for about 0.46 s and stops before the E♮. (Was `1.0-9.14`, which
  cut at the ONE's onset; changed after the notation review, 2026-11-29.)
- bar 2, staff 2, 10.025: E4 (64) = E natural, printed ♮ against the key signature (source `<g'' e'>`, line %2)
- text times: 0:01.1 (1.138), 0:02.0 (2.043), 0:07.3 (7.256), 0:08.6 (8.551), 0:12.9 (12.893), 0:14.4 (14.396)
- quiz targets 1138, 8551, 12893 (the three B♭s up to 0:16)
- These agree with chapter 6's MEASURE.md "Synced score corrections" and its cue "a lead-in note at 0:01.1, then the
  tune's first long note at 0:02.0".

## Bach (chapter 0's bach-prelude, played by reference)

`{{hear ch:how-to-listen/bach-prelude 0-14.32}}` reuses chapter 0's own clip (how-to-listen/text.md, "how-it-works").
`how-to-listen/bwv846/sync.json`: measures '1' 1.451, '2' 5.747, '3' 9.979, '4' 14.298, so the clip holds bars 1-3;
the first note row is C4 (60), staff 2, at 1.451 ("Its first note, middle C").

## Seconds (2026-11-29, reading lane, from studio's fur-elise/index/notes.json, played order A A B B)
Converted with handoff/lanes/reading-music-work/resolve-bars.py (repeat-aware: a span ending on the first ending, bar 8,
ends where the repeat starts, 10.0 s, not at bar 9's start on the second pass). Bar starts (first pass): 0 0.0, 1 0.417,
2 1.667, 3 2.917, 4 4.167, 5 5.417, 6 6.667, 7 7.917, 8 9.167 (to 10.0), 9 19.167, 10 20.417, 14 25.417, 15 26.667,
18 30.417, 24 54.167. Practice rounds widened to the 3 s clip minimum (single bars last 1.25 s): name bars 0-1 -> bars
0-3 (0-4.167); name bar 1 -> bars 1-3 (0.417-4.167); read bar 3 -> bars 2-4 (1.667-5.417); read bar 15 -> bars 15-17
(26.667-30.417). The prompts still point at the named bar; the hear button after each plays its neighbours too. Practice 4's span also
holds the left hand's D♯ in bar 15 (26.875 s, lower staff) and bar 16's D♯ (28.125 s, top staff); its answer names both,
since bar 15 alone (1.25 s) is under the 3 s minimum.

## Re-engraving check (2026-11-29, studio sha 0328c52)
Studio re-engraved fur-elise so the accidentals print as the source does (read from
`studio/out/reading/fur-elise/index/score.svg`, build.json studio_sha 0328c52;
notes.json timings unchanged, so no time in the lesson moved). Counted per measure, per staff, every `g.accid` with a
`data-accid` (drawn) against the note's MIDI from notes.json: 22 drawn signs, 17 sharps (11 on D♯, 6 on G♯), 4 naturals
(bars 1, 5, 16, 20), 1 flat (bar 24, lower staff, first B♭3). Two `g.accid` carry only `data-accid.ges` (sounding, not
drawn): bar 15 top staff's second D♯5 (note o193a927, 27.708 s) and bar 24 lower staff's second B♭3. Measure ids in this
engraving: bar 14 tx40buy, bar 15 w1rp3ts8, bar 24 rs0rooa.

## Steppeler recording (2026-11-29, owner's pick A)
The elise track plays Sebastian Steppeler's recording (rec-fur-elise-steppeler, Commons Fur_Elise.ogg, CC BY-SA 3.0, sha256 7724e054...), synced to the same engraving by studio 711bb9f (sync.json 756699a8...; 46 played-order measures, the same rows as the render; end_s 62.043; 224 of 265 onsets matched; bar 24 corrected to 1.44 s). Every elise time was remapped bar by bar from the render (notes.json measures) to the recording (sync.json measures), linear inside a bar (handoff/lanes/reading-music-work/l4-steppeler.py). Bar starts, first pass: 0 0.215, 1 0.702, 3 3.593, 4 5.016, 5 6.426, 8 10.646 (to 10.937, where the repeat starts), 14 29.832, 15 30.824, 18 34.487, 24 60.598 (ends 62.043). Clips that started at the render's 0 start at 0 (the lead-in before the pickup at 0.215). Track end 62.343. Clip lengths now 3.7-10.7 s.
- Clip starts moved 0.2 s earlier (course-review S-R8, 2026-11-29: the 0.5 s fade-in hid the first attack): 0.702->0.502, 2.148->1.948, 5.016->4.816, 6.426->6.226, 29.832->29.632, 30.824->30.624. Ends unchanged.
- Revised the same day: with the course lane's 30 ms fade-in (9d68dcf) the starts sit 0.03 s before each first note (0.672, 2.118, 4.986, 6.396, 29.802, 30.794); the 0.2 s lead-in had played the previous note (course-review).

## Week-1 basics additions (2026-11-29; owner: "we need to teach all")

Read from studio's fur-elise engraving: MusicXML `_work/fur-elise.musicxml`, `fur-elise/index/score.svg` (sha256
6bf96fd3…) and the Steppeler `sync.json` (sha256 756699a8…, the file this lesson's elise times already use).

- Repeat and endings (story-3, practice round 5). MusicXML barlines: bar 8 left `ending 1 start`, right `ending 1
  stop` + `repeat backward`; bar 9 left `ending 2 start`, right `ending 2 stop`; bar 10 left `repeat forward`; the same
  pattern at bars 23-24. No forward repeat before bar 8, so the repeat goes back to the start (the pickup, bar 0).
  score.svg: 2 `rptend` and 1 `rptstart` bar lines; `g.ending` voltaBracket texts "1" at x 19080 y 334 (end of the
  first system) and "2" at x 768 y 5310 (start of the second system, which the engraving numbers 9). So bracket 1 is
  at the end of the first line and bracket 2 at the start of the next, as the text says.
- Played order (sync measures): 0 0.215, 1 0.702, ..., 6 7.819, 7 9.189, 8 10.646, then 0 10.937, 1 12.341, ...,
  6 19.557, 7 20.979, 9 22.564, 10 23.940, 11 25.304. Clips: first time 7.819-12.341 (bars 6, 7, 8, the pickup and
  the start of bar 1 again; 4.5 s); second time 19.557-25.304 (bars 6, 7, 9, 10; 5.7 s); practice round 5 uses the
  second-time clip. Bar 9's rising sixteenths B, C, D: deeper-pickup (mutopia-931), unchanged.
- Half step / whole step (story-1): E-D♯ adjacent keys (the lesson's own opening); D-E has D♯ between; E-F and B-C have
  no black key between. General keyboard facts [omt-halfsteps].
- Major scale (story-4): pattern W W H W W W H [omt-major]; G major's F♯ = K. 525's one-sharp key signature (story-4's
  existing highlight answer: "One sharp on each of the four staves, at the place for F").
- Order of sharps/flats (deeper-order): F C G D A E B; B E A D G C F; key from signature (half step above the last
  sharp; next-to-last flat; one flat = F major) [wiki-keysig]. Nocturne: three flats B♭ E♭ A♭, E-flat major (story-4
  highlight, imslp-chopin-op9). Waltz: four sharps F♯ C♯ G♯ D♯, C-sharp minor (lesson 7 story-2, waltz MusicXML
  `fifths 4`).
- Highlight (story-3, endings): type `repeat` (studio: lights g.barLine[data-form^="rpt"], g.ending, g.repeatMark), not
  bars:8-9, so the signs themselves light. On this score.svg it lights 3 repeat bar lines (2 rptend at the ends of bars 8
  and 23, 1 rptstart at bar 10) and 4 ending brackets (MusicXML endings: bar 8 "1", bar 9 "2", bar 23 "1", bar 24 "2");
  no repeatMark. The answer text names all of them.

## Practice rounds 6-7 and the should-fixes (added 2026-11-29, course-review WEEK1-REVIEW M2, S1, S2)

- Round 6 (nocturne, key from a signature): three flats B♭ E♭ A♭ (story-4's keysig highlight answer; mutopia-1590);
  the next-to-last flat E♭ names E-flat major (wiki-keysig; deeper-keys: "Chopin's nocturne in E-flat major",
  imslp-chopin-op9). Clip 1.0-9.6 (story-4's own span).
- Round 7 (k525, the major scale): one sharp F♯ (story-4's keysig highlight); G major = G A B C D E F♯ G, the only
  major scale with exactly F♯; D major has F♯ and C♯, F major has B♭ (omt-major, wiki-keysig). Clip 6.857-13.714
  (story-4's span).
- S1, forward repeat: MusicXML bar 10 left barline `repeat forward` (rptstart in score.svg, drawn at the start of bar
  10, right after bar 9); bar 23 right `ending 1 stop` + `repeat backward` (rptend). So the second part's repeat goes
  back to bar 10, not to the pickup.
- S2, G major on white keys: G A B C D E F G gives E-F a half step (pattern: whole) and F-G a whole step (pattern:
  half); F♯ makes E-F♯ whole and F♯-G half (omt-halfsteps).
- Nit: the repeat sign's dots and double bar are the last thing in bar 8 (bar 8 right barline: ending 1 stop + repeat
  backward).

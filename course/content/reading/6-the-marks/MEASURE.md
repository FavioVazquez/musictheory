# MEASURE: Reading music, lesson 6 (Chopin, Waltz Op. 64 No. 2; tracks `waltz`, `pedalon`, `pedaloff`)

Written 2026-11-29; review fixes re-checked against sync.json, score.svg and pedal.json 2026-11-29; everything
re-checked against the corrected engraving and sync of studio 414579c the same day (last section). No time is guessed: every number is read from the studio's files (studio lane, read-only, root
`studio/out/reading/`), or measured on the recording as noted.

- `waltz-op64-2/sync.json`: studio 414579c, sha256 `c0260a71cdcc1673a8a79c7ad6a8fffcc592f9bd8cd5b7284440b7c34760cb66`,
  **in seconds** (replaces studio 0c40c80, sha256 `32043e2f…d615`; the first copy, studio 6c0423c, was in
  milliseconds). Bar-line times are unchanged in 414579c (all 51 bar starts below re-read, 0 differences); note ids
  are new; 14 bars of running eighths were re-timed evenly (`checks.evened_bars`: 10, 35, 43, 59, 108, 116, 124, 143,
  144, 164, 172, 180, 185, 188). Rows: `measures: [id, bar, on_s]` (194 bars, pickup = bar 0), `notes: [id, on_s, off_s,
  midi, staff]` (1899 notes; staff 1 = upper, right hand; 2 = lower, left hand). Method: chroma-DTW + onsets, 897 of
  980 score onsets matched (build.json `sync_checks`).
- `waltz-op64-2/index/score.svg` (Verovio 6.4.1, studio 414579c, sha256 `1a73d197a40ba04cafd0415739e8131ba5fa883f75c55f8385d83e6534c990b0`
  per build.json; replaces `326ddde9…f8cad`): every mark was read by
  parsing the SVG (g.measure → bar via the sync's measure ids; inside each: g.dir text, g.dynam glyph E52B = pp,
  g.hairpin polyline (open end vs point gives crescendo or diminuendo; spanning continuations sit outside the
  measure), g.slur, g.tie, g.artic (E4A1 accent below, E4A2 staccato above, with the owning note's data-pname/oct),
  g.pedal (E650 Ped., E655 ✱)). Cross-checked against the corrected MusicXML the SVG was engraved from
  (`_work/waltz-op64-2.musicxml`, the `fixed_musicxml_sha256` in build.json: `173a3573…2705` for the first pass,
  `5928a211…b76a1a` for 414579c) and against the
  first-edition scan (IMSLP #400822, pages 4-5 viewed for bars 0-3 and 39).
- `waltz-pedal/` (the render pair; studio 414579c re-rendered `score.svg`, sha256 `18ab4e3b…3498c`, which now draws
  the edition's five hairpins of bars 0-8: a diminuendo 0-2, crescendos in 3, 4, 7, 8; the mp3s and `pedal.json` are
  unchanged, `notes.json` has new ids): `notes.json`, `pedal.json` (`duration_ms` 12500; measures bar 0 at 0 ms, bar 1 at
  500, then every 1500 ms: bar 4 at 5000, bar 5 at 6500, bar 8 at 11000; CC64 down/up pairs 500/1446, 2000/2946,
  3500/4446, 6500/7446, 8000/8946, 9500/10446, 11000/11946: seven downs, none in bar 4); with-pedal.mp3 and
  without-pedal.mp3, 17.502 s each, both -23.0 LUFS (their `.loudness.json`).

Clock times in visible text are whole-second m:ss, rounded to the nearest second (half up); the seconds in `hear`
tokens and cues keep the sync's precision. Clip starts sit 0.1-0.2 s before the first bar's start; ends sit on the
next bar's start or just before it.

## rec-chopin-op64-2-gurevich (track `waltz`, start 0.0, no excerpt window)

### Bar starts used (measures rows, seconds)

| Bar | on_s | id | Bar | on_s | id |
|---|---|---|---|---|---|
| 0 | 0.215 | bvdwnw3 | 53 | 65.794 | a1whktuo |
| 1 | 0.766 | y1vzxpsz | 57 | 68.876 | s7zsj8h |
| 2 | 2.543 | fuxtyq2 | 61 | 71.924 | i4tdpy3 |
| 3 | 3.901 | p19fpocf | 65 | 76.423 | isjmedp (Più lento) |
| 4 | 5.312 | tpbew63 | 73 | 85.478 | a1bhntis |
| 5 | 6.960 | | 90 | 106.841 | f179u8zu |
| 6 | 8.411 | | 92 | 108.838 | |
| 7 | 9.665 | | 93 | 109.778 | h1xa2t8z (poco ritenuto) |
| 8 | 10.983 | rbh77w9 | 94 | 110.782 | p11cqt5e |
| 9 | 12.579 | m1gwqlz9 | 97 | 114.231 | ocnw3w |
| 12 | 16.562 | t1u82xkh | 98 | 116.500 | o117lo9u (Più mosso) |
| 13 | 17.804 | isyaydf | 114 | 132.452 | tyo7ec4 (pp) |
| 14 | 19.104 | y1fo483k | 127 | 142.629 | |
| 16 | 21.531 | twkfadk | 130 | 147.023 | y1hob4na (Tempo primo) |
| 17 | 23.104 | t19xiuw6 | 133 | 151.586 | |
| 31 | 42.986 | | 138 | 159.033 | roxkw4v |
| 32 | 44.797 | e898lo3 | 162 | 195.878 | xf1pzb4 (Più mosso) |
| 33 | 47.409 | ggrmzcg | 178 | 210.901 | e6819xr (pp) |
| 34 | 48.895 | v1400e0i | 192 | 222.528 | ljrkjwn |
| 35 | 49.952 | | 193 | 224.148 | d1rqjjwk |
| 38 | 52.843 | ri43v6u | last note off | 227.393 | |
| 39 | 53.772 | c1187ai4 | | | |
| 41 | 55.507 | a1gkopr9 | | | |
| 42 | 56.372 | ov4shx9 | | | |
| 45 | 58.921 | enq0w4u | | | |
| 46 | 59.815 | | | | |
| 47 | 60.621 | mhkdm3n | | | |
| 48 | 61.515 | e17mx2cj | | | |
| 49 | 62.560 | h19zt0hj (pp) | | | |
| 50 | 63.431 | vx2lrmh | | | |
| 51 | 64.221 | | | | |

### Notes cited (notes rows)

| What | on_s | Row |
|---|---|---|
| bar 1: E5 joins the held G♯4 ("a higher note joins it above, at 0:01") | 0.766 | odv9aoz E5 (midi 76) at 0.766; G♯4 pickup szmrlyf 0.215, tied G♯4 ld8vgjr 0.766 |
| bar 39: the low G♯3 the climb starts from ("0:54"), the second note of the bar, with the accent below it | 53.923 | u167xq94, midi 56, staff 1 |
| bar 41: the top of the climb, A5 ("an A at 0:56") | 55.658 | r1jxqae0, midi 81, staff 1 |
| bar 48: the high C♯7, highest note of the piece ("1:02") | 61.515 | r1m2yqlt, midi 97 (max of all 1899 rows; also at 74.745, 131.483, 144.573, 209.972, 224.148) |
| bar 48: the G♯4 after the rest | 62.401 | w1fnb7gf, midi 68, staff 1 |
| bar 48: the left hand's low C♯ the Ped. holds (scene 5, cue 61.515) | 61.515 | auxtxyz, midi 49, staff 2; next chord G♯3 E4 at 62.241 (c1kyfxpe, fjqn641) |
| bar 193: the right hand's last note, C♯7 ("3:44" not printed; cue at 224.148) | 224.148 | qi6ry7h, midi 97 |

### Clock times in the text

| Text | m:ss | from |
|---|---|---|
| scene 1, bars 53-60 | 1:06 to 1:12 | bar 53 65.794, bar 61 71.924 (8 bars in 6.130 s) |
| scene 1, bars 65-72 | 1:16, "about 9" s | bar 65 76.423, bar 73 85.478 (8 bars in 9.055 s) |
| poco ritenuto | 1:50 | bar 93 109.778 |
| Più mosso | 1:57 and 3:16 | bar 98 116.500 (half up), bar 162 195.878 |
| Tempo primo | 2:27 | bar 130 147.023 |
| Tempo primo check | 12.0 s and 11.8 s | bars 130-137: 159.033 - 147.023 = 12.010; bars 1-8: 12.579 - 0.766 = 11.813 |
| scene 2, bar 32 | 0:45 | 44.797 |
| scene 3, top note / bar 49 | 1:02 / 1:03 | 61.515 / 62.560 |
| scene 3, pp at bars 114 and 178 | 2:12 / 3:31 | 132.452 / 210.901 |
| scene 3, bars 12-13, bar 16 | 0:17 to 0:19, 0:22 | bar 12 16.562, bar 14 19.104, bar 16 21.531 |
| scene 4, first note held, E5 enters | 0:01 | 0.766 |
| scene 4, low G♯ / A at the top | 0:54 / 0:56 | 53.923 / 55.658 |
| scene 5, high C♯ | 1:02 | 61.515 |
| practice 1, Tempo primo | 2:27 | 147.023 |
| practice 4, poco ritenuto | 1:50 | 109.778 |

### Bar lengths (next bar's on_s minus this bar's), for the rubato and tempo claims

Bars 1-8 (scene 2, the wave marks): 1.777, 1.358, 1.411, 1.648, 1.451, 1.254, 1.318, 1.596 (shortest bar 6, longest
bar 1). Bars 0-8 together: 12.579 - 0.215 = 12.364 s ("12.4"). The render: 0 to 12.5 s (bar 9 would start at
12.5), every bar 1.5 s.
Bars 31-35: 1.811, **2.612** (bar 32), 1.486 (bar 33), 1.057 (bar 34), 0.981. Bars 35-47 all between 0.806 and 0.981
("from bar 35 to bar 47 each of her bars lasts under a second"; bar 34 is 1.057 and bar 48 1.045, so neither is
included); bars 1-16 between 1.155 and 1.777.
Bars 90-97: 1.021, 0.976, 0.940, 1.004, **1.510** (bar 94), 0.876, 1.063, **2.269** (bar 97). Practice 4 compares bars
94 and 97 with bars 92, 93, 95 and 96 (0.940-1.063, "about 1 second each"), all inside its clip 108.7-116.5.
Bars 53-60 average 0.766 s; bars 65-72 average 1.132 s (cue at 76.423: "0.77 seconds a bar", "1.13 seconds").

### Loudness (measured 2026-11-29 for the sound claims; RMS per bar of the FLAC, mono 22.05 kHz, dBFS)

Measured with ffmpeg + numpy on `studio/sources/raw/reading/gurevich-op64-2.flac` (sha256 d90a5976…08c9cb), one value
per bar between bar starts. These numbers only check the direction of the claims; the claims are worded by ear-level
events (fades, peaks), not by levels.

- Bars 9-16 (scene 3, "grows to bars 12-13, fades through 16"): -23.6, -21.2, -21.2, **-15.6**, **-16.6**, -19.6,
  -19.8, -25.9.
- Bars 45-50 (scene 3, "softest around the top note and the start of bar 49, then grows"): -16.5, -21.5, -27.0,
  **-28.3**, **-26.6**, -21.8.
- Bars 14-16 (practice 3, "fades towards bar 16"): -19.6, -19.8, -25.9.
- Not claimed: how soft Gurevich plays the pp passages overall (bars 49-61 average -21.1, about as loud as bars
  33-48 at -20.6), or how strongly she plays the accents at bars 39, 104 and 168 (no level step at the accented
  notes in 10-50 ms windows). The text says only that the pp is relative and the amount is the player's choice, and
  describes the accent as what the sign asks for.

### Hear clips (start-end, what bounds them)

| Clip | Bars | Start from | End from |
|---|---|---|---|
| 65.7-71.92 | 53-60 | bar 53 at 65.794 | bar 61 at 71.924 |
| 76.3-85.48 | 65-72 | bar 65 at 76.423 | bar 73 at 85.478 |
| 146.9-159.03 | 130-137 | bar 130 at 147.023 | bar 138 at 159.033 |
| 0-12.58 | 0-8 | the pickup at 0.215 | bar 9 at 12.579 |
| 42.9-49.95 | 31-34 | bar 31 at 42.986 | bar 35 at 49.952 |
| 58.8-64.22 | 45-50 | bar 45 at 58.921 | bar 51 at 64.221 |
| 12.4-23.1 | 9-16 | bar 9 at 12.579 | bar 17 at 23.104 |
| 0-3.9 | 0-2 | the pickup at 0.215 | bar 3 at 3.901 |
| 52.7-56.37 | 38-41 | bar 38 at 52.843 | bar 42 at 56.372 |
| 59.7-63.43 | 46-49 | bar 46 at 59.815 | bar 50 at 63.431 |
| 222.4-227.39 | 192-193 | bar 192 at 222.528 | last note off 227.393 |
| 55.4-58.92 | 41-44 | bar 41 at 55.507 | bar 45 at 58.921 |
| 58.8-62.56 | 45-48 | bar 45 at 58.921 | bar 49 at 62.560 |
| 62.45-68.87 | 49-56 | bar 49 at 62.560 | bar 57 at 68.876 |
| practice 142.5-151.59 | 127-132 | bar 127 at 142.629 | bar 133 at 151.586 |
| practice 3.8-6.96 | 3-4 | bar 3 at 3.901 | bar 5 at 6.960 |
| practice 19.0-23.1 | 14-16 | bar 14 at 19.104 | bar 17 at 23.104 |
| practice 108.7-116.5 | 92-97 | bar 92 at 108.838 | bar 98 at 116.500 |

The wave in scene 2 marks bar starts 1-8: @0.766, 2.543, 3.901, 5.312, 6.960, 8.411, 9.665, 10.983.

### Sections and cues

Sections copy lesson 7's (same track, same letters): 0.0, 47.409 (bar 33), 76.423 (65), 116.5 (98), 147.023 (130),
195.878 (162), end 230.1 (the file's length, 230.058 s). Cues: 0.0 (before the pickup), 16.562 (bar 12), 44.797
(32), 53.772 (39), 61.515 (48), 62.56 (49), 76.423 (65), 109.778 (93), 147.023 (130), 224.148 (193). Score keys in
ms, as the guide expects: 0 C♯ minor, 76423 D♭ major, 116500 C♯ minor (lesson 7's values).

## Render pair (tracks `pedalon`, `pedaloff`; times are render seconds)

- Clips `pedalon 0-12.5` and `pedaloff 0-12.5`: bars 0-8 (bar 0 at 0, bar 9 would start at 12.5). Scene 2 also uses
  `pedalon 0-12.5` as the strict-time comparison (every bar 1.5 s, 120 quarter notes a minute: quarter = 500 ms).
- "Its first low C♯, half a second in": bar 1's C♯2 (midi 37) at 500 ms (notes.json row i1cvujde in 414579c, n2djcjv before; 500-1000).
- "In bar 4 (0:05 to 0:06.5)": bar 4 at 5000-6500 ms, no CC64 in that span (bar 3's up at 4446, bar 5's down at 6500;
  pedal.json re-read 2026-11-29).
- Measured 2026-11-29 (ffmpeg + numpy, energy below 160 Hz, 0.25 s windows in the second half of each beat): bar 1
  beat 2, with pedal 21.2 dB vs without 7.9 dB (the C♯2 rings on only with the pedal); bar 6 beat 2, 16.1 vs 6.0; bar
  4, all three beats within 0.4 dB (no pedal in either). The low notes in bars 2, 3, 5, 7 and 8 also sound in the
  chords themselves, so the difference there is smaller; the text names bar 1 and bar 4 only.
- Cues: 0.5 (bar 1), 5.0 (bar 4), 6.5 (bar 5).

## Marks re-read for the review fixes (score.svg, 2026-11-29)

Parsed per g.measure (data-id matched to the sync's measure ids): octave sign g.octave with glyph E510 (a plain "8")
inside bars 47 and 192 (the text says "from bar 47", "a small 8 with a dashed line that ends in a short hook"; not
"8va"); accent g.artic E4A1 in bars 39, 104 and 168 only, none in bars 55, 120 and 184; staccato E4A2 in bars 48, 94
and 193 (among the seven); bar 32 has Ped. (E650), the release sign (E655) and one slur but no g.dir (so "no tempo
word", not "no mark"); bar 33 has no g.dir (no Più mosso). No time token changed in this pass.

## Re-checked for studio 414579c (corrected engraving and sync, 2026-11-29)

Files: score.svg sha256 `1a73d197…4c990b0`, sync.json sha256 `c0260a71…760cb66` (both match build.json `files`),
waltz-pedal/score.svg sha256 `18ab4e3b…3498c`. Parsed the same way as above (scratch scripts, not kept).

- Accents: 3 g.artic E4A1, in bars 39, 104 and 168, each inside the g.note of the bar's second right-hand note
  (data-pname g, data-oct 3: G♯3 from the key signature; ids u167xq94, h1b78imu, s2fo2pq), drawn below its notehead.
  None in bars 55, 120, 184. Staccato E4A2 unchanged: bars 48, 64, 113, 129, 177, 193 (on the C♯, written c6) and the
  bar-94 chord; 10 g.artic in all. Text changed: scene 4 prose ("under the second note of bar 39, the low G♯ the
  climb starts from, and again under the same note in each later B section"), the bars:39-41 highlight's Look for and
  answer, cue 53.772, the artic highlight answer.
- Hairpins: 77 g.hairpin (27 crescendo, 50 diminuendo; direction from which end of the polyline is open) plus 8
  continuation pieces ("spanning") where one crosses a line break (bars 45→47-48, 66→68, 74→76, 90→91-92, 126→128-129,
  134→135, 146→147, 189→190-193). Every one matches the edition check's list. Bars the text names, as drawn: crescendo
  in bar 10, crescendo 12-13, diminuendo 14-16 (scene 3, cue 16.562, practice 3); a diminuendo in each of bars 41-44,
  then one from 45 to 48 (read-aloud); diminuendo from the pickup to bar 2 (deeper-dynamics, new sentence). None in
  bars 5-6, 19-20 or 49-60 (the read-aloud's bars 49-56 claim no hairpin). The render pair's score.svg draws five
  hairpins (0-2 dim; 3, 4, 7, 8 cresc); the pair's text and cues name none.
- Unchanged and re-read: 6 g.dir (bars 0, 65, 93, 98, 130, 162; none at 33); 3 g.dynam pp (49, 114, 178); 307 g.pedal,
  34 bars without pedal (0, 4, 12, 16, 18, 22, ... as listed in claims); bar 45 Ped. with its release sign in 46; bars
  41-44, 48, 50-61 and 193 Ped. + release; bar 49 none; 6 g.octave E510 (bars 47, 63, 112, 128, 176, 192); 103 g.slur
  + 20 continuation pieces; one slur in each of bars 34-38; bar 39's slur starts after the G♯3 notehead (x 15911 vs
  head 15692) and its continuation ends in bar 41; bar 0's tie szmrlyf → ld8vgjr.
- Times: all 51 bar starts in the table above equal the new measures rows (0 differences); every note time in "Notes
  cited" was found in the new notes rows at the same time, MIDI number and staff (new ids written in). No time cited
  in this lesson for a single note lies in an evened bar (bars 10, 35, 43, 59, 108, 116, 124, 143, 144, 164, 172,
  180, 185, 188), so no time token changed. Clips touching evened bars, still bounded by unchanged bar starts and
  covering their labels: 12.4-23.1 (bars 9-16, includes 10), 55.4-58.92 (bars 41-44, includes 43), 62.45-68.87 (bars
  49-56: no evened bar). The loudness figures are per bar between bar starts, so they stand.

## Deeper: slow to fast, and a number (week 1, 2026-11-29)

- BPM ranges and the Baroque Largo/Adagio shift: Wikipedia "Tempo" (source wiki-tempo), read 2026-11-29 through a
  search summary of the article's basic tempo markings: Largo 40-66, Adagio 44-66, Andante 56-108, Moderato 108-120,
  Allegro 120-156, Presto 168-200, "very rough approximations for 4/4 time" that vary by composer and work; a modern
  Largo is slower than Adagio, in the Baroque faster. The text merges Largo and Adagio as "around 40 to 66".
  To re-read on the article itself before release (fact-checker).
- No metronome mark in our waltz score: the engraving's MusicXML (studio's waltz-op64-2.musicxml) has no
  `<metronome>` element and no `<sound tempo>` attribute (grep, 2026-11-29).

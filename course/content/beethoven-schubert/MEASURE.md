# How the listening moments were measured (chapter 5)

Measured 2026-11-26 on the research downloads in `course/work/quiet-discs/ch5/` (the same files the proposed media
rows in `work/beethoven-schubert/media.tsv` fetch; sha256 prefixes below), with the course environment,
single-threaded and niced (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 nice -n 10 .venv/bin/python
-I ...`, one or two processes at a time). The scripts are in `course/work/beethoven-schubert/` (git-ignored) and are
described here so each step can be redone. Every track has `start` 0, so the times in chapter.json, in text.md and in
the cue texts are seconds in the raw file, the guide's clock.

**The Fifth is the Fulda recording.** The owner's ear check of 2026-11-26 chose the Fulda Symphonic Orchestra; every
Fifth time below was measured on the Fulda file (`b5-i-fulda.ogg`). An earlier pass on the Skidmore recording was
discarded; none of its times is used. To swap recordings again, re-run the section "Symphony No. 5" on the new file:
nothing in text.md or chapter.json assumes a tempo.

**The Pathétique is our render** (studio 97b2b23, `--ly-tempo --ly-repeats once`). Its times come from the render's
`notes.json` (section "Pathétique: times from the render's notes.json" below); the provisional MIDI-based times of the
first draft are kept below only as a record.

**Parity notes.** Five guided tracks (four recordings and one render), three demos, a thirteen-part explorer, four
turning points, three deeper items, seven key works, two bridges, 19 Meanwhile items (8 with images), 12 glossary
terms, a 12-event era line (largest gap 4 years = 13% of the 30-year span). Tap quizzes on all tracks but Gute Nacht,
whose voice entries could not be placed exactly (see its section). Real explorer excerpts: violin and trumpet reuse
rows that pass the gate (chapters 4 and 3); oboe, horn and voice come from this chapter's own recordings; the other
eight instruments have none (claims.md, "Gaps").

## Tools used (scripts in work/beethoven-schubert/)

1. **feat.py**: per recording, cached in `feat/*.npz`. sr 22050. STFT (n_fft 2048, hop 256) power summed into total,
   low (20-250 Hz), mid (250-1500 Hz) and high (1.5-5 kHz) bands, in dB re. the file's loudest frame; spectral
   centroid; `onset_strength` and `onset_detect` (hop 128); `librosa.beat.beat_track` on the onset envelope (hop 256,
   `tightness=400`, `start_bpm` near the heard tempo); `chroma_cqt` (hop 2048, 36 bins per octave).
2. **q.py**: queries of the cache. `lev` (band levels per 0.1-1 s, with onsets), `on`, `beats`, `key`
   (Krumhansl-Schmuckler correlation of the mean chroma over a window, best four keys), `match` (an 8-25 s chroma
   reference slid along the file, mean cosine of the frame-wise diagonal, best six), `jumps` (level changes over a
   2-s lag above a threshold), `env`.
3. **tmatch.py**: the same chroma match at all twelve transpositions (for returns in a new key).
4. **notes.py**: the three strongest CQT bins (12 per octave, C2-C7, hop 512) and the RMS per 0.1-0.25 s: note names
   over time, to place a note or a chord change.
5. **pyin.py**: `librosa.pyin` (hop 256) on a window, median voiced pitch per 0.2-0.25 s: sung pitches.
6. **Score alignment** (Erlkönig): `work/quiet-discs/ch5/midi_dump.py` (music21, run with `.venv-studio`) turns the
   Mutopia 1030 MIDI into notes; `midi_align.py` makes a chroma sequence from the score, searches the transposition
   whose mean profile best matches the recording, and maps each bar's first beat to the recording by global DTW.
7. **pathetique_bars.py / pathetique_events.py** (music21): bar starts and note onsets of the Mutopia 299 MIDI by its
   own tempo map.
8. **Gate** figures are the research's, from `scripts/check-gate.py`'s measure on files cut as the build cuts them
   (`work/quiet-discs/ch5/gate-whole.json`, `gate-passages.json`, `gate-clips2.json`): every recording passes
   whole ("none" = no hiss band, the music reaches 12 kHz).

## Symphony No. 5, I (rec-sym5-fulda, sha256 874cc0e6..., 436.02 s)

- Beats: 684 tracked, IBI median 0.639 s (s.d. 27 ms). Not used for cues: the movement's fermatas and tempo changes
  break the grid, so moments are placed by levels, notes and chroma.
- **Opening** (notes.py 0-8 s): G (G2-G4) 0.15-0.7 s, E♭ 0.8-2.7 s; F 2.8-3.4 s, D 3.5-6.0 s, fading (RMS -37 to
  -46 dB by 6.0-6.5 s); onsets 0.157, 2.856 s. Soft music from 6.6 s. Hero clip 0-6.5. Wave marks 0.15, 0.8, 2.8,
  3.5. Levels rise from -25..-22 dB (6.5-13.5 s) to -10.5 dB at 14.0 s.
- **The orchestra shouts it**: loud chords 14.0-16.3 s (total -8.9 to -10.5 dB); a high held note 16.5-18.3 s
  (centroid 2100-2700 Hz, level falling to -38 dB); A♭ (G#2/G#4) 18.4-18.9 s (onsets 18.425, 18.460), F
  19.0-21.2 s held (-15 dB), fading by 21.9 s. Clip 13.8-22.0.
- **Horn call** (notes.py 42-47 s): low band falls to -42/-48 dB at 44.0-45.0 s (no bass); B♭4 43.6-44.0, E♭4
  44.1-44.6, F4 44.7-45.3, B♭4 45.4-46.3 s. Second theme from 46.4 s; key 46.4-61.0 s: E♭ major 0.85 (B♭ major
  0.83).
- **The low strings' rhythm under the second theme** (quiz targets): low-band rises at 47.55 s (-33.7 -> -25.8 dB by
  47.7), 50.15 (-29.9 -> -25.8), 52.6 (-40.8 -> -26.2), 55.2 (-45.6 -> -24.0 by 55.7), 57.7 (-42.0 -> -26.5 by
  57.9); strongest low bins B♭2 then E♭2 in each (47.7-48.5, 50.2-51.0, 52.7-53.6 s): short notes on B♭, a long one
  on E♭. Every 2.5-2.6 s. Tolerance 600 ms. Clip 43.2-58.2 holds the horn call and all five.
- **Closing group (bar 110)**, re-measured 2026-11-26 after fact-check pass 1 (the first draft put the closing at a
  +9.9 dB jump at 61.0 s, which is about bar 86, inside the second group): the beat tracker's grid is steady through
  the second group, 46.64-85.70 s, IBI 0.633 s (s.d. 23 ms), one tracked beat per bar (the low strings' motif recurs
  every four grid beats, its long E♭ on a grid beat, 47.84 s). Counting bar 63 (second theme) = 46.64 s, bar 94 =
  66.12 s, bar 110 = 76.41 s and bar 124 = 85.04 s, where the exposition's silence begins (85.0 s): the count closes
  on a measured landmark. At 76.4 s an onset (76.399 s, strength 0.7) and the bass moving from B♭2 to E♭3
  (76.4-76.6 s). Closing 76.4-86.3 s. The recapitulation's closing (tmatch of 76.4-84.4 s) at 342.91 s, shift 9
  (0.932). Key 61.0-86.3 s B♭ major 0.82, E♭ major 0.75. The exposition ends with two statements at 81.25-84.5 s and
  silence 85.0-86.2 s (-29 to -44 dB).
- **Exposition repeat**: chroma of 0.1-20.1 s matches at 86.66 s (0.943); onset 86.314 s. Repeat 86.3-172.7.
- **Development**: the repeated exposition ends 171.0 s; silence 171.5-172.5 s (-40 dB); onset 172.710 s, low band
  absent (-49 to -50 dB) to 173.0 s (wind instruments only), full orchestra at 173.25 s (low -28.8 -> -9.7 dB). Key
  172.7-215.5 s: C major 0.79 / G major 0.70.
- **Chords traded** (q.py lev 212-258 s, low band per 0.25 s): with bass (strings) and without (woodwinds) in turns:
  woodwinds 215.75-217.1, strings 217.25-220.4, woodwinds 220.75-221.9, strings 222.0-223.4, woodwinds 223.5-224.6,
  strings 224.75-226.1, woodwinds 226.25-227.1, strings 227.25-229.0, woodwinds 229.0-229.9 s (about 1.5 s per
  turn). From 230.0 s the level falls to -25..-35 dB and the low band alternates every 0.75-1 s (one chord per turn)
  to 241.8 s. Clips 215.5-229.9 and 229.5-243.5.
- **Outburst and road home**, re-measured 2026-11-26 after fact-check pass 1 (the first draft called the burst bar
  240): onset 241.964 s (strength 1.1), +16 dB (-15.5 dB against -30 before), notes B2, D, F (notes.py 242.0-245.2 s),
  then quiet single chords 245.3-249.7 s (F4, G♯4/A♭4, B, D: a diminished-seventh chord, -29 to -43 dB). At 249.789 s
  (onset strength 1.3) A♭ (G♯2/G♯4) 249.8-250.4 s, then F 250.5-251.3 s, loud (-15 dB): the main motif on A♭ and F,
  fortissimo, which German Wikipedia places at bar 240 [dewiki-sym5]. Bars 240-248 in 249.8-255.0 s = 0.65 s a bar,
  the exposition's grid; counting back at that rate the burst at 242.0 s lies about 12 bars earlier, near bar 228.
  Burst 4:02.0 (about bar 228), road home 4:09.8 (bar 240), recapitulation 4:15.0 (bar 248).
- **Recapitulation**: chroma of 0.1-20.1 s matches at 255.23 s (0.861); notes.py: G 255.0-255.7, E♭ 255.8-257.5 s.
  Recap at 255.0. Key 255-271 s G major 0.79 / C minor 0.70. Clip 249.5-258.0.
- **Oboe alone**: chord 271.0-271.5 s (-11 dB); low band at -50 to -53 dB from 272.5 to 283.0 s (no strings or
  bass), total -29 to -38 dB, centroid 1400-2000 Hz; near silence 283.0-283.5 s (-48 dB); strings return 284.0 s
  (-32 -> -24 dB by 285.5). Clip 270.5-284.5; the explorer's oboe excerpt is the same span (the research gated
  268-292 s: PASS, none).
- **The call in the recapitulation**: tmatch of the horn call (43.5-46.5 s) best at 305.11 s, shift 9 semitones
  (0.936): E♭ -> C. notes.py: G 305.5-305.7, C5 305.8-306.3, D5 306.4-306.9, G 307.0-308 s. The second theme
  (46.4-54.4 s) matches at 308.08 s, shift 9 (0.936). Key 308-350 s: G major 0.85 / C major 0.71.
- **Coda**: the exposition's end (80-85 s) matches at 346.53 s, shift 9 (0.948). Where the exposition fell silent
  the recapitulation's equivalent statements (347.75-350.25 s, dips at 348.75 and 350.0) run straight on: coda from
  350.3 s. The opening (0.1-6.1 s) matches at 414.89 s (0.821): G 413.5-415.5, E♭ 415.7-417 s (cue 6:53.6 =
  413.6). Quiet 421.0-425.8 s (-26 to -31 dB); loud chords 426.0-433.5 s; sound gone by 434.5 s (-40 dB), -62 dB at
  435.5 s.
- **Gate** (research): whole file none (PASS); horn passage 40-56 s none; oboe passage 268-292 s none. Loudness after
  plain gain -23.0 LUFS, true peak -4.0 dBTP (whole).

## Symphony No. 3 "Eroica", I (rec-eroica-musopen, sha256 7a4b4d89..., 911.55 s)

- Beats: 2097 tracked, IBI 0.418-0.430 s (s.d. 10-14 ms): quarter notes, a bar of three about every 1.25 s.
- **Opening**: onsets 0.215 and 1.422 s (strength 2.2 and 1.7, the two chords, E♭); notes.py from 2.6 s: B♭3, E♭3,
  G3 (the cellos' tune on the notes of one chord); C♯3 with B♭3 from 7.8 to 9.6 s, D3 from 9.8 s. Clip 0-12.
- **Exposition** 0-191.0 s: the level falls from -10.9 dB (189 s) to -24.3 dB at 191 s; no repeat on this recording
  (the research found no chroma match above 0.73 for the exposition; here the cello tune's best later match is the
  recapitulation, below). Key 0-190 s: B♭ major 0.90 (the exposition's long second group in the dominant).
- **New tune in the development**: hush at 368-370 s, rise of +15.2 dB at 372.5 s; key 380-400 s E minor 0.85.
- **Hush and early horn** (notes.py 509-525 s, levels): the violins alone on B4/C5 then A♭4/B♭4, very soft (total
  -38 to -42 dB, low band -56 to -63 dB) 510.5-515.5 s; E♭4 appears beside them at 515.6-516.2 s, G4 516.4-516.6,
  E♭4 517.0-517.6 (the horn, low band rising to -41 dB); the orchestra at 518.2 s (onsets 518.200/518.235, strength
  1.1/1.5; total -45 -> -24 dB; B♭2, F4, D5: a B♭ major chord). The tune returns: onset 520.835 s, E♭3 from 521.0 s;
  the cello tune (2.6-10.6 s) matches at 520.87 s (0.890), the best match in the file. Quiz targets 515600 and
  518200 ms, tolerance 700. Clip 509.5-522.5.
- **Recapitulation** 520.8-724.0 s; key 521-720 s E♭ major 0.84. The exposition's closing (180-188 s) matches at
  713.13 s (shift 5, 0.936) and 721.30 s (shift 5, 0.945): the recapitulation's closing, a fifth lower.
- **Coda**: from 724.0 s soft (-26 to -30 dB), E♭ (D#2/D#3) to 731.25 s; at 731.5 s loud (-27 -> -10 dB) with D♭
  (C#2) and A♭; at 737.25 s C (C2, G2). Clip 723.5-738.5. The cello tune matches again at 828.40, 840.47, 850.22
  and 859.05 s (0.760-0.774), the level rising from -25.7 dB (836 s) to -4.1 dB (856 s).
- **End**: hammered chords 905.5-909.0 s (gaps at 906.0, 907.5 s), last onset about 908.5 s; -46.6 dB by 910 s.
- Durations for the form aid: exposition 191.0 s (3:11), development 191.0-510.5 s = 319.5 s (5:20, the hush and
  the horn's 10.3 s after it), recapitulation 520.8-724.0 s = 203.2 s (3:23), coda 724.0-911.55 s = 187.6 s (3:08). Chapter 4's render of
  Eine kleine Nachtmusik: development 188.571-222.857 s (34.3 s), coda 318.857-334.2 s (15.3 s), from
  content/classical-style/chapter.json.
- **Gate** (research): whole file none (PASS), peak-limited by 0.3 LU (-23.3 LUFS after plain gain, true peak -1.4
  dBTP; within the 1 LU the loudness check allows).

## Pathétique: times from the render's notes.json, studio 97b2b23, --ly-tempo --ly-repeats once

- **Render** (course lane, 2026-11-26): `work/beethoven-schubert/pathetique-i/index/` (audio-0.ogg 379.24 s, sha256
  dc9ba1cf1ae29455...; notes.json sha256 e694f7eb9d1b4761...; score.svg). The edition's `\tempo` marks are played
  (eighth = 66 in the Grave: bars of 7.273 s; half = 144 in the Allegro: bars of 0.833 s), the exposition repeat is
  played once, and the spacer-only "KLUDGE" bar is dropped, so render bars = printed bars 1-310. 310 measures, 4,377
  notes; last onset 372.576 s (bar 309), last note off 372.784 s; bar 310 (373.409 s) has no onset; the rest of the
  audio is the decay.
- **Bar onsets used** (`measures`: [id, bar label, onset ms]): 1 0.000; 2 7.273; 11 72.727; 23 82.727; 24 83.561;
  51 106.061; 89 137.727; 132 173.561; 133 174.394; 134 181.667; 135 188.939; 137 203.485; 195 251.818; 295 335.152;
  299 364.242; 310 373.409 s.
- **Note onsets at the clip edges** (`notes`: [id, on ms, off ms, MIDI, staff]): the Grave's last notes end in
  bar 10 with an onset at 72.500 s, then nothing until bar 11 at 72.727 s (C2 and C4: the left hand's first octave
  note and the tune); the left hand then alternates C2/C3 every 0.104 s, eight notes a bar. Bar 132's last onset
  173.561 s, then bar 133's chord at 174.394 s (G1 B♭1 D2 G2 G3 B♭3 D4 G4: G minor). Bar 134's last onset 188.712 s.
  Bar 295 starts with rests: its first onset is 337.652 s (after 334.318 s, bar 294's last).
- **Mapping, old (provisional) -> new**: sections Grave 0-73.6 -> 0-72.727; Allegro 73.6 -> 72.727; second theme and
  closing 106.9-176.9 -> second theme 106.061-137.727 and closing 137.727-174.394 (now two sections, bar 89 from the
  render); Grave 176.9-206.4 -> 174.394-203.485; development 206.4 -> 203.485; recapitulation 255.6 -> 251.818; Grave
  339.3 -> 335.152; coda 368.4-377.0 -> 364.242-379.24. Cues 73.6 -> 72.727, 106.9 -> 106.061, new 137.727 (closing),
  176.9 -> 174.394, 206.4 -> 203.485, 255.6 -> 251.818, 339.3 -> 337.652 (bar 295's first onset), 368.4 -> 364.242.
  Quiz 176900, 339300 -> 174394, 337652 (the first sounding note of each Grave return). Clips 0-7.3 -> 0-7.27 (bar 1,
  33 notes); 72.9-84 -> 72.6-83.5 (bars 11-23, 190 notes, first onset 72.727: no Grave note inside); 176.5-191 ->
  173.9-188.9 (bars 133-134, first onset 174.394: the Grave's return is 0.5 s into the clip); key works
  72.9-84 -> 72.6-83.5.
- **Slow against fast**: confirmed by the bar lengths (7.273 s against 0.833 s).
- **Loudness**: per-bar RMS of the render ranges -34 to -23 dB in bars 11-130 and follows the texture; the render's
  notes carry no velocities, so whether it plays the edition's dynamics was not established, and no text claims either.

## Pathétique, I: provisional times of the first draft (superseded)

- **Input**: score-pathetique-mutopia = Mutopia no. 299 (`pathetique-1.ly`, sha256 6a3182b1...; and its
  LilyPond-made MIDI, `pathetique-1.mid`, sha256 cfe2b012...). Bar numbers below are the edition's printed ones
  (`\set Score.currentBarNumber = #11` at the Allegro; standard numbering, 310 bars, the two alternative endings of
  the exposition counted once).
- **Before rendering** (for the lane): the .ly has two `\break s1 \noBreak` "KLUDGE" lines (one per staff) before the
  exposition's `\repeat volta`: a whole-bar spacer that a render may play as a silent bar (the MIDI does: a silent
  2/2 bar at 72.7-73.6 s). The exposition repeat is not unfolded (the research's recording did not repeat; keep it
  so). Tempo marks in the .ly: `\tempo 8 = 66` for the Grave sections, `\tempo 2 = 144` for the Allegro.
- **Provisional times** (pathetique_events.py, the MIDI's tempo map, part 0's marks: eighth = 66 in the Grave,
  half = 144 in the Allegro): bar 1 at 0.0 s, Grave bars of 7.27 s; Allegro bar 11 at 73.56 s (after the spacer);
  Allegro bars of 0.833 s, so bar 51 (second theme) at 106.89 s; the Grave return (bars 133-136) at 176.9 s (part 0's
  tempo change at offset 546 q = 178.1 s; part 1's notes start at 176.9 s: the MIDI's two staves disagree by two
  quarter notes here); bar 137 at 207.2 s; bar 195 (recapitulation; the theme's first note C4, dotted half) at
  255.57 s; the last Grave (bars 295-298) at 339.3 s (first onset 341.74 s after the rests); bar 299 at 368.41 s;
  last onset 376.74 s. Clips: 0-7.3 (bar 1), 72.9-84.0 (bars 11-23), 176.5-191.0 (bars 133-134); quiz 176900 and
  339300 ms, tolerance 1500.
- **Left hand at bar 11** (from the .ly, `thIIal`): `c8[ c' c, c']`, broken octaves on C in eighth notes, eight to a
  bar, for eight bars, then on D, E♭, F, G, A♭, F♯, G: the tremolo of scene 4.
- (superseded by the render; see above)

## Erlkönig (rec-erlkonig-jackson, sha256 2fc3ce47..., 247.04 s)

- **Key**: 0-24 s F minor 0.83 (F major 0.73). Score alignment (midi_align.py on Mutopia 1030): best transposition
  10 semitones up = 2 down, profile r 0.901 (0.356 untransposed); DTW mean path cost 0.206. Sung a whole tone low.
- Beats: 581 tracked, IBI 0.406 s (s.d. 11-18 ms): the quarter-note beat, three triplet notes each, so the repeated
  octaves run at about 7.4 a second.
- **Bars -> times** (DTW, about ±1-2 s): bar 16 (narrator) 25.66; 37 (father) 58.93; 42 (son) 66.41; 52 (father)
  83.87; 58 (Erl-King) 92.00; 72/73 (son's first cry) 115.01/116.52; 81 (father) 128.96; 87 (Erl-King) 138.58; 98
  (son) 154.71; 106 (father) 167.42; 117 (Erl-King) 185.48; 124 (son) 197.18; 131 207.54; 133 (narrator) 214.13;
  143 227.14; 146/147 232.11/233.04; 148 241.49 s. The section boundaries in chapter.json are these times, rounded
  to 0.1 s, except the three cries (next item). Cue texts give these entries as "about".
- **The son's cries** (pyin.py, 90-520 Hz): the score's pickups D5-E♭5 (bar 72.75-73), E5-F5 (97.75-98), F5-G♭5
  (123.75-124; music21 spells the MIDI note F♯5, the .ly has `solb`) appear a tone and an octave lower: C4 116.0 then C♯4 116.6-117.0 s; D4 153.6 then D♯4 154.2 s (C♯4 from
  153.2 s); D♯4 195.6-196.4 then E4/F4 196.8-198.0 s (G♭5 a tone and an octave lower is F♭4, sounding E4). Cry onsets 115.9, 153.3, 195.5 s (quiz targets, tolerance
  1500 ms). Clips 114.5-122.5, 152.0-160.0, 194.5-202.5.
- **Levels per passage** (mean dB, feat.py total): Erl-King 92-112 s -21.3, 138.6-152 -21.4, 185.5-195 -18.9; the
  cries 113.5-121.5 -12.8, 151.5-159.5 -12.4, 194-202 -8.9; narrator 25.7-58.9 -17.2; ride home 214-227 -13.4. The
  Erl-King's passages are 8.5-10.0 dB below the cry that follows each ("8 to 10 dB").
- **Piano texture** (score, Mutopia 1030, not measured on the audio): bar 2, right hand G3+G4 in triplets, left hand
  G2 A2 B♭2 C3 D3 E♭3 D3 B♭2; bar 58, left hand B♭1+B♭2 on each beat, chords F3+B♭3 and D4+F4 on the second and
  third triplets (B♭ major); bar 87, broken C-major chord G3 C4 E4 G4 E4 C4; bar 117, repeated E♭-major chords.
- **End**: last triplet onsets 229.7-231.8 s; level -24.6 dB at 232.0 s, -32 to -36 dB 233.0-237.25 s (the voice
  almost alone; quiet chords at 237.5 and 238.8-239.8 s); loud chords at 240.5 s (onset 240.489, strength 2.9; -8.8
  dB) and 241.5 s (onset 241.459; -9.4 dB); -41 dB by 242.5 s. Clip 229.5-243.0.
- **The piano alone** (added 2026-11-26 for the "who is the piano playing?" move): music from 0.4 s (-53 dB in the
  first second, -14.5 dB at 1 s); the voice enters at bar 16, about 25.7 s (DTW, above), so 0.4-25.7 s is piano only.
  Total level -13 to -23 dB, steady (1-s means). lowline.py (CQT C1-C3, strongest bin per 0.2 s) follows the left
  hand's run: lowest notes climbing from F2/G2 through G♯2 (A♭2) to A♯2/B2 (B♭2; the bins sit between B♭ and B, so
  the tape runs a little sharp or flat of A440, not measured further) at 4.4-5.0, 7.8-8.4, 12.4-13.2, 15.4-16.2 and
  19.2-20.2 s: a run that recurs about every 3.2 s, two bars of the 1.62-s bar. In the score (Mutopia 1030, bar 2)
  it is G2 A2 B♭2 C3 D3 E♭3 D3 B♭2, here a tone lower. Clip 0.4-12.0 (piano only, three of the runs).
- **Clips for "who is singing"**: 58.0-66.0 (father, bar 37 at 58.93), 91.5-103.5 (Erl-King, bar 58 at 92.00),
  114.5-122.5 (son). Intro clip 0.4-12.0 (music from 0.4 s: -53 dB in the first second).
- **Gate** (research): whole file none (PASS), voice clip 24-40 s -45.81 dB (PASS by 3.2 dB); loudness -23.1 LUFS
  after plain gain, peak-limited by 0.1 LU (trimmed 0.4-243.0 s it is not limited: -23.0 / -1.5 dBTP).

## Gute Nacht (rec-gute-nacht-crasnaru, sha256 27a70e88..., 410.83 s)

- **Lead-in**: -62 dB to 0.75 s, tape noise -35 to -39 dB 1.0-3.0 s; the piano from 3.25 s (-25 -> -21 dB, centroid
  falls from ~1650 to ~550 Hz).
- Beats: 825 tracked, IBI 0.476-0.488 s (s.d. 19-20 ms): even walking eighth notes.
- **Verses** (match of 3.25-11.25 s): 91.30 s (0.935), 183.90 s (0.934), 276.50 s (0.920); the reference 12-22 s
  matches at 100.50 (0.925), 193.10 (0.912), 286.07 s (0.916). Verse starts 3.25, 91.3, 183.9, 276.5 s; verse 1's
  clip 12.0-26.0 recurs at 100.5-114.5 (verse 2), 193.1-207.1 (verse 3) and 286.1-300.1 (verse 4).
- **Mode**: key 10-85 s B♭ minor 0.80; 100-175 s B♭ minor 0.83; 193-268 s B♭ minor 0.84; 285-370 s B♭ major 0.87
  (minor 0.48). Clips: 12-26 s B♭ minor 0.87; 100.5-114.5 s B♭ minor 0.86; 286-300 s B♭ major 0.80 (minor 0.65);
  300-350 s B♭ major 0.81-0.91. The verse's first 10 s (276.5-286 s, piano) still measure minor; the change comes with
  the voice.
- **Voice entries not placed**: pyin on 90-330 Hz follows the piano as much as the voice (the bass voice and the
  piano's middle register overlap), so no cue gives the voice's first note; the clips start 9 s into each verse and
  hold voice (the research's voice clip 10-26 s gated at -65.96 dB).
- **Ending**: level falls at 373 s (-17 -> -21 dB) and from 393 s (-21 -> -35 dB at 403 s); -51 dB at 404 s, -62 dB
  after. Not described beyond "quieter" (the postlude's start is not measured exactly).
- **Gate** (research): whole file none (PASS), -23.0 LUFS / -1.6 dBTP after plain gain.

## Explorer excerpts (real recordings)

| Instrument | File | Window (s) | Evidence |
|---|---|---|---|
| Violin | rec-lark-musopen (reused from chapter 4) | 10.8-28.0 | as chapter 4; screen: none, PASS (SCREEN-EXPLORER.md) |
| Oboe | rec-sym5-fulda | 270.5-284.5 | the oboe alone 272.5-283.0 s (above); passage 268-292 s gated none |
| Horn | rec-sym5-fulda | 42.8-52.8 | the horn call 43.6-46.3 s, then the strings' second theme; passage 40-56 s gated none |
| Trumpet | rec-hornpipe-usmc (reused from chapter 3) | 15.4-30.0 | as chapter 3; screen: none, PASS |
| Voice | rec-gute-nacht-crasnaru | 10.0-26.0 | the research's voice clip, gated -65.96 dB, PASS |
| Viola, cello, double bass, flute, clarinet, bassoon, timpani, piano | - | - | none: no row in another chapter passes the gate, and this chapter's recordings have no solo passage for them (claims.md "Gaps") |

## Demos and the explorer piece

Written for the course (chapter.json `demos`, `ensemble.py`); each pair checked by hand to differ in one thing:
- motif: same rhythm, tempo 96, 10 beats (6.25 s); only the pitches differ (all G4, against G G G E♭ / F F F D).
- tremolo: same tune and tempo (132, 16 beats, 7.3 s); only the left hand differs (C2+C3, G2+G3, F2+F3, G2+G3 held a
  bar each, against the same notes alternating in eighth notes). The tremolo notes have velocity 54 against 70 for
  the held ones, to keep the two close in loudness: the build's 1 LU check decides, to adjust if it fails.
- verse-mode: same tune, rhythm and chord rhythm (tempo 120, 16 beats, 8 s); only E♭ -> E and A♭ -> A, in tune and
  chords (C minor against C major).
`python3 -I ensemble.py` checks every note against its instrument's range and the eight bars, and the horn and
trumpet against the harmonic series on C (run 2026-11-26: all pass).

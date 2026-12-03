# How the listening moments were measured (chapter 6)

Measured 2026-11-26 on the research downloads in `course/work/quiet-discs/ch6/` (the files the proposed media rows in
`work/romantic-piano-and-song/media.tsv` fetch; sha256 prefixes below), with the course environment, single-threaded
and niced (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 nice -n 10 .venv/bin/python
-I ...`, one process at a time). Method as content/late-baroque/MEASURE.md "Method" and chapter 5: librosa beat_track
(hop 256, tightness 400), onset_detect (hop 128), STFT band levels, chroma keys, plus pyin pitch tracks for the idée
fixe. Scripts are in `course/work/romantic-piano-and-song/` (git-ignored) and described here so each step can be
redone. Nobody has listened yet: every landmark below is a measurement, to be confirmed by the owner's ear.

**Clocks.** nocturne, mazurka, dichterliebe and mendelssohn have `start` 0: chapter.json times, text.md spans and cue
texts are file seconds. The fantastique track is an excerpt of one 51:10 file with `start` 2169.5 and `end` 2600.0:
chapter.json sections, cues and quiz are in **file** seconds (the build shifts them), while text.md spans and the
times written in cue and answer texts are on the **guide's clock** = file time - 2169.5. Both are given below.

**Parity notes.** Five guided tracks (all modern recordings), three demos, a fourteen-part explorer, four turning
points, three deeper items, nine key works, two bridges, 23 Meanwhile items (6 with images), 12 glossary terms, a
13-event era line (largest gap 1841-1844, 3 years = 15% of the 20-year span). Tap quizzes on nocturne, mazurka and
fantastique; dichterliebe and mendelssohn have hidden-answer questions in their cues (no onset was strong enough at
their landmarks for a tap target the measured-events check would confirm).

## Tools used (scripts in work/romantic-piano-and-song/)

1. **feat.py** (chapter 5's, plus a window): per recording window, cached in `feat/*.npz`, times stored as file
   seconds. sr 22050; STFT (n_fft 2048, hop 256) power in total, low (20-250 Hz), mid (250-1500 Hz) and high
   (1.5-5 kHz) bands, dB re the window's loudest frame; centroid; `onset_detect` (hop 128) with strengths;
   `beat_track` (hop 256, tightness 400, start_bpm given); `chroma_cqt` (hop 2048, 36 bins per octave). Run by
   `run_feat.sh`: nocturne whole (bpm 110), mazurka whole (150), Dichterliebe 0-110 s and 485-597 s, Fantastique
   0-840 (I), 845-1215 (II), 1215-2170 (III), 2165-2445 (IV), 2440-3070 (V), Mendelssohn 0-900 s. Log: `feat/run.log`.
2. **q.py** (chapter 5's, window-aware): `lev`, `on`, `beats`, `key` (Krumhansl-Schmuckler on mean chroma, best four),
   `match` (a chroma reference slid along the file, best six), `jumps`, `env`.
3. **notes.py** (chapter 5's): the three strongest CQT bins (C2-C7, hop 512) per step: note names over time.
4. **lowline.py**: the two strongest CQT bins below C4 per step: the bass line (the mazurka's drone).
5. **pyin.py**: `librosa.pyin` (hop 256, band given by fmin-fmax), median pitch per step and the note runs >= 0.2 s
   with intervals: the idée fixe located by its intervals. (Runs near fmin report fmin's note as an artefact: E4 at
   fmin 330 Hz, A5 at 880 Hz; such runs are ignored below.)
6. **nocalign.py**: Mutopia 1590's MIDI (dumped by the research's midi_dump.py to `quiet-discs/ch6/derived/`) to the
   Lévy recording by global chroma DTW (hop 512), each bar refined to the strongest onset within 0.15 s. Output
   `feat/nocalign.txt`. Bar n of the printed score = MIDI quarter 0.5 + 6(n-1) (the MIDI starts with the pickup).
7. **mazbeats.py**: tracked beats of the mazurka in threes, per position mean onset strength, level and length.
8. **lowons.py**: low-register (60-400 Hz) spectral-flux onsets (tried for the nocturne's left hand; too dense to use).
9. **Gate** figures are the research's (`quiet-discs/ch6/gate-whole.json`, `gate-clips.json`; `scripts/check-gate.py`
   measure on files cut as the build cuts them): every span below that matters passes, "none" = no hiss band.

## Nocturne Op. 9 No. 2 (rec-nocturne-levy, sha256 d286d06381db63d0..., 271.47 s)

- **Score alignment** (nocalign.py): transposition 0, profile r 0.931, mean path cost 0.18. Bar starts (DTW, refined
  onset): 2 9.13 (9.143), 5 30.72 (30.755), 9 60.49 (60.500), 10 66.92 (66.978), 11 74.98 (74.942), 12 80.90 (80.968),
  13 90.33, 14 96.77 (96.705), 15 104.10, 16 109.76 (109.772), 17 118.40 (118.404), 21 146.15 (146.170), 25 182.28
  (182.282). Bars 3, 4, 18, 24 and from 26 on are unreliable in the DTW (e.g. bar 26-27 = 2 s); not used.
- **Bars confirmed by notes.py**: pickup B♭4 1.0-1.8 s (onset 1.138), bar 1's G5 over the E♭ bass at 2.0 (onset
  2.043); bar 2's G5 over C2 at 9.2; bar 4's B♭4 at 22.75; bar 5's pickup B♭4 at 30.1 (onset 30.122) and G5 at 30.7;
  bar 9's F5 at 60.6; bar 10's E♭5 over A♭2 at 66.9; bar 11's B♭5 over E♭ at 74.8; bar 12's E♭5 over C at 81.0;
  bar 13: bass E♭ at 88.93 (onset 88.932), grace notes G4 89.18, B♭4 89.41, E♭5 89.59 (onsets), G5 at 89.83; bar 17's
  F5 at 118.4 (E♭5 at 117.7 ends bar 16); bar 21: bass at 146.17 (onset 146.170), then G4/B♭4 from 146.3.
- **Returns of the tune** (q.py match of 1.0-14.0 s): 145.17 (0.799), 88.24 (0.778), 29.16 (0.776); chroma's 93 ms
  frames and the rubato put these 0.8-1 s before the notes above, so sections use the note times: A 0-30.1, A
  30.1-60.5, B 60.5-88.93, A 88.93-118.4, B 118.4-146.17, A 146.17-182.3.
- **Coda and cadenza**: coda from bar 25, 182.3 (onset 182.282, E♭5). Climax: level -5.5 dB at 214 s ("con forza,
  stretto" in the score, bars 30-31); last strong chord onset 229.245 (1.4). Then soft; the high band jumps at 232.75
  (-36.6 -> -24.5 dB, centroid 820 -> 1160 Hz) and the onset rate is 7.75/s in 232-236 s against 1.5-3.5/s elsewhere:
  the score's bar 32, written without bar lines (`\cadenzaOn`), "rallent.", "smorz.". Last onset of the figure
  244.854; next onset 247.844. Sections: coda 182.3-231.0, cadenza 231.0-245.0, close 245.0-271.47 (sound -46.9 dB
  at 268 s, -72.7 at 270). Cue "loudest about 3:34" = 214 s.
- **Rubato passage** (bars 9-13): bar lengths from the confirmed starts: bar 9 60.50-66.98 = 6.48 s; bar 10 (score:
  "poco ritard.") 66.98-74.94 = 7.96 s; bar 11 ("Tempo I") 74.94-80.97 = 6.03 s; bar 12 ("poco rallent.") 80.97-88.93
  = 7.96 s; bar 13 ("Tempo I") 88.93-96.71 = 7.78 s. Each bar is twelve eighth notes. Bar 1 (2.04-9.14) = 7.10 s;
  bar 4 (22.75-30.76) = 8.0 s. Text: "the same number of beats, twelve: the first lasts 6.0 seconds, the second 8.0";
  clip 74.7-89.7 holds bar 11, bar 12 and the return; wave marks 74.94, 80.97, 88.93. "From 1:15 ... from 1:21 ... 1:29"
  = 74.94, 80.97, 88.93.
- **Beat tracking** (feat.py): 496 beats, IBI median 0.522 s, s.d. 28 ms: at tightness 400 the tracker forces an even
  grid (0.46-0.58 s in 0-32 s), so it cannot show rubato and is not used for it.
- **Ornaments counted in the score** (the MIDI, part 0 = right hand, part 1 = left): right-hand notes in bars 1-4: 30;
  5-8: 51; 9-12: 51; 13-16: 59; 17-20: 52; 21-24: 60. Left hand: 95, 95, 93, 93, 93, 97. Score markings read in the
  .ly: bar 5 `\prall` (mordents/trills) and turns; bar 13 grace notes; bar 16 a run of 32nd notes; bar 26 "poco
  rubato"; bar 12 `\pra` "poco rallent."; bar 10 `\pri` "poco ritard."; bars 11 and 13 `\tei` "Tempo I".
- **The run in bar 16** (think-aloud): onsets 1.1-strength accent at 110.469, then dense onsets 112.5-113.7 (eleven in
  1.2 s): "at 1:52.5 a fast run tumbles down" (falling in the score: c32 b bf a af f d cf). Clip 108.5-118.5.
- **Clips**: hero and scene 1, 1.0-14.0 (bars 1-2 and the start of 3); 30.0-44.0 (bar 5 from its pickup); 146.0-160.0
  (bars 21-22, bar 23 at about 158.3); think-aloud 88.7-102.7, 108.5-118.5, 118.4-132.4, 231.0-245.0. Gate (research):
  whole file none; clips 0.5-14.5 none, 144.7-158.7 -92.82 dB (PASS). Loudness after plain gain -24.1 LUFS, true
  peak -1.5 dBTP (peak-limited, within 1 LU).
- **Quiz** "Tap each return of the first tune": 30120, 88930, 146170 ms (the pickup onset 30.122, the bass onsets
  88.932 and 146.170), each a section start; tolerance 700 ms.

## Mazurka Op. 7 No. 1 (rec-mazurka-sarro, sha256 2a1bb585a5d1fb90..., 162.37 s)

- **Start**: silence to 0.9 s (-55 dB), first onset 1.033 (strength 1.8, level -11 dB at 1.0 s).
- **Returns of the first tune** (SUPERSEDED: see "Mazurka times replaced" below; the times now used are the blind map's): q.py match of 1.0-13.0 s: 139.41 (0.923), 76.63 (0.917), 18.48 (0.908), 47.18
  (0.897), 107.93 (0.866); of 1.0-5.0 s: 76.81, 139.51, 47.46, 108.30, 18.58 (0.94-0.975). The onset nearest each, as
  the opening's first onset: 18.460 (0.9), 47.113 (0.9), 76.487 (1.7), 107.787 (1.4), 139.511 (2.8). Section and quiz
  times use these onsets: 18.46, 47.11, 76.49, 107.79, 139.51 (provisional, about +-0.3 s: chroma frames are 93 ms
  and the onsets weak; the lane's measure-events re-checks).
- **The first tune's halves**: match of 9.0-17.0 s at 26.47, 55.17, 84.61, 115.91, 147.40: each first-tune section
  has two halves about 8.6 s apart; the first tune lasts about 17.4 s (1.03 -> 18.46).
- **Second tune (B)**: match of 37.0-44.0 s at 65.57 (0.888): offset 28.6 s, as between 18.46 and 47.11 (28.65).
  B starts 35.3 (onset 35.335; level -6.6 dB step at 35.5) and 35.3 + 28.6 = 63.9 (onset 63.919, 1.5). Key 30-46.5 s
  F major 0.96, 61-76 s F major 0.97.
- **Drone music (C)**: match of 94.0-102.0 s at 125.20 (0.931), offset 31.2 s (as 76.49 -> 107.79 = 31.3). C starts
  93.4 (onset 93.373; level -14 -> -22 dB at 93.5) and 124.6 (onset 124.604). Keys: 92-107 s B♭ minor 0.68, 122-138.8
  s B♭ minor 0.73 (C♯/D♭ and F♯/G♭ major next). lowline.py: the two strongest low bins are F2 and F♯2 (G♭2) in every
  second from 97 to 105 s (F♯2/F♯3 at 96 s) and from 127 to 135 s: one low note held about ten seconds each time.
  Text: "from 1:36 to 1:46"; cue "from 2:07 to 2:16". Clip 94.5-107.5.
- **End**: level -26 dB at 159.5, -44 at 160.0, -60 at 161.5: "the sound fades by 2:40".
- **Beats** (feat.py): 386, IBI median 0.406 s, s.d. 20 ms (a bar of three about 1.2 s). mazbeats.py over 0.9-35 s:
  position 0 onset strength 1.21, low -22.4 dB, total -11.5 dB; position 1: 1.14, -22.9, -11.1; position 2: 0.99,
  -24.3, -12.7; lengths all 0.406 (forced by tightness). The downbeat's phase is not established and the differences
  are under 1.6 dB, so **no claim about which beat this recording accents is made**; the text offers the question and
  cites the dance's documented accent, and the demo makes the lean audible.
- **Clips**: 1.0-15.0 (first tune), 46.1-58.1 (second tune's end and the return at 47.11), 94.5-107.5 (drone). Whole
  hearing: the full track. Gate (research): whole none, 0-17.8 none; -23.0 LUFS, -3.9 dBTP.
- **Quiz**: 18460, 47110, 76490, 107790, 139510 ms, each a section start and an onset; tolerance 700 ms.

## Dichterliebe No. 1 (rec-dichterliebe-harasteanu, sha256 2ff4ac4e01a49bd9..., one 30:04 file; track 0-103.5 s)

- **Song span**: music from 0.5 s (-17 dB; -55 at 0.25); the research's digital-silence split puts song 1 at 0-102.5
  and song 2 from 107.5 (level -62.9 dB at 104 s). Track `end` 103.5.
- **Voice entries**: total and high band rise at 14.5-15.0 s (-23.9 -> -15.0 dB; high -45.7 -> -32.7) and at 55.5
  (-27.1 -> -14.3; high -52.7 -> -36.0). Match of 15.0-23.0 s at 56.10 (0.890): verse 2 to the same music.
- **The piano's figure**: match of 0.4-10.4 s (the introduction) at 39.10 (0.796), 82.01 (0.787), 88.89 (0.712):
  interlude from 39.1, postlude from 82.0.
- **Ending**: onsets 87.1-92.0 (postlude), then the last chord: level -14.4 dB at 93.75-94.0, falling to -25.5 at
  95.0, -34.8 at 100, -39.8 at 102, -62.9 at 104. notes.py from 96 s, and a tuned CQT (estimate_tuning +0.06
  semitone) over 95-103 s: strongest C4, G♯2, D♯3, G2, G♯3, F♯4, B3, C♯4: G♯, B♯ (C), D♯ and F♯, a dominant seventh
  on G♯. Keys: 14-30 s E major 0.71 (A major 0.56); 94-103 s A♭ (G♯) major 0.74. (Deeper reports the chord as
  measured; the transposition against the score was not measured, and the text claims none.) Text: "At 1:34 the piano
  stops on a chord and lets it ring until the sound dies away at about 1:42". Clip 88.5-102.5 (research gated
  88.0-102.5: -66.56 dB, PASS).
- **Gate** (research): song span 0-102.5 none; -23.0 LUFS, -2.6 dBTP.
- **No. 7 ("Ich grolle nicht", 489.5-593.5 s)** was measured (feat window 485-597: key C major 0.94; last strong
  onsets 589.153, 590.140, 591.423; gate -51.92 dB) but is not used: its last chord's notes (G2, D4 strongest at
  591.5 s) did not give a clean measured "home" ending to set against song 1.

## Symphonie fantastique (rec-fantastique-soare, sha256 24cddfad60a73267..., one 51:10 file)

Movement spans (research's digital silences, confirmed): I 0-839.5, II 846-1211.5, III 1217.5-2165, IV 2170.5-2438,
V 2447-3068. **Track window 2169.5-2600.0** (IV complete, then V to 2600). Guide clock = file - 2169.5.

- **IV start**: digital silence to about 2170.0; notes.py: -82.6 dB at 2170.0, -36.8 at 2170.5 (file) = 0:00.8
  (guide). Low notes G2 and A♯2 (B♭2) alternating through 2171-2188: the soft opening over low drum strokes.
  Key 2169-2200: G minor 0.84.
- **The falling tune**: a loud stroke at 2194.5 (rms -12.7 dB; -21 to -24 before), then notes.py G5/G4 2195.5,
  F4 2196.5, E♭4 2197.0, C4/D 2197.5, B♭ 2198.0, A 2198.5, G 2199.0, F 2200.0, ... G2 2203.0: down two octaves of G
  minor in 7.5 s. Guide 25.0 (stroke), 26.0-33.5 (the fall). Second statement from 2207.5 (G3/G4, F4 2208.5, E♭4
  2209.0 ...).
- **The second march tune**: onset 2259.105; key 2259-2290 B♭ major 0.92 (F major 0.72). Match of 2259.0-2271.0 at
  2298.65 (0.938), 2310.26 (0.890): it comes round again; nearest onset 2298.782. Sections 2259.1 and 2298.8 =
  guide 1:29.6 and 2:09.3.
- **Grows**: onset 2330.901 (1.4), level -20 -> -8.6 dB by 2341; loudest 2349-2356 (-2.8 dB at 2351 = guide 3:01.5).
- **The clarinet's idée fixe and the crash** (pyin 196-1568 Hz, 2410-2419): D5 2412.39-2413.83, G5 2413.87-2414.20,
  D5 2414.23-2414.79, B5 2414.84-2415.90, C6 2415.90-2417.51, B5 2417.51-2418.38: intervals +5, (-5), +9 from the
  first note, +1, -1. Low band -45.8 to -58 dB 2412.5-2417.5 (nothing low). Crash: onsets 2418.423/2418.457 (2.0, 3.4),
  -7.4 dB at 2418.5; quiet 2419.0-2419.9 (-21 to -24 dB; the score's pizzicato); loud chords from onset 2420.263
  (2.5), to the end: -9.2 dB at 2436.0, -25.3 at 2436.5, digital silence 2440.0-2443.5. Guide: clarinet 242.9 (4:02.9),
  crash 248.92 (4:08.9), chords 250.76 (4:10.8), end about 267 (4:27). Key 2420-2437 G major 0.86. Clip 2410.0-2424.0
  = guide 240.5-254.5; wave marks 242.9, 248.92, 250.76. Research gate 2406-2424: none.
- **V**: music from 2447.0 (-29.5 dB; guide 4:37.5). Outburst 2537-2548 (-5.8 dB at 2537, -3.6 at 2538; guide
  6:07.5); near silence 2548.5-2549.6 (-43 to -50 dB). **The E-flat clarinet's idée fixe** (pyin 440-2093 Hz, 0.125 s
  steps): B♭4 2550.1-2551.4 (onset 2549.941), E♭5 2551.5, G5 2552.0-2553.6 with G♯5/A♭5 touches (2552.4, 2552.6,
  2553.0: a trill), F5/F♯5 2553.75-2554.1 (77.6-78.4: between the two), E♭5 2554.5, D5 2555.1, E♭5 2555.25, F5 2555.5:
  B♭ -> E♭ +5, -> G +9 from the first note, a step up and back, then down by steps: the idée fixe's opening intervals,
  as in IV and I. Beats from 2549.3 every 0.50-0.55 s. Guide 380.44 (6:20.4); clip 2549.5-2563.5 = guide 380.0-394.0.
  Research gate 2549-2567: none.
- **I, the first statement** (not a track; the explorer's flute excerpt): pyin 330-1568 Hz: G4 336.0-337.2, C5 337.25,
  G4 337.5-337.8, E5 338.0-338.4, F5 338.5-339.4, E5 339.5-340.4, D5 340.5-341.4, C5 341.5-342.9, B4 343.0-343.4;
  second phrase from 345.65 (B4, G4, D5, F♯5, G5 ...). Low band -40.8 to -51 dB from 336.5 (light accompaniment).
  Excerpt 335.8-350.3. Research gate of I (0-839.5): none. The research's estimate (about 258-305 s) was wrong: the
  pitch track finds no G-C-E opening there.
- **III** (explorer excerpts): cor anglais phrase F4 1217.61, G4 1219.27, C5 1220.02, A4 1221.79, C4 1222.43, D4
  1224.24-1227.46; the answer an octave up, quieter in the mid band and with relatively more high band (mid -48.9 to
  -53.5 dB against -28 before), F5 1228.95, F♯5, C6 1231.49, A5, C5 1234.16, D5 1236.05-1239.87; cor anglais again
  1240.51. Excerpts: cor anglais 1217.0-1228.6, oboe 1228.6-1240.0 (research gate 1218-1236: none). End of III: solo
  line 2040-2049 with no low band (-50 to -53 dB), then a low roll 2049.5-2064 (low band dominant, centroid 314-396 Hz,
  rising to -6.7 dB at 2056, falling to -35 dB by 2062): timpani excerpt 2042.0-2062.0 (research gate 2039-2063:
  -77.65 dB, PASS).
- **Quiz** "Tap the crash": 2418420 ms (file; the build shifts it to 248920), tolerance 600 ms; the onset 2418.423.
- **Not located**: the idée fixe's returns in II and III, the Dies irae and the bells in V (not used).

## Mendelssohn, Violin Concerto I (rec-mendelssohn-tomescu, sha256 0b71d0ae6a08810c..., one 28:35 file; track 0-818 s)

- **Opening**: digital silence to 0.3 s; music from 0.6 (-36 dB; -22.9 at 0.7), low E2 (notes.py 0.55-1.05) and G4/E4
  (1.05-1.55). The high band rises at 2.7-3.0 s (-42 -> -30 dB, centroid 1260 -> 1840 Hz) with B4/B5 among the
  strongest bins at 2.8-3.05: the violin's entry, 2.8 s. Theme match (2.8-10.8 s) at 65.48 (0.888) with the level at
  -6.0 dB (66 s) against -18 to -21 before: the full orchestra's statement, 1:05.5. Level step down at 99 s (-5.5 ->
  -13.7 dB).
- **Cadenza**: tutti -4.7 to -6.9 dB to 448.5; falling to -17.5 by 449.5; from 450.0 the low band stays at -33 to
  -59 dB until 551 (the tutti before: -10 to -12): the orchestra silent, the violin alone, 449.5-551.8. The opening
  theme (2.8-10.8) matches again at 551.80 (0.871) and 562.20 (0.872): the recapitulation; the low band returns at
  553.0 (E2/E3 from notes.py; -25.3 dB) = "the basses join at 9:13". Key 452-530 s weak (E minor 0.52). Clips
  449.5-463.5 and 541.0-555.0.
- **End of the movement**: last tutti to 811.0 (-13.8 dB), -25.0 at 811.5; a held B3 (lowline.py B3 with A♯3 bins,
  812-819 s) at -24 to -33 dB, then the bass moves (F3, F♯3 from 820): the bassoon's held note into the second
  movement, 811.3 on. Clip 808.5-818.0; explorer excerpt 808.5-822.0. Track `end` 818.0.
- **Gate** (research): whole file none; 0-18 none; -24.0 LUFS, -1.5 dBTP (peak-limited, within 1 LU).
- **The Soojin Han / Hankyung Arte Philharmonic recording** was not measured further (declined, claims.md).

## Cross-chapter clip

- `ch:late-baroque/spring 1.13-8.84`: chapter 3's own clip of its opening ritornello (its text.md line 14); its
  section "Birds: the solo violin" starts at 33.4 s (late-baroque chapter.json): "the solo violin waited ... until 0:33".

## Explorer excerpts (real recordings)

| Instrument | File | Window (s) | Evidence |
|---|---|---|---|
| Piano | rec-nocturne-levy | 1.0-15.0 | the tune from its pickup; research clip 0.5-14.5 none |
| Voice | rec-dichterliebe-harasteanu | 14.0-28.0 | voice from 14.5; song span gated none |
| Violin | rec-mendelssohn-tomescu | 0.5-14.5 | violin from 2.8; research clip 0-18 none |
| Flute | rec-fantastique-soare | 335.8-350.3 | idée fixe on flute and violins from 336.0; movement I gated none |
| Oboe | rec-fantastique-soare | 1228.6-1240.0 | the distant answer from 1228.95; movement III gated none |
| Cor anglais | rec-fantastique-soare | 1217.0-1228.6 | the solo phrase 1217.6-1227.5; clip 1218-1236 none |
| Clarinet | rec-fantastique-soare | 2410.5-2424.5 | idée fixe 2412.4, crash 2418.4; clip 2406-2424 none |
| Bassoon | rec-mendelssohn-tomescu | 808.5-822.0 | held B3 811.5-819; whole file none |
| Timpani | rec-fantastique-soare | 2042.0-2062.0 | roll 2049.5-2062; clip 2039-2063 -77.65 dB |
| Viola, cello, double bass, valved horn, ophicleide | - | - | none (no solo passage measured; no ophicleide recording) |

The instrument labels for the orchestral excerpts follow the score's layout and the measured register and band
levels; they are not yet confirmed by ear. The lane re-gates each excerpt exactly as cut.

## Demos and the explorer piece

Written for the course (chapter.json `demos`, generated by make_chapter.py; `ensemble.py`); each pair differs in one
thing, checked by the script's own data:
- rubato: tempo 132 (eighth notes), 24 beats (10.91 s), the same twelve tune notes and the same rocking left hand
  (bass, then two two-note chords, per three beats); only the tune's onsets move (0, 2.8, 4.7, 5.6, 8.7, 10.6, 11.6,
  14.0, 15.4, 18.5, 20.9, 22.2 against 0, 3, 5, 6, 9, 11, 12, 14, 15, 18, 20, 21); both end on beat 24 with the left
  hand. Velocities identical (84 tune).
- accent: tempo 144, 24 beats (10.0 s), 3/4; identical notes, rhythm and accompaniment; velocity 104 on the notes
  starting on beat 1 (waltz) or beat 2 (mazurka) of each bar, 64 on the others.
- ending: tempo 72, 12 beats (10.0 s); identical tune ending on E5 and identical first two chords (A major, D major);
  the last chord E7 (E2, G♯3, B3, D4) against A major (A2, A3, C♯4, E4). The build's 1 LU check decides loudness.
`python3 -I content/romantic-piano-and-song/ensemble.py` checks every note against its instrument's range and the
twelve bars, the dance's loudest note on beat 2 in each of bars 1-4, and that the valved horn leaves the harmonic
series on C (run 2026-11-26: all pass).

## Synced score corrections (2026-11-26, src/course/sync_nocturne.py; work/romantic-piano-and-song/nocturne/sync.json)

The note-by-note sync of Mutopia 1590 to the Lévy recording (chroma DTW, then onset matching; pitch agreement 0.554 at
the alignment against 0.367-0.407 shifted; 12 of 15 measured bar starts within 0.11 s) shows three bar starts above
were wrong, with evidence in sync.json checks.measure_md_disputed:
- bar 14 starts at 96.392 (G5), not 96.705 (the second sixteenth);
- bar 15 starts at 102.93, not 104.10 (a DTW estimate at the end of the trill);
- bar 25, the coda, starts at 175.78 (E♭5 175.78, F 177.53, E♭ 178.01, F 178.43, G5 179.07), not 182.28 (that is
  bar 26). Sections now: A 146.17-175.8, coda 175.8-231.0.
- bar 32 (the cadenza) runs 226.23-247.84; its fast small notes 231.86-243.18; its last four eighths 243.65-245.83.
  The cadenza section now runs 231.0-247.8 and the close starts at 247.8 (bar 33, 247.84). The clip of the fast figure
  is 231.0-246.0, to its last note (D5 at 245.83).
- Right-hand note heads from the engraving: bars 1-4 30, 5-8 52, 13-16 63, 21-24 62 (the earlier 30/51/59/60 came from
  a MIDI dump that split notes at 4/4 bar lines). Left hand: 12 eighths in every bar 1-24; 93-97 heads per four bars.

## Form-quiz records (2026-11-26)

- nocturne (content/romantic-piano-and-song/measured/nocturne.json): the independent event times are the synced
  score's own onsets for each return of the tune (sync.json, not chapter.json): bar 5's pickup 30.122, bar 13 88.932,
  bar 21 146.17 (work/romantic-piano-and-song/nocturne/form-events.json); measured onsets 30.113, 88.935, 146.173.
- mazurka: from a blind map (work/blind-maps-4/mazurka.md), measured by an agent kept from this file and chapter.json.
- Mazurka times replaced (2026-11-26) by the blind map (work/blind-maps-4/mazurka.md: the opening's chroma slid over
  the file at speeds 0.85-1.18, each return placed on the onset where F4 newly sounds, followed by the opening's
  G-A-B♭ rise; similarity 0.976-0.978): returns 18.80, 47.65, 76.92, 108.31, 139.51; B 36.29 and 64.92 (the A4
  pickup); C 94.24 and 125.41 (the soft B♭2 pickup). The earlier 18.46/47.11/76.49/107.79 were provisional (±0.3 s,
  weak onsets); its own finer match of 1.0-5.0 s (18.58, 47.46, 76.81, 108.30) already leaned this way. Record:
  content/romantic-piano-and-song/measured/mazurka.json (5/5 on an onset).

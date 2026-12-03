# How the listening moments were measured (chapter 7)

Measured 2026-11-26 (UTC) on the research downloads in `course/work/quiet-discs/ch7/` (the files the proposed rows in
`work/opera-orchestra-nations/media.tsv` fetch; sha256 prefixes below), with the course environment, one core, one
thread, niced (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 taskset -c 31 nice -n 10
.venv/bin/python -I ...`), one process at a time. The method is content/late-baroque/MEASURE.md's "Tools used", with
chapter 5's scripts (copied to `course/work/opera-orchestra-nations/`, git-ignored). Every track but Tristan has
`start` 0 and `end` null, so the times in chapter.json, text.md and the cue texts are seconds in the raw file, the
guide's clock. Tristan is an excerpt from 0.0 to 180.0 s of its file, so its clock is also the file's clock.

Nobody has listened yet. Every time below is a measurement; who plays what (instrument names), the words sung and the
language are not confirmed by ear unless a source is named, and the owner's ear may still swap a recording (each
track's section says what to re-run).

**Parity notes.** Five guided tracks (all modern recordings: two Romanian Radio, one Fulda OAL, two Musopen PDM), three
demos (written for the course, specified in chapter.json), a seventeen-part explorer, four turning points, three deeper
items, ten key works, two bridges, 18 Meanwhile items (5 with images), 14 glossary terms, a 12-event era line (largest
gap 6 years, 1853-1859, = 15% of the 40-year span; 1885 to the span's end 1890 is 5 years). Tap quizzes on all five tracks; none is a form quiz (no label names a return,
beginning, chorus, variation, trio or B), so no `measured/<track>.json` record is required by check-teaching; the lane
may still make them with `scripts/measure-events.py`.

## Tools used (scripts in work/opera-orchestra-nations/)

1. **feat.py** (chapter 5's): per recording, cached in `feat/*.npz` (run by `run-feat.sh`, log `feat/run.log`). sr
   22050. STFT (n_fft 2048, hop 256) power in total, low (20-250 Hz), mid (250-1500 Hz) and high (1.5-5 kHz) bands, dB
   re. the file's loudest frame; spectral centroid; `onset_strength` and `onset_detect` (hop 128); `beat_track` (hop
   256, `tightness=400`, `start_bpm` near the heard tempo); `chroma_cqt` (hop 2048, 36 bins per octave).
2. **q.py**: `lev` (band levels per step, with onsets), `on` (onsets with strength), `beats`, `key`
   (Krumhansl-Schmuckler on the mean chroma), `match` (chroma reference slid along the file, best six).
3. **tmatch.py**: the same match at all twelve transpositions; **allmatch.py** (new): every local maximum of a match
   above a score.
4. **notes.py**: the three strongest CQT bins (C2-C7, 12 per octave) per step, and RMS.
5. **pyin.py**: `librosa.pyin` (hop 256) per step, median voiced note; **medpitch.py** (new): median voiced pitch over a
   window.
6. **tempo_windows.py** (new): `librosa.feature.tempo` on the onset envelope of 12-s windows, 6-s step.
7. Gate and loudness figures are the research's (`work/quiet-discs/ch7/gate-*.json`; RESEARCH.md section 1), from
   `scripts/check-gate.py`'s measure on files cut as the build cuts them. Every recording and passage used here passed.

| Track | Beats tracked | IBI median (s.d.) | Onsets |
|---|---|---|---|
| brindisi | 307 | 0.546 s (22 ms) | 907 |
| tristan (whole file) | 725 | 0.894 s (39 ms) | 656 |
| habanera | 575 | 0.499 s (21 ms) | 1689 |
| vltava | 1817 | 0.418 s (17 ms) | 221 |
| mountain-king | 268 | 0.534 s (29 ms) | 351 |

## Brindisi (rec-brindisi-alexe, sha256 4bd161d1..., 186.96 s)

Key 0-167 s: B-flat major 0.89 (B-flat minor 0.52). Tracked beats 20-50 s: IBI 0.557 s (s.d. 25 ms), one per bar.

- **Introduction** 0-20.4 s: loud orchestra (total -14 to -16 dB), a quieter patch 7-9.9 s, fading 15-17 s; near
  silence at 18.0 s (-58 dB); light accompaniment from 19.0 s (low band -29 dB, falling to -33..-37 dB under the voice).
- **Tenor enters** at 20.4 s: pyin F3 20.4, F#3 20.6, G#3 20.7, then C#4/D4 from 20.8 s (voiced 1.0). Median pitch
  20.4-34.4 s: 295.5 Hz (D4), voiced 0.87. The phrase repeats from 29.2 s (F3 29.2, C4/D4 29.5-30.2): about 8.8 s a
  phrase. Last tenor pitches of the first verse D4 47.8-48.2 s; 48.5-50 s A2 (bass).
- **Tenor's verse continues** 50-59.6 s (pyin F3-G4, D4 53-55 s; voice and orchestra mixed).
- **Ensemble** from 59.6 s: onset 59.640 s; bass B-flat (A#2/A#3) 59.6-60.6 s; total -18.4 dB at 59.5 -> -11.5 dB at
  60.0; low band -25.1 -> -16.7 dB. Loud ensemble 59.6-68.0 s (pyin finds only bass pitches, A#2/G#2).
- **Soprano enters** at 68.4 s: pyin G#4 68.4-68.5, C#5 68.6, D5 68.7-68.8 (voiced 1.0). Median pitch 68.4-82.4 s:
  610.0 Hz (D#5), voiced 0.91: 2.06 times the tenor's median, an octave and about half a semitone. Second phrase from
  77.2 s (68.4 + 8.8, the tenor's phrase length). Contours match the tenor's an octave up: tenor C#4 D4 ... D#4 E4 F4
  F#4 E4 D#4 D4 C4 (20.8-26.2 s); soprano C#5 D5 ... E5 F5 F5 F#5 D#5 C#5 (68.5-74.0 s).
- **Comparison clips** (both 14.0 s, voice entries 0.2 s in): tenor 20.2-34.2 s (total -18.0, low -34.3 dB), soprano
  68.2-82.2 s (total -14.5, low -34.2 dB). The build matches loudness.
- **Ensemble again** 107.5-124.3 s: onsets 107.22-107.38 s; low band -25.1 dB at 107.0 -> -14.3 at 108.0.
- **Turns** 124.3-140.2 s (pyin, 0.2-s steps): soprano B4-E5 124.9-128.5 s; tenor F3-D4 128.7-132.1 s; soprano
  B4-F5 132.3-135.9 s; tenor A3/A#3 136.1-138.9 s; gap 139.1-140.1 s. Turns about every 3.6 s. Onsets at the changes:
  128.412 (strength 0.9), 131.733 (0.9), 135.959 (0.8). Quiz targets (changes of singer): 128700, 132300, 136100 ms,
  tolerance 600 (the first voiced frames of each new voice).
- **Together, then all** 140.2-146.5 s: D4 and D5 at 140.3-140.7 s (both registers), soprano D#5-F#5 142.7-145.1 s.
  Full ensemble 146.5-167.5 s (onsets 146.146-147.04; total -4 to -10 dB).
- **Music ends** 167.4 s (onsets 167.317, 167.358); **applause** 167.5-186.96 s (centroid 2.4-2.9 kHz, flat; low band
  -36..-39 dB). The track plays the whole file; the last section is labelled applause.
- Explorer excerpts (research gate, gate-clips.json): tenor 20-36 s (-57.63 PASS), soprano 68-84 s (-69.75 PASS).

## Tristan, Prelude, excerpt 0-180 s (rec-tristan-fulda, sha256 4278148a..., 669.29 s; start 0.0, end 180.0)

The research gated and loudness-checked exactly 0-180 s (gate "none", -23.0 LUFS / -3.6 dBTP after plain gain); the
whole prelude fails loud.check (-29.6 LUFS, peak-limited), so the track is this excerpt. 180.0 s sits in a dip (total
-29.2 dB at 179, -26.8 at 180, against -16 to -20 around it).

- **Statement 1** (notes.py 0.25-s steps): room tone 0-4.75 s (-71 to -54 dB). Cellos' A3 5.0-6.6 s; F4 6.75-11.0 s;
  E4 (E4/E5 bins) 11.25-12.25 s. **The chord** from 12.5 s: F3, F#3, B3 at 12.5; F3, B3, D#4, G#4 in the strongest bins
  12.5-14.0 s (onset 12.603 s, strength 0.6): F-B-D#-G#. G#4 then A4 (16.5-17.5 s), F6/F#6 overtones 18.25-19.0 s; **the
  arrival** E3 with G#4, D4, B4 from 19.25 s to 21.0 s (an E dominant seventh, E-G#-B-D); fades by 21.5 s.
  **Silence** 21.5-26.8 s (-52 to -54 dB).
- **Statement 2**: B3/C4 27.0-28.0 s, G#4/A4 28.5-33.0 s, G4/F#4 33.5-34.0 s; chord at 34.5 s (onsets 34.470, 34.604).
  tmatch of statement 1's chord and climb (12.5-20.5 s) finds it at 34.55 s, **shift 3** (three half steps higher),
  score 0.914. Ends 43.5 s; **silence** 44.0-47.5 s.
- **Statement 3**: D4 48.0-49.5 s, B4/C5 50.0-53.0 s, A#4 53.5-55.5 s, A4 56.0-58.0 s; chord at 58.4 s (onsets 58.381,
  58.567; C5/G#4/C4 58.5-59.0 s). Higher again (tmatch shift 7 at 58.70 s, score 0.815, weaker: the chord is spaced
  differently). Ends 67.3 s; **silence** 67.5-69.8 s.
- **Echoes** 69.8-93.4 s: high fragments 70.0-78.5 s (G#6, D6, F6, F#6), silence 79.0-81.8 s; F4-F#4 82.5-85.5 s,
  silence 86.0-87.5 s; F#6-G6 88.0-92.0 s (total up to -18.4 dB at 90).
- **The orchestra flows** from 93.4 s: onsets 93.402, 93.803, 93.896 (strength 0.8); low band -27.9 dB at 93 -> -21.4
  at 94 (the first loud low notes); key 93-101 s E major 0.78. From here no silence: the total stays between -15.9 and
  -34.6 dB to 180 s.
- **Statement clips** (each from just before its chord through its silence): 11.8-26.3 s (14.5 s), 33.8-47.3 s (13.5
  s), 57.8-69.6 s (11.8 s). Hero and opening clip 4.8-19.8 s (15.0 s: the cellos' A3 at 5.0 through the arrival at
  19.25 s).
- Quiz targets (the three chords): 12600, 34540, 58380 ms, tolerance 700.
- Later in the file, outside the excerpt: tmatch finds the opening chord and climb at 449.82 s (shift 0, 0.879) and
  481.77 s (shift 3, 0.901), the prelude's climax. Not used on the page.

**Used since 2026-11-27: Mandeal** (rec-tristan-mandeal, sha256 2d9dcc92aba4e3ab..., 18:03, Prelude and Liebestod;
the owner's blind pick over Fulda). Track 0-183.0 s. Tools as above (notes.py 0.25-s steps 0-100 s, 0.5-s 95-200 s; onsets,
hop 256; pyin F#4-E6; chroma_cqt; feat.py + tmatch.py), outputs in work/opera-orchestra-nations/mandeal/.
- **Statement 1**: room tone to 0.75 s; cellos A3 from 1.0 s; F4 from 3.4 s (3.25 A3+F4, 3.5 F4); E4 from 8.75 s. **The
  chord** from 10.8 s (onset 10.832; RMS -40.6 dB at 10.75 to -32.2 at 11.0); chroma 11.0-14.0 s D# 1.00, B 0.54, C 0.50,
  G# 0.29, F 0.24 (the C read as an overtone of G#). **The climb** (pyin): G#4 14.6, A4 15.1, A#4 16.1, B4 17.2 s (onset
  17.276); **the arrival** chroma 17.4-21.0 s B, D, E, G# (E-G#-B-D); fades to silence by 21.7 s (-62.7 dB);
  **silence** 21.7-28.2 s (-62 to -69 dB).
- **Statement 2**: cellos B3/C4 from 28.25 s, G#4 from 30.5, G4 36.5, F#4 38.3 (pyin); chord at 38.3 s (onsets 38.243,
  38.475; tmatch of 10.5-18.5 s finds 38.27 s, **shift 3**, score 0.892); line D5/D#5 40-49.5 s; **silence** 50.0-54.0 s.
- **Statement 3**: D4 from 54.0 s, B4 56.5, A#4 60.5, A4 64.0, G#4 67.1 (pyin); chord at 67.5 s (onset 67.477, RMS -37.2 to
  -27.3 dB); its line D#5-E5 71.4-72.7, A#4 72.9, B4 74.2-75.5 s; fades by 78.5 s; **silence** 79.0-82.8 s.
- **Echoes** 82.8-111.3 s: high fragments (F5/F#5, D6, then D#5/E5) 83.0-93.5 s; near silence 94.0-97.7 s (-52 to -63 dB);
  F4 rising to F#4 98.0-103.0 s; dip 103.0-104.0 s; F#6/G6 swelling 104.5-110.0 s (-46 to -29 dB); dip 110.0-110.8 s.
- **The orchestra flows** from 111.3 s: onset 111.305 (strength 0.57, the strongest in 0-200 s), RMS -55 to -27.8 dB, E2 loud
  at 111.5-112.5 s. From here no silence: -25 to -48 dB to 200 s. **Excerpt end** 183.0 s, at a dip (-43.7 dB at 182.5-183.0).
- **Silences** (design CH7-A, 2026-11-27; for the "How many silences?" answer): RMS in 0.25-s windows, 0-115 s; runs of 0.75 s
  or more under -50 dB: 21.0-33.25 (the cellos' re-entry at 28.25 is soft, -50 to -55 dB; under -55 dB: 21.25-30.25), 49.5-55.0
  (under -55: 49.75-54.25), 78.0-83.0 (under -55: 78.5-82.75), then among the echoes 93.25-100.5 (-52 to -64 dB, a very soft
  F4 stirring from 98.0), 103.0-104.5 and 109.75-111.25 (under -55: 110.0-110.75). None from 111.3. The answer: three clear
  silences from 0:22, 0:50 and 1:19 (21.7-28.2, 50.0-54.0, 79.0-82.8: 6.5, 4.0 and 3.8 s), the echoes nearly stopping
  94.0-98.0 and briefly at 103.0 and 110.0, no silence from 1:51 (111.3).
- **Clips**: opening and hero 0.6-15.6; the cellos' phrase 0.6-12.2; chord, climb, silence 10.2-25.0; chord and climb
  10.2-21.5; silence and the cellos again 18.5-31.0; second time 27.8-41.8; third time 53.8-68.6; into the flow 104.0-118.0.
- Quiz targets (the three chords): 10830, 38270, 67480 ms, tolerance 700.
- Gate: the research gated 0-200 s ("none", -23.0 LUFS / -4.3 dBTP).

## Habanera (rec-habanera-donose, sha256 51f040a6..., 293.04 s)

- **The bass alone** 0.75-7.3 s. notes.py 0.25-s steps: D3 0.75-1.25 s, A3 1.5 s, F3 1.75-2.0 s, A3 2.25-2.5 s, D3
  2.75-3.0 s, A3 3.25-3.5 s, F3 3.75 s, A2/A3 4.0-4.75, D3 5.0 s ...: D-A-F-A in each bar. Onsets 0.819 (1.6),
  1.579, 1.823, 2.287, 2.757, 3.483, 3.715, 4.174, 4.667, 5.358, 6.095, 6.583 s. Bar starts (the long D) 0.82, 2.76,
  4.67, 6.58 s: 1.92 s a bar. Within a bar: long (0.82 -> 1.58 = 0.76 s), short (1.58 -> 1.82 = 0.24 s), then two even
  notes (0.47 s each): dum, da-dum dum; a dotted eighth, a sixteenth, two eighths at about 62 quarter notes a minute.
  The tracker's beats (IBI 0.488 s) are the eighth notes. The level decays 0.75-7.0 s (-28 to -56 dB RMS), so the
  build's plain gain makes the start loud and the fourth bar soft: the clip is still clear.
- Quiz targets (the bass's long note, bars 1-4): 820, 2760, 4670, 6580 ms, tolerance 400.
- **Carmen enters** 7.2-7.3 s (pyin D#5/D5 from 7.2 s, voiced 0.7-1.0; onset 7.332). **The falling line**: D#5 7.2-7.8,
  D5 8.0-8.2, C#5 8.5-9.0, C5 9.2-9.5, B4 9.8, A#4 10.0-10.2, A4 11.0-11.8, G#4 12.0, G4 12.2-12.5, F#4/F4 12.8-13.0, E4
  13.2 s, ending around E4/F4 by 15.5 s: down by half steps, about ten of them in eight seconds. The line starts again
  high at 16.0, 24.4 and 32.9-33.0 s (D#5/D5) and falls each time. (pyin's D#5 at the start may be a scoop or tuning;
  the key measures D minor 0.80 over 7-40 s.)
- **First verse** 7.3-53.0 s; key 7-40 s D minor 0.80. **High held calls** 53.0-58.3 s: onsets 53.046-53.580; E5 held
  53.0-55.5 s; the loudest stretch so far (total -5.2 to -7.2 dB at 53-57 s).
- **Refrain** from 58.3 s (onsets 58.212-58.520); key 58-74 s D major 0.80. The same refrain again from 99.9 s (chroma
  match of 58.3-70.3 s at 99.85 s, score 0.846). Short loud hits at 74-76 s and 84-85 s (low band to -15 dB).
- **Loudest of the first half** (cue 99.9 "from 2:15"; measured 2026-11-27): RMS in 1-s windows, 0-142 s: the twelve
  loudest are 53, 54, 57, 85, 126 and 135-141 s; 135.0-141.9 s runs at -11.3 to -13.1 dB (the maximum -11.3 at 138 s),
  then -23.5 dB at 142 s, where the bass is alone again. So the loudest stretch starts at 2:15.
- **The bass alone again** 142.0-148.5 s (match of the opening bar 0.8-6.8 s at 141.92 s, score 0.869; D3/A2 bins,
  -27 to -51 dB). **Second verse** from 148.5 s (match of 7.3-19.3 s at 148.51 s, 0.846); key 149-182 s D minor 0.84.
  Calls 195.0-200.5 s (match of 52.8-58.3 s at 194.77 s, 0.802; onset 195.164). Refrain 200.5 s (match 200.43, 0.803;
  onset 200.522) and again 245.4 s (245.39, 0.846). Last chord onset 287.411 s; silence from 289 s (-41.7 dB).
- Whole hearing: the whole file (4:53, no applause).
- Explorer excerpt (research): mezzo 6-22 s, -53.10 PASS (not used in this draft's explorer).

## Vltava (rec-vltava-musopen, sha256 eaba2852..., 770.86 s)

- **Two springs** 0-61.8 s: key E minor 0.70-0.78 (0-20 s). High woodwind figures (notes F#4-C6), no low band until
  about 36 s (-59 to -60 dB, then -44 dB from 36 s and -31 dB at 54 s); level rises from -35.8 dB (0 s) to -23 dB (45
  s). Clip 0-14 s (gate: research passage 0-62 "none"; explorer flute clip 2-18 s -50.35 PASS).
- **River theme** from 61.8 s: pyin B4 61.8, E5 62.0-62.5 s; key 60-90 s E minor 0.88-0.90. **Its return** at 498.4 s:
  chroma match of 62-74 s at 498.39 s (score 0.909, shift 0; the next best 0.822); 60-72 s at 496.44 (0.890); 64-76 s
  at 500.34 (0.904): a constant offset of 436.4 s. Clips 60-74 s and 496-510 s (both 14 s).
- **Forest hunt** 167.6-228.4 s: onset 167.654 s (strength 1.0); low band -28.2 dB at 165 -> -8.7 at 168; key 160-180 s
  C major 0.76-0.86. Clip 167.5-179.5 s. Explorer horn clip (research) 166-182 s, gate "none".
- **Village wedding** 228.4-320.5 s: the hunt fades (total -32.4 dB at 228); from 228.409 s a steady run of onsets
  0.37-0.38 s apart (228.41, 228.78, 229.15, 229.52, 229.90, 230.26 ...); tracked beats 236-250 s IBI 0.395 s (s.d. 23
  ms), about 152 a minute; key 240-310 s D and G major. Dance clip 236-248 s. The dance fades 306-320 s (-22 to -33 dB).
- **Moonlight** 320.5-474 s: low band -34 dB at 320 -> -43 dB at 321; quiet (total -21 to -33 dB); key 350-390 s A-flat
  major 0.86-0.94, 390-420 s C minor. Clip 358-370 s (onsets 358.406, 358.922; total -19.8 to -26 dB).
- **The river gathers** 474-498.4 s: crescendo from -12.3 dB (474) to -4.9 dB (486); key 470-500 s E-flat minor, then
  B major.
- **St John's Rapids** 547.1-621.0 s: onset 547.126 (1.1); total -15.2 dB at 546 -> -4.1 at 547, low band -6.1 dB; the
  loudest stretch of the piece (-3.1 to -5 dB to 618 s); a fall to -23.3 dB at 621 s. Clip 547-559 s.
- **The river in major** 621.0-770.86 s: louder again from 627 s (-10.8 -> -4.4 dB by 629; onset 628.634); key
  627-650 s E major 0.85, and E major through 720 s. Fades 726-764 s (-14 to -51 dB). **Two last chords**: onsets
  765.376 (2.0) and 767.245 (4.6); total -9.1/-5.2 dB at 765.0-765.5 s and -6.2/-5.4 at 767.0-767.5; silence after
  769.5 s.
- Spot-the-scene clips, each 12 s and each well inside its section: hunt 167.5-179.5, wedding 236-248, moonlight
  358-370, rapids 547-559.
- Quiz targets (the two last chords): 765380, 767250 ms, tolerance 500.

## In the Hall of the Mountain King (rec-mountain-king-musopen, sha256 1c1be6b3..., 154.09 s)

- **Held note** 0.5-4.0 s: F#4 (F#4/G4/F4 bins), -41 to -57 dB; the low band absent (-60 dB) to 4 s.
- **The tune begins** at 4.2 s, low: bins C2-F#2 (B1 lies below the CQT's C2 floor) 4.25-10.75 s; first onset 5.567
  s; low band -31 dB from 4 s. Allmatch of the first two bars of tune (4.25-8.65 s): the strongest return at 39.94 s
  (score 0.948; the others 0.71-0.85), i.e. the tune back on its starting notes at 39.9 s.
- **Higher** from 58.6 s: high band -63..-61 dB (54-57 s) -> -48 to -51 dB (58-61 s); centroid 545-603 Hz -> 823-902 Hz;
  onsets 58.392, 58.613 s.
- **Faster and louder** 58.6-100.1 s: total about -30 dB to 60 s, -26 dB (64-71), -23 (72-85), -18 (90-95), -15 (96).
  Local tempo (tempo_windows.py, 12-s windows): 105.5-110 beats a minute from 0 to 60 s; 112 (54-66), 117.5 (60-72),
  123 (66-78), 126 (72-84), 132.5 (78-90), 139.7 (84-96), 143.6 (90-102), 156.6 (96-108). After 102 s the estimate
  falls to 84-99, half of 168-199: faster still, read as half-tempo (not used on the page).
- **The whole orchestra** from 100.1 s: onsets 100.119, 100.496, 100.867; total -13.0 dB at 100.0, -9.8 at 100.75, -4.6
  at 102.0; high band to -13 dB; centroid about 2 kHz from 102 s. Crescendo from -30.8 dB (4 s) to -4.6 dB (102 s):
  26 dB.
- **The end**: loud 100-145.5 s (-4 to -8 dB); 145.5-146.5 s high-centroid burst (3.1-3.3 kHz) with the low band down
  (-26 to -28 dB); **a pause** 147.0-147.9 s (-25.8 to -27.7 dB); **two last crashes**: onsets 148.271 (0.9) and 149.537
  (1.3), total -4.1 dB (148.5) and -2.4 dB (149.5); silence from 151 s.
- Quiz targets: 148270, 149540 ms, tolerance 500.
- Clips: 0-12 (held note, the tune low), 54-66 (the step up at 58.6), 96-108 (the whole orchestra at 100.1), 140-152
  (the end).
- Synced score: Mutopia 1888 (Grieg's own piano version, The University Society 1918), synced 2026-11-26 by
  src/course/sync_mountain_king.py (chroma DTW with `course.align`, then a beat-level match; written to
  work/opera-orchestra-nations/mountain-king/sync.json). The research's DTW of a fluidsynth render, for comparison:
  render 0/30/60/90/120/140 s -> recording 1.3/40.3/77.4/106.6/131.1/146.8 s, mean cost 0.139. Its bar times replace
  nothing here: every page time above is from the audio.

## Explorer excerpts (real recordings)

All cut windows are the research's gated ones (gate-clips.json), unchanged:
- soprano: rec-brindisi-alexe 68-84 s (-69.75 PASS); soprano enters 68.4 s (above).
- tenor: rec-brindisi-alexe 20-36 s (-57.63 PASS); tenor enters 20.4 s.
- flute: rec-vltava-musopen 2-18 s (-50.35 PASS); high woodwind figures, no low band (above).
- horn: rec-vltava-musopen 166-182 s ("none" PASS); the hunt from 167.65 s.
- tuba: rec-bydlo-mandeal 708-724 s (-54.99 PASS). notes.py 1-s steps: near silence 705-708 s (-70 to -73 dB, the
  movement before has ended), then from 709 s G#3, D#4, D#3, E3, G#2, A#3/B3: a solo line in the tuba's high register
  (instrument from the research and Ravel's scoring, not by ear). Credit: Mussorgsky, 1874, for piano; orchestrated by
  Ravel in 1922.
- harp: rec-vltava-harp-roncea 10-26 s ("none" PASS), a solo harp record (not measured here).
- violin: rec-lark-musopen 10.8-28.0 s (chapters 4 and 5).
- No real clip: viola, cello, double bass, oboe, cor anglais (Borodin's Steppes 60-76 s is a lead, instrument not
  confirmed by ear), clarinet, bassoon, trumpet, trombone, timpani.

## Demos and the explorer piece

Written for the course; the lane renders them. Tristan demo notes come from the measured opening (statement 1 above):
chord F3-B3-D#4-G#4, the top line G#4-A4-A#4-B4, arrival E3-D4-G#4-B4. (A fourth demo, the cellos' motif A3-F4-E4-D#4 on cello and in the brass, was dropped to meet SCHEMA's two or three demos; scene 3 plays the phrase from the recording, 4.8-14.0 s, instead.) The habanera demo's
notes and order D-A-F-A and its long-short-even-even rhythm come from the bass alone (above). Each pair keeps tempo,
length and program; the build matches loudness. ensemble.py's self-check (`python3 -I ensemble.py`) checks ranges,
the sixteen bars and velocities.

## Mountain King: synced score corrections (2026-11-26, src/course/sync_mountain_king.py; work/opera-orchestra-nations/mountain-king/sync.json)

Mutopia 1888 (piano version) synced to the Musopen recording (chroma DTW, a beat-placement programme for bars 2-73,
21 coda onsets pinned with evidence; pitch agreement 0.507 against 0.407-0.434 shifted; per 4-bar block the best shift
is 0 in 17 of 18). Against the times above: tune begins bar 2 4.40 (4.2), back on its first notes bar 18 40.22
(39.94), higher bar 26 beat 2 58.64 (58.6). Disputed, with evidence in sync.json measure_md_disputed:
- "whole orchestra from 100.1": 100.1 is bar 48's fourth beat, inside the crescendo; the fortissimo tune (Più vivo,
  bar 50) starts at 102.02, where the level reaches -4.6 dB (-13.0 at 100.0). Section and cue now 102.02.
- "a pause 147.0-147.9": the music does not stop: bars 86-87 are a B tremolo with crescendo; B2 rises from -53 dB at
  147.1 to -22 dB at 148.0 and 0 dB at 148.7. Cue now "one low note starts very softly, repeated fast, and grows".
- "two last crashes 148.27 and 149.54": 148.27 is inside the roll's crescendo with no new pitch; the score has one
  final event, the low B at 149.54. The quiz now taps the tune's three new stages from the sync (bars 18, 26 beat 2,
  50: 40.22, 58.64, 102.02; work/opera-orchestra-nations/mountain-king/form-events.json), measured record to be
  written when the recording's SOURCES row lands. Onsets between 134 and 144 s are all strong (6-7.5 x median), so a
  "three crashes" tap would not be fair.

## Without byte ranges (director's question, 2026-11-26)

Probe (scratchpad norange-probe.mjs): python http.server (no Range), each guide, click the 3rd and the last note,
press play, read the audio 2.5 s later, at 390 and 1440.
- Brindisi, Tristan, Habanera, Mountain King (2-4 MB): the browser reports the whole file seekable; each click lands
  on its note and plays on (e.g. Mountain King 40.2 -> 42.7 s, 147.0 -> 149.4 s).
- Vltava (12:51, 9 MB): seekable 0-0 until the file has loaded; a click on "The hunt" (2:47) plays from 0:00, and the
  current-moment card stays on "The hunt" while the sound is at the start. Not dead (it plays), but the card and the
  sound disagree: reported to the studio (ListeningGuide: follow the audio's real time when a seek does not take, or
  say plainly that this copy can only play from the start).
- Kit items that need Range: C30's "play over a boundary" step (it seeks 0.7 s before the 3rd note and plays 1.8 s);
  it fails on a file that is not yet seekable. With serve-range.py the kit passes 55/55; with a plain server it passed
  55/55 on the finished build and 53/55 when the probe ran during a rebuild. GitHub Pages serves ranges.

# How the listening moments were measured (chapter 10)

Measured 2026-11-26 on the research downloads in `course/work/quiet-discs/ch10/` (the files the proposed rows in
`work/colour-and-the-key/media.tsv` fetch; sha256 prefixes below), with the course environment, single-threaded and
niced (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 nice -n 10 .venv/bin/python -I ...`, one process at
a time). Two sources of numbers:

- **R** = the research pass (work/colour-and-the-edge/RESEARCH.md, section 1 "Landmarks" and "Clips"; scripts
  `landmarks.py`, `scales.py`, `keyclarity.py`, `f0.py`, `gate.py` in `work/quiet-discs/ch10/`). RESEARCH gives these as
  approximate, about ±1-2 s.
- **D** = this drafting pass. Scripts in the session scratch folder (not kept in the repo), described here so each step
  can be redone:
  - `onsets.py FILE a-b ...`: `librosa.onset.onset_detect` (sr 22050, hop 128, delta 0.3, wait 40 frames) in each
    window, with a star on onsets above the window's 90th-percentile strength; plus 0.5-s RMS (dBFS).
  - `gym.py`: Gymnopédie low-band onsets (40-130 Hz; too sparse on this recording to use), RMS start and end of the
    music (within 40 dB of the file's loudest frame), and a pyin track of the top line, C5-C6, over 0-35 s.
  - `midi_align.py` (the research's): Mutopia 37's notes, with the repeat written out by hand (bars 1-31 + first ending,
    then bars 1-31 + second ending = 78 bars, 469 notes), aligned to the recording by global chroma DTW (CQT, hop 1024).
  - `scales.py` (the research's) at 1-s windows: the share of chroma energy on the whole-tone set {C D E F♯ G♯ A♯} and
    on the black keys {C♯ D♯ F♯ G♯ A♯}.
  - `lamer.py`: 0.5-s RMS (dBFS, 2-s means printed) and spectral centroid (n_fft 4096) over 545-1000 s of the La mer
    file; frames below -52 dBFS; the loudest frame. A finer pass at 0.1-s RMS and onsets around 553-560, 803-812,
    886-898 and 980-990 s.
  - Loudness of each track window: `course.build.encode_excerpt` + `course.loud.loudness` (the build's own path).

Nobody has listened yet: every landmark below is a measurement, to be confirmed by the owner's ear. Every time is
re-measured when the chapter is built.

**Clocks.** gymnopedie and voiles have `start` 0: chapter.json times, text.md spans and cue texts are file seconds
(voiles is cut at 145 s). The lamer track is an excerpt of one 26:08 file with `start` 554.0 and `end` 988.0:
chapter.json sections and cues are in **file** seconds (the build shifts them), while text.md spans and the times
written in cue and answer texts are on the **guide's clock** = file time - 554.0. Both are given below. faune and op11
are renders (done 2026-11-27, studio 2602f36): their times come from notes.json `measures` (FAUNE and OP11 in
make_chapter.py) and text.md plays them whole.

**Parity notes.** Five tracks (three modern recordings, two renders), six demo pairs (three shown in "Hear the ideas",
three placed in scenes with `{{demo}}`), a four-part explorer, four turning points, four deeper items, fourteen key
works, three bridges, 25 Meanwhile items (6 with images), 12 glossary terms, a 14-event era line. Its largest gap is
1895-1899, 4 years = 16% of the 25-year span, over SCHEMA's 15%: no opened source gives a dated event for 1896-98
(flagged in claims.md). Tap quizzes on gymnopedie (tune entries) and voiles (the two changes of scale); lamer has
hidden-answer questions in its cues.

## Gymnopédie No. 1 (rec-gymnopedie-macleod, sha256 8cba6bb3da51066a..., 187.09 s)

The owner's blind pick (2026-11-27, seed 2615837211): MacLeod 5 over Baiocchi 4. Baiocchi's measurements are in git
history (this section before the swap). Every time here is in make_chapter.py's `GYM` and `GYM_CLIPS`. Outputs:
work/colour-and-the-key/macleod/ (measure.txt, sync.json, align.log).

- **Start and end** (RMS within 40 dB of the loudest): 0.0-185.32 s; the file runs to 187.09.
- **Score alignment** (course.align, chroma DTW on the unfolded Mutopia 37 render, the whole recording, no plan): path
  cost 0.0906 (Baiocchi 0.1016). Bar starts: 1 0.00, 2 2.27, 3 4.65, 4 6.94, 5 9.33, 6 11.73, 9 18.65, 13 28.03, 14 30.46,
  32 72.48, 38 86.51, 39 88.79, 40 91.21, 44 100.49, 71 163.72, 75 173.04, 78 180.01.
- **Onsets** (librosa, hop 256, strength >= 0.12): 0.06 (0.58, the low G), 0.82 (its chord), 2.38, 3.17, 4.71, 5.50, 7.05,
  9.38, 10.18, 10.95 ...; 28.07, 28.87, 29.69; 72.52; 88.86/88.90 (bar 39); 100.55, 101.32/101.37; 163.68/163.74; 180.05
  (0.75). No onset reaches 0.12 at bar 40 (91.21): the bar is placed by DTW, by the chroma match below, and by bar 39's
  onset plus one bar (88.86 + 2.34 = 91.20).
- **An almost even beat**: onsets 0.76-0.79 s apart through the record (77 beats a minute, a bar about 2.34 s); the
  source does not say whether the piano is acoustic or sampled, and the page does not say either.
- **The tune** (pyin C5-C6): A5 at 10.92 s, the tune's second note (the first, F♯5, at the 10.18 onset, bar 5 beat 2);
  again A5 at 29.72 (bar 13; F♯5 at the 28.87 onset).
- **Second pass**: chroma self-match of 0.5-25.5 s at 91.7 s (0.965), i.e. bar 40 at 91.2.
- **Loudness** (R, gate-whole): whole file, gain +1.1 dB, peak-limited, -24.1 LUFS, TP -1.5. Gate: no hiss band (-120),
  pass. The build's loudness check decides whether a `loudness_exception` is needed.

| Used for | File time (= guide) | Evidence |
|---|---|---|
| section "Two chords, rocking" | 0.0-10.18 | onsets 0.06, 10.18 |
| section "The tune" | 10.18-72.52 | onsets |
| section "First ending" | 72.52-91.21 | onset 72.52; DTW and chroma 91.2 |
| section "The two chords again" | 91.21-101.35 | DTW; onsets 101.32/101.37 |
| section "The tune again" | 101.35-163.70 | onsets |
| section "Second ending" | 163.70-187.09 | onsets (bar 71); last chord 180.05 |
| cue "A low note, then a chord" | 0.06 | onset |
| cue "The second chord" | 2.38 | onset (bar 2) |
| cue "The tune starts again" | 28.87 | onset (bar 13 beat 2) |
| quiz "Tap when the tune enters" | 10180, 101350 ms | onsets |
| wave marks (scene 1) | 0.06, 2.38, 4.71, 7.05, 10.18 | onsets |
| hear spans | 0-10 (chords), 9-23 (the tune comes in), 90.5-104.5 (second time round) | as above |
| explorer piano clip | 0-14 | as above |

## Voiles (rec-voiles-tanasescu, sha256 f1db83d043a06a67..., 199.8 s; the track is 0-145 s)

- **Scale shares** (D, scales.py, 1-s windows, printed for 0-16 s and 86.9-145 s): whole-tone share 0.58-0.82 from 1 s
  to 16 s (the 4-5 s windows dip to 0.58 between phrases) and 0.69-0.82 from 86.9 to 95.9 s; R's 4-s windows: 0.67-0.82
  in every window from 0:00 to 1:35. Black-key share 0.69 at the 96.9-s window,
  then 0.76, 0.79, 0.71, 0.67, 0.76, 0.76, 0.79, 0.75, 0.79, 0.80, 0.82 (97.8-107.8 s) and 0.55-0.75 to 126.8 s. The
  whole-tone share returns to 0.66 at 127.8 s and 0.72-0.81 from 128.8 s to the end of the excerpt. Against the score
  (R, Mutopia 2207): key signature five flats (`\key bf \minor`) at bar 42, cancelled at bar 48 (corrected from "six"
  by fact-check pass 1, 2026-11-26, read on the .ly); a few quick chromatic notes in bar 31 (Ledoux numbers it 33);
  the low B♭ enters in bar 5 (bars 1-4 have no bass; fact-check pass 2).
- **Onsets** (D): 0-16 s: 1.06* (the first notes), 1.96*, 3.49*, 5.28*, 6.03*, 7.45*, 7.83*, 14.26*, 14.84*. 88-112 s:
  ... 95.93*, 96.70* (the change), 97.10*, 98.62*, 99.92* ... 106.25*, 106.62*, 107.06, 109.05*. 122-145 s: 122.31*,
  122.74*, 123.23*, 124.32*, 129.13* (the whole-tone return), 130.21*, 137.94*, 140.93*, 143.55*.
- **Levels** (D, 0.5-s RMS): -22 to -19 dBFS from 88.5 to 93.5 s (the build; R: 1:29-1:35, -20 to -23); loudest
  -16 dBFS at 106.0 s (R: raw peak -0.9 dBFS at 1:45); -37 to -46 dBFS from 107.5 to 110 s.
- **The low B♭** (D, scales.py top chroma): A♯ is the strongest pitch class in every 1-s window from 10.0 to 14.0 s and
  in many later ones (16.0, 86.9, 89.9 s) (R: "the whole-tone windows read as A♯ only because of the held
  B♭").
- **End of the music** (D): RMS -48.7 dBFS at 192.7 s, -56 at 194.7 s (R: about 3:12, silence to 3:20). The page says
  "about 3:14".
- **Loudness** (D): the 0-145 s window: gain +2.8 dB, peak-limited, -25.7 LUFS, TP -1.5. The limit is the prelude's
  climax, so the track carries a `loudness_exception` (owner ruling F pending). Gate (R): whole file -72.71 (cutoff
  5.1 kHz); clips 0-15 -66.10, 95-110 -81.05, 126-141 -67.41, all -23.0 LUFS.

| Used for | Time | Evidence |
|---|---|---|
| section "falling pairs over a low held note" | 0.0-88.0 | whole-tone share; onset 1.06 |
| section "growing loud" | 88.0-96.7 | RMS |
| section "Black keys only" | 96.7-129.13 | onset 96.70*; black share 0.69 then 0.76+ |
| section "The six-note scale again" | 129.13-145.0 | onset 129.13*; whole-tone 0.72+ from 128.8 |
| cue "A low note that stays" | 10.0 | top chroma A♯ from 10.0 s |
| cue "The loudest moment" / "drops back" | 106.0 / 107.5 | RMS |
| quiz "Tap each change of scale" | 96700, 129130 ms | onsets 96.70*, 129.13* |
| wave mark (scene 3) | 96.7 | onset |
| hear spans | 0.5-15, 0.5-10, 80-94, 89-103, 97-108, 122-136, 128.5-142.5 | as above |
| text "about three quarters of the sound on five notes" | 96.9-126.8 s | black share 0.55-0.82, mostly 0.67-0.82 |

## La mer, II "Jeux de vagues" (rec-lamer-doni, sha256 6564baecd4e27661..., 26:08; the track is 554.0-988.0 s)

- **Movement bounds** (R): I 0:03-9:09, II 9:15-16:27, III 16:33-26:04 (RMS below -52 dBFS between). D: below -52 dBFS
  from 549.0 to 555.75 s; the first frame above at 556.0 s (-54, then -44, -41, -35 at 556.2-556.6); the end: -49 to -50
  dBFS to 986.2 s, -58 at 986.6, -66 at 986.8, -69 at 987.0. So II sounds from 556.0 to about 986.6 s.
- **Levels and brightness** (D, lamer.py; 2-s means; guide time = file - 554.0):

| File s | Guide | RMS dBFS | Centroid Hz | Used as |
|---|---|---|---|---|
| 556-560 | 0:02-0:06 | -37 to -34 | 1182-1026 | "It begins, softly" |
| 593-599 | 0:39-0:45 | -27.5 to -29 | 1502, 1960, 2221 | "A first swell ... brighter" |
| 601-606 | 0:47-0:52 | -41 to -44 | 983-844 | "drops back to almost nothing" |
| 661-667 | 1:47-1:53 | -23 to -24 | 1431-2083 | "Louder swells" |
| 743-746 | 3:09-3:12 | -20.8, -22.0 (max -17.8) | 1598, 1336 | "A loud wave"; 747: -32.6 ("gone within four seconds") |
| 807-818 | 4:13-4:24 | -21 to -19 (max -17.2) | 2265, 2477, 2012, 2118, 2500, 1896 | "the brightest stretch": the highest centroids of the movement |
| 869-891 | 5:15-5:37 | rising -21.4 to -16.6 | 1548-2023 | "the longest build" |
| 890.5 | 5:36.5 | -16.0 (loudest 0.5-s frame) | | "the loudest moment" |
| 893.2-895.0 | 5:39.2-5:41 | -20 to -29 (0.1-s RMS) | | "falls away within two seconds" |
| 967-986.6 | 6:53-7:12.6 | -45 to -50 | | "the fade" |

- **Not located** (R and D): the instruments. The page names no instrument in La mer except "the high instruments on
  top" for the brightest stretch, which rests on the centroid only: confirm by ear or score.
- **Loudness** (D): 554-988 s: gain +2.9 dB, -23.0 LUFS, TP -2.6, not limited. Gate (R): whole file none.

| Used for | File s | Guide |
|---|---|---|
| sections | 554.0-661.0 soft; 661.0-807.0 swells; 807.0-821.0 brightest; 821.0-893.2 build; 893.2-988.0 fade | 0:00-1:47; 1:47-4:13; 4:13-4:27; 4:27-5:39.2; 5:39.2-7:14 |
| hear "Jeux de vagues begins" | 555.5-569.5 | 1.5-15.5 |
| hear "from 4:10" | 804.0-818.0 | 250-264 |
| key work "the brightest moment" | 804.0-818.0 | 250-264 |
| whole hearing | 554.0-988.0 | whole track |

## Pavane pour une infante défunte (rec-pavane-dussaut, 308.3 s; the whole piece)

Measured 2026-11-27 against the Demets print (plate E. 623 D.; Sibley scan, sha256 1721ccad..., studio
sources/raw/sibley-ravel-pavane-demets-1899). Onsets by spectral flux, each join checked by its pitch content (chroma)
against the bar in the print. All of these live in make_chapter.py's `PV`.

- bar 1 at 1.9 s (G, D, B); bar 13 "Très lointain" at 53.6; bar 25 (mf) at 94.3; bar 26 (A, C♯, E) at 99.1.
- bar 26 beat 3, "un peu plus lent", f, at 105.3: the slide begins; bar 27's accented chords at 106.7 (the tied chord),
  108.6 (the B♭ chord: D, E, G, B♭), 109.2, 109.7; the fermata chord dies by 112-113.
- bar 28, the tune home (G, D, B; chroma cosine 0.82 with bar 1), at 113.8.
- bar 40 "subitement très doux" (D, B♭) at 167.4, after the "Large" ff chords end at 159.9; bar 60 "1er Mouvement"
  (G, D, B) at 241.6, after the "Très grave" fermata; last chord 300.5.
- The text's clip 104.6-116.8 ("chords sliding together, then the tune comes home"): the button shows 1:45-1:57, the
  text "from 1:44.6", the cue "1:45.3" (the slide's first chord). About a third of the way in (105 of 308 s).
- Loudness: peak-limited by its own ff chords (eight highest peaks 190-301 s, crest 12-15 dB): director ruling F.

## Renders (studio 2602f36, read bar by bar from the owner's scans)

- **faune (R1)**: faune-flute-1-4.ly, Fromont [1895], plate E. 1091 F. (BnF Gallica bpt6k8804185, IMSLP #1036699,
  sha256 db66d4de...); 9/8 at quarter = 60, GM flute; notes.json bars 1-4 at 0, 4.5, 9.0, 13.5 s, last note ends 16.0
  (audio 23.0 s). Bars 1-2: C♯5 held (two ties), B4, A♯4, A4, G♯4, G4, A4, B4, B♯4, back to C♯5: the first step is a
  whole step, the rest half steps, hence "mostly by the smallest steps". The B♯ (studio: a printed sharp on the B line;
  E major needs no sign for C♯) agrees with the Commons reference MIDI, which plays C5 there. Bar 3 climbs to G♯5, the
  highest note; bar 4 settles on B4 and A♯4. RMS of the render shows no dip where the ties fall (held, not re-struck;
  the owner's ear to confirm).
- **op11 (R2)**: op11-1-bars-1-11.ly, UE 1910, plate U.E. 2991 (IMSLP #919260, sha256 b74636dc...); quarter = 66, 52
  from bar 9 ("langsamer"), GM piano; notes.json bars 1-11 (bar 4 at 8.18, bar 9 at 21.82), last note ends 32.2 (audio
  37.2 s). Tune B4, G♯4 (bar 1), G4, A4, F4 (bar 2); bar 2's chord G♭2, F3, B3; bar 3's B♭2, A3, D♭4 (the reference
  MIDI's C♯4 is this D♭). Deeper's notes agree.

## Explorer clips

| Instrument | Source | Span | Evidence |
|---|---|---|---|
| flute | rec-syrinx-corvin | 63-80 s | R: pitch track C♯4-E4 (low passages 1:03-1:30); gate -66.87 PASS, -23.0 LUFS, TP -10.3 |
| harp | rec-arabesque-roncea | 0-18 s | R: gate none PASS, -23.0 LUFS, TP -7.5; live: RMS rises from the first second, check for applause |
| piano | rec-gymnopedie-macleod | 0-14 s | as the Gymnopédie above |
| celesta | none | | R: no open celesta recording from these years (the Romanian Radio Nutcracker is the Intrada only) |

## Demos

The six pairs are RESEARCH section 3's D1-D6, note for note (D1's tune is Mutopia 37 bars 5-9). Each pair has the same
tempo, length and start; the labels name the changed thing. To check at render (rule 6): loudness within 1 LU, above
all D5 (a celesta note dies away while a string note holds). D2 is drafted without the optional low B♭ pedal, so the
major scale's last note is heard plain.

# How the listening moments were measured (chapter 1)

Measured 2026-11-24. One track is a recording (audio analysis); two are our renders of open scores, whose times come
straight from the render's `notes.json` (no audio analysis). Analysis ran with the course environment,
single-threaded and niced (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 10 uv run --project course python -I
...`); the scripts lived in the session's scratch directory and are not part of the repo, so every step is described
here. Times in chapter.json are seconds on the file the guide plays (the raw recording, or the render's
`audio-0.ogg`), rounded to 0.01 s; cue texts round to the second.

## Amarilli, mia bella (rec-amarilli-stuckgold, sha256 d1abd50c..., 276.35 s)

The record is a 1923 acoustic disc with piano; there is no score of this arrangement to align to, so the guide is
built from what can be measured: where the voice sings, its pitch contour, and which stretches repeat.

1. **Loudness.** RMS in 0.2 s frames, mean per 2 s, in dB relative to the 90th percentile. Last sound (30 dB below
   that level): 272.9 s.
2. **Voice.** `librosa.pyin` (sr 22050, hop 512, frame 2048, fmin 220 Hz, fmax 1100 Hz); voiced frames with voicing
   probability above 0.5, joined across gaps under 0.35 s, kept if at least 0.4 s long. Estimated tuning offset of the
   transfer: +0.22 semitone (`librosa.estimate_tuning`). Pitches on this transfer drift by up to half a semitone, so
   the guide uses pitch only as contour (higher, lower, held) and as differences measured within the record, never
   as note names.
   - First phrase: 1.83-3.07 s, median MIDI 73.50 (the long first note); 3.53-5.69 s median 69.00; 6.08-7.92 s median
     69.30; 8.50-9.54 s median 65.40, i.e. 8.1 semitones below the first note ("more than half an octave lower by 0:08").
   - Long note: 11.40-14.72 s (3.3 s), median 68.50; no earlier voiced segment is longer than 2.2 s.
   - Return to the opening height: 36.48-38.96 s median 73.30; 128.73-132.35 s median 73.70; 221.33-223.38 s median 73.50.
   - Low endings: 98.22-100.87 s median 63.50 and 190.89-193.61 s median 63.50, 10.0 semitones below the first note;
     no earlier sung segment is lower.
   - Top note: 240.79-246.57 s (5.8 s), median 75.10, p90 75.30; every earlier segment has p90 at or below 73.90.
   - Last sung note: 261.20-263.87 s, median 68.40.
3. **Where the voice stops.** No voiced frames with probability above 0.3 (a per-second count) from 100.9 to 116.8 s and
   from 193.6 to 211.1 s, while the loudness stays 10-16 dB below the 90th percentile: piano alone. (A single 0.5 s
   pitched blip at 111.8 s is a piano note; the voice's vibrato pattern resumes at 116.8 s.)
4. **Repeats.** Chroma (`chroma_cqt`, hop 1024) and subsequence DTW (cosine), with a baseline of the same match against
   the reference rolled by three semitones:
   - 111-194 s against 0-102 s: cost per step 0.062 (baseline 0.168). From 123 s on the mapping is a steady offset of
     90.4-93.0 s (e.g. 131 -> 38.8, 151 -> 58.7, 175 -> 82.5, 191 -> 98.0): the second part (36.5-100.9 s) is sung
     again at 128.7-193.6 s. The first 12 s after the piano (116.8-128.7 s) do not match the first round (cost 0.135
     against 0-40 s, baseline 0.129): a lead-in phrase not sung the first time.
   - 211.1-221.3 s against 116-130 s: cost 0.027 (baseline 0.148): the same lead-in before the third round.
   - 206-265 s against 100-200 s: steady offset of 92-94 s up to about 234 s, then the match breaks (238-262 s all map
     to 177-183 s, cost 0.156 against a baseline of 0.147): the third round has a new ending.
5. **Sections** from these landmarks: piano chord 0-1.83; first part 1.83-36.48; second part 36.48-100.9; piano
   100.9-116.8; lead-in 116.8-128.73; second part again 128.73-193.6; piano 193.6-211.1; lead-in 211.1-221.33; second
   part with new ending 221.33-263.87; piano close 263.87-272.9. The first part's words ("Amarilli, mia bella ...")
   are the song's opening; the words of the later parts are not identified from the audio and no cue names them.
6. **Quiz targets**: the two starts of piano alone, 100.9 and 193.6 s (tolerance 1.5 s).

## Non sia chi mi riprenda (render sances-nonsia)

- **Input**: score-sances-nonsia (Mutopia no. 1460, sha256 d70058d3...), copied to
  `course/work/new-music-1600/src/sances-nonsia.ly` with two edits so the studio renderer accepts it and labels it:
  `sed 's/instrumentName="Basso"/instrumentName="Basso continuo"/'` (the label decides the General MIDI sound:
  harpsichord instead of choir) and, in bar 17 of the voice, `e16[ f]` and `a16[ h]` became
  `e16[\melisma f\melismaEnd]` and `a16[\melisma h\melismaEnd]` (in LilyPond a manual beam already makes these two
  notes one syllable; the studio's parser counts syllables only by explicit melismas, and stopped with "383 syllables
  for 385 notes"). No pitch or rhythm was changed.
- **Render**: `STUDIO=<studio> bash course/scripts/render-score.sh course/work/new-music-1600/src/sances-nonsia.ly
  new-music-1600 sances-nonsia --reverb room --tempo-bpm 96` (the parser ignores the file's own `\tempo`). Output
  `course/work/new-music-1600/sances-nonsia/index/` (audio-0.ogg sha256 c218ae92..., 332.6 s; last note ends 327.5 s).
- **Times**: notes.json `measures` give bar *n* at (*n* - 1) x 2.5 s (four quarter notes at 96 a minute), 131 bars.
  Bar-by-bar words and pitches were listed from the parsed score (music21 via the studio's `lily.to_score`).
  - Ground: the bass plays C G A E | F G C in bars 1-72 (36 rounds), 92-109 (9) and 119-124 (3, after a half round in
    bar 118); free bass in bars 73-91 (from 180.0 s) and 110-117 (from 272.5 s); close in bars 125-131.
  - Voice first note 8.125 s (bar 4, beat 2).
  - First note outside C major: E-flat at 57.19 s (bar 23, "-tu-" of "sfortunato"; the bass's E falls at 56.25 s).
    The only other altered notes before bar 73 are B-flat (bar 39, "crudeltà") and E-flat again (bar 58, "tormento").
  - Bar 27 (65.0-67.34 s): fourteen notes on "ri-" of "rida".
  - Bar 53 (130.0-132.34 s): "-drà" of "cadrà", ten notes falling G5 to E4.
  - Bars 62-64 (152.5-160.0 s): twenty-four notes on "mar".
  - 164.69-180.63 s: every voice note is G4 ("un sasso ... la fede un scoglio").
  - Bar 79 (195.0 s): "a i favori d'Amor", four syllables on B4.
  - Bar 92 (227.5 s): the ground returns; voice re-enters bar 94 (232.5 s).
  - Bars 110-112 (272.5 s): bass B3, A3, G-sharp3; voice on repeated notes ("misero ma contento").
  - Bars 121-123 (300.0-307.5 s): 42 notes on "be-" of "beve".
- **Quiz targets**: 180.0 and 272.5 s, where the ground stops (tolerance 1.5 s).

## Et resurrexit (render et-resurrexit)

- **Input**: score-monteverdi-etresurrexit (Mutopia no. 1774, sha256 79e084fa...), copied to
  `course/work/new-music-1600/src/monteverdi-etresurrexit.ly` with one edit:
  `sed 's/instrumentName = "Basso continuo"/instrumentName = "Basso continuo (organo)"/'` (organ instead of
  harpsichord for a church piece). No notes changed.
- **Render**: `... render-score.sh course/work/new-music-1600/src/monteverdi-etresurrexit.ly new-music-1600
  et-resurrexit --reverb room --tempo-bpm 240`. One steady pulse: bars 1-48 (triple time, twelve quarter notes a bar in
  this edition) last 3.0 s each; the closing bars 49-51 (four quarter notes) last 1.0 s each. Output audio-0.ogg
  sha256 12bc8c4a..., 152.1 s; last note ends 147.0 s.
- **Times**: bar *n* starts at (*n* - 1) x 3 s for *n* up to 49 (144.0 s); bar 50 at 145.0, bar 51 at 146.0. Per-bar note
  counts per staff (staff 1-2 voices, 3-4 violins, 5 continuo) give the alternation of voices and violins.
  - Bar 1: canto B4 C5 D5 E5 then falling, the second soprano a third below (G4 A4 B4 C5).
  - Bars 3-4 (6.0 s): first violin plays the canto's bar 1-2 notes (B4 C5 D5 E5 D5 C5 B4 A4 D5 C5); voices silent in bar 4.
  - Bar 5 (12.0 s): voices restart on E5; G5 on "ter-" of "tertia" at 22.0 s.
  - Bars 21-22 (60.0-65.5 s): canto E4-G4, F4-A4, G4-B4, A4-C5, B4-D5, C5 (each figure a step higher); continuo C3 D3
    E3 F3 G3 A3, one note a beat-group.
  - Bars 23-25 (66-75 s): voices silent; violins climb, first violin A5 at 70.75 s; continuo G2 A2 B2 C3 D3 E3 F3.
  - Bar 26: canto G5 on "Cæ-lum" at 77.0 s.
  - Bar 28 (81.0 s): "se-det" C5, A4; bars 29-30 (84-90 s) violins only.
  - Bars 38-42 (111-126 s): voices and violins alternate bar by bar; first violin B5 at 122.75 s, the highest note
    of the piece (canto and second soprano top G5, second violin top G5).
  - Bar 44 (129.0 s): nine voice notes on "sedet"; bar 45 (132.0 s): nine violin notes.
  - Bars 49-51 (144-147 s): duple-time close on C.
- No quiz.

## Step 3 spans (2026-11-24): extra voiced-segment bounds for the think-aloud (Amarilli)

The think-aloud needed clip ends that fall between phrases, so the voiced segments of the whole record were listed
again with the method of step 2 above (`librosa.pyin`, sr 22050, hop 512, frame 2048, fmin 220 Hz, fmax 1100 Hz;
frames with voicing probability above 0.5, joined across gaps under 0.35 s, kept if at least 0.4 s long; course
environment, single-threaded, niced; librosa as locked in `course/uv.lock`). The re-run agrees with the segments listed
above to within 0.03 s (e.g. 1.83-3.04 against 1.83-3.07; 98.22-98.87 and 99.78-100.84, where step 2 joined them as
98.22-100.87). Bounds used in text.md, each the start or end of a voiced segment:

- 31.88 s: start of a segment 31.88-33.79 (median MIDI 71.3), the phrase leading up to the return of the high note at
  36.48; 44.56 s: end of the long note 41.42-44.56 (3.1 s, median 69.5). Clip 31.88-44.56: "high again at 0:36".
- 111.78 s: start of the 0.5 s piano blip (111.78-112.27) noted in step 3; the clip 98.22-111.78 ends just before it,
  inside the piano-alone passage (100.9-116.8).
- 121.14 s: start of a segment 121.14-122.88 inside the lead-in (116.8-128.73); 132.33 s: end of the returning high
  note 128.73-132.33. Clip 121.14-132.33: "back to the high note at 2:09".
- 237.96 s: start of a segment 237.96-238.59 (median 73.2) just before the top note 240.79-246.55; 249.66 s: end of
  the next segment 247.83-249.66 (median 73.5). Clip 237.96-249.66: "the top note, from 4:01".

Spans on the renders (sances-nonsia, et-resurrexit) are bar starts from notes.json, as listed above: 62.5 (bar 26),
70.0 (bar 29), 172.5 (bar 70), 185.0 (bar 75), 192.5 (bar 78), 202.5 (bar 82), 17.5 (bar 8), 12.5 (bar 6), 5.0 (bar 3)
and 7.5 (bar 4) in "Non sia"; 60, 66, 75, 81 and 90 s (bars 21, 23, 26, 28 and 31) in "Et resurrexit".

## Explorer after the gate (2026-11-27)

The voice clip (rec-amarilli-stuckgold) fails the recording gate (-41.8 dB against -42.6);
kept as an owner exception from the gate-ear page (2026-11-27, "yes"; gate_exception in chapter.json).

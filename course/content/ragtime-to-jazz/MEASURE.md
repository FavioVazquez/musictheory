# How the listening moments were measured (chapter 11)

The pilot's section boundaries, cue times and quiz targets in chapter.json were measured when the pilot was built
(method in `course/README.md`, "How the timings were made": bar-level chroma self-similarity on a tracked beat grid;
breaks in "Livery Stable Blues" from where the bass drops out; the "Maple Leaf Rag" score sync is beat-level). That
work left no per-track MEASURE.md. This file was started on 2026-11-24 for the step 3 rewrite and records the
bar onsets behind the new `{{hear}}` spans in text.md. Times are seconds in the raw file (no track has a `start`,
so they are also the guide's clock).

## Method (2026-11-24)

Run on the files in `course/assets/raw/`, single-threaded and niced (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice
-n 10 course/.venv/bin/python -I ...`), scripts in the session's scratch directory (not in the repo):

1. **Beats.** `librosa.load(sr=22050, mono=True)`, `librosa.onset.onset_strength(hop_length=256)`,
   `librosa.beat.beat_track(onset_envelope=..., hop_length=256, start_bpm=120 or 160, tightness=400)`.
2. **Bars.** From the tracked beat nearest each chapter.json section start, every 2nd beat (2/4 rags) or every 4th
   beat (the blues records, four beats to a bar, as in the cues) is a bar onset. Check: the next section start must
   fall on the grid (bar 17 of a sixteen-bar strain, bar 13 of a twelve-bar round). It does on every section used,
   within 0.05 s.
3. **Maple Leaf Rag.** No new tracking: bar onsets are the `measures` of the beat-level score sync,
   `course/work/mlr23/sync.json` (227 tracked beats, median 0.4992 s apart, s.d. 16 ms; labels are the measure
   numbers of the written-out score, so strain B's first bar is measure 33).

## Maple Leaf Rag (rec-mlr-usmb, sha256 90ed6bbb..., 114.84 s)

- Bar onsets used (sync.json `measures`, label: time): 1: 1.14 (strain A, bar 1), 9: 9.31 (bar 9), 13: 13.30,
  33: 17.31 (strain B), 37: 21.19 (B, bar 5), 61: 45.41 (B again, bar 13), 65: 49.40 (A returns), 69: 53.64,
  77: 61.80 (A returning, bar 13), 81: 65.82 (trio), 85: 69.94 (trio, bar 5). The cue at 9.12 ("Bar 9") sits 0.19 s
  before the synced bar 9 at 9.31; the spans use 9.31.
- Spans: 1.14-9.31 (bars 1-8 of strain A, 8.2 s); 9.31-21.19 (A bars 9-16, then B bars 1-4, 11.9 s); 45.41-53.64
  (end of B, A returns at 49.40, 8.2 s); 61.80-69.94 (end of A, the trio from 65.82, 8.1 s).
- Off-beat tune notes, bars 1-8 (scene 1's feedback): score-sync note onsets at MIDI 60 or above between 1.13 and
  9.30 s: 40 distinct onsets, 33 of them more than 60 ms from every tracked beat ("most of its notes start off the
  beat"). The 12 quiz targets are the accented octaves among them.

## Castle House Rag (rec-castle, sha256 2461e3b2..., 220.12 s)

- Beats: 438 tracked, median 0.4992 s apart (120.2 a minute), s.d. 17 ms. Two beats to a bar.
- Strain A from 5.11 (tracked beat 5.108): bar onsets 1: 5.11, 5: 9.21, 9: 13.26, 13: 17.32, 17: 21.36 (section
  "Strain A again" at 21.4).
- Drum passage from 150.2 (tracked beat 150.163): bar onsets 1: 150.16, 5: 154.10, 9: 158.05, 13: 161.99,
  17: 165.93 (section "Last strain" at 165.9).
- Spans: 5.11-13.26 (strain A, bars 1-8, 8.2 s); 150.2-158.05 (drum passage, bars 1-8, 7.9 s).

## The Memphis Blues (rec-memphis, sha256 20af7496..., 178.46 s)

- Beats: 354 tracked, median 0.4992 s apart, s.d. 14 ms. Four beats to a bar (about 2.0 s), as the cues count.
- First twelve-bar round from 8.13 (tracked beat 8.127): bar onsets 1: 8.13, 2: 10.17, 3: 12.18, 4: 14.19,
  5: 16.18, 6: 18.20, 7: 20.25, 8: 22.27, 9: 24.28, 10: 26.27, 11: 28.29, 12: 30.26, 13: 32.28 (section "Twelve-bar
  blues again" at 32.3). Bars 5 and 9 agree with the cue's 0:16 and 0:24.
- Spans: 12.18-20.25 (bars 3-6, the new chord at bar 5, 8.1 s); 8.13-16.18 (line one, bars 1-4, 8.1 s);
  16.18-24.28 (line two, bars 5-8, 8.1 s); 24.28-32.3 (line three, bars 9-12, 8.0 s). The wave aid spans
  8.13-32.3 with marks at 8.13, 16.18 and 24.28.
- **Second round** (cue 32.3 "bar 5 at 0:40, bar 9 at 0:48"; measured 2026-11-27): beat_track (hop 256, start_bpm 120,
  tightness 400, 0-70 s), IBI median 0.4992 s; from the tracked beat at 32.276 s, bars of four: 1: 32.28, 5: 40.34, 9: 48.43,
  13: 56.48; onsets at 40.31 and 48.44/48.47. The cue's 0:40 and 0:48 stand.

## Livery Stable Blues (rec-livery, sha256 820d4b1b..., 187.53 s)

- Beats: 508 tracked, median 0.3715 s apart (161.5 a minute), s.d. 11 ms. Four beats to a bar (about 1.47 s);
  every later section start in chapter.json falls on bar 13 of the round before it, within 0.05 s.
- Bar onsets used: first theme 1: 4.60, 5: 10.66, 9: 16.49, 13: 22.28; again 1: 22.28, 5: 28.08, 9: 33.89,
  13: 39.69; second theme 1: 39.69, 5: 45.56; breaks theme 1: 74.83, 4: 79.38, 5: 80.88, 9: 86.68; breaks theme,
  last time 1: 163.22, 9: 175.08. The first break (quiz target 80.00) falls inside bar 4 (79.38-80.88), as the cue
  says.
- Spans: 0-10.66 (introduction and first theme bars 1-4, 10.7 s); 4.6-16.49 (first theme, bars 1-8, 11.9 s);
  16.49-28.08 (bars 9-12, then the theme again from 22.28, 11.6 s); 22.3-33.89 (first theme again, bars 1-8,
  11.6 s); 33.89-45.56 (end of that round, the second theme from 39.69, 11.7 s); 74.8-86.68 (breaks theme, bars
  1-8, with the break, 11.9 s); 175.08-187.5 (bars 9-16 of the last section, to the end of the file, 12.4 s). Spans from
  chapter.json times only: 97.96-110.2 (second break to the fourth theme, 12.2 s); 150.96-163.2 (third break to the
  last time through, 12.2 s).
- **The breaks' sounds** (cue and text times 1:20, 1:22.9, 1:38, 1:40.6, 2:32, 2:33.6, 2:49.6, 2:51.3; measured 2026-11-27,
  director: every cue time measured before release): STFT band levels in 0.1-s steps (70-200 Hz, 1.1-1.4 kHz, total),
  pyin 55-140 Hz and 900-1600 Hz, CQT D#2-A#2. Break 1: the whinny's high band peaks 81.3-81.8 s; a dip at 82.8-82.9 s,
  then the moo: pyin F2 83.07-83.34 s (onset 83.0-83.1). Break 2: whinny high band 99.9-100.5 s; low run C3-B2
  100.38-100.68 s, total level up at 100.4 s (the moo). Break 3: the crow, 1.1-1.4 kHz from -27 dB at 151.9 to -1 dB at
  152.1 s (pyin up to about 1,100 Hz, to 153.2 s); a dip at 153.5-153.6 s, then the moo's onset 153.7 s (total -28 to
  -17 dB, low band up). Break 4: the crow from 169.6-169.7 s (-27 to -2 dB); a dip at 170.9-171.3 s, the moo's onset
  171.4 s. All eight text and cue times agree within 0.2 s; pyin does not track the last two moos (the band's tail
  under them), so those two rest on the level onsets.

## Explorer after the gate (2026-11-27)

The recording gate fails the period clips here; the owner's gate-ear page (2026-11-27; answers in handoff/plans/owner-gate-ear-answers.json). Kept as owner exceptions
(gate_exception in chapter.json, owner_heard 2026-11-27): cornet (rec-clarke 24-44), trombone (rec-pryor 8-28), banjo (rec-ossman 0-), voice (rec-fisk 8-28), and the tuba on the
approved window rec-brass 111-123 (was 112-128, which the owner did not answer). Swapped on "not yet": clarinet ->
rec-jazz-clarinet-serolillo 0.2-13.0 s. Cut on "not yet" (no passing piano of the kind): the piano's real clip (rec-bernard
4-24); the card plays its rendered samples only.

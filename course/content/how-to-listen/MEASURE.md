# How the listening moments were measured (chapter 0)

Measured 2026-11-24 on the downloaded files (the copies analysed were byte-identical to `course/assets/raw/`; sha256
prefixes below), with the course environment, single-threaded and niced (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
nice -n 10 uv run --project course python -I ...`). The analysis scripts lived in the session's scratch directory and
are not part of the repo; each step is described here so it can be redone. Times in chapter.json are seconds in the
raw file; cue texts round to the second or to 0.1 s.

## Tools used

1. **Beats.** `librosa.beat.beat_track` on the onset envelope (sr 22050, `hop_length=256`, `tightness=400`,
   `start_bpm` near the heard tempo), IBI checked for steadiness.
2. **Click-robust beats.** The acoustic transfers carry a surface click once per turn of the 78-rpm disc (period
   0.766-0.778 s, clearly visible in the onset autocorrelation), and half that period (0.383 s) is close to a waltz
   beat. Where that mattered, beats were tracked on a second envelope: HPSS harmonic part (`margin=(1, 3)`), log-mel
   150-4000 Hz, onset flux aggregated with the median over bands, which suppresses broadband clicks.
3. **Sections.** Foote novelty (checkerboard kernel of 16 or 24 beats) on beat-synchronous chroma + MFCC, and the
   bar-chroma lag check of SCHEMA.md (repeated strains show as runs of a constant best lag).
4. **Gaps and entries.** Band energy 300-4000 Hz (dB re. window maximum) on a 0.25-0.5 s grid; silences between
   demonstration segments are drops of 15-60 dB.
5. **Pitch and onsets.** Band-passed onset detection (`onset_detect`, `hop_length=128`) and `librosa.pyin` on the
   melody band, giving onset time and note name per note.
6. **Visual check.** A CQT spectrogram (24 bins per octave, hop 128) of every passage named in a cue was rendered
   with the tracked beats and bar lines drawn on it, and read note by note: bass notes, the waltz's "oom-pah-pah",
   pickups, the prelude's bass line, the pedal points, the brass entries.

## The Stars and Stripes Forever (rec-sousa-stars-1914, sha256 b44654e5..., 248.39 s)

- Beats: 488 tracked; first 120 IBIs mean 0.519 s (115.6 beats per minute), s.d. 17 ms; only two IBIs off the
  median by more than 60 ms (0.569 s at beats 6-7, inside the introduction). The click-robust envelope gives the same
  period (autocorrelation peak 1.045 s = one bar of two beats).
- Form: novelty peaks at 38.39 s (beat 72), 103.44 s, 128.87 s, 159.35 s. Counting beats, strain boundaries fall
  exactly every 64 beats (32 bars of two): beat 8 = 5.341 s, 40 = 21.908, 72 = 38.394, 104 = 54.973, 136 = 71.483,
  168 = 87.911, 200 = 103.944, then 48 beats (24 bars) to beat 248 = 127.814 and 64 to beat 312 = 159.858. The
  introduction is beats 0-7 (4 bars) from 1.02 s, which matches the four-bar introduction of the printed march.
  Lag check: the second strain's repeat shows a constant lag of 16 bars (bars 52-62), and from bar 129 the whole
  trio + break block repeats at a lag of 53 tracked bars.
- Upbeats: band-passed onsets (300-1500 Hz) show three short notes at 4.748, 4.898 and 5.026 s (pyin: the same
  pitch) after a gap (4.3-4.7 s), then the full-band attack at 5.316 s, on the tracked beat 5.341. Before the trio:
  gap 70.4-70.9 s, a single note at 70.923 s, the trio's downbeat at 71.445 s (beat 71.483).
- Key change: Krumhansl-Schmuckler on mean chroma: 5.3-38.4 s best B major (r 0.89), 71.5-103.9 s best C♯ minor /
  E major (0.86 / 0.66): the trio sits a fourth above the first strain. The transfer sounds about four semitones
  below Sousa's written E-flat (tuning -0.25 semitone), so the cue names no key, only the move.
- Break strain (103.94-127.81 s): the spectrogram shows descending chromatic runs at 1:45-2:05; its key fit is weak
  (best r 0.38), consistent with restless chromatic harmony.
- Downbeat parity was checked against strain starts (each a full-band attack after a pickup). Low-band energy alone
  does not separate beat 1 from beat 2 on this record (60-250 Hz: 34.6 vs 34.0 dB), so no cue claims the bass is
  louder on ONE.
- Quiz targets: the tracked beats 8, 10, ..., 22 (the first eight downbeats of strain A): 5341, 6444, 7500, 8522,
  9567, 10600, 11610, 12643 ms. Tolerance 200 ms (a fifth of a bar).
- Excerpt window: 0-127.81 s (the trio's return).

## The Blue Danube (rec-danube-1909, sha256 7449cfad..., 216.88 s)

- Beats: the plain tracker locked near the click half-period (0.395 s) and was rejected. The click-robust envelope
  gives 0.430 s (s.d. 12 ms; autocorrelation peaks 0.418 s and a bar of 1.300 s), confirmed by the repeated "pah"
  notes of the accompaniment at 2.374, 2.798, 3.245, 3.709, 4.081, 4.522, 4.957 s (mean step 0.43 s).
- Melody (onsets 270-1100 Hz band, pyin): D4 0.673, F♯4 1.149, A4 1.759, then A4 held from 2.374 s; second phrase
  D4 5.747, F♯4 6.571, A4 6.931, A4 7.308; third phrase repeated C♯4 10.577 and 10.942, E4 11.378, B4 12.498; fourth
  phrase C♯4 14.623 ...; the climb returns with D4 20.045, D4 20.381, F♯4 20.776, A4 21.153. (The arrangement is in
  the written key: the climb is D-F♯-A.)
- Downbeats: low-band (90-260 Hz) onsets, strongest at 7.355 (0.90), 8.580 (0.93), 9.793 (0.72), 10.954 (0.73) s:
  bars of 1.16-1.23 s. On the spectrogram the long A at 2.37 s coincides with a low bass note and is followed by two
  short chords: oom-pah-pah. The opening climb is played a little slower than the later bars (note steps of
  0.48-0.61 s against 0.43 s beats), so the cue does not count the climb as beats.
- Sections: novelty peaks at 19.63 s and 40.21 s (24-beat kernel on click-robust beats); the next tune (repeated
  E4 notes from 40.618 s) begins at the 40.2 s boundary. Phrase starts from the melody onsets: 0.67, 5.75, 10.2/10.58,
  14.62, 20.05 s. Chroma differs between 2.3-10.1 s and 10.5-19.9 s (different best key templates), the basis of "the
  harmony underneath has changed" (no chord name is claimed from the recording).
- Excerpt window: 0-40.2 s.
- Uncertain: the downbeat times before 7 s rest on the spectrogram reading and the pah-note spacing, not on strong
  low onsets; the cues give 2.37 s (long note + bass) and the pah notes, which are clear.

## Prelude in C major, BWV 846 (rec-ishizaka-wtc1-p1, sha256 abce13d4..., 162.92 s, modern recording)

- Sixteenth-note grid: `beat_track` at the sixteenth level (start_bpm 225) gives 550 beats, IOI 0.274 s, s.d.
  13 ms. 32 bars x 16 = 512 sixteenths plus bars 33-34 (32) and the final chord = 545-550: no gross insertions.
- Bars: bar *n* starts at sixteenth 16(*n*-1): 1.47, 5.76, 10.00, 14.32, 18.63, ..., 79.39 (bar 19), 97.01 (23),
  101.60 (24), 136.95 (32), 141.42 (33), 145.79 (34). Each bar lasts 4.25-4.47 s.
- Bass line, read on CQT spectrograms against the bar grid and checked against the score (IMSLP): bar 1 C4,
  bar 2 C4, bar 3 B3 (10.00 s), bar 17 D3, bar 18 G2, bar 19 C3 (79.39 s, an octave below bar 1), bar 20 C3,
  bar 21 F2, bar 22 F♯2, bar 23 A♭2 (97.01 s), bar 24 G2 sustained without a break from 101.60 s to 136.95 s, then
  C2 from 136.95 s to the end. Automatic pitch picking of the bass failed on this recording (room noise in the low
  bins), so the bass notes rest on the spectrogram reading; every bar checked matched the score.
- Bar 33 (141.42 s): the spectrogram shows the eight-note pattern replaced by running figures. Final chord onset
  151.911 s (onset detection), ringing to about 158 s.

## Instruments of the Orchestra, Part 3: Brass (rec-brass-1917, sha256 8a9113f4..., 155.16 s)

- Segments from silences (band 300-4000 Hz below -24 dB, i.e. RMS quiet runs): 0.0-0.8, 46.7-48.4, 63.0-64.6,
  93.6-94.8, 108.5-109.6 s. Five segments in the order of the label (horn, trumpet, trombone, tuba, ensemble):
  0.8-46.7, 48.4-63.0 (sound rises from -24 to -5 dB at 48.0 s), 64.6-93.6, 94.8-108.5, 109.6-154.1 s.
- Character, read on the spectrogram: horn = long sustained notes with breaths (quiet runs 6.9-7.2, 8.1-9.5, 15.5-16.2,
  24.0-24.8 s); trumpet = repeated short notes in a call pattern; trombone = slow sustained notes moving by step.
- Tuba: energy 40-250 Hz (3-s windows, dB re. file maximum) is -35 to -42 before 94 s and -21 to -27 from 96 s on,
  a rise of 10-15 dB; the acoustic horn captured mainly the tuba's overtones, so the cue describes the measured rise,
  not pitches.
- Chorale phrase ends (quiet runs inside the ensemble): 122.5-123.2, 130.4-130.8, 137.7-138.8, 144.5-144.9 s; end of
  sound 154.1 s.

## Explorer excerpts (real recordings)

Each window was cut from a segment found by the silence method above, after the loud transient (a thump at the start
of each demonstration segment, 0 dB on the 300-4000 Hz band) and before the next gap, and checked on the spectrogram.
The instrument for each segment follows the order printed on the label (Library of Congress item titles).

| Instrument | File | Window (s) | Evidence |
|---|---|---|---|
| Violin | rec-strings (58a85f3a...) | 2.5-21.5 | 1st of six segments (0.9-24.6 s); melody C5-G5 with strong harmonics |
| Cello | rec-strings | 62.2-81.0 | 3rd segment (60.7-96 s), after the transient at 60.5-61.5; melody G3-C5 |
| Flute | rec-woodwinds (c1a67474...) | 31.2-44.5 | 2nd of seven segments; nearly pure tone, A5-G6, a trill at 41-43 s |
| Oboe | rec-woodwinds | 76.6-90.6 | 3rd segment (after transient 75.5-76.0); faint (-17 to -19 dB), trills at 86-90 s |
| Clarinet | rec-woodwinds | 173.3-191.3 | 5th segment (after transient 172.5); clear single line, B4-B5 |
| Bassoon | rec-woodwinds | 218.3-232.0 | 6th segment (after transient 217.0); reedy, many harmonics |
| French horn | rec-brass (29374806...) | 2.0-16.5 | 1st segment (after transient 1.0-1.5); notes end at 17 s |
| Trumpet | rec-brass-1917 | 48.0-62.9 | 2nd segment (see above) |
| Timpani | rec-percussion (d1d7d6c7...) | 2.5-12.5 | 1st segment (after transient 1.5-2.0); a roll, broadband C3-C5 partials, fades by 13 s |

**Since 2026-11-27** (director: the 1912/1913/1917 disc clips above fail the recording gate, 28-40 dB of hiss
against the -42.6 dB bar; modern CC/PD clips by default): the rows above are history; the explorer now plays

| Instrument | File | Window (s) | Evidence |
|---|---|---|---|
| Violin | rec-lark-musopen | 10.8-28.0 | the clip chapters 4, 5 and 7 ship, measured in chapter 5 |
| Cello | rec-bach-cello-chris | 0.5-16.4 | the clip chapter 3 ships since 45c699e (screened: hiss none, pass) |
| Flute | rec-vltava-musopen | 2.0-18.0 | the clip chapters 3 and 7 ship (-50.35 PASS in chapter 7) |
| Oboe | rec-sym5-fulda | 270.5-284.5 | the clip chapter 5 ships (the oboe alone) |
| Clarinet | rec-fantastique-soare | 2410.5-2424.5 | the clip chapter 6 ships (the idée fixe on clarinet) |
| Bassoon | rec-mendelssohn-tomescu | 808.5-822.0 | the clip chapters 3 and 6 ship |
| Horn | rec-sym5-fulda | 42.8-52.8 | the clip chapter 5 ships (the horn call) |
| Trumpet | rec-hornpipe-usmc | 15.4-30.0 | the clip chapters 3 and 5 ship |
| Timpani | rec-fantastique-soare | 2042.0-2062.0 | the clip chapters 3 and 6 ship (the end of III) |
| Piano | rec-ishizaka-wtc1-p1 | 1.3-18.6 | bars 1-4 of the prelude (bar 5 at 18.63 s) |

Uncertain: on rec-strings only six sounding segments are visible for seven listed instruments (the double bass,
fourth on the label, is not audible in the transfer; long stretches carry only surface noise), so the violin (first)
and cello (third) identifications rely on order and register; the later segments were not used. The oboe excerpt is
quiet. The harp is not in the explorer because its segment on rec-strings could not be identified with confidence.

## Score sync for the Bach prelude (rec-ishizaka-wtc1-p1), added 2026-11-24

Regenerated by `course/src/course/sync_bwv846.py` (run `--prepare`, then `scripts/render-score.sh`, then the script;
the steps are in its docstring). Output: `course/work/how-to-listen/bwv846/sync.json` (617 notes, 35 bars, its
`checks` block holds the numbers below).

- **Score.** Mutopia no. 5, "Das Wohltemperierte Clavier I, Praeludium I" (public domain; typeset by Tobias
  Erbsland; `score-bwv846-mutopia`, sha256 afa237b1...). 35 bars, without the bar Schwencke added after bar 22, like
  the recording. The studio's LilyPond reader stopped on two things in the file, so the render reads a derived copy
  (`work/how-to-listen/bwv846/wtk1-prelude1.ly`): the display switch `\pointAndClickOff` is dropped and the right
  hand's `\transpose c c' {...}` is written out (each right-hand note an octave higher). Note names, durations and
  spellings are unchanged (the script checks the note names). Render: 617 note heads, 2 s a bar.
- **Method.** Piano against piano. (1) Chroma DTW (`course.align`) of the render against the recording's sounding
  span 1.2-160 s; path cost 0.049. It is good to the bar, but inside a bar the chord does not change, so on its own it
  places notes up to 0.36 s off. (2) Each of the 545 score onsets (one per sixteenth, then the final chord) is matched
  to one of the 543 detected onsets (`onset_detect`, hop 128) by dynamic programming. The score's new pitch classes
  are compared with the recording's onset chroma (the rise of a 36-bin-per-octave log-CQT just after the onset,
  folded to 12 pitch classes). Candidates lie within 0.8 s of the DTW estimate, and the time between consecutive
  matches is kept near the local sixteenth (the DTW path's slope over two bars). 536 onsets matched, 9 interpolated.
  Notes and bars are placed by linear interpolation between matched onsets.
- **Checks.** Pitch agreement (score pitch classes against the onset chroma), mean cosine: 0.535 at the chosen
  alignment, 0.23 when shifted by one sixteenth either way, 0.26-0.29 at two, 0.40 at three (the pattern repeats every
  three notes). Onset envelope z-score at the mapped onsets: 1.77 at zero offset, -0.33 at plus or minus half a
  sixteenth (0.137 s), -0.33 / -0.44 at minus / plus a quarter. Sixteenths on the recording: 0.273 s (median, bars
  1-33). Bar lengths 4.23-4.80 s, and bar 34 lasts 5.56 s (the closing slowdown).
- **Bar times against the spectrogram reading above.** Bar 3: 9.979 s (read 10.00). Bar 19: 79.372 s (79.39).
  Bar 23: 97.007 s (97.01). Bar 35, the final chord: 151.911 s (onset 151.911).
- **Corrections to the bar grid above.** The sixteenth grid used for the bar times above came from `beat_track`,
  which holds one steady tempo, so it misses small slowings. The note-by-note match places bar 24 at **101.802 s**
  (grid 101.60), bar 32 at **137.224 s** (136.95), bar 33 at **141.816 s** (141.42) and bar 34 at **146.355 s**
  (145.79). Evidence, from the pitch class of each onset: the last three notes of bar 23 (B, C, D) fall at 100.71,
  101.01 and 101.37 s, slowing (0.30, 0.36 and 0.44 s apart), and the low G of bar 24 enters at 101.80 s. The end of
  bar 34 (G, B, D, F, E, D) falls at 149.36, 149.67, 150.02, 150.36, 150.72 and 151.15 s, just before the final
  chord. Counting back sixteen notes per bar from there gives bar 34 at 146.35 s, bar 33 at 141.81 s and bar 32 at
  137.22 s, where each bar's pitch classes (bar 33: F A C F C A ...; bar 32: G B-flat E) match. The chroma DTW
  agrees: 137.20, 141.62 and 146.18 s. The track's cues and sections still use the grid times (101.6, 136.95,
  141.42), 0.2-0.4 s before the bar changes in the synced score.
- **Quiz.** Tap each new bar, bars 2-9: 5747, 9979, 14298, 18617, 22866, 27138, 31440, 35712 ms (the synced bar
  starts). Tolerance 250 ms.

## Think-aloud spans (The Stars and Stripes Forever), added 2026-11-24

Hear clips must run 3-15 s, and the strains of this march last about 16.5 s, so three clips for the think-aloud block
start and end on downbeats taken from the beat grid. Re-run of the beat step above on the same file (sha256
b44654e5...): `librosa.beat.beat_track` on the onset envelope (sr 22050, `hop_length=256`, `start_bpm=116`,
`tightness=400`), course environment, single-threaded and niced. 488 beats, mean IBI 0.507 s over the first 400
(s.d. 17 ms). The grid reproduces every strain boundary above to the millisecond (beat 8 = 5.341, 72 = 38.394,
136 = 71.483, 200 = 103.944 s), and downbeats are the even-numbered beats, as there.

| Clip | Beats | Times (s) | What it holds |
|---|---|---|---|
| New tune | 64-88 | 34.284-46.730 | the last four bars of the first strain's repeat, then the first eight bars of the second strain (38.394) |
| Trio | 128-152 | 67.431-79.807 | the end of the second strain, the gap and single upbeat (70.923), the trio's first eight bars from 71.483 |
| Break | 200-224 | 103.944-115.879 | the first twelve bars of the break strain |

Other beat times used: none. text.md rounds these to 0.01 s.

## Stars and Stripes and the gate (2026-11-27)

The track (rec-sousa-stars-1914) misses the recording gate by 0.17 dB (-42.43 against -42.6); kept as an owner
exception from the gate-ear page (2026-11-27, "yes"; gate_exception in chapter.json).

## k265 (score-k265-theme): scene 7 (course lane, 2026-12-01)

Our render of the theme, shared with Reading music lesson 1 (work/reading/k265-theme/index; its measure onsets come
straight from notes.json `measures` [id, bar label, onset ms], no audio analysis). 48 played bars of 1.304 s (92 bpm
quarter notes in 2/4): bars 1-8 twice, then bars 9-24 twice.

| Bar (played) | Onset (s) | Used for |
|---|---|---|
| 1 | 0.000 | clips 0-5.217 (bars 1-4), 0-10.435 (bars 1-8); cue "Before you play" |
| 2 | 1.304 | cue "The jump" |
| 5 | 5.217 | clip 5.217-10.435 (bars 5-8) |
| 7 | 7.826 | the beamed pair, in clip 5.217-10.435 |
| 8 | 9.130 | cue "A long note, then again" |
| 1 (repeat) | 10.435 | end of the clips above |
| 9 | 20.870 | section B; cue "A new part, high up" |
| 13 | 26.087 | clip 26.087-31.304 (bars 13-16) |
| 16 | 30.000 | cue "Three notes at once" |
| 17 | 31.304 | section A again; cue "The opening again"; end of the bars 13-16 clip |
| 9 (repeat) | 41.739 | section "Bars 9-24 again" |
| end | 62.609 | the last bar (48 played) ends: 61.304 + 1.304 |

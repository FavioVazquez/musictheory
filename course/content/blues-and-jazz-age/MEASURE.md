# How the listening moments were measured (chapter 12)

Measured 2026-11-24 on the downloaded files in `course/assets/raw/` (sha256 prefixes below), with the course
environment, single-threaded and niced (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 10 uv run --project course
python -I ...`). The analysis scripts lived in the session's scratch directory and are not part of the repo; every
step is described here so it can be redone.

## Common method

1. **Beats.** `librosa.beat.beat_track` on the onset envelope (sr 22050, `hop_length=256`, `tightness=400`,
   `start_bpm` near the heard tempo). The inter-beat interval (IBI) is checked for steadiness: no interval near
   double or half the median, so the beat count between landmarks can be trusted.
2. **Bars and form.** Bar-level chroma (`chroma_cqt` averaged over each bar's beats), then a self-similarity check:
   the mean chroma similarity of bar *i* with bar *i + lag* (peaks at the chorus length), and for a proposed form,
   the bar-aligned similarity of equal-length sections compared with the same sections shifted by ±1 and ±2 bars.
   A form is accepted only if repeated sections match clearly better aligned than shifted.
3. **Chords.** Best match per bar of the bar chroma against major, minor and dominant-seventh templates (used only
   where it is unambiguous: the IV chord at bar 5 and V at bar 9, the introduction of "Down Hearted Blues").
4. **Texture.** Band energies in dB per beat or per quarter note: low 30-200 Hz (bass, drums), mid 200-1000 or
   200-1500 Hz, high 1000-4000 or 1500-4000 Hz, spectral centroid, and an onset-strength envelope. Stops show as a
   drop in all bands; stop time as a repeating pattern folded over the bar; a cornet entry as a rise in the high band
   with an onset peak.
5. **Pitch.** `librosa.pyin` (fmin 130-150 Hz, fmax 800-900 Hz, hop 512) on the vocal records. On these acoustic
   transfers the singer and the accompaniment overlap, so voicing is low and only short, clear stretches are used.
   No blue-note pitch claim is made from the records: the blue-note demo carries that idea.

Times in chapter.json are seconds in the raw file, rounded to 0.01 s; the cue texts round to the second (or 0.1 s
for the cornet answers and the Dippermouth break).

## Crazy Blues (rec-crazy-blues, sha256 6a046621..., 210.91 s)

- Beats: 361 tracked, first 1.04 s, last 206.45 s; IBI mean 0.571 s (105 per minute), s.d. 26.6 ms, min 0.511,
  max 0.650: no skipped or doubled beats. Four beats to the bar (2.28 s).
- Form laid on the beat grid from beat 0: intro 4 bars, verse 16, blues 12, refrain 16, blues 12, blues 12,
  refrain 16 = 88 bars = 352 beats of 361; the rest is the ending. Boundaries: 1.04, 10.16, 47.11, 75.22, 112.77,
  140.00, 167.17, 201.86. Last sound (30 dB below the 90th-percentile level): 207.61 s.
- Check: bar-aligned chroma similarity blues 1~blues 2 0.751 (shifted ±1/±2 bars: 0.30-0.54), blues 1~blues 3 0.760
  (0.29-0.46), blues 2~blues 3 0.847 (0.36-0.46), refrain 1~refrain 2 0.886 (0.33-0.44); verse~refrain only 0.28-0.35,
  as expected for different tunes.
- Independent cross-check of the words: the Commons file has a community subtitle track (TimedText, en.srt) whose
  line times (verse 10.0, blues 48.0, refrain 77.0, blues 114.0 and 142.0, refrain 168.5) fall 0-1.8 s after the
  grid boundaries; the singer often enters just after the downbeat. Used only to name the sections, not for times.
- Bar 5 and bar 9 of each blues: 56.33 / 65.78, 122.06 / 131.10, 149.04 / 158.06 (grid).
- Uncertain: the transfer runs about a quarter tone off concert pitch (tuning estimate -45 cents against equal
  temperament), so no absolute pitches are named. The record's personnel is not named on the page.

## Down Hearted Blues (rec-downhearted, sha256 07cc4235..., 207.41 s)

- Beats: 281 tracked, first 2.16 s; IBI mean 0.727 s (82.5 per minute), s.d. 31.5 ms, min 0.639, max 0.859.
- Form on the grid: intro 4 bars (2.16-14.21), verse 16 (14.21-61.85), four 12-bar choruses (61.85, 96.97, 131.19,
  165.50, end 200.16), ending to the last sound at 207.03.
- Check: chorus~chorus aligned similarity 0.70-0.87, shifted 0.16-0.60. Self-similarity lag peak at 12 bars (0.931).
  The key is C (tuning +11 cents: the transfer is close to concert pitch).
- Introduction chords (best template per bar): C7 0.66, A7 0.87, D7 0.68, G7 0.74.
- Voice entry: all bands drop to near silence at 14.0 s (mid band 6.8 dB against 20-25 before), the voice enters by
  14.5 s. Cue at 14.4.
- Call and response: in every 4-bar line the mid band (200-1000 Hz) is 4-8 dB lower in bars 3-4 than in bars 1-2
  (chorus 1: bars 37.1/36.0 then 31.0/32.6 dB; 38.1/37.2 then 31.1/29.7; and the same pattern in all four choruses):
  the voice sings two bars, the piano fills two. Piano fills of chorus 1 start at 67.87, 79.63, 91.22.
- V chord: G7 is the best template in bars 9-10 of choruses 1-3 (bars 29-30, 41-42, 53-54 of the grid); in chorus 4
  bar 10 reads C. Hence "first three choruses" in the Deeper text.
- **Cue bar times** (2026-11-27, director: every cue time measured before release): beat_track (start_bpm 81, tightness
  400), IBI median 0.7314 s; bars of four beats from the chorus starts. Chorus 2 (96.97): bar 5 108.53, bar 9 120.43 (cue
  1:49, 2:00; end 2:11 = chorus 3 at 131.19). Chorus 3 (131.19): bar 5 142.81, bar 9 154.75 (cue 2:23, 2:34). The tracker
  drifts late within a chorus (its bar 13 of chorus 2 falls at 131.92 against the measured 131.19), so bar 9 of chorus 3 is
  154.1 by the chorus grid (131.19 + 8/12 of 131.19-165.5) to 154.75 tracked: 2:34 either way. Every cue time within 0.6 s.

## Dippermouth Blues (rec-dippermouth, sha256 f7f95c04..., 136.83 s)

- Beats: 227 tracked at 103.4 per minute = half notes (two per 4/4 bar); IBI mean 0.584 s, s.d. 10.4 ms (very
  steady). A bar of four quarter notes lasts 1.168 s (205 quarter notes per minute).
- Form: self-similarity lag peak at 12 bars (0.966; other lags 0.91-0.93). Phase: the G7 chord (V in C) is the top
  template at bars 13, 25, 37, 49, 61, 73, 85, 97, 109 of the grid and F (IV) at bars 9, 21, 33, 45, 69, so chorus
  bar 1 = grid bar 5. Intro 4 bars (0.58-5.29), nine choruses starting 5.29, 19.30, 33.41, 47.65, 61.81, 75.82,
  89.71, 103.54, 117.47; tag from 131.48, last sound 134.23. Key C, tuning +10 cents.
- Chorus groups by aligned chroma similarity: 1~2 0.918, 3~4 0.918 (and 0.50-0.72 with the others), 6~7 0.910;
  chorus 5 matches the ensemble choruses 1, 2, 9 (0.85-0.89). This matches the published listening guide's form
  (Joyner: intro, A A, clarinet B B in stop time, A, three Oliver choruses, A with a two-bar extension).
- Stop time (choruses 3-4): energy folded over the bar in eighths. Ensemble choruses: mid band flat (37.3-39.2 dB
  across all eight eighths). Clarinet choruses: mid band 39.7 / 39.8 / 39.5 dB on beats 1, 2, 3 and 33.0-35.6 dB in
  the last beat and a half; low band lower overall (6.4-12.9 dB against 10.7-12.8). Hits on 1-2-3, gap on 4.
- Oliver's solo choruses: low band higher (14-19 dB) and spectral centroid lower (about 1130-1330 Hz, against
  1350-1450 in chorus 5), consistent with a muted cornet over a fuller rhythm section.
- The break: at 115.65-115.80 s every band falls (mid 16.7 dB, high 9.9 dB, against 31-41 before); a loud burst at
  115.94 s; from 116.2 to 117.1 s strong 200-600 Hz energy (36-42 dB) with almost no bass (low band 0.7-1.8 dB),
  where the shouted words are; the bass and beat return at 118.86 s (low band 16.9 dB, then alternating every
  0.29 s). The shout itself is not identified by pitch tracking; the page says only that a voice from the band shouts.
- Quiz targets: Oliver's choruses 75.82, 89.71, 103.54 s (tolerance 0.7 s, more than half a bar).
- Uncertain: personnel of the banjo chair differs between sources (Bill Johnson or Bud Scott), so the page does not
  name the banjoist.

## The St. Louis Blues (rec-stlouis-1925, sha256 41983989..., 191.90 s)

- Beats: 204 tracked, first 4.34 s, last 184.83 s; IBI mean 0.889 s (67 per minute), s.d. 44.1 ms, min 0.789,
  max 1.033 (a free, slow tempo; no doubled or skipped beats). Bar 3.56 s.
- Introduction: sound from 0.58 s, high band 36-38 dB at 2.0-3.0 s (the cornet), near silence 3.5-4.4 s.
- Form: A1 4.34-47.24, A2 47.24-90.74, minor strain 90.74-147.96 (16 bars), C 147.96 to the last sound at 188.34.
  Check: A1~A2 0.731, A1~C 0.805, A2~C 0.746 aligned, 0.36-0.63 shifted. The 16-bar block shows as a separate square
  in the self-similarity image; its mean chroma (E, A, D, F strongest) is the minor colour of the home key, against
  D/E-flat/F in the major choruses. The transfer is a quarter tone off (tuning +49 cents), so pitches are not named.
- First sung phrase: pyin finds held notes from 4.99 s stepping down (MIDI 69.1, 67.2, 65.3, 62.7 in the transfer's
  tuning) to 6.4 s. Cue at 4.99.
- Cornet answers: in the bars after each sung line the high band (1.5-4 kHz) rises to 37-41 dB with onset peaks.
  Onsets: 13.0, 27.75, 42.5 (chorus 1); 72.25, 86.25 (chorus 2; the first answer of chorus 2 is ambiguous and is not
  used). Bar-level centroid is highest in bars 4, 8, 12 of chorus 1 (1718, 1852, 1637 Hz against 1440-1600 in the
  sung bars); the record's highest bar centroid, 1926 Hz, is bar 44 (from 158.21 s), the cue "brightest answer at 2:38".
- Quiz targets 13.0, 27.75, 42.5 s, tolerance 0.9 s.

## Explorer excerpts (band.instruments[].real)

| Instrument | Record | Window (s) | How chosen |
|---|---|---|---|
| Cornet | rec-dippermouth | 75.82-89.71 | Oliver's first solo chorus, from the measured chorus boundaries |
| Clarinet | rec-dippermouth | 33.41-47.65 | Dodds's first stop-time chorus, measured boundaries |
| Trombone | rec-pryor | 8-28 | the pilot's excerpt, reused unchanged |
| Saxophone | rec-saxophobia | 20.0-35.0 | pyin finds one continuous lead line (voiced probability 0.26-0.51 each second); the record's own opening was not checked for an orchestral introduction, so a window well inside the piece was taken. Check by ear |
| Piano | rec-nojoys | 1.06-19.05 | the first ten tracked bars of Morton's solo (beats at 136 per minute, s.d. 12.5 ms) |
| Banjo, tuba, drums | rec-ossman, rec-brass, rec-castle | pilot windows | reused unchanged |
| Voice | rec-downhearted | 14.21-29.35 | the first five bars of the verse, after the measured entry at 14.5 s |

## Not used, and why

- **Jelly Roll Morton, "New Orleans Joys" (1923)** was analysed as a fifth guided track and dropped: the 12-bar
  periodicity is clear (lag-12 similarity 0.95) but the chorus phase and the chords could not be settled from this
  noisy transfer, and the habanera bass could not be shown reliably. It stays as the piano excerpt.
- **Blue-note pitches on the records.** pyin on the vocal records gives sparse, ambiguous readings through the
  accompaniment, and two of the transfers are a quarter tone off pitch. The page makes no pitch claims about them.

## Bar grid for the step 3 rewrite (2026-11-24)

The rewritten scenes play single lines and bars, so their clip edges need bar times inside the measured sections.
Method: the same beat tracking as above, re-run on the same files (sha256 prefixes 6a046621, 07cc4235, f7f95c04,
41983989 checked), with the same settings; the beat counts, first beats and inter-beat statistics reproduced exactly
(Crazy Blues 361 beats from 1.04 s, IBI 0.571 s; Down Hearted Blues 281 from 2.16 s, 0.727 s; Dippermouth Blues 227
half-note beats from 0.58 s, 0.584 s; St. Louis Blues 204 from 4.34 s, 0.889 s). Every section boundary above falls on
a tracked beat (Dippermouth chorus starts at beats 8, 32, 56 ... 224, two beats to the bar), so a bar's downbeat is
read off the beat list by counting from the section start: four beats to the bar, two on Dippermouth. No new
analysis method; these are positions on the measured grid.

- **Down Hearted Blues, blues chorus 1** (beats 80-128): bar downbeats 61.85, 64.89, 67.87, 70.81, 73.77, 76.75,
  79.63, 82.56, 85.37, 88.29, 91.22, 94.08, 96.97. Lines: 61.85-73.77, 73.77-85.37, 85.37-96.97 (bars 1, 5, 9). The
  piano fills measured above (67.87, 79.63, 91.22) fall on bars 3, 7 and 11. Voice entry checked with the band energies
  (200-1000 Hz and 1000-4000 Hz, 0.2 s steps): the voice of each line returns 0.6-0.8 s after the line's downbeat
  (high band back up at 62.6, 74.4 and 86.0 s), so a clip starting on the downbeat cuts no pickup, and a clip ending on
  the next line's downbeat ends before that line's voice.
- **Crazy Blues, blues 1** (beats 80-128): bar 3 at 51.65, bar 5 at 56.33, bar 7 at 61.07, bar 9 at 65.78. Clip
  51.65-61.07 (bars 3-6) holds the change to the IV chord at bar 5, 4.7 s in.
- **Dippermouth Blues**: chorus 1 bars 5.29, 6.48, 7.64 ... 19.30; clarinet chorus 2 bar 7 at 54.76; ensemble chorus
  at 61.81, its bar 5 at 66.53; Oliver's third chorus (from 103.54) bar 5 at 108.18; last chorus (from 117.47) bar 4
  at 120.98. Clip 108.18-120.98 holds the break (115.65) and the return of the bass (118.86); clip 54.76-66.53 holds
  the end of stop time at 61.81.
- **St. Louis Blues**: chorus 2 bar 11 at 83.70 and the minor strain at 90.74 (two bars later); clip 83.70-97.96 (bars 11-12 of chorus 2 and the first two of the minor strain) turns
  to minor 7.0 s in. Chorus 1 lines at 4.34, 18.46, 33.10 (as in the cues). The introduction clip 0.58-4.34 runs from
  the first sound to the first beat of chorus 1.

## The agreed map: the owner's ear (pick-start, 2026-11-26)

The owner heard each candidate start blind (work/quiet-discs/pick-start/, seed 1619171335; answers saved verbatim at
handoff/plans/owner-pick-start-answers.json, unblinded by key.json). The owner's ear decides; ch 12 and ch 13 are re-timed
from these, and the Crazy Blues form quiz is shipped again (content/blues-and-jazz-age/measured/crazy-blues.json carries
the provenance and every candidate).
- Crazy Blues (rec-crazy-blues): strain 1 C 48.63 (blind 1's alt) [candidates A 47.11, B 48.9, C 48.63, D 51.11, E 49.52]; strain 2 D 114.70 (blind 1's alt)
  [A 112.77, B 115.03, C 115.6, D 114.7]; strain 3 B 142.22 (blind 1) [A 142.8, B 142.22, C 140.0]. With them, blind 1's other starts: refrain 77.6 and
  169.4 (its 16-bar refrain at 77.6-115.0 recurs at 169.4-204.2), the last word 204.2 (refrain ends; final chord 206.45).
  Bar times in the cues from the strain starts at 2.286 s a bar (105 beats a minute). The clip "the chord moves" moves
  with strain 1 (+1.52 s): 53.17-62.59 (bar 5 at 57.77 inside it).
  Cue bar times checked on the audio (2026-11-27, director: every cue time measured before release): beat_track (hop 256,
  start_bpm 105, tightness 400), IBI median 0.5689 s; bars of four beats from the beat nearest each strain start. Strain 1
  (48.63; nearest beat 48.91): bar 5 58.05, bar 9 67.54 (cue 0:58, 1:07). Strain 2 (114.70; beat 114.49): bar 5 123.72,
  bar 9 132.75, bar 13 141.66 (cue 2:04, 2:13, 2:22). Strain 3 (142.22; beat 142.25): bar 5 151.27, bar 9 160.43 (cue
  2:31, 2:41; the 2.286-s grid gives 160.51, so the line starts at 2:40.5). Every cue time within 0.6 s.
- St. Louis: the second chorus C 48.34 (the blind pickup) [A 48.5, B 47.24, C 48.34]; the minor strain B 92.30 (blind)
  [A 92.6, B 92.3, C 90.74]. Unchanged (agreed within 1 s): strain C 147.96, the cornet answers, the last bar. The second
  chorus's cornet replies at 1:12.3 and 1:26.3 fall between its sung lines (64.28, 78.0) and stay.
- Down Hearted: the piano ending A 200.16 (the chapter's own time) [A 200.16, B 201.17]: unchanged.

## Explorer and tracks after the gate (2026-11-27)

The recording gate fails these period clips; the owner's gate-ear page (2026-11-27; answers in handoff/plans/owner-gate-ear-answers.json). Kept as owner exceptions
(gate_exception in chapter.json, owner_heard 2026-11-27): trombone (rec-pryor 8-28), banjo (rec-ossman 0-), voice (rec-downhearted 14-), the tuba on the approved window rec-brass
111-123 (was 112-128), and the down-hearted track (the owner's note: "static is louder than the voice"; a blind A/B page
for gentle processing follows, separately, and nothing here is processed).

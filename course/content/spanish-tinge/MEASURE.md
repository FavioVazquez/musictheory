# How the listening moments were measured (chapter 9)

Measured 2026-11-26 on the research downloads in `course/work/quiet-discs/ch9/` (the files the proposed rows in
`work/spanish-tinge/media.tsv` fetch; sha256 prefixes below), with the course environment, single-threaded and niced
(`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 nice -n 10 .venv/bin/python -I ...`, one process at a
time). Two sources of numbers:

- **R** = the research pass (work/spanish-tinge/RESEARCH.md, section 1 "Landmarks" and the gate tables; scripts
  `measure.py`, `acurve.py`, `gate.py`, `gate_windows.py` in `work/quiet-discs/ch9/`, logs `measure-log-1.txt`,
  `gate-*.json`). RESEARCH gives its times as approximate, about ±1-2 s.
- **D** = this drafting pass. Scripts in the session scratch folder (not kept in the repo), described here so each step
  can be redone:
  - `sections.py FILE BPM`: RMS start and end of the music (within 40 dB of the loudest frame); beats
    (`librosa.beat.beat_track`, hop 256, tightness 400); 2-beat bars; bar chroma (CQT, 36 bins per octave) and a
    checkerboard novelty curve (8-bar kernel) on the bar self-similarity; where the opening 8 bars recur.
  - `peaks.py FILE 8 name:t0 ...`: for each reference passage [t0, t0+8 s], its 9 best non-overlapping matches over
    every frame of the record (chroma CQT, hop 1024, frame-wise cosine mean), each scored in standard deviations above
    the record's mean match ("+5.1sd"). A part that returns scores about +4 to +8 sd; unrelated music +1 to +2 sd.
  - `lag.py FILE ref L lo-hi`: the same score at every frame inside a window, to place a return within a frame.
  - `ons.py` and `fine.py FILE a-b`: onsets (`librosa.onset.onset_detect`, sr 22050, hop 128; `ons` delta 0.3, wait 40;
    `fine` delta 0.07, wait 10), starred above the window's 85th-90th percentile of onset strength; RMS in 0.5-s and
    0.1-s frames (dBFS).
  - `tempo.py FILE t0 t1`: autocorrelation of the onset envelope (peaks between 0.25 and 2 s lag) and beat tracking from
    several start tempi, with the mean onset strength on the tracked beats.
  - `voiced.py FILE fmin fmax`: `librosa.pyin` (sr 11025, hop 256) per 2-s window: voiced fraction, median pitch,
    longest steady run, spectral centroid.

Nobody has listened yet: every landmark below is a measurement, to be confirmed by the owner's ear. Every time is
re-measured when the chapter is built. All of a track's times live in one dict in make_chapter.py (PER, CHOCLO, CJ, AM,
SOL) and its text spans in CLIPS and WAVES: re-time there.

**Clocks.** percheros, corta-jaca and amapa have `start` 0: chapter.json times, text.md spans and cue texts are file
seconds. el-choclo has `start` 6.0 (groove noise only before 6.3 s): chapter.json sections and cues are in **file**
seconds (the build shifts them), text.md spans and the times written in its cue texts are on the **guide's clock** =
file time - 6.0. solace is a render (done 2026-11-27): its times come from its notes.json `measures` (SOL in
make_chapter.py).

**Gate** (R, whole files as the build would cut them; bar -42.6 dB): Percheros -61.86, El choclo (Villoldo) -58.79,
Corta-jaca -69.36 (bandwidth 6.4 kHz: a filtered transfer), Amapá -45.38 (2.8 dB margin). All pass. El choclo's
track is cut from 6.0 s, which the research did not gate as an excerpt: the build's check-gate re-measures it.

**Parity notes.** Six tracks (four period records, two renders: La paloma and Solace), four demo pairs (two ab figures in scenes 1 and 6,
one `{{demo}}` in scene 2, one in "Hear the ideas" only), an eight-part explorer, four turning points, three deeper
items, eleven key works, two bridges, 25 Meanwhile items (3 with images), 12 glossary terms, a 15-event era line (largest
gap 9 years, 11% of the 80-year span). Tap quizzes on percheros, corta-jaca, amapa and solace; el-choclo has
hidden-answer questions in its cues.

## Percheros y colgadores (rec-percheros-romeu, sha256 84cf3c2f62bc..., 171.81 s)

- **Start and end** (D, sections.py): music 2.01-169.71 s (RMS within 40 dB of the loudest, -10.9 dBFS).
- **Beat** (D, tempo.py over 2-168 s): onset autocorrelation peaks at 0.348 s (0.37) and 0.697 s (0.31); every start
  tempo from 70 to 110 tracks 86.1 bpm, IBI 0.697 s (R: 86 bpm). A part of 22.5 s is 32 beats, 16 bars of 2/4.
- **Parts** (D, peaks.py, 8-s references; the score of each part's matches):
  - A (2.0): 2.0 (self), 13.0 (+4.9sd), 47.2 (+5.1sd), 58.2 (+4.5sd), 92.1 (+4.6sd), 103.0 (+4.7sd); everything else
    under +1.9sd. A second reference at 13.0 gives the same six. So the first tune is played twice from the start
    (2.0, 13.0), twice from 47.1 and twice from 92.0. R found the same (2.0, 12.9, 47.1, 58.1, 92.0, 103.0).
  - B (24.5): 24.5, 35.9 (+4.6sd); nothing else above +1.8sd. B is played twice and never returns.
  - C (70.0): only itself (+8.0sd); its second half (81.0) matches nothing above +3.4sd. New music.
  - D (114.5): itself and 137.6 (+3.2sd); 125.0 matches only itself (+6.6sd). New music, about 33 s long.
  - E (147.1): itself and 156.5 (+2.6sd); 158.0 matches 149.9 (+2.7sd). New music to the end. No A match after 103.0
    (best +1.8sd at 124.6 and 162.9): the first tune does not return at the end.
- **Section starts** (D, fine.py: the strongest onset within 0.3 s of the chroma boundary): 2.02*, 24.46*, 47.10*
  (lag.py: A's best match 47.16), 69.88*, 92.08 (lag.py 92.09; the stronger onset 91.71* is 0.38 s early), 114.50*,
  147.11*. Novelty (sections.py) peaks most strongly at 147.8 (0.336, about three times any other peak): the biggest
  change in the record. The first tune's second statement: lag.py 12.98 (0.899); onsets 12.24, 13.60*.

| Used for | File time (= guide) | Evidence |
|---|---|---|
| section A "The first tune, played twice" | 2.02-24.46 | onsets; chroma 2.0, 13.0 |
| section B "New music" | 24.46-47.10 | onset; chroma B 24.5, 35.9 |
| section A "The first tune comes home" | 47.10-69.88 | onset; chroma 47.16 |
| section C | 69.88-92.08 | onsets |
| section A "Home a third time" | 92.08-114.50 | onset; chroma 92.09 |
| section D | 114.50-147.11 | onsets |
| section E | 147.11-171.81 | onset; novelty 0.336; music ends 169.71 |
| cue "The first tune" | 2.02 (and "about 0:13", 12.98) | onset; lag |
| quiz "Tap when the first tune returns" | 47100, 92080 ms | onsets 47.10*, 92.08 (both within 0.3 s of a measured onset) |
| hear spans | 1.5-13 (first tune), 18-31 (across 24.46), 41-54 (across 47.10), 24-36 (B), 112-125 (across 114.50) | as above |

The "about twenty-two seconds" in the text: parts A to A3 last 22.4, 22.6, 22.8, 22.2 and 22.4 s; D lasts 32.6 s.

## The owner's blind picks (2026-11-27)

Seed 2615837211; the owner rated the municipal band 5 over Villoldo singing 2, Cubanita 5 over Corta-jaca 4, and
Nazareth's Odeon 5 over Europe's Amapá 3. Each new track was mapped blind by a separate agent (work/blind-maps-5/*.json,
*.md: no chapter files, no earlier notes) and checked here against an RMS dip scan and chroma matches of the opening
section. Rule (director, as for ch 12): under 1 s nothing moves; every difference below is under 1 s, so the blind
times are used. The sections for Villoldo, Corta-jaca and Amapá that stood here are in git history (5142932).

## El choclo, municipal band (rec-elchoclo-banda, sha256 58f95ba0e572..., 153.73 s)

- **Form** (blind): three strains of 16 bars (2/4, bar about 1.56 s), A B C, then all three again. A 0.30 (alt 0.10, the
  first onset), B 26.06, C 51.23, A 76.00, B 101.29, C 126.10; last chord 150.30, music end 150.85. A's second half begins
  with the opening's notes at 13.40 (and 88.75); B and C are each 8 bars played twice (B 38.73, 113.69; C 63.60, 138.05).
- **Stops**: every strain ends in a half-second drop to the noise floor: 25.59, 50.67, 75.42, 100.73, 125.53, 149.95 (blind);
  dip scan (20-ms RMS more than 15 dB under the median for 0.2 s or more): 50.86-51.14, 75.72-75.90, 100.82-101.24,
  125.64-125.88. B stops every four bars: 32.3, 38.3, 44.8 (dip 38.38-38.58), and 107.3, 113.2, 119.8 (dips 113.24-113.64,
  119.84-120.02).
- **Return**: chroma of 0.3-12.3 s matches at 75.8 s (0.904; next best 13.2, 0.811, A's second half).
- **Beat**: librosa beat track, 80.7 per minute (two to a bar), inter-beat s.d. 0.072 s (CV 0.099; Villoldo's sung record
  0.104 by the same measure: the page does not call either steadier).
- **No needle noise** before the music (the file is trimmed); track start 0.
- **Gate** (RESEARCH): whole file -48.11, pass.

## Cubanita (rec-cubanita-grupo, sha256 2ed44d1f29ec..., 196.02 s)

- **Form** (blind; score: Musica Brasilis edition, 3-bar introduction, A bars 4-19 minor with a fermata at bar 11, B bars
  20-35 major, D.C. al Fine): opening chords 0.36, A 5.68, B 27.98 | 47.35, 51.83, 72.50 | 91.40, 96.26, 117.14 |
  135.68, 140.34, 160.87 (one half of B) | 171.03, 175.37 to the end, 194.30. The D.C. is taken four times.
- **Stops** (blind / dip scan, 18 dB under the median): 46.65-47.25 / 46.64-47.32; 91.10-91.35 / 91.12-91.38; 135.20-135.60 /
  135.22-135.60; 169.85-170.95 / 169.86-171.02 (the longest).
- **The flute alone**: guitar and cavaquinho stop and the flute holds a high note (pyin Bb6) before every A (4.0, 50.4, 95.1,
  139.1, 174.6) and halfway through it (15.6-16.5, then all three at 17.15; 61.0, 105.5, 149.6, 184.3).
- **Returns** (my chroma, 5.68-15.5 s): 51.60, 96.05, 140.2, 174.55 (blind 51.83, 96.26, 140.34, 175.37). B (27.98-37.0):
  72.35, 116.9, 160.45 (blind 72.50, 117.14, 160.87). Opening chords (0.36-4.0): 47.25, 92.3, 135.5, 170.85.
- **Habanera**: NOT confirmed in the accompaniment (guitar and cavaquinho measure as an even eighth-note pulse); the page
  calls it a habanera only as its genre (Commons description), and teaches the flute and the stops.
- **Gate** (RESEARCH): whole file -75.26, pass (filtered transfer, bandwidth 12.8 kHz).

## Odeon (rec-odeon-nazareth, sha256 698b1c985467..., 208.64 s; track from 2.6 s)

- **Start**: a fragment of speech 0.23-2.41 s, digital silence 2.42-3.16 (dip scan), the left hand's pickup 3.25, A 4.13.
- **Form** (blind; the published score is A A B B A C C A, the record adds A A B B before the last A): A 4.13, A 21.71,
  B 38.85, B 56.12, A 73.24, C 90.19, C 106.86, A 123.23, A 140.20, B 157.11, B 174.24, A 191.36; last chord 208.0, cut by
  the transfer's fade (silent by 208.28). Sounds in B minor, the C section (trio) in D major (the score: C sharp minor / E
  major; the transfer runs about 2.3 semitones low).
- **Stops** only where A returns after another section: 72.75, 122.79, 190.89 (blind); dips 72.76-72.88, 122.80-122.90,
  190.90-191.04; each followed by a one-note pickup.
- **Returns** (my chroma, 4.13-14.0 s): 21.35, 72.75, 122.75, 139.65 (blind 21.71, 73.24, 123.23, 140.20: the pickup
  versus the downbeat). B (38.85-48.0): 56.1, 157.05, 174.2. C (90.19-100.0): 106.85.
- **Piccolo**: where it plays is not measured with confidence (blind: low-to-medium); the page does not say.
- **Gate** (RESEARCH): the whole file fails (-40.13, cutoff mis-read at 1.5 kHz because of the speech); 2-206 s passes.

## Solace (render of score-solace-mutopia; rendered 2026-11-27)

- No recording from before 1926 was found (R), so the track is our render: Mutopia 482 (`solace-lys.zip`, sha256
  30eb1868bc8b...; LilyPond 2.19.15; `\tempo 4 = 72`; "Very slow march time"; 2/4).
- **Form** (D, read from the .ly part files): intro bars 1-4; A bars 5-21 (`\repeat volta 2`, endings 20 and 21); B
  bars 22-38 (repeat); A again, bars 39-54, written out (its first bars are the same notes as bars 5-8); C bars 55-71
  (repeat; `\key f \major`); D bars 72-88 (repeat; "Fine" on the last bar). Unfolded: 148 bars.
- **First strain's left hand** (read from `partOneLHnotes`, fact-check pass 1, re-read 2026-11-26): the habanera
  (`d8. g16 <b f'>8 d,` over a bass held a dotted quarter, `d4. d8`) in 11 of the 16 bars (bars 5-9, 11, 13-17); bars
  10, 12, 18, 19 and the endings 20-21 differ.
- **Times from the render** (done 2026-11-27: work/spanish-tinge/solace/index/ holds audio-0.ogg, notes.json and
  score.svg; SOL in make_chapter.py reads notes.json `measures`, 148 bars). The render keeps quarter = 72 throughout
  (make_chapter.py asserts every bar starts at (n - 1) x 5/3 s within 5 ms), so the values equal the ones planned at
  that tempo: A 6.667 s (bar 5), A again 33.333 (bar 21), B 60.0 (37), B 86.667 (53), A 113.333 (69), C 140.0 (85),
  C 166.667 (101), D 193.333 (117), D 220.0 (133), end 246.667 (bar 148 at 245.0 plus one bar; the last note ends at
  246.25). The quiz target is 113333 ms, bar 69, the return of A.
- **Demo D3** (solace-bass), bars 5-8 read from `partOneRHnotes` / `partOneLHnotes` (relative pitches resolved by
  hand; MIDI numbers):
  - right hand: bar 5 B4 B♭4 A4 G4~G4 G♯4 A4 A♯4 (sixteenths, the G tied); bar 6 B4, then F5/D5, G5/C♯5, F5/D5~,
    G5/C♯5, F5/D5, B4; bar 7 C5 B4 A4 G4~G4 G♯4 A4 B4; bar 8 C5, then G5/E5, A5/D♯5, G5/E5~, A5/D♯5, G5/E5, C♯5.
  - left hand, Joplin's: bar 5 D3 held a dotted quarter, G3 on the fourth sixteenth, B3+F4 on beat 2, D3 on the last
    eighth (`<< { d8. g16 <b f'>8 d, } \\ { d4. d8 } >>`); bar 6 G2, G3, B3+F4, D♯3; bar 7 E3, G3, C4+E4, G3; bar 8
    C3, G3, C4+E4, E3.
  - the even version keeps each left-hand pitch and plays them as four eighths per bar (the held bass shortened to an
    eighth, the second note moved from pulse 4, the fourth sixteenth, to pulse 3, the second eighth).
  - checked against the render's notes.json (2026-11-28): bars 5-8 match in both hands, pitch for pitch and pulse for
    pulse (tied and doubled notes appear there as separate notes).

## Demos D1, D2, D4 (written for the course)

One demo "beat" is one pulse, a sixteenth of a 2/4 bar: tempo 288 = quarter 72, 32 pulses = 4 bars (6.7 s), beat_group 8,
so the grid numbers the pulses 1-8. D1 (habanera-step): piano D3 strokes at velocity 92, even = pulses 1, 3, 5, 7,
habanera = 1, 4, 5, 7 (lengths to the next stroke); a soft D6 tick (velocity 40) on 1 and 5. D2 (three-three-two) and D4
(cinquillo): GM claves (drum key 75, velocity 100) over a closed hi-hat tick (key 42, velocity 50) on 1 and 5;
habanera 1, 4, 5, 7; tresillo 1, 4, 7; cinquillo 1, 3, 4, 6, 7. The changed thing in each pair is one stroke's place, one
stroke left out, or two strokes added; the build matches loudness (rule 6, 1 LU: the tresillo has three strokes to the
habanera's four, so check the match at render).

## Explorer clips

| Instrument | Source | Window (s) | Evidence |
|---|---|---|---|
| flute | rec-cruzes-bens (1913) | 1.0-16.0 | music from 0.5 s (RMS); pyin 250-2100 Hz: a pitched line from 0 s (voiced 0.5-0.95, medians C4-A5); whole file gate -71.43 (R) |
| violin | rec-elchoclo-croitoru (2015) | 1.0-16.0 | music from 0.5 s; pyin 350-2000 Hz: voiced 0.55-1.00, medians F4-A4, a line in the violin's range from 0 s; gate none (R). Whether violin or piano has the tune here: ear check |
| piano | rec-odeon-nazareth (1913) | 10.0-25.0 | R windows 9.5-24.5 and 17.0-32.0 both "none" (pass); the excerpt 2-206 s passes; the whole file fails (-40.13), so only this window |
| bandoneón | rec-bandoneon-poniol60 (2011) | 0.0-17.5 | the whole 17.9-s file; gate none (R) |
| claves | rec-claves-commons | 0.0-13.0 | the whole 13.4-s file; gate none (R) |
| güiro | (none) | | Guiro.ogg is 8.0 s, under the 10-s minimum (R) |

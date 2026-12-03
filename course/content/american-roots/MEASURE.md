# How the listening moments of chapter 8 were measured (2026-11-24)

All analysis ran single-threaded and niced with the course environment
(`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 10 uv run --project course python -I ...`), librosa at 22,050 Hz,
mono. The scripts were temporary files outside the repository; the methods are the ones in
SCHEMA.md "Measuring". Times are seconds in the raw downloaded file (`course/assets/raw/<host>/<id>.<ext>`, sha256
printed by `fetch-assets.sh`). Nothing was marked by ear.

Tools, named once:
- **beats**: `librosa.beat.beat_track` on the onset envelope (hop 256, `tightness=400`, `start_bpm` near the tempo).
- **bar chroma**: `chroma_cqt` (36 bins/octave) averaged per tracked bar; mean-centred (per bar and per pitch class)
  before cosine similarity, which made repeats stand out on acoustic records (raw chroma saturates near 0.99).
- **block repeats**: mean diagonal similarity of 8-bar blocks between bar i and bar j (j >= i + 8).
- **score matching** (Stars and Stripes only): the Mutopia MIDI of Sousa's 1897 piano edition
  (`studio/sources/raw/mutopia-sousa-stars/`, read by a 40-line MIDI reader) turned into per-bar pitch-class vectors,
  unfolded (212 bars), and matched to the recording's bar chroma in 8-bar windows per score section.
- **band shares**: STFT energy in 30-200, 200-500, 500-1000, 1000-2000, 2000-5000 Hz relative to total, per section.
- **pitch-class profile**: mean chroma per section, compared with Krumhansl major/minor templates and by single
  pitch classes.
- **onsets**: `onset_detect` (delta 0.07) counted per second.
- **pyin**: `librosa.pyin` (110-800 Hz for voices).
- **phrase dips**: RMS minimum (0.15 s smoothing) within 1.5 s of an expected phrase boundary.
- **word times** (Fisk only): OpenAI Whisper `small` speech recognition with word timestamps (run locally on CPU,
  one thread), used only to locate where sung lines start; the words on the page are the traditional lyrics, not a
  transcript. Checked against the phrase dips.

## rec-sousa-ssf: "The Stars and Stripes Forever", Sousa's Band, Edison Amberol 285 (November 1909)

- File: 272.33 s, 44.1 kHz mono ogg. Silence until about 1.22 s (RMS rises at 1.20-1.30 s).
- Beats: 612 tracked, median inter-beat interval 0.4412 s (136.0 beats a minute), s.d. 14.5 ms, min 0.383, max
  0.499. The beats are half notes (cut time): one bar = 2 beats = 0.88 s.
- Downbeat: the introduction's 4th bar is "B-flat quarter, quarter rest, B-flat half". The rest shows as an RMS dip
  at 4.15-4.40 s between beat 9 (4.005 s) and beat 10 (4.493 s), so bars start on odd beat indices (bar k of the
  intro = beat 2k+1, first downbeat beat 3 = 1.358 s). The same dip recurs at beat 369 (162.76 s, 35.9 dB against
  ~40 dB around it) in the second introduction, confirming the parity held through the file.
- Form by score matching (8-bar windows, best section score 0.6-0.88 throughout; score transposition found: 0, so
  the record sounds at written pitch, E-flat): recording bar r starts at beat 1 + 2r.

| section | bars (rec.) | beat index | start (s) |
|---|---|---|---|
| Intro | 1-4 | 3 | 1.358 (first attack about 1.25-1.30; cue placed at 1.3) |
| First strain A (once) | 5-20 | 11 | 4.957 |
| Second strain B (once) | 21-36 | 43 | 19.110 |
| Trio, soft | 37-68 | 75 | 33.100 |
| Breakstrain | 69-92 | 139 | 61.858 |
| Trio + piccolo | 93-124 | 187 | 82.930 |
| Breakstrain | 125-148 | 251 | 110.933 |
| Trio, full | 149-180 | 299 | 131.843 |
| Intro again | 181-184 | 363 | 160.102 |
| A | 185-200 | 371 | 163.701 |
| B | 201-216 | 403 | 177.714 |
| Trio, soft | 217-248 | 435 | 191.669 |
| Breakstrain | 249-272 | 499 | 219.963 |
| Trio, full | 273-304 | 547 | 240.919 |
| Final chord | | 611 | 268.910 (sound to about 270.6) |

  The section lengths match the score exactly: trio 32 bars, breakstrain 24 bars. The second pass was confirmed
  independently by bar-chroma self-similarity (bar 182 matches bar 2 at 0.995, bars 217-248 match 37-68 at 0.97-0.99).
- Loudness per section (total dB, arbitrary reference): intro 48.0, A 44.4, B 45.8, trio-soft 35.3, break 44.5,
  trio+piccolo 39.6, break 44.1, trio-full 47.4; second pass trio-soft 35.1, trio-full 48.4. So the soft trio is
  9.1 dB below A, and the full trio 12.1 dB above the soft trio.
- Piccolo: 2-5 kHz share of energy: trio-soft -21.7 dB, trio+piccolo -2.7 dB (+19.0), second soft trio -20.4 dB.
- Key change: pitch-class shares A+B vs trio-soft: D 11.0% -> 7.9%, D-flat 5.5% -> 8.5%, A 8.7% -> 5.6%,
  A-flat 6.7% -> 9.3%: the one-flat shift from E-flat to A-flat. (Template keys: A+B "Bb/Gm", trio "Cm/Eb/Ab", not
  decisive alone; the key names come from the score.)
- Breakstrain, low against high (per beat, 60-400 Hz over 900-4000 Hz energy): beat 139 (61.86 s, break bar 1)
  -4.0 dB (most low-heavy beat in 59-70 s); beat 142 (63.22 s, bar 2 beat 2) -22.7 dB (most high-heavy), with a
  spectral peak at 711 Hz (about F5, the score's answering F-E in the treble). Matches the score (bar 71 bass alone,
  bar 72 bass then treble).
- Quiz targets: the three breakstrain starts, 61858, 110933, 219963 ms.
- **For the score sync (lead):** this record plays the Mutopia score (no. 626, John Church 1897 piano edition,
  unfolded bar numbers 1-212) as: 1-4, 5-20 (first ending), 22-36 + 38 (second strain, second ending), 39-70,
  71-94, 39-70, 71-94, 95-126 (grandioso), then 1-4, 5-20, 22-36 + 38, 39-70, 71-94, 95-126. Steady tempo (s.d. 14.5
  ms), so `align.beat_sync` with `downbeat_index=3`, `start_bpm=136`, half-note beats, should work. The exact bar
  labels for the first/second endings (bars 20/21 and 37/38) need checking against notes.json; I did not attempt the
  sync.

## rec-fisk: "Swing Low, Sweet Chariot", Fisk University Jubilee Quartet, Victor 16453 (1 December 1909)

- File: 180.32 s. Beats: 226 at a median 80.7 a minute, s.d. 68 ms (rubato; not used for timings).
- Chroma lag autocorrelation: peaks at 24.0 s (0.862) and 49.0 s (0.876): an 8-bar unit of about 24 s, verse and
  refrain sharing the same music.
- Line starts: Whisper word times, checked against phrase dips (RMS minimum, dB, local median in brackets):
  13.33 (-24.8/-16.6), 22.56 (-25.5/-20.9), 33.61, 45.13 (-26.0/-20.9), 57.39, 69.52 (-36.5/-21.5), 80.24,
  92.37 (-36.1/-22.6), 97.20 (-24.7/-20.3), 104.88 (-34.7/-22.3), 112.28 (-24.5/-13.7), 118.54 (-33.4/-21.9),
  122.65 (-27.0/-22.5; next onset 124.44), 134.15, 148.26, 160.82, 171.08.
  Words found at: "Swing low ... carry me home" 0.0-10.8 ("home" at 10.84); "but still my soul feels heavenly
  bound" 63.0-68.0; refrain lines from 70.16 and 80.32; "I looked over Jordan, and what did I see?" 97.76-103.66;
  "Coming for to carry me home" 105.3-106.9; "A band of angels coming after me" 112.46-117.1 (Whisper heard
  "a friend of angel"); "Coming for to carry me home" 118.26-121.6; refrain lines from 124.3 to about 165.
  Music starts at about 1.0 s (RMS 40.3 dB in 1.0-2.0 s vs 34.6 before); ends about 177.5 s (RMS falls to 30 dB at 178).
- Sections: refrain 1.0-22.6, refrain 22.6-45.1, verse 45.1-69.5, refrain 69.5-97.2 (with an extra "coming for to
  carry me home" line 92.4-97.2), verse 97.2-122.7, refrain 122.7-148.3, refrain 148.3-177.5.
- Held "home": pyin voiced 0.25-0.52 on D4 (292-299 Hz) continuously 10.0-12.5 s; low chroma entropy (7.6-8.4).
- Pentatonic: pyin over the whole record (voiced frames with probability >= 0.15: 3,504 of 15,332 frames; tuning
  -0.17 semitone): D 65.3%, B 12.6%, G 9.6%, E 4.3%, E-flat 3.3% (mistracked D/E), F-sharp 2.2%, F 1.4%,
  D-flat 0.7%, C 0.4%, A 0.0%. With probability >= 0.5 (669 frames): D 75.6, B 7.5, G 6.0, E 5.8, E-flat 4.5,
  F-sharp 0.3, C 0.0. The tracker mostly catches long held notes, so this is a profile of the sustained melody notes.
- **Not measurable:** leader versus group. Chroma entropy, harmonicity (share of 90-2500 Hz energy on one harmonic
  comb) and bass share (70-250 Hz) did not separate the verse calls from the answers (e.g. call 97.8-104:
  harmonicity 0.40-0.73; answer 105-110: 0.45-0.76). The cues therefore describe the call and the answer by their
  words and times only and do not say who sings which.

## rec-ossman-folks: "Old Folks at Home (with variations)", Vess L. Ossman, Victor 17417 (2 March 1909)

- File: 147.93 s. Beats: 207, median 0.708 s, s.d. 32 ms (4-beat bar about 2.83 s). Key region D-flat/A-flat by
  chroma (CQT peaks C-sharp5, G-sharp4); not stated on the page.
- Bar-chroma similarity saturated (0.97-0.99 everywhere) and the pitch tracker was unreliable on banjo plus piano,
  so the form comes from onset density (onsets per second) and onset lists at the transitions:
  0-23 s mean 3.2/s (range 1-6); 23.5-34 s 6.7/s; 34-47 s about 3/s; 48-66 s 8.4/s (6-10); 67-71 s 2-5/s;
  72-95 s 7-11/s; 96-100 s 2-4/s; 101-139 s 5-11/s; 140-147 s 2-5/s.
  Transitions from onset lists: quick runs start at 23.48 (inter-onset 0.07-0.17 s), plain notes resume 34.16-34.84,
  runs from 47.59, plain 67.19-72.18, runs from 72.18, plain 96.22-101.02, runs from 101.02, plain from about 140.0,
  last onset 147.82.
- Interpretation: the theme (0-47.6, 47.6 s) and variation 1 (47.6-96.2, 48.6 s) have the same length, which fits a
  theme with variations on Foster's 16-bar tune (the title says "with variations"). Variation 2 (96.2-140.0) is a
  little faster. Bar-level positions inside the tune (which bar the runs start on) were not verified.
- **Uncertain:** that the 0-23 s passage is the plain tune note for note; the banjo's thumb string could not be
  isolated, so no cue claims it.

## rec-georgia-sousa: "At a Georgia Camp Meeting", Sousa's Band, Victor 16402 (23 October 1908)

- File: 157.37 s, 48 kHz (archive.org uploader's cleaned transfer). Digital silence until 1.85 s; first beat 1.950.
- Beats: 307, median 0.4992 s (120.2 a minute), s.d. 19.3 ms. Bars of 2 beats (2/4), bar i starts at beat 2i.
- Block repeats (mean-centred bar chroma, 8-bar windows): bars 0-15 ~ 16-31 (0.84-0.90); 35-46 ~ 51-62
  (0.89-0.94); 67-78 ~ 19-30 (lag 48: 0.84-0.92); 84-95 ~ 100-111 (0.76-0.92); 119-128 ~ 135-144 (0.85-0.93).
  Bars 63-66 match bars 15-18 only weakly (0.52-0.72) while 67+ match strongly, so the A return starts at bar 68 and
  the first four bars (0-3) are an introduction: intro 0-3, A 4-19, A 20-35, B 36-51, B 52-67, A 68-83, C 84-99,
  C 100-115, link 116-119, D 120-135, D 136-151, end at bar 152 (RMS drops 42 -> 23 dB at 155.7 s). Downbeat parity
  could not be confirmed independently (low-band energy on even vs odd beats differs by only -1.2 dB overall), so
  boundaries carry about +/- one beat (0.5 s) of uncertainty.
- Times: intro 1.95, A 6.03, A 22.74, B 39.31, B 55.67, A 71.95, C 88.12, C 104.17, link 120.04, D 124.04,
  D 139.82, end 156.3.
- Key change at the trio: pitch-class shares A1 vs C1: B/C-flat 3.9% -> 8.6%, C 7.7% -> 6.5%, F 12.7% -> 8.6%;
  templates A "Db", C "Ebm/Gb": D-flat major to G-flat major (the subdominant) as recorded. Strain D keeps the
  trio's profile (B 6.7-7.3%). The record's absolute pitch depends on the disc speed, so the page names no key.
- Syncopation: onset strength at sixteenth positions of the beat (relative to the beat) was 0.42 at the "e" in A1 vs
  0.17-0.19 in the trio; too dependent on the beat phase to quote, so the cue only points the listener to it.

## Instrument explorer excerpts ("real")

| instrument | recording | window (s) | how chosen |
|---|---|---|---|
| cornet | rec-clarke | 24-44 | reused from the pilot (chapter 11) |
| clarinet | rec-christie | 16-36 | reused from the pilot |
| trombone | rec-pryor | 8-28 | reused from the pilot |
| piccolo | rec-woodwinds | 1-16 | first segment of the demonstration record ("Piccolo (Yankee Doodle)"): 1 s RMS 23-29 dB, pyin 1.4-1.9 kHz (G-sharp6-A-sharp6); silence/announcement from 16 s (16 dB) |
| alto horn (French horn stand-in) | rec-brass | 1-15 | first segment ("French horn"): RMS 21-33 dB, pyin F4/C-sharp4/F-sharp4; quiet from 15-16 s. No alto-horn solo record was found; "Titl's Serenade" (Columbia A5091, catalogued as flute and alto horn) was downloaded and rejected because the two lines could not be told apart |
| euphonium | rec-mantia | 49-63 | sustained solo line: pyin voiced 0.77-1.0 per second, descending C-sharp4 to G-sharp3 (53-62 s), euphonium register; band accompaniment softer. Chosen by analysis, not checked by ear |
| tuba | rec-brass | 111-123 | fourth segment ("Tuba"): RMS 24-30 dB, pyin C-sharp2/B1/G-sharp1/F-sharp1; silence from 123 s (14.9 dB). The pilot used 112-128 |
| snare drum | rec-percussion | 43-58 | second segment ("The small drum"): broadband (flatness 0.28-0.31, centroid about 5,500 Hz), 2-4 onsets/s; silence at 58 s (6.3 dB); timpani before it (25-36 s, flatness 0.02-0.04) |
| bass drum | none | | the Victor drum, fife and bugle corps record ("My Maryland", Victor 16104) showed no periodic low-band (40-160 Hz) onsets (autocorrelation r <= 0.19), so no clear bass-drum excerpt was found; downloaded and dropped |

## Score sync for "The Stars and Stripes Forever" (rec-sousa-ssf), added 2026-11-24

Regenerated by `course/src/course/sync_ssf.py` after `STUDIO=... bash course/scripts/render-score.sh
course/assets/raw/www.mutopiaproject.org/score-ssf-mutopia626.ly american-roots ssf`. Output:
`course/work/american-roots/ssf/sync.json` (3,525 note heads in the record's form, 304 bars; its `checks` block holds
the numbers below).

- **Score.** Mutopia no. 626 (public domain; John Church 1897 piano edition, typeset by Benjamin Bloomfield;
  `score-ssf-mutopia626`, sha256 ad02c5ba..., the same file as the studio's `sources/raw/mutopia-sousa-stars/`).
  The studio writes the repeats out as 212 bars, labelled 1-212 in notes.json (2,540 note heads). Source bars to
  unfolded labels: introduction 1-4; first strain twice, 5-20 (first ending) and 21-36 (second ending); second strain
  twice, 37-52 and 53-68 (second ending); trio 69-100. Then the breakstrain and the grandioso trio sit inside one
  repeat: 101-124 + 125-156 (first ending), then 157-180 + 181-212 (final ending, the closing chord on beat 2).
- **Plan** (labels): 1-4, 21-36, 53-68, 69-100, 101-124, 69-100, 157-180, 125-156, 1-4, 21-36, 53-68, 69-100,
  101-124, 181-212. That is 304 bars = 608 half-note beats, read as introduction, A, B, trio soft, breakstrain, trio
  with piccolo, breakstrain, trio full (grandioso); then introduction, A, B, trio soft, breakstrain, trio full. A and
  B use the second pass, which carries the second ending; the record plays those endings. Chroma at 19.02 s has
  A-flat beside G (the A-flat eighth into the second strain), and from 32.68 s a held E-flat (the second ending into
  the trio), not the first endings' B-flat/A-flat pickups.
- **Key.** Beat-level chroma against the score is best at transposition 0 in all 14 sections: the record sounds at
  written pitch (E-flat, trio A-flat). The keys in chapter.json are the written ones: E-flat from 0, A-flat from
  33.100 s, E-flat from 160.102 s, A-flat from 191.669 s.
- **Method.** Beat-level sync as for Maple Leaf Rag: 612 beats tracked (`beat_track`, start_bpm 136, tightness
  400), 0.4412 s apart, s.d. 14.5 ms. Score beat n = tracked beat 3 + n (first downbeat 1.358 s), with one
  correction. The first sync (plain `align.beat_sync`) fitted every section at zero beat shift, except the last
  breakstrain and the last trio, which fitted best one beat later (chroma 0.71 vs 0.50 and 0.78 vs 0.67). Matching the
  second pass against the first (the same music; rises of 60-400 Hz and 900-4000 Hz energy plus chroma,
  cross-correlation of 3-s windows every two bars) shows the second pass level with the grid through the second soft
  trio (lags within 0.04 s up to 216.5 s). It then falls behind: +0.09 s at 218.3 s, +0.28 s at the breakstrain's
  downbeat, and +0.40 to +0.46 s (one beat) from 221.6 s to the end. So the band stretches the last two bars of the
  second soft trio by one beat. Score beats from four beats into that breakstrain map to tracked beat 4 + n. The
  breakstrain's downbeat goes where it matches the first breakstrain's (220.241 s, correlation 0.75; the beat
  tracker had 219.963 s). The beats in between are interpolated. With this, the final A-flat lands on tracked beat
  610 (268.504 s; A-flat chroma from 268.48 s) and the closing chord on beat 611 (268.910 s, onset 268.91).
- **Checks.** Onset z-score at the mapped note onsets (the pilot's test): 1.13 at zero offset, -0.35 / -0.12 at
  minus/plus 1/8 beat, -0.45 / -0.34 at minus/plus 1/4 beat. At plus or minus half a beat it is +0.87 / +0.84, because
  the march's quarter-note accompaniment puts onsets there too. Chroma per section at beat shifts -2..+2: the best is
  0 in every section (e.g. introduction 0.77 vs 0.52-0.53 at one beat off, breakstrains 0.70-0.71 vs 0.44-0.50, last
  trio 0.78 vs 0.66-0.68). After the correction, the second pass against the first: median lag 0.012 s, largest
  0.093 s (44 windows).
- **Strain starts from the sync.** Matching the table above up to 191.669 s. Then the breakstrain starts at 220.241
  s (table: 219.963), the last trio at 241.371 s (table: 240.919) and the final chord at 268.910 s. The track's
  sections still use the table's 219.96 and 240.92. The third quiz target was moved to 220241 ms.
- **Not in the score:** the piccolo's decorated line in the second trio (82.93-110.93 s), which the piano edition
  does not print; the highlight follows the piano score's trio there.

## Spans used by the text (step 3 rewrite, 2026-11-24)

The `{{hear}}` buttons in text.md play 3-15 s spans. Their ends come from the tables above, from chapter.json, or
from the measurements below (same environment and tools as at the top of this file; nothing marked by ear). Span ends
are written to 0.01 s.

- **rec-ossman-folks.** Re-ran **beats** (start_bpm 85): 207 beats, median 0.7082 s, s.d. 32 ms, as before. **Phrase
  dips**: the deepest RMS minimum in 10-13.5 s is at 13.40 s (-38.0 dB against a local median of -27.9 dB), the end of
  the tune's opening phrase; others at 23.35 s (-40.6 / -29.5, just before the runs at 23.48) and 47.46 s (-37.1 /
  -29.3, just before variation 1 at 47.59). Tracked beats near the end of the first clip of variation 1: 60.128,
  60.848, 61.556 s. **Onsets** per second: 0.15-13.40 s 3.2; 47.6-61.6 s 8.2; 101.0-115.0 s 8.1.
  Spans: 0.15-13.40 (the opening phrase, plain); 47.59-60.85 (variation 1 start to tracked beat 60.848: 13.26 s, the
  same length as the opening phrase); 23.48-34.16 and 34.16-47.59 (run and plain-note transitions, table above);
  140.0-147.9 (ending section).
- **rec-georgia-sousa.** Re-ran **beats** (start_bpm 120): 307 beats, median 0.4992 s, s.d. 19.3 ms, as before; beat
  at 6.026 s (strain A, 6.03) and, sixteen beats (eight two-beat bars) later, 14.234 s. Span 6.03-14.23: the first half
  of strain A (subject to the +/- one beat parity caveat above). Span 1.95-6.03: the introduction (sections).
- **rec-sousa-ssf.** Downbeats from the beat-level sync (`course/work/american-roots/ssf/sync.json`, `measures`,
  recording bar: seconds): bar 11: 10.286; bar 29: 26.192; bar 45: 40.182; bar 53: 47.357; bar 65: 58.120; bar 78:
  70.020; bar 109: 96.839; bar 145: 128.360; bar 160: 141.642; bar 172: 152.230; bar 188: 166.325. Spans: 1.3-10.29
  (introduction and the first strain's first six bars); 4.96-19.11 (first strain); 26.19-40.18 (last eight bars of the
  second strain, first eight of the soft trio from 33.10); 33.10-47.36 (soft trio, first sixteen bars); 58.12-70.02
  (last four bars of the soft trio, first nine of the breakstrain from 61.86, high chords at 63.22); 82.93-96.84
  (trio with piccolo, first sixteen bars); 128.36-141.64 (last four bars of the breakstrain, first eleven of the full
  trio from 131.84); 152.23-166.33 (last nine bars of the full trio, the introduction again from 160.10, the first
  strain from 163.70). The whole-hearing button plays the file.
- **rec-sousa-ssf, revision (2026-11-24, after the fact-check).** New span 56.34-61.86: the soft trio's last six bars
  (recording bars 63-68; sync downbeats 56.343 and 61.858 s, the breakstrain's start). The synced piano score's left
  hand, read quarter by quarter from `sync.json` notes: bars 37-48 (33.10-43.78 s) go low note, chord, chord, low note
  (A-flat bars 37-42, B-flat bars 43-48); bars 51-52 and 63-67 (45.59-47.36 and 56.34-60.95 s) alternate strictly,
  low note on each half-note beat and a chord between; the rest mixes chords and lows. The span 33.10-47.36 is no
  longer used by the text, nor are 45.13-57.39 (Fisk) and 140.0-147.9 (Ossman).
- **rec-fisk.** Spans from the line starts above: 1.0-13.33 (first refrain line, "home" held 10.0-12.5); 22.56-33.61
  (refrain, first line); 45.13-57.39 (verse, first line); 97.76-112.28 ("I looked over Jordan", answered from
  104.88); 112.28-122.65 ("A band of angels", answered from 118.54).
- **Not usable:** a `beats` visual on stars-stripes. Its only downbeats in chapter.json are the three quiz targets
  (61.858, 110.933, 220.241 s), 49-109 s apart, so the visual's bar length would be wrong. Adding the sync's 304
  downbeats as a track `beats` list would fix that; the text does not need it, so the rewrite uses `form` instead.

## Explorer and tracks after the gate (2026-11-27)

The recording gate fails every period clip here; the owner's gate-ear page (2026-11-27; answers in handoff/plans/owner-gate-ear-answers.json). Kept as owner exceptions
(gate_exception in chapter.json, owner_heard 2026-11-27): alto horn (rec-brass 1-), cornet (rec-clarke 24-44), euphonium (rec-mantia 49-), piccolo (rec-woodwinds 1-), trombone
(rec-pryor 8-28), tuba (rec-brass 111-123) and the swing-low track (rec-fisk). Swapped on the owner's "not yet": clarinet
-> rec-jazz-clarinet-serolillo 0.2-13.0 s (Commons, CC BY 2.5, screened hiss none); snare -> rec-snare-rolls-macleod
0.5-12.75 s (Commons, CC BY 3.0, screened hiss none; the window stops before the closing rimshot at 13.0 s, which held
plain gain 4.3 LU short in the screen).

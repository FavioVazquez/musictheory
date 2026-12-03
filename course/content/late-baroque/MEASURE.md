# How the listening moments were measured (chapter 3)

Measured 2026-11-24 on the files downloaded by `fetch-assets.sh course/scripts/media/late-baroque.tsv`, with the course
environment, single-threaded and niced (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 10 uv run --project course
python -I ...`). The analysis scripts lived in the session's scratch directory and are not part of the repo; each step
is described here so it can be redone. Times in chapter.json are seconds in the raw file (no track has a `start`
offset, so the guide's clock is the file's clock).

**Parity notes.** Everything in the pilot's list applies here except one item: the explorer's **organ** has no real
excerpt. No public-domain (published before 1926) or CC0 recording of a pipe organ that could be identified with
confidence was found: the Internet Archive's 78 rpm search turned up Edouard Commette's Bach organ records, dated
"1925" in the metadata but most likely electrical Columbia recordings from later in the decade, and the Commons
organ files checked were either CC BY / CC BY-SA (not allowed for recordings) or had no stated performer, instrument
or release. The organ keeps its sample, range and role without a `real` clip.

## Tools used

1. **Render timing** (the fugue): onsets straight from the render's `notes.json` (`notes`: [id, onset ms, offset ms,
   MIDI, staff]; `measures`: [id, bar label, onset ms]).
2. **Beats.** `librosa.beat.beat_track` on the onset envelope (sr 22050, `hop_length=256`, `tightness=400`,
   `start_bpm` near the heard tempo), IBI checked for steadiness.
3. **Levels and bands.** STFT (n_fft 2048, hop 256) summed into total, low (< 250 Hz) and high (1.5-5 kHz) bands, in dB
   re. the file maximum, averaged over 0.25-1 s windows; jumps found as differences over a 2-s lag (threshold 7 dB
   total, 9 dB low band). Tutti against solo, the echo, and the brass and bass entries all show here.
4. **Onsets.** `onset_detect` (hop 128) inside a window around each jump, to place a moment on a note.
5. **Notes.** Constant-Q spectrum (12 bins per octave) per 0.25 s, the two strongest bins named; and `librosa.pyin` on
   a band-passed signal (C4-C6) for held sung notes of at least 0.9 s.
6. **Key regions.** Chroma (CQT) correlated with a template excerpt at all 12 transpositions (best shift reported).
7. **Scores used to read the measurements**: the Mutopia edition of BWV 847 (rendered) and the Mutopia edition of
   Vivaldi's "Spring" (no. 301, from Performers' Facsimiles), whose parts give the bar structure, the dynamics marks
   ("Piano", "Forte", "Tutti", "Solo") and the labels "Canto dè gl' Vcelli", "Scorrono i Fonti" and "Tuoni".

## Fugue in C minor, BWV 847 (render fugue-c-minor)

- **Input**: score-bwv847-mutopia (Mutopia no. 1941, `fuga2.ly`), copied to `course/work/late-baroque/src/fuga2-studio.ly`
  with three edits for the studio's LilyPond reader: (1) the layout macros `\halsup` etc. and the stem/tie/slur/dot
  direction commands, which the reader rejects (`\dotsUp is not supported`), were removed; (2) the two
  `\once \override MultiMeasureRest` lines were replaced by plain `R1` (the soprano's two bars of rest); (3) the right
  hand `<< \sopran \alt >>` became `<< \sopran \\ \alt >>`, so the two upper voices are separate voices on one staff
  (the reader had merged them: "two notes overlap in voice 1, bar 1"). `\staffup`/`\staffdown` were removed, so the
  alto stays on the upper staff in bars 12-15. **No pitch or duration changed**: the render's 770 notes contain every
  one of the 751 notes in Mutopia's own LilyPond-made MIDI file (`fuga2.mid`) at the same beat and pitch; the 19 extra
  entries are the second halves of tied notes, which `notes.json` lists separately.
- **Render**: `STUDIO=... bash course/scripts/render-score.sh course/work/late-baroque/src/fuga2-studio.ly late-baroque
  fugue-c-minor --reverb room --tempo-bpm 72 --instrument harpsichord`. One steady tempo: 31 bars of 3333 ms, last
  note off at 103.333 s. (Mutopia's own MIDI uses 76.)
- **Voices of bars 1-8** (scene 3's voices aid, track `voices` in chapter.json): `python3 -I scripts/fugue-voices.py 8`
  reads the soprano and alto from the Mutopia source's own voices (`sopran`, `alt`; relative mode, German names) and
  matches them note for note to the render's top staff: all 133 top-staff notes of bars 1-8 match (tied halves counted
  as notes, as `notes.json` lists them); the bass is the bottom staff (19 notes from 20.417 s). Entries: alto subject
  0.417-6.667 s, soprano answer 7.083-13.333 s, bass subject 20.417-26.667 s (bars 1-2, 3-4, 7-8).
- **Subject entries**, found by a pattern search over `notes.json`: a sixteenth, the sixteenth a semitone below, the
  first pitch again as an eighth, two eighths, then the same neighbour figure again (the subject's two turns). Every
  hit pair is one entry; a single figure without its continuation is an episode fragment.

  | Entry | Voice (staff, register) | Bar | Onset (ms) | First note | Key (from the notes) |
  |---|---|---|---|---|---|
  | 1 | alto (upper staff, middle) | 1, after an eighth rest | 417 | C5 | C minor |
  | 2 | soprano | 3 | 7083 | G5 (answer: G5 F#5 G5 C5) | G minor |
  | 3 | bass | 7 | 20417 | C4 | C minor |
  | 4 | soprano | 11 | 33750 | E♭5 | E-flat major |
  | 5 | alto | 15 | 47083 | G4 | G minor |
  | 6 | soprano | 20 | 63750 | C5 | C minor |
  | 7 | bass | 26, beat 3 | 85417 | C3 (an octave below entry 3) | C minor |
  | 8 | soprano | 29, beat 3 | 95417 | C5 | C minor |

  These are the quiz targets; tolerance 700 ms (a little over three sixteenths at this tempo).
- **Other moments**: countersubject in the alto from 6.667 s (bar 3: E♭4 C5 B4 A4 G4 F4 E♭4 D4 C4, then E♭5 D5 C5);
  episode bars 9-10 (26.667-33.333 s): the soprano's figure starts on G5 at 27.083 s and on F5 at 30.417 s while the
  bass runs down in sixteenths (bar 9: E♭3 C4 B3 A3 G3 F3 E♭3 D3 ...); rising sixteenth runs in both upper voices in
  bars 13-14 (40.0-46.667 s); falling sequence bars 22-23 (soprano figure on C5 at 70.417 s, B♭4 at 73.750 s); the
  bass's held C2+C3 from 95.000 s (bar 29, beat 3) to the end; the last chord at 101.667 s is G3 C4 E4 over C2/C3,
  C major.
- **Sections**: exposition 0-26.667 (bars 1-8), then entries and episodes at the bar lines above; the bass's last
  entry section starts at 85.0 s (bar 26, beat 3).

## Spring, first movement (rec-spring-modena, 214.01 s)

- Beats: 332 tracked, IBI 0.629 s (s.d. 21 ms, 95.7 per minute). The tracker locked on the off-beat eighths: the
  quarter-note beats are the midpoints of consecutive tracked beats (bar 1's downbeat at 0.965 s matches the onset at
  0.96 s after the eighth-note pickup at 0.61 s). Bar times from this grid match the level jumps to within 0.4 s up to
  bar 66 (163.99 s); later the performance slows and the grid runs about 1-2 s early, so the late moments use the
  level jumps and onsets directly.
- **Ritornello and echo**: total level -2 to -9 dB from 0.96 s (tutti), falling 18 dB at 6.9-8.2 s; the echo's pickup
  onset at 8.17 s (-19 dB), bar 4 on the grid at 8.50 s. The second phrase returns loud with the pickup at 15.65 s
  (+23 dB), its echo from 24.43 s (low band -20 dB). Chroma of 0.9-4.8 s and 7.9-14 s correlate at 0.94-0.95 at zero
  transposition (the same music). The score marks "Piano" on the pickups of bars 4 and 10.
- **Birds**: low band falls 16 dB at 33.24 s (no bass); notes B5 repeated with neighbours from 32.5 s, up to B6 at
  37 s; onsets 6.9 per second; the score's solo enters at bar 13 beat 3 = 32.33 s on the grid.
- **Ritornello returns** (quiz targets): pickup onsets at 68.45 s (+21 dB), 101.14 s (+19 dB; chroma best at -5
  semitones, B major, as in the score's bars 41-43), 138.24 s (+11 dB after a fall at 136.7 s; chroma best at -3, the
  relative minor, C-sharp minor in the score), 163.99 s (onset -2 dB; bar 66 on the grid exactly), 191.01 s (low band
  +20 dB at 190.45, total -2.4 dB at 191.0). Tolerance 1500 ms.
- **Streams**: level falls 18 dB at 75.96 s, onset 75.98 s; spectral centroid falls from ~2300 to ~1500 Hz (soft
  running notes); the score's "Scorrono i Fonti", bar 31 = 76.32 s on the grid.
- **Storm**: bass B3 held from 108.75 s, then A3 (115-116.5 s), i.e. the tremolo on one chord (score bar 44, "Tuoni",
  108.94 s on the grid; onset 108.61 s). Solo flashes: low band drops at 117.45, 120.99, 124.63, 127.33, 129.81 and
  132.21 s; at 117.25-118.5 s the strongest bins are B5/C6 and D#6/E6 (a fast rising run).
- **Birds again**: low band falls at 146.04 s (bar 59 = 146.07 s); solo onsets from 150.1 s.
- **Solo before the end**: onsets every 0.15 s at -14 dB from 175.84 s (the explorer's violin clip, 175.8-188.8 s:
  the soloist's sixteenths over the continuo; the score's violins rest here).
- **Final echo**: fall of 19 dB at 198.53 s, soft onsets from 199.48 s; last onsets 206-209 s; end of sound 212.9 s.

## Water Music, Alla hornpipe (rec-hornpipe-usmc, 228.66 s)

- Beats: 458 tracked, IBI 0.487 s (s.d. 14 ms): quarter notes; the dance moves in three half notes a bar (about 2.9 s).
- **Blocks** from the 1-s level table: tutti blocks have the low band at -6 to -10 dB and the strongest bins A2 and D3,
  the two timpani notes (15.5-21.9, 26.4-30, 40-43, 46-57.6 s and their repeats); blocks with the low band at -31 to
  -40 dB and a dark spectrum (centroid 820-880 Hz, high band -34 to -38 dB), notes D4-E5, are read as the horns alone
  (22.2-25.9, 44-45.5, 79-83, 88-89, 101-102, 189-192, 197-198, 210-211 s); blocks at -13 to -17 dB with centroid
  1500-1900 Hz are strings and oboes (1.0-15.3, 30-39 s ...).
- **Moments**: first onset 0.98 s; trumpets and drums from the onsets at 15.44-15.93 s (low band +10 dB); horns from
  22.24 s; trumpets again with the strong onset at 26.83 s.
- **Form**: chroma template 1.0-15.0 s matches at 58.5 s (0.93) and 167.7 s (0.86); template 40-57.5 s matches at
  97.5 s (0.91) and 206.3 s (0.92). So A = 1.0-57.6 s, A repeated 57.6-115 s, B 115.8-167.6 s (chroma F# B D at
  116 s: B minor; low band -20 to -30 dB, no timpani bins, no tutti block), A from the head 167.7-225.5 s (onset
  168.05 s). Last chord onset 223.61 s; sound ends about 225.5 s. Quiz targets 115830 and 168050 ms, tolerance 2 s.
- Uncertain: that the dark mid-register blocks are the horns (not bassoon and oboes) rests on register, spectrum and
  the hornpipe's well-known trumpet-and-horn exchange, not on a score of this performance.

## Hallelujah chorus, Edison 1916 (rec-hallelujah-1916, 222.16 s)

- Beats: 284 tracked, IBI 0.737 s (s.d. 21 ms). The level has a dip every ~1.5 s in the low band (disc rotation), so
  beats were not used for any cue.
- **Choir entry**: total level -11.4 dB at 8.0 s and -4.6 dB at 8.5 s; spectral centroid falls from ~4100 to ~3300
  Hz; the strongest bins settle on D5 from 9 s. Read as the choir's first "Hallelujah" after the orchestra's opening
  (sound starts at about 0.5-1.0 s).
- **Quiet passage**: mean total level -9.5 dB over 60-71 s, -13.7 dB over 72-87 s; the fall is at 71.5 s and the
  return at 87.5 s (-7.7 dB). The words are not measurable on this transfer: naming it "The kingdom of this world" rests
  on the chorus's form (its one quiet passage) and is marked as such in the cue.
- **King of Kings** (quiz targets): pyin held notes D5 135.30-139.04 s (three takes of the syllables), E5 141.04-145.54
  s, F#5 148.26-149.88 s, G5 154.27-158.01 s: four long soprano notes, each a step higher, as in the score. Tolerance
  1200 ms.
- **Last Hallelujah**: D5 held 211.49-219.87 s; sound ends 220.2 s.
- Not used: the trumpets and timpani of the score cannot be singled out on this acoustic transfer, so no cue claims
  to hear them.

## Explorer excerpts (real recordings)

| Instrument | File | Window (s) | Evidence |
|---|---|---|---|
| Violin | rec-spring-harrison | 177.55-190.55 | the soloist's running notes, on the Harrison file since the re-timing ("Spring, first movement: re-timed onto Harrison" below) |
| Cello | rec-bach-cello-chris | 0.5-16.4 | since 2026-11-27 (the 1912 Victor clip failed the hiss gate, -29.1 dB): the Prelude's opening, screened in work/quiet-discs/screen/SCREEN-EXPLORER.md (hiss none, pass) |
| Harpsichord | rec-landowska-1923 | 1.2-17.0 | first onset 1.22 s (-24 dB), then the Air in E major (E4 strongest from 5 s); the window chapter 2 uses |
| Oboe | rec-fantastique-soare | 1228.6-1240.0 | since 2026-11-27 (Victor clip -28.5 dB, fail): the clip chapter 6 ships, measured there (III, the distant oboe's answer; gate none) |
| Bassoon | rec-mendelssohn-tomescu | 808.5-822.0 | since 2026-11-27 (Victor clip -33.1 dB, fail): the clip chapter 6 ships, measured there (one bassoon holds on) |
| Flute | rec-vltava-musopen | 2.0-18.0 | since 2026-11-27 (Victor clip -34.4 dB, fail): the clip chapter 7 ships, measured there (high woodwind figures, no low band; -50.35 PASS) |
| Natural trumpet | rec-hornpipe-usmc | 15.4-30.0 | trumpets and timpani 15.4-21.9 s, horns 22.2-25.9 s, trumpets again from 26.8 s (modern instruments, label says so) |
| Timpani | rec-fantastique-soare | 2042.0-2062.0 | since 2026-11-27 (Victor clip -35.3 dB, fail): the clip chapter 6 ships, measured there (the end of III, the timpani's distant thunder) |
| Organ | none | | no PD/CC0 organ recording found (see the parity note at the top) |

## Demos and ensemble

- Demo "One voice or two" uses Bach's own notes, bars 1-4 of BWV 847 as rendered (alto bars 1-2, soprano bars 3-4,
  alto countersubject bars 3-4), checked note by note against `notes.json`.
- Demos "Loud and soft" and "Plain and ornamented" and the explorer's `ensemble.py` are written for the course.
  `python3 content/late-baroque/ensemble.py` prints each part's note count and range: all notes inside the RANGES
  given for each instrument, all within the 12 bars.

## Step 3 rewrite: clip ends (measured 2026-11-25)

The rewritten scenes needed clip ends that the sections, cues and quiz targets do not give. Same files, same
environment and tools as above (`beat_track` with `hop_length=256`, `tightness=400`; `onset_detect` with hop 128;
STFT band levels with n_fft 2048, hop 256). Every other time in text.md is a section, cue or quiz time from
chapter.json, a moment listed above, or a bar onset of the fugue render (`measures` in `notes.json`: bar 3 at 6667 ms,
bar 5 at 13333, bar 7 at 20000, bar 9 at 26667, bar 11 at 33333, bar 13 at 40000).

- **spring 15.3** (end of the clip 0.61-15.3, the opening phrase and its echo): onsets in 12-16 s at 14.05, 14.37,
  15.30, 15.65 and 15.99 s; total level in 0.5-s windows -16.2 dB re. the file maximum at 14.48 s, -9.6 dB at 14.98 s
  and -2.6 dB at 15.48 s. 15.30 s is the last onset before the loud pickup at 15.65 s, so the clip holds the whole
  echo and stops before the second loud phrase.
- **spring 46.09** (end of the birds clip 32.3-46.09): beat_track (start_bpm 95) gives 332 beats, IBI 0.627 s (s.d.
  21 ms), the same grid as above; tracked beats at 45.79 and 46.39 s, whose midpoint, 46.09 s, is the downbeat of bar
  19 by the rule above (bar 13 beat 3 falls at 32.33 s on the same grid, the solo's entry). Low band -30 to -34 dB
  through 33-47 s: still the birds passage, with no bass.
- **hornpipe 127.45** (end of the middle-part clip 115.83-127.45): beat_track (start_bpm 123) gives 458 beats, IBI
  0.488 s (s.d. 14 ms); 127.45 s is the 24th tracked beat (twelve half notes) after the beat at 115.69 s, the one
  nearest the middle part's first onset (115.83 s). Total level -11 to -17 dB and low band -19 to -24 dB in 1-s
  windows from 115 to 134 s: the soft middle part without drums throughout the clip.
- **hallelujah 16.8** (end of the clip 8.0-16.8, the choir's entry; now on the Messiah key work): mid band (250-4000 Hz) energy in 0.1-s windows,
  dB re. its maximum: -9 to -14 dB from 14.8 to 16.2 s, then -16 to -22 dB from 16.3 to 17.1 s (lowest, -22 dB, at
  16.8 s), back to -7 dB from 17.3 s. Read as a breath between the choir's phrases; the clip ends in it.
- **spring 120.75** (end of the storm clip 108.6-120.75, after the fact-check asked that the solo entry at 1:57 be
  heard): total and low-band (< 250 Hz) level in 0.25-s windows, dB re. the file maximum. The orchestra's tremolo runs
  at -7 to -9 dB total, -13 to -14 dB low, to 116.75 s; the first solo passage (no bass) from 117.25 to 118.5 s (low band
  -27 to -35 dB); the tutti is back from 118.75 s (-4 dB total, -8 dB low) to 120.5 s; the low band falls again from
  120.75 s (-20 dB, then -27 to -38 dB from 121.0 to 122.0 s: the second solo passage). The clip ends at 120.75 s, after
  the first solo answer and the tutti that follows it, just before the second solo.
- **Not used: the register of the ritornello's returns.** `pyin` (C4-C7) and the strongest constant-Q bins over the
  first seconds of each return (0.96, 68.45, 101.14, 138.24, 163.99, 191.01 s) locked onto the bass or inner parts and
  gave no consistent melody pitch, so the page does not say whether a return sounds higher or lower; it says only that
  the tune starts on a different note (the chroma shifts above: -5 semitones at 101.14 s, -3 and minor at 138.24 s) and
  that the last return, at 191.01 s, is in the opening key (cue).

## Hallelujah: modern recording (rec-hallelujah-korea-2019, 2026-11-25)

The guide's track `hallelujah` moves from the Edison disc of 1916 (rec-hallelujah-1916, 222.16 s) to a modern live
recording. Two candidates were mapped; only A is applied to chapter.json and text.md, pending the owner's choice:

- **A** (applied): The National Chorus of Korea, Seoul Arts Centre Concert Hall, 3 December 2019, CC BY 3.0
  (`work/quiet-discs/hallelujah-1916/commons-national-chorus-korea-2019.ogg`, 210.76 s, sha256 f58bc1e5...).
- **B** (map only): MIT Concert Choir, William C. Cutter, 20 May 2003, CC BY-SA 2.0
  (`work/quiet-discs/hallelujah-1916/commons-mit-concert-choir-2003.ogg`, 227.39 s, sha256 5e784d79...). Its sound
  ends at 220.2 s; 222-227 s is applause and room noise, so B would need `end` about 220.6.

Method. Same environment as above (`.venv/bin/python -I`, `OMP_NUM_THREADS=1`, `nice -n 10`), all three files loaded
mono at 22050 Hz; the 1916 disc median-filtered (5 samples) against its clicks. The scripts lived in the session's
scratch directory.

1. **Score.** Mutopia piece 459 (Hallelujah Chorus, typeset by Joshua Koo, public domain; its LilyPond voices and
   MIDI): 94 bars of 4/4. Landmarks used below, by bar and beat: choir entry 4.1; first unison "For the Lord God
   omnipotent reigneth" 12.1 (A B C# D in octaves); second, in the lower voices, 17.1 (D E F# G); sopranos' "For the
   Lord God" 22.1 (D5 E5 F#5 G5); "The kingdom of this world" 33.4 (soft); "the kingdom of our Lord" 37.4 (sopranos leap
   to F#5, then E5); "And He shall reign" 41.1 (basses alone); the sopranos' four high long notes on "King of Kings"
   D5 57.3, E5 60.3, F#5 63.3, G5 66.3, the G held to about 68.2; general pause 92.2; the last "Hallelujah" 92.4 to
   the end, the sopranos on D5 throughout.
2. **Chroma DTW.** Harmonic part (HPSS, n_fft 4096, hop 512, margin 2), `chroma_cqt` C3-C7 at 36 bins per octave,
   CENS (smoothing 41 frames), every 4th frame, `librosa.sequence.dtw` with cosine cost: 1916 -> A, 1916 -> B, A -> B,
   and the score's chroma (Mutopia MIDI, 0.5 s a beat) -> each recording. The direct path 1916 -> A and the path
   through B agree to within 1 s at old 30-50, 100-115, 135.3, 148.3-154.3 and 165-175 s (135.3 -> 123.8, 148.26 ->
   136.3, 154.27 -> 142.6), but differ by 2-15 s elsewhere: the disc's quiet passage folds into a vertical run of the
   path (old 74-84 s against A 74.8 s), and the repeated D major chords of the end confuse it. So DTW was only a first
   guide: every time below was measured on the audio itself.
3. **Measured on each recording.** Level in 0.1 s windows (STFT n_fft 2048, hop 256; total and 250-4000 Hz, dB re.
   the file maximum); `pyin` C4-C6 (hop 256) for the sopranos' held notes; constant-Q top notes in 0.5 s windows
   (C2-C7) for the unisons, the F#5 leap and the bass entry.

**Does the 1916 disc cut bars?** No sign of it. Every landmark above is present on it, in order, and the time between
landmarks is never shorter on the 1916 disc than on A, except bars 4-12 (16.9 s against 18.2 s, a tempo difference:
bars 4-8 and 8-12 shrink in the same proportion, 8.6/9.2 s and 8.3/9.0 s, where a missing bar would shorten one
half by a quarter). A cut would make a span shorter; the 1916 disc is instead slower in two places: "The kingdom of
this world" (bars 33.4-37.4: 16.1 s against A 11.2 s and B 11.5 s) and the fugue that follows (bars 37.4-57.3: 47.7
s against 41.9 and 45.3 s). Bars 57.3-66.3 take 19.0 s on the disc, 18.9 s on A and 20.2 s on B; bars 66.3-92.2
take 54.2, 54.5 and 57.3 s.

**A correction for the 1916 guide.** Its cue at 87.5 s said the loud return was "And He shall reign". The constant-Q
top notes there are F#5 then E5 (87.5-88.5 s), the sopranos' leap at bar 37.4, "the kingdom of our Lord"; the
basses' "And He shall reign" (bar 41) comes about 95 s on the disc. On A the cue names both.

Landmarks on A (seconds in the file):

- **Orchestra**: sound from 0.3 s (level -49 dB at 0.2 s, -25 at 0.3, -15 at 0.4).
- **Choir entry** (bar 4): level -32 dB at 7.1 s (the orchestra's rest), -18 at 7.2, -9 at 7.3. Mean level 1.0-7.1
  s -22.0 dB, 7.3-16.0 s -13.6 dB: about 8 dB up (power mean 8.9 dB).
- **First unison** (bar 12): constant-Q A4 from -22 dB at 25.0 s to -9 dB at 25.5 s, with A2, A3 and A5 beside it;
  then B (26.5), C# (27.0), D (27.5-29.0), C# (29.5), B (30.0-30.5), A (31.0). Second unison (bar 17): pyin D4 36.46,
  E4 37.57, F#4 38.08, G4 39.20 s. Sopranos' "For the Lord God" (bar 22): D5 47.83, E5 48.43, F#5 48.96, G5 50.17 s.
- **End of the first clip** (key work, 6.7-16.2 s): a breath, 250-4000 Hz level -15 to -21 dB from 15.8 to 16.3 s
  (lowest at 16.2), then E5 from 16.4 s (bar 8, the phrase in A major). The clip starts 0.5 s before the choir.
- **"The kingdom of this world"** (bar 33.4): 250-4000 Hz level -5.5 dB at 70.5 s, -10.2 at 70.6, -14.4 at 70.8; the
  fall is at 70.6 s. Mean level 59.5-70.5 s -10.2 dB, 71.6-81.3 s -17.0 dB: about 7 dB down (power mean 7.1 dB),
  for 11.2 s.
- **"The kingdom of our Lord"** (bar 37.4): level -28 dB at 81.6 s, -12 at 81.8, -3 at 81.9; constant-Q top note F#5
  at 82.0 s, E5 at 82.5 s. Mean 82-89 s -6.9 dB.
- **"And He shall reign"** (bar 41): the cadence chord at 89.0 s (D3 -4 dB), then the texture thins (89.5-95 s: constant-Q
  top notes -24 to -36 dB) over the basses' line, F#2 at 90.5 s, D2 at 91.5, G2 at 92.0, E2 at 93.0.
- **"King of Kings"**, the sopranos' four long notes (quiz targets): pyin D5 from 123.70 s (held to 126.83), E5 from
  130.00 (after D5 to 129.88), F#5 from 136.34 (after E5 to 136.17), G5 from 142.63 (after F#5 to 142.52). Steps of
  6.30, 6.34 and 6.29 s: three bars each, as in the score. Before them the sopranos hold A4 (117.39-119.39 s), the
  lower "King of Kings" of bars 52-56, which the guide does not count. Tolerance stays 1200 ms.
- **End of the held G** (section D's end, the end of the second clip): level dip -8 to -11 dB at 146.3-146.6 s
  between the G and the next phrase (on the 1916 disc the G was held 3.74 s, 154.27-158.01; on A 142.63 + 3.74 =
  146.37).
- **First clip on the long notes** (scene and Meanwhile card, 123.7-138 s): from the D5 to 1.66 s after the F#5
  starts, as the 1916 clip ended 1.62 s after its F#5; 14.3 s. **Second clip** (133.6-146.4 s): from 2.7 s before the
  F#5, inside the held E5, as on the disc (145.54 s, 2.72 s before 148.26), to the end of the G; 12.8 s.
- **General pause** (bar 92.2): level below -40 dB from 198.0 to 199.2 s (-12 dB at 197.0, falling); the final
  "Hallelujah" starts at 199.3 s (-13 dB, -4 at 199.4); its second syllable at 200.4 s (a step from -8 to -2 dB); "-jah" at 205.7 s (after a
  dip to -11 dB at 205.6). Constant-Q top note D5 from 200.5 to 207.5 s. The chord ends at 210.0-210.1 s (-4 dB, then
  -8, -10, -15 at 210.4) and the file at 210.76 s.
- On the 1916 disc the last cue (211.5 s) sat on the second syllable of the final "Hallelujah" (pause 208.5-210.0 s,
  word from 210.1 s, D5 from 211.49). On A it moves to the start of the word, 199.3 s, after the silence, so the
  cue's "After two seconds of silence" is heard; the strict map of 211.5 is 200.4.

Landmarks on B, measured the same way: sound from 0.5 s; choir 8.0 s (250-4000 Hz level -23 dB at 7.9, -17 at 8.0, -12 at 8.3;
mean 1.0-7.9 s -26.0 dB, 8.0-16.8 s -17.4 dB, about 9 dB up); breath 16.9-17.5 s (lowest -26 dB at 17.2), next
phrase 17.6 s; soft from 75.5 s (-12 dB at 75.5, -20 at 75.8; mean 64.5-75.5 s -14.6 dB, 75.8-86.8 s -19.8 dB, about
5 dB down, for 11.5 s); loud again at 87.0 s (-21 dB at 86.8, -8.5 at 87.0); pyin D5 132.26, E5 138.99, F#5 145.79,
G5 152.49 s (steps 6.73, 6.80, 6.70 s); dip after the held G at 156.6-156.7 s; general pause 209.8-210.9 s (below
-35 dB at 210.7-210.9), final "Hallelujah" from 211.0 s; the chord fades from 219.5 s (-12 dB) to -33 dB at 220.2.
On B the first clip, kept at 1.62 s after the F#5, would last 15.1 s, so it ends 1.4 s after it (147.2 s, 14.9 s).

Every time used, old -> A -> B (seconds; mm:ss in the text rounded to the nearest second):

| Where | What | 1916 | A (Korea 2019) | B (MIT 2003) |
|---|---|---|---|---|
| section i t0, cue | start, "Before you play" | 0.0 | 0.0 | 0.0 |
| cue | the orchestra alone | 1.0 | 1.0 | 1.0 |
| key work clip t0 | before the choir | 8.0 | 6.7 | 7.6 |
| section i t1 / A t0, cue | choir entry, bar 4 | 8.4 | 7.2 | 8.0 |
| key work clip t1 | breath before bar 8 | 16.8 | 16.2 | 17.2 |
| section A t1 / B t0, cue | soft, bar 33.4 | 71.5 | 70.6 | 75.5 |
| section B t1 / C t0, cue | loud, bar 37.4 | 87.5 | 81.8 | 87.0 |
| cue text | "And He shall reign", bar 41 | (about 95) | 89.0 (1:29) | (not measured) |
| section C t1 / D t0, cue, quiz 1, scene and Meanwhile clip t0, wave mark 1 | D5, bar 57.3 | 135.3 (2:15) | 123.7 (2:04) | 132.3 (2:12) |
| cue, quiz 2, wave mark 2 | E5, bar 60.3 | 141.0 / 141.04 (2:21) | 130.0 (2:10) | 139.0 (2:19) |
| second clip t0 | inside the held E5 | 145.54 | 133.6 | 143.1 |
| quiz 3, wave mark 3, cue text | F#5, bar 63.3 | 148.26 (2:28) | 136.34 (2:16) | 145.8 (2:26) |
| scene and Meanwhile clip t1 | after the F#5 starts | 149.88 | 138.0 | 147.2 |
| quiz 4, cue text, ask and choose answers | G5, bar 66.3 | 154.27 (2:34) | 142.63 (2:23) | 152.5 (2:32) |
| section D t1 / A t0, second clip t1 | end of the held G | 158.0 / 158.01 | 146.4 | 156.6 |
| cue | the last "Hallelujah" | 211.5 | 199.3 (map 200.4) | 211.0 |
| cue text | end of the last chord | 220.2 (3:40) | 210.1 (3:30) | 219.6 (3:40) |
| section A t1 | end of file | 222.2 | 210.76 | 227.39 (use `end` 220.6) |

Spans on A: 6.7-16.2 (9.5 s), 123.7-138 (14.3 s), 133.6-146.4 (12.8 s). On B: 7.6-17.2 (9.6 s), 132.3-147.2 (14.9
s), 143.1-156.6 (13.5 s).

- Not used: the recordings' trumpets and timpani were not singled out, and the orchestra's opening is named only as
  the orchestra.
- Uncertain: the A4 "King of Kings" of bars 52-56 is sung before the four long notes the guide counts; the cue's "the
  sopranos hold one high note on 'King of Kings'" is true of the D5 but it is not the first time the words are sung.

## Spring, first movement: re-timed onto Harrison (rec-spring-harrison, measured 2026-11-26)

File: `rec-spring-harrison` (the Commons original) (215.28 s; John
Harrison with the Wichita State University Chamber Players, live 2000). Every old time below is from
`content/late-baroque/MEASURE.md` ("Spring, first movement" and "Step 3 rewrite: clip ends") and from chapter.json /
text.md; the new time is placed on the same note of the new audio. Measured by a subagent for the course lane.

### How

Same tools and parameters as MEASURE.md, run on both files with the same code (course venv, single-threaded, niced;
scripts in this folder):

- `retime_feat.py`: sr 22050 mono; STFT n_fft 2048, hop 256, summed into total, low (< 250 Hz) and high (1.5-5 kHz)
  bands; `onset_detect` hop 128; `beat_track` (hop 256, tightness 400, start_bpm 95); `chroma_cqt`. The Modena run
  reproduces MEASURE.md: 332 beats, IBI 0.629 s (s.d. 21 ms), onsets 14.06, 14.37, 15.30, 15.65, 16.00 s. Harrison:
  332 beats, IBI 0.625 s (s.d. 26 ms), 750 onsets.
- `retime_q.py`: levels in 0.1/0.25/0.5/1-s windows, onsets with the level after them, beats, 2-s-lag jumps, chroma
  shifts. Levels are dB re. the band's loudest sliding window of the same length. On Modena this reads about 1.3 dB
  below MEASURE.md's absolute numbers (-17.5/-10.9/-3.9 dB where it has -16.2/-9.6/-2.6 at 14.48/14.98/15.48 s), but
  the jumps come out the same. So compare dB values only inside this file.
- `retime_notes.py` / `retime_bin.py`: the two strongest 12-per-octave CQT bins per window; one bin's level.
- `retime_dtw.py` (CQT chroma + onset strength, hop 256, cosine DTW) and `retime_slide.py` (a 3-4 s chroma template
  slid over the other file): starting points only. Each moment was then placed on an onset or level jump by reading
  the note sequence of both files side by side (`retime_cmp.sh`).
- `retime_numbers.py` (writes `retime/numbers.json`) and `retime_pulse.py`: the numbers the text states, on both
  files with the same code.

### A finding about the old times: most are one note after the pickup

The CQT note sequence shows that several old times MEASURE.md calls "pickup onsets" are the note *after* the pickup.
Opening: Modena onsets 0.25 s (E5 with B4, the pickup), 0.61 s (G#5, the first melody note), 0.96 s (G#5 again).
The same holds at the echo (7.84 pickup, 8.17), the echo of phrase B (24.11, 24.43) and the returns (68.09/68.45,
100.80/101.14, 137.93/138.24, 163.64/163.99). Two are true pickups: 15.30 (phrase B; MEASURE.md calls 15.65 the
pickup) and 191.01 (the last return, E5 with B5). The map in `retime.json` keeps **the same note** as the old time,
so clips and cues sound the same as before. The new pickup onsets are listed separately, for clips that should start
on the pickup.

### Moments (old > new, with evidence on the new file)

- **Opening** (clip start 0.61, wave mark 0.96 "first time", cue 0.96): pickup onset 0.75 s (E4, -18 dB after 0.75 s of
  near-silence at -45 dB); first G#5 onset **1.13 s** (old 0.61; DTW 1.13); second G#5 onset **1.50 s** (old 0.96;
  DTW 1.47). Eighth-note onsets 0.75, 1.13, 1.50, 1.81, 2.12, 2.44 against Modena's 0.25, 0.61, 0.96, 1.27, 1.60,
  1.90. Chroma of the opening and of the echo correlate at 0.995 at zero shift (Modena 0.993).
- **Echo** (clip end and wave mark 8.17 "second time", cue 8.2): the tutti's dominant chord (F#4, then B4 at 8.11-8.32 s,
  a short accent of -8.8 dB in the 0.1-s window at 8.20), level down to -24 dB by 8.40 s; the echo's pickup E4 at
  8.51 s (-27 dB), its first G#5 at **8.84 s** (old 8.17; DTW 8.79). Cue 8.2 > **8.85**.
- **Phrase B, loud** (clip boundary 15.3, spoken "0:16"): the echo's last onset 15.10 s, then a breath (15.50-15.90 s,
  -21 to -30 dB in 0.25-s windows), the loud pickup at **16.05 s** (old 15.30; the old 15.30 template slid over
  Harrison peaks at 16.06, r 0.92), its next note at 16.37 s (old 15.65; level -2.2 dB at 16.50).
- **Echo of phrase B** (clip end 24.43, spoken "0:24"): the tutti's last notes to 24.4 s, a breath (24.75 s, -27 dB),
  the echo's pickup at 25.04 s (-27.5 dB; old 24.11), its next note at **25.39 s** (old 24.43; DTW 25.38). Phrase B
  pickup to echo pickup is 8.99 s, 14 beats at 0.642 s (Modena 8.78 s, 14 at 0.627).
- **Birds** (section, cue and clip start 32.3): the echo's cadence chord (E4/E5) at 33.19-33.26 s (old 31.96); the
  B5 bin rises from -16 dB at 33.32 to -6 dB at 33.42 s (Modena: -13 dB at 32.32, -7 dB at 32.37), so **33.40 s**
  (DTW 33.41). Low band falls from -14 dB (33.5) to -28 dB (33.9) and -35 dB (34.2): the bass drops out. Then B5
  repeated with C6 (trill), up to B6 at 38.1 s (old 37).
- **Birds clip end** (46.09, a C#6 onset after E6 and D#6 in the falling figure): Modena E6 45.79, D#6 45.95,
  C#6 46.09; Harrison E6 47.47, D#6 47.66, **C#6 47.80 s** (DTW 47.80). Low band -39 to -41 dB throughout 45-49 s:
  still the birds, no bass.
- **First return** (section, cue, quiz 68.45, clip start): level jump from -43 dB (70.2-70.3 s, nearly silent) to the
  pickup onset at 70.47 s (E5/E4; old 68.09; old 68.09 template peaks at 70.47, r 0.914), next note **70.83 s**
  (old 68.45; -2.9 dB, +38 dB on the minimum of the 2 s before; DTW 70.82).
- **Streams** (section, cue, clip end 76): Modena E5 onset 75.98, then G#4-A4-B4 from 76.15; Harrison E5 onset
  **78.44 s** after a dip to -24 dB at 78.34, then G#4 78.76, A4 78.97, B4 79.07 (DTW 78.43). Centroid, median: 2070 Hz
  in the return before, 1450 Hz in the streams (Modena 2146 > 1649).
- **Second return, B major** (section, cue, quiz 101.14, clip start, spoken "1:41"): pickup B4 at 103.20 s (old
  100.80; -1.7 dB, +29 dB on the 2-s minimum), F#5 onset **103.57 s** (old 101.14; DTW 103.59).
- **Storm** (section, cue, clip start 108.6): Modena F#3 bass from 107.97, tremolo onset 108.61; Harrison F#3 onset
  110.47, tremolo onset **111.08 s** (doublet 111.08/111.12; DTW 111.05), B4 repeated from 111.04 s.
- **Solo answer, "From 1:57"** (old 117.17-118.75): Harrison's first solo passage from **119.10 s** (onset; the low
  band falls from -13 dB at 119.0 to -28 dB at 119.3 and stays at -28 to -40 dB to 120.3), the same G#5-B5-E6 rising
  figure (Modena G#5 117.10, B5 117.31; Harrison G#5 119.11, B5 119.21). The tutti is back from 120.46 s.
- **Storm clip end** (120.75: after the first solo answer and the tutti, before the second solo): Modena tutti A#3
  chord 120.11-120.64, second solo C#6 onset 120.73; Harrison tutti A#3/A#4 chord 121.71-122.55, the second solo's
  first onset (C#7) **122.60 s** (low band -29 dB at 122.7, -38 to -40 dB at 123.0-123.5). The tutti before it is
  121.7-122.55 s.
- **Third return, C-sharp minor** (section, cue, quiz 138.24, clip start, spoken "2:18"): fall to -14.5 dB at 137.75,
  pickup G#4 at 138.08 s (old 137.93), next note C#5 **138.43 s** (old 138.24; -8.3 dB, +16 dB on the 2-s minimum;
  DTW 138.45).
- **Birds again** (section and clip end 146.07): the cadence chord C#4 onset 146.04 s (Modena 146.03), the low band
  falling from -17 dB (146.0) to -33 dB (146.65), G#5 birds from 146.54 s (Modena 146.34). **146.15 s**: on the chord,
  before the birds, as 146.07 is in Modena.
- **"The birds sing again from 2:31"**: this is not a boundary in either file. The birds start at 2:26 in both. The
  Modena solo onsets from 150.10 (C6), and the burst of onsets at 150.59-150.88 s, appear in Harrison at 150.43 (C6) and
  about 151.0 s. 2:31 still holds as well as it did.
- **Fourth return** (quiz 163.99, section, spoken "2:44"): Harrison is quiet before it (-22.7 dB at 163.8); pickup
  G#5 onset 164.45 s (old 163.64; the old 163.64 template peaks at 164.51, r 0.82), next onset **164.84 s** (old
  163.99; the onset doublet 164.29/164.33 in Modena falls at 165.19/165.23 in Harrison, 0.86-0.90 s later throughout).
- **Solo** (section 175.8, violin clip 175.8-188.8): the fourth ritornello ends on a held B4 (176.80-177.43 s, onsets
  176.52 and 177.20); the solo's first onset is **177.57 s** (D#5; Modena's first solo onset 175.84). Chroma templates
  of Modena 174.5-188 slid over Harrison all land 1.9-2.0 s later (r 0.62-0.83). End: Modena's 188.8 is on a continuo
  E3 (188.70-188.81); Harrison's E3 is at 190.44-190.64, so **190.55 s**.
- **Last return** (section and cue 191.0, quiz 191.01, spoken "3:11"): Modena 191.01 is the pickup (E5/B5, the
  tutti's onset). Templates of Modena 190.63/191.01/191.39 land at 192.20/192.54/192.86 in Harrison. The tutti onset
  is **192.62 s** (-6.0 dB, +13 dB on the 2-s minimum; low band -24 to -11 dB; DTW 192.61). Before it, Harrison's
  continuo E3 at 191.48 s (low band -8.8 dB) and the soloist's G#5-A5 trill (192.0-192.56) correspond to Modena's
  continuo E3s and F#4 trill at 189.8-190.9.
- **Final echo** (spoken "3:19"): the last loud chord (E major, G#4/E5) onset 199.62 s (Modena 198.51), decaying to
  -36 dB at 200.45; the soft echo's first onset (E5, then E4/D#4) **200.55 s** (Modena 199.48). Last onsets to 208.18
  s; sound below -40 dB from 212.0 s; no applause. The file ends at 215.28 s.

### Numbers (`retime/numbers.json`, `retime_pulse.py`; same code on both files)

| Claim | Modena | Harrison |
|---|---|---|
| Echo: step into the echo (0.25-s total level, at the echo pickup to 1 s after, minus 2 s before) | 17.6 dB | **15.6 dB** (window 8.56 s) |
| Echo: phrase medians (tutti / echo) | -5.7 / -18.7 (13.0) | -9.3 / -17.0 (7.7) |
| Echo of phrase B, step | 17.7 dB | 14.5 dB |
| Final echo, step | 19.0 dB | **17.4 dB** (window 200.60 s) |
| Final echo, phrase medians | -5.5 / -18.3 (12.8) | -9.3 / -19.0 (9.7) |
| Return at 1:41/1:44, chroma shift against phrase B (and opening) | -5, r 0.922 (-5, 0.935) | **-5, r 0.990** (-5, 0.976); profile B major 0.885 |
| Return at 2:18, shift | -3, r 0.927 (-3, 0.903) | **-3, r 0.946** (-3, 0.926); profile **C# minor** 0.824 |
| Returns 1 and 5 (opening key) | 0, r 0.996 / 0.996 | 0, r 0.997 / 0.998 |
| Return 4 ("finds its way home") | +2, r 0.726 | +2, r 0.735 (same as Modena) |
| Cellos, one low note on every beat: strongest CQT bin C2-B3 per 0.25 s, opening phrase | E3 11, E2 9 of 27 | **E3 22 of 28** |
| Low-band (< 250 Hz) onset envelope, autocorrelation peak | 0.627 s = beat IBI 0.627 | **0.639 s = beat IBI 0.639** |
| Birds: low band (median) / before | -30.9 / -18.9 dB | -39.4 / -19.0 dB (bass gone) |
| First solo answer: total / low; storm tutti total / low | -11.1 / -25.3; -6.6 / -7.1 | -17.9 / -30.3; -7.5 / -11.6 |
| Streams vs. the return before: total / high band / centroid | -5.3 > -18.6 / -4.6 > -24.7 / 2146 > 1649 Hz | -7.3 > -13.7 / -8.7 > -21.8 / 2070 > 1450 Hz |
| Tuning, `estimate_tuning` (whole file / first 60 s) | +7 / +7 cents | **+7 / +6 cents** (A about 441.6 Hz) |
| Violin clip: onsets, median IOI, IOIs 0.10-0.20 s | 175.8-188.8: 49, 0.163 s, 58% | **177.55-190.55: 63, 0.157 s, 61%** |

Violin clip gate on 177.55-190.55 (encode_excerpt + check-gate measure, as in measure_spring.py): -23.0 LUFS, -8.0 dBTP,
hiss -120 dB, PASS (cut in `cuts/harrison-violin-177.55.mp3`).

### Flags (text claims that change or that the audio cannot settle)

1. "the level drops by about 18 decibels in one step": Harrison's echo drops **15.6 dB** by the same step measure
   (Modena 17.6). It is still one step: the tutti ends 7.8-8.4 s and the level is at the echo's -22 to -24 dB by
   8.4 s. Suggest "about 15 decibels". Between the phrase medians it is only 7.7 dB (Modena 13.0): Harrison's
   tutti varies more and his echo is less soft.
2. The wave aid's answer ("Just before 0:08 the waveform shrinks ... at 0:08 the same phrase starts again"): this
   becomes 0:09. The shrink is at 8.0-8.4 s, with one short accent at 8.20 s that shows as a spike just before it.
3. Streams, "Soft, murmuring": the total level falls only 6.4 dB (Modena 13.3). The high band falls 13.1 dB and the
   centroid drops 2070 > 1450 Hz, so the passage is darker and somewhat softer, not clearly soft. Suggest "softer".
4. Most old times are the note after the pickup (see the finding above). If the lane wants clips and returns to begin
   on the pickup, use `pickups`. Two spoken times then read differently: 1:43 instead of 1:44, and 2:44 instead of
   2:45.
5. "the solo violin, with two violins of the orchestra" (birds) and "the solo violin answers alone" (1:59): the
   audio cannot count players. Nothing contradicts them: the bass is absent in both (birds low band -39 dB; solo
   answer -30 dB, 19 dB under the storm tutti), and the first solo answer is a single high rising figure at -18 dB.
   A multi-peak test was tried and dropped: it marks the solo answer as "several lines" in every window, so it cannot
   tell one player from three.
6. "the birds sing again from 2:31": the birds start at 2:26 (146.15 s), as in Modena (146.07). 2:31 is kept, but
   "from 2:26" would match the section.
7. "B major", "C-sharp minor", "the cellos repeat one low note on every beat", "the last one ... is in the opening
   key": all hold (table).
8. Live performance: breaths before phrase B (15.5-15.9 s), before its echo (24.6-25.0 s) and a near-silence before
   the first return (70.2-70.4 s, -43 dB). The returns are more obvious than in Modena. There is 0.75 s of silence
   before the first note.

## Spring echo: the phrase against its echo, on the shipped file (measured 2026-11-26)

File: the built `late-baroque/media/spring.mp3` of the committed build of b0c49a9 (sha256 31541bee4a00d808...), the
audio a reader hears. The spans are those the page points at: the phrase 1.13-8.84 s and its echo 8.84-16.05 s (the clip
1.13-16.05 and the wave aid's marks). Each span was cut with ffmpeg to mono 48 kHz, then measured with course.loud.loudness
(BS.1770 integrated loudness) and as mean level (dBFS).
- Phrase: -20.8 LUFS, -21.4 dBFS. Echo: -29.0 LUFS, -29.5 dBFS. Drop: 8.2 LU integrated, 8.1 dB mean level.
- Without the edges (1.5-8.2 s against 9.2-15.5 s): 8.2 LU, 8.0 dB.
- The cue says "about 8 decibels in one step". The earlier "about 15" (15.6 dB) measured the step right at the drop in
  0.25-1 s windows, not the phrase against its echo; design's 1 s windows gave 12.8 dB. The page's claim compares the
  two phrases, so it uses this measure.

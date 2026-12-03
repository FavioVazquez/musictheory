# How the listening moments were measured (chapter 4)

Measured 2026-11-24 on the files downloaded by `course/scripts/fetch-assets.sh course/scripts/media/classical-style.tsv`
(sha256 prefixes below), with the course environment, single-threaded and niced (`OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1 nice -n 10 uv run --project course python -I ...`). The analysis scripts lived in the session's
scratch directory and are not part of the repo; each step is described here so it can be redone. Times in
chapter.json are seconds in the raw file (for the render: in `audio-0.ogg`); cue texts quote the time the listener
sees, i.e. minus the track's `start` (only the Surprise track has a nonzero start, 383.5 s).

**Parity notes (owner's checklist).** Four guided tracks (one render, three recordings), three demos (four since the step 3 rewrite, 2026-11-25: the crescendo pair), an eleven-instrument
explorer, four turning points, two deeper items, seven key works, two bridges, 24 meanwhile items (18 with images),
15 glossary terms, an 11-event era line (largest gap 6 years = 12% of the 50-year span). Tap quizzes on three of the
four tracks; "Là ci darem la mano" has none, because its landmarks (entries of two voices) are not exact enough on an
acoustic record to score taps fairly. Every explorer instrument has a real public-domain excerpt except the
**fortepiano**: no recording of a fortepiano published before 1926, or released as CC0 / Public Domain Mark, was
found (searched: Wikimedia Commons "fortepiano", Musopen file pages on Commons, the National Jukebox; the Musopen
Mozart piano sonatas on Commons are played on a modern piano). The natural horn and natural trumpet excerpts are
played on modern valved instruments, and their cards say so.

## Tools used

1. **Render timing.** For the render, `notes.json` (`measures`: [id, bar label, onset ms]; `notes`: [id, on ms, off ms,
   MIDI, staff]). One steady tempo, so bar *n* starts at (*n* - 1) x 12/7 s = (*n* - 1) x 1.7143 s.
2. **Key.** Krumhansl-Schmuckler correlation of mean `chroma_cqt` over 4 s or 10 s windows.
3. **Level.** RMS in dB (hop 128-512), and band energies (40-250, 250-1000, 1000-5000 Hz, STFT 2048) per 0.5-1 s.
4. **Onsets at changes.** For each landmark, the largest 0.15 s rise (or fall) of RMS in a small window, with
   `onset_detect` (hop 128) near it; the cue time is the onset.
5. **Returns of a passage.** Chroma cross-correlation: an 8 s (or 4-6 s) reference window slid over a search window;
   the best offset and its mean cosine similarity are given.
6. **Beats.** `librosa.beat.beat_track` on the onset envelope (hop 256, `tightness=400`), IBI checked; for the duet,
   autocorrelation of a click-robust envelope (HPSS harmonic part, log-mel 150-4000 Hz, median over bands).
7. **Pitch.** `librosa.pyin` with band-limited onsets (hop 128), note name per onset.
8. **Visual check.** CQT spectrograms (12 bins per octave, C2-C8, hop 256) with RMS, drawn for every passage named in a
   cue and read by eye.

## Eine kleine Nachtmusik, I (render `work/classical-style/ekn-allegro`)

- **Input.** score-mozart-ekn1 = Mutopia no. 900, LilyPond files zipped (sha256 08ddcef1...). The four part files use
  custom functions (`\ifemidi`, `\namedStaff`, `\iftop`) that the studio reader does not know, so a script joined them
  into one plain file, `course/work/classical-style/src/ekn-mvt1.ly`, with these edits and no note changed:
  - `\ifemidi {printed} {played}` keeps the played branch (trills written out as 32nd notes), as LilyPond's MIDI does;
  - `\repeat tremolo` becomes `\repeat unfold` (the same repeated 16th notes as played);
  - the per-part `\book` blocks and `\endcresc`, `markFormatter` and `expand-limit` lines removed;
  - bar 24, violin 1: `<< { d8~ d } { fis,_( e_) } >>` written as `<d fis,>8~ <d e,>8` (same pitches), and the next
    chord `<d' e,>` as `<d e,>` so that `\relative` keeps the same octave;
  - bar 75, violin 1: the played branch after `\ifemidi { fis,4.\trill( }` written `g,32` (LilyPond reads the played
    branch after the printed one, so its first note followed `fis,`; without the comma the recapitulation came out an
    octave too high, which this caught).
- **Check against the edition.** The render's pitch sequence per staff was aligned (difflib) with the edition's own
  MIDI file (eine-kleine-nachtmusik-mvt1.mid, LilyPond's output): viola and cello identical (ratio 1.000), violins
  0.963 and 0.986, the differences only reorderings of simultaneous notes and grace notes; no replacement differs by
  an octave.
- **Render.** `STUDIO=.../eloquent-bassi-59ce24/studio bash course/scripts/render-score.sh
  course/work/classical-style/src/ekn-mvt1.ly classical-style ekn-allegro --reverb room --tempo-bpm 140`. 192 bars
  (the exposition repeat written out: rendered bars 56-110 = score bars 1-55; rendered bar = score bar + 55 from bar
  111), 5,422 notes, audio-0.ogg 334.2 s (sha256 33025d2d...), last note ends 328.7 s. The render plays every note at
  one velocity: RMS per bar stays within -19 to -26 dB with no rise across the crescendo of bars 20-21 (-24.1, -24.4
  dB), so no cue claims a change of loudness in the render.
- **Times** (bar label -> onset, from `measures`), read against the first-violin and cello notes per bar:
  - bar 1, 0.000: unison G-major arpeggio (G5 D5 G5 B5 D6 over G3 D3 G3 B3 D4); bar 3, 3.429: C6 A5 C6 A5 over C4
    A3 (the D7 chord), bar 4 ends on D.
  - bar 5, 6.857: violin 1 D4-B4-G5, G5 B5 A5 G5 with turns (32nds); cello G3 repeated (six G3 per bar, bars 5-8).
  - bar 20, 32.571: violin 1 repeated 16ths D5 x8, E5 x4, F♯5 x4; bar 21, 34.286: G5, A5, B5, C♯6 x4 each; bar 22,
    36.000: D6. Bar 27, 44.571: C♯6 then A4 A4 A4 A4 over A2 (a stop on A).
  - bar 28, 46.286: violin 1 A5 G5 F♯5 E5 D5 (second theme, D major; cello enters with D♯3 on beat 4, as in the edition).
  - bar 56, 94.286: bar 1 again (exposition repeat) to bar 110 (ends 188.571).
  - bar 111, 188.571: D4 D5 A4 D5 A4 over D3 A2 (the rocket on D); bar 114, 193.714: A5 F♯5 D♯5 F♯5 B4; bar 115,
    195.429: G5 C6 B5 A5 G5 over C3 (closing figure, on C); bar 120, 204.000: G♯5 over E3; bar 125, 212.571: unison
    scale D4 E4 F♯4 G4 A4; bar 129, 219.429: D6 alone; bar 130: G5-F♯5 trill.
  - bar 131, 222.857: G5 D5 G5 D5 over G3 D3 (score bar 76, recapitulation, same register as bar 1).
  - bar 156, 265.714: D6 C6 B5 A5 G5 (second theme in G; score bar 101).
  - bar 187, 318.857: D4 B4 G5 D5 B4 G4 B4 D5 over G2 (coda, score bar 132, the edition's "coda theme" mark); bar 191,
    325.714: G-major chords to the end.
- **Quiz:** the rocket's three returns, bars 56, 111, 131: 94286, 188571, 222857 ms; tolerance 700 ms (less than half a
  bar).

## Haydn, "Surprise" Symphony, II (rec-surprise-wood-1925, sha256 77996394..., 1074.18 s)

- **Finding the movement.** The transfer holds the whole symphony. Key windows (10 s) and the spectrogram: movement 1
  ends with loud chords 373-383 s; a soft, sparse texture starts at 384 s; the minuet starts at 674.7 s after a gap
  (673.8-674.6 s; rise of 17.9 dB ending 675.08 s). Excerpt: 383.5-674.3 s.
- **Pitch.** pyin on 383.5-400 s (230-1100 Hz): C4 384.67 (-3 cents), C4 385.33, E4 385.80-386.6, G4 386.84,
  (G4 387.50), E4 388.00; F4 388.94, F4, D4 389.96, D4 390.54, B 390.92, B 391.45, G4 392.27. The transfer is close to
  concert pitch (C within a few cents), which matches the score's C major; the theme's notes are named from this.
  (The 10 s key windows read "G major" here, a C-major/G-major confusion of the profile method; the pitch track decides.)
- **Soft repeat.** Fall of 8.8 dB ending 399.90 s; median level 400-414 s about -40 dB against about -31 dB for
  384-399 s.
- **The chord.** Rise of 19.7 dB in 0.15 s, from -42.7 to -23.0 dB, ending 415.26 s; onset 415.17 s. Broadband on the
  spectrogram (C2 to above C8). Quiz target 415200 ms, tolerance 400 ms.
- **Variation 1.** A near-silent gap 451.6-452.2 s, then an attack (rise 23.9 dB ending 452.57 s, onset 452.23-452.30 s);
  from 453 s high descending figures (C6-C7) over the theme's register. The gap is probably the change from side 2 to
  side 3 of the five-side set (the item notes that each movement follows the previous one on the same side); the cue
  says only that a new, faster line runs above the tune.
- **Variation 2.** Rise 23.4 dB ending 484.18 s (onset 484.07 s); 4 s key windows 483.8-515.8 s: E♭ major 0.78, D minor
  0.62, A♭ major 0.72, E♭ major 0.75, B♭ major 0.80, C minor 0.73, C major 0.75, C minor 0.71 (the C-minor family).
  Level about -22 to -24 dB. At 526.45 s a fall of 10.5 dB; 527-534 s a single line descending from about C6.
- **Variation 3.** Regular short pulses at one pitch, high (around F♯6), from about 534.3 s; onset after a short dip
  at 535.34 s (cue 535.3 s).
- **Variation 4.** Rise 24.9 dB ending 585.17 s (onset 585.05 s); lighter from 597.25 s (fall 10.0 dB ending 597.12);
  loud again from 624.57 s (rise 20.2 dB).
- **Coda.** Fall ending 645.54 s; near silence 645.5-649.6 s; soft held chords from 649.80 s (rise 12.1 dB ending
  650.00 s) to 673.8 s (fall ending 673.77 s).

## Mozart, Symphony No. 40, III (rec-mozart40-menuetto-musopen, sha256 3f0cf2bb..., 272.78 s)

- **Beats.** 0-96 s: 232 beats, IBI 0.412 s (s.d. 10 ms), onset autocorrelation peaks 0.406, 0.824, 1.231 s (a bar of
  three = 1.236 s). Trio 105-214 s: IBI 0.437 s (s.d. 16 ms). Return 214-272 s: 0.420 s.
- **Repeats** (chroma cross-correlation): reference 0.44+8 s best at 17.59 s (sim 0.960) = first part repeated; 0.44+8 s
  at 216.35 s (0.950) = minuet return; 34.74+8 s at 69.60 s (0.963) and at 233.74 s (0.963) = second part repeated
  and in the return; 105.0+8 s at 128.27 s (0.913) = trio first part repeated; 152.0+8 s at 183.80 s (0.967) = trio
  second part repeated; 61.0+6 s at 95.91 s (0.969) = the hush, second time. The first part is 17.15 s = 41.6 beats,
  14 bars of three; the second part 34.86 s = 28 bars. Beat lag check: lag 42 beats gives the only high-similarity run
  at the start (beats 0-20).
- **Key and level.** 4 s windows: G minor 0-58 s (with D/A windows inside the second part), G major from 103.8 s (0.86),
  G minor again from 215.7 s. Level: minuet about -22 to -24 dB, trio about -33 to -38 dB.
- **The hush.** Low band (40-250 Hz) drops from about +30 dB to about -6 dB between 61.5 and 62.0 s and stays down to
  66.5 s; full orchestra back at 69.6 s (low band +34 dB at 70.0 s). In the return: 233.74 + 27.26 = 261.0 s.
- **Trio, strings then winds.** 105-112 s: energy mostly 250-1000 Hz with bass; from 112.99 s the 1000-5000 Hz band is
  76-90% of the energy and the low band near zero (113.98-116.98 s), i.e. high instruments without bass.
- **Trio's fullest moment.** 172.5-176 s the loudest passage of the trio (about -20 dB against -35 dB); pyin 171-177 s:
  G4 B4 C5 B♭4 A4 B4 G4, a dense band around G4-D5 on the spectrogram. The instruments are not named in the cue (not
  measurable with confidence here). Second time: 203.92 s (chroma match of 172.0+4 s, sim 0.956).
- **Quiz:** trio start 105.0 s and minuet return 216.35 s; tolerance 1500 ms (a bar and a beat).
- The hemiola and the three-bar phrases are cited from the source, not measured.
- **The end** (cue 216.35 "the end at 4:30"; measured 2026-11-27): RMS in 0.25-s windows from 255 s: the last chords
  -32 to -42 dB to 269.25 s, the last onset at 269.12 s, -47 dB at 269.5, -64 dB at 270.0 and -85 dB by 270.75 s (the
  file's fade to digital silence, 272.78 s). The music ends at 4:29-4:30.

## "Là ci darem la mano" (rec-ci-darem-1909, sha256 401c0d0a..., 188.22 s)

Superseded on 2026-11-25 by the 1906 Battistini/Corsi record; see "Là ci darem: Battistini/Corsi 1906" at the end.

- **Voices.** pyin (90-1100 Hz, hop 256, 16 kHz) summarised per second and plotted: a low voice (MIDI about 53-66)
  from 4.0 to about 19 s; a high voice (about 65-77) from about 22.8 s to 48 s, reaching MIDI 77 at 43.5-44.0 s; from
  52.5 s alternation every 2-3 s (about 60-65 at 52.5-55, 72-73 at 55.8-57, about 60 at 57-60, 72 at 66, 60 at 66.5-68);
  a held high note (MIDI 79) 104.2-106.8 s, the loudest stretch (RMS about -16 dB); high-voice phrases 112-123, 136-141,
  147-160 s; no vocal pitch after 171.6 s except a stray frame at 179.6 s.
- **Same tune.** Chroma cross-correlation of 4.0+6 s (his first phrase): best match in 15-60 s at 24.52 s (sim 0.885),
  in 60-130 s at 80.75 s (sim 0.885).
- **Side by side.** Spectrogram 95-150 s: at 128.3-130.5 s and 132.5-134 s two pitch traces move in parallel arcs.
- **Six.** Near-silent gap 140.3-141.2 s; from 141.3 s a dense texture. Autocorrelation of the click-robust envelope:
  4-20 s peaks 0.708, 1.533 s; 24-44 s 1.231, 0.708 s; 80-96 s 0.743, 1.358 s; 141.3-171 s 0.244, 0.662, 0.708 s.
  The new 0.244 s period is a third of the 0.71-0.73 s beat: the beat now divides in three (6/8), as the score's
  Allegro does.
- No key is named: the transfer's pitch is not checked against the score (the tune reads around B♭ rather than the
  score's A major, which could be transfer speed or a transposition).

## Explorer excerpts (real recordings)

| Instrument | File | Window (s) | Evidence |
|---|---|---|---|
| Violin | rec-lark-musopen (5098ab8c...) | 10.8-28.0 | 0-11 s low staccato chords only (C3-E5 region); first violin enters at 11.2 s on a held A5 (pyin 10.87 A5), then climbs to F♯6-G6 (14.2-16.7 s) |
| Viola | rec-strings (58a85f3a...) | 31.5-44.5 (was 31.5-50.5; a click after 44.5 s, see Integration) | 2nd of six segments (transient ~30 s, music to ~54 s, gap 54-58 s); energy strongest 250-1000 Hz, weaker above 1 kHz than in the violin segment; label order violin, viola, cello (identification by order and register, as in chapter 0) |
| Cello | rec-strings | 65.0-81.0 (was 62.2; it started on a click, see Integration) | as chapter 0 (3rd segment) |
| Flute | rec-blessed-spirits-1913 (e1ce1458...) | 36.0-50.0 (was 5.5-22.5, peak-limited, see Integration; Barrère plays the solo throughout) | a pure, nearly harmonic-free line around A5 with long held notes (5.8-10.2, 17-22 s) over a soft accompaniment |
| Oboe | rec-woodwinds (c1a67474...) | 76.6-90.6 | as chapter 0 (faint) |
| Clarinet | rec-woodwinds | 173.3-191.3 | as chapter 0 |
| Bassoon | rec-woodwinds | 218.3-232.0 | as chapter 0 |
| Horn | rec-brass-1917 (8a9113f4...) | 0.8-16.0 | 1st segment of chapter 0's brass record (horn, Mignon); breaths at 6.9-7.2 and 8.1-9.5 s inside the window |
| Trumpet | rec-brass-1917 | 48.0-62.9 | as chapter 0 |
| Timpani | rec-percussion (d1d7d6c7...) | 2.5-12.5 | as chapter 0 |

**Since 2026-11-27** (director: the 1912/1913/1917 disc clips above fail the recording gate, 28-40 dB of hiss
against the -42.6 dB bar; modern CC/PD clips by default): the rows above are history; the explorer now plays

| Instrument | File | Window (s) | Evidence |
|---|---|---|---|
| Viola | rec-figaro-viola-musopen | 59.5-75.5 | new source: the violas' spot microphone in Musopen's 2012 Figaro overture session; screened in work/quiet-discs/screen/SCREEN-EXPLORER.md (hiss none, pass); the orchestra is audible behind |
| Cello | rec-bach-cello-chris | 0.5-16.4 | the clip chapter 3 ships since 45c699e (screened: hiss none, pass) |
| Flute | rec-vltava-musopen | 2.0-18.0 | the clip chapters 3 and 7 ship (-50.35 PASS in chapter 7) |
| Oboe | rec-sym5-fulda | 270.5-284.5 | the clip chapter 5 ships (the oboe alone) |
| Clarinet | rec-fantastique-soare | 2410.5-2424.5 | the clip chapter 6 ships (the idée fixe on clarinet) |
| Bassoon | rec-mendelssohn-tomescu | 808.5-822.0 | the clip chapters 3 and 6 ship |
| Horn | rec-sym5-fulda | 42.8-52.8 | the clip chapter 5 ships (the horn call) |
| Trumpet | rec-hornpipe-usmc | 15.4-30.0 | the clip chapters 3 and 5 ship |
| Timpani | rec-fantastique-soare | 2042.0-2062.0 | the clip chapters 3 and 6 ship (the end of III) |
| Fortepiano | - | - | no public-domain or CC0 recording found (see the top) |

## Demos and the explorer piece

Written for the course (chapter.json `demos`, `ensemble.py`); checked by hand that each pair differs in one thing
only: the period demo in bar 4 (D5 over G, against D5-B4-C5 over G7-C); the Alberti demo only in the accompaniment
(same chords, blocks struck on every eighth against eighth-note low-high-middle-high); the deceptive demo only in the last chord
(C2-C3-E3-G3 against A2-C3-E3-A3, melody C5 in both). `python3 ensemble.py` checks every note against the
instrument's range, the eight bars, and the horn and trumpet against the harmonic series on D.

## Step 3 rewrite: clip spans for text.md (measured 2026-11-25)

The rewrite's `{{hear}}` spans. Spans on the render come from `notes.json` bar onsets (bar *n* starts at (*n* - 1) x
12/7 s; see "Tools used", 1). The Surprise spans are on the guide's clock (raw file minus the track's start,
383.5 s). New points were measured as in "Tools used" (RMS in dB at hop 256 or 512, `onset_detect` at hop 128,
`librosa.pyin` 90-1100 Hz at hop 256), single-threaded and niced, on the same files (scripts in the session's scratch
directory, not in the repo).

| Clip | Span (guide clock) | Source of each end |
|---|---|---|
| Nachtmusik, the opening (hero, scenes 2, think-aloud) | 0-6.857 | bars 1-4 |
| Nachtmusik, the first violin's tune | 6.857-13.714 | bars 5-8 (violin 1 the tune; violin 2 alternates B3-D4 and C4-D4 in 16ths; viola G4 or A4 repeated; cello G3 repeated in every bar, read from notes.json) |
| Nachtmusik, an open cadence (scene 2) | 39.429-46.286 | bars 24-27: the transition halts on an A-major chord at bar 27 (44.571: C♯6, then repeated A4 over A2) and the clip ends where the second theme begins (bar 28) |
| Nachtmusik, the stop and the falling theme | 41.143-48.0 | bars 25-28 (the stop on A at bar 27, 44.571; second theme at bar 28, 46.286) |
| Nachtmusik, the falling theme, then at home | 46.286-58.286; 265.714-277.714 | bars 28-34 and rendered bars 156-162 (score 101-107); first notes A5 and D6, each note of the opening figure a fourth higher at home |
| Nachtmusik, the rocket in another key | 188.571-195.429 | rendered bars 111-114 |
| Nachtmusik, the road home | 212.571-226.286 | rendered bars 125-132 (scale from bar 125, D6 at bar 129, recapitulation at bar 131) |
| Nachtmusik, the rocket at home | 222.857-229.714 | rendered bars 131-134 |
| Nachtmusik, the last bars | 318.857-328.7 | rendered bar 187 (coda) to the end of the last note |
| Surprise, the tune's first four bars | 0-9.51 (raw 383.5-393.01) | section start; the next bar's first note (C) has its onset at 393.01 s, after the G that ends bar 4 (pyin 391.93-392.95, onset 392.27) |
| Surprise, the soft repeat and the chord | 20.42-34.85 (raw 403.92-418.35) | onset at 403.92 s (the soft repeat's falling half, pyin F4 from 404.02 s); end at a level dip to -33 dB at 418.35 s, after the chord (rise from -43 dB at 415.09 s to -15 dB at 415.56 s) has died away (-39 dB at 416.30 s) |
| Surprise wave marks | 29.83 and 31.7 (raw 413.33, 415.2) | last soft note of the phrase (pyin G4 413.33-413.52 s; near silence 413.6-414.4 s, a soft low note at 414.54 s); the chord (cue) |
| Surprise, Variation 2 | 100.57-112.3 (raw 484.07-495.8) | onset of variation 2 (see above); end at the 4 s key-window boundary 495.8 s (483.8 + 12) |
| Menuetto, the opening | 0.44-8.43 | cue; end before the third phrase's attack (RMS -30 dB at 8.43 s, -21 dB at 8.68 s) |
| Menuetto, the trio | 105.0-116.98 | quiz target; end of the high-only stretch (113.98-116.98 s) |
| Menuetto, the return | 216.35-224.34 | quiz target; the opening clip moved by the measured return offset (216.35 - 0.44 = 215.91 s) |
| Ci darem, Don Giovanni begins | 4.0-14.97 | cue; level dip to -35 dB at 14.97-15.07 s before the next phrase (onset 15.33 s) |
| Ci darem, Zerlina answers | 24.5-35.47 | cue (his tune matched at 24.52 s); the same length as his clip |
| Ci darem, back and forth | 52.5-60.0 | pyin summary above (low 52.5-55, high 55.8-57, low 57-60) |
| Ci darem, side by side | 128.3-134.0 | spectrogram reading above |
| Ci darem, "Andiam" | 141.3-155.67 | cue; end of a loud held note (-19 to -21 dB, 155.02-155.57 s), level drops to -33 dB at 155.67 s |

**Three-bar phrases in the minuet.** RMS (hop 512) over 0-17.6 s dips at 4.34 s (-38.1 dB) and 7.92 s (-35.8 dB)
against -18 to -25 dB around them; beat_track (start 146 bpm, tightness 400) gives beats from 0.77 s at an IBI of
0.408 s (s.d. 10 ms), so a bar of three is 1.22-1.24 s and the dips fall 3.57 and 3.58 s apart, about three bars. The
text says only that the music dips "every three bars, at 0:04 and 0:08"; the three-bar phrases themselves are cited
(wiki-sym40).

**The new demo** (chapter.json `demos`, "crescendo"): both versions have the same notes (a scale D5 to C♯6 in
repeated eighths over a repeated low A, then a D-major chord), the same first and last velocity (40, 112); only the
path between differs: 40 until the last chord, or rising linearly with the beat (40 to 107, then 112), in tune and bass
alike. Checked by reading the velocities back from chapter.json.

## Integration (course lane, 2026-11-25): explorer samples and loudness
- Method: each candidate excerpt encoded with the build's own `encode_excerpt` (mono 44.1 kHz, 1.5 s end fade, plain
  gain) and measured with `loud.loudness` (ffmpeg ebur128, true peak); an excerpt passes at -23 +-1 LUFS with its true
  peak at or under -1 dBTP.
- viola (rec-strings): 31.5-50.5 s was peak-limited (-30.9 LUFS) by a click after 44.5 s; 31.5-44.5 s passes (-23.3 LUFS).
- cello (rec-strings): 65.0-81.0 s passes (-23.0 LUFS), as in chapters 2 and 3; 62.2 s started on a click.
- flute (rec-blessed-spirits-1913): every window from 0 to 22.5 s stays peak-limited (about -25.5 LUFS: the disc's
  true peak is above 0 dBFS there); 36.0-50.0 s passes (-23.4 LUFS). Barrère plays the solo throughout.
- ci-darem, 1909 record (superseded 2026-11-25 by the 1906 Battistini/Corsi record; exception deleted, see the end): clicks at 23.4 s (+0.3 dBFS) and 91.8 s (-0.6 dBFS) against music at about
  -27 to -28 dB RMS (0.1 s blocks of the mono decode); plain gain stops at -25.9 LUFS. Declared loudness_exception.

## Reader and fact-check revision (2026-11-25)

- New span: Nachtmusik 39.429-46.286 (bars 24-27, scene 2's open cadence); see the step 3 table. Scene 4 now uses
  spans already listed (0-6.857, 188.571-195.429, 222.857-229.714, 46.286-58.286, 265.714-277.714).
- Surprise wave marks now carry their times as labels ("0:29.8", "0:31.7") instead of "last soft note" and "the
  chord"; the times are unchanged.
- Alberti demo: the block-chord version now strikes each chord on every eighth note (the original half-note chords,
  each split into four eighths of 0.45 beat, velocity unchanged), so both versions move in even eighths and only the
  shape changes (struck whole against broken lowest, highest, middle, highest). Checked by reading the notes back from
  chapter.json.
- Explorer windows above updated to the course lane's integration windows (viola 31.5-44.5, cello 65.0-81.0, flute
  36.0-50.0); the evidence column was measured on the old windows, which contain the new ones except the flute's.

## Là ci darem: Battistini/Corsi 1906 (rec-ci-darem-1906, 2026-11-25)

The guide record changes from the 1909 Farrar/Scotti disc (rec-ci-darem-1909, above, sha256 401c0d0a..., 188.22 s) to
Mattia Battistini and Emilia Corsi, Gramophone 054104, November 1906 (rec-ci-darem-1906; archive.org user upload,
`work/quiet-discs/ci-darem-1909/leo472-gramophone-054104-battistini-corsi-1906.mp3`, sha256 8b6be4fb..., decoded
length 248.24 s; the MP3 header says 247.88 s). The transfer is low-passed and noise-gated at its source (the
owner allows archive-filtered transfers); the course adds only plain gain. Measured with `course/.venv` (librosa),
`python -I`, single-threaded, `nice -n 10`; scripts in the session's scratch directory, not in the repo.

**What is on the disc.** 0-78.2 s is not the duet: sung speech on repeated notes (mostly around A3) over held
orchestral chords, with two short high interjections (11.0-13.3 s, A4-D5-A4; about 42 s), a held D4 rising to F♯4
(59.3-65.0 s) and a cadence on chords (75-77.8 s): a recitative, by its manner: "Alfin siam liberati, Zerlinetta gentil" per the Marston 560022 track list (MusicWeb, Aug 2015); its words were not checked
by its words. Digital silence 78.3-79.0 s, then the duet from 79.19 s. The Great 78 Project transfer of the same disc
(`gb-hmv-882c-battistini-corsi-1906.mp3`, 242.04 s) aligns with this one by chroma DTW from 0 s (linear path, mean
cost 0.19-0.31 per 20 s), so the recitative is on the disc, not added by the uploader. The guide therefore starts at
**79.0 s** (`start`), and every text time below is raw - 79.0.

**Whole or cut.** Every part of the duet that the old guide names is there: his tune, her answer with it, the short
exchanges, his tune again, the two voices together, the pause, the quicker "Andiam" part and the closing chords. The
Andante runs 79.19-207.5 s (128.3 s; old 4.0-140.3, 136.3 s); the Allegro with the close 208.7-248.2 s (39.5 s; old
141.3-188.2, 46.9 s), of which the orchestral ending is about 6.6 s (old 16.6 s). No bar-by-bar check against the
score was made, so small cuts in either record are not ruled out.

**Key.** A major, the score's key: Krumhansl-Schmuckler on mean `chroma_cqt` over the whole file, A major (r 0.73);
8 s windows over the duet read A (or E, its dominant, 136-144 and 160-168 s). Spectral peaks: A3 at 223 Hz, A4 at
439 Hz, so the transfer runs at about concert pitch. The old record reads a semitone higher (B♭): chroma DTW of the
old duet against the new costs least with the old chroma shifted down one semitone (mean path cost 0.179, against
0.233 for a shift of 4 and 0.236 unshifted). The Great 78 transfer also reads a semitone higher than this one (chroma
rotation r 0.97); which transfer speed is right was not checked beyond the score's key.

**Method of the time map.** (1) Chroma DTW (`chroma_cqt`, hop 1024 at 22.05 kHz, 4-frame smoothing, cosine cost,
steps (1,1), (1,2), (2,1)) of the old record from 4.0 s against the new from 79.3 s, old chroma shifted down a
semitone; local slopes 0.6-1.2. (2) Each mapped moment re-placed on the new audio itself: RMS in dB (hop 256, 0.1 s
blocks), `onset_detect` (hop 128), `pyin` (90-1100 Hz, and separately 80-360 and 330-1000 Hz, hop 256 at 16 kHz),
CQT spectrograms with the pyin trace drawn on them, read by eye, and chroma self-similarity (6 s and 10 s windows of
the new duet's first phrase slid over the file). pyin finds the voices only in patches on this record (orchestra and
gate), so voice entries are read from the spectrogram (vibrato traces) and the onsets.

| Moment (old use) | Old (s, raw = guide) | DTW -> new raw | New raw | New guide | How placed on the new audio |
|---|---|---|---|---|---|
| Introduction section | 0.0-4.0 | - | - | - | none: the duet starts with the voice; the recitative before it is outside the guide |
| Start, cue "Before you play" | 0.0 | - | 79.0 | 0.0 | track start, 0.19 s before his first note |
| Don Giovanni begins (section, cue, clip start, key-work start) | 4.0 | 79.30 | 79.19 | 0.19 | first onset after digital silence (RMS -72 dB at 79.1, -26 dB at 79.2); low voice on A3 with vibrato |
| His clip end (and key-work end) | 14.97 | 91.8 | 87.95 | 8.95 | level dip (-29 dB, 87.7-88.0 s) before his next phrase (E4 from 88.2 s); his first phrase here is 8.76 s |
| Zerlina enters (section, cue, ask, clip start) | 24.5 | 102.66 | 102.88 | 23.88 | onset 102.88; high voice with vibrato on A4 from 103.0 (pyin A4 103.2-103.5); his first 10 s matches best here (chroma self-similarity 0.709 at 102.17 s); her notes A4, B4, A4, C♯5-B4, A4, G♯4, A4 follow his A3, A3, A3, B3 (held), G♯3, A3 an octave higher |
| Her clip end | 35.47 | 113.90 | 111.64 | 32.64 | same length as his clip; level dip -28 to -30 dB at 111.2-111.6 s |
| Her highest note yet | 43.5 | 122.12 | 121.9 | 42.9 | onset 121.88; pyin E5 122.0-122.7 s, her highest so far (old: F5 in B♭ = E5 in A); RMS -13 to -17 dB |
| Back and forth (section, cue, clip start) | 52.5 | 129.97 | 128.8 | 49.8 | his phrase after a gate silence (128.4-128.7 s), 128.8-133.3 s |
| ... high voice | 55.8 | 132.85 | 133.3 | 54.3 | pyin 330-1000 Hz: A♯4 at 133.5 s; then a soft line at 443-470 Hz (A4-B♭4) wavering 25-49 cents to 136.6 s, against 1 cent for the held orchestral E♭4/E4 under it: her reply, softer than his phrases |
| ... low voice again | 57.0 | 134.15 | 139.1 | 60.1 | his same phrase again (spectrogram shape as at 128.8), after a gate silence at 138.6 s; DTW put it 5 s earlier, inside her reply |
| In-turns clip end | 60.0 | 137.63 | 143.35 | 64.35 | end of his second phrase (RMS -32 dB at 143.3, -41 at 143.5); she answers again at 143.4 |
| His tune again (section, cue) | 80.75 | 157.32 | 156.5 | 77.5 | his first 6 s matches best in 140-200 s at 156.36-156.55 (0.664-0.684); RMS rise -33 to -19 dB at 156.5-156.6; pyin A3 156.5-158; she answers at 161.5 (A4, pyin 163.5) |
| A long high note | 104.2-106.8 | 178.54-180.72 | 178.56-180.85 | 99.56-101.85 | pyin F5-F♯5 178.5-180.0 s, spectral peak 713 Hz; old G5 in B♭ = F♯5 in A; not the loudest moment here (154.5-155.2 s reaches -11 dB, this note -19 to -24) |
| Side by side (cue, clip start) | 128.3 | 200.37 | 200.2 | 121.2 | both voices after a gate silence (199.4-200.1): low about 295 Hz with high about 609 Hz; at 203.0-203.4 low 328 Hz (E4) with high 660 Hz (E5), an octave; 204.2-205.0 low A3 with A4 above |
| Side-by-side clip end | 134.0 | 203.99 | 205.95 | 126.95 | before the attack at 206.0 s (-16 dB) |
| Pause before "Andiam" | 140.3-141.2 | 207.66-208.36 | 207.5-208.6 | 128.5-129.6 | RMS under -46 dB, digital silence 208.0-208.5 |
| "Andiam!" in six (section, cue, clip start, Meanwhile start) | 141.3 | 208.36 | 208.7 | 129.7 | first onset after the pause; a held A pedal and a repeated accompaniment begin; beat about 0.57 s (below) |
| "Andiam" clip end (and Meanwhile end) | 155.67 | 220.11 | 218.05 | 139.05 | level dip -35/-36 dB at 218.0-218.1 s |
| Orchestra closes (section, cue) | 171.6 | 232.04 | 241.6 | 162.6 | DTW is wrong here: the voices go on to a long held note (238.7-240.8 s, vibrato traces; peaks 288 Hz D4, 568/587 Hz C♯5/D5) and a fall to A3 at 241.3-241.6; then tutti chords 241.7-243.5 and 245.6-247.4 s |
| End | 188.22 | 248.25 | 248.2 | 169.2 | decoded end 248.24 s |

**Pulse.** Onset autocorrelation of the percussive part (`librosa.effects.percussive`, hop 256): before the change
the beat is about 0.70 s (79.3-100 s: 0.708 s, and 1.358 s for two beats; the old record's 0.71-0.73 s); after it
about 0.57 s (208.7-225 s: 0.569 s; 1.115-1.149 s for two beats). The division of the beat into three is not resolved
on this transfer: lags of 0.13-0.28 s peak in every window, Andante as well (vibrato and gate), so "each beat divides
in three" is now cited from the score (Allegro in 6/8, wiki-ci-darem), not measured.

**Gate silences** (RMS at digital zero): 78.3-79.0, 128.4-128.7, 138.6, 153.0, 183.3-183.4, 199.4-200.1 and
208.0-208.5 s; only the one at 138.6 s (0.1 s, between two turns) falls inside a text clip, the in-turns one.

**Loudness** (the build's own `encode_excerpt`, mono 44.1 kHz, 96k, no fade since `end` is null, then
`loud.loudness`): the duet from 79.0 s, gain -2.1 dB, -23.0 LUFS, true peak -5.9 dBTP: passes (-23 +-1 LUFS, true
peak at most -1 dBTP), so the track's `loudness_exception` is deleted. The whole file from 0 s also passes (gain
-2.8 dB, -23.0 LUFS, -5.4 dBTP). The encoded duet is 169.27 s; its first note is at 0.15-0.2 s, as mapped.

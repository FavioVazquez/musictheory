# How the listening moments were measured (chapter 2)

Measured 2026-11-24. All four guided tracks are **our renders of open scores** (content/SCHEMA.md, "Rendered tracks"),
so every time in chapter.json comes straight from the render's `notes.json` (`measures`: [id, bar label, onset ms]),
with no audio analysis. Bar *n* starts at its onset; a time inside a bar is the bar onset plus beats × beat length
at the render tempo, checked against the note onsets in `notes.json`. The analysis scripts lived in the session's
scratch directory and are not part of the repo; every step is described here so it can be redone.

## Parity with the pilot, and what does not apply

- **Guided tracks are renders, not recordings.** We searched the Library of Congress National Jukebox, the Internet
  Archive (78rpm collections) and Wikimedia Commons (2026-11-24) for these four works. Before 1926 we found only
  arrangements or other pieces (a 1915 Corelli "Gigue" on harp, a 1916 Purcell song). On Commons the modern
  recordings of Lully, Purcell and Corelli are CC BY-SA (Advent Chamber Orchestra, ESMUC, the Goldsteins), which the
  course does not allow for recordings, and two Lully files tagged "public domain" are tracks from a commercial CD
  (the tag covers the composition only). So each guide uses an open score, rendered by the studio with General MIDI
  sounds (MuseScore_General).
- **Explorer real excerpts.** Violin, viola and cello come from the Victor Orchestra's 1912 "Strings" demonstration
  (rec-strings), the oboe from the companion "Woodwinds" side (rec-woodwinds), and the harpsichord from Wanda
  Landowska's 1923 Victor record of Handel's "Harmonious Blacksmith" (rec-landowska-1923). All are public domain in
  the US (published before 1926). The viola and oboe windows are uncertain (see below).
- Everything else in the pilot's layout is present: hero figure, five scenes with figures, three tap quizzes, three
  demos, turning points, deeper, key works, two bridges, 25 meanwhile items (15 with open-licence images) and a
  glossary.

## Render commands

The studio checkout is read-only (`STUDIO=.../eloquent-bassi-59ce24/studio`), one render at a time:
`STUDIO=$STUDIO bash course/scripts/render-score.sh <score> dance-and-the-violin <track id> --reverb room [--tempo-bpm N]`.
Outputs are in `course/work/dance-and-the-violin/<track id>/index/` (audio-0.ogg, score.svg, notes.json).

| Track | Score file rendered (sha256 prefix) | Tempo | Bars | Last note off |
|---|---|---|---|---|
| armide-passacaille | work/dance-and-the-violin/scores/armide-passacaille.ly (bf4fbf34), made from assets/raw/www.mutopiaproject.org/score-armide-mutopia.zip (9ed86c80) | quarter = 120 (renderer default) | 148 + a final 1-beat bar | 222.5 s |
| dido-lament | content/dance-and-the-violin/scores/dido-lament.ly (85d20737), our encoding | --tempo-bpm 100 (half note = 50) | upbeat bar 0 + 54 | 195.6 s |
| corelli-grave | assets/raw/raw.githubusercontent.com/score-corelli-op3-1.xml (aec1ffc1), unchanged | quarter = 60 (renderer default) | 19 | 76.0 s |
| corelli-follia | work/dance-and-the-violin/scores/corelli-follia.musicxml (ccc49c73), made from content/dance-and-the-violin/scores/corelli-follia.ly (607ed232) | quarter = 60, then 112 from bar 33 | 64 | 147.4 s |

notes.json sha256 prefixes: armide 20b57d6d, dido 2185a498, grave 162ba9d5, follia 86ec3b12.

**Derived score files** (both regenerable, both in git-ignored `course/work/`):

- *Armide*: the Mutopia zip holds the whole opera as LilyPond include files with Italian note names and the
  editor's own macros (`\includeNotes`, `\newStaff`), which the studio's LilyPond reader does not accept. A
  script (lully2ly.py) gathered the eight parts of `LWV71/FBApassacaille/` (flute1, flute2, flute-taille, dessus,
  haute-contre, taille, quinte, basse) into one plain file: Italian names converted to Dutch (do→c, ré→d, ..., suffix
  d→is, b→es), modern clefs as in the edition's own "modern-clefs" option (treble, treble, alto, alto, bass; flutes
  treble, treble, alto), text marks and `\smallNotes` dropped (the small notes keep their written lengths), staff
  names "Flute 1-3", "Violin", "Viola 1-3", "Cello" so that the renderer picks General MIDI flute, violin, viola and
  cello. No pitch or duration was changed.
- *Folia*: the studio reads LilyPond tempo marks past without timing them, so the encoding was converted to MusicXML
  with the studio's own `studio.lily.ly_to_musicxml` and two tempo directions were added (bar 1 "Adagio", quarter =
  60; bar 33 "Allegro", quarter = 112), which Verovio's timing honours. The Joachim-Chrysander edition marks Adagio
  at the theme and Allegro at variation 2 and nothing at variations 1 and 3; the metronome numbers are ours.

## How the two encodings were made

- **Dido's Lament** (dido-lament.ly). Pitches were read from the vector glyphs of the public-domain engraved score on
  Commons (score-dido-commons, pages 78-80: a script took each notehead's font glyph and position against the staff
  lines, giving clef-relative pitches per bar) and checked bar by bar against page images at 400 dpi; the voice was
  also checked against the excerpts printed in the Wikipedia article. Two editorial choices: (1) the ground starts on
  a half-bar upbeat G as in Cummings (Novello, 1889); the Commons edition instead fills bar 1 with a D before the G;
  (2) the first half's repeat (bars 7-14 with first and second endings) is written out, so the render's bars run as
  they sound. Ties follow the arcs in the score where a note is held over a bar line (the suspensions of the closing
  string passage). The voice carries the English words (one syllable per sounding note, `_` under melismas).
- **Corelli Follia** (corelli-follia.ly). Read from the Werner Icking Music Archive reprint (vector glyphs, the same
  method) of the Joachim-Chrysander text and checked against the scan of that edition (score-folia-1890, p. 96 and
  following) for the theme and variations 1-3. The 1890 edition writes D minor with no key signature; a one-flat
  signature is used. Figures are not encoded.

## armide-passacaille

Bar *n* starts at (n - 1) × 1.5 s. Staves in notes.json: 1-3 flutes, 4 violin, 5-7 violas, 8 cello.

- Ground G-F-E♭-D, one note a bar (cello downbeats G3, F3, E♭3, D3 in bars 1-4, repeated in bars 5-24): statements at
  0.0, 6.0, 12.0, 18.0, 24.0, 30.0 s. Quiz targets 6000-30000 ms (5 taps), tolerance 500 ms.
- Bar 9 (12.0 s): violin melody changes (bars 9-16 differ from 1-8; bass unchanged).
- Flutes alone (only staves 1-3 sound): bars 26-32 (37.5-48.0 s; the flutes enter on beat 2 of bar 25, 36.5 s, as the
  strings end on beat 1), bars 46-60, 102-110, 118-124. Strings alone: bars 1-24, 34-44, 62-100, 112-116, 126-149.
  Sections in chapter.json use the bar starts (36.0, 48.0, 66.0, 90.0, 150.0, 165.0, 174.0, 186.0 s).
- Bar 33 (48.0 s): bass G3 (after a crotchet rest, 48.5 s), A3, B♭3 ... D4 through bars 33-36 (the rising form).
- Bar 61 (90.0 s): cello repeats each ground note within the bar (bars 61-68); bar 69 (102.0 s): running eighths in
  the cello (G2 G2 B♭2 D3 G2 G3 ...).
- Bar 93 (138.0 s): chromatic ground, cello G2/G3 | F♯3 F3 | E3 E♭3 | D3 D2 in bars 93-96, again 97-100; returns at bars
  133-136 (198.0 s) and 141-144 (210.0 s).
- Final G2 in the cello at bar 149 (222.0 s).

## dido-lament

Bar 0 is the half-bar upbeat (0.0-1.2 s); bar *n* ≥ 1 starts at 1.2 + 3.6 × (n - 1) s. Staves: 1 violin 1, 2 violin 2,
3 viola, 4 voice, 5 cello.

- Ground statements: the cello's G (the upbeat half note, or the last half of the bar where the G arrives) at bars 0,
  5, 10, 15, 20, 25, 30, 35, 40, 45, 50 → 0.0, 18.0, 36.0, 54.0, 72.0, 90.0, 108.0, 126.0, 144.0, 162.0, 180.0 s: eleven
  statements, every 18.0 s (5 bars). The last statement ends on the C-D bar 54 (192.0 s); the piece ends at 195.6 s on
  D. Quiz targets 18000-180000 ms (10 taps), tolerance 900 ms.
- Voice entry bar 5 (15.6 s); "laid" melisma C5 B♭4 A4 G4 F♯4 in bar 7 (22.8 s); voice rests in bar 14 (48.0 s); the
  first half restarts at bar 15 (51.6 s; ground's fourth statement at 54.0 s).
- "Re-" upbeat on beat 6 of bar 24 (84.0 + 3.0 = 87.0 s); "Remember me" repeated D5 in bars 25-27.
- Highest voice note G5 at bar 32 (112.8 s) and bar 42 (148.8 s); F5 ("ah!") in bars 33 and 43.
- Last voice note G4 ("fate") bar 45 (159.6 s), held to 163.2 s; strings alone from bar 46 (163.2 s).
- Closing string passage: violin 2 D5 on beat 5 of bar 46 (165.6 s) then C♯5, C5 ...; violin 1 G5 on beat 5 of bar 48
  (172.8 s) then F♯5, F5, E5, E♭5, D5, C♯5, C5, B4, B♭4, A4 to bar 54.

## corelli-grave

Bar *n* starts at (n - 1) × 4.0 s (4/4, quarter = 60). Staves: 1 violin I, 2 violin II, 3 bass (organ sound).
Events found by comparing the two violin lines at every onset (a script listed crossings, unisons and seconds that
arise over a held note):

- 0.0 s: violin I C6, violin II A5 (a third), bass F3 G3 A3 B♭3 rising.
- 12.0 s: violin I steps A5 to G5 against violin II's F5 (held from 11.0 s), a second, to 13.75 s; 14.0 s both F5 over bass F3 (cadence in F).
- 16.0 s: violin II C6 above violin I A5 (first crossing).
- 32.0-47.0 s: violin II above violin I at most onsets of bars 9-12; seconds over held notes at 32.5, 34.0, 36.5,
  38.0 s.
- 46.0 s: both violins D5 over bass D3 (cadence on D minor: bars 11-12 use C♯, F and B♭).
- 53.0 s: violin I C6 (the opening's top note) after E4 C4 in bar 14.
- 72.0 s: both violins F4 over bass F2 (final chord), sounding to 76.0 s.
- Not verified against a print of Op. 3: the encoding's two-octave leap in violin I at bar 14 (C4 to C6) and the
  low final F4 are as encoded by Cuthbert.

## corelli-follia

Bars 1-32 last 3.0 s (quarter = 60); bars 33-64 last 1.607 s (quarter = 112). Measure onsets read from notes.json:
bar 9 24.0, bar 15 42.0, bar 16 45.0, bar 17 48.0, bar 29 84.0, bar 33 96.0, bar 49 121.714, bar 50 123.321, bar 57
134.571, bar 64 145.821 s; last note off 147.429 s.

- Theme bar 1: D5 quarter, D5 dotted quarter (the long note on beat 2), E5 eighth.
- Highest violin note D6 (MIDI 86) at 86.0 s (bar 29, beat 3).
- Variation 3: violin sixteenths in bar 49, held C♯4 in bar 50 while the cello runs (sixteenths, bar 50 at 123.3 s);
  triplets from bar 57 (134.6 s).
- Quiz: variation starts at 48000, 96000, 121714 ms, tolerance 1200 ms.

## Explorer excerpts (real recordings)

| Instrument | File (sha256 prefix) | Window (s) | Evidence |
|---|---|---|---|
| Violin | rec-strings (58a85f3a) | 2.5-21.5 | 1st segment of the side; pYIN (fmin 80, fmax 1500 Hz, hop 512, voiced prob > 0.6): 413 of 819 frames voiced, 5-95 % range A4-G5. Same window as chapter 0's explorer |
| Viola | rec-strings | 31.0-46.0 | 2nd segment (sound from 30 s after a gap at 27-30 s, -52 dB); identified by the order on the label (violin, viola, cello ...). Weak pitch evidence: only 74 of 646 frames voiced, median F4. Uncertain; drop it if the fact-checker or a listener disagrees |
| Cello | rec-strings | 62.2-81.0 | 3rd segment (chapter 0's window); 131 of 810 frames voiced, median F4 (the horn favoured upper partials); order on the label |
| Oboe | rec-woodwinds (c1a67474) | 76.6-90.6 | chapter 0's window (3rd segment, after the piccolo and flute); faint, pYIN found no confident pitch, so the label says "faint" |

**Since 2026-11-27** (director: the 1912/1913/1917 disc clips above fail the recording gate, 28-40 dB of hiss
against the -42.6 dB bar; modern CC/PD clips by default): the rows above are history; the explorer now plays

| Instrument | File | Window (s) | Evidence |
|---|---|---|---|
| Violin | rec-spring-harrison | 177.55-190.55 | the clip chapter 3 ships (the soloist's running notes) |
| Viola | rec-figaro-viola-musopen | 59.5-75.5 | new source: the violas' spot microphone in Musopen's 2012 Figaro overture session; screened in work/quiet-discs/screen/SCREEN-EXPLORER.md (hiss none, pass); the orchestra is audible behind |
| Cello | rec-bach-cello-chris | 0.5-16.4 | the clip chapter 3 ships since 45c699e (screened: hiss none, pass) |
| Oboe | rec-sym5-fulda | 270.5-284.5 | the clip chapter 5 ships (the oboe alone) |
| Harpsichord | rec-landowska-1923 (8d01794a) | 1.2-17.0 | first sound at 1.23 s (RMS above -20 dB re. the 90th percentile; first onset 1.23 s), then steady playing (2-s means -12 to -1 dB); the air's opening. Victor, acoustic, 1923 |

## Demos and ensemble

- Demos are note data in chapter.json, rendered by the build (revised 2026-11-25 after the reader panel, so that each
  pair changes one thing).
  - Minuet/gavotte: both versions play the same 25 melody notes with the same lengths (24 quarter notes from beat 0,
    then a 3-beat G at beat 24; 27 beats at 132). Only the grouping changes: the minuet (beat_group 3) accents every
    third beat (velocity 100 against 80) with a 3-beat low note on each ONE; the gavotte (beat_group 4, "felt in two")
    accents every fourth beat, with a low note every two beats (70 on the ONE, 56 halfway). Both start on the ONE
    (the earlier gavotte's mid-bar start, shortened notes and different bass were removed).
  - Major/minor: 12 beats at 92. Only B (71) → B♭ (70) changes, in the tune (beats 2 and 6) and in the two G chords
    (beats 0 and 9). The C chord at beat 3 keeps its E (64) in both versions (it was E♭ in the minor version before).
  - Lament bass: 12 beats at 66; both start with a G3 on beat 2 (before the ONE, Purcell's rhythm) and end on D3 at beat
    9. The four-note version uses the notes of Lully's ground (G F E♭ D) but not its rhythm (Lully's ground starts on
    the ONE, one note a bar), and its label now says "Four notes: G-F-E♭-D"; the second fills G-D with F♯, F, E, E♭ in
    Purcell's long-short rhythm.
- ensemble.py ("Menuet for the Little Violins", original): 16 bars of 3/4 at 120, G major, hemiolas in bars 7-8 and
  15-16 (three half notes across two bars in every part). `python3 ensemble.py` checks every note against RANGES
  and every part's length (48 beats).

## Step 3 rewrite: spans used in text.md (2026-11-25)

Every `{{hear}}` span and every time quoted in text.md and in chapter.json `key_works` / `meanwhile` `hear` fields.
Most are bar starts already listed above (bar onsets from each render's notes.json). The spans below were new; each
was read from notes.json the same way (bar onset, or a note onset/offset in the named staff), with a short script
that printed every note in a window as onset-offset:pitch per staff. Clips run 3-15 s (the build checks it).

| Track | Span (s) | How the ends were found |
|---|---|---|
| armide-passacaille | 0-12, 12-24 | bar 1 and bar 9 (12.0) and bar 17 (24.0) onsets: two statements of the ground each. Cello (staff 8) 0-12: G3 F3 E♭3 D3, D2 at 5.0, G2 6.0, G3 6.5 ... D2 11.0; 12-24: G2 F2 E♭2 D2, again from 18.0 (the same four notes an octave lower). Low-note changes at 0.0, 1.5, 3.0, 4.5 s |
| armide-passacaille | 36-48, 138-150 | section bounds (flutes alone; the half-step ground: cello G2/G3 138.0, F♯3 139.5, F3 140.0, E3 141.0, E♭3 141.5, D3 142.5, again from 144.0) |
| dido-lament | 0-15 | start of the ground alone; ends at 15.0 s inside the cello's D3 (13.2-15.6 s), before the low G2 at 15.6 where the voice enters. Cello: G3 0-1.2 (the short upbeat note), F♯3 1.2-3.6, F3, E3, E♭3, D3 8.4-10.8, B♭2, C3, D3 |
| dido-lament | 15.6-30 | voice entry (bar 5) to bar 9 onset (30.0 s); the ground restarts on G3 at 18.0; "laid" C5 B♭4 A4 G4 F♯4 from 22.8 |
| corelli-grave | 0-14 | bar 1 to the cadence on F (both violins F5 at 14.0). Violins a third apart from 0.0; violin I G5 12.0-14.0 against violin II F5 12.0-13.75 (a second); bass F3 G3 A3 B♭3 C4 rising 0-6 s |
| corelli-grave | 16-26 | bar 5 onset (16.0 s: violin II C6 over violin I A5, the first crossing) to 26.0 s (bar 7, beat 3; onsets at 25.0 and 26.0 in all parts). Was 14-26, which started before the moment its label names |
| corelli-follia | 0-9, 12-24, 36-48, 48-60 | bar onsets (bars 1, 4, 5, 9, 13, 17, 21; 3.0 s a bar). Violin D5 0-1, D5 1-2.5 (long note on beat 2), C♯5 3-6, D5 6; bar 8 (21-24): violin C♯5 over bass A2 (the half close); bars 15-16: violin D5 42.0, C♯5 44.5, D5 45.0-48.0 over bass A2 then D3 45.0. Variation 1: violin enters on beat 2 at 49, 52, 55, 58 s |
| corelli-follia | 96-108.857 | bars 33-40 (Allegro, 1.607 s a bar; bar 41 onset 108.857). Bass one note a bar: D3 A2 D3 C3 F3 ...; half close on A2 at 107.25 |
| corelli-follia | 121.714-134.571 | bars 49-56 (variation 3 to the triplets at bar 57) |
| corelli-follia | 134.571-147.429 | bar 57 to the last note off (147.429); final D3/D5 from 145.82 |
| dido-lament, corelli-follia | whole | whole hearings, no span (195.6 s and 147.4 s) |

Half endings in the Folia (bass on A, then D) were checked in every variation: A2 at 69.0 and D2 at 93.0 (variation 1),
A2 107.25 and D3 108.86 (variation 2), A2 at 119.0-120.1 then D3 120.1 (variation 2's end), A2 134.4 then D3 134.6
(variation 3's half), D3 145.82 (its end).

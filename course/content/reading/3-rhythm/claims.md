# Claims, Reading music lesson 3 (Long and short: rhythm and metre)

One line per factual claim, with its source id from lesson.json `sources`. Times and what a recording or render does
at a time are measurements (MEASURE.md). Score facts are read from the LilyPond sources: Mutopia 900 (K. 525/I, the
original zip `score-mozart-ekn1.zip`, files violin1.ly etc., and the studio's single-file copy
`course/work/classical-style/src/ekn-mvt1.ly` in the course lane's worktree) and Mutopia 941 (Sym. 5/I, the
MutopiaProject repo `ftp/BeethovenLv/O67/Symphony5_1/Symphony5_1-lys/`, fetched 2026-11-29). Pitches are given as
sounding, middle C = C4. Drafted 2026-11-29; fact-checked and notation-reviewed 2026-11-29 (all six history claims
confirmed); review fixes applied 2026-11-29; updated 2026-11-29 for the K. 525 re-engraving (C sign; beam wording).

## History

- Mozart entered Eine kleine Nachtmusik, K. 525, in his own catalogue on 10 August 1787 (lede). [kv-525]
- Beethoven's Fifth was first performed on 22 December 1808 at the Theater an der Wien, Vienna (scene 4, lede). [esm-sym5]
- Beethoven's first sketches for the Fifth Symphony date from early 1804, near the end of the sketchbook Landsberg 6, used from late 1802 to early 1804 (scene 4). [bu-landsberg6, esm-sym5]
- The waltz record from chapter 0 was made by the Victor Dance Orchestra in 1909 (story-intro; scene 1 hear label "1909"): conducted by Walter B. Rogers, Victor 31415, matrix C-6894-1, recorded 18 March 1909 (credit copied from how-to-listen/chapter.json, track blue-danube `rec`). [loc-danube-1909]
- Beethoven's Fifth opens with "one of the most famous openings in all music" (scene 4): offered as common knowledge, softened from "the most famous opening in the orchestra" after the fact-check; no source cited.
- The Fulda Symphonic Orchestra released its concert of 10 March 2002 under the EFF Open Audio License (lede, rec). [fso-oal]
- Waltzes are in triple metre, written in 3/4 (scene 1). [wiki-waltz]
- Many printed scores write 4/4 as a large C (common time); a C with a vertical stroke is cut time, 2/2 (scene 1; deeper-counting). [wiki-timesig]

## K. 525/I, what the score shows (Mutopia 900; staff 1 = Violin 1; bar numbers as on our score, which counts the repeat)

- The time signature is 4/4 (`\time 4/4` in all four parts). The re-engraving that ships prints it as the common-time sign C on all four staves, LilyPond's default for `\time 4/4` as the Mutopia source asks (confirmed by the course lane 2026-11-29; the earlier Verovio engraving printed the digits 4 over 4). Scene 1, its highlight answer, the read-aloud, now-you-can-read, the cue at 0:00 and deeper-counting say C. Not yet checked on the shipped score.svg. [mutopia-900]
- Bar 1, Violin 1: a quarter-note chord (G5, B4, D4), eighth rest, eighth note D5, quarter note G5, eighth rest, eighth note D5 (`<g b, d,>4 r8 d g4 r8 d`). [mutopia-900]
- Bar 1's two eighth notes each stand alone with a flag in our engraving (score.svg: notes kwbeqzh, n1q4bbkq contain `flag`). [mutopia-900]
- Bar 2: eighth notes G5 D5 G5 B5, quarter note D6, quarter rest (`g d g b d4 r`); the eighths are beamed in two pairs (G-D, G-B) in our engraving (beam z3nyv36 and its partner). [mutopia-900]
- Bar 3: quarter C6, eighth rest, eighth A5, quarter C6, eighth rest, eighth A5 (flagged). Bar 4: eighths C6 A5 F♯5 A5, quarter D5, quarter rest. [mutopia-900]
- "The opening chord, the G on the third beat and the high D in bar 2 are quarter notes." [mutopia-900]
- Bar 5: eighth-note chord (G5 B4 D4), eighth rest, dotted quarter G5, eighths B5 A5 G5 (`<g b, d,>8 r g4. b8( a) g-.`); the dotted G starts on beat 2 and lasts to the middle of beat 3. [mutopia-900]
- Bar 6: four thirty-second notes A G A G and an eighth F♯ (the "quick twirl"), dotted quarter F♯5, eighths A C F♯. Thirty-second notes have three beams; eight fill a quarter-note beat (render: 54 ms each against a 429 ms beat). [mutopia-900]
- Bars 9-10 have small grace notes (`\appoggiatura g16 fis8(`, `\appoggiatura b16 a8(`, `\appoggiatura d16 c8(`) before full-size notes; bar 10 ends with a quarter note D6 and a quarter rest (`d4 r`). [mutopia-900]
- Read-aloud: "each one falls on the beat and borrows a little time from the note after it": appoggiaturas are played on the beat and take time from the main note; the render does so (notes.json bar 9: G5 14143-14250, then F♯5 14250-14357, the eighth note's 214 ms split in two). [mutopia-900]
- Bar 11: two half notes, D5 and E5 (`d,2\p( e)`). [mutopia-900]
- Bar 20: eight D5, four E5, four F♯5, all sixteenth notes; bar 21: four each of G5, A5, B5, C♯6; bar 22 opens on a dotted quarter D6. Our engraving writes them out (`\repeat unfold`) and beams them in fours (beams n1pxvqg5, x12q2qui, c110o4e5); the Mutopia original writes them as `\repeat tremolo 8 d16` and `\repeat tremolo 4 e` etc., i.e. a half note or quarter note with tremolo slashes. The text says only that each group of four is joined by beams and every note in it carries two beams (sixteenth notes): true whether or not the engraving breaks the second beam between notes 2 and 3 (the notation review found it broken in the earlier engraving; the re-engraving may differ). [mutopia-900]
- Our bar 128 (printed bar 73): quarter notes B♭5 B5 C6 C♯6 (`bes4 b c cis`); our bar 129 (printed bar 74): a whole note D6 (`d1(`). Printed number = ours minus 55. [mutopia-900]
- Bars 129-130 (printed 74-75): a slur, not a tie, runs from the whole note D6 to the half note D6 of the next bar (`d1( d2)`); the render plays the second D again (notes.json a49k3yp 219429-221143, then mkt7tew 221143-222000) (deeper-repeat). [mutopia-900]
- The exposition (bars 1-55) is enclosed in `\repeat volta 2`: in a printed edition a repeat sign at its end sends the players back to bar 1. Our engraving writes the repeat out in full (notation review: no repeat sign on the page), the render plays it, and our bar 56 is bar 1 again. [mutopia-900]
- Four staves: Violin 1, Violin 2, Viola, Cello & Double Bass. [mutopia-900]

## Sym. 5/I, what the score shows (Mutopia 941)

- The time signature is 2/4 (`\time 2/4` in struktur.ly and every part), printed as the digits 2 over 4 (no symbol exists for 2/4; scene 4 "this score prints the two numbers", scene 1 points ahead to it); tempo heading "Allegro con brio". Not yet checked on the pending sym5score render. [mutopia-941]
- Violin I, bars 1-5: `r8 g'[ g' g'] ees'2^\fermata r8 f'[ f' f'] d'2~ d'2^\fermata`: bar 1 an eighth rest and three beamed eighth notes G4; bar 2 a half note E♭4 with a fermata; bar 3 an eighth rest and three eighth notes F4; bar 4 a half note D4 tied to bar 5's half note D4, which has a fermata. [mutopia-941]
- Bar 1 is a full bar of 2/4 beginning with the rest (no pickup): the downbeat is silent. [mutopia-941]
- Violin II, viola, cello and bass have the same rhythm (rest, three eighths, fermata half note; tie bars 4-5), in octaves; the clarinets play it too (written in B♭). [mutopia-941]
- In bars 1-5 flutes, oboes, bassoons, horns, trumpets and timpani rest: full-bar rests `R2` in bars 1, 3 and 4, and half rests with fermatas in bars 2 and 5 (`r2^\fermata`, e.g. trombec.ly line 10: `R2 r2^\fermata R2 R2 r2^\fermata`) (deeper-silent-start). [mutopia-941]
- Horns vs trumpets (fact-check item 6, settled 2026-11-29 from the source): trombec.ly is the trumpet part (file name trombec, i.e. Trombe in C; `\key c \major`; a separate horn part exists, cornies.ly), but its staff label is copied from cornies.ly as "Corni in Es.", so the source labels two staves "Corni in Es.". The text names neither instrument; nothing in text.md depends on it. [mutopia-941]
- A bar of silence is written as a whole rest whatever the metre (the source's `R2` full-bar rests); general notation practice, not a cited claim beyond the source. [mutopia-941]
- Tap round: eight notes in bars 1-5 (G G G, E♭, F F F, D tied): eight taps. [mutopia-941]

## Teaching statements (definitions, not historical claims)

Standard notation, not cited to a source; checked by the blind notation reviewer (2026-11-29).

- Note values halve: whole = 2 halves = 4 quarters = 8 eighths = 16 sixteenths (= 32 thirty-seconds); a dot adds half the value; a tie joins two notes of the same pitch into one sound; a fermata means hold longer than written.
- In 4/4 a beat lasts as long as a quarter note; the bottom 4 of a time signature means a quarter note gets one beat.
- Note shapes: quarter note a filled head with a stem; eighth note one flag or one beam; sixteenth note two flags or two beams; half note an open head with a stem; whole note an open head with no stem; a dot just after the head adds half.
- Rest shapes: quarter rest a zigzag; eighth rest like a small 7 with a dot at its top; whole rest a small block hanging from a line (also used for any full bar of silence, whatever the metre); half rest a block sitting on the middle line.
- Fermata: a curve over a dot, above a note or rest: hold it longer than written, until the conductor or player moves on.
- Tie vs slur: a curve between two notes of the same pitch is a tie (one sound, hold); a curve over notes of different pitches is a slur (play smoothly).
- Grace notes printed as appoggiaturas fall on the beat and take time from the following note.
- Repeat sign: a double bar line with two dots; the players go back (here to bar 1) and play the passage again.
- Counting syllables: "ONE and two and" for eighth notes in 2/4; "ONE e and a, two e and a" for sixteenth notes (common teaching practice in English; deeper-counting).

## Practice round, bar 7 (added 2026-11-29, course-review TRANSFER.md should-fix: a mixed rhythm counted before hearing)

- K. 525 bar 7, Violin 1: eighths A5, G5 (beat 1), dotted quarter G5 from beat 2 to the middle of beat 3, eighths B5, A5,
  G5. Render notes.json (work/classical-style/ekn-allegro): A5 10286-10500, G5 10500-10714, G5 10714-11357 (643 ms =
  1.5 beats of 428.6), B5 11357, A5 11571, G5 11786; engraving (course k525-score.svg, measure lmq94ym, staff 1): six
  notes, one dot, no rest, two beams. Clip 10.286-13.714 = bars 7-8.

## Basics additions (week 1, 2026-11-29)

- Stem rule: below the middle line, stem up on the right of the head; on or above it, stem down on the left; the
  direction does not change the sound; with two voices on a staff, stem direction shows the voice. (Teaching
  statement.) Examples: K. 525 Violin 1 bars 1-2, quick notes on or above the middle line, stems down; Symphony No. 5
  first violins, G4 on the second line, stems up. [MEASURE.md "Basics additions"]
- Value chart: whole = 2 halves = 4 quarters = 8 eighths = 16 sixteenths; flags or beams: one eighth, two sixteenth,
  three thirty-second. (Teaching statement, as above.)
- Rest chart: whole rest a block hanging from the fourth line (also a whole bar of silence in any metre); half rest the
  block sitting on the middle line; quarter rest a zigzag; eighth rest a 7 with one dot; sixteenth rest with two.
  (Teaching statement.)
- Full score: every instrument or pair on its own staff, flutes at the top to double basses at the bottom (the
  sym5score staff names); a part is one player's staff only; a long silence in a part is often one bar with a number
  over it (a multi-bar rest). (Staff order from lesson.json score_staves; the multi-bar rest [wiki-rest]: "indicated by
  a number printed above the musical staff", fact-check 2026-12-01. Since course-review d684816 that sentence follows
  the two plates, as its own paragraph, and says those pages do not show one.)
- Practice habit: clap the rhythm while counting aloud before pressing play. (Teaching advice.)

## Practice rounds 6-7 (2026-11-29)

- K. 525 bar 5, Violin 1: after the eighth-note chord an eighth rest, then the dotted G on beat 2. [score.svg rest
  E4E6; notes.json; MEASURE.md "Practice rounds 6-7"]
- K. 525 bar 9, Violin 2: the first chord (D4, B3, below the staff) stem up; the eighth notes C5 and D5 (above the
  middle line) stems down. [score.svg stems; MEASURE.md "Practice rounds 6-7"]

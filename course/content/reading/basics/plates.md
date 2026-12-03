# Plates for "Reading music: the basics" (reading lane, 2026-11-29)

The exact musical content of every plate on the basics page, for studio to engrave. Pitches in scientific notation
(C4 = middle C). Durations: w whole, h half, q quarter, e eighth, s sixteenth; a trailing "." is a dot. "|" is a bar
line. "♪" = render a sound (piano, 72 BPM unless the plate says otherwise; 0.5 s of silence at the start) and write
note timings. "tap" = each note playable alone. Labels are text placed under or over a note; their strings become
i18n keys `basics.plate.<id>.<n>` (EN given here). No title, no instrument name, no bar numbers unless a plate asks
for them. Width: as narrow as the content allows, at most 720 px at the page's plate scale.

Made-up examples are written for this page; crops come from engravings the track already uses (their own sources and
licences apply, see the lesson's SOURCES rows).

## A. The page and the staff

**p-staff** — one empty five-line staff, no clef. Labels left of the lines: "line 1" (bottom) to "line 5" (top);
right of the spaces: "space 1" (bottom) to "space 4". Arrow at right: "higher".

**p-bars** — treble clef, 4/4. | C5 q, D5 q, E5 q, F5 q | G5 h, G5 h || A5 q, G5 q, F5 q, E5 q | C5 w |. (a double bar
after bar 2, a final bar line after bar 4). Labels: "bar line" over the first bar line (above, so it does not collide with the next label in ES), "double bar line" under the
double bar, "final bar line" under the last. ♪

**p-steps-leaps** — treble clef, no time signature, quarter notes: C5 D5 E5 (bracket "steps") then C5 E5 G5
(bracket "leaps"). ♪ tap

**p-system** — crop: Mozart K. 265 theme, the first two lines as engraved for lesson 1 (studio's k265-theme), with
two arrows drawn in the margin: across line 1 left to right, then a return arrow to the start of line 2.

**p-top-of-page** — crop: the waltz's first line as engraved for lesson 7 (title area, composer, the *Tempo giusto*
marking, first bars). Labels: "title", "composer", "tempo word", "clef", "key signature", "time signature".

## B. Note names

**p-keyboard** — a one-octave-and-a-bit keyboard strip (SVG drawing, not engraving), C4 to E5, white keys labelled
C D E F G A B C D E (ES: do re mi fa sol la si do re mi); C4 marked "middle C". The black keys unlabelled.

**p-treble-names** — treble clef; whole notes D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5, each named under it. tap

**p-bass-names** — bass clef; whole notes F2 G2 A2 B2 C3 D3 E3 F3 G3 A3 B3, each named under it. tap

**p-treble-lines** — treble clef; whole notes on the lines only: E4 G4 B4 D5 F5, named. tap

**p-treble-spaces** — treble clef; spaces only: F4 A4 C5 E5, named. tap

**p-bass-lines** — bass clef; lines only: G2 B2 D3 F3 A3, named. tap

**p-bass-spaces** — bass clef; spaces only: A2 C3 E3 G3, named. tap

**p-landmarks** — grand staff (brace, treble over bass), whole notes as chords in one column per landmark, with the
landmark drawn solid and labelled, others absent: treble G4 ("G: the treble clef's curl"), treble F5 ("F: top line"),
middle C written twice (C4 on one ledger line below the treble staff and one above the bass staff, label "middle C"),
bass F3 ("F: between the bass clef's dots"), bass G2 ("G: bottom line"). tap

**p-ledger** — two staves side by side, whole notes, each named under it. Treble clef: A5 (on one ledger line
above), C6 (on the second ledger line above), C4 (on one ledger line below), A3 (on the second ledger line below).
Bass clef: C4 (one ledger line above), E4 (second ledger line above), E2 (one ledger line below), C2 (second ledger
line below). tap

**p-grand-c** — grand staff; one bar, middle C as a whole note on one ledger line below the treble staff, then the
same C4 on one ledger line above the bass staff in the next bar. Label: "the same key".

**p-octave-nums** — grand staff; whole notes C2 C3 (bass), C4 (bass, ledger line above), C5 C6 (treble), named
"C2" ... "C6". tap

**p-clef-change** — crop: waltz bars 12-14, lower staff only (the small treble clef in bar 13 and the bass clef
after it), with the clefs circled. Source: lesson 7 story-3.

**p-8va** — crop: waltz bars 47-48 upper staff (the 8va bracket over the climb), bracket circled.

## C. Rhythm

**p-note-parts** — treble clef; one eighth note G4 with a flag, and two beamed eighths B4 C5. Labels: "head",
"stem", "flag", "beam".

**p-value-tree** — treble clef, every note on B4 (no percussion clef: it is never taught and looks like a repeat sign), 4/4, five rows aligned
so that equal times stack: row 1 w; row 2 h h; row 3 q q q q; row 4 eight e (beamed in pairs); row 5 sixteen s
(beamed in fours). Labels at the left: "whole: 4 beats", "half: 2", "quarter: 1", "eighth: ½", "sixteenth: ¼".

**p-rests** — treble clef, no time signature, the five rests spaced out: whole rest (hanging below line 4), half rest
(sitting on line 3), quarter rest, eighth rest, sixteenth rest. Labels: names and "4", "2", "1", "½", "¼" beats.
Extra labels on the first two: "hangs" and "sits".

**p-dots** — treble clef, 3/4 | G4 h. | then 2/4 | G4 q. G4 e | then | G4 e. G4 s G4 q | (the time signature changes
per bar). Labels: "3 beats", "1½ + ½", "¾ + ¼ + 1". ♪ (60 BPM)

**p-tie-slur** — treble clef, 4/4 | G4 h G4 h (tied) | then | G4 h A4 h (slurred) |. Labels: "tie: one note, held",
"slur: two notes, joined". ♪

**p-beams** — two bars: 4/4 | eight e on C5 D5 E5 F5 G5 F5 E5 D5, beamed in pairs, one pair per beat | and 6/8 |
six e C5 D5 E5 F5 G5 A5, beamed in two groups of three |. Labels: "4/4: beams show the
four beats", "6/8: beams show the two beats". ♪

**p-stems** — treble clef, no time signature, quarter notes C4 D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5 with stems up
below B4 and down from B4, label "middle line: stems turn here" above the B4. Then a bar with
two voices (from the waltz bar 9 idea, made up): upper voice E5 h D5 q (stems up), lower voice G4 h. (stems down),
label "two voices: stems show who plays what".

**p-timesigs** — eight short bars, each with its own time signature and one full bar of quarter or eighth notes on
B4: 4/4, C, 3/4, 2/4, 2/2, ¢ (cut time), 3/8, 6/8. Labels: "4 quarter beats", "4/4", "3 quarter beats", "2 quarter
beats", "2 half beats", "2/2", "3 eighth beats", "2 dotted-quarter beats".

**p-68** — treble clef, 6/8, two bars: | C5 e D5 e E5 e F5 q. | G5 q E5 e C5 q. |. Under bar 1: "1 2 3 4 5 6" in
small type, and above it "ONE" under 1 and "TWO" under 4. ♪ (dotted quarter = 60)

**p-pickup** — crop: Für Elise bars 0-2 (the two-note pickup E5 D♯5 and the bars after it), label "pickup" over bar 0
and "ONE" over the first beat of bar 1.

**p-triplet** — treble clef, 2/4 | C5 e D5 e E5 e F5 e | G5 A5 G5 as an eighth-note triplet (bracket "3"), then
F5 q |. Labels: "two eighths in a beat", "three in a beat". ♪

**p-fermata** — treble clef, 3/4 | C5 q D5 q E5 q | F5 h. with a fermata |. Label "hold longer". ♪ (render the
fermata held 1.8x)

**p-count** — treble clef, 4/4, one bar: s s s s | e e | q | q (G4 throughout). Under it the count: "1 e & a",
"2 &", "3", "4". ♪ (60 BPM)

## D. Sharps, flats, keys

**p-steps-kbd** — keyboard strip C4-C5 (SVG), arcs: D♯4-E4 "half step" and B4-C5 "half step" above the keys,
D4-E4 "whole step" below them (lesson 4's own examples: E to D♯, D to E). ES labels: "semitono", "tono".

**p-accidentals** — treble clef, 4/4, two bars: bar 1 = D5 q, D♯5 q (sharp printed), D♯5 q (no sign printed),
D♮5 q (natural printed); bar 2 = D5 h (no sign), D♭5 h (flat printed). Labels: "sharp", "still
sharp", "natural", "a new bar starts plain", "flat". ♪ tap

**p-scale-c** — treble clef, C4 D4 E4 F4 G4 A4 B4 C5 as quarter notes; under each gap "W" or "H": W W H W W W H. ♪

**p-scale-g** — treble clef, no key signature, G4 A4 B4 C5 D5 E5 F♯5 G5 with the sharp printed; the same W/H marks;
label on F♯: "the pattern needs F♯". Then the same scale with the one-sharp key signature and no printed sharp,
label "the key signature says it once". ♪

**p-sharps-order** — grand staff, key signature only, all seven sharps in order F C G D A E B in each clef, numbered
1-7 above.

**p-flats-order** — the same with seven flats B E A D G C F.

**p-keysigs** — treble clef, five key signatures in a row with the major key under each: none "C major / A minor",
one sharp "G major / E minor", two sharps "D major / B minor", one flat "F major / D minor", two flats "B♭ major /
G minor".

**p-major-minor** — treble clef, 4/4: | C5 q E5 q G5 h | C5 w | (label "C major") then | A4 q C5 q E5 h | A4 w |
(label "A minor: same signature, home A"). ♪

**p-double** — crop: waltz bar 2 (the F𝄪, F double sharp 4) and bar 79 upper staff (the B𝄫), labels "F double sharp =
G", "B double flat = A".

**p-intervals** — treble clef, harmonic (stacked) whole notes from C4: C4+D4 "2nd", C4+E4 "3rd", C4+F4 "4th", C4+G4
"5th", C4+A4 "6th", C4+B4 "7th", C4+C5 "octave"; then the same as melodic pairs of quarter notes. Small note under
the 3rd and 5th: "line to line", under the 2nd and 4th: "line to space". ♪ tap

**p-chord** — treble clef, 4/4 | C4+E4+G4 h (stacked) | C4 q E4 q G4 q E4 q | labels "chord", "broken chord". ♪

## E. Expression

**p-tempo** — treble clef, 4/4, one bar of quarter notes C5 D5 E5 F5, with "Allegro" and "♩ = 120" above the staff.
Label: "120 beats a minute: two a second". ♪ (at 120)

**p-dynamics** — treble clef, 4/4, six bars of one whole note C5 each, marked pp p mp mf f ff, then a bar with a
crescendo hairpin under four quarters and a bar with a diminuendo hairpin. ♪ (rendered with velocities 30, 45, 60,
75, 95, 115)

**p-artic** — treble clef, 4/4, | C5 q D5 q E5 q F5 q (slurred) | G5 q (staccato) G5 q (staccato) A5 q (accent) G5 q
(tenuto) |. Labels: "slur", "staccato", "accent", "tenuto". ♪

**p-accent-hairpin** — treble clef, 4/4, | C5 q, D5 q with an accent (>), C5 q, C5 q | G5 q F5 q E5 q D5 q under a
closing hairpin (diminuendo) |. Labels: "accent: one note" under the accented D, "hairpin: across several notes"
under the hairpin. Both are ">": the accent is small and sits on one note; the hairpin is long and spans several.
Sound: the accented note louder; the hairpin's four notes getting softer. ♪

**p-pedal** — grand staff, 3/4, two bars of a waltz bass (C3 q, E3+G3 q, E3+G3 q) with "Ped." under beat 1 of each
bar and "*" before the next "Ped.". Label: "down ... up".

**p-fingering** — treble clef, C4 D4 E4 F4 G4 quarter notes with fingering 1 2 3 4 5 above. Label: "1 = thumb".

**p-ornaments** — treble clef, 4/4 | grace note D5 before C5 h, C5 h | E5 h with an upper mordent (the waltz's sign,
no stroke: played E F E, a quick turn to the note above and back), D5 h | C5 w with trill (C and the note above, D,
alternating fast) |. Labels: "grace note", "mordent", "trill". ♪

## F. Road map

**p-repeat** — crop: Für Elise bars 7-10 as engraved for lesson 4 (the end of the first strain with the "1." and
"2." brackets and the repeat bar line). Labels: "play 1. the first time", "skip to 2. the second time".

**p-dc-ds** — made up, treble clef, 4/4, eight bars on one line, whole notes so the signs read clearly: bar 1 C5,
bar 2 D5 with a segno over its start, bar 3 E5, bar 4 F5 with "Fine" over its end and a "To Coda ⊕" mark, bar 5 G5,
bar 6 A5 with "D.S. al Coda" at its end, then a gap and "⊕ Coda" over bar 7 G5 and bar 8 C5 with a final bar line.
Under the plate, a row of bar numbers in playing order: "1 2 3 4 5 6 | 2 3 4 | 7 8". A second, simpler line:
four bars C5 D5 E5 F5 with "Fine" at the end of bar 2 and "D.C. al Fine" at the end of bar 4; playing order
"1 2 3 4 | 1 2". ♪ (both lines, in playing order)

## G. Kinds of score

**p-full-score** — crop: Symphony No. 5 opening as engraved for lesson 3 (12 staves, bars 1-5) at small size, the
staff names visible.

**p-part** — K. 525, violin 1, bars 1-4 alone on one staff, with "Violin 1" at the start and "Allegro" above (from
the lesson 3 engraving's first staff).

**p-lead-sheet** — the tune readers know from lesson 1 (the French song "Ah, vous dirai-je, maman", traced to the
1760s [henle-hn165], public domain; Mozart's K. 265 theme; chord names ours), as a lead sheet: one treble staff, 2/4, no key signature, the tune only (no left
hand), chord names above the staff. Bars: | C5 q C5 q | G5 q G5 q | A5 q A5 q | G5 h | F5 q F5 q | E5 q E5 q | D5 q D5 q |
C5 h |. Chords: bar 1 C, bar 2 C, bar 3 F, bar 4 C, bar 5 F, bar 6 C, bar 7 G7, bar 8 C. Title above: "Ah, vous
dirai-je, maman". ♪ (tune with plain block chords, 72 BPM)

## H. Lesson 0: a first look at a score (studio, director 2026-12-01, from owner feedback)

**p-pulse** — treble clef, 4/4, | C5 q C5 q C5 q C5 q | C5 q C5 q C5 q C5 q |. Under each note a tap tick; the tick
under each ONE (beat 1 of each bar) taller and heavier. Labels: "ONE" over each heavy tick, "beat" under the first
tick. ♪ (72 BPM) tap

**p-staff-graph** — as p-staff (five lines, "line 1" to "line 5" and "space 1" to "space 4" counted from the
bottom), plus an arrow up at the right ("higher") and an arrow along the bottom, left to right ("later"). Silent.

**p-line-space** — treble clef, no time signature, two whole notes: E4 (the line runs through the head) labelled
"on a line", then F4 (the head sits between two lines) labelled "in a space". No note names. ♪ (72 BPM) tap

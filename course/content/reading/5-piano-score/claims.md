# Claims: Reading music, lesson 5 (Bach, Prelude in C, BWV 846)

Written 2026-11-29. One claim per line with its source id (lesson.json `sources`). "score" claims are read from the
engraving source `course/work/how-to-listen/bwv846/wtk1-prelude1.ly` (Mutopia 5, right hand written out an octave up)
and checked against the drawn `score.svg` (Verovio) and `sync.json`; times are in MEASURE.md. Sources opened
2026-11-29. Updated 2026-11-29 after the fact-check and the blind notation review (handoff/lanes/reading-music-work/reviews/L5.md).

## History and recording

- The prelude is the first of *The Well-Tempered Clavier*, Book I, 1722; lesson.json "composed" says "by 1722" (the date of the collection, not of this piece's writing). [wiki-bwv846] (chapter 0 claim, reused)
- The prelude is 35 bars long and consists mostly of broken chords. [wiki-bwv846]
- In Bach's time "clavier" meant keyboard instruments, namely the harpsichord, the clavichord and the organ. [wiki-wtc] (the page also names the regal and the fortepiano; the text says "such as")
- *The Well-Tempered Clavier* circulated widely in manuscript; printed copies were not made until 1801, 51 years after Bach's death, by three publishers almost simultaneously in Bonn, Leipzig and Zurich. [wiki-wtc]
- "For almost eighty years this music existed only in handwriting: Bach's own manuscript and copies made by hand, which circulated widely" (1722 to 1801 = 79 years); "first printed in full only in 1801". [wiki-wtc, wiki-bwv846]
- The whole recording lasts 2:43 (Wikimedia Commons file; the sync's end of track is 162.92 s). [media row rec-ishizaka-wtc1-p1, Commons; MEASURE.md]
- Kimiko Ishizaka's recording was released in 2015 (press release dated Cologne, 19 March 2015; Commons date 19 March 2015) under Creative Commons Zero. [owtc-press; media row rec-ishizaka-wtc1-p1]
- The instrument is a Bösendorfer (a Bösendorfer 280, provided by the manufacturer; recorded at Teldex Studio, Berlin), a modern grand piano. [owtc-press]
- Some earlier editions contain an extra bar between bars 22 and 23, known as the "Schwencke measure". [wiki-bwv846]
- In an edition with that bar, every bar number from 23 on runs one ahead of this score (derived: one bar inserted between 22 and 23 shifts every later number by one). [wiki-bwv846; derived]
- This engraving and Ishizaka's recording have 35 bars, without that bar. [mutopia-5; course/content/how-to-listen/MEASURE.md "Score sync", which matched all 35 bars to the recording]
- An early version of the prelude, BWV 846a, is in the Klavierbüchlein für Wilhelm Friedemann Bach, Bach's son; *Klavierbüchlein* = "little keyboard book" (German Klavier, keyboard; Büchlein, little book). [wiki-bwv846]
- Gounod improvised the melody; his future father-in-law Pierre-Joseph-Guillaume Zimmerman transcribed the improvisation and arranged it in 1853. [wiki-ave-maria]
- Gounod's piece was first published in 1853 as "Méditation sur le 1er prélude de piano de S. Bach", with the superimposed melody for solo violin. [wiki-ave-maria]
- Gounod superimposed his melody over an only very slightly changed version of Bach's prelude. [wiki-ave-maria]
- In 1853 it also appeared with words from Alphonse de Lamartine's poem "Le livre de la vie" (arrangement for violin or cello with piano and harmonium), so 1859 was not the first version with words. [wiki-ave-maria]
- In 1859 Jacques-Léopold Heugel published the version with the Latin "Ave Maria" text, the one that became popular. [wiki-ave-maria]
- The edition of the prelude Gounod used contains the Schwencke measure. [wiki-bwv846]

## Notation (general)

- A grand staff is a treble-clef staff above a bass-clef staff, joined at the left by a line and a brace. [omt-grand-staff]
- A brace joins the staves of one instrument, such as a piano (text: "to show that one player, at one instrument, plays both"). [wiki-staff] (omt-grand-staff says only that the staves are connected by a line and a brace)
- Which staff a note is written on, with that staff's clef, fixes where it sits; in a piano score the staff usually tells which hand plays it (bar 33's right hand is in the upper staff although it is written in bass clef; bar 1's middle C is in the lower staff, bar 15's in the upper). [omt-grand-staff; mutopia-5]
- Typically the pianist plays the bass-clef staff with the left hand and the treble-clef staff with the right. [omt-grand-staff]
- Middle C sits in the middle of the grand staff, between the treble and bass staves. [omt-grand-staff]
- A ledger line notates pitches above or below the lines and spaces of the staff. [wiki-ledger]
- Middle C is written on a ledger line below the treble staff or above the bass staff. [omt-grand-staff] (the page discusses ledger-line notes below the treble staff and above the bass staff; positions are standard: treble bottom line E4, bass top line A3)

## What the score shows (score source, Mutopia 5)

- Upper staff in treble clef, lower staff in bass clef; time signature 4/4 (`\time 4/4`), drawn in the studio engraving (sha 0328c52) as C, common time (score.svg: two g.meterSig, one per staff of system 1, both the SMuFL timeSigCommon glyph E08A); no key signature (C major). [mutopia-5; score.svg] C is the sign for 4/4, common time (taught in lesson 3's Deeper). [wiki-timesig]
- The drawn engraving joins the staves of every system with a brace (Verovio grpSym in each of the 12 systems). [mutopia-5 as engraved in score.svg]
- 12 systems of 3 bars (the last holds bars 34-35); the first system has no bar number; bar numbers printed above the first bar of systems 2-12: 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34 (score.svg mNum). Bar 19 and bar 22 each open a system. [mutopia-5 as engraved]
- Bars 1-32: each half bar = lower staff, lower voice: one half note; upper voice: sixteenth rest, dotted eighth tied to a quarter; upper staff: eighth rest, then six sixteenths (the three right-hand notes twice). Bars 33-34: upper staff one eighth rest, then fourteen sixteenths. [mutopia-5] Stems in the studio engraving (sha 0328c52; the older engraving crossed them, so the text then stated none): in bars 1-32 every lower-staff bass half note (64, layer 2) has its stem down and every note of the held upper voice (64 dotted eighths, 64 tied quarters, layer 1) its stem up, checked from each stem path's far end against its notehead's y (build.json: layer1_up 134, layer2_down 64). Text: the bass half note "with its stem down", "the note held above it has its stem up" (read-aloud, deeper-voices). [score.svg]
- So the pattern is eight notes, played twice per bar; each bar's notes are five notes from the bottom (bar 2: C4 D4 A4 D5 F5, D twice an octave apart). [mutopia-5]
- "Almost every bar is one chord" (hero): bars 1-32 are one broken chord each; bars 33-34 break the pattern and bar 35 is one struck chord. [mutopia-5]
- Bars 1-3, right hand: the new notes of bar 2 start with A4 at 6.281 (just after the bar line at 5.747) and those of bar 3 with G4 at 10.530 (bar line 9.979). [mutopia-5; sync.json, MEASURE.md]
- Bars 1-32: the bass half note is the only hollow notehead in each half bar. [mutopia-5]
- Every bar 1-35 has a different set of pitches from the bar before (sync.json note sets per bar). [mutopia-5]
- Bar 1: C4 E4 (lower staff) G4 C5 E5 (upper). Bar 2: C4 D4 / A4 D5 F5. Bar 3: B3 D4 / G4 D5 F5. Bar 4: C4 E4 / G4 C5 E5. [mutopia-5]
- Bar 1 to bar 2: bass C stays; E→D, G→A, C→D, E→F, each one step. [mutopia-5]
- Bar 1's middle C (left hand) is on a ledger line above the lower staff; E4 is on the second ledger line above it. [mutopia-5; score.svg ledgerLines above, staff 2, bars 1-9]
- Bars 1-9: the left hand's notes reach above the lower staff and need one or two ledger lines (C4, D4, E4 above; B3 in the space above the top line). [mutopia-5; score.svg ledgerLines above staff 2 in bars 1-9 only]
- Bar 10: the lowest note is D3, on the middle line of the bass staff; staff 2 has no ledger lines from bar 10 to bar 31; ledger lines below staff 2 in bars 32-35. [mutopia-5; score.svg]
- Bar 5: the right hand's top note A5 sits on a ledger line above the upper staff. [mutopia-5; score.svg ledgerLines above staff 1 bar 5] (cue only)
- Bar 15: E3 G3 (lower) C4 G4 C5 (upper); its third note is C4, the first note of the upper staff, on one ledger line below it. [mutopia-5]
- Bar 16: E3 F3 (lower) A3 C4 F4 (upper); A3 on the second ledger line below the upper staff. Bar 17: D3 F3 / A3 C4 F4. [mutopia-5]
- Bars 21, 22, 23: lowest notes F2, F♯2, A♭2. [mutopia-5]
- Bass (lower voice) bars 11-19: G3 G3 F3 F3 E3 E3 D3 G2 C3: down by step from 11 to 17, a leap to G2 in 18, C3 in 19. [mutopia-5]
- Bar 19: C3 E3 / G3 C4 E4, the C major chord with its bass an octave below bar 1's C4. [mutopia-5]
- Bars 24-31: the lowest note is G2, the bottom line of the bass staff (the pedal point of chapter 0). [mutopia-5; chapter 0 claim]
- Bar 32: the bass drops to C2, on the second ledger line below the bass staff; C2 is the lowest note in the piece and the bass stays on C2 to the end (re-struck in each bar, not tied). [mutopia-5]
- Bar 33: the right hand plays F3 A3 C4 F4 C4 A3 C4 A3 F3 A3 F3 D3 F3 D3 (climbs, then runs down); bar 34: G4 B4 D5 F5 D5 B4 D5 B4 G4 B4 D4 F4 E4 D4. [mutopia-5]
- The engraving switches the upper staff to bass clef for bar 33 (a small clef just before it) and back to treble for bar 34, with a small treble courtesy clef at the end of system 11 (bars 31-33) before system 12 opens in treble (source comment: "easier to read"). [mutopia-5; score.svg clef changes in staff 1]
- In bass clef bar 33's highest right-hand notes go above the staff: C4 on the first ledger line, F4 in the space above the second ledger line (E4). [standard clef positions; sync.json midi 60, 65 staff 1]
- In treble clef bar 33's F3 would sit on the third ledger line below and D3 on the fourth; in bass clef D3 is the middle line. [standard clef positions]
- Bars 33-35: the bass (lower voice) is a whole note C2 in each bar. [mutopia-5]
- Bar 35: one chord, C2 C3 (lower) E4 G4 C5 (upper), whole notes. [mutopia-5]
- The source file (Mutopia's typesetting; Mutopia lists its source edition as "Unknown") marks the last chord with a fermata in both staves (upper: `\fermata`; lower: `_\fermata`). The studio engraving (sha 0328c52) draws both (score.svg bar 35: g.fermata f1iwt5eq at y 56140, under the upper staff's bottom line at 55998 and its chord E4 G4 C5; g.fermata nnxkjev at y 58300, under the lower staff's low C2 at 58158; both the SMuFL fermataBelow glyph E4C1, an upside-down fermata). Text: "one in each staff of bar 35, upside down under the notes". [mutopia-5; score.svg]
- The source marks the upper chord `\arpeggio` (also the lower staff's c1 and c, line 141 and 182); the engraving draws one wavy line (g.arpeg g1np3qyd, wiggle glyphs EAA9, no arrowhead) at x 6733, just left of the upper chord's noteheads (x 6823), spanning the upper staff only. Text: "In the upper staff, a wavy line stands just before the chord". [mutopia-5; score.svg]
- A wavy vertical line in front of a chord marks a rapid arpeggiated (rolled) chord, typically played from the lowest note to the highest. Text: "play its notes quickly one after another, from the bottom". [wiki-arpeggio, section "In musical notation", opened 2026-11-29]
- Bar 34 is slower: 5.56 s against 4.23-4.80 s for the earlier bars; its notes are still written as sixteenths (r8 then fourteen 16ths). [MEASURE.md, from sync.json; mutopia-5]
- Recorded July 2014 at Teldex Studio, Berlin; released March 2015 (CC0) [hugill-owtc, owtc-press]. Director ruling 2026-11-29: "recorded 2014" where a recording date is shown.

## Practice round, bar 9 bass clef (added 2026-11-29, course-review TRANSFER.md should-fix 4)

- Bar 9, lower staff: A3 and C4 (sync notes j12yneb9 35.712 A3, bbjsu8w 36.003 C4; measures vt1x16x at 35.712, bar 10 at
  40.06); engraving measure vt1x16x staff 2: six notes (A3 twice, C4 four times, tied), ledger lines, no clef change.
  Bass clef: A3 top line, C4 one ledger line above. Clip 35.68-40.0.

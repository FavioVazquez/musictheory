# Claims: Reading music, lesson 7 (Chopin, Waltz in C-sharp minor, Op. 64 No. 2)

Written 2026-11-29. One claim per line with its source id (lesson.json `sources`). "score" claims are read from studio's
engraving `work/reading/waltz-op64-2/index/score.svg` (studio 414579c, sha256 1a73d197…; source id
score-chopin-op64-2-pdmx) and checked against `sync.json` (seconds; studio 414579c, sha256 c0260a71…; re-checked
2026-11-29, MEASURE.md "Re-checked for studio 414579c"); times and rows are in MEASURE.md. Edition facts not in the engraving come
from studio's bar-by-bar check of the first edition, `handoff/lanes/
studio-reading/chopin-edition-check.md` (source brandus-1847; Breitkopf 1878 = bh-1878). Web sources opened 2026-11-29
(through a fetch agent; quotes below are what it returned). Review fixes applied 2026-11-29 (reviews/L7.md fact-check
1-6, notation 1-17, course-review S3, S4, N2); wiki-acciaccatura, wiki-mordent, wiki-form, wiki-octave opened that day.

## History, edition, recording

- Composed 1846–47. [wiki-op64-2 infobox "Composed 1846–47"; imslp-op64 "Year/Date of Composition 1846–47"]
- Printed in Paris in 1847 by Brandus et Cie, the second of three waltzes, Op. 64. [wiki-op64-2 "Published 1847", "Publisher Paris: Brandus et Cie", "the second of the three waltzes of his Opus 64"; imslp-op64 "First Publication 1847"; brandus-1847 title page "TROIS VALSES pour PIANO par F. CHOPIN", "Op: 64", "No 2"]
- "First French edition" (text, deeper-edition; lesson.json score label and source texts): Brandus's Paris print was one of three first editions; Breitkopf & Härtel (Leipzig, 1847) and Wessel (London, 1848) issued first editions too. [brandus-1847; Chopin Institute's list of first editions, https://chopin.pl/list.en.html, as cited by the fact-check 2026-11-29 (also ACO); not reopened by the writer. The text names only the French one.]
- Plate number "B. et Cie. 4743"; imprint Maison Mce Schlesinger, Brandus et Cie Successeurs. [brandus-1847, per the edition check; IMSLP #400822 verbatim: "Paris: Brandus, n.d.[1847]. Plate B. et Cie. 4743." (confirmed by the fact-check, 2026-11-29)]
- Dedicated to the Baroness Nathaniel de Rothschild (Charlotte de Rothschild); title page "à Madame la Baronne Nathaniel de Rothschild". [brandus-1847 (edition check's reading of the BnF scan); wiki-op64-2 "Chopin dedicated it to Madame Nathaniel de Rothschild"; imslp-op64 "à Mme la Baronne Charlotte de Rothschild (1825–1899)"]
- The score was engraved for this course from a public-domain transcription (PDMX, Zenodo 15571083, file marked CC0) and checked/corrected bar by bar against the 1847 print. [score-chopin-op64-2-pdmx; studio build.json "source", "edition"; edition check]
- Chopin died in Paris in 1849 (17 October 1849), two years after the waltz was printed (1847). [wiki-chopin "Died 17 October 1849 (aged 39) Paris, France"; wiki-op64-2]
- Musopen's "Set Chopin Free" project recorded Chopin's music for free release (release into the public domain announced; source text no longer says "CC0 public domain dedication"). [ks-set-chopin-free; Open Culture 2013, https://www.openculture.com/2013/09/set-chopin-free.html "released into the public domain"]
- The recording is dated "about 2014". [Wikimedia Commons file page "circa 2014", per the fact-check 2026-11-29] The track's rec line (Gurevich, about 2014, CC BY 4.0 credit) is the brief's wording; the licence conflict (Commons PD Mark / CC0 MP3 vs IMSLP CC BY 4.0) is noted in the plan §4 and handled by the lane's SOURCES row.
- The whole recording lasts 3:50 (230.1 s). [studio spec row H: "230.1 s"; plan §4 "(3:50)"]
- Form A B C B A B. [wiki-op64-2 "The overall layout of the piece is A B C B A B."; confirmed bar by bar from the score, MEASURE.md "How the form was read"] (Optional fact-check note, not used in the text: Wikipedia also calls the form a rondo resembling the waltz's ternary structure; left out as a term a beginner does not need here.)
- Musicians label sections with letters: a new letter for new music, the same letter when music returns. [wiki-form, section "Labeling": "The first statement of a musical idea is designated A. Subsequent contrasting sections are labeled B, C, D, and so on."]
- The middle section is in D-flat major in the score (five flats); Wikipedia calls it C♯ major, "enharmonic equivalent" D♭ major. [score; brandus-1847 "Più lento (bar 65): 5 flats"; wiki-op64-2 "Theme C più lento (slower) — a sostenuto in the parallel key of C♯ major (D♭ major, enharmonic equivalent to C♯ major)"]
- The 1847 print uses five flats for the middle section and prints no C-flat there. [brandus-1847]
- The 1847 print has no repeat signs or endings; double bar lines only at 64|65, 97|98 and the final bar 193. [brandus-1847 "Repeats, endings. None. Double bars at 64|65 and 97|98 (with the key changes); final bar at 193."; score.svg]
- Three editorial readings kept: G natural in bar 94 (beats 1 and 3) and bar 97 (last note), where the first edition prints no natural (Breitkopf 1878 prints one); the A4 in bar 190's beat-3 left-hand chord (A3 D4 A4), absent in the first edition at 190 but present in the five other places the bar occurs (45, 61, 110, 126, 174; all six bars identical in both staves in score/sync: right hand A4 B4 C♯5 D5 E5 F♯5, left hand F♯2 then A3 D4 A4 on beat 3) and in Breitkopf 1878. [brandus-1847; bh-1878; edition check §1 rows 94, 97, §4 row 190, §5 item 8 (which lists four statements; bar 45 checked here in score/sync)] Text: "G naturals in bar 94 (beats 1 and 3) and bar 97 (last note), where the print has no natural sign, and the upper A (A4) in the left hand's chord on beat 3 of bar 190 ... (bars 45, 61, 110, 126 and 174)". Bar 94's G naturals are in the lower staff (G4 with E4 and D♭5 on beat 1, printed natural; G4 with B♭4 and E5 on beat 3; render 138500 / 139500 ms).
- Story-4: bar 97's G natural is "added by a later editor; the first print has no natural there". [brandus-1847 (no natural at bar 97); bh-1878 (prints one); edition check §1 row 97]
- Breitkopf & Härtel 1878 is a later edition (collected works, Band IX); the date is IMSLP's bracketed "n.d.[1878]"; plate C. IX. 6-8, pp. 34-45. [bh-1878, IMSLP #114892 per the fact-check 2026-11-29]
- The score counts the pickup as bar 0, so the last bar is bar 193: 193 bars after a one-beat pickup (hero, story-5, read-aloud, description; lesson 4 taught that bar numbers start at the first full bar). [score.svg / sync measures 0-193; render bar 0 = 0-500 ms, one quarter]

## Notation (general)

- A waltz is a dance in triple metre, written in 3/4. [wiki-waltz] (lesson 3 claim, reused)
- A pickup comes before the first downbeat; the first full bar is bar 1. [wiki-anacrusis] (lesson 4)
- A key signature serves one major and one minor key; four sharps = E major / C♯ minor; the home note decides. [wiki-keysig; omt-minor] (lesson 4)
- Double sharp: raises a note by two half steps; F double sharp is enharmonically equivalent to G. [wiki-accidental "A double flat or double sharp would alter the pitch of a note by two semitones." "An F double sharp is a whole step above an F, making it enharmonically equivalent to a G."]
- Double flat lowers by two half steps (B𝄫 played as A). [wiki-accidental]
- Notes that sound the same but are spelled differently are enharmonic (C♯/D♭). [omt-halfsteps] (lesson 4's Deeper)
- Octave sign: a small 8 (often printed 8va) with a dashed line: play an octave higher than written, the dashed line showing how far. [wiki-octave "sometimes abbreviated 8a or 8va ... or simply 8 for the octave in the direction indicated by placing this mark above or below the staff"; "often a dashed line or bracket indicates the extent of the music affected"; "meaning "play this an octave higher than written""] This score draws the plain "8" (SMuFL E510), a dashed line and a short hook at the end (polyline); in 414579c all six signs sit on one line each (no "(8)" carry-over). [score.svg g.octave]
- Key change: a change of key in the middle of a piece, often shown by a new key signature, as at bars 65 and 98 here. [wiki-keysig; score] ("often": keys can also change without a new signature.)
- Upper mordent: a short squiggle above a note; a rapid single alternation: the written note, the note above it, the written note again. Names differ by period (in the 19th century "mordent" meant this sign and "inverted mordent" the lower one), hence "books and periods name these signs differently". [wiki-mordent "The mordent is thought of as a rapid single alternation between an indicated note, the note above (the upper mordent) or below (the lower mordent) and the indicated note again"; "the upper mordent is indicated by a short squiggle; the lower mordent is the same with a short vertical line through it"; "In the 19th century, however, the name mordent was generally applied to what is now called the upper mordent, and the lower mordent became known as an inverted mordent."] The course-review asked for "inverted mordent"; the cited source gives that name to the lower mordent, so the text says "upper mordent".
- A minor key lowers the third note compared with the major key on the same home note; so the minor and major chords on one home note differ in that one note (E vs F above C♯/D♭). [omt-minor; derived]
- C♯ major has seven sharps; D♭ major five flats. [wiki-keysig]
- Triplet: three notes in the time of two, marked 3. [wiki-tuplet] (Deeper; not fetched yet: fact-checker please open)
- A repeat sign is a double bar line with two dots that sends the player back to play a passage again. [wiki-repeat] (Deeper; not fetched yet: fact-checker please open)
- A grace note (small note, flag, slash through the stem) is played quickly, just before the main note or on its beat (players differ). [wiki-acciaccatura "It is written using a grace note (often a quaver, or eighth note), with an oblique stroke through the stem."; "Whether the note should be played before or on the beat is largely a question of taste and performance practice."]

## What the score shows (score.svg, sync.json)

- 3/4 printed once, at the start of the first line, after the key signature (two g.meterSig in bar 0, 3 over 4). [score] "Three quarter-note beats in every full bar": the pickup (bar 0, one beat), bar 64 (two beats), bar 65 (one beat) and the last bar, 193 (two beats in the render, 287000-288000 ms), are short. [render index/notes.json]
- Bars 1-4, lower staff: a single low quarter note on each ONE (C♯2, D♯2, G♯2, C♯3) and a chord of two or three notes on beats 2 and 3, quarter notes on one stem (bar 1 G♯3 C♯4 E4; bar 2 D♯3 A♯3 C♯4; bar 3 D♯3 G♯3 B♯3; bar 4 G♯3 D♯4, then G♯3 C♯4). The chords sit in the upper half of the staff and above it. [score]
- Bar 1's C♯2 sits on the second ledger line below the bass staff (E2 first ledger line, C2 second). [score; standard clef positions]
- Bar 0: right hand G♯4 alone, lower staff a quarter rest. [score]
- Bar 2: right hand F𝄪4 (printed x) + D♯5; left hand D♯2, then D♯3 A♯3 C♯4: letters D, F, A, C. [score; edition check §2 "F-double-sharp ... at bars 2, 18, 131 and 147 (RH Fx4 + D#5)"]
- F𝄪4 + D♯5 recur in bars 18, 131, 147. [score; edition check]
- F𝄪4 is written in the bottom space of the treble staff, D♯5 on the fourth line. [standard clef positions]
- Bar 1 to bar 2, right hand: E5 → D♯5 and G♯4 → F𝄪4, each down one half step (MIDI 76→75, 68→67). [score; sync]
- The last bar (193) starts with C♯7 (under the octave sign) in the right hand and C♯3 in the left at 224.148 s (beat 1); the last attack is G♯3 + E4 in the left hand on beat 2 (225.321 s), which with the C♯ make the C-sharp minor chord of bar 1 (G♯3 C♯4 E4). [score; sync]
- Four sharps at the start of every line (F, C, G, D places) except the four lines of the middle section, which open with five flats (lines starting at bars 68, 76, 84, 91); the change at bar 65 falls inside a line (61-67); the change at bar 98 falls at a line break (bar 98 opens line 98-103). [score 414579c: keySig per system]
- Cancelling naturals (scene 4 prose and keysig highlight, read-aloud, cues 76.423 and 116.5): at bar 65, after the double bar line, four naturals (cancelling F♯, C♯, G♯, D♯) then the five flats, on both staves; at the end of the line 91-97, after the double bar line that ends bar 97, five naturals then the four sharps, on both staves, a courtesy (warning) signature because bar 98 opens the next line, which starts with the four sharps. [score 414579c: keySig in bar 65 = E261 ×4 + E260 ×5; keySig in bar 97 after the barLine (x 19203-20572 vs 19001-19100) = E261 ×5 + E262 ×4; bar 98 keySig E262 ×4] A natural cancels a sharp or flat: lesson 4's term (lesson 4 scene 2). Not claimed: how the 1847 print lays out its naturals at bar 98 (the studio's note says the print has cancelling naturals; the text describes only our engraving).
- Every line after the first starts with a bar number (g.mNum at bars 7, 14, ... 191; none on the first line). [score]
- From bar 33, each right-hand bar is six eighth notes under one beam. [score: g.beam of 6 noteheads; render 250 ms each]
- Bars 33-36 begin on G♯5, F♯5, E5, D♯5; each bar opens with an up-and-back turn then falls (33: G♯5 A5 G♯5 F♯5 D♯5 G♯4; 34: F♯5 G♯5 F♯5 E5 C♯5 G♯4; 35: E5 F♯5 E5 D♯5 B♯4 F♯4; 36: D♯5 E5 D♯5 C♯5 A4 E4). [score; sync]
- Bars 36-39 begin on D♯5, C♯5, C♯5, G♯4 (practice). [score]
- The left hand keeps a low note and chords under the chains (e.g. bar 33 B♯2, then G♯3+D♯4 twice). [score]
- C♯7 (MIDI 97) is the highest note in the waltz; it occurs six times, bars 48, 64, 113, 129, 177, 193: the end of each half of B (33-48, 49-64) and of its returns (98-113, 114-129; 162-177, 178-193). [sync max; score]
- Written at sounding pitch, C♯7 would need five ledger lines above the treble staff (A5, C6, E6, G6, B6; C7 above the fifth). [standard clef positions]
- Octave signs over bars 47-48, 63-64, 112-113, 128-129, 176-177, 192-193; bar 47 written D♯5-G♯5 sounding an octave higher; bar 48's C♯ written C♯6 on the second ledger line, sounding C♯7; bar 48's other note, G♯4 on beat 3, is not under the sign (no oct.ges), hence "bar 47 and the high C♯ of bar 48". [score: g.octave, data-oct.ges; edition check §3 "8va. Bars 47-48, 63-64, 112-113, 128-129, 176-177 and 192-193"]
- Bar 64: the chain stops after the high C♯ (74.745 s); bar 65 is one beat long, a single F4 (76.423 s), a pickup into bar 66. [score; sync; render times] The text's "the music slows": bars 66-69 last 1.03-1.45 s against 0.75-0.87 s for bars 49-62. [sync measures]
- At bar 65, after the double bar line closing bar 64, the key signature changes mid-line to five flats (B♭ E♭ A♭ D♭ G♭) on both staves; they hold to bar 97; at bar 98, after the double bar line closing bar 97, four sharps return. [score; brandus-1847]
- Bar 66: bass D♭2 (MIDI 37, the same key as bar 1's C♯2), written in the space between the first and second ledger lines below the bass staff; chord A♭3 D♭4 F4 (56 61 65) vs bar 1's G♯3 C♯4 E4 (56 61 64). [score; sync] Neither C♯2 (bar 1) nor D♭2 (bar 66) carries a printed accidental: data-accid.ges s / f, from the key signatures (story-4 answer). [score]
- Bar 68: left hand D♭3 (middle line of the bass staff) with A3 natural. [score]
- Bar 97 ends on G4 with a printed natural (115.949 s); bar 98 begins on G♯4 (116.500 s), the chain of bar 33 again (bars 99-128 = bars 34-63). [score; sync; MEASURE.md form comparison]
- Bar 128 opens a line (414579c: mNum 128); its six eighth notes climb under an octave sign (g.octave owned by bar 128, over bars 128-129, one piece) to the high C♯7 on beat 1 of bar 129; then G♯4 on beat 3 of bar 129 (146.837 s), a pickup into bar 130 (read-aloud: "The line that starts at bar 128 opens with a climb under an octave sign, up to the high C♯ of bar 129. On bar 129's third beat a G♯ pickup leads into bar 130"). [score: mNum, g.octave, data-oct.ges; bars 99-128 = 34-63, so bar 128 is bar 63's climb; sync] (6c0423c: bar 129 opened a line and the sign was split, "(8)"; text corrected.)
- Bars 130-159 have the same notes as bars 1-30; bar 131 has the F𝄪. [score/sync comparison, MEASURE.md]
- Bars 162-193 follow bars 33-64 almost note for note (right hand identical; left hand differs in 163 and 193). [score/sync comparison]
- Six octave signs; pp at bars 49, 114, 178 (lesson 6's mark, mentioned as a landmark only); tempo words at 0, 65, 93, 98, 130, 162. [score: g.octave, g.dynam, g.dir; Chopin brief]
- Deeper: B♯3 in bar 3's left-hand chord (played as C); bar 14's right hand falls F𝄪5 (printed x), F♯5 (printed ♯), F♯5, E♯5 (printed ♯), E♯5, E♮5 (printed ♮), MIDI 79 78 78 77 77 76: a line falling by half steps keeping its letters, so E♯5 is played as F (77); B𝄫5 in bar 79 (played as A, MIDI 81); F♭5 in bars 96 and 97 (played as E, MIDI 76). [score; sync; edition check §2 "F-flat that is a real F-flat: bar 96 RH Fb5 and bar 97 RH Fb5"]
- Deeper: bar 85, eight notes under one beam with an 8 (in the time of the whole bar); bar 86, A♭4 G4 G♭4 with a 3, three in one beat. [score: g.tuplet glyphs E888, E883; render 187.5 / 167 ms]
- Deeper: grace notes (small noteheads, scale 0.54; flag and slash through the stem): B4 in bars 3, 4, 19, 20, 132, 133, 148, 149; G♯4 in bars 7, 8, 23, 24, 136, 137, 152, 153 (each before beat 2; render 29 ms); bar 89 a group of three, C5 D♭5 E♭5 (small noteheads, no flag or slash; render 83 ms each from beat 1). [score; render]
- Deeper: upper mordent (g.mordent, glyph E56C, a short squiggle with no vertical line) in bars 30, 81 and 159, over bar 30's F♯4 (fourth eighth note, 42.272 s), bar 81's D♭5 (95.295 s) and bar 159's F♯4 (190.171 s), placed by x position over the notehead. Bar 30: F♯, G♯ (from the key signature), F♯. [score; sync]

## Out of scope here (lesson 6)

Tempo words, rubato, dynamics, hairpins, slurs, staccato and accents, pedal: named only as landmarks ("lesson 6's
pp", "the tempo words"), never taught. The rubato note about the tap-along targets is in MEASURE.md only.

## Clef change (story-3, added 2026-11-29)

- Bar 13, lower staff: D♯3, then a small treble clef, the chord B3–D♯4–G♯4–B4, a rest, and a small bass clef that
  switches back before bar 14. [score-chopin-op64-2-pdmx; MEASURE.md "Clef change in bar 13"]
- The lower staff changes clef again in bars 76 to 79 (and 91, 97, 142). [score-chopin-op64-2-pdmx]
- Ledger-line counts (four above the bass staff for B4; one in treble for B3) follow from the clef positions (lesson 2).
- General statement (a clef holds until the next clef; clefs serve to keep ledger lines few): Wikipedia "Clef" (oldid
  1383997547) has only "Using different clefs for different instruments and voices allows each part to be written
  comfortably on a staff with a minimum of ledger lines"; the mid-staff change itself is shown by the score, not cited to
  the article.

## Read it cold (practice, added 2026-11-29)

- Bar 69 RH C, B♭, F; bar 72's second note a dotted quarter; bar 73 LH E natural against the key's E♭; bars 74-76 a
  closing hairpin (diminuendo). [score-chopin-op64-2-pdmx; MEASURE.md "Read it cold"]
- Treble clef: C5 third space, B4 middle line, F4 bottom space; bass clef: E3 third space (lesson 2's positions).

## Read it cold, bars 81-82 (practice, added 2026-11-29)

- Bar 81 beat 1: right hand F (top line, treble) over left hand D♭ (middle line, bass clef since the small clef at the
  end of bar 79), heads aligned. Bar 82 right hand: A♭ quarter, quarter rest, F quarter tied to bar 83's F half note.
  [score-chopin-op64-2-pdmx; MEASURE.md "Read it cold, rounds 9-10"]

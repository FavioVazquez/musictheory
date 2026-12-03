# Claims: Reading music, lesson 4, "Sharps, flats and keys" (2026-11-29)

One claim per line, with its source id(s) from lesson.json. "Score:" claims were read off the source file named in
brackets (Mutopia 931 LilyPond `fur_Elise_WoO59.ly`, sha256 828a7bd1b42e441fe1b0eb0389ba46f1502dab28bbe488389e635fb446ba7a67,
fetched 2026-11-29 from mutopiaproject.org/ftp/BeethovenLv/WoO59/fur_Elise_WoO59/; checked against the edition's own
PDF engraving, fur_Elise_WoO59-let.pdf, page 1). Bar numbers, and the signs as drawn, are those of the studio's engraving
work/reading/fur-elise (score.svg and notes.json; re-engraved at studio sha 0328c52 with the accidentals as the source prints them, re-checked 2026-11-29), which counts the second ending of the first repeat
as bar 9 where Mutopia's PDF counts both endings as bar 8 (see MEASURE.md "Bar map").

## Theory

- A sharp (♯) raises a note by a half step, to the very next key up [omt-halfsteps]
- A flat (♭) lowers a note by a half step, to the very next key down [omt-halfsteps]
- A natural (♮) cancels a previous sharp or flat [omt-halfsteps]
- An accidental applies to later notes on the same staff position for the rest of the bar; a bar line ends it, except across a tie [wiki-accidental]
- A courtesy (cautionary) accidental is a reminder the rules do not require: a sign repeated later in the same bar, or written in the next bar after the bar line has already cancelled the accidental [wiki-accidental]
- Notes spelled differently that sound the same (D♯, E♭) are enharmonic [omt-halfsteps]
- Notes before the first downbeat are a pickup (anacrusis); the first bar after it is bar 1 [wiki-anacrusis]
- With a pickup, the final bar, or the bar before a repeat sign, is shortened by the length of the pickup, so that together they make a whole bar [wiki-anacrusis]
- The key signature is written with the clef at the beginning of each line of music [puget-keysig]
- A key signature appears after the clef and before the time signature [omt-major]
- A key-signature flat or sharp applies to every note of that name, in every octave [omt-major, wiki-keysig]
- A key signature holds until it is changed; some pieces change their key signature partway through, and the new one holds from there on [wiki-keysig]
- An accidental overrides the key signature for that note until the bar line [wiki-accidental]
- C major has no sharps or flats in its key signature [puget-keysig, omt-major]
- Each major key shares its key signature with a relative minor; no sharps or flats can mean C major or A minor [wiki-keysig]
- C major and A minor use the same seven letter names with no sharps or flats, so neither has a key signature [wiki-keysig]
- One sharp: G major or E minor [wiki-keysig]
- Three flats: E-flat major or C minor [puget-minor-keysig, wiki-keysig]
- Compared with the major key on the same home note, a minor key lowers the third degree, and usually the sixth and seventh (natural minor) [omt-minor]
- The raised seventh (and sixth) degrees of minor are written as accidentals, not in the key signature [puget-minor-keysig]
- In A minor the raised seventh is G♯ (G raised by a half step, a half step below A) [puget-minor-keysig, omt-minor; Score: G♯ in bar 3, both hands]
- Pieces usually end on the tonic (the last note, and the lowest note of the last chord), which helps tell major from minor under a shared key signature [omt-minor]
- A pickup can start on a note other than the tonic: Für Elise starts on E, in A minor [mutopia-931, Score]
- A key: the notes a piece is built from, around one home note; major or minor (course glossary wording, copied word for word) [omt-major, omt-minor]
- Major and minor (glossary, course wording copied word for word): the two main kinds of chord and key in this music; lowering the middle note of a major chord by a half step makes it minor; minor keys often lower other notes of the scale as well [omt-major, omt-minor]

## Für Elise: history (deeper-title, track lede)

- The complete autograph is lost [henle-lvbwv, wiki-fur-elise]
- Nohl reported its heading as "Für Elise am 27 April zur Erinnerung von L. v. Bthvn" [henle-lvbwv, wiki-fur-elise]
- The year of the autograph was probably 1810 [henle-lvbwv]
- First printed in 1867 by Ludwig Nohl (Neue Briefe Beethovens), forty years after Beethoven's death [henle-lvbwv, wiki-fur-elise]
- Nohl said the piece came from the estate of Therese (von Droßdick, née) Malfatti [henle-lvbwv]
- Max Unger doubted Nohl read the dedication correctly ("Elise" rather than "Therese") [henle-lvbwv]
- Other candidates proposed: Elisabeth Röckel (Kopitz, questioned by Lorenz), Lisette (Elise) Barensfeld (Steblin); none settled [henle-lvbwv, wiki-fur-elise ("The identity of 'Elise' is unknown")]
- A 16-bar sketch of the opening tune survives from spring 1808 (Pastoral sketchbook); a fuller draft from (probably) spring 1810, BH 116 [henle-lvbwv]
- The piece is in A minor [mutopia-931 (subtitle "Clavierstuck in A Minor"), henle-lvbwv ("Bagatelle (a-moll)")]
- Mutopia 931 was typeset by Stelios Samelis from the Breitkopf & Härtel edition of 1888 and placed in the public domain [mutopia-931]

## Für Elise: what the score shows [mutopia-931, Score]

- No key signature (`\key a \minor`); time signature 3/8 on both staves
- Pickup: one eighth-note beat, two sixteenth notes E5, D♯5 (D♯ with a sharp); the left hand has an eighth rest under it
- Bar 1, top staff: E5 D♯5 E5 B4 D5 C5 (sixteenths); the D♯ carries a sharp again after the bar line; the D5 carries a natural
- E5 is the top space of the treble staff, D♯5/D5 the fourth line
- The tune swings E-D♯ five notes (pickup E D♯, bar 1 E D♯ E) before dropping to B4
- The first ONE (bar 1's downbeat) is the third note of the piece, E5; bar 2 starts on A4 (eighth), bar 3 on B4 (eighth)
- Bar 2: A4 eighth, sixteenth rest, C4 E4 A4; left hand A2 E3 A3 (first left-hand note of the piece: A2)
- Bar 3: top staff B4, rest, E4, G♯4, B4 (G♯4 on the second line, with a sharp); left hand E2 E3 G♯3 (with a sharp)
- Bar 4: C5, rest, E4, E5, D♯5: the swing restarts at the end of bar 4
- Bars 5 and 6 equal bars 1 and 2; bar 7: B4, rest, E4, C5, B4
- Bars 1 and 5: the left hand rests the whole bar; bars 2, 3, 4 (and 6, 7, 8): three rising sixteenths on the downbeat
- Bar 8 (first ending): a quarter note A4, in the second space; repeat dots send the player back to the start
- Bar 9 (second ending; bar 8 again in Mutopia's own PDF count): an eighth-note A4, a sixteenth rest, then three rising sixteenths B4 C5 D5 leading into bar 10 (notes.json 19167-20417 ms); the engraving prints the bar number 9 at the start of the second system
- Bar 14: rest, E5, E6, rest, rest, D♯5 (a leap up to a high E), the D♯5 with a sharp; the lower staff (treble clef) plays E5, D♯5 (with its own sharp, 26.042 s), E5 (score.svg measure tx40buy: two data-accid="s", one per staff)
- Bar 15, top staff: E5 eighth, rest, D♯5, E5, D♯5: two D♯s, one sharp, before the first (27.292 s); the second (27.708 s) has none, the sharp still holding until the bar line (score.svg measure w1rp3ts8: one data-accid="s" on the top staff, the second D♯ only a gestural data-accid.ges="s", nothing drawn), as Mutopia's LilyPond source and PDF write it. The lower staff of bar 15, in treble clef from the clef change at the end of bar 13 to the one in bar 16, also has a D♯5 with its own sharp (left hand, 26.875 s, before the top staff's two): two sharps drawn in the bar, one per staff, for three D♯s (score.svg measure w1rp3ts8: two data-accid="s"). Bar 16's D♯5 (28.125 s, top staff) has its own sharp after the bar line
- Bars 16 and 20 repeat bar 1's pattern, with sharp and natural (naturals in bars 1, 5, 16, 20)
- Sharps before G♯ in both hands: top staff bars 3 and 18; lower staff bars 3, 7, 18, 22
- Drawn accidentals in the studio engraving, pickup to bar 24 (score.svg g.accid with data-accid; 24 g.accid in all, two of them gestural data-accid.ges, not drawn): 22 signs: 17 sharps (11 before D♯s: top staff bars 0, 1, 4, 5, 14, 15, 16, 19, 20, lower staff bars 14 and 15; 6 before G♯s: top staff bars 3 and 18, lower staff bars 3, 7, 18, 22), 4 naturals (top staff bars 1, 5, 16, 20) and 1 flat (lower staff bar 24, the first B♭3). Two altered notes have no sign of their own, each left to the sign earlier in its bar on its staff: the second top-staff D♯ of bar 15 and the second B♭3 of bar 24. No courtesy accidental is drawn
- The second strain (bars 10-22, endings 23 and 24; repeat-start bar line at bar 10) is also repeated: its repeat goes back only to bar 10 (played order 10-22, 23, 10-22, 24 in notes.json)
- Bar 24 (second ending): top staff an eighth-note A4, then three sixteenth-note chords under C5 (E4 C5, F4 C5, E4 G4 C5); lower staff A2 E3 A3, then chords with B♭3, twice (a flat on the first only, as in Mutopia's source; the second, score.svg measure rs0rooa, carries only a gestural data-accid.ges="f", nothing drawn)
- The edition spells the neighbour of E as D♯ wherever it is E's neighbour (dis'' in the source, never ees''); an E♭ appears later only as a note of a B♭ chord, not as E's neighbour (blind notation review, 2026-11-29)
- An accidental holds for later notes on the same line or space, on the same staff, until the bar line: in bar 1 a later D on the fourth line would still be D♯ [wiki-accidental]

## K. 525 [mutopia-900 violin1.ly; kv-525]

- Key signature one sharp (`\key g \major`) on all four staves; the movement is in G major [kv-525, mutopia-900]
- Violin 1 bars 5-8: four dotted quarter notes, G5 (bar 5), F♯5 (bar 6), G5 (bar 7), F♯5 (bar 8); the F♯s carry no accidental (key signature); F5 is the top line of the treble staff
- Composed 1787 (entered in Mozart's catalogue 10 August 1787) [kv-525]
- A serenade for strings (track lede "Mozart's serenade for strings") [kv-525]

## Nocturne Op. 9 No. 2 [mutopia-1590 source score-nocturne-mutopia.ly; imslp-chopin-op9]

- Key signature three flats (B♭, E♭, A♭; `\key ef \major`) on both staves; 12/8; the piece is in E-flat major [mutopia-1590, imslp-chopin-op9]
- Starts with a pickup (`\partial 8`): B♭4; bar 1's first note G5 is the first downbeat
- Bar 1 melody: G5 (tied), F5, G5, F5, E♭5, then B♭4 leading into bar 2 (a new slur starts on it)
- Bar 2 melody includes B♭5 and A♭5; none of the B♭, E♭, A♭ notes of the melody in bars 0-2 has an accidental
- Bar 2, left hand: the chord after the low C holds E natural, printed with a ♮ against the key signature (`<g' e'>` and `<bf e g>`, line %2 of the source; E4 at 10.025 s in sync.json)
- Composed 1830-31 [imslp-chopin-op9]
- The Lévy recording was released into the public domain by Musopen (Set Chopin Free) [ks-set-chopin-free, commons-nocturne-levy]
- Set Chopin Free was a Musopen Kickstarter campaign of 2013, promising release under the CC0 public domain dedication [ks-set-chopin-free (Wayback copy of 29 October 2013; could not be opened from the lane's fetch tool on 2026-11-29), librearts-set-chopin-free (12 September 2013: "make it available under Creative Commons Zero license (public domain)", opened 2026-11-29)]

## Bach (scene 5, played from chapter 0)

- The Prelude in C (BWV 846) has no key signature and is in C major; its first note is middle C (C4, lower staff) [ch 0 track bach-prelude; sync.json note row at 1.451 s, midi 60]
- Kimiko Ishizaka's recording (Open Well-Tempered Clavier) was released in 2015 under CC0 (released 19 March 2015; recorded July 2014, Teldex studio): the label says "2015" for the release [ch 0 track bach-prelude rec; ch 0 claims.md media row rec-ishizaka-wtc1-p1]
- Für Elise recording: Sebastian Steppeler (piano), 2011, Wikimedia Commons file Fur_Elise.ogg, CC BY-SA 3.0 from the copyright holder [commons file page]; chosen by the owner by ear, blind, 2026-11-29.

## Week-1 basics additions (2026-11-29)

- Für Elise: a repeat sign ends bar 8; bracket 1 over bar 8 (end of line 1), bracket 2 over bar 9 (start of line 2);
  first time bar 8 then back to the pickup, second time bar 9 [studio fur-elise MusicXML + score.svg; MEASURE.md
  "Week-1 basics additions"; wiki-repeat, mutopia-931]
- Half step = adjacent keys; two half steps = whole step; E-F and B-C are half steps [omt-halfsteps]
- Major-scale pattern W W H W W W H; G major needs F♯ [omt-major, omt-halfsteps]
- Order of sharps F C G D A E B, flats B E A D G C F; naming the major key from a signature [wiki-keysig]

## Practice rounds 6-7 and should-fixes (2026-11-29)

- Three flats (B♭ E♭ A♭) name E-flat major: the next-to-last flat. [wiki-keysig]
- F♯ alone is G major's signature; D major needs F♯ and C♯, F major B♭. [omt-major, wiki-keysig]
- Für Elise: the forward repeat sign stands at the start of bar 10; the repeat at the end of bar 23 goes back there.
  [studio fur-elise MusicXML + score.svg; MEASURE.md]
- From G on white keys both E-F (half, needs whole) and F-G (whole, needs half) break the pattern; F♯ mends both.
  [omt-halfsteps, omt-major]

# Claims, chapter 6 (Romantic piano and song, 1830-1850)

One line per factual claim on the page, with the source id(s) from chapter.json `sources`. Listening-moment times and
anything said about what happens on a particular recording (levels, entries, returns, pitches, keys measured) are
measurements: each points to its MEASURE.md section ("M: ..."). Teaching advice, offered feelings and handles ("the
first tune", "the drone", "the crash") are not claims. Drafted 2026-11-26; nothing here has been through the
fact-checker. Sources marked (research) were opened by the research pass (work/romantic-piano-and-song/RESEARCH.md
section 4, statuses there); (opened 2026-11-26) were opened while drafting; (weak) rests on Wikipedia, a magazine or a
file page only.

## Score sync (done 2026-11-26)

- The nocturne's synced score is Mutopia 1590 (score-nocturne-mutopia, CC BY-SA 3.0, LilyPond 2.12.2): done
  2026-11-26. src/course/sync_nocturne.py renders a prepared copy and syncs it to the Lévy recording
  (work/romantic-piano-and-song/nocturne/sync.json: 572 score onsets, 509 matched); chapter.json's nocturne track has
  `score` with `svg` and `sync`. Scene 1's `{{visual contour nocturne 146.0-160.0 staff=1}}` draws staff 1, the right
  hand (in the render's notes.json staff 1 holds the tune and the cadenza's high figure); the sync puts bar 21 at
  146.17 s.
- The research's .ly notes: grace-note runs, a cadenza in small notes (`\cadenzaOn`, bar 32), `\partial 8`. The
  studio's reader did not take all of the 2.12 file, so the render reads a copy prepared by sync_nocturne.py (display
  and timing switches dropped, the cadenza set as one bar of 24 quarters; the script checks every note unchanged).
- Claims that read the score (bar markings, note counts, the left-hand pattern, the falling run in bar 16, the
  cadenza without bar lines) come from the Mutopia .ly and MIDI (M: Nocturne). Checked 2026-11-28 on the render of the
  engraving (work/romantic-piano-and-song/nocturne/index/notes.json): right-hand notes 30, 52 and 62 in bars 1-4, 5-8
  and 21-24; the left hand a low note, then two chords (bar 1: E♭2, then G3 and E♭4, then B♭3, E♭4 and G4); bar 16's
  right hand falls from D6 to A♯4; bar 32, the cadenza, is one bar with no bar line inside, its figure B6, A♯6, C7, A6
  over and over; a one-eighth pickup, and bar 1 lasts twelve eighths at eighth = 132 (5.45 s). Known gap: the written
  markings (Andante, "poco rallent.", "poco ritard.", "Tempo I", "poco rubato") are read from the .ly only; the
  studio's engraving draws no tempo or expression text (its only text is bar numbers), so they are not checked on an
  engraving.

## Era line (page.era_line)

- 1830: Symphonie fantastique first performed (5 December 1830). [berlinphil-fantastique] (research)
- 1832: Chopin's Paris debut (Salle Pleyel, 26 February 1832; he arrived in the autumn of 1831). [chopin-pl-biography] (research; moved from 1831 so its label clears 1830's tick)
- (1833 Études Op. 10: dropped from the era line, its tick crossed the 1832 label; still in Meanwhile and key works.)
- 1835: Prussian patent for the bass tuba (Wieprecht and Moritz). [vsl-tuba-ophicleide] (opened 2026-11-26)
- 1836: Ballade No. 1 published. [imslp-chopin-op23] (research; "partly": final version 1834-35?)
- 1838: Daguerre's Boulevard du Temple. [wiki-boulevard-du-temple] (weak; Commons dates it 24 April-4 May 1838 "or possibly 1837")
- 1840: Dichterliebe composed. [yale-dichterliebe] (opened 2026-11-26)
- 1841: Hensel's Das Jahr composed. [imslp-hensel-das-jahr] (research)
- 1844: Morse's line, 24 May 1844. [senate-morse] (research)
- 1845: Mendelssohn's concerto first performed, 13 March 1845. [bso-mendelssohn-concerto] (opened 2026-11-26)
- 1846: Clara Schumann's Trio composed. [imslp-clara-trio, ou-clara-trio] (research; Leipzig Schumann-Haus gives 1847)
- 1847: Jane Eyre published. [cornell-jane-eyre] (research)
- 1849: Chopin dies (17 October 1849). [chopin-pl-biography] (research)

## Hero and story-intro

- The Nocturne Op. 9 No. 2 was composed in 1830-31. [imslp-chopin-op9] (research; Mutopia's "date" 1833 is the publication)
- Frank Lévy recorded it for Musopen's "Set Chopin Free" project in about 2014. [commons-nocturne-levy, ks-set-chopin-free] (Commons date "~2014")
- Chopin arrived in Paris in autumn 1831, aged twenty-one (born 1 March 1810), and gave his first Paris concert at the Salle Pleyel in February 1832 (26 February). [chopin-pl-biography] (research)
- Chapter 5 closed with Schubert's songs and promised Schumann's Dichterliebe. [chapter 5 text, story-6]

## Scene 1

- The tune returns at 0:30.1 and at 2:26.2; its long notes stay, quick notes curl around them. [M: Nocturne, returns; score]
- The right hand has 30 note heads in bars 1-4, 52 in bars 5-8, 62 in bars 21-24 (the engraving, 2026-11-26 sync); the left hand's rocking stays the same. [M: Nocturne, ornaments counted (Mutopia 1590 MIDI)] (checked 2026-11-28 on the render of the engraving,
work/romantic-piano-and-song/nocturne/index/notes.json, staff 1: 30, 52, 62)
- An ornament: added notes that decorate a tune without changing its main line; a trill (rapid alternation with the note above), a turn (circling a note). [wiki-ornament] (opened 2026-11-26; weak)
- A nocturne is a piece inspired by, or evoking, the night; John Field wrote the first for piano; Chopin wrote twenty-one. [wiki-nocturne] (opened 2026-11-26; weak; "originator of the piano nocturne")
- Chopin taught "you must sing if you wish to play", and based his playing on opera singers (Rubini, Pasta). [chopin-pl-teacher] (opened 2026-11-26)
- Op. 9 published 1832-33, dedicated to Marie Pleyel. [imslp-chopin-op9] (research)
- Érard grand, London, about 1840, Met 59.76, satinwood, gilded legs; case 247 cm from keyboard to tail ("almost two and a half metres"). [met-erard-5976] (Commons file page via the research's API read; dimensions from its wikitext)
- Érard's double escapement, patented 1821, lets a key strike again quickly (an intermediate lever; improved repetition). [horniman-erard] (opened 2026-11-26)
- Chapter 3's singers decorated the return of an aria. [chapter 3 glossary, Da capo]

## Scene 2

- From 1:15 the music moves on; from 1:21 it slows; the tune returns at 1:29; two stretches of twelve beats each, 6.0 s and 8.0 s. [M: Nocturne, rubato passage]
- Rubato: Italian "robbed time"; slight speeding up and slowing down of tempo at the player's discretion. [wiki-rubato] (opened 2026-11-26; weak)
- Chopin's pupil Carl Mikuli: in Chopin's rubato the accompanying hand kept strict time while the singing hand moved ahead or hung back. [wiki-rubato, nifc-mikuli] (quoting Mikuli; NIFC: "a pupil of Fryderyk Chopin")
- Chopin writes "poco ritard." in bar 10, "Tempo I" in bar 11 (about 1:15, the first mark) and "poco rallent." in bar 12 (about 1:21, the second stretch); no marking at the return (bar 13). [M: Mutopia 1590 .ly, \tei in bar 11] (pass 2 corrected)
- Chapter 0 taught the steady beat. [chapter 0 glossary, Beat]

## Scene 3

- Mazurka Op. 7 No. 1 played by Luis Sarro for the same Musopen project. [commons-mazurka-sarro, ks-set-chopin-free]
- Writers say the mazurka's push falls on beat two or three; a Polish folk dance in triple time from Mazovia. [bphil-mazurka] (research)
- Chopin published the Op. 7 mazurkas in 1833. [imslp-chopin-op7] (research; "first published 1833 (Kistner)")
- The first tune comes back at 0:18.5, 0:47.1, 1:16.5, 1:47.8 and 2:19.5. [M: Mazurka, returns]
- The music changes key and from 1:36 to 1:46 the left hand holds one low note. [M: Mazurka, drone music]
- The comparison "like the drone of a bagpipe" is offered, not a claim about the piece's origin.
- Chapter 0 named the pedal point (identical glossary entry). [chapter 0 glossary]
- Character piece: a short piece expressing one mood or idea, often titled, such as a nocturne or mazurka. [wiki-character-piece] (opened 2026-11-26; weak)
- Chapter 2's sarabande leans on its second beat. [chapter 2 glossary, Sarabande]
- Not claimed: which beat this recording accents (M: Mazurka, beats: not established).

## Scene 4

- Chapter 3's Spring: the solo violin's first section starts at 0:33. [M: Cross-chapter clip]
- Alexandru Tomescu, National Radio Orchestra, Mihail Agafița, 2015 (Radio Hall, 16 October 2015). [europeana-mendelssohn] (research)
- The orchestra murmurs about two seconds; the violin enters at 0:02.8; the full orchestra plays the tune at 1:05.5. [M: Mendelssohn, opening]
- Mendelssohn did without the long orchestral opening of older concertos. [bso-mendelssohn-concerto] (opened 2026-11-26: "dispenses entirely with an orchestral ritornello")
- At 7:29 the orchestra stops; it returns at 9:11.8. [M: Mendelssohn, cadenza]
- Cadenza: a passage for the soloist, usually in free rhythm, often virtuosic; normally near the end of the first movement. [wiki-cadenza] (opened 2026-11-26; weak)
- Mendelssohn composed his own cadenza and placed it in the heart of the movement, completing the development and inaugurating the recapitulation. [bso-mendelssohn-concerto] (opened 2026-11-26)
- Written for Ferdinand David, finished 1844 (September), first performed by David in Leipzig on 13 March 1845 (Gewandhaus, Gade). [bso-mendelssohn-concerto] (opened 2026-11-26)
- Movements linked without a break; the first bassoon holds its note when the first movement ends. [bso-mendelssohn-concerto] (opened 2026-11-26); held note 811.3 on [M: Mendelssohn, end]
- Liszt's solo concerts in London in 1840 were billed as "recitals" (9 June, Hanover Square Rooms). [bbcmusic-liszt-recital] (research; weak: magazine)

## Scene 5

- In 1840, the year he married Clara Wieck, Schumann wrote songs in great numbers; Dichterliebe sets sixteen Heine poems. [yale-dichterliebe] (opened 2026-11-26)
- "Im wunderschönen Monat Mai", "In the lovely month of May": the first song; its poem leaves the poet uncertain whether his love is returned ("a love that does not yet know its answer"). [gresham-dominant-seventh] (opened 2026-11-26; title as given)
- Pompeiu Hărășteanu (bass), Ilinca Dumitrescu (piano), Romanian Radio concert, 2010 (Mogoșoaia Palace, 5 September 2010). [europeana-dichterliebe] (research)
- The piano begins alone; at 1:34 it stops on a chord and lets it ring until about 1:42. [M: Dichterliebe, ending]
- Resolution defined [wiki-resolution] (opened 2026-11-26); by the rules a piece had to resolve to the home chord before it could end; Schumann ends the song without it (on a dominant seventh). [gresham-dominant-seventh] (opened 2026-11-26; "of the day" is our gloss)
- Robert and Clara Schumann, lithograph by Eduard Kaiser, 1847 (Albertina). [commons-schumanns-kaiser] (research reading of the file page; "Albertina" from the research table)
- Clara Schumann a leading concert pianist; married 12 September 1840. [ou-clara-trio] (research)
- Dichterliebe published 1844. [yale-dichterliebe] (opened 2026-11-26)
- Dichterliebe, like Winterreise, is a song cycle. [yale-dichterliebe (a cycle of sixteen songs); chapter 5]
- Chapter 7 meets a chord in Wagner's Tristan und Isolde that is slow to come to rest. [chapter 7 text.md scene on Tristan and glossary, Chromatic harmony ("slow to come to rest")]

## Scene 6

- Berlioz printed a programme: a young musician falls hopelessly in love; the beloved appears as a melody that returns in every movement. [lumen-fantastique] (opened 2026-11-26; quotes the programme); [bso-fantastique not used]
- In the fourth movement he dreams he is led to his execution. [lumen-fantastique] (opened: "the musical depiction of his execution"; the "dream" to check on the programme text)
- National Radio Orchestra, Tiberiu Soare, Romanian Radio concert 2010 (Radio Hall, 12 November 2010). [europeana-fantastique] (research)
- At 4:02.9 one clarinet plays a tune softly with nothing low under it; at 4:08.9 one crash cuts it off; loud chords from 4:10.8. [M: Symphonie fantastique, clarinet and crash]
- Writers hear the guillotine's blade in the crash; the clarinet's tune is the idée fixe; pizzicato notes after it. [lumen-fantastique] (opened 2026-11-26)
- The fifth movement, a witches' dance (Songe d'une nuit du sabbat). [berlinphil-fantastique (movement titles)] (research)
- At 6:20.4 the tune returns with the same opening shape (a leap, a higher leap, a step up and back), quick, dancing, with trills. [M: Symphonie fantastique, V]
- Played by a smaller, shriller clarinet (the E-flat clarinet; named in the cue and Deeper). [lumen-fantastique] (opened 2026-11-26: "E-flat clarinet ... sharper, more shrill"; research: "E-flat clarinet solo at bar 40")
- Programme music defined. [lumen-fantastique] (opened; the page calls the symphony "program music that tells the story"; the general definition is our wording) (weak)
- Idée fixe: Berlioz's name; returns in all five movements, changed. [lumen-fantastique, berlinphil-fantastique] (lumen opened 2026-11-26; berlinphil research: "in each of the five movements in different guises")
- First performed at the Paris Conservatoire on 5 December 1830, conducted by François-Antoine Habeneck. [berlinphil-fantastique] (research; first name from general knowledge: to check)
- The explorer's flute excerpt is the idée fixe's first appearance, on flute and violins, in the first movement. [M: Symphonie fantastique, I] (the instruments from the score's layout: to check by ear)
- Courbet's portrait of Berlioz, 1850, Musée d'Orsay; signature lower left. [commons-berlioz-courbet] (research)
- Chapter 5's motif; chapter 7 names the leitmotif: a short theme tied to a character, place or idea, which comes back when it returns. [chapter 5; chapter 7 glossary, Leitmotif (wording matched)]

## Think-aloud

- At 1:29.2 three quick notes climb; at 1:29.8 the tune's first long note. [M: Nocturne, bar 13]
- At 1:52.5 a fast run tumbles down; at 1:58.4 the second tune begins. [M: Nocturne, the run in bar 16]
- The left hand rocks: a low note, then two soft chords. [Mutopia 1590 left hand; M: Nocturne] (the pattern checked
2026-11-28 on the render of the engraving: bar 1's left hand is four groups of a low note and two chords, the first E♭2,
then G3 and E♭4, then B♭3, E♭4 and G4; "soft" is the recording's, not checked on the score)
- At 3:51 a fast, repeated figure high on the piano, written without bar lines. [M: Nocturne, coda and cadenza]
(checked 2026-11-28 on the render of the engraving: bar 32, the cadenza, one bar with no bar line inside, its figure B6,
A♯6, C7, A6 over and over; the sync puts the bar at 226.23-247.84 s)
- The first tune comes back at 0:30.1, 1:28.9 and 2:26.2; the second tune at 1:00.5 and 1:58.4. [M: Nocturne]

## Now you can hear, listen-intro, idea blocks, band-intro

- Chapter 11's ragtime keeps the left hand strict while the right hand plays against it [chapter 11]; chapter 7 meets the habanera, a dance with a rhythm of its own [chapter 7 glossary, Habanera]; chapter 7 names the leitmotif, a theme tied to a character, place or idea [chapter 7 glossary, Leitmotif].
- Two recordings made for Set Chopin Free in about 2014; three recorded by Romanian Radio in 2010 and 2015. [commons-*, europeana-*]
- The demos and the explorer piece are written for the course (M: Demos and the explorer piece).

## Bridges

- 1838: Delacroix painted Chopin (Louvre RF 1717). [commons-chopin-delacroix] (research) ("the head turned aside, the brushwork loose": from the research's look-at line)
- 1838: Daguerre's Boulevard du Temple; the long exposure left moving traffic unrecorded; two small still figures at a corner remain. [wiki-boulevard-du-temple] (weak; to cross-check on a museum page)
- 1849: Chopin sat for a daguerreotype (Bisson). [commons-chopin-bisson] (research)
- 1840: Schumann's Heine songs, Dichterliebe among them. [yale-dichterliebe]
- 1840: Danhauser's "Franz Liszt am Flügel phantasierend": Liszt at the piano, playing Beethoven's funeral march (Marcia funebre) per the museum, with Sand, Dumas, Hugo, Paganini, Rossini and a bust of Beethoven. [smb-danhauser] (reopened 2026-11-26; Marie d'Agoult also present, not named in the text)

## Deeper

- Nocturne map: 12/8, Andante, eighth = 132, one-eighth pickup; section bars and times; markings; bar lengths 6.5, 8.0, 6.0, 8.0 s; note counts. [mutopia-1590; M: Nocturne] (12/8, eighth = 132, the pickup and the
note counts checked 2026-11-28 on the render of the engraving; known gap: the markings, read from the .ly only, are not
drawn by the studio's engraving, so not checked on it)
- Schumann ends song 1 on a dominant seventh, the chord on the fifth degree with a seventh added, which grammar requires to resolve to the tonic. [gresham-dominant-seventh] (the chord's construction is our gloss)
- Song 1 has two verses to the same music; voice at 0:14.5 and 0:55.5; piano figure at 0:39.1 and 1:22.0; last chord from 1:34.0; its notes G♯, B♯, D♯, F♯. [M: Dichterliebe]
- The idée fixe's pitches in I, IV and V; the march's opening, falling scale, second tune at 1:29.6 and 2:09.3. [M: Symphonie fantastique] ("over low drum strokes", "low strings" and "winds and brass" read from the score's layout, to check)
- Pizzicato notes after the crash heard as the head falling. [lumen-fantastique]

## Hero image, roundel, figures, chapter.json texts

- Danhauser, 1840, oil, Alte Nationalgalerie, Berlin; Liszt at the piano with a bust of Beethoven; listeners include Sand, Dumas, Hugo. [smb-danhauser, commons-danhauser] (research; the look-at line written from the research's description, not yet seen on screen)
- Delacroix's Chopin, 1838 (roundel). [commons-chopin-delacroix]
- Track ledes and cues repeat the claims above; cue "loudest about 3:34" (nocturne), "low note held 2:07 to 2:16" (mazurka), "the basses join at 9:13" (Mendelssohn), "V begins 4:37.5, outburst 6:07.5" (Fantastique). [M]
- Explorer: Érard compass 7 octaves, 85 notes, AAA-a4 (A0-A7) on the Horniman's (later-dated) Érard; Liszt and Mendelssohn favoured Érard, Chopin Pleyel. [horniman-erard] (opened 2026-11-26; the Horniman piano's date was revised, not 1843: the compass is that instrument's, not necessarily the Met's of about 1840)
- Cor anglais range E3-A5, sounds a fifth lower; pear-shaped bell; Berlioz's role. [vsl-english-horn] (opened 2026-11-26)
- Ophicleide: keyed brass bass used from 1821 to the end of the century; Berlioz replaced ophicleides with tubas; bass tuba patent 1835; range D1-G4. [vsl-tuba-ophicleide] (opened 2026-11-26)
- Ophicleide image: bass ophicleide in C, about 1825, Met (CC0). [Commons file page via the research]
- Valves patented 1818. [wiki-stolzel] (weak)
- Other ranges as in chapter 5. [vsl-*]

## Meanwhile

- 1830 Fantastique, 5 December [berlinphil-fantastique]; 1831 Chopin in Paris, Salle Pleyel February 1832 [chopin-pl-biography]; 1833 Op. 10 published, dedicated to Liszt [imslp-chopin-op10]; 1835 tuba patent, five valves [vsl-tuba-ophicleide]; 1836 Ballade No. 1 published [imslp-chopin-op23]; 1837-39 Oliver Twist in Bentley's Miscellany [vam-oliver-twist] (the Dickens Museum gives January 1837-October 1838 for the run: dates shown as "1837-39"); 1838 Kinderszenen, thirteen pieces, No. 7 Träumerei [imslp-kinderszenen]; 1838 Delacroix's Chopin, now in the Louvre [commons-chopin-delacroix]; 1838 Boulevard du Temple [wiki-boulevard-du-temple] (weak); 1839 Arago announces the daguerreotype on 7 January [mhs-oxford-daguerreotype]; 1840 Schumann marries 12 September, Dichterliebe [yale-dichterliebe, ou-clara-trio]; 1840 Danhauser [smb-danhauser]; 1840 Liszt's recitals, 9 June [bbcmusic-liszt-recital] (weak); 1841 Das Jahr, twelve months and a postlude [imslp-hensel-das-jahr]; 1843 Chickering's US patent 3238 [patent-chickering-1843]; 1844 Morse, 24 May [senate-morse]; 1845 Mendelssohn concerto, 13 March [bso-mendelssohn-concerto]; 1845 "The Raven", New York, January (Evening Mirror, 29 January) [eapoe-raven]; 1846 Clara's Trio [imslp-clara-trio, ou-clara-trio], picture of 1838 [commons-clara-1838]; 1847 Jane Eyre, "Currer Bell" [cornell-jane-eyre]; 1849 Bisson's daguerreotype [commons-chopin-bisson]; 1849 Chopin dies 17 October [chopin-pl-biography]; 1850 Courbet's Berlioz [commons-berlioz-courbet].

## Key works

- Études Op. 10: twelve studies, published 1833, dedicated to Liszt [imslp-chopin-op10]; Ballade No. 1 published 1836 [imslp-chopin-op23]; Kinderszenen 13 pieces [imslp-kinderszenen]; Dichterliebe a story of love and disappointment [yale-dichterliebe]; Das Jahr [imslp-hensel-das-jahr]; Mendelssohn linked movements [bso-mendelssohn-concerto]; Clara's Trio [imslp-clara-trio, ou-clara-trio]; Fantastique movement settings (a ball, the fields, the scaffold, the witches) [berlinphil-fantastique].

## Rejected recordings

- Mendelssohn VC, Soojin Han / Hankyung Arte Philharmonic (YouTube CC BY from the soloist's own channel): declined, director 2026-11-26: a soloist's channel is not a plausible rights holder for a whole-orchestra concert.
- Markevitch / Lamoureux 1962 Fantastique (Commons): a commercial recording relabelled by third parties (research).
- Steber and de los Angeles, Les Nuits d'été; Mewton-Wood, Kinderszenen 1950: commercial (research).

## Gaps and owner decisions

- The owner's ear: nobody has listened to any span. Language, audience noise and applause in the three Romanian Radio files are unchecked (research gap 10).
- No étude track: MAP's "tell a nocturne from a mazurka from an étude" is met for nocturne and mazurka only; the étude is a key work. Neeman's Op. 10 No. 12 (CC0, Set Chopin Free, gate none) could be a sixth source if the owner wants the three-way sort; it would need one of the five tracks to go (MAP allows 3-5).
- The idée fixe's first appearance (movement I, 5:36 of the file) is not a guided clip: hear tokens can only play a track, and the I statement lies 30 minutes before the IV window. It is the explorer's flute excerpt; scene 6 points to it. A sixth track or a build feature for clips outside a track window would let the scene play it.
- The whole hearing of the march is an instruction to play the guide from 0:00 to 4:30 (a span token is limited to 15 s; the track continues into V so the E-flat clarinet can be played). The chapter's token whole hearings are the mazurka and the nocturne.
- Dichterliebe No. 7 is not used (MEASURE.md).
- Mazurka accents: the recording's lean is not measured (MEASURE.md); the demo carries it.
- The nocturne contour: done 2026-11-26 with the synced score (src/course/sync_nocturne.py); scene 1's contour draws
  its right hand.

## To fact-check

1. Carl Mikuli as Chopin's pupil, and the quoted gist (wiki-rubato only).
2. "Dreams that he is led to his execution" against Berlioz's programme text (lumen gives "depiction of his execution").
3. Habeneck's first name; the Conservatoire premiere date (berlinphil, research).
4. The Boulevard du Temple details (traffic unrecorded; the still figures) on a museum source; its 1838 date.
5. "Chopin wrote twenty-one nocturnes"; John Field as the first (Wikipedia only).
6. Op. 7 mazurkas: 1833 publication; "composed by 1831" in the track line.
7. Danhauser sitters and the bust of Beethoven: confirmed on smb-danhauser, reopened 2026-11-26 (pass 1 item 6).
8. Liszt's "recitals" of 9 June 1840 on an institutional source.
9. Courbet portrait in the Musée d'Orsay; Kaiser lithograph in the Albertina (Commons-only readings).
10. The score readings once left for the engraving: checked 2026-11-28 on the render of the engraving (note counts,
    left-hand pattern, bar 16's run, the cadenza, 12/8 and the pickup); known gap: the written markings, not drawn by the
    studio's engraving.
11. Instrument identifications of the orchestral excerpts (flute and violins; distant oboe; low drum strokes, low strings, winds and brass in IV) by ear or score.
12. Érard compass: the Horniman instrument is not the Met's; confirm a compass for an Érard of about 1840 or keep the explorer's wording tied to the Horniman piano.
13. Clara's Trio 1846 against 1847; Oliver Twist's end date.

## Pass 1 corrections (2026-11-26)

Applied from work/romantic-piano-and-song/factcheck-pass1.md (items 1-18; 12 optional, applied). Sources reopened or
newly opened 2026-11-26: smb-danhauser (reopened), wiki-resolution (new). Chapter 7 (content/opera-orchestra-nations/)
read for its leitmotif and Tristan wording.

1. Hero alt: "listeners in armchairs and standing behind him, and a woman seated on the floor". [smb-danhauser]
2. "Twelve beats" -> "twelve eighth notes (four beats)" in the nocturne cue (chapter.json) and in scene 2's ask answer and wave answer (text.md). [M: Nocturne, rubato passage]
3. Explorer piano range text: "the compass of an Érard grand of the 1850s in the Horniman Museum"; the horniman-erard source line now says "about 1850s". [horniman-erard: "Circa 1850s (the previous attribution of 1843 was erroneous)"]
4. Horn role: "sliding through C♯, a note a natural horn in C could not play open" (D4 is open on a horn in C basso). ensemble.py unchanged (its own check needs only one note outside the series: C♯4 = 61).
5. Fantastique key work: "in his reveries, at a ball, in the fields, at the scaffold and among the witches" (five movements). [berlinphil-fantastique]
6. Meanwhile 1840 Danhauser: "Liszt at the piano", "a bust of Beethoven on the piano"; hero caption: "(Franz Liszt at the piano)", plus "The museum says he plays Beethoven's funeral march, on a piano by Konrad Graf, the Viennese maker who commissioned the painting" (so the hero does not suggest an Érard). [smb-danhauser, reopened]
7. Liszt's recital, everywhere (scene 4, Meanwhile 1840, turning point 1840): "his solo concert in London on 9 June 1840 was advertised as one of 'Liszt's Pianoforte Recitals'". [bbcmusic-liszt-recital] (weak: magazine and dealer sources only)
8. Clara alt: "a shawl around her arms".
9. Bisson: Meanwhile text "about 1849 (the date is debated)", `when` "about 1849"; alt without "seated". Bridge 1838: "Near the end of his life Chopin sat for a daguerreotype".
10. Resolution glossary: citation now [wiki-resolution] ("the move of a note or chord from dissonance ... to a consonance"); scene 5's sentence on the rule keeps [gresham-dominant-seventh], which supports it.
11. patent-chickering-1843: title "Improvement in Piano-Fortes".
12. Érard caption alt: "decorated panels".
13. Courbet alt and caption: "greying" hair; "the light falling from the left across his face".
14. Think-aloud: "Under almost every bar it rocks the same way"; Deeper: the left-hand pattern "is the same in bars 1-11, 13-19 and 21-28" (it changes in bars 12, 20 and 29-31). Scene 1's choose (bars 1-8 against 5-8) keeps "the left hand's rocking stays the same", true for those bars.
15. Meanwhile intro: "early photographs of a city street".
16. Bridge 1838: "(or in 1837)"; "the only clear figures are two small people at a corner"; the Bisson sentence as item 9.
17. Bridge 1840: "painted Liszt at the piano (the museum says he plays Beethoven's funeral march)".
18. Deeper nocturne map: "A: decorated (trills and short trills)".

Unverifiable cross-references: chapter 9 does not exist, so now-you-can-hear item 2 points to chapter 7's habanera instead
(its glossary has Habanera). Chapter 7's wording is matched: scene 5 "a chord in Wagner's Tristan und Isolde that is slow
to come to rest" (chapter 7's Chromatic harmony: "slow to come to rest"; its scene: the harmony "comes to rest only in
the last act"); scene 6 and now-you-can-hear item 3 use chapter 7's Leitmotif definition ("a short theme tied to a
character, place or idea, which comes back when ... returns"). Not applied (optional): Dichterliebe's twenty songs, four
dropped (Yale page not re-read for it); the Louvre Chopin as a fragment of the double portrait with George Sand.


## Pass 2 corrections (fact-check, 2026-11-26)

See work/romantic-piano-and-song/factcheck-pass2.md. Applied: the hero gloss "improvising at the piano"; the Musopen
licence line (public domain on Commons; CC0 promised on the Kickstarter page, Wayback capture 2013-10-29 19:25:35, which
also says Musopen "will hire 2 musicians for every single recording", supporting "commissioned"); Mendelssohn "1844";
the Dichterliebe rec line names its musical director; "golden satinwood"; the double escapement "lets a note be
repeated quickly" (Horniman); the boulevard Meanwhile "1838 (or 1837)"; Field named the piano nocturne from 1812 (OU);
"the great singers of his day, such as Rubini and Pasta" (chopin.pl); Mikuli a pupil (NIFC); the score's tempo marks
(above); character piece redefined (usually short; the mazurka only as a concert mazurka in the text); resolution
redefined (dissonance to a stable sound); programme music cited to Lumen "Program Music"; "in every movement" also
cited to the Berlin Philharmonic; Habeneck's full name cited to the BSO; Vivaldi's soloist plays along until 0:33; the
Kaiser alt "his hand resting on his knee"; the leitmotif wording as chapter 7; the ragtime link (steady bass,
syncopated tune, time not bent). Chapter 5's closing promise now names Chopin's nocturnes and Schumann's song cycle
(chapter 6 has no Liszt music). The Danhauser medium is oil on wood (media.tsv).
Still weak: the Liszt "recital" billing (magazine only); the Boulevard du Temple date (Wikipedia, Commons; Smarthistory
says 1839); the Concerto entry (Britannica, 403).

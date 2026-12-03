# Claims, chapter 10 (Colour and the edge of the key, Europe 1888-1913)

One line per factual claim on the page, with the source id(s) from chapter.json `sources`. Listening-moment times and
anything said about what happens on a particular recording (levels, entries, changes of scale, brightness) are
measurements: each points to its MEASURE.md section ("M: ..."). Teaching advice, offered feelings and handles ("the
two chords", "the six-note scale", "the brightest stretch") are not claims. Drafted 2026-11-26; fact-check pass 1
(work/colour-and-the-key/factcheck-pass1.md) and pass 2 (factcheck-pass2.md) applied the same day: see "Pass 1 corrections" and "Pass 2 corrections" at the end. Every source was opened by the research pass (work/colour-and-the-edge/RESEARCH.md section 5,
statuses there) or is a file or record page the research read for rights (its section 1 and 4), unless marked
(copied): those four entries are copied word for word from another chapter's sources, opened by that chapter's
research. **(weak)** = rests on Wikipedia, a popular or amateur page, or a Commons file page only.

## Renders and syncs (done 2026-11-27)

- **Gymnopédie synced score**: done 2026-11-27. Mutopia 37 (score-gymnopedie-mutopia, public domain, LilyPond 2.18.2)
  is rendered with the repeat written out (78 bars in work/colour-and-the-key/gymnopedie/index/notes.json) and synced to
  the MacLeod recording by src/course/sync_gymnopedie.py (Baiocchi's sync kept as sync-baiocchi.json); chapter.json's
  gymnopedie `score` points at work/colour-and-the-key/gymnopedie/sync.json.
- **R1, Faune flute solo** (track faune): DONE 2026-11-27, studio 2602f36 (faune-flute-1-4.ly, read bar by bar from the
  Fromont first edition, the owner's download; READINGS.md), rendered with a GM flute at quarter = 60 (the studio's
  choice; the print has no number); FAUNE from notes.json (bars at 0, 4.5, 9.0, 13.5 s; last note ends 16.0). Checked
  against the engraving: bars 1 and 2 are the same figure (C♯ held, then B, A♯, A, G♯, G, A, B, B♯ back to C♯): "slides
  down by the smallest steps and winds back up"; bar 3 climbs to G♯5, the highest note, then settles on B and A♯. Flags
  for the fact-check: the B♯ at the end of bars 1-2 (a printed sharp on the B line; E major needs none for C♯), the two
  ties on the opening C♯. The page names none of these notes. Owner's ear: not yet heard.
- **R2, Op. 11 No. 1 bars 1-11** (track op11): DONE 2026-11-27, studio 2602f36 (op11-1-bars-1-11.ly, from UE 1910,
  plate U.E. 2991, the owner's download), quarter = 66, 52 from bar 9 "langsamer" (the studio's choices). Checked against
  the engraving: the tune B, G♯ (bar 1), G, A, F (bar 2); bar 2's chord G♭2, F3 and B3; bar 3's B♭2, A3 and D♭4 (the
  reference MIDI's "C♯" is this D♭: the page says only "a chord with B♭ and A", which stays true); bar 9 "langsamer".
  Owner's ear: not yet heard.
- **Jeux d'eau Meanwhile clip** (director 2026-11-27, option a): 1.0-13.0 s of Bernd Krueger's sequenced MIDI, labelled
  "computer performance: Bernd Krueger's sequenced MIDI", credit "Sound: Bernd Krueger (sequenced MIDI), CC BY-SA 3.0
  DE." [commons-jeuxdeau-krueger] (course.build meanwhile[].real; scripts/check-credits.py checks licence and credit).
  Owner's ear: rated 5 on the blind page.
- **Demos D1-D6** and the explorer piece (ensemble.py) are to be rendered by the build/lane. Check rule 6's loudness
  match (1 LU), above all D5 strings against celesta.
- Both renders were made (R1 and R2 above), so the faune and op11 tracks stay.

## Cover, hero, story-intro

- Gymnopédie No. 1 composed in Paris in 1888 (February to 2 April 1888). [henle-gymnopedies]
- Kevin MacLeod recorded it in 2011 and published it under a CC licence (CC BY 3.0; "arrangement/performance" on the Commons file page). [commons-gymnopedie-macleod] (owner's blind pick 2026-11-27 over Baiocchi; **weak**: a Commons file page; acoustic or sampled piano not stated, and the page does not say)
- In 1889 the Exposition universelle brought a Javanese gamelan to Paris and Debussy went to hear it. [ledoux-voiles (the Javanese kampong of 1889, Godet quoted), amscholar-gamelan]
- "By 1909 some music had left the key altogether": Op. 11 (February and August 1909). [henle-op11]
- Hero image: Rusiñol's portrait of Satie at the harmonium, 1891, a drawing (Conté pencil on paper, MNAC), "drawn in black on brown paper"; top hat, overcoat, pipe, seated sideways. [commons-satie-rusinol] (pass 1: a drawing, not a painting)
- Roundel: Debussy photographed by the Nadar studio about 1908 (no citation on the page; Commons file page, media.tsv).
- "Voiles" belongs to a book written right at the cutoff (December 1909-February 1910) and published after it; the last pages tell of 1912 and 1913. [bnf-delphes, imslp-preludes1; see scene 2, fold] (pass 1: BnF dates only the whole book; Voiles alone is not dated after the cutoff)
- Chapter 7 heard Wagner's chord that is slow to come to rest, and ended with Grieg's orchestra changing the colours of one tune. [chapter 7 text: Chromatic harmony "slow to come to rest"; "In the Hall of the Mountain King", orchestration]

## Era line (page.era_line)

- 1888 Gymnopédies [henle-gymnopedies]; 1889 Exposition [ledoux-voiles, amscholar-gamelan]; 1892 The Nutcracker, 18 Dec 1892 [petipa-nutcracker]; 1894 Faune, 22 Dec 1894 [bso-faune]; 1895 Faune published (Fromont) [imslp-faune]; 1899 Pavane [imslp-pavane] and Verklärte Nacht [imslp-verklarte]; 1902 Pelléas, 30 Apr 1902 [imslp-pelleas]; 1905 La mer, 15 Oct 1905 [bnf-lamer]; 1907 Scriabin 5 finished by 8 Dec 1907 [henle-scriabin5]; 1908 Children's Corner [henle-childrenscorner]; 1909 Op. 11 [henle-op11]; 1910 Voiles published, after the cutoff [imslp-preludes1]; 1912 Pierrot [imslp-pierrot]; 1913 The Rite [nac-rite]. The 1910, 1912 and 1913 labels say "after the cutoff" (1912 and 1913 both, since the collapsed line shows only 1913; 1910 added by pass 2).
- 1897 The Sorcerer's Apprentice, first performed 18 May 1897 [bso-dukas, bruzane-dukas]. Added 2026-11-27 to close the 1895-1899 gap (4 years, over the build's 15% limit). Both sources opened 2026-11-27 and agree on the date, the Société Nationale de Musique and Dukas conducting; neither names the city or hall, so the card names neither.

## Scene 1

- The left hand alternates two chords, G-B-D-F♯ and D-A-C♯-F♯, under bars 1-4 and the tune. [mutopia-37 (the .ly); M: Gymnopédie, two chords]
- The tune enters after four bars, on bar 5's second beat. [mutopia-37; M: Gymnopédie, onsets]
- The 1895 edition marks it "Lent et douloureux". [henle-gymnopedies (ties the marking to the 1895 edition), mutopia-37 (the .ly markup "Lent et douloureux"; Mutopia says only "Source: Dover Edition")] (pass 2) Gloss "slow and sorrowful" is ours. (pass 1: the 1888 autograph reads "Très lent", the 1888 print "Lent")
- Chapter 0 played a cadence. [chapter 0 glossary Cadence]
- "The way the music of chapters 2 to 7 ends a phrase" (cadences). [course: chapters 2-7 glossaries carry Cadence; teaching statement]
- Each chord has four notes; Deeper names them. [mutopia-37]
- Gymnopédies composed February-April 1888; No. 1 printed August 1888 in La Musique des familles (18 August); published on its own in 1895. [henle-gymnopedies] (research: "confirmed (nuance)")
- Satie has the whole page played twice (repeat with two endings). [mutopia-37; M: Gymnopédie, second pass]
- Chapter 6: Schumann ended a song on a chord left hanging; chapter 7: Tristan chord slow to come to rest. [chapter 6 text story-5; chapter 7 glossary/text]
- D1 demo: "Satie's first phrase, written out for the course" = Mutopia 37 bars 5-9 tune, RESEARCH D1. [RESEARCH section 3]

## Scene 2

- Andrei Tănăsescu, Romanian Radio studio, 1976. [eu-voiles]
- From about 0:10 a low note sounds and stays. [M: Voiles, the low B♭]
- The major scale has two half steps; trading them for whole steps gives six notes, every step the same size. [intmus-nondiatonic (theory)] (the "trade" framing is ours)
- With no half step, no note stands out as home. [intmus-nondiatonic] (theory claim in our words; also in the glossary entry)
- The low note is a B♭ held in the bass (pedal point). [mutopia-2207 (R: "over the low B♭"); M: Voiles]
- The six-note scale returns at 2:09 after the middle section. [M: Voiles, scale shares; mutopia-2207 bar 48]
- "Voiles" belongs to Book I, written December 1909-February 1910, right at the cutoff of 31 December 1909; published by Durand after it, in 1910. [bnf-delphes ("(cycle complet) décembre 1909-février 1910"), imslp-preludes1] (Voiles's own manuscript date, 12 December 1909, is unsourced and not used)
- Debussy gave the first preludes in Paris on 25 May 1910. [bnf-delphes (No. 1 that day), djupdal-concerts (weak: amateur list, names Voiles)]

## Scene 3

- At 1:36.7 the six-note scale gives way to the black keys; a run sweeps up and down. [M: Voiles; mutopia-2207 bars 42-47]
- About three quarters of the sound on five notes from that moment. [M: Voiles, scale shares 0.67-0.82 mostly]
- The run uses five notes, spelled as the score does, G♭ A♭ B♭ D♭ E♭; the key signature changes to five flats there. [mutopia-2207 (`\key bf \minor` at bar 42, read on the .ly)]
- Pentatonic definition and "the black keys make one". [glossary as chapter 8; the black keys form a major pentatonic on F♯: theory]
- Chapter 8 heard five-note tunes in "Swing Low". [chapter 8 text story-3]
- Debussy heard a Javanese gamelan at the 1889 Exposition, in the Javanese village. [ledoux-voiles, amscholar-gamelan]
- A gamelan is "an orchestra of gongs and tuned metal bars". [amscholar-gamelan] (to fact-check: wording not quoted by the research)
- Each gamelan is tuned in its own way, often unlike any other, and not to the piano's black keys. [alves-gamelan ("each gamelan is tuned to what is often a unique version")]
- Image: entrance to the Javanese village, 1889, Hippolyte Blancard, Musée Carnavalet, CC0. [commons-expo1889] (seen)

## Scene 4

- Parallel harmony / planing: every note moving the same way, the chord keeping its general shape; "also known as 'planing'". [hutchinson-impressionism, feezell-planing]
- Rules taught in the 18th and 19th centuries forbade parallel fifths and octaves; Debussy and Ravel made a colour of parallel moves. [hutchinson-impressionism ("prohibition against parallel fifths and octaves in traditional voice leading")]
- Voiles begins with two notes at a time sliding down together, always two whole steps apart, on the six-note scale. [mutopia-2207 (R: "parallel thirds in the whole-tone scale")] (to check on the score: every pair a major third)
- 1899: Ravel published the Pavane for piano (Demets). [imslp-pavane]
- One passage in the Pavane slides whole chords in parallel (bar 27). [hutchinson-impressionism, sibley-pavane] Checked 2026-11-27 against the Demets print (Sibley scan, plate E. 623 D.): bar 26 beats 3-4 ("un peu plus lent", f) and bar 27 are accented four-note chords of much the same shape stepping together in both hands, then a fermata; bar 28 brings the tune back. Now a sound claim: {{hear pavane 104.6-116.8}}, measured on Dussaut (bar 26 beat 3 at 105.3, bar 28 at 113.8; MEASURE in make_chapter.py PV). "Dominant ninths" is not claimed on the page.
- Schoenberg wrote Verklärte Nacht in 1899 for six string players, in a key. [imslp-verklarte] (six players: a sextet, to confirm on the IMSLP page; "in a key": theory, general)
- Chapter 11's Maple Leaf Rag, published that year (1899), still comes home to its first key at the end. [brit-joplin (copied); chapter 11 text: the last strain "goes back to the first home note"]

## Scene 5

- Strings hold each chord; the celesta strikes it and lets it ring away. [D5 demo (heard on the page); celesta: vsl-celesta]
- Timbre: copied glossary entry; chapter 7 heard Grieg's orchestra change one tune's colours. [chapter 7 glossary Timbre, Orchestration; chapter 7 text, Mountain King]
- Celesta: felt-covered hammers strike steel bars; developed by Auguste Mustel in Paris in 1886. [vsl-celesta, cmc-celesta] (the patent is unconfirmed, RESEARCH)
- Tchaikovsky first used it in 1891, in The Voyevoda. [cmc-celesta (names The Voyevoda, late 1891)] (pass 2: restored; pass 1 had dropped it in error)
- Then in The Nutcracker, first staged in St Petersburg on 18 December 1892. [vsl-celesta, petipa-nutcracker (18 December 1892 New Style, Imperial Mariinsky Theatre)]
- Image: Mustel celesta, Fénétrange 2009, Fredamas, CC BY-SA 4.0; keyboard of about four octaves (about 29 white keys), MUSTEL on the board above the keys. [commons-celesta-mustel] (pass 1)
- Debussy's Faune, finished in 1894 (begun 1892, completed October 1894), begins with one flute alone. [bso-faune; imslp-faune score] (the render's notes, done 2026-11-27: one staff, bars 1-4
of the solo flute in work/colour-and-the-key/faune/index/notes.json, read from the Fromont first edition)
- Our render of its first four bars from the first edition (Fromont 1895). [imslp-faune]
- La mer's second movement is "Jeux de vagues"; National Radio Orchestra of Romania, Valentin Doni, 2015. [eu-lamer; bnf-lamer for the work] (movement title: from the Europeana/BnF records as read by the research; to confirm on bnf-lamer)
- "The stretch from 4:13 is the brightest of the movement, loud with high instruments on top"; the opening "soft and lower in colour". [M: La mer, centroid] ("high instruments" inferred from the centroid only: confirm by ear)
- The loudest moment at 5:36, falls away from 5:39; the longest build from 5:15. [M: La mer]
- La mer first played by the Concerts Lamoureux in Paris on 15 October 1905. [bnf-lamer]
- Durand printed the score with a great wave on its cover (first edition 1905, after Hokusai). [commons-lamer-cover] (weak: Commons file page and its BnF credit line; the BnF page, source 58, was not opened)
- Faune first played 22 December 1894, Société Nationale, Gustave Doret. [bso-faune]
- Chapter 7's Wagner tied short themes to characters, places and ideas, the leitmotifs. [chapter 7 glossary Leitmotif and text scene 5] (pass 2: was "a short theme to each character")
- "La mer has no characters to follow." (teaching statement about a work with no programme of characters; to fact-check if challenged)

## Scene 6

- D6: our tune in C minor, and the same rhythm and contour with no key; it opens with Op. 11's three falling notes. [RESEARCH D6; Op. 11's notes from the render, done 2026-11-27: B4, G♯4,
G4 in work/colour-and-the-key/op11/index/notes.json, also the first three notes of D6's no-key version]
- February 1909: Schoenberg wrote the first of his Three Piano Pieces, Op. 11. [henle-op11]
- Our render of its opening from the first edition of 1910 (UE, plate U.E. 2991), published after the cutoff. [imslp-op11]
- Atonality definition. [henle-op11] (the glossary's "among the first" rests on Henle's "pivotal works"; to fact-check)
- Chapter 7's Tristan chord leaned onward and came to rest in the end. [chapter 7 text: the harmony "comes to rest only in the last act"]
- Op. 10 (1907-08) and Op. 15 (1908-09), "the two pivotal works", per the Henle preface (which names Op. 10 as a whole). [henle-op11]
- Etta Werndorff played Op. 11 first in Vienna on 14 January 1910, two weeks after the cutoff. [henle-op11]
- Fold: Pierrot lunaire, 1912, for a reciting voice and a small group of players; first performed in Berlin on 16 October 1912. [imslp-pierrot (Choralion-Saal; voice, flute/piccolo, clarinet/bass clarinet, violin/viola, cello, piano)]
- Fold: The Rite of Spring first performed 29 May 1913, Théâtre des Champs-Élysées. [nac-rite]
- Fold: Diaghilev's Ballets Russes, Nijinsky's choreography, Monteux conducting. [bso-rite]
- Fold: no open recording from those years was found; the Rite's score is not yet free to render everywhere (Stravinsky died 1971: EU public domain only from 2042). [RESEARCH score rule; general]
- Fold image: dancers of The Rite, The Sketch, London, 1913; toes turned in, heads resting on their hands (knees hidden by the smocks). [commons-rite-dancers] (weak: file page). Licence: the file carries PD-US only; basis recorded in media.tsv (anonymous 1913 publication, EU/UK anonymous-works rule).
- Chapter 13 follows where this music led later. [MAP chapter 13]

## Think-aloud

- From about 0:10 a low B♭; from 1:28 the pairs grow loud; at 1:36.7 the black keys and a run; loudest about 1:46; soft after; 2:09 the first scale returns. [M: Voiles]
- The guide plays the first two and a half minutes (0-145 s). [chapter.json voiles end]

## Now you can hear

- Chapter 8's spirituals built on five notes [chapter 8]; chapter 12's blues bends notes between the keys [MAP chapter 12: blue notes]; chapter 4's closed cadences landed on the home chord [chapter 4 text: open and closed cadences]; chapter 11's rag still comes home to its first key [chapter 11 text: strain D "goes back to the first home note"]; chapter 7's Tristan chord; chapter 13.

## Tracks (chapter.json)

- gymnopedie lede/rec: as hero and scene 1; "played at an almost even speed throughout" [M: Gymnopédie, an almost even beat]. [henle-gymnopedies, commons-gymnopedie-macleod]
- gymnopedie score label: Mutopia 37, typeset by Evin Robertson from a Dover reprint (Mutopia: "Source: Dover Edition"); the repeat written out by us. [mutopia-37] (pass 2)
- gymnopedie cues: times and events. [M: Gymnopédie] Cue "The second chord" at 3.07 is DTW only (approximate). Cue "A different ending" ("takes a different turn"): the second ending, F natural in place of F♯ [mutopia-37].
- voiles lede/rec: Book I dates (written right at the cutoff, published after it), Debussy gave the first preludes on 25 May 1910, Romanian Radio tape C 49473, 1976 (archive date 11 August 1976), CC BY-SA 4.0. [bnf-delphes, imslp-preludes1, djupdal-concerts (weak), eu-voiles]
- voiles cues and quiz. [M: Voiles]
- lamer lede/rec: composed August 1903-5 March 1905; Concerts Lamoureux, 15 October 1905, Paris; three movements; "Jeux de vagues"; DVD-FM-1187, Radio Hall, 4 December 2015; Daniel Corjos, Gabriela Dina; "recorded this performance" (Europeana: "made at Radio Hall on 4 December 2015"; pass 2, was "concert"). [bnf-lamer, eu-lamer] ("Paris" for the premiere: Concerts Lamoureux were Parisian; to confirm)
- lamer cues. [M: La mer]
- faune lede/rec: 22 Dec 1894, Société Nationale, Doret; Fromont 1895, plate E. 1091 F.; no open recording found. [bso-faune, imslp-faune; RESEARCH gap 2]
- op11 lede/rec: Feb and Aug 1909; Werndorff, Vienna, 14 Jan 1910, just after this site's cutoff; UE October 1910; plate U.E. 2991. [henle-op11, imslp-op11]

## Explorer (band)

- Flute range B3-D7. [vsl-flute (copied)]
- Debussy gave the flute the Faune's first notes; Syrinx for flute alone, 1913, after this site's cutoff of 31 December 1909. [bso-faune; imslp-syrinx ("Composition Year: 1913"; pass 2)] (the band intro cites it too)
- Flute excerpt: Matei Corvin, Romanian Radio tape C 53202, 8 Dec 1977, low register 63-80 s. [eu-syrinx; M: Explorer clips]
- Harp range C♭1-G♭7; pedals retune the strings. [wiki-pedal-harp (copied, weak)]
- Harp excerpt: Ion Ivan Roncea, Romanian Radio, live, George Enescu Museum, 16 April 2013; Arabesque No. 1 played on the harp. [eu-arabesque] (pass 1: Europeana names no arranger, so Renié is dropped)
- Celesta range about C4-C8, sounding an octave above written. [vsl-celesta]
- Celesta: felt-covered hammers on steel bars, Mustel, Paris, 1886; The Nutcracker 1892. [vsl-celesta, cmc-celesta, petipa-nutcracker]
- No open celesta recording from these years found (a gap). [RESEARCH sections 1 and 6]
- Piano range A0-C8, 88 keys. [wiki-piano (copied, weak)]
- Piano excerpt: MacLeod's Gymnopédie, opening. [M: Gymnopédie]

## Turning points

- 1889: Debussy hears a Javanese gamelan in the Javanese village at the Exposition. [ledoux-voiles, amscholar-gamelan]
- 1894: Faune first played 22 December, Société Nationale; opens with one flute. [bso-faune]
- 1909: Op. 11 in February and August; first played 14 January 1910, just after the cutoff. [henle-op11]
- 1913: The Rite first performed 29 May, Théâtre des Champs-Élysées; the card says it is after this site's cutoff. [nac-rite]

## Meanwhile

- Gymnopédies: three slow dances, February-April 1888; the third printed that year. [henle-gymnopedies]
- Exposition 1889: Javanese village; Debussy hears a gamelan, "an orchestra of gongs and tuned metal bars". [ledoux-voiles, amscholar-gamelan] (gloss to fact-check)
- Nutcracker: Imperial Mariinsky Theatre, St Petersburg, 18 December 1892; its orchestra includes the new celesta. [petipa-nutcracker, vsl-celesta]
- Faune: 22 December 1894, Société Nationale, Doret. [bso-faune]
- Dukas: L'apprenti sorcier, "Scherzo after a ballad by Goethe" (Bru Zane, subtitle line); first performance 18 May 1897 at a Société Nationale de Musique concert, Dukas conducting. [bso-dukas, bruzane-dukas] (BSO: composed 1897; Bru Zane: 1896-97; the card gives no composition year)
- Freud: published in November 1899, dated 1900. [wiki-traumdeutung (weak), loc-freud]
- Pavane: published in Paris by Demets, 1899. [imslp-pavane] Track (2026-11-27): Dussaut 1976, EFF OAL (licence ruling D met); lede and cues from the Sibley scan [sibley-pavane]; sections bars 1/13/28/40/60 at 0/53.6/113.8/167.4/241.6 s.
- Verklärte Nacht: string sextet, composed 1899; first played in Vienna on 18 March 1902, "with the Rosé Quartet". [imslp-verklarte] ("sextet": to confirm on the IMSLP page; the extra two players are not named)
- Pelléas: first performed in Paris, 30 April 1902, André Messager. [imslp-pelleas] ("Paris", "Opéra-Comique": to confirm on the page)
- Jeux d'eau: Ricardo Viñes, 5 April 1902, Société nationale; "about fountains". [ircam-jeuxdeau, henle-jeuxdeau ("Inspired by the sound of water and the musical sounds emanating from fountains, waterfalls and brooks"; Salle Pleyel), imslp-jeuxdeau]
- Monet's pond from 1903, no horizon and no sky. [moma-monet-pdf]
- Symphonia domestica: four saxophones (optional); Carnegie Hall, New York, 21 March 1904. [bso-domestica]
- Mahler 5: Cologne, 18 October 1904. [mahler-fdn (re-pointed by pass 2 to mahlerfoundation.org/mahler/compositions/symphony-no-5)]
- Einstein: sends off his papers between March and September 1905 (receipt dates, not publication); on light, the motion of small particles, relativity. [pitt-einstein1905] (topics to confirm on the page)
- La mer: Concerts Lamoureux, Paris, 15 October 1905. [bnf-lamer]
- Salome: Dresden Court Opera, 9 December 1905, Ernst von Schuch. [boosey-salome]
- Demoiselles: 1907, five figures in broken, angular planes; first shown 1916. [wiki-demoiselles (weak)] (description ours)
- Scriabin 5: finished by 8 December 1907; self-published the next spring. [henle-scriabin5]
- The Kiss: "golden painting" (a description of the image; pass 2 dropped "in gold leaf": gac-kiss says "Oil on canvas"); first shown at the 1908 Kunstschau, Vienna. [gac-kiss] (museum dates it 1908-09: sources disagree, so "first shown 1908")
- Children's Corner: Durand, September 1908; six pieces, the last a cakewalk; Harold Bauer, 18 December 1908. [henle-childrenscorner]
- Monet: 48 paintings of the pond at Durand-Ruel, Paris, May 1909, with no horizon and no sky. [moma-monet-pdf, ngv-monet]
- Op. 11: February and August 1909. [henle-op11]
- Kandinsky: concert of Schoenberg's music in Munich, 2 January 1911; then paints Impression III (Concert). [finestre-kandinsky, interlude-kandinsky] (popular sources; still weak)
- Welte: at the end of 1912 or early in 1913 (Henle main text: "the end of 1912 or beginning of 1913"; Paris and summer 1912 are only Roy Howat's reader comment, so the card names no city), fourteen pieces on six rolls. [henle-welte] (pass 2)
- Pierrot: Berlin, Choralion-Saal, 16 October 1912; reciting voice and five players. [imslp-pierrot]
- Rite: Diaghilev's Ballets Russes, Théâtre des Champs-Élysées, Paris, 29 May 1913. [nac-rite, bso-rite]
- The four 1911-1913 cards (Kandinsky, Welte, Pierrot, Rite) each open with "After this site's cutoff".
- Images: Expo gate [commons-expo1889], The Kiss, Monet 1906 (Art Institute of Chicago), Kandinsky Impression III (photograph CC BY-SA 4.0, credit Lenbachhaus; the painting public domain), Rite dancers (PD-US on Commons; basis in media.tsv): licences per media.tsv; alt texts from the research's "seen" notes, the Rite's corrected by pass 1.

## Key works

- Gymnopédies: No. 3 printed 1888, No. 2 in 1895. [henle-gymnopedies]
- Faune: "from the flute's first notes to the full orchestra". [bso-faune]
- Pavane: a slow piano piece; chords that slide. [imslp-pavane, hutchinson-impressionism]
- Verklärte Nacht: six string players, Vienna 1902; "ten years before his music left the key" (1899 to 1908-09). [imslp-verklarte, henle-op11]
- Jeux d'eau: about fountains, Viñes 1902. [henle-jeuxdeau, imslp-jeuxdeau, ircam-jeuxdeau]
- Mahler 5: years shown as 1901–02 ("composed in 1901 and 1902, mostly during the summer months at Mahler's cottage at Maiernigg"); Cologne, 18 October 1904. [mahler-fdn (re-pointed, pass 2)]
- Salome: Dresden, December 1905. [boosey-salome]
- La mer: three movements. [bnf-lamer]
- Scriabin 5: finished December 1907, published by the composer in 1908. [henle-scriabin5]
- Children's Corner: six pieces, the last "Golliwogg's Cake-walk" (the score's and chapter 11's spelling; title only, no cover image, per the brief). [henle-childrenscorner]
- Préludes Book I: twelve, published 1910, after the cutoff; Voiles the second. [bnf-delphes, imslp-preludes1]
- Op. 11: three pieces, first played January 1910, two weeks after the cutoff. [henle-op11]
- Pierrot: reciting voice and five players; Berlin, October 1912, after this site's cutoff. [imslp-pierrot]
- Rite: Paris, 29 May 1913, also after the cutoff. [nac-rite, bso-rite]

## Bridges

- 1899: Pavane published in Paris [imslp-pavane]; Verklärte Nacht in Vienna [imslp-verklarte]; Maple Leaf Rag published in Sedalia, Missouri [brit-joplin (copied)]; Freud's book in November, dated 1900 [wiki-traumdeutung (weak), loc-freud]. Elgar's Enigma (in MAP's bridge) is left out: no source opened.
- 1909: Durand-Ruel shows 48 Monet water lilies in May; Debussy begins the preludes in December. [moma-monet-pdf, ngv-monet, bnf-delphes]
- 1911 (the text opens "After the cutoff"): Kandinsky hears Schoenberg in Munich on 2 January, Op. 11 on the programme; paints Impression III; first letter 18 January. [finestre-kandinsky, interlude-kandinsky (popular sources)] (Concerning the Spiritual in Art, 1911: left out.)

## Deeper

- deeper-satie: 3/4, "Lent et douloureux" [henle-gymnopedies] (Mutopia typeset from a Dover reprint), two sharps; G major seventh and D major seventh chords sharing F♯; tune on bar 5 beat 2; bars 1-31 then first ending (D major) and again with a second ending (F natural, D minor). [mutopia-37 (the .ly)]
- deeper-voiles: "Modéré", eighth = 88; bars 1-41 whole-tone, over a low B♭ that enters in bar 5 (bars 1-4 have no bass), apart from quick chromatic notes in bar 31 (Mutopia numbering; Ledoux numbers it 33) (`c8 d64 df c16.`, `fs64 g af16.`); bar 42 five flats, black keys G♭ A♭ B♭ D♭ E♭; bar 48 cancelled, "comme un très léger glissando". [mutopia-2207 (R), ledoux-voiles ("un chromatisme hirsute")] Times and shares. [M: Voiles] Ends about 3:14. [M: Voiles]
- deeper-whole-tone: only two whole-tone scales [intmus-nondiatonic ("only two unique whole-tone collections"; cite only, licence NC)]; diatonic against real planing [feezell-planing (cite only)]; Voiles uses the one with A♯ [mutopia-2207]; D4 parallel is real planing (a major chord under each note, tune on top) [RESEARCH D4].
- deeper-op11: B, G♯, G, then A, F; chords G♭-F-B, then "a chord with B♭ and A" [imslp-op11, vaisala-op11 (first chord G♭–F–B, second B♭–A)] (pass 2: the C♯/D♭ of chord 2 was unverified on the UE 1910 scan, so the page leaves it out; checked 2026-11-27 in
the studio's engraving read from that scan, studio 2602f36: bar 3's chord is B♭2, A3 and D♭4; the page still names only B♭
and A); D6 shares the cell and two of its three chords [RESEARCH D6].

## Glossary

- Cadence, Pedal point, Pentatonic scale, Timbre, Orchestration, Key, Chromatic harmony, Leitmotif: copied word for word from chapters 0, 2, 7 and 8 (no citations there).
- New: Whole-tone scale [intmus-nondiatonic]; Parallel harmony ("every note moving the same way ... its general shape") [hutchinson-impressionism, feezell-planing]; Celesta [vsl-celesta, cmc-celesta]; Atonality [henle-op11, vaisala-op11 (Op. 11 No. 1 "the first in his list of opus numbers" among the non-tonal works)].

## Weak claims (summary)

1. Debussy and the gamelan at the 1889 Exposition: ledoux-voiles (Godet quoted) plus one magazine (amscholar); Wikipedia dropped.
2. 25 May 1910: now worded "Debussy gave the first preludes" (BnF confirms the concert for No. 1; only the djupdal amateur list names Voiles).
3. (Resolved by pass 1) Celesta now rests on vsl-celesta and The Nutcracker on petipa-nutcracker; The Voyevoda (1891) restored by pass 2 on cmc-celesta.
4. (Resolved by pass 1) Pierrot's premiere now rests on IMSLP; the Rite's Nijinsky, Monteux, Ballets Russes on bso-rite.
5. Freud's 4 November 1899 date: Wikipedia (LoC gives 1900).
6. Les Demoiselles d'Avignon: Wikipedia.
7. Kandinsky's concert, Op. 11 on the programme, the letter: popular sources only.
8. La mer cover after Hokusai: Commons file page; the BnF page was not opened.
9. Image facts (Rusiñol, Rite dancers, Expo gate, Mustel celesta): Commons file pages.
10. Harp and piano ranges: Wikipedia (copied entries).
11. (Resolved 2026-11-27) Op. 11 and Faune note readings now come from the scores: the studio's engravings of the first
    editions (studio 2602f36), rendered as work/colour-and-the-key/op11 and faune, no longer the reference MIDIs.

## Gaps and owner decisions

- The owner's ear: nobody has listened to any span. Baiocchi's 4.5 kHz bandwidth (dull?), applause at the start of the harp clip, tape noise in Syrinx: unchecked.
- Gymnopédie recording: MacLeod, the owner's blind pick (2026-11-27); re-timed via GYM in make_chapter.py; score re-synced (course.sync_gymnopedie).
- Voiles: excerpt 0-145 s with a `loudness_exception` (-25.7 LUFS, limited by the climax at 1:45): owner ruling F.
- Celesta has no real clip (a gap, said on its card); the explorer has no strings (no clean muted-strings clip located in La mer) and no saxophone (licences unread).
- La mer's instruments (muted trumpet, cor anglais, glockenspiel or celesta, divided strings) are not located: the page names none.
- Not used until rulings: Jeux d'eau (Sutyagina, Krueger, IMSLP downloads), the Pavane (Dussaut, OAL), the Carmel Quartet's Op. 10/IV. A commented track slot for the Pavane or Jeux d'eau is in make_chapter.py; with five tracks already, it replaces the faune render.
- Six demo pairs against SCHEMA's 2-3: three are in-scene `{{demo}}` widgets (not shown in "Hear the ideas"), three are ab figures that also appear in "Hear the ideas" (three shown, as in other chapters). Coordinator to confirm.
- Sprechstimme and extended tonality (MAP concepts) are not glossary terms: neither has a sound on the page.
- Era line gap 1895-1899 (above).
- Europeana item page snapshots (browser) still to save for the four Romanian Radio rows.

## Pass 1 corrections (fact-check, 2026-11-26)

From work/colour-and-the-key/factcheck-pass1.md. chapter.json changes were made in make_chapter.py and regenerated.
The lines above are updated to match.

- Voiles, bar 42: key signature five flats (`\key bf \minor`), not six; the black keys spelled as the score does,
  G♭ A♭ B♭ D♭ E♭ (scene 3 choose answer, deeper-voiles, MEASURE.md).
- Voiles, bars 1-41: whole-tone "apart from a few quick chromatic notes in bar 31" (Mutopia numbering) [ledoux-voiles].
- Cutoff: "Voiles" belongs to a book written December 1909-February 1910, right at the cutoff, and published after it in
  1910 (story-intro, scene 2, voiles lede; track `composed` now "1909–10 (Book I)"). 25 May 1910 is worded "Debussy
  gave the first preludes" [bnf-delphes, djupdal-concerts].
- Chapter 7 ended with Grieg's orchestra changing one tune's colours (story-intro, scene 5), not with Wagner.
- hutchinson-impressionism now supports only planing, the ban on parallel fifths and octaves, and the Pavane's bar 27.
  Whole-tone claims re-cited to intmus-nondiatonic (scene 2, deeper-whole-tone, glossary). Diatonic and real planing
  re-cited to feezell-planing (deeper-whole-tone, glossary Parallel harmony). Hutchinson's description rewritten.
- Parallel harmony (scene 4 and glossary): "every note moving the same way, so the chord keeps its general shape";
  scene 4 names parallel fifths and octaves.
- Images: Rusiñol's Satie is a drawing ("drawn by", "drawn in black on brown paper"). The celesta has about four octaves,
  with MUSTEL on the board above the keys (scene 5 figure, explorer alt). The Rite dancers have "toes turned in" and
  "heads resting on their hands" (fold figure, Meanwhile alt). media.tsv records the Rite photo's PD basis (anonymous
  1913 publication) and the Kandinsky photo's CC BY-SA 4.0 licence, credited to the Lenbachhaus.
- Demo D3 (scene 3, idea-black-keys, demo label and `changes`): the tune crosses one half step, A♯ to B.
- Gamelan: ledoux-voiles replaces wiki-debussy (hero, scene 3, Meanwhile, turning point); alves-gamelan supports the
  tunings sentence. yale-gamelan (optional) was not added.
- Maple Leaf cross-references (scene 4, now-you-can-hear): "still comes home to its first key". Chapter 11's trio goes to
  a new key, so "stays in its key" was not used.
- Now-you-can-hear points to chapter 4's closed cadences instead of "chapter 3's chords led home by rule".
- Celesta: vsl-celesta and petipa-nutcracker replace wiki-celesta and wiki-nutcracker (scene 5, explorer card and
  range_cite, glossary, Meanwhile). The text now reads "felt-covered hammers strike steel bars" and "developed in Paris
  in 1886". The Voyevoda (1891) claim was dropped because no remaining source supports it (superseded by pass 2:
  cmc-celesta names it).
- Faune "finished in 1894" (begun 1892, completed October 1894) [bso-faune].
- Op. 10 named as a whole, not "its last movement" [henle-op11].
- Rite: bso-rite replaces wiki-rite (Ballets Russes, Monteux, Nijinsky); nac-rite keeps the date and theatre.
- Pierrot: from IMSLP only (Berlin, Choralion-Saal, 16 October 1912; voice and five players); wiki-pierrot dropped.
- Monet: "no horizon and no sky", not "no shore" (bridge 1909, Meanwhile 1903 and 1909).
- After the cutoff: bridge 1911 opens "After the cutoff". The four Meanwhile cards for 1911-1913 open "After this site's
  cutoff". Era line 1912 and 1913 labels say "after the cutoff". Key works Pierrot and Rite say so, and so do the 1913
  turning point and the band intro's Syrinx. The flute card says "this site's cutoff of 31 December 1909".
- Op. 11 deeper: the first chord's bass is spelled G♭ [vaisala-op11]. C♯/D♭ of chord 2 is still unverified on the UE score
  (pass 2: left off the page).
- Gymnopédie: score label reads "typeset by the Mutopia Project (Evin Robertson, from the Dover reprint of the 1895
  edition); the repeat written out by us". "Lent et douloureux" is given as the 1895 edition's marking (optional item).
  (Pass 2: "from a Dover reprint"; the marking now cited to henle-gymnopedies.)
- Harp excerpt: "played on the harp" (Europeana names no arranger; Renié dropped from chapter.json and media.tsv).
- Mahler 5 years now "1902–04", as IMSLP gives them (no source gives 1901). (Superseded by pass 2: 1901–02, Mahler Foundation.)
- Jeux d'eau "about fountains" [henle-jeuxdeau].
- Einstein "sends off" his papers between March and September (receipt dates).
- Welte rolls "in 1912 or early 1913" (Henle main text); henle-welte description updated. (Pass 2: "at the end of 1912 or
  early in 1913", no city.)
- Atonality glossary adds vaisala-op11.
- commons-lamer-cover: the dead BnF exhibition credit URL removed (description and media.tsv); the Commons page stays.
- mutopia-2207 credits Knute Snortum for "Voiles" (the .ly header and PDF footer, Mutopia-2015/01/16-1997; optional item).
- Sources removed: wiki-celesta, wiki-nutcracker, wiki-pierrot, wiki-rite, wiki-debussy. Added: intmus-nondiatonic,
  feezell-planing, ledoux-voiles, alves-gamelan, vsl-celesta, petipa-nutcracker, bso-rite, henle-jeuxdeau, vaisala-op11
  (nac-rite was already present).
- Still weak: Freud's date; Demoiselles; Kandinsky 1911; Debussy playing Voiles on 25 May 1910.

- Voiles loudness exception (-25.7 LUFS, peak-limited by its own climax; plain gain only): granted by the director, ruling F, 2026-11-26.

## Pass 2 corrections (fact-check, 2026-11-26)

From work/colour-and-the-key/factcheck-pass2.md. chapter.json changes were made in make_chapter.py and regenerated;
media.tsv follows. The lines above are updated to match; superseded pass 1 lines are marked.

- Scene 1 ask: "Lent et douloureux" as the 1895 edition's marking now cites henle-gymnopedies with mutopia-37
  (Mutopia says only "Source: Dover Edition"). deeper-satie cites henle-gymnopedies for the marking and says Mutopia 37
  was "typeset from a Dover reprint"; the score label says "from a Dover reprint", mutopia-37's description "from a
  Dover edition", and media.tsv's score row "from a Dover edition".
- Scene 5: Wagner "tied short themes to characters, places and ideas" (chapter 7's wording), not "a short theme to
  each character".
- Scene 5: "Tchaikovsky first used it in 1891, in The Voyevoda" restored, cited to cmc-celesta (which names it, late
  1891); cmc-celesta's description says so. Pass 1 had dropped it for want of a source.
- Cutoff flags (optional items, applied briefly): scene 6's Op. 11 render "published after the cutoff"; the scene 6
  close "Chapter 13 follows where this music led later" (was "after 1913"); era line "Voiles published, after the
  cutoff"; the op11 lede and the 1909 turning point "just after (this site's) cutoff"; key works Préludes "after the
  cutoff" and Op. 11 "two weeks after the cutoff".
- deeper-voiles: bar 31 kept (Mutopia numbering) with "(Ledoux numbers it 33)", cited to mutopia-2207 and ledoux-voiles;
  the low B♭ "enters in bar 5" (bars 1-4 have no bass).
- deeper-op11: the C♯/D♭ of the second chord stays unverified on the UE 1910 scan, so the page now says only "a chord
  with B♭ and A" (Väisälä); vaisala-op11's description gives "the first chord spelled G♭–F–B, the second B♭–A".
- lamer lede: "Romanian Radio recorded this performance" (Europeana: "made at Radio Hall on 4 December 2015").
- Syrinx (1913): new source imslp-syrinx ("Composition Year: 1913"), cited on the flute card and in the band intro.
- Mahler 5: "1901–02" (key works); mahler-fdn re-pointed to
  https://mahlerfoundation.org/mahler/compositions/symphony-no-5 ("composed in 1901 and 1902, mostly during the summer
  months at Mahler's cottage at Maiernigg"; first performed Cologne, 18 October 1904); the IMSLP note dropped.
- Key works: "Golliwogg's Cake-walk" (the score's and chapter 11's spelling).
- Meanwhile: The Kiss is Klimt's "golden painting" ("in gold leaf" dropped: gac-kiss says "Oil on canvas"; media.tsv's
  title now "oil on canvas" too); Kandinsky "then paints Impression III (Concert)"; the Welte rolls "at the end of 1912
  or early in 1913", no city (Paris and summer 1912 are only Roy Howat's reader comment; henle-welte's description
  says so).
- ledoux-voiles in full: Claude Ledoux, "Quelques rapports Occident-Orient vus par le petit bout de la lorgnette...
  (par le biais d'une analyse de « ...Voiles » de Debussy)", JFREM 2005; it numbers the chromatic bar 33.
- eu-arabesque's description: "played on the harp", not "arranged for harp".
- Sources: added imslp-syrinx; changed mahler-fdn (URL and description), ledoux-voiles, vaisala-op11, henle-welte,
  mutopia-37, eu-arabesque, cmc-celesta.

## Fact-check and reader panel, 2026-11-27 (full build with the renders)

- Dukas 18 May 1897, Société Nationale, Dukas conducting [bso-dukas, bruzane-dukas]: CONFIRMED. Faune 22 Dec 1894, Doret;
  Fromont 1895, E. 1091 F. [bso-faune, imslp-faune]: CONFIRMED. Op. 11 dates, Werndorff, UE October 1910, U.E. 2991, "the
  two pivotal works" [henle-op11, imslp-op11]: CONFIRMED. Jeux d'eau 1901, Viñes 5 April 1902, Société nationale
  [ircam-jeuxdeau, henle-jeuxdeau]: CONFIRMED (imslp-jeuxdeau gives only "1902-04"). MacLeod credit CONFIRMED.
- Pavane: composed and published 1899, Demets E. 623 D. [imslp-pavane]: CONFIRMED. Bar 27's chords in parallel motion
  [hutchinson-impressionism]: CONFIRMED; "chords of four notes" dropped (the source says dominant ninths); "the tune
  comes home" now cites sibley-pavane alone (bar 28 measured against the print, MEASURE "Pavane").
- Pavane rec: Commons licenses the file CC BY-SA 2.0, the label's EFF OAL recorded as interchangeable, no OAL version;
  source "Pandora Music". rec and SOURCES now say so ("1.0" and "Pandora Records" dropped). Scene 4 names Dussaut, 1976
  [commons-pavane-dussaut].
- Krueger: "sequenced MIDI" rests on the piano-midi.de origin (the Commons source line), not on Commons wording; the
  file's own tags say "Creative Common License V2.0 by-sa Germany" against the Commons template 3.0 DE (credit follows the
  template). SOURCES date 2008-04-01 (Commons upload).
- Turning point added: 1905, La mer, Concerts Lamoureux, 15 October [bnf-lamer] (design check: gaps of 63% of the span).
- CLOSED 2026-11-27, accepted by the owner's ear (ch10 listening page: faune, op11 and jeux-deau all "yes", no notes;
  relayed by the director). Evidence kept: Faune B♯ (end of bars 1-2): unverifiable by the fact-checker (scans blocked); the studio's pixel reading and the
  Commons reference MIDI (C5) agree; the page names no note there.

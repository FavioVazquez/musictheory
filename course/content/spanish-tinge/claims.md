# Claims, chapter 9 (The Spanish tinge: Latin America and the Caribbean, 1840-1920)

One line per factual claim on the page, with the source id(s) from chapter.json `sources`. Listening-moment times and
anything said about what happens on a particular recording (returns, stops, entries, regularity of the beat) are
measurements: each points to its MEASURE.md section ("M: ..."). Teaching advice, offered feelings and handles ("the first
tune", "a split-second stop", "limps, then walks") are not claims. Drafted 2026-11-26; fact-check pass 1 applied 2026-11-26
(work/spanish-tinge/factcheck-pass1.md; "Pass 1 corrections" at the end; lines it changed are marked "(pass 1)"); pass 2
applied 2026-11-26 (work/spanish-tinge/factcheck-pass2.md; "Pass 2 corrections" at the end; lines marked "(pass 2)"). Every source was opened by the research passes (work/spanish-tinge/RESEARCH.md section 6) or is a file or
record page the research read for rights (its sections 1 and 3), unless marked (copied): those entries are copied word
for word from another chapter's sources, opened by that chapter's research. **(weak)** = rests on Wikipedia, a Commons
file page, an unofficial scan or a snippet only, or on the research's own description with no source opened.

## The owner's blind picks, 2026-11-27 (supersede the El choclo sung, Corta-jaca and Amapá track lines below)

To fact-check before the commit goes to design. Lines below about Villoldo's sung record as the track, the Corta-jaca
record and the Amapá record now describe text that is gone or moved; the history lines (Corta-jaca 1895/1899/1904, the
Catete, Amapá recorded 29 December 1913) still stand, Amapá now as prose only in scene 6.
- Scene 4: "El choclo" played by the band of the city of Buenos Aires, recorded 1907. [commons-elchoclo-banda ("Interpreter:
  Buenos Aires City Band. Recorded in 1907")] (**weak**: a Commons file page; label and matrix unknown)
- Villoldo himself recorded "El choclo" in 1907, in its first version with words. [commons-elchoclo-villoldo ("played by himself.
  First lyric version. Rec. 1907.")] (fact-check 2026-11-27: the page does not say he sings, so the page no longer does)
- The band keeps a beat of about 80 steps a minute, two to a bar. [M: El choclo, municipal band, beat]
- Three strains, then all three again; the first strain comes back once; the band stops for half a second at the end of
  every strain, and every four bars in the second strain. [M: El choclo, municipal band]
- "Strain", as in the marches of chapter 8 (glossary definition copied from chapters 8 and 11).
- Scene 5: "Cubanita" by Chiquinha Gonzaga, a habanera she wrote in 1898, played by the Grupo Chiquinha Gonzaga (Antonio
  Passos, flute; Tute, guitar; Nelson Alves, cavaquinho) and recorded in 1908. [commons-cubanita ("Choro habanera
  'Cubanita', composed by Chiquinha Gonzaga in 1898 ... Recorded in 1908"), met-cavaco] (**weak**: Commons file page; the
  1898 date cites choromusic.com)
- The flute plays the tune; guitar and cavaquinho keep a steady pulse under it. [M: Cubanita (blind: flute alone in every
  fermata; accompaniment an even eighth-note pulse)]
- Guitar and cavaquinho stop and the flute holds a high note alone, twice in every pass of the first section. [M: Cubanita]
- Before each return the group stops for a split second and plays its opening chords; the first section is heard five
  times; the whole piece four times, the last second section cut to half. [M: Cubanita]
- "Corta-jaca" ... is a maxixe, after a couple dance of Rio. [nascimento-cortajaca, marcilio-maxixe] (fact-check 2026-11-27: Marcílio p. 51, "O Corta Jaca é considerado
  um maxixe"; published as "tango brasileiro", p. 50; the page says "is counted a maxixe")
- Nazareth at the piano with Pedro de Alcântara on piccolo, "Odeon", recorded 1912, the disc dated 1913. [ims-odeon,
  commons-odeon-audio] (as the explorer note before)
- Odeon: a split-second stop before the first section returns; a third section in a major key, played twice; form A A B B
  A C C A A B B A. [M: Odeon] ("major key": measured chroma, D major against B minor, and the published score's E major
  trio against C sharp minor)
- The listen-intro: two of the four period records come after the cutoff (Romeu 1915, Odeon 1912).
- Explorer notes: Passos, Tute and Nelson Alves play in Cubanita (scene 5). [commons-cubanita]
- Claves card photograph: Hannes Grobe, CC BY 3.0, via Wikimedia Commons (file page dated 2 May 2010). [commons-claves-img]

## Renders (course lane; Solace done 2026-11-27)

- **Solace, track `solace`** (render of score-solace-mutopia, Mutopia 482): done 2026-11-27. The render has the
  repeats unfolded (148 bars in its notes.json `measures`), quarter = 72, GM piano (`render-score.sh ... solace
  --tempo-bpm 72`); work/spanish-tinge/solace/index/ holds audio-0.ogg, notes.json and score.svg, and chapter.json's
  solace track has `render` and `score`. SOL in make_chapter.py reads notes.json `measures`, so the sections, cues, quiz
  target and the scene 6 span come from the render (MEASURE.md "Solace"). The track and the page text that depends on
  it were kept.
- **Demos D1-D4** and the explorer piece (ensemble.py) are rendered by the build. Check rule 6's loudness match (1 LU),
  above all D2 (three strokes against four) and D4 (five against three). D3's notes are read by hand from the .ly
  (MEASURE.md "Solace"): checked against the render's notes.json 2026-11-28, bars 5-8 match.
- **Explorer samples**: cavaquinho = GM 25 (steel-string guitar), bandoneón = GM 23 (tango accordion), güiro and claves
  = GM drum keys 73/74 and 75.

## Not to use until the owner rules (from RESEARCH and the brief)

- Images: the Greco orquesta photograph (US status), the El choclo 5th-edition cover, the Café Riche menu. Not used.
- The colourised Gonzaga portrait: not used; the roundel is the small 1877 original.
- Morton's 1938 recording: never played (Circle Records began issuing these recordings in 1947, pass 2; protected under
  the CLASSICS Act). Quoted in two short
  phrases only.
- "St. Louis Blues" records of 1915 and 1919 fail the gate: linked to chapter 12, not played.

## Cover, hero, story-intro

- Antonio Romeu's orchestra, Cuban, record of 1915 (Victor 67679, matrix B-16378, recorded 25 August 1915 per Díaz Ayala; the IA item says 24 August) (pass 1), a danzón. [ia-percheros, fiu-danzon] ("Cuban danzon" is the uploader's description: weak for "Cuban orchestra")
- Hero image: Avenida Central (now Avenida Rio Branco), Rio, IMS glass negative; photograph by Marc Ferrez, 1900-1910 (Commons; Wikidata Q65621488 stores the decade only) (pass 2); tram rails, horse carts, young trees, lamp posts, building lettered INSTRUCÇÃO GRATUITA. [commons-avenida] (seen by the research).
- In Cuba the contradanza became the danza, the danza habanera, then the habanera. [fw4066]
- A Spanish songwriter's "song from Havana" announced in Paris: El arreglito, "chanson havanaise", about 1863 (pass 2: no issue date seen; the volume runs December to November). [menestrel-1863] (snippet of Google Books volume EdAJAQAAMAAJ; good primary)
- A pianist from New Orleans spent years in Cuba and the Caribbean (pass 1): Gottschalk, Cuba 1854-55, the Caribbean 1857-62. [yale-gottschalk, ecu-gottschalk; scene 1's sources]
- In 1938 Morton gave the rhythm a name in jazz, the "Spanish tinge". [ecu-rounder] (track titles "The Spanish tinge")
- Roundel: Chiquinha Gonzaga, 1877 (no citation on the page; commons-gonzaga-1877, media.tsv).
- Story-intro: chapter 7 heard the habanera under Carmen; chapter 8 met Gottschalk who toured the Americas (pass 1: chapter 8's words). [chapter 7 text story-4; chapter 8 text fold "Meanwhile in Paris: Gottschalk" ("toured the Americas"), american-roots text.md:89]
- Records made between 1907 and 1915. [commons-elchoclo-villoldo; ia-percheros]
- On the old records the rhythm is hard to pick out. [M: RESEARCH section 1, "Rhythm (fold, low band)": no record shows the habanera bass]

## Era line (page.era_line)

- 1845 Gottschalk's Salle Pleyel debut, 2 April [ah-gottschalk]; 1854 Cuba [yale-gottschalk]; 1859 La paloma, Madrid [bnf-paloma]; 1863 El arreglito [menestrel-1863]; 1868 Ten Years' War, 10 October [loc-1898]; 1875 Danzas cubanas begin (1875-95) [ac-cervantes]; 1879 first danzón [fw4066, ecu-failde]; 1888 Azul... [mch-azul]; 1893 Brejeiro [ims-brejeiro]; 1895 Corta-jaca composed [nascimento-cortajaca]; 1903 El choclo (1903 or 1905) [tt-premiere]; 1907 Villoldo's record [commons-elchoclo-villoldo] (weak: Commons date); 1909 Solace [imslp-solace]; 1913 tango craze [benn-tango]; 1914 Catete [nascimento-cortajaca] and St. Louis Blues [loc-stlouis-blog].
- Largest gap 9 years (1879-1888, 1845-1854): 11% of the span, within SCHEMA's 15%.

## Scene 1

- D1 demo: the habanera strikes pulses 1, 4, 5, 7 of eight; even eighths 1, 3, 5, 7. [sfln069 (the habanera: dotted eighth, sixteenth, two eighths); arithmetic]
- Habanera: a bass rhythm of a long note, a short one and two even notes; named after Havana; also the dance and song. [cod-habanera, wiki-habanera (weak)] (glossary copied from chapter 7)
- Chapter 7 heard it in the low strings at the start of Bizet's Habanera. [chapter 7 text story-4, cue "The bass alone"]
- Contradanza → danza → danza habanera → habanera. [fw4066]
- Iradier's "La paloma": published Madrid 1859, Paris 1864. [bnf-paloma] (MAP's "c.1860" corrected per RESEARCH)
- "El arreglito" announced in Paris, about 1863 (pass 2), as a "chanson havanaise". [menestrel-1863] (snippet; the page was not viewable) Not 1862 (RESEARCH section 4). Chapter 7's text says "early 1860s"; only its oc-carmen source note gives 1862 (pass 1): director's call.
- About twelve years later (1875) (pass 2) Bizet based Carmen's Habanera on it. [concise-yradier] (1875 = Carmen's premiere, chapter 7)
- Gottschalk spent a year in Cuba in 1854-55, and from early 1857 to early 1862 toured the Caribbean, often staying in Havana (pass 1). [yale-gottschalk (1854-55), ah-gottschalk ("roaming about the Antilles"), 64p-gottschalk, ecu-gottschalk (left 1862)]
- Gottschalk image: Brady studio, about 1855-65; top hat in his right hand (caption copied from chapter 8).

## Scene 2

- Claves: two wooden sticks struck together. [commons-claves: "the sound of claves"] (description ours; chapter 13 says the same: "claves (two wooden sticks)")
- Tresillo: three strokes on 1, 4, 7, spaced 3+3+2; the habanera with its third stroke left out and its second held over ("ties the sixteenth to the next eighth"). [sfln069]
- Chapter 13 hears the tresillo as the first bar of the 3-2 clave, a two-bar rhythm of the son; no record in the course plays the clave; chapter 13 plays it on claves. [chapter 13 text story-3 and glossary Clave] ("son, a later Cuban dance music": chapter 13, fiu-son there)

## Scene 3

- "Percheros y colgadores", danzón by M. A. Delgado, Orquesta de Antonio Romeu, recorded for Victor on 25 August 1915 (Victor 67679, matrix B-16378) (pass 1), after this site's cutoff (pass 2). [fiu-danzon (Romeu discography, PDF p. 19), ia-percheros (says 24 August)]
- The first tune twice from the start; new music; the first tune returns after about 22 s; three A's; D longer; no final return; each part about 22 s. [M: Percheros]
- Rondo: a form returning to one tune between contrasting episodes, A B A C A (glossary copied from chapter 4); chapter 4 met it at the end of Mozart's Eine kleine Nachtmusik. [chapter 4 text fold "the rondo", kv-525 there]
- Danzón definition (first section returns between new ones). [fw4066, fiu-danzon]
- Faílde's "Las alturas de Simpson", first played 1 January 1879, Liceo, Matanzas; "generally accepted as being the first danzón"; form A B A C. [fw4066, ecu-failde] (pass 1: the date and place are from EcuRed only; Folkways has 1879 and A B A C)
- Later danzones: A B A C A D. [fiu-danzon]
- Romeu's 1915 record: after the third A two more new parts, no return at the end. [M: Percheros]
- The orchestras mixed winds, violins, double bass, timpani and güiro; the sources list them differently. [fw4066, fiu-danzon] (RESEARCH: "Folkways and Díaz Ayala differ (figle or not)")
- Romeu's was one of the first charangas francesas [fw4066, cover: "una de las primeras charangas francesas"]; on his
  records of 1916-1925 a flute leads, with piano, violins and a low wind instrument [fiu-danzon: Díaz Ayala describes
  records of 1916-1925] (pass 2).
- Güiro image: Met 501289, Cuba, late 19th century, CC0; a band of parallel grooves cut across its belly (pass 1); a stick scraped along them. [met-guiro] (seen by the research)
- Chapter 11's rags return to their first strain. [chapter 11 castle-house sections "Strain A returns"; glossary Strain]

## Scene 4

- "El choclo", tango by Ángel Villoldo; on the 1907 record Villoldo himself sings the first words he wrote for it ("performed by himself, first lyric version"). [commons-elchoclo-villoldo] (weak: Commons file page, uploader "own"; label and matrix unknown)
- The music begins after the noise; the beat is far less regular than the danzón's. [M: El choclo, start and beat] (**weak**: measured only; may be the transfer; owner's ear first)
- Tango: the couple dance and song of Buenos Aires and the Río de la Plata; by 1913 the rage of Paris. [benn-tango (the
  dance, Paris), commons-elchoclo-villoldo (the song: a sung tango record), tt-bandoneon (tango in the Río de la Plata)]
  (pass 2: tt-bandoneon alone did not support "couple dance and song"; same cites in the glossary)
- Villoldo 1861-1919. [tt-villoldo]
- El choclo dated 1903 or 1905 (pass 1); the programme of 7 February 1903, from El Americano, lists a Villoldo "danza criolla" that may be it; the story of its first night there was first told in 1965 and is a legend. [tt-premiere]
- Bandoneón: square, worked by bellows, buttons at each end; in the Río de la Plata from about 1870; in tango bands a little before 1910. [tt-bandoneon; the description from the image, commons-bandoneon-img (seen)]
- Bandoneón image: instrument of 1900, Händel-Haus Halle, photo Dguendel 2023, CC BY 4.0; round metal-rimmed holes at each end and a hand strap (pass 1: not "studs of buttons"), inlaid flowers, plate lettered BANDONION. [commons-bandoneon-img] (seen by the research)
- Fold: 1906 copies of the tango La morocha travelled the world on an Argentine training ship (the frigate Sarmiento). Music by Enrique Saborido [tt-paris], words by Villoldo [tt-villoldo: "'La morocha', with simple lyrics and made in
  a hurry for the composer Enrique Saborido"] (pass 2).
- Fold: 1907 Gath & Chaves sent Villoldo, Gobbi and Flora Rodríguez to Paris to record (pass 1). [benn-tango]
- Fold: tango danced in Paris by 1911, a craze by 1913, Archbishop of Paris's ban January 1914, after this site's cutoff
  (pass 2). [benn-tango] (MAP's "sheet music in Paris by about 1906" not used: unsupported, RESEARCH section 5)

## Scene 5

- "Corta-jaca" by Chiquinha Gonzaga (1847-1935), played by the Grupo Chiquinha Gonzaga, recorded 1910-1912 (after this site's cutoff, pass 2): Antonio Passos, flute; Tute, guitar; Nelson Alves, cavaquinho. [cravo-gonzaga (dates), commons-cortajaca (weak: file page; label unknown)]
- The flute plays the tune, on top; guitar low; cavaquinho strums in between. [line-up from commons-cortajaca] (**weak**: not measured; owner's ear first; M: Corta-jaca, Instruments)
- Choro: a small instrumental group of Rio (often flute, guitar, cavaquinho) and its music. [commons-cortajaca] (**weak**: only the file page; "of Rio" not in an opened source) (pass 2: still **weak**, text and glossary
  unchanged; no real source for it, such as IPHAN's file on choro, has a URL in RESEARCH.md or the chapter's sources;
  find one before publishing)
- "Corta-jaca" is also called a maxixe, after a couple dance of Rio. [commons-cortajaca ("Choro (maxixe)"), marcilio-maxixe] (the definition's "late nineteenth century": to check in marcilio-maxixe)
- A split-second stop before each new section; the first section comes home. [M: Corta-jaca]
- Written in 1895 for the stage, for the operetta Zizinha Maxixe (pass 2: not "burlesque"; both sources say only
  "opereta"); published April 1899 as a tango for piano, "Gaúcho"; a hit in 1904 in the revue Cá e lá. [nascimento-cortajaca, marcilio-maxixe] (cravo-gonzaga gives 1897: conflict noted in the source line)
- 26 October 1914: Nair de Teffé, wife of President Hermes da Fonseca, played it on the guitar at a farewell reception in the Palácio do Catete (pass 2: "farewell reception" is from Marcílio p. 54; Nascimento
  p. 39 has the reception and the programme); 7 November 1914, Rui Barbosa attacked it in the Senate. [nascimento-cortajaca (Catete, A Rua 6 Nov 1914), marcilio-maxixe (Senate, DCN 8 Nov 1914 p. 2789)]
- Whole hearing: the first section three times; the second section twice. [M: Corta-jaca]
- Nazareth: "Brejeiro", his first "tango brasileiro", 1893; "Odeon" 1909 or 1910. [ims-brejeiro, ims-odeon, ims-bio] (IMS conflict: work page about 1909, biography 1910)
- The explorer plays Nazareth at the piano in "Odeon", recorded in 1912 (IMS), after the cutoff; the disc, Odeon 108791, is dated 1913 (Discografia Brasileira, Commons; label "Flauta e piano") (pass 1). [ims-odeon, commons-odeon-audio]

## Scene 6

- Joplin, the ragtime composer of chapter 11, published "Solace", "A Mexican Serenade", in 1909 (Seminary Music Co., New York). [imslp-solace]
- D3: the first strain over an even bass, then Joplin's bass (bars 5-8); the left hand is the habanera. [mutopia-482 (the .ly); M: Solace]
- The score lights up as it plays (render; done 2026-11-27: chapter.json's solace track has `render` and `score`, and
  work/spanish-tinge/solace/index/ holds score.svg and notes.json).
- Morton, 1938, recorded by Alan Lomax at the Library of Congress: a musician who could not put "tinges of Spanish" in his tunes would never get "the right seasoning" for jazz, as Lomax printed his words in 1950 (Mister Jelly Roll) (pass 1). [ecu-rounder (Coolidge Auditorium, May, June, December 1938); mjr-p62 for the wording] (pass 1: loc-card dropped, a card for "Jelly Roll blues", June-August 1938; no URL for the AFC 1938/001 collection record is known) (**weak** for the exact words: Lomax's edited text of 1950, from an unofficial scan; check a library copy. Two short phrases only: the book is in copyright)
- Spanish tinge: his phrase, naming the Latin American rhythms in ragtime and early jazz. [ecu-rounder] (the gloss "habanera and tresillo above all" is ours)
- Circle Records began issuing these recordings in 1947 (the museum says "much of" the material); they are still
  protected (pass 2). [lahm-circle, usco-pre1972]
- 29 December 1913: Europe's Society Orchestra (the dance band of chapter 11) recorded "Amapá" by Juca Storoni; the same day "Too Much Mustard". [loc-amapa (matrix C-14248-1, 29 Dec 1913), loc-mustard (copied; Victor 35359, 29 Dec 1913), st-europe-orch (copied)]
- "Amapá" is a Brazilian maxixe. [st-europe-orch] (pass 1: no longer weak; the label subtitle is "Maxixe Bresilien (Le Vrai)", Syncopated Times discography. Also in the track title "(maxixe)" and its lede "this Brazilian dance tune".)
- Amapá's form: A and B twice, a middle tune C twice, then A and B twice more. [M: Amapá]
- Europe image and caption copied from chapter 11 (photograph published 1922).
- Handy wrote the "St. Louis Blues" in September 1914, in Memphis, and set one strain over a tango rhythm. [loc-stlouis-blog (September 1914; "tango introduction"), freeland-stlouis (Pace & Handy, Memphis; "shifted to a tango rhythm")] (intro against bridge: both may be true, RESEARCH section 5)
- Chapter 12 plays that strain, sung by Bessie Smith in 1925. [chapter 12 track st-louis, section "The minor strain", 90.74-147.96] (the page claims only that Handy's score has the tango rhythm, as chapter 12's cue does)
- The records of 1915 and 1919 are too worn to play here. [RESEARCH section 1: -29.31 and -29.83, fail]

## Think-aloud

- The first tune twice before anything new; each part about 22 s, close to 32 beats; after the third return a longer part and a last part, no return. [M: Percheros (IBI 0.697 s: 22.4 s = 32 beats)]

## Now you can hear

- In chapter 12's "St. Louis Blues", Handy's score sets one strain over a tango rhythm (pass 1: softened; the step on Bessie Smith's record is unmeasured). [freeland-stlouis]
- Chapter 4's rondo; chapter 11's rags come back to their first strain. [as scene 3]

## Track ledes and credit lines

- percheros: see scene 3; "the shape the danzón has had since Faílde's first of 1879" (returns between new parts). [fw4066, fiu-danzon]
- el-choclo: 1903 or 1905 (pass 1) [tt-premiere]; sung by the composer, 1907 [commons-elchoclo-villoldo (weak)]; public domain in the US and Argentina (Commons PD-US-record-expired, PD-AR-Music).
- corta-jaca: 1895 for a stage show, published 1899 as "Gaúcho" [nascimento-cortajaca]; group and years [commons-cortajaca]; "it stops at about 6.4 kHz" [M: gate, bandwidth 6.4 kHz (R)]. Not called "filtered by its archive": who filtered it is not proven (RESEARCH section 1).
- amapa: matrix, date [loc-amapa]; Too Much Mustard the same day [loc-mustard]; 1913 the height of the Paris craze [benn-tango]; "Brazilian dance tune" (above); rights line "published before 1926" (pass 1: not "published 1913" for a 29 December 1913 recording).
- solace: published New York 1909, "A Mexican Serenade" [imslp-solace]; no recording before 1926 found (RESEARCH section 2).

## Explorer (band)

- Flute range B3-D7 [vsl-flute (copied)]; violin G3-A7 [vsl-violin (copied)]; piano A0-C8 [wiki-piano (copied; weak)].
- Cavaquinho (D4-D6, tuned D G B D), guitar (E2-B5) and bandoneón (G2-A6) ranges: **unsourced** (marked "range not yet sourced" on the page). To source or drop.
- Cavaquinho: a small guitar with four strings; the Met's Portuguese cavaco, 19th century. [met-cavaco] Alt text (pass 2): "A small guitar-shaped instrument with a round, flat head pierced for four pegs, only one string
  left (black-and-white photograph)".
- Bandoneón: as scene 4 [tt-bandoneon]; excerpt Poniol60, 2011, CC BY-SA 3.0 [commons-bandoneon-audio].
- Güiro: a gourd cut with a band of parallel grooves (pass 1), scraped with a stick; Met güiro, Cuba, late 19th century [met-guiro]; played in the danzón orchestras [fw4066, fiu-danzon]; the only open clip is 8 s [R].
- Claves: two short wooden sticks; chapter 13 plays the clave on them [chapter 13 demo-clave, program drums, key 75]; excerpt public domain [commons-claves].
- Flute excerpt: Agenor Bens, flute, with Arthur Camilo, piano, Callado's "Cruzes, minha prima!", 1913. [commons-cruzes] (weak: file page)
- Violin excerpt: Gabriel Croitoru with Horia Mihail, Romanian Radio, 3 October 2015. [eu-elchoclo] (arranger not named: owner ruling 13 in RESEARCH section 10)
- Piano excerpt: Nazareth (piano) and Pedro de Alcântara (piccolo), recorded 1912 (IMS), disc Odeon R 108791 dated 1913 (pass 1). [ims-odeon, commons-odeon-audio]
- Agustín Barrios's Habanera of 1923 is too noisy (gate -33.03, R).

## Meanwhile

- 1845 Gottschalk, born New Orleans 1829, in Paris since 1842 (pass 1: American Heritage, arrived at thirteen; EcuRed says 1841), Salle Pleyel debut 2 April. [ah-gottschalk, ecu-gottschalk]
- 1854-55 first Cuba stay; early 1857 to early 1862 tours the Caribbean, often staying in Havana (pass 1). [yale-gottschalk, ah-gottschalk, 64p-gottschalk, ecu-gottschalk]
- 1859 La paloma, Madrid; Paris 1864. [bnf-paloma]
- 1863 El arreglito announced, about 1863 (pass 2; the card's `when`); Bizet's Habanera based on it. [menestrel-1863, concise-yradier]
- 1868 Ten Years' War begins 10 October. [loc-1898]
- 1869 Gottschalk dies 18 December at Tijuca, near Rio. [64p-gottschalk, ecu-gottschalk]
- 1875-95 Cervantes, about 45 Danzas cubanas. [ac-cervantes]
- 1879 Las alturas de Simpson, 1 January, Liceo, Matanzas. [fw4066, ecu-failde]
- 1881 Memórias póstumas de Brás Cubas as a book, after the 1880 serial. [brown-machado]
- 1888 Darío's Azul..., Valparaíso. [mch-azul]
- 1893 Brejeiro, Fontes & Cia. [ims-brejeiro, imslp-brejeiro]; card image Nazareth, 1908 (desc only).
- 1894 Avenida de Mayo opens 9 July. [ba-avmayo]
- 1895 war resumes 24 February. [loc-1898]
- 1895 Corta-jaca written for the operetta Zizinha Maxixe (pass 2: not "burlesque"). [nascimento-cortajaca, marcilio-maxixe]
- 1899 Dom Casmurro. [brown-machado]
- 1899 "Gaúcho" published in April, Casa Vieira Machado. [nascimento-cortajaca] (RESEARCH: "Casa Vieira Machado, Rio (Nascimento p. 40)")
- 1903 or 1905 El choclo: programme of 7 February 1903 from El Americano (pass 1). [tt-premiere]
- 1906 La morocha aboard the Sarmiento; music by Enrique Saborido [tt-paris], words by Villoldo [tt-villoldo] (pass 2).
- 1907 Gath & Chaves sends Villoldo, Gobbi and Flora Rodríguez to Paris to record (pass 1). [benn-tango]
- 1908 Teatro Colón opens 25 May. [arg-colon]
- 1909 Solace, New York. [imslp-solace]
- 1909 or 1910 Odeon, Rio. [ims-odeon, ims-bio]; card image the Odeon label; alt (pass 2) describes what is printed: "The orange paper label of Odeon Record no. 108791:
  'Odeon', Tango, Flauta e piano, Pedro Ancantara e Nazareth" (no date is printed on it).
- 1914 January, the Archbishop of Paris's ban. [benn-tango]
- 1914 September, St. Louis Blues, Memphis. [loc-stlouis-blog, freeland-stlouis]
- 1914, 26 October, Catete. [nascimento-cortajaca]
- Not used: Teatro Amazonas 1896 and Martí's death, 19 May 1895 (their sources, Agência Brasil and EcuRed "José Martí", have no URL in RESEARCH's table); the Avenida Central's opening (no source).

## Turning points, key works, bridges, deeper

- Turning points: 1879 [fw4066, ecu-failde]; 1903 or 1905, the El Americano programme (pass 1) [tt-premiere]; 1913 craze and Europe's record of Brazilian dance music [benn-tango, loc-amapa] ("Brazilian": weak, as above); 1914 Catete and the Senate [nascimento-cortajaca, marcilio-maxixe]. The 1913 and 1914 points say "after this site's
  cutoff" (pass 2).
- Key works: as the claims above.
- Bridge 1909: Seminary Music, New York, 1909 [imslp-solace]; Odeon 1909 or 1910 [ims-odeon, ims-bio].
- Bridge 1914: as scene 5 and 6.
- deeper-cells: habanera and tresillo [sfln069]; cinquillo pulses 1, 3, 4, 6, 7 [sfln069, fw4066] (pass 1: the SFLN069 guide, pp. 6-7, spells the cinquillo; "a rhythm at the heart of the Cuban danza and danzón" [sfln069, fw4066]); the shared stroke on pulse 4 is "a stroke they share between the beats" (pass 1: softened, since pulse 7 is off the beat too); the 3-2 clave opens with a tresillo [chapter 13]. (pass 2: sfln069 is a guide to the Puerto Rican danza; "Cuban" in
  "the Cuban danza and danzón" rests on fw4066.)
- deeper-danzon: 1879 A B A C [fw4066]; A B A B → A B A C → A B A C A D [fiu-danzon]; Romeu's form and lengths [M: Percheros] (pass 2: the page counts the opening A, played twice, as one part, so "the first
  five parts" are A B A C A, then D and E: seven lettered parts; Díaz Ayala's "seis partes" stays in the fiu-danzon
  note only and is not on the page); 86 beats a minute [M].
- deeper-solace: 2/4, "Very slow march time", Mutopia 482 from the 1909 original [mutopia-482]; four-bar intro, A A B B A C C D D [the .ly]; habanera left hand in 11 of the first strain's 16 bars (bars 10, 12, 18, 19 and the endings 20-21 differ), the bass held a dotted quarter (`d4. d8`), three quarters of the bar [the .ly] (pass 1; not "every bar", not "the first half"); the solace section label "Third strain, in F major" (pass 1, not "a key higher"); key signature of one flat from bar 55, F major [the .ly `\key f \major`]; the first strains in C major (no key signature in the .ly).

## Pass 1 corrections (fact-check, 2026-11-26)

From work/spanish-tinge/factcheck-pass1.md; each is applied in text.md and in make_chapter.py (chapter.json regenerated),
and the claims lines above that it supersedes are marked "(pass 1)".

- Percheros: Victor 67679, matrix B-16378, recorded 25 August 1915 (Díaz Ayala's discography, fiu-danzon, Romeu
  section, PDF p. 19: "B 16378 | 8-25-15 | Vi-67679 | Percheros y colgadores (M.A.Delgado)"); the Internet Archive item
  says 24 August. Scene 3, track lede and credit line, ia-percheros and fiu-danzon notes, media.tsv.
- Solace: the first strain's left hand is the habanera in 11 of its 16 bars (bars 10, 12, 18, 19 and the endings 20-21
  differ), over a bass held a dotted quarter (`d4. d8`), three quarters of the bar. Re-read from partOne.ly
  (work/quiet-discs/ch9/score-solace/mutopia-joplin/lys/solace-lys/partOne.ly, bars 5-21) on 2026-11-26: confirmed.
  deeper-solace and the solace cue ("in most bars"). The third strain's section label is "in F major" (bar 55), not
  "a key higher".
- Hero: photograph by Marc Ferrez, 1900-1910 (pass 2: Wikidata stores the decade only), Instituto Moreira Salles;
  Ferrez died 1923. The caption no longer says the date is not given. commons-avenida note, media.tsv.
- Odeon disc: recorded in 1912 (IMS: "gravada apenas em 1912, pelo próprio compositor juntamente com Pedro de Alcântara
  ao flautim"); the disc, Odeon 108791, is dated 1913 (Discografia Brasileira, Commons); the label reads "Flauta e
  piano"; after the cutoff. Scene 5, band-intro, explorer piano note and label, Meanwhile card alt, ims-odeon and
  commons-odeon-audio notes, media.tsv. The fact-check does not say which IMS page holds the 1912 quote; it is put in
  the ims-odeon (work page) note: check.
- "La morocha": no longer "Villoldo's". Superseded by pass 2: the fold and Meanwhile 1906 name music by Enrique
  Saborido [tt-paris] and words by Villoldo [tt-villoldo].
- Gottschalk: a year in Cuba, 1854-55; from early 1857 to early 1862 he toured the Caribbean, often staying in Havana
  [yale-gottschalk, ah-gottschalk ("roaming about the Antilles"), 64p-gottschalk, ecu-gottschalk]. In Paris since 1842
  (American Heritage: arrived at thirteen; the birth date 8 May 1829 is EcuRed's, pass 2), not 1841. The hero line now says "years in Cuba and the
  Caribbean".
- Story-intro: chapter 8's Gottschalk "toured the Americas" (american-roots text.md:89).
- Güiro: "a band of parallel grooves" (scene 3 figure, explorer note and alt).
- El choclo: dated 1903 or 1905; the programme of 7 February 1903 is from El Americano (Todo Tango: "Some authors place
  the event in 1903 while others, in 1905"). Scene 4, track, key works, Meanwhile, turning point.
- Bandoneón figure: the visible "studs" are round metal-rimmed holes at each end; the caption and alt name them and the
  hand strap (also the explorer alt).
- Nair de Teffé played "Corta-jaca" on the guitar, at a farewell reception (pass 2: "farewell reception" is from
  Marcílio p. 54, not Nascimento p. 39).
- Morton's words are attributed "as Lomax printed his words in 1950 (Mister Jelly Roll)". loc-card (a card for "Jelly
  Roll blues", June-August 1938) is dropped from scene 6 and the Spanish tinge glossary entry: no URL for the AFC
  1938/001 collection record is known.
- "After this site's cutoff" added to Amapá (29 December 1913) and the St. Louis Blues (September 1914) in scene 6.
- Now you can hear: "Handy's score sets one strain over a tango rhythm" (the step on Bessie Smith's record is
  unmeasured).
- Cinquillo: "a rhythm at the heart of the Cuban danza and danzón" [sfln069, fw4066] (idea-cinquillo, glossary,
  deeper-cells); SFLN069 pp. 6-7 spells it. deeper-cells: "a stroke they share between the beats" (pulse 7 is off the
  beat too).
- Amapá: rights line "published before 1926", not "published 1913". Amapá as a Brazilian maxixe is no longer weak (label
  subtitle "Maxixe Bresilien (Le Vrai)", Syncopated Times discography).
- Cavaco alt: "A small guitar-shaped instrument with four tuning pegs, most of its strings missing (black-and-white
  photograph)" (superseded by pass 2).
- menestrel-1863: Google Books volume EdAJAQAAMAAJ (not the search feed); the snippet shows the text but not the issue
  date: "January 1863", not "4 January" (no issue number either). Superseded by pass 2: "about 1863".
- fw4066 note: "first played 1 January 1879" removed (date and place are from EcuRed only); Folkways says the danzón had
  been danced in Matanzas "at least twenty years before" Faílde's piece, "generally accepted as being the first danzón
  to be composed".
- commons-cortajaca note: the lead "Columbia matrix 11781" (DAHR search snippet only, unverified).
- mutopia-482 URL: https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=482 (also media.tsv score row).
- Chapter 7's text says "early 1860s" for El arreglito; only its oc-carmen source note gives 1862.
- Worth a clause, added: Romeu's band of 1915 was an early charanga francesa (flute, piano, violins and a low wind
  instrument) [fiu-danzon] (scene 3; reworded by pass 2); Gath & Chaves sent Villoldo, Gobbi and Flora Rodríguez to Paris in 1907
  [benn-tango] (fold, Meanwhile 1907). Not added: Figner's two Corta-jaca records; "danzones clásicos, de seis partes"
  (in the fiu-danzon note only).

## Pass 2 corrections (fact-check, 2026-11-26)

From work/spanish-tinge/factcheck-pass2.md; each is applied in text.md and in make_chapter.py (chapter.json regenerated)
and media.tsv, and the claims lines above that it changes are marked "(pass 2)".

- Hero line: El arreglito "was announced in Paris" (the Le Ménestrel snippet is an announcement), not "printed".
- Scene 1 and Meanwhile 1863: "about 1863", not "January 1863" (no issue date seen; the volume runs December to
  November); "about twelve years later". menestrel-1863 note: Le Ménestrel, volumes 30-31, Minkoff reprint 1972;
  snippet "Iradier El Arreglito chanson havanaise"; no issue date seen.
- "After this site's cutoff" added (optional edits): the 1915 Percheros record (scene 3), the Paris tango fold
  (1911-14), the 1910-12 Corta-jaca record (scene 5), and the 1913 and 1914 turning points.
- Scene 3: "Romeu's was one of the first charangas francesas; on his records of 1916-1925 a flute leads, with piano,
  violins and a low wind instrument" [fiu-danzon, fw4066]. fiu-danzon note: the line-up is described from his records of
  1916-1925; fw4066 note: "una de las primeras charangas francesas".
- Tango (scene 4 and glossary): cited [benn-tango, commons-elchoclo-villoldo, tt-bandoneon] (the dance; the song; the
  Río de la Plata) instead of [tt-bandoneon, benn-tango].
- La morocha (fold, Meanwhile 1906): words by Villoldo cited to tt-villoldo (note quotes it); "words by Ángel Villoldo"
  removed from the tt-paris note (it names only Saborido).
- Corta-jaca (scene 5, Meanwhile 1895): "burlesque" dropped.
- Scene 6: "Circle Records began issuing these recordings in 1947; they are still protected" (the museum says "much
  of" the material); lahm-circle note to match.
- Now you can hear: "Chapter 11's dance orchestra is bigger, but it, too, plays strain after strain."
- Hero caption, commons-avenida note, media.tsv: "1900-1910"; "inception 1905" dropped (Wikidata stores the decade
  only).
- Explorer card alts copied word for word from content/how-to-listen/chapter.json: "Colour lithograph of a woman
  playing the flute, 1888 cigarette card", "... playing the violin, ...", "Colour lithograph of a woman seated at a
  piano, 1888 cigarette card". Cavaco alt: "A small guitar-shaped instrument with a round, flat head pierced for four
  pegs, only one string left (black-and-white photograph)". Odeon label alt: what is printed on it (no date).
- Choro glossary: no real source found within RESEARCH.md or the chapter's sources (no IPHAN URL there; no network
  used); marked **weak** above, definition unchanged. To source before publishing.
- ah-gottschalk note: "born 8 May 1829" removed (EcuRed's date; American Heritage gives only "thirteen").
- deeper-danzon: the page now says how it counts parts (the opening A, played twice, counted once). Díaz Ayala's
  "seis partes" against the measured A B A C A D E (seven if the opening A twice counts as two, per the fact-check) is
  not on the page.
- Notes: sfln069 is a guide to the Puerto Rican danza; "Cuban" rests on fw4066. "Farewell reception" is from
  Marcílio p. 54, not Nascimento p. 39.
- Scene 3's last run, after the Romeu rewording, was trimmed back under 150 words (counting citation markers as the
  teaching check does): "Matanzas, Cuba" -> "Matanzas"; "Romeu's record adds two new parts after the third A, with no
  final return"; "though the sources differ"; "Scene 5's choro and chapter 11's rags come home the same way". No claim
  changed.
- media.tsv: hero row date 1900-1910; Gonzaga 1877 photograph, US: public domain (an 1877 photograph); Odeon label,
  US: public domain (disc published 1913).

- Choro now sourced (2026-11-26): Store norske leksikon, "choro" (Jan Sverre Knudsen, OsloMet; updated 15 September 2025): a mainly instrumental Brazilian genre that arose in Rio de Janeiro in the second half of the 1800s; traditional instruments include cavaquinho and flute. [snl-choro] (no longer weak)
- Choro, stronger source (director, 2026-11-26): Iphan/Acamufec, "Choro: instrução técnica do processo de registro" (February 2023), p. 10 "O choro carioca é um gênero resultante dessa confluência de habilidades instrumentais" (quoting Sodré 2019, p. 135); p. 31 "grupos de flauta, violão e cavaquinho que darão início ao choro". [iphan-choro] Local copy read with pdftotext: scratchpad iphan/dossie.pdf.

## La paloma: the Lisbon render and the Madrid print (added 2026-11-27, fact-checked the same day)
- The track and scene 1 play the studio's engraving (studio b4a2dd2) of the Lisbon edition: "La paloma", canción
  habanera, Yradier; Lisboa, Sassetti & C.a, [187-]; BNP mp-519-10-a, plate S. e C.a 747; Public Domain Mark 1.0 via
  Europeana 10501/bib_rnod_324766 (the BNP page says "Cópia pública"). [bnp-paloma] CONFIRMED (purl.pt/40845, Europeana
  API, scan pp. 1, 3-7).
- In this edition the left hand plays the habanera (dotted eighth, sixteenth, eighth, eighth) from bar 1, stopping only
  in bars 51-52 and 59-60 (a held chord under the voice's "ay!", then silence while the voice sings on, col canto) and at
  the final chord, bar 78. [bnp-paloma] CONFIRMED after rewording ("nearly every bar"; "stopping only twice").
- The introduction runs a pickup and 12 bars; the voice enters on the downbeat of bar 13. [bnp-paloma] CONFIRMED.
- Bar 9: a three-note fall in the right hand (G-F-E in octaves); bars 10-12 the left hand alone. CONFIRMED.
- Bars 62-78: patter words; the bass doubled in octaves on its C chords, single notes on G; the habanera through bar 77.
  This section closes the song after each verse (segno, D.S.): called the "closing section", not a coda. CONFIRMED.
- Lyrics as printed: "Cuando salí de la Habana" ("When I left Havana"); "Si a tu ventana llega una Paloma" ("If a dove
  comes to your window"); "Ay! chinita que si" (no accent in the print). CONFIRMED.
- The heading of the Lisbon print is "Ayre de tango. Allegro." (quoted in the track's rec line).
- A Madrid print (BNE bdh0000162173, shelfmark MP 361 4; calle del Príncipe nº 16; no publisher, plate or printed date;
  the BNE catalogue dates it 1859): an introduction about two bars longer (pickup + 13 bars, the voice entering on the
  last eighth of bar 14), and its left hand voices the bass differently (a two-note chord on beat 1, a single note on
  beat 2, where Lisbon has a single bass note on beat 1 and the chord on beat 2). [bne-paloma] CONFIRMED (scans compared
  page by page; course/work/quiet-discs/ch9/la-paloma/bne-madrid/COMPARISON.md). The BNE scan is CC BY-NC-SA 4.0:
  consulted only, never reproduced.
- No early recording of La paloma passed the strict gate bar (work/quiet-discs/ch9/gate-*.json): the reason for the render.

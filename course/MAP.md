# Listen: a course in hearing music, 1600 to the first jazz age

Course map, draft 2 (course lane, 2026-11-24). Draft 1 went to the owner on 2026-11-24, who answered all five open
questions the same day; this draft applies those answers (see "Decided" at the end). Dates were checked by the
fact-checker agent on 2026-11-24 (35 confirmed against a source, 7 corrected; chapter 9 added in draft 2: 13
confirmed, 3 corrected), and each is checked again when its
chapter is built. **Numbering changed:** Latin America is the new chapter 9, so old chapters 9-12 are now 10-13 and the
pilot, "From ragtime to jazz, 1895-1917", is chapter 11.

musictheory has three doors: **Listen** (this course), **Explore** (the corpus atlas) and **Experiment** (the
time-capsule models). Listen teaches anyone to hear, understand and enjoy music from about 1600 to the 1920s, and
shows what came after as context. It is visual and audible throughout: you hear real recordings where they exist, see
engraved scores that light up as the music plays, meet every instrument and voice, and see what painters, writers and
inventors were doing at the same time.

## Ground rules

- **Outside the experiment.** The course talks freely about jazz and everything after it, so it lives only in
  `course/`. Nothing here enters `data/`, `model/`, `eval/` or any training, prompt or evaluation path, and no lane
  uses it to decide anything about the experiment. Where a chapter touches an experiment (chapter 4 and Experiment C;
  chapter 11 and the main experiment), it only links to the Experiment door.
- **Public domain and open licences only.** Audio is one of three kinds: a recording that is public domain in the US (published
  before 1926); a modern recording released as CC0, under the Public Domain Mark, or under CC BY or CC BY-SA, with the
  licence from the rights holder (owner ruling 2026-11-25; see content/SCHEMA.md, "Recordings"), checked and recorded,
  and labelled with performer and year; or our own render of a score
  through the studio's renderer, with General MIDI sounds from the pinned MuseScore_General.sf2. A score is rendered
  only if it is public domain in both the US (published before 1931) and the EU (composer died more than 70 years
  ago). Historical recordings still stop at 1925. Where a modern recording's full chain of rights cannot be proven,
  it may be used in good faith on dated, archived evidence of a CC or PD licence from a plausible rights holder (owner
  rulings 2026-11-26; TEACHING.md "Recordings"), e.g. chapter 3's Hallelujah, CC BY 3.0 from the ArteTV channel.
  Images are public domain, CC0, CC BY or CC BY-SA. Every file gets a row in `course/assets/SOURCES.csv` with its
  source URL, date, licence, licence class and sha256. The build refuses anything else. Later music is discussed and
  linked, never reproduced.
- **About the music.** The voice is about the music, its history and its connections to culture and art: factual,
  plain and free of present-day framing. Composers, performers and works are chosen by historical importance and
  musical merit, and everyone appears where their music and role put them.
- **Checked and cited.** Every historical or theory claim on a page is checked by the fact-checker agent and carries
  a numbered citation. The dates in this map are the plan; each is re-checked when its chapter is built.
- **Publishable.** Static pages, relative links, no infrastructure references, ready for GitHub Pages.

## How a chapter is built (the standard set by the pilot)

Every chapter has the same parts, so a reader always knows where to look. A chapter is written as content plus
structure (text with citations, listening moments with timestamps, figures, glossary terms) in
`course/content/<chapter>/`, and the site's design presents it. The studio's shared modules play it:
ListeningGuide (player, waveform, timed annotations, score sync) and InstrumentExplorer.

1. **Opening**: one picture and one paragraph that place the music in its world.
2. **Listening guide**: real recordings, each with its form as sections on a timeline and **listening moments that
   name exactly what to hear and when** ("at 1:20 the band stops dead and the clarinet crows alone for two bars").
   Where we have a score, the engraved score is highlighted note by note in sync with the recording.
3. **Concepts**: two to four listening concepts, each with a short demo you can play (a rhythm with and without
   syncopation, a phrase harmonised two ways).
4. **Instruments and voices**: the chapter's ensemble in the instrument explorer, with a sound sample, the range on a
   keyboard, the role the instrument plays and a real recording of it where one exists. The explorer grows across
   the course, from continuo group to orchestra to jazz band.
5. **Turning points**: two to four crucial moments of history in the chapter's years, marked as such and gathered
   into one course-wide timeline (for example 1607 *L'Orfeo*; 1877 the phonograph; 1917 the first jazz record).
6. **Culture and art (Meanwhile)**: the music beside painting, literature, theatre and invention in the same years,
   with **bridges**: people who made related things at the same time without knowing each other.
7. **Deeper** (collapsed by default): score reading and harmony labels for readers who want them, e.g. the chord
   symbols of a twelve-bar blues under the waveform, or a rag's key scheme.
8. **Key works, glossary and sources**: the works to hear next, the chapter's terms, and the numbered sources.

### Teaching moves (used in every chapter)

Patterns seen in good music teaching (open courseware lectures from Yale and MIT, and online teachers; studied
privately, ideas only, nothing reproduced):

- **Feel, then name.** Ask how a passage feels first, then show the musical cause (the minor key, the syncopation).
- **Cue, listen, name.** One sentence of story and one thing to listen for, then the music uninterrupted, then name
  what was heard. The listening moments follow this shape.
- **One-variable pairs.** Change one thing and play both: straight against ragged, even against swung, block against
  rolled chords, one harpsichord stop against two, the single note that gives a mode away.
- **Strip to the skeleton.** The same passage without its rhythm, as block chords, or the bass alone.
- **Template and offspring.** A famous model next to a later piece built on it, phrase by phrase: for chapter 11,
  Joplin's "Maple Leaf Rag" (1899) against his "Gladiolus Rag" (1907), both public domain.
- **Count aloud.** For a cross-rhythm, a version with a spoken or clicked count over it.
- **Form as letters, after listening**, each letter with its key.
- **Questions before play.** Two or three things to decide while listening (brass or strings? a whole theme or a
  short motive?), answered after.
- **One instrument, one principle.** An instrument that shows an idea plainly: a valveless horn for the harmonic
  series, a viola with and without vibrato.
- **Story first for programme music.** Tell the scene (the oxcart, "Bydło", in Mussorgsky's *Pictures*, 1874, as it
  is usually played: approaching and passing), then let the listener find the crescendo and the low-high-low
  registers. To check when the chapter is built: the soft start is believed to come from later editions (Rimsky-Korsakov's, Ravel's
  orchestration), not Mussorgsky's own score.
- **Conduct it.** Tap or conduct along to decide duple or triple; include a piece with an upbeat so the common
  wrong-downbeat mistake happens and can be explained.
- **Four downbeat signals**: long notes, accents, low notes in the accompaniment, chord changes, each with one
  example (chapter 0).
- **Hands apart.** Ragtime whole, then the steady left hand alone, then the syncopated right hand alone (chapter 11).
- **Form ladder.** Climb from forms the listener knows (verse and chorus) to A-B-A (Beethoven's "Für Elise") to
  sonata form (chapters 4-5).
- **Theme nicknames and contours.** Give each theme a nickname and a drawn melodic outline ("the skipping theme",
  "the falling theme" in Mozart's *Eine kleine Nachtmusik*), so the listener can track it through a development.
- **Tap when you hear it.** The listener taps each time the fugue subject enters, and the page shows where the entries
  really are (chapter 3, Bach's C-minor fugue from *The Well-Tempered Clavier* I). Proposed to the studio as an
  optional ListeningGuide feature: score taps
  against timed annotations.
- **Score with landmark questions.** The full score on screen, with a question at each landmark: how many voices,
  which voice has the subject, does the sequence climb or fall.
- **One question per passage, two performances.** When two public-domain or CC0 recordings exist, ask the same
  question of both ("which theme is developed here?") and compare.
- **A ladder across eras.** One device traced through time, e.g. fugue from Bach to the fugato in Bizet's Symphony in
  C (composed 1855).

## Threads that run through the whole course

The concepts are taught where the music first makes them audible, then come back in later chapters.

| Thread | Path through the chapters |
|---|---|
| Rhythm and metre | pulse and metre (0) -> dance metres (2) -> motor rhythm (3) -> rubato (6) -> habanera and tresillo (7, 8, 9) -> syncopation (8, 9, 11) -> swing (11, 12) |
| Melody | monody and recitative (1) -> aria and da capo (3) -> period phrasing (4) -> motif and development (5) -> art song (5, 6) -> leitmotif (7) -> pentatonic and whole-tone (8, 10) -> blue notes (12) |
| Harmony | basso continuo (1) -> major and minor keys (2) -> functional harmony and modulation (3, 4) -> chromaticism (6, 7) -> colour chords (10) -> ragtime's circle of fifths (11) -> the twelve-bar blues (12) |
| Form | ground bass (1, 2) -> dance suite (2) -> ritornello and fugue (3) -> sonata form (4, 5) -> strophic and through-composed song (5) -> march strains and trio (8) -> danzón and tango forms (9) -> rag form AABBACCDD (11) -> twelve-bar and 32-bar song forms (12) |
| Texture | monody (1) -> counterpoint (3) -> melody and accompaniment (4) -> orchestral colour (7, 10) -> collective improvisation (11, 12) |
| Instruments and voices | continuo group (1) -> violin family (2) -> Baroque orchestra (3) -> Classical orchestra and fortepiano (4) -> valves and the modern piano (5, 6) -> Romantic orchestra and operatic voice (7) -> banjo, brass band and choir (8) -> guitar, bandoneón and the orquesta típica (9) -> early jazz band (11) -> blues voice (12) |

## Chapters

The dates, works and instruments below are the plan for each chapter. Every featured work has a public-domain score
(IMSLP, Mutopia, music21's corpus). "Audio" says where the sound will come from.

### 0. How to listen (prelude, no period)

- **Goals**: hear the pulse and find the downbeat; tell duple from triple metre; follow a melody's shape; hear when
  harmony moves and when it rests; tell one line from many; name an instrument by its sound.
- **Concepts**: pulse, tempo, metre, rhythm; pitch, interval, scale; consonance and dissonance; texture (one line,
  melody and accompaniment, counterpoint); timbre; repetition and contrast as the root of all form.
- **Media**: interactive demos built from studio renders (tap-along metre finder, a melody in four textures), a first
  look at the instrument explorer. Uses short examples from later chapters as previews.

### 1. The new music, 1600-1650: opera, the solo voice and the bass

- **Goals**: hear why monody (one voice over a bass) was new; tell recitative from aria; follow a ground bass.
- **Concepts**: basso continuo, monody, recitative and aria, ground bass, word painting.
- **Key works**: Caccini, *Le nuove musiche* (1602); Monteverdi, *L'Orfeo* (1607), *Vespers* (1610), *Zefiro torna*
  (1632); Frescobaldi, toccatas (1615).
- **Instruments and voices**: theorbo and lute, viol, harpsichord, chamber organ, cornett and sackbut, the solo voice.
- **Meanwhile**: Shakespeare's late plays; Galileo's telescope (1609); Caravaggio's light; Kepler's laws.
- **Audio**: studio renders; PD-dedicated recordings if the owner accepts them (Open question 2).

### 2. Dance, the violin and the major key, 1650-1700

- **Goals**: feel the different steps of the Baroque dances; hear the violin take the lead; hear a key as home.
- **Concepts**: dance metres (allemande, courante, sarabande, gigue, minuet), the major-minor key system, ground bass
  laments, trio sonata texture.
- **Key works**: Lully, *Armide* (1686); Purcell, *Dido and Aeneas*, "When I am laid in earth" (c.1689); Corelli,
  Violin Sonatas Op. 5 (1700), including *La Folia*; Biber, *Rosary Sonatas* (c.1676).
- **Instruments and voices**: violin, viola, cello, the trio-sonata group; the French court orchestra.
- **Meanwhile**: Vermeer and Rembrandt; Newton's *Principia* (1687); Molière.

### 3. The late Baroque, 1700-1750: Bach, Handel, Vivaldi

- **Goals**: follow a fugue subject through the voices; hear ritornello form; feel motor rhythm; tell a concerto's
  soloist from the tutti.
- **Concepts**: counterpoint and fugue, ritornello form, terraced dynamics, the da capo aria, temperament.
- **Key works**: Vivaldi, *The Four Seasons* (published 1725); Bach, Brandenburg Concertos (1721), *The
  Well-Tempered Clavier* Book I (1722), *St Matthew Passion* (1727, revised 1736), Goldberg Variations (1741); Handel, *Water Music*
  (1717), *Messiah* (1742); Rameau, harpsichord pieces.
- **Instruments and voices**: harpsichord, pipe organ, oboe, bassoon, recorder and flute, natural trumpet, timpani;
  castrato and choir.
- **Meanwhile**: Watteau and Canaletto; Defoe and Swift; Newcomen's steam engine (1712).
- **Note**: this is the music Experiment C's 1750 model is limited to. The chapter links to the Experiment door and
  nothing else.

### 4. The Classical style, 1750-1800: Haydn and Mozart

- **Goals**: hear a question-and-answer phrase; follow sonata form (exposition, development, recapitulation); hear
  melody with accompaniment replace counterpoint.
- **Concepts**: periodic phrasing, sonata form, Alberti bass, the orchestral crescendo, the string quartet, minuet and
  trio, rondo.
- **Key works**: Haydn, String Quartets Op. 33 (1781), Symphony No. 94 "Surprise" (1791); Mozart, Piano Concerto No.
  21 (1785), *Don Giovanni* (1787), *Eine kleine Nachtmusik* (1787), Symphony No. 40 (1788); Gluck, *Orfeo ed
  Euridice* (1762).
- **Instruments and voices**: fortepiano, clarinet (new in the orchestra), natural horn, the string quartet, the
  Classical orchestra; the operatic ensemble.
- **Meanwhile**: the US Declaration of Independence (1776) and Constitution (1787); the French Revolution (1789);
  Watt's improved steam engine; Goethe; Goya.

### 5. Beethoven, Schubert and the new self, 1800-1830

- **Goals**: follow a four-note motif across a whole movement; hear form stretched by drama; hear a song tell a
  story with voice and piano as partners.
- **Concepts**: motivic development, the expanded symphony, the art song (Lied), strophic and through-composed song,
  the piano as orchestra.
- **Key works**: Beethoven, "Pathétique" Sonata (1798), Symphony No. 3 "Eroica" (1804), No. 5 (1808), No. 9 (1824),
  late quartets; Schubert, *Erlkönig* (1815), "Trout" Quintet (1819), *Winterreise* (1827).
- **Instruments and voices**: the growing piano, valved horn and trumpet (valves patented 1818), the tenor and
  baritone in song.
- **Meanwhile**: Turner and Constable, Goya's late work; Mary Shelley, *Frankenstein* (1818); the first steam
  railways; Niépce's first photograph (c.1826-27).

### 6. Romantic piano and song, 1830-1850

- **Goals**: hear rubato; tell a nocturne from a mazurka from an étude; follow a story told without words (programme
  music).
- **Concepts**: rubato, chromatic harmony, the character piece, programme music and the idée fixe, virtuosity, folk
  dance rhythms in art music.
- **Key works**: Berlioz, *Symphonie fantastique* (1830); Chopin, Études Op. 10 (1833), Nocturnes, Mazurkas, Ballade
  No. 1 (1836); Schumann, *Carnaval* (1835), *Dichterliebe* (1840); Mendelssohn, Violin Concerto (1844); Liszt,
  *Années de pèlerinage*; Clara Schumann, Piano Trio (1846); Fanny Hensel, *Das Jahr* (1841).
- **Instruments and voices**: the piano grows: Érard's repeating action (1821) and the first iron frames (1825-43), the ophicleide and early tuba, harp.
- **Meanwhile**: Delacroix; Dickens, the Brontës, Poe; Morse's telegraph line (1844); photography (1839).

### 7. Opera, the orchestra and the nations, 1850-1890

- **Goals**: hear a leitmotif return; hear a chord that refuses to resolve; hear folk melody inside a symphony; meet
  the habanera rhythm.
- **Concepts**: leitmotif, chromatic harmony (the "Tristan chord"), the operatic voice (bel canto and the Wagner
  voice), national styles and folk modes, the habanera rhythm (a thread to chapters 8 and 10), orchestration as
  colour.
- **Key works**: Verdi, *La traviata* (1853), *Aida* (1871); Wagner, *Tristan und Isolde* (premiered 1865); Bizet,
  *Carmen* (1875), Habanera; Smetana, *Má vlast* (1874-79); Mussorgsky, *Pictures at an Exhibition* (1874); Brahms,
  Symphony No. 4 (1885); Tchaikovsky, *Swan Lake* (1877); Dvořák, Slavonic Dances (1878); Grieg, *Peer Gynt* (1876).
- **Instruments and voices**: the full Romantic orchestra (tuba, cor anglais, harp, percussion), soprano, tenor,
  baritone, mezzo in opera.
- **Meanwhile**: the first Impressionist exhibition (Paris, 1874) in the same year as Mussorgsky's *Pictures*;
  Darwin, *On the Origin of Species* (1859); the US Civil War and emancipation; Edison's phonograph (1877).

### 8. American roots, 1840-1900: spirituals, minstrelsy, marches and the banjo

- **Goals**: hear call and response; hear a pentatonic tune; follow a march (strains and trio); hear the banjo's
  roots; know the stage music of the time (minstrel show, cakewalk, vaudeville) and the performers and composers
  who shaped it.
- **Concepts**: call and response, the pentatonic scale, march form, syncopation in dance music, the habanera and
  tresillo in Gottschalk.
- **Key works**: Gottschalk, *Bamboula* (published 1849), *Souvenir de Porto Rico* (composed 1857); Stephen Foster,
  "Oh! Susanna" (1848); *Slave Songs of the United States* (1867); the Fisk Jubilee Singers (from 1871); Sousa,
  "The Washington Post" (1889), "The Stars and Stripes Forever" (1896); Kerry Mills, "At a Georgia Camp Meeting"
  (1897); Dvořák, Symphony "From the New World" (1893).
- **Instruments and voices**: banjo, cornet, the brass band (cornets, alto horns, euphonium, tuba, snare and bass
  drum), the vocal quartet and choir.
- **Meanwhile**: Mark Twain; Henry Ossawa Tanner, *The Banjo Lesson* (1893); Frederick Douglass; the transcontinental
  railroad (1869); the telephone (1876).
- **Audio**: the first public-domain recordings (1890s cylinders: brass bands, banjo, vocal quartets) plus renders.

### 9. The Spanish tinge: Latin America and the Caribbean, 1840-1920

- **Goals**: hear the habanera rhythm and its tresillo (3+3+2) inside a dance; tell a habanera from a danzón, a tango
  and a choro; hear how the same rhythmic cell travels from Havana to New Orleans, Buenos Aires and Rio de Janeiro.
- **Concepts**: tresillo and cinquillo, the habanera bass, syncopation in Caribbean dance, rondo-like dance forms
  (the danzón's returning paseo), call and response between melody and bass, the "Spanish tinge" that Jelly Roll
  Morton later said every jazz musician needed.
- **Key works**: Sebastián Iradier, "La paloma" (c.1860, after a visit to Cuba); Bizet's Habanera, from *Carmen* (1875), modelled on
  Iradier's "El arreglito" (published 1863); Ignacio Cervantes, *Danzas cubanas* (from the 1870s); Miguel Faílde, *Las alturas de
  Simpson* (1879, conventionally the first danzón); Ernesto Nazareth, "Brejeiro" (1893) and "Odeon" (1909); Chiquinha Gonzaga,
  "Corta-jaca" (1895); Ángel Villoldo, "El choclo" (1903); W. C. Handy, "St. Louis Blues" (1914) with its tango
  section.
- **Instruments and voices**: guitar, flute and cavaquinho of the choro; the Cuban orquesta típica and charanga;
  bandoneón (in the Río de la Plata from about 1870, a tango staple from the 1900s); piano in Cuban danza.
- **Turning points**: the danzón's first public performance (Matanzas, 1879); the Paris tango craze (1912-13; tango sheet music had reached Paris by about 1906).
- **Meanwhile**: the Cuban wars of independence (1868-98); the building of Buenos Aires' modern city; Machado de
  Assis's novels in Rio.
- **Audio**: early Cuban, Argentine and Brazilian recordings before 1926 (Library of Congress, UCSB, archive.org), plus
  renders.

### 10. Colour and the edge of the key, Europe 1888-1913

- **Goals**: hear a whole-tone scale and parallel chords; hear sound colour become the subject; hear music leave the
  key altogether.
- **Concepts**: whole-tone and pentatonic scales, parallel harmony, timbre as structure, extended tonality,
  atonality, Sprechstimme.
- **Key works**: Satie, *Gymnopédies* (1888); Debussy, *Prélude à l'après-midi d'un faune* (1894), *La mer* (1905),
  "Golliwogg's Cakewalk" (1908, a European cakewalk); Ravel, *Pavane pour une infante défunte* (1899), *Jeux d'eau*
  (1901); Mahler, Symphony No. 5 (1902); Richard Strauss, *Salome* (1905); Schoenberg, *Verklärte Nacht* (1899),
  *Pierrot lunaire* (1912); Stravinsky, *The Rite of Spring* (1913).
- **Instruments and voices**: celesta, saxophone in the orchestra, mutes and harmonics, the reciting voice.
- **Meanwhile**: Monet's water lilies; Klimt; Cézanne; Freud's *Interpretation of Dreams* (1899); Einstein (1905).
- **Bridge**: 1899 gave us Joplin's "Maple Leaf Rag", Ravel's Pavane, Schoenberg's *Verklärte Nacht* and Elgar's
  *Enigma Variations*: four new musics, each unaware of the others.
- **Audio**: early recordings by the composers' contemporaries (pre-1926) plus renders.

### 11. From ragtime to jazz, 1895-1917 (PILOT, built)

- **Goals**: hear syncopation against a steady march bass; follow rag form (strains AABBACCDD); tell a written rag from
  an improvised, recorded early jazz performance; name the instruments of the early jazz band and what each does; hear
  how the swing feel loosens the even ragtime beat.
- **Concepts**: syncopation and the "ragged" melody, the oom-pah bass, rag and march form, the cakewalk, call and
  response, breaks, collective improvisation (front line and rhythm section), the first hints of swing and blue notes.
- **Key works**: Kerry Mills, "At a Georgia Camp Meeting" (1897); Joplin, "Maple Leaf Rag" (1899), "The Entertainer"
  (1902); Bert Williams, "Nobody" (1905); James Reese Europe's Society Orchestra (recordings 1913-14); W. C. Handy,
  "The Memphis Blues" (1912) and "St. Louis Blues" (1914); Original Dixieland Jass Band, "Livery Stable Blues"
  (recorded 1917, the first jazz record issued).
- **Instruments and voices**: cornet, clarinet, trombone, banjo, tuba, drums, piano, voice.
- **Meanwhile**: cinema (1895), radio (1901), flight (1903), Cubism and Klimt, Du Bois's *The Souls of Black Folk*
  (1903), the Victrola (1906), *The Rite of Spring* (1913).
- **Bridges**: Debussy writing a cakewalk in Paris (1908) while ragtime filled American parlours; the word "jazz" in
  print by 1912-1915 and on record by 1917.
- **Audio**: public-domain recordings 1897-1917; Joplin's score rendered and synced to a recording.

### 12. The blues and the first jazz age, 1912-1925

- **Goals**: count a twelve-bar blues; hear a blue note bend; hear swing; follow a solo against a band; hear the 32-bar
  popular song; hear concert composers answer jazz.
- **Concepts**: twelve-bar blues and its chords, blue notes, swing and the shuffle, the improvised solo, stop time,
  32-bar AABA song form, the rhythm section.
- **Key works**: Handy, "St. Louis Blues" (1914); Mamie Smith, "Crazy Blues" (1920); King Oliver's Creole Jazz Band
  (1923, with Louis Armstrong); Bessie Smith, "Downhearted Blues" (1923); Jelly Roll Morton (1923-26); Gershwin,
  *Rhapsody in Blue* (1924); Milhaud, *La création du monde* (1923); Ravel, Violin Sonata No. 2, "Blues" (published 1927: discussed;
  its score is public domain, see Open question 5).
- **Instruments and voices**: the blues voice, saxophone, string bass replacing tuba, the jazz soloist.
- **Meanwhile**: the Harlem Renaissance (Langston Hughes, "The Weary Blues", 1925); the first commercial radio
  stations (1920); Joyce, *Ulysses* (1922); Bauhaus; electrical recording (1925).
- **Audio**: richest of all chapters: every recording first published before 1926 is public domain in the US
  (unpublished pre-1972 recordings are not).

### 13. What came after (context only)

A timeline and short essays, with no reproduced music: swing and the big bands; bebop and modern jazz; the Latin
Americas (tango, son, samba, mambo, bossa nova); gospel, rhythm and blues, rock and roll, soul, funk, hip hop;
modern and minimalist concert music; film music; electronic music. Each entry names the ingredients the listener met
earlier in the course ("the shuffle rhythm of chapter 11", "the call and response of chapter 8") and links out to
legitimate listening (library, label or artist pages).

## Media plan and sources

| Kind | Source | Notes |
|---|---|---|
| Recordings | Library of Congress (National Jukebox and loc.gov audio), UCSB Cylinder Audio Archive, archive.org 78rpm collections | US public domain if published before 1926. Each host's rules on its transfers are recorded per file in SOURCES.csv |
| Score renders | Studio renderer (Verovio SVG + note timing), FluidSynth 2.6 with MuseScore_General.sf2 (GM instruments) | Scores from IMSLP, Mutopia and music21's corpus, public domain; editions credited |
| Score-to-recording sync | Course tool: align the render to the recording (chroma features + dynamic time warping), then move the score highlight onto the recording's clock | Built in the pilot, reused in every chapter that has both a score and a recording |
| Images | Wikimedia Commons, Library of Congress, museum open-access collections | Public domain or CC; artists who died before 1956 preferred |
| Text | Written for the course, fact-checked, cited | Sources: Library of Congress, Grove/Oxford Music Online, Britannica, scholarly books and articles |

Scale estimate: 14 chapters, each with about 5-8 recordings or renders, 10-15 images and 1,500-2,500 words. With the
pilot's tools in place, each later chapter takes about one working session to research, check and build.

## Decided (owner, 2026-11-24)

The owner answered draft 1's five questions on 2026-11-24 and asked that the course be "as complete as possible ...
the place to learn music as well, to appreciate it, to understand its connection with history, culture, art".

1. **Shape.** Latin America is a chapter of its own (chapter 9), on musical grounds: the habanera and the Spanish
   tinge are part of how jazz formed. Composers and performers are chosen by importance and merit, with no
   demographic threads or spotlights.
2. **Recordings released as CC0 or under the PD Mark** (Musopen and similar) are allowed, each licence checked and
   recorded, and labelled with performer and year.
3. **Deeper layer**: yes, collapsed by default (score reading, harmony labels).
4. **Build order after the pilot**: chapter 12 (blues and jazz age), then 8 (American roots), then 0 (how to listen),
   then the rest in order.
5. **Score renders**: allowed when the score is public domain in both the US (published before 1931) and the EU
   (composer died more than 70 years ago). Recordings still stop at 1925.

Also from the owner: mark the crucial moments of history throughout ("turning points") and connect each chapter to
culture and art. From the director (2026-11-24): every listening moment names exactly what to hear and when; content
is written as structure that the chosen design concept presents.

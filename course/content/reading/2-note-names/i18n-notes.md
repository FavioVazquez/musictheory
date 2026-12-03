# i18n notes: Reading music, Lesson 2 (for i18n-es)

Written 2026-11-29. Terms follow GLOSSARY §4 and §11 (Latin American usage).

## 1. The content fork: the Spanish lesson teaches do-re-mi as THE names

This lesson is the one place where the Spanish page is not a translation but a sibling. In English the note names
are letters; in Spanish they are solfège syllables, so scene 1 teaches different words for the same keys.

- **Scene 1 ("Seven names, over and over").** Spanish teaches do, re, mi, fa, sol, la, si as the note names, in that
  order on the white keys; after si comes do again. The term **note name** → **nombre de la nota**. Its glossary entry:
  "El nombre (do, re, mi, fa, sol, la, si) de una nota; después de si los nombres vuelven a empezar en do, un grado más
  arriba." The keyboard rule becomes: "do es la tecla blanca justo a la izquierda de cada grupo de dos teclas
  negras"; "mi, la tecla blanca justo a la derecha de ese grupo".
- **Letters, once.** Spanish mentions the letters a single time, in the paragraph on the names (or in the fold):
  "En inglés las notas se nombran con letras: C es do, D es re, E es mi, F es fa, G es sol, A es la y B es si (en
  alemán si se escribe H). Las verás en los cifrados de acordes." After that, no letters in Spanish prose. Do not
  write "en inglés y en alemán ... B es si": in German, B is si bemol and si is H.
- **The fold "Where the names come from"** reads the other way round in Spanish: the syllables are the reader's own
  names; the fact to keep is Guido of Arezzo and the hymn *Ut queant laxis* (ut → do, si added), plus one clause that
  English and German use letters. Same sources (wiki-guido, wiki-solfege).
- **Every note list in the text** becomes solfège: "E, F, G" → "mi, fa, sol"; the sing-along line "E, F, G, G, F, E,
  D, C, D, E, E, D, D" → "mi, fa, sol, sol, fa, mi, re, do, re, mi, mi, re, re" (the same 13 notes; it is said, not
  sung to the words). The sentence after it (in this first statement, without words, the opening two notes are one
  long note; sung, they are two) holds for the Spanish words too: keep it.
- **Clef names match the lesson's point in Spanish:** treble clef → **clave de sol**, bass clef → **clave de fa**. The
  name already says which line the clef marks ("la clave de sol se enrosca en la segunda línea y la hace sol"). Spanish
  can say so in one short clause; English cannot.
- **Middle C → do central** (not "do medio"). "the G below middle C" → "el sol debajo del do central". "the F below
  middle C" → "el fa debajo del do central".
- **Octave numbers** (deeper-clefs): pitches with an octave stay in the course's form "Do4, Sol3, Fa3, Sol4" (GLOSSARY
  §11), not C4/G3. Caution: do central = Do4 (the scientific convention the English text uses). Some method books
  (the Franco-Belgian convention, common in French) number middle C as Do3; keep Do4, and keep "el siguiente do hacia arriba es Do5".
- **Note names toggle.** On /es/ pages it shows do re mi fa sol la si under the noteheads (studio spec `names`). The
  instruction "turn on "Note names"" uses the Spanish label of that toggle (studio's i18n key), whatever i18n-es names
  it (suggestion: "Nombres de notas", 17 characters).

## 2. Strings with tight length limits

Choose options and practice options are buttons: keep each under about 40 characters.

| Where | English | Note |
|---|---|---|
| story-1 choose | "mostly to the next note, up or down" / "mostly in big jumps" | "por grados, hacia arriba o abajo" fits |
| story-2 choose | "E" / "F" / "G" | → "mi" / "fa" / "sol" |
| story-3 choose | "lower, by two steps" / "higher" / "the same" | |
| story-4 choose | "the same, the same, then lower" / "higher each bar" / "a new note each bar" | |
| practice read | "down" / "up" | → "baja" / "sube" |
| hear labels | e.g. "the climb to the top note" | under about 60 characters, as in chapters |
| lesson.json page.kicker | "Reading music · Lesson 2" | |

## 3. Strings a drawn score prints

- The Ode engraving (studio render of `scores/ode-theme.ly`) prints the title "Ode to Joy (theme)", the composer, the
  subtitle "Symphony No. 9, finale (1824): melody only, set in C major" (if studio draws the header) and the tempo
  words "Allegro assai" (Beethoven's; stays Italian). If the header is drawn, it needs a Spanish engraving or studio
  hides it; the reading lane decides. The time signature is printed as the engraving prints it (C or 4/4: check the
  render; Beethoven's print has C, and studio has been asked to force the C symbol). It has no words to translate either way.
- No letter names are printed inside either score: the names toggle draws them by page language. So no "C (do)"
  parentheses are needed in this lesson, except if a reviewer screenshots the English toggle.
- The Bach engraving (Mutopia 5) prints no words in bars 1-13.

## 4. Other notes

- "Ode to Joy" in Spanish prose: the tune is often called "Himno de la alegría" in Spanish (i18n-es to confirm); *Oda a la alegría* is the poem's
  title. Section 10 rule: generic titles translated. Suggest "la «Oda a la alegría»" for the tune, with Beethoven's
  Ninth as "la Novena Sinfonía".
- "step" → "grado conjunto" (moves by step → se mueve por grados conjuntos); "leap" → "salto" (GLOSSARY §11).
- "half note" appears only in deeper-beethoven → "blanca".
- "Ode to Joy" is also the English title of Schiller's poem "An die Freude" (deeper-beethoven); in Spanish the poem is
  *Oda a la alegría*.
- Kimiko Ishizaka's recording: "recorded in 2014" (grabada en 2014); "2015" is only its release year (publicada en 2015).

# i18n notes: Reading music, lesson 5 (for i18n-es)

Written 2026-11-29.

## Tight strings (length limits)

| Where | EN | Limit |
|---|---|---|
| Track quiz label (button) | Tap the left hand | 24 chars |
| Demo variant label | As written (broken chords) | 28 chars |
| Demo variant label | Block chords | 28 chars |
| choose options, scene 1 | the lowest note / the highest note / a note in the middle | about 24 chars each |
| choose options, scene 2 | the same / bar 15's is higher / bar 15's is lower | about 24 chars each |
| choose options, scene 3 (a) | every half bar / every bar / with every note | about 24 chars each |
| choose options, scene 3 (b) | C D A D F / C E G C E / B D G D F | see below: Spanish needs more room |
| choose options, scene 4 | two / three / four | short |
| choose options, scene 5 | in the first bar / in the second bar / it never changes | about 24 chars each |
| practice read options | the bass clef / the treble clef | about 24 chars each |
| UI labels named in the text | "Note names", "Speed", ½× | must match the studio's i18n strings for the toggle and the rate control |

## Note names

- Prose names use solfège in Spanish (GLOSSARY §4, §11): "C, D, A, D, F" → "do, re, la, re, fa"; "F♯" → "fa♯";
  "A♭" → "la♭"; middle C → **do central**.
- Scene 3's choose options are letter strings ("C D A D F"). In Spanish write "do re la re fa", "do mi sol do mi",
  "si re sol re fa": longer, so the buttons need room or a line break. The "Note names" toggle shows do re mi on /es/
  pages, so solfège matches what the reader sees.
- The score itself prints no letters (Verovio engraving from Mutopia 5): nothing drawn needs "C (do)".
- MEASURE.md and claims.md use octave labels (C4, G2): not public text.

## Terms (GLOSSARY §11)

grand staff → sistema de piano (dos pentagramas unidos por una llave); brace → llave; system → sistema; ledger line →
línea adicional; bar number → número de compás; chord → acorde; broken chord → acorde desplegado (or "arpegiado"; the
glossary has no entry: please choose one and keep it); fermata → calderón; half note → blanca; sixteenth note →
semicorchea; dotted eighth → corchea con puntillo; tie → ligadura de prolongación; rest → silencio.

Note: "sistema de piano" (grand staff) and "sistema" (system) are close in Spanish. Scene 4 defines "system" as one line
of the score; in Spanish say "cada sistema (una línea de la partitura)" so the two stay apart.

## Other

- Clock times are whole-second m:ss ("0:06", "2:22"): keep the same digits in Spanish.
- "Mutopia" (the typesetting project) is a name: keep it. "the source file" → "el archivo fuente".
- Gounod paragraph: Zimmerman, Lamartine and Heugel are names; keep them as they are.
- "Bar number" glossary entry now says the numbers start "after the first" system: "a partir del segundo sistema".
- "Schwencke measure" is a name: keep it, with "compás de Schwencke" if a gloss is wanted.
- *Klavierbüchlein* stays German, with the gloss "(librito para teclado)".
- Gounod's title "Méditation" stays French; *Ave Maria* stays Latin.
- "4/4" → 4/4 (cuatro por cuatro). "The C at the start, which means 4/4 (common time)" → "la C del principio, que
  significa 4/4 (compasillo)".
- Added after the re-engraving (2026-11-29): "upside down under the notes" (the fermata) → "invertido, debajo de las
  notas"; "a wavy line ... play its notes quickly one after another, from the bottom" → "una línea ondulada ... toca sus
  notas rápidamente una tras otra, desde abajo" (arpegio; no new term is taught, keep it a description); "with its stem
  down / stem up" → "con la plica hacia abajo / hacia arriba".

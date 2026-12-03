# i18n notes: Reading music, lesson 7 (for i18n-es)

Written 2026-11-29; review fixes applied the same day; strings for the corrected engraving (studio 414579c) added
the same day (last section).

## Tight strings (length limits)

| Where | EN | Limit |
|---|---|---|
| Track quiz label (button) | Tap the left hand | 24 chars |
| Section labels (form bar) | "A: the opening tune (bars 0–32)" … "B, the last time (bars 162–193)" | form-bar slots are narrow: give a short variant per section ("A", "B", "C" + bars) if the full label doesn't fit |
| choose options, scene 1 | one / two / three | short |
| choose options, scene 2 (a) | yes, C♯ / no, a new note | about 24 chars each |
| choose options, scene 2 (b) | both step down / both step up / one up, one down | about 24 chars each |
| choose options, scene 3 (a) | three / six / twelve | short |
| choose options, scene 3 (b) | higher than anything before / back where it started / in the left hand | about 28 chars each: the first is long; "más agudo que todo lo anterior" may need a line break |
| choose options, scene 4 | the same key / the second is higher / the second is lower | about 24 chars each |
| choose options, scene 5 | A / B / C | letters stay letters (form letters, not note names) |
| practice read options | four / five / six | short |
| Cue titles | "Bar 47: the octave sign", "Bar 66: C♯ renamed D♭" … | cue title slot, about 32 chars |
| UI labels named in the text | "Note names", "Speed" | must match the studio's i18n strings for the toggle and the rate control |

## Note names

- Prose names use solfège (GLOSSARY §4, §11): C♯ → do♯, D♭ → re♭, F𝄪 → fa𝄪 (fa doble sostenido), G♯ → sol♯,
  B♯ → si♯, E♯ → mi♯, B𝄫 → si𝄫 (si doble bemol), F♭ → fa♭. "C-sharp minor" → **do sostenido menor**;
  "D-flat major" → **re bemol mayor**; "E major" → mi mayor; "C-sharp major" → do sostenido mayor.
- The sentence in scene 2 about letters, "every other letter, D, F, A, C, a chord stacked in skips. A G would break
  that chain of letters", works in solfège too: "re, fa, la, do: una nota sí y otra no; un sol rompería la cadena".
  Keep the four names in order.
- Scene 4's point is that one key has two names: "C♯ and D♭" → "do♯ y re♭". Keep both spellings visible.
- Form letters A, B, C are section labels, not note names: they stay A, B, C in Spanish. Make sure the translation does
  not turn "A" into "la".
- The score itself prints no letters (Verovio engraving): nothing drawn needs "C (do)". The "Note names" toggle shows
  do re mi on /es/ pages.
- MEASURE.md and claims.md use octave labels (C♯2, C♯7): not public text.

## Terms (GLOSSARY §11)

waltz → vals; double sharp → doble sostenido; double flat → doble bemol; octave sign (8va) → signo de octava (8va) (the score draws a plain "8" with a dashed line and a hook; keep "a small 8"
literal); key change → cambio de tonalidad (with the new "armadura"); enharmonic → enarmónico/enarmónicas; section →
sección; form → forma; triplet → tresillo (tres notas en el tiempo de dos); grace note → nota de adorno; upper mordent → mordente superior
(check GLOSSARY §11; the English text avoids "inverted mordent" because the names differ by period); key signature →
armadura; ledger line → línea adicional; eighth note → corchea; beam → barra (here "barra de corcheas", since "barra"
alone could read as bar line); quarter rest → silencio de negra; pickup → anacrusa; double bar line → doble barra;
repeat sign → barra de repetición; pp → pp (pianissimo), tempo words stay Italian (lesson 6).

"oom-pah-pah" (scene 1 title) is an English sound word for the waltz bass. Spanish: "um-pa-pa" or "bajo, acorde,
acorde"; keep it a sound, not a term.

## Other

- Clock times are whole-second m:ss ("0:47", "3:44"): keep the same digits in Spanish.
- Title of the piece: *Vals en do sostenido menor, op. 64 n.º 2* (GLOSSARY §11 last bullet).
- The dedication: "the Baroness Nathaniel de Rothschild (Charlotte de Rothschild)" → "la baronesa Nathaniel de
  Rothschild (Charlotte de Rothschild)"; the French title-page words "à Madame la Baronne Nathaniel de Rothschild" and
  "Trois valses" stay French, in quotes.
- "Brandus et Cie", "Breitkopf & Härtel", "B. et Cie. 4743" are names: keep them.
- "193 bars after a one-beat pickup" (hero, story-5, read-aloud, description): the pickup is bar 0 and is not counted:
  "193 compases tras una anacrusa de un tiempo".
- Scene 2's "a sign worth two" (title) plays on the double sharp adding two half steps: "un signo que vale por dos".

## Strings changed for the corrected engraving (studio 414579c, 2026-11-29)

- Scene 4, new paragraph: "Read a key change from left to right. At bar 65, four naturals (lesson 4) cancel the old
  sharps, then the five flats follow. Bar 98 starts a new line, so the score warns you early: the line before ends
  with five naturals and the four sharps." Terms: natural → becuadro (lesson 4's term); key change → cambio de
  tonalidad; "the line" = the line of music on the page (sistema/renglón: use the word the other Reading lessons use
  for "line", not "pentagrama"). Keep the counts (four, five) and the left-to-right order: naturals first, then the
  flats or sharps.
- Scene 4 keysig highlight answer: "four naturals, then five flats" / "five naturals and the four sharps" / "Bar 98
  starts the next line with the four sharps."
- Read-aloud: "the two key changes, each after a double bar line (bar 65, inside a line; bar 98, announced at the end
  of the line before)"; "The line that starts at bar 128 opens with a climb under an octave sign, up to the high C♯ of
  bar 129. On bar 129's third beat a G♯ pickup leads into bar 130". The "(8)" carry-over is no longer mentioned. Third step: "a double bar line, then naturals and
  five flats inside a line".
- Cues: 76.423 "After a double bar line, four naturals cancel the sharps and five flats follow: D-flat major."; 116.5
  "The four sharps return, drawn first at the end of the line before, after the double bar line and five naturals."

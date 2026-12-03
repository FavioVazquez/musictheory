# i18n notes: Reading music, lesson 6 (for i18n-es)

Written 2026-11-29; updated for the review fixes 2026-11-29 and for the corrected engraving (studio 414579c) the
same day.

## Tight strings (length limits)

| Where | EN | Limit |
|---|---|---|
| choose options, scene 1 | the first / the second / the same speed | about 24 chars each |
| choose options, scene 2 | Gurevich / the computer / both | about 24 chars each |
| choose options, scene 3 (a) | at the start / around the highest note / at the very end | about 24 chars each ("alrededor de la nota más aguda" is long: "en la nota más aguda" fits) |
| choose options, scene 3 (b) | it grows, then fades / it fades, then grows / it stays the same | about 24 chars each |
| choose options, scene 4 (a) | once / twice / three times | short |
| choose options, scene 4 (b) | up / down / it stays put | short |
| choose options, scene 5 (a) | version 1 / version 2 / both | short; "versión 1" must match the hear labels |
| choose options, scene 5 (b) | a rest, then a lower note / more quick notes / a long chord | about 24 chars each |
| practice read options | bar 4 / bar 3; it closes / it opens | short |
| Track titles (pedal pair) | "…, bars 0-8, with the sustain pedal" / "… without the sustain pedal" | track title length as other tracks |
| UI labels named in the text | "Speed" | must match the studio's i18n string for the rate control |

## Printed on the score (stay as printed, never translated)

- The tempo words are Italian and drawn in the engraving: **Tempo giusto.**, **Più lento.**, **poco ritenuto.**,
  **Più mosso.**, **Tempo primo.** Keep them in Italian, in italics in prose, capitalised as printed (GLOSSARY §11:
  Italian performance words stay Italian; only the gloss is translated: "*Più lento* (más lento)").
- **pp** and **Ped.** are drawn: keep them exactly. Glosses: *pp* = *pianissimo* (muy suave); Ped. = pisar el pedal
  (GLOSSARY §11: "pisar / soltar el pedal").
- The pedal-release sign is drawn star-like (SMuFL E655), not as the ✱ character: the English text never prints ✱ and
  calls it "a star-like sign" / "the release sign". Spanish: "un signo en forma de estrella" / "el signo de soltar el
  pedal"; do not print ✱ either.
- The octave sign is drawn as a plain 8 with a dashed line ending in a short hook (SMuFL E510), not "8va": keep "un 8"
  and do not write 8va. Term: octave sign → signo de octava (as lesson 7).
- *crescendo*, *diminuendo*, *legato*, *staccato*, *rubato* stay Italian (GLOSSARY §11).
- No letter names are printed on this score (the "Note names" toggle writes do re mi on /es/ pages).

## Terms (GLOSSARY §11)

tempo marking → indicación de tempo; rubato → rubato; dynamics → dinámica (not "matices"); pianissimo → *pianissimo*
(muy suave); hairpin → regulador ("an opening hairpin" → un regulador que se abre (crescendo)); slur → ligadura de
expresión; tie → ligadura de prolongación (scene 4 sets them side by side: write both in full, never "ligadura" alone);
accent → acento; staccato → staccato; legato → legato; sustain pedal → pedal de resonancia (el pedal derecho), never
"pedal de sostenido"; fingering → digitación; pickup → anacrusa.

## Note names in prose

Solfège (GLOSSARY §4, §11): G♯ → sol♯; C♯ → do♯; A → la. "a high C♯" → "un do♯ agudo"; "a low G♯" → "un sol♯ grave".
MEASURE.md and claims.md use octave labels (C♯7, G♯3): not public text.

## Other

- Italian glosses in the text ("*più*, more; *lento*, slow"; "stolen time"; "detached") → translate the gloss only:
  "*più*, más; *lento*, lento"; "tiempo robado"; "separado".
- Clock times are whole-second m:ss ("1:16", "2:27"): keep the digits. Seconds with one decimal ("12.0 seconds",
  "1.78") → decimal comma in Spanish (12,0 segundos; 1,78).
- "B section" (scene 4, read-aloud) → "sección B", matching the section strip's letters.
- Bar lengths in cues: "0.77 seconds a bar" → "0,77 segundos por compás".
- "Score played by computer" → as the track's established string ("partitura tocada por computadora" or whatever
  earlier lessons use: keep one).
- "Set Chopin Free" (Musopen's project) and PDMX are names: keep them.
- The wave marks in scene 2 are bar numbers (1-8): digits only, nothing to translate.

## Strings changed for the corrected engraving (studio 414579c, 2026-11-29)

- The accent now sits under the second note of bar 39, the low G♯. Changed strings: scene 4 prose ("under the second
  note of bar 39, the low G♯ the climb starts from, and again under the same note in each later B section"), the
  bars 39-41 highlight ("a small > under the second note of bar 39" / "The > under that low G♯ is an accent"), the
  cue at 53.772 ("A > under the second note of the bar, the low G♯, where one slur starts over the climb to the end of
  bar 41") and the artic highlight answer ("each under the low G♯, the second note of bars 39, 104 and 168").
  Spanish: "bajo la segunda nota del compás 39, el sol♯ grave"; keep "segunda nota" (the count is the point) and
  "grave" (low), as in GLOSSARY §4 ("un sol♯ grave").
- New sentence in Deeper "From pp to ff": "The opening has hairpins from its first note (a closing one runs from the
  pickup to bar 2) but no dynamic letter, so how loud it starts is left to the player." Terms: hairpin → regulador,
  "a closing one" → "uno que se cierra" (diminuendo), pickup → anacrusa; "bar 2" → "compás 2".

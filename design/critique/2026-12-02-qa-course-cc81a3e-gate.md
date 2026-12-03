# Course GATE pair pub-cc81a3e (Reading on): design delta gate, 2026-12-02 01:10 UTC

**Build:** main cc81a3e, course's worktree `course/work/pub-cc81a3e/{en,es}`, copied unchanged to my snapshot.

| Half | Manifest sha256 (first 16) | Files |
|---|---|---|
| en | e6cae98904e4b225 | 6,636 |
| es | 6bd962ad1e47cfed | 170 |

**How it was checked**
- Served from my copy, with the course at /listen and /es/listen and home hero 54399f9 at the root.
- Every server was checked to serve this pair's manifests.
- Chromium 1234, in 1-core scopes, six at most, behind the room check. Cut to 2 cores from 00:03 to 00:41Z for eval.
- The theme was preset once per fresh context, with the OS set to the opposite scheme.
- faad292 was used to compare behaviour that predates this pair.
- Not re-reported: `.hl-btn` 36 → 44 px (fixed on main 5376d43).

## Verdict: one P1, two P2, eleven P3s and one question

| # | Finding | Owner |
|---|---|---|
| P1-1 | "Show it on the score" invisible in dark on Listen ch 0 scene 7 | course |
| P2-1 | Three excerpts show the wrong part of the score for their question | course (build), reading-music (tokens) |
| P2-2 | Hollow notes can't be tapped in the excerpts | course |
| P3-1 to P3-11 | Small fixes, listed below | course, reading-music, i18n-es |
| Q | "computer model" on the EN cover strip | director |

### P1

**P1-1. Listen ch 0 scene 7, dark theme: "Show it on the score" / "Muéstralo en la partitura" is invisible.** Owner: course.
- 5 of the 6 buttons are affected (v49, v51, v54, v56, v58), in EN and ES, at every width.
- Computed in dark:
  - colour and border are oklch(0.21 0.018 55), the era's dark ink, on the chapter's oklch(0.155 0.014 262);
  - that is about 1.1:1, below WCAG 1.4.11 (3:1) and 1.4.3 (4.5:1).
  - The Play button beside it reads oklch(0.93), so it is fine.
  - v47 sits on its paper plate, so it is fine.
- Cause, course.css:1596: `.hl-btn { … color: var(--vi, var(--color-ink)) }`.
  - `--vi` is a chapter visual's era ink, made for figures on the era's paper.
  - Ch 0's highlight figures now sit on the page, not on paper.
  - The Reading lessons are fine: no `--vi` there.
- **Fix:** `.vis-highlight[data-hl-ex] .hl-btn { color: var(--color-ink); }`, or drop `--vi` from `.hl-btn`, since every highlight figure now carries its own excerpt.
- Done means: ch 0 in dark at 1440 and 390, EN and ES, has text at 4.5:1 and the border at 3:1 or more, in both states.

### P2

**P2-1. Three sign-type excerpts show the first system holding the sign, while the question asks about a later one.** Owner: course (build), reading-music (the tokens).

| Figure | Question | Excerpt shows |
|---|---|---|
| Lesson 5 v28 `clef` | "a clef that is not at the start of a line" (bar 33) | bars 1–3, with the opening clefs lit: the opposite of the question |
| Lesson 6 v16 `hairpin` | "the long wedges … under bars 10 to 16" | bars 0–6, with other hairpins lit |
| Lesson 7 v29 `keysig` | "find a key signature inside a line" (bar 65) | bars 0–6, with the opening key signatures lit |

- In all three, the music the question is about is not on screen. "More below" is there, but that is the back-and-forth the owner asked to end.
- **Fix:** let the token name the place:
  - add `{{visual highlight TRACK TYPE at:N}}`;
  - the build writes `data-keep` as the system holding bar N, with its crop and `data-bar`;
  - the light stays TYPE, so only that system's signs light.
- For these three: `… clef at:33`, `… hairpin at:10`, `… keysig at:65`.
- The other sign-type questions are general ("curves over or under groups of notes"), and the first system answers them. A scan of every answer for bar numbers outside its excerpt found only these three.

**P2-2. Hollow notes cannot be tapped in the excerpts.** Owner: course.
- A tap at a half or whole notehead's centre lands on the staff line through the hole. `closest('g.note')` finds nothing, so nothing plays.
- 4 of 71 note taps per language missed, all at 1440: Lesson 2 v3, v7, v11 (whole notes) and Lesson 3 v12.
- `elementFromPoint` at the centre hits `path` in `g.staff`. Lesson 2, the note-names lesson, is mostly whole notes.
- **Fix** (course.js `fill()`, after `svg.appendChild(frag)`): give each notehead a hit rect, for example:
  ```js
  for (const hd of svg.querySelectorAll('g.note .notehead')) {
    const b = hd.getBBox(), r = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    for (const [k, v] of Object.entries({ x: b.x, y: b.y, width: b.width, height: b.height, fill: 'transparent', 'pointer-events': 'all', class: 'hl-hit' })) r.setAttribute(k, v);
    hd.parentNode.insertBefore(r, hd);
  }
  ```
- The guide below has the same gap (studio's ListeningGuide). It predates this pair: week 1.

### P3

1. **"More below" is a 23 px target.** It appears on 23 figures per language. Owner: course. **Fix:** `.hl-more { display: inline-flex; align-items: center; min-height: 44px; }` (course.css:1676).
2. **A tapped short note barely sounds.** Owner: course.
   - course.js:751 plays at least 0.2 s; the spec says 0.35 s, as on the plates.
   - ch 0 v58's note um8qoc1 is 0.163 s and gave no sound above −60 dBFS.
   - **Fix:** `Math.max(n[2], n[1] + 0.35)`.
3. **The opening position cuts the names and clef when bar A starts its system.** Owner: course.
   - Seen at 390, for example on k525 bars 1–2: "Vl. 1" shows as "1", and the clef and key are cut.
   - **Fix** (course.js:688): scroll only when bar A is not the system's first measure: `&& el !== el.closest('g.system').querySelector('g.measure')`.
4. **Plates still scroll by only a few pixels at some widths.** Each is a tab stop with almost nothing behind it, and its last 24 px sit under the fade. Owner: course; the call is course's.

   | Plate | Scroll | Where |
   |---|---|---|
   | p-full-score | 3 px | EN 800 |
   | ES p-rests | 3 px | 761 |
   | Lesson 0 p-staff-graph | 4 px | ES 390 |
   | ES p-major-minor | 5 px | 800 |
   | Lesson 0 p-value-tree | 6 px | EN 390 |
   | p-clef-change | 10 px | EN 390 |
   | p-full-score | 12 px | ES 800 |
   | p-ornaments, p-staff-graph, p-accent-hairpin | 14–15 px | 360 |
   | p-dc-ds | 15 px | 1024 |
   | p-bars, p-stems, p-part, the line plates | 16–23 px | various |

   **Fix, if wanted:** a tolerance of 2% or 16 px, whichever is larger. In both rules: `min-width: min(calc(var(--pw)*0.98px), calc(var(--pw)*1px - 16px))`. Labels then go to about 7.7 px at worst.
5. **The ES clef link is gone from Lessons 1, 4, 5, 7 and 8.** EN links "clef" there. The clave fix was right on spanish-tinge (the Cuban claves and the clave rhythm), but it went too wide. Owner: course (the linker), i18n-es.
   - Link the first clef-sense "clave" in each lesson.
   - Lesson 1: "Su clave, el signo de la lección 0".
   - Lesson 4: "(aquí en clave de sol)".
   - Lesson 5: "notas en clave de fa".
6. **Lesson 0 p-grand-c: "middle C" / "do central" touches the middle-C notehead.** In ES at 390 it overlaps. Owner: reading-music. **Fix:** move the label about 8 units lower.
7. **Lesson 0 ES p-line-space: "en una línea en un espacio" reads as one phrase.** Owner: reading-music, i18n-es. **Fix:** move the second note and its label about 20 units right, or set the labels on two lines.
8. **Lesson 3 v25 (sym5score tie): the answer names "the first violins, D to D".** The strings are below the 560-unit window, so the reader cannot see them in place. Owner: reading-music.
   - **Fix:** "… in every part that plays: here the clarinets; the first violins, D to D, are in the full score below."
9. **Escape does not stop a scene `{{hear}}`.** It stops plates and excerpts only. 0 of 32 hears stopped. This predates the pair: faad292's course.js has no Escape for hears. Owner: course.
   - **Fix:** one global `keydown` Escape that calls `stopOthers()` beside `claim()`.
10. **Go further: OpenLearn "No sign-up needed."** You can start without signing up, but quizzes, progress and the statement of participation need a free account. Owner: course. **Fix:** "No sign-up needed to read it; a free account adds quizzes and progress tracking."
11. **Go further (ES), UCM item.** "diapositivas y ejercicios … figuras, silencios, compás y claves" is not on the page: 11 PDFs, and only five titles could be read. Owner: i18n-es.
    - **Fix:** "Materiales de estudio del Curso 0 (11 PDF): ritmo y compás, alturas e intervalos, tonalidad y escalas, tríadas y acordes, síncopa", unless the PDFs confirm the rest.
    - G Major Music Theory's worksheets were not confirmed free (no paywall seen).

### Question (director)

- The EN cover strip says "This site's experiment: **a computer model** that learned music only from before this line". This is on 23 pages, 22 of them already in faad292. ES says "un modelo".
- Is "computer model" allowed under the owner's "language model" ruling? Owner: course, if it changes.

## What passed

**B1 focus ring:** fixed.
- 71 focused plate boxes: Reading basics, Lessons 0 to 4 and 6, EN and ES, 390 and 1440 light, 390 and 1440 dark.
- Every box: `:focus-visible`, a 2 px outline at 2 px offset, the mask dropped.
- The ring is drawn on all four sides in every shot (each side at least 90% of its length).

**The 2% tolerance:**
- None of faad292's tight plates scrolls where it was tight: p-dc-ds at 1440, EN p-stems at 1440, EN p-double at 1280, ES p-rests at 768, ES p-tie-slur at 390, and p-ornaments and EN p-accent-hairpin at 375.
- The genuinely wider ES plates still scroll: p-stems 715 by 61 px, p-double 613 by 41, p-accent-hairpin 386 by 43.
- No `.rp-wide` plate draws under 0.98 × `--pw`.

**Layout:**
- Reading hub, basics, Lessons 0 to 8 and the glossary, at 11 widths, both themes, EN and ES: 528 runs.
- The 14 chapter pages and the hub, at 4 widths: 120 runs.
- Every run:
  - no overflow;
  - no errors or failed requests other than the root's /favicon.ico;
  - a box is a tab stop exactly when it scrolls (0 mismatches);
  - fade exactly when it scrolls;
  - no vertical scroll;
  - Play and See-it at 44 px;
  - the smallest label is 8 px.
- M1 bar sweep, 755–830, on 8 pages: no overflow anywhere. The ES hub, basics, Lesson 0, glossary, ragtime-to-jazz and how-to-listen, and the EN Lesson 0 and ragtime-to-jazz. The bar CSS is unchanged since faad292.

**The score in place**, all 71 figures:
- Coverage: EN and ES at 1440, 768 and 390 light, and 1440 and 390 dark. 100 page runs, 710 figure checks (ES 390 dark was still finishing at writing; its result is in the lane file).
- Each one:
  - builds with no press;
  - holds only its kept systems: max 1,937 nodes, median 666;
  - has no ink cut outside the crop, apart from the two sym5score windows, which are cut by design;
  - shows bar A in the box when unlit;
  - names its bars right in its label;
  - shows "more below" exactly when the target reaches past the excerpt.
- No layout jump in 100 scroll-down-and-up passes: no reading anchor moved more than 0.5 px, and no box height changed more than 1 px.
- 0 complementary landmarks.
- Pressing:
  - lights the target, `.sm-hl` plus the `sm-lg-hlbox` rects;
  - shows the answer, sets aria-pressed, keeps scrollY;
  - keeps the lit sign inside the box's rect;
  - lights nothing in the guide.
- A second press clears it.
- Glyphs (`<use>` refs) all resolve, also after cycling every record tab.
- Excerpts read correctly by eye: all 71 at 1440 lit in EN, ES at 390, and dark.

**Excerpt sound**, at the destination (EN and ES at 1440):
- Play is heard on 142 of 142, aria-pressed is true, and `.on` notes light and stay in the box.
- A second press is silent in about 208 ms.
- All 34 scene hears whose span overlaps an excerpt light it.
- One sound at a time with plates and hears.
- Escape stops an excerpt in about 208 ms.
- Taps on filled notes sound and mark the note: 132 of 142.

**"More below":** lands the guide's lit sign at 297 px within 400 ms, as faad292's "Show it" did. This holds on a fresh page, after another figure's "more below", and after cycling the record tabs.

**Lesson 0 v2:**
- All 14 plates read right by eye at 1440 light and dark and at 390 (ES), apart from P3 6 and 7.
- Its plate sound passes.

**Plate sound:**
- 84 plates: basics and Lesson 0, EN and ES, plus Lessons 1, 2, 4 and 6.
- Play heard in 504 to 736 ms, at 8 or more of 10 samples.
- A second press and Escape are silent.
- Taps sound and mark the note.
- One sound at a time.
- 108 See-it links land.

**Pointer:**
- "New to scores? Start here" / "¿Primera vez con una partitura? Empieza aquí" is on all 12 chapters with a guide score, in EN and ES.
- It sits under the cover's strip or in the guide's intro.
- At 1440 and 390, light, and 390 dark, it reads on every cover.
- Every link lands on Lesson 0.
- blues-and-jazz-age and what-came-after have no score and no pointer, as they should.

**Glossary:**
- 14 new terms: bar-line, beam, clef, dot, flat, grand-staff, key-signature, sharp, slur, staff, stem, tie, time-signature, triplet.
- Each is linked once per page, at its first use in body text. Earlier mentions are only in headings, "Look for" lines, answers or source notes.
- No dangling `data-gl`.

**ES clave fix:** right. The Cuban claves and the clave rhythm in spanish-tinge are no longer linked to the clef entry (but see P3 5).

**Links:** a static check of every href, src and #id on 54 pages found 0 failures.

**Go further:** the 7 URLs load the right pages, with no redirect, login wall or 404 (fact-checker, WebFetch). Apart from P3 10 and 11, the descriptions are true.

## Not covered

- Safari and Firefox (only Chromium is installed here), real touch, screen-reader output, and print.
- In-place at 768 dark; ES 390 dark was finishing when this was written.
- The reading-off twin, which comes later.
- Two "more below" misses in the long probe run (Lesson 3 v33, Lesson 4 v19, EN and ES) did not reproduce in three isolated orders on either build: on a fresh page, after another figure's "more below", and after a tab cycle. They are not counted as findings, and the cause is not known.

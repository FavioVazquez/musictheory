# musictheory: art-direction bible (design lane, draft 1, 2026-11-24)

The owner's decision (2026-11-24): the line opens the home page and becomes Listen. The sky becomes Explore, and the
language model's dream becomes Experiment. The line's 1909 double bar pulls back into the sky, and the line turns out to
be one path through the 15,044 stars.

This bible says how every era looks before any more code is written. The home-hero lane (`site/hero/`) builds
from it. The course, the atlas and the lab use it too. Tokens: `tokens.css` and `tokens.json` (per-era custom
properties). Historical statements here are being checked by the fact-checker agent; corrections are marked in the
change log at the end.

## 1. The idea in one sentence

**Four centuries of music, each era printed in its own technology, on one line that a language model keeps writing after
1909.**

The line never changes: one staff, one playhead, left to right. What changes around it is the *world*: the paper,
the ink, the way music was put on the page, and the lettering on the cover. You travel through the history of the
printed page while hearing the history of the music.

## 2. What never changes (the constants)

| Constant | Rule | Why |
|---|---|---|
| The staff | Five hairlines, the only ornament the site owns. It is the strip in the hero, the rule between sections and the mark | Music's own unit, not a decoration |
| The playhead | **Light, not colour.** A narrow band where the era's paper brightens and the ink deepens. In WebGL it is a light source raking across the plate; in 2D it is a 2 px line of the era's lightest paper with a soft lift either side (no glow, no blur halo) | It works on every era's paper without clashing with its inks |
| After 1909 | **Vermilion, the model's ink:** `oklch(56% 0.19 33)` (light) / `oklch(70% 0.15 33)` (dark). Nothing before the double bar is ever drawn in it, and no era palette may use a hue from 20 to 45 at chroma above 0.12 | The one colour that means "the language model". Rubricators wrote in red in the margins; the model writes in the margin of history |
| The double bar | One thin rule and one thick rule, in vermilion, the full height of the screen, at 31 December 1909 | The cutoff is a thing you see, not a footnote |
| Site voice | Newsreader (variable: opsz 6 to 72, wght 200 to 800) for words about the music, IBM Plex Mono for figures. Era faces appear only inside an era's world (titles, covers, captions on the plate), never for the site's own navigation | Readability and one voice across 400 years |
| Sound | Never autoplays. One designed "sound on" moment, then the music leads | Awwwards usability is where winners lose points |
| Reading along | **The period engraving resolves into modern notation under the playhead.** Ahead of the playhead the staff is drawn in the era's own notation (movable-type pieces and lozenge heads in 1627, swelling burin slurs in 1656). In the band of light it becomes modern engraving, so the bar you hear is always readable, and behind the playhead it settles back into the period. A "Read in modern notation" toggle is in every era's interface: it keeps the whole strip modern and is remembered across visits. Under reduced motion there is no resolve: the toggle's state is shown as it is | The period notation is the art; the learner must still be able to follow every bar (director, 2026-11-24) |

## 3. The six worlds

Each world has a source of real period material (CC0 or public-domain marked, from museum and library open access).
It also has a printing technique that the shaders imitate, a palette sampled from the material, its type, its
motion, and a generative motif that grows out of the notes of the piece on the line.

### I. Part-books, 1590 to 1650

- **Material.** Madrigals were printed from movable type, one book per voice (canto, alto, tenore, basso, and
  quinto in five-voice sets). Printing in a single impression came from Attaingnant in Paris (1528); Venetian printers
  took it up in the 1540s. Monteverdi's third book of madrigals (1592) came from Ricciardo Amadino in Venice, in five
  part-books. The pages are laid paper with chain
  lines and wire marks, crisp black type, red rubrication on initials and titles, woodcut initials and printers'
  devices.
- **On the line.** The line splits into five strips, one per part-book. Each voice reads on its own page, the way
  the singers read them. The pages slide together into a score only under the playhead, where the voices meet.
- **Palette** (sampled from laid paper and ink):
  - paper `oklch(91% 0.03 82)`, chain lines `oklch(84% 0.03 80)`;
  - type black `oklch(19% 0.015 60)`;
  - rubric `oklch(48% 0.15 25)`. This is the only red before 1909. It is chroma 0.15 but darker and browner than the
    model's vermilion, and kept apart from it by lightness (48 vs 56): two reds that never meet on one screen.
- **Type.** EB Garamond (OFL; Garamond and Granjon, 16th century). Use italic for part names. Titles go in
  letterspaced capitals *only on the plate*, as printers set them (not in the site's UI).
- **Shader.** Letterpress: a 1 to 2 px bite into the paper, ink squeeze at stroke edges, and a laid-paper texture
  from a procedural chain-line field.
- **Motif from the notes.** A woodcut initial whose interlace is drawn from the piece's voice-leading: each voice is
  a band, crossings where voices cross.
- **Motion.** None of the plate moves. The part-books slide together under the playhead (a 600 ms ease-out), and
  apart after.
- **Sources to pull.** The Newberry Library's "Madrigal part-books from 16th-century Italy" (rights shown: "No
  Copyright - United States"; Newberry: "available for any lawful purpose"). Pieces on
  the public line: the open Polish scores of 1611 to 1690 (CC BY 4.0, pl-wnifc), which the hero lane already uses.

### II. The copper plate, 1650 to 1750

- **Material.** Music engraved on metal. The first engraved music is Simone Verovio's, Rome 1586, and engraving
  was the main process by about 1700 (Walsh in London from 1695, Roger in Amsterdam). Through the 18th century the
  plates were pewter: punches struck the note heads, clefs and letters, and a graver cut the staff lines, stems and
  slurs. There are cartouche
  title pages with putti and instruments, hatching and cross-hatching, and a plate mark pressed into heavy paper.
  Ink is warm black with plate tone (the film of ink left on the wiped plate).
- **On the line.** The engraving draws itself: each note is cut as the playhead approaches, by a burin line that
  swells and tapers, the "swelling rule" technique of the generator's `plate()`.
- **Palette:**
  - paper `oklch(93% 0.02 85)`;
  - plate tone `oklch(86% 0.025 75)`;
  - ink `oklch(22% 0.02 50)`;
  - accent: none. Copper is monochrome; hierarchy comes from line weight.
- **Type.** IM Fell English (OFL; the Fell types, Oxford, 1670s). The italic is for dedications.
- **Shader.** Intaglio: ink sits *on* the paper. Lines get raised edges, the plate mark is embossed at the
  frame's edge, and the plate tone is a low-frequency wash.
- **Motif from the notes.** A cartouche frame whose hatching density follows the piece's pitch range over time.
  The busier the music, the denser the hatching.
- **Motion.** The burin draws each note in about 220 ms as it nears the playhead. The rest is still.

### III. The neoclassical plate, 1750 to 1820

- **Material.** Clean engraved scores on smooth wove paper. Wove paper was apparently made first by James Whatman
  the Elder; Baskerville used it for his Virgil of 1757, and it became the standard in the 19th century with the
  paper machine. Bodoni's types are from the same years: his Manuale tipografico appeared in 1788. There is wide margin, symmetry, a thin rule border and no ornament beyond one fleuron.
- **On the line.** The strip is the cleanest of the six. Margins widen, and the staff thins to a hairline.
- **Palette:**
  - paper `oklch(96% 0.008 90)` (wove, cooler);
  - ink `oklch(17% 0.01 260)` (a cold black);
  - one fleuron in the ink.
- **Type.** Bodoni Moda (OFL; variable opsz and wght; Bodoni's own era). Display at opsz 96.
- **Shader.** None beyond a fine paper tooth. The restraint is the point.
- **Motif from the notes.** Period phrasing as symmetry: the piece's phrase lengths, drawn as balanced arches above
  the staff.
- **Motion.** One: the margins open as the era begins.

### IV. The lithographed cover, 1820 to 1880

- **Material.** Lithography: Senefelder began printing from stone in Munich in 1796, and his first commercial work
  was music. Drawn title pages followed, then colour (Engelmann patented chromolithography in 1837; in the United
  States it boomed after the Civil War): crayon grain,
  tint stones, vignettes, and ornamented and fat-face lettering. Real examples in hand: the Met's lithographed
  sheet-music covers of 1852 (object 395958) and 1876 (380952), both isPublicDomain true. Check each Met item: many of
  its covers are not open access.
- **On the line.** The world becomes a cover. A drawn vignette rises behind the strip. Two tint stones (buff and one
  colour) lie under the black key stone, slightly out of register (a 1 to 2 px misregistration, within the tactile
  dose).
- **Palette:**
  - paper `oklch(90% 0.035 80)`;
  - buff tint `oklch(84% 0.05 75)`;
  - Prussian tint `oklch(45% 0.07 245)`;
  - key black `oklch(20% 0.02 50)`.
- **Type.** Abril Fatface (OFL; the fat-face Didones of the 1820s) for titles, Sancreek (OFL; Victorian Tuscan) for
  one ornamented word a cover. Captions in Newsreader.
- **Shader.** Litho crayon: grain that follows the stone's texture, built from a noise field thresholded by tone,
  with stone edges that fade unevenly.
- **Motif from the notes.** The vignette is the piece's portrait (`portrait()`), its contours of pitch over time,
  drawn in crayon grain.
- **Motion.** The tint stones settle into register as the playhead arrives (offset 2 px to 0 px over 400 ms).

### V. The ragtime cover and the roll, 1880 to 1909

- **Material.** American popular sheet music: chromolithographed and two-ink covers, halftone portraits in
  roundels, hand-lettered capitals, and publishers' imprints. The reference is the Smithsonian Libraries' "Up in My
  Balloon", 1908, music by Percy Wenrich (Bella C. Landauer Collection; "Public domain", archive.org
  `upmyballoon00wenr`). It is one green ink on paper, with white lettering knocked out, cloud vignettes and a halftone
  roundel. Then the player-piano roll: buff paper, punched slots and a printed leader with the title.
- **On the line.** The strip arrives at Solace (1909). The world becomes its cover: one printer's green, paper-white
  capitals and a halftone roundel. As the music plays, the engraved notes *punch through* and become a piano roll:
  each note's notehead becomes a slot, and the line is now a roll unrolling under the tracker. At the end of the roll
  stands the double bar.
- **Palette:**
  - printer's green `oklch(36% 0.085 157)` (sampled from the 1908 cover: the mode of its ink is rgb 0 72 40), green
    deep `oklch(30% 0.07 158)`;
  - paper `oklch(91% 0.015 72)` (the cover's paper, aged, mode rgb 224 216 208);
  - halftone black `oklch(20% 0.02 160)`;
  - roll buff `oklch(86% 0.04 85)`, slot shadow `oklch(30% 0.02 70)`.
- **Type.** Federant (OFL; Art Nouveau capitals) for the cover title, knocked out of the green. Bigelow Rules (OFL)
  for the condensed credit lines ("Words by", "Music by"). Captions in Newsreader.
- **Shader.** Halftone: an AM dot screen at 45°, dot size from tone, the dots slightly elliptical where the ink
  spreads. For the roll: paper fibre and punched-slot edges with a 1 px torn lip.
- **Motif from the notes.** The roundel's halftone portrait is drawn from the piece's notes: the density field of
  pitch over time, screened as halftone dots. The "clouds" are the piece's chords, drawn as soft halftone masses.
- **Motion.** The punch-through: each notehead becomes a slot as it passes the playhead (a 120 ms scale and
  opacity change on the slot). The roll unrolls at the tempo of the audio.

### VI. After 1909: the model's ink and the sky

- **Material.** No period material: this is the language model. The roll keeps going past the double bar, and the model's
  notes are punched in vermilion. Then the camera pulls back. The roll's slots become stars, the line is seen from
  far away as one path through the sky of 15,044 pieces, and the model's path continues off the edge of the known
  stars.
- **Palette, light** (day survey):
  - sheet `oklch(95.5% 0.013 130)`;
  - contour `oklch(48% 0.065 60)`.
- **Palette, dark** (night sky, the default for the sky):
  - ground `oklch(16% 0.025 255)`;
  - stars `oklch(93% 0.035 85)`;
  - century nebulae: 1500s and 1600s `oklch(62% 0.08 200)`, 1700s `oklch(64% 0.09 150)`, 1800s
    `oklch(70% 0.09 75)`, 1900 to 1909 `oklch(74% 0.15 350)`.
- **The model is always vermilion,** in both modes.
- **Type.** The site voice (Newsreader and Plex Mono). Alegreya is retired, so the sky shares the line's type.
- **Shader.** Points with per-star size from note count. Nebula contours drawn as thin lines, with no blur and no
  glow (Hallmark gate 29). The pull-back is a camera move, not a fade.
- **Motion.** The pull-back is the one big move of the home page: about 2.4 s, user-initiated by scrolling past the
  double bar, with a static frame under reduced motion.

## 4. The transitions between worlds

- A world changes over one bar-width of strip, *under the playhead*. Nothing changes off screen or in the margins
  first.
- The order is paper, then ink, then type: the paper colour moves first (300 ms), the ink follows, and the era's
  lettering appears last.
- The year numeral changes with the world, in the site voice. Its weight follows loudness: Newsreader wght from
  300 (pp) to 600 (ff), driven by the audio's RMS through a 200 ms smoothing filter. It does not move under reduced
  motion.
- The View Transitions API carries the double bar from the home page into Explore (it becomes the sky's 1909
  contour), and the roll from Experiment's link.

## 5. Generative art: rules

1. Every drawing is made from the notes or dates of real pieces. No picture of a thing (gate 80), no decoration
   without data.
2. Each drawing is seeded by the piece id, so it rebuilds identically.
3. Each drawing passes the art-critique rubric: an average of 4 or more, no 2s. The score sheets are kept in
   `design/critique/`.
4. Within one era, only that era's technique. A halftone never appears in the copper world.
5. The tactile dose (from the owner's own design-system rules) applies:
   - at most three displaced elements a screen;
   - misregistration of 1 to 2 px only on the litho world;
   - grain at most 0.06 over light paper and 0.04 under text;
   - no animated jitter;
   - never on body text, controls or the playhead.

## 6. Period material: sourcing rules

- Only CC0 or public-domain-marked images from museum and library open access: the Met, Smithsonian (Libraries,
  NMAH), the National Gallery of Art, the Rijksmuseum, and Europeana where the rights statement is PD or CC0. Every
  file gets a row in `design/art/SOURCES.csv` with its URL, institution, object id, rights statement as shown, date
  fetched and sha256. Raw downloads stay git-ignored under `design/art/raw/`. Committed derivatives are resized and
  colour-sampled.
- Period images are **reference and texture**: palettes are sampled from them, paper and grain are taken from their
  blank margins, and a cover can be shown as a credited reference beside our own drawing. They are never collaged
  into a drawing that passes as generated.
- **Exclude** period images with racist caricature. Much 1880 to 1910 American sheet music has it. Every image is
  looked at before it is used, and the course lane handles that history in words, not in our brand art.
- **Notation and audio on any public page come from open-class pieces only** (the release rule of 2026-11-24): the
  atlas-public subset and the six open showcase pieces. Every `shots/` folder carries a `shots.json` mapping each
  file to the piece ids it shows.

## 7. Tools (licence-checked 2026-11-24 on the npm mirror; recorded in `design/PROVENANCE.md`)

| Need | Choice | Version seen | Licence | Decision |
|---|---|---|---|---|
| WebGL | three.js | 0.187.0 | MIT | Use for the hero (scene, shaders, the pull-back) |
| WebGL, light | OGL | 1.0.11 | Unlicense | Use where a page needs one shader and nothing else (era plates in the course) |
| Smooth scroll | Lenis | 1.3.27 | MIT | Use, and turn off under reduced motion |
| Scroll timelines | Motion | 14.14.0 | MIT | **Use.** GSAP 3.15.1 ships under the vendor's "Standard no-charge license", which is not an open-source licence, so it is not used in an open repository |
| Audio engine | Tone.js | 15.1.22 | MIT | Use (scheduling, convolution reverb) |
| Piano | Salamander Grand Piano V3 via `@audio-samples/piano-mp3-velocity8` 1.0.5 | 1.0.5 | Code MIT; samples CC BY 3.0, Alexander Holm | Use, credited on the page and in the colophon |
| Orchestra and voices | VSCO 2 Community Edition | (GitHub, via `scripts/fetch-github.sh`) | CC0 | To fetch when a chapter needs it |
| Reverb per era | Convolution impulse responses: a chapel for 1600, a salon for 1800, a parlour for 1900 | (to choose) | Prefer CC0 or CC BY; reject NC | To source |
| Door transitions | View Transitions API | browser | n/a | Use with a plain navigation fallback |

Pin versions at least seven days old (Curation). The hero lane installs what it uses into `site/hero/` and records
it there too.

## 8. The jury gate (director's rule, 2026-11-24)

**PASS** means all three of these hold:

1. **Blind scoring.** Three fresh critics score our work in a blind, shuffled set. Each critic scores design,
   usability, creativity and content from 0 to 10, and the three critics' scores are averaged.
2. **At or above the references.** The averaged score is at or above the **median of the award references** in the
   same set, on both **design** and **creativity**.
3. **Usability.** The three usability tasks still pass: why ragtime mattered, find and hear an 1880s piece, and see
   what the model made and how it compares.
4. **The checks a frame score cannot make** (director, 2026-11-24, after the owner found a cold opening, silent
   stars and cramped doors). All four are in `design/critique/REGRESSION.md`:
   - **the 5-second test** on the first screen: two of three fresh critics must name what the site is, what it asks,
     and what to do next (`five-second.md`);
   - **the layout audit:** automated at five sizes, plus a human-style read for "cramped, cut off, empty,
     unexplained" (`scripts/layout-audit.mjs`);
   - **the feature regression list,** so nothing that worked disappears (`scripts/regress.mjs`);
   - the usability tasks, run each round (`scripts/tasks.mjs`).

**The references:**

- at least three current Site of the Year or Site of the Month winners, captured live (`scripts/study.mjs`);
- the same medium as the work: stills beside stills, and anything that moves judged as scroll and frame sequences
  beside the references' own sequences.

**Records.** Every run is recorded in `design/critique/`: the shuffled key, every critic's scores and the median.
The hero lane uses the same rule.

## 9. What the 1909 rounds taught (five rounds, calibrated against Awwwards winners)

These rules apply to every world:

1. **One hero per screen.** The title appears once. The year is part of the composition, not a column of its own.
2. **The interface is drawn in.**
   - The site voice for navigation.
   - One filled action per screen that reads as a button, never as part of the print.
   - A time index made of links, at AA contrast.
3. **The technique is visible in the line itself,** not only around it: the 1909 roll is printed ahead of the
   light, punched at it, and holes behind it. Each world needs its own version of this: type pieces in 1627, the
   burin in 1656, the punched head on pewter in the 1700s, crayon on stone in 1855.
4. **Material sits on a real surface.** A lit table, a contact shadow, paper that lies on something. No flat colour
   grounds.
5. **No template.** Each world gets its own composition. Only the line, the year and the index stay constant.
6. **Data reads as data.** Centuries on one shared scale, the outliers named, the map explained in plain words.
7. **Captions state one fact, never a design note.**
8. **Vermilion only after the bar.** On the after-1909 screen the model's voice may use it. Nothing on the line
   before the bar does.
9. **The gate is relative and averaged** (section 8): at or above the references' median on design and creativity,
   three blind critics averaged, the same medium as the references.

## Change log

- 2026-11-24, from the c1f1b89 gate: in world II, the uninked cut ahead of the light is blind embossing: the note's own filled shape in paper tone, raised by the raking light. It is never an outline glyph, and a filled notehead is never drawn hollow in any layer. Every transition between plates or pieces is a swap, never a superposition: two engravings never print over each other in one frame.

- 2026-11-24, from the matched-coverage gate: the reading-along resolve is a swap, not a superposition. Outside the light only the period layer shows, and inside it only the modern one; they meet at a soft edge of 6 px or less, so no frame shows two noteheads on one note. All three critics read the broad cross-fade as colliding notation.

- 2026-11-24, from five independent motion gates: the type-piece joins of world I are drawn as a 1 px lighter gap every three to four staff spaces, never as a dash pattern. At the line's scale every lay critic read the 250/26 dash as broken rendering. The material pack `1/typeset-staff` shows the real joins. Also: the "after" world gets a composition of its own, not a void, and the 1909 roundel must read as music without its caption, or it goes.

- 2026-11-24: reading along: the period engraving resolves into modern notation under the playhead, with a modern-notation toggle in every era (director's usefulness guard).

- 2026-11-24, draft 1: six worlds and the constants; sources in hand for worlds I, IV and V.
- 2026-11-24, fact-check by the fact-checker agent:
  - corrected: single impression (Attaingnant 1528, Venice 1540s); engraved music from 1586 (Verovio), with punches
    on pewter; wove paper (Whatman, used by Baskerville); lithography (Senefelder 1796, music first) and
    chromolithography (Engelmann 1837);
  - confirmed: Amadino 1592, Corelli Op. 3 Rome 1689, Maple Leaf Rag Stark 1899, QRS 1900, the Buffalo 88-note
    convention 1908, Bodoni 1788 and 1818;
  - secondary sources only: claims 1, 2, 6 and 8.
  Pending: a copper title page for world II.

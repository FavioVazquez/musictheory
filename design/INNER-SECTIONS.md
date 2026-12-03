# Inner sections: Listen, Explore, Experiment (design lane, spec 3.13, 2026-11-25)

The owner, reviewing the assembled site: the inner pages "are in the older formats". This spec puts them in the
bible's system (`ART-DIRECTION.md`) so the site reads as one work. Tokens come from `tokens.css` (the `--color-*`,
`--era-*`, `--sky-*` names, and the studio aliases at its end). Fonts: `design/fonts/`. Materials:
`design/out/materials/`. Mocks: `design/out/inner/` (one HTML still per landing area). Builders:
- the course lane builds Listen;
- the studio lane builds Explore and Experiment.

## 0. The one rule

**Each door is one state of the home page, entered at full scale.** The home page is a line that becomes a sky,
with the language model writing past its end, and each section continues one of those three states:
- **Listen is the line:** paper, the era worlds, the playhead.
- **Explore is the sky:** night ground, stars, contours.
- **Experiment is the language model:** the vermilion ink, the double bar, the roll.

A visitor coming through a door lands in the same material they just left. Nothing in a section may look like a
dashboard, a card grid of rounded boxes, or a generic docs page.

## 1. Shared chrome (identical on every page)

The header is the hero's `.bar`, unchanged in structure:
- **Left:** the mark (four staff lines, then the double bar in vermilion), then "musictheory" in Newsreader at 560.
- **Right:** the three doors, Listen, Explore and Experiment, in Newsreader at 1.05rem. The current door gets a
  1 px rule under it (the hover rule, held) and `aria-current="page"`.
- **Centre:** the section's own line in Newsreader italic. On the home page that is the question. Inside a section:
  - Listen: the chapter's span, e.g. "1895 to 1917";
  - Explore: "15,044 pieces, all before 31 December 1909";
  - Experiment: the question again.
- **What goes:** no theme toggle in the header. Mode follows the OS; a single text button "Light / Dark" moves to
  the footer. No second nav row: a section's sub-navigation lives in the page (see each section).
- **On a phone:** the mark and the three doors on one line (as the hero does today), with no hamburger.
- **Footer** (shared): one staff rule (five hairlines at `--staff-gap`), then three columns in Plex Mono 0.8125rem:
  sources and licences, how it was made, the cutoff ("Nothing after 31 December 1909"). The double bar closes the
  rule at the right in vermilion.
- **Colour:** the site chrome uses `--color-paper` and `--color-ink`, or the era or sky ground where the page sits
  on one. The site blue (`--color-accent`) is for focus rings and links in running text only, never for surfaces,
  chips or buttons.

## 2. Grid and type

- **Grid:**
  - 12 columns at `--container` 1440 px, `--gutter` 64 px, `--gap-columns` 32 px;
  - **reading measure:** columns 3 to 8, about 62 characters at `--text-md`;
  - **margin column:** 9 to 11, for citations, figures, small players and credit lines;
  - columns 1 and 2 hold the section's index rail when one exists.
- **Type:**
  - running text: Newsreader at `--text-md`, line height 1.55, opsz auto;
  - headings: Newsreader opsz 72 at weight 380 (the door's weight), with no bold;
  - figures, dates, counts and licences: Plex Mono at `--text-xs`, tracking 0.04em, uppercase only for short labels.
- **Era faces** (Garamond, Fell, Bodoni, Abril, Federant) appear **only on a plate**: a piece's title on its score
  card, a chapter's title on its chapter plate. Never in navigation, buttons or body text.
- **Rules:** a section break is the staff rule (five hairlines), as on the home page. A table row is one hairline
  (`--color-rule`). Nothing gets a border radius above 2 px.

## 3. Components (one design each, shared by all three sections)

| Component | Design | Never |
|---|---|---|
| **Score card** (a piece) | A plate: the piece's opening bars engraved on its era's paper (`data-era` from its year), with the era's plate edge. Copper gets a plate mark; litho a stone edge; roll a torn lip. Above it, the title in the era face (on the plate only). Below it, one line of Plex Mono: composer · year · source · licence | A white card with a shadow and a thumbnail |
| **Player** | The line in miniature: one staff strip, the playhead as light (2 px of the era's lightest paper with a soft lift), and the notes inking as they sound. Play/stop is a 40 px ring (the hero's sound ring, unlabelled glyph plus text "Play" or "Stop"). Time in Plex Mono at the right | A grey progress bar, a waveform, a generic ▶ icon on its own |
| **Search** | One underlined field in Newsreader italic placeholder ("Title, composer or year"), the staff hairline as its underline, results counted in Plex Mono at the right ("1,123 of 15,044") | A boxed input with a magnifier |
| **Filters** | A **survey line**, not chips. A horizontal ruler of years 1500 to 1909, with the corpus histogram drawn on it (the hero's ribbon), and two brass-tone handles. Typing a year moves the handle. Other facets are one row of words (Repertoire, Region, Source), with an open popover listing values with counts. **"Can be heard" is a facet, on by default**, so the list never fills with pieces that have no Play | Pill chips, checkboxes in a sidebar, a "Clear filters" button styled as a primary button |
| **Credit line** | Plex Mono `--text-xs`, `--color-muted`: Source · Licence · Engraving. A link only on the source name | Body-size italic paragraphs of credits |
| **Form fingerprint** (a piece) | A small triangle of the piece's self-similarity: bar against bar, each cell darker the more the two bars share pitches and rhythm, computed from the piece's own notes and drawn in the era's ink on its paper. Repeats show as diagonals, a return as a block. It is labelled with the strain letters where the score names them. It sits on the score card, under the player | A heat map in rainbow colours, or a chart with axes and a legend box |
| **Lean-in marks** (an overview) | On any overview (the sky, the chapter line), five to seven **sampling marks**: a hairline ring on one real item, with a Plex Mono note that says what is there and why to look ("310 Bach chorales: they sit together because they share their voice-leading"). They are entry points, not labels on everything | Tooltips only on hover, or labels on every point |
| **Restricted piece** | The plate shows the opening as blind embossing (paper on paper, the world II rule) with one line: "Score kept off the public site: research-only licence". There is no Play ring, and the list marks it with an open circle (○) where playable rows have a filled one (●) | A row that opens to a drawer with nothing to do |

## 4. Listen (the line)

- **Door quote.** The landing opens on the line itself: the hero's strip, one staff wide, running across the page
  from 1591 to the double bar, with **each chapter as a span of it**. A chapter's span carries its era's paper as a
  band under the staff, and its title in the era face sits on the band.
- **Chapter index.**
  - Rail (columns 1 and 2): the chapter numbers.
  - Main: the line with the chapter spans. Under each span, the chapter's one-sentence promise in Newsreader, its
    span in Plex Mono, and its listening count ("4 recordings · 8 instruments").
  - Scrolling moves the playhead along the line. The chapter under it lifts, as a piece does on the home page.
- **Chapter page.**
  - Header band, full width: the chapter's world. Chapter 11 is world V: the green cover with the title in Federant
    knocked out of the green, "Words and music" credits in Bigelow Rules, and a roll strip under it carrying the
    chapter's first music example.
  - The span runs in Plex Mono ("1895 to 1917"), with the double bar marked on the strip at 1909: "the model's
    corpus ends here".
  - Below the band, the site paper: the reading measure, with the margin column for numbered sources (the course's
    existing notes, as sidenotes, not endnotes), players and figures.
  - The scenes (1 to 6) are the in-page sub-navigation: a rail of numerals at the left that sticks.
  - Guided recordings use the player.
  - "Meanwhile in the arts" is a strip of score-card-sized plates of the period's material (open-access only).
- **Listening overlays** (optional, off by default, in the player): "Degrees" writes the scale degree above each melody note as it sounds (Plex Mono, under the playhead only), and "Chords" writes the Roman numeral of the harmony at each change. "Tap when you hear it" turns the strip into a test: the visitor taps at each syncopation, and afterwards the strip shows their taps against the real off-beat accents.
- **The chapter index carries real music.** Each world's span on the line shows the opening of its piece from the home page's line, engraved in that world's notation (the home line's 1591, 1656, 1778, 1827 and 1899 pieces), so the index is the line itself, not a set of swatches.
- **The cutoff inside a chapter.** Material after 1909 in a chapter that crosses it (1917 jazz) stays in ordinary
  ink. Vermilion is the model's only. The double bar on the chapter's strip is the one vermilion mark.

## 5. Explore (the sky)

- **Door quote.** The landing is the sky at night, `--sky-ground`, with the corpus's stars and century nebulae: the
  view the home page ends on. The visitor's line from the home page is drawn faint across it (when they came from
  the home page). The red point of the model is **not** drawn here: Explore is the corpus, and the model lives in
  Experiment.
- **Atlas header** (over the sky, top-left, columns 1 to 6):
  - the title "The world of 1909" in Newsreader opsz 72 at 380, star-coloured;
  - one sentence under it;
  - the count in Plex Mono.
  The survey line (filters) runs along the bottom of the sky as its horizon, with search above it. The map's zoom
  controls are three Plex Mono words at the bottom right (In, Out, Reset), not icon buttons.
- **Piece drawer.** Clicking a star or a list row raises the piece's score card from the bottom right, over the sky,
  on its own era's paper: a printed sheet lying on the night (`--shadow-lift`).
  - Card contents: the plate, the player, the credit line, and two Plex Mono links: "Show on the map" and "Open in
    the showcase" (when the piece is there).
  - A restricted piece shows as embossed with no Play, as in section 3.
  - The drawer never covers the star it came from: it docks to the side away from it.
- **Lean in.** The sky carries five to seven sampling marks (§3) on real clusters, so the overview invites a closer look before any click.
- **Decade rings** (when zoomed to a span): the selected decade drawn as a ring of ten year-segments, each segment's thickness the year's count, and the chosen piece as a point on its year. It is the zoom from decade to year to piece in one figure, docked beside the survey line.
- **List view.** A plain table on the sky (star-coloured type, hairline rows): ● or ○, then year, title, composer,
  source. It is ordered by year and, within a year, **playable first**.
- **Below the sky** (Timeline, Ingredients, About): these sit on the site paper, using the reading grid and score
  cards. The "Ingredients" sections (spirituals, marches, rags) each lead with one score card, not a list of ▶
  buttons.

## 6. Experiment (the language model), a new landing page

Today `/experiment/` redirects to the showcase. It needs its own landing page, which explains the experiment in five
screens, top to bottom:

1. **The question,** large: Newsreader opsz 72 at 380, centred on the night ground. Under it, the double bar,
   drawn full height in vermilion as the page's spine. Everything before the bar on this page is in star-ink,
   everything after it in vermilion.
2. **The cutoff:** "Nothing written after 31 December 1909 goes in." On the left of the bar, the corpus (15,044 in
   Plex Mono, the century histogram as a thin bar chart in star-ink). On the right, empty night, labelled "what the
   model will write".
3. **How we keep it honest:** the four rules (It starts from nothing; Nothing after the line; Judged blind; Failure
   counts). They are set as a roll: four punched rows, each with its rule in Newsreader and a Plex Mono line on how
   it is checked. No icons.
4. **What the model wrote: all ten phase-one samples** (public; the owner's ruling, 2026-11-24). Each sample is a
   roll in vermilion with its player, labelled in Plex Mono "research output · one of ten · not picked for quality",
   and its provenance ("phase one · step 788 · temperature 1 · no prompt"). They are shown as a row of ten numbered
   roll ends, 01 to 10. One is open at a time; the others step in with ← and → or a click, and the step control says
   "Sample 3 of 10". The order is the samples' own numbering, never a ranking. No sample is called better than another.
   - **Side by side,** for whichever sample is open: the sample and a real piece of the same length and texture (by default Solace's opening, 1909, the last piece before the bar; the visitor can change the piece) on one shared time axis, each shown three ways: the notation, the notes as data (pitch against time), and the sound (the player). One colour per voice, **lit only at the now-line**: away from the playhead every voice is ink, and at the playhead each voice brightens in its own hue. Voice hues are low chroma (0.09 or less) and outside the vermilion range; the model's notes stay vermilion.
5. **Three ways on:**
   - the showcase ("Hear what the model learned from"; the current showcase page, re-skinned);
   - Compare ("Put two pieces side by side");
   - the research notes.
   Set as the home page's door row, small.

The showcase keeps its content. Its piece list becomes score cards, its player becomes the player, and its filters
become the survey line.

## 7. Motion, reduced motion and performance

- One designed motion per landing area:
  - the playhead moving along the chapter line (Listen);
  - the drawer rising (Explore), `--dur-long` with `--ease-out`;
  - the double bar drawing down the page (Experiment), once, on load.
- Everything else is still. Under reduced motion each motion is a static frame.
- **No WebGL on inner pages.** The sky in Explore is the existing 2D canvas. The home page's software-GL finding
  (doors take 30 to 40 s to respond when WebGL falls back to software) must not repeat here.
- First load under the phone profile: LCP under 2.5 s, total under 900 KB before interaction.

## 8. Gate

Each mocked landing area, then each built section, goes through the same jury method as the hero:
- 3 fresh blind critics;
- the symmetric mask (brand, nav doors, the centre line);
- references with the same coverage. For inner pages the references are inner pages of the same four sites,
  captured by the same protocol.

Nothing reaches the owner until a section clears the median on design and creativity.

## 9. Must-fix for the builds (from the v2 gate, `critique/2026-11-24-inner-mocks-v2.md`)

The mocks in `design/out/inner/` show the direction. Build from them **with these decisions**. Each is checked
in the section's gate.

**Every section**
- **The page fits the viewport.** A landing area is `100svh`, never a fixed pixel height. At 1280 × 720 the main
  controls (search, filters, the drawer's actions, a first-screen action) are visible without scrolling.
- **Text columns have a minimum measure of 28 ch.** Beyond 1440 the grid widens its columns, never a single cell.
  Nothing becomes one word a line, and nothing runs off the bottom.
- **Text minimums:** 12 px on the phone and 13 px on desktop. Captions sit in --color-ink-2 or star-ink at 0.84.
- **Nothing bleeds past the viewport on the phone.** Tiles and plates scale to the column.
- **Every first screen shows one action.**
- **The home page's feature checks apply where they reach:** stars play (Explore), doors morph (all), and step
  through the samples (Experiment).

**Listen**
- **The chapter card and the double bar** (spec 3.2; the spec 3 split read as two broken cards in the build gate).
  No chapter card crosses the double bar. A chapter that spans the cutoff gets one card, set wholly before the bar.
  Its span is drawn on the line as a band that continues past the bar: the band crosses, the card does not. Chapters
  after 1909 sit in the "After 1909" block. All cards are on one row inside the grid's right margin, and year labels
  never touch (8 px or more, on two levels where needed).
- **The index's first screen shows a way in:** at least one chapter card with "Open the chapter" above the fold at
  1280 × 720 and at 1440 × 900.
- **One line explains the bar** where it first appears on each Listen page, in words a first-time visitor knows
  (spec 3.6; a phone reader on chapter 0 asked "the model? what model?"): "31 December 1909 · This site's experiment:
  a computer model that learned music only from before this line. See what it wrote →", the last words linked to
  Experiment. Never "the model" alone on a Listen page before this line has said what it is.
- **Chapter openers fit their content:** no minimum-height band and no empty middle; on the phone the title, Play and
  the timeline follow each other directly.
- **Timelines** label every tick or none, stay inside the content edge, and wrap to two rows on the phone.
- **The score's bar numbers** are set in Plex Mono, not Verovio's Times.
- **Build provenance:** pages link `design/tokens.css` (through the studio's alias block) or a token file from a
  studio commit, never an untracked copy of the old studio tokens.
- **No "chapter in preparation".** Unbuilt worlds are shown as eras of the line, each with its opening ("Hear the
  opening", title and year) and nothing else. The rail reads "Chapter 11 · 1895 to 1917", not "Chapters 11".
- **The chapter title.** Open the leading of "FROM RAGTIME / TO JAZZ" by about 10% (two readers saw a crash), and
  keep both lines inside the frame at every width (the last E was clipped at 1920). On the phone, break it into
  three lines that clear one another.
- **The roll's playhead** stops short of labels: it never runs through the "31 December 1909" note.
- **The first screen** shows the chapter player's ring with "Play the Maple Leaf Rag" above the fold.
- **On the phone,** the scene tabs carry their titles, not bare numbers.
- **Listen on the phone** (spec 3.6, from the course lane's phone reader pass on chapter 0 at 390 px):
  - **The cover's timeline** shows at most 5 events on the phone, in one column (year in Plex Mono, event in
    Newsreader), then one link: "All 15 turning points ↓", to the chapter's Turning points. The first screen is the
    title, Play and those events; it is never the timeline alone. Desktop keeps the full strip (chapter-check (b)).
  - **The sticky scene bar** is one line of scroll-snapped chips ("3 · Tunes have shapes"), each 44 px high, never cut
    mid-word: a chip is whole or behind the edge fade. The current scene's chip is scrolled into view. The bar hides
    while the reader scrolls down and returns on scroll up or at a scene heading, so it never covers in-flow
    controls; `scroll-padding-top` equals its height, so anchors and focused buttons land below it.
  - **Sidenotes** (`.sn-m`) do not stand as lists under every paragraph. The superscript numbers stay in the text.
    A note that only cites a source links to its entry in Sources. The other notes of a paragraph collapse into one
    44 px disclosure under it ("2 notes"), closed by default.
  - **The staff rule under the chapter title** is labelled with the chapter's span in Plex Mono at its right end
    ("Prelude", "1895–1917"), and it is plainly not a control: no pointer cursor, no hover, `aria-hidden`. If a
    label does not fit, the rule goes on the phone.
- **The page carries its era** (spec 3.8). A chapter page sets `data-era` on `body` to its world (the era tokens are keyed to `data-era`; `data-world` alone leaves them undefined, so the page falls back to the site's cool grey). The whole page ground is `--era-paper`, with its paper texture at the era's grain, and reading text is `--era-ink`. The shared bar sits on the page's paper in the page's ink. Chapter 0 (the prelude) uses era 0, a 19th-century book page with umber ink (`tokens.css`). A staff plate may carry the era of its example recording (its own `data-era`), so the prelude's plates walk the line. The site's cool paper remains for the home page's chrome, Explore's panels and Experiment.
- **A chapter's arc** (spec 3.7, from the chapter 0 full-scroll gate, `critique/2026-11-24-listen-ch0-e0d7e00.md`; all
  three critics: "the arc goes flat after the cover", "one document grid that never changes its composition"):
  - **Each scene opens on a staff plate.** The scene's lead aid (the beat dots, the tune's shape, the form blocks,
    the A/B pair) is set full-bleed across the page on the era paper, 50–70% of the viewport high. The scene's number
    and title are set into it, in the cover's display face and on the cover's staff lines, so the cover's motif
    returns at every scene. It plays in place, with its listening target above it. The text and the smaller aids
    follow in the reading grid. One plate per scene, never two in a row without text between them.
  - **The page ends on music, not tables.** Sources, the glossary and the recordings-and-images table fold into closed
    disclosures under one heading ("Sources · 94 notes", "Glossary · 14 terms", "Recordings and images"). A note's
    superscript opens its disclosure at that note. The last open block before the footer is "What to hear next",
    and every item in it plays a 10–15 s clip.
  - **No reading stretch without sound:** the 1,800 px rule (10.3) covers everything before Sources. That includes
    Meanwhile, Deeper and Key works: a Meanwhile card that names a recording plays it.
- **Horizontal timelines are packed, not to scale** (spec 3.7; chapter 0's Meanwhile strip was 45,940 px wide at
  140 px a year for 18 cards, so its first view showed one card and three empty lanes):
  - events keep their order, and the space between neighbours in a lane is capped at one card width plus 24 px;
  - a skipped span is marked on the axis with a break and its length ("· 45 years ·");
  - every lane's first card is in the first view at 1280 × 720, and the strip is at most four viewports wide;
  - on the phone the strip is a vertical list by year, with the lane named on each card.
- **The cover's caption and labels** (spec 3.7): a picture's caption is set in Newsreader, ranged left, at most three
  lines under the picture. A longer "look at" note becomes a Hotspots aid (10.2). The cover's year labels keep 8 px
  apart, on two levels where needed (spec 3.2), as 1843 and 1887 did not.
- **Text minimums hold inside aids and cards** (spec 3, restated): 13 px on desktop and 12 px on the phone. That
  includes card captions and credits (the band's figcaptions were 11.2 px), aid legends (12.8 px) and the staff
  rule's label (11.5 px). Superscript note numbers are the one exception.

**Every inner landing** (spec 3.3)
- One line names the experiment in the intro block, linked to Experiment. All six 5-second critics on Listen and Explore asked what "the model" is. On Explore: "The model is a language model trained only on these pieces; could it invent jazz? → Experiment".

**Explore**
- Panels over the sky (the list) are opaque sheets on the night ground, never translucent overlays.
- The open piece is always marked, on the map and in the list.
- Controls on the sky are tap targets of 44 px or more, and touch on the sky never swallows taps on controls.
- **At most four lean-in notes,** one Plex Mono size. The legend is in Newsreader. No note or star sits on the intro
  block: keep a clear 32 px zone around the title, intro and count.
- **The count is labelled:** "252 of 15,044 in this filter".
- **Rings on the phone** appear as a full-width figure under the survey line, or they are omitted.
- **The rings' labels** clear the timeline brackets.

**Listen, spec 3.13** (the 8878973 gate, `critique/2026-11-25-listen-8878973.md`)
- **Scenes are spreads at 1280 and wider:** the reading column keeps its measure, and a figure column on the right carries the scene's main figure (its aid, its picture or its listening card), sticky while its text scrolls, at least 400 px at 1440, with sidenotes under it. The right column is never empty for more than one screen. Plates stay full width; on the phone the figure sits in the text where it is named.
- Card rows are composed: one image ratio and no short last row. Strips show their edge fade.
- Labels never touch; strain chips are at least 8 px apart.
- A legend lists only what the figure draws, in its colours. Off-beat notes use the era accent, never blue.
- The rail follows the reader (the heading past the top third is active) and is never clipped.

**Listen, spec 3.11** (the 6eba14f gate, `critique/2026-11-25-listen-6eba14f.md`)
- Before and Next sit in one full-width row of two halves; a lone neighbour takes the whole row; never inside a grid cell.
- A plate's number and title sit on the plate paper with no background box; the staff lines pass through a gap.
- A plate's aid draws all its content at rest. A strip that is empty until Play is not allowed on a plate.
- The cover's motif enters every plate: the era display face for the title, and one quiet band of the cover's device (the roll in world V, the staff in chapter 0) under it.
- One marker and one rule per fold.
- The cover caption never meets the title; on the phone the title starts below the caption.

**Listen, spec 3.10** (the chapter 0 gate at 08b6970, `critique/2026-11-24-listen-ch0-08b6970.md`)
- A chapter with one neighbour sets it full width (kicker, title on one line, span), never a narrow cell.
- Strips start on the text column's left edge and scroll inside their own frame; card rows leave no orphan.
- Plate staff lines stop at the content edge, never behind the rail. An aid's notes at rest are at 60% or more of the era ink; only structure lines may be 40–60%.
- Footnote numbers and every chapter-page link are in era ink, underlined, never the link blue.
- The cover's count line in plain words ("6 short lessons · 4 old recordings").
- The plates are the page's peaks: at least 60% of the viewport high at 1440 × 900, the aid at full strength.

**Explore and Experiment, spec 3.12** (the studio 55f2bf1 gate, `critique/2026-11-25-studio-55f2bf1.md`)
- **Experiment:**
  - the roll starts on the first screen, already drawn under "What will it make on the right?"; the right of the line is never empty;
  - rail notes in Newsreader at 15 px, with only the label in vermilion mono;
  - the sample chips are the site's controls (mono numerals on rings, the open one in vermilion, 44 px);
  - the rules band crosses both columns;
  - the side-by-side opens full-bleed as the page's one composed moment.
- **Explore:**
  - lean-in notes on leader lines in clear space;
  - one display face for card titles;
  - a designed night-to-paper seam, with no second filter bar;
  - the list view's top right is filled;
  - a date that disagrees with its source gets one line of explanation.

**Explore and Experiment, spec 3.9** (the studio 2f90c9e gate, `critique/2026-11-24-studio-2f90c9e.md`; the full wording is there)
- **Explore:**
  - one mono size (13 px), at most two mono lines per region, the rest in Newsreader at 15 px or more, nothing under 4.5:1;
  - the open card never covers the tab row or the title;
  - credit lines in plain words, with the raw record behind "Source details";
  - a one-row filter dock, the rest behind "More filters";
  - century outlines at full star-ink strength, each labelled on its own line, the 1500s and 1600s told apart by dash;
  - taps open the list and a star's drawer, and the year fields take focus on touch.
- **Experiment:**
  - the right of the line is live: the model's phase-one notes accumulate there in vermilion as the reader scrolls, so the column is never empty below the first screen;
  - the first side-by-side excerpt is one whose staves carry notes;
  - rail notes at 15 px in Newsreader;
  - the dot field's caption and axis years clear the bottom edge by 24 px.
- **Kit:** the band explorer (`sm-ie`) takes the era palette (§10.1), with no link blue.

**Experiment**
- **The first screen** carries the action "Hear what the model wrote" in the empty night right of the bar. It leads to
  screen 4 with sample 01 open in the side-by-side, and all ten one step away. The emptiness stays; the action sits
  in it.
- **All ten samples are public** (the owner's ruling, 2026-11-24), each labelled "research output · one of ten · not
  picked for quality". Remove the mock's "pending the director's ruling" note and its sentence about the samples
  being kept off the site. Stepping through them is the home page's R6, and it must work here too.
- **The dot field's caption** stays with the field at every size, including the phone.

## 10. The Listen visual-aid kit (spec 3.4; the owner, 2026-11-24: "dynamic stuff, diagrams, visual aid in all places … visually appealing, fun to follow along")

Keep the text, and give it something to watch and do. The aids are the studio's planned kit (`studio/src/studio/web/modules/SPEC.md`, "Planned: the visual-aid kit"): one **clock** (a `ListeningGuide`, or `clockFor(audio)`) drives every aid on a recording, and each aid takes one small JSON. Which visuals teach best comes from the project's private notes on how teachers explain (its teaching-moves catalogue). Ideas only; nothing is reproduced.

### 10.1 House rules for every aid

- **Material** (amended by spec 3.8: the director saw chapter 0's plates as "grey on grey ... wireframes"). Each aid sits on its chapter's era paper and is drawn in the era's ink (`--era-paper`, `--era-ink`), **at full strength**:
  - structure lines (staves, block outlines, axes, beat ticks) at 40–60% of the era ink, never under 35%;
  - filled, visited or past areas on `--era-paper-2`, never a grey mix of ink and paper;
  - **the live element takes the era's accent** (`--era-accent`). That covers the FormBlocks block now playing, the Ensemble player sounding, the Timeline event under the light, the A/B side playing, and a SpotIt target found. In eras whose accent is the ink itself (II, III), the live element is ink deepening on `--era-paper-2`. The accents are the bible's house colours, one per era: the rubric red (I), Prussian blue (IV), printer's green (V), umber (the prelude, era 0);
  - **on scores there is no colour.** A sounding note is ink deepening in the light: a heavier stroke and a 6% paper lift;
  - nothing is ever vermilion (that is the model's) or the link blue;
  - an aid's box is the era paper with the era's paper texture (as the covers and index bands use it), not a flat panel.
- **The light is the playhead.** It is the same 2 px light as the home page, on every time-based aid.
- **One idea at a time.** One annotation or highlight is live at a moment, set at its time in the recording (teaching move 11).
- **A listening target before play.** One line above each aid says what to listen for, and the answer shows after playback (move 6).
- **Pay for every claim with a sound.** A paragraph that describes a sound carries an inline play button for a 3–15 s clip of it (move 9).
- **Motion.** Transitions use `--dur-short` and `--ease-out`. Nothing loops visibly, and nothing moves that is not tied to the clock or to the reader's input. **Reduced motion:** every aid has a still frame showing its state at the current time, and annotations appear without travel. Sound is unaffected.
- **Phone.** Aids fit the column. Every target is at least 44 × 44 px, nothing animates off-screen, and horizontal content scrolls only inside its own aid, with a visible edge fade.
- **Keyboard.** Space plays and pauses; the arrows step (sections, moments or targets, depending on the aid); every control is focusable, with the site focus ring.
- **Classes and values.** `sm-<aid>-…` classes, values from `tokens.css`.
- **Ownership.** The studio's modules own the components (their drawing, states, motion and accessibility). The course owns the content JSON, where each aid sits on the page, and the cadence below.

### 10.2 The components

| Aid (module) | Purpose (teaching move) | States | Motion, and its reduced-motion still | Phone | Owner |
|---|---|---|---|---|---|
| **Strip** (`StudioModules.Strip`) | The score, or the sections and moments when there is no score, lighting as it plays; annotations at their moment (11, 30) | idle (faint, the target line shown) · playing (ink deepens under the light, the live annotation shown) · paused · ended (all annotations listed, each a seek link) | The strip scrolls under a fixed light, and an annotation fades in at its time and out at the next. **Still:** the frame at the current time, every annotation as a list under it | Full column width. A 44 px tap seeks; a drag scrubs | studio |
| **FormBlocks** | The form as blocks that fill as the music passes, with repeats visible: AABA, strains, twelve bars (20, 12, "plant and pay off") | empty outline · filling (the current block fills left to right with the light) · filled · a repeat (a block marked "again", with a thin link to its first time) | Fill follows the clock, and a repeat's link draws when it starts. **Still:** blocks filled up to now, with repeat links drawn | Blocks wrap to two rows, each at least 44 px high; a tap seeks to the block | studio |
| **Timeline**, new: the moving map or timeline | Where we are in time and place, as the chapter's events go by (a short map up front, then find each item, 20) | rest (all events in faint ink) · current (the event under the light inked, its label shown) · visited | Panning is tied to the clock or to scroll position. One event's label shows at a time. **Still:** the whole span, with the current event marked | Horizontal, scrolling inside itself with an edge fade, or vertical on narrow screens; events are 44 px targets | **studio** (new module; the API in its SPEC.md). Data: `{clock?, events: [{t_ms?, year, label, place?}], span}` |
| **ABToggle** | One variable, two versions, one button, at the same moment and at matched loudness (2) | A playing · B playing · switching (a 120 ms crossfade) | The label of the changed variable is always visible ("straight / ragged"). **Still:** the same, without the crossfade animation | One 44 px two-state control at full width, with the variable named on it | studio; the course supplies loudness-matched clips |
| **Ensemble** | The band laid out; each instrument lights as its part sounds (17, 10) | rest (all players in faint ink) · sounding (ink deepens, a 6% paper lift) · soloed (on a tap: the player alone, where the recording has stems) | Lighting follows the parts' on and off times. **Still:** players currently sounding are marked, with no pulsing | A 2- or 3-column grid; each player is at least 44 px | studio |
| **SpotIt** | "Tap when you hear X": a micro-game scored against real targets (28, 26) | prompt · listening (a big 44 px or larger tap area) · result (your taps against the targets on the strip, a count, then the answers) | Each tap leaves a mark, and the targets are revealed after the clip. **Still:** the same, with no animation | The tap area fills most of the aid's width | studio; the course supplies targets from real onsets |
| **Hotspots**, new: the annotated image | "Look here" on a period image, cover or photo: numbered rings that open a line of text, or play a clip (10, 23) | closed (numbered hairline rings) · open (one note at a time, pointing at its ring) | A ring opens on tap or focus; with a clock, it opens at its time. **Still:** all notes listed under the image | Rings at least 44 px; notes open below the image, not over it | **studio** (new module). Data: `{image, alt, spots: [{x, y, label, text_html, t_ms?, clip?}]}` |

### 10.3 Cadence per chapter (the course layer)

- **Every scene has at least one aid.** Interactives (ABToggle, SpotIt, Hotspots or a quiz; players don't count) appear in at least one scene in three, and number **at least 3 per chapter**, whichever is more.
- **No stretch of more than two screens** (1,800 px at 1440 × 900) without an aid or a playable clip. The catalogue's failures all have three minutes or more without sound.
- **A sound or a visible hook on the chapter's first screen** (move 3 and the 5-second test).
- **One planned whole-piece listening per chapter,** a clean player with no annotations (move 13).
- **Clips for comparison are 5–15 s; whole pieces are played complete.**

## 11. The page-wide sound control (director's ruling, from the owner's note that the course's first sound is too loud)

- **Where.** In the shared bar on every page (home, Listen, Explore, Experiment), at the right end, after the doors, separated by one 24 px gap.
- **Look.**
  - Desktop: a 20 px speaker glyph drawn as three staff hairlines with a rounded bell, in the bar's ink. On hover or focus, a 96 px horizontal slider opens to its left. Its track is one staff hairline, and its thumb a 10 px ring in ink; there is no fill colour.
  - Night grounds: star ink.
  - Never the accent blue or vermilion.
- **States.**
  - On: the glyph with two short sound lines.
  - **Muted:** the glyph with one diagonal hairline through it and no sound lines; the slider track dims to 40%. The accessible name reads "Sound off, press to turn on".
  - The level always shows in the slider's position, and in an `aria-valuetext` such as "70%".
- **Behaviour.**
  - The first play of a session is at **0.7**.
  - The level and mute are saved (localStorage `mt-volume`, `mt-muted`).
  - **M** toggles mute (not while typing in a field).
  - Every play start, cue jump or seek fades in over **0.5 s**, and every pause or stop fades out over **0.15 s** (the director's ruling on the owner's "too loud" note). Mute toggles and the ABToggle crossfade use 120 ms.
  - Sound only ever starts from an explicit press; the home page's "Turn the sound on" remains its invitation.
  - Media are normalised to −23 LUFS ±1, the course's measured level.
- **Phone.** One 44 × 44 px button in the bar, beside the doors. A tap toggles mute. A long press, or the small chevron beside it, opens a sheet under the bar with a 44 px-high slider and a Mute switch. The sheet closes on outside tap or Escape and never covers the doors.
- **Owner.** The studio builds the module; every page's chrome includes it.

## 12. Machines seen through, and figures you can run: showtime X-ray films and live figures (spec 3.5; the owner, via the director, 2026-11-24)

The owner's open-source showtime (vendored read-only at `third_party/showtime@2efdb115bec3`, MIT) makes two things this
site can use:
- **an X-ray**: a real machine filmed playing, with its inside drawn moving on the exact frames its own sound says, and a receipt that proves it ("91 of 91 events on their frame · audio 0.0 ms from the original");
- **a live figure**: an isometric diagram of a process that builds itself, which the reader steps through, hovers and tunes, in one offline page.

Both are aids in the sense of section 10, and they follow its house rules unless this section says otherwise. They are
heavier than the other aids (a live X-ray page weighs about the clip plus 2.5 MB), so they are **rare: at most one
showtime piece per chapter or page**, each where the machine or the process *is* the lesson.

### 12.1 Where they go (decided)

| Piece | Kind | Where | Why there | Status |
|---|---|---|---|---|
| **The player piano, seen through**: a 1900s player piano playing a pre-1910 rag from its roll; the roll, tracker bar, pneumatics and hammers drawn on the machine, the notes written out above | XRay, layout `through`, light | **Listen chapter 11** (ragtime to jazz), in the scene on how ragtime travelled (rolls and sheet music) | The roll is how ragtime reached homes, and it is the home page's own picture of the line: here the reader sees what the roll does | Hero lane prototypes. New mechanism `player-piano`, started from the library's verified `piano` |
| **The same film, on press, from the home page** | XRay in a sheet | The home page's 1909 roll world: one text link, "See inside a player piano", opens it in a sheet over the roll | The roll world is a player-piano roll; the link pays it off for the curious | **Allowed only after the hero's open items close**, and only on press: no byte of the film loads before the press, so R8 and the first screens are unchanged. Its first placement is verified by the layout audit, the regression list and the 5-second test (no hero-only jury) |
| **The phonograph, seen through**: an acoustic phonograph (cylinder or disc, before 1910) playing; the horn, diaphragm, stylus in the groove and the governor drawn moving | XRay, `split` or `through`, light | **Listen chapter 0** (how to listen), in the scene on listening to old recordings | It explains, with a sound, why century-old records sound the way they do (no microphone, the horn's narrow band, surface noise), which is what the reader must allow for in every later chapter | Hero lane prototypes. New mechanism `phonograph` (the library has none) |
| **How an acoustic record was made**: players crowded at the horn, the diaphragm, the cutting stylus in wax, the master, the pressing, the record played back | LiveFigure, era paper | **Listen chapter 12** (the blues and the first jazz age), beside the first jazz records of 1917 | The 1917 records were made this way, and it shaped what was played (loud instruments near the horn, about three minutes a side) | Hero lane prototypes. Every claim sourced, and fact-checked before it ships |
| **How the model learned**: the corpus (pieces before 31 December 1909), the tokens, training, sampling, and the line it cannot see past | LiveFigure, night | **The Experiment landing**, as the screen after the first one (the first screen keeps "Hear what the model wrote", spec 3.1) | It answers the 5-second critics' standing question, "what is the model?", by letting the reader run it | Hero lane prototypes. Every number from the model lane's files (below) |
| *Option:* the disc music box | XRay, library mechanism `musicbox` (verified) | A later parlour-era chapter (7 or 8), if the course asks | A real 1880s–1890s home machine; the mechanism already exists | Not planned this round |

**Not used:** on Explore (the sky is already the figure); as narrated films (the site has no voice-over; the living
diagram's film form is for trailers, not pages); in the home page's first screens.

### 12.2 House style, where showtime's defaults differ

| showtime default | On this site |
|---|---|
| The `dark` radiograph and the `light` blueprint themes | Listen: the chapter's **era paper and era ink** (the light theme, re-tokened from `tokens.css`). Experiment: the **night ground with star ink**. Never the accent blue |
| The piano mechanism writes a struck note **red** | Ink deepening with a 6% paper lift, as every aid (10.1). **Vermilion appears only in the model's figure, and only on what the model made** (its samples), as on every page |
| showtime's own faces | The site's faces from `design/fonts/`: labels and the receipt in Plex Mono at 12 px or more, notes in Newsreader |
| The figure's glows and moving tokens at rest | Hairline strokes, no gradients, no glows, no drop shadows. The board is **still at rest**; flows move only while a step the reader started is running, and then settle |
| The live figure's idle tour (it plays when untouched and returns after 20 s) | **Off.** It would loop visibly (10.1). In its place, one line above the figure says what to try ("Press a step to run it"), and "Step 1 of N ›" is a 44 px control |
| The X-ray page's own play control and volume | The site's sound control rules (section 11) and the clock rule, below |

### 12.3 One clock and the sound control

- **Preferred: the drawing runs on our clock.** showtime draws each frame as a function of time (`xray.js` and the mechanism, driven by the scrub time). The `sm-xray` module plays the clip in our own `<video>` through `clockFor(video)` and calls the drawing with the clock's time. So the page-wide level, mute, M, the 0.5 s fade in and 0.15 s fade out all apply, and a section 10 aid (a Strip with the written-out notes, FormBlocks) can share the same clock.
- **Allowed: the live page framed** (`<iframe src="…-live.html#embed">`, or `<showtime-xray>` with `embed.js`), only with a bridge in the embedded page: it obeys the host's `postMessage` of `{volume, muted}` and `pause`, fades as section 11 says, and reports `{playing, t}` back. Without the bridge it does not ship.
- **One sound at a time.** Starting an X-ray pauses any other player on the page, and the reverse.
- **Sound starts only from a press.** Nothing autoplays; the poster shows until the press.
- The live figure makes no sound unless a step plays a recording; if one does, the same rules apply.

### 12.4 The components

| Aid (module) | Purpose (teaching move) | States | Motion, and its reduced-motion still | Phone | Owner |
|---|---|---|---|---|---|
| **XRay** (`sm-xray`): a filmed machine, its inside drawn on its own events, with a receipt | See the mechanism make the sound (10, 17; "pay for every claim with a sound", 9) | poster (a still with the inside drawn, the target line above, one 44 px Play) · playing (the inside moves on each event, the 2 px light on the notes strip) · paused (the frame held; the pads under the picture play the next event of their kind) · ended (the receipt line and the credit, the parts list as seek links) | The inside moves only on the clip's measured events. **Still:** the frame at the current time with the inside drawn, and the parts list with what each part does; the film plays only on press, scrubbing works | The `split` layout puts the clip on top and the drawing under it; the parts list under the timeline carries the labels (a 16:9 picture at 390 px is too small to read them). Pads and Play at least 44 px; dragging the picture scrubs, inside the aid only | **hero lane** makes the films and mechanisms with showtime (the director's assignment); **studio** builds `sm-xray`; the course places it |
| **LiveFigure** (`sm-livefig`): an isometric figure of a process, run step by step | Show a process in the order that explains it, then let the reader run it (20, 12, 2) | rest (the board built and still, the "what to try" line above) · step running (the step's parts lit, its flow moving once, its readouts answering) · hovered or focused part (the part and its own links lit, a card says what it is) · knob turned (the step re-runs; the numbers answer) | Parts arrive in the order that explains them on first view, once, when the figure enters the viewport; after that only a step the reader runs moves anything. **Still:** the built board with the current step's state, no travel; steps, knobs and hover still work (showtime's reduced-motion mode already does this) | showtime's phone layout: the words leave the drawing for a panel under it. Steps are 44 px buttons (phones have no keys); no sideways scroll; text 12 px or more | **hero lane** makes the scene with showtime; **studio** builds the `sm-livefig` wrapper (theme, the tour off, the bridge); the course or the Experiment page places it |

Keys follow 10.1: Space plays and pauses an X-ray; the arrows step events (X-ray) or steps (figure); Escape closes a sheet.

### 12.4a Rulings on the studio's first build (studio 0755f24, 2026-11-24)

- **Steps that settle without moving.** showtime has no mode where the board rests and a step's flow runs once. The studio mounts the figure in showtime's reduced mode, so a step shows its settled state. **Accepted for the first release**: it meets "still at rest" and "no tour". The step's one-time flow comes back when showtime gains an option for it (a step runs once, then settles; no idle tour). That is a request to showtime upstream (the owner's project, through the director), not a fork here.
- **One events strip, not two.** The film's own canvas strip, with its caret, stays: it is part of the verified film. The host draws no second events strip. A host Strip appears only when it adds something the film lacks, such as written-out notes on the 2 px light.
- **Canvas labels** that scale to about 12 px at 390 px meet the phone minimum. The parts list under the film carries the labels on the phone. Listen uses 16:9 films; 9:16 is not placed in a desktop column.

### 12.5 Honesty and sources (non-negotiable)

- **Footage.** Real, open licence (CC0, CC BY or CC BY-SA, or public domain), with the credit under the film. The machine is a pre-1910 model, and the music it plays was published before 31 December 1909, named and dated under the film.
- **The receipt.** `showtime xray verify` must report every event on its frame and the audio within 20 ms. Its line is shown under the film, in Plex Mono, as showtime prints it. A film without a passing receipt does not ship.
- **Say what is drawn.** The inside is a generic mechanism of that kind of machine, not this unit, and the aid says so in one line under the film, as showtime's own film does. Which key or note sounded is shown only with evidence (the roll, the notes read from the sound); otherwise "a note".
- **Every claim in a figure has a source**, listed under it; otherwise the figure says "Illustrative sample". The acoustic-record figure goes through the `fact-checker` agent before it ships.
- **The model's figure uses only real numbers from the model lane's files** (corpus counts, the token count, the training curve, the samples), read by the scene from data, never typed into words. Its words go through the `leakage-auditor` agent and the `fact-checker`, as any claim about the experiment.
- **Phase one only, a standing rule (director, 2026-11-24).** The model's figure shows only phase-one numbers, curves and samples, taken from final reports and committed files. It shows no v2 or Experiment C numbers, curves, samples or ladder metrics until their reports are final. It may show the v2 and Experiment C designs (sizes, cutoffs, what is frozen), labelled "running · results when final".
- **No local paths or private names** in a shipped page: showtime's live pages carry the job's `xray` block (source file names, sha256, the prompt and commands). Strip `made.prompt` and the commands, or set them to the public placeholders, before export; the "make your own" line is removed on our pages.
- **Weight.** An X-ray's clip is at most 4 MB (trim it to the part that matters; re-encode for the web), the poster at most 150 KB, and nothing loads before the press or, for a figure, before it nears the viewport. The figure page makes no network request (showtime's policy already blocks them).

### 12.6 Gate (as any aid, plus showtime's own checks)

Each piece is gated when its first placement lands, on a build from its commit:
1. **showtime's checks, recorded in the sheet:** the X-ray's `xray verify` receipt; the figure's `showtime check` clean (no `figure_text_cut`, `figure_text_overlap`, `figure_link`, `figure_story` contradictions, NaN readouts, sideways scroll or phone text under 12 px).
2. **The layout audit** at the five sizes, with the aid in each state (poster, playing, paused, ended; rest, a step, hover), and the human read.
3. **Sound conformance:** the level and mute follow the bar's control; fades of 0.5 s in and 0.15 s out are measured; starting it pauses other players; nothing sounds before a press.
4. **Reduced motion:** the still is shown, nothing travels, and input still works.
5. **Chapter-check** counts it: an XRay is an aid, and an interactive only when its pads are on; a LiveFigure is an aid and an interactive. Its height counts toward the 1,800 px rule.
6. **Weight and network:** no request before the press, the clip within budget, no request to another host, ever.
7. **The honesty list (12.5)**, item by item, with the credit, the receipt and the "generic mechanism" line seen on screen.
8. **The jury:** the full-scroll Listen jury (and its Engagement score) sees the chapter with the piece in place; the home sheet goes through the audit, the regression list and the 5-second test only, by the director's ruling.

The prototypes the hero lane sends first are gated on items 1, 2, 4, 6 and 7 as standalone pages, before anyone embeds them.

## Change log

- 2026-11-24, spec 2 (director): the strongest ideas from the project's private notes on how teachers explain, rewritten as our own. Explore gets a form fingerprint per piece, lean-in sampling marks and decade rings. Experiment gets notation, data and sound side by side, with one colour per voice lit at the now-line. Listen gets degree and chord overlays, "tap when you hear it", and real incipits along the index line. The shared mark keeps its vermilion double bar on every page, Explore included: it is the site's mark, not the model's ink.
- 2026-11-24, spec 3: must-fix decisions from the v2 gate (§9): viewport-fitted landings, minimum measures, the chapter card split around the bar, no "in preparation" labels, at most four lean-in notes, a first-screen action on Experiment.
- 2026-11-24, spec 3.1: the owner ruled all ten phase-one samples public, each labelled "research output · one of ten · not picked for quality". Experiment screen 4 shows all ten with a step control and the side-by-side, and its first-screen action is "Hear what the model wrote".
- 2026-11-24, spec 3.2 (the Listen build gate, `critique/2026-11-24-listen-50137f4.md`): no chapter card crosses the bar (replaces the spec 3 split, which read as broken). Adds a first-screen way in, a one-line explanation at the bar, openers that fit their content, the timeline rules, Plex Mono bar numbers and the token-file provenance.
- 2026-11-24, spec 3.3 (the Explore build gate, `critique/2026-11-24-explore-fcc7a1c.md`): one line naming the experiment on every inner landing; opaque panels over the sky; the open piece always marked; 44 px tap targets, with touch never swallowing taps on controls.
- 2026-11-24, spec 3.4 (the owner, via the director): the Listen visual-aid kit (section 10). Seven data-driven aids on one clock in the house style: Strip, FormBlocks, the new Timeline, ABToggle, Ensemble, SpotIt and the new Hotspots, with states, motion, reduced-motion stills, phone behaviour, 44 px targets and owners, plus a cadence per chapter. Section 11: the page-wide sound control (placement, look, muted state, phone, saved level, M, first play at 0.7, fades). Amended the same day to the director's rulings: fades of 0.5 s in (start, cue jump, seek) and 0.15 s out; at least 3 interactives per chapter.
- 2026-11-24, spec 3.5 (the owner, via the director): section 12, showtime X-ray films and live figures as two new aid kinds (`sm-xray`, `sm-livefig`), at most one per chapter or page. Placed: the player piano seen through in chapter 11 (and on press from the home roll world, after the hero's open items close), the phonograph seen through in chapter 0, how an acoustic record was made in chapter 12, how the model learned on the Experiment landing. House style over showtime's defaults (era paper and ink or night, no red notes, the idle tour off, a still board at rest), one clock and the sound control (our clock drives the drawing; a framed page only with a bridge), honesty (open footage, the receipt shown, "generic mechanism" said, sourced figures, real model numbers), weight, and an eight-item gate.
- 2026-11-24, spec 3.5 amended (director): §12.5 adds the standing rule that the model's figure uses only phase-one numbers from final reports and committed files. v2 and Experiment C appear only as designs, marked "running · results when final".
- 2026-11-24, spec 3.6 (the course lane's phone reader pass on chapter 0): the bar's line in plain words (it names the experiment before saying "the model"), and Listen on the phone: at most 5 cover events then a link to Turning points, a one-line scene bar of whole 44 px chips that hides on scroll down, sidenotes collapsed per paragraph (citations link to Sources), and the staff rule labelled with the span, not a control.
- 2026-11-24, spec 3.7 (the chapter 0 gate, `critique/2026-11-24-listen-ch0-e0d7e00.md`): a staff plate opens each scene (the lead aid full-bleed, the scene title set on the cover's staff lines), the page ends on music with Sources, the glossary and credits folded, the 1,800 px rule runs to Sources, horizontal timelines are packed (capped gaps, marked breaks, four viewports at most, a list on the phone), cover captions in three left-ranged lines, and the text minimums hold inside cards and aids.
- 2026-11-24, spec 3.8 (the director's look at chapter 0's plates: "grey on grey ... wireframes"): chapter pages carry their era (`data-era` on `body`; the whole ground is era paper with its texture, text in era ink). Chapter 0 gets era 0, a 19th-century book page in umber (`tokens.css`), and its plates may carry their example's era. §10.1 Material is amended: structure lines at 40–60% of the ink, fills on `--era-paper-2`, the live element in the era's accent (the bible's house colours), scores still colourless, aid boxes on textured era paper.
- 2026-11-24, spec 3.9 (the studio 2f90c9e gate): on Explore, one mono size, plain-word credits, a one-row filter dock, labelled century outlines, the card clear of the tabs, and touch that works; on Experiment, the right of the line filled with the model's phase-one notes as the reader scrolls, a first excerpt that reads as music, and 15 px rail notes; the band explorer in the era palette.
- 2026-11-24, spec 3.9 amended (§12.4a): rulings on the studio's showtime modules (0755f24). Steps that settle without moving are accepted until showtime has a run-once option, which goes upstream. One events strip, the film's own. 16:9 on Listen.
- 2026-11-24, spec 3.10 (the chapter 0 gate at 08b6970): a lone neighbour full width; strips and card rows on the grid; plate lines off the rail; resting notes at 60% ink or more; links in era ink; a plain-word count line; plates as the page's peaks.
- 2026-11-25, spec 3.11 (the 6eba14f gate): Before and Next in one full-width row; plate number and title with no background box; plate aids drawn at rest; the cover's motif in every plate; one marker per fold; the cover caption clear of the title on the phone.
- 2026-11-25, spec 3.12 (the studio 55f2bf1 gate): on Experiment, the roll from the first screen, 15 px rail notes, styled sample chips, the rules band across both columns, and a full-bleed side-by-side; on Explore, collision-free notes, one card title face, a designed seam, a filled list view, and dates explained.
- 2026-11-25, spec 3.13 (the 8878973 gate): scenes as spreads with a sticky figure column on the right; composed card rows; labels apart; honest legends with no blue; the rail follows the reader.

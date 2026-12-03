# QA gate baseline: the home page, hero 039ca07 (2026-11-25)

**What was checked.** The current home page: the hero lane's `site/hero/dist` (built 2026-11-24 22:18; commit 039ca07
at 22:20, with no tracked changes since). The hero lane's five caption fixes are not in it, and this is the baseline
before them. The gate is `critique/QA.md`.

**Coverage.** 156 captures in `design/out/_audit/qa-home/states/`:
- at 1440 × 900: 45 scroll stops (every half viewport over 20,549 px) plus 32 planned states;
- at 390 × 844: 47 scroll stops plus 32 planned states.

The planned states are the top, the 16 piece years, 1827 in modern notation, samples 1 to 10, the sky, the doors, the
piece list and its end.

The other three parts of the gate:
- **Bug hunt:** 8 fresh hunters, 20 captures each.
- **LINE audit:** the 16 piece years at five sizes.
- **Interaction sweep:** see "Interaction sweep" below.

**Verification.** I checked every class below in its captures; the verified examples are marked **V**. Hunter-only
instances of a verified class are listed under the class without a separate check. Unverified classes are marked "not
yet verified".

## Blockers

| # | Defect | Where | Evidence |
|---|---|---|---|
| B1 | **The model's samples render blank or unreadable.** 6 of 10 are blank or near-blank after a 5 s wait: samples 1, 2, 4, 7, 8 and 9 (a faint miniature at the left, blank paper elsewhere). Sample 6 is mostly blank. Sample 10 shows "This sample could not be read as music." Only samples 3 and 5 draw their notes. The owner saw two; it is at least six, plus one error | 1440 and 390, the "What the model wrote" state, stepped with Next | **V**: my own run at a 5 s wait (`$TMPDIR/samp-*.png`), and three hunters independently (`states/1440/sample-03,04,05,07,08,10`, `states/390/sample-04…10`) |
| B2 | **The sticky header goes cream on cream** over the doors and the piece list. The brand, tagline, Listen / Explore / Experiment and the sound control are nearly invisible, and page content ghosts through behind them | 1440 stop-039 to stop-044, `doors`, `pieces`, `pieces-end`; 390 stop-036 to stop-046 (the measured contrast is about 1.05:1) | **V** (`states/1440/stop-040.jpg`, top 90 px) |
| B3 | **A caption runs into the fixed timeline.** "…click an open one to hear its opening." is crossed by the timeline's baseline, and the labels 1591 and 1611 print over it | 1440 stop-033 (the sky's caption) | **V** |
| B4 | **Phone: the ribbon's "1591" and "1611" labels print on top of each other** ("15911611") | 390 stop-002, at-1611 | **V** |

## Major

| # | Defect | Where | Evidence |
|---|---|---|---|
| M1 | **Piece captions struck through by the score frame's top border or the blue band line** (the owner's finding). The year and the caption are crossed | at-1778, 1791, 1827 (and modern-1827), 1849, 1867, 1875 and 1896, at every desktop size; the year at 390 | **V**: LINE flags "through" at every size; crops checked for 1778, 1827, 1867 |
| M2 | **1591's technique note sits on a rule** ("Printed from movable type…"), and the clef's top touches it | at-1591, stop-001/002 | **V** (LINE, crop) |
| M3 | **1899:** the header question straddles the green band's torn edge (half on paper, half on green). "MUSIC BY" is clipped to "USIC BY" by the panel's edge. The caption "1899 Scott Joplin · Maple Leaf Rag" is dark green on green. "Sold as sheet music…" runs over the roll's black bars | at-1899 | **V** (LINE, crop) |
| M4 | **The 1909 marker bar touches or crosses its label.** At 1440 it touches the last "9" of "1909". On the phone it crosses the "1" of "after 1909", and at 1899 and 1909 it crosses the slider's own year label | every state with the ribbon | **V** (crop) |
| M5 | **"Read in modern notation" changes nothing at 1827:** the pixel difference is only in the checkbox and sound area (x 1143 to 1393) | modern-1827 | **V** (pixel diff) |
| M6 | **The sample band's label leaves the band:** "After 1909 · What the model wrote · research output" moves onto the green panel, red on green, crossed by the divider lines, touching the metadata lines | 1440 sample-02 to sample-10 | hunter, not yet verified |
| M7 | **The roll's gold rod covers text:** the clefs, the start of "After 1909", and the first letters of sample 10's message ("his", "s", "unts") | 1440 sample-02, sample-06; 390 stop-023/024 | hunter, not yet verified |
| M8 | **The map draws over the header** at the sky's scroll stops, with points through "Explore" and "Experiment" | 1440 stop-036; 390 stop-027/033 | hunter, not yet verified |
| M9 | **Transition frames hold two pages at once** when the reader stops mid-scroll. The old green page shows on the left and the navy on the right, with red lines through the header, and the year block or sample card is missing | 1440 stop-026, stop-027; 390 stop-026, stop-023 | **V** (stop-026 crop: the year block is missing) |
| M10 | **Score fragments past the final barline:** half-drawn glyphs and staff ends at the right edge | top, at-1627, stop-000, stop-004 | hunter, not yet verified |
| M11 | **Phone plates shrink or empty:** the strip is almost empty except stub staves at the left | 390 stop-008, stop-011, stop-012, at-1591 | hunter, not yet verified |
| M12 | **The 1867 caption's first letters overlap the key signature,** and a clef top cuts "Anonymous" | at-1867, stop-017/018 | hunter, not yet verified |
| M13 | **The 1867 source credit is repeated** (in the composer line and in the mono line), and "CC BY-SA 2.0+" is split across lines | piece list, at-1867 | hunter, not yet verified |
| M14 | **The Experiment card's red staff drawing is cut** at its right edge | doors (1440 and 390) | hunter, not yet verified |
| M15 | **The "1697" ribbon label disappears** under the panel band in the sample states | 1440 sample-01, sample-09 | hunter, not yet verified |
| M16 | **The header tagline is nearly invisible** on navy in the sample states | 1440 sample-01, sample-09 | hunter, not yet verified |

## Minor (listed; the hero lane decides)

- **The sound button's pulse ring crosses "Turn the sound on".** This is an animation frame, so whether it shows depends
  on when the capture lands.
- **Star particles sit on text:** "SAMPLES", "sound", and the ribbon's years.
- **Staves holding only rests**, which may be the real music:
  - 1611, 1627, 1791 and 1827 (staves 3 and 5), and 1896;
  - a string quartet drawn on six staves (1791).
- **Uninked plates** ahead of the light are hard to read (1656, 1668, 1697, 1750). The caption explains this.
- **Clefs and signatures fade at the left edge** (1849, 1875, 1896).
- **"G major. K. 387" in the title** is the display face's comma, which reads as a period.
- **No current-year label under the slider** at 1849 to 1896 on the phone.

## Automated checks

- **LINE**, at 16 years × 5 sizes: "through" flags on 11 of 16 years, which are M1 to M4. "Within 3 px" flags on the
  ribbon's year labels: the ribbon line runs about 2 px above them.
- **Note pixels:** one EMPTY, the sky canvas strip on the doors screen. That is not a music strip, so it is not a
  defect. **The check did not catch B1**, because the sample's notes are drawn inside the full-screen WebGL canvas. I
  measured the whole canvas, not the band. The fix: measure each sample band's own rectangle, passed as a region in the
  plan. B1 was found by the stepping run and the hunters.

## Interaction sweep

`out/_audit/qa-home/interact/`, 293 interactions over 6 states at each width (top, 1827, sample 1, the sky, the doors,
the piece list).

- **Every button answered:** 225 of 225, with a DOM change, a scroll or sound. 12 controls made sound above −60 dBFS:
  the sound control in its three wordings and the four piece openings.
- **56 links failed with 404.** These are the nav, the doors and "hear all ten…". This is a harness artifact: the test
  server served the home build alone, so the Listen, Explore and Experiment pages were not there. It is not a defect of
  the page. The next gate serves the assembled pages.
- **"Hear all ten and how they compare"** was reported as covered in 4 states (at 729, 10 on the desktop, under the
  header). Not yet verified.
- **Sky stars: not tested on this build.** The sweep found 0 stars to click. My search used the `#gl` canvas's
  rectangle, which in the sky state is 58 × 36 px, so it searched a tiny box. The fix: search the whole viewport, and
  keep out only real text and control boxes. A sound-on sky state is added. The owner's "most sky stars silent" is
  therefore checked on f22fbf6, which also reworks sky playback.
- **Build caveat:** the hero's live `dist/`, which this server read, was rebuilt at about 02:04 (21eed3d) and 02:29
  (f22fbf6). The sweep ended at 02:05, so its last states may come from 21eed3d. The 156 captures above (01:17) are all
  039ca07. From now on every QA run serves its own `git archive` build on its own port, per the hero lane's rule.

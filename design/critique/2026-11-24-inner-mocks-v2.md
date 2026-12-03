# Gate: inner-section mocks v2, with the four new checks (2026-11-24)

**What was judged.** The v2 mocks in `design/out/inner/` (commit 287caea, after the audit fixes), built to
`INNER-SECTIONS.md` spec 2, which adds the teaching-study ideas:
- **Listen:** real incipits on the index, plus degree and tap overlays in the chapter player;
- **Explore:** the form fingerprint, lean-in marks and decade rings;
- **Experiment:** Solace and the model side by side, with voices lit at the now-line.

All four checks of `REGRESSION.md` ran, plus the jury.

## 1. Jury (stills, 3 fresh critics)

Same method as v1:
- the symmetric mask;
- four first screens of ours against frames 01, 04, 07 and 10 of each reference;
- seed 20261124+31;
- key in `$TMPDIR/gate-inner2-key.json`, scores in `gate-inner2-scores.json`.

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.20 | 7.70 | 7.97 | 6.33 | 7.82 |
| **Ours (v2)** | **7.57** | 7.13 | **8.13** | 8.43 | **7.64** (second) |
| Lando Norris | 8.03 | 6.77 | 7.93 | 6.50 | 7.48 |
| Tracing Art | 7.03 | 7.43 | 6.70 | 7.77 | 7.16 |
| Why Zero | 6.43 | 5.33 | 7.43 | 2.83 | 5.94 |

- Reference medians: design 7.53, creativity 7.68.
- **Gaps:** design **+0.03**, creativity **+0.45**. Jury verdict: **PASS, by a hair.**
- Our design held from v1 (7.60 to 7.57); the reference median moved with the panel (7.30 to 7.53).
- All three critics recognised ours this round, from the subject and the data. Two of them said so as a possible
  bias.

## 2. The 5-second test (3 critics, one look per screen; keys in `five-second.md`)

| Screen | Critics with all three right | Verdict | Note |
|---|---|---|---|
| Listen, index | 3 of 3 | PASS | |
| Listen, chapter 11 | 3 of 3 | PASS | Two said nothing on the first screen says the roll plays |
| Explore, atlas | 3 of 3 | PASS | "Dense; I'd skip the small text" (one) |
| Experiment, landing | 3 of 3 | **PASS, weakly** | All three answered "scroll down" but said they "can't tell how to proceed": the first screen offers no action |

## 3. Layout audit

- **Automated** (`layout-audit.mjs`, five sizes): clean after the fixes. Two exceptions:
  - the deliberate tight leading of the chapter title;
  - EDGE flags where a page scrolls on.
- **Human-style read** (one critic, 30 screens) found what the script cannot see. Worst first:
  1. **Listen index at 1920 and 2560:** the chapter 11 intro is squeezed into a 70 to 120 px column, one word per
     line. Its count line collides with the staff divider.
  2. **Chapter title** "FROM RAGTIME / TO JAZZ" reads as two lines crashing at every size, and three lines stacked
     on the phone. At 1920 and 2560 the last E of RAGTIME is clipped.
  3. **Explore rings on the phone:** the ring never appears, and the lower half of the screen is blank.
  4. **Explore at 1280 × 720:** the sky is a fixed 900 px, so the search, the count, the survey line and the facets
     are all below the fold.
  5. **Listen index on the phone:** the tiles bleed past the right edge.
  6. **Explore at 1920 and 2560:** stars and the rags note sit on the intro paragraph.
  7. **Experiment on the phone and at 1280:** the dot field's caption is gone or below the fold.
  8. **Chapter roll at 1920 and 2560:** the playhead light runs through the "31 December 1909" label.
  9. Further cramped, cut-off and unexplained items:
     - the rings' labels run into the timeline brackets;
     - the phone's scene tabs show bare numbers;
     - "CHAPTERS 11" reads as a count;
     - "252 of 15,044" has no label;
     - a dead band under the footer at 2560.

## 4. Feature checklist (for the builds; the mocks are stills)

| Id | What each build must do | Section |
|---|---|---|
| L1 | "Hear the opening" plays each world's opening; the chapter player plays, with Degrees and Tap working | Listen |
| L2 | Scene rail and in-page anchors work; deep link to a scene | Listen |
| E1 | **Stars play on hover and click** (the home page's R1, here too) | Explore |
| E2 | "Can be heard" facet on by default; ● or ○ per list row; playable rows first within a year | Explore |
| E3 | The drawer opens from a star or a row; Play, "Show on the map", "Open in the showcase" work | Explore |
| E4 | Survey-line handles and typed years filter; the count updates | Explore |
| X1 | The sample plays; Solace plays; the side-by-side playheads move together | Experiment |
| X2 | Step through the model's samples, once more are public (the home page's R6) | Experiment |
| All | The doors morph in from the home page (R2), and the usability tasks pass through the real doors | All |

## Verdict

- **The design direction passes.** The jury clears both medians, and all four 5-second tests pass.
- **These mocks are not shippable as drawn.** The human read lists cramped and cut-off states at 1280, 1920, 2560
  and the phone.
- The fixes are decided in spec 3 (`INNER-SECTIONS.md` §9) and handed to the builders as must-fix items. **Each built
  section is gated by all four checks plus the jury before it reaches the owner.**

## The jury's faults (two or three critics each)

1. **Index:** the vermilion cutoff line slices the chapter 11 card's title ("FROM RAGTIME | TO JAZZ"), and the
   card overlaps the 1880 tile. That was the device v1's critics praised; v2's read it as a collision. Spec 3: the card
   is set as two plates with a 16 px gap for the bar.
2. **Index:** four or five "chapter in preparation" dead ends, still, in spite of "Hear the opening". Spec 3: no
   "chapter in preparation" label. Unbuilt worlds show as eras of the line with their opening only.
3. **Explore:** too many small mono labels on the star field. Spec 3: at most four lean-in notes, one mono size,
   and the legend in Newsreader.
4. **Experiment:** no visible next action on the first screen. Spec 3: "Hear what it wrote so far ↓" in the empty
   night right of the bar.

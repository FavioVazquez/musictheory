# Independent jury gate: full scroll and matched coverage, hero 118d835 (2026-11-24)

Same set-up as `2026-11-24-hero-8fcda33-fullscroll-matched.md`:
- built via `git archive 118d835`;
- line data from the hero worktree, generated at 14:33, before the 14:52 commit; tools unchanged since 8fcda33;
- materials from the design packs (5a59d1a);
- hardware GL with PNG capture, the same DOM mask and the same 4 references;
- 3 fresh critics per set, each in its own scratch folder (`$TMPDIR/jurors/<id>/`), so the shared-folder issue from the last round is closed.

| Set | Seed | Key (local) | Letters |
|---|---|---|---|
| F4, full scroll | 20261124+23 | `$TMPDIR/gate-seqF4-key.json` | A Lando, B ours, C Tracing Art, D Oryzo, E Why Zero |
| M4, matched coverage | 20261124+24 | `$TMPDIR/gate-seqM4-key.json` | A Tracing Art, B Oryzo, C Why Zero, D ours, E Lando |

## Scores (mean of 3 critics per set)

**F4, full scroll:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| **Ours** | **7.37** | 7.33 | **8.50** | 8.50 | **7.70** (first) |
| Lando Norris | 7.93 | 7.17 | 7.50 | 7.17 | 7.54 |
| Oryzo | 7.93 | 7.00 | 7.53 | 6.33 | 7.41 |
| Tracing Art | 7.10 | 7.10 | 6.83 | 8.00 | 7.14 |
| Why Zero | 6.33 | 4.50 | 7.00 | 3.67 | 5.65 |

Reference medians: design 7.52, creativity 7.25. All three critics ranked ours first; on design alone ours is fourth (one critic, F4-2, said so).

**M4, matched coverage:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.20 | 7.27 | 7.83 | 7.00 | 7.73 |
| **Ours** | **7.30** | 7.37 | **8.03** | 8.00 | **7.54** (second) |
| Lando Norris | 7.87 | 6.93 | 7.70 | 6.83 | 7.45 |
| Tracing Art | 7.10 | 7.00 | 7.17 | 8.17 | 7.19 |
| Why Zero | 6.10 | 4.00 | 7.00 | 3.33 | 5.37 |

Reference medians: design 7.48, creativity 7.43. Critics' design for ours: 7.4, 7.3, 7.2.

## Verdict: FAIL, within noise

The binding set is the matched one.

| Set | Design vs median | Creativity vs median | Rank (weighted) |
|---|---|---|---|
| F4, full | 7.37 (**−0.15**) | 8.50 (+1.25) | **first** |
| **M4, matched** | **7.30 (−0.18)** | 8.03 (+0.60) | **second** (was third) |

**Trend on the matched set:**

| Build | Design gap | Weighted rank |
|---|---|---|
| 0d47f25 | −0.72 | fourth |
| c1f1b89 | −0.38 | third |
| 8fcda33 | −0.15 | third |
| **118d835** | **−0.18** | **second** |

- The design gap has stopped closing: −0.15 then −0.18 is the same number inside the 3-critic noise (about ±0.4).
- On weighted total the opening now beats Lando over the same 3,100 px and trails only Oryzo.
- The rule is design at or above the median, so this is not a pass, and the usability tasks were not run.

## What 118d835 fixed (no critic named these again)

- Year and title out of step: not named by any matched critic.
- The model's strip after the bar: no critic called it empty.
- The 1750 divider over its label: not named.
- Page jitter between frames: not named.

## Faults in the opening (matched; two or three critics each)

1. **Piece changes still show three plates at once** (all three critics). The outgoing piece lingers at the left as clipped staves without clefs. The incoming plate ghosts in at the right. A boxed plate and an unboxed one share the screen (D02 to D05, D08 to D10). Example, `matched-09` (1656): the "O Dulcissime" plate sits in a grey box, the previous piece's clipped staves are on the left, and the next plate is a faint boxed ghost on the right. Critics' words: "a clean swap with one consistent frame", "no clipped neighbouring plates at the edges". The swap rule covers this: **one plate on screen at a time.** Neighbours stay off-screen, or show as plain paper.
2. **Titles caught mid-fade at low contrast** (D03, D12; all three). In `matched-03` "ASCENDIT DEUS IN IUBILATIONE" is a pale grey ghost. **The title is either fully set or absent:** no frame should hold a half-faded title.
3. **The piece label sits on the top staff line** (`matched-09`: the label block at y≈240 to 297 covers the first staff of the boxed plate). Clear it above the plate.
4. **The pace is still slow** (two critics). 3,100 px reaches 1668, and each piece costs two or three in-between frames.
5. One critic each:
   - title styles alternate between spaced capitals (REGNUM MUNDI) and mixed case (O Dulcissime), and D09 has none;
   - the soft vertical light bar crosses the staves in nearly every frame;
   - the band between the score and the year sits empty;
   - the "piece by piece" hint is very small.

## Faults in the full scroll (two or three critics each)

- **The left 40% of 1591 is empty** (B01, all three). The matched critics did not name it, so the centring works on the scroll; the `#at=1591` deep-link state still shows the old layout. Check that the deep link lands on the centred state.
- **The 1668 plate is faint or mid-swap** (B03, all three).
- **The 1778 title is clipped or half-faded** ("\ Favorite Glee", B04; two critics).
- **The lower half is empty** in 1867 (B06) and on the map (B11) (two critics each).
- One critic each:
  - two plates are stacked with a muddy brown halo in 1827 (B05);
  - the ribbon's tick labels change between frames at the same positions (1778/1791, 1867/1875, 1896/1909);
  - the year still reads 1909 while the model's piece is on the right in the bar state (B08).

## Method note: our mask covers content, the references' does not

The DOM mask on ours greys out `.what>span` (the piece's title, composer and date by the year) and `.sys-label` (the label on each plate). Neither of these identifies the site: they name 17th-century composers. The references' masks cover only their brand and nav, and their content text (Kalf, 1669, "isn't just a coaster") stays legible. So every frame of ours carries two to four grey bars in the composition. In `matched-09` one of them lies across a staff. Meanwhile the question at the top, the one line that does identify us, stays unmasked, and at least four of six critics recognised ours from it.

This biases design against us, by an amount I cannot measure from this round. **Proposal for the director:** from the next round, mask ours as the references are masked (brand and the three door labels only), leave the piece labels legible, and keep the rest of the method unchanged. I have not applied it. The 118d835 result above stands as measured under the existing method.

## Blinding

All six critics recognised two or more references from text on screen. At least four of six named ours from the question in the top line, the known limit the director ruled errs strict.

## Usability tasks (to run once a matched set passes)

The homepage build cannot carry all three tasks:
- **Why ragtime mattered:** no ragtime text on the homepage ("ragtime" occurs only in a code comment in `eras.js`).
- **Find and hear an 1880s piece:** the line has no piece from the 1880s (it goes from 1875 to 1896).
- The doors link to `./listen/`, `./explore/` and `./experiment/`, and none of them is in `dist/`.

Only task 3 (see what the model made and how it compares) can be tested on the homepage: the after-world plus the map. Tasks 1 and 2 need the Listen and Explore pages from the other lanes.

## Next

1. One plate on screen at a time, with no clipped or ghosted neighbours.
2. No half-faded titles.
3. Labels clear of the staves.
4. The 1591 deep-link state centred.
5. Fill the empty lower halves at 1867 and on the map.

Re-gate with both sets. The pass counts on the matched set. Masking as the director decides.

## Ruling on the mask (director, 2026-11-24, after this round)

Yes: from the next round our frames are masked the way the references are. The mask covers brand, nav and door
links, plus the top-line question, our identifying line as a logo is theirs. Piece titles, composers, dates and
plate labels stay legible on both sides. Reason: asymmetric masking penalised our composition and missed our
identifying line. Everything else is unchanged, so rounds stay comparable except for this one stated change. The
mask now lives in `design/critique/gate-mask.css`. The 118d835 scores above were measured under the old mask.

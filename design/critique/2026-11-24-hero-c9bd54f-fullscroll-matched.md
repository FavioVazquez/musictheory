# Independent jury gate: full scroll and matched coverage, hero c9bd54f (2026-11-24)

## Method

Unchanged from `2026-11-24-hero-04316bf-fullscroll-matched.md`:
- the symmetric mask in `design/critique/gate-mask.css`;
- the same 4 references;
- hardware GL with PNG capture;
- 3 fresh critics per set, each with its own scratch folder.

Build: `git archive c9bd54f`. Head 7d8d681 adds only the sequence record. The line data and its tools are unchanged since 04316bf. During capture another process on the GPU held 20.6 GB at 100%, and the frames show no capture faults.

| Set | Seed | Key (local) | Letters |
|---|---|---|---|
| F6, full scroll | 20261124+28 | `$TMPDIR/gate-seqF6-key.json` | A Oryzo, B ours, C Lando, D Tracing Art, E Why Zero |
| M6, matched coverage | 20261124+29 | `$TMPDIR/gate-seqM6-key.json` | A ours, B Why Zero, C Tracing Art, D Oryzo, E Lando |

Raw scores are in `$TMPDIR/gate6-scores.json`.

Blinding: no matched critic recognised ours. Of the full-scroll critics, none recognised it by name; one suspected it was "the in-house build" from its working folder.

## Scores (mean of 3 critics per set)

**F6, full scroll:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| **Ours** | **7.43** | 7.50 | **8.23** | 8.27 | **7.70** (first) |
| Oryzo | 7.93 | 7.33 | 7.50 | 6.83 | 7.56 |
| Lando Norris | 7.50 | 6.67 | 7.77 | 6.83 | 7.24 |
| Tracing Art | 6.77 | 6.93 | 6.70 | 7.93 | 6.92 |
| Why Zero | 5.93 | 4.17 | 6.83 | 3.33 | 5.32 |

Reference medians: design 7.13, creativity 7.17.

**M6, matched coverage (binding):**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.43 | 7.43 | 8.23 | 7.17 | 7.97 |
| Lando Norris | 7.93 | 6.93 | 7.93 | 7.17 | 7.56 |
| **Ours** | **7.13** | 7.27 | **7.50** | 7.83 | **7.32** (third) |
| Tracing Art | 6.77 | 6.93 | 6.93 | 8.17 | 6.99 |
| Why Zero | 6.33 | 4.17 | 7.17 | 3.33 | 5.55 |

Reference medians: design 7.35, creativity 7.55. The three critics gave ours design scores of 7.4, 7.0 and 7.0.

## Verdict: FAIL

| Set | Design vs median | Creativity vs median | Rank |
|---|---|---|---|
| F6, full | 7.43 (**+0.30**) | 8.23 (+1.07) | **first** |
| **M6, matched** | **7.13 (−0.22)** | **7.50 (−0.05)** | third |

**Matched design gap by build:**

| Build | Mask | Design gap |
|---|---|---|
| 0d47f25 | old | −0.72 |
| c1f1b89 | old | −0.38 |
| 8fcda33 | old | −0.15 |
| 118d835 | old | −0.18 |
| 118d835 | new (control) | −0.15 |
| 04316bf | new | −0.47 |
| **c9bd54f** | new | **−0.22** |

- **The in-place swap fixed what it was meant to fix.** No critic named a half-empty mid-pan frame from a plate sliding off. I measured the plate: it is centred at x = 720 in frames 02 to 07.
- **The full scroll clears both medians for the second round running, by more than last time.**
- **On the matched set, design is back to the pre-04316bf level, but creativity fell below the median for the first time on any matched set (by build from 0d47f25: 8.17, 8.33, 8.33, 8.03, 7.83, then 7.50).**
  - The held-and-cut opening reads as static: "all 12 frames use the same layout, and only the score swaps" (M6-1); "the same template repeats for every piece" (M6-2).
  - Removing the pan removed the sense of travel the critics used to credit.

## Faults in the opening (matched)

1. **The running title disappears while its piece is still on screen** (two critics, and M6-1 for the first frame). This is measured, not judged:
   - There are no title pixels in frames 05, 08 and 10, though each shows the same plate as the frame before at the same position (05 is 1611, 08 is 1627, 10 is 1656).
   - So the title drops out over the last part of each piece. It should not: the build's own rule is "shown for as long as its piece is on screen".
   - Frame 01 also has no title (1591 before it settles). That is deliberate, but one critic read it as missing.
2. **The opening is one template with the score swapped** (two critics), and it now costs creativity. The plates sit small: about the middle 50% of the width in frames 03 to 05, x 355 to 1085.
   - Ask: give each world its own composition, not only its own paper and type. Change the plate's scale and crop by era, add one full-bleed plate moment, and let a wide piece fill the stage.
   - The hold-and-cut stays. Variety comes from how each piece is set, not from moving it across bare paper.
3. **The world II plate box is not registered to its staves** (M6-1, as M5-1 last round).
   - The caption "Engraved on copper…" runs into the plate's left border at x≈386 (frame 09).
   - The staves sit offset inside the box, and the box is too faint to read as a frame (M6-3).
4. **World II ahead of the light reads as empty.** At 1656 to 1668 the ink ends at the light (frame 09: ink x 306 to 675; frame 11: x 148 to 416). The blind-embossed notes ahead of it are paper on paper. Two critics read the right of the stage as empty.
   - The embossing needs more relief: a darker shadow side on the raking light. Keep it filled, never an outline.

## Faults in the full scroll

- **A dark vertical bar at x≈230 to 240, y≈170 to 740, in the sky15 state** (all three critics; confirmed in `seq-sky15-a.png`). It is a tracker or spool edge left behind in the night as the roll pulls away. A pale fog band at x 240 to 350 next to it fades the left end of the model's strip (F6-2).
- **The bar state still labels "1909 Solace" over the model's half** (two critics; listed as not done by the hero lane).
- One critic each:
  - the map caption is still faint grey on navy (F6-3);
  - the map's upper half is empty and dim (F6-2);
  - 1867's single staff leaves half the stage empty (F6-1);
  - the path on the final map is a tangle (F6-3);
  - "\ Favorite Glee": the Bodoni "A" still reads as a backslash at this size (F6-2).

## Next (most gain first)

1. Keep the title for the whole of its piece (a bug; measured).
2. Give each world its own composition: scale, crop, one full-bleed plate, wide pieces filling the stage. This is to win back creativity on the matched set without reintroducing pans across bare paper.
3. Register world II's plate box and caption, and deepen the embossing ahead of the light.
4. Remove the sky15 bar, and label the model's half "After 1909" in the bar state.

Re-gate with both sets under the same method. Only a pass on the matched set counts.

# Independent jury gate: full scroll and matched coverage, hero c1f1b89 (2026-11-24)

Same set-up as `2026-11-24-hero-0d47f25-fullscroll-matched.md`:
- built via `git archive c1f1b89`;
- line data from the hero worktree, generated at 13:40, before the 13:57 commit, after this commit's `opening.json` change;
- materials from the de-latticed design packs (5a59d1a);
- hardware GL with PNG capture, the same DOM mask and the same 4 references;
- 3 fresh critics per set.

| Set | Seed | Key (local) | Letters |
|---|---|---|---|
| F2, full scroll | 20261124+19 | `$TMPDIR/gate-seqF2-key.json` | A Tracing Art, B Lando, C ours, D Why Zero, E Oryzo |
| M2, matched coverage | 20261124+20 | `$TMPDIR/gate-seqM2-key.json` | A Tracing Art, B Lando, C ours, D Oryzo, E Why Zero |

## Scores (mean of 3 critics per set)

**F2, full scroll:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Lando Norris | 8.43 | 7.53 | 8.10 | 7.27 | 7.98 |
| Oryzo | 8.23 | 7.40 | 8.17 | 7.40 | 7.89 |
| **Ours** | **7.53** | 7.50 | **8.63** | 8.37 | **7.83** |
| Tracing Art | 7.07 | 7.00 | 6.80 | 8.03 | 7.09 |
| Why Zero | 6.53 | 3.67 | 7.00 | 3.17 | 5.43 |

Reference medians: design 7.65, creativity 7.55.

**M2, matched coverage:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Lando Norris | 8.37 | 7.43 | 8.50 | 7.50 | 8.03 |
| Oryzo | 8.37 | 6.87 | 8.10 | 7.17 | 7.75 |
| **Ours** | **7.30** | 7.53 | **8.33** | 8.00 | **7.65** |
| Tracing Art | 7.00 | 7.50 | 6.77 | 8.00 | 7.20 |
| Why Zero | 6.73 | 3.83 | 7.67 | 3.33 | 5.71 |

Reference medians: design 7.69, creativity 7.89.

## Verdict: FAIL

The binding set is the matched one.

| Set | Design vs median | Creativity vs median | Rank (weighted) | Change from 0d47f25 (design gap) |
|---|---|---|---|---|
| F2, full | 7.53 (−0.12) | 8.63 (+1.08) | third | −0.08 → −0.12 |
| **M2, matched** | **7.30 (−0.38)** | 8.33 (+0.45) | **third** (was fourth) | **−0.72 → −0.38** |

- **The opening fixes worked.** The matched design gap halved, and the opening now ranks above Tracing Art (SOTM).
- **The new pace counted.** The twelve steps reach 1668 with the change of world at 1656.
- **All three matched critics gave design 7.3.** That is consistent, and still under.

## Faults in the opening (matched; two or three critics each)

1. **Two engravings superposed between pieces** (C08, all three). The in-band resolve is now a clean swap. But the hand-off from one piece to the next still cross-fades two whole plates, so diamonds and round heads print over each other, and the critics again read it as a rendering bug. **The swap rule applies to every transition, not only to the light:** one plate leaves, then the next arrives, or a wipe with a narrow edge.
2. **Hollow noteheads and hollow time-signature numerals** (C10 to C12; two critics). They read as engraving errors. This is world II's "bare burin cut ahead of the light", drawn as outline glyphs, and it is mine, from the bible (amended below).
3. **Titles touch or sit on the top staff line.** "Sonata La Sidon" in C11 (two critics).
4. **Clefless staff stubs at the left edge** (C05, C10; two critics).
5. **The translucent grey plate cards look muddy,** like UI laid on the paper (C09 to C12; two critics).
6. One critic each:
   - the vertical light streak at the playhead cuts through the staves;
   - the band at y≈620–700 is empty;
   - 1591 holds for three frames.

## Faults in the full scroll (two or three critics each)

- **A blank roll under "What the model wrote"** (C10, all three): a dead frame. The notes should be on the roll the moment the title lands.
- **A hard vertical paper seam** at x≈560 (C05).
- **The system box runs off the right edge and the title drops** (C06), breaking the shared grid.
- **The divider covers the "1750" timeline label** (C08).
- **The left 40% of 1591 is empty** (all three).
- One critic: the final path is a self-crossing tangle that places 1591 to the right of 1909, the reverse of the timeline.

## Art-direction amendment (ART-DIRECTION.md, world II)

The uninked cut ahead of the light is shown as **blind embossing:**
- the note's own filled shape, in paper tone, raised by the raking light;
- never as an outline glyph;
- a filled notehead is never drawn hollow in any layer.

**Every transition between plates and pieces is a swap,** never a superposition (this extends the reading-along amendment).

## Next

Swap the inter-piece transitions, use embossed rather than hollow cuts, and clear titles from the staff lines. Remove the clef stubs and give the cards a paper ground, not a translucent grey. Then the dead frame after the bar. Re-gate with both sets; the pass counts on the matched set.

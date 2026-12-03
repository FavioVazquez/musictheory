# Independent jury gate: the full scroll and a matched-coverage control, hero 0d47f25 (2026-11-24)

This is a re-gate of the full scroll after the 181641c craft list, with the director's added control: **a pass counts only if it holds on a set with matched coverage.**

**Build and capture:**
- built via `git archive 0d47f25`;
- data unchanged since 181641c: the tool and data files are identical, and the worktree was clean;
- fonts and materials as before;
- hardware GL with PNG capture and the same DOM mask;
- Chromium now lives at `~/ms-playwright-browsers/` (it was moved from `~/.cache`), and this lane's capture uses that path.

**Two sets, each scored by 3 fresh critics, against the same 4 live references:**

| Set | Seed | Ours | References | Key |
|---|---|---|---|---|
| **F, full scroll** | 20261124+17 | the same 12 states as at 181641c: 1591, 1627, 1668, 1778, 1827, 1867, 1909, bar, after, sky15, sky55, sky | their 12 scroll frames | A = ours, B = Lando, C = Oryzo, D = Tracing Art, E = Why Zero |
| **M, matched coverage** | 20261124+18 | captured exactly as the references were (the hero's `refs.mjs` protocol: load the top, wait 7 s, then 12 × {wheel 260 px, wait 330 ms, shot}), frames 01 to 12 | their 12 scroll frames | A = Lando, B = Oryzo, C = Why Zero, D = Tracing Art, E = ours |

## Scores (mean of 3 critics per set)

**F, full scroll:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| **Ours** | **7.50** | 7.63 | **8.53** | 8.30 | **7.82** (first) |
| Oryzo | 8.03 | 7.77 | 7.73 | 7.10 | 7.80 |
| Lando Norris | 8.10 | 7.40 | 7.90 | 7.43 | 7.78 |
| Tracing Art | 7.13 | 7.47 | 7.03 | 8.27 | 7.33 |
| Why Zero | 7.03 | 4.83 | 7.87 | 3.83 | 6.22 |

Medians of the references: design 7.58, creativity 7.80.

**M, matched coverage:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.60 | 7.50 | 8.17 | 7.43 | 8.07 |
| Lando Norris | 8.30 | 7.53 | 8.17 | 7.77 | 7.99 |
| Tracing Art | 7.53 | 7.80 | 7.00 | 8.40 | 7.59 |
| **Ours** | **7.20** | 7.03 | **8.17** | 7.70 | **7.39** (fourth) |
| Why Zero | 7.00 | 4.50 | 7.33 | 4.17 | 6.03 |

Medians of the references: design 7.92, creativity 7.75.

## Verdict: FAIL

The binding set is the matched one.

| Set | Design vs median | Creativity vs median | Gate |
|---|---|---|---|
| F, full scroll | 7.50 (−0.08) | 8.53 (+0.73) | FAIL, by less than the noise |
| **M, matched** | **7.20 (−0.72)** | 8.17 (+0.42) | **FAIL, clearly** |

**What the control shows:**
- The full-scroll near-pass, at 181641c and again here, comes from the page's arc: 400 years, the cutoff, the model, the map.
- Over the same ~3,100 px the references show, our opening is fourth of five. It is 0.7 under on design, though still above the median on creativity.
- **The opening is where the design gap lives.**

## Faults in the opening (matched set; all three critics unless noted)

1. **Two notations laid on top of each other.** In the band of light, diamond (period) and round (modern) noteheads collide, and stems cross (E05, E06, E12). The critics read the resolve as a collision.
   - This is an art-direction fault, and it is mine. My bible asks the period engraving to "resolve into modern notation under the playhead", and the build does it as a broad cross-fade of two layers.
   - **Amended below:** at any point only one layer shows; the swap happens at a narrow edge.
2. **The pace is too slow.** Twelve steps of 260 px get from 1591 to 1611: two of about 17 stops. Several frames are mostly empty upper staves of rests (E09 to E12). The opening shows almost no change, while the references show four to five scenes in the same distance.
3. **The clef column still reads as a hard-edged pale slab** at x 0 to 110 (E05, E12).
4. **The paper shows square-block mottling** (all three). The 8 × 8 chroma blocks are gone. What remains is in the baked paper, the hero's "diagonal streaking", still open on its side.
5. **E01 leaves the left half empty** (two critics). Other small faults: the title is clipped at the right edge ("IUBILATIO", E07), and stub staves are left at the left edge (E10).

## Faults in the full scroll

All three critics named the first one:
- **The after-to-map hand-off (sky15) is muddy:** a ghosted header, a navy panel with hard edges at x≈219 and x≈1287, red notes overprinting the punch holes, and the ribbon gone. Two critics: rebuild it, so the roll lands straight in the map.
- **The empty left of 1591** (all three).
- **The title jumps** from y≈130 to y≈290 at 1827 (two critics).
- **Labels overrun:** the seam cuts "1750", and stars and points sit on the ribbon numbers and on "1591" and "1909" at the end (two critics).
- One critic: the line you just walked reads as a self-crossing tangle on the final map.

## Art-direction amendment (ART-DIRECTION.md, reading along)

The period-to-modern resolve is a **swap, not a superposition.**
- Outside the light, only the period layer shows. Inside it, only the modern one.
- The two meet at a narrow soft edge of 6 px or less, so no frame ever shows two noteheads on one note.
- The toggle still sets the whole strip to modern.

## Recommendation

Most work for the least change, in the opening first:
1. the resolve as a swap;
2. pace the opening so the first ~3,100 px reach at least a third piece and a change of world (shorter opening excerpts, or a faster horizontal rate in the first stretch);
3. drop the clef column's slab edge;
4. fill the empty left of 1591;
5. clean the baked paper.

Then the sky15 hand-off. Re-gate with both sets. **The pass rule stays: it counts only if it holds on the matched set.**

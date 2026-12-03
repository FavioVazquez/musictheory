# Independent jury gate: the 1909 lit 3D tableau, hero a97f54d (2026-11-24)

This is the director's experiment, on the branch `claude/jolly-villani-a0458a-3d1909`, built on fb5544f. The set-up was the same as `2026-11-24-hero-fb5544f.md`:
- built via `git archive a97f54d`;
- fonts from `design/fonts`;
- materials from the design packs (albedo already re-encoded at q97 4:4:4);
- the PBR packs copied into `public/materials/pbr/` as instructed (`albedo.jpg`, `normal.webp`, `roughness.webp`, as files, never enlarged);
- hardware GL with PNG capture;
- the same masks, the 4 valid references and 3 fresh critics.

Seed 20261124+14. The local key is `$TMPDIR/gate-hero9m-key.json`: A = Why Zero, B = ours bar, C = Lando, D = Oryzo, E = **ours 1909 tableau**, F = Tracing Art, G = ours 1627, H = ours start.

## Scores (mean of 3 critics)

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.50 | 7.60 | 8.27 | 7.93 | 8.13 |
| Lando Norris | 8.37 | 7.50 | 8.10 | 7.83 | 8.00 |
| Getty Tracing Art | 7.53 | 7.93 | 7.10 | 8.50 | 7.66 |
| **Ours, the bar** (flat, as fb5544f) | **7.37** | 7.27 | **8.17** | 7.77 | **7.54** |
| **Ours, start** | **7.33** | 7.53 | **7.00** | 7.93 | **7.38** |
| **Ours, 1627** | **7.07** | 7.27 | **6.87** | 7.17 | **7.10** |
| Why Zero | 7.27 | 6.33 | 8.00 | 5.50 | 6.96 |
| **Ours, 1909 3D tableau** | **6.43** | 6.93 | **7.37** | 7.00 | **6.83** |

The three critics gave the tableau design 6.6, 6.5 and 6.2, and creativity 7.3, 7.5 and 7.3.

Medians of the references: **design 7.95, creativity 8.05.**

## Verdict: FAIL. The tableau scores below the flat world it replaces.

| Clip | Design vs 7.95 | Creativity vs 8.05 | Gate |
|---|---|---|---|
| 1909 tableau | **6.43 (−1.52)** | 7.37 (−0.68) | **FAIL**: last of the eight on weighted total |
| Bar | 7.37 (−0.58) | 8.17 (+0.12) | FAIL on design |
| Start | 7.33 (−0.62) | 7.00 (−1.05) | FAIL |
| 1627 | 7.07 (−0.88) | 6.87 (−1.18) | FAIL |

**The finding:** the flat 1909 world scored 7.33 to 7.60 on design across six earlier runs. The tableau scores **6.43, about a point lower**. Every critic read it as an unconvincing CG object, not a rendered photograph. A partly convincing 3D scene costs more than an honest 2D one.

- **Start and 1627 rose slightly** (7.33 and 7.07). The paper is at q97 4:4:4 on my side, though the hero's lossy WebP step still blocks it (see below).
- **The bar held** (7.37 design, 8.17 creativity).

## Faults that two or three critics named

**The tableau (all three):**
- **The notation sits on a flat strip aligned to the screen** over a cover in table perspective. It is not mapped onto the roll in 3D, and the cover's "music by" pokes out beneath it (E1, x≈790, y 640). It reads as a layering mistake.
- **"CG plastic."** Stair-stepped geometry edges along the roll (E1, x 0–400, y 260–320), with no anti-aliasing visible. The wood reads over-saturated and smeared. A hard crease shows in the paper near x 150.
- **The holes read as ink dots, not holes**, and the bloom at the bar hides the very holes the user should watch (E3, 600–680).
- **A stray grey square** sits on the roll (E2, about 375, 420).
- **The camera never moves** in the five frames. The dolly settles before the clip starts.
- The far notation blurs out toward the right edge.

**The after world (two critics; also in the flat bar):**
- **The model's red notes are badly engraved:** down-stems on the wrong side of the heads, unbeamed flags, and "β-shaped" flags that clash with the engraved black score (B2–B3, x 880–1170).
- For a music site this is the cheapest and most important fix: engrave the model's notes with Verovio, exactly like the historical pieces, and colour them.

**Paper (all three, in start and 1627):**
- It is still blocky, though the pack's albedo is clean now.
- The remaining blocks come from `build-materials.py` re-encoding paper as lossy WebP at q82, which is always 4:2:0.
- It needs to be lossless WebP, or JPEG at q95 or above with 4:4:4.

**Others:**
- Start: the headline leaves by a cut, and the left half sits empty.
- 1627: the empty lower band, and stub staves at the left in frame 1.

## Recommendation (for the director)

1. **Keep 1909 flat.** Don't ship the tableau in this form. It would need photographic finish before it could beat the flat world, and the gate says the experiment is a full point behind:
   - notation mapped onto the roll in perspective;
   - anti-aliasing (MSAA or SMAA in the post chain);
   - real perforations with depth;
   - a cover modelled as a sheet, not a box;
   - a camera move inside the clip.
2. **Two cheap fixes have the most value now:**
   - engrave the model's notes properly;
   - encode paper losslessly.
3. **What the tableau showed is worth keeping as a 2D effect in the flat world:** light passing through the holes at the bar, with the measured transmission (critics called it "a lovely idea").

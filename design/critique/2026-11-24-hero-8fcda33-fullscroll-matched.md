# Independent jury gate: full scroll and matched coverage, hero 8fcda33 (2026-11-24)

Same set-up as `2026-11-24-hero-c1f1b89-fullscroll-matched.md`:
- built via `git archive 8fcda33`;
- line data unchanged since c1f1b89 (the commit message says it was not rebuilt);
- materials from the design packs (5a59d1a);
- hardware GL with PNG capture, the same DOM mask and the same 4 references;
- 3 fresh critics per set.

| Set | Seed | Key (local) | Letters |
|---|---|---|---|
| F3, full scroll | 20261124+21 | `$TMPDIR/gate-seqF3-key.json` | A Why Zero, B Lando, C Oryzo, D Tracing Art, E ours |
| M3, matched coverage | 20261124+22 | `$TMPDIR/gate-seqM3-key.json` | A Tracing Art, B Lando, C Oryzo, D Why Zero, E ours |

**Method note.** One critic reported that parallel critics were writing contact sheets under the same names into a shared `$TMPDIR/jury/` folder, so a critic could read another's sheet. Every report this round described each letter consistently with the key, so no mix-up is visible. From the next round each critic gets its own scratch folder.

## Scores (mean of 3 critics per set)

**F3, full scroll:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| **Ours** | **7.50** | 7.47 | **8.43** | 8.37 | **7.76** (first) |
| Lando Norris | 8.03 | 7.10 | 7.77 | 7.00 | 7.60 |
| Oryzo | 7.87 | 7.17 | 7.50 | 7.00 | 7.50 |
| Tracing Art | 7.27 | 7.33 | 7.13 | 8.17 | 7.35 |
| Why Zero | 6.17 | 4.33 | 7.17 | 3.50 | 5.55 |

Reference medians: design 7.57, creativity 7.34.

**M3, matched coverage:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.47 | 7.40 | 8.53 | 7.33 | 8.05 |
| Lando Norris | 8.10 | 7.37 | 8.07 | 7.60 | 7.83 |
| **Ours** | **7.40** | 7.20 | **8.33** | 8.07 | **7.59** (third) |
| Tracing Art | 7.00 | 7.33 | 6.60 | 8.00 | 7.12 |
| Why Zero | 6.77 | 4.00 | 7.33 | 3.50 | 5.72 |

Reference medians: design 7.55, creativity 7.70.

## Verdict: FAIL, within noise

The binding set is the matched one.

| Set | Design vs median | Creativity vs median | Rank |
|---|---|---|---|
| F3, full | 7.50 (**−0.07**) | 8.43 (+1.09) | **first** |
| **M3, matched** | **7.40 (−0.15)** | 8.33 (+0.63) | third |

**Trend on the matched set:**

| Build | Design gap |
|---|---|
| 0d47f25 | −0.72 |
| c1f1b89 | −0.38 |
| **8fcda33** | **−0.15** |

- All three matched critics gave our opening design 7.4.
- The gap is now inside the 3-critic noise of about ±0.4, but the rule is at or above the median, so it is not a pass.
- One more round of the faults below should clear it.
- The usability tasks are still to run once it does.

## Faults in the opening (matched; two or three critics each)

1. **The year and the title are out of step** (all three critics; new):
   - "SPANDESA" is titled while the year still reads 1611 (E05);
   - "O Dulcissime" sits under 1627 (E09);
   - "ASCENDIT DEUS" appears with 1591 (E03);
   - "Sonata La Sidon" appears with 1656 (E11).

   The title switches as a piece arrives, but the year switches only when it reaches the playhead. **Change both at one moment.**
2. **The 1656 to 1668 plates are too faint** (all three). Critics described grey-on-cream embossed plates and ghosted "glass slabs" (E08, E10 to E12); even the piece under the playhead is faint. The blind-embossed cut ahead of the light reads as faint, so the plate must ink at full contrast at and behind the light.
3. **Frames are caught mid-pan with clipped staves at the left** (E03, E05, E08, E12; two critics). One critic: let each piece settle, centred and still, for a beat between pans.
4. **The left half of 1591 is empty** (E01, all three).
5. **The page shifts vertically by 3 to 13 px between frames, exposing a pale seam at the top** (E03 to E11; one critic). This looks like a jitter bug, worth checking.
6. One critic: notes caught mid-draw without stems (E06).

## Faults in the full scroll (two or three critics each)

- **The model's strip after the bar is two-thirds empty,** with the notes squeezed to the left (E10, all three). Fill it end to end at full opacity.
- **The map lands half-formed,** with the lower third empty (E11).
- **The empty left of 1591.**
- One critic each:
  - the bar's seam still covers "1750";
  - "1909" sits left of "1591" on the map;
  - the shadowed panels feel slide-like.

**The "1750" divider, located (from 181641c and c1f1b89 `seq-bar`, `#at=bar`).** The moving green-to-night seam, with its pale torn-paper band and the red rule at x≈628 to 652, runs down over the ribbon and erases the "1750" label (x≈636 to 670, y≈836). The rule already stops above the ribbon. The seam's paper band should too, or the ribbon should draw on top of it.

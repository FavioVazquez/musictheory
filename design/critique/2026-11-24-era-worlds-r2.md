# Jury gate: era worlds I to IV, round 2 (2026-11-24)

The rule is the director's (ART-DIRECTION.md section 8). Three fresh critics scored the set blind, with no makers named. The set was eight 1440x900 stills, shuffled with seed 20261124+4. Each critic used the same Awwwards rubric as the calibration runs: Design 40, Usability 30, Creativity 20, Content 10, from the still alone.

The references are four live captures (stills, the same medium as the work):

| Reference | Award |
|---|---|
| Messenger | Developer Site of the Year 2025 |
| Oryzo | Site of the Month, April 2026 |
| Son Daven | Site of the Month, June 2026 |
| Lama Lama | Site of the Month 2026 |

Key: A = IV (1855), B = II (1656), C = III (1819), D = Messenger, E = Son Daven, F = Oryzo, G = I (1627), H = Lama Lama. The key is in `$TMPDIR/gate-w14-key.json` (local).

## Scores (each cell lists critics 1 / 2 / 3, then the mean)

| Screen | Design | Usability | Creativity | Content | Weighted (mean) |
|---|---|---|---|---|---|
| Messenger | 8.5 / 8.5 / 8.5 → 8.50 | 7 / 7 / 6.5 → 6.83 | 9 / 8.5 / 9 → 8.83 | 7 / 6.5 / 6 → 6.50 | 7.87 |
| **IV, 1855** | 7.5 / 7.5 / 7.5 → **7.50** | 7 / 7 / 7.5 → 7.17 | 8 / 7.5 / 7.5 → **7.67** | 7.5 / 7.5 / 7.5 → 7.50 | **7.43** |
| **III, 1819** | 7.5 / 7.5 / 7.5 → **7.50** | 6.5 / 7 / 7.5 → 7.00 | 7.5 / 7 / 7.5 → **7.33** | 8 / 8 / 8.5 → 8.17 | **7.38** |
| Oryzo | 7.5 / 8 / 8.5 → 8.00 | 5.5 / 5.5 / 6 → 5.67 | 8 / 8.5 / 8.5 → 8.33 | 6.5 / 7 / 7.5 → 7.00 | 7.27 |
| **I, 1627** | 7 / 7 / 7 → **7.00** | 7 / 6.5 / 7 → 6.83 | 7.5 / 7.5 / 7 → **7.33** | 7.5 / 7.5 / 8 → 7.67 | **7.08** |
| Son Daven | 7 / 7.5 / 7.5 → 7.33 | 7 / 7 / 7 → 7.00 | 6 / 6.5 / 6.5 → 6.33 | 7.5 / 7.5 / 7.5 → 7.50 | 7.05 |
| Lama Lama | 7 / 7 / 7 → 7.00 | 7.5 / 7.5 / 7.5 → 7.50 | 5.5 / 5.5 / 5.5 → 5.50 | 6.5 / 6.5 / 7 → 6.67 | 6.82 |
| **II, 1656** | 7 / 7 / 6.5 → **6.83** | 7 / 7 / 7 → 7.00 | 6.5 / 6.5 / 6 → **6.33** | 7 / 7 / 7 → 7.00 | **6.80** |

The reference medians are 7.67 for design and 7.33 for creativity.

## Verdict: no world passes

| World | Design vs 7.67 | Creativity vs 7.33 | Gate |
|---|---|---|---|
| IV, 1855 | 7.50 (−0.17) | 7.67 (+0.33) | **FAIL** on design |
| III, 1819 | 7.50 (−0.17) | 7.33 (=) | **FAIL** on design |
| I, 1627 | 7.00 (−0.67) | 7.33 (=) | **FAIL** on design |
| II, 1656 | 6.83 (−0.83) | 6.33 (−1.00) | **FAIL** on both |

The usability tasks were not run, because no world passed the scoring step.

- IV and III are within one critic's noise of the line: about ±0.75 a criterion, and the three critics agree on each of them to within 0.5. Both outscore three of the four references on weighted total.
- II is under Lama Lama on creativity and last overall.

## Faults that two or more critics named (round 3 works from these)

**I, 1627:**
- Inside the light, the modern staff sits about half a staff space off the strips outside it. This is a real build bug.
- The playhead runs past its band.
- The red button touches the paragraph above it.
- A dead band of about 130 px sits below the score.
- The dashed type-piece staves read as rendering noise to a lay eye.

**II, 1656:**
- The parts sit in disconnected corners.
- The cartouche reads as clip art and lumpy, not engraved.
- The notes ahead of the light read as disabled, not as cut lines.
- The bevel reads as a CSS inset, not a plate mark.
- The toggle floats alone.

**III, 1819:**
- The staff weight jumps inside the light band. The change is intended, but it reads as a seam.
- The italic ruled "Hear the prelude" reads as a subtitle, not a button.
- The toggle is stranded at the bottom left.
- The light crosses the number on arch 4.

**IV, 1855:**
- The caption wraps and leaves "CC0." alone on a line.
- The year index is small, low-contrast monospace on the stone edge. It should be in the poster's own type and register, on the sheet.
- One critic: nothing in the still says the hills come from the melody.

**What scored:**
- The arches that teach the sequence (III content 8.17, the best of the eight).
- The printing in passes (IV).
- Parts resolving into one score (I).

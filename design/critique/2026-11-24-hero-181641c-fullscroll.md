# Independent jury gate: the full scroll, hero 181641c (2026-11-24)

This is the first gate of the whole homepage as one sequence: deliverables 2 and 3 plus the round-9 fixes. It runs from 1591 through every world to 1909, then the double bar, the model's piece, and the pull-back into the sky of 15,044 points with the three doors.

**Build:**
- via `git archive 181641c`;
- `public/data` copied from the hero worktree, which was clean (generated at 12:59, commit 13:01; `sky.bin` from 12:42, unchanged since 4c176f1);
- fonts from `design/fonts`;
- materials from the design packs via `build-materials.py` (4:4:4 q95).

**Capture:**
- hardware GL, in PNG;
- all 16 desktop states of the hero's `tools/sequence.json` review plan, each a deep link to that state after a 9 s settle;
- the same DOM mask as before.

**Set:**
- **Ours:** 12 of those states, chosen to cover the arc: 1591, 1627, 1668, 1778, 1827, 1867, 1909, bar, after, sky15, sky55, sky.
- **References:** each reference's own 12 scroll frames (01 to 12), with the same filled grey masks.
- Five sites, 60 frames, in scroll order. Seed 20261124+16. The local key is `$TMPDIR/gate-seq-key.json`: A = Why Zero, B = Tracing Art, C = Oryzo, D = Lando, E = ours.

**Critics:** 3 fresh critics, judging each scroll as one experience. Same rubric as before.

**Caveat: different spans.** Our 12 frames sample the whole page, while the references' 12 frames sample their first 3,100 px of scroll. The critics were told so and asked to judge each on what its frames show. This probably helps our arc and content scores, and gives the references less room to show their own arcs.

## Scores (mean of 3 critics)

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| **Ours, the full scroll** | **7.57** | 7.73 | **8.47** | 8.37 | **7.88** (first) |
| Lando Norris | 8.17 | 7.47 | 8.07 | 7.43 | 7.87 |
| Oryzo | 8.20 | 7.27 | 7.90 | 6.83 | 7.72 |
| Getty Tracing Art | 7.17 | 7.67 | 6.70 | 8.10 | 7.32 |
| Why Zero | 6.43 | 4.50 | 7.00 | 3.33 | 5.66 |

The three critics' scores for ours:
- design 7.6, 7.6 and 7.5;
- creativity 8.5, 8.4 and 8.5;
- weighted 7.92, 7.90 and 7.81.

They ranked ours first, second and second. Critic 1 called the top three "effectively a tie".

Medians of the references: **design 7.67, creativity 7.45.**

## Verdict: FAIL on design, by 0.10

| | Ours | Reference median | Gate |
|---|---|---|---|
| Design | 7.57 | 7.67 | **−0.10**, under, within the 3-critic noise (about ±0.4) |
| Creativity | **8.47** | 7.45 | **+1.02**, highest of the five |
| Weighted total | **7.88** | | **First of the five** |

- **This is the closest we have come.** As a whole experience the homepage ranks first on weighted total and is the most creative site in the set by a full point. The rule requires design at or above the median, so it fails by a tenth.
- **The usability tasks were not run,** because the scoring step did not pass.

## What the critics said carries it (all three)

- "The structure carries the meaning":
  - scrolling is time, and the notation and paper age with it;
  - the cutoff is a physical wipe;
  - the model is a red point outside the corpus map, and the text says it has no place on it.
- Each era has its own paper and title type: Roman capitals for 1591, Didone for 1778, fat face for 1827 and 1867, Art Nouveau for 1909.
- The 1909 tracker bar and its keyboard are "lovely craft".
- The method is stated plainly ("no prompt · not picked for quality"), there is a corpus count, and the ending gives three clear paths.

## The design gap: faults that two or three critics named

- **Title collisions with cards:**
  - "A Favorite Glee" is clipped by its card's top rule (E04; all three critics);
  - the 1827 title nearly touches the checkbox (E05).
- **E10 is a near-empty frame.** The thin strip of the model's notes is stranded in an empty night after the bar, and the stems press against the strip's edge (all three). The hand-off from 1909 to the map does not hold a composition.
- **Stars over type** ("One.of", E09; two critics).
- **Timeline labels collide:** "1867" and "1875" at x 1070 to 1135 (E06).
- **The previous score's card is cut at the left edge** (E02 to E06).
- **The 1668 notation is faint and low-contrast** (E03).
- **The 1591 frame leaves its left 40% blank** (E01; one critic).
- **E11, the mid-pull-back, is busy and hard to parse,** and the grey score thumbnails there are illegible.

Every one of these is a craft fix on frames that already work. None asks for a new idea.

## Blinding

All three critics named Lando, Oryzo and the Getty Provenance Index from text on screen. Two said ours matched the project charter visible in their context, which is the known limit of critics spawned here. The director has ruled that this errs strict.

## Recommendation

**Do one craft pass on the list above and re-gate the full scroll with the same set-up.**

In priority order:
1. compose the E10 after-world frame;
2. clear the title collisions;
3. keep stars off type;
4. space the ribbon labels;
5. lift the 1668 contrast.

A tenth on design is less than the noise, but that sits with the rule, not with me. Nothing goes to the owner as gate-passed until a run clears the design median.

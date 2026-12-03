# Cross-split 4-bar span pairs in build 10 (manifest 9d5b5100; diagnostic, 2026-11-24 UTC)

This is a diagnostic only. Nothing in the build changed. It was computed by `scripts/v2/span_pairs.py` over the 22,355
admitted train/val/test records and compares two span definitions:

- **registered:** `build_scores.bar_spans`, as Amendment 5 uses it. It takes the first and last voice in score order,
  is transposition-invariant, skips trivial spans, and treats a span shared by more than 25 works as formulaic.
- **per-voice:** the same encoding applied to every voice, with the same 25-work cap.

The full table is `span_pairs_build10.csv` and the counts are in `span_pairs_build10_summary.json`.

## Totals (train/held-out pairs)

| definition | >= 1 shared rare span | >= 3 | >= 8 |
|---|---|---|---|
| registered | 0 | 0 | 0 |
| per-voice | 982 | 39 | 9 |

By origin of the per-voice >= 1 pairs (train-heldout): v1.4.2-v1.4.2 628, v1.4.2-new 160, new-v1.4.2 97, new-new 97.

## The pairs named by the model lane's tokenizer audit

| pair | origin (train / held-out) | registered link | why not | per-voice rare | title-key link | why not |
|---|---|---|---|---|---|---|
| Faure Tantum Ergo op.65/2: pdmx:QmQQ6uJ8 (train) / pdmx:QmcXFptr (test) | new / new | no (0) | the shared lines are inner voices on at least one side (8 vs 11 parts, different order; e.g. voice 1 of 8 = voice 7 of 11) | 87 | no | the surnames match ("faure"; the "(1845-1924)" is stripped), but the titles differ: "Tantum Ergo Op. 65 No. 2 - Gabriel Faure" vs "Tantum Ergo (Faure)" |
| Mozart K.622/ii: mutopia (train) / pdmx:QmbUn1kS (val) | new / new | no (0) | the Mutopia file is the clarinet part alone (1 voice); in the PDMX full score the clarinet is voice 10 of 12 (inner) | 72 | no | the titles differ: "Clarinet concerto (movement 2)" vs "Clarinet Concerto in A major K.622 - II. Adagio" |
| Gounod Ave Maria (train) / asap BWV 846 (val) | new / v1.4.2 | no (0) | the prelude is Gounod's voice 2 (inner, piano right hand) against Bach's voice 1 | 30 | no | different composers and works (Gounod's piece is built on BWV 846) |
| Beethoven sonata 7/iii: asap (train) / craigsapp sonata07-3 (val) | v1.4.2 / v1.4.2 | no (0) | asap voice 2 (inner) against craigsapp voice 1 | 51 | no | "Piano Sonatas 7-3" vs "Piano Sonata no. 7 in D major" |
| Stefani r-1579 Hymn do sw. Cecylii (train) / r-1431 Benedictus (val) | v1.4.2 / v1.4.2 | no (0) | inner voices of 23- and 21-voice scores | 341 | no | different titles |
| Lilius Missa a 4 Credo (train) / Missa Patrem (val) | v1.4.2 / v1.4.2 | no (0) | voice 4 (last) against voice 3 (inner); voice 2 (inner) against voice 1 | 418 | no | "Credo" is too short for a key (fewer than 6 characters) |
| Moniuszko Ruiny r-692 (train) / r-1740 (val) | v1.4.2 / v1.4.2 | no | no rare shared span in either definition (the model lane's exact-pitch method found it) | 0 | no | "Ruiny" is too short for a key |

## Eval's ablation check

46 distinct v1.4.2 test records (66 pairs) share at least one rare per-voice span with a train record that is new in
v2. None shares more than 3, and none is linked by the registered rule. The list is
`span_pairs_build10_v142test_newtrain.csv`.

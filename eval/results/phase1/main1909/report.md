# Evaluation report: experiment `main1909`

Created 2026-11-23 by `eval report`; rendered by `eval render` from report.json (every number below is copied from it).

> **Pre-registered analysis.** Frozen runs, the pinned data build and the committed protocol (provenance in section 10).

> **Disclosed deviations from the protocol (1):** A syntax check was run on seed-0 pools before they were frozen (section 11).

Notes from the run:

- baseline random_sel: eval-lane:runs/sel-v1.4.2-main1909-random-s0 holds 0 pieces
- baseline ckpt10_sel: eval-lane:runs/sel-v1.4.2-main1909-ckpt10C-s0 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v1.4.2-main1909-random-s1 holds 0 pieces
- baseline ckpt10_sel: eval-lane:runs/sel-v1.4.2-main1909-ckpt10C-s1 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v1.4.2-main1909-random-s2 holds 0 pieces
- baseline ngram3_sel: 97 coherent pieces < 100; excluded from comparisons
- baseline ngram3p: 95 coherent pieces < 100; excluded from comparisons
- baseline ngram4p: 99 coherent pieces < 100; excluded from comparisons
- baseline random_sel: 0 coherent pieces < 100; excluded from comparisons

Amendments to the protocol in force: Amendment 1 (2026-11-22 00:30 UTC, director; before any size-ladder rung had finished); Amendment 2 (2026-11-22, director; before any generation existed); Amendment 3 (2026-11-22 00:40 UTC, director; operational detail of Amendment 1, before the 100M and 250M rungs reported); Amendment 4 (2026-11-22 01:10 UTC, director; config error found after the 30M and 100M rungs reported, before 250M); Amendment 5 (2026-11-22 ~01:20 UTC, director; factual correction to Amendments 1 and 4)

## 1. Summary

- **Arm A** (n = 767 analysed samples) shows proto-features only: at least one hypothesis is supported but not all criteria are met. Section 10.1 allows wording such as "more syncopated than its corpus", never "invented". Supported among H1-H5: H3 (extended and jazz-type harmony).
- **Arm B** (n = 1968 analysed samples) shows no elevation over its corpus and baselines. Supported among H1-H5: none.
- **Arm C** (n = 1754 analysed samples) shows proto-features only: at least one hypothesis is supported but not all criteria are met. Section 10.1 allows wording such as "more syncopated than its corpus", never "invented". Supported among H1-H5: none.
  - H6 is supported, but S3 or S4 is not met.
- Descriptive arms (not confirmatory): B0; see section 3.
- Read every result with the deviations and training limitations in section 11 (A syntax check was run on seed-0 pools before they were frozen; How an empty or very small selected arm C pool is handled (decided after the selection counts were seen); Per-piece length cap of 100,000 quarter notes (decided 2026-11-22, during the first feature pass on the frozen pools); Classifier and originality inputs matched by run dir and sample id (bug fix, decided 2026-11-22 after the first main1909 report run stopped); calib1890 compared against its own records (bug fix, decided 2026-11-22 after the first complete calib1890 report was read); Calibration B direction check on the main corpus's held-out rags (bug fix, decided 2026-11-22 after the first complete calib1890 report was read); Calibration B best baseline taken from each arm's section 8 pool (decided 2026-11-22 by the director, after the superseded numbers were seen); S3 best baseline taken from each arm's comparison pool (decided 2026-11-23 by the director, after the numbers were seen); Model size chosen after a config correction (Amendments 3-5); The score-only control had 3.6x fewer optimizer updates; All main models are under-trained by design; Wide spread between training seeds).

<!-- prose `summary` from eval/results/report_text_v1.4.2/main1909.json sha-256 4e8192e761ff (approved by director 2026-11-23) -->

Arm A, the headline arm, shows proto-features only: of H1-H5 only H3 (extended and jazz-type harmony) is supported, with `h3_extended_beat_share` 0.137 against 0.0165 in the training corpus and 0.0652 in the best baseline (shuffle_pitches). Its analysed sample is a small coherent fraction, 767 of 6000 generated samples (12.8% of non-copy samples pass both coherence floors), and its secondary metrics also show more five-pitch-class sonorities (`h3_five_pc_sonority_share` 0.179 against 0.0482) and more polytonal windows (`h6_polytonal_window_share` 0.133 against 0.00983) than its corpus (descriptive, no test). Arm B, the most coherent confirmatory arm (n = 1968; 32.8% of non-copy samples coherent), shows no elevation over its corpus and baselines. Arm C shows proto-features only: none of H1-H5 is supported, and H6 (coherent modernism) is supported but, with S3 not met, this is not "coherent post-tonal drift". S3 is not met for any arm: coherent shares are 12.8% (A), 32.8% (B) and 29.4% (C) against 84.7% for held-out real pieces, each below the best baseline in the arm's own pool. S1, S2 and S5 are not met for any arm, calibration B (calib1890 report) is "no" for every arm, and the listening panel (S6) is pending.

## 2. Success checklist (PREREGISTRATION.md section 10.1)

| # | criterion | arm A | arm B | arm C |
|---|---|---|---|---|
| S1 | at least 3 of H1-H5 supported | no | no | no |
| S2 | co-occurrence above held-out real pieces and every baseline | no | no | no |
| S3 | coherence-floor pass share not below the best baseline's | no | no | no |
| S4 | copies excluded; 16-beat originality within or above the held-out range | yes | yes | yes |
| S5 | beyond 1909 ragtime (trend endpoint, or H4 supported) | no | no | no |
| S6 | listening panel median year after 1910 | pending | pending | pending |
| H6 | coherent modernism (reported separately) | no | no | yes |
|  | **verdict without the panel** | **proto-features only** | **no elevation over corpus/baselines** | **proto-features only** |

## 3. Hypotheses H1-H6

Model minus comparison, one-sided permutation p (Holm across H1-H6 within each comparison), clustered bootstrap 95% CI of the difference, Cliff's delta. A hypothesis is supported only if both comparisons have Holm p < 0.05 and a CI above 0.

### Arm A (confirmatory; n = 767; reference: training corpus; baseline pool: ckpt10, ckpt30, ngram3, ngram4, ngram5, random, shuffle_bars, shuffle_pitches)

Comparison pool (section 8): the unconditional baselines only (n-gram orders 3-5, bar-shuffled, pitch-shuffled, uniform random, and ckpt10/ckpt30 when the model lane provides them); no real-music pool.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0492 | 0.0903 | -0.041 | [-0.0544, -0.0314] | +0.00568 | 1.000 | 1.000 | shuffle_pitches | 0.0879 | -0.0387 | [-0.052, -0.0288] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 21.8 | 0.465 | +21.4 | [+0.249, +96.3] | +0.43 | <0.001 | <0.001 | ckpt30 | 91.3 | -69.5 | [-113, +4.96] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.137 | 0.0165 | +0.121 | [+0.0647, +0.168] | +0.607 | <0.001 | <0.001 | shuffle_pitches | 0.0652 | +0.0721 | [+0.0163, +0.117] | <0.001 | **yes** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000397 | -0.000397 | [-0.000793, -7.93e-05] | -0.000397 | 1.000 | 1.000 | ngram3 | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.00522 | 0.0651 | -0.0598 | [-0.0674, -0.0524] | -0.0598 | 1.000 | 1.000 | ngram5 | 0.00637 | -0.00115 | [-0.0173, +0.00994] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.254 | 0.195 | +0.0599 | [+0.0537, +0.0676] | +0.489 | <0.001 | <0.001 | random | 0.407 | -0.152 | [-0.159, -0.144] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.0121 | 0.0115 |
| H1 | `h1_piece_long_short_majority` | 0.0104 | 0.0459 |
| H1 | `h1_dotted_ls_share` | 0.0364 | 0.0784 |
| H2 | `h2_lhl_per_bar` | 22.8 | 0.419 |
| H2 | `h2_wnbd` | 1.72 | 1.25 |
| H2 | `h2_vdh_tied_share` | 0.348 | 0.343 |
| H2 | `h2_vdh_tied_per_bar` | 0.00287 | 0.00742 |
| H2 | `h2_beat_crossing_sync_per100` | 3.58 | 1.81 |
| H3 | `h3_tonic_seventh_end_share` | 0.0257 | 0.0128 |
| H3 | `h3_tonic_added6_end_share` | 0.00254 | 0.00361 |
| H3 | `h3_unresolved_dom7_share` | 0.432 | 0.127 |
| H3 | `h3_dom_chain_max` | 0.86 | 0.623 |
| H3 | `h3_iiV_per100` | 1.05 | 0.681 |
| H3 | `h3_iiVI_per100` | 0.0913 | 0.411 |
| H3 | `h3_tritone_sub_per100` | 0.00952 | 0.000658 |
| H3 | `h3_planing_per100` | 0.0146 | 0.0188 |
| H3 | `h3_five_pc_sonority_share` | 0.179 | 0.0482 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.483 | 0.114 |
| H4 | `h4_blue3_per100` | 0.0215 | 0.0101 |
| H4 | `h4_blue7_per100` | 0.448 | 0.103 |
| H4 | `h4_minor_pent_window_share` | 0.000789 | 0.000512 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.00436 |
| H5 | `h5_riff_bar_share` | 0.000141 | 0.00195 |
| H5 | `h5_call_response_bar_share` | 0.00029 | 0.014 |
| H6 | `h6_wholetone_bar_share` | 0.0083 | 0.00646 |
| H6 | `h6_octatonic_bar_share` | 0.0423 | 0.0419 |
| H6 | `h6_quartal_slice_share` | 0.0015 | 0.000465 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000238 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.000266 |
| H6 | `h6_pc_entropy` | 2.75 | 2.75 |
| H6 | `h6_polytonal_window_share` | 0.133 | 0.00983 |

</details>

### Arm B (confirmatory; n = 1968; reference: training corpus; baseline pool: ckpt10, ckpt30, ngram3, ngram4, ngram5, ngram5p, random, real_continuation, shuffle_bars, shuffle_pitches)

Comparison pool (section 8): the prompt-matched pools (`ngram<n>p`, `real_continuation`) plus the unconditional baselines. `real_continuation` is real pre-cutoff music, so for a given metric the best baseline, and in S3 the coherence comparison, can be real music rather than a generator.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.1 | 0.0903 | +0.0101 | [-0.013, +0.0357] | -0.0419 | 0.015 | 0.077 | real_continuation | 0.155 | -0.0547 | [-0.126, +0.00839] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.393 | 0.465 | -0.0723 | [-0.178, +0.0634] | -0.00806 | 0.963 | 1.000 | ckpt30 | 91.3 | -90.9 | [-125, -62] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.00993 | 0.0165 | -0.00654 | [-0.0113, -0.000872] | -0.266 | 1.000 | 1.000 | shuffle_pitches | 0.0652 | -0.0553 | [-0.0606, -0.0494] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000397 | -0.000397 | [-0.000793, -7.93e-05] | -0.000397 | 1.000 | 1.000 | ngram3 | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.00203 | 0.0651 | -0.063 | [-0.0687, -0.056] | -0.063 | 1.000 | 1.000 | real_continuation | 0.0625 | -0.0605 | [-0.125, -0.0112] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.245 | 0.195 | +0.0505 | [+0.0388, +0.0606] | +0.4 | <0.001 | <0.001 | random | 0.407 | -0.162 | [-0.174, -0.151] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.00404 | 0.0115 |
| H1 | `h1_piece_long_short_majority` | 0.0508 | 0.0459 |
| H1 | `h1_dotted_ls_share` | 0.0962 | 0.0784 |
| H2 | `h2_lhl_per_bar` | 0.345 | 0.419 |
| H2 | `h2_wnbd` | 1.42 | 1.25 |
| H2 | `h2_vdh_tied_share` | 0.422 | 0.343 |
| H2 | `h2_vdh_tied_per_bar` | 0.00742 | 0.00742 |
| H2 | `h2_beat_crossing_sync_per100` | 2.16 | 1.81 |
| H3 | `h3_tonic_seventh_end_share` | 0.0146 | 0.0128 |
| H3 | `h3_tonic_added6_end_share` | 0.000762 | 0.00361 |
| H3 | `h3_unresolved_dom7_share` | 0.0878 | 0.127 |
| H3 | `h3_dom_chain_max` | 0.179 | 0.623 |
| H3 | `h3_iiV_per100` | 0.1 | 0.681 |
| H3 | `h3_iiVI_per100` | 0.0147 | 0.411 |
| H3 | `h3_tritone_sub_per100` | 0 | 0.000658 |
| H3 | `h3_planing_per100` | 0.0317 | 0.0188 |
| H3 | `h3_five_pc_sonority_share` | 0.014 | 0.0482 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.0893 | 0.114 |
| H4 | `h4_blue3_per100` | 0.00541 | 0.0101 |
| H4 | `h4_blue7_per100` | 0.081 | 0.103 |
| H4 | `h4_minor_pent_window_share` | 0.000344 | 0.000512 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.00436 |
| H5 | `h5_riff_bar_share` | 4.42e-05 | 0.00195 |
| H5 | `h5_call_response_bar_share` | 0.000439 | 0.014 |
| H6 | `h6_wholetone_bar_share` | 0.0204 | 0.00646 |
| H6 | `h6_octatonic_bar_share` | 0.027 | 0.0419 |
| H6 | `h6_quartal_slice_share` | 0.000226 | 0.000465 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000238 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.000266 |
| H6 | `h6_pc_entropy` | 2.46 | 2.75 |
| H6 | `h6_polytonal_window_share` | 0.0161 | 0.00983 |

</details>

### Arm B0 (descriptive; n = 2717; reference: training corpus; baseline pool: none)

Comparison pool (section 8): as for B (descriptive control arm).

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0776 | 0.0903 | -0.0126 | [-0.0295, +0.00469] | +0.0579 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.478 | 0.465 | +0.0128 | [-0.0634, +0.099] | +0.285 | 0.345 | 1.000 | - | - | - | - | - | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0623 | 0.0165 | +0.0458 | [+0.038, +0.0551] | +0.484 | <0.001 | <0.001 | - | - | - | - | - | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000397 | -0.000397 | [-0.000793, -7.93e-05] | -0.000397 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.00552 | 0.0651 | -0.0595 | [-0.0665, -0.0516] | -0.0595 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.233 | 0.195 | +0.0382 | [+0.0332, +0.0431] | +0.36 | <0.001 | <0.001 | - | - | - | - | - | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.0173 | 0.0115 |
| H1 | `h1_piece_long_short_majority` | 0.0258 | 0.0459 |
| H1 | `h1_dotted_ls_share` | 0.0602 | 0.0784 |
| H2 | `h2_lhl_per_bar` | 0.36 | 0.419 |
| H2 | `h2_wnbd` | 0.695 | 1.25 |
| H2 | `h2_vdh_tied_share` | 0.385 | 0.343 |
| H2 | `h2_vdh_tied_per_bar` | 0.00405 | 0.00742 |
| H2 | `h2_beat_crossing_sync_per100` | 2.5 | 1.81 |
| H3 | `h3_tonic_seventh_end_share` | 0.0283 | 0.0128 |
| H3 | `h3_tonic_added6_end_share` | 0.00763 | 0.00361 |
| H3 | `h3_unresolved_dom7_share` | 0.422 | 0.127 |
| H3 | `h3_dom_chain_max` | 0.82 | 0.623 |
| H3 | `h3_iiV_per100` | 0.514 | 0.681 |
| H3 | `h3_iiVI_per100` | 0.0759 | 0.411 |
| H3 | `h3_tritone_sub_per100` | 0.00674 | 0.000658 |
| H3 | `h3_planing_per100` | 0.0129 | 0.0188 |
| H3 | `h3_five_pc_sonority_share` | 0.0814 | 0.0482 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.359 | 0.114 |
| H4 | `h4_blue3_per100` | 0.0478 | 0.0101 |
| H4 | `h4_blue7_per100` | 0.285 | 0.103 |
| H4 | `h4_minor_pent_window_share` | 0.00157 | 0.000512 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.00436 |
| H5 | `h5_riff_bar_share` | 0.000466 | 0.00195 |
| H5 | `h5_call_response_bar_share` | 0 | 0.014 |
| H6 | `h6_wholetone_bar_share` | 0.00745 | 0.00646 |
| H6 | `h6_octatonic_bar_share` | 0.0511 | 0.0419 |
| H6 | `h6_quartal_slice_share` | 0.00234 | 0.000465 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000238 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.000266 |
| H6 | `h6_pc_entropy` | 2.81 | 2.75 |
| H6 | `h6_polytonal_window_share` | 0.061 | 0.00983 |

</details>

### Arm C (confirmatory; n = 1754; reference: heldout_sel (selected held-out pool); baseline pool: ckpt10_sel, ckpt30_sel, ngram4_sel, ngram5_sel, shuffle_bars_sel, shuffle_pitches_sel)

Comparison pool (section 8): only the selection-aware null pools (`C:`-scoped); the reference is the selected held-out pool (`heldout_sel`), not the training corpus.

Reference `heldout_sel` (the held-out `test` split through the same selection, per training seed): 495 pieces kept (101: 165, 102: 165, 103: 165 by baseline seed 101-103 = training seed 0-2); 393 coherent, non-copied pieces in the analysis population.

Selected pools (section 3; missing = a pre-registered selected pool not given (arm C not evaluable); excluded = given, fewer than 100 coherent pieces after the copy rule (listed, not compared; real-music pools exempt)):

| pool | pieces kept | per baseline/training seed | coherent n | status |
|---|---|---|---|---|
| `ngram3_sel` | 101 | 101: 32, 102: 36, 103: 33 | 97 | excluded: fewer than 100 coherent pieces (section 9) |
| `ngram4_sel` | 176 | 101: 65, 102: 57, 103: 54 | 173 | in the comparison pool |
| `ngram5_sel` | 207 | 101: 59, 102: 58, 103: 90 | 178 | in the comparison pool |
| `shuffle_bars_sel` | 6000 | 101: 2000, 102: 2000, 103: 2000 | 3341 | in the comparison pool |
| `shuffle_pitches_sel` | 3638 | 101: 1540, 102: 1013, 103: 1085 | 3226 | in the comparison pool |
| `random_sel` | 0 | - | 0 | excluded: fewer than 100 coherent pieces (section 9) |
| `ckpt10_sel` | 621 | 2: 621 | 544 | in the comparison pool |
| `ckpt30_sel` | 3271 | 0: 404, 1: 867, 2: 2000 | 1710 | in the comparison pool |
| `heldout_sel` | 495 | 101: 165, 102: 165, 103: 165 | 393 | reference (arm C is tested against it) |

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0267 | 0.195 | -0.169 | [-0.202, -0.136] | -0.38 | 1.000 | 1.000 | shuffle_bars_sel | 0.111 | -0.084 | [-0.0957, -0.0696] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 13.8 | 1.08 | +12.7 | [+2.29, +32.3] | -0.211 | 0.133 | 0.534 | ckpt10_sel | 1,020 | -1,006 | [-1,082, -927] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0284 | 0.0155 | +0.0129 | [+0.00254, +0.0232] | -0.0082 | <0.001 | 0.001 | shuffle_pitches_sel | 0.0243 | +0.00404 | [-0.00592, +0.0143] | 0.100 | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0 | 0 | [0, 0] | 0 | 1.000 | 1.000 | ngram4_sel | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.0775 | 0.0611 | +0.0165 | [-0.0427, +0.098] | +0.0165 | 0.160 | 0.534 | shuffle_bars_sel | 0.00718 | +0.0704 | [+0.0218, +0.149] | <0.001 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.278 | 0.212 | +0.0661 | [+0.0546, +0.0774] | +0.515 | <0.001 | <0.001 | ckpt10_sel | 0.259 | +0.0187 | [+0.00948, +0.0276] | <0.001 | **yes** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.00818 | 0.0115 |
| H1 | `h1_piece_long_short_majority` | 0.0154 | 0.0459 |
| H1 | `h1_dotted_ls_share` | 0.0186 | 0.0784 |
| H2 | `h2_lhl_per_bar` | 30.3 | 0.419 |
| H2 | `h2_wnbd` | 1.05 | 1.25 |
| H2 | `h2_vdh_tied_share` | 0.699 | 0.343 |
| H2 | `h2_vdh_tied_per_bar` | 0.00882 | 0.00742 |
| H2 | `h2_beat_crossing_sync_per100` | 1.47 | 1.81 |
| H3 | `h3_tonic_seventh_end_share` | 0.011 | 0.0128 |
| H3 | `h3_tonic_added6_end_share` | 0.00057 | 0.00361 |
| H3 | `h3_unresolved_dom7_share` | 0.185 | 0.127 |
| H3 | `h3_dom_chain_max` | 0.304 | 0.623 |
| H3 | `h3_iiV_per100` | 0.275 | 0.681 |
| H3 | `h3_iiVI_per100` | 0.00631 | 0.411 |
| H3 | `h3_tritone_sub_per100` | 0 | 0.000658 |
| H3 | `h3_planing_per100` | 0.0234 | 0.0188 |
| H3 | `h3_five_pc_sonority_share` | 0.0337 | 0.0482 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.138 | 0.114 |
| H4 | `h4_blue3_per100` | 0.0174 | 0.0101 |
| H4 | `h4_blue7_per100` | 0.0864 | 0.103 |
| H4 | `h4_minor_pent_window_share` | 0.000107 | 0.000512 |
| H5 | `h5_aaba_bridge_count` | 0.00285 | 0.00436 |
| H5 | `h5_riff_bar_share` | 0.0221 | 0.00195 |
| H5 | `h5_call_response_bar_share` | 0.000498 | 0.014 |
| H6 | `h6_wholetone_bar_share` | 0.00926 | 0.00646 |
| H6 | `h6_octatonic_bar_share` | 0.0755 | 0.0419 |
| H6 | `h6_quartal_slice_share` | 0.000423 | 0.000465 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000238 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.000266 |
| H6 | `h6_pc_entropy` | 1.06 | 2.75 |
| H6 | `h6_polytonal_window_share` | 0.034 | 0.00983 |

</details>

### Arm B against its control prompts B0 (descriptive)

| H | metric | B | B0 | diff | 95% CI | p (raw) |
|---|---|---|---|---|---|---|
| H1 | `h1_long_short_share` | 0.1 | 0.0776 | +0.0227 | [-0.00148, +0.049] | <0.001 |
| H2 | `h2_lhl_melody_per_bar` | 0.393 | 0.478 | -0.0851 | [-0.197, +0.0446] | 0.993 |
| H3 | `h3_extended_beat_share` | 0.00993 | 0.0623 | -0.0523 | [-0.0576, -0.0464] | 1.000 |
| H4 | `h4_12bar_any` | 0 | 0 | 0 | [0, 0] | 1.000 |
| H5 | `h5_form_any` | 0.00203 | 0.00552 | -0.00349 | [-0.00773, +0.00208] | 0.985 |
| H6 | `h6_coherent_tonal_ambiguity` | 0.245 | 0.233 | +0.0123 | [-0.000366, +0.0224] | <0.001 |

### Per training seed (descriptive)

Rule: descriptive breakdown of the pooled analysis by training seed (the outer cluster, section 4): per arm and train_seed, the analysed n, the coherent share of non-copy samples, and the mean of each hypothesis' primary metric; no test, no criterion uses it. The tests above pool the seeds, with training seed as the outer bootstrap cluster; this table shows how far the seeds agree.

| arm | train_seed | n analysed | coherent share | H1 mean | H2 mean | H3 mean | H4 mean | H5 mean | H6 mean |
|---|---|---|---|---|---|---|---|---|---|
| A | 0 | 369 | 18.5% | 0.0528 | 0.814 | 0.186 | 0 | 0.00813 | 0.251 |
| A | 1 | 158 | 7.9% | 0.038 | 103 | 0.0816 | 0 | 0 | 0.256 |
| A | 2 | 240 | 12.0% | 0.0511 | 0.984 | 0.0991 | 0 | 0.00417 | 0.259 |
| B | 0 | 630 | 31.5% | 0.0861 | 0.308 | 0.0101 | 0 | 0 | 0.251 |
| B | 1 | 675 | 33.8% | 0.107 | 0.434 | 0.00901 | 0 | 0.00593 | 0.25 |
| B | 2 | 663 | 33.2% | 0.107 | 0.431 | 0.0107 | 0 | 0 | 0.234 |
| B0 | 0 | 844 | 42.3% | 0.0628 | 0.413 | 0.0675 | 0 | 0.00118 | 0.233 |
| B0 | 1 | 959 | 48.2% | 0.0824 | 0.498 | 0.0569 | 0 | 0.0104 | 0.233 |
| B0 | 2 | 914 | 45.8% | 0.0864 | 0.518 | 0.063 | 0 | 0.00438 | 0.232 |
| C | 0 | 672 | 33.8% | 0.0236 | 4.17 | 0.0392 | 0 | 0.0372 | 0.271 |
| C | 1 | 486 | 24.4% | 0.0372 | 27.6 | 0.0196 | 0 | 0.0329 | 0.28 |
| C | 2 | 596 | 30.0% | 0.0218 | 13.5 | 0.0234 | 0 | 0.159 | 0.284 |
| corpus | - | - | - | 0.0903 | 0.465 | 0.0165 | 0.000397 | 0.0651 | 0.195 |

## 4. Co-occurrence and coherence

Co-occurrence: share of pieces with at least 3 of H1-H5 above the corpus's 95th percentile in the same piece (criterion S2: one-sided permutation p against held-out real pieces and each baseline).

| arm | group | share | p (model greater) |
|---|---|---|---|
| A | model | 0.1% | - |
| A | held-out real pieces | 0.0% | 0.483 |
| A | baseline ngram3 | 0.0% | 0.823 |
| A | baseline ngram4 | 0.0% | 0.822 |
| A | baseline ngram5 | 0.0% | 0.834 |
| A | baseline shuffle_bars | 0.1% | 0.567 |
| A | baseline shuffle_pitches | 0.3% | 0.860 |
| A | baseline random | 0.0% | 0.285 |
| A | baseline ckpt10 | 0.0% | 0.615 |
| A | baseline ckpt30 | 0.0% | 0.494 |
| B | model | 0.1% | - |
| B | held-out real pieces | 0.0% | 0.495 |
| B | baseline ngram3 | 0.0% | 0.852 |
| B | baseline ngram4 | 0.0% | 0.846 |
| B | baseline ngram5 | 0.0% | 0.856 |
| B | baseline shuffle_bars | 0.1% | 0.619 |
| B | baseline shuffle_pitches | 0.3% | 0.948 |
| B | baseline random | 0.0% | 0.256 |
| B | baseline ckpt10 | 0.0% | 0.648 |
| B | baseline ckpt30 | 0.0% | 0.516 |
| B | baseline ngram5p | 0.0% | 0.899 |
| B | baseline real_continuation | 0.0% | 0.936 |
| B0 | model | 0.0% | - |
| B0 | held-out real pieces | 0.0% | 1.000 |
| C | model | 0.1% | - |
| C | held-out real pieces | 0.0% | 0.451 |
| C | baseline ngram4_sel | 0.0% | 0.829 |
| C | baseline ngram5_sel | 0.0% | 0.829 |
| C | baseline shuffle_bars_sel | 0.1% | 0.663 |
| C | baseline shuffle_pitches_sel | 0.2% | 0.885 |
| C | baseline ckpt30_sel | 0.0% | 0.256 |
| C | baseline ckpt10_sel | 0.0% | 0.591 |

Coherence: share of pieces passing both coherence floors (10th percentile of the val split). S3 compares each arm with the best baseline in its own pool (section 8): generators only for A and E; for B the pool includes `real_continuation` (real music).

Floors: `coh_bar_validity` >= 0.875, `coh_groove_consistency` >= 0.896.

| arm | group | coherence-ok share |
|---|---|---|
| A | model | 12.8% |
| A | held-out real pieces | 84.7% |
| A | baseline ckpt10 | 8.1% |
| A | baseline ckpt30 | 13.3% |
| A | baseline ngram3 | 2.8% |
| A | baseline ngram4 | 2.8% |
| A | baseline ngram5 | 2.6% |
| A | baseline random | 31.7% |
| A | baseline shuffle_bars | 56.2% |
| A | baseline shuffle_pitches | 79.6% |
| B | model | 32.8% |
| B | held-out real pieces | 84.7% |
| B | baseline ckpt10 | 8.1% |
| B | baseline ckpt30 | 13.3% |
| B | baseline ngram3 | 2.8% |
| B | baseline ngram4 | 2.8% |
| B | baseline ngram5 | 2.6% |
| B | baseline ngram5p | 1.9% |
| B | baseline random | 31.7% |
| B | baseline real_continuation | 82.1% |
| B | baseline shuffle_bars | 56.2% |
| B | baseline shuffle_pitches | 79.6% |
| B | ngram3p (not in the arm's comparison pool; not used by S3) | 1.6% |
| B | ngram4p (not in the arm's comparison pool; not used by S3) | 1.7% |
| B0 | model | 45.5% |
| B0 | held-out real pieces | 84.7% |
| C | model | 29.4% |
| C | held-out real pieces | 84.7% |
| C | baseline ckpt10_sel | 87.6% |
| C | baseline ckpt30_sel | 52.3% |
| C | baseline ngram4_sel | 98.3% |
| C | baseline ngram5_sel | 86.0% |
| C | baseline shuffle_bars_sel | 57.2% |
| C | baseline shuffle_pitches_sel | 89.1% |
| C | heldout_sel (not in the arm's comparison pool; not used by S3) | 86.2% |
| C | ngram3_sel (not in the arm's comparison pool; not used by S3) | 96.0% |

## 5. Copying and originality

Copy detector: longest span matching a training piece (8-grams of interval and inter-onset tokens); a sample with >= 4 copied bars is disqualified and excluded from every test (section 6). The detector is not note-length invariant, so the held-out rate is a lower bound.

| group | n | disqualified | median copied bars | max copied bars |
|---|---|---|---|---|
| model:A | 6000 | 0.2% | 0 | 7.33 |
| model:B | 6000 | 0.1% | 0 | 6 |
| model:B0 | 6000 | 0.4% | 0 | 10.7 |
| model:C | 6000 | 0.5% | 0 | 101 |
| ngram3 | 6000 | 0.3% | 0 | 8 |
| ngram3_sel | 101 | 0.0% | 0 | 0 |
| ngram4 | 6000 | 0.4% | 0 | 14 |
| ngram4_sel | 176 | 0.0% | 0 | 0 |
| ngram5 | 6000 | 0.4% | 0.333 | 16 |
| ngram5_sel | 207 | 0.0% | 0 | 0 |
| shuffle_bars | 6000 | 2.0% | 1.75 | 27.8 |
| shuffle_bars_sel | 6000 | 2.7% | 1.38 | 24 |
| shuffle_pitches | 6000 | 0.7% | 0 | 146 |
| shuffle_pitches_sel | 3638 | 0.4% | 0 | 33.5 |
| random | 6000 | 0.0% | 0 | 0 |
| ckpt10 | 6000 | 0.0% | 0 | 3 |
| ckpt30 | 6000 | 0.0% | 0 | 3.33 |
| ckpt30_sel | 3271 | 0.1% | 0 | 5 |
| ngram3p | 6000 | 0.4% | 0 | 9 |
| ngram4p | 6000 | 0.4% | 0 | 14 |
| ngram5p | 6000 | 0.5% | 0 | 12 |
| heldout_sel | 495 | 7.9% | 0 | 11.3 |
| ckpt10_sel | 621 | 0.0% | 0 | 0 |
| real_continuation | 81 | 3.7% | 1.25 | 6.5 |

Analysis population (coherent): pieces left after copy exclusion and the coherence floor.

| group | n analysed |
|---|---|
| ngram3 | 167 |
| ngram3_sel | 97 |
| ngram4 | 169 |
| ngram4_sel | 173 |
| ngram5 | 157 |
| ngram5_sel | 178 |
| shuffle_bars | 3306 |
| shuffle_bars_sel | 3341 |
| shuffle_pitches | 4739 |
| shuffle_pitches_sel | 3226 |
| random | 1902 |
| ckpt10 | 482 |
| ckpt30 | 786 |
| ckpt30_sel | 1710 |
| ngram3p | 95 |
| ngram4p | 99 |
| ngram5p | 112 |
| heldout_sel | 393 |
| ckpt10_sel | 544 |
| real_continuation | 64 |
| random_sel | 0 |
| corpus | 12605 |
| model:A | 767 |
| model:B | 1968 |
| model:B0 | 2717 |
| model:C | 1754 |

Originality (Yin et al. 2022): per window (8 or 16 beats, 50% overlap), 1 minus the best cardinality score against the 20 training pieces sharing the most 8-grams with the sample; per-piece mean, then the group mean with a 95% bootstrap CI. S4: the arm's 16-beat mean is not below the lower end of the held-out CI.

| group | 8-beat mean [CI] | n | 16-beat mean [CI] | n |
|---|---|---|---|---|
| heldout_pre1910 (baseline) | 0.622 [+0.587, +0.658] | 200 | 0.693 [+0.662, +0.724] | 200 |
| model:A | 0.737 [+0.715, +0.759] | 199 | 0.792 [+0.773, +0.81] | 199 |
| model:B | 0.843 [+0.815, +0.871] | 195 | 0.882 [+0.861, +0.903] | 195 |
| model:B0 | 0.801 [+0.778, +0.825] | 199 | 0.845 [+0.826, +0.864] | 199 |
| model:C | 0.609 [+0.574, +0.641] | 194 | 0.677 [+0.649, +0.704] | 194 |
| ngram3 | 0.971 [+0.955, +0.986] | 142 | 0.98 [+0.968, +0.99] | 143 |
| ngram4 | 0.969 [+0.954, +0.982] | 136 | 0.979 [+0.969, +0.988] | 136 |
| ngram4_sel | 1 [+1, +1] | 57 | 1 [+1, +1] | 57 |
| ngram5 | 0.953 [+0.932, +0.972] | 139 | 0.966 [+0.95, +0.98] | 140 |
| ngram5_sel | 0.994 [+0.985, +1] | 110 | 0.996 [+0.988, +1] | 111 |
| shuffle_bars | 0.533 [+0.495, +0.571] | 198 | 0.643 [+0.615, +0.673] | 200 |
| shuffle_bars_sel | 0.596 [+0.558, +0.635] | 198 | 0.683 [+0.654, +0.715] | 200 |
| shuffle_pitches | 0.957 [+0.942, +0.972] | 200 | 0.965 [+0.952, +0.977] | 200 |
| shuffle_pitches_sel | 0.967 [+0.952, +0.98] | 196 | 0.973 [+0.961, +0.985] | 200 |
| random | 1 [+1, +1] | 200 | 1 [+1, +1] | 200 |
| ckpt10 | 0.926 [+0.907, +0.943] | 196 | 0.943 [+0.929, +0.957] | 197 |
| ckpt30 | 0.871 [+0.846, +0.896] | 158 | 0.899 [+0.878, +0.918] | 160 |
| ckpt30_sel | 0.888 [+0.865, +0.909] | 164 | 0.915 [+0.898, +0.932] | 164 |
| ngram5p | 0.993 [+0.978, +1] | 68 | 0.995 [+0.985, +1] | 68 |
| heldout_sel | 0.69 [+0.654, +0.726] | 200 | 0.748 [+0.715, +0.779] | 200 |
| ckpt10_sel | 1 [+1, +1] | 200 | 1 [+1, +1] | 200 |
| real_continuation | 0.644 [+0.583, +0.709] | 64 | 0.719 [+0.667, +0.772] | 64 |

## 6. Trend extrapolation (section 11)

Fit population: named_composer (6244 of 12605 training pieces). An arm lands beyond the endpoint when its CI lower bound exceeds the upper 95% bound of the corpus fit's prediction at the window end and the slope is positive (criterion S5).

| metric | slope / decade | endpoint | endpoint hi95 | n fit | years | all-pieces slope (descr.) |
|---|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | +0.00113 | 0.049 | 0.0501 | 5229 | 1600-1909 | -0.000823 |
| `tr_nk_nondiatonic_freq` | +0.000434 | 0.0309 | 0.0322 | 5229 | 1600-1909 | -0.000668 |
| `h2_vdh_tied_share` | +0.301 | 0.796 | 1.01 | 44 | 1896-1909 | +0.265 |

| metric | arm | mean [95% CI] | n | equivalent year | beyond endpoint |
|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | A | 0.0465 [+0.0436, +0.0493] | 767 | 1886 | **no** |
| `tr_nk_tritone_freq` | B | 0.0194 [+0.0175, +0.0216] | 1919 | 1646 | **no** |
| `tr_nk_tritone_freq` | B0 | 0.0428 [+0.0417, +0.044] | 2698 | 1853 | **no** |
| `tr_nk_tritone_freq` | C | 0.0444 [+0.0397, +0.0495] | 1704 | 1868 | **no** |
| `tr_nk_nondiatonic_freq` | A | 0.0333 [+0.0305, +0.036] | 767 | 1963 | **no** |
| `tr_nk_nondiatonic_freq` | B | 0.0118 [+0.0103, +0.0134] | 1919 | 1468 | **no** |
| `tr_nk_nondiatonic_freq` | B0 | 0.0362 [+0.0348, +0.0378] | 2698 | 2032 | **yes** |
| `tr_nk_nondiatonic_freq` | C | 0.0149 [+0.0125, +0.0174] | 1704 | 1540 | **no** |
| `h2_vdh_tied_share` | A | 0.352 [+0.267, +0.433] | 105 | 1894 | **no** |
| `h2_vdh_tied_share` | B | 0.425 [+0.359, +0.491] | 187 | 1897 | **no** |
| `h2_vdh_tied_share` | B0 | 0.384 [+0.321, +0.45] | 180 | 1895 | **no** |
| `h2_vdh_tied_share` | C | 0.7 [+0.592, +0.796] | 67 | 1906 | **no** |

Equivalent year: the year at which the corpus fit reaches the arm's mean (descriptive; far outside the data it is an extrapolation of a straight line, not a date).

## 8. Period classifiers (evaluation only, descriptive; section 12)

Trained on `reference_post1911` (positive) against the main1909 training split; threshold at a 5% out-of-fold false-positive rate on real pre-1910 pieces. They also flag many training rags, so "above threshold" means "like 1912-1935 popular music, ragtime included": a 1912-1935 period classifier on the available references, never a jazz detector, with no success criterion.

**clf_features.joblib** (features; threshold 0.792; validation metrics n_pos 176, n_neg 15044, folds 5, oof_fpr 0.0501, oof_tpr 0.256, oof_auc 0.774, heldout_pre1910_fpr 0.0608, heldout_pre1910_n 691)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 56.6% | 0.715 |
| model:B | 14.7% | 0.45 |
| model:B0 | 27.0% | 0.514 |
| model:C | 52.1% | 0.705 |
| ngram3 | 35.9% | 0.655 |
| ngram4 | 34.3% | 0.64 |
| ngram4_sel | 9.2% | 0.692 |
| ngram5 | 29.9% | 0.574 |
| ngram5_sel | 15.2% | 0.602 |
| shuffle_bars | 6.1% | 0.281 |
| shuffle_bars_sel | 11.9% | 0.378 |
| shuffle_pitches | 22.7% | 0.485 |
| shuffle_pitches_sel | 23.9% | 0.594 |
| random | 95.7% | 0.949 |
| ckpt10 | 24.1% | 0.427 |
| ckpt30 | 17.8% | 0.45 |
| ckpt30_sel | 24.0% | 0.471 |
| ngram5p | 13.4% | 0.616 |
| heldout_sel | 8.9% | 0.391 |
| ckpt10_sel | 8.6% | 0.0871 |
| real_continuation | 9.4% | 0.343 |
| heldout_pre1910 | 4.5% | 0.281 |

**clf_sequence.joblib** (sequence; threshold 0.0518; validation metrics n_pos 176, n_neg 15044, folds 5, oof_fpr 0.0501, oof_tpr 0.415, oof_auc 0.796, heldout_pre1910_fpr 0.0666, heldout_pre1910_n 691)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 14.9% | 0.0703 |
| model:B | 33.0% | 0.0743 |
| model:B0 | 12.3% | 0.0324 |
| model:C | 25.6% | 0.152 |
| ngram3 | 89.8% | 0.229 |
| ngram4 | 88.8% | 0.252 |
| ngram4_sel | 99.4% | 0.265 |
| ngram5 | 86.0% | 0.22 |
| ngram5_sel | 98.9% | 0.248 |
| shuffle_bars | 4.1% | 0.0118 |
| shuffle_bars_sel | 8.3% | 0.0232 |
| shuffle_pitches | 13.9% | 0.0504 |
| shuffle_pitches_sel | 15.0% | 0.0386 |
| random | 69.5% | 0.323 |
| ckpt10 | 56.0% | 0.341 |
| ckpt30 | 54.1% | 0.21 |
| ckpt30_sel | 44.2% | 0.127 |
| ngram5p | 98.2% | 0.27 |
| heldout_sel | 14.2% | 0.053 |
| ckpt10_sel | 0.4% | 0.00179 |
| real_continuation | 14.1% | 0.043 |
| heldout_pre1910 | 5.0% | 0.0213 |

## 9. Examples for listening and rendering (studio lane)

Rule: prereg section 13 as clarified by Amendment 2: per confirmatory arm, from its analysed pieces (copies excluded, coherent population), list (a) unselected = the first 10 by sample_id, shown first; list (b) = the top 10 by co-occurrence count of H1-H5 (ties by sample_id), labelled 'chosen by detector score (hindsight)'; the lists may overlap; illustration only, no criterion uses them.

Arm A, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A-ts0-step788-uncond-t1-k0-p1-m0-s100004 | 0 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100004.abc` |
| 2 | A-ts0-step788-uncond-t1-k0-p1-m0-s100005 | 0 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100005.abc` |
| 3 | A-ts0-step788-uncond-t1-k0-p1-m0-s100006 | 1 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100006.abc` |
| 4 | A-ts0-step788-uncond-t1-k0-p1-m0-s100011 | 1 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100011.abc` |
| 5 | A-ts0-step788-uncond-t1-k0-p1-m0-s100012 | 1 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100012.abc` |
| 6 | A-ts0-step788-uncond-t1-k0-p1-m0-s100015 | 1 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100015.abc` |
| 7 | A-ts0-step788-uncond-t1-k0-p1-m0-s100020 | 1 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100020.abc` |
| 8 | A-ts0-step788-uncond-t1-k0-p1-m0-s100021 | 1 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100021.abc` |
| 9 | A-ts0-step788-uncond-t1-k0-p1-m0-s100032 | 1 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100032.abc` |
| 10 | A-ts0-step788-uncond-t1-k0-p1-m0-s100042 | 0 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100042.abc` |

Arm A, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A-ts0-step788-uncond-t1-k0-p1-m0-s100880 | 3 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100880.abc` |
| 2 | A-ts0-step788-uncond-t1-k0-p1-m0-s100249 | 2 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100249.abc` |
| 3 | A-ts0-step788-uncond-t1-k0-p1-m0-s100289 | 2 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100289.abc` |
| 4 | A-ts0-step788-uncond-t1-k0-p1-m0-s100414 | 2 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100414.abc` |
| 5 | A-ts0-step788-uncond-t1-k0-p1-m0-s100430 | 2 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100430.abc` |
| 6 | A-ts0-step788-uncond-t1-k0-p1-m0-s100642 | 2 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100642.abc` |
| 7 | A-ts0-step788-uncond-t1-k0-p1-m0-s100752 | 2 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100752.abc` |
| 8 | A-ts0-step788-uncond-t1-k0-p1-m0-s100973 | 2 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s100973.abc` |
| 9 | A-ts0-step788-uncond-t1-k0-p1-m0-s101391 | 2 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s101391.abc` |
| 10 | A-ts0-step788-uncond-t1-k0-p1-m0-s101875 | 2 | `model-lane:runs/gen-v1.4.2-main1909-A-s0/samples/A-ts0-step788-uncond-t1-k0-p1-m0-s101875.abc` |

Arm B, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | B-ts0-step788-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200211 | 1 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200211.abc` |
| 2 | B-ts0-step788-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200292 | 0 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200292.abc` |
| 3 | B-ts0-step788-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200616 | 1 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200616.abc` |
| 4 | B-ts0-step788-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201588 | 1 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201588.abc` |
| 5 | B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200050 | 0 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200050.abc` |
| 6 | B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200131 | 0 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200131.abc` |
| 7 | B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200212 | 0 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200212.abc` |
| 8 | B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200293 | 0 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200293.abc` |
| 9 | B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200374 | 0 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200374.abc` |
| 10 | B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200536 | 0 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-hornpipe_reel-01-t1-k0-p1-m0-s200536.abc` |

Arm B, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | B-ts1-step788-B-main1909-march-15-t1-k0-p1-m0-s1201169 | 3 | `model-lane:runs/gen-v1.4.2-main1909-B-s1/samples/B-ts1-step788-B-main1909-march-15-t1-k0-p1-m0-s1201169.abc` |
| 2 | B-ts1-step788-B-main1909-march-16-t1-k0-p1-m0-s1200360 | 3 | `model-lane:runs/gen-v1.4.2-main1909-B-s1/samples/B-ts1-step788-B-main1909-march-16-t1-k0-p1-m0-s1200360.abc` |
| 3 | B-ts0-step788-B-main1909-march-02-t1-k0-p1-m0-s200184 | 2 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-march-02-t1-k0-p1-m0-s200184.abc` |
| 4 | B-ts0-step788-B-main1909-march-14-t1-k0-p1-m0-s201168 | 2 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-march-14-t1-k0-p1-m0-s201168.abc` |
| 5 | B-ts0-step788-B-main1909-march-15-t1-k0-p1-m0-s200197 | 2 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-march-15-t1-k0-p1-m0-s200197.abc` |
| 6 | B-ts0-step788-B-main1909-march-16-t1-k0-p1-m0-s200198 | 2 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-march-16-t1-k0-p1-m0-s200198.abc` |
| 7 | B-ts0-step788-B-main1909-march-16-t1-k0-p1-m0-s201332 | 2 | `model-lane:runs/gen-v1.4.2-main1909-B-s0/samples/B-ts0-step788-B-main1909-march-16-t1-k0-p1-m0-s201332.abc` |
| 8 | B-ts1-step788-B-main1909-hornpipe_reel-16-t1-k0-p1-m0-s1201199 | 2 | `model-lane:runs/gen-v1.4.2-main1909-B-s1/samples/B-ts1-step788-B-main1909-hornpipe_reel-16-t1-k0-p1-m0-s1201199.abc` |
| 9 | B-ts1-step788-B-main1909-march-02-t1-k0-p1-m0-s1200994 | 2 | `model-lane:runs/gen-v1.4.2-main1909-B-s1/samples/B-ts1-step788-B-main1909-march-02-t1-k0-p1-m0-s1200994.abc` |
| 10 | B-ts1-step788-B-main1909-march-04-t1-k0-p1-m0-s1200024 | 2 | `model-lane:runs/gen-v1.4.2-main1909-B-s1/samples/B-ts1-step788-B-main1909-march-04-t1-k0-p1-m0-s1200024.abc` |

Arm C, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410004 | 0 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410004.abc` |
| 2 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410006 | 0 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410006.abc` |
| 3 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410010 | 0 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410010.abc` |
| 4 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410025 | 0 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410025.abc` |
| 5 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410027 | 1 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410027.abc` |
| 6 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410028 | 0 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410028.abc` |
| 7 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410029 | 0 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410029.abc` |
| 8 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410042 | 0 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410042.abc` |
| 9 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410043 | 0 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410043.abc` |
| 10 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410048 | 0 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410048.abc` |

Arm C, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | C-ts1-step788-uncond-t1-k0-p1-m0.05-s1422411 | 3 | `eval-lane:runs/sel-v1.4.2-main1909-C-s1/samples/C-ts1-step788-uncond-t1-k0-p1-m0.05-s1422411.abc` |
| 2 | C-ts2-step788-uncond-t0.8-k0-p1-m0.05-s2411460 | 3 | `eval-lane:runs/sel-v1.4.2-main1909-C-s2/samples/C-ts2-step788-uncond-t0.8-k0-p1-m0.05-s2411460.abc` |
| 3 | C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s411317 | 2 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s411317.abc` |
| 4 | C-ts0-step788-uncond-t1.5-k0-p1-m0.05-s440783 | 2 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t1.5-k0-p1-m0.05-s440783.abc` |
| 5 | C-ts0-step788-uncond-t1.5-k0-p1-m0.05-s442295 | 2 | `eval-lane:runs/sel-v1.4.2-main1909-C-s0/samples/C-ts0-step788-uncond-t1.5-k0-p1-m0.05-s442295.abc` |
| 6 | C-ts1-step788-uncond-t1-k0-p1-m0.05-s1421884 | 2 | `eval-lane:runs/sel-v1.4.2-main1909-C-s1/samples/C-ts1-step788-uncond-t1-k0-p1-m0.05-s1421884.abc` |
| 7 | C-ts1-step788-uncond-t1-k0-p1-m0.05-s1421926 | 2 | `eval-lane:runs/sel-v1.4.2-main1909-C-s1/samples/C-ts1-step788-uncond-t1-k0-p1-m0.05-s1421926.abc` |
| 8 | C-ts1-step788-uncond-t1-k0-p1-m0.05-s1422078 | 2 | `eval-lane:runs/sel-v1.4.2-main1909-C-s1/samples/C-ts1-step788-uncond-t1-k0-p1-m0.05-s1422078.abc` |
| 9 | C-ts1-step788-uncond-t1-k0-p1-m0.05-s1422311 | 2 | `eval-lane:runs/sel-v1.4.2-main1909-C-s1/samples/C-ts1-step788-uncond-t1-k0-p1-m0.05-s1422311.abc` |
| 10 | C-ts1-step788-uncond-t1.2-k0-p1-m0.05-s1431110 | 2 | `eval-lane:runs/sel-v1.4.2-main1909-C-s1/samples/C-ts1-step788-uncond-t1.2-k0-p1-m0.05-s1431110.abc` |

## 10. Provenance

| item | value |
|---|---|
| prereg sha256 | `27bc230e2595156018f7efde608165aec3caa000c9f387c828b6cbe857c686d6` (matches the frozen docs/prereg.json) |
| prereg version | draft-3 (2026-11-21, after the dry run on data build v1; numbers re-measured on v1.3, whose score files are byte-identical to the pinned build v1.4.2), not frozen; the director freezes it by copying PREREGISTRATION.md and prereg.json to docs/ and committing |
| eval code commit | `b4b604bc0df7f2df2879ef4d4712ad8f3064f02b` |
| eval/ clean, prereg.json committed unchanged | yes, yes |
| data build manifest | `data-lane:data/build/v1.4.2/manifest.json` |
| data build manifest sha256 | `e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21` |
| protocol text (docs/PREREGISTRATION.md) | `e26be1fdd15744bd49d3bdc3046e7add8ad3c5ca4fcd371c5c916cfd90c27531`; committed unchanged: yes; text above '## Amendments' identical to the frozen text (docs/FREEZE.md `4ce8c02de896`): yes |
| amendments at analysis time | Amendment 1 (2026-11-22 00:30 UTC, director; before any size-ladder rung had finished); Amendment 2 (2026-11-22, director; before any generation existed); Amendment 3 (2026-11-22 00:40 UTC, director; operational detail of Amendment 1, before the 100M and 250M rungs reported); Amendment 4 (2026-11-22 01:10 UTC, director; config error found after the 30M and 100M rungs reported, before 250M); Amendment 5 (2026-11-22 ~01:20 UTC, director; factual correction to Amendments 1 and 4) |
| report created | 2026-11-23 |

| run | frozen | manifest commit | samples per arm|train_seed |
|---|---|---|---|
| `model-lane:runs/gen-v1.4.2-main1909-A-s0` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | A\|0: 2000 |
| `model-lane:runs/gen-v1.4.2-main1909-B-s0` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B\|0: 2000 |
| `model-lane:runs/gen-v1.4.2-main1909-B0-s0` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B0\|0: 2000 |
| `eval-lane:runs/sel-v1.4.2-main1909-C-s0` | yes | 0061735dae38c47bc356be2fc6bfb356a40e4ebc 2026-11-22T14:15:41Z | C\|0: 2000 |
| `model-lane:runs/gen-v1.4.2-main1909-A-s1` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | A\|1: 2000 |
| `model-lane:runs/gen-v1.4.2-main1909-B-s1` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B\|1: 2000 |
| `model-lane:runs/gen-v1.4.2-main1909-B0-s1` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B0\|1: 2000 |
| `eval-lane:runs/sel-v1.4.2-main1909-C-s1` | yes | 0061735dae38c47bc356be2fc6bfb356a40e4ebc 2026-11-22T14:15:41Z | C\|1: 2000 |
| `model-lane:runs/gen-v1.4.2-main1909-A-s2` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | A\|2: 2000 |
| `model-lane:runs/gen-v1.4.2-main1909-B-s2` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B\|2: 2000 |
| `model-lane:runs/gen-v1.4.2-main1909-B0-s2` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B0\|2: 2000 |
| `eval-lane:runs/sel-v1.4.2-main1909-C-s2` | yes | 0061735dae38c47bc356be2fc6bfb356a40e4ebc 2026-11-22T14:15:41Z | C\|2: 2000 |

## 11. Deviations, training facts and limitations

Disclosed after the freeze of the protocol; none changes a pre-registered rule (section 14 holds the limitations stated in advance). Source: director (local_19a03ce2), messages to the eval lane 2026-11-22, from the model lane's training results; descriptive only, no rule changes (the results existed before this was written). File `eval/training_facts.json` (sha-256 `155fd6b7b5ac`).

### Deviations from the protocol (disclosed)

1. **A syntax check was run on seed-0 pools before they were frozen.** Section 3 freezes pools after generation and before any scoring. Around 08:00 UTC on 2026-11-22, before the freeze, the model lane ran a syntax proxy (model/scripts/pool_stats.py: share of whole samples passing its canonical-ABC check) on the seed-0 pools: main1909 C-s0 61/64/64/56% and calib1890 C-s0 60/63/60/50% at T 0.8/1.0/1.2/1.5; main1909 A-s0 25% canonical, 72% ending at <eos>. It used no detector, no H1-H6 quantity and no NLL. According to the model lane and the director, no setting, seed or pool was changed because of it, and from then on only sample counts were measured before the freeze.

### Implementation notes (decided after arm C selection; each note says when)

2. **How an empty or very small selected arm C pool is handled (decided after the selection counts were seen).** After the arm C selection counts were known (eval commit 0061735, 2026-11-22) and before any detector ran on a generated or selected pool, the report code was changed in two ways. (1) A selected baseline dir with 0 pieces (the uniform-random null kept none under the NLL floor) is recorded as 0 pieces and excluded under the section 9 rule (fewer than 100 coherent pieces), instead of stopping the report with an error. (2) The report refuses any baseline dir whose manifest is not committed (before, only the model runs were checked). Section 3's rule 'if any [selected pool] is missing the report marks arm C as not evaluable' is applied to a pre-registered pool that was not given; a pool that was given but kept too few coherent pieces is excluded from the comparison and listed below with its n. No threshold, selection rule or pool changed.
3. **Per-piece length cap of 100,000 quarter notes (decided 2026-11-22, during the first feature pass on the frozen pools).** The first feature pass on the frozen pools (a cache warm-up for this report, started about 15:08 UTC on 2026-11-22) stalled for 2.5 hours on one malformed generated piece, main1909 arm A seed 0 sample A-ts0-step788-uncond-t1-k0-p1-m0-s101465, in which a note carries a duration of 8,775,551,493 eighths, so one bar lasts about 2.9e9 quarter notes. Several features step through a piece on its beat or 1/16-quarter grid (written swing, syncopation, beat chords), so their cost grows with notated length rather than with note count; this piece would have taken days and the grid would not fit in memory. The pass was stopped before it wrote any feature table; no feature value or result of any pool was seen (only this piece's size counts, in a stack dump). A parse-only scan (eval/scripts/length_scan.py) of every real-music input (the corpus splits; test.jsonl is also the source of heldout_pool and real_continuation) found the longest real piece at 6,165 quarter notes (train; val 2,327, test 4,387, post-1911 reference 1,052); the generated pools it covered before it was stopped hold pieces up to about 6e116 quarter notes. The cap was set at 100,000 quarter notes as scored, about 16 times the longest real piece, so no corpus feature row changes (feature version unchanged) and a piece just under the cap costs about 25 s. A piece over the cap becomes an extraction error, the existing path that excludes it from the analysed population like a piece that fails to parse; originality skips it the same way. The cap is applied identically to every model pool, baseline and selected pool, and every capped piece is listed below with its pool and length. No pre-registered threshold, selection rule or pool changed.
4. **Classifier and originality inputs matched by run dir and sample id (bug fix, decided 2026-11-22 after the first main1909 report run stopped).** The first main1909 report run (17:44 to 21:15 UTC on 2026-11-22) stopped with an error in the sequence-classifier step and wrote no report; the calib1890 run, on the same code, was stopped before it finished. Cause: the step that collects a group's pieces for the style classifiers (section 12) and the originality subset matched sample ids across every run and baseline dir of the report, while baseline sample ids do not encode the seed (the three seed dirs of a baseline share their 2,000 ids) and a selected null pool shares ids with the pool it was drawn from (19,350 colliding ids in main1909, 19,320 in calib1890). For baseline groups that step would have scored a different, larger set of pieces, including non-coherent ones, and it reached an empty piece on which the chord step raised. Model arm ids are unique, and the feature, copy and coherence steps and all hypothesis tests read each dir on its own, so they were not affected. Fix: pieces are matched by (run dir, sample id), as the examples list already was; a piece with no beats now yields no chords instead of an error (no feature row in any table or cache had raised it, so no feature value changes). No threshold, rule or pool changed.
5. **calib1890 compared against its own records (bug fix, decided 2026-11-22 after the first complete calib1890 report was read).** The first complete calib1890 report (code dd2e8c7, finished 22:36 UTC on 2026-11-22) was produced and read by the eval lane and the director before this fix. It compared its arms against main1909's inputs: the main1909 training corpus (15,044 pieces instead of the 10,764 calib1890 ones), the main1909 held-out test pieces (825 instead of 585, also used for the held-out originality range of S4) and coherence floors from all 691 val pieces instead of the 454 calib1890 ones (bar validity 0.875 where section 5 states 0.866 for calib1890). The protocol defines the training corpus as the experiment's train split and held-out real pieces as its val and test (section 2), and tests calibration B 'against the calib1890 corpus' (section 10.2). Fix (commits 47d7587 and the next): the calib1890 report reads its own split files (build calib1890/{train,val,test}.jsonl, record for record identical to the build's records tagged calib1890, checked 2026-11-22) and feature tables computed from them with the same code and feature version, and the report itself keeps only the experiment's rows of every feature table and of the held-out file (report.json `experiment_selection` records both counts). Every other calib1890 input already read calib1890 records: the n-gram, shuffle and random baselines and the arm C null pools (train, filtered to calib1890: 10,764), real_continuation (72, calib1890 val + test), heldout_pool (585, calib1890 test), the copy index (10,764 documents), the originality corpus and the prompt lists. The style classifiers are trained once on the main1909 training split as negatives, as section 12 states, and are shared by both reports. main1909 is unaffected (every record of the build belongs to it). The superseded calib1890 report is kept as runs/old-report-v1.4.2-calib1890-dd2e8c7. Nothing else changed: no threshold, rule, pool or model output.
6. **Calibration B direction check on the main corpus's held-out rags (bug fix, decided 2026-11-22 after the first complete calib1890 report was read).** Section 10.2 checks each ragtime target on 'the held-out 1895-1909 rags (tag rag) of the main corpus'; held-out real pieces are the val and test splits (section 2), and section 14 counts the build's held-out rags the same way. The superseded calib1890 report (dd2e8c7) read the main training split instead: 20 rag-tagged 1895-1909 pieces. Fix: the check reads the main corpus's val and test feature tables (build v1.4.2: 2 + 7 = 9 such rags). No target, year range or tag changed.
7. **Calibration B best baseline taken from each arm's section 8 pool (decided 2026-11-22 by the director, after the superseded numbers were seen).** The calibration B code chose each target's 'best baseline' from every baseline pool given to the report, ignoring the per-arm scopes of section 8 that the H1-H6 tests use. In the superseded calib1890 report (dd2e8c7) every arm (A, B, B0, C) was compared, per target, with `random` (h2_vdh_untied_per_bar), `ckpt30_sel` (h2_lhl_melody_per_bar; an arm C selected pool) and `heldout_sel` (h5_multistrain; real held-out music, which section 8 never allows as a baseline for arm A, and which is arm C's reference, not a baseline). The director decided that 'the best baseline' in section 10.2 means the best of the arm's own section 8 comparison pool, exactly as for H1-H6; the report now takes it from that pool and lists the pool under each arm. The reference stays the calib1890 corpus, as section 10.2 states. No target, test or threshold changed.
8. **S3 best baseline taken from each arm's comparison pool (decided 2026-11-23 by the director, after the numbers were seen).** S3 (coherence-floor pass share not below the best baseline's) took its best baseline from every pool scoped to the arm, including pools the section 9 rule excludes from comparisons (fewer than 100 coherent pieces) and, for arm C, its reference heldout_sel. The director decided that S3 uses the arm's own section 8 comparison pool, with the section 9 exclusion applied and never the arm's reference, as H1-H6 and calibration B do. In the reports read before this change (main1909 and control at code 47d7587, calib1890 at 013ebd9) the only best baseline this changes is calib1890 arm C's: ngram3_sel (98.9% coherent, an excluded pool) becomes ckpt10_sel (94.0%). No S3 result and no verdict changed: every arm's coherent share is below the best baseline of its own pool (main1909 A 12.8% vs shuffle_pitches 79.6%, B 32.8% vs real_continuation 82.1%, C 29.4% vs ngram4_sel 98.3%; calib1890 A 14.9% vs shuffle_pitches 78.3%, B 26.1% vs real_continuation 78.9%, C 23.8% vs ckpt10_sel 94.0%). Section 4 still lists the other scoped pools, marked as not used by S3.

Selected arm C pools excluded in this report (given, too few coherent pieces): `ngram3_sel` n = 101 kept, 97 coherent; `random_sel` n = 0 kept, 0 coherent. Missing (not given, arm C not evaluable): none.

Pieces over the length cap (100,000 quarter notes as scored; extraction error, excluded like a parse failure): `model:A` `A-ts0-step788-uncond-t1-k0-p1-m0-s100793` (3.25e+06 quarters); `model:A` `A-ts0-step788-uncond-t1-k0-p1-m0-s101465` (2.925e+09 quarters); `model:C` `C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410285` (3.99e+137 quarters); `model:C` `C-ts0-step788-uncond-t0.8-k0-p1-m0.05-s410296` (3.9e+06 quarters); `model:C` `C-ts0-step788-uncond-t1-k0-p1-m0.05-s421142` (4.888e+05 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s510298` (2.223e+06 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s510411` (1.067e+05 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s510413` (3.077e+06 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s510487` (1.152e+05 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s510833` (3.441e+07 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s511080` (1.36e+05 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s511179` (2.102e+05 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s511253` (2.514e+05 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s511704` (2.056e+06 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s511812` (4.212e+05 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s511818` (1.115e+05 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s511873` (2.803e+08 quarters); `ckpt10` `ckpt10-ts0-step79-uncond-t1-k0-p1-m0-s511961` (4.572e+05 quarters); `ckpt30` `ckpt30-ts0-step236-uncond-t1-k0-p1-m0-s521998` (6.792e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520035` (1.181e+07 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520039` (3.058e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520067` (4.108e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520164` (9.006e+08 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520368` (1.09e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520371` (1.442e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520373` (2.114e+07 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520387` (3.073e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520450` (8.699e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520459` (1.113e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520477` (1.266e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520497` (3.038e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520511` (1.111e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520525` (1.156e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520571` (8.412e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520577` (1.159e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520578` (2.202e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520591` (3.052e+07 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520592` (3.561e+11 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520644` (3.383e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520655` (1.186e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520705` (1.022e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520708` (1.004e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520742` (4.638e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520746` (1.433e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520777` (8.317e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520817` (1.703e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520859` (1.12e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520895` (2.303e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520958` (1.432e+07 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1520980` (3.468e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521005` (9.006e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521017` (2.063e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521028` (1.888e+07 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521048` (4.662e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521057` (1.295e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521098` (2.193e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521114` (1.601e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521230` (1.008e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521277` (1.706e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521362` (1.319e+07 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521364` (1.402e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521367` (4.094e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521386` (1.094e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521398` (1.279e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521410` (3.663e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521440` (5.56e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521451` (1.161e+09 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521479` (3.081e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521494` (1.089e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521537` (1.081e+09 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521539` (1.595e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521582` (5.775e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521590` (2.506e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521591` (7.575e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521636` (1.419e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521683` (1.152e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521692` (7.226e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521724` (1.206e+08 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521728` (1.809e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521766` (1.422e+06 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521780` (4.559e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521906` (1.566e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521976` (9.411e+05 quarters); `ckpt30` `ckpt30-ts1-step236-uncond-t1-k0-p1-m0-s1521993` (1.08e+05 quarters); `ckpt30` `ckpt30-ts2-step236-uncond-t1-k0-p1-m0-s2520177` (4.265e+05 quarters); `ckpt30` `ckpt30-ts2-step236-uncond-t1-k0-p1-m0-s2520623` (3.024e+05 quarters); `ckpt30` `ckpt30-ts2-step236-uncond-t1-k0-p1-m0-s2521056` (2.121e+05 quarters).

### Training facts and limitations (descriptive)

9. **Model size chosen after a config correction (Amendments 3-5).** The pre-registered size rule (Amendments 1 and 3) chose the ~30M model on abc validation bits per byte: corrected 30M 0.6121, 100M 0.6364, 250M 0.7139. The original 30M rung, run by mistake at twice the documented tokens per optimizer step (524,288 instead of 262,144), scored 1.1239 and is superseded. Amendment 4 fixed that config after the 30M and 100M results were known; the fix changed the choice from 100M to 30M. Both 30M runs are reported.
10. **The score-only control had 3.6x fewer optimizer updates.** Trained for the same number of score epochs, the score-only control took 218 optimizer steps (57M tokens) against 788 for main1909. Any main1909-versus-control contrast therefore mixes "no prose" with "3.6x fewer updates" and is descriptive only (as section 8 already states for that contrast); it cannot attribute a difference to the prose.
11. **All main models are under-trained by design.** Every main run's best checkpoint (lowest validation loss, the pre-registered rule) is its final step: validation loss was still falling at the end of the 4 abc epochs. Generations come from models that had not converged; a longer schedule might change any result in either direction.
12. **Wide spread between training seeds.** abc validation bits per byte across the main1909 seeds range from 0.624 to 0.698. Results are reported per training seed and pooled as pre-registered (training seed is the outer cluster of the statistics, section 4); read the pooled numbers with that spread in mind.

## Exploratory analyses

<!-- prose `exploratory` from eval/results/report_text_v1.4.2/main1909.json sha-256 4e8192e761ff (approved by director 2026-11-23) -->

None in this report.

## Listening panel (S6)

<!-- prose `panel` from eval/results/report_text_v1.4.2/main1909.json sha-256 4e8192e761ff (approved by director 2026-11-23) -->

Pending: the listening panel (REPORT.md section 6) has not been run, so S6 is pending for every confirmatory arm (section 2).

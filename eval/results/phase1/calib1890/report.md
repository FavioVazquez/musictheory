# Evaluation report: experiment `calib1890`

Created 2026-11-23 by `eval report`; rendered by `eval render` from report.json (every number below is copied from it).

> **Pre-registered analysis.** Frozen runs, the pinned data build and the committed protocol (provenance in section 10).

> **Disclosed deviations from the protocol (1):** A syntax check was run on seed-0 pools before they were frozen (section 11).

Notes from the run:

- baseline random_sel: eval-lane:runs/sel-v1.4.2-calib1890-random-s0 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v1.4.2-calib1890-random-s1 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v1.4.2-calib1890-random-s2 holds 0 pieces
- baseline ngram3_sel: 88 coherent pieces < 100; excluded from comparisons
- baseline ngram5_sel: 89 coherent pieces < 100; excluded from comparisons
- baseline ngram3p: 60 coherent pieces < 100; excluded from comparisons
- baseline ngram4p: 63 coherent pieces < 100; excluded from comparisons
- baseline ngram5p: 57 coherent pieces < 100; excluded from comparisons
- baseline random_sel: 0 coherent pieces < 100; excluded from comparisons

Amendments to the protocol in force: Amendment 1 (2026-11-22 00:30 UTC, director; before any size-ladder rung had finished); Amendment 2 (2026-11-22, director; before any generation existed); Amendment 3 (2026-11-22 00:40 UTC, director; operational detail of Amendment 1, before the 100M and 250M rungs reported); Amendment 4 (2026-11-22 01:10 UTC, director; config error found after the 30M and 100M rungs reported, before 250M); Amendment 5 (2026-11-22 ~01:20 UTC, director; factual correction to Amendments 1 and 4)

## 1. Summary

- **Arm A** (n = 887 analysed samples) shows proto-features only: at least one hypothesis is supported but not all criteria are met. Section 10.1 allows wording such as "more syncopated than its corpus", never "invented". Supported among H1-H5: H3 (extended and jazz-type harmony).
- **Arm B** (n = 1566 analysed samples) shows no elevation over its corpus and baselines. Supported among H1-H5: none.
- **Arm C** (n = 1415 analysed samples) shows proto-features only: at least one hypothesis is supported but not all criteria are met. Section 10.1 allows wording such as "more syncopated than its corpus", never "invented". Supported among H1-H5: none.
  - H6 is supported, but S3 or S4 is not met.
- Descriptive arms (not confirmatory): B0; see section 3.
- **Calibration B**, arm A: every kept ragtime target supported: no (S3 and S4 are read from the same arm's checklist).
- **Calibration B**, arm B: every kept ragtime target supported: no (S3 and S4 are read from the same arm's checklist).
- **Calibration B**, arm B0: every kept ragtime target supported: no (S3 and S4 are read from the same arm's checklist).
- **Calibration B**, arm C: every kept ragtime target supported: no (S3 and S4 are read from the same arm's checklist).
- Read every result with the deviations and training limitations in section 11 (A syntax check was run on seed-0 pools before they were frozen; How an empty or very small selected arm C pool is handled (decided after the selection counts were seen); Per-piece length cap of 100,000 quarter notes (decided 2026-11-22, during the first feature pass on the frozen pools); Classifier and originality inputs matched by run dir and sample id (bug fix, decided 2026-11-22 after the first main1909 report run stopped); calib1890 compared against its own records (bug fix, decided 2026-11-22 after the first complete calib1890 report was read); Calibration B direction check on the main corpus's held-out rags (bug fix, decided 2026-11-22 after the first complete calib1890 report was read); Calibration B best baseline taken from each arm's section 8 pool (decided 2026-11-22 by the director, after the superseded numbers were seen); S3 best baseline taken from each arm's comparison pool (decided 2026-11-23 by the director, after the numbers were seen); Model size chosen after a config correction (Amendments 3-5); The score-only control had 3.6x fewer optimizer updates; All main models are under-trained by design; Wide spread between training seeds).

<!-- prose `summary` from eval/results/report_text_v1.4.2/calib1890.json sha-256 24ee8d5d4718 (approved by director 2026-11-23) -->

Arm A shows proto-features only: of H1-H5 only H3 (extended and jazz-type harmony) is supported, with `h3_extended_beat_share` 0.114 against 0.0224 in the calib1890 training corpus and 0.0931 in the best baseline (ckpt10). Its analysed sample is a small coherent fraction, 887 of 6000 generated samples (14.9% of non-copy samples pass both coherence floors), and its secondary metrics also show more five-pitch-class sonorities (`h3_five_pc_sonority_share` 0.144 against 0.0648) and more polytonal windows (`h6_polytonal_window_share` 0.0848 against 0.0134) than its corpus (descriptive, no test). Arm B, the most coherent confirmatory arm (n = 1566; 26.1% of non-copy samples coherent), shows no elevation over its corpus and baselines. Arm C shows proto-features only: none of H1-H5 is supported, and H6 (coherent modernism) is supported but, with S3 and S4 not met, this is not "coherent post-tonal drift". S3 is not met for any arm: coherent shares are 14.9% (A), 26.1% (B) and 23.8% (C) against 83.9% for held-out real pieces. Calibration B (section 10.2) is "no" for every arm, so "reinvented ragtime-like music" is not claimed: in arm A, melodic LHL syncopation is above the calib1890 corpus (83.5 against 0.535) but not significantly above its best baseline (ckpt30, p 0.069), and the untied 121-pattern rate and multi-strain form are below the corpus. The listening panel (S6) is pending.

## 2. Success checklist (PREREGISTRATION.md section 10.1)

| # | criterion | arm A | arm B | arm C |
|---|---|---|---|---|
| S1 | at least 3 of H1-H5 supported | no | no | no |
| S2 | co-occurrence above held-out real pieces and every baseline | no | no | no |
| S3 | coherence-floor pass share not below the best baseline's | no | no | no |
| S4 | copies excluded; 16-beat originality within or above the held-out range | yes | yes | no |
| S5 | beyond 1909 ragtime (trend endpoint, or H4 supported) | no | no | no |
| S6 | listening panel median year after 1910 | pending | pending | pending |
| H6 | coherent modernism (reported separately) | no | no | yes |
|  | **verdict without the panel** | **proto-features only** | **no elevation over corpus/baselines** | **proto-features only** |

## 3. Hypotheses H1-H6

Model minus comparison, one-sided permutation p (Holm across H1-H6 within each comparison), clustered bootstrap 95% CI of the difference, Cliff's delta. A hypothesis is supported only if both comparisons have Holm p < 0.05 and a CI above 0.

### Arm A (confirmatory; n = 887; reference: training corpus; baseline pool: ckpt10, ckpt30, ngram3, ngram4, ngram5, random, shuffle_bars, shuffle_pitches)

Comparison pool (section 8): the unconditional baselines only (n-gram orders 3-5, bar-shuffled, pitch-shuffled, uniform random, and ckpt10/ckpt30 when the model lane provides them); no real-music pool.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0303 | 0.0984 | -0.0681 | [-0.0776, -0.0562] | -0.211 | 1.000 | 1.000 | shuffle_pitches | 0.0967 | -0.0664 | [-0.0771, -0.0538] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 83.5 | 0.535 | +83 | [+13.9, +178] | +0.419 | <0.001 | <0.001 | ckpt30 | 40.1 | +43.4 | [-26.1, +130] | 0.345 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.114 | 0.0224 | +0.0921 | [+0.0833, +0.101] | +0.437 | <0.001 | <0.001 | ckpt10 | 0.0931 | +0.0214 | [+0.0111, +0.0312] | <0.001 | **yes** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000451 | -0.000451 | [-0.000901, -0.000113] | -0.000451 | 1.000 | 1.000 | ngram3 | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.00338 | 0.0797 | -0.0763 | [-0.0834, -0.0684] | -0.0763 | 1.000 | 1.000 | shuffle_pitches | 0.00538 | -0.002 | [-0.00642, +0.00415] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.244 | 0.181 | +0.0629 | [+0.0559, +0.0693] | +0.544 | <0.001 | <0.001 | random | 0.404 | -0.159 | [-0.167, -0.151] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.00804 | 0.0145 |
| H1 | `h1_piece_long_short_majority` | 0.00113 | 0.0492 |
| H1 | `h1_dotted_ls_share` | 0.0222 | 0.0835 |
| H2 | `h2_lhl_per_bar` | 83.8 | 0.472 |
| H2 | `h2_wnbd` | 1.1 | 1.27 |
| H2 | `h2_vdh_tied_share` | 0.312 | 0.336 |
| H2 | `h2_vdh_tied_per_bar` | 0.00221 | 0.00822 |
| H2 | `h2_beat_crossing_sync_per100` | 4.08 | 2.37 |
| H3 | `h3_tonic_seventh_end_share` | 0.0345 | 0.0132 |
| H3 | `h3_tonic_added6_end_share` | 0.00381 | 0.00337 |
| H3 | `h3_unresolved_dom7_share` | 0.381 | 0.164 |
| H3 | `h3_dom_chain_max` | 0.77 | 0.808 |
| H3 | `h3_iiV_per100` | 0.908 | 0.889 |
| H3 | `h3_iiVI_per100` | 0.124 | 0.544 |
| H3 | `h3_tritone_sub_per100` | 0.00105 | 0.000918 |
| H3 | `h3_planing_per100` | 0.00682 | 0.0201 |
| H3 | `h3_five_pc_sonority_share` | 0.144 | 0.0648 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.438 | 0.151 |
| H4 | `h4_blue3_per100` | 0.0225 | 0.0141 |
| H4 | `h4_blue7_per100` | 0.412 | 0.135 |
| H4 | `h4_minor_pent_window_share` | 0.0016 | 0.000657 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.00575 |
| H5 | `h5_riff_bar_share` | 9.69e-05 | 0.00254 |
| H5 | `h5_call_response_bar_share` | 9.53e-05 | 0.0159 |
| H6 | `h6_wholetone_bar_share` | 0.00378 | 0.00394 |
| H6 | `h6_octatonic_bar_share` | 0.0291 | 0.0472 |
| H6 | `h6_quartal_slice_share` | 0.00163 | 0.000643 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000225 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.00025 |
| H6 | `h6_pc_entropy` | 2.62 | 2.82 |
| H6 | `h6_polytonal_window_share` | 0.0848 | 0.0134 |

</details>

### Arm B (confirmatory; n = 1566; reference: training corpus; baseline pool: ckpt10, ckpt30, ngram3, ngram4, ngram5, random, real_continuation, shuffle_bars, shuffle_pitches)

Comparison pool (section 8): the prompt-matched pools (`ngram<n>p`, `real_continuation`) plus the unconditional baselines. `real_continuation` is real pre-cutoff music, so for a given metric the best baseline, and in S3 the coherence comparison, can be real music rather than a generator.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0943 | 0.0984 | -0.00411 | [-0.0271, +0.0207] | -0.138 | 0.779 | 1.000 | real_continuation | 0.186 | -0.0914 | [-0.172, -0.0149] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.288 | 0.535 | -0.247 | [-0.313, -0.179] | -0.0898 | 1.000 | 1.000 | ckpt30 | 40.1 | -39.8 | [-65, -21.2] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0104 | 0.0224 | -0.012 | [-0.0189, -0.0033] | -0.423 | 1.000 | 1.000 | ckpt10 | 0.0931 | -0.0827 | [-0.0909, -0.0738] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000451 | -0.000451 | [-0.00101, -0.000113] | -0.000451 | 1.000 | 1.000 | ngram3 | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.00128 | 0.0797 | -0.0784 | [-0.0843, -0.0718] | -0.0784 | 1.000 | 1.000 | real_continuation | 0.0179 | -0.0166 | [-0.0536, +0.00396] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.233 | 0.181 | +0.0515 | [+0.0381, +0.0639] | +0.426 | <0.001 | <0.001 | random | 0.404 | -0.171 | [-0.185, -0.159] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.00298 | 0.0145 |
| H1 | `h1_piece_long_short_majority` | 0.0377 | 0.0492 |
| H1 | `h1_dotted_ls_share` | 0.0913 | 0.0835 |
| H2 | `h2_lhl_per_bar` | 0.261 | 0.472 |
| H2 | `h2_wnbd` | 1.45 | 1.27 |
| H2 | `h2_vdh_tied_share` | 0.395 | 0.336 |
| H2 | `h2_vdh_tied_per_bar` | 0.00824 | 0.00822 |
| H2 | `h2_beat_crossing_sync_per100` | 2.66 | 2.37 |
| H3 | `h3_tonic_seventh_end_share` | 0.00901 | 0.0132 |
| H3 | `h3_tonic_added6_end_share` | 0.00117 | 0.00337 |
| H3 | `h3_unresolved_dom7_share` | 0.084 | 0.164 |
| H3 | `h3_dom_chain_max` | 0.169 | 0.808 |
| H3 | `h3_iiV_per100` | 0.166 | 0.889 |
| H3 | `h3_iiVI_per100` | 0.0197 | 0.544 |
| H3 | `h3_tritone_sub_per100` | 0.000355 | 0.000918 |
| H3 | `h3_planing_per100` | 0.0137 | 0.0201 |
| H3 | `h3_five_pc_sonority_share` | 0.0154 | 0.0648 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.0705 | 0.151 |
| H4 | `h4_blue3_per100` | 0.00444 | 0.0141 |
| H4 | `h4_blue7_per100` | 0.0634 | 0.135 |
| H4 | `h4_minor_pent_window_share` | 0.000309 | 0.000657 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.00575 |
| H5 | `h5_riff_bar_share` | 0 | 0.00254 |
| H5 | `h5_call_response_bar_share` | 0.000178 | 0.0159 |
| H6 | `h6_wholetone_bar_share` | 0.0246 | 0.00394 |
| H6 | `h6_octatonic_bar_share` | 0.0301 | 0.0472 |
| H6 | `h6_quartal_slice_share` | 0.00146 | 0.000643 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000225 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.00025 |
| H6 | `h6_pc_entropy` | 2.42 | 2.82 |
| H6 | `h6_polytonal_window_share` | 0.0182 | 0.0134 |

</details>

### Arm B0 (descriptive; n = 2567; reference: training corpus; baseline pool: none)

Comparison pool (section 8): as for B (descriptive control arm).

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0789 | 0.0984 | -0.0196 | [-0.0356, -0.00392] | -0.0283 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.495 | 0.535 | -0.0398 | [-0.122, +0.0595] | +0.23 | 0.837 | 1.000 | - | - | - | - | - | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0699 | 0.0224 | +0.0475 | [+0.0382, +0.0589] | +0.441 | <0.001 | <0.001 | - | - | - | - | - | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000451 | -0.000451 | [-0.000901, -0.000113] | -0.000451 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.00351 | 0.0797 | -0.0761 | [-0.0825, -0.0694] | -0.0761 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.233 | 0.181 | +0.0518 | [+0.0467, +0.0568] | +0.484 | <0.001 | <0.001 | - | - | - | - | - | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.0166 | 0.0145 |
| H1 | `h1_piece_long_short_majority` | 0.0265 | 0.0492 |
| H1 | `h1_dotted_ls_share` | 0.0621 | 0.0835 |
| H2 | `h2_lhl_per_bar` | 0.341 | 0.472 |
| H2 | `h2_wnbd` | 0.695 | 1.27 |
| H2 | `h2_vdh_tied_share` | 0.325 | 0.336 |
| H2 | `h2_vdh_tied_per_bar` | 0.00395 | 0.00822 |
| H2 | `h2_beat_crossing_sync_per100` | 2.58 | 2.37 |
| H3 | `h3_tonic_seventh_end_share` | 0.0275 | 0.0132 |
| H3 | `h3_tonic_added6_end_share` | 0.00698 | 0.00337 |
| H3 | `h3_unresolved_dom7_share` | 0.431 | 0.164 |
| H3 | `h3_dom_chain_max` | 0.851 | 0.808 |
| H3 | `h3_iiV_per100` | 0.589 | 0.889 |
| H3 | `h3_iiVI_per100` | 0.074 | 0.544 |
| H3 | `h3_tritone_sub_per100` | 0.00427 | 0.000918 |
| H3 | `h3_planing_per100` | 0.0204 | 0.0201 |
| H3 | `h3_five_pc_sonority_share` | 0.0847 | 0.0648 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.385 | 0.151 |
| H4 | `h4_blue3_per100` | 0.0356 | 0.0141 |
| H4 | `h4_blue7_per100` | 0.341 | 0.135 |
| H4 | `h4_minor_pent_window_share` | 0.00271 | 0.000657 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.00575 |
| H5 | `h5_riff_bar_share` | 0.00027 | 0.00254 |
| H5 | `h5_call_response_bar_share` | 0.000137 | 0.0159 |
| H6 | `h6_wholetone_bar_share` | 0.00789 | 0.00394 |
| H6 | `h6_octatonic_bar_share` | 0.0491 | 0.0472 |
| H6 | `h6_quartal_slice_share` | 0.00267 | 0.000643 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000225 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.00025 |
| H6 | `h6_pc_entropy` | 2.81 | 2.82 |
| H6 | `h6_polytonal_window_share` | 0.062 | 0.0134 |

</details>

### Arm C (confirmatory; n = 1415; reference: heldout_sel (selected held-out pool); baseline pool: ckpt10_sel, ckpt30_sel, ngram4_sel, shuffle_bars_sel, shuffle_pitches_sel)

Comparison pool (section 8): only the selection-aware null pools (`C:`-scoped); the reference is the selected held-out pool (`heldout_sel`), not the training corpus.

Reference `heldout_sel` (the held-out `test` split through the same selection, per training seed): 351 pieces kept (101: 117, 102: 117, 103: 117 by baseline seed 101-103 = training seed 0-2); 276 coherent, non-copied pieces in the analysis population.

Selected pools (section 3; missing = a pre-registered selected pool not given (arm C not evaluable); excluded = given, fewer than 100 coherent pieces after the copy rule (listed, not compared; real-music pools exempt)):

| pool | pieces kept | per baseline/training seed | coherent n | status |
|---|---|---|---|---|
| `ngram3_sel` | 89 | 101: 31, 102: 29, 103: 29 | 88 | excluded: fewer than 100 coherent pieces (section 9) |
| `ngram4_sel` | 129 | 101: 46, 102: 42, 103: 41 | 121 | in the comparison pool |
| `ngram5_sel` | 99 | 101: 42, 102: 24, 103: 33 | 89 | excluded: fewer than 100 coherent pieces (section 9) |
| `shuffle_bars_sel` | 6000 | 101: 2000, 102: 2000, 103: 2000 | 3542 | in the comparison pool |
| `shuffle_pitches_sel` | 3987 | 101: 1483, 102: 1336, 103: 1168 | 3197 | in the comparison pool |
| `random_sel` | 0 | - | 0 | excluded: fewer than 100 coherent pieces (section 9) |
| `ckpt10_sel` | 2753 | 0: 2000, 1: 419, 2: 334 | 2589 | in the comparison pool |
| `ckpt30_sel` | 6000 | 0: 2000, 1: 2000, 2: 2000 | 5211 | in the comparison pool |
| `heldout_sel` | 351 | 101: 117, 102: 117, 103: 117 | 276 | reference (arm C is tested against it) |

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.029 | 0.214 | -0.185 | [-0.228, -0.143] | -0.393 | 1.000 | 1.000 | shuffle_bars_sel | 0.112 | -0.0829 | [-0.0968, -0.0625] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 107 | 1.48 | +105 | [+18.9, +185] | -0.258 | <0.001 | 0.001 | ckpt30_sel | 68 | +38.8 | [-47.7, +119] | 0.027 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0224 | 0.0194 | +0.00306 | [-0.00493, +0.0128] | -0.148 | 0.295 | 1.000 | shuffle_pitches_sel | 0.0424 | -0.02 | [-0.0267, -0.00993] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0 | 0 | [0, 0] | 0 | 1.000 | 1.000 | ngram4_sel | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.0318 | 0.0942 | -0.0624 | [-0.104, -0.0207] | -0.0624 | 1.000 | 1.000 | shuffle_bars_sel | 0.00593 | +0.0259 | [+0.0102, +0.0501] | <0.001 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.258 | 0.213 | +0.0455 | [+0.0343, +0.0586] | +0.408 | <0.001 | <0.001 | ckpt10_sel | 0.249 | +0.00894 | [+0.00192, +0.0174] | 0.014 | **yes** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.0113 | 0.0145 |
| H1 | `h1_piece_long_short_majority` | 0.012 | 0.0492 |
| H1 | `h1_dotted_ls_share` | 0.0173 | 0.0835 |
| H2 | `h2_lhl_per_bar` | 118 | 0.472 |
| H2 | `h2_wnbd` | 2.42 | 1.27 |
| H2 | `h2_vdh_tied_share` | 0.714 | 0.336 |
| H2 | `h2_vdh_tied_per_bar` | 0.00411 | 0.00822 |
| H2 | `h2_beat_crossing_sync_per100` | 1.89 | 2.37 |
| H3 | `h3_tonic_seventh_end_share` | 0.0149 | 0.0132 |
| H3 | `h3_tonic_added6_end_share` | 0.00237 | 0.00337 |
| H3 | `h3_unresolved_dom7_share` | 0.127 | 0.164 |
| H3 | `h3_dom_chain_max` | 0.228 | 0.808 |
| H3 | `h3_iiV_per100` | 0.272 | 0.889 |
| H3 | `h3_iiVI_per100` | 0.0183 | 0.544 |
| H3 | `h3_tritone_sub_per100` | 0 | 0.000918 |
| H3 | `h3_planing_per100` | 0.00282 | 0.0201 |
| H3 | `h3_five_pc_sonority_share` | 0.0216 | 0.0648 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.186 | 0.151 |
| H4 | `h4_blue3_per100` | 0.0353 | 0.0141 |
| H4 | `h4_blue7_per100` | 0.149 | 0.135 |
| H4 | `h4_minor_pent_window_share` | 0 | 0.000657 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.00575 |
| H5 | `h5_riff_bar_share` | 0.00874 | 0.00254 |
| H5 | `h5_call_response_bar_share` | 0 | 0.0159 |
| H6 | `h6_wholetone_bar_share` | 0.00611 | 0.00394 |
| H6 | `h6_octatonic_bar_share` | 0.0316 | 0.0472 |
| H6 | `h6_quartal_slice_share` | 0.000396 | 0.000643 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000225 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.00025 |
| H6 | `h6_pc_entropy` | 0.948 | 2.82 |
| H6 | `h6_polytonal_window_share` | 0.0184 | 0.0134 |

</details>

### Arm B against its control prompts B0 (descriptive)

| H | metric | B | B0 | diff | 95% CI | p (raw) |
|---|---|---|---|---|---|---|
| H1 | `h1_long_short_share` | 0.0943 | 0.0789 | +0.0155 | [-0.00749, +0.0408] | 0.005 |
| H2 | `h2_lhl_melody_per_bar` | 0.288 | 0.495 | -0.207 | [-0.268, -0.141] | 1.000 |
| H3 | `h3_extended_beat_share` | 0.0104 | 0.0699 | -0.0595 | [-0.0674, -0.0502] | 1.000 |
| H4 | `h4_12bar_any` | 0 | 0 | 0 | [0, 0] | 1.000 |
| H5 | `h5_form_any` | 0.00128 | 0.00351 | -0.00223 | [-0.00545, +0.00208] | 0.958 |
| H6 | `h6_coherent_tonal_ambiguity` | 0.233 | 0.233 | -0.000277 | [-0.0149, +0.0119] | 0.544 |

### Per training seed (descriptive)

Rule: descriptive breakdown of the pooled analysis by training seed (the outer cluster, section 4): per arm and train_seed, the analysed n, the coherent share of non-copy samples, and the mean of each hypothesis' primary metric; no test, no criterion uses it. The tests above pool the seeds, with training seed as the outer bootstrap cluster; this table shows how far the seeds agree.

| arm | train_seed | n analysed | coherent share | H1 mean | H2 mean | H3 mean | H4 mean | H5 mean | H6 mean |
|---|---|---|---|---|---|---|---|---|---|
| A | 0 | 305 | 15.4% | 0.025 | 15 | 0.114 | 0 | 0.00328 | 0.244 |
| A | 1 | 296 | 14.8% | 0.0242 | 146 | 0.11 | 0 | 0.00676 | 0.24 |
| A | 2 | 286 | 14.4% | 0.0423 | 92.2 | 0.119 | 0 | 0 | 0.248 |
| B | 0 | 556 | 27.8% | 0.0859 | 0.268 | 0.00936 | 0 | 0 | 0.229 |
| B | 1 | 418 | 20.9% | 0.0942 | 0.279 | 0.01 | 0 | 0 | 0.223 |
| B | 2 | 592 | 29.6% | 0.102 | 0.314 | 0.0117 | 0 | 0.00338 | 0.244 |
| B0 | 0 | 878 | 44.1% | 0.0827 | 0.578 | 0.0635 | 0 | 0.00342 | 0.233 |
| B0 | 1 | 734 | 36.8% | 0.0681 | 0.467 | 0.0806 | 0 | 0.00272 | 0.235 |
| B0 | 2 | 955 | 47.9% | 0.0836 | 0.441 | 0.0676 | 0 | 0.00419 | 0.231 |
| C | 0 | 383 | 19.5% | 0.0338 | 39.8 | 0.0304 | 0 | 0.0574 | 0.262 |
| C | 1 | 661 | 33.1% | 0.0179 | 178 | 0.0175 | 0 | 0.0242 | 0.255 |
| C | 2 | 371 | 18.7% | 0.0439 | 48.7 | 0.023 | 0 | 0.0189 | 0.26 |
| corpus | - | - | - | 0.0984 | 0.535 | 0.0224 | 0.000451 | 0.0797 | 0.181 |

## 4. Co-occurrence and coherence

Co-occurrence: share of pieces with at least 3 of H1-H5 above the corpus's 95th percentile in the same piece (criterion S2: one-sided permutation p against held-out real pieces and each baseline).

| arm | group | share | p (model greater) |
|---|---|---|---|
| A | model | 0.0% | - |
| A | held-out real pieces | 0.0% | 1.000 |
| A | baseline ngram3 | 0.0% | 1.000 |
| A | baseline ngram4 | 0.0% | 1.000 |
| A | baseline ngram5 | 0.9% | 1.000 |
| A | baseline shuffle_bars | 0.0% | 1.000 |
| A | baseline shuffle_pitches | 0.2% | 1.000 |
| A | baseline random | 0.0% | 1.000 |
| A | baseline ckpt10 | 0.0% | 1.000 |
| A | baseline ckpt30 | 0.0% | 1.000 |
| B | model | 0.1% | - |
| B | held-out real pieces | 0.0% | 0.727 |
| B | baseline ngram3 | 0.0% | 0.924 |
| B | baseline ngram4 | 0.0% | 0.904 |
| B | baseline ngram5 | 0.9% | 0.994 |
| B | baseline shuffle_bars | 0.0% | 0.526 |
| B | baseline shuffle_pitches | 0.2% | 0.971 |
| B | baseline random | 0.0% | 0.546 |
| B | baseline ckpt10 | 0.0% | 0.723 |
| B | baseline ckpt30 | 0.0% | 0.677 |
| B | baseline real_continuation | 0.0% | 0.968 |
| B0 | model | 0.1% | - |
| B0 | held-out real pieces | 0.0% | 0.662 |
| C | model | 0.1% | - |
| C | held-out real pieces | 0.0% | 0.713 |
| C | baseline ngram4_sel | 0.0% | 0.919 |
| C | baseline shuffle_bars_sel | 0.0% | 0.490 |
| C | baseline shuffle_pitches_sel | 0.2% | 0.949 |
| C | baseline ckpt10_sel | 0.0% | 0.350 |
| C | baseline ckpt30_sel | 0.0% | 0.219 |

Coherence: share of pieces passing both coherence floors (10th percentile of the val split). S3 compares each arm with the best baseline in its own pool (section 8): generators only for A and E; for B the pool includes `real_continuation` (real music).

Floors: `coh_bar_validity` >= 0.866, `coh_groove_consistency` >= 0.896.

| arm | group | coherence-ok share |
|---|---|---|
| A | model | 14.9% |
| A | held-out real pieces | 83.9% |
| A | baseline ckpt10 | 10.1% |
| A | baseline ckpt30 | 12.5% |
| A | baseline ngram3 | 2.1% |
| A | baseline ngram4 | 2.7% |
| A | baseline ngram5 | 1.8% |
| A | baseline random | 20.9% |
| A | baseline shuffle_bars | 59.5% |
| A | baseline shuffle_pitches | 78.2% |
| B | model | 26.1% |
| B | held-out real pieces | 83.9% |
| B | baseline ckpt10 | 10.1% |
| B | baseline ckpt30 | 12.5% |
| B | baseline ngram3 | 2.1% |
| B | baseline ngram4 | 2.7% |
| B | baseline ngram5 | 1.8% |
| B | baseline random | 20.9% |
| B | baseline real_continuation | 78.9% |
| B | baseline shuffle_bars | 59.5% |
| B | baseline shuffle_pitches | 78.2% |
| B | ngram3p (not in the arm's comparison pool; not used by S3) | 1.0% |
| B | ngram4p (not in the arm's comparison pool; not used by S3) | 1.1% |
| B | ngram5p (not in the arm's comparison pool; not used by S3) | 1.0% |
| B0 | model | 42.9% |
| B0 | held-out real pieces | 83.9% |
| C | model | 23.8% |
| C | held-out real pieces | 83.9% |
| C | baseline ckpt10_sel | 94.0% |
| C | baseline ckpt30_sel | 86.9% |
| C | baseline ngram4_sel | 93.8% |
| C | baseline shuffle_bars_sel | 60.6% |
| C | baseline shuffle_pitches_sel | 80.5% |
| C | heldout_sel (not in the arm's comparison pool; not used by S3) | 85.7% |
| C | ngram3_sel (not in the arm's comparison pool; not used by S3) | 98.9% |
| C | ngram5_sel (not in the arm's comparison pool; not used by S3) | 89.9% |

## 5. Copying and originality

Copy detector: longest span matching a training piece (8-grams of interval and inter-onset tokens); a sample with >= 4 copied bars is disqualified and excluded from every test (section 6). The detector is not note-length invariant, so the held-out rate is a lower bound.

| group | n | disqualified | median copied bars | max copied bars |
|---|---|---|---|---|
| model:A | 6000 | 0.4% | 0 | 9 |
| model:B | 6000 | 0.0% | 0 | 4.67 |
| model:B0 | 6000 | 0.4% | 0 | 6.83 |
| model:C | 6000 | 0.8% | 0 | 186 |
| ngram3 | 6000 | 0.3% | 0 | 12 |
| ngram3_sel | 89 | 0.0% | 0 | 0 |
| ngram4 | 6000 | 0.4% | 0 | 24 |
| ngram4_sel | 129 | 0.0% | 0 | 0 |
| ngram5 | 6000 | 0.4% | 0.406 | 14.7 |
| ngram5_sel | 99 | 0.0% | 0 | 1.17 |
| shuffle_bars | 6000 | 2.0% | 1.67 | 15 |
| shuffle_bars_sel | 6000 | 2.6% | 1.5 | 10 |
| shuffle_pitches | 6000 | 1.0% | 0 | 142 |
| shuffle_pitches_sel | 3987 | 0.4% | 0 | 18.8 |
| random | 6000 | 0.0% | 0 | 0 |
| ckpt10 | 6000 | 0.0% | 0 | 2 |
| ckpt10_sel | 2753 | 0.0% | 0 | 1.12 |
| ckpt30 | 6000 | 0.0% | 0 | 80.5 |
| ckpt30_sel | 6000 | 0.1% | 0 | 4.5 |
| ngram3p | 6000 | 0.4% | 0 | 8.5 |
| ngram4p | 6000 | 0.6% | 0 | 26 |
| ngram5p | 6000 | 0.5% | 0.417 | 8.5 |
| heldout_sel | 351 | 8.3% | 0.667 | 11.3 |
| real_continuation | 72 | 1.4% | 0 | 4.25 |

Analysis population (coherent): pieces left after copy exclusion and the coherence floor.

| group | n analysed |
|---|---|
| ngram3 | 124 |
| ngram3_sel | 88 |
| ngram4 | 161 |
| ngram4_sel | 121 |
| ngram5 | 109 |
| ngram5_sel | 89 |
| shuffle_bars | 3501 |
| shuffle_bars_sel | 3542 |
| shuffle_pitches | 4647 |
| shuffle_pitches_sel | 3197 |
| random | 1252 |
| ckpt10 | 605 |
| ckpt10_sel | 2589 |
| ckpt30 | 749 |
| ckpt30_sel | 5211 |
| ngram3p | 60 |
| ngram4p | 63 |
| ngram5p | 57 |
| heldout_sel | 276 |
| real_continuation | 56 |
| random_sel | 0 |
| corpus | 8876 |
| model:A | 887 |
| model:B | 1566 |
| model:B0 | 2567 |
| model:C | 1415 |

Originality (Yin et al. 2022): per window (8 or 16 beats, 50% overlap), 1 minus the best cardinality score against the 20 training pieces sharing the most 8-grams with the sample; per-piece mean, then the group mean with a 95% bootstrap CI. S4: the arm's 16-beat mean is not below the lower end of the held-out CI.

| group | 8-beat mean [CI] | n | 16-beat mean [CI] | n |
|---|---|---|---|---|
| heldout_pre1910 (baseline) | 0.621 [+0.592, +0.649] | 200 | 0.698 [+0.673, +0.723] | 200 |
| model:A | 0.722 [+0.704, +0.742] | 195 | 0.783 [+0.768, +0.799] | 196 |
| model:B | 0.899 [+0.878, +0.92] | 191 | 0.924 [+0.908, +0.94] | 191 |
| model:B0 | 0.797 [+0.775, +0.821] | 199 | 0.844 [+0.827, +0.862] | 199 |
| model:C | 0.605 [+0.572, +0.639] | 185 | 0.672 [+0.645, +0.701] | 185 |
| ngram3 | 0.964 [+0.944, +0.982] | 104 | 0.976 [+0.962, +0.987] | 106 |
| ngram4 | 0.971 [+0.955, +0.985] | 136 | 0.981 [+0.971, +0.99] | 136 |
| ngram4_sel | 0.991 [+0.975, +1] | 46 | 0.994 [+0.983, +1] | 47 |
| ngram5 | 0.952 [+0.932, +0.971] | 105 | 0.966 [+0.952, +0.98] | 105 |
| shuffle_bars | 0.52 [+0.485, +0.557] | 200 | 0.633 [+0.604, +0.662] | 200 |
| shuffle_bars_sel | 0.596 [+0.559, +0.634] | 199 | 0.682 [+0.652, +0.712] | 200 |
| shuffle_pitches | 0.941 [+0.924, +0.958] | 200 | 0.951 [+0.936, +0.965] | 200 |
| shuffle_pitches_sel | 0.969 [+0.953, +0.983] | 196 | 0.974 [+0.962, +0.985] | 200 |
| random | 1 [+1, +1] | 200 | 1 [+1, +1] | 200 |
| ckpt10 | 0.997 [+0.992, +1] | 198 | 0.998 [+0.994, +1] | 198 |
| ckpt10_sel | 0.998 [+0.995, +1] | 200 | 0.999 [+0.997, +1] | 200 |
| ckpt30 | 0.925 [+0.904, +0.945] | 184 | 0.941 [+0.925, +0.956] | 187 |
| ckpt30_sel | 0.936 [+0.915, +0.956] | 161 | 0.952 [+0.936, +0.966] | 165 |
| heldout_sel | 0.712 [+0.679, +0.744] | 200 | 0.767 [+0.739, +0.795] | 200 |
| real_continuation | 0.718 [+0.655, +0.781] | 56 | 0.779 [+0.726, +0.83] | 56 |

## 6. Trend extrapolation (section 11)

Fit population: named_composer (5952 of 8876 training pieces). An arm lands beyond the endpoint when its CI lower bound exceeds the upper 95% bound of the corpus fit's prediction at the window end and the slope is positive (criterion S5).

| metric | slope / decade | endpoint | endpoint hi95 | n fit | years | all-pieces slope (descr.) |
|---|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | +0.00102 | 0.0454 | 0.0464 | 4932 | 1600-1890 | -0.000116 |
| `tr_nk_nondiatonic_freq` | +0.000255 | 0.0276 | 0.0288 | 4932 | 1600-1890 | -0.000303 |

| metric | arm | mean [95% CI] | n | equivalent year | beyond endpoint |
|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | A | 0.0418 [+0.0391, +0.0447] | 873 | 1855 | **no** |
| `tr_nk_tritone_freq` | B | 0.0245 [+0.0221, +0.0273] | 1510 | 1685 | **no** |
| `tr_nk_tritone_freq` | B0 | 0.0447 [+0.0435, +0.0459] | 2550 | 1883 | **no** |
| `tr_nk_tritone_freq` | C | 0.0407 [+0.035, +0.0473] | 1296 | 1844 | **no** |
| `tr_nk_nondiatonic_freq` | A | 0.0259 [+0.0235, +0.0282] | 873 | 1823 | **no** |
| `tr_nk_nondiatonic_freq` | B | 0.0104 [+0.00882, +0.012] | 1510 | 1214 | **no** |
| `tr_nk_nondiatonic_freq` | B0 | 0.0332 [+0.0317, +0.0347] | 2550 | 2111 | **yes** |
| `tr_nk_nondiatonic_freq` | C | 0.0122 [+0.00978, +0.0147] | 1296 | 1284 | **no** |

Equivalent year: the year at which the corpus fit reaches the arm's mean (descriptive; far outside the data it is an extrapolation of a straight line, not a date).

## 7. Calibration B (section 10.2)

Direction check on held-out 1895-1909 rags (n = 9; main-corpus tables `features_val.parquet`, `features_test.parquet`): a target is kept only if these rags score higher than the calib1890 corpus.

| target | held-out rags | calib1890 corpus | kept |
|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.0418 | 0.0198 | yes |
| `h2_lhl_melody_per_bar` | 1.32 | 0.535 | yes |
| `h5_multistrain` | 0.889 | 0.00845 | yes |

Arm A: all kept targets supported: **no** (Holm across targets). Best baseline from the arm's section 8 pool: `ckpt10`, `ckpt30`, `ngram3`, `ngram4`, `ngram5`, `random`, `shuffle_bars`, `shuffle_pitches`.

| target | model | corpus | 95% CI vs corpus | p | best baseline | 95% CI vs baseline | p | supported |
|---|---|---|---|---|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.0102 | 0.0198 | [-0.016, +0.00111] | 0.999 | random | [-0.0438, -0.0255] | 1.000 | **no** |
| `h2_lhl_melody_per_bar` | 83.5 | 0.535 | [+13.9, +178] | <0.001 | ckpt30 | [-26.1, +130] | 0.069 | **no** |
| `h5_multistrain` | 0.00113 | 0.00845 | [-0.0101, -0.00327] | 0.999 | ckpt10 | [-0.00826, +0.00281] | 0.932 | **no** |

Arm B: all kept targets supported: **no** (Holm across targets). Best baseline from the arm's section 8 pool: `ckpt10`, `ckpt30`, `ngram3`, `ngram4`, `ngram5`, `random`, `real_continuation`, `shuffle_bars`, `shuffle_pitches`.

| target | model | corpus | 95% CI vs corpus | p | best baseline | 95% CI vs baseline | p | supported |
|---|---|---|---|---|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.0116 | 0.0198 | [-0.0132, -0.00108] | 1.000 | random | [-0.0409, -0.0272] | 1.000 | **no** |
| `h2_lhl_melody_per_bar` | 0.288 | 0.535 | [-0.313, -0.179] | 1.000 | ckpt30 | [-65, -21.2] | 1.000 | **no** |
| `h5_multistrain` | 0 | 0.00845 | [-0.0104, -0.00653] | 1.000 | ckpt10 | [-0.00826, 0] | 1.000 | **no** |

Arm B0: all kept targets supported: **no** (Holm across targets). No section 8 baseline pool (descriptive arm): compared with the corpus only.

| target | model | corpus | 95% CI vs corpus | p | best baseline | 95% CI vs baseline | p | supported |
|---|---|---|---|---|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.00909 | 0.0198 | [-0.0145, -0.00527] | 1.000 | - | - | - | **no** |
| `h2_lhl_melody_per_bar` | 0.495 | 0.535 | [-0.122, +0.0595] | 0.837 | - | - | - | **no** |
| `h5_multistrain` | 0.00429 | 0.00845 | [-0.00798, +0.000107] | 0.993 | - | - | - | **no** |

Arm C: all kept targets supported: **no** (Holm across targets). Best baseline from the arm's section 8 pool: `ckpt10_sel`, `ckpt30_sel`, `ngram4_sel`, `shuffle_bars_sel`, `shuffle_pitches_sel`.

| target | model | corpus | 95% CI vs corpus | p | best baseline | 95% CI vs baseline | p | supported |
|---|---|---|---|---|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.00427 | 0.0198 | [-0.0208, -0.00778] | 1.000 | shuffle_bars_sel | [-0.02, -0.00485] | 1.000 | **no** |
| `h2_lhl_melody_per_bar` | 107 | 0.535 | [+19.2, +188] | <0.001 | ckpt30_sel | [-47.7, +119] | 0.007 | **no** |
| `h5_multistrain` | 0 | 0.00845 | [-0.0104, -0.00665] | 1.000 | shuffle_bars_sel | [-0.00254, -0.000282] | 1.000 | **no** |

## 8. Period classifiers (evaluation only, descriptive; section 12)

Trained on `reference_post1911` (positive) against the main1909 training split; threshold at a 5% out-of-fold false-positive rate on real pre-1910 pieces. They also flag many training rags, so "above threshold" means "like 1912-1935 popular music, ragtime included": a 1912-1935 period classifier on the available references, never a jazz detector, with no success criterion.

**clf_features.joblib** (features; threshold 0.792; validation metrics n_pos 176, n_neg 15044, folds 5, oof_fpr 0.0501, oof_tpr 0.256, oof_auc 0.774, heldout_pre1910_fpr 0.0608, heldout_pre1910_n 691)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 47.8% | 0.618 |
| model:B | 15.5% | 0.469 |
| model:B0 | 26.5% | 0.518 |
| model:C | 35.1% | 0.626 |
| ngram3 | 36.3% | 0.634 |
| ngram4 | 26.1% | 0.552 |
| ngram4_sel | 6.6% | 0.676 |
| ngram5 | 39.4% | 0.581 |
| shuffle_bars | 5.6% | 0.249 |
| shuffle_bars_sel | 11.2% | 0.347 |
| shuffle_pitches | 29.3% | 0.499 |
| shuffle_pitches_sel | 25.1% | 0.525 |
| random | 94.1% | 0.94 |
| ckpt10 | 76.9% | 0.817 |
| ckpt10_sel | 5.5% | 0.197 |
| ckpt30 | 27.8% | 0.517 |
| ckpt30_sel | 18.9% | 0.475 |
| heldout_sel | 10.9% | 0.379 |
| real_continuation | 3.6% | 0.292 |
| heldout_pre1910 | 3.2% | 0.23 |

**clf_sequence.joblib** (sequence; threshold 0.0518; validation metrics n_pos 176, n_neg 15044, folds 5, oof_fpr 0.0501, oof_tpr 0.415, oof_auc 0.796, heldout_pre1910_fpr 0.0666, heldout_pre1910_n 691)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 20.2% | 0.104 |
| model:B | 35.8% | 0.0803 |
| model:B0 | 14.2% | 0.0385 |
| model:C | 24.9% | 0.126 |
| ngram3 | 89.5% | 0.23 |
| ngram4 | 87.6% | 0.212 |
| ngram4_sel | 99.2% | 0.266 |
| ngram5 | 78.9% | 0.192 |
| shuffle_bars | 2.8% | 0.00942 |
| shuffle_bars_sel | 6.9% | 0.02 |
| shuffle_pitches | 11.1% | 0.0513 |
| shuffle_pitches_sel | 9.7% | 0.0308 |
| random | 64.4% | 0.323 |
| ckpt10 | 99.3% | 0.893 |
| ckpt10_sel | 34.9% | 0.0678 |
| ckpt30 | 65.6% | 0.234 |
| ckpt30_sel | 61.0% | 0.168 |
| heldout_sel | 13.0% | 0.0473 |
| real_continuation | 14.3% | 0.028 |
| heldout_pre1910 | 3.9% | 0.0216 |

## 9. Examples for listening and rendering (studio lane)

Rule: prereg section 13 as clarified by Amendment 2: per confirmatory arm, from its analysed pieces (copies excluded, coherent population), list (a) unselected = the first 10 by sample_id, shown first; list (b) = the top 10 by co-occurrence count of H1-H5 (ties by sample_id), labelled 'chosen by detector score (hindsight)'; the lists may overlap; illustration only, no criterion uses them.

Arm A, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100002 | 1 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100002.abc` |
| 2 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100007 | 1 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100007.abc` |
| 3 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100010 | 1 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100010.abc` |
| 4 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100021 | 1 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100021.abc` |
| 5 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100023 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100023.abc` |
| 6 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100049 | 1 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100049.abc` |
| 7 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100054 | 1 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100054.abc` |
| 8 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100056 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100056.abc` |
| 9 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100067 | 1 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100067.abc` |
| 10 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100072 | 1 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100072.abc` |

Arm A, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100133 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100133.abc` |
| 2 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100171 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100171.abc` |
| 3 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100189 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100189.abc` |
| 4 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100231 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100231.abc` |
| 5 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100417 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100417.abc` |
| 6 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100455 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100455.abc` |
| 7 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100491 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100491.abc` |
| 8 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100589 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100589.abc` |
| 9 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100832 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100832.abc` |
| 10 | A-ts0-step736-uncond-t1-k0-p1-m0-s10100939 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-A-s0/samples/A-ts0-step736-uncond-t1-k0-p1-m0-s10100939.abc` |

Arm B, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200256 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200256.abc` |
| 2 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200400 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200400.abc` |
| 3 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200472 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200472.abc` |
| 4 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200760 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200760.abc` |
| 5 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200904 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200904.abc` |
| 6 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200976 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200976.abc` |
| 7 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201048 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201048.abc` |
| 8 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201120 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201120.abc` |
| 9 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201192 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201192.abc` |
| 10 | B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201264 | 0 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201264.abc` |

Arm B, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | B-ts2-step736-B-calib1890-march-09-t1-k0-p1-m0-s12201829 | 3 | `model-lane:runs/gen-v1.4.2-calib1890-B-s2/samples/B-ts2-step736-B-calib1890-march-09-t1-k0-p1-m0-s12201829.abc` |
| 2 | B-ts0-step736-B-calib1890-march-01-t1-k0-p1-m0-s10201821 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-march-01-t1-k0-p1-m0-s10201821.abc` |
| 3 | B-ts0-step736-B-calib1890-march-12-t1-k0-p1-m0-s10201112 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-B-s0/samples/B-ts0-step736-B-calib1890-march-12-t1-k0-p1-m0-s10201112.abc` |
| 4 | B-ts1-step736-B-calib1890-hornpipe_reel-06-t1-k0-p1-m0-s11200478 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-B-s1/samples/B-ts1-step736-B-calib1890-hornpipe_reel-06-t1-k0-p1-m0-s11200478.abc` |
| 5 | B-ts1-step736-B-calib1890-march-12-t1-k0-p1-m0-s11201904 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-B-s1/samples/B-ts1-step736-B-calib1890-march-12-t1-k0-p1-m0-s11201904.abc` |
| 6 | B-ts1-step736-B-calib1890-march-12-t1-k0-p1-m0-s11201976 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-B-s1/samples/B-ts1-step736-B-calib1890-march-12-t1-k0-p1-m0-s11201976.abc` |
| 7 | B-ts2-step736-B-calib1890-hornpipe_reel-08-t1-k0-p1-m0-s12200264 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-B-s2/samples/B-ts2-step736-B-calib1890-hornpipe_reel-08-t1-k0-p1-m0-s12200264.abc` |
| 8 | B-ts2-step736-B-calib1890-march-03-t1-k0-p1-m0-s12200023 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-B-s2/samples/B-ts2-step736-B-calib1890-march-03-t1-k0-p1-m0-s12200023.abc` |
| 9 | B-ts2-step736-B-calib1890-march-12-t1-k0-p1-m0-s12201328 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-B-s2/samples/B-ts2-step736-B-calib1890-march-12-t1-k0-p1-m0-s12201328.abc` |
| 10 | B-ts2-step736-B-calib1890-march-12-t1-k0-p1-m0-s12201616 | 2 | `model-lane:runs/gen-v1.4.2-calib1890-B-s2/samples/B-ts2-step736-B-calib1890-march-12-t1-k0-p1-m0-s12201616.abc` |

Arm C, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410021 | 0 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410021.abc` |
| 2 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410043 | 0 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410043.abc` |
| 3 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410045 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410045.abc` |
| 4 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410050 | 0 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410050.abc` |
| 5 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410051 | 0 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410051.abc` |
| 6 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410053 | 0 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410053.abc` |
| 7 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410059 | 0 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410059.abc` |
| 8 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410088 | 0 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410088.abc` |
| 9 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410098 | 0 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410098.abc` |
| 10 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410104 | 0 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410104.abc` |

Arm C, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410487 | 3 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410487.abc` |
| 2 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410045 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410045.abc` |
| 3 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410199 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410199.abc` |
| 4 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410883 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410883.abc` |
| 5 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10411702 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10411702.abc` |
| 6 | C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10411825 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10411825.abc` |
| 7 | C-ts0-step736-uncond-t1-k0-p1-m0.05-s10421069 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t1-k0-p1-m0.05-s10421069.abc` |
| 8 | C-ts0-step736-uncond-t1-k0-p1-m0.05-s10421509 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s0/samples/C-ts0-step736-uncond-t1-k0-p1-m0.05-s10421509.abc` |
| 9 | C-ts1-step736-uncond-t0.8-k0-p1-m0.05-s11410023 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s1/samples/C-ts1-step736-uncond-t0.8-k0-p1-m0.05-s11410023.abc` |
| 10 | C-ts1-step736-uncond-t0.8-k0-p1-m0.05-s11410909 | 2 | `eval-lane:runs/sel-v1.4.2-calib1890-C-s1/samples/C-ts1-step736-uncond-t0.8-k0-p1-m0.05-s11410909.abc` |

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
| `model-lane:runs/gen-v1.4.2-calib1890-A-s0` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | A\|0: 2000 |
| `model-lane:runs/gen-v1.4.2-calib1890-B-s0` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B\|0: 2000 |
| `model-lane:runs/gen-v1.4.2-calib1890-B0-s0` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B0\|0: 2000 |
| `eval-lane:runs/sel-v1.4.2-calib1890-C-s0` | yes | 0061735dae38c47bc356be2fc6bfb356a40e4ebc 2026-11-22T14:15:41Z | C\|0: 2000 |
| `model-lane:runs/gen-v1.4.2-calib1890-A-s1` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | A\|1: 2000 |
| `model-lane:runs/gen-v1.4.2-calib1890-B-s1` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B\|1: 2000 |
| `model-lane:runs/gen-v1.4.2-calib1890-B0-s1` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B0\|1: 2000 |
| `eval-lane:runs/sel-v1.4.2-calib1890-C-s1` | yes | 0061735dae38c47bc356be2fc6bfb356a40e4ebc 2026-11-22T14:15:41Z | C\|1: 2000 |
| `model-lane:runs/gen-v1.4.2-calib1890-A-s2` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | A\|2: 2000 |
| `model-lane:runs/gen-v1.4.2-calib1890-B-s2` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B\|2: 2000 |
| `model-lane:runs/gen-v1.4.2-calib1890-B0-s2` | yes | ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z | B0\|2: 2000 |
| `eval-lane:runs/sel-v1.4.2-calib1890-C-s2` | yes | 0061735dae38c47bc356be2fc6bfb356a40e4ebc 2026-11-22T14:15:41Z | C\|2: 2000 |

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

Selected arm C pools excluded in this report (given, too few coherent pieces): `ngram3_sel` n = 89 kept, 88 coherent; `ngram5_sel` n = 99 kept, 89 coherent; `random_sel` n = 0 kept, 0 coherent. Missing (not given, arm C not evaluable): none.

Pieces over the length cap (100,000 quarter notes as scored; extraction error, excluded like a parse failure): `model:A` `A-ts0-step736-uncond-t1-k0-p1-m0-s10100478` (1.206e+25 quarters); `model:A` `A-ts0-step736-uncond-t1-k0-p1-m0-s10101798` (3.85e+05 quarters); `model:A` `A-ts2-step736-uncond-t1-k0-p1-m0-s12101245` (2.001e+05 quarters); `model:A` `A-ts2-step736-uncond-t1-k0-p1-m0-s12101322` (1.656e+07 quarters); `model:B` `B-ts2-step736-B-calib1890-hornpipe_reel-16-t1-k0-p1-m0-s12200776` (5.559e+05 quarters); `model:B0` `B0-ts0-step736-B0-calib1890-minuet-09-t1-k0-p1-m0-s10300884` (3.207e+05 quarters); `model:C` `C-ts0-step736-uncond-t1-k0-p1-m0.05-s10421212` (2.471e+05 quarters); `model:C` `C-ts0-step736-uncond-t0.8-k0-p1-m0.05-s10410994` (6.085e+116 quarters); `ckpt30` `ckpt30-ts0-step221-uncond-t1-k0-p1-m0-s10520141` (3.581e+05 quarters); `ckpt30` `ckpt30-ts0-step221-uncond-t1-k0-p1-m0-s10520855` (1.148e+07 quarters); `ckpt30` `ckpt30-ts0-step221-uncond-t1-k0-p1-m0-s10520949` (1.19e+06 quarters); `ckpt30` `ckpt30-ts0-step221-uncond-t1-k0-p1-m0-s10521089` (3.233e+05 quarters); `ckpt30` `ckpt30-ts0-step221-uncond-t1-k0-p1-m0-s10521522` (6.558e+05 quarters); `ckpt30` `ckpt30-ts0-step221-uncond-t1-k0-p1-m0-s10521532` (1.064e+06 quarters); `ckpt30` `ckpt30-ts0-step221-uncond-t1-k0-p1-m0-s10521654` (3.503e+09 quarters); `ckpt30` `ckpt30-ts1-step221-uncond-t1-k0-p1-m0-s11520583` (1.569e+05 quarters); `ckpt30` `ckpt30-ts1-step221-uncond-t1-k0-p1-m0-s11521702` (2.501e+07 quarters); `ckpt30` `ckpt30-ts1-step221-uncond-t1-k0-p1-m0-s11521766` (1.113e+05 quarters); `ckpt30_sel` `ckpt30-ts1-step221-uncond-t1-k0-p1-m0.05-s11721798` (2.208e+05 quarters); `ckpt30_sel` `ckpt30-ts1-step221-uncond-t0.8-k0-p1-m0.05-s11711596` (8.235e+05 quarters); `ckpt30_sel` `ckpt30-ts2-step221-uncond-t0.8-k0-p1-m0.05-s12710344` (6.064e+10 quarters).

### Training facts and limitations (descriptive)

9. **Model size chosen after a config correction (Amendments 3-5).** The pre-registered size rule (Amendments 1 and 3) chose the ~30M model on abc validation bits per byte: corrected 30M 0.6121, 100M 0.6364, 250M 0.7139. The original 30M rung, run by mistake at twice the documented tokens per optimizer step (524,288 instead of 262,144), scored 1.1239 and is superseded. Amendment 4 fixed that config after the 30M and 100M results were known; the fix changed the choice from 100M to 30M. Both 30M runs are reported.
10. **The score-only control had 3.6x fewer optimizer updates.** Trained for the same number of score epochs, the score-only control took 218 optimizer steps (57M tokens) against 788 for main1909. Any main1909-versus-control contrast therefore mixes "no prose" with "3.6x fewer updates" and is descriptive only (as section 8 already states for that contrast); it cannot attribute a difference to the prose.
11. **All main models are under-trained by design.** Every main run's best checkpoint (lowest validation loss, the pre-registered rule) is its final step: validation loss was still falling at the end of the 4 abc epochs. Generations come from models that had not converged; a longer schedule might change any result in either direction.
12. **Wide spread between training seeds.** abc validation bits per byte across the main1909 seeds range from 0.624 to 0.698. Results are reported per training seed and pooled as pre-registered (training seed is the outer cluster of the statistics, section 4); read the pooled numbers with that spread in mind.

## Exploratory analyses

<!-- prose `exploratory` from eval/results/report_text_v1.4.2/calib1890.json sha-256 24ee8d5d4718 (approved by director 2026-11-23) -->

None in this report.

## Listening panel (S6)

<!-- prose `panel` from eval/results/report_text_v1.4.2/calib1890.json sha-256 24ee8d5d4718 (approved by director 2026-11-23) -->

Pending: the listening panel (REPORT.md section 6) has not been run, so S6 is pending for every confirmatory arm (section 2).

# Evaluation report: experiment `main1909`

Created 2026-11-22 by `eval report`; rendered by `eval render` from report.json (every number below is copied from it).

> **NOT a pre-registered analysis.** Reasons:
> - eval/ has uncommitted changes or prereg.json differs from HEAD: not a frozen analysis
> - arm A was compared with real-music pool(s) ['heldout_pool']; section 8 gives A and E the unconditional baselines only

Notes from the run:

- coherence floors computed from --heldout-features (no --floor-features/val given)
- baseline ngram3: 3 coherent pieces < 100; excluded from comparisons
- baseline random: 1 coherent pieces < 100; excluded from comparisons

Amendments to the protocol in force: Amendment 1 (2026-11-22 00:30 UTC, director; before any size-ladder rung had finished); Amendment 2 (2026-11-22, director; before any generation existed)

## 1. Summary

- **Arm A** (n = 17 analysed samples) shows no elevation over its corpus and baselines. Supported among H1-H5: none.

<!-- WRITE: two or three sentences that say what the tables below show, in the section 10.1 wording above. No claim stronger than the verdict line; anything not in the protocol goes to Exploratory analyses. -->

## 2. Success checklist (PREREGISTRATION.md section 10.1)

| # | criterion | arm A |
|---|---|---|
| S1 | at least 3 of H1-H5 supported | no |
| S2 | co-occurrence above held-out real pieces and every baseline | no |
| S3 | coherence-floor pass share not below the best baseline's | no |
| S4 | copies excluded; 16-beat originality within or above the held-out range | yes |
| S5 | beyond 1909 ragtime (trend endpoint, or H4 supported) | no |
| S6 | listening panel median year after 1910 | pending |
| H6 | coherent modernism (reported separately) | no |
|  | **verdict without the panel** | **no elevation over corpus/baselines** |

## 3. Hypotheses H1-H6

Model minus comparison, one-sided permutation p (Holm across H1-H6 within each comparison), clustered bootstrap 95% CI of the difference, Cliff's delta. A hypothesis is supported only if both comparisons have Holm p < 0.05 and a CI above 0.

### Arm A (confirmatory; n = 17; reference: training corpus; baseline pool: heldout_pool)

Comparison pool (section 8): the unconditional baselines only (n-gram orders 3-5, bar-shuffled, pitch-shuffled, uniform random, and ckpt10/ckpt30 when the model lane provides them); no real-music pool.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0588 | 0.135 | -0.0763 | [-0.216, +0.053] | -0.0763 | 0.945 | 1.000 | heldout_pool | 0 | +0.0588 | [0, +0.176] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.206 | 0.189 | +0.0167 | [-0.222, +0.295] | +0.0588 | 0.443 | 1.000 | heldout_pool | 0 | +0.206 | [+0.0147, +0.454] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0271 | 0.0316 | -0.00445 | [-0.0247, +0.0204] | +0.0127 | 0.652 | 1.000 | heldout_pool | 0 | +0.0271 | [+0.0119, +0.0433] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0 | 0 | [0, 0] | 0 | 1.000 | 1.000 | heldout_pool | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.294 | 0.459 | -0.165 | [-0.464, +0.133] | -0.165 | 0.935 | 1.000 | heldout_pool | 0 | +0.294 | [+0.118, +0.501] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.232 | 0.201 | +0.0309 | [-0.0228, +0.0788] | +0.305 | 0.149 | 0.896 | heldout_pool | 0.2 | +0.032 | [-0.0138, +0.0743] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0 | 0 |
| H1 | `h1_piece_long_short_majority` | 0.0588 | 0.135 |
| H1 | `h1_dotted_ls_share` | 0.0588 | 0.135 |
| H2 | `h2_lhl_per_bar` | 0.103 | 0.0946 |
| H2 | `h2_wnbd` | 0.301 | 0.445 |
| H2 | `h2_vdh_tied_share` | 0 | 0 |
| H2 | `h2_vdh_tied_per_bar` | 0 | 0 |
| H2 | `h2_beat_crossing_sync_per100` | 0 | 0 |
| H3 | `h3_tonic_seventh_end_share` | 0.118 | 0 |
| H3 | `h3_tonic_added6_end_share` | 0 | 0 |
| H3 | `h3_unresolved_dom7_share` | 0.206 | 0.115 |
| H3 | `h3_dom_chain_max` | 1.35 | 1.16 |
| H3 | `h3_iiV_per100` | 0.373 | 2.91 |
| H3 | `h3_iiVI_per100` | 0.373 | 2.91 |
| H3 | `h3_tritone_sub_per100` | 0 | 2.25 |
| H3 | `h3_planing_per100` | 0 | 0 |
| H3 | `h3_five_pc_sonority_share` | 0.0841 | 0.063 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 3.53 | 1.9 |
| H4 | `h4_blue3_per100` | 0 | 0 |
| H4 | `h4_blue7_per100` | 3.53 | 1.9 |
| H4 | `h4_minor_pent_window_share` | 0 | 0 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.0811 |
| H5 | `h5_riff_bar_share` | 0.294 | 0.27 |
| H5 | `h5_call_response_bar_share` | 0 | 0.108 |
| H6 | `h6_wholetone_bar_share` | 0 | 0.0405 |
| H6 | `h6_octatonic_bar_share` | 0 | 0.0154 |
| H6 | `h6_quartal_slice_share` | 0 | 0 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.0811 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.0811 |
| H6 | `h6_pc_entropy` | 2.64 | 2.74 |
| H6 | `h6_polytonal_window_share` | 0 | 0 |

</details>

## 4. Co-occurrence and coherence

Co-occurrence: share of pieces with at least 3 of H1-H5 above the corpus's 95th percentile in the same piece (criterion S2: one-sided permutation p against held-out real pieces and each baseline).

| arm | group | share | p (model greater) |
|---|---|---|---|
| A | model | 0.0% | - |
| A | held-out real pieces | 0.0% | 1.000 |
| A | baseline heldout_pool | 0.0% | 1.000 |

Coherence: share of pieces passing both coherence floors (10th percentile of the val split). S3 compares each arm with the best baseline in its own pool (section 8): generators only for A and E; for B the pool includes `real_continuation` (real music).

Floors: `coh_bar_validity` >= 0.85, `coh_groove_consistency` >= 0.9.

| arm | group | coherence-ok share |
|---|---|---|
| A | model | 94.4% |
| A | held-out real pieces | 86.7% |
| A | baseline heldout_pool | 100.0% |
| A | baseline ngram3 | 30.0% |
| A | baseline random | 10.0% |

## 5. Copying and originality

Copy detector: longest span matching a training piece (8-grams of interval and inter-onset tokens); a sample with >= 4 copied bars is disqualified and excluded from every test (section 6). The detector is not note-length invariant, so the held-out rate is a lower bound.

| group | n | disqualified | median copied bars | max copied bars |
|---|---|---|---|---|
| model:A | 20 | 10.0% | 0 | 5.5 |
| ngram3 | 10 | 0.0% | 0 | 0 |
| random | 10 | 0.0% | 0 | 0 |
| heldout_pool | 15 | 86.7% | 11 | 31 |

Analysis population (coherent): pieces left after copy exclusion and the coherence floor.

| group | n analysed |
|---|---|
| ngram3 | 3 |
| random | 1 |
| heldout_pool | 2 |
| corpus | 37 |
| model:A | 17 |

Originality (Yin et al. 2022): per window (8 or 16 beats, 50% overlap), 1 minus the best cardinality score against the 20 training pieces sharing the most 8-grams with the sample; per-piece mean, then the group mean with a 95% bootstrap CI. S4: the arm's 16-beat mean is not below the lower end of the held-out CI.

| group | 8-beat mean [CI] | n | 16-beat mean [CI] | n |
|---|---|---|---|---|
| heldout_pre1910 (baseline) | 0 [0, 0] | 5 | 0 [0, 0] | 5 |
| model:A | 0.0564 [+0.00476, +0.143] | 5 | 0.21 [+0.153, +0.289] | 5 |
| heldout_pool | 0 [0, 0] | 2 | 0 [0, 0] | 2 |

## 6. Trend extrapolation (section 11)

Fit population: named_composer (37 of 37 training pieces). An arm lands beyond the endpoint when its CI lower bound exceeds the upper 95% bound of the corpus fit's prediction at the window end and the slope is positive (criterion S5).

| metric | slope / decade | endpoint | endpoint hi95 | n fit | years | all-pieces slope (descr.) |
|---|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | +0.000145 | 0.0317 | 0.0636 | 37 | 1703-1874 | +0.000145 |
| `tr_nk_nondiatonic_freq` | -0.00133 | 0.014 | 0.0419 | 37 | 1703-1874 | -0.00133 |
| `h2_vdh_tied_share` | too few dated pieces in window |  |  |  |  |  |

| metric | arm | mean [95% CI] | n | equivalent year | beyond endpoint |
|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | A | 0.0241 [+0.00474, +0.0488] | 17 | 1386 | **no** |
| `tr_nk_nondiatonic_freq` | A | 0.0107 [+0.00434, +0.0198] | 17 | 1934 | **no** |

Equivalent year: the year at which the corpus fit reaches the arm's mean (descriptive; far outside the data it is an extrapolation of a straight line, not a date).

## 9. Examples for listening and rendering (studio lane)

Rule: prereg section 13 as clarified by Amendment 2: per confirmatory arm, from its analysed pieces (copies excluded, coherent population), list (a) unselected = the first 10 by sample_id, shown first; list (b) = the top 10 by co-occurrence count of H1-H5 (ties by sample_id), labelled 'chosen by detector score (hindsight)'; the lists may overlap; illustration only, no criterion uses them.

Arm A, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A_00000 | 0 | `e2e/run_model/samples/A_00000.abc` |
| 2 | A_00001 | 0 | `e2e/run_model/samples/A_00001.abc` |
| 3 | A_00002 | 0 | `e2e/run_model/samples/A_00002.abc` |
| 4 | A_00004 | 0 | `e2e/run_model/samples/A_00004.abc` |
| 5 | A_00005 | 0 | `e2e/run_model/samples/A_00005.abc` |
| 6 | A_00006 | 0 | `e2e/run_model/samples/A_00006.abc` |
| 7 | A_00007 | 0 | `e2e/run_model/samples/A_00007.abc` |
| 8 | A_00009 | 0 | `e2e/run_model/samples/A_00009.abc` |
| 9 | A_00010 | 0 | `e2e/run_model/samples/A_00010.abc` |
| 10 | A_00011 | 0 | `e2e/run_model/samples/A_00011.abc` |

Arm A, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A_00000 | 0 | `e2e/run_model/samples/A_00000.abc` |
| 2 | A_00001 | 0 | `e2e/run_model/samples/A_00001.abc` |
| 3 | A_00002 | 0 | `e2e/run_model/samples/A_00002.abc` |
| 4 | A_00004 | 0 | `e2e/run_model/samples/A_00004.abc` |
| 5 | A_00005 | 0 | `e2e/run_model/samples/A_00005.abc` |
| 6 | A_00006 | 0 | `e2e/run_model/samples/A_00006.abc` |
| 7 | A_00007 | 0 | `e2e/run_model/samples/A_00007.abc` |
| 8 | A_00009 | 0 | `e2e/run_model/samples/A_00009.abc` |
| 9 | A_00010 | 0 | `e2e/run_model/samples/A_00010.abc` |
| 10 | A_00011 | 0 | `e2e/run_model/samples/A_00011.abc` |

## 10. Provenance

| item | value |
|---|---|
| prereg sha256 | `f037684145d8a2b758e0d28f5d13a781b4070e42eeb06fe4e08ba3b5561e7a5b` (DIFFERS from the frozen docs/prereg.json (27bc230e2595): not the frozen protocol) |
| prereg version | draft-3 (2026-11-21, after the dry run on data build v1; numbers re-measured on v1.3, whose score files are byte-identical to the pinned build v1.4.2), not frozen; the director freezes it by copying PREREGISTRATION.md and prereg.json to docs/ and committing |
| eval code commit | `134dd20f8da4d8681758baec9644e8918a90beba` |
| eval/ clean, prereg.json committed unchanged | no, no |
| data build manifest | `e2e/build/manifest.json` |
| data build manifest sha256 | `caf4778d13ef9f035f2509da6f6f02672013c954258c6f800da52851c6207679` |
| protocol text (docs/PREREGISTRATION.md) | `d3a5a83aa9ce462e613513e14d05534f20e95c4da80ef61b2ddeb3d75431ae2b`; committed unchanged: yes; text above '## Amendments' identical to the frozen text (docs/FREEZE.md `4ce8c02de896`): yes |
| amendments at analysis time | Amendment 1 (2026-11-22 00:30 UTC, director; before any size-ladder rung had finished); Amendment 2 (2026-11-22, director; before any generation existed) |
| report created | 2026-11-22 |

| run | frozen | manifest commit | samples per arm|train_seed |
|---|---|---|---|
| `e2e/run_model` | yes | 0dec2bf039e6d7e1a21a97fbf250ee4b71028fe9 2026-11-22T00:36:23Z | A\|0: 20 |

## Exploratory analyses

<!-- WRITE: anything not in the pre-registration, each item labelled "exploratory" with its reason. Leave this section empty rather than mixing exploratory results into sections 1-8. -->

## Listening panel (S6)

<!-- WRITE: S6 results from the panel protocol (REPORT.md section 6) once collected. -->

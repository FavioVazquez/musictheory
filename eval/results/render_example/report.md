# Evaluation report: experiment `main1909`

Created 2026-11-22 by `eval report`; rendered by `eval render` from report.json (every number below is copied from it).

> **NOT a pre-registered analysis.** Reasons:
> - eval/ has uncommitted changes or prereg.json differs from HEAD: not a frozen analysis
> - arm A was compared with real-music pool(s) ['heldout_pool']; section 8 gives A and E the unconditional baselines only

> **Disclosed deviations from the protocol (1):** A syntax check was run on seed-0 pools before they were frozen (section 11).

Notes from the run:

- coherence floors computed from --heldout-features (no --floor-features/val given)
- baseline ngram3: 3 coherent pieces < 100; excluded from comparisons
- baseline random: 1 coherent pieces < 100; excluded from comparisons

Amendments to the protocol in force: Amendment 1 (2026-11-22 00:30 UTC, director; before any size-ladder rung had finished); Amendment 2 (2026-11-22, director; before any generation existed); Amendment 3 (2026-11-22 00:40 UTC, director; operational detail of Amendment 1, before the 100M and 250M rungs reported); Amendment 4 (2026-11-22 01:10 UTC, director; config error found after the 30M and 100M rungs reported, before 250M); Amendment 5 (2026-11-22 ~01:20 UTC, director; factual correction to Amendments 1 and 4)

## 1. Summary

- **Arm A** (n = 17 analysed samples) shows no elevation over its corpus and baselines. Supported among H1-H5: none.
- Read every result with the deviations and training limitations in section 11 (A syntax check was run on seed-0 pools before they were frozen; How an empty or very small selected arm C pool is handled (decided after the selection counts were seen); Per-piece length cap of 100,000 quarter notes (decided 2026-11-22, during the first feature pass on the frozen pools); Classifier and originality inputs matched by run dir and sample id (bug fix, decided 2026-11-22 after the first main1909 report run stopped); calib1890 compared against its own records (bug fix, decided 2026-11-22 after the first complete calib1890 report was read); Calibration B direction check on the main corpus's held-out rags (bug fix, decided 2026-11-22 after the first complete calib1890 report was read); Calibration B best baseline taken from each arm's section 8 pool (decided 2026-11-22 by the director, after the superseded numbers were seen); S3 best baseline taken from each arm's comparison pool (decided 2026-11-23 by the director, after the numbers were seen); Model size chosen after a config correction (Amendments 3-5); The score-only control had 3.6x fewer optimizer updates; All main models are under-trained by design; Wide spread between training seeds).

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

### Per training seed (descriptive)

Rule: descriptive breakdown of the pooled analysis by training seed (the outer cluster, section 4): per arm and train_seed, the analysed n, the coherent share of non-copy samples, and the mean of each hypothesis' primary metric; no test, no criterion uses it. The tests above pool the seeds, with training seed as the outer bootstrap cluster; this table shows how far the seeds agree.

| arm | train_seed | n analysed | coherent share | H1 mean | H2 mean | H3 mean | H4 mean | H5 mean | H6 mean |
|---|---|---|---|---|---|---|---|---|---|
| A | 0 | 17 | 94.4% | 0.0588 | 0.206 | 0.0271 | 0 | 0.294 | 0.232 |
| corpus | - | - | - | 0.135 | 0.189 | 0.0316 | 0 | 0.459 | 0.201 |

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
| 1 | A_00000 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00000.abc` |
| 2 | A_00001 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00001.abc` |
| 3 | A_00002 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00002.abc` |
| 4 | A_00004 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00004.abc` |
| 5 | A_00005 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00005.abc` |
| 6 | A_00006 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00006.abc` |
| 7 | A_00007 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00007.abc` |
| 8 | A_00009 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00009.abc` |
| 9 | A_00010 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00010.abc` |
| 10 | A_00011 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00011.abc` |

Arm A, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A_00000 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00000.abc` |
| 2 | A_00001 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00001.abc` |
| 3 | A_00002 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00002.abc` |
| 4 | A_00004 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00004.abc` |
| 5 | A_00005 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00005.abc` |
| 6 | A_00006 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00006.abc` |
| 7 | A_00007 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00007.abc` |
| 8 | A_00009 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00009.abc` |
| 9 | A_00010 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00010.abc` |
| 10 | A_00011 | 0 | `<tmp>/e2e2/test_end_to_end0/run_model/samples/A_00011.abc` |

## 10. Provenance

| item | value |
|---|---|
| prereg sha256 | `f037684145d8a2b758e0d28f5d13a781b4070e42eeb06fe4e08ba3b5561e7a5b` (DIFFERS from the frozen docs/prereg.json (27bc230e2595): not the frozen protocol) |
| prereg version | draft-3 (2026-11-21, after the dry run on data build v1; numbers re-measured on v1.3, whose score files are byte-identical to the pinned build v1.4.2), not frozen; the director freezes it by copying PREREGISTRATION.md and prereg.json to docs/ and committing |
| eval code commit | `b42edc46145b4e229e9faef36eab25840faee168` |
| eval/ clean, prereg.json committed unchanged | no, no |
| data build manifest | `<tmp>/e2e2/test_end_to_end0/build/manifest.json` |
| data build manifest sha256 | `caf4778d13ef9f035f2509da6f6f02672013c954258c6f800da52851c6207679` |
| protocol text (docs/PREREGISTRATION.md) | `e26be1fdd15744bd49d3bdc3046e7add8ad3c5ca4fcd371c5c916cfd90c27531`; committed unchanged: yes; text above '## Amendments' identical to the frozen text (docs/FREEZE.md `4ce8c02de896`): yes |
| amendments at analysis time | Amendment 1 (2026-11-22 00:30 UTC, director; before any size-ladder rung had finished); Amendment 2 (2026-11-22, director; before any generation existed); Amendment 3 (2026-11-22 00:40 UTC, director; operational detail of Amendment 1, before the 100M and 250M rungs reported); Amendment 4 (2026-11-22 01:10 UTC, director; config error found after the 30M and 100M rungs reported, before 250M); Amendment 5 (2026-11-22 ~01:20 UTC, director; factual correction to Amendments 1 and 4) |
| report created | 2026-11-22 |

| run | frozen | manifest commit | samples per arm|train_seed |
|---|---|---|---|
| `<tmp>/e2e2/test_end_to_end0/run_model` | yes | dbb07dfe1075ef35fba10d974aad605e615c07d0 2026-11-22T04:57:19Z | A\|0: 20 |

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

### Training facts and limitations (descriptive)

9. **Model size chosen after a config correction (Amendments 3-5).** The pre-registered size rule (Amendments 1 and 3) chose the ~30M model on abc validation bits per byte: corrected 30M 0.6121, 100M 0.6364, 250M 0.7139. The original 30M rung, run by mistake at twice the documented tokens per optimizer step (524,288 instead of 262,144), scored 1.1239 and is superseded. Amendment 4 fixed that config after the 30M and 100M results were known; the fix changed the choice from 100M to 30M. Both 30M runs are reported.
10. **The score-only control had 3.6x fewer optimizer updates.** Trained for the same number of score epochs, the score-only control took 218 optimizer steps (57M tokens) against 788 for main1909. Any main1909-versus-control contrast therefore mixes "no prose" with "3.6x fewer updates" and is descriptive only (as section 8 already states for that contrast); it cannot attribute a difference to the prose.
11. **All main models are under-trained by design.** Every main run's best checkpoint (lowest validation loss, the pre-registered rule) is its final step: validation loss was still falling at the end of the 4 abc epochs. Generations come from models that had not converged; a longer schedule might change any result in either direction.
12. **Wide spread between training seeds.** abc validation bits per byte across the main1909 seeds range from 0.624 to 0.698. Results are reported per training seed and pooled as pre-registered (training seed is the outer cluster of the statistics, section 4); read the pooled numbers with that spread in mind.

## Exploratory analyses

<!-- WRITE: anything not in the pre-registration, each item labelled "exploratory" with its reason. Leave this section empty rather than mixing exploratory results into sections 1-8. -->

## Listening panel (S6)

<!-- WRITE: S6 results from the panel protocol (REPORT.md section 6) once collected. -->

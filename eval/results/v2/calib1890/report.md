# v2 evaluation report: experiment `calib1890` (phase v2)

Created 2026-12-01 by `eval report-v2`; rendered by `render_v2` from report.json (every number below is copied from it).

## 1. Provenance

| item | value |
|---|---|
| protocol commit | `cff4acd510021c327434e723f4ae960b5a0dbe43` |
| protocol verified | yes |
| freeze commit | `4f61394` |
| main ref | `main` |
| docs/v2/prereg.json sha256 | `dbae70004caad11dc94416ab882fc0a7fc3a6d9bdcff253cf651133451f465ba` |
| amendments.json sha256 | `7c3fd1c98a0d23165810eda89fef97bf86db38ba5e5d743e1487b0b80d45afe9` |
| PREREGISTRATION.md sha256 | `d7aaa920f08e272f4c9b34284ef6a1c299f848dcde674432b3f5441067e418d3` |
| amendments | A1, A3, A5, A6, A6-prompts, A6-copy-free, A6-armE-S2, A6-armE-S4, A6-frozen-numbers, A7, A7-id |
| data build manifest sha256 | `9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b` |
| data build manifest | `data-lane:data/build/v2/manifest.json` |
| eval code commit | `53a482cb092878deefa1ab956b1c4d856a4e1cd3` |
| eval/ clean | yes |
| prereg version | v2 draft-5 (final audit fixes) (2026-11-23, eval lane, from plan rev 3 approved by the owner 2026-11-23), not frozen; the director freezes it by copying eval/v2/PREREGISTRATION.md and eval/v2/prereg.json to docs/v2/ and committing on main before any v2 model trains |
| report created | 2026-12-01 |
| arm C selection rule checked | 50 run(s): v2: coherence floor + voice bound, then NLL floor, then novelty |

| run | frozen | manifest commit | samples per arm|train_seed |
|---|---|---|---|
| `model-lane:runs/gen-v2-calib1890-A-s0` | yes | de6065d22645049dc434165750cf6fb33218eef7 2026-11-29T22:53:29Z | A\|0: 2000 |
| `model-lane:runs/gen-v2-calib1890-B-s0` | yes | de6065d22645049dc434165750cf6fb33218eef7 2026-11-29T22:53:29Z | B\|0: 2000 |
| `model-lane:runs/gen-v2-calib1890-B0-s0` | yes | de6065d22645049dc434165750cf6fb33218eef7 2026-11-29T22:53:29Z | B0\|0: 2000 |
| `eval-lane:runs/sel-v2-calib1890-C-s0` | yes | 8f949a70c510bd0e35a3ca3ffdb489bac9deaa8f 2026-11-30T23:56:37Z | C\|0: 2000 |
| `model-lane:runs/gen-v2-calib1890-A-s1` | yes | 991305cdfde65f445c8abc4f542c24b75fa33baf 2026-11-30T04:22:26Z | A\|1: 2000 |
| `model-lane:runs/gen-v2-calib1890-B-s1` | yes | 991305cdfde65f445c8abc4f542c24b75fa33baf 2026-11-30T04:22:26Z | B\|1: 2000 |
| `model-lane:runs/gen-v2-calib1890-B0-s1` | yes | 991305cdfde65f445c8abc4f542c24b75fa33baf 2026-11-30T04:22:26Z | B0\|1: 2000 |
| `eval-lane:runs/sel-v2-calib1890-C-s1` | yes | f55aa338b015a7365846e9dfc6e293bbb0b02d90 2026-12-01T01:17:04Z | C\|1: 2000 |
| `model-lane:runs/gen-v2-calib1890-A-s2` | yes | 3e67c9c97d76f3370d64de9addf34cc31de6d48f 2026-11-30T10:04:48Z | A\|2: 2000 |
| `model-lane:runs/gen-v2-calib1890-B-s2` | yes | 3e67c9c97d76f3370d64de9addf34cc31de6d48f 2026-11-30T10:04:48Z | B\|2: 2000 |
| `model-lane:runs/gen-v2-calib1890-B0-s2` | yes | 3e67c9c97d76f3370d64de9addf34cc31de6d48f 2026-11-30T10:04:48Z | B0\|2: 2000 |
| `eval-lane:runs/sel-v2-calib1890-C-s2` | yes | 699ac589386b8602a3e0180c47ba23fa5c9c08e2 2026-12-01T02:49:19Z | C\|2: 2000 |
| `model-lane:runs/gen-v2-calib1890-A-s3` | yes | acba7b6f7840b2ee6ec379f4698d5cac0745e256 2026-11-30T15:32:14Z | A\|3: 2000 |
| `model-lane:runs/gen-v2-calib1890-B-s3` | yes | acba7b6f7840b2ee6ec379f4698d5cac0745e256 2026-11-30T15:32:14Z | B\|3: 2000 |
| `model-lane:runs/gen-v2-calib1890-B0-s3` | yes | acba7b6f7840b2ee6ec379f4698d5cac0745e256 2026-11-30T15:32:14Z | B0\|3: 2000 |
| `eval-lane:runs/sel-v2-calib1890-C-s3` | yes | b3ca56861c31b366060517dadc6750fbe65d30bc 2026-12-01T04:22:20Z | C\|3: 2000 |
| `model-lane:runs/gen-v2-calib1890-A-s4` | yes | 055b8c58f23a7b1ad45db97fb753db412224c6ab 2026-11-30T21:29:24Z | A\|4: 2000 |
| `model-lane:runs/gen-v2-calib1890-B-s4` | yes | 055b8c58f23a7b1ad45db97fb753db412224c6ab 2026-11-30T21:29:24Z | B\|4: 2000 |
| `model-lane:runs/gen-v2-calib1890-B0-s4` | yes | 055b8c58f23a7b1ad45db97fb753db412224c6ab 2026-11-30T21:29:24Z | B0\|4: 2000 |
| `eval-lane:runs/sel-v2-calib1890-C-s4` | yes | 916ce5445acac86a5d127743f7d4f43d7de3241f 2026-12-01T05:54:57Z | C\|4: 2000 |

## 2. Report facts (deviations first)

Disclosed facts from eval/v2/report_facts.json, in the order the report holds them (deviations first).

1. **omr_tuning_dev_download_before_rule** (deviation, 2026-11-23): The frozen protocol (section 2, OMR tool tuning) requires the fidelity metric and the adoption rule to be committed before the tuning dev set is downloaded. The data lane committed the dev draw at f4544eb (16:54 UTC, after the freeze at 16:44 UTC), downloaded it and began running it with the registered settings (S0) before committing the metric and the rule (FRAME.md amendment A5, a54b636, 17:18 UTC). Seen before A5: a gate readout on 9 dev items (2 of 9 movements passing). No fidelity number had been computed and no tuning variant had run. The rule committed is the protocol's, made stricter by Bonferroni adjustment over the three pre-declared variants. Gate pass rate never enters the choice. Disclosed by the data lane in A5. With N = 11 matched dev items and Bonferroni over 3 variants, A5 has little power, so fallback A (the registered settings stand and the low OMR yield is reported) is the likely outcome; that outcome is acceptable and pre-declared.
2. **nd_hand_check_scope** (implementation_note, 2026-11-23): The protocol asks for an imprint hand check on every OMR item with an n.d. estimated year in 1900-1909 (11 by the leakage auditor's count). The data lane checks every drawn n.d. item in the 1900s stratum (18), a superset.
3. **ladder_30m_budget_grid** (limitation, 2026-11-23): Ladder section (descriptive). 30M rung, abc val BPB by piece bootstrap (691 untransposed v1.4.2 main1909 val pieces, 2,000 replicates, default_rng(20261121)): cool0.5x 0.4295 [0.4039, 0.4541], cool1x 0.3780 [0.3549, 0.3998], cool2x 0.3486 [0.3272, 0.3695] (mt-score whole-piece BPB; the trainer's windowed val BPB, which decides: 0.4531 / 0.4024 / 0.3731). Paired gains with the rule's denominator ((pick - larger) / pick, same resampled pieces): 0.5x vs 1x +12.00% [+11.58, +12.41], 1x vs 2x +7.77% [+7.46, +8.08]. At 30M the largest budget (2R) still improves by about 8% over 1R, so the pre-registered {0.5, 1, 2} x R grid may stop short of the optimum: a limitation of the frozen design, not a rule change (director, 2026-11-23).
4. **a4_unknown_birth_year** (implementation_note, 2026-11-23): A4 class bound (section 2: unique Wikidata resolution, born on or before 1895, died after 1909; kept by Amendment 1 item 2). Section 2 is silent on a composer with no birth year on Wikidata. Director ruling: an unknown birth year does not meet "born on or before 1895", so the work is outside the class and excluded (undated items are excluded, never guessed). This affects 1 PDMX work; the birth bound removes 196 works in all (195 born 1896-1909 plus this one), leaving C = 994. No amendment, since the frozen wording already implies it. Recorded by the data lane in FRAME A4 (b749d24 and later).
5. **classifier_references_v142** (implementation_note, 2026-11-24): v2 references are every admitted record dated 1912-1935 (section 2: "works dated 1912-1935 only"; genre-blind frame), so build v2 adds 422 non-jazz a3 kern records to them (Creighton's Nova Scotia songs, 1932, 152; Densmore's Teton Sioux songs, 1918, 245; Scriabin, 25), each passing the v1.4.2 dating rules (director, 2026-11-24). v1.4.2's references were already mostly folk and art music (176: 89 Essen folk songs, 48 Polish art-music scores, 22 PDMX, 15 Weimar Jazz Database solos, 2 Joplin). Uses of the reference pool in the frozen v2 protocol: (1) section 15's period classifiers take every reference as a positive, so their results shift; they are secondary with no criterion, and the report adds, as a descriptive sensitivity (sensitivities.classifiers_v142_references), the same classifiers trained on v1.4.2's references alone against the same v2 negatives and scored on the same pools. (2) Judge 1's late anchors (section 14.1) are drawn from references in no V1/V2 set; their pool grows, but anchors belong to no scored set and decide nothing; the report gives the anchors' counts by source. Defined by tags and unaffected: the S6 gate sets V1 (jazz-family, blues, rag, stride, stomp, early_jazz), V2 (rag, blues, stride, stomp, early_jazz) and V-calib (held-out rags); the report checks that none of the 422 carries one of those tags. Judge 1's year MAE is computed on the gate sets' real pieces, not on anchors. Both classifier versions are computed only after build v2 is frozen and pinned (section 2 order and gate: no classifier code reads a v2 record before). No rule changed.
6. **judge1_year_mae_scope** (implementation_note, 2026-11-24): Section 14.3 reports judge 1's year error (MAE of the judged year against the true year) descriptively but does not say over which pieces. Decided by the director on 2026-11-24, before any v2 data or judge run: the MAE uses the real pieces of the validation-gate sets only (V1, V2, V-calib, after the recognised-piece exclusion), never the batch anchors. Changes to the anchor pool (e.g. the 1912-1935 references added in build v2) therefore cannot move it. No rule changed.
7. **s6_v1_jazz_family_tags** (implementation_note, 2026-11-25): Section 14.3's V1 takes every 1912-1935 reference "with a jazz-family, blues, rag, stride, stomp or early_jazz tag" but does not list the jazz-family tags. Read as any tag starting with `jazz`; in build 10 that is only `jazz_solo_transcription` (the transcribed solos, which the text names as part of V1: "composed or transcribed"). Fixed in code (mtjudge.sets, eval bf6b49c) before any judge run (director, 2026-11-25). No rule changed.
8. **s6_v2_small_sets** (limitation, 2026-11-25): S6-auto validation set V2 (section 14.3) on build 10 has 8 held-out main1909 pieces (1895-1909, tagged rag, cakewalk or march) against 17 composed 1912+ references. With so few pieces the bootstrap CI of its AUC is wide, so the pass rule (AUC >= 0.70 with the lower bound > 0.50) has little power: a judge that separates the classes moderately well may fail V2 by chance. A limitation of the frozen design, not a rule change (director, 2026-11-25).
9. **s6_judge2_unrenderable_vcalib** (implementation_note, 2026-11-25): One V-calib neg piece (render key g2-ea32526195e9b851, a calib1890 test bass part in 2/1) opens with eight bars of rests, so at quarter = 100 its first 30 s (section 14.2, kept as frozen) hold no note and it cannot be rendered. Following section 14.1's precedent for excerpts the transposer refuses (skipped and counted), judge 2 scores V-calib on 67 neg against 8 pos pieces; judge 1 keeps all 60 neg pieces (director, 2026-11-25). No rule changed.
10. **s6_judge2_loudness_two_pass** (implementation_note, 2026-11-25): Amendment 3 fixes judge 2's renders at -20 LUFS. The studio's first renders (render code b552b7e) used the panel path's single-pass loudnorm, which does not land short excerpts exactly: main1909 median -19.85 LUFS (range -21.0 to -17.6; 81 of 94 within 1 LU), calib1890 median -19.8 (range -22.0 to -18.6; 58 of 67 within 1 LU), measured by EBU R128. Before any judge-2 score, the director ruled (2026-11-25) that the judge-2 set is re-rendered with a separate render mode: a two-pass linear gain to exactly -20.0 LUFS, the panel path left unchanged. A file whose linear gain would push the true peak above 0 dBFS keeps the gain that reaches the peak cap (no limiter), is marked, and is counted. Re-render (studio render code 3a377ab, loudness mode "linear", BS.1770-4 integrated loudness): 160 of 161 files at -20.000 LUFS (within 0.002), 1 peak-limited (calib1890 g2-3f9e41983e201f48 at -20.107 LUFS, true peak 0.0 dBTP), 0 clipped samples; gains +0.27 to +20.76 dB. Judge 2 was run only on these renders. Implementation change; no rule changed.
11. **s6_judge2_failed_gate** (limitation, 2026-11-25): The audio judge (MAEST) did not separate pre- from post-1910 synthesized piano renders in the validation gate (main1909 V1 AUC 0.488, V2 0.691; calib1890 V-calib 0.530; its jazz-family scores were near zero in every group, group means 0.011-0.023). By section 14.3, S6-auto rests on judge 1 alone (director, 2026-11-25).
12. **s6_judge2_top_labels** (descriptive, 2026-11-25): On the gate renders, judge 2's top Discogs label was mostly Classical---Modern: 65 of 94 main1909 excerpts and 36 of 67 calib1890 excerpts, followed by Classical---Classical and Classical---Impressionist. Descriptive; decides nothing.
13. **text_val_cross_edition_duplicates** (limitation, 2026-11-25): The model lane's pilot-data audit (2026-11-25, CLEAN overall) found that build v2's text_val holds other scans or editions of books that are in text_train, split apart by the id hash. Examples: Hubbard 1908, 99.4% of word 8-grams shared; 2 of 8 val music_prose documents 97-99% duplicated in train; 4 of 86 val general windows verbatim in train. So text-stream val loss and BPB are inflated downward and are reported only with this caveat. No registered decision uses them: checkpoints follow the abc-stream val loss (section 3.1; the trainer's --select-metric auto = abc), the ladder's 1% rule and branch scores use abc val BPB (section 3.3), arm C's NLL floor and the ablation use abc pieces (sections 4.3, 16). The ladder's per-stream BPB (section 3.3, 'every rung is reported') is descriptive. Checked against the frozen text by eval (director, 2026-11-25).
14. **v2_floors_non_omr_fix** (implementation_note, 2026-12-01): Found and fixed before any v2 report result was computed. The report code's coherence floors (mteval.report.coherence_floors) ignored prereg.json coherence.floor_sources_excluded (["omr"]), so a v2 report would have set its floors on every val piece instead of the experiment's non-OMR val pieces (section 8; eval/v2/frozen_numbers.json). Found by reading the code at about 05:50 UTC on 2026-12-01; fixed test-first in eval commit a3690c1 (2026-12-01 05:58:19 UTC): the floors now drop the excluded sources, and report-v2 refuses unless its computed floors equal frozen_numbers.json metric by metric. An implementation fix that makes the code follow the frozen protocol; not a protocol change (director, 2026-12-01).
15. **v2_sensitivity_hooks** (implementation_note, 2026-12-01): The section 16 sensitivities were implemented before any v2 report result was computed, test-first: report-v2 --sensitivity strict_coherence (floors at the non-OMR val 25th percentile, checked against frozen_numbers.json floors_strict_p25), --sensitivity no_omr (OMR records out of the corpus comparator, held-out sets, floor split and real-music pools) and --sensitivity arm_C_phase_one_rule (arm C and its selected null pools re-selected under the unchanged phase-one rule, select_pools.sh RULE=phase_one into sel-v2p1-*), each its own report on the same frozen runs; report-v2-merge puts them under sensitivities, with H4 without proto_blues (the v2 build flags no record proto_blues, so it equals the primary H4, stated) and the split-policy rows copied at their pinned sha256. Eval commit a3690c1 (2026-12-01 05:58:19 UTC). The no-OMR sensitivity also removes OMR records from S6-auto's held-out comparator and validation sets (section 2): eval commit 379af73 (2026-12-01 06:01:08 UTC).
16. **v2_verdict_key** (implementation_note, 2026-12-01): Written before any v2 report result was computed: success[arm].verdict states the section 10.1 verdict in P1 section 10.1's frozen wording with S6 = S6-auto ("the model produced post-1909-like music in the sense pre-registered here" only with all six; "proto-features (<supported hypotheses>)" for any supported hypothesis without all six; "no elevation over its corpus and baselines" otherwise). The phase-one key verdict_without_panel (S1-S5 only, phase one's code strings) is kept unchanged beside it. Eval commit after 609ba51 on 2026-12-01 (see the commit adding this note).
17. **arm_c_p1_overflow_guard** (implementation_note, 2026-12-01; revised 2026-12-02): The arm C descriptor guard was added after the arm_C_phase_one_rule sensitivity's selection sel-v2p1-calib1890-C-s0 failed with OverflowError (a piece whose length overflows a float, at float(piece.end) in mtselect.select.descriptors). With the director's go (2026-12-01), such a piece is excluded like a piece without attacks (eval commit 353bca6, test added), and only that selection was rerun. The guard applies only to the arm-C phase-one-rule sensitivity: every other selection (the 99 other phase-one-rule selections and all v2-rule selections of the confirmatory reports) was computed before the guard existed, and such a piece would have stopped them with the same error. The guard excluded 1 piece: a calib1890 arm C pool piece (training seed 0) that had passed the NLL floor. The rerun's reference set is the same as the other calib1890 selections' (same reference ids sha256, n 15,778).
18. **h4_blue_hash_seed** (limitation, 2026-12-02): H4 blue-note rates depend on Python's hash seed for a few pieces (found by the stage-5 cache integrity pass, 2026-12-01/02; the detector is unchanged). What: the H4 blue-note detector (mteval.features.harmony.blues_features) checks whether a b3, b5 or b7 melody note is spelled as a lowered degree against the spelling of the chord's root; when a chord segment spells its root two or more ways (for example F# and Gb), it uses whichever spelling a Python frozenset lists first, and that order follows the per-process string hash seed. So h4_blue3_per100, h4_blue5_per100, h4_blue7_per100 and h4_blue_any_per100 of such a piece can differ between processes; each report used one realisation per run (the same cache in a primary and its sensitivities). How many pieces: main1909 194 of 222,486, calib1890 221 of 221,156, control 5 of 10,000 generated or baseline pieces the reports read, and 2 of 40,243 build split rows (training, validation, test and the post-1911 references), which are one record counted in both experiments' training splits; 23 pieces the scan could not analyse (extraction errors, as in the reports) are not counted. Bounds, from recomputing every affected piece under PYTHONHASHSEED 0-9 and with both spelling orders (every value the reports used is one of these realisations: 0 exceptions; for the 8 pieces that spell a root three or more ways these 12 realisations need not be every possible order); changes are measured from the reported value, and the bounds are conservative: every affected piece of a group's runs or build split counts, divided by the report's population size: one piece's h4_blue_any_per100 moves by at most 20 per 100 melody notes; the H4 secondary means (report.md per-arm secondary metrics; report.json primary[arm].hypotheses.H4.secondary, mean_model and mean_corpus for h4_blue_any_per100, h4_blue3_per100 and h4_blue7_per100) move by at most 0.00124 per 100 notes; in the section 15 features classifier the share above threshold does not move for the model arms (A, B, B0, C) and moves by at most 0.0195 in any group, the largest in the small n-gram baseline groups (n 103 to 284; at most 0.0054 in any other group), and the mean score moves by at most 0.0077 (rescored with each piece's seed-min and seed-max values; the classifier's threshold, AUC, TPR and FPR were fitted once on build features that include these columns for the build pieces counted above and were not refitted; the sequence classifier does not read them; the descriptive classifiers_v142_references sensitivity's features classifier also reads them and is not bounded here); the base-rate means of these columns (eval/results/baserates_v2) move by at most 1.02e-05. No primary or verdict input reads these columns: H4's primary metric is h4_12bar_any (chord roots only), and the blue-note rates are H4 secondary metrics (v2 section 6: P1 section 5's primaries and secondaries, unchanged); S1-S6 and the verdict (v2 section 10.1, P1 section 10.1) read the primaries, trend, coherence, copies and S6-auto. A deterministic tie-break is proposed for the owner as an amendment for stage 6 (eval/v2/proposals/amendment_blue_tiebreak.md), not applied: stage 6 uses the same detector unless it is adopted first. Computed by eval/scripts/blue_tiebreak_scan.py and eval/scripts/blue_tiebreak_bounds.py (outputs kept in the eval lane's git-ignored runs/).
19. **v2_samples_held** (descriptive, 2026-12-02): The generated v2 sample pools (owner ruling, 2026-12-02) and the S6 excerpt texts (director's rule, 2026-12-02, after a mechanical check of the published groups' excerpts; s6_publication_scope) are not published with this report; they follow after launch, once the samples the section 7 copy check disqualified are removed and the samples' text lines are checked for overlap with the text corpus.
20. **prereg_version_string** (implementation_note, 2026-12-02): The prereg_version string at the top of each report ("... not frozen; the director freezes it ...") is prereg.json's version field as written while drafting; it was not updated at the freeze. The protocol these reports used is identified by hash, not by that string: provenance.protocol shows it verified against main (freeze commit 4f61394, protocol commit cff4acd, prereg, amendments and PREREGISTRATION sha256).
21. **h2_wnbd_outlier** (descriptive, 2026-12-02): main1909 arm A's H2 secondary h2_wnbd has mean 1.563e+19 against the corpus's 1.23 because of one piece: among arm A's 9,993 extracted pieces (all seeds, before the coherence and copy filters) one has h2_wnbd 1.183e+23, and it is in the 7,571-piece analysis population (1.563e+19 x 7,571 = 1.183e+23); over the 9,993 extracted pieces without it the mean is 1.28 (median 1.24). Arms B and B0 have no value above 12. The secondary is descriptive (no test); H2's primary metric is h2_lhl_melody_per_bar, which this piece does not move.

Also in this report, shown in the section they concern: **s6_gate_collection** (deviation, S6-auto); **arm_c_s3_selected_pools** (deviation, Success checklist); **arm_c_s3_changes_note** (deviation, Changes from phase one); **s6_judge_runs_invalid** (descriptive, S6-auto); **ops_clf_sequence_restart** (operation, Operations log); **ops_main1909_primary_restart** (operation, Operations log); **ops_report_workers** (operation, Operations log); **s6_publication_scope** (descriptive, S6-auto); **ops_cache_integrity_pass** (operation, Operations log); **s6_judge1_year_mae_and_anchors** (descriptive, S6-auto).

## 3. Replication

Not present in this report (main1909 arm A H3 only).

## 4. Success checklist (v2 protocol; S2 and S4 combine the full and copy-free held-out sets)

| # | criterion | arm A | arm B | arm C |
|---|---|---|---|---|
| S1 | at least 3 of H1-H5 supported | no | no | no |
| S2 | co-occurrence above held-out real pieces and every baseline | no | no | no |
| S3 | coherence-floor pass share not below the best baseline's | no | no | not computed under the registered rule (unselected pools) |
| S4 | copies excluded; 16-beat originality within or above the held-out range | yes | yes | no |
| S5 | beyond 1909 ragtime (trend endpoint, or H4 supported) | no | no | no |
| S6 | listening panel (replaced in v2) | replaced by S6-auto | replaced by S6-auto | replaced by S6-auto |
| S6-auto | automated listening panel (section 14) | not met | not met | not met |
| verdict | section 10.1 wording, S6 = S6-auto | no elevation over its corpus and baselines | no elevation over its corpus and baselines | no elevation over its corpus and baselines |
| H6 | coherent modernism (reported separately) | no | no | no |
|  | **verdict without the panel** | **no elevation over corpus/baselines** | **no elevation over corpus/baselines** | **no elevation over corpus/baselines** |


Notes on this checklist (report facts):

1. **arm_c_s3_selected_pools** (deviation, 2026-12-02): In the main1909 and calib1890 reports and their sensitivity reruns, arm C's S3 was not computed under the registered rule (the score-only control has no arm C; found by the stage-5 fact-check, 2026-12-02, after the reports were computed; director's ruling). The registered rule (prereg.json selection_C s3_on; PREREGISTRATION v2 sections 4.3 and 10.1) compares arm C's unselected 10,000-piece pools with the unselected null pools; that value is not in these reports and follows after launch. What the report code computed instead, and which is NOT the registered value: arm C's selected pool against the selected null pools, coherence-floor pass share 100% against 100% ("met"). That is true by construction: the v2 selection keeps only pieces that pass the coherence floor, so every selected pool passes it. The sensitivity reruns' arm C S3 values are also selected-pool comparisons, not registered values (no_omr, at the registered floors with the v2 selection: met by construction; arm_C_phase_one_rule, whose phase-one selection applies no coherence filter: not met in either experiment; strict_coherence floors: not met). No verdict depends on S3 here: arm C meets neither S1 nor S2 in either experiment.
## 5. Hypotheses H1-H6 per arm

Model minus comparison, one-sided permutation p (Holm across H1-H6 within each comparison), clustered bootstrap 95% CI of the difference, Cliff's delta. A hypothesis is supported only if both comparisons have Holm p < 0.05 and a CI above 0.

### Arm A (confirmatory; n = 7584; reference: training corpus; baseline pool: ckpt10, ckpt30, ngram3, ngram4, ngram5, random, shuffle_bars, shuffle_pitches)

Comparison pool (section 8): the unconditional baselines only (n-gram orders 3-5, bar-shuffled, pitch-shuffled, uniform random, and ckpt10/ckpt30 when the model lane provides them); no real-music pool.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0775 | 0.0945 | -0.017 | [-0.0225, -0.0114] | +0.0185 | 1.000 | 1.000 | shuffle_pitches | 0.0916 | -0.0141 | [-0.0205, -0.00784] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 1.94 | 0.603 | +1.33 | [+0.115, +3.41] | +0.0501 | <0.001 | 0.002 | ckpt10 | 20 | -18.1 | [-31.3, -7.68] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0415 | 0.0211 | +0.0204 | [+0.0161, +0.0243] | +0.273 | <0.001 | <0.001 | shuffle_pitches | 0.0842 | -0.0428 | [-0.0475, -0.0382] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000303 | -0.000303 | [-0.000681, -7.57e-05] | -0.000303 | 1.000 | 1.000 | ngram3 | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.0417 | 0.0648 | -0.0232 | [-0.0337, -0.0123] | -0.0232 | 1.000 | 1.000 | ckpt30 | 0.0901 | -0.0484 | [-0.0598, -0.0364] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.195 | 0.176 | +0.0194 | [+0.0154, +0.0231] | +0.213 | <0.001 | <0.001 | random | 0.401 | -0.206 | [-0.211, -0.201] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.0135 | 0.0124 |
| H1 | `h1_piece_long_short_majority` | 0.0268 | 0.0409 |
| H1 | `h1_dotted_ls_share` | 0.0637 | 0.0817 |
| H2 | `h2_lhl_per_bar` | 2.14 | 0.515 |
| H2 | `h2_wnbd` | 1.23 | 1.24 |
| H2 | `h2_vdh_tied_share` | 0.388 | 0.364 |
| H2 | `h2_vdh_tied_per_bar` | 0.00979 | 0.00944 |
| H2 | `h2_beat_crossing_sync_per100` | 2.38 | 3.34 |
| H3 | `h3_tonic_seventh_end_share` | 0.0328 | 0.0118 |
| H3 | `h3_tonic_added6_end_share` | 0.00682 | 0.00329 |
| H3 | `h3_unresolved_dom7_share` | 0.283 | 0.171 |
| H3 | `h3_dom_chain_max` | 0.922 | 0.792 |
| H3 | `h3_iiV_per100` | 0.776 | 0.847 |
| H3 | `h3_iiVI_per100` | 0.291 | 0.507 |
| H3 | `h3_tritone_sub_per100` | 0.00129 | 0.000627 |
| H3 | `h3_planing_per100` | 0.0186 | 0.0166 |
| H3 | `h3_five_pc_sonority_share` | 0.104 | 0.0667 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.327 | 0.139 |
| H4 | `h4_blue3_per100` | 0.047 | 0.0135 |
| H4 | `h4_blue7_per100` | 0.273 | 0.124 |
| H4 | `h4_minor_pent_window_share` | 0.000856 | 0.000862 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.00499 |
| H5 | `h5_riff_bar_share` | 0.00402 | 0.0023 |
| H5 | `h5_call_response_bar_share` | 0.00144 | 0.0132 |
| H6 | `h6_wholetone_bar_share` | 0.00549 | 0.0044 |
| H6 | `h6_octatonic_bar_share` | 0.0421 | 0.0429 |
| H6 | `h6_quartal_slice_share` | 0.00138 | 0.000755 |
| H6 | `h6_twelve_tone_rows` | 0.000132 | 0.000984 |
| H6 | `h6_irregular_meter_bar_share` | 1.34e-05 | 0.000208 |
| H6 | `h6_pc_entropy` | 2.92 | 2.82 |
| H6 | `h6_polytonal_window_share` | 0.0368 | 0.0148 |

</details>

### Arm B (confirmatory; n = 7919; reference: training corpus; baseline pool: ckpt10, ckpt30, ngram3, ngram4, ngram4p, ngram5, ngram5p, random, real_continuation, shuffle_bars, shuffle_pitches)

Comparison pool (section 8): the prompt-matched pools (`ngram<n>p`, `real_continuation`) plus the unconditional baselines. `real_continuation` is real pre-cutoff music, so for a given metric the best baseline, and in S3 the coherence comparison, can be real music rather than a generator.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.149 | 0.0945 | +0.0545 | [+0.0315, +0.078] | +0.0324 | <0.001 | <0.001 | real_continuation | 0.161 | -0.0119 | [-0.0853, +0.0601] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.423 | 0.603 | -0.18 | [-0.272, -0.0836] | -0.224 | 1.000 | 1.000 | ckpt10 | 20 | -19.6 | [-32.8, -9.41] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.00461 | 0.0211 | -0.0165 | [-0.0183, -0.0147] | -0.397 | 1.000 | 1.000 | shuffle_pitches | 0.0842 | -0.0796 | [-0.0823, -0.0768] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000303 | -0.000303 | [-0.000605, -7.57e-05] | -0.000303 | 1.000 | 1.000 | ngram3 | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.0179 | 0.0648 | -0.0469 | [-0.0543, -0.0388] | -0.0469 | 1.000 | 1.000 | ckpt30 | 0.0901 | -0.0721 | [-0.0817, -0.0623] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.216 | 0.176 | +0.0407 | [+0.0351, +0.0459] | +0.34 | <0.001 | <0.001 | random | 0.401 | -0.185 | [-0.191, -0.178] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.00493 | 0.0124 |
| H1 | `h1_piece_long_short_majority` | 0.101 | 0.0409 |
| H1 | `h1_dotted_ls_share` | 0.144 | 0.0817 |
| H2 | `h2_lhl_per_bar` | 0.398 | 0.515 |
| H2 | `h2_wnbd` | 1.52 | 1.24 |
| H2 | `h2_vdh_tied_share` | 0.354 | 0.364 |
| H2 | `h2_vdh_tied_per_bar` | 0.00345 | 0.00944 |
| H2 | `h2_beat_crossing_sync_per100` | 1.52 | 3.34 |
| H3 | `h3_tonic_seventh_end_share` | 0.0186 | 0.0118 |
| H3 | `h3_tonic_added6_end_share` | 0.00313 | 0.00329 |
| H3 | `h3_unresolved_dom7_share` | 0.0687 | 0.171 |
| H3 | `h3_dom_chain_max` | 0.214 | 0.792 |
| H3 | `h3_iiV_per100` | 0.209 | 0.847 |
| H3 | `h3_iiVI_per100` | 0.093 | 0.507 |
| H3 | `h3_tritone_sub_per100` | 0.000213 | 0.000627 |
| H3 | `h3_planing_per100` | 0.1 | 0.0166 |
| H3 | `h3_five_pc_sonority_share` | 0.0145 | 0.0667 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.0574 | 0.139 |
| H4 | `h4_blue3_per100` | 0.00527 | 0.0135 |
| H4 | `h4_blue7_per100` | 0.0509 | 0.124 |
| H4 | `h4_minor_pent_window_share` | 0.000356 | 0.000862 |
| H5 | `h5_aaba_bridge_count` | 0.000126 | 0.00499 |
| H5 | `h5_riff_bar_share` | 0.000733 | 0.0023 |
| H5 | `h5_call_response_bar_share` | 0.00544 | 0.0132 |
| H6 | `h6_wholetone_bar_share` | 0.0111 | 0.0044 |
| H6 | `h6_octatonic_bar_share` | 0.0273 | 0.0429 |
| H6 | `h6_quartal_slice_share` | 0.000117 | 0.000755 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000984 |
| H6 | `h6_irregular_meter_bar_share` | 1.49e-06 | 0.000208 |
| H6 | `h6_pc_entropy` | 2.62 | 2.82 |
| H6 | `h6_polytonal_window_share` | 0.0108 | 0.0148 |

</details>

### Arm B0 (descriptive; n = 8548; reference: training corpus; baseline pool: none)

Comparison pool (section 8): as for B (descriptive control arm).

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.104 | 0.0945 | +0.00942 | [-0.00376, +0.0232] | +0.017 | <0.001 | 0.002 | - | - | - | - | - | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.556 | 0.603 | -0.0464 | [-0.161, +0.14] | -0.0997 | 0.883 | 1.000 | - | - | - | - | - | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0316 | 0.0211 | +0.0105 | [+0.00819, +0.0129] | +0.249 | <0.001 | <0.001 | - | - | - | - | - | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000303 | -0.000303 | [-0.000605, -7.57e-05] | -0.000303 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.0652 | 0.0648 | +0.000326 | [-0.0124, +0.0136] | +0.000326 | 0.472 | 1.000 | - | - | - | - | - | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.192 | 0.176 | +0.0166 | [+0.0125, +0.0205] | +0.185 | <0.001 | <0.001 | - | - | - | - | - | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.0327 | 0.0124 |
| H1 | `h1_piece_long_short_majority` | 0.054 | 0.0409 |
| H1 | `h1_dotted_ls_share` | 0.0709 | 0.0817 |
| H2 | `h2_lhl_per_bar` | 0.73 | 0.515 |
| H2 | `h2_wnbd` | 0.866 | 1.24 |
| H2 | `h2_vdh_tied_share` | 0.357 | 0.364 |
| H2 | `h2_vdh_tied_per_bar` | 0.00914 | 0.00944 |
| H2 | `h2_beat_crossing_sync_per100` | 1.26 | 3.34 |
| H3 | `h3_tonic_seventh_end_share` | 0.0309 | 0.0118 |
| H3 | `h3_tonic_added6_end_share` | 0.00714 | 0.00329 |
| H3 | `h3_unresolved_dom7_share` | 0.299 | 0.171 |
| H3 | `h3_dom_chain_max` | 1.04 | 0.792 |
| H3 | `h3_iiV_per100` | 0.933 | 0.847 |
| H3 | `h3_iiVI_per100` | 0.43 | 0.507 |
| H3 | `h3_tritone_sub_per100` | 0.00212 | 0.000627 |
| H3 | `h3_planing_per100` | 0.0225 | 0.0166 |
| H3 | `h3_five_pc_sonority_share` | 0.103 | 0.0667 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.336 | 0.139 |
| H4 | `h4_blue3_per100` | 0.034 | 0.0135 |
| H4 | `h4_blue7_per100` | 0.296 | 0.124 |
| H4 | `h4_minor_pent_window_share` | 0.00131 | 0.000862 |
| H5 | `h5_aaba_bridge_count` | 0.000468 | 0.00499 |
| H5 | `h5_riff_bar_share` | 0.00677 | 0.0023 |
| H5 | `h5_call_response_bar_share` | 0.00121 | 0.0132 |
| H6 | `h6_wholetone_bar_share` | 0.00558 | 0.0044 |
| H6 | `h6_octatonic_bar_share` | 0.0666 | 0.0429 |
| H6 | `h6_quartal_slice_share` | 0.00132 | 0.000755 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000984 |
| H6 | `h6_irregular_meter_bar_share` | 1.28e-05 | 0.000208 |
| H6 | `h6_pc_entropy` | 2.99 | 2.82 |
| H6 | `h6_polytonal_window_share` | 0.0279 | 0.0148 |

</details>

### Arm C (confirmatory; n = 9395; reference: heldout_sel (selected held-out pool); baseline pool: ckpt10_sel, ckpt30_sel, ngram5_sel, shuffle_bars_sel, shuffle_pitches_sel)

Comparison pool (section 8): only the selection-aware null pools (`C:`-scoped); the reference is the selected held-out pool (`heldout_sel`), not the training corpus.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0695 | 0.136 | -0.0668 | [-0.0876, -0.0461] | -0.192 | 1.000 | 1.000 | shuffle_bars_sel | 0.0953 | -0.0257 | [-0.036, -0.0157] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.169 | 1.08 | -0.91 | [-1.21, -0.615] | -0.403 | 1.000 | 1.000 | ckpt10_sel | 7.48 | -7.31 | [-9.96, -5] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0186 | 0.0138 | +0.00488 | [+0.00148, +0.00787] | -0.0452 | 0.023 | 0.093 | shuffle_pitches_sel | 0.0321 | -0.0134 | [-0.0257, -0.00123] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.0061 | -0.0061 | [-0.0122, -0.00122] | -0.0061 | 1.000 | 1.000 | ngram5_sel | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.107 | 0.0793 | +0.0279 | [+0.00614, +0.0491] | +0.0279 | 0.006 | 0.030 | ckpt10_sel | 0.113 | -0.00629 | [-0.0184, +0.00571] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.226 | 0.19 | +0.0361 | [+0.0288, +0.0434] | +0.221 | <0.001 | <0.001 | ckpt30_sel | 0.255 | -0.0291 | [-0.0343, -0.0241] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.00829 | 0.0124 |
| H1 | `h1_piece_long_short_majority` | 0.058 | 0.0409 |
| H1 | `h1_dotted_ls_share` | 0.0593 | 0.0817 |
| H2 | `h2_lhl_per_bar` | 0.174 | 0.515 |
| H2 | `h2_wnbd` | 0.898 | 1.24 |
| H2 | `h2_vdh_tied_share` | 0.555 | 0.364 |
| H2 | `h2_vdh_tied_per_bar` | 0.025 | 0.00944 |
| H2 | `h2_beat_crossing_sync_per100` | 0.501 | 3.34 |
| H3 | `h3_tonic_seventh_end_share` | 0.0182 | 0.0118 |
| H3 | `h3_tonic_added6_end_share` | 0.00421 | 0.00329 |
| H3 | `h3_unresolved_dom7_share` | 0.105 | 0.171 |
| H3 | `h3_dom_chain_max` | 0.37 | 0.792 |
| H3 | `h3_iiV_per100` | 0.29 | 0.847 |
| H3 | `h3_iiVI_per100` | 0.134 | 0.507 |
| H3 | `h3_tritone_sub_per100` | 0.000101 | 0.000627 |
| H3 | `h3_planing_per100` | 0.00812 | 0.0166 |
| H3 | `h3_five_pc_sonority_share` | 0.0406 | 0.0667 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.141 | 0.139 |
| H4 | `h4_blue3_per100` | 0.0225 | 0.0135 |
| H4 | `h4_blue7_per100` | 0.114 | 0.124 |
| H4 | `h4_minor_pent_window_share` | 0.000674 | 0.000862 |
| H5 | `h5_aaba_bridge_count` | 0.00277 | 0.00499 |
| H5 | `h5_riff_bar_share` | 0.0563 | 0.0023 |
| H5 | `h5_call_response_bar_share` | 0.00469 | 0.0132 |
| H6 | `h6_wholetone_bar_share` | 0.00626 | 0.0044 |
| H6 | `h6_octatonic_bar_share` | 0.0355 | 0.0429 |
| H6 | `h6_quartal_slice_share` | 0.000235 | 0.000755 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000984 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.000208 |
| H6 | `h6_pc_entropy` | 1.88 | 2.82 |
| H6 | `h6_polytonal_window_share` | 0.026 | 0.0148 |

</details>

### Arm B against its control prompts B0 (descriptive)

| H | metric | B | B0 | diff | 95% CI | p (raw) |
|---|---|---|---|---|---|---|
| H1 | `h1_long_short_share` | 0.149 | 0.104 | +0.0451 | [+0.0204, +0.0713] | <0.001 |
| H2 | `h2_lhl_melody_per_bar` | 0.423 | 0.556 | -0.134 | [-0.257, -0.0151] | 1.000 |
| H3 | `h3_extended_beat_share` | 0.00461 | 0.0316 | -0.027 | [-0.0287, -0.025] | 1.000 |
| H4 | `h4_12bar_any` | 0 | 0 | 0 | [0, 0] | 1.000 |
| H5 | `h5_form_any` | 0.0179 | 0.0652 | -0.0472 | [-0.0556, -0.0385] | 1.000 |
| H6 | `h6_coherent_tonal_ambiguity` | 0.216 | 0.192 | +0.0241 | [+0.0189, +0.0295] | <0.001 |

### Per training seed (descriptive)

Rule: descriptive breakdown of the pooled analysis by training seed (the outer cluster, section 4): per arm and train_seed, the analysed n, the coherent share of non-copy samples, and the mean of each hypothesis' primary metric; no test, no criterion uses it. The tests above pool the seeds, with training seed as the outer bootstrap cluster; this table shows how far the seeds agree.

| arm | train_seed | n analysed | coherent share | H1 mean | H2 mean | H3 mean | H4 mean | H5 mean | H6 mean |
|---|---|---|---|---|---|---|---|---|---|
| A | 0 | 1513 | 78.2% | 0.0748 | 2.98 | 0.0453 | 0 | 0.0568 | 0.2 |
| A | 1 | 1526 | 77.5% | 0.076 | 0.917 | 0.0363 | 0 | 0.0446 | 0.195 |
| A | 2 | 1504 | 76.7% | 0.083 | 4.13 | 0.0438 | 0 | 0.0293 | 0.189 |
| A | 3 | 1521 | 77.6% | 0.0812 | 1.16 | 0.036 | 0 | 0.0329 | 0.199 |
| A | 4 | 1520 | 78.5% | 0.0726 | 0.535 | 0.0459 | 0 | 0.0447 | 0.193 |
| B | 0 | 1596 | 80.0% | 0.149 | 0.401 | 0.00515 | 0 | 0.0226 | 0.22 |
| B | 1 | 1620 | 81.2% | 0.148 | 0.431 | 0.00461 | 0 | 0.0111 | 0.217 |
| B | 2 | 1583 | 79.4% | 0.148 | 0.461 | 0.00443 | 0 | 0.0202 | 0.211 |
| B | 3 | 1539 | 77.1% | 0.155 | 0.402 | 0.00411 | 0 | 0.013 | 0.216 |
| B | 4 | 1581 | 79.3% | 0.145 | 0.419 | 0.00476 | 0 | 0.0228 | 0.218 |
| B0 | 0 | 1698 | 88.4% | 0.097 | 0.49 | 0.034 | 0 | 0.0677 | 0.195 |
| B0 | 1 | 1694 | 87.9% | 0.102 | 0.507 | 0.0305 | 0 | 0.0756 | 0.191 |
| B0 | 2 | 1747 | 89.9% | 0.109 | 0.697 | 0.0302 | 0 | 0.0664 | 0.192 |
| B0 | 3 | 1699 | 87.8% | 0.109 | 0.533 | 0.0302 | 0 | 0.0494 | 0.19 |
| B0 | 4 | 1710 | 89.2% | 0.102 | 0.551 | 0.0329 | 0 | 0.0667 | 0.193 |
| C | 0 | 1871 | 100.0% | 0.0839 | 0.11 | 0.02 | 0 | 0.104 | 0.229 |
| C | 1 | 1912 | 100.0% | 0.0736 | 0.327 | 0.0153 | 0 | 0.0941 | 0.226 |
| C | 2 | 1870 | 100.0% | 0.065 | 0.155 | 0.0208 | 0 | 0.122 | 0.224 |
| C | 3 | 1886 | 100.0% | 0.0692 | 0.141 | 0.018 | 0 | 0.103 | 0.233 |
| C | 4 | 1856 | 100.0% | 0.0559 | 0.109 | 0.0192 | 0 | 0.113 | 0.219 |
| corpus | - | - | - | 0.0945 | 0.603 | 0.0211 | 0.000303 | 0.0648 | 0.176 |

## 6. Coherence floors and population filters

Rule: percentile 10 of the val split; sources excluded from the floors: `omr`.

| floor | value |
|---|---|
| `coh_bar_validity` | 0.866 |
| `coh_groove_consistency` | 0.897 |

Piece length cap: 100000 quarter notes as scored; 15 piece(s) over it (extraction error, excluded like a parse failure):

| group | id | quarters |
|---|---|---|
| ckpt10 | `ckpt10-ts0-step744-uncond-t1-k0-p1-m0-s10510040` | 223200 |
| ckpt10 | `ckpt10-ts0-step744-uncond-t1-k0-p1-m0-s10510251` | 4.561e+14 |
| ckpt10 | `ckpt10-ts0-step744-uncond-t1-k0-p1-m0-s10511354` | 247100000 |
| ckpt10 | `ckpt10-ts0-step744-uncond-t1-k0-p1-m0-s10511360` | 180400 |
| ckpt10 | `ckpt10-ts2-step744-uncond-t1-k0-p1-m0-s12510230` | 107200 |
| ckpt10 | `ckpt10-ts3-step744-uncond-t1-k0-p1-m0-s13510761` | 5001000 |
| ckpt10 | `ckpt10-ts3-step744-uncond-t1-k0-p1-m0-s13511039` | 1.055e+24 |
| ckpt10 | `ckpt10-ts3-step744-uncond-t1-k0-p1-m0-s13511262` | 4.185e+36 |
| ckpt30 | `ckpt30-ts1-step2233-uncond-t1-k0-p1-m0-s11520893` | 2.444e+104 |
| ckpt30 | `ckpt30-ts1-step2233-uncond-t1-k0-p1-m0-s11521078` | 2.444e+216 |
| ckpt30 | `ckpt30-ts1-step2233-uncond-t1-k0-p1-m0-s11521408` | 2.444e+63 |
| ckpt30 | `ckpt30-ts1-step2233-uncond-t1-k0-p1-m0-s11521432` | 4.444e+141 |
| ckpt30 | `ckpt30-ts1-step2233-uncond-t1-k0-p1-m0-s11521807` | 4.944e+62 |
| ckpt30 | `ckpt30-ts1-step2233-uncond-t1-k0-p1-m0-s11521936` | 4.444e+32 |
| ckpt30 | `ckpt30-ts4-step2233-uncond-t1-k0-p1-m0-s14520580` | 50000000 |

## 7. Arm C pools

Rule: missing = a pre-registered selected pool not given (arm C not evaluable); excluded = given, fewer than 100 coherent pieces after the copy rule (listed, not compared; real-music pools exempt).

Reference: `heldout_sel`.

| pool | given | n kept | n coherent | status |
|---|---|---|---|---|
| `ngram3_sel` | yes | 37 | 37 | excluded: fewer than 100 coherent pieces (section 9) |
| `ngram4_sel` | yes | 97 | 97 | excluded: fewer than 100 coherent pieces (section 9) |
| `ngram5_sel` | yes | 122 | 121 | in the comparison pool |
| `shuffle_bars_sel` | yes | 10000 | 9695 | in the comparison pool |
| `shuffle_pitches_sel` | yes | 160 | 154 | in the comparison pool |
| `random_sel` | yes | 0 | 0 | excluded: fewer than 100 coherent pieces (section 9) |
| `ckpt10_sel` | yes | 8514 | 8196 | in the comparison pool |
| `ckpt30_sel` | yes | 10000 | 9715 | in the comparison pool |
| `heldout_sel` | yes | 855 | 820 | reference (arm C is tested against it) |

## 8. Co-occurrence and coherence

Co-occurrence: share of pieces with at least 3 of H1-H5 above the corpus's 95th percentile in the same piece (criterion S2: one-sided permutation p against held-out real pieces and each baseline).

| arm | group | share | p (model greater) |
|---|---|---|---|
| A | model | 0.1% | - |
| A | held-out real pieces | 0.0% | 0.587 |
| A | held-out real pieces, copy-free (n = 722) | 0.0% | 0.629 |
| A | baseline ngram3 | 0.4% | 0.985 |
| A | baseline ngram4 | 0.4% | 0.984 |
| A | baseline ngram5 | 0.4% | 0.987 |
| A | baseline shuffle_bars | 0.0% | 0.324 |
| A | baseline shuffle_pitches | 0.3% | 1.000 |
| A | baseline random | 0.0% | 0.344 |
| A | baseline ckpt10 | 0.0% | 0.207 |
| A | baseline ckpt30 | 0.0% | 0.468 |
| B | model | 0.0% | - |
| B | held-out real pieces | 0.0% | 1.000 |
| B | held-out real pieces, copy-free (n = 722) | 0.0% | 1.000 |
| B | baseline ngram3 | 0.4% | 1.000 |
| B | baseline ngram4 | 0.4% | 1.000 |
| B | baseline ngram5 | 0.4% | 1.000 |
| B | baseline shuffle_bars | 0.0% | 1.000 |
| B | baseline shuffle_pitches | 0.3% | 1.000 |
| B | baseline random | 0.0% | 1.000 |
| B | baseline ckpt10 | 0.0% | 1.000 |
| B | baseline ckpt30 | 0.0% | 1.000 |
| B | baseline ngram4p | 0.0% | 1.000 |
| B | baseline ngram5p | 0.0% | 1.000 |
| B | baseline real_continuation | 0.0% | 1.000 |
| B0 | model | 0.1% | - |
| B0 | held-out real pieces | 0.0% | 0.562 |
| B0 | held-out real pieces, copy-free (n = 722) | 0.0% | 0.615 |
| C | model | 0.0% | - |
| C | held-out real pieces | 0.0% | 1.000 |
| C | held-out real pieces, copy-free (n = 722) | 0.0% | 1.000 |
| C | baseline ngram5_sel | 0.0% | 1.000 |
| C | baseline shuffle_bars_sel | 0.0% | 1.000 |
| C | baseline shuffle_pitches_sel | 0.0% | 1.000 |
| C | baseline ckpt10_sel | 0.0% | 1.000 |
| C | baseline ckpt30_sel | 0.0% | 1.000 |

Coherence: share of pieces passing both coherence floors (10th percentile of the val split). S3 compares each arm with the best baseline in its own pool (section 8): generators only for A and E; for B the pool includes `real_continuation` (real music).

Floors: `coh_bar_validity` >= 0.866, `coh_groove_consistency` >= 0.897.

| arm | group | coherence-ok share |
|---|---|---|
| A | model | 77.7% |
| A | held-out real pieces | 85.5% |
| A | baseline ckpt10 | 29.0% |
| A | baseline ckpt30 | 65.4% |
| A | baseline ngram3 | 2.6% |
| A | baseline ngram4 | 2.7% |
| A | baseline ngram5 | 2.5% |
| A | baseline random | 17.7% |
| A | baseline shuffle_bars | 62.2% |
| A | baseline shuffle_pitches | 80.5% |
| B | model | 79.4% |
| B | held-out real pieces | 85.5% |
| B | baseline ckpt10 | 29.0% |
| B | baseline ckpt30 | 65.4% |
| B | baseline ngram3 | 2.6% |
| B | baseline ngram4 | 2.7% |
| B | baseline ngram4p | 1.4% |
| B | baseline ngram5 | 2.5% |
| B | baseline ngram5p | 1.3% |
| B | baseline random | 17.7% |
| B | baseline real_continuation | 77.8% |
| B | baseline shuffle_bars | 62.2% |
| B | baseline shuffle_pitches | 80.5% |
| B | ngram3p (not in the arm's comparison pool; not used by S3) | 0.9% |
| B0 | model | 88.6% |
| B0 | held-out real pieces | 85.5% |
| C | model | 100.0% |
| C | held-out real pieces | 85.5% |
| C | baseline ckpt10_sel | 100.0% |
| C | baseline ckpt30_sel | 100.0% |
| C | baseline ngram5_sel | 100.0% |
| C | baseline shuffle_bars_sel | 100.0% |
| C | baseline shuffle_pitches_sel | 100.0% |
| C | heldout_sel (not in the arm's comparison pool; not used by S3) | 100.0% |
| C | ngram3_sel (not in the arm's comparison pool; not used by S3) | 100.0% |
| C | ngram4_sel (not in the arm's comparison pool; not used by S3) | 100.0% |

## 9. Copying and originality

Copy detector: longest span matching a training piece (8-grams of interval and inter-onset tokens); a sample with >= 4 copied bars is disqualified and excluded from every test (section 6). The detector is not note-length invariant, so the held-out rate is a lower bound.

| group | n | disqualified | median copied bars | max copied bars |
|---|---|---|---|---|
| model:A | 10000 | 2.4% | 1.12 | 11.2 |
| model:B | 10000 | 0.3% | 0 | 10.7 |
| model:B0 | 10000 | 3.5% | 1.25 | 12 |
| model:C | 10000 | 6.0% | 0 | 248 |
| ngram3 | 10000 | 0.3% | 0 | 8 |
| ngram3_sel | 37 | 0.0% | 0 | 0 |
| ngram4 | 10000 | 0.6% | 0 | 30 |
| ngram4_sel | 97 | 0.0% | 0 | 0 |
| ngram5 | 10000 | 1.0% | 0.375 | 26.3 |
| ngram5_sel | 122 | 0.8% | 0 | 84 |
| shuffle_bars | 10000 | 2.1% | 1.5 | 99 |
| shuffle_bars_sel | 10000 | 3.0% | 1.83 | 108 |
| shuffle_pitches | 10000 | 0.8% | 0 | 147 |
| shuffle_pitches_sel | 160 | 3.8% | 0 | 10.7 |
| random | 10000 | 0.0% | 0 | 0 |
| ckpt10 | 10000 | 1.0% | 0 | 13.5 |
| ckpt10_sel | 8514 | 3.7% | 0 | 181 |
| ckpt30 | 10000 | 2.7% | 0.938 | 68 |
| ckpt30_sel | 10000 | 2.9% | 0 | 100 |
| ngram3p | 10000 | 0.4% | 0 | 8 |
| ngram4p | 10000 | 0.8% | 0 | 18 |
| ngram5p | 10000 | 1.2% | 0.375 | 21 |
| heldout_sel | 855 | 4.1% | 0 | 11.3 |
| real_continuation | 72 | 0.0% | 0.5 | 3 |

Analysis population (coherent): pieces left after copy exclusion and the coherence floor.

| group | n analysed |
|---|---|
| ngram3 | 262 |
| ngram3_sel | 37 |
| ngram4 | 270 |
| ngram4_sel | 97 |
| ngram5 | 245 |
| ngram5_sel | 121 |
| shuffle_bars | 6092 |
| shuffle_bars_sel | 9695 |
| shuffle_pitches | 7988 |
| shuffle_pitches_sel | 154 |
| random | 1766 |
| ckpt10 | 2869 |
| ckpt10_sel | 8196 |
| ckpt30 | 6362 |
| ckpt30_sel | 9715 |
| ngram3p | 88 |
| ngram4p | 135 |
| ngram5p | 125 |
| heldout_sel | 820 |
| real_continuation | 56 |
| random_sel | 0 |
| corpus | 13218 |
| model:A | 7584 |
| model:B | 7919 |
| model:B0 | 8548 |
| model:C | 9395 |

Originality (Yin et al. 2022): per window (8 or 16 beats, 50% overlap), 1 minus the best cardinality score against the 20 training pieces sharing the most 8-grams with the sample; per-piece mean, then the group mean with a 95% bootstrap CI. S4: the arm's 16-beat mean is not below the lower end of the held-out CI.

| group | 8-beat mean [CI] | n | 16-beat mean [CI] | n |
|---|---|---|---|---|
| heldout_pre1910 (baseline) | 0.617 [+0.589, +0.644] | 200 | 0.698 [+0.675, +0.721] | 200 |
| heldout_pre1910 copy-free (baseline) | 0.635 [+0.606, +0.665] | 200 | 0.71 [+0.686, +0.736] | 200 |
| model:A | 0.646 [+0.625, +0.669] | 199 | 0.728 [+0.711, +0.746] | 200 |
| model:B | 0.744 [+0.717, +0.771] | 200 | 0.808 [+0.787, +0.828] | 200 |
| model:B0 | 0.674 [+0.652, +0.695] | 200 | 0.746 [+0.729, +0.763] | 200 |
| model:C | 0.552 [+0.527, +0.58] | 197 | 0.629 [+0.603, +0.654] | 199 |
| ngram3 | 0.964 [+0.95, +0.978] | 181 | 0.975 [+0.966, +0.984] | 182 |
| ngram4 | 0.956 [+0.939, +0.973] | 177 | 0.968 [+0.953, +0.981] | 176 |
| ngram5 | 0.953 [+0.937, +0.969] | 176 | 0.967 [+0.955, +0.978] | 177 |
| ngram5_sel | 1 [+1, +1] | 21 | 1 [+1, +1] | 22 |
| shuffle_bars | 0.574 [+0.539, +0.611] | 199 | 0.676 [+0.648, +0.704] | 200 |
| shuffle_bars_sel | 0.556 [+0.517, +0.595] | 200 | 0.653 [+0.622, +0.684] | 200 |
| shuffle_pitches | 0.95 [+0.934, +0.965] | 200 | 0.958 [+0.946, +0.971] | 200 |
| shuffle_pitches_sel | 0.88 [+0.848, +0.914] | 149 | 0.9 [+0.871, +0.926] | 154 |
| random | 1 [+1, +1] | 200 | 1 [+1, +1] | 200 |
| ckpt10 | 0.698 [+0.672, +0.722] | 198 | 0.762 [+0.742, +0.782] | 198 |
| ckpt10_sel | 0.604 [+0.572, +0.64] | 194 | 0.663 [+0.633, +0.693] | 195 |
| ckpt30 | 0.641 [+0.622, +0.661] | 200 | 0.721 [+0.706, +0.737] | 200 |
| ckpt30_sel | 0.541 [+0.511, +0.573] | 197 | 0.606 [+0.579, +0.634] | 199 |
| ngram4p | 0.977 [+0.946, +1] | 64 | 0.98 [+0.952, +1] | 64 |
| ngram5p | 0.988 [+0.972, +1] | 89 | 0.991 [+0.98, +1] | 89 |
| heldout_sel | 0.721 [+0.693, +0.752] | 200 | 0.779 [+0.755, +0.804] | 200 |
| real_continuation | 0.709 [+0.646, +0.771] | 56 | 0.772 [+0.722, +0.822] | 56 |

### Held-out set: full and copy-free side by side (Amendment 6 item 10)

Pinned copy-free list `eval-lane:runs/v2-report-inputs/heldout_train_spans_calib1890.json` (sha256 `edcb0f84f6f86db839b470a7eb0edb61de06b4a26f89c9ebfd82c3efe7376ec2`), 722 pieces; rule: S2 and S4 are met only if they pass against the full held-out set and against the copy-free held-out set: the experiment's test records sharing no non-formulaic all-voice 4-bar span with its training split (every voice, transposition-invariant, trivial spans skipped, formulaic = in more than 25 works of Amendment 5's split-rule population); the S4 copy-free range draws 200 with the statistics seed; both versions are always reported. S2 and S4 must pass against both versions.

Originality of the held-out baseline (S4's range):

| window | full mean [CI] | full n | copy-free mean [CI] | copy-free n |
|---|---|---|---|---|
| 8-beat | 0.617 [+0.589, +0.644] | 200 | 0.635 [+0.606, +0.665] | 200 |
| 16-beat | 0.698 [+0.675, +0.721] | 200 | 0.71 [+0.686, +0.736] | 200 |

Co-occurrence against the held-out set (S2):

| arm | full share | full p | copy-free n | copy-free share | copy-free p |
|---|---|---|---|---|---|
| A | 0.0% | 0.587 | 722 | 0.0% | 0.629 |
| B | 0.0% | 1.000 | 722 | 0.0% | 1.000 |
| B0 | 0.0% | 0.562 | 722 | 0.0% | 0.615 |
| C | 0.0% | 1.000 | 722 | 0.0% | 1.000 |

## 10. Trend extrapolation

Fit population: named_composer (10303 of 13218 training pieces). An arm lands beyond the endpoint when its CI lower bound exceeds the upper 95% bound of the corpus fit's prediction at the window end and the slope is positive (criterion S5).

| metric | slope / decade | endpoint | endpoint hi95 | n fit | years | all-pieces slope (descr.) |
|---|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | +0.00112 | 0.045 | 0.0458 | 8150 | 1600-1890 | +0.000335 |
| `tr_nk_nondiatonic_freq` | +0.000389 | 0.0288 | 0.0299 | 8150 | 1600-1890 | -4.81e-05 |

| metric | arm | mean [95% CI] | n | equivalent year | beyond endpoint |
|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | A | 0.0314 [+0.0309, +0.032] | 7576 | 1769 | **no** |
| `tr_nk_tritone_freq` | B | 0.00609 [+0.00575, +0.00644] | 7915 | 1542 | **no** |
| `tr_nk_tritone_freq` | B0 | 0.0426 [+0.0421, +0.0431] | 8543 | 1869 | **no** |
| `tr_nk_tritone_freq` | C | 0.0188 [+0.0178, +0.0198] | 8886 | 1656 | **no** |
| `tr_nk_nondiatonic_freq` | A | 0.0282 [+0.0276, +0.0289] | 7576 | 1875 | **no** |
| `tr_nk_nondiatonic_freq` | B | 0.0118 [+0.0112, +0.0125] | 7915 | 1454 | **no** |
| `tr_nk_nondiatonic_freq` | B0 | 0.033 [+0.0323, +0.0336] | 8543 | 1997 | **yes** |
| `tr_nk_nondiatonic_freq` | C | 0.0212 [+0.0199, +0.0226] | 8886 | 1696 | **no** |

Equivalent year: the year at which the corpus fit reaches the arm's mean (descriptive; far outside the data it is an extrapolation of a straight line, not a date).

## 11. Calibration B (calib1890)

Direction check on held-out 1895-1909 rags (n = 8; main-corpus tables `features_val.parquet`, `features_test.parquet`): a target is kept only if these rags score higher than the calib1890 corpus.

| target | held-out rags | calib1890 corpus | kept |
|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.0478 | 0.0177 | yes |
| `h2_lhl_melody_per_bar` | 1.27 | 0.603 | yes |
| `h5_multistrain` | 0.875 | 0.00787 | yes |

Arm A: all kept targets supported: **no** (Holm across targets). Best baseline from the arm's section 8 pool: `ckpt10`, `ckpt30`, `ngram3`, `ngram4`, `ngram5`, `random`, `shuffle_bars`, `shuffle_pitches`.

| target | model | corpus | 95% CI vs corpus | p | best baseline | 95% CI vs baseline | p | supported |
|---|---|---|---|---|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.017 | 0.0177 | [-0.00358, +0.00304] | 0.748 | random | [-0.0336, -0.0243] | 1.000 | **no** |
| `h2_lhl_melody_per_bar` | 1.94 | 0.603 | [+0.115, +3.41] | <0.001 | ckpt10 | [-31.3, -7.68] | 1.000 | **no** |
| `h5_multistrain` | 0.00211 | 0.00787 | [-0.00767, -0.00373] | 1.000 | ckpt10 | [-0.0131, -0.00531] | 1.000 | **no** |

Arm B: all kept targets supported: **no** (Holm across targets). Best baseline from the arm's section 8 pool: `ckpt10`, `ckpt30`, `ngram3`, `ngram4`, `ngram4p`, `ngram5`, `ngram5p`, `random`, `real_continuation`, `shuffle_bars`, `shuffle_pitches`.

| target | model | corpus | 95% CI vs corpus | p | best baseline | 95% CI vs baseline | p | supported |
|---|---|---|---|---|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.00752 | 0.0177 | [-0.0128, -0.00752] | 1.000 | random | [-0.0425, -0.0341] | 1.000 | **no** |
| `h2_lhl_melody_per_bar` | 0.423 | 0.603 | [-0.272, -0.0836] | 1.000 | ckpt10 | [-32.8, -9.41] | 1.000 | **no** |
| `h5_multistrain` | 0.00164 | 0.00787 | [-0.00813, -0.00398] | 1.000 | ckpt10 | [-0.0136, -0.0055] | 1.000 | **no** |

Arm B0: all kept targets supported: **no** (Holm across targets). No section 8 baseline pool (descriptive arm): compared with the corpus only.

| target | model | corpus | 95% CI vs corpus | p | best baseline | 95% CI vs baseline | p | supported |
|---|---|---|---|---|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.0148 | 0.0177 | [-0.00622, +0.000851] | 0.992 | - | - | - | **no** |
| `h2_lhl_melody_per_bar` | 0.556 | 0.603 | [-0.161, +0.14] | 0.883 | - | - | - | **no** |
| `h5_multistrain` | 0.00304 | 0.00787 | [-0.00709, -0.0024] | 1.000 | - | - | - | **no** |

Arm C: all kept targets supported: **no** (Holm across targets). Best baseline from the arm's section 8 pool: `ckpt10_sel`, `ckpt30_sel`, `ngram5_sel`, `shuffle_bars_sel`, `shuffle_pitches_sel`.

| target | model | corpus | 95% CI vs corpus | p | best baseline | 95% CI vs baseline | p | supported |
|---|---|---|---|---|---|---|---|---|
| `h2_vdh_untied_per_bar` | 0.0111 | 0.0177 | [-0.0131, -0.000126] | 1.000 | shuffle_bars_sel | [-0.0152, -0.00194] | 1.000 | **no** |
| `h2_lhl_melody_per_bar` | 0.169 | 0.603 | [-0.509, -0.345] | 1.000 | ckpt10_sel | [-9.96, -5] | 1.000 | **no** |
| `h5_multistrain` | 0.015 | 0.00787 | [+0.00394, +0.0106] | <0.001 | ckpt10_sel | [-0.0104, -0.00161] | 0.999 | **no** |

## 12. Period classifiers (evaluation only, descriptive; section 15)

Trained on `reference_post1911` (positive) against the main1909 training split; threshold at a 5% out-of-fold false-positive rate on real pre-1910 pieces. They also flag many training rags, so "above threshold" means "like 1912-1935 popular music, ragtime included": a 1912-1935 period classifier on the available references, never a jazz detector, with no success criterion.

**clf_features.joblib** (features; threshold 0.794; validation metrics n_pos 578, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.536, oof_auc 0.888, heldout_pre1910_fpr 0.0461, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 4.4% | 0.204 |
| model:B | 4.4% | 0.29 |
| model:B0 | 2.7% | 0.162 |
| model:C | 39.6% | 0.538 |
| ngram3 | 53.8% | 0.676 |
| ngram4 | 52.2% | 0.655 |
| ngram5 | 47.3% | 0.614 |
| ngram5_sel | 91.7% | 0.935 |
| shuffle_bars | 3.8% | 0.188 |
| shuffle_bars_sel | 6.0% | 0.215 |
| shuffle_pitches | 14.0% | 0.351 |
| shuffle_pitches_sel | 48.1% | 0.662 |
| random | 31.5% | 0.62 |
| ckpt10 | 26.0% | 0.473 |
| ckpt10_sel | 59.6% | 0.699 |
| ckpt30 | 9.4% | 0.306 |
| ckpt30_sel | 55.9% | 0.667 |
| ngram4p | 77.8% | 0.824 |
| ngram5p | 67.2% | 0.738 |
| heldout_sel | 6.0% | 0.24 |
| real_continuation | 7.1% | 0.334 |
| heldout_pre1910 | 3.0% | 0.169 |

**clf_sequence.joblib** (sequence; threshold 0.0911; validation metrics n_pos 578, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.77, oof_auc 0.929, heldout_pre1910_fpr 0.0612, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 3.4% | 0.0165 |
| model:B | 17.1% | 0.07 |
| model:B0 | 3.9% | 0.0172 |
| model:C | 24.0% | 0.202 |
| ngram3 | 69.8% | 0.225 |
| ngram4 | 73.3% | 0.226 |
| ngram5 | 69.4% | 0.222 |
| ngram5_sel | 96.7% | 0.306 |
| shuffle_bars | 4.3% | 0.0212 |
| shuffle_bars_sel | 4.8% | 0.0287 |
| shuffle_pitches | 12.2% | 0.0715 |
| shuffle_pitches_sel | 22.7% | 0.127 |
| random | 64.3% | 0.421 |
| ckpt10 | 21.3% | 0.125 |
| ckpt10_sel | 30.5% | 0.247 |
| ckpt30 | 5.2% | 0.0312 |
| ckpt30_sel | 29.4% | 0.269 |
| ngram4p | 98.5% | 0.328 |
| ngram5p | 93.6% | 0.296 |
| heldout_sel | 7.7% | 0.034 |
| real_continuation | 23.2% | 0.105 |
| heldout_pre1910 | 3.8% | 0.0217 |

## 13. S6-auto (automated listening panel, section 14)

Rule: v2 section 14. Status per arm: arm A **not met**, arm B **not met**, arm C **not met**.

Judges passing their validation gate for this experiment: `judge1`.

| arm | S6-auto status |
|---|---|
| A | **not met** |
| B | **not met** |
| C | **not met** |

### Judge `judge1`: score-reading agent

measure `judged_year`; unit year; threshold judged year > 1895.

Validation gate: passed **yes**.

| set | AUC | 95% CI | n pos | n neg | recognised excluded | passed |
|---|---|---|---|---|---|---|
| V1 | 0.988 | [0.964, 1] | 26 | 60 | 0 | yes |
| V2 | 0.912 | [0.773, 1] | 17 | 7 | 1 | yes |
| Vcalib | 0.974 | [0.913, 1] | 7 | 60 | 1 | yes |

| arm | unit of test | n | median [95% CI] | mean [95% CI] | vs held-out diff | 95% CI | p Holm | best baseline | vs baseline diff | 95% CI | p Holm | median > threshold | met | n recognised |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | excerpt | 100 | 1850.0 [1825.0, 1850.0] | 1805.7 [1787.3, 1822.6] | - | - | 0.059 | random | - | - | 1.000 | no | **no** | 0 |
| B | excerpt | 100 | 1850.0 [1850.0, 1860.0] | 1849.4 [1844.4, 1854.2] | - | - | <0.001 | random | - | - | 1.000 | no | **no** | 0 |
| C | excerpt | 100 | 1870.0 [1865.0, 1880.0] | 1849.8 [1837.0, 1861.3] | - | - | <0.001 | ckpt30_sel | - | - | 0.966 | no | **no** | 0 |

References (descriptive):

| group | n | mean [95% CI] | median [95% CI] |
|---|---|---|---|
| base:ngram5_sel | 100 | 1801.6 [1782.7, 1819.8] | 1850.0 [1850.0, 1850.0] |
| base:ngram5p | 100 | 1856.8 [1848.8, 1863.6] | 1850.0 [1850.0, 1870.0] |
| base:ckpt10_sel | 100 | 1857.0 [1844.0, 1868.0] | 1880.0 [1870.0, 1880.0] |
| base:shuffle_pitches | 100 | 1771.1 [1745.1, 1796.9] | 1850.0 [1730.0, 1870.0] |
| base:ngram3 | 100 | 1807.2 [1788.3, 1825.0] | 1850.0 [1850.0, 1850.0] |
| base:shuffle_bars | 100 | 1770.0 [1748.0, 1792.1] | 1815.0 [1779.9, 1845.0] |
| base:ckpt30 | 100 | 1814.1 [1796.3, 1831.2] | 1850.0 [1840.0, 1850.0] |
| base:ngram4 | 100 | 1823.1 [1806.2, 1839.4] | 1850.0 [1850.0, 1850.0] |
| base:shuffle_bars_sel | 100 | 1802.9 [1783.6, 1821.4] | 1845.0 [1812.5, 1855.0] |
| base:shuffle_pitches_sel | 100 | 1816.8 [1798.3, 1835.0] | 1880.0 [1850.0, 1880.0] |
| heldout | 100 | 1779.3 [1758.5, 1800.3] | 1840.0 [1795.0, 1850.0] |
| base:ckpt10 | 100 | 1843.2 [1827.3, 1856.8] | 1870.0 [1870.0, 1880.0] |
| base:random | 100 | 1914.8 [1912.0, 1917.5] | 1920.0 [1910.0, 1920.0] |
| base:ngram4p | 100 | 1861.3 [1857.3, 1865.3] | 1850.0 [1850.0, 1870.0] |
| base:real_continuation | 56 | 1863.5 [1855.5, 1870.7] | 1870.0 [1860.0, 1870.0] |
| base:ngram5 | 100 | 1810.7 [1792.0, 1827.6] | 1850.0 [1850.0, 1850.0] |
| base:ckpt30_sel | 100 | 1864.8 [1854.6, 1873.3] | 1880.0 [1875.0, 1880.0] |

### Scored pieces the report's extraction marks as errors (Amendment 7)

0 piece(s); ids not resolved to a run: 0. They stay scored; this counts them.

### Report facts for this section

1. **s6_gate_collection** (deviation, 2026-12-02): Collection error, corrected (director's ruling 2026-12-02). The S6-auto scores file the reports first read (eval s6-collect, 2026-12-01) held only the scored sets' keys, not judge 1's validation-gate keys, so the reports rebuilt the gate from no pieces (AUC nan, n 0), found no passing judge and set every arm to "not evaluable". Judge 1 had passed its gate for both experiments (eval/results/s6_gate_v2/gate_judge1_<exp>.json). The scores were re-collected as one judge-1 analysis from the gate's and the scored sets' keys (s6-collect --judge1-gate/--judge1-scored, eval commits ad8e961 and d835949; checks in report-v2-s6-refresh from 14e3fec; scores sha256 main1909 fdc2b6d30461ba371a891e46bab823872f2d85cd165e31ac3b14acd69c3d04a3, calib1890 9e3e33fcea3a827334cdeea4772dfffff1804aef3f8b144f9e744c86608ad42f), and only the S6-auto block (s6_auto, each arm's S6_auto status and verdict) was recomputed with the reports' own code (report_v2.apply_s6, the same s6_section and v2_verdict; command report-v2-s6-refresh) for the two confirmatory reports and their six sensitivity reruns. The refresh command checks, and refuses otherwise, that the rebuilt gate equals the published gate record exactly (AUC, CI, n and pass for every set) and that report.json outside the S6 block is unchanged; every refreshed report records the gate record's sha256 and "checks: passed". Judge 1's per-arm rows and references are unchanged as well. Result: S6-auto is "not met" for arms A, B and C in both experiments (it was reported as "not evaluable"); no verdict changes.
2. **s6_judge_runs_invalid** (descriptive, 2026-12-01; revised 2026-12-02): Judge-1 runs (section 14.1: an invalid run is repeated and the count reported). 1,720 runs were required (main1909 181 batches x 5 runs, calib1890 163 batches x 5 runs) and all 1,720 ended valid. 12 invalid attempts, on 11 batch-runs, came before a valid repeat, all with reason code MISSING_CODE (one or more excerpt codes absent from the judge output; calib1890 batch_0071 run 3 missed two): main1909 1 (batch_0056 run 5); calib1890 11 (batch_0003 run 1; batch_0062 run 1; batch_0062 run 5, twice; batch_0071 run 3; batch_0073 runs 3 and 5; batch_0091 run 2; batch_0132 run 1; batch_0162 runs 3 and 5). batch_0062's three invalid attempts (run 1 once, run 5 twice) each missed the same excerpt code (QXGL) before a valid repeat; the batch file holds QXGL once, with a non-empty excerpt, among 16 distinct codes, and no defect was found in it. Every repeat used the same batch file, unchanged, and the same invocation.
3. **s6_publication_scope** (descriptive, 2026-12-01; revised 2026-12-02): Publication (owner decision 2026-12-01: judge outputs on generated pieces only; the release rule for v2 generated pieces): the scored sets' keys and judge-1 rows (not the excerpt texts: 2 excerpts, both calib1890, carry a 4-bar copied span against the training split, and 6 carry three or more prose lines, 4 main1909 and 2 calib1890 (9 carry at least one), so all excerpts are held with the sample pools by the director's rule, 2026-12-02) are published only for the groups generated by v2's own trained models (arm:A, arm:B, arm:C, base:ckpt10, base:ckpt30, base:ckpt10_sel, base:ckpt30_sel); the other groups scored in the main1909 and calib1890 S6-auto sets (held-out real pieces, anchors, real_continuation, shuffle_bars, shuffle_pitches, the n-gram baselines, random, and their selections) are not published: their keys and judge rows are left out of every published S6 file, because they are built from corpus pieces (held-out pieces, anchors, real continuations, shuffles) or fitted on the corpus (n-gram models; random baselines take their metres and lengths from it), and the corpus stays private. Two of their codes are named in text: QXGL (a calib1890 base:random excerpt, in the judge-run facts above) and MKNF (a calib1890 base:real_continuation excerpt), which judge 1's free-text recognised field mentions in two published calib1890 rows; no excerpt of any group is published. The score-only control was not scored by S6-auto.
4. **s6_judge1_year_mae_and_anchors** (descriptive, 2026-12-02): Judge 1's year error on the gate sets' real pieces (section 14.3, descriptive; from the published gate records eval/results/s6_gate_v2/gate_judge1_<exp>.json): mean absolute error 37.4 years over 111 pieces (main1909) and 33.1 years over 177 pieces (calib1890). Anchors by source (section 14.1; anchors belong to no scored set and decide nothing). main1909 scored sets, 362 early anchors: music21-corpus 84, pl-wnifc humdrum-polish-scores 77, ccarh essen-folksong-collection 75, pdmx 56, mutopia 19, openscore-lieder 17, 13 other sources 34; 362 late anchors: craigsapp densmore-teton-sioux 162, craigsapp creighton-nova-scotia 106, ccarh essen-folksong-collection 61, pl-wnifc humdrum-polish-scores 27, craigsapp scriabin 4, pdmx-ref 2. calib1890 scored sets, 326 early anchors: pl-wnifc humdrum-polish-scores 81, music21-corpus 61, pdmx 60, ccarh essen-folksong-collection 28, openscore-lieder 19, mutopia 17, WolfgangDrescher lassus-tricinium-project 16, 18 other sources 44; 326 late anchors: craigsapp densmore-teton-sioux 157, craigsapp creighton-nova-scotia 85, ccarh essen-folksong-collection 51, pl-wnifc humdrum-polish-scores 27, pdmx-ref 4, craigsapp scriabin 2. The gate batches used 20 + 20 (main1909) and 30 + 30 (calib1890) anchors. Tag check promised by classifier_references_v142: the build's reference file holds 402 records from the three added sources (densmore-teton-sioux 244, creighton-nova-scotia 151, scriabin 7; that fact counts 422, and this report does not explain the 20-record difference) and none carries a V1, V2 or V-calib tag (blues, rag, stride, stomp, early_jazz, or any jazz tag); their only tag is first_pub_unknown (7).

The scored sets (generated pieces only) are published at `eval/results/v2/s6/calib1890/` (README.md there).

## 14. Sensitivities (exploratory, protocol section 16)

### `classifiers_v142_references` (descriptive)

Section 15 classifiers retrained with v1.4.2's eval_only references alone as positives (the phase-one pool, 176 records), against the same v2 negatives, scored on the same pools. The primary classifiers use every v2 reference (section 2: works dated 1912-1935 only).

Trained on `reference_post1911` (positive) against the main1909 training split; threshold at a 5% out-of-fold false-positive rate on real pre-1910 pieces. They also flag many training rags, so "above threshold" means "like 1912-1935 popular music, ragtime included": a 1912-1935 period classifier on the available references, never a jazz detector, with no success criterion.

**clf_features_v142refs.joblib** (features; threshold 0.832; validation metrics n_pos 176, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.233, oof_auc 0.773, heldout_pre1910_fpr 0.0612, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 8.4% | 0.307 |
| model:B | 3.9% | 0.32 |
| model:B0 | 6.1% | 0.286 |
| model:C | 25.1% | 0.452 |
| ngram3 | 30.5% | 0.586 |
| ngram4 | 29.6% | 0.563 |
| ngram5 | 30.2% | 0.548 |
| ngram5_sel | 3.3% | 0.627 |
| shuffle_bars | 5.7% | 0.249 |
| shuffle_bars_sel | 5.7% | 0.255 |
| shuffle_pitches | 20.1% | 0.443 |
| shuffle_pitches_sel | 39.6% | 0.675 |
| random | 85.8% | 0.89 |
| ckpt10 | 27.9% | 0.53 |
| ckpt10_sel | 30.3% | 0.553 |
| ckpt30 | 16.7% | 0.425 |
| ckpt30_sel | 31.4% | 0.515 |
| ngram4p | 6.7% | 0.548 |
| ngram5p | 8.8% | 0.509 |
| heldout_sel | 6.7% | 0.291 |
| real_continuation | 1.8% | 0.308 |
| heldout_pre1910 | 3.2% | 0.211 |

**clf_sequence_v142refs.joblib** (sequence; threshold 0.0369; validation metrics n_pos 176, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.42, oof_auc 0.806, heldout_pre1910_fpr 0.0644, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 3.0% | 0.00773 |
| model:B | 15.0% | 0.0283 |
| model:B0 | 4.6% | 0.0107 |
| model:C | 11.0% | 0.0701 |
| ngram3 | 78.6% | 0.184 |
| ngram4 | 81.1% | 0.191 |
| ngram5 | 77.6% | 0.185 |
| ngram5_sel | 99.2% | 0.227 |
| shuffle_bars | 2.9% | 0.00855 |
| shuffle_bars_sel | 3.2% | 0.0109 |
| shuffle_pitches | 7.0% | 0.0268 |
| shuffle_pitches_sel | 10.4% | 0.0519 |
| random | 69.2% | 0.303 |
| ckpt10 | 14.8% | 0.0536 |
| ckpt10_sel | 16.6% | 0.102 |
| ckpt30 | 3.8% | 0.0121 |
| ckpt30_sel | 14.7% | 0.12 |
| ngram4p | 98.5% | 0.231 |
| ngram5p | 96.8% | 0.218 |
| heldout_sel | 7.9% | 0.028 |
| real_continuation | 14.3% | 0.0264 |
| heldout_pre1910 | 3.8% | 0.0125 |

### `strict_coherence` (exploratory)

n analysed: arm A 4911, arm B 4427, arm C 8605.

Analysis population: ngram3 206, ngram3_sel 37, ngram4 230, ngram4_sel 97, ngram5 206, ngram5_sel 121, shuffle_bars 3654, shuffle_bars_sel 5707, shuffle_pitches 5600, shuffle_pitches_sel 132, random 112, ckpt10 1026, ckpt10_sel 7075, ckpt30 3460, ckpt30_sel 8977, ngram3p 81, ngram4p 126, ngram5p 110, heldout_sel 635, real_continuation 27, random_sel 0, corpus 9712, model:A 4911, model:B 4427, model:B0 5722, model:C 8605.

Floors: `coh_bar_validity` >= 0.967, `coh_groove_consistency` >= 0.926.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A | H1 | `h1_long_short_share` | -0.0137 | [-0.02, -0.00752] | 1.000 | shuffle_pitches | 1.000 | **no** |
| A | H2 | `h2_lhl_melody_per_bar` | +2 | [+0.0873, +5.23] | 0.003 | ckpt10 | 1.000 | **no** |
| A | H3 | `h3_extended_beat_share` | +0.0177 | [+0.014, +0.0214] | <0.001 | shuffle_pitches | 1.000 | **no** |
| A | H4 | `h4_12bar_any` | -0.000206 | [-0.000515, 0] | 1.000 | ngram3 | 1.000 | **no** |
| A | H5 | `h5_form_any` | -0.0161 | [-0.0284, -0.0016] | 1.000 | ckpt30 | 1.000 | **no** |
| A | H6 | `h6_coherent_tonal_ambiguity` | +0.0179 | [+0.0133, +0.0225] | <0.001 | random | 1.000 | **no** |
| B | H1 | `h1_long_short_share` | +0.0517 | [+0.0252, +0.0795] | <0.001 | real_continuation | 1.000 | **no** |
| B | H2 | `h2_lhl_melody_per_bar` | -0.292 | [-0.383, -0.187] | 1.000 | ckpt10 | 1.000 | **no** |
| B | H3 | `h3_extended_beat_share` | -0.0164 | [-0.0179, -0.0148] | 1.000 | shuffle_pitches | 1.000 | **no** |
| B | H4 | `h4_12bar_any` | -0.000206 | [-0.000515, 0] | 1.000 | ngram3 | 1.000 | **no** |
| B | H5 | `h5_form_any` | -0.0419 | [-0.051, -0.0308] | 1.000 | ckpt30 | 1.000 | **no** |
| B | H6 | `h6_coherent_tonal_ambiguity` | +0.0394 | [+0.0329, +0.0455] | <0.001 | random | 1.000 | **no** |
| C | H1 | `h1_long_short_share` | -0.0393 | [-0.0613, -0.0183] | 1.000 | shuffle_bars_sel | 1.000 | **no** |
| C | H2 | `h2_lhl_melody_per_bar` | -0.786 | [-1.15, -0.454] | 1.000 | ckpt10_sel | 1.000 | **no** |
| C | H3 | `h3_extended_beat_share` | +0.00403 | [+0.000565, +0.0073] | 0.284 | shuffle_pitches_sel | 1.000 | **no** |
| C | H4 | `h4_12bar_any` | -0.00787 | [-0.0157, -0.00157] | 1.000 | ngram5_sel | 1.000 | **no** |
| C | H5 | `h5_form_any` | +0.0282 | [+0.00313, +0.0517] | 0.054 | ckpt10_sel | 1.000 | **no** |
| C | H6 | `h6_coherent_tonal_ambiguity` | +0.0368 | [+0.0281, +0.0454] | <0.001 | ckpt30_sel | 1.000 | **no** |

Verdict without the panel: arm A: no elevation over corpus/baselines; arm B: no elevation over corpus/baselines; arm C: no elevation over corpus/baselines.

S6-auto status: arm A not met, arm B not met, arm C not met.

### `no_omr` (exploratory)

n analysed: arm A 7584, arm B 7919, arm C 9395.

Analysis population: ngram3 262, ngram3_sel 37, ngram4 270, ngram4_sel 97, ngram5 245, ngram5_sel 121, shuffle_bars 6092, shuffle_bars_sel 9695, shuffle_pitches 7988, shuffle_pitches_sel 154, random 1766, ckpt10 2869, ckpt10_sel 8196, ckpt30 6362, ckpt30_sel 9715, ngram3p 88, ngram4p 135, ngram5p 125, heldout_sel 820, real_continuation 56, random_sel 0, corpus 13218, model:A 7584, model:B 7919, model:B0 8548, model:C 9395.

Floors: `coh_bar_validity` >= 0.866, `coh_groove_consistency` >= 0.897.

Population filters: sources excluded `omr`; removed corpus 2, heldout 0, floor 0.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A | H1 | `h1_long_short_share` | -0.017 | [-0.0225, -0.0114] | 1.000 | shuffle_pitches | 1.000 | **no** |
| A | H2 | `h2_lhl_melody_per_bar` | +1.33 | [+0.115, +3.41] | 0.002 | ckpt10 | 1.000 | **no** |
| A | H3 | `h3_extended_beat_share` | +0.0204 | [+0.0161, +0.0243] | <0.001 | shuffle_pitches | 1.000 | **no** |
| A | H4 | `h4_12bar_any` | -0.000303 | [-0.000681, -7.57e-05] | 1.000 | ngram3 | 1.000 | **no** |
| A | H5 | `h5_form_any` | -0.0232 | [-0.0337, -0.0123] | 1.000 | ckpt30 | 1.000 | **no** |
| A | H6 | `h6_coherent_tonal_ambiguity` | +0.0194 | [+0.0154, +0.0231] | <0.001 | random | 1.000 | **no** |
| B | H1 | `h1_long_short_share` | +0.0545 | [+0.0315, +0.078] | <0.001 | real_continuation | 1.000 | **no** |
| B | H2 | `h2_lhl_melody_per_bar` | -0.18 | [-0.272, -0.0836] | 1.000 | ckpt10 | 1.000 | **no** |
| B | H3 | `h3_extended_beat_share` | -0.0165 | [-0.0183, -0.0147] | 1.000 | shuffle_pitches | 1.000 | **no** |
| B | H4 | `h4_12bar_any` | -0.000303 | [-0.000605, -7.57e-05] | 1.000 | ngram3 | 1.000 | **no** |
| B | H5 | `h5_form_any` | -0.0469 | [-0.0543, -0.0388] | 1.000 | ckpt30 | 1.000 | **no** |
| B | H6 | `h6_coherent_tonal_ambiguity` | +0.0407 | [+0.0351, +0.0459] | <0.001 | random | 1.000 | **no** |
| C | H1 | `h1_long_short_share` | -0.0668 | [-0.0876, -0.0461] | 1.000 | shuffle_bars_sel | 1.000 | **no** |
| C | H2 | `h2_lhl_melody_per_bar` | -0.91 | [-1.21, -0.615] | 1.000 | ckpt10_sel | 1.000 | **no** |
| C | H3 | `h3_extended_beat_share` | +0.00488 | [+0.00148, +0.00787] | 0.093 | shuffle_pitches_sel | 1.000 | **no** |
| C | H4 | `h4_12bar_any` | -0.0061 | [-0.0122, -0.00122] | 1.000 | ngram5_sel | 1.000 | **no** |
| C | H5 | `h5_form_any` | +0.0279 | [+0.00614, +0.0491] | 0.030 | ckpt10_sel | 1.000 | **no** |
| C | H6 | `h6_coherent_tonal_ambiguity` | +0.0361 | [+0.0288, +0.0434] | <0.001 | ckpt30_sel | 1.000 | **no** |

Verdict without the panel: arm A: no elevation over corpus/baselines; arm B: no elevation over corpus/baselines; arm C: no elevation over corpus/baselines.

S6-auto status: arm A not met, arm B not met, arm C not met.

### `arm_C_phase_one_rule` (exploratory)

The arm C descriptor guard was added after the arm_C_phase_one_rule sensitivity's selection sel-v2p1-calib1890-C-s0 failed with OverflowError (a piece whose length overflows a float, at float(piece.end) in mtselect.select.descriptors). With the director's go (2026-12-01), such a piece is excluded like a piece without attacks (eval commit 353bca6, test added), and only that selection was rerun. The guard applies only to the arm-C phase-one-rule sensitivity: every other selection (the 99 other phase-one-rule selections and all v2-rule selections of the confirmatory reports) was computed before the guard existed, and such a piece would have stopped them with the same error. The guard excluded 1 piece: a calib1890 arm C pool piece (training seed 0) that had passed the NLL floor. The rerun's reference set is the same as the other calib1890 selections' (same reference ids sha256, n 15,778).

n analysed: arm A 7584, arm B 7919, arm C 8581.

Analysis population: ngram3 262, ngram3_sel 37, ngram4 270, ngram4_sel 97, ngram5 245, ngram5_sel 121, shuffle_bars 6092, shuffle_bars_sel 6676, shuffle_pitches 7988, shuffle_pitches_sel 154, random 1766, ckpt10 2869, ckpt10_sel 3900, ckpt30 6362, ckpt30_sel 7869, ngram3p 88, ngram4p 135, ngram5p 125, heldout_sel 701, random_sel 0, real_continuation 56, corpus 13218, model:A 7584, model:B 7919, model:B0 8548, model:C 8581.

Floors: `coh_bar_validity` >= 0.866, `coh_groove_consistency` >= 0.897.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A | H1 | `h1_long_short_share` | -0.017 | [-0.0225, -0.0114] | 1.000 | shuffle_pitches | 1.000 | **no** |
| A | H2 | `h2_lhl_melody_per_bar` | +1.33 | [+0.115, +3.41] | 0.002 | ckpt10 | 1.000 | **no** |
| A | H3 | `h3_extended_beat_share` | +0.0204 | [+0.0161, +0.0243] | <0.001 | shuffle_pitches | 1.000 | **no** |
| A | H4 | `h4_12bar_any` | -0.000303 | [-0.000681, -7.57e-05] | 1.000 | ngram3 | 1.000 | **no** |
| A | H5 | `h5_form_any` | -0.0232 | [-0.0337, -0.0123] | 1.000 | ckpt30 | 1.000 | **no** |
| A | H6 | `h6_coherent_tonal_ambiguity` | +0.0194 | [+0.0154, +0.0231] | <0.001 | random | 1.000 | **no** |
| B | H1 | `h1_long_short_share` | +0.0545 | [+0.0315, +0.078] | <0.001 | real_continuation | 1.000 | **no** |
| B | H2 | `h2_lhl_melody_per_bar` | -0.18 | [-0.272, -0.0836] | 1.000 | ckpt10 | 1.000 | **no** |
| B | H3 | `h3_extended_beat_share` | -0.0165 | [-0.0183, -0.0147] | 1.000 | shuffle_pitches | 1.000 | **no** |
| B | H4 | `h4_12bar_any` | -0.000303 | [-0.000605, -7.57e-05] | 1.000 | ngram3 | 1.000 | **no** |
| B | H5 | `h5_form_any` | -0.0469 | [-0.0543, -0.0388] | 1.000 | ckpt30 | 1.000 | **no** |
| B | H6 | `h6_coherent_tonal_ambiguity` | +0.0407 | [+0.0351, +0.0459] | <0.001 | random | 1.000 | **no** |
| C | H1 | `h1_long_short_share` | -0.0586 | [-0.0827, -0.0367] | 1.000 | shuffle_bars_sel | 1.000 | **no** |
| C | H2 | `h2_lhl_melody_per_bar` | -1.03 | [-1.4, -0.693] | 1.000 | ckpt10_sel | 1.000 | **no** |
| C | H3 | `h3_extended_beat_share` | +0.00547 | [+0.00222, +0.00877] | 0.125 | shuffle_pitches_sel | 1.000 | **no** |
| C | H4 | `h4_12bar_any` | -0.00713 | [-0.0143, -0.00143] | 1.000 | ngram5_sel | 1.000 | **no** |
| C | H5 | `h5_form_any` | +0.0204 | [-0.00225, +0.0424] | 0.151 | ckpt10_sel | 1.000 | **no** |
| C | H6 | `h6_coherent_tonal_ambiguity` | +0.0364 | [+0.0287, +0.0441] | <0.001 | ckpt10_sel | 1.000 | **no** |

Verdict without the panel: arm A: no elevation over corpus/baselines; arm B: no elevation over corpus/baselines; arm C: no elevation over corpus/baselines.

S6-auto status: arm A not met, arm B not met, arm C not met.

### `h4_without_proto_blues` (exploratory)

The v2 build flags no record proto_blues (section 2 title rule), so H4 without them is identical to the primary H4, copied here.

Records excluded: 0.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A | H4 | `h4_12bar_any` | -0.000303 | [-0.000681, -7.57e-05] | 1.000 | ngram3 | 1.000 | **no** |
| B | H4 | `h4_12bar_any` | -0.000303 | [-0.000605, -7.57e-05] | 1.000 | ngram3 | 1.000 | **no** |
| C | H4 | `h4_12bar_any` | -0.0061 | [-0.0122, -0.00122] | 1.000 | ngram5_sel | 1.000 | **no** |

### `split_policies` (counts only)

Source: build/v2/audit_logs/scores_v2.json log.split (policy:<name>:* counters), manifest sha256 9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b (sha256 `43c088f64a04990713424fca84b65e49b70e28982b198ace1096051560287527`).

| policy | new_train | new_val | new_test | new_excluded | cross_split_new_new_links | cross_split_new_v142_links | new_train_linked_to_v142_heldout | build_policy_name | new_heldout_linked_to_v142_train |
|---|---|---|---|---|---|---|---|---|---|
| primary | 5275 | 241 | 280 | 564 | 0 | 0 | 0 | amendment5 | 0 |
| c_as_heldout | 5275 | 254 | 831 | 0 | 0 | 816 | 0 | new-components | 815 |
| A_component_heldout | 4520 | 246 | 1594 | 0 | 0 | 19453 | 0 | component-heldout | 19447 |
| B_direct_heldout | 5821 | 247 | 292 | 0 | 103 | 9 | 0 | direct-heldout | 9 |
| C_seeded | 5841 | 241 | 278 | 0 | 0 | 39 | 31 | seeded | 8 |

## 15. Ladder and the chosen recipe (protocol section 3.3)

Source: `model/results/v2_ladder.json` (sha256 `88ea86538921770c4e58f3c2c0a7d8593d23bda37193830b8049839870118f8e`).

| size | budget | status | best step | abc val BPB | music_prose val BPB | general val BPB |
|---|---|---|---|---|---|---|
| 30m | 0.5x | complete | 1280 | 0.4531 | 1.436 | 1.553 |
| 30m | 1x | complete | 2561 | 0.4024 | 1.342 | 1.464 |
| 30m | 2x | complete | 5121 | 0.3731 | 1.275 | 1.405 |
| 100m | 0.5x | complete | 3721 | 0.3607 | 1.222 | 1.357 |
| 100m | 1x | complete | 7442 | 0.3481 | 1.148 | 1.296 |
| 100m | 2x | complete | 12250 | 0.3646 | 1.144 | 1.293 |
| 250m | 0.5x | complete | 7500 | 0.3927 | 1.115 | 1.276 |
| 250m | 1x | complete | 15000 | 0.5159 | 1.046 | 1.236 |
| 250m | 2x | complete | 29750 | 0.6308 | 0.9721 | 1.209 |

Budget picked per size: 30m 2x, 100m 1x, 250m 0.5x.

Chosen recipe: 100m 1x (v2ladder-v1.4.2-main1909-fulltext-100m-cool1x; v2 plan section 2).

500M rung: not trained: the pre-registered rule did not call for it (NEEDS_500M = no), decided 2026-11-26 09:05:21; basis: 250m vs 100m at their chosen budgets.

Final recipe after the pilot gate: 100m 1x (pilot gate passed at 1x; no remedy).

## 16. Changes from phase one (protocol section 17)

| phase-one observation | v2 consequence |
|---|---|
| 30M parameters, 788 steps, ~206M tokens per run; every best checkpoint was the last step | Budgets chosen by branched cooldowns and the 1% rule (3.3) |
| The size ladder picked 30M because 100M and 250M got the same 206M tokens | Each size gets its own best budget; ladder to 250M, 500M if 250M wins |
| Coherence-ok share A 12.8%, B 32.8%, C 29.4% vs 84.7% for held-out (main1909 report, section 4) | Pilot coherence gate (50%) with one pre-declared remedy (3.5) |
| 3 training seeds: a hierarchical bootstrap over 3 clusters has few distinct resamples; H3 seed means 0.186 / 0.082 / 0.099 | 5 training seeds; 5 baseline seeds |
| Arm A's supported H3 looked noise-driven | Declared replication target (0.3); strict-coherence sensitivity (8) |
| Corpus thin on the arm B ingredient categories (v1.1: rag 29, cakewalk 2, habanera 1, danza 2, minstrel_song 18; seeing it as a problem is researcher hindsight) | Genre-blind sampling frame, OMR of 1,000 scans (2), so that this motivation does not choose the contents |
| Arm C selections skewed to many-staff pieces (11-31 voices), seen on the studio's rendered selected pools (staff counts, no detector table), after phase one's arm C H1-H6 results were reported (2026-11-22/23) | Coherence floor and voice bound before novelty; the new rule reads no feature; phase-one rule kept as a sensitivity (4.3); S3 for C on unselected pools **(Not computed in this report: see report fact arm_c_s3_selected_pools.)** |
| Period classifier weak (AUC 0.77; main1909 report: the feature classifier puts 95.7% of uniform-random noise above threshold, the sequence classifier 69.5%) | More 1912-1935 references; still secondary (15) |
| Analysis bugs fixed mid-run: piece-length cap; (run, id) matching; per-experiment inputs; best baseline and S3 from the arm's own pool | Written into this protocol (6, 9, 10) with tests before the freeze |
| Phase two never run; S6 panel never run | Arm E confirmatory with its own calibration (12) |
| S6 panel never run; the owner does not want a human panel (2026-11-23) | S6-auto: two automated judges with a validation gate on real pieces (14); phase one's S6 reported "not run (owner decision)" |
| Coherence and copy code lived next to the detectors | Detector-free module with import guards (4.1) |
| Phase one measured arm C's S3 on the selected pool | Arm C's S3 compares the unselected 10,000 pools with the unselected null pools, because the new filter makes kept pools coherent by construction (4.3) **(Not computed in this report: see report fact arm_c_s3_selected_pools.)** |
| No order between data decisions and detector reads was written down | The v2 manifest is frozen before any detector reads a v2 record (2) |

Notes (report facts): the table states the protocol; where this report departs from it:

1. **arm_c_s3_changes_note** (deviation, 2026-12-02): Two rows of the changes table state the registered rule for arm C's S3 (unselected pools). The main1909 and calib1890 reports did not compute it, as those rows now say (arm_c_s3_selected_pools).

## 17. Phase one beside v2

Phase one S6: not run (owner decision, 2026-11-23).

| arm | phase one verdict | v2 verdict without the panel | v2 S6-auto |
|---|---|---|---|
| A | proto-features only | no elevation over corpus/baselines | not met |
| B | no elevation over corpus/baselines | no elevation over corpus/baselines | not met |
| C | proto-features only | no elevation over corpus/baselines | not met |

## 18. Notes and limitations

- baseline random_sel: eval-lane:runs/sel-v2-calib1890-random-s0 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v2-calib1890-random-s1 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v2-calib1890-random-s2 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v2-calib1890-random-s3 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v2-calib1890-random-s4 holds 0 pieces
- baseline ngram3_sel: 37 coherent pieces < 100; excluded from comparisons
- baseline ngram4_sel: 97 coherent pieces < 100; excluded from comparisons
- baseline ngram3p: 88 coherent pieces < 100; excluded from comparisons
- baseline random_sel: 0 coherent pieces < 100; excluded from comparisons

## 19. Examples for listening (studio lane)

Rule: prereg section 13 as clarified by Amendment 2: per confirmatory arm, from its analysed pieces (copies excluded, coherent population), list (a) unselected = the first 10 by sample_id, shown first; list (b) = the top 10 by co-occurrence count of H1-H5 (ties by sample_id), labelled 'chosen by detector score (hindsight)'; the lists may overlap; illustration only, no criterion uses them.

Arm A, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100000 | 0 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100000.abc` |
| 2 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100002 | 0 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100002.abc` |
| 3 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100004 | 0 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100004.abc` |
| 4 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100005 | 0 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100005.abc` |
| 5 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100006 | 0 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100006.abc` |
| 6 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100007 | 1 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100007.abc` |
| 7 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100009 | 0 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100009.abc` |
| 8 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100012 | 0 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100012.abc` |
| 9 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100014 | 0 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100014.abc` |
| 10 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100015 | 0 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100015.abc` |

Arm A, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100202 | 3 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100202.abc` |
| 2 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100237 | 3 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100237.abc` |
| 3 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100491 | 3 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100491.abc` |
| 4 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100845 | 3 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100845.abc` |
| 5 | A-ts4-step7442-uncond-t1-k0-p1-m0-s14100768 | 3 | `model-lane:runs/gen-v2-calib1890-A-s4/samples/A-ts4-step7442-uncond-t1-k0-p1-m0-s14100768.abc` |
| 6 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100072 | 2 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100072.abc` |
| 7 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100108 | 2 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100108.abc` |
| 8 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100287 | 2 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100287.abc` |
| 9 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100294 | 2 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100294.abc` |
| 10 | A-ts0-step7442-uncond-t1-k0-p1-m0-s10100398 | 2 | `model-lane:runs/gen-v2-calib1890-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s10100398.abc` |

Arm B, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200040 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200040.abc` |
| 2 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200184 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200184.abc` |
| 3 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200400 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200400.abc` |
| 4 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200472 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200472.abc` |
| 5 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200688 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200688.abc` |
| 6 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200832 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200832.abc` |
| 7 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200904 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200904.abc` |
| 8 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200976 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10200976.abc` |
| 9 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201048 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201048.abc` |
| 10 | B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201120 | 0 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-00-t1-k0-p1-m0-s10201120.abc` |

Arm B, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200187 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200187.abc` |
| 2 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200259 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200259.abc` |
| 3 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200475 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200475.abc` |
| 4 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200691 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200691.abc` |
| 5 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200835 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10200835.abc` |
| 6 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201051 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201051.abc` |
| 7 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201339 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201339.abc` |
| 8 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201483 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201483.abc` |
| 9 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201555 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201555.abc` |
| 10 | B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201843 | 2 | `model-lane:runs/gen-v2-calib1890-B-s0/samples/B-ts0-step7442-B-calib1890-hornpipe_reel-03-t1-k0-p1-m0-s10201843.abc` |

Arm C, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410000 | 0 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410000.abc` |
| 2 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410002 | 0 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410002.abc` |
| 3 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410004 | 0 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410004.abc` |
| 4 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410009 | 0 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410009.abc` |
| 5 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410011 | 1 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410011.abc` |
| 6 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410012 | 0 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410012.abc` |
| 7 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410014 | 1 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410014.abc` |
| 8 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410015 | 0 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410015.abc` |
| 9 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410022 | 0 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410022.abc` |
| 10 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410023 | 0 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410023.abc` |

Arm C, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410171 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410171.abc` |
| 2 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410344 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410344.abc` |
| 3 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410390 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410390.abc` |
| 4 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410723 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10410723.abc` |
| 5 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10411097 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s10411097.abc` |
| 6 | C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10420339 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10420339.abc` |
| 7 | C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10420363 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10420363.abc` |
| 8 | C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10420915 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10420915.abc` |
| 9 | C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10421774 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10421774.abc` |
| 10 | C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10421835 | 2 | `eval-lane:runs/sel-v2-calib1890-C-s0/samples/C-ts0-step7442-uncond-t1-k0-p1-m0.05-s10421835.abc` |

## 20. Operations log

Operational events while the reports were computed (eval/v2/report_facts.json, kind `operation`). None changes a rule, an input or a result.

1. **ops_clf_sequence_restart** (operation, 2026-12-01): 09:47 UTC: the sequence classifier fits (clf_sequence and clf_sequence_v142refs) were stopped and restarted (director go) because of thread oversubscription: a 32-thread OpenBLAS pool inside a 2-core job. The stopped processes had written no output. The only changes: thread caps (OPENBLAS_NUM_THREADS, OMP_NUM_THREADS and MKL_NUM_THREADS = 2) and progress prints to stderr (eval commit e7f72b2, prints only). Same code path, data, seed and hyperparameters.
2. **ops_main1909_primary_restart** (operation, 2026-12-01; revised 2026-12-02): 14:32:40 UTC: the first run of the main1909 confirmatory report stopped with an error while reading a per-run feature cache that was not a parquet file. Cause, an eval bug in an operational cache pre-warm (it runs the report's own feature and copy functions ahead of the report and writes the same cache files): its temporary file name did not keep the .parquet extension, so the writer chose JSON lines, and the rename gave the file a .parquet name. Such a file cannot be read silently (reading it raises an error), and no report run finished with one. Containment: the pre-warm was stopped; all 217 non-parquet cache files (each written by the pre-warm between 13:27 and 14:32 UTC) were moved out of the cache; the temporary name was fixed to keep the extension and checked (valid parquet, DataFrame equal to the report's own cache for the same run); the main1909 report was rerun from the start at 14:34:30 UTC (finished 21:34:44 UTC). No input, rule or report code changed. The quarantined files (222 files: the 217 cache files, 4 pre-warm logs and the crash log) are kept until this report is final and then deleted (director's instruction).
3. **ops_report_workers** (operation, 2026-12-01; revised 2026-12-02): The confirmatory reports ran with 2 worker processes and the sensitivity reports with 2, 4 or 6 (2 and 4 were tested for identity; two calib1890 sensitivities ran at 6), to fit the evening's core budget. Before the sensitivities were started at the higher counts, report.json was shown to be bit-identical across worker counts on the control report (4 and 2 workers gave the same sha256 061dfc7ded84656a31f926788907148734fedb22277703b481818c59bbf67319, which is also the sha256 of the control's primary report; the 2-worker run finished at 17:55:12 UTC, before the first sensitivity started at 4 workers at 17:57:01 UTC). Both runs read the same per-run feature and copy caches, so this shows, on the control report, that the report stage is worker-invariant; feature extraction itself is not bit-reproducible across processes for the H4 blue-note columns (h4_blue_hash_seed).
4. **ops_cache_integrity_pass** (operation, 2026-12-01; revised 2026-12-02): 23:06-23:23 UTC, director's ask after the confirmatory reports ended: every parquet file in the per-run report cache (1,057 files, a superset of those the reports read) starts and ends with PAR1 and reads whole; no temporary leftovers. 184 runs had cache files written by the fixed pre-warm (362 files, identified by file time inside each pre-warm log line's compute window). A seeded sample (random.Random(20261201)) of 5 such runs per experiment (15 runs) was recomputed with the report's own run_features and run_copies into a scratch cache: all 15 copy tables are equal to the cached ones (DataFrame.equals); 10 of 15 feature tables are equal, and the other 5 differ only in the H4 blue-note columns, for 1-3 pieces each, so the scripted check, which requires every recomputed table to be equal, returned FAIL. That is the detector's hash-seed behaviour (h4_blue_hash_seed), not a pre-warm fault: the same kind of difference appears in a feature file the calib1890 report wrote itself, and recomputing those pieces under fixed hash seeds reproduces both values. The quarantined files are handled as ops_main1909_primary_restart states.

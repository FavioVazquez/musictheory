# v2 evaluation report: experiment `main1909` (phase v2)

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
| eval code commit | `1f7d06d0b7738e02371d759e47d0a1e00d4501f3` |
| eval/ clean | yes |
| prereg version | v2 draft-5 (final audit fixes) (2026-11-23, eval lane, from plan rev 3 approved by the owner 2026-11-23), not frozen; the director freezes it by copying eval/v2/PREREGISTRATION.md and eval/v2/prereg.json to docs/v2/ and committing on main before any v2 model trains |
| report created | 2026-12-01 |
| arm C selection rule checked | 50 run(s): v2: coherence floor + voice bound, then NLL floor, then novelty |

| run | frozen | manifest commit | samples per arm|train_seed |
|---|---|---|---|
| `model-lane:runs/gen-v2-main1909-A-s0` | yes | 48170554661bcce8f1e89aa5792003a95a2bc05d 2026-11-29T19:33:21Z | A\|0: 2000 |
| `model-lane:runs/gen-v2-main1909-B-s0` | yes | 48170554661bcce8f1e89aa5792003a95a2bc05d 2026-11-29T19:33:21Z | B\|0: 2000 |
| `model-lane:runs/gen-v2-main1909-B0-s0` | yes | 48170554661bcce8f1e89aa5792003a95a2bc05d 2026-11-29T19:33:21Z | B0\|0: 2000 |
| `eval-lane:runs/sel-v2-main1909-C-s0` | yes | 377fed84597aba8080914b60284285648fd0052e 2026-11-30T22:43:06Z | C\|0: 2000 |
| `model-lane:runs/gen-v2-main1909-A-s1` | yes | defb9bbb5ee9ca44db4abbe67a0eda1785773488 2026-11-30T01:45:07Z | A\|1: 2000 |
| `model-lane:runs/gen-v2-main1909-B-s1` | yes | defb9bbb5ee9ca44db4abbe67a0eda1785773488 2026-11-30T01:45:07Z | B\|1: 2000 |
| `model-lane:runs/gen-v2-main1909-B0-s1` | yes | defb9bbb5ee9ca44db4abbe67a0eda1785773488 2026-11-30T01:45:07Z | B0\|1: 2000 |
| `eval-lane:runs/sel-v2-main1909-C-s1` | yes | 9343be5971156d2f6acfc350f5bb611a1bea9479 2026-12-01T00:25:54Z | C\|1: 2000 |
| `model-lane:runs/gen-v2-main1909-A-s2` | yes | 815969788e5684b533dc7b70fa65d8e422562baf 2026-11-30T07:17:00Z | A\|2: 2000 |
| `model-lane:runs/gen-v2-main1909-B-s2` | yes | 815969788e5684b533dc7b70fa65d8e422562baf 2026-11-30T07:17:00Z | B\|2: 2000 |
| `model-lane:runs/gen-v2-main1909-B0-s2` | yes | 815969788e5684b533dc7b70fa65d8e422562baf 2026-11-30T07:17:00Z | B0\|2: 2000 |
| `eval-lane:runs/sel-v2-main1909-C-s2` | yes | 1ec3307c02efdf1e3e0a0c5167c5e56be6269a29 2026-12-01T02:06:10Z | C\|2: 2000 |
| `model-lane:runs/gen-v2-main1909-A-s3` | yes | 3558aa904e626a5c1073bc19b204744763256ea2 2026-11-30T12:50:12Z | A\|3: 2000 |
| `model-lane:runs/gen-v2-main1909-B-s3` | yes | 3558aa904e626a5c1073bc19b204744763256ea2 2026-11-30T12:50:12Z | B\|3: 2000 |
| `model-lane:runs/gen-v2-main1909-B0-s3` | yes | 3558aa904e626a5c1073bc19b204744763256ea2 2026-11-30T12:50:12Z | B0\|3: 2000 |
| `eval-lane:runs/sel-v2-main1909-C-s3` | yes | 4ccd4b063abb3915b6767cde34061232635a7d31 2026-12-01T03:36:37Z | C\|3: 2000 |
| `model-lane:runs/gen-v2-main1909-A-s4` | yes | ce1b7e0e7d91e42de165a18c839a1c9fee96aa66 2026-11-30T18:38:57Z | A\|4: 2000 |
| `model-lane:runs/gen-v2-main1909-B-s4` | yes | ce1b7e0e7d91e42de165a18c839a1c9fee96aa66 2026-11-30T18:38:57Z | B\|4: 2000 |
| `model-lane:runs/gen-v2-main1909-B0-s4` | yes | ce1b7e0e7d91e42de165a18c839a1c9fee96aa66 2026-11-30T18:38:57Z | B0\|4: 2000 |
| `eval-lane:runs/sel-v2-main1909-C-s4` | yes | 95c97609fb45be585225a474d57e12d292ffda3d 2026-12-01T05:12:00Z | C\|4: 2000 |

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

main1909 arm A H3: supported **no**. Phase one's only supported headline hypothesis (main1909 arm A, H3 extended harmony) is not supported in v2.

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

### Arm A (confirmatory; n = 7571; reference: training corpus; baseline pool: ckpt10, ckpt30, ngram3, ngram4, ngram5, random, shuffle_bars, shuffle_pitches)

Comparison pool (section 8): the unconditional baselines only (n-gram orders 3-5, bar-shuffled, pitch-shuffled, uniform random, and ckpt10/ckpt30 when the model lane provides them); no real-music pool.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.087 | 0.0896 | -0.00258 | [-0.0112, +0.00603] | +0.0788 | 0.854 | 1.000 | shuffle_pitches | 0.087 | -8.01e-07 | [-0.00917, +0.00902] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 3.5 | 0.545 | +2.96 | [+0.0324, +9.38] | +0.0909 | <0.001 | <0.001 | ckpt10 | 46.9 | -43.4 | [-59.5, -29.2] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0339 | 0.0172 | +0.0167 | [+0.0147, +0.0187] | +0.23 | <0.001 | <0.001 | shuffle_pitches | 0.0702 | -0.0363 | [-0.0392, -0.0333] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0.000132 | 0.000352 | -0.00022 | [-0.000586, +0.000306] | -0.00022 | 0.923 | 1.000 | ngram3 | 0 | +0.000132 | [0, +0.000641] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.0399 | 0.0583 | -0.0184 | [-0.0267, -0.00979] | -0.0184 | 1.000 | 1.000 | ckpt30 | 0.0817 | -0.0418 | [-0.0516, -0.0317] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.2 | 0.187 | +0.0133 | [+0.0109, +0.0157] | +0.147 | <0.001 | <0.001 | random | 0.401 | -0.2 | [-0.204, -0.196] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.014 | 0.0114 |
| H1 | `h1_piece_long_short_majority` | 0.0338 | 0.0406 |
| H1 | `h1_dotted_ls_share` | 0.0725 | 0.0779 |
| H2 | `h2_lhl_per_bar` | 3.51 | 0.473 |
| H2 | `h2_wnbd` | 1.563e+19 | 1.23 |
| H2 | `h2_vdh_tied_share` | 0.394 | 0.37 |
| H2 | `h2_vdh_tied_per_bar` | 0.00909 | 0.00876 |
| H2 | `h2_beat_crossing_sync_per100` | 2.5 | 2.71 |
| H3 | `h3_tonic_seventh_end_share` | 0.0308 | 0.0119 |
| H3 | `h3_tonic_added6_end_share` | 0.00641 | 0.00345 |
| H3 | `h3_unresolved_dom7_share` | 0.249 | 0.144 |
| H3 | `h3_dom_chain_max` | 0.788 | 0.664 |
| H3 | `h3_iiV_per100` | 0.649 | 0.707 |
| H3 | `h3_iiVI_per100` | 0.245 | 0.417 |
| H3 | `h3_tritone_sub_per100` | 0.00152 | 0.000533 |
| H3 | `h3_planing_per100` | 0.0192 | 0.0164 |
| H3 | `h3_five_pc_sonority_share` | 0.0903 | 0.0545 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.255 | 0.115 |
| H4 | `h4_blue3_per100` | 0.0353 | 0.0107 |
| H4 | `h4_blue7_per100` | 0.21 | 0.103 |
| H4 | `h4_minor_pent_window_share` | 0.00161 | 0.00072 |
| H5 | `h5_aaba_bridge_count` | 0 | 0.00428 |
| H5 | `h5_riff_bar_share` | 0.00348 | 0.00195 |
| H5 | `h5_call_response_bar_share` | 0.00445 | 0.0124 |
| H6 | `h6_wholetone_bar_share` | 0.00705 | 0.00623 |
| H6 | `h6_octatonic_bar_share` | 0.0406 | 0.0405 |
| H6 | `h6_quartal_slice_share` | 0.00135 | 0.000614 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000879 |
| H6 | `h6_irregular_meter_bar_share` | 8.67e-06 | 0.000229 |
| H6 | `h6_pc_entropy` | 2.88 | 2.77 |
| H6 | `h6_polytonal_window_share` | 0.0326 | 0.0122 |

</details>

### Arm B (confirmatory; n = 7762; reference: training corpus; baseline pool: ckpt10, ckpt30, ngram3, ngram3p, ngram4, ngram4p, ngram5, ngram5p, random, real_continuation, shuffle_bars, shuffle_pitches)

Comparison pool (section 8): the prompt-matched pools (`ngram<n>p`, `real_continuation`) plus the unconditional baselines. `real_continuation` is real pre-cutoff music, so for a given metric the best baseline, and in S3 the coherence comparison, can be real music rather than a generator.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.14 | 0.0896 | +0.0508 | [+0.0294, +0.0739] | +0.06 | <0.001 | <0.001 | real_continuation | 0.155 | -0.0141 | [-0.0869, +0.0485] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.777 | 0.545 | +0.232 | [-0.0301, +0.999] | -0.047 | 0.002 | 0.006 | ckpt10 | 46.9 | -46.2 | [-60.6, -32.7] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.00775 | 0.0172 | -0.00948 | [-0.0115, -0.0072] | -0.237 | 1.000 | 1.000 | shuffle_pitches | 0.0702 | -0.0624 | [-0.0654, -0.0594] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000352 | -0.000352 | [-0.000645, -0.000117] | -0.000352 | 1.000 | 1.000 | ngram3 | 0 | 0 | [0, 0] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.0291 | 0.0583 | -0.0292 | [-0.0368, -0.0209] | -0.0292 | 1.000 | 1.000 | ckpt30 | 0.0817 | -0.0526 | [-0.0623, -0.0428] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.216 | 0.187 | +0.0291 | [+0.0239, +0.0341] | +0.249 | <0.001 | <0.001 | random | 0.401 | -0.185 | [-0.191, -0.178] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.00534 | 0.0114 |
| H1 | `h1_piece_long_short_majority` | 0.0934 | 0.0406 |
| H1 | `h1_dotted_ls_share` | 0.135 | 0.0779 |
| H2 | `h2_lhl_per_bar` | 0.696 | 0.473 |
| H2 | `h2_wnbd` | 1.54 | 1.23 |
| H2 | `h2_vdh_tied_share` | 0.431 | 0.37 |
| H2 | `h2_vdh_tied_per_bar` | 0.00712 | 0.00876 |
| H2 | `h2_beat_crossing_sync_per100` | 1.6 | 2.71 |
| H3 | `h3_tonic_seventh_end_share` | 0.0271 | 0.0119 |
| H3 | `h3_tonic_added6_end_share` | 0.00408 | 0.00345 |
| H3 | `h3_unresolved_dom7_share` | 0.0924 | 0.144 |
| H3 | `h3_dom_chain_max` | 0.297 | 0.664 |
| H3 | `h3_iiV_per100` | 0.243 | 0.707 |
| H3 | `h3_iiVI_per100` | 0.106 | 0.417 |
| H3 | `h3_tritone_sub_per100` | 0.000853 | 0.000533 |
| H3 | `h3_planing_per100` | 0.0687 | 0.0164 |
| H3 | `h3_five_pc_sonority_share` | 0.0202 | 0.0545 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.0984 | 0.115 |
| H4 | `h4_blue3_per100` | 0.00993 | 0.0107 |
| H4 | `h4_blue7_per100` | 0.085 | 0.103 |
| H4 | `h4_minor_pent_window_share` | 0.000381 | 0.00072 |
| H5 | `h5_aaba_bridge_count` | 0.000129 | 0.00428 |
| H5 | `h5_riff_bar_share` | 0.00121 | 0.00195 |
| H5 | `h5_call_response_bar_share` | 0.00837 | 0.0124 |
| H6 | `h6_wholetone_bar_share` | 0.0106 | 0.00623 |
| H6 | `h6_octatonic_bar_share` | 0.03 | 0.0405 |
| H6 | `h6_quartal_slice_share` | 0.00016 | 0.000614 |
| H6 | `h6_twelve_tone_rows` | 0.000129 | 0.000879 |
| H6 | `h6_irregular_meter_bar_share` | 5.43e-06 | 0.000229 |
| H6 | `h6_pc_entropy` | 2.62 | 2.77 |
| H6 | `h6_polytonal_window_share` | 0.0103 | 0.0122 |

</details>

### Arm B0 (descriptive; n = 8238; reference: training corpus; baseline pool: none)

Comparison pool (section 8): as for B (descriptive control arm).

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0953 | 0.0896 | +0.00567 | [-0.00551, +0.0176] | +0.035 | 0.011 | 0.033 | - | - | - | - | - | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.515 | 0.545 | -0.0292 | [-0.109, +0.0594] | +0.00749 | 0.866 | 1.000 | - | - | - | - | - | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0326 | 0.0172 | +0.0153 | [+0.0133, +0.0173] | +0.351 | <0.001 | <0.001 | - | - | - | - | - | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000352 | -0.000352 | [-0.000645, -0.000117] | -0.000352 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.0778 | 0.0583 | +0.0195 | [+0.00832, +0.0318] | +0.0195 | <0.001 | <0.001 | - | - | - | - | - | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.194 | 0.187 | +0.00664 | [+0.00239, +0.0107] | +0.102 | <0.001 | <0.001 | - | - | - | - | - | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.0267 | 0.0114 |
| H1 | `h1_piece_long_short_majority` | 0.0518 | 0.0406 |
| H1 | `h1_dotted_ls_share` | 0.0682 | 0.0779 |
| H2 | `h2_lhl_per_bar` | 0.366 | 0.473 |
| H2 | `h2_wnbd` | 0.85 | 1.23 |
| H2 | `h2_vdh_tied_share` | 0.367 | 0.37 |
| H2 | `h2_vdh_tied_per_bar` | 0.0086 | 0.00876 |
| H2 | `h2_beat_crossing_sync_per100` | 1.23 | 2.71 |
| H3 | `h3_tonic_seventh_end_share` | 0.0286 | 0.0119 |
| H3 | `h3_tonic_added6_end_share` | 0.00753 | 0.00345 |
| H3 | `h3_unresolved_dom7_share` | 0.306 | 0.144 |
| H3 | `h3_dom_chain_max` | 1.06 | 0.664 |
| H3 | `h3_iiV_per100` | 0.913 | 0.707 |
| H3 | `h3_iiVI_per100` | 0.427 | 0.417 |
| H3 | `h3_tritone_sub_per100` | 0.00106 | 0.000533 |
| H3 | `h3_planing_per100` | 0.0161 | 0.0164 |
| H3 | `h3_five_pc_sonority_share` | 0.0988 | 0.0545 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.329 | 0.115 |
| H4 | `h4_blue3_per100` | 0.0305 | 0.0107 |
| H4 | `h4_blue7_per100` | 0.292 | 0.103 |
| H4 | `h4_minor_pent_window_share` | 0.00152 | 0.00072 |
| H5 | `h5_aaba_bridge_count` | 0.000121 | 0.00428 |
| H5 | `h5_riff_bar_share` | 0.0066 | 0.00195 |
| H5 | `h5_call_response_bar_share` | 0.00242 | 0.0124 |
| H6 | `h6_wholetone_bar_share` | 0.00537 | 0.00623 |
| H6 | `h6_octatonic_bar_share` | 0.0679 | 0.0405 |
| H6 | `h6_quartal_slice_share` | 0.00129 | 0.000614 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000879 |
| H6 | `h6_irregular_meter_bar_share` | 6.79e-06 | 0.000229 |
| H6 | `h6_pc_entropy` | 3.01 | 2.77 |
| H6 | `h6_polytonal_window_share` | 0.0317 | 0.0122 |

</details>

### Arm C (confirmatory; n = 9450; reference: heldout_sel (selected held-out pool); baseline pool: ckpt10_sel, ckpt30_sel, ngram4_sel, ngram5_sel, shuffle_bars_sel, shuffle_pitches_sel)

Comparison pool (section 8): only the selection-aware null pools (`C:`-scoped); the reference is the selected held-out pool (`heldout_sel`), not the training corpus.

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0693 | 0.144 | -0.075 | [-0.0957, -0.0556] | -0.209 | 1.000 | 1.000 | shuffle_pitches_sel | 0.113 | -0.0434 | [-0.0916, +0.0016] | 1.000 | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.542 | 0.879 | -0.337 | [-0.889, +0.859] | -0.366 | 0.901 | 1.000 | ckpt10_sel | 5.1 | -4.56 | [-8.68, -1.64] | 1.000 | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.016 | 0.0128 | +0.00316 | [+0.000426, +0.00597] | -0.0501 | 0.053 | 0.213 | shuffle_pitches_sel | 0.0385 | -0.0225 | [-0.0358, -0.0094] | 1.000 | **no** |
| H4 | blues | `h4_12bar_any` | 0.000106 | 0.00469 | -0.00459 | [-0.00918, -0.000936] | -0.00459 | 1.000 | 1.000 | ckpt10_sel | 0.000117 | -1.12e-05 | [-0.000351, +0.000422] | 1.000 | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.114 | 0.0657 | +0.0481 | [+0.028, +0.0666] | +0.0481 | <0.001 | <0.001 | ckpt10_sel | 0.152 | -0.0379 | [-0.0517, -0.0242] | 1.000 | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.228 | 0.194 | +0.0344 | [+0.0274, +0.0419] | +0.223 | <0.001 | <0.001 | ckpt30_sel | 0.25 | -0.0223 | [-0.0284, -0.016] | 1.000 | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.0137 | 0.0114 |
| H1 | `h1_piece_long_short_majority` | 0.0551 | 0.0406 |
| H1 | `h1_dotted_ls_share` | 0.0539 | 0.0779 |
| H2 | `h2_lhl_per_bar` | 0.615 | 0.473 |
| H2 | `h2_wnbd` | 0.836 | 1.23 |
| H2 | `h2_vdh_tied_share` | 0.616 | 0.37 |
| H2 | `h2_vdh_tied_per_bar` | 0.0181 | 0.00876 |
| H2 | `h2_beat_crossing_sync_per100` | 0.616 | 2.71 |
| H3 | `h3_tonic_seventh_end_share` | 0.0167 | 0.0119 |
| H3 | `h3_tonic_added6_end_share` | 0.00379 | 0.00345 |
| H3 | `h3_unresolved_dom7_share` | 0.102 | 0.144 |
| H3 | `h3_dom_chain_max` | 0.355 | 0.664 |
| H3 | `h3_iiV_per100` | 0.254 | 0.707 |
| H3 | `h3_iiVI_per100` | 0.104 | 0.417 |
| H3 | `h3_tritone_sub_per100` | 0.00103 | 0.000533 |
| H3 | `h3_planing_per100` | 0.0076 | 0.0164 |
| H3 | `h3_five_pc_sonority_share` | 0.0357 | 0.0545 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.106 | 0.115 |
| H4 | `h4_blue3_per100` | 0.0181 | 0.0107 |
| H4 | `h4_blue7_per100` | 0.0786 | 0.103 |
| H4 | `h4_minor_pent_window_share` | 0.000338 | 0.00072 |
| H5 | `h5_aaba_bridge_count` | 0.0037 | 0.00428 |
| H5 | `h5_riff_bar_share` | 0.0581 | 0.00195 |
| H5 | `h5_call_response_bar_share` | 0.00726 | 0.0124 |
| H6 | `h6_wholetone_bar_share` | 0.0063 | 0.00623 |
| H6 | `h6_octatonic_bar_share` | 0.0369 | 0.0405 |
| H6 | `h6_quartal_slice_share` | 0.000431 | 0.000614 |
| H6 | `h6_twelve_tone_rows` | 0 | 0.000879 |
| H6 | `h6_irregular_meter_bar_share` | 0 | 0.000229 |
| H6 | `h6_pc_entropy` | 1.89 | 2.77 |
| H6 | `h6_polytonal_window_share` | 0.0231 | 0.0122 |

</details>

### Arm B against its control prompts B0 (descriptive)

| H | metric | B | B0 | diff | 95% CI | p (raw) |
|---|---|---|---|---|---|---|
| H1 | `h1_long_short_share` | 0.14 | 0.0953 | +0.0452 | [+0.0234, +0.0676] | <0.001 |
| H2 | `h2_lhl_melody_per_bar` | 0.777 | 0.515 | +0.261 | [+0.00434, +1.04] | <0.001 |
| H3 | `h3_extended_beat_share` | 0.00775 | 0.0326 | -0.0248 | [-0.027, -0.0224] | 1.000 |
| H4 | `h4_12bar_any` | 0 | 0 | 0 | [0, 0] | 1.000 |
| H5 | `h5_form_any` | 0.0291 | 0.0778 | -0.0487 | [-0.0574, -0.0394] | 1.000 |
| H6 | `h6_coherent_tonal_ambiguity` | 0.216 | 0.194 | +0.0225 | [+0.0174, +0.0275] | <0.001 |

### Per training seed (descriptive)

Rule: descriptive breakdown of the pooled analysis by training seed (the outer cluster, section 4): per arm and train_seed, the analysed n, the coherent share of non-copy samples, and the mean of each hypothesis' primary metric; no test, no criterion uses it. The tests above pool the seeds, with training seed as the outer bootstrap cluster; this table shows how far the seeds agree.

| arm | train_seed | n analysed | coherent share | H1 mean | H2 mean | H3 mean | H4 mean | H5 mean | H6 mean |
|---|---|---|---|---|---|---|---|---|---|
| A | 0 | 1509 | 77.7% | 0.0804 | 6.52 | 0.0366 | 0 | 0.0331 | 0.2 |
| A | 1 | 1466 | 74.7% | 0.0992 | 9.45 | 0.0354 | 0 | 0.0423 | 0.2 |
| A | 2 | 1474 | 75.1% | 0.0914 | 0.64 | 0.0323 | 0 | 0.0312 | 0.203 |
| A | 3 | 1602 | 81.6% | 0.0894 | 0.604 | 0.0316 | 0.000624 | 0.0493 | 0.197 |
| A | 4 | 1520 | 77.6% | 0.075 | 0.58 | 0.0338 | 0 | 0.0428 | 0.201 |
| B | 0 | 1568 | 78.6% | 0.136 | 0.588 | 0.00849 | 0 | 0.0306 | 0.211 |
| B | 1 | 1534 | 77.0% | 0.15 | 1.5 | 0.00686 | 0 | 0.028 | 0.214 |
| B | 2 | 1564 | 78.6% | 0.132 | 0.634 | 0.00882 | 0 | 0.023 | 0.218 |
| B | 3 | 1540 | 77.4% | 0.146 | 0.56 | 0.00702 | 0 | 0.0318 | 0.217 |
| B | 4 | 1556 | 78.0% | 0.137 | 0.608 | 0.00752 | 0 | 0.0321 | 0.22 |
| B0 | 0 | 1640 | 85.2% | 0.0974 | 0.483 | 0.0336 | 0 | 0.0701 | 0.196 |
| B0 | 1 | 1618 | 84.5% | 0.0918 | 0.507 | 0.0325 | 0 | 0.0723 | 0.189 |
| B0 | 2 | 1656 | 86.9% | 0.092 | 0.464 | 0.0322 | 0 | 0.0821 | 0.197 |
| B0 | 3 | 1657 | 86.0% | 0.0977 | 0.537 | 0.0318 | 0 | 0.0791 | 0.191 |
| B0 | 4 | 1667 | 86.8% | 0.0973 | 0.585 | 0.0328 | 0 | 0.0852 | 0.195 |
| C | 0 | 1889 | 100.0% | 0.0448 | 0.106 | 0.0153 | 0 | 0.103 | 0.23 |
| C | 1 | 1888 | 100.0% | 0.0786 | 0.239 | 0.0183 | 0.00053 | 0.121 | 0.236 |
| C | 2 | 1902 | 100.0% | 0.068 | 0.124 | 0.0174 | 0 | 0.0994 | 0.222 |
| C | 3 | 1878 | 100.0% | 0.083 | 0.323 | 0.0132 | 0 | 0.123 | 0.232 |
| C | 4 | 1893 | 100.0% | 0.0722 | 1.92 | 0.0156 | 0 | 0.123 | 0.22 |
| corpus | - | - | - | 0.0896 | 0.545 | 0.0172 | 0.000352 | 0.0583 | 0.187 |

## 6. Coherence floors and population filters

Rule: percentile 10 of the val split; sources excluded from the floors: `omr`.

| floor | value |
|---|---|
| `coh_bar_validity` | 0.875 |
| `coh_groove_consistency` | 0.899 |

Piece length cap: 100000 quarter notes as scored; 6 piece(s) over it (extraction error, excluded like a parse failure):

| group | id | quarters |
|---|---|---|
| ckpt10 | `ckpt10-ts1-step744-uncond-t1-k0-p1-m0-s1510966` | 5798000 |
| ckpt10 | `ckpt10-ts1-step744-uncond-t1-k0-p1-m0-s1511946` | 106800 |
| ckpt10 | `ckpt10-ts4-step744-uncond-t1-k0-p1-m0-s4510409` | 86310000 |
| ckpt10 | `ckpt10-ts4-step744-uncond-t1-k0-p1-m0-s4510931` | 8.364e+78 |
| ckpt10 | `ckpt10-ts4-step744-uncond-t1-k0-p1-m0-s4511463` | 2.061e+20 |
| ckpt30 | `ckpt30-ts0-step2233-uncond-t1-k0-p1-m0-s520396` | 1.043e+09 |

## 7. Arm C pools

Rule: missing = a pre-registered selected pool not given (arm C not evaluable); excluded = given, fewer than 100 coherent pieces after the copy rule (listed, not compared; real-music pools exempt).

Reference: `heldout_sel`.

| pool | given | n kept | n coherent | status |
|---|---|---|---|---|
| `ngram3_sel` | yes | 57 | 57 | excluded: fewer than 100 coherent pieces (section 9) |
| `ngram4_sel` | yes | 151 | 151 | in the comparison pool |
| `ngram5_sel` | yes | 146 | 145 | in the comparison pool |
| `shuffle_bars_sel` | yes | 10000 | 9697 | in the comparison pool |
| `shuffle_pitches_sel` | yes | 146 | 141 | in the comparison pool |
| `random_sel` | yes | 0 | 0 | excluded: fewer than 100 coherent pieces (section 9) |
| `ckpt10_sel` | yes | 9152 | 8548 | in the comparison pool |
| `ckpt30_sel` | yes | 10000 | 9749 | in the comparison pool |
| `heldout_sel` | yes | 1110 | 1065 | reference (arm C is tested against it) |

## 8. Co-occurrence and coherence

Co-occurrence: share of pieces with at least 3 of H1-H5 above the corpus's 95th percentile in the same piece (criterion S2: one-sided permutation p against held-out real pieces and each baseline).

| arm | group | share | p (model greater) |
|---|---|---|---|
| A | model | 0.1% | - |
| A | held-out real pieces | 0.0% | 0.586 |
| A | held-out real pieces, copy-free (n = 966) | 0.0% | 0.612 |
| A | baseline ngram3 | 0.0% | 0.872 |
| A | baseline ngram4 | 0.0% | 0.875 |
| A | baseline ngram5 | 0.0% | 0.861 |
| A | baseline shuffle_bars | 0.0% | 0.484 |
| A | baseline shuffle_pitches | 0.2% | 0.997 |
| A | baseline random | 0.0% | 0.341 |
| A | baseline ckpt10 | 0.1% | 0.762 |
| A | baseline ckpt30 | 0.1% | 0.888 |
| B | model | 0.0% | - |
| B | held-out real pieces | 0.0% | 1.000 |
| B | held-out real pieces, copy-free (n = 966) | 0.0% | 1.000 |
| B | baseline ngram3 | 0.0% | 1.000 |
| B | baseline ngram4 | 0.0% | 1.000 |
| B | baseline ngram5 | 0.0% | 1.000 |
| B | baseline shuffle_bars | 0.0% | 1.000 |
| B | baseline shuffle_pitches | 0.2% | 1.000 |
| B | baseline random | 0.0% | 1.000 |
| B | baseline ckpt10 | 0.1% | 1.000 |
| B | baseline ckpt30 | 0.1% | 1.000 |
| B | baseline ngram3p | 0.0% | 1.000 |
| B | baseline ngram4p | 0.0% | 1.000 |
| B | baseline ngram5p | 0.0% | 1.000 |
| B | baseline real_continuation | 0.0% | 1.000 |
| B0 | model | 0.1% | - |
| B0 | held-out real pieces | 0.0% | 0.371 |
| B0 | held-out real pieces, copy-free (n = 966) | 0.0% | 0.421 |
| C | model | 0.0% | - |
| C | held-out real pieces | 0.0% | 0.893 |
| C | held-out real pieces, copy-free (n = 966) | 0.0% | 0.904 |
| C | baseline ngram4_sel | 0.0% | 0.984 |
| C | baseline ngram5_sel | 0.0% | 0.985 |
| C | baseline shuffle_bars_sel | 0.1% | 0.995 |
| C | baseline shuffle_pitches_sel | 2.8% | 1.000 |
| C | baseline ckpt10_sel | 0.0% | 0.524 |
| C | baseline ckpt30_sel | 0.0% | 0.492 |

Coherence: share of pieces passing both coherence floors (10th percentile of the val split). S3 compares each arm with the best baseline in its own pool (section 8): generators only for A and E; for B the pool includes `real_continuation` (real music).

Floors: `coh_bar_validity` >= 0.875, `coh_groove_consistency` >= 0.899.

| arm | group | coherence-ok share |
|---|---|---|
| A | model | 77.3% |
| A | held-out real pieces | 85.6% |
| A | baseline ckpt10 | 31.8% |
| A | baseline ckpt30 | 64.6% |
| A | baseline ngram3 | 2.6% |
| A | baseline ngram4 | 2.7% |
| A | baseline ngram5 | 2.9% |
| A | baseline random | 23.7% |
| A | baseline shuffle_bars | 58.1% |
| A | baseline shuffle_pitches | 80.5% |
| B | model | 77.9% |
| B | held-out real pieces | 85.6% |
| B | baseline ckpt10 | 31.8% |
| B | baseline ckpt30 | 64.6% |
| B | baseline ngram3 | 2.6% |
| B | baseline ngram3p | 1.1% |
| B | baseline ngram4 | 2.7% |
| B | baseline ngram4p | 1.4% |
| B | baseline ngram5 | 2.9% |
| B | baseline ngram5p | 2.0% |
| B | baseline random | 23.7% |
| B | baseline real_continuation | 79.5% |
| B | baseline shuffle_bars | 58.1% |
| B | baseline shuffle_pitches | 80.5% |
| B0 | model | 85.9% |
| B0 | held-out real pieces | 85.6% |
| C | model | 100.0% |
| C | held-out real pieces | 85.6% |
| C | baseline ckpt10_sel | 100.0% |
| C | baseline ckpt30_sel | 100.0% |
| C | baseline ngram4_sel | 100.0% |
| C | baseline ngram5_sel | 100.0% |
| C | baseline shuffle_bars_sel | 100.0% |
| C | baseline shuffle_pitches_sel | 100.0% |
| C | heldout_sel (not in the arm's comparison pool; not used by S3) | 100.0% |
| C | ngram3_sel (not in the arm's comparison pool; not used by S3) | 100.0% |

## 9. Copying and originality

Copy detector: longest span matching a training piece (8-grams of interval and inter-onset tokens); a sample with >= 4 copied bars is disqualified and excluded from every test (section 6). The detector is not note-length invariant, so the held-out rate is a lower bound.

| group | n | disqualified | median copied bars | max copied bars |
|---|---|---|---|---|
| model:A | 10000 | 2.1% | 1 | 18.2 |
| model:B | 10000 | 0.4% | 0 | 22 |
| model:B0 | 10000 | 4.1% | 1.33 | 12 |
| model:C | 10000 | 5.5% | 0 | 197 |
| ngram3 | 10000 | 0.4% | 0 | 11.5 |
| ngram3_sel | 57 | 0.0% | 0 | 0 |
| ngram4 | 10000 | 0.6% | 0 | 29 |
| ngram4_sel | 151 | 0.0% | 0 | 0 |
| ngram5 | 10000 | 1.1% | 0.344 | 34.7 |
| ngram5_sel | 146 | 0.7% | 0 | 42 |
| shuffle_bars | 10000 | 2.0% | 1.58 | 108 |
| shuffle_bars_sel | 10000 | 3.0% | 1.83 | 108 |
| shuffle_pitches | 10000 | 0.6% | 0 | 128 |
| shuffle_pitches_sel | 146 | 3.4% | 0 | 7.5 |
| random | 10000 | 0.0% | 0 | 0 |
| ckpt10 | 10000 | 1.5% | 0 | 16.7 |
| ckpt10_sel | 9152 | 6.6% | 0 | 141 |
| ckpt30 | 10000 | 1.6% | 0.812 | 12.3 |
| ckpt30_sel | 10000 | 2.5% | 0 | 384 |
| ngram3p | 10000 | 0.3% | 0 | 11 |
| ngram4p | 10000 | 0.4% | 0 | 36 |
| ngram5p | 10000 | 1.1% | 0 | 34 |
| heldout_sel | 1110 | 4.1% | 0 | 11.3 |
| real_continuation | 80 | 2.5% | 1.25 | 6.5 |

Analysis population (coherent): pieces left after copy exclusion and the coherence floor.

| group | n analysed |
|---|---|
| ngram3 | 261 |
| ngram3_sel | 57 |
| ngram4 | 266 |
| ngram4_sel | 151 |
| ngram5 | 284 |
| ngram5_sel | 145 |
| shuffle_bars | 5696 |
| shuffle_bars_sel | 9697 |
| shuffle_pitches | 8000 |
| shuffle_pitches_sel | 141 |
| random | 2372 |
| ckpt10 | 3134 |
| ckpt10_sel | 8548 |
| ckpt30 | 6351 |
| ckpt30_sel | 9749 |
| ngram3p | 112 |
| ngram4p | 139 |
| ngram5p | 197 |
| heldout_sel | 1065 |
| real_continuation | 62 |
| random_sel | 0 |
| corpus | 17064 |
| model:A | 7571 |
| model:B | 7762 |
| model:B0 | 8238 |
| model:C | 9450 |

Originality (Yin et al. 2022): per window (8 or 16 beats, 50% overlap), 1 minus the best cardinality score against the 20 training pieces sharing the most 8-grams with the sample; per-piece mean, then the group mean with a 95% bootstrap CI. S4: the arm's 16-beat mean is not below the lower end of the held-out CI.

| group | 8-beat mean [CI] | n | 16-beat mean [CI] | n |
|---|---|---|---|---|
| heldout_pre1910 (baseline) | 0.599 [+0.567, +0.632] | 200 | 0.675 [+0.647, +0.703] | 200 |
| heldout_pre1910 copy-free (baseline) | 0.633 [+0.6, +0.668] | 200 | 0.707 [+0.68, +0.735] | 200 |
| model:A | 0.668 [+0.642, +0.696] | 200 | 0.743 [+0.723, +0.764] | 200 |
| model:B | 0.733 [+0.699, +0.765] | 199 | 0.8 [+0.774, +0.823] | 199 |
| model:B0 | 0.645 [+0.629, +0.663] | 200 | 0.72 [+0.707, +0.734] | 200 |
| model:C | 0.568 [+0.535, +0.601] | 200 | 0.637 [+0.61, +0.665] | 200 |
| ngram3 | 0.971 [+0.956, +0.985] | 174 | 0.98 [+0.969, +0.989] | 176 |
| ngram4 | 0.983 [+0.973, +0.992] | 163 | 0.988 [+0.981, +0.994] | 164 |
| ngram4_sel | 1 [+1, +1] | 42 | 1 [+1, +1] | 42 |
| ngram5 | 0.974 [+0.959, +0.986] | 171 | 0.98 [+0.97, +0.99] | 172 |
| ngram5_sel | 1 [+1, +1] | 40 | 1 [+1, +1] | 40 |
| shuffle_bars | 0.547 [+0.508, +0.585] | 200 | 0.652 [+0.621, +0.683] | 200 |
| shuffle_bars_sel | 0.532 [+0.499, +0.571] | 200 | 0.635 [+0.607, +0.665] | 200 |
| shuffle_pitches | 0.96 [+0.945, +0.974] | 200 | 0.967 [+0.954, +0.979] | 200 |
| shuffle_pitches_sel | 0.866 [+0.832, +0.899] | 140 | 0.888 [+0.857, +0.916] | 141 |
| random | 1 [+1, +1] | 200 | 1 [+1, +1] | 200 |
| ckpt10 | 0.726 [+0.7, +0.752] | 197 | 0.783 [+0.762, +0.803] | 197 |
| ckpt10_sel | 0.55 [+0.523, +0.578] | 198 | 0.618 [+0.594, +0.642] | 198 |
| ckpt30 | 0.648 [+0.623, +0.673] | 200 | 0.728 [+0.709, +0.747] | 200 |
| ckpt30_sel | 0.56 [+0.527, +0.592] | 198 | 0.625 [+0.596, +0.654] | 198 |
| ngram3p | 0.996 [+0.988, +1] | 61 | 0.998 [+0.993, +1] | 61 |
| ngram4p | 0.989 [+0.968, +1] | 83 | 0.991 [+0.974, +1] | 86 |
| ngram5p | 0.997 [+0.991, +1] | 121 | 0.998 [+0.993, +1] | 121 |
| heldout_sel | 0.717 [+0.683, +0.749] | 200 | 0.77 [+0.741, +0.797] | 200 |
| real_continuation | 0.646 [+0.579, +0.711] | 62 | 0.721 [+0.663, +0.773] | 62 |

### Held-out set: full and copy-free side by side (Amendment 6 item 10)

Pinned copy-free list `eval-lane:runs/v2-report-inputs/heldout_train_spans_main1909.json` (sha256 `c33ca8f589172ff1da12143f133064e0aff0aefab9ea2e0e052fe659626f60a7`), 966 pieces; rule: S2 and S4 are met only if they pass against the full held-out set and against the copy-free held-out set: the experiment's test records sharing no non-formulaic all-voice 4-bar span with its training split (every voice, transposition-invariant, trivial spans skipped, formulaic = in more than 25 works of Amendment 5's split-rule population); the S4 copy-free range draws 200 with the statistics seed; both versions are always reported. S2 and S4 must pass against both versions.

Originality of the held-out baseline (S4's range):

| window | full mean [CI] | full n | copy-free mean [CI] | copy-free n |
|---|---|---|---|---|
| 8-beat | 0.599 [+0.567, +0.632] | 200 | 0.633 [+0.6, +0.668] | 200 |
| 16-beat | 0.675 [+0.647, +0.703] | 200 | 0.707 [+0.68, +0.735] | 200 |

Co-occurrence against the held-out set (S2):

| arm | full share | full p | copy-free n | copy-free share | copy-free p |
|---|---|---|---|---|---|
| A | 0.0% | 0.586 | 966 | 0.0% | 0.612 |
| B | 0.0% | 1.000 | 966 | 0.0% | 1.000 |
| B0 | 0.0% | 0.371 | 966 | 0.0% | 0.421 |
| C | 0.0% | 0.893 | 966 | 0.0% | 0.904 |

## 10. Trend extrapolation

Fit population: named_composer (10770 of 17064 training pieces). An arm lands beyond the endpoint when its CI lower bound exceeds the upper 95% bound of the corpus fit's prediction at the window end and the slope is positive (criterion S5).

| metric | slope / decade | endpoint | endpoint hi95 | n fit | years | all-pieces slope (descr.) |
|---|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | +0.00116 | 0.048 | 0.0489 | 8621 | 1600-1909 | -0.000176 |
| `tr_nk_nondiatonic_freq` | +0.000485 | 0.0315 | 0.0326 | 8621 | 1600-1909 | -0.000324 |
| `h2_vdh_tied_share` | +0.147 | 0.622 | 0.794 | 70 | 1895-1909 | +0.2 |

| metric | arm | mean [95% CI] | n | equivalent year | beyond endpoint |
|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | A | 0.0271 [+0.0266, +0.0277] | 7567 | 1729 | **no** |
| `tr_nk_tritone_freq` | B | 0.00992 [+0.00947, +0.0104] | 7755 | 1582 | **no** |
| `tr_nk_tritone_freq` | B0 | 0.0442 [+0.0437, +0.0447] | 8236 | 1876 | **no** |
| `tr_nk_tritone_freq` | C | 0.0196 [+0.0185, +0.0207] | 8850 | 1664 | **no** |
| `tr_nk_nondiatonic_freq` | A | 0.0255 [+0.0248, +0.0262] | 7567 | 1784 | **no** |
| `tr_nk_nondiatonic_freq` | B | 0.0144 [+0.0137, +0.0152] | 7755 | 1557 | **no** |
| `tr_nk_nondiatonic_freq` | B0 | 0.0342 [+0.0336, +0.0349] | 8236 | 1965 | **yes** |
| `tr_nk_nondiatonic_freq` | C | 0.0219 [+0.0205, +0.0233] | 8850 | 1710 | **no** |
| `h2_vdh_tied_share` | A | 0.393 [+0.371, +0.416] | 1241 | 1893 | **no** |
| `h2_vdh_tied_share` | B | 0.448 [+0.42, +0.476] | 893 | 1897 | **no** |
| `h2_vdh_tied_share` | B0 | 0.371 [+0.341, +0.401] | 732 | 1892 | **no** |
| `h2_vdh_tied_share` | C | 0.616 [+0.572, +0.662] | 412 | 1909 | **no** |

Equivalent year: the year at which the corpus fit reaches the arm's mean (descriptive; far outside the data it is an extrapolation of a straight line, not a date).

## 11. Period classifiers (evaluation only, descriptive; section 15)

Trained on `reference_post1911` (positive) against the main1909 training split; threshold at a 5% out-of-fold false-positive rate on real pre-1910 pieces. They also flag many training rags, so "above threshold" means "like 1912-1935 popular music, ragtime included": a 1912-1935 period classifier on the available references, never a jazz detector, with no success criterion.

**clf_features.joblib** (features; threshold 0.794; validation metrics n_pos 578, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.536, oof_auc 0.888, heldout_pre1910_fpr 0.0461, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 4.4% | 0.237 |
| model:B | 5.1% | 0.296 |
| model:B0 | 1.8% | 0.156 |
| model:C | 41.5% | 0.555 |
| ngram3 | 55.2% | 0.688 |
| ngram4 | 51.5% | 0.649 |
| ngram4_sel | 87.4% | 0.901 |
| ngram5 | 51.1% | 0.646 |
| ngram5_sel | 91.0% | 0.923 |
| shuffle_bars | 4.5% | 0.215 |
| shuffle_bars_sel | 6.5% | 0.225 |
| shuffle_pitches | 12.5% | 0.37 |
| shuffle_pitches_sel | 47.5% | 0.678 |
| random | 32.0% | 0.627 |
| ckpt10 | 21.2% | 0.415 |
| ckpt10_sel | 55.8% | 0.676 |
| ckpt30 | 8.7% | 0.305 |
| ckpt30_sel | 53.3% | 0.647 |
| ngram3p | 82.1% | 0.844 |
| ngram4p | 67.6% | 0.768 |
| ngram5p | 68.5% | 0.781 |
| heldout_sel | 6.7% | 0.263 |
| real_continuation | 12.9% | 0.368 |
| heldout_pre1910 | 3.8% | 0.217 |

**clf_sequence.joblib** (sequence; threshold 0.0911; validation metrics n_pos 578, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.77, oof_auc 0.929, heldout_pre1910_fpr 0.0612, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 4.5% | 0.0238 |
| model:B | 19.9% | 0.0786 |
| model:B0 | 3.8% | 0.0179 |
| model:C | 22.7% | 0.183 |
| ngram3 | 76.6% | 0.251 |
| ngram4 | 75.9% | 0.234 |
| ngram4_sel | 97.4% | 0.305 |
| ngram5 | 76.4% | 0.231 |
| ngram5_sel | 97.9% | 0.303 |
| shuffle_bars | 5.1% | 0.0247 |
| shuffle_bars_sel | 5.2% | 0.0285 |
| shuffle_pitches | 16.8% | 0.0858 |
| shuffle_pitches_sel | 27.0% | 0.157 |
| random | 65.7% | 0.407 |
| ckpt10 | 20.9% | 0.117 |
| ckpt10_sel | 30.4% | 0.256 |
| ckpt30 | 7.6% | 0.0418 |
| ckpt30_sel | 28.1% | 0.248 |
| ngram3p | 96.4% | 0.314 |
| ngram4p | 97.1% | 0.319 |
| ngram5p | 96.4% | 0.306 |
| heldout_sel | 8.7% | 0.0387 |
| real_continuation | 21.0% | 0.0856 |
| heldout_pre1910 | 4.5% | 0.0233 |

## 12. S6-auto (automated listening panel, section 14)

Rule: v2 section 14. Status per arm: arm A **not met**, arm B **not met**, arm C **not met**.

Judges passing their validation gate for this experiment: `judge1`.

| arm | S6-auto status |
|---|---|
| A | **not met** |
| B | **not met** |
| C | **not met** |

### Judge `judge1`: score-reading agent

measure `judged_year`; unit year; threshold judged year > 1910.

Validation gate: passed **yes**.

| set | AUC | 95% CI | n pos | n neg | recognised excluded | passed |
|---|---|---|---|---|---|---|
| V1 | 0.989 | [0.963, 1] | 26 | 60 | 0 | yes |
| V2 | 0.915 | [0.779, 1] | 17 | 8 | 0 | yes |

| arm | unit of test | n | median [95% CI] | mean [95% CI] | vs held-out diff | 95% CI | p Holm | best baseline | vs baseline diff | 95% CI | p Holm | median > threshold | met | n recognised |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | excerpt | 100 | 1850.0 [1840.0, 1867.5] | 1813.9 [1796.4, 1830.8] | - | - | 0.598 | random | - | - | 1.000 | no | **no** | 0 |
| B | excerpt | 100 | 1860.0 [1850.0, 1860.0] | 1860.5 [1856.0, 1864.7] | - | - | <0.001 | random | - | - | 1.000 | no | **no** | 0 |
| C | excerpt | 100 | 1870.0 [1860.0, 1880.0] | 1842.3 [1827.0, 1856.5] | - | - | 0.006 | ckpt10_sel | - | - | 0.996 | no | **no** | 0 |

References (descriptive):

| group | n | mean [95% CI] | median [95% CI] |
|---|---|---|---|
| base:ngram4p | 100 | 1865.5 [1859.0, 1871.0] | 1870.0 [1850.0, 1880.0] |
| base:ngram4 | 100 | 1828.5 [1811.3, 1844.3] | 1870.0 [1850.0, 1880.0] |
| base:ckpt10 | 100 | 1848.7 [1833.7, 1861.2] | 1870.0 [1860.0, 1880.0] |
| base:shuffle_bars | 100 | 1796.1 [1775.2, 1816.4] | 1850.0 [1830.0, 1850.0] |
| base:ngram3 | 100 | 1839.6 [1823.3, 1854.5] | 1880.0 [1854.9, 1880.0] |
| base:ckpt30 | 100 | 1804.0 [1782.2, 1823.8] | 1850.0 [1850.0, 1865.0] |
| base:ngram5p | 100 | 1864.3 [1857.3, 1869.9] | 1870.0 [1870.0, 1880.0] |
| base:ngram3p | 100 | 1870.7 [1865.7, 1875.0] | 1880.0 [1870.0, 1880.0] |
| base:ngram5_sel | 100 | 1825.5 [1808.2, 1841.5] | 1850.0 [1850.0, 1870.0] |
| base:ngram5 | 100 | 1828.2 [1811.6, 1843.0] | 1850.0 [1850.0, 1875.0] |
| base:real_continuation | 62 | 1865.2 [1856.4, 1873.2] | 1870.0 [1857.5, 1880.0] |
| base:ckpt30_sel | 100 | 1865.6 [1853.2, 1876.2] | 1880.0 [1875.0, 1887.5] |
| base:shuffle_pitches | 100 | 1808.5 [1783.6, 1831.4] | 1870.0 [1850.0, 1880.0] |
| heldout | 100 | 1806.4 [1785.5, 1824.6] | 1850.0 [1845.0, 1860.0] |
| base:shuffle_bars_sel | 100 | 1828.6 [1811.6, 1844.4] | 1860.0 [1850.0, 1870.0] |
| base:random | 100 | 1917.7 [1915.5, 1920.0] | 1920.0 [1920.0, 1920.0] |
| base:ngram4_sel | 100 | 1809.0 [1790.3, 1826.4] | 1850.0 [1850.0, 1865.0] |
| base:shuffle_pitches_sel | 100 | 1822.7 [1803.0, 1840.3] | 1880.0 [1850.0, 1880.0] |
| base:ckpt10_sel | 100 | 1867.4 [1855.6, 1877.7] | 1880.0 [1880.0, 1885.0] |

### Scored pieces the report's extraction marks as errors (Amendment 7)

0 piece(s); ids not resolved to a run: 0. They stay scored; this counts them.

### Report facts for this section

1. **s6_gate_collection** (deviation, 2026-12-02): Collection error, corrected (director's ruling 2026-12-02). The S6-auto scores file the reports first read (eval s6-collect, 2026-12-01) held only the scored sets' keys, not judge 1's validation-gate keys, so the reports rebuilt the gate from no pieces (AUC nan, n 0), found no passing judge and set every arm to "not evaluable". Judge 1 had passed its gate for both experiments (eval/results/s6_gate_v2/gate_judge1_<exp>.json). The scores were re-collected as one judge-1 analysis from the gate's and the scored sets' keys (s6-collect --judge1-gate/--judge1-scored, eval commits ad8e961 and d835949; checks in report-v2-s6-refresh from 14e3fec; scores sha256 main1909 fdc2b6d30461ba371a891e46bab823872f2d85cd165e31ac3b14acd69c3d04a3, calib1890 9e3e33fcea3a827334cdeea4772dfffff1804aef3f8b144f9e744c86608ad42f), and only the S6-auto block (s6_auto, each arm's S6_auto status and verdict) was recomputed with the reports' own code (report_v2.apply_s6, the same s6_section and v2_verdict; command report-v2-s6-refresh) for the two confirmatory reports and their six sensitivity reruns. The refresh command checks, and refuses otherwise, that the rebuilt gate equals the published gate record exactly (AUC, CI, n and pass for every set) and that report.json outside the S6 block is unchanged; every refreshed report records the gate record's sha256 and "checks: passed". Judge 1's per-arm rows and references are unchanged as well. Result: S6-auto is "not met" for arms A, B and C in both experiments (it was reported as "not evaluable"); no verdict changes.
2. **s6_judge_runs_invalid** (descriptive, 2026-12-01; revised 2026-12-02): Judge-1 runs (section 14.1: an invalid run is repeated and the count reported). 1,720 runs were required (main1909 181 batches x 5 runs, calib1890 163 batches x 5 runs) and all 1,720 ended valid. 12 invalid attempts, on 11 batch-runs, came before a valid repeat, all with reason code MISSING_CODE (one or more excerpt codes absent from the judge output; calib1890 batch_0071 run 3 missed two): main1909 1 (batch_0056 run 5); calib1890 11 (batch_0003 run 1; batch_0062 run 1; batch_0062 run 5, twice; batch_0071 run 3; batch_0073 runs 3 and 5; batch_0091 run 2; batch_0132 run 1; batch_0162 runs 3 and 5). batch_0062's three invalid attempts (run 1 once, run 5 twice) each missed the same excerpt code (QXGL) before a valid repeat; the batch file holds QXGL once, with a non-empty excerpt, among 16 distinct codes, and no defect was found in it. Every repeat used the same batch file, unchanged, and the same invocation.
3. **s6_publication_scope** (descriptive, 2026-12-01; revised 2026-12-02): Publication (owner decision 2026-12-01: judge outputs on generated pieces only; the release rule for v2 generated pieces): the scored sets' keys and judge-1 rows (not the excerpt texts: 2 excerpts, both calib1890, carry a 4-bar copied span against the training split, and 6 carry three or more prose lines, 4 main1909 and 2 calib1890 (9 carry at least one), so all excerpts are held with the sample pools by the director's rule, 2026-12-02) are published only for the groups generated by v2's own trained models (arm:A, arm:B, arm:C, base:ckpt10, base:ckpt30, base:ckpt10_sel, base:ckpt30_sel); the other groups scored in the main1909 and calib1890 S6-auto sets (held-out real pieces, anchors, real_continuation, shuffle_bars, shuffle_pitches, the n-gram baselines, random, and their selections) are not published: their keys and judge rows are left out of every published S6 file, because they are built from corpus pieces (held-out pieces, anchors, real continuations, shuffles) or fitted on the corpus (n-gram models; random baselines take their metres and lengths from it), and the corpus stays private. Two of their codes are named in text: QXGL (a calib1890 base:random excerpt, in the judge-run facts above) and MKNF (a calib1890 base:real_continuation excerpt), which judge 1's free-text recognised field mentions in two published calib1890 rows; no excerpt of any group is published. The score-only control was not scored by S6-auto.
4. **s6_judge1_year_mae_and_anchors** (descriptive, 2026-12-02): Judge 1's year error on the gate sets' real pieces (section 14.3, descriptive; from the published gate records eval/results/s6_gate_v2/gate_judge1_<exp>.json): mean absolute error 37.4 years over 111 pieces (main1909) and 33.1 years over 177 pieces (calib1890). Anchors by source (section 14.1; anchors belong to no scored set and decide nothing). main1909 scored sets, 362 early anchors: music21-corpus 84, pl-wnifc humdrum-polish-scores 77, ccarh essen-folksong-collection 75, pdmx 56, mutopia 19, openscore-lieder 17, 13 other sources 34; 362 late anchors: craigsapp densmore-teton-sioux 162, craigsapp creighton-nova-scotia 106, ccarh essen-folksong-collection 61, pl-wnifc humdrum-polish-scores 27, craigsapp scriabin 4, pdmx-ref 2. calib1890 scored sets, 326 early anchors: pl-wnifc humdrum-polish-scores 81, music21-corpus 61, pdmx 60, ccarh essen-folksong-collection 28, openscore-lieder 19, mutopia 17, WolfgangDrescher lassus-tricinium-project 16, 18 other sources 44; 326 late anchors: craigsapp densmore-teton-sioux 157, craigsapp creighton-nova-scotia 85, ccarh essen-folksong-collection 51, pl-wnifc humdrum-polish-scores 27, pdmx-ref 4, craigsapp scriabin 2. The gate batches used 20 + 20 (main1909) and 30 + 30 (calib1890) anchors. Tag check promised by classifier_references_v142: the build's reference file holds 402 records from the three added sources (densmore-teton-sioux 244, creighton-nova-scotia 151, scriabin 7; that fact counts 422, and this report does not explain the 20-record difference) and none carries a V1, V2 or V-calib tag (blues, rag, stride, stomp, early_jazz, or any jazz tag); their only tag is first_pub_unknown (7).

The scored sets (generated pieces only) are published at `eval/results/v2/s6/main1909/` (README.md there).

## 13. Sensitivities (exploratory, protocol section 16)

### `classifiers_v142_references` (descriptive)

Section 15 classifiers retrained with v1.4.2's eval_only references alone as positives (the phase-one pool, 176 records), against the same v2 negatives, scored on the same pools. The primary classifiers use every v2 reference (section 2: works dated 1912-1935 only).

Trained on `reference_post1911` (positive) against the main1909 training split; threshold at a 5% out-of-fold false-positive rate on real pre-1910 pieces. They also flag many training rags, so "above threshold" means "like 1912-1935 popular music, ragtime included": a 1912-1935 period classifier on the available references, never a jazz detector, with no success criterion.

**clf_features_v142refs.joblib** (features; threshold 0.832; validation metrics n_pos 176, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.233, oof_auc 0.773, heldout_pre1910_fpr 0.0612, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 8.7% | 0.332 |
| model:B | 4.9% | 0.318 |
| model:B0 | 5.5% | 0.286 |
| model:C | 27.4% | 0.479 |
| ngram3 | 28.4% | 0.579 |
| ngram4 | 25.2% | 0.532 |
| ngram4_sel | 2.6% | 0.589 |
| ngram5 | 22.9% | 0.525 |
| ngram5_sel | 2.8% | 0.593 |
| shuffle_bars | 5.1% | 0.269 |
| shuffle_bars_sel | 5.4% | 0.264 |
| shuffle_pitches | 18.1% | 0.454 |
| shuffle_pitches_sel | 38.3% | 0.668 |
| random | 88.4% | 0.906 |
| ckpt10 | 23.5% | 0.482 |
| ckpt10_sel | 33.0% | 0.556 |
| ckpt30 | 13.3% | 0.415 |
| ckpt30_sel | 31.7% | 0.525 |
| ngram3p | 10.7% | 0.558 |
| ngram4p | 6.5% | 0.493 |
| ngram5p | 8.6% | 0.503 |
| heldout_sel | 5.8% | 0.319 |
| real_continuation | 6.5% | 0.353 |
| heldout_pre1910 | 3.9% | 0.262 |

**clf_sequence_v142refs.joblib** (sequence; threshold 0.0369; validation metrics n_pos 176, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.42, oof_auc 0.806, heldout_pre1910_fpr 0.0644, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A | 4.0% | 0.0104 |
| model:B | 17.1% | 0.0322 |
| model:B0 | 3.8% | 0.0115 |
| model:C | 12.0% | 0.0735 |
| ngram3 | 83.5% | 0.183 |
| ngram4 | 84.6% | 0.186 |
| ngram4_sel | 98.7% | 0.221 |
| ngram5 | 83.8% | 0.179 |
| ngram5_sel | 99.3% | 0.22 |
| shuffle_bars | 4.1% | 0.00999 |
| shuffle_bars_sel | 3.7% | 0.0109 |
| shuffle_pitches | 10.7% | 0.0301 |
| shuffle_pitches_sel | 17.0% | 0.0798 |
| random | 72.3% | 0.286 |
| ckpt10 | 13.8% | 0.0394 |
| ckpt10_sel | 17.1% | 0.119 |
| ckpt30 | 5.9% | 0.0186 |
| ckpt30_sel | 15.8% | 0.118 |
| ngram3p | 98.2% | 0.228 |
| ngram4p | 99.3% | 0.224 |
| ngram5p | 98.5% | 0.227 |
| heldout_sel | 9.0% | 0.0305 |
| real_continuation | 14.5% | 0.0423 |
| heldout_pre1910 | 5.5% | 0.0139 |

### `strict_coherence` (exploratory)

n analysed: arm A 4736, arm B 4536, arm C 8812.

Analysis population: ngram3 218, ngram3_sel 57, ngram4 230, ngram4_sel 150, ngram5 249, ngram5_sel 143, shuffle_bars 3255, shuffle_bars_sel 5710, shuffle_pitches 5455, shuffle_pitches_sel 130, random 224, ckpt10 1113, ckpt10_sel 7229, ckpt30 3336, ckpt30_sel 9052, ngram3p 103, ngram4p 119, ngram5p 179, heldout_sel 796, real_continuation 32, random_sel 0, corpus 12404, model:A 4736, model:B 4536, model:B0 5215, model:C 8812.

Floors: `coh_bar_validity` >= 0.975, `coh_groove_consistency` >= 0.925.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A | H1 | `h1_long_short_share` | -0.00464 | [-0.0127, +0.00322] | 1.000 | shuffle_pitches | 1.000 | **no** |
| A | H2 | `h2_lhl_melody_per_bar` | +4.61 | [-0.0396, +15.1] | 0.008 | ckpt10 | 1.000 | **no** |
| A | H3 | `h3_extended_beat_share` | +0.0145 | [+0.0131, +0.0159] | <0.001 | shuffle_pitches | 1.000 | **no** |
| A | H4 | `h4_12bar_any` | -3.07e-05 | [-0.000484, +0.000741] | 1.000 | ngram3 | 1.000 | **no** |
| A | H5 | `h5_form_any` | -0.0143 | [-0.0243, -0.0046] | 1.000 | ckpt30 | 1.000 | **no** |
| A | H6 | `h6_coherent_tonal_ambiguity` | +0.0102 | [+0.00739, +0.0131] | <0.001 | random | 1.000 | **no** |
| B | H1 | `h1_long_short_share` | +0.0421 | [+0.02, +0.0652] | <0.001 | real_continuation | 1.000 | **no** |
| B | H2 | `h2_lhl_melody_per_bar` | -0.0396 | [-0.151, +0.117] | 1.000 | ckpt10 | 1.000 | **no** |
| B | H3 | `h3_extended_beat_share` | -0.01 | [-0.0117, -0.00825] | 1.000 | shuffle_pitches | 1.000 | **no** |
| B | H4 | `h4_12bar_any` | -0.000242 | [-0.000564, 0] | 1.000 | ngram3 | 1.000 | **no** |
| B | H5 | `h5_form_any` | -0.0229 | [-0.0327, -0.012] | 1.000 | real_continuation | 1.000 | **no** |
| B | H6 | `h6_coherent_tonal_ambiguity` | +0.0269 | [+0.0206, +0.0329] | <0.001 | random | 1.000 | **no** |
| C | H1 | `h1_long_short_share` | -0.0407 | [-0.0628, -0.0202] | 1.000 | shuffle_pitches_sel | 1.000 | **no** |
| C | H2 | `h2_lhl_melody_per_bar` | -0.323 | [-0.937, +0.99] | 1.000 | ckpt10_sel | 1.000 | **no** |
| C | H3 | `h3_extended_beat_share` | +0.00382 | [+0.00102, +0.00654] | 0.148 | shuffle_pitches_sel | 1.000 | **no** |
| C | H4 | `h4_12bar_any` | -0.00628 | [-0.0126, -0.00126] | 1.000 | shuffle_bars_sel | 1.000 | **no** |
| C | H5 | `h5_form_any` | +0.0443 | [+0.0237, +0.064] | <0.001 | ckpt10_sel | 1.000 | **no** |
| C | H6 | `h6_coherent_tonal_ambiguity` | +0.0374 | [+0.0294, +0.0462] | <0.001 | ckpt30_sel | 1.000 | **no** |

Verdict without the panel: arm A: no elevation over corpus/baselines; arm B: no elevation over corpus/baselines; arm C: no elevation over corpus/baselines.

S6-auto status: arm A not met, arm B not met, arm C not met.

### `no_omr` (exploratory)

n analysed: arm A 7571, arm B 7762, arm C 9450.

Analysis population: ngram3 261, ngram3_sel 57, ngram4 266, ngram4_sel 151, ngram5 284, ngram5_sel 145, shuffle_bars 5696, shuffle_bars_sel 9697, shuffle_pitches 8000, shuffle_pitches_sel 141, random 2372, ckpt10 3134, ckpt10_sel 8548, ckpt30 6351, ckpt30_sel 9749, ngram3p 112, ngram4p 139, ngram5p 197, heldout_sel 1065, real_continuation 62, random_sel 0, corpus 17062, model:A 7571, model:B 7762, model:B0 8238, model:C 9450.

Floors: `coh_bar_validity` >= 0.875, `coh_groove_consistency` >= 0.899.

Population filters: sources excluded `omr`; removed corpus 5, heldout 1, floor 3.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A | H1 | `h1_long_short_share` | -0.00259 | [-0.0113, +0.0064] | 1.000 | shuffle_pitches | 1.000 | **no** |
| A | H2 | `h2_lhl_melody_per_bar` | +2.96 | [+0.0341, +9.3] | <0.001 | ckpt10 | 1.000 | **no** |
| A | H3 | `h3_extended_beat_share` | +0.0167 | [+0.0148, +0.0188] | <0.001 | shuffle_pitches | 1.000 | **no** |
| A | H4 | `h4_12bar_any` | -0.00022 | [-0.000586, +0.000286] | 1.000 | ngram3 | 1.000 | **no** |
| A | H5 | `h5_form_any` | -0.0184 | [-0.0267, -0.0103] | 1.000 | ckpt30 | 1.000 | **no** |
| A | H6 | `h6_coherent_tonal_ambiguity` | +0.0133 | [+0.011, +0.0155] | <0.001 | random | 1.000 | **no** |
| B | H1 | `h1_long_short_share` | +0.0508 | [+0.0293, +0.0738] | <0.001 | real_continuation | 1.000 | **no** |
| B | H2 | `h2_lhl_melody_per_bar` | +0.232 | [-0.0312, +0.973] | 0.003 | ckpt10 | 1.000 | **no** |
| B | H3 | `h3_extended_beat_share` | -0.00948 | [-0.0115, -0.00717] | 1.000 | shuffle_pitches | 1.000 | **no** |
| B | H4 | `h4_12bar_any` | -0.000352 | [-0.000645, -0.000117] | 1.000 | ngram3 | 1.000 | **no** |
| B | H5 | `h5_form_any` | -0.0291 | [-0.0368, -0.0215] | 1.000 | ckpt30 | 1.000 | **no** |
| B | H6 | `h6_coherent_tonal_ambiguity` | +0.0291 | [+0.0239, +0.0341] | <0.001 | random | 1.000 | **no** |
| C | H1 | `h1_long_short_share` | -0.075 | [-0.0957, -0.0556] | 1.000 | shuffle_pitches_sel | 1.000 | **no** |
| C | H2 | `h2_lhl_melody_per_bar` | -0.337 | [-0.889, +0.859] | 1.000 | ckpt10_sel | 1.000 | **no** |
| C | H3 | `h3_extended_beat_share` | +0.00316 | [+0.000426, +0.00597] | 0.213 | shuffle_pitches_sel | 1.000 | **no** |
| C | H4 | `h4_12bar_any` | -0.00459 | [-0.00918, -0.000936] | 1.000 | ckpt10_sel | 1.000 | **no** |
| C | H5 | `h5_form_any` | +0.0481 | [+0.028, +0.0666] | <0.001 | ckpt10_sel | 1.000 | **no** |
| C | H6 | `h6_coherent_tonal_ambiguity` | +0.0344 | [+0.0274, +0.0419] | <0.001 | ckpt30_sel | 1.000 | **no** |

Verdict without the panel: arm A: no elevation over corpus/baselines; arm B: no elevation over corpus/baselines; arm C: no elevation over corpus/baselines.

S6-auto status: arm A not met, arm B not met, arm C not met.

### `arm_C_phase_one_rule` (exploratory)

The arm C descriptor guard was added after the arm_C_phase_one_rule sensitivity's selection sel-v2p1-calib1890-C-s0 failed with OverflowError (a piece whose length overflows a float, at float(piece.end) in mtselect.select.descriptors). With the director's go (2026-12-01), such a piece is excluded like a piece without attacks (eval commit 353bca6, test added), and only that selection was rerun. The guard applies only to the arm-C phase-one-rule sensitivity: every other selection (the 99 other phase-one-rule selections and all v2-rule selections of the confirmatory reports) was computed before the guard existed, and such a piece would have stopped them with the same error. The guard excluded 1 piece: a calib1890 arm C pool piece (training seed 0) that had passed the NLL floor. The rerun's reference set is the same as the other calib1890 selections' (same reference ids sha256, n 15,778).

n analysed: arm A 7571, arm B 7762, arm C 8672.

Analysis population: ngram3 261, ngram3_sel 57, ngram4 266, ngram4_sel 151, ngram5 284, ngram5_sel 145, shuffle_bars 5696, shuffle_bars_sel 6417, shuffle_pitches 8000, shuffle_pitches_sel 141, random 2372, ckpt10 3134, ckpt10_sel 4651, ckpt30 6351, ckpt30_sel 8162, ngram3p 112, ngram4p 139, ngram5p 197, heldout_sel 897, random_sel 0, real_continuation 62, corpus 17064, model:A 7571, model:B 7762, model:B0 8238, model:C 8672.

Floors: `coh_bar_validity` >= 0.875, `coh_groove_consistency` >= 0.899.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A | H1 | `h1_long_short_share` | -0.00258 | [-0.0112, +0.00603] | 1.000 | shuffle_pitches | 1.000 | **no** |
| A | H2 | `h2_lhl_melody_per_bar` | +2.96 | [+0.0324, +9.38] | <0.001 | ckpt10 | 1.000 | **no** |
| A | H3 | `h3_extended_beat_share` | +0.0167 | [+0.0147, +0.0187] | <0.001 | shuffle_pitches | 1.000 | **no** |
| A | H4 | `h4_12bar_any` | -0.00022 | [-0.000586, +0.000306] | 1.000 | ngram3 | 1.000 | **no** |
| A | H5 | `h5_form_any` | -0.0184 | [-0.0267, -0.00979] | 1.000 | ckpt30 | 1.000 | **no** |
| A | H6 | `h6_coherent_tonal_ambiguity` | +0.0133 | [+0.0109, +0.0157] | <0.001 | random | 1.000 | **no** |
| B | H1 | `h1_long_short_share` | +0.0508 | [+0.0294, +0.0739] | <0.001 | real_continuation | 1.000 | **no** |
| B | H2 | `h2_lhl_melody_per_bar` | +0.232 | [-0.0301, +0.999] | 0.006 | ckpt10 | 1.000 | **no** |
| B | H3 | `h3_extended_beat_share` | -0.00948 | [-0.0115, -0.0072] | 1.000 | shuffle_pitches | 1.000 | **no** |
| B | H4 | `h4_12bar_any` | -0.000352 | [-0.000645, -0.000117] | 1.000 | ngram3 | 1.000 | **no** |
| B | H5 | `h5_form_any` | -0.0292 | [-0.0368, -0.0209] | 1.000 | ckpt30 | 1.000 | **no** |
| B | H6 | `h6_coherent_tonal_ambiguity` | +0.0291 | [+0.0239, +0.0341] | <0.001 | random | 1.000 | **no** |
| C | H1 | `h1_long_short_share` | -0.0623 | [-0.0884, -0.0374] | 1.000 | shuffle_pitches_sel | 1.000 | **no** |
| C | H2 | `h2_lhl_melody_per_bar` | -0.821 | [-1.11, -0.522] | 1.000 | ckpt10_sel | 1.000 | **no** |
| C | H3 | `h3_extended_beat_share` | +0.00151 | [-0.00156, +0.0044] | 1.000 | shuffle_pitches_sel | 1.000 | **no** |
| C | H4 | `h4_12bar_any` | -0.00557 | [-0.0111, -0.00111] | 1.000 | ckpt10_sel | 1.000 | **no** |
| C | H5 | `h5_form_any` | +0.0322 | [+0.00945, +0.0528] | 0.004 | ckpt10_sel | 1.000 | **no** |
| C | H6 | `h6_coherent_tonal_ambiguity` | +0.035 | [+0.0274, +0.0425] | <0.001 | ckpt10_sel | 1.000 | **no** |

Verdict without the panel: arm A: no elevation over corpus/baselines; arm B: no elevation over corpus/baselines; arm C: no elevation over corpus/baselines.

S6-auto status: arm A not met, arm B not met, arm C not met.

### `h4_without_proto_blues` (exploratory)

The v2 build flags no record proto_blues (section 2 title rule), so H4 without them is identical to the primary H4, copied here.

Records excluded: 0.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A | H4 | `h4_12bar_any` | -0.00022 | [-0.000586, +0.000306] | 1.000 | ngram3 | 1.000 | **no** |
| B | H4 | `h4_12bar_any` | -0.000352 | [-0.000645, -0.000117] | 1.000 | ngram3 | 1.000 | **no** |
| C | H4 | `h4_12bar_any` | -0.00459 | [-0.00918, -0.000936] | 1.000 | ckpt10_sel | 1.000 | **no** |

### `split_policies` (counts only)

Source: build/v2/audit_logs/scores_v2.json log.split (policy:<name>:* counters), manifest sha256 9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b (sha256 `43c088f64a04990713424fca84b65e49b70e28982b198ace1096051560287527`).

| policy | new_train | new_val | new_test | new_excluded | cross_split_new_new_links | cross_split_new_v142_links | new_train_linked_to_v142_heldout | build_policy_name | new_heldout_linked_to_v142_train |
|---|---|---|---|---|---|---|---|---|---|
| primary | 5275 | 241 | 280 | 564 | 0 | 0 | 0 | amendment5 | 0 |
| c_as_heldout | 5275 | 254 | 831 | 0 | 0 | 816 | 0 | new-components | 815 |
| A_component_heldout | 4520 | 246 | 1594 | 0 | 0 | 19453 | 0 | component-heldout | 19447 |
| B_direct_heldout | 5821 | 247 | 292 | 0 | 103 | 9 | 0 | direct-heldout | 9 |
| C_seeded | 5841 | 241 | 278 | 0 | 0 | 39 | 31 | seeded | 8 |

## 14. Ladder and the chosen recipe (protocol section 3.3)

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

## 15. Changes from phase one (protocol section 17)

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

## 16. Phase one beside v2

Phase one S6: not run (owner decision, 2026-11-23).

| arm | phase one verdict | v2 verdict without the panel | v2 S6-auto |
|---|---|---|---|
| A | proto-features only | no elevation over corpus/baselines | not met |
| B | no elevation over corpus/baselines | no elevation over corpus/baselines | not met |
| C | proto-features only | no elevation over corpus/baselines | not met |

## 17. Notes and limitations

- baseline random_sel: eval-lane:runs/sel-v2-main1909-random-s0 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v2-main1909-random-s1 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v2-main1909-random-s2 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v2-main1909-random-s3 holds 0 pieces
- baseline random_sel: eval-lane:runs/sel-v2-main1909-random-s4 holds 0 pieces
- baseline ngram3_sel: 57 coherent pieces < 100; excluded from comparisons
- baseline random_sel: 0 coherent pieces < 100; excluded from comparisons

## 18. Examples for listening (studio lane)

Rule: prereg section 13 as clarified by Amendment 2: per confirmatory arm, from its analysed pieces (copies excluded, coherent population), list (a) unselected = the first 10 by sample_id, shown first; list (b) = the top 10 by co-occurrence count of H1-H5 (ties by sample_id), labelled 'chosen by detector score (hindsight)'; the lists may overlap; illustration only, no criterion uses them.

Arm A, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100000 | 0 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100000.abc` |
| 2 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100001 | 0 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100001.abc` |
| 3 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100002 | 1 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100002.abc` |
| 4 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100003 | 0 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100003.abc` |
| 5 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100004 | 0 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100004.abc` |
| 6 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100005 | 1 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100005.abc` |
| 7 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100006 | 0 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100006.abc` |
| 8 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100008 | 0 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100008.abc` |
| 9 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100009 | 0 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100009.abc` |
| 10 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100010 | 0 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100010.abc` |

Arm A, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | A-ts1-step7442-uncond-t1-k0-p1-m0-s1100627 | 3 | `model-lane:runs/gen-v2-main1909-A-s1/samples/A-ts1-step7442-uncond-t1-k0-p1-m0-s1100627.abc` |
| 2 | A-ts3-step7442-uncond-t1-k0-p1-m0-s3100047 | 3 | `model-lane:runs/gen-v2-main1909-A-s3/samples/A-ts3-step7442-uncond-t1-k0-p1-m0-s3100047.abc` |
| 3 | A-ts3-step7442-uncond-t1-k0-p1-m0-s3101984 | 3 | `model-lane:runs/gen-v2-main1909-A-s3/samples/A-ts3-step7442-uncond-t1-k0-p1-m0-s3101984.abc` |
| 4 | A-ts4-step7442-uncond-t1-k0-p1-m0-s4101930 | 3 | `model-lane:runs/gen-v2-main1909-A-s4/samples/A-ts4-step7442-uncond-t1-k0-p1-m0-s4101930.abc` |
| 5 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100019 | 2 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100019.abc` |
| 6 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100030 | 2 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100030.abc` |
| 7 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100206 | 2 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100206.abc` |
| 8 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100386 | 2 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100386.abc` |
| 9 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100508 | 2 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100508.abc` |
| 10 | A-ts0-step7442-uncond-t1-k0-p1-m0-s100530 | 2 | `model-lane:runs/gen-v2-main1909-A-s0/samples/A-ts0-step7442-uncond-t1-k0-p1-m0-s100530.abc` |

Arm B, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200048 | 1 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200048.abc` |
| 2 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200208 | 1 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200208.abc` |
| 3 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200368 | 1 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200368.abc` |
| 4 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200528 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200528.abc` |
| 5 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200688 | 1 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200688.abc` |
| 6 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200768 | 1 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200768.abc` |
| 7 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200848 | 1 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200848.abc` |
| 8 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200928 | 1 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200928.abc` |
| 9 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201008 | 1 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201008.abc` |
| 10 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201088 | 1 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201088.abc` |

Arm B, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200528 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s200528.abc` |
| 2 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201408 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201408.abc` |
| 3 | B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201648 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-00-t1-k0-p1-m0-s201648.abc` |
| 4 | B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200210 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200210.abc` |
| 5 | B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200290 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200290.abc` |
| 6 | B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200370 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200370.abc` |
| 7 | B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200530 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200530.abc` |
| 8 | B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200610 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200610.abc` |
| 9 | B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200690 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200690.abc` |
| 10 | B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200850 | 2 | `model-lane:runs/gen-v2-main1909-B-s0/samples/B-ts0-step7442-B-main1909-hornpipe_reel-02-t1-k0-p1-m0-s200850.abc` |

Arm C, list (a), unselected: the first 10 by sample_id:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410001 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410001.abc` |
| 2 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410002 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410002.abc` |
| 3 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410011 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410011.abc` |
| 4 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410012 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410012.abc` |
| 5 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410013 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410013.abc` |
| 6 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410016 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410016.abc` |
| 7 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410018 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410018.abc` |
| 8 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410021 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410021.abc` |
| 9 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410022 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410022.abc` |
| 10 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410023 | 0 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410023.abc` |

Arm C, list (b), chosen by detector score (hindsight): the top 10 by co-occurrence count; not typical output:

| # | sample_id | co-occurrence count | path |
|---|---|---|---|
| 1 | C-ts3-step7442-uncond-t1-k0-p1-m0.05-s3420055 | 3 | `eval-lane:runs/sel-v2-main1909-C-s3/samples/C-ts3-step7442-uncond-t1-k0-p1-m0.05-s3420055.abc` |
| 2 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410090 | 2 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410090.abc` |
| 3 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410654 | 2 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410654.abc` |
| 4 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410872 | 2 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s410872.abc` |
| 5 | C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s411740 | 2 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t0.8-k0-p1-m0.05-s411740.abc` |
| 6 | C-ts0-step7442-uncond-t1-k0-p1-m0.05-s420711 | 2 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t1-k0-p1-m0.05-s420711.abc` |
| 7 | C-ts0-step7442-uncond-t1-k0-p1-m0.05-s421405 | 2 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t1-k0-p1-m0.05-s421405.abc` |
| 8 | C-ts0-step7442-uncond-t1-k0-p1-m0.05-s421528 | 2 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t1-k0-p1-m0.05-s421528.abc` |
| 9 | C-ts0-step7442-uncond-t1.2-k0-p1-m0.05-s430749 | 2 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t1.2-k0-p1-m0.05-s430749.abc` |
| 10 | C-ts0-step7442-uncond-t1.5-k0-p1-m0.05-s440466 | 2 | `eval-lane:runs/sel-v2-main1909-C-s0/samples/C-ts0-step7442-uncond-t1.5-k0-p1-m0.05-s440466.abc` |

## 19. Operations log

Operational events while the reports were computed (eval/v2/report_facts.json, kind `operation`). None changes a rule, an input or a result.

1. **ops_clf_sequence_restart** (operation, 2026-12-01): 09:47 UTC: the sequence classifier fits (clf_sequence and clf_sequence_v142refs) were stopped and restarted (director go) because of thread oversubscription: a 32-thread OpenBLAS pool inside a 2-core job. The stopped processes had written no output. The only changes: thread caps (OPENBLAS_NUM_THREADS, OMP_NUM_THREADS and MKL_NUM_THREADS = 2) and progress prints to stderr (eval commit e7f72b2, prints only). Same code path, data, seed and hyperparameters.
2. **ops_main1909_primary_restart** (operation, 2026-12-01; revised 2026-12-02): 14:32:40 UTC: the first run of the main1909 confirmatory report stopped with an error while reading a per-run feature cache that was not a parquet file. Cause, an eval bug in an operational cache pre-warm (it runs the report's own feature and copy functions ahead of the report and writes the same cache files): its temporary file name did not keep the .parquet extension, so the writer chose JSON lines, and the rename gave the file a .parquet name. Such a file cannot be read silently (reading it raises an error), and no report run finished with one. Containment: the pre-warm was stopped; all 217 non-parquet cache files (each written by the pre-warm between 13:27 and 14:32 UTC) were moved out of the cache; the temporary name was fixed to keep the extension and checked (valid parquet, DataFrame equal to the report's own cache for the same run); the main1909 report was rerun from the start at 14:34:30 UTC (finished 21:34:44 UTC). No input, rule or report code changed. The quarantined files (222 files: the 217 cache files, 4 pre-warm logs and the crash log) are kept until this report is final and then deleted (director's instruction).
3. **ops_report_workers** (operation, 2026-12-01; revised 2026-12-02): The confirmatory reports ran with 2 worker processes and the sensitivity reports with 2, 4 or 6 (2 and 4 were tested for identity; two calib1890 sensitivities ran at 6), to fit the evening's core budget. Before the sensitivities were started at the higher counts, report.json was shown to be bit-identical across worker counts on the control report (4 and 2 workers gave the same sha256 061dfc7ded84656a31f926788907148734fedb22277703b481818c59bbf67319, which is also the sha256 of the control's primary report; the 2-worker run finished at 17:55:12 UTC, before the first sensitivity started at 4 workers at 17:57:01 UTC). Both runs read the same per-run feature and copy caches, so this shows, on the control report, that the report stage is worker-invariant; feature extraction itself is not bit-reproducible across processes for the H4 blue-note columns (h4_blue_hash_seed).
4. **ops_cache_integrity_pass** (operation, 2026-12-01; revised 2026-12-02): 23:06-23:23 UTC, director's ask after the confirmatory reports ended: every parquet file in the per-run report cache (1,057 files, a superset of those the reports read) starts and ends with PAR1 and reads whole; no temporary leftovers. 184 runs had cache files written by the fixed pre-warm (362 files, identified by file time inside each pre-warm log line's compute window). A seeded sample (random.Random(20261201)) of 5 such runs per experiment (15 runs) was recomputed with the report's own run_features and run_copies into a scratch cache: all 15 copy tables are equal to the cached ones (DataFrame.equals); 10 of 15 feature tables are equal, and the other 5 differ only in the H4 blue-note columns, for 1-3 pieces each, so the scripted check, which requires every recomputed table to be equal, returned FAIL. That is the detector's hash-seed behaviour (h4_blue_hash_seed), not a pre-warm fault: the same kind of difference appears in a feature file the calib1890 report wrote itself, and recomputing those pieces under fixed hash seeds reproduces both values. The quarantined files are handled as ops_main1909_primary_restart states.

# v2 evaluation report: score-only control, scored against experiment `main1909` (phase v2; descriptive)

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
| arm C selection rule checked | 0 run(s) |

| run | frozen | manifest commit | samples per arm|train_seed |
|---|---|---|---|
| `model-lane:runs/pools-v2-control-100m-s0-armA` | yes | b3b92831b8ac87e18a0e0911803712a9428632c3 2026-11-29T22:59:22Z | A_scores_only\|0: 2000 |
| `model-lane:runs/pools-v2-control-100m-s1-armA` | yes | f7738d39a7467ee4634af802ea2e860b29b5bc86 2026-11-30T04:27:42Z | A_scores_only\|1: 2000 |
| `model-lane:runs/pools-v2-control-100m-s2-armA` | yes | da8ffe2a9141dee6568f670d4e9b8e497d9707fb 2026-11-30T10:10:31Z | A_scores_only\|2: 2000 |
| `model-lane:runs/pools-v2-control-100m-s3-armA` | yes | c7c9faf1a03744880da4b1de4d6824249651d44b 2026-11-30T15:39:02Z | A_scores_only\|3: 2000 |
| `model-lane:runs/pools-v2-control-100m-s4-armA` | yes | a0371ce692d5e7fdbd11b7dea17989981b0d8b7a 2026-11-30T21:31:12Z | A_scores_only\|4: 2000 |

## 2. Report facts (deviations first)

Disclosed facts from eval/v2/report_facts.json, in the order the report holds them (deviations first).

1. **omr_tuning_dev_download_before_rule** (deviation, 2026-11-23): The frozen protocol (section 2, OMR tool tuning) requires the fidelity metric and the adoption rule to be committed before the tuning dev set is downloaded. The data lane committed the dev draw at f4544eb (16:54 UTC, after the freeze at 16:44 UTC), downloaded it and began running it with the registered settings (S0) before committing the metric and the rule (FRAME.md amendment A5, a54b636, 17:18 UTC). Seen before A5: a gate readout on 9 dev items (2 of 9 movements passing). No fidelity number had been computed and no tuning variant had run. The rule committed is the protocol's, made stricter by Bonferroni adjustment over the three pre-declared variants. Gate pass rate never enters the choice. Disclosed by the data lane in A5. With N = 11 matched dev items and Bonferroni over 3 variants, A5 has little power, so fallback A (the registered settings stand and the low OMR yield is reported) is the likely outcome; that outcome is acceptable and pre-declared.
2. **s6_gate_collection** (deviation, 2026-12-02): Collection error, corrected (director's ruling 2026-12-02). The S6-auto scores file the reports first read (eval s6-collect, 2026-12-01) held only the scored sets' keys, not judge 1's validation-gate keys, so the reports rebuilt the gate from no pieces (AUC nan, n 0), found no passing judge and set every arm to "not evaluable". Judge 1 had passed its gate for both experiments (eval/results/s6_gate_v2/gate_judge1_<exp>.json). The scores were re-collected as one judge-1 analysis from the gate's and the scored sets' keys (s6-collect --judge1-gate/--judge1-scored, eval commits ad8e961 and d835949; checks in report-v2-s6-refresh from 14e3fec; scores sha256 main1909 fdc2b6d30461ba371a891e46bab823872f2d85cd165e31ac3b14acd69c3d04a3, calib1890 9e3e33fcea3a827334cdeea4772dfffff1804aef3f8b144f9e744c86608ad42f), and only the S6-auto block (s6_auto, each arm's S6_auto status and verdict) was recomputed with the reports' own code (report_v2.apply_s6, the same s6_section and v2_verdict; command report-v2-s6-refresh) for the two confirmatory reports and their six sensitivity reruns. The refresh command checks, and refuses otherwise, that the rebuilt gate equals the published gate record exactly (AUC, CI, n and pass for every set) and that report.json outside the S6 block is unchanged; every refreshed report records the gate record's sha256 and "checks: passed". Judge 1's per-arm rows and references are unchanged as well. Result: S6-auto is "not met" for arms A, B and C in both experiments (it was reported as "not evaluable"); no verdict changes.
3. **arm_c_s3_selected_pools** (deviation, 2026-12-02): In the main1909 and calib1890 reports and their sensitivity reruns, arm C's S3 was not computed under the registered rule (the score-only control has no arm C; found by the stage-5 fact-check, 2026-12-02, after the reports were computed; director's ruling). The registered rule (prereg.json selection_C s3_on; PREREGISTRATION v2 sections 4.3 and 10.1) compares arm C's unselected 10,000-piece pools with the unselected null pools; that value is not in these reports and follows after launch. What the report code computed instead, and which is NOT the registered value: arm C's selected pool against the selected null pools, coherence-floor pass share 100% against 100% ("met"). That is true by construction: the v2 selection keeps only pieces that pass the coherence floor, so every selected pool passes it. The sensitivity reruns' arm C S3 values are also selected-pool comparisons, not registered values (no_omr, at the registered floors with the v2 selection: met by construction; arm_C_phase_one_rule, whose phase-one selection applies no coherence filter: not met in either experiment; strict_coherence floors: not met). No verdict depends on S3 here: arm C meets neither S1 nor S2 in either experiment.
4. **nd_hand_check_scope** (implementation_note, 2026-11-23): The protocol asks for an imprint hand check on every OMR item with an n.d. estimated year in 1900-1909 (11 by the leakage auditor's count). The data lane checks every drawn n.d. item in the 1900s stratum (18), a superset.
5. **ladder_30m_budget_grid** (limitation, 2026-11-23): Ladder section (descriptive). 30M rung, abc val BPB by piece bootstrap (691 untransposed v1.4.2 main1909 val pieces, 2,000 replicates, default_rng(20261121)): cool0.5x 0.4295 [0.4039, 0.4541], cool1x 0.3780 [0.3549, 0.3998], cool2x 0.3486 [0.3272, 0.3695] (mt-score whole-piece BPB; the trainer's windowed val BPB, which decides: 0.4531 / 0.4024 / 0.3731). Paired gains with the rule's denominator ((pick - larger) / pick, same resampled pieces): 0.5x vs 1x +12.00% [+11.58, +12.41], 1x vs 2x +7.77% [+7.46, +8.08]. At 30M the largest budget (2R) still improves by about 8% over 1R, so the pre-registered {0.5, 1, 2} x R grid may stop short of the optimum: a limitation of the frozen design, not a rule change (director, 2026-11-23).
6. **a4_unknown_birth_year** (implementation_note, 2026-11-23): A4 class bound (section 2: unique Wikidata resolution, born on or before 1895, died after 1909; kept by Amendment 1 item 2). Section 2 is silent on a composer with no birth year on Wikidata. Director ruling: an unknown birth year does not meet "born on or before 1895", so the work is outside the class and excluded (undated items are excluded, never guessed). This affects 1 PDMX work; the birth bound removes 196 works in all (195 born 1896-1909 plus this one), leaving C = 994. No amendment, since the frozen wording already implies it. Recorded by the data lane in FRAME A4 (b749d24 and later).
7. **classifier_references_v142** (implementation_note, 2026-11-24): v2 references are every admitted record dated 1912-1935 (section 2: "works dated 1912-1935 only"; genre-blind frame), so build v2 adds 422 non-jazz a3 kern records to them (Creighton's Nova Scotia songs, 1932, 152; Densmore's Teton Sioux songs, 1918, 245; Scriabin, 25), each passing the v1.4.2 dating rules (director, 2026-11-24). v1.4.2's references were already mostly folk and art music (176: 89 Essen folk songs, 48 Polish art-music scores, 22 PDMX, 15 Weimar Jazz Database solos, 2 Joplin). Uses of the reference pool in the frozen v2 protocol: (1) section 15's period classifiers take every reference as a positive, so their results shift; they are secondary with no criterion, and the report adds, as a descriptive sensitivity (sensitivities.classifiers_v142_references), the same classifiers trained on v1.4.2's references alone against the same v2 negatives and scored on the same pools. (2) Judge 1's late anchors (section 14.1) are drawn from references in no V1/V2 set; their pool grows, but anchors belong to no scored set and decide nothing; the report gives the anchors' counts by source. Defined by tags and unaffected: the S6 gate sets V1 (jazz-family, blues, rag, stride, stomp, early_jazz), V2 (rag, blues, stride, stomp, early_jazz) and V-calib (held-out rags); the report checks that none of the 422 carries one of those tags. Judge 1's year MAE is computed on the gate sets' real pieces, not on anchors. Both classifier versions are computed only after build v2 is frozen and pinned (section 2 order and gate: no classifier code reads a v2 record before). No rule changed.
8. **judge1_year_mae_scope** (implementation_note, 2026-11-24): Section 14.3 reports judge 1's year error (MAE of the judged year against the true year) descriptively but does not say over which pieces. Decided by the director on 2026-11-24, before any v2 data or judge run: the MAE uses the real pieces of the validation-gate sets only (V1, V2, V-calib, after the recognised-piece exclusion), never the batch anchors. Changes to the anchor pool (e.g. the 1912-1935 references added in build v2) therefore cannot move it. No rule changed.
9. **s6_v1_jazz_family_tags** (implementation_note, 2026-11-25): Section 14.3's V1 takes every 1912-1935 reference "with a jazz-family, blues, rag, stride, stomp or early_jazz tag" but does not list the jazz-family tags. Read as any tag starting with `jazz`; in build 10 that is only `jazz_solo_transcription` (the transcribed solos, which the text names as part of V1: "composed or transcribed"). Fixed in code (mtjudge.sets, eval bf6b49c) before any judge run (director, 2026-11-25). No rule changed.
10. **s6_v2_small_sets** (limitation, 2026-11-25): S6-auto validation set V2 (section 14.3) on build 10 has 8 held-out main1909 pieces (1895-1909, tagged rag, cakewalk or march) against 17 composed 1912+ references. With so few pieces the bootstrap CI of its AUC is wide, so the pass rule (AUC >= 0.70 with the lower bound > 0.50) has little power: a judge that separates the classes moderately well may fail V2 by chance. A limitation of the frozen design, not a rule change (director, 2026-11-25).
11. **s6_judge2_unrenderable_vcalib** (implementation_note, 2026-11-25): One V-calib neg piece (render key g2-ea32526195e9b851, a calib1890 test bass part in 2/1) opens with eight bars of rests, so at quarter = 100 its first 30 s (section 14.2, kept as frozen) hold no note and it cannot be rendered. Following section 14.1's precedent for excerpts the transposer refuses (skipped and counted), judge 2 scores V-calib on 67 neg against 8 pos pieces; judge 1 keeps all 60 neg pieces (director, 2026-11-25). No rule changed.
12. **s6_judge2_loudness_two_pass** (implementation_note, 2026-11-25): Amendment 3 fixes judge 2's renders at -20 LUFS. The studio's first renders (render code b552b7e) used the panel path's single-pass loudnorm, which does not land short excerpts exactly: main1909 median -19.85 LUFS (range -21.0 to -17.6; 81 of 94 within 1 LU), calib1890 median -19.8 (range -22.0 to -18.6; 58 of 67 within 1 LU), measured by EBU R128. Before any judge-2 score, the director ruled (2026-11-25) that the judge-2 set is re-rendered with a separate render mode: a two-pass linear gain to exactly -20.0 LUFS, the panel path left unchanged. A file whose linear gain would push the true peak above 0 dBFS keeps the gain that reaches the peak cap (no limiter), is marked, and is counted. Re-render (studio render code 3a377ab, loudness mode "linear", BS.1770-4 integrated loudness): 160 of 161 files at -20.000 LUFS (within 0.002), 1 peak-limited (calib1890 g2-3f9e41983e201f48 at -20.107 LUFS, true peak 0.0 dBTP), 0 clipped samples; gains +0.27 to +20.76 dB. Judge 2 was run only on these renders. Implementation change; no rule changed.
13. **s6_judge2_failed_gate** (limitation, 2026-11-25): The audio judge (MAEST) did not separate pre- from post-1910 synthesized piano renders in the validation gate (main1909 V1 AUC 0.488, V2 0.691; calib1890 V-calib 0.530; its jazz-family scores were near zero in every group, group means 0.011-0.023). By section 14.3, S6-auto rests on judge 1 alone (director, 2026-11-25).
14. **s6_judge2_top_labels** (descriptive, 2026-11-25): On the gate renders, judge 2's top Discogs label was mostly Classical---Modern: 65 of 94 main1909 excerpts and 36 of 67 calib1890 excerpts, followed by Classical---Classical and Classical---Impressionist. Descriptive; decides nothing.
15. **text_val_cross_edition_duplicates** (limitation, 2026-11-25): The model lane's pilot-data audit (2026-11-25, CLEAN overall) found that build v2's text_val holds other scans or editions of books that are in text_train, split apart by the id hash. Examples: Hubbard 1908, 99.4% of word 8-grams shared; 2 of 8 val music_prose documents 97-99% duplicated in train; 4 of 86 val general windows verbatim in train. So text-stream val loss and BPB are inflated downward and are reported only with this caveat. No registered decision uses them: checkpoints follow the abc-stream val loss (section 3.1; the trainer's --select-metric auto = abc), the ladder's 1% rule and branch scores use abc val BPB (section 3.3), arm C's NLL floor and the ablation use abc pieces (sections 4.3, 16). The ladder's per-stream BPB (section 3.3, 'every rung is reported') is descriptive. Checked against the frozen text by eval (director, 2026-11-25).
16. **v2_floors_non_omr_fix** (implementation_note, 2026-12-01): Found and fixed before any v2 report result was computed. The report code's coherence floors (mteval.report.coherence_floors) ignored prereg.json coherence.floor_sources_excluded (["omr"]), so a v2 report would have set its floors on every val piece instead of the experiment's non-OMR val pieces (section 8; eval/v2/frozen_numbers.json). Found by reading the code at about 05:50 UTC on 2026-12-01; fixed test-first in eval commit a3690c1 (2026-12-01 05:58:19 UTC): the floors now drop the excluded sources, and report-v2 refuses unless its computed floors equal frozen_numbers.json metric by metric. An implementation fix that makes the code follow the frozen protocol; not a protocol change (director, 2026-12-01).
17. **v2_sensitivity_hooks** (implementation_note, 2026-12-01): The section 16 sensitivities were implemented before any v2 report result was computed, test-first: report-v2 --sensitivity strict_coherence (floors at the non-OMR val 25th percentile, checked against frozen_numbers.json floors_strict_p25), --sensitivity no_omr (OMR records out of the corpus comparator, held-out sets, floor split and real-music pools) and --sensitivity arm_C_phase_one_rule (arm C and its selected null pools re-selected under the unchanged phase-one rule, select_pools.sh RULE=phase_one into sel-v2p1-*), each its own report on the same frozen runs; report-v2-merge puts them under sensitivities, with H4 without proto_blues (the v2 build flags no record proto_blues, so it equals the primary H4, stated) and the split-policy rows copied at their pinned sha256. Eval commit a3690c1 (2026-12-01 05:58:19 UTC). The no-OMR sensitivity also removes OMR records from S6-auto's held-out comparator and validation sets (section 2): eval commit 379af73 (2026-12-01 06:01:08 UTC).
18. **v2_verdict_key** (implementation_note, 2026-12-01): Written before any v2 report result was computed: success[arm].verdict states the section 10.1 verdict in P1 section 10.1's frozen wording with S6 = S6-auto ("the model produced post-1909-like music in the sense pre-registered here" only with all six; "proto-features (<supported hypotheses>)" for any supported hypothesis without all six; "no elevation over its corpus and baselines" otherwise). The phase-one key verdict_without_panel (S1-S5 only, phase one's code strings) is kept unchanged beside it. Eval commit after 609ba51 on 2026-12-01 (see the commit adding this note).
19. **arm_c_p1_overflow_guard** (implementation_note, 2026-12-01; revised 2026-12-02): The arm C descriptor guard was added after the arm_C_phase_one_rule sensitivity's selection sel-v2p1-calib1890-C-s0 failed with OverflowError (a piece whose length overflows a float, at float(piece.end) in mtselect.select.descriptors). With the director's go (2026-12-01), such a piece is excluded like a piece without attacks (eval commit 353bca6, test added), and only that selection was rerun. The guard applies only to the arm-C phase-one-rule sensitivity: every other selection (the 99 other phase-one-rule selections and all v2-rule selections of the confirmatory reports) was computed before the guard existed, and such a piece would have stopped them with the same error. The guard excluded 1 piece: a calib1890 arm C pool piece (training seed 0) that had passed the NLL floor. The rerun's reference set is the same as the other calib1890 selections' (same reference ids sha256, n 15,778).
20. **s6_judge_runs_invalid** (descriptive, 2026-12-01; revised 2026-12-02): Judge-1 runs (section 14.1: an invalid run is repeated and the count reported). 1,720 runs were required (main1909 181 batches x 5 runs, calib1890 163 batches x 5 runs) and all 1,720 ended valid. 12 invalid attempts, on 11 batch-runs, came before a valid repeat, all with reason code MISSING_CODE (one or more excerpt codes absent from the judge output; calib1890 batch_0071 run 3 missed two): main1909 1 (batch_0056 run 5); calib1890 11 (batch_0003 run 1; batch_0062 run 1; batch_0062 run 5, twice; batch_0071 run 3; batch_0073 runs 3 and 5; batch_0091 run 2; batch_0132 run 1; batch_0162 runs 3 and 5). batch_0062's three invalid attempts (run 1 once, run 5 twice) each missed the same excerpt code (QXGL) before a valid repeat; the batch file holds QXGL once, with a non-empty excerpt, among 16 distinct codes, and no defect was found in it. Every repeat used the same batch file, unchanged, and the same invocation.
21. **s6_publication_scope** (descriptive, 2026-12-01; revised 2026-12-02): Publication (owner decision 2026-12-01: judge outputs on generated pieces only; the release rule for v2 generated pieces): the scored sets' keys and judge-1 rows (not the excerpt texts: 2 excerpts, both calib1890, carry a 4-bar copied span against the training split, and 6 carry three or more prose lines, 4 main1909 and 2 calib1890 (9 carry at least one), so all excerpts are held with the sample pools by the director's rule, 2026-12-02) are published only for the groups generated by v2's own trained models (arm:A, arm:B, arm:C, base:ckpt10, base:ckpt30, base:ckpt10_sel, base:ckpt30_sel); the other groups scored in the main1909 and calib1890 S6-auto sets (held-out real pieces, anchors, real_continuation, shuffle_bars, shuffle_pitches, the n-gram baselines, random, and their selections) are not published: their keys and judge rows are left out of every published S6 file, because they are built from corpus pieces (held-out pieces, anchors, real continuations, shuffles) or fitted on the corpus (n-gram models; random baselines take their metres and lengths from it), and the corpus stays private. Two of their codes are named in text: QXGL (a calib1890 base:random excerpt, in the judge-run facts above) and MKNF (a calib1890 base:real_continuation excerpt), which judge 1's free-text recognised field mentions in two published calib1890 rows; no excerpt of any group is published. The score-only control was not scored by S6-auto.
22. **h4_blue_hash_seed** (limitation, 2026-12-02): H4 blue-note rates depend on Python's hash seed for a few pieces (found by the stage-5 cache integrity pass, 2026-12-01/02; the detector is unchanged). What: the H4 blue-note detector (mteval.features.harmony.blues_features) checks whether a b3, b5 or b7 melody note is spelled as a lowered degree against the spelling of the chord's root; when a chord segment spells its root two or more ways (for example F# and Gb), it uses whichever spelling a Python frozenset lists first, and that order follows the per-process string hash seed. So h4_blue3_per100, h4_blue5_per100, h4_blue7_per100 and h4_blue_any_per100 of such a piece can differ between processes; each report used one realisation per run (the same cache in a primary and its sensitivities). How many pieces: main1909 194 of 222,486, calib1890 221 of 221,156, control 5 of 10,000 generated or baseline pieces the reports read, and 2 of 40,243 build split rows (training, validation, test and the post-1911 references), which are one record counted in both experiments' training splits; 23 pieces the scan could not analyse (extraction errors, as in the reports) are not counted. Bounds, from recomputing every affected piece under PYTHONHASHSEED 0-9 and with both spelling orders (every value the reports used is one of these realisations: 0 exceptions; for the 8 pieces that spell a root three or more ways these 12 realisations need not be every possible order); changes are measured from the reported value, and the bounds are conservative: every affected piece of a group's runs or build split counts, divided by the report's population size: one piece's h4_blue_any_per100 moves by at most 20 per 100 melody notes; the H4 secondary means (report.md per-arm secondary metrics; report.json primary[arm].hypotheses.H4.secondary, mean_model and mean_corpus for h4_blue_any_per100, h4_blue3_per100 and h4_blue7_per100) move by at most 0.00124 per 100 notes; in the section 15 features classifier the share above threshold does not move for the model arms (A, B, B0, C) and moves by at most 0.0195 in any group, the largest in the small n-gram baseline groups (n 103 to 284; at most 0.0054 in any other group), and the mean score moves by at most 0.0077 (rescored with each piece's seed-min and seed-max values; the classifier's threshold, AUC, TPR and FPR were fitted once on build features that include these columns for the build pieces counted above and were not refitted; the sequence classifier does not read them; the descriptive classifiers_v142_references sensitivity's features classifier also reads them and is not bounded here); the base-rate means of these columns (eval/results/baserates_v2) move by at most 1.02e-05. No primary or verdict input reads these columns: H4's primary metric is h4_12bar_any (chord roots only), and the blue-note rates are H4 secondary metrics (v2 section 6: P1 section 5's primaries and secondaries, unchanged); S1-S6 and the verdict (v2 section 10.1, P1 section 10.1) read the primaries, trend, coherence, copies and S6-auto. A deterministic tie-break is proposed for the owner as an amendment for stage 6 (eval/v2/proposals/amendment_blue_tiebreak.md), not applied: stage 6 uses the same detector unless it is adopted first. Computed by eval/scripts/blue_tiebreak_scan.py and eval/scripts/blue_tiebreak_bounds.py (outputs kept in the eval lane's git-ignored runs/).
23. **v2_samples_held** (descriptive, 2026-12-02): The generated v2 sample pools (owner ruling, 2026-12-02) and the S6 excerpt texts (director's rule, 2026-12-02, after a mechanical check of the published groups' excerpts; s6_publication_scope) are not published with this report; they follow after launch, once the samples the section 7 copy check disqualified are removed and the samples' text lines are checked for overlap with the text corpus.
24. **s6_judge1_year_mae_and_anchors** (descriptive, 2026-12-02): Judge 1's year error on the gate sets' real pieces (section 14.3, descriptive; from the published gate records eval/results/s6_gate_v2/gate_judge1_<exp>.json): mean absolute error 37.4 years over 111 pieces (main1909) and 33.1 years over 177 pieces (calib1890). Anchors by source (section 14.1; anchors belong to no scored set and decide nothing). main1909 scored sets, 362 early anchors: music21-corpus 84, pl-wnifc humdrum-polish-scores 77, ccarh essen-folksong-collection 75, pdmx 56, mutopia 19, openscore-lieder 17, 13 other sources 34; 362 late anchors: craigsapp densmore-teton-sioux 162, craigsapp creighton-nova-scotia 106, ccarh essen-folksong-collection 61, pl-wnifc humdrum-polish-scores 27, craigsapp scriabin 4, pdmx-ref 2. calib1890 scored sets, 326 early anchors: pl-wnifc humdrum-polish-scores 81, music21-corpus 61, pdmx 60, ccarh essen-folksong-collection 28, openscore-lieder 19, mutopia 17, WolfgangDrescher lassus-tricinium-project 16, 18 other sources 44; 326 late anchors: craigsapp densmore-teton-sioux 157, craigsapp creighton-nova-scotia 85, ccarh essen-folksong-collection 51, pl-wnifc humdrum-polish-scores 27, pdmx-ref 4, craigsapp scriabin 2. The gate batches used 20 + 20 (main1909) and 30 + 30 (calib1890) anchors. Tag check promised by classifier_references_v142: the build's reference file holds 402 records from the three added sources (densmore-teton-sioux 244, creighton-nova-scotia 151, scriabin 7; that fact counts 422, and this report does not explain the 20-record difference) and none carries a V1, V2 or V-calib tag (blues, rag, stride, stomp, early_jazz, or any jazz tag); their only tag is first_pub_unknown (7).
25. **prereg_version_string** (implementation_note, 2026-12-02): The prereg_version string at the top of each report ("... not frozen; the director freezes it ...") is prereg.json's version field as written while drafting; it was not updated at the freeze. The protocol these reports used is identified by hash, not by that string: provenance.protocol shows it verified against main (freeze commit 4f61394, protocol commit cff4acd, prereg, amendments and PREREGISTRATION sha256).
26. **h2_wnbd_outlier** (descriptive, 2026-12-02): main1909 arm A's H2 secondary h2_wnbd has mean 1.563e+19 against the corpus's 1.23 because of one piece: among arm A's 9,993 extracted pieces (all seeds, before the coherence and copy filters) one has h2_wnbd 1.183e+23, and it is in the 7,571-piece analysis population (1.563e+19 x 7,571 = 1.183e+23); over the 9,993 extracted pieces without it the mean is 1.28 (median 1.24). Arms B and B0 have no value above 12. The secondary is descriptive (no test); H2's primary metric is h2_lhl_melody_per_bar, which this piece does not move.

Also in this report, shown in the section they concern: **ops_clf_sequence_restart** (operation, Operations log); **ops_main1909_primary_restart** (operation, Operations log); **ops_report_workers** (operation, Operations log); **ops_cache_integrity_pass** (operation, Operations log).

## 3. Replication

Not present in this report (main1909 arm A H3 only).

## 4. Success checklist

Not present in this report.

## 5. Hypotheses H1-H6 per arm

Model minus comparison, one-sided permutation p (Holm across H1-H6 within each comparison), clustered bootstrap 95% CI of the difference, Cliff's delta. A hypothesis is supported only if both comparisons have Holm p < 0.05 and a CI above 0.

### Arm A_scores_only (descriptive; n = 7986; reference: training corpus; baseline pool: none)

| H | name | primary metric | model | corpus | diff | 95% CI | Cliff's d | p | p Holm | best baseline | baseline | diff | 95% CI | p Holm | supported |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | notated swing (long-short split beats) | `h1_long_short_share` | 0.0714 | 0.0896 | -0.0182 | [-0.0242, -0.0123] | +0.015 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H2 | syncopation beyond the corpus | `h2_lhl_melody_per_bar` | 0.575 | 0.545 | +0.0299 | [-0.0793, +0.208] | +0.0385 | 0.240 | 0.961 | - | - | - | - | - | **no** |
| H3 | extended and jazz-type harmony | `h3_extended_beat_share` | 0.0315 | 0.0172 | +0.0142 | [+0.00995, +0.0181] | +0.208 | <0.001 | <0.001 | - | - | - | - | - | **no** |
| H4 | blues | `h4_12bar_any` | 0 | 0.000352 | -0.000352 | [-0.000645, -0.000117] | -0.000352 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H5 | song form, riff, call-and-response | `h5_form_any` | 0.0422 | 0.0583 | -0.0161 | [-0.0218, -0.00999] | -0.0161 | 1.000 | 1.000 | - | - | - | - | - | **no** |
| H6 | coherent modernism | `h6_coherent_tonal_ambiguity` | 0.196 | 0.187 | +0.00921 | [+0.00482, +0.0144] | +0.101 | <0.001 | <0.001 | - | - | - | - | - | **no** |

<details><summary>Secondary metrics (descriptive, no test)</summary>

| H | metric | model mean | corpus mean |
|---|---|---|---|
| H1 | `h1_triplet_ls_share` | 0.0126 | 0.0114 |
| H1 | `h1_piece_long_short_majority` | 0.0228 | 0.0406 |
| H1 | `h1_dotted_ls_share` | 0.0583 | 0.0779 |
| H2 | `h2_lhl_per_bar` | 0.45 | 0.473 |
| H2 | `h2_wnbd` | 1.15 | 1.23 |
| H2 | `h2_vdh_tied_share` | 0.379 | 0.37 |
| H2 | `h2_vdh_tied_per_bar` | 0.00821 | 0.00876 |
| H2 | `h2_beat_crossing_sync_per100` | 2.2 | 2.71 |
| H3 | `h3_tonic_seventh_end_share` | 0.0327 | 0.0119 |
| H3 | `h3_tonic_added6_end_share` | 0.00514 | 0.00345 |
| H3 | `h3_unresolved_dom7_share` | 0.224 | 0.144 |
| H3 | `h3_dom_chain_max` | 0.785 | 0.664 |
| H3 | `h3_iiV_per100` | 0.661 | 0.707 |
| H3 | `h3_iiVI_per100` | 0.279 | 0.417 |
| H3 | `h3_tritone_sub_per100` | 0.000638 | 0.000533 |
| H3 | `h3_planing_per100` | 0.0149 | 0.0164 |
| H3 | `h3_five_pc_sonority_share` | 0.0853 | 0.0545 |
| H4 | `h4_12bar_dom7_count` | 0 | 0 |
| H4 | `h4_blue_any_per100` | 0.255 | 0.115 |
| H4 | `h4_blue3_per100` | 0.0287 | 0.0107 |
| H4 | `h4_blue7_per100` | 0.22 | 0.103 |
| H4 | `h4_minor_pent_window_share` | 0.000864 | 0.00072 |
| H5 | `h5_aaba_bridge_count` | 0.000125 | 0.00428 |
| H5 | `h5_riff_bar_share` | 0.00395 | 0.00195 |
| H5 | `h5_call_response_bar_share` | 0.00455 | 0.0124 |
| H6 | `h6_wholetone_bar_share` | 0.00621 | 0.00623 |
| H6 | `h6_octatonic_bar_share` | 0.0375 | 0.0405 |
| H6 | `h6_quartal_slice_share` | 0.00108 | 0.000614 |
| H6 | `h6_twelve_tone_rows` | 0.000125 | 0.000879 |
| H6 | `h6_irregular_meter_bar_share` | 1.51e-05 | 0.000229 |
| H6 | `h6_pc_entropy` | 2.84 | 2.77 |
| H6 | `h6_polytonal_window_share` | 0.0276 | 0.0122 |

</details>

### Per training seed (descriptive)

Rule: descriptive breakdown of the pooled analysis by training seed (the outer cluster, section 4): per arm and train_seed, the analysed n, the coherent share of non-copy samples, and the mean of each hypothesis' primary metric; no test, no criterion uses it. The tests above pool the seeds, with training seed as the outer bootstrap cluster; this table shows how far the seeds agree.

| arm | train_seed | n analysed | coherent share | H1 mean | H2 mean | H3 mean | H4 mean | H5 mean | H6 mean |
|---|---|---|---|---|---|---|---|---|---|
| A_scores_only | 0 | 1545 | 79.0% | 0.0721 | 0.587 | 0.0363 | 0 | 0.0414 | 0.191 |
| A_scores_only | 1 | 1588 | 81.1% | 0.08 | 0.81 | 0.0283 | 0 | 0.0397 | 0.197 |
| A_scores_only | 2 | 1620 | 83.5% | 0.0724 | 0.541 | 0.0349 | 0 | 0.0432 | 0.192 |
| A_scores_only | 3 | 1607 | 82.0% | 0.0667 | 0.476 | 0.0242 | 0 | 0.0423 | 0.205 |
| A_scores_only | 4 | 1626 | 83.0% | 0.066 | 0.463 | 0.0338 | 0 | 0.0443 | 0.195 |
| corpus | - | - | - | 0.0896 | 0.545 | 0.0172 | 0.000352 | 0.0583 | 0.187 |

## 6. Coherence floors and population filters

Rule: percentile 10 of the val split; sources excluded from the floors: `omr`.

| floor | value |
|---|---|
| `coh_bar_validity` | 0.875 |
| `coh_groove_consistency` | 0.899 |

Piece length cap: 100000 quarter notes as scored; 0 piece(s) over it (extraction error, excluded like a parse failure).

## 7. Co-occurrence and coherence

Co-occurrence: share of pieces with at least 3 of H1-H5 above the corpus's 95th percentile in the same piece (criterion S2: one-sided permutation p against held-out real pieces and each baseline).

| arm | group | share | p (model greater) |
|---|---|---|---|
| A_scores_only | model | 0.0% | - |
| A_scores_only | held-out real pieces | 0.0% | 1.000 |
| A_scores_only | held-out real pieces, copy-free (n = 966) | 0.0% | 1.000 |

Coherence: share of pieces passing both coherence floors (10th percentile of the val split). S3 compares each arm with the best baseline in its own pool (section 8): generators only for A and E; for B the pool includes `real_continuation` (real music).

Floors: `coh_bar_validity` >= 0.875, `coh_groove_consistency` >= 0.899.

| arm | group | coherence-ok share |
|---|---|---|
| A_scores_only | model | 81.7% |
| A_scores_only | held-out real pieces | 85.6% |

## 8. Copying and originality

Copy detector: longest span matching a training piece (8-grams of interval and inter-onset tokens); a sample with >= 4 copied bars is disqualified and excluded from every test (section 6). The detector is not note-length invariant, so the held-out rate is a lower bound.

| group | n | disqualified | median copied bars | max copied bars |
|---|---|---|---|---|
| model:A_scores_only | 10000 | 2.3% | 1.12 | 16 |

Analysis population (coherent): pieces left after copy exclusion and the coherence floor.

| group | n analysed |
|---|---|
| corpus | 17064 |
| model:A_scores_only | 7986 |

Originality (Yin et al. 2022): per window (8 or 16 beats, 50% overlap), 1 minus the best cardinality score against the 20 training pieces sharing the most 8-grams with the sample; per-piece mean, then the group mean with a 95% bootstrap CI. S4: the arm's 16-beat mean is not below the lower end of the held-out CI.

| group | 8-beat mean [CI] | n | 16-beat mean [CI] | n |
|---|---|---|---|---|
| heldout_pre1910 (baseline) | 0.599 [+0.567, +0.632] | 200 | 0.675 [+0.647, +0.703] | 200 |
| heldout_pre1910 copy-free (baseline) | 0.633 [+0.6, +0.668] | 200 | 0.707 [+0.68, +0.735] | 200 |
| model:A_scores_only | 0.64 [+0.616, +0.665] | 200 | 0.725 [+0.706, +0.745] | 200 |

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
| A_scores_only | 0.0% | 1.000 | 966 | 0.0% | 1.000 |

## 9. Trend extrapolation

Fit population: named_composer (10770 of 17064 training pieces). An arm lands beyond the endpoint when its CI lower bound exceeds the upper 95% bound of the corpus fit's prediction at the window end and the slope is positive (criterion S5).

| metric | slope / decade | endpoint | endpoint hi95 | n fit | years | all-pieces slope (descr.) |
|---|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | +0.00116 | 0.048 | 0.0489 | 8621 | 1600-1909 | -0.000176 |
| `tr_nk_nondiatonic_freq` | +0.000485 | 0.0315 | 0.0326 | 8621 | 1600-1909 | -0.000324 |
| `h2_vdh_tied_share` | +0.147 | 0.622 | 0.794 | 70 | 1895-1909 | +0.2 |

| metric | arm | mean [95% CI] | n | equivalent year | beyond endpoint |
|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | A_scores_only | 0.0264 [+0.0259, +0.027] | 7979 | 1723 | **no** |
| `tr_nk_nondiatonic_freq` | A_scores_only | 0.0228 [+0.0222, +0.0235] | 7979 | 1730 | **no** |
| `h2_vdh_tied_share` | A_scores_only | 0.383 [+0.36, +0.405] | 1289 | 1893 | **no** |

Equivalent year: the year at which the corpus fit reaches the arm's mean (descriptive; far outside the data it is an extrapolation of a straight line, not a date).

## 10. Period classifiers (evaluation only, descriptive; section 15)

Trained on `reference_post1911` (positive) against the main1909 training split; threshold at a 5% out-of-fold false-positive rate on real pre-1910 pieces. They also flag many training rags, so "above threshold" means "like 1912-1935 popular music, ragtime included": a 1912-1935 period classifier on the available references, never a jazz detector, with no success criterion.

**clf_features.joblib** (features; threshold 0.794; validation metrics n_pos 578, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.536, oof_auc 0.888, heldout_pre1910_fpr 0.0461, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A_scores_only | 4.9% | 0.232 |
| heldout_pre1910 | 3.8% | 0.217 |

**clf_sequence.joblib** (sequence; threshold 0.0911; validation metrics n_pos 578, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.77, oof_auc 0.929, heldout_pre1910_fpr 0.0612, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A_scores_only | 5.6% | 0.0268 |
| heldout_pre1910 | 4.5% | 0.0233 |

## 11. S6-auto (automated listening panel, section 14)

Not scored by S6-auto: the panel scored the main1909 and calib1890 sets only; the S6 report facts listed above concern those reports.

## 12. Sensitivities (exploratory, protocol section 16)

### `classifiers_v142_references` (descriptive)

Section 15 classifiers retrained with v1.4.2's eval_only references alone as positives (the phase-one pool, 176 records), against the same v2 negatives, scored on the same pools. The primary classifiers use every v2 reference (section 2: works dated 1912-1935 only).

Trained on `reference_post1911` (positive) against the main1909 training split; threshold at a 5% out-of-fold false-positive rate on real pre-1910 pieces. They also flag many training rags, so "above threshold" means "like 1912-1935 popular music, ragtime included": a 1912-1935 period classifier on the available references, never a jazz detector, with no success criterion.

**clf_features_v142refs.joblib** (features; threshold 0.832; validation metrics n_pos 176, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.233, oof_auc 0.773, heldout_pre1910_fpr 0.0612, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A_scores_only | 7.2% | 0.314 |
| heldout_pre1910 | 3.9% | 0.262 |

**clf_sequence_v142refs.joblib** (sequence; threshold 0.0369; validation metrics n_pos 176, n_neg 20000, folds 5, oof_fpr 0.05, oof_tpr 0.42, oof_auc 0.806, heldout_pre1910_fpr 0.0644, heldout_pre1910_n 932)

| group | share above threshold | mean score |
|---|---|---|
| model:A_scores_only | 4.8% | 0.0116 |
| heldout_pre1910 | 5.5% | 0.0139 |

### `strict_coherence` (exploratory)

n analysed: arm A_scores_only 5286.

Analysis population: corpus 12404, model:A_scores_only 5286.

Floors: `coh_bar_validity` >= 0.975, `coh_groove_consistency` >= 0.925.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A_scores_only | H1 | `h1_long_short_share` | -0.0172 | [-0.0226, -0.0114] | 1.000 | - | - | **no** |
| A_scores_only | H2 | `h2_lhl_melody_per_bar` | -0.00239 | [-0.138, +0.263] | 1.000 | - | - | **no** |
| A_scores_only | H3 | `h3_extended_beat_share` | +0.0108 | [+0.00711, +0.0144] | <0.001 | - | - | **no** |
| A_scores_only | H4 | `h4_12bar_any` | -0.000242 | [-0.000564, 0] | 1.000 | - | - | **no** |
| A_scores_only | H5 | `h5_form_any` | -0.0129 | [-0.0202, -0.00534] | 1.000 | - | - | **no** |
| A_scores_only | H6 | `h6_coherent_tonal_ambiguity` | +0.0079 | [+0.00222, +0.0136] | <0.001 | - | - | **no** |

### `no_omr` (exploratory)

n analysed: arm A_scores_only 7986.

Analysis population: corpus 17062, model:A_scores_only 7986.

Floors: `coh_bar_validity` >= 0.875, `coh_groove_consistency` >= 0.899.

Population filters: sources excluded `omr`; removed corpus 5, heldout 1, floor 3.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A_scores_only | H1 | `h1_long_short_share` | -0.0182 | [-0.0241, -0.012] | 1.000 | - | - | **no** |
| A_scores_only | H2 | `h2_lhl_melody_per_bar` | +0.0298 | [-0.078, +0.229] | 0.977 | - | - | **no** |
| A_scores_only | H3 | `h3_extended_beat_share` | +0.0143 | [+0.01, +0.018] | <0.001 | - | - | **no** |
| A_scores_only | H4 | `h4_12bar_any` | -0.000352 | [-0.000645, -0.000117] | 1.000 | - | - | **no** |
| A_scores_only | H5 | `h5_form_any` | -0.0161 | [-0.0217, -0.0102] | 1.000 | - | - | **no** |
| A_scores_only | H6 | `h6_coherent_tonal_ambiguity` | +0.00921 | [+0.0049, +0.0142] | <0.001 | - | - | **no** |

### `h4_without_proto_blues` (exploratory)

The v2 build flags no record proto_blues (section 2 title rule), so H4 without them is identical to the primary H4, copied here.

Records excluded: 0.

| arm | H | metric | diff vs corpus | 95% CI | p Holm | best baseline | p Holm | supported |
|---|---|---|---|---|---|---|---|---|
| A_scores_only | H4 | `h4_12bar_any` | -0.000352 | [-0.000645, -0.000117] | 1.000 | - | - | **no** |

### `split_policies` (counts only)

Source: build/v2/audit_logs/scores_v2.json log.split (policy:<name>:* counters), manifest sha256 9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b (sha256 `43c088f64a04990713424fca84b65e49b70e28982b198ace1096051560287527`).

| policy | new_train | new_val | new_test | new_excluded | cross_split_new_new_links | cross_split_new_v142_links | new_train_linked_to_v142_heldout | build_policy_name | new_heldout_linked_to_v142_train |
|---|---|---|---|---|---|---|---|---|---|
| primary | 5275 | 241 | 280 | 564 | 0 | 0 | 0 | amendment5 | 0 |
| c_as_heldout | 5275 | 254 | 831 | 0 | 0 | 816 | 0 | new-components | 815 |
| A_component_heldout | 4520 | 246 | 1594 | 0 | 0 | 19453 | 0 | component-heldout | 19447 |
| B_direct_heldout | 5821 | 247 | 292 | 0 | 103 | 9 | 0 | direct-heldout | 9 |
| C_seeded | 5841 | 241 | 278 | 0 | 0 | 39 | 31 | seeded | 8 |

## 13. Ladder and the chosen recipe (protocol section 3.3)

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

## 14. Changes from phase one (protocol section 17)

| phase-one observation | v2 consequence |
|---|---|
| 30M parameters, 788 steps, ~206M tokens per run; every best checkpoint was the last step | Budgets chosen by branched cooldowns and the 1% rule (3.3) |
| The size ladder picked 30M because 100M and 250M got the same 206M tokens | Each size gets its own best budget; ladder to 250M, 500M if 250M wins |
| Coherence-ok share A 12.8%, B 32.8%, C 29.4% vs 84.7% for held-out (main1909 report, section 4) | Pilot coherence gate (50%) with one pre-declared remedy (3.5) |
| 3 training seeds: a hierarchical bootstrap over 3 clusters has few distinct resamples; H3 seed means 0.186 / 0.082 / 0.099 | 5 training seeds; 5 baseline seeds |
| Arm A's supported H3 looked noise-driven | Declared replication target (0.3); strict-coherence sensitivity (8) |
| Corpus thin on the arm B ingredient categories (v1.1: rag 29, cakewalk 2, habanera 1, danza 2, minstrel_song 18; seeing it as a problem is researcher hindsight) | Genre-blind sampling frame, OMR of 1,000 scans (2), so that this motivation does not choose the contents |
| Arm C selections skewed to many-staff pieces (11-31 voices), seen on the studio's rendered selected pools (staff counts, no detector table), after phase one's arm C H1-H6 results were reported (2026-11-22/23) | Coherence floor and voice bound before novelty; the new rule reads no feature; phase-one rule kept as a sensitivity (4.3); S3 for C on unselected pools |
| Period classifier weak (AUC 0.77; main1909 report: the feature classifier puts 95.7% of uniform-random noise above threshold, the sequence classifier 69.5%) | More 1912-1935 references; still secondary (15) |
| Analysis bugs fixed mid-run: piece-length cap; (run, id) matching; per-experiment inputs; best baseline and S3 from the arm's own pool | Written into this protocol (6, 9, 10) with tests before the freeze |
| Phase two never run; S6 panel never run | Arm E confirmatory with its own calibration (12) |
| S6 panel never run; the owner does not want a human panel (2026-11-23) | S6-auto: two automated judges with a validation gate on real pieces (14); phase one's S6 reported "not run (owner decision)" |
| Coherence and copy code lived next to the detectors | Detector-free module with import guards (4.1) |
| Phase one measured arm C's S3 on the selected pool | Arm C's S3 compares the unselected 10,000 pools with the unselected null pools, because the new filter makes kept pools coherent by construction (4.3) |
| No order between data decisions and detector reads was written down | The v2 manifest is frozen before any detector reads a v2 record (2) |

## 15. Phase one beside v2

Phase one S6: not run (owner decision, 2026-11-23).

Phase one verdicts: not present.

## 16. Notes and limitations

No notes from the run.

## 17. Operations log

Operational events while the reports were computed (eval/v2/report_facts.json, kind `operation`). None changes a rule, an input or a result.

1. **ops_clf_sequence_restart** (operation, 2026-12-01): 09:47 UTC: the sequence classifier fits (clf_sequence and clf_sequence_v142refs) were stopped and restarted (director go) because of thread oversubscription: a 32-thread OpenBLAS pool inside a 2-core job. The stopped processes had written no output. The only changes: thread caps (OPENBLAS_NUM_THREADS, OMP_NUM_THREADS and MKL_NUM_THREADS = 2) and progress prints to stderr (eval commit e7f72b2, prints only). Same code path, data, seed and hyperparameters.
2. **ops_main1909_primary_restart** (operation, 2026-12-01; revised 2026-12-02): 14:32:40 UTC: the first run of the main1909 confirmatory report stopped with an error while reading a per-run feature cache that was not a parquet file. Cause, an eval bug in an operational cache pre-warm (it runs the report's own feature and copy functions ahead of the report and writes the same cache files): its temporary file name did not keep the .parquet extension, so the writer chose JSON lines, and the rename gave the file a .parquet name. Such a file cannot be read silently (reading it raises an error), and no report run finished with one. Containment: the pre-warm was stopped; all 217 non-parquet cache files (each written by the pre-warm between 13:27 and 14:32 UTC) were moved out of the cache; the temporary name was fixed to keep the extension and checked (valid parquet, DataFrame equal to the report's own cache for the same run); the main1909 report was rerun from the start at 14:34:30 UTC (finished 21:34:44 UTC). No input, rule or report code changed. The quarantined files (222 files: the 217 cache files, 4 pre-warm logs and the crash log) are kept until this report is final and then deleted (director's instruction).
3. **ops_report_workers** (operation, 2026-12-01; revised 2026-12-02): The confirmatory reports ran with 2 worker processes and the sensitivity reports with 2, 4 or 6 (2 and 4 were tested for identity; two calib1890 sensitivities ran at 6), to fit the evening's core budget. Before the sensitivities were started at the higher counts, report.json was shown to be bit-identical across worker counts on the control report (4 and 2 workers gave the same sha256 061dfc7ded84656a31f926788907148734fedb22277703b481818c59bbf67319, which is also the sha256 of the control's primary report; the 2-worker run finished at 17:55:12 UTC, before the first sensitivity started at 4 workers at 17:57:01 UTC). Both runs read the same per-run feature and copy caches, so this shows, on the control report, that the report stage is worker-invariant; feature extraction itself is not bit-reproducible across processes for the H4 blue-note columns (h4_blue_hash_seed).
4. **ops_cache_integrity_pass** (operation, 2026-12-01; revised 2026-12-02): 23:06-23:23 UTC, director's ask after the confirmatory reports ended: every parquet file in the per-run report cache (1,057 files, a superset of those the reports read) starts and ends with PAR1 and reads whole; no temporary leftovers. 184 runs had cache files written by the fixed pre-warm (362 files, identified by file time inside each pre-warm log line's compute window). A seeded sample (random.Random(20261201)) of 5 such runs per experiment (15 runs) was recomputed with the report's own run_features and run_copies into a scratch cache: all 15 copy tables are equal to the cached ones (DataFrame.equals); 10 of 15 feature tables are equal, and the other 5 differ only in the H4 blue-note columns, for 1-3 pieces each, so the scripted check, which requires every recomputed table to be equal, returned FAIL. That is the detector's hash-seed behaviour (h4_blue_hash_seed), not a pre-warm fault: the same kind of difference appears in a feature file the calib1890 report wrote itself, and recomputing those pieces under fixed hash seeds reproduces both values. The quarantined files are handled as ops_main1909_primary_restart states.

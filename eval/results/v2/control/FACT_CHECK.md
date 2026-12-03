# Fact-check record: v2 stage-5 final report, control

Independent checks by a fact-checking agent with read-only file tools, before publication (2026-12-01/02). Each round checked the published files as they stood; the eval lane corrected the reports between rounds (eval commits listed in each round). Rounds 3 and 4 cover all three reports.

> Published as written by the checker, with one change: where a search-term list spelled out an infrastructure, machine-user, company or other-project name, the term is replaced by `[term withheld]` (publication rule: public text never names them). Nothing else is edited.

---

## Round 1

### Fact-check: v2 stage-5 final report, score-only control (`eval/results/v2/control/`)

Checked on 2026-12-02 with read-only file access. I compared every number against its source and recomputed no hashes: each sha256 was compared with `runs/factcheck/EVIDENCE.md`. Sources used: `runs/factcheck/EVIDENCE.md` (E1-E4, E8-E10), `eval/v2/report_facts.json`, `eval/src/mteval/features/harmony.py`, `eval/src/mteval/theory.py`, `eval/src/mteval/report_v2.py`, `eval/src/mteval/render_v2.py`, `eval/scripts/publish_v2.py`, `eval/v2/prereg.json`, `eval/v2/PREREGISTRATION.md` and `runs/report-v2-control/merged/report.md`.

Verdict: every number in report.md matches report.json. Every hash in the README matches EVIDENCE E1. The report facts that concern the control match the evidence and the code. The problems are in completeness and wording, not in the numbers. The two sensitivity sections carry no H1-H6 results for the control. Two report facts are in report.json but not in report.md. Several sentences call the control "confirmatory", and it is not.

## A. Numbers in report.md against report.json

### A1. Hypotheses H1-H6 (arm A_scores_only; n = 7986; corpus n = 17064; no baseline)

| H | cells checked (model, corpus, diff, CI, Cliff's d, p, p Holm, supported) | report.json | verdict |
|---|---|---|---|
| H1 | 0.0714, 0.0896, -0.0182, [-0.0242, -0.0123], +0.015, 1.000, 1.000, no | 0.07140, 0.08959, -0.01819, [-0.02424, -0.01228], 0.01497, 1.0, 1.0, false | CONFIRMED |
| H2 | 0.575, 0.545, +0.0299, [-0.0793, +0.208], +0.0385, 0.240, 0.961, no | 0.57451, 0.54463, 0.02988, [-0.07930, 0.20815], 0.03854, 0.24018, 0.96070, false | CONFIRMED |
| H3 | 0.0315, 0.0172, +0.0142, [+0.00995, +0.0181], +0.208, <0.001, <0.001, no | 0.03148, 0.01723, 0.01425, [0.009949, 0.018089], 0.20830, 9.999e-05, 0.00060, false | CONFIRMED |
| H4 | 0, 0.000352, -0.000352, [-0.000645, -0.000117], -0.000352, 1.000, 1.000, no | 0.0, 0.00035162, -0.00035162, [-0.00064463, -0.00011721], -0.00035162, 1.0, 1.0, false | CONFIRMED |
| H5 | 0.0422, 0.0583, -0.0161, [-0.0218, -0.00999], -0.0161, 1.000, 1.000, no | 0.04220, 0.05831, -0.01611, [-0.02185, -0.009992], -0.01611, 1.0, 1.0, false | CONFIRMED |
| H6 | 0.196, 0.187, +0.00921, [+0.00482, +0.0144], +0.101, <0.001, <0.001, no | 0.19619, 0.18698, 0.009209, [0.004822, 0.014432], 0.10117, 9.999e-05, 0.00060, false | CONFIRMED |
| all | baseline columns "-" | `vs_best_baseline: null`, `baseline_pool: []` | CONFIRMED |

### A2. Secondary metrics (31 rows) and the per-seed table

| item | verdict | note |
|---|---|---|
| 31 secondary rows (H1 3, H2 5, H3 9, H4 5, H5 3, H6 7), model and corpus means | CONFIRMED | Every cell is the JSON value at 3 significant figures, e.g. h4_blue_any_per100 0.25527/0.11479, h6_irregular_meter_bar_share 1.509e-05/0.000229 |
| Per-seed n: 1545, 1588, 1620, 1607, 1626 (sum 7986) | CONFIRMED | Matches `per_seed.arms.A_scores_only[*].n` |
| Coherent share: 79.0%, 81.1%, 83.5%, 82.0%, 83.0% | CONFIRMED | 0.79028, 0.81145, 0.83548, 0.82032, 0.83002 |
| H1-H6 means for seeds 0-4 and the corpus row | CONFIRMED | Every cell matches, e.g. seed 1 H2 0.81029 shown as 0.81; corpus row equals `per_seed.corpus_means` |

### A3. Floors, co-occurrence, coherence

| claim | report.json | verdict |
|---|---|---|
| Floors: percentile 10, `omr` excluded, coh_bar_validity 0.875, coh_groove_consistency 0.899 | 10, ["omr"], 0.875, 0.898719 | CONFIRMED |
| Length cap 100000, 0 pieces over it | `cap_quarters` 100000, `rows` [] | CONFIRMED |
| Co-occurrence: model 0.0%; held-out 0.0%, p 1.000; copy-free (n 966) 0.0%, p 1.000 | 0.0; 0.0, 1.0; n 966, 0.0, 1.0 | CONFIRMED |
| Coherence-ok: model 81.7%, held-out 85.6% | 0.81748, 0.85573 | CONFIRMED |

### A4. Copying and originality

| claim | report.json | verdict |
|---|---|---|
| model:A_scores_only n 10000, disqualified 2.3%, median 1.12, max 16 | 10000, 0.0231, 1.125, 16.0 | CONFIRMED. 1.125 prints as 1.12 because the formatter rounds half to even. |
| Analysis population: corpus 17064, model 7986 | same | CONFIRMED |
| Held-out 8-beat 0.599 [0.567, 0.632] n 200; 16-beat 0.675 [0.647, 0.703] n 200 | 0.59877 [0.56742, 0.63158]; 0.67461 [0.64669, 0.70347] | CONFIRMED |
| Held-out copy-free 8-beat 0.633 [0.6, 0.668]; 16-beat 0.707 [0.68, 0.735] | 0.63339 [0.60016, 0.66785]; 0.70730 [0.67968, 0.73519] | CONFIRMED |
| Model 8-beat 0.64 [0.616, 0.665]; 16-beat 0.725 [0.706, 0.745] | 0.64032 [0.61587, 0.66485]; 0.72536 [0.70640, 0.74470] | CONFIRMED |
| Copy-free list: sha256 c33ca8f5…, 966 pieces | `heldout_copy_free.sha256`, `n_copy_free` 966 | CONFIRMED |

### A5. Trend (also checked)

| claim | verdict |
|---|---|
| Fit population named_composer, 10770 of 17064 | CONFIRMED |
| tritone: +0.00116, 0.048, 0.0489, n 8621, 1600-1909, all-pieces -0.000176; arm 0.0264 [0.0259, 0.027], n 7979, year 1723, no | CONFIRMED |
| nondiatonic: +0.000485, 0.0315, 0.0326, n 8621, all-pieces -0.000324; arm 0.0228 [0.0222, 0.0235], n 7979, year 1730, no | CONFIRMED (1729.51 rounds to 1730) |
| h2_vdh_tied_share: +0.147, 0.622, 0.794, n 70, 1895-1909, all-pieces +0.2; arm 0.383 [0.36, 0.405], n 1289, year 1893, no | CONFIRMED |

### A6. Classifiers (section 9)

| classifier | claim | report.json | verdict |
|---|---|---|---|
| clf_features | thr 0.794; n_pos 578, n_neg 20000, folds 5, fpr 0.05, tpr 0.536, auc 0.888, held-out fpr 0.0461, n 932; model 4.9% / 0.232; held-out 3.8% / 0.217 | 0.79393; 578, 20000, 5, 0.05, 0.53633, 0.88763, 0.046137, 932; 0.049336/0.23196; 0.037872/0.21657 | CONFIRMED |
| clf_sequence | thr 0.0911; tpr 0.77, auc 0.929, held-out fpr 0.0612; model 5.6% / 0.0268; held-out 4.5% / 0.0233 | 0.091088; 0.76990, 0.92860, 0.061159; 0.056098/0.026789; 0.045086/0.023310 | CONFIRMED |

### A7. Sensitivities (section 11)

| entry | claim | report.json | verdict |
|---|---|---|---|
| classifiers_v142_references, features | thr 0.832; n_pos 176; tpr 0.233; auc 0.773; held-out fpr 0.0612; model 7.2% / 0.314; held-out 3.9% / 0.262 | 0.83213; 176; 0.23295; 0.77315; 0.061159; 0.072001/0.31421; 0.038774/0.26158 | CONFIRMED |
| classifiers_v142_references, sequence | thr 0.0369; tpr 0.42; auc 0.806; held-out fpr 0.0644; model 4.8% / 0.0116; held-out 5.5% / 0.0139 | 0.036873; 0.42045; 0.80571; 0.064378; 0.047708/0.011593; 0.055005/0.013925 | CONFIRMED |
| strict_coherence | floors 0.975, 0.925 | 0.97473, 0.92535 | CONFIRMED (numbers). See C1: no H1-H6 results. |
| no_omr | floors 0.875, 0.899; omr excluded; removed corpus 5, heldout 1, floor 3 | same | CONFIRMED (numbers). See C1. |
| h4_without_proto_blues | records excluded 0 | `n_excluded` 0, `hypotheses` {} | Numbers CONFIRMED; the text is WRONG for the control (C2) |
| split_policies | 5 rows × 9 columns; source sha256 43c088f6…; manifest sha256 9d5b5100… | all 45 cells match `rows` | CONFIRMED |

## B. Report facts that concern the control, against the evidence and the code

| fact / claim | evidence | verdict | note |
|---|---|---|---|
| ops_report_workers: the 4-worker and 2-worker runs gave sha256 061dfc7d…9bbf67319, which is also the control report's sha256 | E3 idtest-w4 = idtest-w2 = 061dfc7d…; E1 `runs/report-v2-control/report.json` = 061dfc7d… | CONFIRMED | The hash is right. The wording "the confirmatory control report" is wrong: `primary.A_scores_only.confirmatory` is false, and prereg section 16 lists the control as descriptive. A full stop is missing before "Both runs read". |
| ops_report_workers: primaries ran with 2 workers; sensitivities with 2, 4 or 6 | E2: "primaries WORKERS=2"; sensitivity launches at 4, 4, 4, 6, 6, 2, 2 cores (workers = cores) | CONFIRMED | Control sensitivities: 2 cores each (E2) |
| ops_report_workers: the test ran "before the sensitivities were started at the higher counts" | E3 has no timestamps | UNVERIFIABLE | No time for the identity test in the evidence pack |
| ops_cache_integrity_pass: 1,057 parquet files, 0 invalid, no temporary leftovers; 184 runs, 362 files; 5 runs per experiment (15) | E8: "parquet files 1057, invalid 0, temp leftovers 0"; {'calib1890': 100, 'control': 5, 'main1909': 79} files 362 | CONFIRMED | For the control, the sample of 5 is the whole population (5 pre-warm-written runs) |
| Integrity pass: all 15 copy tables equal; 10 of 15 feature tables equal | E8: copies true ×15; features false for calib1890 ×3 and control s1, s4 | CONFIRMED | Control: s0, s2, s3 equal; s1, s4 differ (2 of 5) |
| Integrity pass: the 5 differences are "only in the H4 blue-note columns, for 1-3 pieces each" | E8 logs only true/false per table | UNVERIFIABLE from E8; consistent for the control | The two differing control runs are exactly the two with hash-sensitive pieces in E9 (s1: 3, s4: 2); the three equal runs have none |
| Integrity pass: the same kind of difference appears in a feature file the calib1890 report wrote itself | E8: base-v2-calib1890-ngram4p-s3, pre-warm wrote only copies, features false | CONFIRMED | |
| Integrity pass: quarantined files deleted | E7 shows the quarantine (222 files, 217 cache names); no deletion record | UNVERIFIABLE | |
| h4_blue_hash_seed: control 5 of 10,000 | E9: pools-v2-control-100m-s1-armA 3, s4-armA 2; 5 runs × 2000 | CONFIRMED | Totals add up: 194 + 221 + 5 + 2 = 422 and 222,486 + 221,156 + 10,000 + 40,243 = 493,885 = E9 total |
| h4_blue_hash_seed: 2 of 40,243 build pieces | E10: build-main1909-train affected 1, build-calib1890-train affected 1 | CONFIRMED | |
| h4_blue_hash_seed: one piece moves by at most 20 per 100; 0 exceptions | E10: "max per-piece \|change\| … 20.0"; "cached_not_among_realisations 0" | CONFIRMED | |
| h4_blue_hash_seed: H4 secondary means move by at most 0.0012 | E10: "max secondary \|change\| 0.0012389716" | WRONG (minor) | The bound is 0.00124. Control's own largest move: model blue_any 0.255267 in [0.255194, 0.255534], about 0.00027 |
| h4_blue_hash_seed: features classifier share does not move for the model arms | E10: control model:A_scores_only share 0.04934 [0.04934, 0.04934]; mean_p 0.23196 [0.23196, 0.23197] | CONFIRMED (control) | |
| h4_blue_hash_seed: at most 0.0194 in any group, largest in n-gram groups "(n 119 to 270)"; at most 0.0054 elsewhere; mean score at most 0.0077 | E10 classifier rows | 0.0054 and 0.0077 CONFIRMED; 0.0194 and the n range WRONG (minor, not control) | Largest share move: calib1890-strict_coherence ngram3, 0.57282 against lo 0.5534 = 0.01942. The n-gram groups that move above 0.0054 include n 103 (main1909-strict ngram3p, 0.0097), 110 and 112; groups in E10 run from n 103 to 284 |
| h4_blue_hash_seed: base-rate means move by at most 1.0e-05 | not in EVIDENCE | UNVERIFIABLE | |
| Code: blues_features uses the first root spelling of a frozenset, so the result follows the hash seed | harmony.py 292-295: `root_sp = [sp for sp in c.spells if (_spc(sp) == c.root)]` and then `root_sp[0][0]`; theory.py 195: `spells: frozenset[tuple[str, int]]`; 389 builds it from note spellings | CONFIRMED | The other reader of `c.spells` (harmony.py 66-75) loops over all pairs, so it does not depend on order |
| Code: H4 primary h4_12bar_any uses chord roots only | harmony.py 250-256 (`r[0]` pitch-class roots); prereg.json `"primary": "h4_12bar_any"`, blue rates listed as secondary | CONFIRMED | |
| report.md section 2 / 17 wording of these three facts equals report_facts.json | text compared | CONFIRMED | |

## C. Sensitivities present and absent

| check | finding | verdict |
|---|---|---|
| strict_coherence present | Yes, but only the floors. `sensitivities.strict_coherence.hypotheses` = {}, `n` = {} | WRONG by omission (C1) |
| no_omr present | Yes, but only floors and population filters. `hypotheses` = {}, `n` = {} | WRONG by omission (C1) |
| C1 cause | `report_v2.merge_sensitivities` (report_v2.py 420-423) keeps hypotheses of arms with `confirmatory` true only. A_scores_only is false, so the control's rerun H1-H6 are dropped. The source reruns do contain the arm: E10 has `report-v2-control-strict_coherence A_scores_only … n 5286` and `report-v2-control-no_omr A_scores_only … n 7986`. The populations (strict: corpus 12404, model 5286; no_omr: corpus 17062, model 7986) are in report.json but not rendered in report.md | WRONG |
| C2 h4_without_proto_blues | report.md says H4 "is identical to the primary H4, copied here", but nothing is copied (`hypotheses` {}, same confirmatory filter, report_v2.py 435-440) | WRONG (text) |
| arm_C_phase_one_rule absent | Section 11 omits it; section 1 says "arm C selection rule checked: 0 run(s)"; README lists only the strict_coherence and no_omr source reports | CONFIRMED (omitted consistently) |
| arm-C fact dangles | Report fact 17 (arm_c_p1_overflow_guard) says "this sensitivity's selection", but this report has no arm-C sensitivity, so "this sensitivity" refers to nothing here | WRONG (minor) |
| S6 absent | Section 10 says "Not present in this report." | CONFIRMED (no reason given) |
| S6 facts dropped from report.md | report.json holds 24 report facts; report.md renders 22. `s6_judge_runs_invalid` and `s6_publication_scope` (section `s6_auto`) render only inside the S6-auto section (render_v2.py 149-151, 424-426), and that section is absent here | WRONG (report.md and report.json disagree) |

## D. README.md provenance

| claim | evidence | verdict |
|---|---|---|
| eval code at report time 1f7d06d0b7738e02371d759e47d0a1e00d4501f3 | E4; report.json `provenance.code_sha` | CONFIRMED |
| protocol commit cff4acd510021c327434e723f4ae960b5a0dbe43 | report.json `provenance.protocol.commit` | CONFIRMED |
| merged and published at 3dd1651936f19ef99650be93b752ce8aa2c57952 | E4 line "3dd1651936f1… 2026-12-02T00:42:27Z" | CONFIRMED for HEAD. Caveat: git status at check time shows `eval/scripts/publish_v2.py` modified and uncommitted, and `eval/results/v2/` untracked, so the publish script that ran is not pinned to that commit. |
| report_facts.json sha256 17621ca7…6d929 | equals report.json `report_facts_source.sha256`; not in EVIDENCE | UNVERIFIABLE (consistent within the files) |
| runs/report-v2-control/report.json 061dfc7d…9bbf67319 | E1 | CONFIRMED |
| runs/report-v2-control-strict_coherence/report.json 8b3f0cfc…6ac9ba | E1 | CONFIRMED |
| runs/report-v2-control-no_omr/report.json c6979507…6dc706c | E1 | CONFIRMED |
| merged report.json db08fda0…180b0; published 1e4660a4…784c | E1 (runs/report-v2-control/merged/report.json; eval/results/v2/control/report.json) | CONFIRMED |
| merged report.md 103a9156…3df287; published b8a97881…dfd9c | E1 | CONFIRMED |
| paths redacted: report.json 12 | 12 lane prefixes in the published report.json (5 runs, 5 manifests, data manifest, copy-free list) | CONFIRMED |
| paths redacted: report.md 6; "Only absolute machine paths changed" | The merged report.md has 6 `~/` paths. The published report.md has 7 lane-prefixed strings: the copy-free list, a repository-relative `runs/v2-report-inputs/…` in the original (line 182), became `eval-lane:runs/…`. publish_v2.py counts `md_raw.count("~/")` | Count CONFIRMED as defined; the sentence is WRONG (minor): one relative path also changed |
| "the confirmatory report with its pre-registered sensitivity reruns merged in" | report.json `confirmatory: false`; report.md "Arm A_scores_only (descriptive …)"; prereg section 16: "Descriptive: … the score-only control against main1909 (scored as its own report, never as a baseline)" | WRONG for the control |

## E. Wording (company, personal names, machine and home paths)

| file | finding | verdict |
|---|---|---|
| report.md | No company or infrastructure word, personal name, email, IP address, `/home`, `~/`, `/tmp` or `/mnt` path. Historical and academic names only (Hubbard, Creighton, Densmore, Scriabin, Joplin, Yin et al.) | CONFIRMED clean |
| report.json | Same. One repository-relative tooling directory, `eval/.claude/`, appears in `provenance.eval_tree_ignored_untracked`; it is not a machine path or a name | CONFIRMED clean (informational) |
| README.md | Same; "worktree" appears only as a generic word | CONFIRMED clean |

## Notes (not errors; for readers)

- report.md's title reads "experiment `main1909`" and never says "control"; only the run names and "Arm A_scores_only (descriptive …)" identify it. A one-line subtitle would prevent confusion with `eval/results/v2/main1909/report.md`.
- The prereg version line says "not frozen …". It is copied verbatim from `eval/v2/prereg.json`, while the same table shows the protocol verified at cff4acd (freeze commit 4f61394).
- H3 and H6 beat the corpus (Holm p < 0.001, CI above 0) but are marked "no". That follows the stated rule (both comparisons needed; this arm has no baseline and is descriptive), but report.md does not say so.
- H1 has a negative mean difference (-0.0182) and a positive Cliff's d (+0.015). Both are copied correctly; the sign difference is in the source statistics.
- Hash-seed effect on displayed digits: of the control's rendered numbers, only the model mean of h4_blue3_per100 can change at 3 significant figures under another hash seed (0.0287 shown; seed-min 0.02863 would show 0.0286).
- The integrity-pass log's own last line reads "RESULT FAIL parquet 1057 invalid 0; recomputed 15 runs, equal 10" (E8). The report fact explains the 5 differences but does not mention that the scripted check returned FAIL.

## Required corrections

1. **Control sensitivity results missing (C1).** strict_coherence and no_omr show only floors: `merge_sensitivities` drops non-confirmatory arms, so the control's rerun H1-H6 never reach report.json or report.md. Either merge the A_scores_only rerun hypotheses and n (the source reports are 8b3f0cfc… and c6979507…), or state in both sections that the control is descriptive and its rerun results stay in the unpublished source reports. Either way, render the analysis populations (strict: corpus 12,404, model 5,286; no_omr: corpus 17,062, model 7,986).
2. **h4_without_proto_blues text (C2).** For the control, "copied here" copies nothing. Change the text for non-confirmatory arms, e.g. "no proto_blues records exist, so section 4's H4 is also H4 without them".
3. **Two report facts missing from report.md.** `s6_judge_runs_invalid` and `s6_publication_scope` are in report.json but not rendered, because the S6-auto section is absent. Render them in section 2, or note in section 10 that the S6 facts concern main1909 and calib1890 only.
4. **"confirmatory control report"** in ops_report_workers: the control report is descriptive (`confirmatory: false`). Use e.g. "the control's primary report". Add the missing full stop before "Both runs read".
5. **README first paragraph:** replace "the confirmatory report with its pre-registered sensitivity reruns" with wording for the control, e.g. "the score-only control's descriptive report (scored against main1909, section 16) with its strict_coherence and no_omr reruns merged in".
6. **README redaction note:** "Only absolute machine paths changed" is not exact for report.md. One repository-relative path (the copy-free list) also gained the `eval-lane:` prefix, so 7 strings differ while the count shows 6 (it counts `~/` paths only).
7. **h4_blue_hash_seed bounds (minor; the fact is shared by all three reports):** "at most 0.0012" should be "at most 0.00124" (E10: 0.0012390). "At most 0.0194" should be "at most 0.0195" (0.01942). "(n 119 to 270)" does not cover the n-gram groups that move above 0.0054: E10 shows n 103 to 284.
8. **arm_c_p1_overflow_guard in the control report (minor):** "this sensitivity's selection" refers to nothing here. Name it, e.g. "the arm_C_phase_one_rule sensitivity's selection (main1909 and calib1890 reports)".

---

## Round 2

### Fact-check, round 2: v2 stage-5 final report, score-only control (`eval/results/v2/control/`)

Checked on 2026-12-02 with read-only file access. I recomputed no hashes. Every sha256 was compared with `runs/factcheck/EVIDENCE.md`.

Sources:
- `runs/factcheck/control-round1.md`
- `runs/factcheck/EVIDENCE.md` (E1-E4, E8-E13)
- `eval/v2/report_facts.json`
- the source reruns `runs/report-v2-control-strict_coherence/report.json` and `runs/report-v2-control-no_omr/report.json`
- `eval/src/mteval/report_v2.py` (`_report_arms`, `merge_sensitivities`)
- `eval/src/mteval/render_v2.py` (title, `section_report_facts`, `section_sensitivity_entry`, `section_changes`)
- `eval/scripts/publish_v2.py`
- `eval/v2/PREREGISTRATION.md` section 16

**Verdict.** Six of the eight round-1 corrections are resolved, and two are resolved only in part (1 and 3). Every number in the strict_coherence, no_omr and h4_without_proto_blues sections matches report.json, and report.json matches the source reruns. The README sha table matches E1, and the path counts are right. The text has no company names, personal names or machine paths.

Three things are still wrong:
- The corpus sizes of the two reruns are still not shown.
- The arm-C S3 deviation is printed as a note under the section 14 "Changes" table, and it says this report's checklist marks arm C's S3. This report has neither a checklist nor an arm C.
- Two of the new facts (arm_c_s3_selected_pools, s6_publication_scope) refer to arm C, the checklist and the S6 scoring without naming the reports they concern.

The README links `FACT_CHECK.md`, and that file does not exist yet.

## 1. Round-1 required corrections

| # | round-1 correction | status | evidence |
|---|---|---|---|
| 1 | Control sensitivity results missing in strict_coherence and no_omr; show the populations (strict: corpus 12,404, model 5,286; no_omr: corpus 17,062, model 7,986) | **Partly resolved** | `_report_arms` now returns every arm when a report has no confirmatory arm, so both sections hold A_scores_only H1-H6 and n (sections 2 and 3 below). report.md shows only the arm's n ("n analysed: arm A_scores_only 5286 / 7986"). The corpus sizes 12,404 and 17,062 are in report.json (`analysis_population.sizes.corpus`) but not in report.md. `section_sensitivity_entry` renders `n` only. The strict corpus shrinks from 17,064 to 12,404, so readers need it. |
| 2 | h4_without_proto_blues: "copied here" copied nothing | **Resolved** | The merge now copies the H4 entry, and `sensitivities.h4_without_proto_blues.hypotheses.A_scores_only.H4` equals `primary.A_scores_only.hypotheses.H4` field by field. The text is now true (section 4 below). |
| 3 | `s6_judge_runs_invalid` and `s6_publication_scope` missing from report.md | **Resolved (fact list); the section 11 reason is still missing** | `section_report_facts` now lists facts whose own section is absent. All 28 facts in report.json appear in report.md: 23 in section 2, 1 under section 14 (`arm_c_s3_changes_note`) and 4 in section 17. The ids and order match report.json (lines 2453-2626). Section 11 still says only "Not present in this report." It gives no reason, and it does not say that the S6 facts in section 2 concern main1909 and calib1890 only (section 4 below). |
| 4 | ops_report_workers: "confirmatory control report"; missing full stop | **Resolved** | The fact now says "on the control report … which is also the sha256 of the control's primary report". The full stop before "Both runs read" is there. The added timing ("the 2-worker run finished at 17:55:12 UTC, before the first sensitivity started at 4 workers at 17:57:01 UTC") is confirmed by E11 (idtest-w2 17:55:12Z) and E2 (strict_coherence main1909, 4 cores, 17:57:01; workers = cores). The round-1 UNVERIFIABLE on timing is now CONFIRMED. |
| 5 | README "confirmatory report" wording | **Resolved** | The README now reads "the score-only control's descriptive report (scored against main1909, never as a baseline; PREREGISTRATION v2 section 16) with its strict_coherence and no_omr reruns merged in". PREREGISTRATION section 16: "the score-only control against main1909 (scored as its own report, never as a baseline)". |
| 6 | Redaction note "Only absolute machine paths changed" not exact; 7 strings but count 6 | **Resolved** | The note now says shortened paths ("to a home-relative path, or to a repository-relative path for the eval lane's own worktree") also carry a lane prefix. `paths` is defined as lane prefixes in the published file. report.md has 7 (5 `model-lane:` run rows, 1 `data-lane:`, 1 `eval-lane:`) and report.json has 12 (5 runs, 5 manifests, 1 build manifest, 1 copy-free list). `publish_v2.py` lines 122-125 refuse unless the masked versions are equal. |
| 7 | h4_blue_hash_seed bounds | **Resolved** | The text now gives "at most 0.00124" (E10: 0.0012389716), "at most 0.0195" (E10: 0.57282 - 0.5534 = 0.01942, calib1890-strict_coherence ngram3) and "(n 103 to 284 …)". E10's n-gram classifier groups run from n 103 (main1909-strict ngram3p) to n 284 (main1909 ngram5). |
| 8 | arm_c_p1_overflow_guard "this sensitivity's selection" | **Resolved** | It now reads "the arm_C_phase_one_rule sensitivity's selection sel-v2p1-calib1890-C-s0". |
| (caveat) | publish script not pinned (round 1: `publish_v2.py` modified, uncommitted) | **Resolved** | git status shows no change under `eval/scripts/`. The README names `b0331cb8705daa69db793bc26d4c0f41a7e05d13` (E4, 01:14:10Z). E1 was taken at 01:15:05Z. The README carries the redaction wording that b0331cb introduced. |

## 2. strict_coherence and no_omr: the control's rerun H1-H6 against report.json and the source reruns

The published report.json values are identical to the source reruns' values (`runs/report-v2-control-strict_coherence/report.json` and `runs/report-v2-control-no_omr/report.json`; E1 8b3f0cfc… and c6979507…). Both have `confirmatory: false`. Every row has `vs_best_baseline: null` (the baseline columns show "-") and `supported: false` (shown as "no").

### strict_coherence (n_x 5286, n_y 12404)

| H | report.md (diff, CI, p Holm) | report.json | verdict |
|---|---|---|---|
| H1 | -0.0172, [-0.0226, -0.0114], 1.000 | -0.0172046, [-0.0225743, -0.0113508], 1.0 | CONFIRMED |
| H2 | -0.00239, [-0.138, +0.263], 1.000 | -0.0023889, [-0.1381122, 0.2629725], 1.0 | CONFIRMED |
| H3 | +0.0108, [+0.00711, +0.0144], <0.001 | 0.0108204, [0.0071133, 0.0144210], 0.00060 | CONFIRMED |
| H4 | -0.000242, [-0.000564, 0], 1.000 | -0.00024186, [-0.00056433, 0.0], 1.0 | CONFIRMED |
| H5 | -0.0129, [-0.0202, -0.00534], 1.000 | -0.0129406, [-0.0202097, -0.0053418], 1.0 | CONFIRMED |
| H6 | +0.0079, [+0.00222, +0.0136], <0.001 | 0.0078962, [0.0022248, 0.0136326], 0.00060 | CONFIRMED (0.00790 is printed as 0.0079 because the formatter drops trailing zeros) |
| n | "arm A_scores_only 5286" | `n.A_scores_only` 5286; `analysis_population` corpus 12404, model 5286; E10: n 5286 (model), 12404 (corpus) | CONFIRMED for the model n; the corpus n is not rendered |
| floors | 0.975, 0.925 | 0.974725, 0.925347 | CONFIRMED |

### no_omr (n_x 7986, n_y 17062)

| H | report.md (diff, CI, p Holm) | report.json | verdict |
|---|---|---|---|
| H1 | -0.0182, [-0.0241, -0.012], 1.000 | -0.0181924, [-0.0240725, -0.0120362], 1.0 | CONFIRMED |
| H2 | +0.0298, [-0.078, +0.229], 0.977 | 0.0298345, [-0.0779992, 0.2286723], 0.977102 | CONFIRMED |
| H3 | +0.0143, [+0.01, +0.018], <0.001 | 0.0142537, [0.0100026, 0.0179856], 0.00060 | CONFIRMED |
| H4 | -0.000352, [-0.000645, -0.000117], 1.000 | -0.00035166, [-0.00064471, -0.00011722], 1.0 | CONFIRMED |
| H5 | -0.0161, [-0.0217, -0.0102], 1.000 | -0.0160593, [-0.0216870, -0.0102317], 1.0 | CONFIRMED |
| H6 | +0.00921, [+0.0049, +0.0142], <0.001 | 0.0092088, [0.0049018, 0.0141973], 0.00060 | CONFIRMED |
| n | "arm A_scores_only 7986" | `n.A_scores_only` 7986; `analysis_population` corpus 17062, model 7986; E10: n 7986 (model), 17062 (corpus) | CONFIRMED for the model n; the corpus n is not rendered |
| floors / filters | 0.875, 0.899; `omr` excluded; removed corpus 5, heldout 1, floor 3 | 0.875, 0.898719; ["omr"]; 5, 1, 3 | CONFIRMED |

Cross-check: the H4 secondary means in both reruns match the E10 bounds rows. strict: blue_any 0.218455 / 0.101428, blue3 0.025140 / 0.007703, blue7 0.188773 / 0.092476. no_omr: 0.255267 / 0.114799, 0.028658 / 0.010684, 0.220344 / 0.102932. CONFIRMED.

## 3. h4_without_proto_blues (control)

| claim | evidence | verdict |
|---|---|---|
| Text: "The v2 build flags no record proto_blues (section 2 title rule), so H4 without them is identical to the primary H4, copied here." | `report_v2.merge_sensitivities` copies `primary[arm].hypotheses.H4` for each arm `_report_arms` returns (all arms for the control). It refuses if `n_excluded` > 0. | CONFIRMED (now true for the control) |
| Records excluded: 0 | `n_excluded` 0 | CONFIRMED |
| Row: -0.000352, [-0.000645, -0.000117], 1.000, no | Copy: diff -0.00035161744, CI [-0.00064463197, -0.00011720581], p_holm 1.0, n_x 7986, n_y 17064. Primary H4 (report.json lines 280-320): the same values, digit for digit, including secondaries | CONFIRMED (exact copy) |
| Same digits as the no_omr H4 row | no_omr H4 is -0.00035166 (n_y 17062), a different number that rounds to the same 3 significant figures | CONFIRMED (no error; noted so readers do not take the two rows as one) |

## 4. Report facts that appear in a report with no S6 section and no arm C

| fact | where in report.md | reads correctly in the control? | verdict |
|---|---|---|---|
| s6_gate_collection (deviation) | Section 2, item 2 | Mostly. It names its scope: "for the two confirmatory reports and their six sensitivity reruns", "both experiments", with scores sha256 per experiment (main1909, calib1890). Against E12: 8 refreshed reports, all assertions pass, status "not met" for A, B and C, verdicts unchanged, scores sha256 fdc2b6d3… / 9e3e33fc…. The opening clause "The S6-auto scores file the reports first read" can be read as including this report, but this report read none (it has no `s6_auto`). | CONFIRMED (numbers); wording acceptable. "AUC nan, n 0" is UNVERIFIABLE from the evidence pack (E12 shows only that the old file held no V-set groups). |
| arm_c_s3_selected_pools (deviation) | Section 2, item 3 | No. "The report code compared the selected arm C pool …" and "that value is not in this report" read as if this report had an arm C and a checklist. It has neither (section 4: "Not present in this report"; only arm A_scores_only). The fact does not name the reports it concerns; "in either experiment" leaves them implicit. | WRONG (minor, scope): name the main1909 and calib1890 reports (and their sensitivity reruns), or leave the fact out of the control |
| arm_c_s3_changes_note (deviation) | Section 14, under "Notes (report facts): the table states the protocol; where this report departs from it:" | No. "This report did not compute it: the checklist's arm C S3 is marked not computed under the registered rule." The control has no checklist and no arm C, so this report departs from nothing here and no such cell exists. The lead-in sentence makes it a claim about this report. | **WRONG** |
| v2_samples_held (descriptive) | Section 2, item 23; README last paragraph | Yes. The control's pools are not published (the README links no pools). "and the S6 excerpt texts" does not apply to the control, but it is not false. The README paraphrase matches the fact. | CONFIRMED |
| s6_judge_runs_invalid | Section 2, item 20 | Yes. It names main1909 and calib1890 throughout, and its counts match E6 (1,720 valid; 12 invalid; batch list; QXGL; 16 codes). | CONFIRMED |
| s6_publication_scope | Section 2, item 21 | Mostly. "in the judge-run facts above" holds (item 20 comes before it). "The other groups scored here" refers to S6 scoring that is absent from this report. "Groups generated by v2's own trained models (arm:A, arm:B, arm:C, base:ckpt…)" does not say the control's model was not S6-scored (E6: only main1909 and calib1890 batches were scored). | WRONG (minor, scope): "here" has no referent in the control |
| arm_c_p1_overflow_guard | Section 2, item 19 | Yes. It now names the arm_C_phase_one_rule sensitivity and its selection. | CONFIRMED |
| ops_report_workers | Section 17, item 3 | Yes (see 1.4). It does not say the control's own primary ran with 2 workers (E11: the calib1890 + control primary wrapper set WORKERS=2). | CONFIRMED; that omission is minor |
| ops_cache_integrity_pass | Section 17, item 4 | Yes. It now says the scripted check "returned FAIL" (E8: "RESULT FAIL … equal 10"). The "1-3 pieces each" claim is confirmed by E11: 2, 3, 1, 1, 1 pieces in the H4 blue columns; control s1 and s4 have 1 piece each. | CONFIRMED (round-1 UNVERIFIABLE now CONFIRMED) |
| report.json vs report_facts.json | 28 ids, same order; texts of the new facts compared verbatim | The report_facts sha256 `a2ddd193…` in README equals `report_facts_source.sha256`. It is not in EVIDENCE, and I recomputed no hashes. | CONFIRMED (content); sha UNVERIFIABLE |

## 5. Title, README and redaction

| claim | evidence | verdict |
|---|---|---|
| Title "score-only control, scored against experiment `main1909` (phase v2; descriptive)" | render_v2.py lines 89-91 (all arms end in `scores_only`); PREREGISTRATION section 16 | CONFIRMED |
| README eval code `1f7d06d0…`, protocol `cff4acd5…` | E4; report.json provenance | CONFIRMED |
| README merged/published at `b0331cb8705daa69db793bc26d4c0f41a7e05d13` | E4 (2026-12-02T01:14:10Z); publish_v2.py line 137 takes HEAD | CONFIRMED |
| Source reports `061dfc7d…`, `8b3f0cfc…`, `c6979507…` | E1 | CONFIRMED. There is no s6refresh copy for the control, as expected: E13 lists main1909 and calib1890 only. |
| report.json `6a0ac77a…` → `5459127b…` | E1 lines 23, 25 | CONFIRMED |
| report.md `809813de…` → `f272bfef…` | E1 lines 24, 26 | CONFIRMED |
| paths: report.json 12, report.md 7 | counted in the published files; publish_v2.py lines 129, 132 | CONFIRMED |
| "Masking every path in both versions leaves them identical" | publish_v2.py lines 120-125 refuse otherwise | CONFIRMED (by code) |
| "Only paths changed, as in phase one" | phase one's publication was not opened | UNVERIFIABLE ("as in phase one") |
| Redaction example `model-lane:runs/gen-v2-main1909-A-s0` | Generic example, the same in every README. The path does not occur in this report. | Note only |
| "The fact-check is `FACT_CHECK.md`." | `eval/results/v2/control/` holds only README.md, report.json and report.md | **WRONG until added**: the linked file does not exist |

## 6. Wording

| file | finding | verdict |
|---|---|---|
| report.md, README.md, report.json | No match for `/home`, `~/`, `/tmp`, `/mnt`, company or infrastructure words, the owner's name, IP addresses, email addresses, or other worktree names. Roles ("owner", "director", "lane") only. Historical and academic names only. | CONFIRMED clean |
| report.json | `provenance.eval_tree_ignored_untracked: ["eval/.claude/"]`, a repository-relative tooling directory, as in round 1 | CONFIRMED clean (informational) |

## Notes (not errors)

- Section 11 (S6-auto) still says only "Not present in this report." One clause would help readers: "the S6-auto panel scored main1909 and calib1890 only; the S6 facts in section 2 concern those reports".
- H3 and H6 beat the corpus (Holm p < 0.001, CI above 0) in the primary analysis and in both reruns, but are marked "no". This follows the stated two-comparison rule: this arm has no baseline and is descriptive. report.md still does not say so.
- The prereg version line still reads "not frozen …" (copied from `eval/v2/prereg.json`), while section 1 shows the protocol verified at cff4acd (freeze commit 4f61394).
- `merge_sensitivities`' docstring still says "each rerun's confirmatory hypotheses". The code keeps every arm when a report has none. This is not in any published file.

## Required corrections

1. **Corpus n of the reruns (rest of round-1 item 1).** In report.md's strict_coherence and no_omr sections, show the analysis population with the corpus, e.g. "n analysed: corpus 12,404, arm A_scores_only 5,286" and "corpus 17,062, arm A_scores_only 7,986". The values are in `sensitivities.<name>.analysis_population.sizes`.
2. **arm_c_s3_changes_note in the control (section 14).** In this report it claims a checklist cell for arm C that does not exist, under a heading that says "where this report departs from it". Do not render it in reports with no arm C. Otherwise reword it, e.g. "In the main1909 and calib1890 reports, the checklist's arm C S3 is marked not computed under the registered rule (arm_c_s3_selected_pools); this report has no arm C."
3. **arm_c_s3_selected_pools in the control (section 2, item 3).** Name the reports it concerns: the main1909 and calib1890 reports and their sensitivity reruns. Or state that the control report has no arm C. "That value is not in this report" should not suggest this report has an arm C S3.
4. **s6_publication_scope (minor, shared text).** "The other groups scored here" has no referent in the control. Use "the other groups scored in the main1909 and calib1890 S6-auto sets". Optionally add that the score-only control was not scored by S6-auto. Either edit fixes the control and changes no number.
5. **FACT_CHECK.md.** The README links `FACT_CHECK.md`, and `eval/results/v2/control/` does not contain it. Add it (this document) before publication, or drop the sentence.

---

## Round 3 (all reports)

### Fact-check, round 3: v2 stage-5 final reports (main1909, calib1890, control)

Checked on 2026-12-02 with read-only file tools. I recomputed no hashes, so every sha256 was compared with `runs/factcheck/EVIDENCE.md` (generated 2026-12-02T01:31:22Z). Line numbers refer to the files as read for this check.

**Files under check**
- `eval/results/v2/{main1909,calib1890,control}/{report.md,report.json,README.md}`
- `eval/results/v2/s6/README.md` and `eval/results/v2/s6/{main1909,calib1890}/README.md`
- `eval/results/v2/frozen/README.md`

**Sources opened**
- Round-2 reports: `runs/factcheck/{main1909,calib1890,control,leakage}-round2.md`
- `runs/factcheck/EVIDENCE.md` (E1, E2, E3, E4, E6, E7, E10, E11, E12, E13)
- `eval/v2/report_facts.json` and `eval/v2/prereg.json`
- `eval/results/s6_gate_v2/gate_judge1_{main1909,calib1890}.json`
- Code: `eval/src/mtselect/select.py`, `eval/src/mtjudge/s6.py` (`parse_run`), `eval/scripts/blue_tiebreak_bounds.py` (docstring), `eval/scripts/publish_v2.py`
- The source reports' `provenance.code_sha` (`runs/report-v2-*/report.json` and `runs/report-v2-*/s6refresh/report.json`)
- For codes and counts only: the held scored keys `runs/s6/scored-keys/b-73f8e6000a819b1e.key.json` (main1909) and `b-af35b0736fb1e4c9.key.json` (calib1890), and the gate keys `runs/s6/keys/b-46cc82523989c9f3.key.json` and `b-451af4cdfc6e2df1.key.json`
- The file listing of the quarantine folder `runs/bad-cache-20261201/`

**Summary**
- **Resolved.** Almost every round-2 correction is resolved: the S6 status line, the section 2 pointer, the "revised" dates, judge 1's year MAE and the anchor counts, the prereg-version note, the h2_wnbd note, the prose counts, who held what, the quarantine file list, the worker counts, the control's corpus n, the S6 reason line and the arm-C scoping, the README wording, and the commits in E4.
- **Unchanged from round 2:** the checklist and every S6 number. The success block gains only the key `S3_note`.
- **Still wrong (three items):**
  1. **New problem.** The amended fact arm_c_s3_selected_pools says arm C's S3 in the arm_C_phase_one_rule reruns is "met by construction". Those values are `false` in both experiments, and the phase-one selection applies no coherence filter.
  2. **New problem.** h4_blue_hash_seed now reads "at most 1.01e-05", which is still below the measured maximum of 1.0108e-05. Round 2 proposed that wording, so the error is round 2's.
  3. **Still open (release housekeeping).** `FACT_CHECK.md` does not exist yet, and `eval/results/v2/` is still untracked.

---

## main1909

| # | item (round-2 required correction or check) | status | evidence |
|---|---|---|---|
| 1 | S6 section first line ("Verdict: not present") | RESOLVED | report.md:679 reads "Rule: v2 section 14. Status per arm: arm A **not met**, arm B **not met**, arm C **not met**." This matches report.json:10941-10945. |
| 2 | Judge 1's year MAE and the anchor counts (new fact s6_judge1_year_mae_and_anchors, report.md:739) | RESOLVED; one gap UNVERIFIABLE | **MAE:** 37.4 years over 111 pieces matches gate_judge1_main1909.json:47-48 (37.369, 111). 111 = V1 (26+60) + V2 (17+8). The calib1890 figure (33.1, n 177) matches gate_judge1_calib1890.json:64-65. **Anchors:** 362 early + 362 late matches the held main1909 key (362 `anchor_pre`, 362 `anchor_post`). Spot checks against the same key: music21-corpus early 84, essen early 75, essen late 61, densmore 162, creighton 106, scriabin 4. The source counts add up to 362 / 362 / 326 / 326. **Gate batches:** 20 + 20 and 30 + 30 anchors, from the gate keys named in the gate records. **Tag check:** the counts 402 (244/151/7), "no V-set tag" and first_pub_unknown (7) come from the build reference file, which I could not read, so they are UNVERIFIABLE. The fact says the earlier fact counts 422 but does not explain the 20-record gap (see Recommended). |
| 3 | Section 2 points to facts shown elsewhere | RESOLVED | report.md:74 lists all 10 facts rendered in other sections, deviations first, with section names. |
| 4 | "revised" dates | RESOLVED | Every 2026-12-01 fact whose text changed carries "revised 2026-12-02": report.md:68, 737, 738, 1102, 1103, 1104 (report_facts.json:106, 114, 127, 134, 142, 149). |
| 5 | prereg_version_string | RESOLVED | The fact (report.md:71) matches report.json:3 (the string), eval/v2/prereg.json:2 (the same draft string) and report.json:226-256 (`protocol.verified` true, commit cff4acd, freeze_commit 4f61394, the three sha256). |
| 6 | h2_wnbd_outlier | RESOLVED; piece-level numbers UNVERIFIABLE | The mean of 1.563e+19 and the corpus value of 1.23 match report.json:1124-1125 (1.5626e19 / 1.2284) and report.md:124. prereg.json:117 makes `h2_lhl_melody_per_bar` H2's primary, with h2_wnbd a secondary (prereg.json:120). Arithmetic check: 1.5626e19 × n 7,571 (arm A, report.md:103) = 1.183e23, which equals the stated piece value. So that piece is inside the analysed population. Not evidenced: "9,993 extracted", "without it 1.28 (median 1.24)", "B and B0 no value above 12" and "does not move" the primary. The population behind the 1.28 is not stated (see Recommended). |
| 7 | h4_blue_hash_seed base-rate bound | **NEW PROBLEM (minor)** | report.md:69 says "at most 1.01e-05", but E11 gives 1.0108355506022182e-05, which is larger. The bound is still rounded down, because round 2 itself proposed "1.01e-05". The other bounds hold: 0.00124 (E10 max 0.0012390), 0.0195 (0.01942), 0.0054 (0.00539), 0.0077 (0.00768), 20. |
| 8 | h4 conservative-bounds sentence | RESOLVED | Matches blue_tiebreak_bounds.py:12-13 ("every affected piece of a group's runs counts, with the report's population size as the denominator"). |
| 9 | s6_publication_scope and v2_samples_held: counts and attribution | RESOLVED | **Counts** (report.md:738): "2 excerpts, both calib1890, carry a 4-bar copied span; 6 carry three or more prose lines, 4 main1909 and 2 calib1890 (9 carry at least one)". This matches E12 (`excerpt_copy_span_ge_4_bars` 0 / 2; `excerpt_prose_flagged_3plus_lines` 4 / 2; `excerpts_with_any_prose_line` 6 / 3). **Attribution:** the excerpts are held by "director's rule, 2026-12-02" in the fact, in v2_samples_held (report.md:70) and in the S6 README:9. The pools are held by "owner ruling, 2026-12-02" in v2_samples_held and in README.md:30. The wording is now consistent; the rulings themselves are UNVERIFIABLE. MKNF is in calib1890 batch_0091 (held key) and is named in judge1_runs.jsonl:1944 and 1959 (code PERH, batch_0091). |
| 10 | ops_main1909_primary_restart: 222 = 217 cache files + 4 pre-warm logs + crash log | RESOLVED | report.md:1102. E7 gives 222 files with 217 cache parquet names, and E11 gives 222 files. The listing of `runs/bad-cache-20261201/` shows 222 files, five of them logs: `prewarm-{main1909,calib1890,control-calib,v2p1}.log` and `report-v2-main1909.crash-1432Z.log`. |
| 11 | ops_report_workers | RESOLVED | report.md:1103: "2, 4 or 6 (2 and 4 were tested for identity; two calib1890 sensitivities ran at 6)". E2:42-49 gives calib1890 strict_coherence and no_omr at 6 cores and the rest at 4 or 2. Primaries ran at WORKERS=2 (E2:74, E11). Times 17:55:12 and 17:57:01 (E11); sha 061dfc… (E3, E1:6). |
| 12 | arm_c_s3_selected_pools: the sentence on the sensitivity reruns | **NEW PROBLEM** | report.md:98 says "(at the registered floors, as in no_omr and arm_C_phase_one_rule, met by construction; at the strict_coherence floors not met)". report.json shows strict_coherence C S3 `false` (6258), no_omr `true` (7744) and **arm_C_phase_one_rule `false` (9241)**. The phase-one rule does not filter on coherence: select.py:152-153 and 161-167 check coherence only when `coherence` is given, and select.py:207-219 sets it only with `--v2-filter`, which the phase-one rule omits. The analysis population is consistent with this: shuffle_bars_sel is 6,417 under phase one against 9,697 under v2 (report.md:883 vs 846). So "met by construction" is false for arm_C_phase_one_rule. |
| 13 | report.json `success.C.S3_note` | RESOLVED (primary) | report.json:9926 reads "not computed under the registered rule (unselected pools) (report fact arm_c_s3_selected_pools)". The sensitivities' success blocks carry no note: no_omr C S3 is still `true` with no pointer (7744). This was only recommended. |
| 14 | Changes note (arm_c_s3_changes_note) | RESOLVED | report.md:970 and 976 append "(Not computed in this report: …)"; the note is at report.md:981. |
| 15 | README: source-report code commits | RESOLVED | README.md:10-17. Every row matches its source report's `provenance.code_sha` (all 1f7d06d). For the s6refresh rows, "eval code at report time" is the original report's code; the S6 block was recomputed later (see Recommended). |
| 16 | README sha table against E1 | CONFIRMED (against EVIDENCE) | Merged db6b618b… / b9b3a438… = E1:15-16; published 7adfca54… / a8411ab9… = E1:17-18. Sources = E1:4, 7, 8, 13 and E13:752-755. |
| 17 | README "published at eval commit" is in E4 | CONFIRMED | `9f29eaf85f9bf820597d80fbb7c1e1a79747ee20` = E4:92, 100 and 102 (01:30:19Z). It was HEAD at the start of this check, and git status showed no modified file under eval/src or eval/v2. E4 now also lists ad8e961 and d835949 (E4:107-108). |
| 18 | "The fact-check is `FACT_CHECK.md`" (README.md:3); `eval/results/v2/` committed | STILL OPEN | The folder holds only README.md, report.json and report.md. git status at the start shows `?? eval/results/v2/`. |
| 19 | Spot check: checklist unchanged from round 2 | CONFIRMED | report.md:84-93 and report.json:9887-9927 hold the same values as round 2 section 4: S1/S2/S5/H6 no ×3; S3 A/B no, C override; S4 yes/yes/no; S6-auto not met ×3; both verdict rows. The only new key is `S3_note`. |
| 20 | Spot check: S6 numbers unchanged from round 2 | CONFIRMED | **Gate** (report.md:697-698; report.json:10607-10635): V1 0.989 [0.963, 1], 26/60; V2 0.915 [0.779, 1], 17/8. This equals gate_judge1_main1909.json:17-45. **Arm rows** (report.md:702-704): medians 1850/1860/1870 and p Holm values as in round 2. **Sensitivities** (report.md:840, 875, 910): "not met" ×3. `refreshed` (report.json:10956-10965) now records `checks: passed` and the gate record sha256 72e00502…, which equals E12:738. |

## calib1890

| # | item | status | evidence |
|---|---|---|---|
| 1 | S6 README: "codes appear nowhere" | RESOLVED | s6/calib1890/README.md:5 now reads "none of their codes is a key or a judge row… the report fact s6_publication_scope lists the two unpublished codes named in published text". MKNF's batch_0091 (held key) is the batch of the PERH rows, so "other excerpts of the same batch" is accurate. |
| 2 | Section 13 "Verdict: not present" | RESOLVED | report.md:717 is the per-arm status line, matching report.json `s6_auto.status`. |
| 3 | Judge 1's year MAE | RESOLVED | report.md:776: 33.1 years, n 177 (gate_judge1_calib1890.json:64-65). 177 = 86 + 24 + 67. |
| 4 | classifier_references_v142's promises (anchor counts, tag check) | RESOLVED in substance; one gap open | The anchor counts are given (report.md:776). Spot checks against the held calib1890 key: 652 anchors = 326 + 326; densmore 157, creighton 85, polish early 81, lassus 16. The gate batches hold 30 + 30. The tag check covers 402 records, while classifier_references_v142 (report.md:56) still says "none of the 422". The 20-record gap (Scriabin 25 vs 7, Creighton 152 vs 151, Densmore 245 vs 244) is stated but not explained. The counts are UNVERIFIABLE (build reference file). |
| 5 | Prose-line counts; which experiment the 2 copied spans are in | RESOLVED | report.md:775 = E12 (see main1909 row 9). |
| 6 | `FACT_CHECK.md` (README.md:3) | STILL OPEN | Not present. `eval/results/v2/` is untracked. |
| 7 | Section 2 pointer | RESOLVED | report.md:74. |
| R | Recommended: sensitivity code commits in the README | RESOLVED | README.md:10-17: primary and s6refresh 53a482c, sensitivities 1f7d06d. These equal the source reports' `provenance.code_sha`. |
| R | Recommended: ops_report_workers "(2 and 4 workers tested)" | RESOLVED | report.md:1138 |
| R | Recommended: align "director's rule" / "owner ruling" | RESOLVED | Excerpts: director (fact, S6 README:9). Pools: owner (fact, README.md:30). |
| R | Recommended: note key next to `success.C.S3` | RESOLVED (primary only) | report.json:9954 `S3_note`. no_omr C S3 is `true` with no note (7786). |
| R | Recommended: d835949 mentioned | RESOLVED | s6_gate_collection (report.md:773) |
| R | Recommended: stale prereg-version string | RESOLVED by fact | report.md:21 unchanged; explained by prereg_version_string (report.md:71) |
| R | Not in the eval lane's list (minor, unchanged) | NOT APPLIED | B0 "baseline pool: none" / "as for B" (report.md:207, 209); co-occurrence rounding; per-arm style labels (PREREG 14.5); the no_omr "removed corpus 2" note |
| N1 | arm_c_s3_selected_pools: the sensitivity sentence (report.md:98) | **NEW PROBLEM** | arm_C_phase_one_rule C S3 is `false` (report.json:9276), not "met by construction". strict_coherence is `false` (6307) and no_omr `true` (7786). Same cause as main1909 row 12. |
| N2 | h4_blue_hash_seed "at most 1.01e-05" (report.md:69) | **NEW PROBLEM (minor)** | E11 gives 1.0108e-05, which is larger. |
| 8 | README sha table against E1; published-at commit | CONFIRMED | Merged 3b583392… / 9e9f3cd6… = E1:19-20; published 135e5be9… / daf3bff6… = E1:21-22. Sources = E1:5, 9, 10, 14 and E13:748-751. 9f29eaf is in E4. |
| 9 | Spot check: checklist and S6 numbers unchanged | CONFIRMED | **Checklist:** report.md:84-93 equals round 2 section 4. **Gate** (report.md:735-737): V1 0.988 [0.964, 1] 26/60/0; V2 0.912 [0.773, 1] 17/7/1; Vcalib 0.974 [0.913, 1] 7/60/1. This equals gate_judge1_calib1890.json. **Arms** (report.md:741-743): medians 1850/1850/1870; p Holm 0.059 / <0.001 / <0.001; best baselines random / random / ckpt30_sel with 1.000 / 1.000 / 0.966. **Sensitivities** (report.md:873, 908, 943): not met ×3. |

## control

| # | item | status | evidence |
|---|---|---|---|
| 1 | Corpus n of the reruns ("Analysis population") | RESOLVED | report.md:277 "corpus 12404, model:A_scores_only 5286"; report.md:294 "corpus 17062, model:A_scores_only 7986". Both match round 2's values from report.json. |
| 2 | arm_c_s3_changes_note not rendered (no arm C) | RESOLVED | No "Notes (report facts)" block and no "(Not computed in this report…)" text in report.md. The fact stays in report.json:2478-2488 with `requires_arm` "C" (data only). |
| 3 | arm_c_s3_selected_pools names its reports | RESOLVED for scope; NEW PROBLEM in content | report.md:39 reads "In the main1909 and calib1890 reports and their sensitivity reruns … (the score-only control has no arm C …)". The arm_C_phase_one_rule clause is wrong, as in main1909 row 12. |
| 4 | s6_publication_scope ("scored here") | RESOLVED | report.md:57 reads "the other groups scored in the main1909 and calib1890 S6-auto sets … The score-only control was not scored by S6-auto." |
| 5 | S6 section reason line | RESOLVED | report.md:249 reads "Not scored by S6-auto: the panel scored the main1909 and calib1890 sets only; the S6 report facts listed above concern those reports." |
| 6 | Scoped wording of the new facts | RESOLVED | s6_judge1_year_mae_and_anchors names each experiment (report.md:60). h2_wnbd_outlier says "main1909 arm A" (62). prereg_version_string says "each report" (61). The pointer (report.md:64) lists only the ops facts, which are in section 17. |
| 7 | h4_blue_hash_seed "at most 1.01e-05" (report.md:58) | **NEW PROBLEM (minor)** | Same as main1909 row 7 |
| 8 | `FACT_CHECK.md` (README.md:3) | STILL OPEN | Not present |
| 9 | README sha table, source commits, published-at commit | CONFIRMED | Merged 2d67e7e5… / 4a493216… = E1:23-24; published 525e2cb1… / 6bc9855e… = E1:25-26. Sources = E1:6, 11, 12. All code shas are 1f7d06d, equal to the source reports' provenance. 9f29eaf is in E4. |
| 10 | Notes carried from round 2 (not required) | NOT APPLIED | H3/H6 are marked "no" without the reason (no baseline, descriptive arm) |

## S6, frozen and leakage-round-2 README items

| item | status | evidence |
|---|---|---|
| S6 READMEs: codes in text | RESOLVED | s6/{main1909,calib1890}/README.md:5. The text matches publish_v2.py:336. |
| S6 READMEs: free-text fields | RESOLVED | README.md:11 says "`style` and `recognised_text` are the judge's short free-text answers, and nothing else of its output (such as its reasoning) is published". This matches `parse_run` (s6.py:205-206: year, lo, hi, style, recognised, recognised_text = the raw `recognised` answer). |
| S6 READMEs: excerpt counts and attribution | RESOLVED | README.md:9 = E12; "director's rule, 2026-12-02" agrees with the facts |
| S6 READMEs: "700 of the key's 2886" (main1909) | CONFIRMED | The held main1909 key has 2,886 codes. "177 of 181 batches" is UNVERIFIABLE (not counted). |
| S6 file sha256 (key.json, judge1_runs.jsonl) | UNVERIFIABLE | Not in EVIDENCE; no hash tool |
| frozen/README.md "when published" | RESOLVED | frozen/README.md:3 reads "the sample pools, when published, carry a SHA256SUMS file" |
| Leakage round 2: set stale against HEAD | RESOLVED | Published at 9f29eaf = HEAD; report_facts sha 37bcfddb… is in each README and in report.json:10970. That sha is not in EVIDENCE, so it is UNVERIFIABLE, but no tracked eval file was modified at the start of this check. |
| Leakage round 2: FACT_CHECK.md | STILL OPEN | — |

---

## Required corrections

1. **arm_c_s3_selected_pools, the sentence on the sensitivity reruns** (`eval/v2/report_facts.json`; rendered at main1909 report.md:98, calib1890 report.md:98 and control report.md:39). The arm_C_phase_one_rule value is `false` in both experiments (main1909 report.json:9241; calib1890 report.json:9276), and the phase-one selection has no coherence filter (select.py:152-167, 207-219). Replace the parenthesis with: "(no_omr, at the registered floors with the v2 selection: met by construction; arm_C_phase_one_rule, whose phase-one selection applies no coherence filter: not met in either experiment; strict_coherence floors: not met)".
2. **h4_blue_hash_seed, the base-rate bound** (all three reports). E11's maximum is 1.0108355506022182e-05, so "at most 1.01e-05" is still below it. Write "at most 1.02e-05" (or "1.011e-05"). Round 2's suggested wording caused this error.
3. **Release housekeeping.**
   - Publish this document as `FACT_CHECK.md` in `eval/results/v2/{main1909,calib1890,control}/`, as each README.md:3 promises.
   - Commit `eval/results/v2/`, which is untracked.
   - After corrections 1 and 2, regenerate the set from committed code with `eval/scripts/publish_v2.py`, update the README sha256 values, the report-facts sha256 and E1/E4, and re-run the path and dropped-code scans.

Recommended (not blocking):
- **s6_judge1_year_mae_and_anchors.** Say why the build reference file holds 402 records of the three added sources while classifier_references_v142 counts 422 (Scriabin 25 vs 7, Creighton 152 vs 151, Densmore 245 vs 244). Alternatively, reword classifier_references_v142's "none of the 422" so it points to the 402 checked.
- **h2_wnbd_outlier.** State the population behind "without it the mean is 1.28 (median 1.24)". The report's 1.563e+19 is the mean over the 7,571 analysed pieces: 1.5626e19 × 7,571 = 1.183e23, the stated piece value. "9,993 extracted pieces" is a different population.
- **Section heading.** "Judge runs (mechanical facts)" (main1909 report.md:734; calib1890 report.md:771) now holds a deviation (s6_gate_collection), the publication scope and the MAE/anchor fact. A heading such as "Report facts for this section" would fit.
- **report.json.** Add the `S3_note` pointer to the sensitivities' `success.C` too (no_omr is `true` with no note: main1909 report.json:7744; calib1890 report.json:7786).
- **README.** In the s6refresh source rows, "eval code at report time" is the original report's code. The S6 block was recomputed by later code (the commits are named in s6_gate_collection), and a pointer would make that clear.
- **Carry-overs from round 2, unchanged:**
  - main1909 section 12 prints "-" for "vs held-out diff" (report.json holds `heldout_mean`).
  - calib1890: the B0 "baseline pool: none / as for B" line, co-occurrence rounding, per-arm style labels (PREREG 14.5), and the no_omr "removed corpus 2" note.
  - control: the H3/H6 "no" explanation.

**Not verifiable here:**
- the build-reference tag-check counts
- the h2_wnbd piece-level numbers
- the owner and director rulings themselves
- the S6 files' sha256 values and the report-facts sha256 (not in EVIDENCE)
- "177 of 181 batches"

---

## Round 4 (all reports)

### Fact-check, round 4 (narrow): v2 stage-5 final reports (main1909, calib1890, control)

Checked on 2026-12-02 with read-only file tools. I recomputed no hashes: every sha256 below was compared with `runs/factcheck/EVIDENCE.md` (generated 2026-12-02T01:42:11Z). Line numbers refer to the files as read for this check. Sources opened: `runs/factcheck/round3.md`, `runs/factcheck/EVIDENCE.md` (E1, E4, E11, E13), `eval/results/v2/{main1909,calib1890,control}/{report.md,report.json,README.md}` and `eval/src/mtselect/select.py`.

| # | check | status | evidence (file:line) |
|---|---|---|---|
| 1a | arm_c_s3_selected_pools: the reruns' arm C S3, main1909 | CONFIRMED | `eval/results/v2/main1909/report.md:98` reads "(no_omr, at the registered floors with the v2 selection: met by construction; arm_C_phase_one_rule, whose phase-one selection applies no coherence filter: not met in either experiment; strict_coherence floors: not met)". This matches `main1909/report.json`: sensitivities.strict_coherence.success.C S3 `false` (6258), no_omr `true` (7745), arm_C_phase_one_rule `false` (9243). |
| 1b | the same, calib1890 | CONFIRMED | `calib1890/report.md:98` has the same sentence. `calib1890/report.json`: strict_coherence `false` (6307), no_omr `true` (7787), arm_C_phase_one_rule `false` (9278). |
| 1c | the same, control | CONFIRMED | `control/report.md:39` has the same sentence and scopes it to the main1909 and calib1890 reports (the control has no arm C). |
| 1d | "no coherence filter in the phase-one selection" | CONFIRMED | `eval/src/mtselect/select.py:152-153` names the rule "phase one: NLL floor, then novelty" when `coherence` is None. Lines 161-167 apply the coherence floor only `if coherence`. Lines 207-219 set `coh` only with `--v2-filter` ("omit for the phase-one rule"). |
| 1e | Old wording gone | CONFIRMED | No file under `eval/` contains "as in no_omr and arm_C_phase_one_rule". The new sentence appears in `eval/v2/report_facts.json` and in all six published report files. |
| 2 | h4_blue_hash_seed "at most 1.02e-05" | CONFIRMED | `main1909/report.md:69`, `calib1890/report.md:69` and `control/report.md:58` read "at most 1.02e-05". EVIDENCE.md:381 (E11) gives a maximum of 1.0108355506022182e-05, which is below 1.02e-05. No file under `eval/` still contains "1.01e-05". |
| 3a | 402/422 difference stated as unexplained | CONFIRMED | `main1909/report.md:739`, `calib1890/report.md:776` and `control/report.md:60` read "402 records … that fact counts 422, and this report does not explain the 20-record difference". The 402 and the per-source counts remain UNVERIFIABLE (build reference file not read). |
| 3b | h2_wnbd_outlier names its populations | CONFIRMED (wording); numbers UNVERIFIABLE | `main1909/report.md:72`, `calib1890/report.md:72` and `control/report.md:62` say: "among arm A's 9,993 extracted pieces (all seeds, before the coherence and copy filters)", "in the 7,571-piece analysis population (1.563e+19 x 7,571 = 1.183e+23)", and "over the 9,993 extracted pieces without it the mean is 1.28 (median 1.24)". The 1.28/1.24 and the 9,993 are not in EVIDENCE. Note: the 1.28 is over the extracted population, not the analysed one, so it is not directly comparable with the corpus mean of 1.23. The text now says so. |
| 3c | S6 section heading | CONFIRMED | `main1909/report.md:734` and `calib1890/report.md:771` read "### Report facts for this section". No file under `eval/` still contains "Judge runs (mechanical". The control has no such subsection: its S6 section is one line (`control/report.md:249`). |
| 3d | `S3_note` in each sensitivity's success.C | CONFIRMED | main1909 `report.json:6266` (strict_coherence), `7753` (no_omr) and `9251` (arm_C_phase_one_rule), plus the primary at `9929`. calib1890 `report.json:6315`, `7795` and `9286`, plus the primary at `9957`. All read "not computed under the registered rule (unselected pools) (report fact arm_c_s3_selected_pools)". |
| 3e | README marks the s6refresh source rows | CONFIRMED | `main1909/README.md:11,13,15,17` and `calib1890/README.md:11,13,15,17` end with "S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)". The control has no s6refresh sources (none exist under `runs/report-v2-control*/s6refresh/`), so it has no such rows. |
| 4a | Checklist unchanged | CONFIRMED | `main1909/report.md:84-93` and `calib1890/report.md:84-93`: S1/S2/S5/H6 no x3; S3 A/B no, C "not computed under the registered rule"; S4 yes/yes/no; S6-auto not met x3; verdict "no elevation over its corpus and baselines" x3; verdict without the panel x3. The primary success blocks agree: main1909 `report.json:9890-9931`, calib1890 `report.json:9918-9959`. |
| 4b | S6 statuses and gate AUCs unchanged | CONFIRMED | main1909: `report.md:679` and 685-687 not met x3; gate V1 0.989 [0.963, 1] 26/60 and V2 0.915 [0.779, 1] 17/8 (697-698); arm rows 702-704 as in round 3; sensitivities not met x3 (840, 875, 910). calib1890: `report.md:717`; V1 0.988 [0.964, 1], V2 0.912 [0.773, 1] 17/7/1, Vcalib 0.974 [0.913, 1] 7/60/1 (735-737); arm rows 741-743 as in round 3; sensitivities not met x3 (873, 908, 943). control: `report.md:249`, not scored, as in round 3. |
| 4c | README "published at eval commit" = latest in E4 | CONFIRMED | All three README.md:8 give `477ba5b72e7a9c13e815159fd23bb15a8815b833`. This equals EVIDENCE.md:100 and the newest entry at 102 (2026-12-02T01:41:37Z). |
| 4d | README sha tables = E1 | CONFIRMED (against EVIDENCE) | **main1909**: README:25-26 merged 576616eb…/a8d8284f… and published 78cae7ee…/12fd611e… = E1:15-18; sources README:10,12,14,16 = E1:4,7,8,13. **calib1890**: README:25-26 = E1:19-22; sources = E1:5,9,10,14. **control**: README:20-21 = E1:23-26; sources README:10-12 = E1:6,11,12. **s6refresh rows**: all eight = EVIDENCE.md:749-756 (E13). |
| 4e | report_facts sha256 `184d4fb4…` (README.md:8 x3, report.json x3) | UNVERIFIABLE | Consistent across all six files, but not in EVIDENCE. |

## Required corrections

None of the round-4 items fails. Round 3's required correction 3 (release housekeeping) is still open:
- `FACT_CHECK.md` is still missing from `eval/results/v2/{main1909,calib1890,control}/`, although each README.md:3 says "The fact-check is `FACT_CHECK.md`".
- `eval/results/v2/` is still untracked: git status shows `?? eval/results/v2/`.

Publish this document there, commit, and then record the commit in E4 and the README (or state that the publish commit follows 477ba5b).


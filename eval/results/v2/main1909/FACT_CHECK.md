# Fact-check record: v2 stage-5 final report, main1909

Independent checks by a fact-checking agent with read-only file tools, before publication (2026-12-01/02). Each round checked the published files as they stood; the eval lane corrected the reports between rounds (eval commits listed in each round). Rounds 3 and 4 cover all three reports.

> Published as written by the checker, with one change: where a search-term list spelled out an infrastructure, machine-user, company or other-project name, the term is replaced by `[term withheld]`, and one sentence that quoted such a term and the ordinary word containing it now describes them instead (publication rule: public text never names them). Nothing else is edited.

---

## Round 1

### Fact-check: v2 stage-5 final report, experiment main1909 (published copies)

**What was checked:** the three published files: `eval/results/v2/main1909/report.md`, `eval/results/v2/main1909/report.json` and `eval/results/v2/main1909/README.md`.

**Sources opened (read-only, no shell):**
- `runs/factcheck/EVIDENCE.md` (E1-E10)
- `eval/v2/report_facts.json`
- `eval/v2/prereg.json` and `eval/v2/PREREGISTRATION.md` (sections 4.3, 6, 8-10.1, 14.3-14.5)
- `eval/src/mtselect/select.py` (`descriptors`)
- `eval/src/mteval/features/harmony.py` (`classify_bII7`, `blues_features`)
- `eval/src/mteval/theory.py` (`Chord`; `spells` built at lines 389-390)
- `eval/src/mteval/report.py` (secondary means 500-576, `cooccurrence` 232, `_classifier_entries` 265, `success_checklist` 876)
- `eval/src/mteval/report_v2.py`, `eval/src/mtjudge/s6.py` (`gate`, `s6_auto`, `s6_section`)
- `eval/src/mteval/classifier.py` (`feature_columns`)
- `eval/scripts/blue_tiebreak_bounds.py`
- `eval/results/v2/s6/main1909/README.md` and `key.json` (code and group fields only)
- `eval/results/s6_gate_v2/gate_judge1_main1909.json` and `gate_main1909.json`
- `eval/v2/PUBLICATION.md`

Verdicts: CONFIRMED / WRONG / UNVERIFIABLE. Line numbers are those of the files as read on 2026-12-02.

---

## A. Numbers

### A1. Success checklist (report.md:73-83 against report.json:9845-9884)

| row | report.md (A / B / C) | report.json | verdict | note |
|---|---|---|---|---|
| S1 | no / no / no | false ×3, `supported_H1_H5` [] | CONFIRMED | |
| S2 | no / no / no | false ×3 | CONFIRMED | A p vs held-out 0.586, B 1.000, C 0.893 (report.json:1393, 2471) |
| S3 | no / no / **yes** | false / false / true | CONFIRMED as rendered; **WRONG against the protocol for arm C** | The code compares arm C's *selected* pool (coherent share 1.0) with the *selected* null pools (all 1.0): report.json:2490-2498, report.py:889. prereg.json:283 (`s3_on`: "unselected pools (arm C's 10,000 pool vs the unselected null pools)") and PREREGISTRATION §4.3 (line 447) and §10.1 (line 571) require the unselected pools. The "yes" holds by construction. report.md §14 (line 954) says the opposite of what was computed. |
| S4 | yes / yes / no | true / true / false | CONFIRMED | 16-beat means: A 0.743, B 0.800, C 0.637. Held-out CI low ends: 0.647 (full) and 0.680 (copy-free). |
| S5 | no / no / no | false ×3 | CONFIRMED | No confirmatory arm lands beyond the endpoint, and H4 is not supported. |
| S6 | pending ×3 | "not computed here (human panel)" | CONFIRMED as a rendering; **misleading** | v2 replaces the panel with S6-auto (PREREGISTRATION §14 title; fact v2_verdict_key: "S6 = S6-auto"). No panel is pending. |
| S6-auto | not evaluable ×3 | "not evaluable" ×3 | CONFIRMED as rendered; **WRONG in substance** | See D1. Judge 1 passed its main1909 gate (eval/results/s6_gate_v2/gate_judge1_main1909.json:17-45), but the report recomputed the gate from a scores file with no V1/V2 pieces (report.json:10499-10527: n_pos 0, n_neg 0, AUC NaN). |
| H6 | no ×3 | false ×3 | CONFIRMED | |
| verdict without the panel | no elevation ×3 | "no elevation over corpus/baselines" ×3 | CONFIRMED | The §10.1 verdict key (`success[arm].verdict`) is not rendered anywhere in report.md. |

### A2. Hypotheses tables, confirmatory arms

| table | cells checked | verdict | evidence |
|---|---|---|---|
| Arm A, H1-H6 (report.md:95-100) | all 15 cells per row: model, corpus, diff, CI, Cliff's d, p, p Holm, best baseline, baseline mean, diff, CI, p Holm, supported | CONFIRMED (90/90) | report.json:1040-1345. `<0.001` is p_holm 0.0006, which is correct. |
| Arm B, H1-H6 (report.md:147-152) | same | CONFIRMED (90/90) | report.json:1434-1738. H2 p 0.002 (0.0016), p Holm 0.006 (0.0064). |
| Arm C, H1-H6 (report.md:251-256) | same | CONFIRMED (90/90) | report.json:2120-2425. The "corpus" column for C holds `heldout_sel`, as the subsection header states. |
| Secondary metrics A, B, C | every row | CONFIRMED | report.json secondary blocks. The H4 blue rates equal E10 "secondary report-v2-main1909" values (A blue_any 0.254937, corpus 0.114786, and so on). For arm C, "corpus mean" is the training corpus, not `heldout_sel`. The values are correct; the label could mislead. |
| n per arm (7571 / 7762 / 9450) | | CONFIRMED | report.json:1038, 1432, 2118 |

### A3. Spot checks in the other sections (all against report.json)

| section | values checked | verdict |
|---|---|---|
| Floors | coh_bar_validity 0.875; coh_groove_consistency 0.899 (0.89872) | CONFIRMED |
| Piece-length cap | 6 rows and their ids; quarters 5,798,000 … 1.043e9 (report.json:779-812) | CONFIRMED in value; **misleading format**: 8.364e+78 and 2.061e+20 are printed as 79- and 21-digit integers (report.md:352-353) |
| Arm C pools | all 9 rows: n kept and n coherent (57/57, 151/151, 146/145, 10000/9697, 146/141, 0/0, 9152/8548, 10000/9749, 1110/1065) and status | CONFIRMED (report.json:845-1034) |
| Co-occurrence A | model 0.1% (0.053%); held-out p 0.586; copy-free p 0.612; 8 baseline p values (0.872 … 0.888) | CONFIRMED. Shares of 0.035% and 0.072% print as 0.0% and 0.1%; two decimals would be clearer. |
| Co-occurrence C | shuffle_pitches_sel 2.8%, p 1.000; ckpt10_sel p 0.524; ckpt30_sel p 0.492 | CONFIRMED (report.json:2468-2489) |
| Coherence A | model 77.3%, held-out 85.6%, 8 baselines (31.8 … 80.5%) | CONFIRMED (report.json:1416-1428) |
| Copying | A 2.1% / 1 / 18.2; B 0.4% / 0 / 22; B0 4.1% / 1.33 / 12; C 5.5% / 0 / 197 (196.75) | CONFIRMED (report.json:633-657) |
| Originality | held-out 0.599 [0.567, 0.632] and 0.675 [0.647, 0.703]; copy-free 0.707 [0.68, 0.735]; A, B, B0 rows | CONFIRMED (report.json:4488-4567) |
| Trend | tritone slope +0.00116, endpoint 0.048, hi95 0.0489, n 8621; arms A 1729, B 1582, B0 1876, C 1664; nondiatonic B0 0.0342 [0.0336, 0.0349], 1965, beyond = yes; vdh C 0.616, n 412, 1909 | CONFIRMED (report.json:3310-3331, 3691-3730, 4107-4146, 4446-4479) |
| Classifiers | features: threshold 0.794, TPR 0.536, AUC 0.888, FPR 0.0461; model:A 4.4% / 0.237; model:C 41.5% / 0.555; random 32.0% / 0.627. Sequence: threshold 0.0911, AUC 0.929; model:B 19.9% / 0.0786; random 65.7% / 0.407 | CONFIRMED (report.json:4890-5022) |
| S6-auto arm rows | A median 1850 [1840, 1867.5], mean 1813.9, p Holm 0.598 / 1.000; B p Holm <0.001; C 1870 [1860, 1880], p Holm 0.006 / 0.996 | CONFIRMED as computed (report.json:10529-10613). The gate rows (V1/V2: nan, n 0) are WRONG in substance (D1). |
| S6-auto references | random 1917.7, median 1920; held-out 1806.4 [1785.5, 1824.6]; ckpt10_sel 1867.4 | CONFIRMED |
| Sensitivities | strict: n 4736 / 4536 / 8812, floors 0.975 / 0.925, A H1 −0.00464 [−0.0127, +0.00322], A H2 +4.61, p Holm 0.008. no_omr: n, removed 5/1/3. arm C phase-one rule: n C 8672 | CONFIRMED (report.json:5163-5252, 6187-6194, 7659-7749, 9142-9146) |
| Per seed | A s0 1509 / 77.7% / 6.52; A s1 9.45; C s1 H4 0.00053; C s4 H2 1.92 | CONFIRMED (report.json:2959-3227) |
| B vs B0 | H1 +0.0452 [+0.0234, +0.0676]; H3 −0.0248; H6 +0.0225 | CONFIRMED (report.json:3230-3308) |
| Ladder | 30m 0.5x step 1280, 0.4531 / 1.436 / 1.553; 1x 2561, 0.4024; 2x 5121, 0.3731; 100m 0.5x 3721, 0.3607 | CONFIRMED (report.json:10319-10375) |
| H2 secondary `h2_wnbd`, arm A | model mean 15626029238264363008 (report.md:110) | CONFIRMED (1.5626e19, report.json:1124). **Misleading**: printed as a 20-digit integer, and it reveals an extreme outlier in arm A that the report never mentions. |

---

## B. The new report facts (report_facts.json:101-149; report.md:68-69, 722-723, 859, 1079-1082)

### B1. arm_c_p1_overflow_guard

| claim | verdict | evidence |
|---|---|---|
| Added after sel-v2p1-calib1890-C-s0 failed with OverflowError at `float(piece.end)` in `descriptors` | CONFIRMED | Commit message 353bca6 (E4). Commit 13:10:10Z; C-s0 written 13:20:24Z (E5). |
| Such a piece is excluded like a piece without attacks; test added | CONFIRMED | select.py:75-78 returns None, like the n_att == 0 case at lines 68-69. E4 diffstat: test_protocol_guards.py +10. |
| Only that selection was rerun; 1 of 100 written after the guard | CONFIRMED | E5: "selections written after the guard commit: 1 of 100" |
| Applies only to the arm-C phase-one-rule sensitivity; the 99 other phase-one selections predate the guard | CONFIRMED | E5 |
| All v2-rule selections of the confirmatory reports predate the guard | CONFIRMED for main1909 arm C; UNVERIFIABLE for the null pools and calib1890 | report.md:30-46: arm C manifest commits run up to 2026-12-01T05:12:00Z. No timestamps for the other v2-rule selections are in the evidence. |
| Excluded exactly 1 piece, a calib1890 seed-0 pool piece that passed the NLL floor | CONFIRMED | E5: overflow_total 1, overflow_passing_nll_floor 1 |
| Same reference set (same ids sha256, n 15,778) | CONFIRMED | E5: C-s0 … C-s4 all e124293b9f817cdf (16-hex prefix shown), n 15778 |

### B2. s6_judge_runs_invalid

| claim | verdict | evidence |
|---|---|---|
| 1,720 runs required (181×5 + 163×5), all ended valid | CONFIRMED | E6: "valid 1720/1720"; valid records 905 + 815 |
| 12 invalid, all MISSING_CODE | CONFIRMED | E6: 12 invalid records, each "codes missing from the judge output". Note: these are 12 attempts on 11 batch-runs, and one record (calib1890 batch_0071 r3) missed 2 codes. |
| main1909 1 (batch_0056 r5); calib1890 11 with the listed batch/run pairs | CONFIRMED | E6 invalid records list; every pair matches |
| batch_0062: three attempts (r1 once, r5 twice) all missed QXGL | CONFIRMED | E6 |
| The batch file holds QXGL once, non-empty, among 16 distinct codes; no defect | CONFIRMED (structural checks only) | E6 line 164: 1 header, 16 code headers, 0 duplicates, 21 non-empty lines. "No defect" means these checks only. |
| Same batch file and same invocation for each repeat | CONFIRMED | RUNLOG "repeated unchanged"; key.json `invocation` field |

### B3. Operations items

| claim | verdict | evidence |
|---|---|---|
| ops_clf_sequence_restart: 09:47 UTC; 32-thread OpenBLAS pool in a 2-core job; no output written; caps at 2; e7f72b2 prints only; same code path, data, seed and hyperparameters | CONFIRMED | E6/E7 lane log line 501; E4 e7f72b2 (09:47:06Z, +15/−1) |
| ops_main1909_primary_restart: crash at 14:32:40 UTC reading a JSON-lines file with a .parquet name; cause was the pre-warm temp name | CONFIRMED | E7 line 515 and crash log tail |
| 217 non-parquet files, written 13:27-14:32 UTC | CONFIRMED | E7: 217 cache-named files, 217 non-PAR1, mtime 13:27:13-14:32:51 |
| Rerun from the start at 14:34:30, finished 21:34:44 UTC | CONFIRMED | E2: start 14:34:30, end 21:34:44 (exit 0); 25,214 s matches |
| "No input, rule or report code changed" | CONFIRMED | Fix was in the pre-warm script (E7) |
| "The quarantined files were deleted once this report was final" (also in ops_cache_integrity_pass) | **WRONG / premature** | EVIDENCE was generated 2026-12-02T00:45:33Z, after commit 3dd1651 (00:42:27Z), and still reads the quarantine directory with **222 files** (217 cache files plus 5 others). The director's ask (E7 line 516) was "log its file count and delete it"; the count 222 is not logged. |
| ops_report_workers: confirmatory reports 2 workers; sensitivities 2, 4 or 6 | CONFIRMED | E2 lines 42-49 and 74 |
| Worker identity test: w4 = w2 = 061dfc… = confirmatory control report | CONFIRMED | E3; E1 line 6 |
| Test ran "before the sensitivities were started at the higher counts" | UNVERIFIABLE | E3 has no timestamps |
| "this shows that the report stage is worker-invariant" | Overstated | Shown on the control report only. Typo: full stop missing before "Both runs". |
| ops_cache_integrity_pass: 23:06-23:23; 1,057 parquet, 0 invalid, no leftovers; 184 runs / 362 files; 15 recomputed, 10 equal; all 15 copy tables equal | CONFIRMED | E8: 23:06:30-23:23:30; 100 + 5 + 79 = 184; 362 files; copies true ×15; features true ×10 |
| The 5 unequal feature tables differ "only in the H4 blue-note columns, for 1-3 pieces each"; seed random.Random(20261201); "starts and ends with PAR1" | UNVERIFIABLE | Not in E8. All 5 unequal runs (calib1890 shuffle_pitches-s4, ngram4p-s3, ngram5-s3; control s1, s4) are in the E9 sensitive list, which is consistent with the claim. |
| "The same kind of difference appears in a feature file the calib1890 report wrote itself" | CONFIRMED | E8: base-v2-calib1890-ngram4p-s3 pre-warm wrote only copies, and its features compare unequal |
| Omission | — | E8's own last line is `RESULT FAIL`. The fact never states the pass's mechanical result before explaining it. |

### B4. h4_blue_hash_seed

| claim | verdict | evidence |
|---|---|---|
| Mechanism: the root spelling is taken from the first matching element of a frozenset, whose order follows the string hash seed | CONFIRMED | theory.py:195 (`spells: frozenset[tuple[str,int]]`), theory.py:389; harmony.py:292-295 (`root_sp[0]` from iterating `c.spells`, letter-step test) |
| "spells its root two ways (for example F# and Gb)" | Incomplete | E9 total: `pieces_with_3plus_root_spellings: 8`. Should read "two or more ways". |
| H3 is order-free | CONFIRMED | harmony.py:66-85: `classify_bII7` tests every root/seventh spelling pair and sets booleans. No other feature reads `spells` (only harmony.py:66, 67, 292). |
| Counts: 422 of 493,885; main1909 194 of 222,486; calib1890 221 of 221,156; control 5 of 10,000; build 2 of 40,243 | CONFIRMED (sensitive counts summed from E9 rows; the n values are consistent by sum, not individually evidenced) | E9 total line. "Pieces" counts rows per run: e.g. shuffle_bars_01087 appears in three main1909 runs, and the 2 build pieces are one record, omr:imslp-ia-9726acc2621a84d4:mvt3, in both experiments' training splits. |
| PYTHONHASHSEED 0-9 and both spelling orders; 0 values outside the realisations | CONFIRMED as method | E10: pieces 422, seeds 10, cached_not_among_realisations 0; bounds.py:52-53 (sorted ascending and descending). For the 8 pieces with 3+ root spellings, these 12 realisations are not guaranteed to cover every order. |
| One piece's value moves by at most 20 per 100 | CONFIRMED | E10 max 20.0 (gen-v2-calib1890-ckpt10-s0). "A very short piece" is not evidenced. |
| Secondary means move by at most 0.0012 | **WRONG (rounded down)** | E10: max 0.0012390 (calib1890 strict_coherence A blue_any, value − lo). Write "at most 0.0013" or "0.00124". It is measured from the reported value; the spread between realisations reaches 0.0021. main1909 alone: at most about 0.0005. |
| Features-classifier share does not move for model arms A, B, B0, C | CONFIRMED | E10 lines 557-667: model rows have zero width |
| Share moves by at most 0.0194, largest in n-gram groups | CONFIRMED (distance from the reported value) | calib1890 strict ngram3: 0.57282 − 0.5534. The spread between realisations reaches 0.025 (main1909 strict ngram4p). |
| "(n 119 to 270)" | **WRONG** | The n-gram groups whose share moves run from n 103 (main1909 strict ngram3p) and 110 (calib1890 strict ngram5p) to 284 (main1909 ngram5). Correct to "n 103 to 284". |
| At most 0.0054 in any other group | CONFIRMED | main1909 strict ckpt10: 0.20126 − 0.19587 |
| Mean score moves by at most 0.0077 | CONFIRMED | calib1890 strict ngram5p: 0.76498 − 0.7573 |
| Sequence classifier does not read the columns | CONFIRMED | report.py:280-283 (token input); classifier.py:43-44 (`features` reads `h4_*`) |
| Bounds cover "the section 15 features classifier" | Incomplete | The descriptive `clf_features_v142refs` sensitivity also reads `h4_*` (classifier.py:44), and E10 does not cover it. |
| Base-rate means move by at most 1.0e-05 | UNVERIFIABLE | Not in EVIDENCE |
| "No primary or verdict input reads these columns"; H4 primary is h4_12bar_any; blue rates are secondaries | CONFIRMED | prereg.json:143-152; harmony.py:244-257 (roots only); report.py:876-918 and cooccurrence at 232-240 read primaries, trend, coherence, originality and H4 support only |
| Citations: v2 section 6 = P1 section 5 primaries and secondaries; v2 §10.1 = P1 §10.1 | CONFIRMED | PREREGISTRATION.md:508-511, 562-566 |

---

## C. Sensitivity section

| item | verdict | evidence |
|---|---|---|
| arm_C_phase_one_rule shows the guard text | CONFIRMED | report.md:859; report.json carries the text twice (fact and sensitivity entry) |
| strict_coherence, no_omr and arm_C_phase_one_rule are all present | CONFIRMED | report.md:793, 824, 857; report.json:5163, 6635, 8118 |
| The "S6-auto status: not evaluable" lines in each sensitivity | WRONG in substance | Same cause as D1 |

## D. S6-auto section (report.md:663-725)

| item | verdict | evidence |
|---|---|---|
| D1. "Judges passing their validation gate: none"; V1/V2 AUC nan, n 0; "Verdict: not present"; every arm "not evaluable" | **WRONG** | The published gate (eval/results/s6_gate_v2/gate_judge1_main1909.json:17-45): judge 1 V1 AUC 0.989 [0.963, 1.0], n 26/60, passed; V2 0.915 [0.779, 1.0], n 17/8, passed; overall passed. PUBLICATION.md:19: "Judge 1 passed both experiments". The report's `s6_section` (s6.py:406-413) recomputes the gate from `V1:pos` etc. groups in the scores file, and that file held none. Under §14.3 and §14.5 judge 1 counts. Every arm then has `met` = false (medians 1850 / 1860 / 1870, none above 1910), so the expected status is "not met", not "not evaluable". The verdict is unchanged. The report also contradicts its own fact s6_judge2_failed_gate ("S6-auto rests on judge 1 alone"). |
| Invalid count and reason codes stated as mechanical facts | CONFIRMED | report.md:722. "No defect was found" is the only judgement, and it rests on the structural checks in E6. |
| Publication note's group list matches key.json | CONFIRMED | key.json: 700 codes, exactly arm:A, arm:B, arm:C, base:ckpt10, base:ckpt30, base:ckpt10_sel, base:ckpt30_sel at 100 each; no other group. batches.jsonl has 700 rows and judge1_runs.jsonl 3,500. |
| Omission | — | §14.3 asks for judge 1's year MAE (gate file: 37.4 years, n 111). Fact classifier_references_v142 says "the report gives the anchors' counts by source". Neither appears in report.md or report.json. |

## E. README.md provenance (against EVIDENCE E1)

| item | verdict |
|---|---|
| Source report runs/report-v2-main1909: 6b845674… | CONFIRMED (E1 line 4) |
| strict_coherence 4e2733a2…; no_omr c3bf41c0…; arm_C_phase_one_rule 7d621e20… | CONFIRMED (E1 lines 7, 8, 13) |
| Merged report.json ac6696e2… → published e028bcec… | CONFIRMED (E1 lines 15, 17) |
| Merged report.md ece43827… → published 0a144509… | CONFIRMED (E1 lines 16, 18) |
| report_facts.json sha256 17621ca7… | CONFIRMED against report.json:10846-10849; UNVERIFIABLE against the file itself (no shell) |
| "Merged and published at eval commit 3dd1651…" | Commit CONFIRMED (E4). Caveat: the git status snapshot shows `eval/scripts/publish_v2.py` modified and uncommitted, and `eval/results/v2/` untracked. |
| Paths redacted: 363 / 56 | UNVERIFIABLE |

## F. Wording

| check | verdict |
|---|---|
| Company names, personal names, machine or home paths in report.md, report.json, README.md | None found. The only grep hit was "draws". Names present are historical sources and composers (Hubbard, Creighton, Densmore, Scriabin, Joplin), and paths use lane prefixes only. |
| Stale string in a published file | report.md:21 and report.json:3 say the prereg is "not frozen; the director freezes it…" while provenance says the protocol was verified and frozen (4f61394). |
| Interpretive claims the evidence does not fully support | "the report stage is worker-invariant" (one report tested); "differ only in the H4 blue-note columns, for 1-3 pieces each" (not in the evidence); "(a very short piece)"; "were deleted" (contradicted at evidence time) |
| Protocol placement | §10.1: the replication statement comes "before any other result". The report puts it in section 15, after every result. |

---

## Required corrections

1. **S6-auto (WRONG).** Feed judge 1's gate scores (V1/V2 groups) into `report-v2 --s6-scores`, or attach the published gate result. Then re-render:
   - the checklist S6-auto row and report.md §11 ("judges passed: judge1"; expected status "not met" for A, B and C);
   - the S6 lines in each sensitivity;
   - report.md §16.
   Also report judge 1's year MAE, and the anchors' counts that fact classifier_references_v142 promises.
2. **Arm C S3 (WRONG against prereg.json selection.s3_on and §4.3/§10.1).** It was computed on selected pools (100% vs 100%). Either recompute it on the unselected 10,000 pools, or add a dated deviation fact and change the report.md §14 row, which claims the unselected comparison.
3. **h4_blue_hash_seed fact:**
   - change "n 119 to 270" to "n 103 to 284";
   - change "at most 0.0012" to "at most 0.0013 (0.00124)";
   - say that "moves by" is measured from the reported value (the spread between realisations is up to 0.0021 for secondary means and 0.025 for shares);
   - change "two ways" to "two or more ways", and disclose the 8 pieces with 3+ root spellings, where ascending/descending order plus 10 seeds is not exhaustive;
   - note that the clf_features_v142refs sensitivity is not covered by the bounds;
   - say that the "2 build pieces" are one record in two training splits;
   - add the base-rate 1.0e-05 bound to the evidence, or drop it.
4. **"The quarantined files were deleted"** (ops_main1909_primary_restart and ops_cache_integrity_pass). Evidence from 00:45:33Z still shows the directory, with 222 files. Delete them first, then state the time and the count (222 = 217 cache files + 5 others), or reword to future tense.
5. **ops_cache_integrity_pass:** state the pass's mechanical result (`RESULT FAIL`: 5 of 15 feature tables unequal) before the explanation. Add the column and piece-level diff ("only H4 blue-note columns, 1-3 pieces") and the sample seed to the evidence pack.
6. **ops_report_workers:** add the missing full stop before "Both runs". Limit "worker-invariant" to the control report. Add a timestamp for the identity test, or drop "before the sensitivities were started".
7. **Checklist S6 row "pending" is misleading:** v2 has no human panel (S6 = S6-auto). Render the §10.1 `verdict` key as well.
8. **Move the replication statement** before the other results (§10.1), or record why it is not there.
9. **Rendering:** print the piece-length cap values and `h2_wnbd` (arm A 1.56e19) in scientific notation, and add a note on the arm A h2_wnbd outlier.
10. **Replace the stale "not frozen" prereg_version string** in the published report.
11. **README:** after the fixes, re-run the publish step from committed code (publish_v2.py is currently modified and uncommitted), commit `eval/results/v2/`, and update every sha256 in README.md and in E1.

---

## Round 2

### Fact-check, round 2: v2 stage-5 final report, experiment main1909 (published copies)

**Files checked:** `eval/results/v2/main1909/report.md`, `eval/results/v2/main1909/report.json`, `eval/results/v2/main1909/README.md`, `eval/results/v2/s6/main1909/README.md` (plus `key.json` and `judge1_runs.jsonl` in the same folder).

**Sources opened (read-only file tools, no shell):**
- `runs/factcheck/main1909-round1.md`
- `runs/factcheck/EVIDENCE.md` (E1-E13)
- `runs/factcheck/s6_excerpt_check.json`
- `eval/results/s6_gate_v2/gate_judge1_main1909.json` and `gate_judge1_calib1890.json`
- `eval/v2/prereg.json` (`selection_C.s3_on`) and `eval/v2/PREREGISTRATION.md` (lines 447-448, 571, 933)
- `eval/src/mtselect/select.py`
- `eval/src/mteval/report.py` (`arm_C_pools`, lines 436-491)
- `eval/src/mteval/report_v2.py` (`s6_refresh_checks`, `apply_s6`, lines 497-552)
- `eval/src/mteval/render_v2.py` (line 430)
- `eval/src/mteval/cli.py` (lines 621, 675-677)
- `eval/src/mtjudge/s6.py` (line 525)
- `eval/results/v2/calib1890/report.json` (`success`)
- the git log at the start of this check (commits ad8e961, d835949, b0331cb)

Verdicts are CONFIRMED / WRONG / UNVERIFIABLE. Line numbers refer to the files as read on 2026-12-02. I could not compute sha256 values (no shell), so file hashes are checked against EVIDENCE only.

---

## 1. Round-1 required corrections

| # | round-1 ask | status | evidence |
|---|---|---|---|
| 1 | S6-auto: use judge 1's gate; re-render the checklist, section 12, the sensitivities' S6 lines and section 16; report judge 1's year MAE and the anchors' counts | **Mostly resolved; two parts still open** | Resolved: gate, `judges_passed` and statuses (section 2 below); the sensitivity lines (report.md:833, 866, 899); section 16 (report.md:976-980, "not met"). **Open:** (a) judge 1's year MAE (gate file: `year_mae` 37.37, n 111) is still missing from report.md and report.json, and no fact says why. (b) The anchors' counts by source, which fact classifier_references_v142 promises (report.md:56), are still missing. (c) report.md:675 still prints "Verdict: **not present**" under the S6-auto heading. The cause: render_v2.py:430 prints `s6.get('verdict', 'not present')`, and `s6_auto` has no `verdict` key (report.json:10545-10921). Printed next to three "not met" statuses, it reads as if the S6 result were missing. |
| 2 | Arm C S3 computed on selected pools | **Resolved (disclosed)** | Deviation arm_c_s3_selected_pools (report.json:10138-10148; report.md:94); checklist cell (report.md:82) equals `cell.text`; changes note arm_c_s3_changes_note (report.md:970). Section 3 below has the detail. |
| 3 | h4_blue_hash_seed wording and bounds | **Resolved, one rounding error** | "n 103 to 284" CONFIRMED (E10:704 n 103; E10:711 n 284). "at most 0.00124" CONFIRMED (E10 max 0.0012390). "measured from the reported value" stated. "two or more ways" and the 8 pieces with 3+ spellings are disclosed. The clf_features_v142refs gap is disclosed. "one record counted in both experiments' training splits" CONFIRMED (E10:397-398). Base-rate bound: the evidence is now in E11 (`1.0108355506022182e-05`), but the text says "at most 1.0e-05", **below the measured maximum** (**WRONG**, rounded down, the same pattern as round 1's 0.0012). Share bound "at most 0.0195": the exact value is 4/206 = 0.01942 (E10:639), so 0.0195 is a valid, conservative upper bound. CONFIRMED. |
| 4 | "quarantined files were deleted" | **Resolved; one detail UNVERIFIABLE** | Now future tense: "kept until this report is final and then deleted". 222 is CONFIRMED (E7, E11: "222 files"). "**the 217 cache files and 5 logs**": E7 names only one log ("with the crash log"), and no evidence says the other 5 files are logs. UNVERIFIABLE. |
| 5 | Integrity pass: state the mechanical result; add evidence | **Resolved** | "the scripted check … returned FAIL" (report.md:1093). E11 adds the per-column diffs and `sample_seed` 20261201. |
| 6 | ops_report_workers | **Resolved** | Full stop fixed. "worker-invariant" is now limited to the control report. Timing CONFIRMED: idtest-w2 report.json 17:55:12Z, first sensitivity launch 17:57:01 UTC at 4 cores (E11, E2:49, E2:74). |
| 7 | S6 row "pending"; render the section 10.1 verdict | **Resolved** | report.md:85 "replaced by S6-auto"; report.md:87 verdict row equals `success[arm].verdict` (report.json:9890, 9903, 9916). |
| 8 | Replication before results | **Resolved** | Section 3 (report.md:72-74) now comes before the checklist and every result. |
| 9 | Scientific notation; note on the arm A h2_wnbd outlier | **Partly open** | Notation done (report.md:120 `1.563e+19`; 362-364 `8.364e+78`, `2.061e+20`, `1.043e+09`). **Still no note** on the outlier: arm A mean 1.56e19 against corpus 1.23 and B/B0/C at 0.84-1.54. |
| 10 | Stale "not frozen" prereg_version string | **Open** | report.md:21 and report.json:3 still say "not frozen; the director freezes it …", while provenance reads "protocol verified yes; freeze commit 4f61394". No report fact explains the difference. |
| 11 | Publish from committed code; commit `eval/results/v2/`; update sha256s | **Partly open** | Published at b0331cb, a committed eval commit (E4:100, 01:14:10Z). The README sha256s match E1 (merged 2e24cb0e… / 4cd7df11…, published 768c1179… / ec1ede3e…) and E13 (the four s6refresh reports). CONFIRMED against EVIDENCE; I could not hash the files themselves. **Open:** the git status at the start of this check shows `eval/results/v2/` untracked. The README's "The fact-check is `FACT_CHECK.md`" (README.md:3) points to a file that does not exist yet. |

## 2. D1: the S6-auto section and the deviation s6_gate_collection

| claim | verdict | evidence |
|---|---|---|
| Section 12 gate: V1 AUC 0.989 [0.963, 1], n 26/60, passed; V2 0.915 [0.779, 1], n 17/8, passed; overall passed | CONFIRMED | report.md:689-694; report.json:10557-10593 equals gate_judge1_main1909.json:17-45 key by key (auc, ci_lo, ci_hi, n_pos, n_neg, n_recognised_excluded, passed, rule) |
| Judges passed: `judge1` | CONFIRMED | report.md:677; report.json:10903-10905 |
| Status A/B/C "not met" | CONFIRMED | report.json:10898-10902; arm rows have `met` false and medians 1850 / 1860 / 1870, none above 1910 (report.json:10601-10661) |
| Checklist S6-auto row: not met ×3 | CONFIRMED | report.md:86; report.json:9889, 9902, 9915 |
| Verdict row: "no elevation over its corpus and baselines" ×3 | CONFIRMED | report.md:87; report.json:9890, 9903, 9916. No hypothesis H1-H6 is supported in any arm, so v2_verdict gives this wording. |
| Sensitivities: "S6-auto status: arm A not met, arm B not met, arm C not met" (strict_coherence, no_omr, arm_C_phase_one_rule) | CONFIRMED | report.md:833, 866, 899; E12 assertions for all three reruns ("status {'A': 'not met', …}") |
| Scores sha256: main1909 fdc2b6d3…04a3, calib1890 9e3e33fc…d42f | CONFIRMED | E12:386-387 (`scores_*.gate_scored.json`); report.json:10906 `scores_sha256` equals the main1909 value |
| Old scores file held no gate keys | CONFIRMED | E12:388 ("old … groups with V-sets: [] \| new: ['V1:neg', 'V1:pos', 'V2:neg', 'V2:pos']") |
| Commits ad8e961 (s6-collect `--judge1-gate/--judge1-scored`, `report_v2.apply_s6`, `report-v2-s6-refresh`) and d835949 (sorted gate ids, so the bootstrap CI reproduces the gate) | CONFIRMED against the git log; **not in E4** | Git log messages match. Code exists: cli.py:621, 675-677; report_v2.py:524; s6.py:525. E4 lists neither commit. |
| "only the S6-auto block (s6_auto, each arm's S6_auto status and verdict) was recomputed"; "every other key of every report is unchanged" | CONFIRMED | report_v2.py:497-507 (`strip` drops exactly those keys, then compares canonical JSON); E12: "report.json outside the S6 block identical: True" for all 8 reports |
| "the recomputed gate equals the published gate record exactly (AUC, CI, n and pass for every set)" | CONFIRMED | report_v2.py:512-520; E12 "gate equals … True" ×8 |
| "judge 1's per-arm rows and references are unchanged"; "no verdict changes" | CONFIRMED | E12 ("judge-1 arm rows and references identical: True; verdicts unchanged: True") ×8; `refreshed.previous_status` "not evaluable" ×3 (report.json:10913-10920) |
| "two confirmatory reports and their six sensitivity reruns" | CONFIRMED | E12 lists 2 primaries + 6 sensitivities |
| "Judge 1 had passed its gate for both experiments" | CONFIRMED | gate_judge1_main1909.json:45; gate_judge1_calib1890.json:62 |
| "S6-auto is 'not met' for arms A, B and C in both experiments" | CONFIRMED | E12; calib1890 report.json:9917, 9930, 9943 |
| "Verdict: **not present**" (report.md:675) | **WRONG in presentation** | A render default for a missing key (render_v2.py:430), not a result. See required correction 1. |

## 3. S3 for arm C

| claim | verdict | evidence |
|---|---|---|
| Cell: "not computed under the registered rule (unselected pools)" | CONFIRMED | report.md:82 equals report.json:10145 |
| "The report code compared the selected arm C pool with the selected null pools" | CONFIRMED | report.json:2490-2498 (`coherence_ok_share` 1.0; every `_sel` baseline 1.0) |
| "every selected pool passes the coherence floor by construction (v2 selection keeps only coherent pieces)" | CONFIRMED | select.py:162-166 skips any piece with `not c["ok"]` (coherence floor + voice bound from the frozen numbers, select.py:219) before the NLL floor and novelty. The report refuses unless its floors equal the frozen numbers (fact v2_floors_non_omr_fix). Pools table: every gap between n kept and n coherent equals the copy-disqualified count (ngram5_sel 146→145 at 0.7%; shuffle_pitches_sel 146→141 at 3.4%; shuffle_bars_sel 10000→9697 at 3.0%; ckpt10_sel 9152→8548 at 6.6%; ckpt30_sel 10000→9749 at 2.5%; heldout_sel 1110→1065 at 4.1%; report.md:372-382 against 476-500), and `n_coherent` is counted after the copy rule (report.py:443-448, 487). |
| "so that comparison is always met" | CONFIRMED at the registered floors | It holds because selection and report use the same frozen floors. Under the strict_coherence floors the same selected-pool comparison gives `false` for C, so "always" applies to the registered floors only. |
| Registered rule: "arm C's unselected 10,000-piece pools with the unselected null pools" (prereg.json selection_C s3_on; sections 4.3 and 10.1) | CONFIRMED | prereg.json:283; PREREGISTRATION.md:447-448, 571 |
| "No verdict depends on it: arm C meets neither S1 nor S2 in either experiment" | CONFIRMED | main1909 report.json:9906-9908; calib1890 report.json:9934-9936. The section 10.1 verdict needs all six criteria. |
| Changes note arm_c_s3_changes_note | CONFIRMED | report.md:965, 970; report.json:10150-10155 |

## 4. Success checklist against report.json `success` (report.md:78-89; report.json:9878-9918)

| row | A | B | C | verdict |
|---|---|---|---|---|
| S1 | no / false | no / false | no / false | CONFIRMED |
| S2 | no / false | no / false | no / false | CONFIRMED |
| S3 | no / false | no / false | "not computed under the registered rule" / **true** | CONFIRMED as overridden. The md cell comes from the dated deviation's `cell` field. report.json `success.C.S3_coherence_not_below_baselines` still reads `true`, and nothing in the success block points to the override (see the additional findings). |
| S4 | yes / true | yes / true | no / false | CONFIRMED |
| S5 | no / false | no / false | no / false | CONFIRMED |
| S6 | "replaced by S6-auto" / "not computed here (human panel)" | same | same | CONFIRMED as a rendering (the v2 key is S6_auto) |
| S6-auto | not met | not met | not met | CONFIRMED |
| verdict | "no elevation over its corpus and baselines" | same | same | CONFIRMED |
| H6 | no / false | no / false | no / false | CONFIRMED |
| verdict without the panel | "no elevation over corpus/baselines" | same | same | CONFIRMED |

## 5. Publication note (s6_publication_scope) and the S6 README

| claim | verdict | evidence |
|---|---|---|
| Files shipped: key.json, judge1_runs.jsonl, README.md; no batches.jsonl | CONFIRMED | Directory listing of `eval/results/v2/s6/main1909/` |
| Groups arm:A/B/C, base:ckpt10, base:ckpt30, base:ckpt10_sel, base:ckpt30_sel, 100 each; 700 codes | CONFIRMED | key.json: 700 `group` entries, every one in the 7 published groups; arm:A 100, base:ckpt10_sel 100 (counted) |
| Judge-1 rows 3,500 = 700 × 5; model id claude-opus-5-5 | CONFIRMED | judge1_runs.jsonl: 3,500 rows; E6 |
| "700 of the key's 2886 (in 177 of 181 batches)"; full key sha256 93bde2ce… | UNVERIFIABLE | The full key is held. 181 batches matches key.json `n_batches`. |
| No dropped-group codes in the main1909 files | CONFIRMED | No QXGL, MKNF or WPFP in `eval/results/v2/s6/main1909/`. No 4-letter code inside any `recognised_text` in main1909 judge1_runs.jsonl. |
| "Two of their codes are named in text: QXGL … and MKNF …, which judge 1's free-text recognised field mentions in two published calib1890 rows" | CONFIRMED | calib1890 judge1_runs.jsonl:1944, 1959 (MKNF, together with GKUO, a published arm:B code). Every other code named in calib1890 `recognised_text` (PSIF, LUGE, CMVR, ARUG, ABFJ) is in the published calib1890 key. |
| "2 excerpts carry a 4-bar copied span against the training split" | CONFIRMED in count; **imprecise in the main1909 report** | s6_excerpt_check.json: calib1890 `excerpt_copy_span_ge_4_bars` 2 (max 4.0 bars); main1909 0 (max 3.83). The S6 README says "(calib1890)". The report fact names no experiment, so a reader of the main1909 report would take it as main1909. |
| "6 carry prose lines" (report fact); "6 (4 main1909, 2 calib1890) with prose lines" (S6 README) | **WRONG (metric mislabelled)** | 4 and 2 are `excerpt_prose_flagged_3plus_lines`. `excerpts_with_any_prose_line` is 6 (main1909) and 3 (calib1890), so 9 excerpts carry at least one prose line. Correct to "6 flagged with three or more prose lines (4 main1909, 2 calib1890); 9 with at least one prose line (6, 3)". |
| Samples sentence (README.md:30; fact v2_samples_held) | CONFIRMED (consistent) | report.json:10301 |
| Who held the excerpts | **Inconsistent** | S6 README:9 "director's rule, 2026-12-02"; fact v2_samples_held: "owner ruling, 2026-12-02" for the same holding of the S6 excerpt texts |
| `sample_id` resolvable via `eval/results/v2/frozen/` | CONFIRMED | Freeze copies exist for gen-v2-main1909-{A,B,ckpt10,ckpt30}-s* and sel-v2-main1909-{C,ckpt10C,ckpt30C}-s*, the pools named in key.json |

## 6. h4_blue_hash_seed and the operations items

| claim | verdict | evidence |
|---|---|---|
| h4: counts 194/222,486; 221/221,156; 5/10,000; 2/40,243 (one record); 23 unanalysed | CONFIRMED | E9 total (`sensitive` 422, `errors` 23); E10:397-398 |
| h4: 0 exceptions; 8 pieces with 3+ spellings not exhaustive | CONFIRMED | E10:395; E9 total |
| h4: per piece ≤ 20; secondary means ≤ 0.00124; share ≤ 0.0195 (exact 0.01942); n 103-284; other groups ≤ 0.0054; mean score ≤ 0.0077; model arms unchanged | CONFIRMED | E10 |
| h4: base-rate means "at most 1.0e-05" | **WRONG (rounded down)** | E11: 1.0108e-05. Write "at most 1.01e-05". |
| ops_clf_sequence_restart | CONFIRMED | E6/E7:501; E4 e7f72b2 |
| ops_main1909_primary_restart: 14:32:40; 217 files, 13:27-14:32 UTC; rerun 14:34:30-21:34:44; checked fix; future-tense deletion; 222 | CONFIRMED | E2:30-31; E7:515-516, 177-178; E11 |
| "(222: the 217 cache files and **5 logs**)" | UNVERIFIABLE | E7 mentions one crash log. Nothing identifies the other 5 files. |
| ops_report_workers: timing, sha 061dfc…, scope "on the control report" | CONFIRMED | E1:6; E3; E11; E2:49 |
| ops_cache_integrity_pass: 23:06-23:23; 1,057 files, 0 invalid; 184 runs / 362 files; seed 20261201; 15/15 copies equal; 10/15 features equal; FAIL stated | CONFIRMED | E8; E11 |
| "the other 5 differ only in the H4 blue-note columns, for 1-3 pieces each" | CONFIRMED | E11: shapes and columns equal, no dtype diffs; differing columns are only `h4_blue*`; `h4_blue_any` differs in 2, 3, 1, 1, 1 rows |
| "recomputing those pieces under fixed hash seeds reproduces both values" | CONFIRMED by inference | All 5 runs have 0 pieces with 3+ root spellings (E9:225, 230, 242, 316, 317). Both spelling orders were computed (E10), so every possible value is a computed realisation. The largest per-piece diffs in E11 are within E9's per-run maxima. |
| "starts and ends with PAR1 and reads whole"; "a superset of those the reports read" | UNVERIFIABLE (method) | E8 gives only "parquet 1057, invalid 0" |

## 7. Wording

| check | verdict |
|---|---|
| Company names, personal names, machine or home paths in the four files | None found. A grep for the company, home-path, host, registry and owner-name patterns finds nothing in `eval/results/v2/main1909/` or `eval/results/v2/s6/`. The one hit for a cloud-provider pattern is inside an ordinary English word (report.md:566). Paths carry lane prefixes only. |
| Claims beyond the evidence | Three: "5 logs" (section 6), "6 carry prose lines" (section 5), "at most 1.0e-05" (section 6). One misleading render: "Verdict: not present" (section 2). |
| Stale or contradictory strings | "not frozen" prereg_version (report.md:21; report.json:3) |

---

## Additional findings (gaps not in the claims)

1. **Section 2 hides the new deviations.** Section 2 promises report facts "deviations first" but lists one deviation (report.md:52). Three deviations dated 2026-12-02 appear only elsewhere: s6_gate_collection (section 12), arm_c_s3_selected_pools (section 4), arm_c_s3_changes_note (section 15). The same goes for s6_judge_runs_invalid, s6_publication_scope and the ops facts. Someone reading section 2 for deviations misses the two most important ones.
2. **The S3 override exists only in report.json `report_facts`.** `success.C.S3_coherence_not_below_baselines` is still `true` (report.json:9909), and so is the no_omr sensitivity's (report.json:7741), which was also computed on selected pools. A JSON consumer reading `success` sees "met". The deviation text does not say that the sensitivity reruns' arm C S3 values were computed on selected pools too: no_omr gives true; strict_coherence gives false at its stricter floors.
3. **Dates on edited facts.** s6_publication_scope (dated 2026-12-01) now contains decisions from 2026-12-02 (excerpts held; QXGL/MKNF disclosed). Commit 56670e0 records these as pre-publication wording corrections, which is acceptable. A "(revised 2026-12-02)" tag would make it traceable.
4. **Section 12 arm rows.** "vs held-out diff" and its CI print "-" although report.json holds `heldout_mean` (1806.37). The p values are given; the difference is not.

## Required corrections

1. **report.md:675 "Verdict: not present"** (render_v2.py:430). Render the S6 verdict line only when `s6_auto.verdict` exists, or replace it with the status summary. As printed it contradicts the "not met" statuses.
2. **Judge 1's year MAE and the anchors' counts.** Report the year MAE (37.4 years, n 111, gate file) and the anchors' counts by source that fact classifier_references_v142 promises. If they are deliberately left out, add a dated fact that says so.
3. **"not frozen" prereg_version** (report.md:21, report.json:3). Replace it, or add a fact explaining why the string differs from "protocol verified yes / freeze commit 4f61394".
4. **Arm A h2_wnbd outlier.** Add a note: mean 1.563e+19 against corpus 1.23, driven by extreme values. Say what it means for the H2 secondary.
5. **h4_blue_hash_seed.** Change "at most 1.0e-05" to "at most 1.01e-05" (E11: 1.0108e-05).
6. **Prose counts.** In s6_publication_scope and `eval/results/v2/s6/main1909/README.md`, change "6 carry prose lines" to "6 flagged with three or more prose lines (4 main1909, 2 calib1890); 9 with at least one prose line (6 main1909, 3 calib1890)". In the report fact, add that the 2 excerpts with a 4-bar copied span are calib1890 (main1909: 0, max 3.83 bars).
7. **"5 logs"** in ops_main1909_primary_restart. Either list the 5 non-cache files in EVIDENCE or write "5 other files".
8. **Section 2 pointer.** Add one line listing the deviations and facts shown in sections 4, 12, 15 and 19, so that "deviations first" holds.
9. **Who held the excerpts.** Make the S6 README ("director's rule") and fact v2_samples_held ("owner ruling") agree.
10. **Release housekeeping.**
    - Commit `eval/results/v2/` (untracked at the start of this check).
    - Publish this document as `eval/results/v2/main1909/FACT_CHECK.md`, as README.md:3 promises.
    - Add commits ad8e961 and d835949 to EVIDENCE E4.
    - If any file above changes, re-run the publish step from committed code and update the sha256 values in README.md and E1.
11. *(recommended)* In report.json, add a pointer next to `success.C.S3_coherence_not_below_baselines` (primary and no_omr) to the deviation arm_c_s3_selected_pools. State in the deviation that the sensitivity reruns' arm C S3 values were also computed on selected pools.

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


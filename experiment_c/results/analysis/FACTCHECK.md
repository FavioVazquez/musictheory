# Fact-check of Experiment C's final report

Agent: `fact-checker` (model fable), run by lane expc on 2026-12-01 (director's instruction: the fact-check of the
verdict text may use fable). Round 1 checked the first rendering of `REPORT.md`; its required corrections were applied in
`scripts/write_report.py` and the report re-rendered from the same `report.json`; rounds 2 and 3 checked the changed
text.
Both rounds are copied verbatim below, except that this machine's absolute paths are shortened to `experiment_c/` and the scratch file is named generically. The checker had read-only file tools (no shell); git facts came from a file of
`git log` / `git diff` output written for it.

---

## Round 1 (first rendering)

# Fact-check of experiment_c/REPORT.md (Experiment C final report)

Base: experiment_c. Sources opened: REPORT.md, results/analysis/report.json (all 3,943 lines), PREREGISTRATION.md (incl. Amendments 1-2), prereg.json, amendments.json, src/expc/analysis.py, scripts/write_report.py, RUNLOG.md (lines 232-398, all 2026-12-01 sections), the four selection.json files named in disclosure 3, and a git-facts file (git log / git diff output written for the checker). Globbed (not opened) results/analysis/, results/frozen/, scripts/precompute_features.py, runs/analysis/PLAN-final.json for existence.

## A. Per-claim verdicts

### A1. Numbers (REPORT.md vs report.json) — every cell checked, not sampled

| # | Claim (REPORT.md) | Verdict | Evidence |
|---|---|---|---|
| 1 | Line 3: amendments sha `f658cce4...`, prereg sha `76b46d79...` | CONFIRMED | report.json lines 5-6; analysis.py:61 PREREG_SHA256 |
| 2 | Line 4: report.json sha256 `feb79cee...` | UNVERIFIABLE | No hashing tool available (Bash disabled). write_report.py:155 computes it from the copied file; low risk |
| 3 | Verdict table (lines 14-16): headline / R / N wording and "criteria met" for A, C, CN | CONFIRMED | arms.A.headline (json 1468-1477), A.R/N.criteria (587-593, 1185-1191); arms.C.headline (2677-2686), C criteria (1797-1803, 2394-2400); arms.CN.headline (3882-3889), CN criteria (3004-3010, 3599-3605). "S2c, S4c, S5c; S4c, S5c" for CN matches CN.N.S2c=false |
| 4 | Line 18 S3c note | CONFIRMED | report.json line 4 S3c_note, verbatim |
| 5 | A-R counts (line 24): 4,875 / 6,000 / 58 / 0 / 2,791 | CONFIRMED | json 271-275 |
| 6 | A-R target table (lines 39-46), all 8 rows x 9 columns | CONFIRMED | json 289-475, 595-603. E.g. c_drum_bass diff 0.006790667 -> 0.0068, CI [0.0022009, 0.0111363], p_holm 0.00079992 -> 8.00e-04; best shuffle_bars 0.0099403 [0.0058084, 0.0142038]; gap 0.083254 -> 0.083 |
| 7 | A-R S2c (line 48), S3c (49), S4c (50), S5c (51), baselines (52) | CONFIRMED | json 545-586, 3893-3909 (S4c A|R mean 0.7495, c_test|R [0.64676, 0.70675], n 123), 477-541, 276-288. Note random is correctly absent from S2c p list (n=2 < 100) |
| 8 | A-N counts (line 56): 5,179 / 58 / 0 / 2,994 | CONFIRMED | json 870-874 |
| 9 | A-N target table (lines 71-78) | CONFIRMED | json 886-1072, 1193-1201. c_broken_chord diff -9.66e-05 rendered "-9.660e-05" and gap -7.90e-04 follow write_report.py:45-46 (abs < 10^-nd -> sci) |
| 10 | A-N S2c/S3c/S4c/S5c/baselines (lines 80-84) | CONFIRMED | json 1142-1184, 3899-3915, 1074-1137, 875-885 |
| 11 | A exploratory (lines 88-91): print-dated S2c 0.092 vs 0.068 (p 0.001); supported c_alberti, c_broken_chord; late none; equivalent years 1645/1622/1719/1381/1569/1454/1479/1557; strata 155/68/2,475/2,174; c_period4 0.1897 | CONFIRMED | json 605-866 (c_drum_bass print-dated supported=false because ci_lo -0.0001 < 0, json 700-703) |
| 12 | C-R counts (line 97): 5,915 / 85 / 0 / 81 | CONFIRMED | json 1483-1487 |
| 13 | C-R target table (lines 112-119) | CONFIRMED | json 1503-1689, 1805-1813. c_parallel_period vs ref 0.097992 [0.038132, 0.151648] p_holm 0.0013999 -> 0.001; best shuffle_bars 0.124217 [0.086551, 0.151266]; gap 1.782 |
| 14 | C-R S2c/S3c/S4c/S5c/baselines/dropped (lines 121-126) | CONFIRMED | json 1759-1796, 3917-3921 (C|R 0.70905), 1691-1754, 1488-1502, plan.dropped_empty_baselines.C (251-257) |
| 15 | C-N counts (line 130): 5,330 / 85 / 0 / 81 | CONFIRMED | json 2080-2084 |
| 16 | C-N target table (lines 145-152) | CONFIRMED | json 2100-2286, 2402-2410. c_parallel_period p_holm 0.048295 -> 0.048, ci_lo 0.0023 > 0 -> supported yes (correct per analysis.py:219) |
| 17 | C-N S2c/S3c/S4c/S5c/baselines/dropped (lines 154-159) | CONFIRMED | json 2356-2393, 3923-3927, 2288-2351 (c_mel_acc_contrast ci_lo 3.498e-05 > 0 and p_holm 0.036 -> supported; 4 late targets), 2085-2099 |
| 18 | C exploratory (lines 163-166) | CONFIRMED | json 1815-2076 (3510, 2252, 2699 etc.; strata 551/223/2,918/2,223; c_period4 0.1498) |
| 19 | CN-R counts (line 172): 5,676 / 64 / 0 / 78 | CONFIRMED | json 2692-2696 |
| 20 | CN-R target table (lines 187-194) | CONFIRMED | json 2712-2898, 3012-3020. c_parallel_period p_holm 0.093791 -> 0.094, ci_lo -0.0038 -> no |
| 21 | CN-R S2c/S3c/S4c/S5c/baselines/dropped (lines 196-201) | CONFIRMED | json 2966-3003, 3929-3933, 2900-2963 (c_mel_acc_contrast p_holm 0.79592 -> 0.796), 2697-2711 |
| 22 | CN-N counts (line 205): 5,936 / 64 / 0 / 81 | CONFIRMED | json 3287-3291 |
| 23 | CN-N target table (lines 220-227) | CONFIRMED | json 3307-3493, 3607-3615 |
| 24 | CN-N S2c (ckpt30C 0.725 -> S2c not met), S3c, S4c 0.736, S5c (3 supported; c_mel_acc_contrast p_holm 0.033 but ci_lo -0.0003 -> not supported), baselines 27/38/6/5,908/5/370/1,039 | CONFIRMED | json 3561-3605, 3935-3939, 3495-3558, 3292-3306 |
| 25 | CN exploratory (lines 238-241) | CONFIRMED | json 3022-3283 |
| 26 | Provenance line 263 "9 arm run dirs" | CONFIRMED | plan.arms 3+3+3 (json 9-23) |
| 27 | Rounding misleading anywhere? | CONFIRMED not misleading | All values are code-rounded (write_report.py f()); p-values below 0.001 go to 2-sig sci notation; 1.00e-04 is the permutation floor 1/(N+1). Borderline supports (C-N c_parallel_period p_holm 0.048; C-N S5c c_mel_acc_contrast ci_lo 3.5e-05) are displayed at enough precision to see they are borderline |

### A2. Verdict wordings and headline logic

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 28 | A headline "proto-Classical features (c_drum_bass)" | CONFIRMED | Recomputed: A.R.supported=[c_drum_bass] (vs_ref supported AND vs_best supported; c_alberti fails vs_best), A.N.supported=[c_drum_bass]; common=[c_drum_bass]; not all five under both -> prereg sec 8 "some" wording naming targets supported under both (Amendment 2 item 1; analysis.py:344-352) |
| 29 | C headline "proto-Classical features (c_parallel_period)" | CONFIRMED | C.R.supported=[c_parallel_period] (c_drum_bass supported vs heldout_sel but NOT vs best baseline ckpt30C, json 1630-1639); C.N.supported=[c_parallel_period]; common=[c_parallel_period] |
| 30 | CN headline "no movement over its corpus and baselines", tagged "descriptive only, no verdict attaches" | CONFIRMED | CN.R/N.supported=[] (json 2965, 3560) -> prereg "none" wording; sec 5.2 "No verdict attaches" |
| 31 | "Each wording holds only if it holds under both populations" | CONFIRMED | PREREGISTRATION.md sec 4.3 lines 200-203; prereg.json populations.verdict_rule |

### A3. Criteria definitions

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 32 | S3c judged on population R (both verdicts); arm C/CN on unselected pools | CONFIRMED | amendments.json A2 S3c.population=R; analysis.py:92, 277-285; Amendment 2 item 12 and item 4; report.json S3c.judged_on="R" everywhere; CN's unselected = runs/gen/c1750-C-s* (json 203-207) |
| 33 | S3c results: A not met (0.8125 < shuffle_pitches 0.8672); C/CN not met (0.8515 < 0.8711) | CONFIRMED | json 562-571, 1772-1781 |
| 34 | S4c vs the c_test CI lower bound, per population, copies excluded | CONFIRMED | analysis.py:290-292 (`o_arm["mean"] >= o_ref["ci_lo"]`), main():388-390, 402-404; all 6 arm-pop pairs met |
| 35 | S5c Holm across the 7 late-eligible targets, CI lower > 0 | CONFIRMED | analysis.py:294-296 compare(A, late, late_ok); prereg.json late_layer_eligible has 7 |
| 36 | Best baseline / S2c pool = baselines with >= 100 analysed pieces; S2c needs p < 0.05 vs c_train and every pooled baseline | CONFIRMED | analysis.py:253-254, 274-275; PREREG sec 6, sec 8 S2c, Amendment 2 item 6 |
| 37 | Observation (not a REPORT.md error): analysis.py's S3c for arm A pools ALL baselines (`bases`, line 284), including random with n=2 under R, whereas Amendment 2 item 6 says the >= 100 pool also serves S3c. REPORT line 49 therefore lists `random 3.33e-04` among S3c baselines. Outcome-neutral: a sub-100 baseline's pass share is < 100/6000 and can never be the max | CONFIRMED as deviation, outcome-neutral | analysis.py:284 vs PREREGISTRATION.md Amendment 2 item 6 (line 486-487) |

### A4. Director's operational ruling

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 38 | Lines 126/159/201/234 and disclosure 6: dropped kinds are C: random; CN: random, each n = 0, ruling 2026-12-01 | CONFIRMED | report.json plan.dropped_empty_baselines (251-264); RUNLOG 11:38:17Z section |
| 39 | Reasoning "excluded from best baseline and S2c (<100 rule); S3c for C/CN uses unselected pools, so no criterion changes" | CONFIRMED | analysis.py:253-254, 274, 279-281; unselected.C_null.random and CN_null.random remain in the plan (json 187-191, 234-238) and random's unselected pool appears in C/CN S3c (0.000433) |
| 40 | RUNLOG consistency: random-sel-s0 kept 0 | CONFIRMED | runs/sel/c1750-null-random-sel-s0/selection.json: pass_population 5, pass_nll_floor 0, kept 0 |

### A5. Disclosures

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 41 | D1: --batch-tokens 8192 every seed; default 32,768 OOM at 4 GiB cap; first seed-0 attempt OOM, no output | CONFIRMED | RUNLOG 05:51 section (lines 296-300). Note: "NLLs are equal up to float rounding" is RUNLOG's reasoning (causal attention, padding masked), not a measurement; REPORT states it as fact |
| 42 | D2: Csel rename, naming only | CONFIRMED | RUNLOG 06:39-06:55 (ce11286); "0 hits in main:docs/expc/" |
| 43 | D3 kept counts: Csel-s0 2,000; ngram3-sel-s0 10; random-sel-s0 0; shuffle_pitches-sel-s0 0 | CONFIRMED | selection.json groups["0"].kept=2000; groups["101"].kept=10; 0; 0 (sum over groups, write_report.py:54-56) |
| 44 | D3 times 06:52:37 UTC, fix 6543764, 07:41Z addendum, 09:01Z blind tables | CONFIRMED | RUNLOG 06:52 section; git-facts commit 6543764 at 06:52:55Z |
| 45 | D3 "Nothing depends on these counts." | WRONG (misleading wording) | RUNLOG line 337: "Does a kept count enter a pre-registered criterion? Yes, indirectly" (the <100 rule). RUNLOG's actual claim is "No decision depends on them". ngram3 kept 10 in s0 foreshadowed ngram3's <100 exclusion, which is exactly what happened (n 27) |
| 46 | D4 launchers restarted; no sample/NLL lost | CONFIRMED | RUNLOG 06:16-06:31 (lines 307-311); owner's split 00:58 section; loan caps 22/150 |
| 47 | D5 precompute same code, frozen-keyed cache | CONFIRMED | RUNLOG lines 312-313, 373-376 |
| 48 | D7 code changes after 06:52:37Z: 6543764, d643c43, f665260, e2e5ec5, 4b2efb1, renderer; src/, configs/, prereg.json, amendments.json unchanged | CONFIRMED | git-facts.md: exactly these commits (plus 92fd673/24b5bbc = renderer) touch the watched paths; files changed are scripts/, tests/, RUNLOG.md only; "diff of src configs prereg amendments since 6543764" empty; "protocol files vs main" empty. Working tree (git status) shows no src/ changes |
| 49 | D8 C-N exploratory, no verdict (sec 5.2) | CONFIRMED | PREREGISTRATION.md lines 289-291 |
| 50 | Disclosures header: "None changes the frozen selection, plan or analysis." | WRONG as worded | Item 6 did change the plan: make_plan.py (4b2efb1) removed `random` from plan["baselines"]["C"] and ["CN"]. RUNLOG 11:38 says the plan is unchanged only "with no all-empty kind", and there was one. The frozen protocol semantics are preserved, but "plan" is literally changed |

### A6. Limitations

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 51 | Items listed (composer/genre mix; half pre-1600; small score-only; lifespans; c_half_cadence; three seeds; v2 not used) | CONFIRMED each is in sec 10 | PREREGISTRATION.md lines 371-400 |
| 52 | Completeness | WRONG by omission | Dropped sec 10 items that bear on reading these results: (a) "The floor was changed after validation (section 4.3), before any model existed" — sec 4.3 lines 205-211 states two post-hoc choices favouring a positive result and says "the report labels it"; REPORT.md never labels population N as post-hoc anywhere. (b) Posthumous editions (lines 401-405; the print-dated sensitivity is shown but the reason for it is not). (c) Option P's specific residual risks (Polish PDTs unchecked against RISM; Fierszewicz) compressed to "dating relies partly on composer lifespans". (d) Erk exclusion removing the 1760-1800 Lieder from the target set (explains why targets are keyboard/quartet heavy) |

### A7. Overclaims and other wording

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 53 | Equivalent years after 1750 labelled "linear trend extrapolated beyond the corpus, not a date" | CONFIRMED | lines 89, 164, 239; values 3510, 2252, 2699, 3294, 2077, 2398 are so labelled |
| 54 | Exploratory sections headed "no verdict attaches" | CONFIRMED | lines 86, 161, 236 |
| 55 | S5c not read as a verdict | CONFIRMED | Verdict table and headlines use only prereg sec 8 wording |
| 56 | CN subsection headings (lines 170, 203) "CN, population R: no movement over its corpus and baselines" use verdict wording without the "descriptive only" tag that the verdict table carries | Minor inconsistency | write_report.py:82 reuses pr['verdict'] for all arms |
| 57 | Provenance line 264: "Fact-check: results/analysis/FACTCHECK.md. Leakage audit: results/analysis/LEAKAGE-AUDIT.md" | WRONG at check time | Glob of results/analysis/ shows only report.json and report.md. Forward references to files that do not yet exist |
| 58 | Arm C/CN target tables: column "c_train mean" shown, but "vs reference: diff" is against heldout_sel / heldout_selN whose mean is never shown | Not false, but unreconcilable by a reader | e.g. C-R c_drum_bass: arm 0.1439 - c_train 0.0150 = 0.1289, table diff 0.1129 (vs heldout_sel). gap closed correctly uses c_train (analysis.py:304, prereg sec 8) |

## B. Required corrections (current text -> fix)

1. Line 245: "Operational facts from the run (details and times in `RUNLOG.md`). None changes the frozen selection, plan or analysis." -> "Operational facts from the run (details and times in `RUNLOG.md`). None changes the frozen selections or the analysis code; item 6 removes from the analysis plan a baseline kind with zero selected pieces, which the frozen rules already exclude from every criterion."

2. Line 249 (end of disclosure 3): "Nothing depends on these counts." -> "A kept count enters the frozen rules only through the fewer-than-100 exclusion (RUNLOG 06:52); no decision depended on these counts: selection, plan and analysis ran as frozen. The seed-0 driver already running kept writing kept counts to runs/logs/select.log after 6543764; that log was then read for job names and exit codes only."

3. Line 252 (disclosure 6), append: "The ruling (11:38Z) was made after the 07:41Z sighting that `c1750-null-random-sel-s0` and `c1750-null-shuffle_pitches-sel-s0` were empty; whether any kind was empty in all three seeds was not known to the lane or the director when it was decided." (RUNLOG says "decided blind" only in the all-three-seeds sense.)

4. Line 258 (Limitations), add after "data v2 is not used.": "Population N's bar-validity-only floor and the degeneracy guard's thresholds were chosen after seeing their effect on the real 1760-1800 targets, in the direction favouring a positive result, before any model existed (section 4.3); the verdict rule (both populations) prevents this from raising a verdict above population R's. Many option-P works reach us through post-1750 editions whose note-level editorial changes cannot be detected (section 10); the print-dated sensitivity in the exploratory bullets shows how much the comparison depends on such records. Erk's Liederschatz is excluded from every set, which removes the 1760-1800 Lieder from the target set."

5. Line 264: "Fact-check: `results/analysis/FACTCHECK.md`. Leakage audit: `results/analysis/LEAKAGE-AUDIT.md`." -> either create both files before publishing or remove the sentence.

6. Recommended (not an error): in the arm C and C-N target tables add the reference mean (heldout_sel / heldout_selN) or rename the header to make clear "vs reference" is not arm - c_train; and give the CN subsection headings the "descriptive only" tag (write_report.py:82).

7. Recommended: disclosure 1, "NLLs are equal up to float rounding" -> "NLLs differ at most by float rounding, by construction (rows are scored independently, padding masked); this was not measured against a 32,768-token run."

## C. Omitted facts from RUNLOG a reader would need

- The chosen recipe never appears in REPORT.md: 30M model, 1x budget, picked automatically by the v2_choice rule (RUNLOG 03:53), three main seeds trained 03:55-04:27Z; the report refers only to "this setup".
- The seed-0 driver continued to log kept counts after the 6543764 fix (RUNLOG 06:52 "Fix" bullet).
- The all-empty ruling postdates the 07:41Z sighting of two empty seed-0 pools (see correction 3).
- A partial c1750-CN-s0 selection (07:39:29) was discarded and redone from scratch at 10:00:50 (RUNLOG 07:40-11:32); deterministic, but it is a re-run of a verdict-adjacent step.
- Section 4.3's "the report labels it" obligation is unmet (see correction 4).

## D. Overall verdict

Report factually sound: **yes, on the numbers and verdicts** — every number in every table and bullet equals report.json after code rounding, and all three headlines and per-population verdicts are reproduced from the per-population supported lists under prereg section 8 and Amendment 2 item 1. The criteria match their frozen definitions, and the director's ruling is stated correctly and is outcome-neutral by the code.

**Not yet publishable as written**: two disclosure sentences are wrong as worded (lines 245 and 249), the Limitations paragraph omits the section-4.3 post-hoc floor disclosure that the pre-registration says the report must label, and the Provenance section references two files that do not exist. Corrections 1-5 above are needed before Thursday; 6-7 are recommended.

---

## Round 2 (corrected rendering)

# Round 2 fact-check of experiment_c/REPORT.md (changed text only)

Sources: REPORT.md (re-rendered), RUNLOG.md lines 262-398, PREREGISTRATION.md sections 3, 4.3, 5, 8, 10, analysis.py, report.json (unchanged), a git-facts file (as of 12:44:05Z).

## Per-change verdicts

| # | Changed text | Verdict | Evidence |
|---|---|---|---|
| 1 | Verdicts table header area (lines 8-18) | CONFIRMED unchanged and still correct | Same as round 1; report.json headline/criteria unchanged |
| 2 | "What was run" line 22: 30M recipe at 1x, picked automatically by v2_choice on the C ladder (section 3; RUNLOG 03:53); three seeds 0/1/2, each to step 768 | CONFIRMED | RUNLOG 268-272 ("CHOSEN RECIPE: 30m at 1x", "The pick is automatic; no losses were read"), 278-279 ("start at step 0/768"; "completed at 768/768 each"); PREREG sec 3 lines 103-106 (1% rule within size then 30M->100M; seeds {0,1,2}) |
| 3 | Line 23: arm A 2,000 unconditional samples per seed (6,000); arm C 10,000 pool per seed, selection keeps the 2,000 most novel (6,000); baselines per sec 6; nulls per sec 5.2 | CONFIRMED | PREREG lines 260 (2,000 per arm per seed), 267-269 (prompt `X:1` only, no selection), 278-287 (10,000 pool; keep 2,000 most novel); report.json n_arm 6000 for A and C; Csel-s0 selection.json kept 2000 |
| 4 | Line 24: every analysed run is frozen; analysis.py runs check_frozen before reading | CONFIRMED | analysis.py:150-152 (check_frozen precedes the cache lookup, so precomputed caches are also gated) |
| 5 | Table header "vs reference: arm minus reference mean, diff [95% CI], Holm p" (all six tables) | CONFIRMED | diff equals arm mean minus reference mean: A-R c_alberti 0.0134335 - 0.0109079 = 0.0025256 = json vs_reference.diff; same for other A rows |
| 6 | Reference note in C and C-N tables (lines 114, 147, 189, 222): heldout_sel/heldout_selN mean not in report.json; diff is arm minus heldout_sel(N), not arm minus c_train; gap closed uses c_train (sec 8) | CONFIRMED | report.json `means` holds only arm, c_train, targets_real; analysis.py:251 (R = heldout ref), 255 compare(A, R), 304 gap uses C = c_train; PREREG line 338 |
| 7 | CN headings (lines 176, 209) "descriptive only, no verdict attaches: ..." | CONFIRMED | PREREG 5.2 lines 289-291 |
| 8 | Disclosures header (line 251) | CONFIRMED | Matches round-1 correction 1; plan.dropped_empty_baselines in report.json 251-264; RUNLOG 383-386 |
| 9 | D1 (line 253): 8192 for every seed; OOM at 4 GiB with 32,768; "differ at most by float rounding, by construction ... not measured"; first seed-0 attempt kept no output | CONFIRMED | RUNLOG 296-300; RUNLOG records no comparison run, so "not measured" is consistent |
| 10 | D2 (line 254) | CONFIRMED unchanged | RUNLOG 322-326 |
| 11 | D3 (line 255): kept counts 2,000 / 10 / 0 / 0; "enters the frozen rules only through the fewer-than-100 exclusion"; "no decision depended ... plan changed only as item 6 states"; seed-0 driver kept writing counts to select.log, log then read for names/exit codes only; 09:01Z blind tables | CONFIRMED | selection.json files (round 1); RUNLOG 337-342 ("Yes, indirectly"; "No decision depends on them"), 335-336, 349-352 |
| 12 | D4, D5 (lines 256-257) | CONFIRMED unchanged | RUNLOG 307-313 |
| 13 | D6 (line 258): ruling 11:38Z postdates 07:41Z sighting of random-sel-s0 and shuffle_pitches-sel-s0 empty; all-three-seeds status unknown to lane and director | CONFIRMED | RUNLOG 345-348 (07:41Z addendum), 378-382 ("Decided blind: neither the director nor this lane knows whether any kind is empty in all three seeds") |
| 14 | D7 (line 259): partial c1750-CN-s0 at 07:39:29 under the first seed-0 driver, no selection.json, redone from scratch 10:00:50 as the driver does for any partial run | CONFIRMED | RUNLOG 361-362 |
| 15 | D7 parenthetical "(selection is deterministic)" | CONFIRMED by design, not by RUNLOG | RUNLOG does not record a determinism check. It follows from PREREG 5.2: seeded reference sample (20261121, step 4), NLL/floor thresholds fixed, ties by `sample_id` (step 6). Suggest citing the basis: "(selection is seeded and tie-broken by sample_id, section 5.2)" |
| 16 | D8 (line 260): commit list plus "this renderer (92fd673 and later)"; src/, configs/, prereg.json, amendments.json unchanged | CONFIRMED as of 12:44:05Z only | git-facts.md: watched-path commits since 06:52:37Z are exactly 6543764, d643c43, f665260, e2e5ec5, 4b2efb1, 92fd673, 24b5bbc; src/configs/prereg/amendments diff empty; protocol vs main identical. git-facts predates the round-2 renderer change, so the "unchanged" claim is UNVERIFIED for anything after 12:44Z |
| 17 | D9 (line 261) | CONFIRMED unchanged | PREREG 289-291 |
| 18 | Limitations line 265 | CONFIRMED unchanged | PREREG sec 10 |
| 19 | Limitations line 267: post-hoc population N floor and guard thresholds, favouring a positive result, before any model; verdict rule caps at R | CONFIRMED | PREREG 4.3 lines 200-211 ("the report labels it"); 4.4 lines 224-229 |
| 20 | Line 267: posthumous editions undetectable at note level; print-dated sensitivity shows dependence | CONFIRMED | PREREG lines 401-405 |
| 21 | Line 267: option P residual risks (Polish PDT not checked against RISM; one floruit-like lifespan kept) | CONFIRMED | PREREG lines 387-392 (Fierszewicz, 2 records) |
| 22 | Line 267: Erk excluded from every set, removing the 1760-1800 Lieder from the target set | CONFIRMED | PREREG lines 393-394 |
| 23 | Provenance line 273: FACTCHECK.md and LEAKAGE-AUDIT.md | PENDING (files still absent at check time) | Glob of results/analysis/ in round 1 showed only report.json and report.md; acceptable only if both land in the same commit as stated |

## Remaining required corrections / actions before publishing

1. Disclosure 8: re-run the git check after the final renderer commit (the equivalent of git-facts.md section "diff of experiment_c/src experiment_c/configs experiment_c/prereg.json experiment_c/amendments.json" and "protocol files vs main"), since git-facts.md is from 12:44:05Z and write_report.py changed afterwards. The claim is only verified up to that time.

2. Publication hygiene (not a factual error in REPORT.md, but it will be in the published tree): `results/analysis/report.json` embeds the full plan with absolute machine paths (lines 10-248). The owner's rule for public text forbids machine paths. Either path-redact the published copy (as results/frozen/ already does) and then re-state the sha256 in REPORT.md line 4, or keep report.json out of the public tree. The same applies to FACTCHECK.md if my round-1 text is published verbatim: it contains those absolute paths and the worktree name.

3. Optional precision, disclosure 7: replace "(selection is deterministic)" with "(selection is seeded and tie-broken by sample_id, section 5.2)" so the claim cites its basis rather than asserting it.

4. Provenance line 273 remains a forward reference until FACTCHECK.md and LEAKAGE-AUDIT.md exist in the commit.

## Overall verdict

Factually sound: **yes**. Every changed passage is traceable to RUNLOG.md, PREREGISTRATION.md, analysis.py or report.json, and the numbers are unchanged from round 1 (all confirmed then).

Publishable: **yes, conditional on** (a) a fresh git check for disclosure 8 after the last renderer commit, (b) the two referenced provenance files actually being in the publishing commit, and (c) a decision on the absolute machine paths inside results/analysis/report.json (and in FACTCHECK.md if published verbatim), which conflict with the owner's public-text rule.

## Round 2 addendum: disclosure 10 and the new D3 sentence

| # | Changed text | Verdict | Evidence |
|---|---|---|---|
| A | D3 (line 255): "... and the plan changed only as item 6 states." | CONFIRMED | report.json plan differs from the pre-ruling make_plan.py output only by the removal of `random` from baselines C/CN and the added `dropped_empty_baselines` key: git-facts.md 4b2efb1 diff adds only `drop_empty_baselines()` and changes the print line; RUNLOG 383-386, 394-395 ("Nothing else is filtered"; "byte-for-byte the old one except the added key" when no kind is empty). Plan arms (9 dirs), reference and unselected blocks are intact (report.json 8-250) |
| B | D10 (line 262): analysis.py's arm-A S3c takes the max over every baseline incl. those under 100 analysed pieces; Amendment 2 item 6 names the >= 100 pool for S3c too | CONFIRMED | analysis.py:283-285 (`base_pass = {b: share(d) for b, d in bases.items()}`, `max(base_pass.values())`), vs B_ok filter used only for best baseline and S2c (lines 253-254, 274); PREREGISTRATION.md Amendment 2 item 6 (lines 484-487) |
| C | D10: "Arms C and C-N judge S3c on the unselected pools" | CONFIRMED | analysis.py:279-281; report.json plan.unselected.C / CN (lines 155-249) |
| D | D10 numbers, population R: max over all baselines shuffle_pitches 0.867; over the >= 100 pool shuffle_pitches 0.867 (same) | CONFIRMED | report.json A.R.S3c.baselines_pass (lines 563-572): shuffle_pitches 0.86717 is the max; A.R.baselines_excluded_lt100 = [random] (line 286-288); removing random (0.00033) leaves shuffle_pitches as max. Arm 0.8125 < 0.8672 either way, so S3c "not met" is unchanged |
| E | D10 numbers, population N: same two maxima shuffle_pitches 0.867 (same) | CONFIRMED | A.N.S3c.baselines_pass is the R-judged dict (lines 1161-1170, same values); A.N.baselines_excluded_lt100 = [] (line 885), so pool = all. Using N's exclusion list with R-judged shares is consistent with Amendment 2 item 6 ("recomputed per population") and item 12 |
| F | D10 "computed, not typed" | CONFIRMED | write_report.py s3c_pool_note (lines 148-163) derives both maxima from report.json and prints "same result"/"DIFFERS" by value comparison |
| G | D10 "analysis.py was not changed" | CONFIRMED as of 12:44:05Z | git-facts.md: no src/ change since 06:52:37Z. Same staleness caveat as D8: re-run the git check after the final renderer commit |
| H | D10 wording "the frozen analysis.py" | Minor precision | analysis.py is not part of the protocol freeze (docs/expc/ on main a208dc7); it was written after the freeze (RUNLOG 2026-11-24 ~09:00-10:30) and reviewed under Amendment 2. Suggest "the unchanged analysis.py" or "analysis.py (unchanged since before any C output existed)" to avoid implying it was frozen with the protocol |

### Remaining required corrections

None new. Carried over from round 2: (1) refresh the git check for D8/D10 after the last renderer commit; (2) FACTCHECK.md and LEAKAGE-AUDIT.md must land in the publishing commit; (3) decide on the absolute machine paths inside results/analysis/report.json (and in FACTCHECK.md if my text is published verbatim) under the owner's public-text rule; (4) optional wording: D7 "(selection is deterministic)" -> cite section 5.2's seeded reference sample and sample_id tie-break; D10 "frozen analysis.py" -> "unchanged analysis.py".

### Overall verdict

Factually sound: **yes**. Disclosure 10 states the code/amendment discrepancy correctly, its maxima match report.json under both populations, and the S3c outcome for arm A is unaffected. The new D3 sentence is accurate.

Publishable: **yes**, conditional on the carried-over items (fresh git check, the two provenance files in the same commit, and the path-redaction decision for the published report.json / FACTCHECK.md).

---

## Round 3 (final rendering)

# Round 3 (short): REPORT.md as rendered by b20d9fa

| Change | Verdict | Evidence |
|---|---|---|
| (a) Line 4: published report.json is a path-redacted copy; analysis output sha feb79cee stated | CONFIRMED to the extent checkable (sha256 705de2e5 itself unverifiable without a hashing tool) | Published vs runs/analysis/final/report.json: same non-empty line count (3,942 each); 135 path lines in each (original all begin with the full absolute `.../experiment_c/` prefix; published all begin `"runs/`); 0 occurrences of absolute paths, the machine user or the worktree name in results/analysis/; identical counts of decimal-number lines (2,223 each); label/verdict/supported/baseline/ruling lines identical by line number and content; originality_16beat block identical; plan paths read `runs/gen/c1750-A-s0` etc., i.e. relative to experiment_c/ as line 4 says |
| (b) D3 side-channel sentence (604a068 07:45Z "two empty"; 8daad25 cherry-picked 11:30:55Z, seven minutes before the ruling, output discarded; precompute.log seconds; old driver's select.log) | CONFIRMED on the parts I can source; commit subjects and "output discarded" rest on your git facts and the leakage audit (not opened) | Your facts: 604a068 at 07:45:17Z (after the 07:41Z hash sighting, RUNLOG 345-348); 8daad258 at 11:30:55Z vs ruling 11:38:17Z = 7 min 22 s; RUNLOG 366-367 names 8daad258 as the s2 R + N cherry-pick. precompute.log timing: RUNLOG 313, 373-374 (row counts stripped, timing kept). select.log counts: RUNLOG 335-336 |
| (c) D8: PREREGISTRATION.md, vendor/, eval/src unchanged; renderer edits after 12:42:47 UTC presentation/disclosures only | CONFIRMED (one caveat) | PREREGISTRATION.md: git-facts.md watched it, no commit since 06:52:37Z touched it. vendor/: last commit 4c37f67 2026-11-29T16:40:11Z (your fact), before any 12-01 step. eval/src: `git diff a208dc7 HEAD -- eval/src` empty (your fact), unchanged since the freeze. Caveat: "every number comes from report.json" is slightly loose; the kept counts come from selection.json (write_report.py kept()) and the D10 maxima are derived from report.json. Suggest "every result number comes from report.json" |
| (d) Baseline bullets "The best baseline and S2c are therefore judged against ..." (lines 58, 90, 131, 164, 206, 239) | CONFIRMED | Each list = baselines_analysed_n keys minus baselines_excluded_lt100; matches the S2c p_vs_baselines keys in report.json (A-R lines 550-558 without random; A-N 1147-1156 with random; C/CN shuffle_bars, ckpt10C, ckpt30C) |
| (e) D7 cites section 5.2 (seeded, tie-broken by sample_id); D10 "analysis.py (unchanged since before any C output existed)" | D7 CONFIRMED (PREREG 5.2 steps 4 and 6). D10 UNVERIFIED for the window between the first C output and 06:52:37Z | git-facts.md covers src/ only from 06:52:37Z; first C generation was 04:28Z (RUNLOG 282), ladder checkpoints from 11-27. One git fact closes it: the last commit touching experiment_c/src/ must predate 2026-11-27 11:49Z (ladder launch) or at least 2026-12-01 04:28Z |
| (f) FACTCHECK.md paths shortened; provenance files exist | CONFIRMED existence and no machine paths | results/analysis/ now holds FACTCHECK.md and LEAKAGE-AUDIT.md; grep of results/analysis/ for absolute paths, the machine user, worktree name: 0 hits. REPORT.md itself: 0 hits |

## Remaining

1. Provide the git fact for D10 (last commit on experiment_c/src/) or soften to "unchanged since the 06:52:37 UTC sighting" (which git-facts proves).
2. Optional: D8 "every number" -> "every result number".

## Overall

Factually sound: yes. Publishable: **yes**, once item 1 is settled (either the git fact or the softer wording); item 2 is optional.

---

## Lane note on round 3 (expc, 2026-12-01)

- Item 1, settled with the git fact: `git log -1 -- experiment_c/src` is e53980a, 2026-11-25T02:03:57Z (also the last commit on
  `src/expc/analysis.py`), before the C ladder was launched (2026-11-27 11:49 UTC). Disclosure 10 now states it.
- Item 2, applied: disclosure 8 reads "every result number comes from report.json (the disclosed kept counts come from
  selection.json)".
- Renderer commit 604736faebb561e7132df52f4bbb7b2be1460bc3; REPORT.md re-rendered from it. The one fact the checker
  could not verify, "output discarded" for 8daad25, rests on the command the lane ran:
  `git -c gc.auto=0 cherry-pick 53a482cb092878deefa1ab956b1c4d856a4e1cd3 >/dev/null 2>&1` (recorded in RUNLOG).

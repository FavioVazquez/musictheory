# Fact-check record: v2 stage-5 final report, calib1890

Independent checks by a fact-checking agent with read-only file tools, before publication (2026-12-01/02). Each round checked the published files as they stood; the eval lane corrected the reports between rounds (eval commits listed in each round). Rounds 3 and 4 cover all three reports.

> Published as written by the checker, with one change: where a search-term list spelled out an infrastructure, machine-user, company or other-project name, the term is replaced by `[term withheld]` (publication rule: public text never names them). Nothing else is edited.

---

## Round 1

### Fact-check: v2 stage-5 final report, experiment calib1890

Checked on 2026-12-02 with read-only file tools. Files under check: `eval/results/v2/calib1890/report.md`, `report.json` and `README.md`. Sources: `runs/factcheck/EVIDENCE.md` (E1-E10), `eval/v2/report_facts.json`, `eval/v2/PREREGISTRATION.md`, `eval/v2/prereg.json`, `eval/v2/frozen_numbers.json`, the code under `eval/src/`, the gate records in `eval/results/s6_gate_v2/`, and `eval/results/v2/s6/calib1890/` (I read only codes and groups, no judge outputs).

**Summary.** All numbers in report.md match report.json. Two results do not follow the protocol, and neither changes a verdict:
1. **S6-auto.** The report says no judge passed the validation gate, so every arm is "not evaluable". The gate records show judge 1 passed every set for calib1890.
2. **S3 for arm C.** The checklist says "yes", but it was computed on the selected pools. Section 4.3 requires the unselected 10,000 pools.

Several new report facts need small corrections (listed at the end).

---

## A. Numbers

### A1. Success checklist (report.md section 3 vs report.json `success`, lines 9873-9912)

| cell | report.md | report.json | verdict | note |
|---|---|---|---|---|
| S1 A/B/C | no/no/no | false x3, `supported_H1_H5` [] | CONFIRMED | |
| S2 A/B/C | no/no/no | false x3 | CONFIRMED | A p vs held-out 0.587, copy-free 0.629 |
| S3 A | no | false | CONFIRMED | 77.7% < shuffle_pitches 80.5% |
| S3 B | no | false | CONFIRMED | 79.4% < shuffle_pitches 80.5% |
| S3 C | yes | true | **WRONG vs protocol** | Matches json, but it compares the *selected* C pool (100%) with *selected* nulls (100%) (report.py:567-575, 889). PREREGISTRATION 4.3 (lines 447-448) and 10.1 (line 571) require the unselected 10,000 pools. The value under the registered rule is not in the report. |
| S4 A/B/C | yes/yes/no | true/true/false | CONFIRMED | 16-beat 0.728 / 0.808 / 0.629 vs held-out CI lower bounds 0.675 (full) and 0.686 (copy-free) |
| S5 A/B/C | no x3 | false x3 | CONFIRMED | Only B0 (descriptive) is beyond the endpoint, on nondiatonic |
| S6 | pending x3 | "not computed here (human panel)" | CONFIRMED vs json; wording misleading | The human panel was replaced by S6-auto (PREREG section 1, lines 31-32) and will not run, so "pending" misreads |
| S6-auto A/B/C | not evaluable x3 | "not evaluable" x3 | **WRONG vs gate record** | See D1 |
| H6 | no x3 | false x3 | CONFIRMED | |
| verdict without panel | no elevation x3 | "no elevation over corpus/baselines" x3 | CONFIRMED | The `verdict` key ("no elevation over its corpus and baselines") is unaffected by both errors |

### A2. Calibration B (section 10.2; report.md section 10 vs json `calibration_B`, lines 3352-3758)

| item | verdict | note |
|---|---|---|
| Direction check (0.0478/0.0177, 1.27/0.603, 0.875/0.00787; n = 8; all kept) | CONFIRMED | |
| Arm A, 3 rows x 9 cells | CONFIRMED | e.g. h2_vdh 0.017 / 0.0177, CI [-0.00358, +0.00304], p 0.748; random baseline CI [-0.0336, -0.0243] |
| Arm B, 3 rows | CONFIRMED | |
| Arm B0, 3 rows (no baseline) | CONFIRMED | |
| Arm C, 3 rows | CONFIRMED | h5_multistrain vs corpus +, p < 0.001; vs ckpt10_sel CI [-0.0104, -0.00161], p 0.999 |
| "all kept targets supported: no" x4; success false | CONFIRMED | The "p" column is the raw p. The json holds no Holm-adjusted p, though the line above the table says "Holm across targets". Not misleading here, since nothing is near alpha. |

### A3. Hypotheses tables, confirmatory arms (json `primary`, lines 1082-2546)

| arm | cells checked | verdict | note |
|---|---|---|---|
| A, H1-H6 (16 cells each) + 31 secondary | all | CONFIRMED | H1 diff -0.017 with Cliff's d +0.0185 is in the json (not a rendering error) |
| B, H1-H6 + secondary | all | CONFIRMED | H1 best baseline real_continuation (n 56, real-music exemption, section 9) |
| C, H1-H6 + secondary | all | CONFIRMED | "corpus" column = heldout_sel (n_y 820), as the arm header says. In the secondary table, "corpus mean" is the *training* corpus (report.py:531). The column label is ambiguous for C. |

### A4. Spot checks (32 values)

| section | value(s) | verdict |
|---|---|---|
| Floors | 0.866 / 0.897 (json 274-276; frozen_numbers calib1890) | CONFIRMED |
| Strict floors | 0.967 / 0.926 (frozen_numbers lines 38-39) | CONFIRMED |
| Length cap | 15 rows, ids and groups (json 781-859) | CONFIRMED (see A5) |
| Arm C pools | all 9 rows of n / n_coherent / status (json 892-1080) | CONFIRMED |
| Analysis population | 26 sizes (json 861-890) | CONFIRMED |
| Co-occurrence A | model 0.066%, ngram3 0.38%, p values 0.587 / 0.629 / 0.985 / 0.324 / 0.207 | CONFIRMED |
| Coherence A | 77.7, 29.0, 65.4, 2.6, 2.7, 2.5, 17.7, 62.2, 80.5, held-out 85.5 | CONFIRMED |
| Copy | A 2.4% / 1.12 / 11.2; C 6.0% / 0 / 248; ngram5_sel 0.8% / 84 | CONFIRMED |
| Originality | held-out 16-beat 0.698 [0.675, 0.721]; copy-free 0.71 [0.686, 0.736]; A, B, B0, C rows | CONFIRMED |
| Trend | tritone slope +0.00112, endpoint 0.045, hi95 0.0458, n 8150, 1600-1890; fit 10303 of 13218 | CONFIRMED |
| Classifier (features) | 14 groups' share and mean vs E10 (e.g. A 4.4% / 0.204, ngram3 53.8% / 0.676, ckpt10_sel 59.6% / 0.699) | CONFIRMED |
| S6 judge 1 arms | A p Holm 0.059 (0.0588), B < 0.001; medians 1850 / 1850 / 1870 | CONFIRMED vs json |
| Sensitivities | strict n 4911 / 4427 / 8605; arm_C_p1 C n 8581 (E10) | CONFIRMED |
| H4 secondary means | A/B/B0/C blue_any, blue3, blue7 vs E10 | CONFIRMED |

### A5. Rounding

| item | verdict | note |
|---|---|---|
| Length-cap table prints floats as long integers (e.g. 1.055e+24 printed as `1055000000000000044040192`) | MISLEADING | The digits after the 4th significant figure are float artefacts; render in scientific notation |
| Co-occurrence at 0.1 percentage points | minor | A model 0.066% shows as 0.1% while ckpt30 0.047% shows as 0.0%; non-zero shares print as 0.0% |
| Everything else (3 significant figures, p < 0.001) | fine | |

---

## B. New report facts

### B1. arm_c_p1_overflow_guard

| claim | verdict | evidence |
|---|---|---|
| Guard added after sel-v2p1-calib1890-C-s0 failed with OverflowError at float(piece.end) | CONFIRMED | E4 353bca6 message; select.py:75-78 |
| Director's go, 2026-12-01; commit 353bca6, test added | CONFIRMED | E4 (test_protocol_guards.py +10) |
| Only that selection rerun; 1 of 100 written after the guard | CONFIRMED | E5: guard 13:10:10Z, C-s0 written 13:20:24Z, "1 of 100" |
| The other 99 and all v2-rule selections predate the guard, and such a piece would have stopped them | CONFIRMED | E5 timing; v2 C manifests by 05:54:57Z; the inference follows from the code |
| Excluded exactly 1 piece, calib1890 seed 0, passed the NLL floor | CONFIRMED (secondary evidence) | E5 cites a lane-log line from a scratchpad script ("overflow_total 1, passing_nll_floor 1"); the script is not in the repo |
| Same reference set, sha e124293b, n 15,778 | CONFIRMED for C-s0..s4 | E5. The evidence covers only the five C selections, not "the other calib1890 selections" in general |

### B2. s6_judge_runs_invalid

| claim | verdict | evidence |
|---|---|---|
| 1,720 required (181x5 + 163x5), all valid | CONFIRMED | E6 lines 147, 163, 165 |
| 12 invalid, list per batch and run | CONFIRMED | E6 records lines 151-162 (11 calib1890 + 1 main1909) |
| All MISSING_CODE | CONFIRMED | E6 |
| "an excerpt code absent" | CORRECTED | calib1890 batch_0071 run 3 missed two codes (E6 line 155); say "one or more codes" |
| "12 runs were invalid" | CORRECTED (wording) | 12 invalid *attempts* across 11 batch-runs (batch_0062 run 5 twice) |
| batch_0062: all 3 attempts missed QXGL | CONFIRMED | E6 lines 152, 158, 159 |
| QXGL once, non-empty, among 16 distinct codes; no defect found | CONFIRMED (limited) | E6 line 164. "No defect" means these structural checks only |
| Repeats unchanged, same invocation | CONFIRMED | RUNLOG "repeated unchanged"; key.json `invocation` |

### B3. Operations items

| fact / claim | verdict | evidence |
|---|---|---|
| ops_clf_sequence_restart: 09:47 UTC, 32-thread OpenBLAS in a 2-core job, no output written, thread caps, e7f72b2 prints only, same path, data, seed and hyperparameters | CONFIRMED | E6 line 148 / E7 line 501; E4 e7f72b2 at 09:47:06Z |
| ops_main1909_primary_restart: crash 14:32:40; cause; 217 files; 13:27-14:32; fix checked; rerun 14:34:30, finished 21:34:44 | CONFIRMED | E7 line 515, quarantine 217/217 non-PAR1, mtimes 13:27:13-14:32:51; E2 + 25,214 s = 21:34:44 |
| "The quarantined files were deleted once this report was final" (in this fact and in ops_cache_integrity_pass) | **UNVERIFIABLE, contradicted at evidence time** | E7 (pack generated 00:45:33Z, after the facts commit 3dd1651 at 00:42:27Z) still lists the quarantine directory with 222 files. No deletion log in evidence. |
| ops_report_workers: confirmatory reports at 2 workers | PARTLY UNVERIFIABLE | E2 gives WORKERS=2 for the main1909 and calib1890 primaries only; the control primary's count is not shown |
| Sensitivities at 2, 4 or 6 | CONFIRMED | E2 launch lines |
| Bit-identical at 4 and 2 workers; sha 061dfc7d... = confirmatory control | CONFIRMED | E3; E1 line 6 |
| "Before the sensitivities were started" | UNVERIFIABLE | The E3 identity test has no timestamps |
| "this shows that the report stage is worker-invariant" | overreach | One report tested; say "on the control report". Missing full stop before "Both runs" |
| ops_cache_integrity_pass: 23:06-23:23; 1,057 files, 0 invalid, 0 leftovers; 184 runs / 362 files; 15 sampled; 15/15 copies equal; 10/15 features equal | CONFIRMED | E8 |
| "a superset of those the reports read"; seed random.Random(20261201); "differ only in H4 blue-note columns, for 1-3 pieces each" | UNVERIFIABLE | E8 records only a true/false per table, not which columns or how many pieces |
| "same kind of difference appears in a feature file the calib1890 report wrote itself" | CONFIRMED (consistent) | E8: base-v2-calib1890-ngram4p-s3 features false, and the pre-warm wrote only its copies file |
| Omission | | E8's own result line is "RESULT FAIL"; the fact does not say the scripted pass failed |

### B4. h4_blue_hash_seed

| claim | verdict | evidence |
|---|---|---|
| Mechanism: root spelling taken from `[sp for sp in c.spells ...][0]`; `spells` is a frozenset of (str, int); order follows the string hash seed | CONFIRMED | harmony.py:292-295; theory.py:195, 389 |
| H3's bII7 / tritone-sub logic is order-independent | CONFIRMED | harmony.py:66-75 loops over all pairs |
| "spells its root two ways" | INCOMPLETE | E9: 8 pieces have 3 or more root spellings; "both spelling orders" does not cover them (seeds 0-9 do sample them; 0 exceptions) |
| Counts 194 / 221 / 5 / 2 | CONFIRMED | Summed by hand from E9 per-run rows: main1909 102 + 80 + 8 + 4; calib1890 116 + 93 + 7 + 5; control 3 + 2; total 422 |
| Denominators 222,486 / 221,156 / 10,000 / 40,243 | CONSISTENT, not individually verifiable | They sum to E9's total 493,885. 40,243 = 20,314 + 15,778 + 2,041 + 1,532 + 578 |
| "2 of 40,243 build pieces" | CORRECTED | Both are the same record (`omr:imslp-ia-9726acc2621a84d4:mvt3`), counted once in each experiment's training split (E9 lines 278-279): 1 record in 2 split rows |
| 23 scan errors | OMISSION | E9 total `errors: 23` is not mentioned |
| PYTHONHASHSEED 0-9, 0 exceptions | CONFIRMED | E10 "seeds 10 cached_not_among_realisations 0" |
| Per-piece maximum 20 per 100 notes | CONFIRMED | E10; E9 gen-v2-calib1890-ckpt10-s0 |
| "(a very short piece)" | UNVERIFIABLE | No piece length in evidence |
| Secondary means move at most 0.0012 | CONFIRMED | E10 maximum 0.00123897 |
| Classifier share: no move for A, B, B0, C | CONFIRMED | E10 |
| Share moves at most 0.0194 in any group | CONFIRMED | calib1890 strict ngram3, 0.57282 down to 0.5534 |
| "(n 119 to 270; at most 0.0054 in any other group)" | **WRONG** | n-gram groups outside 119-270 move more than 0.0054: calib1890 strict ngram5p n 110 (+0.0091), main1909 ngram3p n 112 (0.0089), main1909 strict ngram3p n 103 (0.0097), main1909 ngram5 n 284 (+0.0070). Correct: n-gram groups n 103-284; at most 0.0054 in any non-n-gram group (main1909 strict ckpt10, n 1,113) |
| Mean score moves at most 0.0077 | CONFIRMED | calib1890 strict ngram5p, 0.7573 up to 0.76498 |
| Base-rate means move at most 1.0e-05 | CONFIRMED | E10 build-train splits (max 1.01e-05); baserates_v2 overall_calib1890.csv blue_any 0.1379701 |
| "No primary or verdict input reads these columns" | CONFIRMED | prereg.json H4 primary h4_12bar_any; co-occurrence reads primaries only (report.py:232-240); calibration targets, trend and coherence do not use them; arm C descriptors (pc/iv/onset/density) do not |
| Citations v2 section 6 = P1 section 5; v2 10.1 = P1 10.1 | CONFIRMED | PREREG lines 510-511, 564-566 |

## C. Sensitivity section

| item | verdict | note |
|---|---|---|
| strict_coherence, no_omr and arm_C_phase_one_rule all present | CONFIRMED | report.md 826-921 |
| arm_C_phase_one_rule entry shows the guard text and "excluded 1 piece" | CONFIRMED | Identical to the report_facts text |
| S6-auto status lines in all three sensitivities | WRONG | They inherit the D1 defect |
| no_omr calib1890: "removed corpus 2", but corpus n stays 13,218, and E10 shows the OMR-id build record still "affected" in the no_omr corpus means | OPEN QUESTION | Check whether the no_omr filter recognises `omr:imslp-ia-9726acc2621a84d4:mvt3` as an OMR source |

## D. S6-auto section

| item | verdict | evidence |
|---|---|---|
| D1. "Judges passing their validation gate: none"; judge 1 gate AUC nan, n_pos 0, n_neg 0; "Verdict: not present"; statuses "not evaluable" | **WRONG** | `eval/results/s6_gate_v2/gate_calib1890.json` and `gate_judge1_calib1890.json`: judge 1 passed V1 0.988 [0.964, 1.0] (26/60), V2 0.912 [0.773, 1.0] (17/7), V-calib 0.974 [0.913, 1.0] (7/60), passed true. The report gate was rebuilt from scored-set keys only. `s6.collect_judge1` docstring (s6.py:494): "One analysis = all its key files (the gate's and the scored sets')". Under section 14.3, S6-auto rests on judge 1 and each arm is "not met": medians 1850 / 1850 / 1870, not above 1895; vs best baseline Holm p 1.000 / 1.000 / 0.966. Verdicts unchanged. The report also contradicts its own fact s6_judge2_failed_gate ("S6-auto rests on judge 1 alone"). |
| Judge-runs facts are mechanical | CONFIRMED with the B2 corrections | |
| Publication groups = key.json groups | CONFIRMED | key.json: 700 codes; arm:A, arm:B, arm:C, base:ckpt10, base:ckpt30, base:ckpt10_sel, base:ckpt30_sel (all 7 groups at 100 each). The README there agrees. |
| s6_publication_scope rationale "built from corpus pieces or can copy them verbatim" | interpretive, loose | `random` is uniform-random notes (only metres and lengths come from the corpus, baselines.py:9) and cannot copy verbatim |

## E. README provenance

| claim | verdict | evidence |
|---|---|---|
| Source report shas (primary e6ef5835..., strict c0cf449b..., no_omr 3d5eb899..., arm_C_p1 5003ec10...) | CONFIRMED | E1 lines 5, 9, 10, 14 |
| Merged json 4e919316... / md 34c8f21e...; published ce0a2936... / 37eceb96... | CONFIRMED | E1 lines 19-22 |
| Merged at 3dd1651936f19ef99650be93b752ce8aa2c57952 | CONFIRMED | E4 line 100. Caveat: the working tree shows uncommitted changes to `eval/scripts/publish_v2.py`, so it cannot be shown that publication ran on 3dd1651's code |
| Report code 53a482cb... (not 1f7d06d) | CONFIRMED | report.json `provenance.code_sha` (line 220); report.md line 19 |
| report_facts sha 17621ca7... | CONSISTENT, not recomputed | Equals report.json `report_facts_source`; no shell to hash the file |
| Paths redacted 363 / 56 | UNVERIFIABLE | |
| Sensitivity reports' code shas | OMISSION | Not recorded in the merged report or README; these reports ran later (E2) |

## F. Wording

| check | verdict |
|---|---|
| Company, employer or infrastructure names; personal names; home or machine paths in the 3 files | NONE FOUND (grep for home paths, user and host names, company terms, worktree names, /tmp, /mnt, IPs; only generic "owner" and "director") |
| report.md line 21 prereg version string "not frozen; the director freezes it ..." | Stale and confusing next to "protocol verified: yes" |
| B0 block: "baseline pool: none" then "Comparison pool: as for B" | Internally inconsistent |
| Interpretive claims not supported | "worker-invariant" generalisation (B3); "very short piece" (B4); publication rationale for `random` (D) |

---

## Required corrections

1. **S6-auto (D1).** Re-run the S6 section with both the judge-1 gate key and the scored key, so judge 1 is recorded as passing V1 / V2 / V-calib for calib1890. Then correct the checklist S6-auto row, section 12 (gate table, "judges passing", verdict line), section 17 and the three sensitivity status lines to "not met" for A, B and C. The verdicts are unchanged. The main1909 report shows the same nan gate, although `gate_judge1_main1909.json` says passed; correct it too.
2. **S3 for arm C.** Compute it on the unselected 10,000 C pool against the unselected null pools (PREREG 4.3, 10.1), or mark the cell as not computed under the registered rule and disclose this. The verdict is unaffected.
3. **h4_blue_hash_seed.** Replace "(n 119 to 270; at most 0.0054 in any other group)" with "(n-gram baseline groups, n 103 to 284; at most 0.0054 in any non-n-gram group)". State that the "2 build pieces" are one record in both training splits. Mention the 8 pieces with 3 or more root spellings and the 23 scan errors.
4. **Deletion of the quarantined files** (ops_main1909_primary_restart, ops_cache_integrity_pass). Delete and log the deletion (time, file count 222) before publishing, or reword as future or pending. The evidence pack still shows the directory after the facts were committed.
5. **s6_judge_runs_invalid.** Say "12 invalid attempts (11 batch-runs)" and "one or more excerpt codes absent (batch_0071 run 3: two)".
6. **ops_report_workers.** Add the missing full stop. Limit the conclusion to "on the control report". Show or drop the control-primary worker count and "before the sensitivities were started".
7. **ops_cache_integrity_pass.** State that the scripted pass returned "RESULT FAIL" (5 feature tables unequal) before the explanation.
8. **Rendering.** Print length-cap quarters in scientific notation. Relabel S6 "pending" as "replaced by S6-auto (owner decision)".

## Omissions worth adding

- Judge 1's gate results and year MAE (33.1 years, n 177) for calib1890 are missing from the report.
- The sensitivity reports' code commits are not recorded.
- Open question: is the OMR-id build record really removed in the no_omr sensitivity (C)?

---

## Round 2

### Fact-check, round 2: v2 stage-5 final report, experiment calib1890

Checked on 2026-12-02 with read-only file tools. No file hashes were recomputed because no shell was available, so every sha256 below was compared against the evidence pack, not recomputed.

**Files under check.** `eval/results/v2/calib1890/report.md`, `report.json` and `README.md`, plus `eval/results/v2/s6/calib1890/README.md`. I also read the files that ship beside them: `eval/results/v2/s6/calib1890/key.json` and `judge1_runs.jsonl`.

**Sources.**
- Round 1: `runs/factcheck/calib1890-round1.md`
- Evidence pack: `runs/factcheck/EVIDENCE.md` (E1-E13)
- `runs/factcheck/s6_excerpt_check.json`
- `eval/results/s6_gate_v2/gate_judge1_calib1890.json` and `gate_judge1_main1909.json`
- `eval/v2/report_facts.json`, `eval/v2/prereg.json`, `eval/v2/PREREGISTRATION.md`
- Code: `eval/src/mtselect/select.py`, `eval/src/mtcoh/coherence.py`, `eval/src/mteval/report.py`, `report_v2.py`, `render_v2.py`, `eval/scripts/blue_tiebreak_bounds.py`
- To confirm the groups of two unpublished codes (codes and groups only): the held scored key `runs/s6/scored-keys/b-af35b0736fb1e4c9.key.json`

**Summary.**
- **Resolved.** Round-1 corrections 2-8 are resolved. Correction 1 (D1) is resolved except one rendering line.
- **S6-auto (D1).** The gate in section 13 equals `gate_judge1_calib1890.json` exactly. Judges passed = judge1. Every arm is "not met" in the primary report and in all three sensitivities, and the verdict is unchanged.
- **S3, arm C.** The disclosure is accurate, and the "by construction" claim holds in the code.
- **Still wrong or missing (7 items, none changes a verdict):**
  1. The S6 README says the unpublished groups' codes "appear nowhere", but MKNF appears in two published rows.
  2. Section 13 still prints "Verdict: **not present**".
  3. Judge 1's year MAE, which PREREG 14.3 requires, is still not reported.
  4. An older fact promises anchor counts and a tag check that the report does not contain.
  5. "6 carry prose lines" should say "3 or more prose lines".
  6. `FACT_CHECK.md` is referenced but not present.
  7. Section 2 ("deviations first") does not point to the three new deviations, which are rendered in other sections.

---

## 1. Round-1 required corrections and omissions

| # | round-1 item | status | evidence |
|---|---|---|---|
| 1 | S6-auto: checklist, section 12 (now 13) gate table, "judges passing", verdict line, section 17, three sensitivity lines → "not met" | **RESOLVED, except the verdict line (WRONG)** | Checklist S6-auto "not met" x3 (report.md line 86). Section 13: judges passing `judge1`; gate table; statuses "not met". Section 17: "not met" x3. Sensitivity lines 866, 899, 932: "not met" x3. But line 713 still reads "Rule: v2 section 14. Verdict: **not present**.": `render_v2.py:430` prints `s6.get('verdict', 'not present')`, and `report.json` `s6_auto` has no `verdict` key (lines 10567-10936). The main1909 part is covered by E12 (gate equals `gate_judge1_main1909.json`: True; passed true per that file, lines 24/38/45). |
| 2 | S3 arm C: compute under the registered rule, or mark it not computed and disclose | **RESOLVED (disclosed)** | Cell override (`report_facts` `arm_c_s3_selected_pools.cell`) and checklist line 82; deviation fact at line 94; changes note at line 1003. |
| 3 | h4_blue_hash_seed: n-gram range, one record in 2 split rows, 8 pieces with 3+ spellings, 23 scan errors | **RESOLVED** | Fact now reads "n 103 to 284; at most 0.0054 in any other group" (E10: n-gram groups n 103-284, non-n-gram max 0.00539 at main1909 strict ckpt10, n 1,113); "2 of 40,243 build split rows ... one record counted in both experiments' training splits"; "8 pieces ... 12 realisations need not be every possible order"; "23 pieces the scan could not analyse". See section 6. |
| 4 | Deletion of the quarantined files | **RESOLVED** | Now in future tense: "kept until this report is final and then deleted (director's instruction)". This matches E7 line 516 and E11 ("quarantine dir now: 114 entries, 222 files"). |
| 5 | s6_judge_runs_invalid wording | **RESOLVED** | "12 invalid attempts, on 11 batch-runs", "one or more excerpt codes absent ... batch_0071 run 3 missed two". The list sums to 1 + 11 attempts over 1 + 10 batch-runs (E6 lines 151-162). |
| 6 | ops_report_workers: full stop, scope, control-primary workers, timing | **RESOLVED** | Full stop present. Scoped to "on the control report". E11: the calib1890+control primary wrapper used WORKERS=2. E11: idtest-w2 finished 17:55:12Z and the first sensitivity launched 17:57:01Z (E2). Residual wording issue in section 6. |
| 7 | ops_cache_integrity_pass: state RESULT FAIL | **RESOLVED** | "...so the scripted check ... returned FAIL" (E8 line 201). |
| 8 | Rendering: scientific notation, S6 "pending" | **RESOLVED** | Length-cap values ≥ 1e9 now print as e.g. `1.055e+24` and `2.444e+216` (lines 360-372). The S6 row reads "replaced by S6-auto" (line 85). |
| O1 | Omission: judge 1's gate results and year MAE (33.1 years, n 177) | **Gate RESOLVED; MAE still OPEN (WRONG by omission)** | The gate is in section 13. `year_mae` 33.112994 / `year_mae_n` 177 (`gate_judge1_calib1890.json` lines 64-65) appear in neither report.md nor report.json. PREREG 14.3 line 852: "Year error (MAE of judge 1 against the true year) is reported descriptively." |
| O2 | Omission: the sensitivity reports' code commits | **OPEN** | report.json has one `code_sha` (line 220, the primary's). README lists the sensitivity source and s6refresh shas but no code commits. The sensitivities ran 17:57-00:03 UTC, after the primaries started (E2). |
| O3 | Open question: is the OMR-id build record removed in no_omr? | **ANSWERED; immaterial** | See the note below. |
| W | Round-1 wording: "worker-invariant" overreach; "very short piece"; publication rationale for `random` | **RESOLVED** | All three reworded. |
| W | Round-1 wording: stale prereg-version string (report.md line 21: "not frozen; the director freezes it ...") | **OPEN (minor)** | Unchanged. It still sits beside "protocol verified: yes". |
| W | Round-1 wording: B0 block says "baseline pool: none" then "Comparison pool: as for B" | **OPEN (minor)** | Unchanged (lines 203-205). |
| A5 | Co-occurrence at 0.1-point rounding (A model 0.066% shows as 0.1%) | **OPEN (minor)** | Unchanged (line 399). |

**No_omr question (O3) and the E10 superset.**
- The no_omr report says "removed corpus 2" (`population_filters.removed.corpus` 2, report.json line 7798). Yet its analysis-population corpus is still 13,218 (line 7745), and every corpus mean in the no_omr H1-H6 tables equals the primary's to full precision (e.g. `mean_y` 0.09446029910856998 at lines 1092 and 6697).
- `report.py:352-357` drops excluded sources from the raw corpus table before the coherence floor is applied. So the two removed OMR training rows were outside the coherent 13,218-piece analysis population in both reports (inference from equal n and bit-equal means), and removing them changes nothing.
- `blue_tiebreak_bounds.py` counts every affected piece of the whole build split and divides by the report's population size. Its docstring states this (lines 12-13: "a piece outside the analysis population only widens the interval"). The report fact h4_blue_hash_seed does not state it.
- It does not matter: the bound is conservative by construction. The corpus-mean interval is about 1.2e-05 (0.138701 to 0.138713), well inside the stated 0.00124, and the 0.00124 maximum comes from the model means.
- Optional: a short note that the 2 removed rows were outside the analysed corpus would stop readers puzzling over "removed 2" next to an unchanged n.

## 2. D1: the S6-auto section

| claim | verdict | evidence |
|---|---|---|
| V1: AUC 0.988, CI [0.964, 1], n 26/60, recognised 0, passed | CONFIRMED | Gate record lines 21-27: 0.98782, 0.96409, 1.0, 26, 60, 0, true. report.json lines 10587-10594 are identical. |
| V2: 0.912 [0.773, 1], 17/7, 1, passed | CONFIRMED | Gate record lines 35-41; report.json lines 10601-10608. |
| Vcalib: 0.974 [0.913, 1], 7/60, 1, passed | CONFIRMED | Gate record lines 49-55; report.json lines 10615-10622. |
| Overall gate passed; judges passed = `judge1` | CONFIRMED | report.json lines 10629 and 10918-10919. |
| Status A/B/C "not met" | CONFIRMED | report.json lines 10913-10917. Each arm has a median of 1850 / 1850 / 1870, not above 1895, and a Holm p vs best baseline of 1.000 / 1.000 / 0.966 (PREREG 14.5). `refreshed.previous_status` = "not evaluable" x3. |
| Arm rows: medians, means, CIs, p Holm 0.059 / <0.001 / <0.001, best baselines random / random / ckpt30_sel | CONFIRMED | report.json lines 10631-10715 |
| Checklist S6-auto row "not met" x3 and verdict row "no elevation over its corpus and baselines" x3 | CONFIRMED | `success.{A,B,C}.S6_auto` and `.verdict` (lines 9917-9944) |
| Section 17: "not met" x3 | CONFIRMED | Rendered from `s6_auto.status` |
| strict_coherence, no_omr, arm_C_phase_one_rule: "not met" x3 each | CONFIRMED | report.json lines 6287-6314, 7763-7790, 9250-9277. Each sensitivity's gate equals the record (e.g. no_omr lines 7824-7866). E12 shows status {A, B, C: not met} for all three calib1890 sensitivities. |
| Section 13 "Verdict: **not present**" | **WRONG (rendering)** | The `s6_auto` block has no `verdict` key. The line reads as if S6-auto had no outcome. |
| Deviation s6_gate_collection: the first scores file held only the scored keys | CONFIRMED | E12: "calib1890 old scores file groups with V-sets: [] \| new: ['V1:neg', ..., 'Vcalib:pos']". |
| ... the gate was rebuilt from no pieces, "not evaluable" | CONFIRMED | Round 1 D1; `refreshed.previous_status` |
| ... judge 1 passed for both experiments | CONFIRMED | Both gate_judge1 files: passed true |
| ... eval commits ad8e961 and d835949 | CONFIRMED | Both appear in the branch log. `s6.py:525` `collect_judge1_analysis`; `cli.py:621` `report-v2-s6-refresh`; `report_v2.py:525` `apply_s6` |
| ... scores sha256 main1909 fdc2b6d3..., calib1890 9e3e33fc... | CONFIRMED | E12 lines 386-387; report.json `scores_sha256` (line 10921) |
| ... two confirmatory reports and six sensitivity reruns | CONFIRMED | E12 has 8 assertion lines, "ALL ASSERTIONS PASS" |
| ... the gate equals the published record exactly; every other key unchanged; arm rows and references unchanged; no verdict changes | CONFIRMED | E12 (all True). The check is implemented in `report_v2.py:498-522` (`s6_refresh_checks`). |
| Source shas in the README (s6refresh f899f38e..., 1c4e2761..., bccf1ee7..., 3e083342...) | CONFIRMED | E13 lines 725-728 |

## 3. S3 for arm C

| claim | verdict | evidence |
|---|---|---|
| Cell text "not computed under the registered rule (unselected pools)" | CONFIRMED | report.md line 82 = `report_facts` `arm_c_s3_selected_pools.cell.text` |
| The report compared the selected C pool with selected null pools, so the comparison is always met | CONFIRMED (primary floors) | Section 8: C 100.0% and every selected null 100.0% (lines 468-477). `success.C.S3` true (line 9937). Under the strict_coherence floors the same comparison is false (line 6307), so "always met" holds for the confirmatory floors only, which is the cell at issue. |
| "every selected pool passes the coherence floor by construction (v2 selection keeps only coherent pieces)" | CONFIRMED | `select.py:161-167`: with `coherence` given, an item is skipped unless `coherent_item(...)["ok"]`, using the frozen floors and voice bounds (`select.py:212-219`). The nulls were selected under the v2 rule (`arm_C_rule_checked`). In the arm C pools table, "n coherent" < "n kept" (e.g. shuffle_bars_sel 10000 / 9695) is the copy rule ("after the copy rule", line 377), not incoherent picks. |
| The registered rule is unselected 10,000 vs unselected nulls (prereg.json selection_C.s3_on; PREREG 4.3, 10.1) | CONFIRMED | prereg.json line 283; PREREGISTRATION lines 447-448 and 571 |
| "No verdict depends on it: arm C meets neither S1 nor S2 in either experiment" | CONFIRMED | calib1890 `success.C` S1/S2 false (lines 9934-9936); main1909 `success.C` S1/S2 false (main1909 report.json lines 9906-9908). Calibration B arm C `success` is false on its targets alone (line 3755). |
| Changes note arm_c_s3_changes_note | CONFIRMED | Line 1003. Consistent with the changes-table row at line 998. |
| Machine-readable value | NOTE | `report.json` `success.C.S3_coherence_not_below_baselines` is still `true`; only the fact's `cell` override marks it. Disclosed, so it counts as resolved, but a JSON-only reader sees "true". |

## 4. Checklist and calibration B vs report.json

| cell | report.md | report.json | verdict |
|---|---|---|---|
| S1 A/B/C | no x3 | false x3; `supported_H1_H5` [] | CONFIRMED |
| S2 A/B/C | no x3 | false x3 | CONFIRMED |
| S3 A/B | no / no | false / false | CONFIRMED |
| S3 C | override text | true + fact cell override | CONFIRMED (see section 3) |
| S4 A/B/C | yes / yes / no | true / true / false | CONFIRMED |
| S5 A/B/C | no x3 | false x3 | CONFIRMED |
| S6 | "replaced by S6-auto" x3 | "not computed here (human panel)" x3 | CONFIRMED as a renderer label. The json string still says "human panel"; minor |
| S6-auto | not met x3 | "not met" x3 | CONFIRMED |
| verdict | "no elevation over its corpus and baselines" x3 | same | CONFIRMED |
| H6 | no x3 | false x3 | CONFIRMED |
| verdict without the panel | "no elevation over corpus/baselines" x3 | same | CONFIRMED |

| calibration B item | verdict | note |
|---|---|---|
| Direction check: 0.0478 / 0.0177; 1.27 / 0.603; 0.875 / 0.00787; all kept | CONFIRMED | report.json corpus_mean lines 3361-3372; kept true x3 |
| Arm C rows (e.g. vdh 0.0111 vs 0.0177, CI [-0.0131, -0.000126], baseline shuffle_bars_sel [-0.0152, -0.00194]; multistrain p < 0.001, vs ckpt10_sel [-0.0104, -0.00161], p 0.999) | CONFIRMED | report.json lines 3663-3752 |
| Arms A, B, B0 | CONFIRMED (unchanged) | E12: report.json outside the S6 block is identical to the source report, which round 1 checked cell by cell |
| "all kept targets supported: no" x4 | CONFIRMED | success false (lines 3485, 3594, 3652, 3755) |

## 5. Publication note, S6 README and shipped files

| claim | verdict | evidence |
|---|---|---|
| Shipped files: key.json, judge1_runs.jsonl, README.md; no batches.jsonl | CONFIRMED | `eval/results/v2/s6/calib1890/` holds exactly these three |
| 700 published codes, 7 groups x 100 | CONFIRMED | key.json: 700 codes, all 700 in the 7 published groups (arm:C 100; arm:C + base:ckpt30_sel 200) |
| "700 of the key's 2608 (in 163 of 163 batches)" | CONSISTENT | 163 batches x 16 codes = 2,608 (E6: 16 code headers per batch; key.json `n_batches` 163) |
| Judge-1 rows 3500 | CONFIRMED | judge1_runs.jsonl has 3,500 lines |
| Unpublished groups' keys and rows left out of every published S6 file | CONFIRMED | No unpublished code is a key or row code. QXGL and MKNF occur in no key. |
| S6 README: "...and their codes appear nowhere" | **WRONG** | MKNF (held key: `base-v2-calib1890-real_continuation/real_continuation_00040`, group `base:real_continuation`) appears in `judge1_runs.jsonl` lines 1944 and 1959 (code PERH, batch_0091, runs 1 and 4, `recognised_text`). The report fact s6_publication_scope discloses this; the README contradicts it. All other codes named in `recognised_text` (PSIF, LUGE, TKVE, ABFJ, CMVR, ARUG, GKUO) are published arm:B codes. |
| Fact: QXGL is a calib1890 base:random excerpt; MKNF a base:real_continuation excerpt, named in two published calib1890 rows | CONFIRMED | Held key: QXGL = `base-v2-calib1890-random-s3/random_00008`, group base:random; MKNF as above |
| "2 excerpts carry a 4-bar copied span against the training split" | CONFIRMED | s6_excerpt_check.json: calib1890 `excerpt_copy_span_ge_4_bars` 2 (base:ckpt10 1, arm:C 1); main1909 0 |
| "6 carry prose lines" (fact) / "6 (4 main1909, 2 calib1890) with prose lines" (README) | **CORRECTED** | 6 is `excerpt_prose_flagged_3plus_lines` (4 + 2). Excerpts with any prose line: 9 (6 + 3). Say "6 carry 3 or more prose lines". In the calib1890 report, also say that the 2 are both calib1890 and the 6 span both experiments. |
| "no excerpt of any group is published" | CONFIRMED | No batches.jsonl. key.json and the rows carry no excerpt text. |
| Samples sentence (README and fact v2_samples_held) | CONFIRMED as consistent; the ruling itself is UNVERIFIABLE | Both say the pools follow after launch, once the copy-disqualified samples are removed and the text lines are checked. v2 "section 7" = Copying and originality (PREREG line 517). No owner-ruling record is in the evidence. |
| S6 README attributes holding the excerpts to the "director's rule, 2026-12-02"; the report attributes it to an "owner ruling" | INCONSISTENT (minor) | Align the attribution |
| Report README: published shas ce9eb0ca... / d2e7427f...; merged 842a05a7... / d7094c4b...; sources e6ef..., c0cf..., 3d5e..., 5003... | CONFIRMED vs E1 / E13 | Not recomputed |
| Report README: report_facts sha256 a2ddd193... | CONSISTENT | Equals report.json `report_facts_source` (line 10939); not recomputed |
| Report README: paths 363 / 87 | CONFIRMED | 363 and 87 lane-prefix occurrences in report.json and report.md |
| Report README: "The fact-check is `FACT_CHECK.md`" | **WRONG (dangling)** | No such file in `eval/results/v2/calib1890/` |
| Frozen manifests path-redacted | CONFIRMED | No home, /tmp or worktree paths in `eval/results/v2/frozen/`. The `sel-v2-calib1890-ckpt10C-s1.json` named in key.json exists. |

## 6. h4_blue_hash_seed and the operations facts (E8-E13)

| claim | verdict | evidence |
|---|---|---|
| Counts 194 / 221 / 5 and 2 of 40,243 split rows = one record in both training splits | CONFIRMED | E9 lines 278-279; round-1 sums |
| 23 unanalysable pieces not counted | CONFIRMED | E9 total `errors: 23` |
| PYTHONHASHSEED 0-9 + both orders = 12 realisations; 0 exceptions; 8 pieces with 3+ spellings | CONFIRMED | E10 line 395; E9 total |
| One piece moves at most 20 per 100 | CONFIRMED | E10 line 396 |
| Secondary means move at most 0.00124 | CONFIRMED | Maximum 0.00123897 (round 1) |
| Classifier share: no move for A, B, B0, C | CONFIRMED | E10: A and B0 intervals have zero width; B and C have no affected pieces |
| Classifier share moves at most 0.0195 | CONFIRMED | Largest is 0.57282 → 0.5534 = 0.01942 (calib1890 strict ngram3, n 206) |
| "small n-gram baseline groups (n 103 to 284; at most 0.0054 in any other group)" | CONFIRMED | n-gram groups range from n 103 (main1909 strict ngram3p) to n 284 (main1909 ngram5). The largest non-n-gram move is 0.00539 (main1909 strict ckpt10). |
| Mean score moves at most 0.0077 | CONFIRMED | 0.7573 → 0.76498 (calib1890 strict ngram5p) |
| Base rates move at most 1.0e-05 | CONFIRMED | E11: 1.0108e-05 |
| Superset / filtered population | NOT STATED, immaterial | See section 1, O3 |
| ops_clf_sequence_restart | CONFIRMED | E6 line 148; E4 e7f72b2 |
| ops_main1909_primary_restart: 14:32:40; 217 files written 13:27-14:32; rerun 14:34:30 → 21:34:44; 222 quarantined files kept until final | CONFIRMED | E7 lines 515-516 and 177-178; E2; E11 |
| ... "(222: the 217 cache files and 5 logs)" | PARTLY UNVERIFIABLE | 222 − 217 = 5. E7 shows only one log (the crash log) by name. |
| ops_report_workers | CONFIRMED with one note | E2, E3, E11. Only 2 and 4 workers were tested, yet two calib1890 sensitivities (strict_coherence, no_omr) ran at 6 (E2 launch lines). Suggest "(2 and 4 workers tested)". |
| ops_cache_integrity_pass: 1,057 / 0 invalid / 0 leftovers; 184 runs / 362 files; seed 20261201; 15/15 copies equal; 10/15 features equal; FAIL | CONFIRMED | E8; E11 `sample_seed` |
| ... "differ only in the H4 blue-note columns, for 1-3 pieces each" | CONFIRMED | E11 featdiff: only h4_blue3/5/7/any columns; per-table maximum 1, 2 or 3 pieces |
| ... the same difference in a feature file the report wrote itself | CONFIRMED | E8: ngram4p-s3, where the pre-warm wrote only copies; features false |
| ... "recomputing those pieces under fixed hash seeds reproduces both values" | CONFIRMED (by inference) | All 5 runs are scanned sensitive runs (E9 lines 225, 230, 242, 316, 317). The cached values are among the realisations (E10: 0 exceptions). With two spellings there are only two orders, both enumerated. |

## 7. Wording

| check | verdict |
|---|---|
| Company, employer or infrastructure names; personal names; home or machine paths in the four files | NONE FOUND. I searched for home and tmp paths, mount points, worktree names, user and host names, company and registry terms, and the internal IP. The only hits were false positives inside sha256 hex and the word "draws". Personal names are historical composers and editors only; the roles are "owner" and "director". |
| Unsupported claims | **2 found.** (a) classifier_references_v142 (report.md line 56) says "the report gives the anchors' counts by source" and "the report checks that none of the 422 carries one of those tags". Neither appears in report.json or report.md: the only "anchor" hits are inside fact texts, and the gate records hold no anchor or tag data. (b) Section 13 "Verdict: not present" (section 2 above). |
| Section 2 title "Report facts (deviations first)" | MISLEADING by omission. It lists one deviation. The three dated 2026-12-02 (s6_gate_collection, arm_c_s3_selected_pools, arm_c_s3_changes_note) are rendered in sections 13, 4 and 16 with no pointer from section 2. |
| Dangling internal references | "release gate GATES-STAGE5 section 8" (s6_publication_scope) is not in the repository. `FACT_CHECK.md` is not present (section 5). |
| PREREG 14.5 "Reported, not removed: ... style labels per arm (descriptive)" | OMISSION. No per-arm judge-1 style summary in section 13 |

---

## Required corrections

1. **S6 README** (`eval/results/v2/s6/calib1890/README.md`, line 5). Replace "and their codes appear nowhere" with wording such as: "their codes are in no key or row here; one of them, MKNF (a base:real_continuation excerpt), is named in judge 1's free-text `recognised_text` of two published rows (code PERH, batch_0091, runs 1 and 4), as the report's fact s6_publication_scope states."
2. **Section 13 verdict line.** "Rule: v2 section 14. Verdict: **not present**." Render the per-arm status, or drop "Verdict:". The `s6_auto` block has no `verdict` key.
3. **Judge 1's year MAE.** Add it to section 13: 33.1 years, n 177, from `gate_judge1_calib1890.json` (PREREG 14.3, line 852). The alternative is a dated fact disclosing why it is absent.
4. **classifier_references_v142.** The report contains neither "the report gives the anchors' counts by source" nor "the report checks that none of the 422 carries one of those tags". Add both, or reword to say where they are recorded.
5. **Prose-line count** (s6_publication_scope and the S6 README). "6 carry prose lines" → "6 carry 3 or more prose lines (9 carry at least one)". In the calib1890 report, state that the 2 copied-span excerpts are both calib1890 and the 6 are 4 main1909 + 2 calib1890.
6. **README** (`eval/results/v2/calib1890/README.md`). "The fact-check is `FACT_CHECK.md`": add that file (this fact-check) before publishing, or remove the sentence.
7. **Section 2.** After "deviations first", add a pointer to the deviations rendered elsewhere: arm_c_s3_selected_pools (section 4), s6_gate_collection (section 13) and arm_c_s3_changes_note (section 16).

Recommended (not blocking):
- Record the sensitivity reports' code commits.
- ops_report_workers: say "(2 and 4 workers tested)", since two calib1890 sensitivities ran at 6.
- Align "director's rule" and "owner ruling" for the held excerpts.
- Add a note that the no_omr "removed corpus 2" rows were outside the analysed corpus.
- Consider a note key beside `success.C.S3_coherence_not_below_baselines: true` in report.json.
- Fix the stale prereg-version string, the B0 "baseline pool: none / as for B" line, and the co-occurrence rounding.
- Mention that d835949 aligned the gate id order so the bootstrap CI reproduces the published gate record.
- Add per-arm style labels (PREREG 14.5).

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


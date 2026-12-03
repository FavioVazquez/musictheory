# Leakage audit record: v2 stage-5 publication set

Audits by the leakage-auditor agent (read-only) of eval/results/v2 before publication, 2026-12-02. Round 1 checked an earlier set that still held the 30 sample pools and the S6 excerpts; both were then held (owner and director rulings), and rounds 2 and 3 checked the set as published.

> Published as written by the checker, with one change: where a search-term list spelled out an infrastructure, machine-user, company or other-project name, the term is replaced by `[term withheld]` (publication rule: public text never names them). Nothing else is edited.

---

## Round 1

### Leakage audit: v2 stage-5 publication set (eval/results/v2)

Audited 2026-12-02 on branch [term withheld] (HEAD `3dd1651`; `eval/results/v2/` untracked; `eval/scripts/publish_v2.py` modified and uncommitted). The audit only read files. Every path below is relative to the repository root.

## Verdict

**Overall: ISSUE.** Nothing published lets post-cutoff knowledge reach training or generation. Blindness, the unseen-pool rules and the freeze provenance are clean. Three problems should be fixed or ruled on before release:
- **Corpus text in published pools.** The pools include about 828 samples that the copy check (section 7) disqualified for copying training-corpus spans. The longest copied span in a published group is 22 bars.
- **A false privacy claim.** The publication says the codes of dropped S6 groups appear in no published file. Two dropped codes do appear: QXGL (calib1890 `base:random`) in 5 report files, and MKNF (calib1890 `base:real_continuation`) in 2 judge rows.
- **Stale provenance.** The publication was written partly by an uncommitted version of `eval/scripts/publish_v2.py`.

| # | Item | Verdict |
|---|---|---|
| 1 | Corpus privacy | **ISSUE**: whole pools are published, including disqualified copies; MKNF appears in a published S6 row. Verbatim prose memorization was not checked |
| 2 | Unseen and held pools | CLEAN |
| 3 | Blindness and the seal | CLEAN |
| 4 | Hindsight leakage into the analysis | CLEAN, with low-severity provenance notes |
| 5 | Paths and identities | CLEAN |

## Findings

| Sev | What | Where | Evidence | Fix |
|---|---|---|---|---|
| medium | Published pools include samples the copy check disqualified (a copied span of at least 4 bars from the experiment's v2 training split). Those spans are corpus text, against "corpus pieces stay private". | `eval/results/v2/samples/*` (each pool has all 2,000 samples); counts from `eval/results/v2/{main1909,calib1890}/report.json` `.copy` | main1909: A 212, B 38, ckpt10 148, ckpt30 162. calib1890: A 240, B 28. Total about 828 of 60,000. Longest copied span (`copy_bars_max`): main1909 B 22.0, A 18.2, ckpt10 16.7, ckpt30 12.3; calib1890 A 11.2, B 10.7. S6 rows are not affected: they come from the coherent, non-copy population. | Remove the disqualified sample ids from the published pools (record the removed ids and counts in POOLS.json and the README), or get an explicit owner ruling that copies may ship. |
| medium (not checked) | Generated prose can reproduce corpus books verbatim. The section 7 copy check covers music only. | `eval/results/v2/samples/*` | 1,176 published samples have at least 3 prose lines of 8 or more words: A 178, B 38, ckpt10 698, ckpt30 262. No verbatim-text check against the text corpus was run in this audit. | Run an n-gram (e.g. 50-character) overlap scan of these samples against the training text shards before release, or record the owner's ruling. |
| low | A dropped S6 code appears in published judge output: MKNF, a calib1890 `base:real_continuation` piece (group taken from the held key `runs/s6/scored-keys/b-af35b0736fb1e4c9.key.json`). It contradicts the README claim "their codes appear nowhere". No piece text is exposed. | `eval/results/v2/s6/calib1890/judge1_runs.jsonl` lines 1944 and 1959 (code PERH, batch_0091) | `"recognised_text": "no (the same opening appears in MKNF and GKUO)"` and `"... same opening figure as MKNF and GKUO; looks like a known hornpipe ..."`. The judge also says the arm-B excerpts PERH and GKUO share an opening with the real continuation of their seed piece. They passed the 4-bar copy rule, so this is not a disqualified copy. | Mask unpublished codes inside `recognised_text` (e.g. `[unpublished code]`), or reword the README claim. |
| low | A dropped S6 code appears in report text: QXGL, a calib1890 `base:random` code, in the `s6_judge_runs_invalid` report fact. It contradicts `s6_publication_scope` ("their codes appear in no published file"). | `eval/results/v2/main1909/report.{json,md}`, `eval/results/v2/calib1890/report.{json,md}`, `eval/results/v2/control/report.json` (source: `eval/v2/report_facts.json` around line 112) | "batch_0062's three invalid attempts ... each missed the same excerpt code (QXGL)" | Append a dated report-facts correction that replaces the code with "one excerpt code of an unpublished group", or narrow the scope sentence. |
| low | The publication came partly from an uncommitted script. The script was edited after most outputs were written, and `frozen/README.md` carries the edited text. The README "published at eval commit 3dd1651" is therefore not exact. | `eval/scripts/publish_v2.py` (`git diff HEAD`: 2 lines in the frozen README text); timestamps: script 00:45:24, `frozen/README.md` 00:45:26, POOLS.json 00:43:11, `main1909/report.json` 00:42:51 (2026-12-02 UTC) | The `frozen/README.md` example path `model-lane:runs/main-v2-main1909-100m-v2r1x-s0/ckpt/best.pt` matches the edited text, not HEAD's | Commit the script, regenerate the whole set from that commit, and confirm the regenerated set is byte-identical. |
| low | `main1909/README.md` (and its calib1890 counterpart) say "The fact-check is `FACT_CHECK.md`", but no such file is in the published folders. | `eval/results/v2/main1909/README.md` line 3 | `ls eval/results/v2/main1909` lists README.md, report.json, report.md | Add the file or drop the sentence. |
| info | The reports' `prereg_version` string still reads "... not frozen; the director freezes it ...". `provenance.protocol.verified` is true, so this is cosmetic. | `eval/results/v2/*/report.json` `.prereg_version` | quoted above | Optional: add a note in the README. |
| info | Arm B samples begin with the seed bars from the public prompt lists, as expected. | `eval/results/v2/samples/gen-v2-*-B-s*` | 152 distinct prompt_ids, all in `eval/prompts/v2/B_{main1909,calib1890}.jsonl` (0 missing, 0 source-id mismatches). In a check of every 10th B sample (2,000 samples), 2,000 of 2,000 start with the prompt's `abc` text exactly. A, ckpt10 and ckpt30 rows are unconditional (`prompt_id` null, 3 prompt tokens). | None. Note in the README that B samples contain public seed bars. |
| info | The judge's free text names post-1909 works ("Ravel's Bolero, 1928"). This is evaluation output only and does not feed back into training or sampling. | `eval/results/v2/s6/main1909/judge1_runs.jsonl` | `recognised_text` values | None. |

## Item details

### 1. Corpus privacy: ISSUE
- **POOLS.json:** 30 pools, all with `origin: "generated"`; arms A ×10, B ×10, ckpt10 ×5, ckpt30 ×5. The directories match POOLS.json exactly.
- **Files per pool:** each pool holds `SHA256SUMS` and `samples/` with 2,000 `.abc` files plus `index.jsonl`. File names carry only the prefixes `A-`, `B-`, `ckpt10-` and `ckpt30-`. The set of index sample_ids equals the set of files. All 60,030 SHA256SUMS entries verify.
- **S6 key.json, both experiments:** 700 codes each. The groups are exactly the seven allowed groups at 100 each (`arm:A`, `arm:B`, `arm:C`, `base:ckpt10`, `base:ckpt30`, `base:ckpt10_sel`, `base:ckpt30_sel`). Every sample_id prefix matches its group (A-, B-, C-, ckpt10-, ckpt30-). The pools are only `gen-v2-*-{A,B,ckpt10,ckpt30}-s*` and `sel-v2-*-{C,ckpt10C,ckpt30C}-s*`.
- **Codes in published pools:** 600 codes point into published pools (main1909 400, calib1890 200), and all of their sample files exist. calib1890's ckpt10 and ckpt30 rows point to frozen-manifest ids only, because those pools are not among the 30.
- **Against the sealed full keys** (`runs/s6/scored-keys/`, sha256 `93bde2ce...` for main1909 and `db6fe7cd...` for calib1890, both equal to the seal): the sealed keys hold 2,886 (main1909) and 2,608 (calib1890) codes, and exactly 700 per experiment belong to the allowed groups. The 700 published codes are exactly those, with 0 group, batch or shift mismatches.
- **batches.jsonl:** 700 rows per experiment, fields `{batch, code, excerpt}`. Each of the 1,400 excerpts appears verbatim in its sealed batch file, and all 344 sealed batch files match the sha256 in the seal. No excerpt contains `%` lines or `unseen`. Excerpt headers use only the X, M, L, K and V fields.
- **Frozen manifests:** 145 manifests in `frozen/` hold only sample ids and hashes, with the keys `checkpoints, counts, created, index_sha256, n, run, samples`. The id prefixes are A, B, B0, C, ckpt10, ckpt30 and A_scores_only (control), with no held-out, n-gram or other baseline pools.
- **Reports:** no string in any report looks like ABC; examples are listed by id and path only.
- **Open problems:** the disqualified copies, the unchecked prose, and MKNF (see the table).

### 2. Unseen and held pools: CLEAN
- **Names:** no file or directory name matches pilot, armE, E0, scale, unseen, heldout, ngram, shuffle, random, anchor or real_cont.
- **Content:**
  - `v2pilot`, `"arm": "E`, `arm:E`, `gen-v2-*-E` and scale-check strings occur 0 times.
  - `^%+ *unseen` and `"unseen": true` occur 0 times in `samples/`, `s6/` and `frozen/`.
  - All 60,000 index rows lack the `unseen` key.
  - The 13 sample files that contain "unseen" and the 6 that contain "pilot" use the words in generated prose (e.g. "sings unseen, so", "Gently piloted to the park").
  - The single "E0" hit is in sample text. The ABC hits for "anchor" are sample text.
  - In the reports, "pilot" appears only as "pilot gate passed at 1x; no remedy" and in the data-audit limitation. No pilot share, copy rate or counts are published.
- **Pools:** exactly the 30 pools in POOLS.json; the frozen manifests contain no pilot or arm E entries.

### 3. Blindness and the seal: CLEAN
- **Seal not published:** `find eval/results/v2 -iname '*seal*'` returns 0 files. `scored_keys_seal.json` is only named in the two S6 READMEs; the file itself is not published.
- **judge1_runs fields:** 3,500 rows per experiment, all with exactly the fields `batch, code, hi, lo, model_id, recognised, recognised_text, run, style, year`. There is no free-text evidence field.
- **Runs and model id:** 5 runs per code, every row with model_id `claude-opus-5-5`.
- **Timing:** the keys were sealed at 2026-12-01T06:27:45Z and published on 2026-12-02, after the runs, which section 14 allows.
- `recognised_text` is a parsed field and carries the MKNF code (item 1).

### 4. Hindsight leakage into the analysis: CLEAN
- **Freeze checks:** `runs[*].frozen` is true for all 20 / 20 / 5 runs (main1909 / calib1890 / control), and no run has count errors. Every manifest commit is an ancestor of the report's `code_sha` and predates it. The latest manifest commits are 2026-12-01T05:12:00Z (main1909), 05:54:57Z (calib1890) and 2026-11-30T21:31:12Z (control). The `code_sha` commits are at 13:25:12Z (`1f7d06d`, main1909 and control) and 11:30:38Z (`53a482c`, calib1890).
- **Baselines:** all 101 baseline freeze checks per experiment read "match manifest committed".
- **Provenance flags:** `eval_tree_clean` is true (only `eval/.claude/` harness files are ignored as untracked), and `prereg_committed_unchanged` is true.
- **Protocol shas:**
  - `protocol.prereg_sha256` `dbae7000...` equals `main:docs/v2/prereg.json`.
  - `amendments_sha256` `7c3fd1c9...` equals `main:docs/v2/amendments.json`.
  - `preregistration_sha256` `d7aaa920...` equals `eval/v2/PREREGISTRATION.md`.
  - The freeze commit is `4f61394` (2026-11-23).
- **Report notes:** no "NOT a pre-registered analysis" or "uncommitted" note appears in any report or sensitivity entry.
- **Arm C selection is knowledge-free:** `eval/src/mtselect/select.py` imports only `mtcoh.coherence`, `mteval.freezing`, `mteval.io` and `mteval.piece`, plus lazy imports of `mtcoh.frozen`, `.inputs` and sklearn NearestNeighbors. Importing it loads only `mtcoh`, `mtcoh.coherence`, `mteval`, `mteval.freezing`, `mteval.io`, `mteval.piece`, `mtselect` and `mtselect.select`; no features, theory, classifier, stats or report module loads. This is enforced by tests at `eval/tests/test_protocol_guards.py:19` and `:198`.
- **Low notes:** the uncommitted script, the missing FACT_CHECK.md and the "not frozen" version string (see the table).

### 5. Paths and identities: CLEAN
These patterns were grepped case-insensitively over the whole tree (60,225 files) and returned 0 files: [term withheld], [term withheld], [term withheld], `/mnt/`, `/tmp/`, [term withheld], `~/`, [term withheld], the owner's first name and surname, the company's domain, name and abbreviations, the package-registry names, the private IP prefix, [term withheld], [term withheld], [term withheld], and e-mail addresses.

The remaining hits are false positives:
- [term withheld]: hex digests in the frozen manifests and reports.
- `IHS`: the S6 code IHSE and OCR-like generated text.
- `anthropic`: "philanthropic" in 2 generated samples.

Lane prefixes such as `model-lane:runs/...` are repository-relative.

---

## Round 2

### Leakage audit, round 2: v2 stage-5 publication set (eval/results/v2)

Audited on 2026-12-02 on branch [term withheld]. The audit only read files. The published set holds 162 files, all written between 01:14:10 and 01:14:12 UTC. The set was published at commit `b0331cb`. During the audit the branch moved on to `3d7ff5c` and gained uncommitted edits (see item 5). Every path below is relative to the repository root.

## Verdict

**Overall: CLEAN for leakage. Two low-severity issues, plus one release-process condition.**

- **What was checked:** the published set contains no corpus or generated music text, and no excerpt text. Only the 7 allowed S6 groups are published. No dropped group's code appears in any code field. The two dropped codes named in text (QXGL and MKNF) are disclosed in report fact `s6_publication_scope`. There are no held or unseen pool names, and the seal file is not published. The judge rows hold the parsed judge-1 fields exactly. Provenance is consistent with `b0331cb`, and the tree contains no paths or identities.
- **Open (low):**
  - The S6 READMEs still say the dropped groups' "codes appear nowhere". This contradicts the report fact.
  - Two README sentences are stale: one points to a FACT_CHECK.md that is not published, the other to "published pools" that are now held.
- **Condition:** `HEAD` has moved past the published commit, and the fact file is being edited. The set is stale against the current tree. Regenerate it from a committed `HEAD` and re-run the quick checks below before shipping.

| # | Item | Verdict |
|---|---|---|
| 1 | Round-1 findings | 5 resolved or moot, 1 partly resolved (README wording), 1 still open (FACT_CHECK.md), 2 info items unchanged |
| 2 | Corpus privacy | CLEAN (one low README contradiction) |
| 3 | Unseen and held pools | CLEAN |
| 4 | Blindness | CLEAN |
| 5 | Provenance | CLEAN for the set as built at `b0331cb`. **ISSUE (process):** the set is stale against `HEAD` `3d7ff5c` and the uncommitted fact edits |
| 6 | Paths and identities | CLEAN |

## Findings

| Sev | What | Where | Evidence | Fix |
|---|---|---|---|---|
| medium (process) | The published set predates the current tree. Two commits landed after the publish commit `b0331cb` (01:14:10Z): `14e3fec` (01:18:53Z) and `3d7ff5c` (01:19:04Z). Both change `eval/v2/report_facts.json` (texts of `s6_gate_collection`, `arm_c_s3_selected_pools`, `arm_c_s3_changes_note`) and the render/report code. More edits are uncommitted, including the `s6_publication_scope` text, which gains "in the main1909 and calib1890 S6-auto sets" and "The score-only control was not scored by S6-auto." | `eval/results/v2/*/README.md` line 8 (report facts sha256 `a2ddd193...`); `eval/v2/report_facts.json` | report_facts.json sha256 at `b0331cb` = `a2ddd193...`; at `HEAD` = `707090c9...`; working tree = `31c4de92...`. `git status`: `M eval/src/mteval/render_v2.py`, `M eval/src/mteval/report_v2.py`, `M eval/tests/test_report_v2_sens.py`, `M eval/v2/report_facts.json` | Commit the edits, then regenerate the whole set from that clean `HEAD` with `eval/scripts/publish_v2.py`. Re-run checks 2 and 6 below (the dropped-code scan and the path/identity grep); they take minutes. |
| low | The S6 READMEs still say that the dropped groups' "codes appear nowhere". The report fact `s6_publication_scope` says two of them are named in text. The same README calls the judge's free-text evidence "not part of the parsed record", yet the parsed field `recognised_text` is free text and is where MKNF appears. | `eval/results/v2/s6/main1909/README.md:5`, `eval/results/v2/s6/calib1890/README.md:5` (text from `eval/scripts/publish_v2.py`, `s6_readmes`) | "...are left out of every file here, and their codes appear nowhere; each batch the judge read also held them." The calib1890 `judge1_runs.jsonl` lines 1944 and 1959 contain "MKNF". | Change the sentence to "...their codes appear only where report fact s6_publication_scope names them (QXGL, MKNF)". Or mask the two codes in `recognised_text`. |
| low (round-1, still open) | The report READMEs name a FACT_CHECK.md that is not published. | `eval/results/v2/{main1909,calib1890}/README.md:3` | "The fact-check is `FACT_CHECK.md`." Each experiment folder holds only README.md, report.json and report.md. | Publish the file, or drop the sentence. |
| low | `frozen/README.md` refers to published pools that are now held. | `eval/results/v2/frozen/README.md:3` | "...the published pools carry a SHA256SUMS file for the public check." No `samples/` folder or SHA256SUMS file is published. | Reword to "the pools, when published, carry a SHA256SUMS file". |
| info | `provenance.prereg_committed_unchanged` is vacuous for v2. It runs `git diff` on the generated `runs/<report>/prereg_effective.json`, which is git-ignored, so the result is always true. The real check is `provenance.protocol.verified`, which is true. | `eval/src/mteval/report.py:58-70`, `eval/src/mteval/report_v2.py:471-478`; all three `report.json` files | `provenance.prereg_sha256` `39ace836...` equals the sha256 of `runs/report-v2-*/prereg_effective.json`, and that file is git-ignored. `protocol.prereg_sha256` `dbae7000...` equals `main:docs/v2/prereg.json`. | Optional: label the flag in the README or the code, or drop it for v2. |
| info | 11 four-letter code strings occur in both experiments' keys with different meanings. Example: main1909's published HIAH, NOWE and OJRX are dropped-group codes in calib1890's sealed key. 8 go each way main1909→calib1890 and 3 calib1890→main1909. Codes are scoped per experiment, so nothing is exposed. A naive cross-file scan does flag them. | `eval/results/v2/s6/main1909/key.json` | A per-experiment scan finds 0 dropped codes in any code field. | None. Scan per experiment. |
| info (round-1, unchanged) | The `prereg_version` string still reads "... not frozen; the director freezes it ...". | `eval/results/v2/*/report.json` `.prereg_version`; `report.md:21` | `protocol.verified` is true | Optional README note. |
| info (round-1, unchanged) | The judge's free text names post-1909 works, for example "Ravel's Bolero, 1928". This is evaluation output only. | `eval/results/v2/s6/main1909/judge1_runs.jsonl` (code WMCY) | `recognised` is false in all 7,000 rows | None. |
| info | The README count "6 with prose lines" counts excerpts with 3 or more prose lines. Counting any prose line gives 9 (6 main1909, 3 calib1890). | `runs/factcheck/s6_excerpt_check.json`; the S6 README and `s6_publication_scope` | `excerpt_prose_flagged_3plus_lines` 4+2; `excerpts_with_any_prose_line` 6+3 | Optional: say "3 or more prose lines". |

## Item details

### 1. Round-1 findings

| Round-1 finding | Status | Evidence |
|---|---|---|
| Disqualified copies in published pools (medium) | **Resolved** | No `samples/` folder, `POOLS.json` or `.abc` file in `eval/results/v2`: `find` counts 0. The fact `v2_samples_held` (2026-12-02) and the README say the pools follow after launch, once copies are removed and text overlap is checked. |
| Generated prose not checked against the text corpus (medium, not checked) | **Resolved for this set** (deferred to pool release) | No sample or excerpt text is published, and no `batches.jsonl`. The prose check is recorded as a condition in `v2_samples_held`. |
| MKNF in published judge rows (low) | **Partly resolved** | Disclosed in `s6_publication_scope` (all three reports). The README claim "codes appear nowhere" is still there (see the findings table). |
| QXGL in report text (low) | **Partly resolved** | Same disclosure, and the same README contradiction. |
| Publication from an uncommitted script (low) | **Resolved** | `git diff HEAD -- eval/scripts/publish_v2.py` is empty. The script was last changed in `b0331cb`. That commit's object was written at 01:14:10.243Z; the first published file at 01:14:10.443Z and the last at 01:14:12.79Z. The README's "published at eval commit `b0331cb8705d...`" comes from `git rev-parse HEAD` inside the script. |
| FACT_CHECK.md missing (low) | **Still open** | See the findings table. |
| `prereg_version` says "not frozen" (info) | Unchanged | Cosmetic. |
| Arm B samples start with public seed bars (info) | Moot | No samples are published. |
| Judge names post-1909 works (info) | Unchanged | Evaluation output only. |

### 2. Corpus privacy: CLEAN (one low README issue)

**No music or excerpt text is published.**
- There is no `batches.jsonl`, no `.abc` file and no `samples/` folder.
- Grep finds 0 ABC header lines (`X:`, `K:`, `L:1/n`) in the whole tree. Bar-line runs occur only in markdown tables.
- `recognised_text` is at most 144 characters and `style` at most 106. A scan for notation (`|`, note-digit patterns, quotes, `K:`/`X:`) finds 0 suspicious rows.
- Report `examples` list sample ids and paths only.

**key.json groups are exactly the 7 allowed groups.**
- Each experiment has arm:A, arm:B, arm:C, base:ckpt10, base:ckpt30, base:ckpt10_sel and base:ckpt30_sel, at 100 each.
- The published codes are exactly the sealed key's allowed codes with role "scored", 700 per experiment, with 0 mismatches in group, batch, shift or id.
- The sealed keys are `runs/s6/scored-keys/b-73f8e6000a819b1e.key.json` (sha256 `93bde2ce...`) and `runs/s6/scored-keys/b-af35b0736fb1e4c9.key.json` (`db6fe7cd...`). Both equal `eval/v2/s6/scored_keys_seal.json`, sealed at 2026-12-01T06:27:45Z.
- Every key pool resolves to a published frozen manifest that contains the `sample_id` (0 missing). The pools are only `gen-v2-*-{A,B,ckpt10,ckpt30}` and `sel-v2-*-{C,ckpt10C,ckpt30C}`.

**No dropped code in a code field.** Checked per experiment against the sealed key (2,186 dropped codes in main1909, 1,908 in calib1890): 0 in `key.json` and 0 in `judge1_runs.jsonl` `code`.

**Text mentions are exactly the two disclosed codes:**
- QXGL (calib1890 `base:random`) appears in the `s6_judge_runs_invalid` and `s6_publication_scope` facts in all six report files, `{main1909,calib1890,control}/report.{json,md}`.
- MKNF (calib1890 `base:real_continuation`) appears in `s6_publication_scope` in the same six files, and in `recognised_text` of `eval/results/v2/s6/calib1890/judge1_runs.jsonl` lines 1944 and 1959 (code PERH, batch_0091, runs 1 and 4).
- No other dropped code of either experiment appears in any report, README or judge text field.
- `s6_publication_scope` says: "Two of their codes are named in text: QXGL (a calib1890 base:random excerpt, ...) and MKNF (a calib1890 base:real_continuation excerpt), which judge 1's free-text recognised field mentions in two published calib1890 rows".

### 3. Unseen and held pools: CLEAN

**Names and strings:**
- 0 hits for `v2pilot`, `arm:E`, `"arm": "E`, `gen-v2-*-E`, `\bE0\b`, `scale[-_ ]check`, `scalecheck` and `unseen`.
- "pilot" appears only in protocol text ("pilot gate passed at 1x; no remedy", "Pilot coherence gate (50%)") and in the `text_val_cross_edition_duplicates` fact.
- "arm E" appears only in amendment ids (`A6-armE-S2`, `A6-armE-S4`), the changes table and one bootstrap note.

**Reports:**
- Run sets are A, B, B0 and sel C (main1909 and calib1890), and 5 armA pools for the control.
- No arm E key or E/pilot pool name appears.
- S6 status covers A, B and C only.

**Frozen manifests:**
- All 145 have exactly the keys `checkpoints, counts, created, index_sha256, n, run, samples`.
- Every `samples` value is a 64-hex sha256. Id prefixes: A, B, B0, C, ckpt10, ckpt30, A_scores_only.
- No manifest name matches pilot, armE, E0, scale, unseen, heldout, ngram, shuffle, random, anchor or real.
- All 145 match the README table: the published sha256 is correct, the original sha256 equals `eval/frozen/<name>`, and every field except the checkpoint path is identical to the original.
- `sel-v2p1-*` (the arm C phase-one-rule sensitivity) is a published exploratory selection, not a held pool.

### 4. Blindness: CLEAN

- **Seal not published:** `find eval/results/v2 -iname '*seal*'` returns 0. `scored_keys_seal.json` is only named in the S6 READMEs.
- **judge1_runs fields:** each of the 7,000 rows (3,500 per experiment) has exactly `batch, code, hi, lo, model_id, recognised, recognised_text, run, style, year`. That is the six `JUDGE1_FIELDS` plus batch, run, code and model_id.
- **Re-derivation:** every row was re-derived from the raw runs under `runs/s6/scored/runs/{exp}/run{r}/{batch}.json` with `mtjudge.s6.parse_run`. Result: 0 mismatches, 3,500 of 3,500 per experiment.
- **Runs:** 5 runs per code, model id `claude-opus-5-5` only.
- **key.json:** carries no batch path. `invocation` is the template "Batch file: {path}".

### 5. Provenance: CLEAN as built; ISSUE (process) against the current HEAD

**report.json provenance:**
- `runs[*].frozen` is true for 20/20 runs (main1909), 20/20 (calib1890) and 5/5 (control).
- `eval_tree_clean` is true, with only `eval/.claude/` ignored.
- `prereg_committed_unchanged` is true, but vacuous (see the findings table).
- `protocol.verified` is true. `protocol.prereg_sha256` `dbae7000...` equals both `main:docs/v2/prereg.json` and `cff4acd:docs/v2/prereg.json`.
- `amendments_sha256` `7c3fd1c9...` equals `main:docs/v2/amendments.json`.
- `preregistration_sha256` `d7aaa920...` equals `eval/v2/PREREGISTRATION.md`.
- `code_sha` `1f7d06d` (main1909, control) and `53a482c` (calib1890) are ancestors of `b0331cb`. The protocol commit `cff4acd` is in `main`.

**README "published at eval commit `b0331cb8705d...`":** this commit's `publish_v2.py` produced the files.
- The script is unchanged since `b0331cb`. The commit object time (01:14:10.243Z) precedes every published file (01:14:10.443Z to 01:14:12.79Z).
- The README sha256 table matches every published file: 6 report files and 4 S6 files.
- The report-facts sha256 in the README (`a2ddd193...`) equals `b0331cb:eval/v2/report_facts.json`.
- **Not done:** a byte-exact regeneration, because the brief was read-only, so no scratch output was written.

**Stale against HEAD:** see the medium finding.

### 6. Paths and identities: CLEAN

Grepped case-insensitively over all 162 files. These patterns returned 0 files:
- Paths and hosts: [term withheld], [term withheld], [term withheld], `/mnt/`, `/tmp/`, [term withheld], `/var/`, `/opt/`, `~/`, [term withheld], lane worktree names (`lane-[a-z]+-[0-9a-f]{6}`), [term withheld], [term withheld], `http(s)://`, `C:\`.
- Personal identity: the owner's first name and surname (with and without the accent), and e-mail addresses.
- Company: the company's domain and name variants, and its subsidiaries.
- Infrastructure: [term withheld], [term withheld], [term withheld], the private IP prefix, [term withheld], [term withheld].
- Other projects on the box: [term withheld], [term withheld], [term withheld], [term withheld].

The remaining hits are false positives:
- [term withheld] occurs only inside hex digests (0 hits outside hex context).
- [term withheld] matches only as a substring (0 whole-word hits).
- "home" is the redaction note's "a home-relative path".
- `claude-opus-5-5` is the registered judge model id.

Path prefixes are only the lane prefixes: `model-lane:` (479), `eval-lane:` (586) and `data-lane:` (9).

---

## Round 3

### Leakage audit, round 3 (quick): v2 stage-5 publication set (`eval/results/v2`)

Audited 2026-12-02 on branch [term withheld]. The audit only read files. The published set holds 162 files: 150 `.json`, 2 `.jsonl` and 10 `.md`. All were written between 01:30:33.68Z and 01:30:35.77Z. `HEAD` is `9f29eaf` (committed 01:30:19Z). The set itself is untracked output (`?? eval/results/v2/`). Every path below is relative to the repository root.

## Verdict

**CLEAN for leakage.** All three round-2 low findings and the process condition are resolved. One round-1 low finding is still open: the READMEs point to a `FACT_CHECK.md` that is not published. It discloses nothing.

| # | Check | Result |
|---|---|---|
| 1a | S6 READMEs: "codes appear nowhere" claim, and the description of the free-text fields | Resolved |
| 1b | `frozen/README.md` no longer refers to "published pools" | Resolved |
| 1c | Process: the set was regenerated from a committed `HEAD` whose `publish_v2.py` produced the files | Resolved |
| 2 | No music text; the 7 allowed groups; no dropped code in a code field; no seal file; no paths or identities | CLEAN |
| 3 | New facts `s6_judge1_year_mae_and_anchors`, `prereg_version_string`, `h2_wnbd_outlier` | CLEAN: nothing private disclosed |

## Findings

| Sev | What | Where | Evidence | Fix |
|---|---|---|---|---|
| low (round-1, still open) | The report READMEs name a fact-check file that is not published. | `eval/results/v2/{main1909,calib1890,control}/README.md:3` | "The fact-check is `FACT_CHECK.md`." Each folder holds only `README.md`, `report.json` and `report.md`. | Publish the file, or drop the sentence in `eval/scripts/publish_v2.py`. |
| info (known) | Four-letter codes collide across experiments: a code published in one experiment can be a dropped code in the other. Codes are scoped per experiment, so nothing is exposed. | `eval/results/v2/s6/*/key.json`, `judge1_runs.jsonl` | A cross-file scan flags 3 main1909-dropped strings in calib1890 files and 7 calib1890-dropped strings in main1909 files. Every one is a published code of the file's own experiment. A per-experiment scan finds 0. | None. Scan per experiment. |
| info (disclosed) | Two dropped calib1890 codes are named in text: QXGL and MKNF. | All six `report.{json,md}`; `eval/results/v2/s6/calib1890/judge1_runs.jsonl:1944,1959` (`recognised_text` of code PERH) | Report fact `s6_publication_scope` names them, and the S6 READMEs now point to that fact. | None. |

## 1. Round-2 findings and the process condition

**S6 READMEs** (`eval/results/v2/s6/{main1909,calib1890}/README.md:5,9`):
- `grep -rn "appear nowhere"` finds 0 hits. The text now reads: "none of their codes is a key or a judge row. Judge 1's free-text answers may name other excerpts of the same batch; the report fact s6_publication_scope lists the two unpublished codes named in published text."
- The files section now says: "`style` and `recognised_text` are the judge's short free-text answers, and nothing else of its output (such as its reasoning) is published."
- Both statements match the data:
  - 0 dropped codes in `key.json` or in the row `code` field.
  - The only dropped codes in text are the two disclosed ones.
  - The row fields are exactly `batch, code, hi, lo, model_id, recognised, recognised_text, run, style, year` in all 3,500 rows per experiment.
- The prose-line count is clarified: "6 with three or more prose lines ...; 9 with at least one prose line".

**`frozen/README.md:3`** now reads "the sample pools, when published, carry a SHA256SUMS file". `grep "published pools"` finds 0 hits.

**Process condition:**
- `git status`: no tracked change under `eval/`. Only `eval/.claude/` and `eval/results/v2/` are untracked.
- `git diff HEAD --stat -- eval/scripts eval/src eval/v2` is empty.
- `git log -1 -- eval/scripts/publish_v2.py` is `9f29eaf` (2026-12-02T01:30:19Z). Every published file is newer: 01:30:33.68Z to 01:30:35.77Z.
- All three report READMEs say "merged and published at eval commit `9f29eaf85f9bf820597d80fbb7c1e1a79747ee20`", which is `HEAD`.
- The report-facts sha256 in the READMEs is `37bcfddb...`. It equals both `HEAD:eval/v2/report_facts.json` and the working-tree file.
- The README sha256 tables match all 10 report and S6 files: 6 report files and 4 S6 files.
- Every fact text in each published `report.json` equals the committed fact text, 31 of 31 in all three reports.
- Not done: a byte-exact regeneration, because the brief was read-only.

## 2. Corpus privacy and identity (bounded repeat)

**Music text:**
- No `.abc` file, no `batches*`, no `samples/` folder, no `SHA256SUMS` and no seal file. The only `-iname 'pools*'` hits are the 5 frozen manifests `frozen/pools-v2-control-100m-s*-armA.json`.
- 0 ABC header lines (any `^[A-Z]:` field, or `X:n`, `K:`, `L:1/n`, `M:n/n`).
- Notation-like bar patterns: 179 hits, all in markdown table rows of `report.md`.
- Judge text fields: `style` is at most 106 characters and `recognised_text` at most 144. A scan for notation (bar lines, note-length digits, header fields, quotes) finds 0 rows.
- `recognised` is false in all 7,000 rows. The only model id is `claude-opus-5-5`.
- All 145 frozen manifests have exactly the keys `checkpoints, counts, created, index_sha256, n, run, samples`. Every sample value is a 64-hex sha256.

**`key.json` groups:**
- Each experiment has exactly `arm:A`, `arm:B`, `arm:C`, `base:ckpt10`, `base:ckpt30`, `base:ckpt10_sel` and `base:ckpt30_sel`, at 100 each.
- The published codes are exactly the sealed key's codes in those groups with role `scored`, 700 per experiment. There are 0 mismatches in `pool/sample_id` against `id`, or in `group`, `batch` or `shift`.
- The sealed keys are `runs/s6/scored-keys/b-73f8e6000a819b1e.key.json` (main1909, sha256 `93bde2ce...`) and `runs/s6/scored-keys/b-af35b0736fb1e4c9.key.json` (calib1890, `db6fe7cd...`). Both match the hashes the S6 READMEs cite.
- The sealed keys' roles are `scored`, `anchor_pre` and `anchor_post`. No anchor is published.
- The published `key.json` carries no `batch_dir`. `invocation` is the template "Batch file: {path}".

**Dropped codes**, checked per experiment against the sealed key (2,186 dropped codes in main1909, 1,908 in calib1890):
- 0 in `key.json` and 0 in the `judge1_runs.jsonl` `code` field.
- In any text, only QXGL and MKNF (disclosed). GKUO, also named in the PERH rows, is a published calib1890 code.

**Paths and identities:** case-insensitive grep over all 162 files.
- Searched for:
  - absolute and home paths, the machine user, worktree and lane-worktree names, the sandbox tmp prefix, [term withheld] and `http(s)://` URLs
  - the owner's first name and surname (with and without accent), the owner's handle, and e-mail addresses
  - company name variants, the company domain and its subsidiaries
  - package-registry and CI infrastructure names, the private IP prefix, cloud-host names, key-file extensions
  - other projects on the box, tool and host words (ssh, tmux, systemd, GPU model and driver)
- Result: 0 hits except two false positives. One company-variant pattern matched an ordinary English phrase in the S6 README. "home" is the redaction note's "a home-relative path".
- Path prefixes are only `model-lane:` (479), `eval-lane:` (586) and `data-lane:` (9). There are 0 absolute paths.

## 3. New report facts

All three facts appear in all six report files with text identical to `eval/v2/report_facts.json:198-214`.

- **`s6_judge1_year_mae_and_anchors`** (`eval/v2/report_facts.json:202`) holds aggregate numbers only:
  - Year MAE 37.4 over 111 pieces and 33.1 over 177.
  - Anchor counts by source. The sources are public dataset or repository names (music21 corpus, Polish Humdrum scores, Essen folksong collection, PDMX, Mutopia, OpenScore Lieder, Densmore Teton Sioux, Creighton Nova Scotia, Scriabin, the Lassus tricinium project) with their public repository owners.
  - Tag counts for the reference file.
  - It contains no anchor text, no anchor ids, no codes and no held-pool contents.
  - The post-1909 anchors are evaluation-time material for the judge, never training data.
  - The cited gate records `eval/results/s6_gate_v2/gate_judge1_{main1909,calib1890}.json` are already committed (`git ls-files`).
  - Verdict: nothing private.
- **`prereg_version_string`** (`:208`) holds commit shas and a process note. `4f61394` and `cff4acd` both exist and are ancestors of `main`. Nothing private.
- **`h2_wnbd_outlier`** (`:214`) holds summary statistics for one unnamed piece (no id, path or text) and for arms B and B0. Nothing about unseen or held data. Nothing private.


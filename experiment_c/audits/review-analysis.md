# Review: Experiment C analysis code (`src/expc/analysis.py` at 7a59647)

**Verdict: NO LEAK; CONFORMS WITH NOTES.**
- Nothing in `analysis.py` can feed generation, selection or training.
- A non-dev run cannot read an unfrozen run.
- Before the first real analysis:
  - fix three deviations from the frozen text (D1-D3);
  - fix one cache-provenance problem: the dev runs already wrote the real corpus cache (L2);
  - record the code's choices where the text is ambiguous (A1-A9) as an amendment or implementation note.
- No C model output exists yet, so none of these changes can be outcome-driven.

Reviewer: `leakage-auditor` agent, 2026-11-24. The review read code only. It ran nothing on pools and modified
nothing.

Frozen reference: `docs/expc/PREREGISTRATION.md` on main (a208dc7 plus Amendment 1, 755b9a9). Amendment 1 changes no
analysis rule. `prereg.json` is sha-checked (`76b46d79…`).

## 1. Conformance (sections 4.3-4.5, 7, 8, 9)

**Matches the frozen text:**
- **Populations R and N.** Numbers come from the frozen `prereg.json` `populations`, applied identically to every
  group (`_populations`, 98-105). Parse errors count as not passing.
- **Copy disqualification at >= 4 bars against `c_train`** for arms, baselines and heldout_sel (104, 202-205).
- **References.** `c_train` for arm A; heldout_sel for arm C (`plan["reference"]`, 204).
- **Best baseline.** Per target, the highest mean among baselines with >= 100 analysed pieces (206-207). If no
  baseline qualifies, nothing is supported. That is conservative, and the text is silent on it.
- **Statistics.**
  - One-sided permutation test of the mean difference: `stats.perm_test_greater`, 10,000 permutations, seed
    20261121.
  - Holm across the 8 retained targets per arm x reference.
  - Bootstrap: 2,000 replicates, the arm resampled hierarchically by `train_seed` then piece.
  - "Supported" = Holm p < 0.05 and CI lower bound > 0 against both references (162-173, 208-219).
- **S1c, S2c, S3c, S5c** structure:
  - S2c: share of pieces with >= 2 targets above `c_train`'s p95, using `>` so a p95 of 0 counts any non-zero value;
    the real targets' share is reported for scale.
  - S5c: late layer = named composers with availability 1700-1750; Holm across the 7 eligible targets.
- **Verdict wording** comes from `prereg.json`. The headline is the weaker of R and N (272-276). If S4c could not be
  computed it is `None`, and "all five" cannot hold. That is conservative.
- **Print-dated corpus:** `first_pub_year` recorded, or `year_source` not a composer death. This reproduces option
  S's **1,983** `c_train` records exactly (recounted). Both the reference test and the late-layer test are repeated.
- **Exploratory voice strata** (1, 2, 3-4, 5+), gap closed, and `c_period4` mean.

### Deviations (fix before the first real analysis)

| # | Sev | Frozen text | Code | Fix |
|---|---|---|---|---|
| D1 | **medium** | Section 4.3: "a verdict wording holds only if it holds under **both** populations". Section 8: "proto-Classical features" (**naming the supported targets**). | When both populations give "proto-Classical", `min` picks R (the first of `("R","N")`), and the headline names **R's** supported list (248-249, 274-275). A target supported only under R is then named in the headline, so the wording holds under one population only. | Headline names the **intersection** of the supported sets. If both populations are proto but the intersection is empty, the text does not say what to do (see A9). Decide it by amendment now, before any output, e.g. "proto-Classical features (population-specific: R {…}, N {…})". |
| D2 | medium | S4c is a criterion per population ("every arm, target and criterion is computed under both", section 4.3). | Originality is computed once, on population N's analysed pieces (317-318), and reused for R (239-240). | Compute originality per population: N for N, R for R. It is cheap (200 pieces). Compute the `c_test` comparator per population too (305 uses `pass_N` only). |
| D3 | medium (direction favours a positive) | S4c: copies excluded; arm originality not below the lower end of the `c_test` 95% CI. Section 7: `c_test` has a 3.5% base rate of >= 4-bar spans against `c_train`. | Corpus pieces get no copy check (`corpus_features`, 145), so the `c_test` comparator keeps its copy-sharing pieces. Copies have low originality, which lowers `c_test`'s CI and makes S4c easier to pass. | Copy-check `c_test` against the same `c_train` index (it is not the index), and exclude >= 4-bar copies from the comparator, matching the arm's treatment. Or record the choice and its direction. |
| D4 | low | Section 9: "corpus trend per target (per-piece OLS on availability year, named composers, 1550-1750) and the arm mean's equivalent year". | Not implemented. | Add it (`mteval.stats.fit_trend` exists), or list it as not done in the report. |
| D5 | low | Section 9: "**every** arm-versus-corpus test of section 8 is repeated" with the print-dated corpus. | Only the reference test and the late-layer test are repeated. S2c's `c_train` comparison (share elevated, and the p95 thresholds) is not. | Repeat S2c against the print-dated `c_train` (thresholds from it). |
| D6 | low | S3c: "population pass share (section 4.3/4.4)", where the population includes "not disqualified as copies", compared with "the **best** baseline's". | The pass share ignores copies (231-235). It is compared with the **max over all** baselines, including those under 100. | Count copies as not passing. Name the comparator: max over all is stricter, and I'd keep it, but write it down. |
| D7 | low (descriptive) | Validation removed 3 copied targets. | The real targets' means, gap closed and S2c scale share use all targets in the population, copies included. | Copy-check the targets as in D3, or note it. |
| D8 | info | — | A 100,000-quarter piece-length cap (the eval lane's `piece_length_cap`, `extract.py:43`) is applied to every group; over-length pieces count as errors. It is not in the frozen text. | Record as an implementation note. |

### Places where the frozen text is ambiguous and the code chose

| # | Choice made | Comment |
|---|---|---|
| A1 | Holm against the best baseline runs across the 8 targets, each with its own best baseline (212-218). | A natural reading of "within each arm x reference". Record it. |
| A2 | The bootstrap clusters **only the arm** by `train_seed` (166). The reference side is resampled by piece, even when it has seed structure: heldout_sel (selected with each seed's model), `ckpt10`/`ckpt30`, and the seeded baselines. | The text says "resampled hierarchically by `train_seed`" without naming the side. Clustering seeded references too (`y_clusters`) is the conservative choice. I recommend it. |
| A3 | The >= 100 rule is applied per baseline **type**, pooled over its 3 seeds and recomputed per population. | The text says "pools with fewer than 100 analysed pieces". Record whether a pool means one seed or all three. |
| A4 | S2c compares the arm only with baselines that pass the >= 100 rule (`B_ok`, 227), but the text says "**every** baseline's". | This reading is lenient: a dropped baseline cannot fail S2c. Include every baseline with at least 1 analysed piece, or record the choice. |
| A5 | S2c's p95 thresholds and S5c's late layer come from population-filtered `c_train`. Arm C's S2c also compares against `c_train`, not heldout_sel, which is the literal text. | Consistent. Record it. |
| A6 | S5c "supported against the late layer" means Holm (7) p < 0.05 and CI lower bound > 0 against the late layer **only**, without the best-baseline condition. | Lenient reading. The alternative is to also require the target to be supported in section 8's sense. Decide now. |
| A7 | Originality: 200 arm pieces sampled with the statistics seed from all seeds pooled; `c_test` uses all its analysed pieces; the c_test CI is an unclustered bootstrap. | Matches section 7. Record that the 200 are pooled over seeds, not stratified by seed. |
| A8 | Real pieces (`c_train`, `c_test`, targets) get no copy check. | Correct for `c_train`, which is the index. See D3 and D7 for the other two. |
| A9 | Both populations proto-Classical with no common supported target. | Not covered by the text (see D1). |

## 2. Leakage / loop

- **No path into generation, selection or training.** Nothing imports `expc.analysis`
  (`grep -rn analysis experiment_c/src experiment_c/scripts experiment_c/vendor/model/src`).
- **It does not read `results/validation/`.** It recomputes features from the pinned build, sha-checked against
  `manifest.json` (128-134), and from frozen runs.
- **Its inputs** are `prereg.json` (sha-checked), the build files, the frozen run dirs named in the plan, and the
  `frozen/` manifests.
- **L1 (medium): a new copy of the per-piece target-score channel.** `runs/analysis/cache/corpus-c1750-v1.csv.gz`
  holds per-piece target scores for every `c_train` / `c_test` / target record, the M5 content in a new place.
  The per-run caches hold target scores for every sample of arms and baselines.
  - `select_c.py` refuses only `experiment_c/results/` paths, and the frozen isolation text names only `results/`.
  - The corpus cache **exists now**, and arm C-N, the null pools and heldout_sel may still be selected after it.
  - Fixes:
    - extend `select_c`'s refusal and test to `runs/analysis/`;
    - add an ordering rule: every selection (C, C-N, nulls, heldout_sel) is done and frozen before any non-dev
      analysis;
    - keep dev caches out of the project tree (L2).

## 3. The --dev path

- **A non-dev run cannot read an unfrozen run.**
  - `features_for_run` calls `check_frozen` before the cache lookup and exits unless `--dev` (109-111).
  - `check_frozen` requires the manifest to be **tracked in git and unchanged against HEAD**, and the files to match
    it (`mteval/freezing.py:92-111`; 39 manifests are tracked in `experiment_c/frozen/`).
  - Every plan dir (arms, baselines, references, unselected pools) goes through `load()` before anything else reads
    it. The originality texts are read from dirs that were already checked.
  - `EXPC_DEV_MIN_BASELINE_N` is refused without `--dev` (287-288; `test_refuses_dev_knob_without_dev`).
  - Unfrozen caches are keyed `-unfrozen`, so a non-dev run never looks them up.
- **L2 (medium): dev output already sits in the real cache and will be reused.**
  - The cache path is `ROOT/runs/analysis/cache` whatever `--out` is. The dev runs (08:35-08:39 UTC) wrote 30
    `*-unfrozen.csv.gz` files there, harmless, plus **`corpus-c1750-v1.csv.gz`**.
  - A non-dev analysis returns that corpus cache unconditionally (142-144). Its key has no code or feature version
    and no DEV label. So the real result's corpus side would come from a file written by a dev session.
  - The same applies to any **frozen** run analysed with `--dev`: its manifest-keyed cache would be reused by the
    real run even if `analysis.py`, `targets.py` or `coherence.py` changed in between.
  - Fixes:
    - key every cache by the build or run manifest sha256 **and** sha256 of `analysis.py` + `targets.py` +
      `coherence.py`;
    - in `--dev`, write caches under `$TMPDIR` (or `--out`), never `ROOT/runs/analysis/cache`;
    - have the lane delete the current `runs/analysis/cache/` before the first real analysis (I did not touch it).

## Commands run (read-only)

```
git log --oneline -3; git log --oneline main -- docs/expc; git show main:docs/expc/PREREGISTRATION.md > $TMPDIR/prereg_main.md
sed -n '/^## 7/,/^## 10/p;182,254p;426,460p' $TMPDIR/prereg_main.md
cat -n experiment_c/src/expc/analysis.py experiment_c/tests/test_analysis.py
sed -n 19,112p eval/src/mteval/stats.py; grep -n piece_length_cap eval/src/mteval/extract.py
grep -n "def check_frozen" -A 40 eval/src/mteval/freezing.py; git ls-files experiment_c/frozen | wc -l
grep -rn analysis experiment_c/src experiment_c/scripts experiment_c/vendor/model/src
python3 -I -c '<count c_train records with first_pub_year or year_source not composer_death>'   # 1983
ls -la --time-style=full-iso experiment_c/runs/analysis/cache
```

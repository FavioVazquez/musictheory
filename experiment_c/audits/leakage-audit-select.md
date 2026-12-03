# Leakage audit: Experiment C arm C selection code (commit 7b0e7bf)

**Verdict: CLEAN WITH NOTES.** Nothing target-aware can reach selection.
- The transitive import set is detector-free.
- The population thresholds are read only from the frozen `prereg.json`, with its SHA-256 checked.
- `groove_consistency` is identical to eval's by construction, not only on `c_val`.
- One rule-conformance issue (N1) should be fixed before generation. The NLL floor is per *call*, not per *model*, so
  a pool holding more than one `train_seed` would be selected with one model's `c_val` floor. This is not a leak.

Auditor: `leakage-auditor` agent, 2026-11-24. The audit is read-only; I ran 7 targeted tests in one process.
Frozen rule: `docs/expc/PREREGISTRATION.md` section 5.2 on main `a208dc7`.

## Answers

**Does `select_c` implement section 5.2 exactly?** Yes for the steps, the order and the numbers, apart from N1 and N2.

| Frozen step | Code (`src/expc/select_c.py`) | OK |
|---|---|---|
| 2. Pool frozen | `check_frozen(pool_dir, frozen_dir)` before anything else (85-87) | yes |
| 3. Population R: bar validity >= p10 and groove >= p10 of `c_val` | `passes_r(p, pops["R"])` with `bar_validity_floor 0.60883`, `groove_floor 0.92639` from `prereg.json` `populations.R` (89-91, 113-116). C-N uses `passes` with `populations.N` | yes |
| 4. Voice bound p1-p99 of the reference sample | `reference_voice_bounds`: sounding-voice counts over the same pieces `reference_set` keeps (all 3,147 `c_train` pieces with attacks; fewer than 20,000, so no sampling), `np.percentile(…, [1, 99], method="nearest")`, inclusive (68-80, 117) | yes |
| 5. NLL <= p90 of own-model `c_val` NLL | `floor = percentile(val, 90)`; drops samples with NLL > floor or no NLL (96-97, 120) | yes, per call (**N1, N2**) |
| 6. 2,000 most novel; ties by `sample_id`; keep all if fewer | `mtselect.select.descriptors` / `novelty` against `reference_set(c_train)`; sort `(-novelty, id)`; `order[:n_keep]` (128-130) | yes |
| 7. Kept run written, then frozen | index rows copy the sample meta plus a `selection` label, then `selection.json` (133-143). The freeze is a separate step | yes |
| heldout_sel keep fraction 0.2 | `--keep-fraction`, exclusive with `--keep` (153-155) | yes |
| Selection-aware null | the same `select()` for any pool (baselines, `c_test`) | yes, if called per seed (N1) |

**Is the transitive import set detector-free? Yes.**
- In a fresh `python3 -I` process, `import expc.select_c` loads exactly `expc`, `expc.coherence`, `expc.select_c`,
  `mteval`, `mteval.freezing`, `mteval.io`, `mteval.piece`, `mtselect` and `mtselect.select`.
- I checked this independently of the test. `test_transitive_imports_are_detector_free` also imports
  `sklearn.neighbors` (lazy in `novelty`) and checks the full frozen forbidden list. Passed.

**Are thresholds read only from the frozen prereg.json? Yes.**
- `frozen_numbers()` hashes `experiment_c/prereg.json` against `76b46d79…`. That equals
  `git show a208dc7:docs/expc/prereg.json | sha256sum` and the file on disk.
- It reads only `["populations"]`.
- `test_refuses_a_changed_prereg` passed.
- The voice bounds and the NLL floor are computed at run time. The frozen text allows that: voice bounds come
  deterministically from `c_train`, and the NLL floor depends on the model.

**Can anything target-aware reach selection? No.**
- Inputs are only the frozen pool, the two NLL files, `c_train` (the reference) and `prereg.json["populations"]`.
- No `expc.targets`, `mteval.features`, `theory`, `stats` or `copying` module is loaded.
- `main()` refuses any `--pool`, `--nll`, `--val-nll` or `--out` path under `experiment_c/results/`
  (`test_refuses_a_results_path` and `test_source_never_names_results_paths_except_the_refusal` passed).
- **`groove_consistency`** (`coherence.py`) is a line-for-line copy of `mteval.features.form._groove_consistency`
  (`form.py:170-187`). The only difference is `piece.notes()` in place of `a.notes`, and
  `mteval.theory.Analysis.notes` *returns* `self.piece.notes()` (`theory.py:258-259`). So the two are identical by
  construction, on any input. `test_groove_consistency_matches_eval_on_c_val` (83 pieces, exact equality) passed.
- Groove consistency is part of P1's coherence floor, registered at 8592757 before any target was scored, and it is
  not one of the C targets.

## Notes

| # | Sev | What | Fix |
|---|---|---|---|
| N1 | medium (conformance, not leakage) | **The NLL floor is per call, not per model.** The frozen text says "per seed … p90 of *the same model's* NLL on `c_val`". `select()` groups the pool by `train_seed` (99-101) but takes one `--val-nll` file, so a pool with seeds 0, 1 and 2 would get one model's floor for all three. The same applies to `heldout_sel` and the baseline null pools, which need each model's NLLs and floor separately. The toy test uses two `train_seed` groups with one floor, so it would not catch this. | Refuse a pool with more than one distinct `train_seed` (one call per seed), or accept `--val-nll` per seed and pick the floor per group. Add a test that fails on a two-seed pool with one floor. |
| N2 | low | **NLL file provenance is not checked.** Nothing verifies that `--val-nll` covers `c_val` (83 ids, the manifest's `c1750/val.jsonl`) or that both NLL files come from the same checkpoint as the pool's `train_seed`. A wrong file would shift the floor. | Require `{id}` = the `c_val` ids, and a `checkpoint` or `run` field equal across the pool meta and both NLL files. |
| N3 | low | **Parse failures.** `parse_abc` runs uncaught (113). A generated sample that fails to parse would abort the whole selection instead of counting as incoherent (frozen section 5: samples that fail the floor "score as incoherent"). | Wrap it in `try`, treat a failure as failing step 3, and count it in `selection.json`. |
| N4 | low | `mtselect.select.novelty` still uses `NearestNeighbors(n_jobs=-1)` (all cores; draft-1 L6). | Run selection inside the scoped 4-core launch, or set `OMP_NUM_THREADS` / a joblib limit in the C wrapper. |
| N5 | info | The results-path refusal covers only the CLI arguments, not `--frozen-dir` or a direct `select()` call. The code itself never opens `results/`, so this is defence-in-depth only. | Optionally add `--frozen-dir` to the checked list. |

## Commands run (read-only, from the repo root unless noted)

```
git log --oneline -3; git status --short experiment_c; git show --stat 7b0e7bf
cat -n experiment_c/src/expc/select_c.py; git diff 0eea683 7b0e7bf -- experiment_c/src/expc/coherence.py experiment_c/tests/
sha256sum experiment_c/prereg.json; git show a208dc7:docs/expc/prereg.json | sha256sum      # both 76b46d79…
git show a208dc7:docs/expc/prereg.json | python3 -I -c '<populations, arms>'
git show a208dc7:docs/expc/PREREGISTRATION.md | sed -n '/^### 5.2/,/^## 6/p'
(cd experiment_c; python3 -I -B -c "import sys; sys.path.insert(0,'src'); import expc.select_c; print(sorted(sys.modules))")
grep -n "def _groove_consistency" -A 22 eval/src/mteval/features/form.py; grep -n "def notes" eval/src/mteval/{theory,piece}.py
(cd experiment_c; OMP_NUM_THREADS=2 nice python3 -I -B -m pytest -q tests/test_select_c.py tests/test_coherence.py \
   -k "results or prereg or transitive or groove or toy or detector")       # 7 passed, 144 s
```

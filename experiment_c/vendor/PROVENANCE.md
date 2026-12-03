# Vendored model lane code (Experiment C)

- **What:** `vendor/model/` is a copy of the repository's `model/` tree at commit
  `5e95ac4f76add22887f99af7eed779259cb7d27d` (branch `claude/bold-archimedes-016952`, the model lane, 2026-11-23
  22:24 UTC; tree `7fcd1631ad857bb4a074f4e2925dc3fa7c73918b`), extracted with
  `git archive 5e95ac4 model | tar -x -C experiment_c/vendor/`.
- **Why vendored:** the director's ruling of 2026-11-24. The v2 chain launches new `mt-train` processes that import
  the model lane's `mtmodel`, so no change there may risk v2. Experiment C never edits the model lane's files; this
  copy is the only code C trains, samples and scores with.
- **Origin of the code:** the model lane's own code, a from-scratch GPT in the nanoGPT lineage (US). The model lane's
  entries in `docs/provenance.md` cover the upstream repositories; nothing new was fetched.
- **Licence:** as the model lane's code (`docs/provenance.md`).

## Changes against 5e95ac4 (all marked `expc vendor patch` in the code; nothing else differs)

| file | change |
|---|---|
| `src/mtmodel/corpus.py` | `CUTOFFS` + `"c1750": 1750`. New `LATEST_DATE_GATE = ("c1750",)`: for c1750 the record date gate uses max(year, first_pub_year), the availability rule (leakage audit M2); main1909 and calib1890 keep the original earliest-date gate. `OWN_SUBSET` + `"c1750"`: c1750 inputs must come from `data/build/<version>/c1750/` |
| `src/mtmodel/corpus.py` | `STRICT_SOURCE = ("c1750",)`: a c1750 input outside any `data/build/` path is refused instead of passing unchecked (leakage audit draft-3 N1); applies to tokenizer, prepare and training, which all read through `iter_records` |
| `src/mtmodel/train.py` | `check_prereg_frozen` with `prereg_dir docs/expc`: refuses when no input lies under `data/build/` (no gate could apply; N1), and accepts only `main:docs/expc/` as the freeze, never a lane-local `docs/expc/` copy next to the build (N2) |
| `src/mtmodel/tokenizer.py`, `src/mtmodel/prepare.py` | `--experiment` choices + `c1750` |
| `src/mtmodel/modern_canary.py` | `--experiment` choices + `c1750` (2026-11-24, after the freeze: `build_data.sh` calls this CLI, so without it the build stops; the canary then scans with cutoff 1750, stricter; audit draft-3 N5). Known gap, not patched: its year pattern covers 1800-2029 only, so a 1751-1799 date in prose is not caught. C is score-only and canonical ABC carries no words (checked by `check_canonical_abc` on every record), so no C input has prose to scan |
| `scripts/build_data.sh` | experiment list + `c1750` |
| `src/mtmodel/sample.py` | (2026-11-25, after the freeze; at the director's request) `--unseen` writes `%unseen v2-prereg-0.6 <run id>` (`UNSEEN_MARK` + the run dir's name) as the first line of every sample file, so the mark travels with copies and the studio refuses them. Applied verbatim from `main:model/patches/expc-vendored-sample-unseen-mark.diff` (model lane, merged in 75aff21). Since 2026-11-25 every C generation passes `--unseen` (next row). Test: `experiment_c/tests/test_vendor_sample_mark.py` |
| `src/mtmodel/sample.py`, `src/mtmodel/score.py` | (2026-11-25, after the freeze; director) `strip_unseen_mark` (as main's `model/src/mtmodel/corpus.py`) and `score.read_items` strips the mark line before scoring, as main's `score.py` does: every C generation is sampled with `--unseen` (`scripts/c1750_gen.sh`), so without this the mark's tokens would enter every pool NLL and the arm C NLL floor. Test: `experiment_c/tests/test_unseen_mark.py` (`read_items` gives the same items for a marked and an unmarked pool) |
| `src/mtmodel/gpu.py`, `src/mtmodel/train.py`, `src/mtmodel/sample.py` | (2026-11-26, after the freeze; director: "C never runs next to a v2 job") `gpu.classify`/`v2_pids`/`v2_on_card` and `python -m mtmodel.gpu v2`. A v2 process is a GPU process whose command line names `mtmodel` or `mteval` and which is not C's: C's run the vendored tree or carry `EXPC_GPU_JOB=1`, exported by `scripts/v2_yield.sh`. The trainer checks after each eval (never at the last step), saves `latest.pt` and ends with status `yield_v2`, exit 76. The sampler checks before each batch and raises `YieldToV2`, exit 76, with finished samples on disk. Off CUDA, and in tests, the check is injectable (`yield_check`). Operational only: a resumed run sees the same batches. Test: `experiment_c/tests/test_v2_yield.py` |
| `src/mtmodel/gpu.py` | (2026-11-29; director: v2 GPU work runs as chains of jobs with seconds between them, so C must not start in a gap) `gpu.v2_chain_alive` returns a fixed label while a v2 chain is alive, meaning either a marker file the model lane keeps while a chain runs (first line: the chain's pid; a dead pid still counts, as "stale pid") or a v2 chain tmux session (default `v2-gen`). `v2_on_card` also yields then, so the trainer (each eval) and sampler (each batch) exit 76 in a chain gap. `scripts/v2_yield.sh` applies the same rule before every (re)start, and the defaults are checked to agree. No marker content is ever printed. Overrides: `EXPC_V2_CHAIN_MARKERS`, `EXPC_V2_CHAIN_TMUX`, `EXPC_TMUX`. Operational only. Test: `experiment_c/tests/test_v2_yield.py` |
| `tests/conftest.py` | (2026-11-24, after the freeze; test-only) skips `test_arme.py::test_loop_end_to_end_on_cpu` and `test_v2_chain.py::test_chain_dry_run` with a stated reason when the tree sits under `vendor/`: both take the model directory's parent as the repository root, so here `git archive main eval` exits 128 and `main_runs.sh` looks for `vendor/runs/data/.../meta.json`. C uses neither the arm E loop nor `v2_chain.sh`; both pass upstream at 5e95ac4 |

Check (from the repository root):
`mkdir -p $TMPDIR/v && git archive 5e95ac4 model | tar -x -C $TMPDIR/v && diff -r $TMPDIR/v/model experiment_c/vendor/model`
shows only the lines marked `expc vendor patch` (checked 2026-11-24), plus the `sample.py` unseen-mark hunks applied from the model lane's patch file and the `strip_unseen_mark` hunks in `sample.py`/`score.py` (2026-11-25), and the v2-yield hunks in `gpu.py`/`train.py`/`sample.py` (2026-11-26), and the v2-chain hunk in `gpu.py` (2026-11-29). Tests: `experiment_c/tests/test_vendor_gate.py`. The vendored tests of
the model lane (`vendor/model/tests/`) are unchanged apart from that `conftest.py` skip and are not part of C's own test suite;
all of them run clean with `pytest -q` from `experiment_c/` (vendored venv) together with C's tests.

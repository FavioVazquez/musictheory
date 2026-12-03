# Leakage audit: Experiment C, draft-3 (diff review of `42b2a34..ac44b96 -- experiment_c`)

**Verdict: CLEAN WITH NOTES.**
- The diff introduces no leak and weakens no gate.
- The vendored trainer's freeze gate and data pin both engage for the `data/build/c1750-v1/` layout. Today the freeze
  gate fails closed, as it should.
- One process gap remains (N1). Both gates are skipped entirely when the inputs are not under `/data/build/`, and the
  prereg and PROVENANCE text say more than the code enforces. That gap is inherited from the model lane, not added by
  this diff.

Auditor: `leakage-auditor` agent, 2026-11-24. The review is read-only and runs no training. Its only output is this
file, plus a 20 kB scratch copy under `$TMPDIR` used for the bypass probe.

## What was checked

| Item | Result | Evidence |
|---|---|---|
| (b) The vendor tree equals model/ at 5e95ac4 apart from the patches | **yes** | `git archive 5e95ac4 model \| tar -x -C $TMPDIR/v && diff -r $TMPDIR/v/model experiment_c/vendor/model` differs only in the 5 hunks marked `expc vendor patch`: `build_data.sh:50`; `corpus.py:24-27` (`CUTOFFS` + c1750, `LATEST_DATE_GATE`); `corpus.py:169-170` (max for c1750, min otherwise); `corpus.py:184` (`OWN_SUBSET` + c1750); and the `--experiment` choices in `prepare.py:309` and `tokenizer.py:177`. The only other difference is `Only in experiment_c/vendor/model: .claude`: an empty, untracked harness directory (`.claude/.cc-writes`), not part of the commit. |
| The patches only tighten | **yes** | The c1750 gate `max(year, first_pub_year) <= 1750` is stricter than the model lane's `min`. main1909 and calib1890 are unchanged (test `test_model_lane_experiments_keep_their_original_gate`). `OWN_SUBSET` + c1750 adds a refusal and removes none. |
| (c) The build moved with bytes unchanged | **yes** | sha256 of `data/build/c1750-v1/c1750/{train,val,test}.jsonl` and `eval_only/target_1760_1800.jsonl` equals 42b2a34's `build/BUILD.json`: `e6be4a4f…`, `ccec4ecc…`, `9e4130a0…`, `988c65f2…`. `manifest.json` (tracked) hashes to `5276c16a…`, which equals `prereg.json` `data_build.manifest_sha256`. The old `experiment_c/build/` no longer exists on disk. |
| (d) The configs differ from vendored v2 only as stated | **yes** | `c1750-{30m,100m}.json` against `vendor/model/configs/v2-{30m,100m}.json`: only `mix` (`abc=0.3,music_prose=0.2,general=0.5` → `abc=1`), `prereg_dir` (`docs/v2` → `docs/expc`) and `_comment` differ. |
| src/expc, DESIGN.md, PROVENANCE.md | path moves and documentation only | `split.py` writes the same records and adds `manifest.json`. `validate.py`, `guard_numbers.py` and `write_prereg_json.py` only change paths and the pin. No selection, target or floor logic changed. |
| Vendored sampling/training imports | clean | `sample`, `score`, `train`, `prepare`, `tokenizer` and `data` import nothing from `mteval`, `expc`, any classifier or any feature module. |
| (a) PREREGISTRATION.md section 2 option P, section 9 print-dated sensitivity, section 10 posthumous-edition limitation | adequate (see N3) | The departure from the main availability rule is stated with its reason and its cost. The option-S reference-corpus sensitivity repeats every arm-versus-corpus test, the late-layer test included. The posthumous-edition limitation correctly says that editorial choices inside the notes can't be detected. |
| Tests | **20 passed** | `python3 -I -B -m pytest -q -p no:cacheprovider tests` (4.1 s). `tests/test_vendor_gate.py`: 6 passed, none skipped, so the derived-build test ran on the real files. |

## Do the freeze gate and the data pin engage for this layout?

**Yes.** I probed both in memory, with the vendored `train.check_prereg_frozen` / `check_data_pinned` and `meta`
built by `corpus.input_record` on the real files; no training ran.

1. **Freeze gate** (`train.py:289-344`). A resolved input path contains `/data/build/`, so `root` is
   `…/great-gauss-e54f64/experiment_c`, a subdirectory of the repo rather than its root.
   - `experiment_c/docs/expc/` does not exist, so the gate falls back to `git -C experiment_c cat-file -e
     main:docs/expc/{prereg.json,PREREGISTRATION.md}`.
   - Git resolves `rev:path` from the repo root. This was checked: `main:docs/prereg.json` is found from
     `experiment_c/`.
   - Result now: `SystemExit: pre-registration not frozen: docs/expc/prereg.json, docs/expc/PREREGISTRATION.md are not
     committed on main`. Correct.
2. **Data pin** (`train.py:353-420`). `input_record` finds `data/build/c1750-v1/manifest.json` (`find_manifest` walks
   up 2 levels) under the key `c1750/train.jsonl` and records `manifest_sha256 5276c16a…`.
   - With the draft `prereg.json` as the frozen prereg: `{'route': 'pinned', 'manifest_sha256': '5276c16a…'}`.
   - With a wrong pin: refused.
3. **Wrong `prereg_dir` is still caught.** With `prereg_dir "docs"`, the freeze gate passes on phase one's frozen
   `main:docs/prereg.json` (main `d83a35df585a`), but the data pin then refuses: phase one pins another build. Using
   `docs/v2` behaves the same way. The two gates back each other up.
4. **The model lane's `mtmodel` fails closed.** If it were imported by mistake instead of the vendored copy, its
   `CUTOFFS` has no c1750, so `check_record` raises `unknown experiment`.

## Notes

| # | Sev | What | Evidence | Fix |
|---|---|---|---|---|
| N1 | medium (process, inherited) | **The gates only engage when the inputs are under `/data/build/`.** The same bytes copied anywhere else (e.g. `$TMPDIR`, `runs/`) pass the freeze gate as "no data/build input" (`None`) and the data pin (`None`, the toy-data allowance at `train.py:362-363`). `check_experiment_source` is also a no-op outside `data/build` (`corpus.py:189-205`). What still applies on any path: the record gate (experiments list, c1750 date max, canonical ABC), `eval_only/` refusal and `test*` refusal. PREREGISTRATION.md section 3 ("refuses data whose manifest that prereg.json does not pin"; "inputs only from `data/build/<version>/c1750/`") and PROVENANCE.md state this unconditionally. | Probe 5: a 20 kB slice of train.jsonl in `$TMPDIR/expc_bypass/` gives freeze `None`, pin `None`, and `check_experiment_source` passes. | Add one more `expc vendor patch` line: for experiments in `OWN_SUBSET` (or c1750 only), `check_experiment_source` refuses any input that is not under `data/build/<version>/<experiment>/`. Also make `check_prereg_frozen` refuse when no root is found. That makes the pin unavoidable. Add both to `test_vendor_gate.py`. Or, at minimum, narrow the prereg and PROVENANCE wording to "for inputs under data/build/" and make `build_data.sh` the only documented route. |
| N2 | low | **A worktree copy can satisfy the freeze gate.** Because `root` is `experiment_c/`, committing `experiment_c/docs/expc/{prereg.json,PREREGISTRATION.md}` on the lane branch would be accepted ("tracked and unchanged against HEAD") without a freeze on main. The model lane's own layout has the same class of weakness at the repo root. Nothing like this exists today. | `train.py:318-341`; `experiment_c/docs` is absent | Add a test that `experiment_c/docs/` does not exist. Or patch c1750 to accept only `main:` (skip the "present in the worktree" branch). |
| N3 | low | **Wording.** Section 2 says "no music composed after 1750 can enter". Two qualifications are already disclosed elsewhere: the 2 Fierszewicz floruit-dated records (draft-2 N1) and editorial content inside posthumous editions (section 10). | PREREGISTRATION.md section 2 | Write "no work whose recorded dates put it after 1750", with a pointer to section 10. |
| N4 | low | **Only `mt-train` is freeze-gated, not the tokenizer or prepare.** The prereg asks for the freeze before the tokenizer trains (header, section 3). The code does not enforce that ordering. The tokenizer reads only `c_train`, so this is procedural, not a leak. | `train.py:465-466` are the only call sites | Record the freeze commit sha in the tokenizer audit, or have `build_data.sh` call `check_prereg_frozen`. |
| N5 | info | The vendored `modern_canary` CLI choices (`modern_canary.py:367`) and `arme.EXP_SEED_OFFSET` lack c1750. There is no effect: `iter_records` scans inline with cutoff 1750, and arm E is not used in C. | — | None needed. Patching would only add vendor diff. |

## Commands run (read-only)

```
git log --oneline -5; git diff --stat 42b2a34 ac44b96 -- experiment_c
mkdir -p $TMPDIR/v && git archive 5e95ac4 model | tar -x -C $TMPDIR/v && diff -r $TMPDIR/v/model experiment_c/vendor/model
git ls-files experiment_c/vendor/model/.claude experiment_c/data      # .claude untracked; manifest.json tracked
sha256sum experiment_c/data/build/c1750-v1/{manifest.json,c1750/*.jsonl,eval_only/*.jsonl}
git show 42b2a34:experiment_c/build/BUILD.json                         # same file hashes
git -C experiment_c cat-file -e main:docs/prereg.json                  # found: rev:path is repo-root relative
git -C experiment_c cat-file -e main:docs/expc/prereg.json             # absent: not frozen
diff <(sorted keys of vendor/model/configs/v2-30m.json) <(... configs/c1750-30m.json)   # and 100m
python3 -I -B -m pytest -q -p no:cacheprovider experiment_c/tests      # 20 passed
python3 -I -B <in-memory probe: corpus.input_record on the real files -> train.check_prereg_frozen(prereg_dir=
   "docs/expc" | "docs"), train.check_data_pinned(draft prereg / wrong pin), and the same on a copy outside data/build>
git diff 42b2a34 ac44b96 -- experiment_c/{src,DESIGN.md,PREREGISTRATION.md,vendor/PROVENANCE.md,.gitignore}
```

# Experiment C run log (append-only; newest last)

Protocol: `docs/expc/` frozen on main `a208dc79b9cd585b61ecccdf9a4b330d999edb8e` (2026-11-24 06:52:18 UTC).
`PREREGISTRATION.md` sha256 `53cd52bd...`, `prereg.json` sha256 `76b46d79...`; byte-identical to lane `0eea683`
(checked by the lane before any data step).

## 2026-11-24 06:55-06:59 UTC: tokenizer and token streams (CPU)

- Vendor patch before the build: `modern_canary.py` `--experiment` choices + `c1750`, needed because
  `build_data.sh` calls it (`vendor/PROVENANCE.md`). It was committed after the build (leakage audit N1, tokenizer
  audit); the build ran on the patched working tree, and the outputs are unaffected.
- Command (scoped, sandbox off, 4 threads, MemoryMax 16G):
  `OUT_ROOT=experiment_c/runs/data MTMODEL_CANARY_CACHE=experiment_c/runs/.canary THREADS=4 MEM_MAX=16G bash
  experiment_c/vendor/model/scripts/build_data.sh experiment_c/data/build/c1750-v1 c1750 scores`.
  Log: `runs/logs/build_data-c1750-v1.log`.
- Output: `runs/data/c1750-v1-c1750-scores/`.
  - tokenizer.json sha256 `0e4c0a4445b92468e641b476c46ff8d3981ab96d2ca8db15b8a38a7c3e33f00a`, vocab 16,384;
  - meta.json sha256 `f5eee2f229667bbd90d3f674f82d33d9d9cc6cf44f64d2d5276814e7e757015d`;
  - abc train ~2.77M tokens per variant x 8 (3,147 records), val 93,418 tokens (83 records). The transposition seed
    is the vendored prepare's fixed default.
- **Tokenizer input (clarification, tokenizer audit N2).** PREREGISTRATION.md section 3 says "one BPE tokenizer
  (vocab 16,384) trained only on `c_train`, with 8 transposed variants per piece". The tokenizer was trained on the
  **untransposed** `c_train` (all 3,147 records, 14,352,250 characters), as the vendored tokenizer always does. The
  8 transposed variants are in the training token streams. This is phase one's behaviour, not a change of data;
  the wording is the director's to amend if wanted.
- Gates checked with the vendored trainer code (no training): `check_prereg_frozen(prereg_dir docs/expc)` accepts
  main a208dc79b9cd; `check_data_pinned` returns route "pinned", manifest `5276c16a...`, 3 inputs. With `prereg_dir
  docs` the data pin refuses.
- Leakage audit of the tokenizer and streams: CLEAN WITH NOTES (`audits/leakage-audit-tokenizer.md`).

## 2026-11-24: Amendment 1 (tokenizer wording)

The director asked for it on 2026-11-24. It was appended to `PREREGISTRATION.md` after the frozen text, with the byte
prefix of `a208dc7:docs/expc/PREREGISTRATION.md` kept (checked). It corrects the section 3 wording to say the
tokenizer saw untransposed `c_train` and the 8 variants exist only in the token streams. It changes no rule;
`prereg.json` is unchanged and needs no overlay.

## 2026-11-24 07:40-08:20 UTC: baseline and null pools (CPU), frozen

- `scripts/baselines.sh` ran scoped (4 cores, 16G) through eval's `mteval.baselines`, read-only, on `c_train`.
  - 18 arm-A comparator pools: ngram3/4/5, shuffle_bars, shuffle_pitches, random x baseline seeds 101-103, 2,000
    each.
  - 18 arm-C null pools of 10,000 each.
  - 3 copies of `c_test` as `heldout_pool` (141 each).
  - Run dirs: `runs/baselines/c1750-*`, `runs/null/c1750-null-*`. The longest jobs were the n-gram 10k pools,
    ~830 s each.
- All 39 were frozen (`frozen/*.json`, 19 MB, commit c274c9c) before any scoring. `check_frozen` passes on all 39.

## 2026-11-24 08:30 UTC: ladder launcher prepared (not launched)

- `scripts/c1750_ladder.sh` is the vendored v2 ladder with C's configs, run names and GPU-window rules:
  - it refuses to start before a `CHAIN DONE` line in the model worktree's `runs/v2-chain.log`;
  - it stops before any (re)start while `runs/PAUSE` exists;
  - it stops, rather than continuing, when a run is interrupted at a checkpoint.
- Dry run printed the expected commands. A real start refused with exit 5 (no CHAIN DONE yet).
- Budget plan from the vendored `budget_plan` on the built data (no GPU):
  - 30M: 33.6M params, R = 201M score tokens, stable 1,228 steps, branches 384/768/1,536 steps;
  - 100M: 97.5M params, R = 585M score tokens, stable 3,572 steps, branches 1,116/2,232/4,465 steps.
  - The 100M stable run passes ~42 times over the 8 variants (data-limited; the 1% rule on c_val decides).
- Planned tmux name: `expc-ladder`. The director is told before launch.

## 2026-11-24 ~09:00-10:30 UTC: analysis code, conformance review, draft Amendment 2

- `src/expc/analysis.py` was written before any C model output. Independent review (`audits/review-analysis.md`):
  no leak; deviations D1-D8 and readings A1-A9.
- All were fixed in code: the headline names targets supported under both populations; real comparators are
  copy-checked; originality and S3c are computed per population; seeded references are clustered by seed; the
  trend and print-dated S2c are added.
- Caches are keyed by code sha256, and dev caches live in `$TMPDIR`. The dev cache under `runs/analysis/cache/` was
  deleted.
- `select_c` also refuses `runs/analysis/`.
- Dev test on baseline-derived pools (TMPDIR, labelled DEV) showed that under population N the uniform-random
  baseline passes 100%. That would make S3c-N impossible, so the proposal (Amendment 2 item 12) is to judge S3c on
  R. The code has `S3C_POPULATION = "R"`; the director decides.
- Draft Amendment 2 is appended to `PREREGISTRATION.md`, with the frozen text and Amendment 1 kept as a byte prefix.

## 2026-11-24: Amendment 2 decided

The director accepted items 1-11 and approved item 12: S3c is judged on population R in both verdicts. Item 12's
text now records the decision and the dev numbers: the random baseline passes N 120/120 and 180/180, R 0/120 and
0/180. The overlay `experiment_c/amendments.json` (`{"A2": {"S3c.population": "R"}}`) is read by analysis.py, which
refuses to run without it; `prereg.json` is unchanged (76b46d79). `report.md` states S3c's population and the
random-passes-N sentence, and shows N's pass shares next to R's. The dev rerun was checked.

## 2026-11-25: unseen mark on every C generation (before any C sampling)

- The director asked (2026-11-25) for the vendored sampler's in-file unseen mark (2fa1be0, from
  `main:model/patches/expc-vendored-sample-unseen-mark.diff`). Then: every C generation passes `--unseen`, so the
  studio refuses C's pools until the report is final. This is an operational guard with no change to pool content.
- `scripts/c1750_gen.sh` adds `--unseen` to every `mt-sample` call. Each file's first line is
  `%unseen v2-prereg-0.6 <pool>`, and each index row has `"unseen": true`.
- The mark is never part of the sample:
  - the vendored `score.read_items` strips it before NLL, as main's `score.py` does (vendor patch);
  - `src/expc/pools.py` `iter_pool` strips it for `select_c` and `analysis` (it is in analysis's cache code key);
  - `select_c` writes each selected file as sampled, so the mark travels with the selection.
- `tests/test_unseen_mark.py` checks, on real c_val pieces, a marked pool against the same pool without the mark:
  - the selection, with identical groups, ids and novelty;
  - the analysis features, as identical frames including the copy check;
  - the scorer's items;
  - eval's parser reads marked text identically even unstripped;
  - the dry run of `c1750_gen.sh` passes `--unseen` on all 45 sampling commands.
- The frozen CPU baseline and null pools stay unmarked and unchanged (still frozen). The protocol is unchanged.

## 2026-11-26 13:32 UTC: GPU budget re-check before launch (no launch)

- The director asked for a re-check against the GPU budget: v2 runs now take about 13 GiB; the ablation started
  13:31 UTC; CHAIN DONE is expected around midday 2026-11-27 or later.
- nvidia-smi (sandbox off, read-only): the card held 12.7 of 45 GiB at 100% utilisation. The one process was the model
  lane's `mtmodel.train` at 12.2 GiB; there was no foreign process.
- The vendored `mtmodel.gpu` is identical to main's (no diff 5e95ac4..main). Every `mtmodel` process counts as the
  lane's, so C and v2 share one total: 42 GiB with the card ours alone, otherwise 20.
  - With v2 at ~12-13 GiB, a C 100m run gets cap 17 GiB (need + 4), about 30 GiB of total use.
  - With a foreign process, the lane total is 20 GiB, so C waits up to 60 min and then stops (exit 3) rather than
    crowd v2.
- C's configs match main's v2 configs except in mix and prereg_dir (same micro-batch), so C's memory matches v2's.
- Change: `NEED_GIB[100m]` 11 -> 13 in `scripts/c1750_ladder.sh` and `c1750_main.sh`. v2's 100m run held 12.2 GiB, so
  with 11 a tight budget could cap a C 100m below its own use. 30m stays at 7. Operational only; no protocol change.
- Dry runs of the ladder and main scripts print the expected commands. A real ladder start still refuses (exit 5, no
  CHAIN DONE).

## 2026-11-26 ~14:00 UTC: C never runs next to a v2 job (director ruling)

- Ruling (director, 2026-11-26):
  - C launches only after CHAIN DONE, and only when no v2 run is on the card.
  - If v2 later needs the GPU, C checkpoint-stops at the next eval and resumes when v2 is done.
  - There is a pre-launch check and a per-eval check.
- Implemented:
  - Vendored `mtmodel.gpu` gains `v2_pids`/`v2_on_card` and `python -m mtmodel.gpu v2`. A v2 process is any project
    GPU process (`mtmodel`/`mteval` in its command line) that is not C's own: the vendored tree's path, or
    `EXPC_GPU_JOB=1`.
  - The trainer checks after each eval (not at the last step), then saves `latest.pt` and exits 76. The sampler checks
    before each batch and exits 76, with finished samples kept.
  - `scripts/v2_yield.sh` (`v2_clear_wait`) runs before every (re)start in `c1750_ladder.sh`, `c1750_main.sh` and
    `c1750_gen.sh`'s `run()`. It waits with no time limit while v2 is on the card, and an unreadable GPU also waits.
    `runs/PAUSE` still stops everything. Exit 76 leads to a wait, then a resume.
- Fix found while testing, in `c1750_ladder.sh`: the lock-holder's `sleep 120` kept the launch lock after its subshell
  was killed, so every resume (exit 75, and now 76) stalled up to 2 min. The sleep now runs with fd 9 closed.
- Checked:
  - `tests/test_v2_yield.py` (15 tests) covers which processes count as v2, the trainer yielding at the first eval then
    resuming to complete, no yield at the last step, the sampler yielding between batches then resuming to 4 distinct
    samples, CLI exits of 76, and each launcher waiting while a stand-in v2 pid is present and resuming after a 76.
  - `python -m mtmodel.gpu v2` on the real card (sandbox off) printed the model lane's running `mtmodel.train` pid
    3082482.
  - Dry runs unchanged. A real start still refuses (exit 5, no CHAIN DONE).
- No protocol change: the yield only pauses and resumes, and resumed runs see the same data.

## 2026-11-26: v2 check hygiene (director)

- The director asked: the classifier must never print, log or write any cmdline or environ content (environments
  on this box hold proxy credentials), only pids and labels.
- Vendored `mtmodel.gpu`:
  - `/proc/<pid>/cmdline` and `/proc/<pid>/environ` are read only inside `_cmdline_facts` and `_has_job_marker`,
    which return booleans.
  - environ is read only for project processes not running the vendored tree. It is scanned in-process for the
    single exact entry `EXPC_GPU_JOB=1` and discarded.
  - `python -m mtmodel.gpu v2` prints pids only (`--labels`: "pid label" lines). An unreadable GPU prints the fixed
    label "GPU unreadable", never the error text.
- `scripts/v2_yield.sh` drops the command's stderr and echoes its stdout only when it is pids; anything else is shown
  as "unexpected output, not shown".
- Tests in `tests/test_v2_yield.py`, using a fake /proc whose environments and command lines carry a fake proxy secret:
  - the readers return only booleans;
  - both CLI modes print only pids/labels, with no secret and nothing in stderr or logs;
  - the error path gives the fixed label;
  - the yield reason names only pids;
  - `v2_clear_wait` never echoes non-pid output.
- Real card (sandbox off): `v2` printed `3082482` and `--labels` printed `3082482 v2`.

## 2026-11-27 11:49 UTC: expc-ladder launched (director's go)
- Go came at CHAIN DONE: `v2-chain.log` has "CHAIN DONE" at 11:46:24 UTC and "v2-guard ... guard exits" at 11:46:47.
- Pre-launch, 11:48:44 UTC (sandbox off):
  - nvidia-smi: 814 MiB used of 46068 MiB, no compute process;
  - `mtmodel.gpu v2 --labels`: nothing on the card;
  - no PAUSE file;
  - running user scopes held 15 cores (4+4+3+4) and 32 GB, so the ladder's 4 cores and 32G give 19 cores and 64 GB,
    within 24 cores and 160 GB.
- Launched at 11:49:01 UTC from the worktree root at 5680fea:
  `tmux new -d -s expc-ladder 'bash experiment_c/scripts/c1750_ladder.sh 30m experiment_c/runs/data/c1750-v1-c1750-scores 100m 2>&1 | tee -a experiment_c/runs/logs/ladder.log'`.
- First lines:
  - 11:49:17: start of `c1750ladder-c1750-v1-c1750-scores-30m-stable` (cap 11 GiB; lane budget left 41 GiB);
  - 11:49:23: step 0/1228, 33.6M params;
  - 11:50:06: step 10, loss 8.6299, peak_mem 5.93 GiB.
- 11:50:07 UTC: nvidia-smi showed pid 2479666 at 7330 MiB (7816 MiB in use on the card, 100% utilization);
  `--labels` showed `2479666 expc`.
- v2 main runs will preempt C through the yield (checked at each eval and before each sampling batch, exit 76, then
  resume). This is intended.

## 2026-11-29 16:31 UTC: C scopes capped at 2 cores; ladder relaunched (director)
- 16:25Z: the director shrank the ladder's running train scope from 4 cores to 1 with `systemctl --user set-property
  --runtime`, because the box was over the 30-core cap. Rule through Monday's launch: C launches take at most 2 cores
  and yield to v2 on the GPU.
- eb3fb2f: `c1750_ladder.sh` and `expc_gpu.sh` (main, gen) now default to CPUQuota 200% (was 400%). The files were
  replaced via temp + mv because the ladder was running.
- The running ladder still held 400% in memory for its next scope, so at 16:27Z `runs/PAUSE` was created.
  - The trainer was left untouched.
  - 100m-stable yielded to v2 pid 950164 at step 1500 (16:28:02, latest.pt saved), and the ladder stopped at its PAUSE
    check. No new scope was created.
- 16:31:42Z: PAUSE removed and `tests/test_v2_yield.py` re-run (18 passed). The launcher tests read the real PAUSE
  and fail while it exists.
- Relaunched in tmux `expc-ladder` with the same command and fixed run names.
  - It skips the complete 30m runs.
  - It is waiting for v2 (`v2 GPU process(es) 950164 on the card; C waits`) and will resume 100m-stable from step 1500
    in a 2-core scope.

## 2026-11-29: C waits while a v2 chain is alive (director)
- Why: v2 sampling is a chain of GPU jobs (tmux v2-gen, about 175 jobs, about 25 GPU h) with seconds between them. A
  check that looked only for a v2 GPU process could start C in a gap, and C would then share the card until its next
  eval (the halving seen 16:02-16:28Z).
- New rule, agreed with the model lane (local_856830cd-75f6-4260-9f08-6b0fb40931f2): C waits while either holds, on
  top of the v2-process check:
  - `bold-archimedes-016952/runs/V2_GPU_CHAIN` exists. Its first line is the chain's pid; it is written by chains from
    model f67eb6a on and removed on exit. A dead pid still holds C, logged as "stale pid"; C never deletes the file.
  - tmux session `v2-gen` exists. This covers the chain running now, which uses the older script and writes no marker.
- Where it applies: `scripts/v2_yield.sh` checks it before every (re)start; vendored `gpu.v2_chain_alive` and
  `v2_on_card` apply it to the trainer (each eval) and the sampler (each batch), which exit 76.
- Only fixed labels are printed, never a marker's content.
- Launchers take PAUSE from `EXPC_PAUSE` (tests only), so tests no longer read the real `runs/PAUSE`.
- Tests were written first (13 failed before the change): `tests/test_v2_yield.py`, 27 passed. Full suite: 349 passed,
  3 skipped.
- Real box (sandbox off): `v2_chain_alive` printed "tmux v2-gen", and `v2_on_card` gave "v2 GPU pids [950164]".
- PAUSE stays set until the director clears the relaunch. The ladder stopped at it at 16:33:46Z; 100m-stable is at
  step 1500.

## 2026-11-29 16:40 UTC: PAUSE cleared, ladder relaunched at 2 cores (director)
- Relaunched at 16:40:48Z on the director's word, with the same command and fixed run names, from 4c37f67 (default
  CPUQuota 200%). The 30m runs are already complete.
- 16:40:51Z: "v2 GPU process(es) 950164 on the card; C waits".
- C holds no scope, no train process and no GPU memory: nvidia-smi showed only 950164 (v2), and the only matching
  user scope was v2's `mtmodel.sample` from bold-archimedes-016952.
- After 950164 it waits on tmux v2-gen (expected to finish ~17:00-18:00Z 2026-11-30). Then 100m-stable resumes from
  step 1500.

## 2026-12-01 00:58 UTC: scope room under the owner's split (director via model lane)
- Owner's split, passed on 2026-12-01 ~00:55Z: musictheory's scopes together take at most 14 cores / 88 GB. Signpost
  has 16 / 112. The box total stays 30 / 200.
- Before this change the ladder launched its 32G / 2-core scope with no room check. PAUSE was set at 00:58:44Z, and the
  ladder stopped at 00:58:59Z while it was still waiting on v2. No scope had started. 100m-stable is still at step 1500.
- New `scripts/scope_room.sh`, sourced by c1750_ladder.sh and expc_gpu.sh. Before every scoped launch (ladder, main and
  gen) C waits until its own scope fits under both the project sum and the box sum, then re-checks v2.
  - The sums add up the CPUQuota and MemoryMax limits of the active `run-*.scope` user scopes.
  - A scope counts as musictheory's when any of its processes has its working directory under the project.
  - A scope whose processes cannot be read counts toward both sums.
  - If the user bus cannot be read (sandboxed), C waits.
  - Only numbers are logged.
- C's scope is now 16G / 200% (was 32G). C's data is 44 MB.
- Tests were written to fail first: tests/test_scope_room.py (10 tests) and 2 launcher tests in test_v2_yield.py.
- Real box at 01:03Z, read with the sandbox off: project 14 cores / 84 GB, box 20 / 140. C would wait for room even
  after v2. A sandboxed read returns rc 1, so it never reads as room.
- The launch log line now names the GPU rule in force (director 2026-12-01: report a Signpost GPU process), as pids
  only, via `gpu_rule` in v2_yield.sh. "card ours alone" means up to 42 GiB for musictheory. "foreign GPU pids N" means
  min(20, free-4) GiB: mtmodel.gpu counts every GPU process that is not mtmodel as foreign. At 01:13Z it read "card
  ours alone" (v2 only).
- Full suite (`uv run pytest -q`) before the gpu_rule change: 361 passed, 3 skipped. After it, three test files: 51
  passed in a second run. The first run had one failure, test_cli_prints_only_pids_and_labels[--labels]. It passed 3/3
  alone and in the rerun; its error text was not kept and the cause was not found.

## 2026-12-01 01:37 UTC: 100m-stable resumed after v2 scoring (model lane: GPU handed over 01:36Z)
- 01:36:57Z: "no v2 GPU process on the card and no v2 chain alive now; going on".
- 01:36:58Z room check: project 7 cores / 24G plus ours 2 / 16G (cap 14 / 88); box 21 / 91G plus ours (cap 30 / 200).
- 01:37:02Z start, with GPU cap 17 GiB, "card ours alone". 01:37:19Z: resumed at step 1500/3572.
- At 01:38Z nvidia-smi showed only 4020978 (12.0 GB, labelled expc). Sums with C in: project 9 / 40G, box 23 / 107G.

## 2026-12-01 03:36 UTC: C ladder done (all 8 runs complete)
- 100m-stable complete at step 3572 (02:44:00Z). The cool runs each started under the room check and "card ours
  alone": cool0.5x at 1116 (02:51:59Z), cool1x at 2232 (03:07:02Z), cool2x at 4465 (03:36:10Z).
- "C ladder done" at 03:36:12Z; tmux expc-ladder exited normally. Next: v2_choice (CPU only), waiting on the director.

## 2026-12-01 03:53 UTC: v2_choice on the C ladder; main runs launched (director's go)
- `vendor/model/scripts/v2_choice.py` ran on the 6 cooldown branches (30m, 100m x 0.5/1/2x) as section 3 specifies:
  the 1% rule within each size, then 30M -> 100M, on abc val BPB on untransposed c_val. It ran on the CPU in a
  1-core / 2G scope, after release/project-room.sh 1 2 and release/scope-room.sh 1 passed (room after 9 min wait).
  rc 0 at 03:53:43Z. The pick is automatic; no losses were read to choose.
- CHOSEN RECIPE: 30m at 1x (the rule's pick, run c1750ladder-c1750-v1-c1750-scores-30m-cool1x).
- Choice output: experiment_c/runs/choice/c1750-ladder-choice.txt (git-ignored), sha256
  c9787ae03cfcabaf66198cacfe71b61fadfe5cacd2bfa2a59482563bb8756e76. Its numbers are not copied here.
- 03:54:06Z: `c1750_main.sh 30m 1` (seeds 0 1 2) in tmux expc-main, log experiment_c/runs/logs/main.log.
  03:54:12Z: "no scope room: project 14 cores / 42G + ours 2 / 16G (cap 14 / 88G)"; C waits.
- 03:55:12Z the room check passed: project 11 cores / 38G plus ours 2 / 16G. 03:55:14Z start of
  c1750main-c1750-v1-c1750-scores-30m-1x-s0 (GPU cap 11 GiB, "card ours alone"). 03:55:21Z: start at step 0/768.
- Main seeds completed at 768/768 each: s0 at 04:05:48Z, s1 at 04:16:29Z, s2 at 04:27:12Z. Each one passed the room
  check and started under "card ours alone". best.pt, frac_0.10.pt and frac_0.30.pt are present for all three.

## 2026-12-01 04:28 UTC: generation started (director's go in advance)
- `c1750_gen.sh generate 30m 1` runs in tmux expc-gen, log experiment_c/runs/logs/gen.log. The dry run showed 45
  mtmodel.sample commands, all with --unseen, writing 18 pools (A, C, ckpt10, ckpt30, ckpt10C, ckpt30C x s0-s2).
- 04:28:07Z the room check passed (project 9 / 30G plus ours 2 / 16G); "card ours alone"; v2 clear.
- About 14 samples/s, counted from index rows only. ETA ~06:40-07:00Z.
- Freezing (director, option 1): per seed, eval freezes in its own worktree and commits manifests only. The director
  merges them; I cherry-pick that exact sha and run check_frozen on all 6 pools before any scoring.
- Seed 0 frozen by eval at df759d4 (6 manifests). My independent sha256s match all 9 (3 checkpoints, 6 index files).
  Cherry-picked as d12e55f with identical blobs; check_frozen passes on 6/6.

## 2026-12-01 05:51 UTC: seed-0 scoring next to generation (director's go, four conditions)
- Gate: scripts/frozen_gate.py runs check_frozen on all 13 pools the seed's score phase reads (6 gen and 7 CPU null).
  Seed 0: 13/13 OK. Seed 1 was refused, 7/13, before its freeze.
- GPU: caps total 20 GiB (gen 16, score 4), so the strict rule holds even if a foreign process appears.
  - A first try at 05:49:27Z hit OOM at the 4 GiB cap; the default 32,768-token batch needed a 2 GiB block. It wrote
    no output (the scorer writes .tmp and renames on success); the empty .tmp was removed.
  - New knob in c1750_gen.sh: SCORE_BATCH_TOKENS (default 32768), passed as --batch-tokens. The script was replaced
    via temp+mv, because gen runs it. Set to 8192 for every seed. Rows are scored independently (causal attention,
    padding masked), so batch size changes an NLL only by float rounding. Disclosed for the report.
- 05:51:09Z project-room.sh 2 16 passed. 05:51:15Z scoring started (tmux expc-score, log runs/logs/score.log), with
  "card ours alone". In use: score 3.7 GB, gen 9.2 GB. No NLL value is read.

## 2026-12-01 06:16-06:31 UTC: seed 1 frozen; launchers back on the loan caps; feature precompute
- Seed-1 gen done 06:16Z. Eval froze it at 6411a5e; its 9 sha256s equal mine. Cherry-picked as 3bcca1a with
  identical blobs; frozen_gate seed 1: 13/13.
- From ~06:16Z a foreign GPU pid was on the card; our caps total 20 GiB (strict rule). The launchers kept the 14 / 88
  caps they loaded at start, so they waited from 06:19Z (score) and 06:24Z (gen) while musictheory held 14-20 cores.
- On the director's yes, both were restarted while waiting, with no C job running and no sample or NLL lost (both
  resume). Gen restarted 06:30:51Z for seed 2 only; score restarted 06:31:21Z for seeds 0 then 1, each behind
  frozen_gate and project-room.sh at 22 / 150.
- Features: scripts/precompute_features.py fills analysis.py's frozen-keyed cache with the same code, so the final run
  reads it. Timing: 2,000 pieces in 197 s at 2 cores; ~430k pieces in the plan, about 24 core-hours.
- 06:27Z precompute batch 1 started at 6 cores (tmux expc-pre, log runs/logs/precompute.log): 21 null pools, 18
  baseline pools and the 6 gen s0 pools. No feature value is read.
- Cores (director): C has 10 of musictheory's 22 until ~12:00Z (gen 2, score 2, precompute/analysis 6).

## 2026-12-01 06:39-06:55 UTC: selection started; arm-C selection renamed (naming only)
- 06:38:43Z seed-0 scoring done (15 NLL files). The precompute scope was shrunk live to 4 cores (set-property
  --runtime), and seed-0 selection started at 2 cores (tmux expc-sel, log runs/logs/select.log) behind
  project-room.sh and scope-room.sh. One 10k selection took 7 min 14 s at 2 cores.
- Rename: runs/sel/c1750-C-s<s> -> runs/sel/c1750-Csel-s<s> (ce11286). eval's freeze names a manifest by the run
  dir's basename, so the old name would have overwritten frozen/c1750-C-s<s>.json (the gen pool's). Caught before
  any selection was frozen; the finished seed-0 dir was moved, not recomputed.
- The frozen protocol names no selected run directory: 0 hits in main:docs/expc/{PREREGISTRATION.md,
  amendments.json, prereg.json}. Naming only; no protocol change.

## 2026-12-01 06:52 UTC: disclosure: two selection kept counts seen
- What was seen: the number of samples kept by two selections, c1750-Csel-s0 (arm C, seed 0, population R) and
  c1750-null-ngram3-sel-s0 (the seed-0 ngram3 selection-aware null, population R). Nothing else: no feature, target,
  NLL, share or verdict value.
- When: 2026-12-01 06:52:37 UTC (date -u), when the result of a timing watcher was read.
- How: c1750_select.sh's progress line printed "(N kept)" after each selection, and the watcher echoed the last log
  lines to time a selection run.
- Fix: 6543764. The driver no longer logs counts. The seed-0 driver already running (older file) still writes them to
  runs/logs/select.log, so that log is read for job names and exit codes only from here on.
- Does a kept count enter a pre-registered criterion? Yes, indirectly.
  - Selection step 6 keeps the 2,000 most novel, or all if fewer pass.
  - Section 6's best baseline excludes pools with fewer than 100 analysed pieces (analysis.py MIN_BASELINE_N = 100).
    That is computed after the copy check, per population, on the seed-pooled baseline.
  - Both counts were seen before any analysis ran. No decision depends on them: the selection, the plan and the
    analysis run exactly as frozen.
- Nothing in code or config changed after the sighting except 6543764 (the log line). For the leakage-audit pass.
  The values appear in the final report's disclosure, from selection.json.
- Addendum, 07:41Z (date -u): seed 0's R selections were hashed for eval's freeze table. Two index files have the
  sha256 of an empty file (e3b0c442...): c1750-null-random-sel-s0 and c1750-null-shuffle_pitches-sel-s0. That shows
  they kept 0 samples. Same kind of fact as the 06:52Z sighting (selection counts, before any analysis). Nothing
  depends on it or changes; freeze tables carry no n from here on (eval takes n from the index).
- 09:01Z (director, 2026-12-01): selected-run sha tables for eval's freeze are now written by
  scripts/sel_sha_table.py straight to runs/sel/S<seed>[N]-SHA-TABLE.json, which this lane never opens. It prints
  only its own path. Eval compares the table with its own hashes before and after freezing. Seed 1 R: written
  (10 runs). A helper only: it touches no pool, selection or analysis code.

## 2026-12-01 07:40-11:32 UTC: all 60 selections done and frozen; feature precompute
- Selections (CPU, 2-core / 24G scopes behind project-room.sh and scope-room.sh; log runs/logs/select.log, read for
  job names and exit codes only):
  - Chain A (tmux expc-sel, scripts/c1750_select_chain.sh "1 R" "2 R" "0 N" "1 N" "2 N"): s1 R 07:40:56-08:34:59;
    s2 R 09:09:18-09:57:29 (it waited for s2's NLL files, then for project room); s0 N 10:00:50-10:47:37.
  - Chain B (tmux expc-sel2, "2 N" "1 N" "0 N"), started when s2 scoring ended (09:04:34): s2 N 09:05:02-09:59:28;
    s1 N 09:58:28-10:43:29; s0 N found chain A holding the lock (10:43:43) and skipped it (f665260).
  - A c1750-CN-s0 started 07:39:29 by the first seed-0 driver did not finish (the driver was replaced by chain A);
    the dir had no selection.json and was redone from scratch at 10:00:50, as the driver does for any partial run.
  - Last chain step 10:48:49: every seed and population reports all 10 selections present.
- Freezes (eval; the blind-table method from 09:01Z, so this lane saw no selected-run hash or count):
  - s1 R: 7678f57f85e7f61082c3c5611e5104ce0be64108, cherry-picked as 12e7c10497c9d350bfd66e566519340de43454bc.
  - s2 R + s0/s1/s2 N: 53a482cb092878deefa1ab956b1c4d856a4e1cd3, cherry-picked as
    8daad258bb7c5463d0bff87ea9daa6afbd543dbe.
  - Blob diffs 0 both times; check_frozen passes on all 60 selected runs (0 bad). Redacted copies: 35 in
    results/frozen/ (1c90682519cd20c0e69fb47cce0129ca90f05705).
- Code changes after the 06:52:37Z sighting, all driver or helper scripts (no pool, selection, scoring or analysis
  code): 6543764 (no kept count in the log), d643c43 (chain script), f665260 (per-seed-population lock),
  e2e5ec5 (blind sha table). src/, configs/, prereg.json and amendments.json are unchanged.
- Feature precompute (scripts/precompute_features.py, same code as analysis.py; row counts stripped from the log for
  batches 2 onward so selected-run sizes stay unread): batch 1 (45 null, baseline and gen-s0 pools) done 08:51:53;
  batch 2 (gen s1/s2, frozen s0 R selections; 22 runs) 09:41:16-11:27:58 at 4 cores (project full until then);
  batch 3 (frozen s1 R selections) from 11:30:02 at 6 cores; then the corpus cache and batch 4 (the last 40).

## 2026-12-01 11:38:17Z (date -u): operational ruling: an all-empty baseline kind leaves the plan (director, option b)
- Found on synthetic frames only: a selected pool with 0 samples caches as a CSV with only a "run" column. If all
  three seeds of one baseline kind are empty, analysis.py's load() returns a frame without the feature columns and
  _populations() raises KeyError 'error'. With at least one non-empty seed it loads normally. Decided blind: neither
  the director nor this lane knows whether any kind is empty in all three seeds.
- Ruling (director, 2026-12-01): a runner fix that keeps the frozen semantics. scripts/make_plan.py drops a
  selection-aware null kind from plan["baselines"]["C" / "CN"] only if samples/index.jsonl is 0 bytes in all 3 seeds
  (a stat, never a read). Nothing else is filtered. The dropped kinds go to plan["dropped_empty_baselines"] with
  n = 0 and the ruling; report.json carries the plan, and REPORT.md lists them.
- Why no verdict can change (frozen protocol, PREREGISTRATION.md):
  - section 6 / analysis.py MIN_BASELINE_N = 100: a baseline with fewer than 100 analysed pieces is excluded from the
    best baseline (section 8, "arm > best baseline");
  - section 8 S2c is tested only against those same baselines (B_ok in analysis.py);
  - section 8 S3c for arm C (and C-N) uses the unselected pools ("arm C: unselected pools"), not the selected nulls.
  - A kind with 0 analysed pieces therefore enters no criterion; the only output it would have produced is a 0 in
    baselines_analysed_n and a name in baselines_excluded_lt100, which REPORT.md states instead.
- analysis.py, its code key and the feature cache are unchanged. With no all-empty kind the plan is byte-for-byte the
  old one except the added (empty) key. Tests: tests/test_make_plan.py (dropped: none; dropped: one kind per arm; a
  kind empty in two seeds stays; missing index is not empty; CLI prints no name or count).
- If analysis.py fails for any other reason, it stops and goes to the director; analysis.py is not patched.

## 2026-12-01 12:59:26Z (date -u): final report; checks; correction to earlier entries
- Final analysis: `src/expc/analysis.py --plan runs/analysis/PLAN-final.json --out runs/analysis/final --workers 6`
  (6-core / 32G scope behind both room gates), 11:51:27-12:42:47, exit 0. runs/analysis/final/report.json sha256
  feb79ceef94da87985063344ff360ec1ccc37b86ccf2755eed614f3e91521296. The ruling's case occurred: random was empty in
  all three seeds for C and CN and is listed with n = 0.
- Published copy results/analysis/report.json is path-redacted (this machine's experiment_c/ prefix removed from the
  plan's run paths, nothing else): sha256 705de2e5a47a576e46e61d0335230f2178c5e03c98cc5096c89b294b79a5eaeb.
- REPORT.md is rendered by scripts/write_report.py at 604736faebb561e7132df52f4bbb7b2be1460bc3: sha256
  755b1a24855a4134c32a809f7f07ca9289c4b1f7fdbd74f7ac2f5453d3c9e077. Renderer commits after the numbers existed
  (24b5bbc, b20d9fa, 604736f) change presentation and disclosures only.
- Checks: fact-checker (fable), three rounds; leakage-auditor (opus/high), clean to publish with notes, its two
  should-fix items resolved on follow-up. Filed as results/analysis/FACTCHECK.md and LEAKAGE-AUDIT.md (machine paths
  shortened). Git check at b20d9fa (12:57:55Z): no change to experiment_c/src, configs, prereg.json, amendments.json,
  PREREGISTRATION.md, vendor/ or eval/src; protocol files equal main. Last change to experiment_c/src: e53980a,
  2026-11-25 02:03:57Z.
- Correction (leakage audit SF1) to the 06:52, 07:40-11:32 and 11:38 entries above: "saw no selected-run hash or
  count", "sizes stay unread" and "decided blind" are true only in the narrow sense that nobody knew whether a kind
  was empty in all three seeds. Selected-run sizes were also within reach through three channels not used for any
  step: eval's freeze commit subjects name empty sets (604a068 "two empty", the 07:41Z fact; 53a482c / 8daad25
  cherry-picked 11:30:55Z, seven minutes before the ruling, with `git -c gc.auto=0 cherry-pick 53a482cb092878deefa1ab956b1c4d856a4e1cd3 >/dev/null 2>&1`,
  so its subject was not displayed); runs/logs/precompute.log keeps seconds per run; the first seed-0 driver's
  runs/logs/select.log keeps the seed-0 R kept counts. REPORT.md disclosure 3 states this. Also: the 06:52 entry's
  "nothing in code or config changed ... except 6543764" was true when written; later changes are listed in
  disclosure 8 (driver, helper, plan and renderer scripts only).

## 2026-12-02 01:05Z: published sample pools minus copies (owner's ruling)

- Eval's audit of v2 found copy-disqualified samples in v2's published pools; the director asked for C's counts
  (00:53Z). Read-only count over the 15 published pools, from the final analysis's feature cache
  (runs/analysis/cache/6553d8757a60, ids checked equal to each frozen manifest): 307 of 30,000 samples flagged by
  the copy rule (copy_bars >= 4 bars against c_train; is_copy), longest 24 bars; 2 in ckpt30-s2 unparseable (never
  copy-checked); 0 samples with prose (3+ lines of 8+ words).
- Owner's ruling 2026-12-02 via the director ("Ship minus copies"): those 309 are not published.
  scripts/publish_samples.py now leaves them out (files and index rows), lists them with the reason in
  results/samples/REMOVED.tsv, counts per pool in README.md and POOLS.json (n_frozen, n_removed, n_samples), and
  regenerated SHA256SUMS. Published: 29,691 samples, 152.5 MB. Frozen manifests (frozen/, results/frozen/) unchanged:
  each published pool is its manifest minus the listed ids. The analysis already excluded copies and unparseable
  samples, so no result changes; REPORT.md is unchanged.
- Verified on the published tree: 0 flagged, 0 unchecked, 0 prose, no removed id present, index rows equal the
  files, sha256sum -c passes in every pool, no "/home/". No removed id is referenced on main, on any of the 91
  local branch tips, or in release/out.

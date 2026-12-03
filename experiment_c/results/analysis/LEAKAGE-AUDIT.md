# Experiment C final run: leakage and protocol-integrity audit

> Filed by lane expc, 2026-12-01: the auditor's text is unchanged except the worktree's name. After the audit, the published `results/analysis/report.json` became a path-redacted copy, sha256 `705de2e5a47a576e46e61d0335230f2178c5e03c98cc5096c89b294b79a5eaeb` (this machine's `experiment_c/` prefix removed from the plan's run paths); the `feb79cee...` named below is the unredacted analysis output `runs/analysis/final/report.json`, which the redacted copy equals apart from that prefix. The auditor checked this after the fact (follow-up, 2026-12-01), along with the fixes for SF1 and SF2, which it reported resolved.

Date: 2026-12-01 (audit 12:44-12:55 UTC, `date -u`). Auditor: leakage-auditor subagent, read-only.
Lane worktree, HEAD `24b5bbc9467ce31713d6348ea6060850447ac143`.
Numbers audited: `results/analysis/report.json` sha256 `feb79ceef94da87985063344ff360ec1ccc37b86ccf2755eed614f3e91521296`
(byte-identical to `runs/analysis/final/report.json`; unchanged during the audit).

**Overall verdict: clean to publish: yes with notes.** No blocker. Two should-fix items, both about the accuracy and
completeness of the written record. Neither changes a number, criterion or verdict.

## Scope

1. Code and config changes after the 06:52:37 UTC sighting of kept counts.
2. The make_plan.py empty-kind ruling (4b2efb1).
3. The knowledge-free selection loop and its import guard.
4. Freezes, check_frozen, the blind sha table and cherry-pick blob identity.
5. Post-1750 leakage into anything that ran after the freeze.
6. REPORT.md disclosures against RUNLOG, and whether the verdict path used only frozen-protocol code.

No sample, NLL or feature-cache file was opened. selection.json files and `runs/analysis/PLAN-final.json` were read.
Earlier audits are in `audits/leakage-audit-*.md`; their open items are not repeated here.

## Findings

### Blocker

None.

### Should-fix

**SF1. The blindness claims in RUNLOG and REPORT are stronger than what the lane could see.** Three channels besides
the disclosed 06:52 and 07:41 sightings carried selected-run sizes into places the lane writes or reads.
- **Freeze commit subjects.** The lane cherry-picked eval's freeze commits. Their one-line subjects, which git prints on
  cherry-pick, carry emptiness:
  - `604a068` (07:45Z): "... -sel-s0; two empty)".
  - `8daad25` (cherry-picked 11:30:55Z, 7 minutes before the 11:38:17Z ruling): "... six sets are empty; manifests
    only".
- **Precompute timings.** `runs/logs/precompute.log` strips row counts from batch 2 on, but it still logs seconds per
  run. Empty or tiny selections show "0 s":
  - Batch 3 finished at 11:32:19, before the ruling. It includes `c1750-null-random-sel-s1 in 0 s` and
    `c1750-null-shuffle_pitches-sel-s1 in 0 s`.
  - "0 s" is not decisive: the ngram3/4/5 selections, which are non-empty, also show 0 s.
  - The frozen manifests in `frozen/` also hold `n` and `index_sha256`. They are committed into the lane's tree and
    read as raw bytes by `scripts/redact_frozen.py`, which prints nothing from them.
- **The old driver's log.** `runs/logs/select.log` holds the kept counts of all 10 seed-0 R selections (10 lines of the
  form "(N kept)", 06:46-07:39Z). The old driver kept writing them after the fix 6543764. The lane says it read that log
  for job names and exit codes only. The re-rendered REPORT.md (12:53Z) now discloses this.

Where the claims are made:
- `RUNLOG.md:364`: "this lane saw no selected-run hash or count".
- `RUNLOG.md:373`: "row counts stripped ... so selected-run sizes stay unread".
- `RUNLOG.md:381`: "Decided blind: neither the director nor this lane knows whether any kind is empty in all three
  seeds".
- REPORT.md Disclosures item 3: "tables this lane never opened".

The narrow claim at `RUNLOG.md:381` (nobody *knew* that a kind was empty in all three seeds) still holds. The s1-R
freeze subject (`12e7c10`) names no empty set, and "0 s" is ambiguous. But the ruling was not made blind to the fact
that empty selections existed, or that random and shuffle_pitches were the likely all-empty kinds.

**Impact on the verdict: none** (see "Verified" items 2c and 1). The ruling removes a kind that the frozen rules
already exclude.

**Fix:**
- Add one sentence to REPORT Disclosures item 3 or 6, and to the RUNLOG ruling entry. It should name the `8daad25` and
  `604a068` commit subjects, the per-run seconds in precompute.log, and the kept counts in select.log as channels that
  were available before the ruling.
- Change "saw no selected-run hash or count" to "opened no sha table; see the channels above".

**SF2. The report was being re-rendered from uncommitted code during the audit.**
- At the start (12:44Z) REPORT.md was the 12:43:43 render. I re-rendered it in memory with HEAD's
  `scripts/write_report.py` (24b5bbc) and got byte-identical output.
- At 12:53:13Z the lane re-rendered REPORT.md (now sha256 `7e06880866ae1017...`) from an **uncommitted**
  `write_report.py` (sha256 `3d9bf6d3b5420a07...`). That version adds a "What was run" section, new disclosure items 7
  (the CN-s0 partial redo) and 8, and Limitations text.
- The untracked `scripts/publish_samples.py` (12:45:49Z) and `results/samples/` also appeared during the audit.
- `24b5bbc` (12:44:05Z) and the uncommitted edit were both made after report.json existed (12:42:47Z). Both are
  presentation only: a criteria-met column, an "extrapolation" caveat on equivalent years after 1750, and wording. They
  copy no new number except kept counts from selection.json, which I cross-checked against the frozen manifests'
  `n`: 60/60 equal.

**Fix:**
- Commit the renderer and re-render.
- Record the final REPORT.md sha256 in RUNLOG.
- In disclosure item 8, say that renderer edits after 92fd673 were made after the final numbers existed and changed
  presentation only.
- Run `publish_samples.py` only after this audit and the fact-check are filed.

### Notes

**N1. The "unchanged" list can be wider.** Disclosure item 7/8 names src/, configs/, prereg.json and amendments.json.
The verdict path also imports the worktree's `eval/src` (`mteval.freezing`, `stats`, `copying`, `piece`, `io`;
`mtselect.select`). It resolves via `sys.path` inserts in `src/expc/{coherence,pools,targets}.py`, not site-packages.
- `git diff a208dc7 HEAD -- eval/src` is empty: it is unchanged since the prereg freeze.
- `vendor/` was last changed at 4c37f67 (2026-11-29), before training.

It is worth saying so. Note that this eval/src is older than main's (26 files differ). That is correct: it is the
frozen copy.

**N2. The selection-aware best-baseline pool is small.** For arms C and CN, in both populations, the analysed
baselines are ckpt10C, ckpt30C, ngram3/4/5, shuffle_bars and shuffle_pitches. Of these, ngram3, ngram4, ngram5 and
shuffle_pitches are excluded for having fewer than 100 analysed pieces (report.json `baselines_excluded_lt100`), and
random was dropped. So "arm > best baseline" and S2c for C are judged against only shuffle_bars, ckpt10C and ckpt30C.
This is the frozen rule working as written (PREREGISTRATION.md:316-317, A2 item 6 at :484-486), not leakage. A reader
of the C verdict should see it, though: REPORT lists the exclusions per population; a one-line summary next to the C
verdict would help.

**N3. selection.json is not covered by the freeze.** `hash_manifest` covers the samples, the index and the
checkpoints. The renderer's disclosed kept counts come from the unfrozen selection.json; all 60 equal the frozen
manifest `n`. Low risk.

**N4. CN-s0 was redone.** A partial `c1750-CN-s0` (no selection.json) was removed and rerun at 10:00:50
(RUNLOG.md:361). Selection is deterministic: it sorts by (-novelty, id), uses no RNG, and a single reference set
(reference_ids_sha256) was used across all 60. The 12:53 render now discloses this.

**N5. Reading of S2c.** analysis.py tests S2c against the post-exclusion pool `B_ok` (analysis.py:274). If S2c were
read literally as "every baseline", a zero-piece kind would give a NaN p and fail S2c. The frozen code and A2 item 6
("the same pool serves the best baseline, S2c and S3c") settle it the first way, so the ruling has no effect under the
protocol as frozen.

## Verified

1. **Changes after 06:52:37Z.**
   - `git rev-list --since=2026-12-01T06:52:37Z HEAD -- experiment_c` gives 18 commits. Code commits:
     - 6543764: driver log line;
     - d643c43: chain script;
     - f665260: flock;
     - e2e5ec5: sel_sha_table.py;
     - 4b2efb1: make_plan.py and its test;
     - 92fd673 and 24b5bbc: renderer.
   - The rest are RUNLOG, eval freeze manifests (cd140e6, 604a068, 12e7c10, 8daad25) and redacted copies.
   - `git diff 6543764^ HEAD -- src configs prereg.json amendments.json PREREGISTRATION.md vendor data DESIGN.md` is
     empty. The worktree is also clean on those paths.
   - prereg.json, PREREGISTRATION.md and amendments.json are byte-identical to `main:docs/expc/*`. prereg sha256 is
     `76b46d79...`, the hash pinned in analysis.py:61 and select_c.py.
   - None of the changed scripts alters which samples are selected or how they are scored:
     - the driver edits change logging, order and locking;
     - sel_sha_table only hashes;
     - make_plan drops one kind that has n = 0 (item 2);
     - the renderer is presentation only.
   - The two sighted counts (Csel-s0 2,000; ngram3-sel-s0 10) and the 07:41 empties match nothing that changed. ngram3
     stays in the plan.
2. **make_plan ruling.**
   - (a, b) I ran the pre-ruling `make_plan.plan()` (`git show 4b2efb1^`) in memory. It equals PLAN-final.json with
     `dropped_empty_baselines` removed and `baselines.C.random` and `baselines.CN.random` deleted. Nothing else differs:
     arms, reference and unselected are identical, and the A baselines are untouched (the drop loop covers only C and
     CN; make_plan.py:45-51).
   - The dropped kind's `samples/index.jsonl` is 0 bytes in all 3 seeds for both `-sel` and `-selN`.
   - With no all-empty kind, `gone` is empty and the only change is the added key.
   - tests/test_make_plan.py, test_write_report.py and test_select_c.py: 13 passed.
   - (c) The claim holds against analysis.py:
     - `B_ok` keeps kinds with at least `MIN_BASELINE_N = 100` (analysis.py:65, 253), and 0 < 100;
     - `best` and the S2c `p_vs_baselines` use only `B_ok` (254, 274);
     - S3c uses `unselected["null"]` whenever `unselected` is set (279-281). The plan sets it for both C and CN, and it
       still contains random (8 kinds; report.json S3c `baselines_pass` lists random);
     - otherwise `B` feeds only `baselines_analysed_n` and `baselines_excluded_lt100` (332-333);
     - main() refuses a changed `MIN_BASELINE_N` outside --dev (365-366).
   - Without the ruling, `_populations` raises KeyError 'error' on a frame of zero rows (analysis.py:140), so the
     analysis could not have run unpatched.
   - Blindness: see SF1.
3. **Knowledge-free loop.**
   - select_c.py has been unchanged since e53980a (2026-11-25), before any C output. selection.py's mtselect is the
     frozen eval/src copy.
   - In-memory probe (`python3 -I -B`, sys.path = src): importing `expc.select_c` plus `sklearn.neighbors` loads only
     expc.{coherence,pools,select_c}, mteval.{freezing,io,piece} and mtselect.select. It loads none of expc.targets,
     validate*, guard_numbers, analysis, mteval.features, theory, stats, report, classifier, copying, baselines, or
     mtmodel.
   - Selection reads coherence (passes / passes_r with frozen prereg numbers), voice count, NLL against the p90 of
     c_val, and novelty (select_c.py:113-150). It refuses results/ and runs/analysis/ paths (180-183).
   - All 60 selection.json files carry:
     - the frozen prereg sha;
     - the population named by the dir;
     - the expected source pool (gen/C, null/<kind> or gen/ckpt*C, null/heldout_pool);
     - keep 2000 (heldout: fraction 0.2);
     - one train_seed group (model seed s, or baseline seed 101+s for CPU nulls);
     - one reference set and one pair of voice bounds.
   - No vendored mtmodel code or script references eval_only/ except the refusals in corpus.py and score.py.
   - Generation scripts (c1750_gen.sh, baselines.sh) mention no prompt, condition or target.
4. **Freezes.**
   - All 108 run dirs in PLAN-final (114 less 6 dropped) have a manifest in `frozen/`. All 117 are tracked; none is
     modified.
   - `check_frozen` (eval/src/mteval/freezing.py:91-112) requires the manifest to be tracked by git and unchanged
     against HEAD, and samples, index_sha256 and checkpoints to match.
   - `features_for_run` calls it before the cache lookup (analysis.py:150-152), so cached features cannot bypass it.
   - The single final run (`runs/logs/analysis-final.log`, start 11:51:27, after the 11:38 ruling and plan) is labelled
     "frozen protocol", not DEV. It therefore passed check_frozen on all 108 dirs.
   - The cache dir key `6553d8757a60` equals `code_key()` of the current analysis/targets/coherence/pools.
   - Cherry-pick blob identity (`git diff-tree` blob and path lists): df759d4->d12e55f (6), 6411a5e->3bcca1a (6),
     7256139->cd140e6 (6), 9e02bde->604a068 (10), 7678f57->12e7c10 (10), 53a482c->8daad25 (40). All identical.
   - sel_sha_table.py prints only its output path. But see SF1 for the other channels.
5. **Post-1750 leakage after the freeze.**
   - The data build's 4 manifest files match `data/build/c1750-v1/manifest.json`, and there are no data commits after
     ac44b96 (2026-11-24).
   - All three main runs have `init_from None` (from scratch) and a clean git tree (2f8b0ec / c12ff12).
   - Their data pin `5276c16a...`, tokenizer `0e4c0a4445b92468...` and data meta `f5eee2f229667bbd...` equal RUNLOG.md:17-18
     and the tokenizer audit. The files have been unchanged since 2026-11-24 06:57-06:59.
   - Selection reads only c_train (the reference set) and c_val (the NLL floor).
   - The targets (`eval_only/target_1760_1800.jsonl`) are read only by analysis.py (corpus_features) and by the
     pre-output validation code.
   - Nothing new since draft 3 and the select/tokenizer audits.
6. **Disclosures and verdict path.**
   - Every 12-01 RUNLOG event relevant to integrity is disclosed except the channels in SF1:
     - batch-tokens;
     - the Csel rename;
     - the 06:52 and 07:41 sightings;
     - launcher restarts;
     - precompute;
     - the ruling;
     - the code-change list;
     - and, in the 12:53 render, the CN-s0 redo and the old driver's log.
   - The verdict comes from analysis.py at the frozen code key on frozen runs. The renderer copies numbers. The
     headline and per-population verdict strings are `analyse_arm` output from `prereg["verdicts"]`.

## Commands (read-only; reproduce from the worktree root)

```
git rev-list --since=2026-12-01T06:52:37Z HEAD -- experiment_c        # then: git show --name-only --format= <c>
git diff --stat 6543764^ HEAD -- experiment_c/{src,configs,prereg.json,amendments.json,PREREGISTRATION.md,vendor,data}
git diff --stat a208dc7 HEAD -- eval/src                               # empty
cmp experiment_c/prereg.json <(git show main:docs/expc/prereg.json)    # likewise PREREGISTRATION.md, amendments.json
git diff-tree -r --no-commit-id <orig> | awk '{print $4,$6}' | sort    # vs the cherry-pick, for the 6 freeze pairs
git show 4b2efb1^:experiment_c/scripts/make_plan.py > $TMPDIR/old.py   # exec plan() in memory, compare to PLAN-final
python3 -I -B  (sys.path=src) import expc.select_c; list sys.modules   # import guard probe
python3 -I: every runs/sel/*/selection.json vs its name, pool, prereg sha; sum(groups.kept) == frozen/<name>.json n
python3 -I: data/build/c1750-v1 manifest sha256 check; runs/c1750main-*/config.json init_from/data_pin/tokenizer
grep -c ' rows [0-9]' runs/logs/precompute.log; sed -n '/batch3/,$p' runs/logs/precompute.log   # timings channel
grep -c 'kept)' runs/logs/select.log                                    # 10
git log -1 --format=%s 8daad25 | grep -o 'six sets are empty'; git log -1 --format=%s 604a068 | grep -o 'two empty'
write_report.py at HEAD rendered into $TMPDIR with --date 2026-12-01; cmp with REPORT.md (12:43 render): identical
PYTHONDONTWRITEBYTECODE=1 miniforge python3 -B -m pytest -q -p no:cacheprovider tests/test_make_plan.py \
  tests/test_write_report.py tests/test_select_c.py                    # 13 passed
```

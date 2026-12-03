# Leakage audit: Experiment C tokenizer and prepared data (c1750-v1, score-only)

**Verdict: CLEAN WITH NOTES.**
- The tokenizer and the token streams were built only from the pinned `c_train` / `c_val`.
- The targets were never read.
- The vocabulary holds only canonical-ABC music text: notes, durations, barlines, inline fields, clef names, and
  `M:none`.
- The notes below are about provenance and wording. None of them blocks the size ladder.

Auditor: `leakage-auditor` agent, 2026-11-24, about 07:05 UTC. The audit is read-only, used one core, and its only
output is this file.

**What was audited:** `experiment_c/runs/data/c1750-v1-c1750-scores/`.
- Built 06:57:13-06:59:35 UTC.
- Freeze commit on main: `a208dc7`, 06:52:18 UTC, so the tokenizer and prepare ran **after** the freeze, as the
  section 3 procedural rule requires.
- `docs/expc/{prereg.json,PREREGISTRATION.md}` on main are byte-identical to the lane's files at `0eea683`
  (`git diff --stat main:docs/expc/… HEAD:experiment_c/…` is empty).

## Answers

**1. Tokenizer inputs and data pin: only `c1750/train.jsonl`; all inputs pinned.**
- `tok/tokenizer.meta.json` has exactly one input: `…/data/build/c1750-v1/c1750/train.jsonl`, sha256 `e6be4a4f…`,
  `manifest_sha256 5276c16a…`, key `c1750/train.jsonl`.
- The tokenizer sample is 3,147 records and 14,352,250 characters with `keep_prob 1.0`. That equals the total ABC
  length of `train.jsonl` (recomputed: 14,352,250). `exclude_val_frac 0.0` is correct, because val comes from its own
  file.
- `meta.json`: `inputs.train` is `c1750/train.jsonl` and `inputs.val` is `c1750/val.jsonl` (`ccec4ecc…`), both
  `manifest_sha256 5276c16a…`. The tokenizer entry records sha256 `0e4c0a4445b92468…`, which matches `tok/tokenizer.json`
  on disk. Its own input is the same pinned `train.jsonl`.
- These 3 inputs are the ones the lane's `check_data_pinned` counted.
- No test, `eval_only` or v1.4.2 shared file appears anywhere: 0 matches for `eval_only|target_1760|test.jsonl|v1.4.2`
  in `meta.json`, `tokenizer.meta.json`, `tokenizer.log` and `runs/logs/build_data-c1750-v1.log`.

**2. Vocabulary contents: clean.** I decoded the full vocabulary of 16,384 entries (byte-level BPE, 16,124 merges)
with the GPT-2 bytes-to-unicode inverse.
- Characters outside the canonical-ABC set (`'(,-/0-9:=A-Ga-gz[]^_|`, space, newline) occur **only in the 256
  single-byte base tokens**, which every byte-level BPE contains.
- Every merged token holds only note text plus these header and field strings: `X:1`, `L:1/8`, `M:…` (including
  `M:none`), `K:…`, `[V:n]`, `[M:…]`, `[K:…]`, and ` clef=treble|bass|alto|tenor|soprano|mezzosoprano`.
- The only non-note letter runs are clef-name fragments (`treble`, `reble`, `soprano`, `zosoprano`, `tenor`, `alto`,
  `bass`, `clef`, `op`, `al`, …) and `none`/`no`. There are no words, names, chord symbols, quotes or decorations.
- **Digits:** no token has a run of 3 or more digits, so no year-like string of any kind exists in the vocabulary.
- **Token streams:** the 8 train bins plus `val_abc.bin` use 16,074 ids, maximum id 16,383. `<pad>` and `<text>` are
  never used; `<eos>` and `<abc>` are.
- The only single-byte token outside the canonical set that actually occurs is `#`, 5 times. It comes from key
  signatures `K:F#` and `K:C#` in 8 source records (7 train, 1 val), which is legitimate ABC.
- There are 128 non-UTF-8 partial-byte tokens. These are byte-level merge fragments and harmless.

**3. Targets read at any step? No.**
- `build_data.sh` passes only `SRC/train.jsonl` to the canary, tokenizer and prepare, plus `SRC/val.jsonl` to the
  canary and prepare (`vendor/model/scripts/build_data.sh`, lines around 63-75: `train_args`, `val_args`,
  `tok_inputs`). `SRC` is `data/build/c1750-v1/c1750/`.
- The build log prints exactly those 2 files.
- `eval_only/` is also refused by `check_path` in every reader.
- The targets were read only by validation code (`validate.py`, `guard_numbers.py`), which is evaluation on real
  pieces and allowed.

**4. Post-freeze `modern_canary` patch: agree, with one caveat on provenance.**
- The working-tree diff is exactly one line: `choices=["main1909", "calib1890", "c1750"]  # expc vendor patch`. No
  pattern changed.
- Its year patterns `_Y`, `_YEAR4` (`1[89]\d\d|20[0-2]\d`) start at 1800, so dates from 1751 to 1799 in prose would
  not be caught.
- For C that does not matter:
  - every record passes `check_canonical_abc`;
  - the corpus scan (draft-1 L2) found no words or years in any ABC body;
  - the vocabulary has no digit run of 3 or more.
  So no C input carries prose the canary could check. The patch is fail-safe in any case: a stricter cutoff, and only
  an added choice.
- The caveat is N1.

## Notes

| # | Sev | What | Fix |
|---|---|---|---|
| N1 | low | **The build ran on uncommitted vendor code.** `git status` shows `vendor/model/src/mtmodel/modern_canary.py` and `vendor/PROVENANCE.md` modified but not committed (mtime 06:55:59, build at 06:57). `meta.json` records no code commit. The diff is the one-line choices change, so the outputs are unaffected. | Commit the patch and PROVENANCE row before the ladder. Record that commit sha with the tokenizer sha in the run notes. |
| N2 | low | **Wording against the frozen text.** `docs/expc/PREREGISTRATION.md:96` says the tokenizer is "trained only on `c_train`, with 8 transposed variants per piece". The tokenizer sample is untransposed `c_train`: 14.35M characters, the same as the file. The 8 variants are in the training streams (`meta.json` `augment.epochs 8`, shifts −5..+6, 3,147 records in each of `train_abc_e0-7.bin`). `tokenizer.py` has no transposition, so the vendored tokenizer can only train on untransposed `c_train`. Not a leak, since the tokenizer still reads only `c_train`. | State in the ladder run notes, or as a dated amendment, that the tokenizer trains on untransposed `c_train` and the 8 variants apply to the token streams. |
| N3 | info, out of scope | `src/expc/coherence.py` (mtime 06:57:49, during the build), `tests/test_coherence.py` and `tests/test_vendor_gate.py` are modified and uncommitted, and `src/expc/select_c.py` and `tests/test_select_c.py` are new. The coherence change adds `groove_consistency` / `passes_r`, which implement population R for arm C, matching the frozen rule. It does not touch the tokenizer or the streams. | Audit it with `select_c.py` before any generation (frozen section 5.2). Commit first. |
| N4 | info | `augment.seed 1909` is an inherited constant. It is a number, not a date the model sees. | None. |

## Commands run (read-only; working directory `experiment_c/`)

```
git log -1 --format='%H %ci' a208dc7; git ls-tree main docs/expc/     # from the repo root
git diff --stat main:docs/expc/prereg.json HEAD:experiment_c/prereg.json   # and PREREGISTRATION.md: empty
git show main:docs/expc/FREEZE.md; git status --short experiment_c
ls -la --time-style=full-iso runs/data/c1750-v1-c1750-scores{,/tok} vendor/model/src/mtmodel/{modern_canary,corpus}.py
sha256sum runs/data/c1750-v1-c1750-scores/tok/tokenizer.json data/build/c1750-v1/{manifest.json,c1750/*.jsonl}
python3 -I  <tokenizer.meta.json and meta.json inputs: path, sha256, manifest_sha256, manifest_key>
/usr/bin/grep -c 'eval_only|target_1760|test.jsonl|v1.4.2' runs/logs/build_data-c1750-v1.log runs/data/.../{meta.json,tok/*}
python3 -I  <decode all 16,384 tokens with the GPT-2 bytes_to_unicode inverse; character set; letter runs; digit runs;
             17xx-20xx substrings; header-field tokens>
python3 -I  <numpy over train_abc_e0-7.bin + val_abc.bin: max id, ids used, special ids, odd single-byte ids in use,
             context of '#'>
git diff -- vendor/model/src/mtmodel/modern_canary.py vendor/PROVENANCE.md src/expc/coherence.py
```

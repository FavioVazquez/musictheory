CLEAN (all requested checks pass; the director's Note 1 ruling is implemented exactly)

# Leakage re-audit: build/v2 run 4 (manifest sha256 c3f19c5f…, code d897791 + report commit ef4f20c), 2026-11-24

Auditor: leakage-auditor agent. I only read data/build and data/src; this file is my only write in the repo.
Scratch files are in $TMPDIR/la5. Per the director, I did not rerun the chord heuristic.

## Snapshot

- sha256 of build/v2/manifest.json = c3f19c5ff707d3efbda942c400a536034379d0c18a960dae874aaa12f793f9f4, as stated.
- My hashes of 10 files all match the manifest: train/val/test, the calib1890 train/val/test,
  eval_only/reference_post1911.jsonl, works.parquet, text_val and calib1890/text_val.
- Provenance of the per-id lists:
  - work/v2/build_run3/manifest.json has sha256 d3ad8c49…, the run I audited.
  - work/v2/build_run3/works.parquet (94c2b56b…) equals that manifest's works.parquet entry.
  - work/v2/build_run4/works.parquet equals build/v2/works.parquet (049b5c66…).
- Changed against run 3: train, val, the calib1890 train and val, works.parquet, scores_stats and
  finalize_report. test.jsonl, every text entry and eval_only are identical.
- calib1890/text_train.jsonl was rewritten (mtime 18:27). I hashed it line by line: all 730,822 lines and their
  `experiments` values are identical to run 1/3.

## Results

| # | Check | Result | Numbers |
|---|---|---|---|
| 1 | The 6 ids gone; diff is exactly −6/+0 | PASS | (details below) |
| 2 | Split integrity | PASS | (details below) |
| 3 | Regression | PASS | (details below) |

**1. The 6 ids gone**
- reports/v2/found_arrangements.csv holds exactly my 6 run-3 ids:
  - `pdmx:QmWJeoz7…`, `pdmx:QmWfYuKc…`, `pdmx:QmXL7NBv…` (Sances, ed. Vierendeels);
  - `pdmx:QmYVfbyS…` (Moulinié, ed. Quick);
  - `pdmx:QmTmWXmY…` (Purcell);
  - `pdmx:QmVhFqK6…` (Vivaldi RV 610).
- 0 of them are in any of the 7 files (main and calib1890, all splits, plus eval_only). works.parquet gives each
  the reason "source excluded: found arrangement: …".
- Admitted new works: run 3 had 5,908, run 4 has 5,902. Removed = exactly the 6, added = 0, and 0 other split
  changes.
- Independent cross-check against my own run-3 PDMX id list: the same 6 removed, 0 added.

**2. Split integrity**
- Span links across splits are 0: new-new, new-v1.4.2 and v1.4.2-v1.4.2, with and without the >25 cap.
- Title-key links are 0 (new-new, new-v1.4.2), with kern `!!!OTL*` titles filled (238).
- v1.4.2: 16,736/16,736 present with the same split and content.
- 555 split-integrity exclusions, 0 present.

**3. Regression**
- Score files match the manifest.
- Text identical to run 3.
- reference_post1911: 578 = 176 + 402, with 0 overlap by id, dedup_hash, abc body or near-duplicate.
- calib1890 drops: 0 of 128.
- OMR: 9 admitted.
- proto_blues: 0. All 11 blues titles are in reference_post1911.
- Dates: 0 main1909 records after 1909 and 0 calib1890 records after 1890.
- calib1890 equals the main records tagged calib1890.
- Cross-split duplicates are 0 by dedup_hash, exact abc, abc body, whitespace-free body and near-duplicate.
- New per split: 5,358 / 251 / 293. The log says 5,363 / 251 / 288; the 5 top-up moves explain the gap, as in
  earlier runs.

## Disclosed (unchanged, low)

- 24 duplicate text ids in main text_train and 22 in calib1890/text_train, inherited from v1.4.2.
- Uncredited instrumental arrangements of pre-1910 works stay in, by ruling.
- The 3 Mutopia credits to period arrangers (Broadwood, Fuller Maitland, J.T.R. 1882).

## Commands

```
sha256sum build/v2/manifest.json work/v2/build_run3/{manifest.json,works.parquet} work/v2/build_run4/works.parquet build/v2/{train,val,test}.jsonl build/v2/calib1890/{train,val,test,text_val}.jsonl build/v2/text_val.jsonl build/v2/eval_only/reference_post1911.jsonl build/v2/works.parquet
python3 -I $TMPDIR/la2/hash_scan.py $TMPDIR/la5/h_calib.json build/v2/calib1890/text_train.jsonl
.venv/bin/python -I $TMPDIR/la2/score_audit.py $TMPDIR/la5/score_audit.json
.venv/bin/python -I $TMPDIR/la2/kern_titles.py
inline: found_arrangements.csv ids vs my list; presence in 7 files; run-3 vs run-4 works.parquet admitted-set diff; my run-3 PDMX list ($TMPDIR/la4/pdmx_meta.json) vs run-4 PDMX ids
```

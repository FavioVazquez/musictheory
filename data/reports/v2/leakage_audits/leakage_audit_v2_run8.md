CLEAN (under the director's 2026-11-24 rulings on completeness and single-part extracts; disclosures below)

# Leakage re-audit: build/v2 run 8 (manifest sha256 7de963dc…, code cc4a94d, reports 48b7f9c), 2026-11-24

Auditor: leakage-auditor agent. I only read data/build and data/src; this file is my only write in the repo.
Scratch files are in $TMPDIR/la8.

**CPU.** Every parallel step ran in one
`systemd-run --user --scope -q -p CPUQuota=400% -p MemoryMax=32G nice -n 10` scope, with Pool(4) copies of my
scripts (hash_scan, score_audit, pdmx_meta). Everything else was single-process.

## Snapshot

- sha256 of build/v2/manifest.json = 7de963dc958011b4c669e9cd03138d5f3e29504295d02c516acd6e350a3ed9f0.
- My hashes of 10 build files match the manifest.
- work/v2/build_run8/works.parquet equals the build's file.
- work/v2/build_run7/works.parquet equals the works.parquet entry of the run-7 manifest (55ca876d…).
- Changed against run 7: train, val, the calib1890 train and val, works.parquet, scores_stats and
  finalize_report. test.jsonl, every text entry and eval_only are unchanged.
- calib1890/text_train.jsonl: every line and its `experiments` value is identical to run 1.

## Results

| # | Check | Result |
|---|---|---|
| a | Split integrity and base records | PASS |
| b | Fixes applied | PASS |
| c | The 22 additions | PASS |
| d | scripts/v2/rescoring_scan.py | PASS |
| e | Regression | PASS |

**(a) Split integrity and base records**
- Span links across splits are 0 (new-new, new-v1.4.2, v1.4.2-v1.4.2), with and without the >25 cap.
- Title-key links are 0, with kern OTL titles filled (238).
- v1.4.2: 16,736/16,736 with the same split. In the jsonl the only changed base field is `tags` on op.130.
- works.parquet base rows are identical between run 7 and run 8 (NaN-safe), so the only base change since run 4
  is still the 14 tag removals.
- 553 split-integrity exclusions, 0 present.
- 0 kept works changed split from run 7 to run 8.

**(b) Fixes applied**
- found_arrangements.csv: 119 unique ids, 0 present in any file. Reasons: re-scoring 112, continuo 4, written-out
  part 2, credit 1.
- The 3 abbreviation hits and the "Trans." hit are absent.
- 43 found-date records: 15 excluded and absent, 27 main only, 1 main + calib1890 (Adoramus te, 1843); 0
  violations.
- Run 7 → run 8 is −15/+22. All 15 removals are on found_arrangements.csv.

**(c) The 22 additions**
- All 22 have a review row:
  - 19 MATCH (single-part extract of the original, per the ruling);
  - 1 MATCH, the Hume "Love's Farewell" dedup alternate in ffeff tuning, viola da gamba;
  - 2 UNSURE, kept by ruling: `pdmx:QmZMZnQMPN…` Mendelssohn Wedding March, strings only; `pdmx:QmWBzSvAGn…`
    Piccinni "So che fedel m'adora", violin part (val).
- 0 arranger creators, 0 arrangement/abbreviation credit wordings, 0 modern copyright notices, 0 `<harmony>`.
- None is a vocal score or piano reduction. 20 have a single part. Fauré Requiem (`QmSMrGzwuR`) has the 4 choral
  parts without accompaniment. The Wedding March has string parts only.
- I read two "Piano"-labelled singles in the abc:
  - Corelli Op.6 No.8 `QmVqzdyWpr`: one melodic voice, 0 chords, i.e. a string part with a mislabelled
    instrument, not a reduction.
  - Sancho Minuet 13: keyboard original.
- Dates: composer-death bound or A4 imprint, all ≤1909. The 6 records dated 1896-1909 (Rieding ×3, Mahler ×2,
  Fauré) are main1909 only. 16 are in calib1890, all ≤1890.

**(d) rescoring_scan.py**
- Run unchanged; only the output was redirected to $TMPDIR (`--out`).
- Result: "admitted new PDMX 3576; title matches without a review row: 0". The output CSV has a header only.

**(e) Regression**
- Score files match the manifest; text identical.
- reference_post1911: 578 = 176 + 402, 0 overlap by id, dedup_hash, body or near-duplicate.
- calib1890 drops: 0 of 128.
- OMR: 9 admitted.
- proto_blues: 0 (11 blues titles, all in eval_only).
- Dates: 0 main1909 records after 1909 and 0 calib1890 records after 1890.
- calib1890 equals the main records tagged calib1890.
- Cross-split duplicates are 0 by dedup_hash, exact abc, body, whitespace-free body and near-duplicate.
- New per split: 5,275 / 246 / 287 (log 5,280 / 246 / 282; the usual 5 top-up moves explain the gap).

## Disclosed limitations (not failures under the rulings)

- **Completeness** is defined by the committed rescoring_scan.py pattern. Re-scorings whose title names no
  scoring, and whose credit names no arrangement, are outside it.
- **Unsure re-scorings with no source settling them** are kept, as are the 17 kept in batch 5. This includes the
  2 above: Wedding March strings only, and Piccinni violin.
- **Single-part extracts of the composer's notes are kept.** 22 were restored this run, e.g. Mendelssohn
  Op.64/i violin, Haydn trumpet concerto, Mahler 2 trombone/tuba, Strauss horn concerto.
- **Held-out membership changes since the run-4 freeze:** 3 works in run 6 and 3 in run 7 (listed in those
  reports), none in run 8.
- **Inherited:** v1.4.2 "Frog Legs Rag" (`pdmx:QmP459Gg…`, test) has arranger Jake Schembri; 24/22 duplicate text
  ids; plain edition credits kept by ruling.
- No post-cutoff date and no post-1909 music was found in any admitted record.

## Commands

```
sha256sum build/v2/manifest.json build/v2/{train,val,test}.jsonl build/v2/calib1890/{train,val,test,text_val}.jsonl build/v2/text_val.jsonl build/v2/eval_only/reference_post1911.jsonl build/v2/works.parquet work/v2/build_run{7,8}/works.parquet
.venv/bin/python -I scripts/v2/rescoring_scan.py --out $TMPDIR/la8/rescoring_unreviewed.csv
systemd-run --user --scope -q -p CPUQuota=400% -p MemoryMax=32G nice -n 10 bash -c "python3 -I hash_scan.py … calib1890/text_train.jsonl && .venv/bin/python -I score_audit.py … && .venv/bin/python -I kern_titles.py && .venv/bin/python -I pdmx_meta.py"   # Pool(4) copies in $TMPDIR/la8
inline (single process): found_arrangements / abbreviation / found-date presence; run-7 vs run-8 admitted and base-row diff; metadata, review rows and abc of the 22 additions
```

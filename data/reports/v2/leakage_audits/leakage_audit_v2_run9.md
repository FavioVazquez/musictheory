CLEAN (under the director's 2026-11-24 rulings; disclosures below)

# Leakage re-audit: build/v2 run 9 (manifest sha256 77d81434…, code 55bcebc, reports 856f53f), 2026-11-24

Auditor: leakage-auditor agent. I only read data/build and data/src; this file is my only write in the repo.
Scratch files are in $TMPDIR/la9.

**CPU.** The parallel steps (hash_scan, score_audit, pdmx_meta, all with Pool(4)) ran in one
`systemd-run --user --scope -q -p CPUQuota=400% -p MemoryMax=32G nice -n 10` scope. The arranger-field check and
rescoring_scan ran single-process.

## Snapshot

- sha256 of build/v2/manifest.json = 77d8143455272e6e71685005f69df93ae74e80c4b1971a2c54a62ebd81d749f9.
- My hashes of 10 build files match the manifest.
- work/v2/build_run9/works.parquet equals the build's file.
- work/v2/build_run8/works.parquet equals the run-8 manifest entry.
- Changed against run 8: test, val, calib1890/val, works.parquet, scores_stats and finalize_report.
- train, calib1890 train/test, every text entry and eval_only are unchanged. calib1890/text_train is
  line-identical to run 1.

## Results

| # | Check | Result |
|---|---|---|
| a | Split integrity and base records | PASS |
| b | is_encoder_note on every v1.4.2 MusicXML arranger field | PASS |
| c | Fixes applied | PASS |
| d | Regression | PASS |

**(a) Split integrity and base records**
- Span links across splits are 0 (new-new, new-v1.4.2, v1.4.2-v1.4.2), with and without the >25 cap.
- Title-key links are 0, with kern OTL titles filled (238).
- v1.4.2 records: 16,735 of 16,736 are present, 0 changed split, and in the jsonl the only changed field is `tags`
  on op.130.
- The 1 missing is `pdmx:QmP459Gg8em3qE6QpfaoCogABdTCaPp16WSM2ZP41nUu4o` (Frog Legs Rag, formerly test). It is
  absent from all 7 files and carries reason "arrangement credit (creator arranger, v2 screen on v1.4.2 records):
  Jake Schembri".
- works.parquet base rows, run 8 vs run 9 (NaN-safe): the only changes are set/split/experiments/reason on that
  one id. So the base changes since run 4 are the 14 tag removals plus this exclusion.
- 553 split-integrity exclusions, 0 present.
- Run 8 → run 9 over all admitted records (22,368 → 22,366): removed exactly Frog Legs Rag and Hasse
  `pdmx:Qme9CviVUzPHGAq5Smh86kggKNBvR2z1v3m3k5wPV2Ez4T`, added 0, split moves 0.

**(b) is_encoder_note on every v1.4.2 MusicXML arranger field**
- I imported `scores_v2.is_encoder_note` and applied it myself. Coverage: all 932 v1.4.2 train/val/test records
  with MusicXML sources (OpenScore 691, fosfrancesco 125, brinkmann 97, PDMX 19; 0 files missing).
- I read every `<creator type="arranger">` value, HTML-unescaped.
- 573 records have a non-empty arranger field:
  - 1 non-note: Frog Legs Rag, "Jake Schembri".
  - 572 kept, all OpenScore. Every one of their 572 fields passes is_encoder_note.
- What the 572 kept fields say:
  - 82 distinct normalised forms;
  - leading words: "Transcribed by/from" 562 (plus OCR-like typos "Transcribeed", "Transcribel"),
    "Originally transcribed … then edited by" 1, "This score is a part of the OpenScore Lieder Corpus … Transcribed
    by" 1;
  - all cite an IMSLP source or the corpus.
- A broader wording check of my own found 0 matches among the 572 fields. It covered arrang/arr/adapt/realis/
  harmonis/orchestrat/instrument/simplif/version/bearb/reduc/continuo/b.c./transpos/"for piano|organ|…"/accomp/
  figured/added/ossia/reconstruct/complet/editorial/modern.

**(c) Fixes applied**
- found_arrangements.csv: 120 unique ids, 0 present, including Hasse "Marsch aus Ezio" (reason "reduction: …").
- 43 found-date records: 15 excluded, 27 main only, 1 main + calib1890 (Adoramus te, 1843); 0 violations.
- `scripts/v2/rescoring_scan.py` (run unchanged, output to $TMPDIR): "admitted new PDMX 3575; title matches without
  a review row: 0".

**(d) Regression**
- Score files match the manifest; text identical.
- reference_post1911: 578 = 176 + 402, 0 overlap by id, dedup_hash, body or near-duplicate.
- calib1890 drops: 0 of 128.
- OMR: 9 admitted.
- proto_blues: 0 (11 blues titles, all in eval_only).
- Dates: 0 main1909 records after 1909 and 0 calib1890 records after 1890.
- calib1890 equals the main records tagged calib1890.
- Cross-split duplicates are 0 by all five measures.
- New per split: 5,275 / 245 / 287.

## Disclosed limitations (not failures under the rulings)

- **Held-out set change:** Frog Legs Rag was a rag-category test comparator, so test.jsonl has one rag fewer.
  Together with the 6 earlier moves since the run-4 freeze, the eval lane should note it.
- **Rulings carried forward unchanged:** completeness is the fixed rescoring_scan pattern; unsure re-scorings and
  single-part extracts are kept by ruling; plain edition and encoding credits are kept.
- **Inherited:** 24/22 duplicate text ids.
- No post-cutoff date and no post-1909 music was found in any admitted record.

## Commands

```
sha256sum build/v2/manifest.json build/v2/{train,val,test}.jsonl build/v2/calib1890/{train,val,test,text_val}.jsonl build/v2/text_val.jsonl build/v2/eval_only/reference_post1911.jsonl build/v2/works.parquet work/v2/build_run{8,9}/works.parquet
systemd-run --user --scope -q -p CPUQuota=400% -p MemoryMax=32G nice -n 10 bash -c "… hash_scan.py … && score_audit.py … && kern_titles.py && pdmx_meta.py"   # Pool(4) copies in $TMPDIR/la9
.venv/bin/python -I scripts/v2/rescoring_scan.py --out $TMPDIR/la9/rescoring_unreviewed.csv
inline (single process): scores_v2.is_encoder_note over all <creator type="arranger"> values of the 932 v1.4.2 MusicXML records -> $TMPDIR/la9/arr.json; found_arrangements / found-date presence; run-8 vs run-9 admitted and base-row diffs
```

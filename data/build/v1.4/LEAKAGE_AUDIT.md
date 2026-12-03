CLEAN WITH NOTES

# Leakage audit: build/v1.4 (from v1.1, code 330cb24), 2026-11-21

Auditor: leakage-auditor agent. Read-only (this file is the only write).

**What was read in full:**
- both text_val files;
- all score files;
- the audit logs;
- the coordinator's v1.4 scan shards (all done: text_train 90/90, calib1890/text_train 61/61, both val files 1/1).

**What was sampled or grepped:**
- **text_train files:** stratified random-offset samples (500 records per source block, blocks located by bisection on the source field).
- **Targeted greps:** single-threaded and niced, restricted to source blocks (main ia+loc 10.9 GB, main hmd block, ia block).

**What was not run:** no whole-file pass and no multi-core job.

## Verdict

**main1909: no post-cutoff leakage found.**
- Full pass over text_val: 0 Arabic or Roman years after 1909.
- 2,000-record stratified sample of text_train: 0 such years.
- The whole main ia+loc block: 0 stamp-like dates from 1910 on, 0 "Copyright 19xx" from 1910 on, 0 parenthesized years from 1910 on, and Roman numerals only up to MCMIX.
- No modern tokens.

**calib1890: one narrow residual.**
- LoC receipt stamps dated 1901-1908, with the month or day garbled by OCR, survive in about 0.8% of sampled LoC records. Examples: `loc:02019015` (1880) "OQT 23 1901", `loc:09003000` (1810) "JUN IS 1908", `loc:05003401` (1863) "NOV SI 1904", `loc:05032990` (1845) "… 1904"; in text_val, `loc:04016560` (1890) "THE END 4 25 1904".
- These are library accession dates, not post-1890 knowledge, but under the build's own rule (filter_patch.py:138, "stamps after the experiment cutoff still count") those records should have left calib1890. `LOC_STAMP` needs a clean month token, so the OCR variants slip through.

**Everything else checks out:** (d) the loader refuses the eval_only file, (e) the score files are identical to v1.3.1, and (f) no id is in both text_train and text_val. The year check and the library-slip stripper over-remove, which loses data but does not leak.

## (a) Residual date leakage

My independent detector looks for:
- Arabic years in any non-quantity context, split into date-context, parenthesized, imprint-like, range and bare forms (this covers the forms `DATE_YEAR` cannot see);
- Roman numerals with value 1400-2029 and at least 4 characters;
- worded years in any context.

| File | Coverage | Post-cutoff hits | Judgement |
|---|---|---|---|
| text_val.jsonl (main) | all 4,217 records | Arabic 0, Roman 0; worded 2 ("nineteen hundred and fifty hogs", loc:04022394; "nineteen hundred and sixty three men", blbooks:001595516) | Quantities. Clean |
| text_train.jsonl (main) | 2,000 records, 500 per source (ia, loc, blbooks, hmd) | Arabic 0, Roman 0; worded 4, all quantities ("nineteen hundred and eleven miles", loc:02029031) | Clean |
| text_train.jsonl main ia+loc block (bytes 0-10,949,210,679), grep | whole block | 0 `MON DD 19[1-9]x` stamps, 0 `Copyright 19[1-9]x`, 0 `(19[1-9]x)`; MCM numerals 168, all MCM-MCMIX | Clean |
| calib1890/text_val.jsonl | all 3,585 records | ~14 HMD hits: bond maturities ("1864 to 1892"), OCR ("Established 1892" in an 1877 paper, hmd:train-00000:19:814), one LoC stamp (loc:04016560 "4 25 1904") | 1 residual stamp |
| calib1890/text_train.jsonl | 1,999 records, 500 per source | LoC: 4 receipt stamps with garbled months (above). ia: "LATROBB, 1899" (ia:cihm_37390, 1864), "Wien, 1895." (ia:historyofmusicin02ritt, 1874; Nohl's Beethoven letters were published in Vienna in 1865, so probably OCR). The rest is quantities or OCR | Residual LoC stamps ≈0.8% of LoC docs |

**Strong terms** (scan match_docs, checked in context):
- "world war" (main loc 26, blbooks 27): "old-world warriors/warblers", "world warming", "Woman of the World warps" (e.g. blbooks:000046705).
- "wireless telephone" (loc 23): a 1909 book (loc:09031955), period-correct.
- "television" (hmd 1): OCR garbage ("reditre the televisions all yowls").
- "twelve-tone" (ia 1): "twelve-toned scale", i.e. the chromatic scale.
- 0 hits for jazz, Gershwin, Stravinsky, dixieland, League of Nations, Bolshevik.

## (b) Precision and recall of date_checks.jsonl and modern_gate.jsonl

**Recall.** The tests in (a) found no main1909 miss. In calib1890 the misses are the OCR-garbled LoC stamps above.

**Precision of year_after_cutoff first hits (date_checks.jsonl):** the check over-drops heavily. No leak, but data is lost.

- **Worded rule, bug.** In main1909, 344 of 362 worded first hits are 18xx misread as 19xx; in calib1890 it is 301 of 328.
  - Cause: `_worded_value` (filter_patch.py:100-105) tests `"eight hundred" in century`, which fails when the matched text has a line break or double space ("one thousand eight\n hundred and nineteen"), so the century defaults to 1900.
  - Examples: loc:01006876 (Adams-Onís treaty, "one thousand eight hundred and nineteen", logged as 1919); hmd:train-00015:2:2542 ("…eight hundred and forty-six", logged as 1946).
  - Most of the 359 "in-text year after 1909 (worded)" drops in main1909 (patch_report.json doc_drops) are therefore false positives.
- **Roman rule.** In main1909, 223 of 228 first hits are values of 2000 or more (MMI=2001 ×176), i.e. OCR fragments such as "C0MMI5SI0NS", "MMI.AND RAILWAY", "MMIX RANDOLPH" (loc:03023490). Most of the 224 roman drops are false positives.
- **date_context.** 95.8% (main) and 92.6% (calib) of hits are HMD, and 1,624 main hits are "years" of 1950 or later, mostly OCR of 18xx ("Dudley, 19 Jan., 1950" in an HMD Holloway's advertisement). About 44 main and 58 calib hits are money ("1931. 18s."). Non-HMD main hits (204) include true forward references (loc:04033113 "Passion Play of 1910"; loc:09035407 "fiscal year ending June 30, 1910"), LoC stamps from 1910 on that v1.1 had accepted (loc:06011889 "FEB 14 1949"), and OCR. Dropping all of them is conservative.

**Precision of modern_gate.jsonl:**

| Action | Count | Judgement |
|---|---|---|
| removed_line_canary_alignment | 4 | Correct. ia:artofsinging00shakuoft ("Copyright, MCMX.") and ia:harmonicanalysis00cutt ("Renewed MCMXXX") are also dropped as whole records (doc_actions `drop`, roman). loc:03016767 "Gutenberg or Coster" and hmd "MM. LA FITTE" are period text lines (minor loss). |
| removed_wrapper: google_books_preamble | 187 | Correct ("to make the world's books discoverable online…") |
| removed_wrapper: digitized_by_footer | 58 | Correct ("Digitized by Google") |
| removed_wrapper: library_slip | 3,838 | Mostly genuine HMD news text (e.g. hmd:train-00011:5:1144 "BANK RETURNS…", hmd:train-00025:7:94 "FRANKFORT, MAY 3…"). This is the known over-removal, fixed at 048f7ca for the next build. 0 empty-text records in either text_val. |
| removed_line / removed_sentence | 43,189 | Tokens are mostly 20xx/19xx numbers, "online", "ascii". Many removed lines are quantities or money ("2000 tons", "2001. less" = £200), so some period text is lost, and nothing leaks. |
| kept_whitelist | 15,538 | Period senses of scanned/scanning/Gutenberg/transcriber/computer; the sampled cases are prose |

## (c) Modern tokens

Full val passes, train samples and the v1.4 scan (pattern families plus match_docs) show 0 genuine email or URL
strings, ZIP codes, phone numbers, scanner notes, transcriber notes or digitization wrappers.
- My hits are prose: "scanned for a moment" (loc:02010109), "renewal", "recharge a gun", "Cranberry Township"
  as a place (loc:rc01002173).
- The scan's stamps (74), pg_notes (29) and series_ads (83) hits in text_train are OCR "trealment",
  "housekeeper proceeded", "gnu-boats" and period errata notes (e.g. loc:07031388 "Some typographical errors have
  been corrected in this edition", preface to a second edition).
- One OCR'd LoC "Deacidified using the Boof<keeper proces" fragment remains in loc:02014927 (calib1890).

## (d) eval_only/reference_post1911.jsonl

- **Loader:** work/loader/corpus.py `check_training_path` raises LeakageError on the file ("it lives under an
  eval_only/ directory"); training files are accepted.
- **Overlap:** 0 references share an id, ABC body or notes body with train/val/test; 0 references share ≥50% of
  24-note windows with train.
- **Reference properties:** years 1912-1935, no experiments marked.
- **Byte identity:** the file is byte-identical to v1.3.1 (sha256 14ae536b…).

## (e) Score files vs v1.3.1

sha256 is identical for train.jsonl (bdb3640e…), val.jsonl (79c0c6f1…), test.jsonl (7d673bc6…),
eval_only/reference_post1911.jsonl, and calib1890/{train,val,test}.jsonl. This matches
patch_report.json `scores_identical_to` = v1.3.1, all True.

Score checks on these files:
- Availability year ≤1909 everywhere; 0 undated.
- calib1890: 11,803 records, 0 violations.
- ABC whitelist holds.
- Window overlap: val and test 0.
- Loader min/max rule (corpus.py:166): 0 records affected.

## (f) Ids across text_train and text_val

The split is the deterministic hash in `build_text.assemble` (sha1("split\0"+id) < 0.005 → val). Results:
- All 4,217 main and 3,585 calib text_val ids hash to val.
- All 3,999 sampled text_train ids hash to train.
- The scan reports val_dup 0 in both experiments.

An id cannot appear in both files.

## Notes (ranked)

| # | Sev | Note | Evidence | Fix |
|---|---|---|---|---|
| 1 | LOW-MED (calib1890) | LoC receipt stamps 1901-1908 with OCR-garbled month or day remain in calib1890 (≈0.8% of LoC docs in the sample) | loc:02019015, loc:09003000, loc:05003401, loc:05032990 (calib text_train); loc:04016560 (calib text_val) | Relax `LOC_STAMP` to `[A-Z0-9]{3,4}\.?\s*[\dIlSO]{1,2},?\s*1[89]\d\d` near "LIBRARY OF CONGRESS"/"END"/"FINIS", or treat any isolated `\b(189[1-9]\|190\d)\b` on a short line at the end of a LoC book as a stamp |
| 2 | MED (data loss) | Worded-year whitespace bug (filter_patch.py:100-105) causes ~95% false positives; most of the 359 worded drops are wrong | date_checks.jsonl, e.g. loc:01006876 | Normalize whitespace in `century` before testing |
| 3 | MED (data loss) | Roman rule treats "MMI…" OCR fragments as 2001+ (223/228 main first hits) | e.g. loc:03023490 "MMIX RANDOLPH" | Ignore Roman values ≥ 2000, or require an imprint/copyright context for M-prefixed values |
| 4 | MED (data loss, known) | library_slip wrapper removes genuine HMD text (3,838 entries) | modern_gate.jsonl | Fixed at 048f7ca for the next build |
| 5 | LOW | Loader guard uses min(year, first_pub_year) | work/loader/corpus.py:166 | max(...) (model lane); 0 records affected |

## Not checked

- **`work/audit/v1.4/canary_report.json`:** not present when this audit was written. The model lane's 0-hit
  result is reported, not verified here.
- **Full-population counts for calib1890 text_train:** sample-based only (the heavy-jobs rule). The calib LoC block
  (4.6 GB) was not grepped.
- **Misdating with no textual marker:** undetectable.

## Commands (read-only)

```
sha256sum build/v1.4/{train,val,test}.jsonl build/v1.3.1/{...}; manifest.json / patch_report.json
python3 -I det.py + drive.py full build/v1.4/text_val.jsonl 1909 ; drive.py full calib1890/text_val.jsonl 1890
python3 -I drive.py sample build/v1.4/text_train.jsonl 1909 500 ; drive.py sample calib1890/text_train.jsonl 1890 500
head -c 10949210679 text_train.jsonl | nice -n 15 grep -o -E "<stamp|MCM|copyright|(19xx) patterns>"
head -c 336152916 text_train.jsonl | nice grep "twelve-tone" ; tail -c +17936418301 text_train.jsonl | nice grep "television"
python3 -I (date_checks.jsonl, modern_gate.jsonl, doc_actions.jsonl: per-kind/rule samples and FP heuristics)
python3 -I (work/audit/v1.4/*/NNNN.json scan shards, aggregated read-only)
python3 -I (work/loader/corpus.py check_training_path on eval_only, text and score files)
python3 -I (sha1 split-hash check of all text_val ids and sampled text_train ids)
python3 -I scores_v14.py   # dates, calib, reference overlap, ABC whitelist, window overlap, diff vs v1.3.1
```

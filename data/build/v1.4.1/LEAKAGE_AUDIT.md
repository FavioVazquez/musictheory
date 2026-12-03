CLEAN WITH NOTES

# Leakage audit: build/v1.4.1 (calib1890-only drop patch of v1.4; code 6585e56), 2026-11-21

Auditor: leakage-auditor agent. Read-only (this file is the only write). Passes over calib1890 text were
single-threaded, at nice 10, with LC_ALL=C:
- one full pass over v1.4's calib1890/text_train (patch proof plus stamp grep);
- one pass over the ia+loc+blbooks blocks of v1.4.1's calib1890/text_train;
- two C-grep passes plus one id-lookup pass over the calib1890 LoC block only (bytes 145,534,959-4,678,884,319).

No multi-core job was run.

## Verdict

- **main1909:** unchanged from v1.4 and still clean (byte-identical to v1.4; see the v1.4 audit).
- **Patch mechanics:** correct.
- **calib1890:** the patch removed the 92 listed records and nothing else, but it is **not complete**. Three
  independent probes found **14 more calib1890 LoC records** carrying a post-1890 date that the year check and the
  1,500-character tail selection both missed:
  - 11 are OCR-garbled or suffixed LoC receipt stamps dated 1892-1907;
  - 3 contain probable post-1890 content or editions, one of them confirmed: `loc:02018692`, dated 1890, an address
    "delivered on Columbus Day, October 21st, 1892".

This is about 0.1% of calib1890 LoC records (14 of 12,967) and about 0.002% of calib1890 text records. None of it is
musical, and none concerns ragtime or cakewalk, so the verdict stays CLEAN WITH NOTES. The 14 ids should still leave
calib1890 in the next patch.

## (1) The 92 records are gone and nothing else in calib1890 changed

- **Patch list:** `data/patches/v1.4.1_calib1890_loc_stamps.jsonl` has 92 records (91 in calib1890/text_train,
  1 in calib1890/text_val; all LoC; 60 dated_library_mark, 32 garbled_receipt_stamp). doc_actions.jsonl has 92
  `remove_from_experiment` (calib1890) entries whose ids equal the list.
- **text_train proof:** streaming v1.4's calib1890/text_train.jsonl and dropping exactly the 91 listed ids gives
  sha256 `137392eed5b1379d…` over the 730,945 remaining lines. That equals v1.4.1's manifest hash for
  calib1890/text_train.jsonl. All 91 ids were found in the base.
- **text_val proof:** the same for calib1890/text_val.jsonl, dropping `loc:04016560`: sha256 `cfbb575804aead46…`,
  3,584 lines. This equals the manifest hash and a direct sha256 of the v1.4.1 file.
- **Conclusion:** the v1.4.1 calib text files are v1.4 minus exactly the 92 ids, with order and bytes otherwise
  unchanged. This agrees with work/audit/v1.4.1_patch_verify.json (removed_equals_list true, new_lines_not_in_base 0).

## (2) main1909 and score files are identical to v1.4

- **Small files, direct sha256:** train.jsonl, val.jsonl, test.jsonl, eval_only/reference_post1911.jsonl,
  calib1890/{train,val,test}.jsonl, works.parquet, text_docs.parquet, scores_stats.json are identical to v1.4.
- **Big main text files, manifest hashes:** text_train.jsonl (42de94e40784…) and text_val.jsonl (ec93a4e9dfcf…)
  are equal in both manifests. They are copies with new inodes; release verify reported 21/21 OK. I did not re-hash
  the 24 GB file.
- **Logs:** date_checks.jsonl, modern_gate.jsonl, removed_spans.jsonl are identical to v1.4.
- **Expected differences:** doc_actions.jsonl, both calib text files, text_stats.json, patch_report.json,
  finalize_report.json, manifest.json, DATA_REPORT.md. That is 8 files, as stated.
- **Experiments field:** as the coordinator noted, the 92 records still list calib1890 in `experiments` inside the
  main1909 files, because finalize was not re-run. calib1890 training reads calib1890/, so this does not leak, but
  the loader's experiment check would accept these records if someone built calib1890 from the main files.

## (3) Remaining 1891-1909 LoC binding and receipt stamps in calib1890

**Probes:**

| Probe | Scope | Result |
|---|---|---|
| A. Full pass over the 730,945 kept records: Bindery/binding mark with year; month-token stamp (incl. garbled 0CT/OQT/J[UV]N/N0V/APK/MAK…); LoC receipt phrase with year; any 1891-1909 year in the last 1,500 and 1,500-5,000 bytes | all sources | Bindery 0, receipt phrase 0, month stamps 2 (both HMD OCR: hmd:train-00007:15:192 "MAY IS, 1905" lottery advert, hmd:train-00025:18:2465 "JUNE SO, 1899"). Tail-year counts in short records are dominated by the literal "main1909" in the JSON metadata (artefact). |
| B. Text-only stamp pattern `TOKEN day year`, ia+loc+blbooks | 31,443 records | 2 LoC stamps (below), 1 blbooks number table (blbooks:001503500, false positive); calib text_val: 0 |
| C. 1891-1909 year on a short isolated line, LoC block | 12,967 records | 30 records, 11 of them stamps or probable content (below); the rest are tables, page numbers, future terms of office, bond maturities and OCR |
| D. Year followed by the LoC "D. of D./D. of O." stamp suffix, LoC block | 12,967 records | 4 stamps, 2 dated 1891-1909 (below) |

**Records found:**

| id (calib1890/text_train) | record year | evidence | kind | chars from end |
|---|---|---|---|---|
| loc:ca09005775 | 1888 | "IAN 19 1905" | garbled receipt stamp (JAN) | 3,423 (outside the 1,500 window) |
| loc:06033048 | 1890 | "{ FLB 27 1899 } … NEW YORK : HURST" on the title page | garbled copyright-receipt stamp (FEB); edition probably 1899 | 258,221 (front) |
| loc:06028364 | n/a | "SEP f? 1892" | garbled stamp | n/a |
| loc:08007638 | 1870 | "AOG 28 1907" | garbled stamp (AUG) | 43,330 |
| loc:07030341 | n/a | "15 Ap 1907" | stamp | n/a |
| loc:05001313 | n/a | "WOV 10 1904" | garbled stamp (NOV) | n/a |
| loc:gs06000947 | n/a | "5 Je1907" | stamp | n/a |
| loc:07029682 | n/a | "JUN IS 1907" | garbled stamp (day OCR) | n/a |
| loc:07034359 | n/a | "IKAY 29 1907" | garbled stamp (MAY) | n/a |
| loc:06037773 | 1866 | "1866. / SEP 23 1904 / D.ofD," | clean stamp, missed (see note 2) | 257,366 (front) |
| loc:ca09004005 | 1857 | "3 OCT 1905 / D.ofO," | stamp, missed (see note 2) | 15,860 |
| **loc:02018692** | **1890** | "AN ADDRESS DELIVERED ON COLUMBUS DAY, OCTOBER 2 1 St, 1892, IN THE FIRST BAPTIST CHURCH, PHILADELPHIA" | **post-1890 document** (OCR "2 1 St" defeats DATE_YEAR) | 32,625 (title page) |
| loc:01011524 | 1856 | valuation table "1880 … 1885 … 1890 … 1895, 85…" in "History of Natick" | probable later edition (≥1895) | 185,139 |
| loc:06030654 | 1885 | C. W. Bardeen "READING CLUB EDITION … '' -M 1895 I?" on the title page | probable 1895 edition | 479,077 (front) |

"n/a" means the record was identified by probe C, which kept no record year or position.

The probes overlap but are not exhaustive. Stamps with no month token and no isolated line, and post-1890 content
without a date, can still exist. This should be read as a lower bound.

## (4) DATA_REPORT.md "Known limitations"

The section matches the v1.4 audit:
- the worded-year line-break bug, with 344 of 362 false (my number);
- Roman 'MMI' OCR, with 223 of 228 false (my number);
- library-slip over-strip and empty records;
- near-empty records;
- the 'Boof<keeper proces' fragment in loc:02014927.

Not listed:
- the HMD date_context over-drops (96% of first hits are HMD OCR; data loss);
- the loader min/max guard (model-lane code; 0 records affected);
- the two new gaps from this audit, notes 1-2 below.

## Notes (ranked)

| # | Sev | Note | Evidence | Fix |
|---|---|---|---|---|
| 1 | LOW-MED (calib1890) | 14 more LoC records with post-1890 stamps or content remain in calib1890, 1 of them a confirmed 1892 document | table in (3) | Drop the 14 ids from calib1890 (and from `experiments`) in the next patch. Select stamps anywhere in the record, not only in the last 1,500 chars. |
| 2 | LOW-MED (rule gap) | `_QUANTITY_AFTER` (filter_patch.py:63-69) reads the LoC stamp suffix "D.ofD"/"D.ofO" as pence "d.", so a cleanly dated stamp is skipped as money. `LOC_STAMP` (filter_patch.py:138) needs a clean month token. | loc:06037773, loc:ca09004005 | Exclude `D\.?\s*of\s*[DO]` from the "d." quantity rule; OCR-tolerant month tokens (IAN, FLB, AOG, WOV, IKAY, JUN IS); allow day-first "3 OCT 1905" |
| 3 | LOW | OCR'd day "2 1 St" defeats DATE_YEAR's month rule | loc:02018692 | Allow `\d\s?\d\s?(?:st\|nd\|rd\|th\|St)` between month and year |
| 4 | LOW (bookkeeping) | The 92 removed records still list calib1890 in `experiments` in the main files | finalize not re-run | Re-run finalize or edit `experiments` in the next build |

## Commands (read-only)

```
python3 -I (compare build/v1.4/manifest.json vs build/v1.4.1/manifest.json); sha256sum of small files in both builds
LC_ALL=C nice -n 10 python3 -I pass.py build/v1.4/calib1890/text_train.jsonl patches/v1.4.1_calib1890_loc_stamps.jsonl ...   # drop 91 ids, sha256 + stamp grep
LC_ALL=C nice -n 10 python3 -I pass.py build/v1.4/calib1890/text_val.jsonl ...                                              # drop 1 id, sha256
LC_ALL=C nice -n 10 python3 -I pass2.py build/v1.4.1/calib1890/text_train.jsonl ; pass2.py .../text_val.jsonl                  # text-only stamp/bind/receipt
tail -c +S calib1890/text_train.jsonl | head -c L | LC_ALL=C nice -n 10 grep -o -E '"id": "loc:[^"]+"|\\n<short line with 189x/190x>\\n'
tail -c +S ... | LC_ALL=C nice -n 10 grep -o -E '"id": "loc:[^"]+"|.{0,30}(1[89]\d\d)[^0-9]{0,6}\\n D.? ?of ?[DO]'
LC_ALL=C nice -n 10 python3 -I (single LoC-block pass printing contexts for the candidate ids)
awk '/Known limitations/' build/v1.4.1/DATA_REPORT.md; python3 -I (doc_actions remove_from_experiment vs patch list)
```

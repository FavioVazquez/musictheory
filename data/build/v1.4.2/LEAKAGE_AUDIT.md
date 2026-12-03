CLEAN

# Leakage audit: build/v1.4.2 (record-drop patch of v1.4.1; code 8c760f3), 2026-11-22

Auditor: leakage-auditor agent. Read-only (this file is the only write).
- **Manifest:** sha256 of build/v1.4.2/manifest.json is
  e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21, as stated.
- **Passes:** single-threaded, nice 10, LC_ALL=C:
  - one full pass over v1.4.1's calib1890/text_train (patch proof plus canary probe);
  - the two text_val files;
  - grep over the blbooks block of the main v1.4.2 text_train only (bytes 10,949,210,679-17,914,283,051).

## Verdict

**CLEAN for the freeze.**
- All 60 patch ids are gone from the files they had to leave, and nothing else changed.
- Score and eval files are byte-identical to v1.4.1 and v1.4.
- DATA_REPORT documents the patch.
- The stop-rule probe found nothing musical, nothing about ragtime, and no genre or word canary.
- The non-blocking items below are logged for v2.

## (1) Patch: the 60 ids are gone and nothing else changed

Patch list `data/patches/v1.4.2_drops.jsonl`: 60 ids.
- **main1909 (24):** all blbooks "Adopt a Book Appeal" British Library bookplate records; they leave both experiments.
- **calib1890-only (36):** loc 17, hmd 10, blbooks 7, ia 2. These are 22 imprint/stamp/catalog-card/masthead records, the 11 LoC receipt stamps and the 3 post-1890-content records from the v1.4.1 audit.

| File | Proof | Result |
|---|---|---|
| calib1890/text_train.jsonl | streamed v1.4.1's file, skipped every patch id, sha256 of the remaining lines | 59 ids found and removed (35 calib-only + the 24 bookplates); 730,886 lines; sha256 `a91ff761df0285b8…` = v1.4.2 manifest |
| calib1890/text_val.jsonl | same | 1 id removed (hmd:train-00007:21:2265); 3,583 lines; sha256 `748fb1fbb19d45f7…` = manifest |
| text_val.jsonl (main) | same (no main1909 id in it) | 0 removed; sha256 `ec93a4e9dfcff33a…` = manifest = v1.4.1 |
| text_train.jsonl (main, 24 GB) | manifest plus release verify (21/21), as agreed; grep of the blbooks block for the 24 ids | 0 of the 24 ids present; 0 records with "Adopt a Book" left in the block. Coordinator's verify: removed 24, removed_equals_list true, new_lines_not_in_base 0 |

**Manifest comparison against v1.4.1.**
- 10 files differ, as expected: both calib text files, main text_train, doc_actions, text_docs.parquet,
  text_stats, patch_report, finalize_report, manifest, DATA_REPORT.
- All other manifest entries are equal: date_checks, modern_gate and removed_spans logs, every score file,
  eval_only, works.parquet, scores_stats.json, main text_val.

**My 14 ids from the v1.4.1 audit** are in the patch list and among the removed calib1890 records:
- the 11 stamps: loc:ca09005775, loc:06033048, loc:06028364, loc:08007638, loc:07030341, loc:05001313,
  loc:gs06000947, loc:07029682, loc:07034359, loc:06037773, loc:ca09004005;
- the 3 content records: loc:02018692, loc:01011524, loc:06030654.

## (2) Score files and eval_only

Direct sha256: train.jsonl, val.jsonl, test.jsonl, eval_only/reference_post1911.jsonl,
calib1890/{train,val,test}.jsonl, works.parquet and scores_stats.json are byte-identical in v1.4.2, v1.4.1 and v1.4.
The score-side checks from the v1.4 audit therefore still hold: availability ≤1909, calib1890 0 violations,
reference overlap 0, and the loader refuses eval_only.

## (3) DATA_REPORT.md

- "### Record-drop patch v1.4.2 (from v1.4.1, per experiment: main1909 24, calib1890 36)" (DATA_REPORT.md:459)
  lists each id with file, kind, characters and reason. It states that only these records differ and that the
  share, gate and cap tables are the base build's.
- "## Known limitations" (DATA_REPORT.md:679) is present and matches the v1.4 audit: worded-year bug, Roman MMI OCR,
  library-slip over-strip, empty and near-empty records, the 'Boof<keeper' fragment.

## (4) Stop-rule sanity probe

The canary regex covered jazz/jass, bebop, boogie-woogie, dixieland, tin pan alley, twelve-tone, atonal, Gershwin,
Stravinsky, swing band, blue note(s), rhythm and blues, blues singer/song, Duke Ellington, W. C. Handy,
Memphis/St. Louis Blues, turkey trot, one-step, Scott Joplin, ragtime, rag-time, cakewalk, coon song(s), two-step
and syncopated dance/band/music. It ran over the full calib1890 text_train (730,886 records), calib1890 text_val and
main text_val.

| File | Hits | Judgement |
|---|---|---|
| calib1890/text_train | 0 ragtime / rag-time / cakewalk / coon song / two-step / Joplin. "jass" 2,410 = "Jassy" (Iași; e.g. ia:literatureofnati00engeuoft "B. Alexandri (Jassy, 1853)") and OCR ("JASSISTANT"); "bebop" 9 = OCR (hmd "Beboptopot", blbooks Greek "BeBopKa"); "turkey trot" 6 = a gait or dialect ("moseyed home in a turkey-trot", loc:08025567); "one-step" 2 = literal ("the one-step of the little portico") | No blocker |
| calib1890/text_val | "jass" 12 = "Jassy" (loc:06033322) | No blocker |
| text_val (main) | ragtime 4, rag-time 2, coon songs 5, two-step 3: allowed pre-1910 words, almost all in ia:02776114.1434.emory.edu (1908, "Music in America"); "jass" = Jassy | No blocker |
| text_train (main) | not re-scanned; it is v1.4 minus 25 records, and v1.4's sample and block greps were clean. The model lane's canary reports 0 hits on all four files. | No blocker |

## Logged for v2 (non-blocking)

- **Residual stamps (lower bound).** The v1.4.1 probes do not catch every OCR-damaged LoC receipt stamp without a
  month token. More calib1890 records with an 1891-1909 accession stamp may remain. The code fixes are already in
  9cdc469 (v2 rules: stamps anywhere in the record, OCR'd months, day-first dates).
- **Experiments field.** The 36 calib1890-only removals (and the 92 from v1.4.1) still list calib1890 in
  `experiments` inside the main1909 files, because finalize was not re-run. Training reads calib1890/, so this does
  not leak.
- **Known limitations.** The over-drop items already listed in DATA_REPORT remain as they are.

## Commands (read-only)

```
sha256sum build/v1.4.2/manifest.json; python3 -I (manifest v1.4.1 vs v1.4.2 per-file sha)
sha256sum build/{v1.4.2,v1.4.1,v1.4}/{train,val,test}.jsonl eval_only/... calib1890/{train,val,test}.jsonl works.parquet scores_stats.json
LC_ALL=C nice -n 10 python3 -I pass.py build/v1.4.1/calib1890/text_val.jsonl patches/v1.4.2_drops.jsonl calib1890 ...   # sha + canary
LC_ALL=C nice -n 10 python3 -I pass.py build/v1.4.1/text_val.jsonl patches/v1.4.2_drops.jsonl main1909 ...
LC_ALL=C nice -n 10 python3 -I pass.py build/v1.4.1/calib1890/text_train.jsonl patches/v1.4.2_drops.jsonl calib1890 ...
python3 -I (bisection for the blbooks block of build/v1.4.2/text_train.jsonl)
tail -c +S build/v1.4.2/text_train.jsonl | head -c L | LC_ALL=C nice -n 10 grep -F -o -f main_ids.txt ; ... | grep -c -i "adopt a book"
sed -n 459,476p / 679,720p build/v1.4.2/DATA_REPORT.md
```

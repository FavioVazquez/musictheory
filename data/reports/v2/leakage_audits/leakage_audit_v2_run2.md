NOT CLEAN (narrow: 3 records of 2 works first available after 1909, plus 5 credited arrangements; everything else passes)

# Leakage re-audit: build/v2 run 2 (manifest sha256 9101cfeb…, code 31d9985, fixes 61f680a), 2026-11-24

Auditor: leakage-auditor agent. I only read data/build and data/src; this file is my only write in the repo.
Scratch files are in $TMPDIR/la3. The run-1 report is in leakage_audit_v2.md (unchanged).

## Snapshot

- sha256 of build/v2/manifest.json = 9101cfeb1eac6b34203825794b65f2489d75235f449763cc68a9c93eb8977d0a, as stated.
- I recomputed 10 files and all match the manifest: train/val/test, the calib1890 train/val/test,
  eval_only/reference_post1911.jsonl, works.parquet, text_val and calib1890/text_val.
- Compared with run 1 (work/v2/build_run1/manifest.json, fd05347a…), only the score files, works.parquet,
  scores_stats and finalize_report differ.
  - Every text file and eval_only file has the same hash in both manifests.
  - calib1890/text_train.jsonl was rewritten (mtime 17:03), so I re-hashed it line by line. All 730,822 lines and
    their `experiments` values are identical to run 1.

## Results

| # | Check | Result | Numbers |
|---|---|---|---|
| 1 | Split integrity | PASS | (details below) |
| 2 | B1 credit screen | PASS for the 79 ids and for every `<creator>` arranger. FAIL on 5 credit wordings the screen still misses | (details below) |
| 3 | B2/Q4 found dates | PASS for the 14 listed ids. FAIL on the work level: 3 other copies of 2 found-late works are admitted | (details below) |
| 4 | Regression spot check | PASS | (details below) |

**1. Split integrity**
- 0 cross-split span links, both with the >25 formulaic cap and without it: new-new 0, new-v1.4.2 0, v1.4.2-v1.4.2 0.
- 0 cross-split title-key links (new-new 0, new-v1.4.2 0), recomputed with kern `!!!OTL*` titles filled in
  (238 filled).
- The 31 Lassus groups from run 1 are all single-split now. In works.parquet 76 Lassus title groups are admitted
  and 0 of them span splits; e.g. "in te domine speravi" has 12 train and 14 excluded.
- 0 admitted new works lack a title in works.parquet, and 0 groups span splits.
- v1.4.2: 16,736/16,736 records are present with the same split and the same content.
- 558 split-integrity exclusions, 0 present anywhere. 0 of the 6,288 excluded new works appear in any file.

**2. B1 credit screen**
- 0 of the 79 run-1 ids appear in any file.
- 0 admitted new PDMX files (3,707) have a non-empty `<creator type="arranger">`.
- 0 `<rights>` copyright notices are after 1909.
- 0 admitted works share a dedup_hash with any removed record.
- Still missed: 5 credit wordings (see R2).

**3. B2/Q4 found dates**
- The 8 found-after-1909 ids are absent everywhere.
- Gnossiennes 1-3 are 1893 and Gymnopédie 2 is 1895, all main1909 only.
- Hark the Herald (1856) and Adoramus te (1843) have only their year moved and are still main1909 + calib1890,
  which is consistent.
- 0 main1909 records are after 1909 and 0 calib1890 records are after 1890, both by the records' own years.
- Not passed: 3 other admitted copies of 2 of the found-late works (see R1).

**4. Regression spot check against run 1**
- Duplicates: 0 by dedup_hash, exact abc, abc body, whitespace-free body or near-duplicate.
- reference_post1911: 578 = 176 + 402 (Densmore 244, Creighton 151, Scriabin 7); 0 ids, dedup_hashes, abc bodies
  or near-duplicates overlap.
- calib1890 drops: 0 of 128 (the calib text is line-identical to run 1).
- OMR: 9 admitted, the same 9 hand-check passes.
- proto_blues: 0. All 11 blues titles are in reference_post1911.
- calib1890 equals the main records tagged calib1890 (0 differences).
- New per split: 5,391 train / 253 val / 294 test. The log says 5,396/253/289; the gap is the top-up moving 5
  works to test, as in run 1.
- Mutopia −3 (Enfantillages); Lassus counts are unchanged in total, only the splits changed.

## Remaining findings

| Sev | What | Where | Evidence | Fix |
|---|---|---|---|---|
| high | **R1a.** Paganini *Centone di sonate* (MS 112, earliest edition 1955 per reports/v2/factcheck_dates.md:20) is still admitted through two other PDMX copies. Both are **new in run 2**: in run 1 they were not admitted, and they took the place of the excluded flute-and-guitar copies | `pdmx:QmQJfjsSV4ztMu4pvuUPWsUqKWwQDZrM3Gi7Apofmqmd93` "Centone di Sonate (Sonata III: Larghetto Cantabile) for Flute & Piano" (train.jsonl:12930, calib1890/train.jsonl:8833); `pdmx:QmRWGVRzKmkqipzHGXBRApswWcL21hwK1RBKtjZcAKsag7` "(Sonata IV: Adagio Cantabile) for Flute & Piano" (train.jsonl:13182, calib1890/train.jsonl:9072) | year 1840 = death upper bound; found_dates.csv lists only QmNpjkbB…/QmNgjMAo… (1955) | Apply found dates per work, not per id: match title/work key (and dedup cluster) and exclude every copy. Also apply them before near-duplicate selection, so an excluded keeper cannot promote its duplicates |
| high | **R1b.** Charpentier *Te Deum* H.146 (first edition 1950s per factcheck_dates.md:19; the "for sax" copy is excluded) is still admitted as its Prelude. This copy was also in run 1, and I missed it then | `pdmx:QmQmmx1i5yHXRrPZKrDvvfTm8XUktqquFarnLNXD1kUwdc` "Te Deum - Preludium (Eurovision Theme)" (train.jsonl:13023, calib1890/train.jsonl:8920) | year 1704 = death upper bound | Same fix (per-work found dates) |
| medium | **R2.** Credited modern orchestration missed: `_ARR`/`_ARR_MORE` have no "orchestrat" | `pdmx:Qme3zSXJWqvLhsHy66YsPcFL1nf3cvP9eaBiFTSV6dXR1D` "C.P.E. Bach: Polonaise in G Minor", train + calib1890 | credit-words "Orchestrated For Flute, Oboe, Harp/Piano, Viola, and Cello" | Add `orchestrat` |
| medium | **R2.** Editorial continuo/alfabetto realisations missed: `reali[sz]ation` does not match "realised" | Sances `pdmx:QmVYoXQEJasmM56YPUuEgBbksenVX3NH4E6kEfXLWWLLAK`, `pdmx:Qmb62kgw45SvejVsxaGcBT6CdESjNXci7PvS6RX5arHoVh`, `pdmx:QmbP1s24uaRBMc2i3KAcUNxMgpouBg9YqwFuW7j4c84S6H` (train), `pdmx:QmNSZ8Hh2ytRDTkQCW3dBiMmSpCraXnfySzrjdJwjDQ4Lb` (test); all also calib1890 | "BC: \"alfabetto per la chitarra alla spagnola\" realised by the editor" | Use `reali[sz](?:ation\|ed)`; this is the same class as the rejected Telemann realisation |
| low | Modern copyright notices are screened only in `<rights>`. 24 admitted new PDMX files carry them in `<words>`/`<credit-words>` (CPDL editions and editors) | e.g. `pdmx:QmRkUxkKQDBTdJc2fgL2fxj7Z6JfoYEoDTdeNi7Jfwzs4x` "© Copyright 1997 Stuart McIntosh"; `pdmx:QmNV2i3C9Aiw6b3iAcUFapg34iDawMqvAaxLhvbxBwiyk2` "Copyright © 2014 by the Choral Public Domain Library" | editor copyrights on editions of early choral music | Director's call: the rights-only rule was ruled; extending `_COPY` to words would drop these editions |
| info | Uncredited arrangements of pre-1910 works remain by ruling, e.g. `pdmx:QmcFBzALeyKNzMb3vkhT4WmUAyHRZeA7Ke8eTn1WPSdStZ` "Gymnopédie No. 1 Guitar" (val, 1888). Apart from R1, none I found rests on a work first available after 1909 | | | |

**The 8 PDMX works newly admitted in run 2.** They replaced rejected near-duplicates:
- Mendelssohn Op.64/i; Praetorius *Ach Gott vom Himmel*; Mozart KV 231; Handel "Kristus ir cēlies";
  Nordraak "Ja vi elsker"; Praetorius *Nun komm* a 3: all are pre-cutoff works with no arrangement credit.
- The 2 Paganini Centone copies (R1a).

## Commands

```
sha256sum build/v2/manifest.json build/v2/{train,val,test}.jsonl build/v2/calib1890/{train,val,test,text_val}.jsonl ...   # vs manifest
python3 -I $TMPDIR/la2/hash_scan.py $TMPDIR/la3/h_calib_text_train.json build/v2/calib1890/text_train.jsonl   # vs run 1
.venv/bin/python -I $TMPDIR/la2/score_audit.py $TMPDIR/la3/score_audit.json   # items 1, 3, 4
.venv/bin/python -I $TMPDIR/la2/kern_titles.py                                        # title key with !!!OTL* titles
.venv/bin/python -I $TMPDIR/la3/pdmx_meta.py ; .venv/bin/python -I $TMPDIR/la3/pdmx_class.py   # creators/credits/rights of 3,726 PDMX
python3 -I - < (inline) : 79 flagged ids, found_dates.csv ids, dedup_hash of removed vs admitted, run-1 vs run-2 PDMX id sets
works.parquet title search: centone|sicilienne|te deum|gnossienne|gymnop|paradis|charpentier
```

CLEAN WITH NOTES (all requested checks pass; 2 notes for the director, neither a rule breach)

# Leakage re-audit: build/v2 run 3 (manifest sha256 d3ad8c49…, code f2e84cf, fixes 1e8c5bf), 2026-11-24

Auditor: leakage-auditor agent. I only read data/build and data/src; this file is my only write in the repo.
Scratch files are in $TMPDIR/la4.

## Snapshot

- sha256 of build/v2/manifest.json = d3ad8c4964e5b0dea88864762a4f04c532851c66e02d777f6d592b3f5efcc842, as stated.
- My hashes of 8 files match the manifest: train/val/test, the calib1890 train/val/test,
  eval_only/reference_post1911.jsonl and works.parquet.
- Compared with run 2 (work/v2/build_run2/manifest.json), only the score files, works.parquet, scores_stats and
  finalize_report differ. Every text and eval_only entry is identical.
- calib1890/text_train.jsonl was rewritten (mtime 17:37). I hashed it line by line: all 730,822 lines and their
  `experiments` values are identical to run 1.

## Results

| # | Check | Result | Numbers |
|---|---|---|---|
| 1 | Split integrity | PASS | span links across splits 0 (new-new, new-v1.4.2, v1.4.2-v1.4.2; with and without the >25 cap). Title-key links 0 (new-new, new-v1.4.2), recomputed with kern `!!!OTL*` titles filled (238). v1.4.2: 16,736/16,736 same split and content. 555 split-integrity exclusions, 0 present; 0 of 6,318 excluded new works present anywhere |
| 2 | R1/R2/copyright ids absent | PASS | 3 R1 ids (Centone ×2, Te Deum Prelude): absent, reason "found later date". 5 R2 ids (CPE Bach "Orchestrated", Sances ×4 "realised"): absent. 24 copyright-notice ids: absent. 79 run-1 ids: absent. Among admitted new PDMX: 0 `<creator type="arranger">`, 0 copyright-with-year notices in rights/words/credit-words. 0 admitted copies of Enfantillages, Paradis Sicilienne, Charpentier Te Deum or Centone (title+composer search). 17 found-date moves (11 excluded, 6 year-moved) |
| 3 | Works newly admitted in run 3 | see below | +2: 1 PDMX, 1 Mutopia (−32 removed + 2 = −30, matching 5,938 → 5,908) |
| 4 | Regression | PASS | (details below) |

**4. Regression checks**
- Cross-split duplicates are 0 by dedup_hash, exact abc, abc body, whitespace-free body and near-duplicate.
- reference_post1911: 578 = 176 + 402 (Densmore 244, Creighton 151, Scriabin 7); 0 ids, dedup_hashes, bodies or
  near-duplicates overlap.
- calib1890 drops: 0 of 128.
- OMR: 9 admitted, the same hand-check passes.
- proto_blues: 0. All 11 blues titles are in reference_post1911.
- Dates: 0 main1909 records after 1909 and 0 calib1890 records after 1890.
- calib1890 equals the main records tagged calib1890.
- New per split: 5,363 / 252 / 293 (log 5,368 / 252 / 288; the 5 top-up moves explain the gap).

## 3. Works newly admitted in run 3

**PDMX (run-2 vs run-3 admitted id sets): 1 new, 32 removed.**
- `pdmx:QmWJeoz7PiBECpCzzfMqn9RXWepd1SgKoQov3dbnFNgCp1`, Sances "Fuggi fuggi mio cor".
  - In train and calib1890; year 1679 (composer death bound).
  - Credits: title, composer, "Source : Cantate et arie a voce sola … Venetia … 1636", "Editor : André Vierendeels
    (06/04/15)".
  - Arrangement credit: none. Copyright notice: none. Found-later-date problem: none.
  - **But see Note 1.** Its abc has a realised continuo: voice 2 is block chords over the BC bass, with 74
    `<chord/>` notes in the MusicXML and no `<figured-bass>`. That is the same editorial practice the screen
    rejects in its sibling Sances editions when they say "realised by the editor". This one doesn't say so.

**Mutopia: +1 train** (1,033 → 1,034, while split-integrity Mutopia went 116 → 115). I could not pin the id:
build_run2/ holds no per-id lists.
- It does not come from the removed records. I reran the builder's own `scores_v2.clusters_and_split` on the run-3
  pool. With the 32 removed PDMX and the 11 found-date records excluded, it reproduces run 3 exactly
  (5,368/252/288/555). Adding them back changes no other record's split.
- Direct checks also find no link: 0 span, window or title-key links between any admitted Mutopia work and the
  removed records, or the 555 split-integrity exclusions.
- Instead I screened all 1,157 admitted Mutopia works, which must include it:
  - Arranger fields or "arr." strings: only the 3 period ones known from run 1 (L.E. Broadwood,
    J.A. Fuller Maitland, J.T.R. in 1882).
  - 15 works whose composer died after 1909: Doane ×2, Fauré ×6, Rachmaninoff Op.3/2, Satie Gnossiennes ×3 and
    Gymnopédies ×3. All have composition and first-print years ≤ 1909, and those in calib1890 are ≤ 1890
    (Fauré Op.39 printed 1885, Après un rêve 1880).
  - So the new Mutopia work has no arrangement credit and no found-later-date problem, whichever one it is.

## Notes (director's call; not rule breaches)

| Sev | What | Where | Evidence | Option |
|---|---|---|---|---|
| medium | **Note 1.** Uncredited modern continuo realisations in admitted PDMX editions. A heuristic (a non-bottom voice ≥30% chords, in records with a BC/continuo part) finds 6 of the 154 records with such a part, all in calib1890: Sances "Fuggi fuggi mio cor" (new in run 3), "Gia che non son Adone", "Chiesi un bacio" (Vierendeels 2015); Moulinié "O salutaris" (Jeffrey Quick); Purcell "What power art thou?"; Vivaldi Magnificat (val) | `pdmx:QmWJeoz7…`, `pdmx:QmWfYuKc…`, `pdmx:QmXL7NBv…`, `pdmx:QmYVfbyS…`, `pdmx:QmTmWXmY…`, `pdmx:QmVhFqK6…` | chordal right hand written by a 21st-century editor over a 17th/18th-c. bass | Exclude records with a realised BC voice, or disclose under the "uncredited arrangements stay" ruling. The musical risk is low (period-style harmony), but the content was written after the cutoff |
| low | **Note 2.** The newly admitted Mutopia work is identified only by count | see above | build_run2 has no id lists | Keep per-run admitted id lists (e.g. works.parquet copies) in build_runN/ so future diffs are exact |

Carried from earlier runs and still true (low, disclosed): 24 duplicate text ids in main text_train and 22 in
calib1890/text_train, inherited from v1.4.2. Uncredited instrumental arrangements of pre-1910 works remain by
ruling.

## Commands

```
sha256sum build/v2/manifest.json build/v2/{train,val,test}.jsonl build/v2/calib1890/{train,val,test}.jsonl build/v2/eval_only/reference_post1911.jsonl build/v2/works.parquet
python3 -I $TMPDIR/la2/hash_scan.py $TMPDIR/la4/h_calib.json build/v2/calib1890/text_train.jsonl
.venv/bin/python -I $TMPDIR/la2/score_audit.py $TMPDIR/la4/score_audit.json
.venv/bin/python -I $TMPDIR/la2/kern_titles.py
.venv/bin/python -I $TMPDIR/la4/pdmx_meta.py          # 3,695 PDMX in main files (3,676 new)
.venv/bin/python -I $TMPDIR/la4/rem_spans.py          # removed 32 vs admitted (canon_cache abc)
.venv/bin/python -I $TMPDIR/la4/mut_link.py ; .venv/bin/python -I $TMPDIR/la4/mut_si.py
.venv/bin/python -I $TMPDIR/la4/recluster.py          # scores_v2.clusters_and_split with/without removed records
```

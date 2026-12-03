# Leakage audit: build v2 (final, build 10; 2026-11-24 UTC)

Manifest sha256 `9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b`. The verdict is on the first line of the
build-10 report below. Earlier runs, all superseded, are in `reports/v2/leakage_audits/`:

- run 1 fd05347a: NOT CLEAN;
- run 2 9101cfeb: NOT CLEAN;
- run 3 d3ad8c49: CLEAN WITH NOTES;
- run 4 c3f19c5f: CLEAN, then eval pre-draw NOT CLEAN;
- run 5: not audited;
- run 6 29fcc699: NOT CLEAN;
- run 7 55ca876d: NOT CLEAN;
- run 8 7de963dc: CLEAN, then eval found the Frog Legs Rag and the Hasse march;
- run 9 77d8143: CLEAN, then eval post-draw found the A5 title-key bug.

The build report is `reports/v2/BUILD_REPORT.md`.

---

CLEAN (all five checks pass; low notes: compound surnames in scores_v2._surname, conservative over-exclusion, and one same-song val/test pair under an alternative title)

# Leakage re-audit: build/v2 build 10 (manifest sha256 9d5b5100…, code a3fff01, reports dfc1d16), 2026-11-24

Auditor: leakage-auditor agent. I only read data/build and data/src; this file is my only write in the repo.
Scratch files are in $TMPDIR/la10.

**CPU.** Every parallel step ran inside
`systemd-run --user --scope -q -p CPUQuota=400% -p MemoryMax=32G nice -n 10` with Pool(4): the A5 recheck twice,
then hash_scan + score_audit + kern_titles. The rest was single-process.

## Snapshot

- sha256 of build/v2/manifest.json = 9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b.
- My hashes of 10 build files match the manifest.
- work/v2/build_run10/works.parquet equals the build's file.
- work/v2/build_run9/works.parquet equals the run-9 manifest entry.
- Changed against run 9: the 6 score files, works.parquet, scores_stats and finalize_report. Every text entry and
  eval_only is unchanged. calib1890/text_train is line-identical to run 1.

## Results

| # | Check | Result |
|---|---|---|
| a | Split integrity with my own surname normaliser, both name orders | PASS |
| b | The 23 changes follow A5 | PASS |
| c | v1.4.2 records | PASS |
| d | Fixes applied | PASS |
| e | Regression | PASS |

**(a) Split integrity with my own surname normaliser, both name orders**
- The script is $TMPDIR/la10/a5check.py and does not use scores_v2's key code.
- Normaliser:
  - NFKD and ASCII, lower case;
  - dates, brackets and "?" dropped;
  - particles (van/von/de/di/da/del/della/der/den/du/des/le/la/ten/ter/dos/das/y/e/zu/af) and suffixes
    (Jr./Sr./the elder…) skipped;
  - initials (one letter) skipped;
  - "Last, First" gives the part before the comma; "First Last" gives the last token.
- It yields a candidate set: the whole compound surname plus each hyphen or space part, so
  "Saint-Saëns, Camille" and "Camille Saint-Saëns" meet. Two works link if their titles (the registered title
  normalisation) are equal and their candidate sets intersect.
- Pool: all 22,354 records in the build/v2 train/val/test files, plus the 564 split-integrity exclusions (abc from
  canon_cache and mutopia_rows, 0 missing): 22,919 in total. Titles come from works.parquet, with kern `!!!OTL*`
  filled in.
- Result: cross-split links among admitted records, title key or 4-bar span (≤25), new-new and new-v1.4.2: **0**.
- My standard score_audit also gives span links 0 (with and without the cap) and title-key links 0.
- Eval's examples, by split:
  - "The Entertainer": test ×3 (`craigsapp__joplin:kern/entertainer` "Joplin, Scott", `pdmx:QmRbzKhm…` "Joplin,
    Scott", and the new `pdmx:Qmaa6zgW…` "Scott Joplin").
  - "Camptown Races": val ×2 (`pdmx:QmRhthvB…` "Foster, Stephen Collins", new `pdmx:QmevZAws…` "Stephen Foster",
    both keyed ('foster', 'camptown races')), plus test ×1: `humdrum-tools__foster-songs:kern/fostr04`, the same
    song. Its title is 'Stephen C. Foster, "Gwine to Run All Night (or 'De Camptown Race')"'. The registered title
    rule takes the quoted part and drops the parentheses, so it keys to ('foster', 'gwine to run all night'). No
    title link exists, and the three share no non-formulaic 4-bar span, so the val/test placement follows the
    registered rule. See the note below.
  - The Bach chorale titles: "Jesu meine Freude" train ×6, "Ein feste Burg" train ×12, "Christ lag in Todesbanden"
    train ×8, all single-split.
  - "Vom Himmel hoch":
    - The Bach chorale harmonisations (DDMAL ×2) and BWV 606 are in test, all keyed
      ('bach', 'vom himmel hoch da komm ich her').
    - In train are the Essen folk song deut212 (no composer, so no key) and the PDMX fughetta BWV 701
      `pdmx:QmeQNP78…`, keyed ('bach', 'bach fughetta vom himmel hoch … bwv 701'), a different work.
    - There are no title or span links, so the chorale melody appears on both sides only as a tune family: a
      different work, not a split breach.
  - "Nun komm der Heiden Heiland": Bach (DDMAL) in test; Praetorius ×2 in train (different composer, so no link);
    BWV 661 excluded. 0 cross-split links.

**(b) The 23 changes follow A5**
- I recomputed A5 independently: components over new works (span ≤25 or my title key), d = splits of directly
  linked v1.4.2 works.
- For 14 of the 23 my recomputation gives exactly the build's split:
  - to test: BWV 606, The Entertainer;
  - to val: Camptown Races `pdmx:QmevZAws…`;
  - to train: BWV 610/614/632/655/720/938 and `pdmx:QmWrZMtR…`;
  - excluded: BWV 669/671/672/674 (component linked to v1.4.2 train and val).
- The other 9 are all decided more conservatively by the build than by my key, never less:
  - 5 excluded where I see links on one side only: BWV 661 and Grandi Litania ×2 (I see test only); Jingle Bells
    and de Castro (I see train only).
  - 4 where I find no link at all: Geminiani and Susato went to train, Crecquillon and Handel Te Deum 6 were
    excluded. Their title keys have no other admitted or split-integrity partner, so the build's link must come
    from spans that my exact-key span hash does not reproduce. My spans match the builder's in about 97% of
    records.
- Over the whole build: the build and my recomputation disagree on 435 new works, all in the safe direction
  (actual excluded vs recomputed train 432 / test 3). There are 0 cases where the build admitted a work my
  recomputation would exclude or place on the other side of train/held-out.
- Each of the 23, in A5 terms: linked to held-out only → test or val (3); linked to train only → train (9); linked
  to both → excluded (11, 4 of them confirmed both-sided by my key).

**(c) v1.4.2 records**
- 16,735 present, 0 changed split. In the jsonl the only changed field is `tags` on op.130.
- works.parquet base rows, run 9 vs build 10 (NaN-safe): no change. So since run 4: the 14 tag removals, plus
  Frog Legs Rag excluded and absent.
- run 9 → build 10 split or admission changes: 23. The id set equals reports/v2/build10_diff.csv exactly:
  11 train → excluded, 5 val → train, 4 test → train, 2 train → test, 1 train → val.

**(d) Fixes applied**
- found_arrangements.csv: 120 unique ids, 0 present.
- 43 found-date records: 15 excluded, 27 main only, 1 main + calib1890 (1843); 0 violations.
- `scripts/v2/rescoring_scan.py`: "admitted new PDMX 3571; title matches without a review row: 0".
- 564 split-integrity exclusions, 0 present.

**(e) Regression**
- Score files match the manifest; text identical.
- reference_post1911: 578 = 176 + 402, 0 overlap.
- calib1890 drops: 0 of 128.
- OMR: 9 admitted.
- proto_blues: 0 (11 blues titles, all in eval_only).
- Dates: 0 main1909 records after 1909 and 0 calib1890 records after 1890.
- calib1890 equals the main records tagged calib1890.
- Cross-split duplicates are 0 by all five measures.
- New per split: 5,270 / 241 / 285.

## Notes (low)

- **`scores_v2._surname` still differs across name orders for compound surnames.**
  - "Saint-Saëns, Camille" gives saint, but "Camille Saint-Saëns" gives saens. The same split happens for
    Rimsky-Korsakov, Mendelssohn-Bartholdy and Vaughan Williams.
  - "F. Mendelssohn-Bartholdy, Op." gives the surname "f".
  - In build 10 this causes no cross-split link: my candidate-set key, which joins these forms, finds 0.
  - The fix is cheap if wanted: treat the whole hyphenated or compound surname as one token in both branches, and
    skip one-letter tokens in the comma branch.
- **The build excludes more than my key requires.** That is 435 works, e.g. all 52 Arban "Method for the Cornet"
  movements, which my recomputation would put in train. This is safe for leakage, but some training data is lost.
  The cause is span links I do not reproduce.
- **Held-out changes since the run-9 freeze:** 3 into held-out (The Entertainer → test, Camptown Races → val,
  BWV 606 → test) and 9 out. The eval lane has the diff.
- **Camptown Races is in val (2 copies) and test (fostr04).** fostr04 is titled by its alternative title "Gwine to Run All Night (or 'De Camptown Race')", which the registered title key cannot equate with "Camptown Races", and there is no span overlap. This is not a rule breach. Disclose it to the eval lane as a known same-song pair across val and test.
- **Rulings carried forward:** completeness is the fixed rescoring scan; unsure re-scorings and single-part
  extracts are kept; encoding notes are kept.
- No post-cutoff date and no post-1909 music was found in any admitted record.

## Commands

```
sha256sum build/v2/manifest.json build/v2/{train,val,test}.jsonl build/v2/calib1890/{train,val,test,text_val}.jsonl build/v2/text_val.jsonl build/v2/eval_only/reference_post1911.jsonl build/v2/works.parquet work/v2/build_run{9,10}/works.parquet
systemd-run --user --scope -q -p CPUQuota=400% -p MemoryMax=32G nice -n 10 .venv/bin/python -I $TMPDIR/la10/a5check.py   # own surname normaliser, Pool(4)
systemd-run --user --scope -q -p CPUQuota=400% -p MemoryMax=32G nice -n 10 bash -c "hash_scan.py … && score_audit.py … && kern_titles.py"
.venv/bin/python -I scripts/v2/rescoring_scan.py --out $TMPDIR/la10/rescoring_unreviewed.csv
inline (single process): run-9 vs build-10 split diff vs build10_diff.csv; base-row diff; found_arrangements / found-date presence; scores_v2._surname order probe
```

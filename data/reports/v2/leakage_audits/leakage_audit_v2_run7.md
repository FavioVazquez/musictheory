NOT CLEAN (narrow: (d) is not 0; about 10 more re-scorings and single-part extracts are admitted, and about 14 voicing titles are unreviewed; everything else passes)

# Leakage re-audit: build/v2 run 7 (manifest sha256 55ca876d…, code 1964f19, reports 0554795), 2026-11-24

Auditor: leakage-auditor agent. I only read data/build and data/src; this file is my only write in the repo.
Scratch files are in $TMPDIR/la7.

**CPU.** The director's cap arrived at 20:42 UTC. My parallel steps (score_audit Pool 14, pdmx_meta Pool 12,
hash_scan Pool 14) had already finished before it arrived. Everything after that was single-process. Any later
parallel step will run under `systemd-run --user --scope -p CPUQuota=400%` with at most 4 workers.

## Snapshot

- sha256 of build/v2/manifest.json = 55ca876d07f9bc45667c78b57d6651778894ba07b8de54f2ce0b7c4ecf1c360c.
- My hashes of 10 build files match the manifest.
- work/v2/build_run7/works.parquet equals the build's file.
- work/v2/build_run6/works.parquet equals the works.parquet entry of the run-6 manifest (29fcc699…).
- Changed against run 6: the 6 score files, works.parquet, scores_stats and finalize_report. Every text entry is
  identical.
- calib1890/text_train.jsonl was rewritten (20:31). Every line and its `experiments` value is identical to run 1.

## Results

| # | Check | Result |
|---|---|---|
| a | Split integrity and base records | PASS |
| b | Fixes applied | PASS |
| c | The 7 additions | PASS |
| d | R1 gone; instrument/voicing scan | R1 PASS; scan FAIL (not 0) |
| e | Regression | PASS |

**(a) Split integrity and base records**
- Span links across splits are 0 (new-new, new-v1.4.2, v1.4.2-v1.4.2), with and without the >25 cap.
- Title-key links are 0, with kern OTL titles filled (238).
- v1.4.2: 16,736/16,736 present with the same split. In the jsonl the only changed base field is `tags` on op.130
  (danza).
- works.parquet base rows are identical between run 6 and run 7 (NaN-safe diff). So the only base change since
  run 4 is still the 14 tag removals.
- 553 split-integrity exclusions, 0 present.

**(b) Fixes applied**
- found_arrangements.csv: 124 unique ids, 0 present. Reasons: re-scoring 117, continuo 4, written-out part 2,
  credit 1.
- The 3 abbreviation hits are absent. "Trans." caught 1 record, `pdmx:Qma7rYFKkAYuvX7LpAFCkDX6dbMRWq8mBJUVyUfZ3UmVnK`
  ("Bourrée I (Suite N3 para Chelo) Trans. Guitarra"), which is absent.
- 43 found-date records:
  - 15 excluded and absent;
  - 27 main only;
  - 1 main + calib1890 (Adoramus te, 1843).
  - Hark the Herald moved from year-moved to excluded as a found re-scoring (TTBB without the brass), which is
    consistent.
  - 0 violations.
- All 72 run-6 → run-7 removals are on found_arrangements.csv.

**(c) The 7 additions**
- All 7 are in train and calib1890, with year = composer death or A4. None has an arranger creator, credit wording,
  copyright notice or `<harmony>`. Their part names match the original scoring:

| id | title | parts | original scoring |
|---|---|---|---|
| QmQVPi2g | BWV 1008 | cello | cello |
| QmSxJFWa | cello suite | Violoncello | cello |
| QmXM9c7c | "Burrée l" | Gordonka | cello |
| QmYCnjYW | BWV 1009 Bourrée II | 1 unnamed part, 159 notes | solo cello, consistent |
| QmbA2VVv | BWV 1032 | flute and cembalo | flute and cembalo |
| QmbyR9Gx | BWV 1068 Air | vn, va, vc | strings |
| QmdzE68a | Saint-Saëns Oratorio de Noël 5 | S, Bar, harp, organ | S, Bar, harp, organ |

- None of the 7 has a row in rescoring_review.csv, although each title names an instrument. Your pre-check is the
  only record; add them to the table for completeness.

**(d) R1 and the instrument/voicing scan**
- R1: 0 of my 17 R1 ids are present.
- The scan does not return 0:
  - My title regex covers instrument names in EN/FR/DE/IT/ES and voicings: SATB/SAB/SSA/SSAA/TTBB, voice(s),
    Stimme(n), chorus/Chor/coro, duo/trio/quartet.
  - Of the 3,569 admitted new PDMX files, it matches 203 titles. 81 of them have no row in rescoring_review.csv
    (250 rows).
  - About 45 of the 81 are lexical false positives: "cor" = heart in Italian madrigal titles (24), "alto" = high,
    "voice"/"Stimme" inside a text incipit, and "Mass for Four Voices"-style original scorings.
  - About 12 are label or original-scoring matches: Rameau Pièces de Clavecin ×3 with a Piano label, Handel Op.4
    No.6 "(orgue)", "(orgue et harpe)" ×6 (both are original options), Coffee Cantata, Valls, Orchestral Suite 2.
  - That leaves the cases below.

**Single-part extracts** (the new rule: not the original scoring) and **re-scorings or reductions**, about 10,
all in train and calib1890 unless marked:

| id | title | file | original |
|---|---|---|---|
| pdmx:QmUsXKSu4CoYww3vuM2qmwuQTiW3kE3pRqnxVDGcFixpiZ | Bass Part to Hosanna to the Son of David (Gibbons) | 1 part | 6-voice anthem |
| pdmx:QmScN6CvenekjrryCNJo9X4UmxyiiSafR8rZBQkzGWH1L7 | Nr. 1 CHOR Herr unser Herrscher (Johannes-Passion) | soprano part only | chorus and orchestra |
| pdmx:QmWMX1yDygLD7DUUgG9NW88xjdVdcsRzXVehCDxVn1iyt1 | Weber, Hunters Chorus (Freischütz) | 1 part, 198 notes | male chorus and orchestra |
| pdmx:QmQsXfKCGmLtvSEDye3fVirUZnAwNBHZqyFc7dTvs8QypQ (**val**) | Orchestral Suite No. 3 BWV 1068 (Air) | Voice and Piano | strings; it also moved train → val in run 7 |
| pdmx:QmdbMao8Noa71vPHtVjLgoT6kyegA2PqcCmg3wbZQBj12k | Church Cantata BWV 187 Coro | SATB, flute, C clarinet, bassoon, piano | oboes, strings, continuo |
| pdmx:QmPrhyGinkthbsk6PmLsTJ15PxGYw2WGWt9uA8gCMw5Kmm | Regnart, Deutsches Lied drei Stimmen | soprano and tenor recorders | 3 voices |
| pdmx:Qmbe6tbdEwgPqRBgsxiWqYH1Bfrg4psVf5V8NPWQ2FeaP2 | Hassler, Cantate Domino Bass | SATB + Piano | a cappella |
| pdmx:QmbWXg2c9ahwtVS39yMAPTtjEokHxGDbuJf32iF4ocWKNM | Messiah No. 3 "Denn die Herrlichkeit"-Bass | SATB + Piano | chorus and orchestra (rehearsal reduction) |
| pdmx:QmVxWJzgmmcxFcRRuidYZvXQHfEktLXvMQUbKWXRa4UKMw | M. Haydn, Laetatus Sum Soprano | soprano + 2 piano staves | soloists, chorus and orchestra |
| pdmx:QmRX9z5w9vBGKx9AyRCHvm6PqBGufM34MwFL2rNU5yKY8J | Lohengrin, Bridal Chorus | SATB + Piano | chorus and orchestra (vocal score) |

**Unsure, needs a catalogue check** (about 14):
- `pdmx:QmYJLGyvyp6Tuq3VwjT1qsaSqr5dA6xegeg5nADm6MjVDs` Corrette "22 Trompetenmenuett" (Bb trumpet, trombone).
- `pdmx:QmYuaDePcCJ9QjtkYu4nBT7Usma4PYpyjS7ov8xoYWX5eF` Vecchi "Imitazione del veneziano SSA": the title says SSA
  but the parts are Tenor/Bass.
- The SAB titles: `pdmx:QmQT1kBAP5GRw3usRc3aUR2ARjwQx3ryRWW3cg9NEi72Q9` Bateson,
  `pdmx:QmQqnRrd66wXeQoaTZUvzjHaWehebdY4LbF4XcVH4i42Dw` Rameau,
  `pdmx:Qmb9nMhpaykPxPXMyyEc9SEzwG1YtY7QFtEzUgXZsoZ8fF` Marenzio, and
  `pdmx:QmZ8PpNFFt8UimboXKzkgJ2dcHYbaBamXcZz63W4K65PEf` Monteverdi "tribus vocibus".
- `pdmx:QmToCHgNahzdtkDB3yjpXozUbwXxXk6f1WBuZgfLYv6zrC` Gounod "Alma Redemptoris SSAA" (organ/piano ad lib.).
- `pdmx:QmeYyrNzPbPP7qPvH1mF2KhqMdXGgTGRWyJGUcC911em8v` Mozart "Adagio for Glass Harmonica" (one Piano part).
- `pdmx:QmYSffEdV1M8YcQvESr9Q5Rqn2BNwY7rxFy3FTyT77QYub` Susato "Fagot".
- The 6 Handel Op.4 No.6 files, which I count as likely MATCH.

**Fix.** Review the 81 unreviewed titles with the same procedure. The lexical false positives can be dismissed in
bulk; the 10 + about 14 above need a catalogue check. Then exclude the extracts and reductions under the run-7
rule.

**(e) Regression**
- Score files match the manifest; text identical.
- reference_post1911: 578 = 176 + 402, 0 overlap.
- calib1890 drops: 0 of 128.
- OMR: 9 admitted.
- proto_blues: 0 (11 blues titles, all in eval_only).
- Dates: 0 main1909 records after 1909 and 0 calib1890 records after 1890.
- calib1890 equals the main records tagged calib1890.
- Cross-split duplicates are 0 by all five measures.
- New per split: 5,268 / 246 / 287.

## Other notes (low)

- **3 kept works changed split from run 6 to run 7** (top-up or cluster recalculation):
  - Chopin Nocturne C# minor posth. `pdmx:QmYpFcJ2…`: test → train;
  - Gastoldi "La sirena" `pdmx:QmQi7bsP…`: val → train;
  - BWV 1068 Air `pdmx:QmQsXfKC…`: train → val (also a re-scoring above).
  - Together with run 6's 3 moves, these held-out membership changes since the run-4 freeze need disclosing to
    the eval lane.
- **Still disclosed:** the v1.4.2 Frog Legs Rag in test with arranger Jake Schembri; 24/22 inherited duplicate text
  ids; plain edition credits kept by ruling.

## Commands

```
sha256sum build/v2/manifest.json build/v2/{train,val,test}.jsonl build/v2/calib1890/{train,val,test,text_val}.jsonl build/v2/text_val.jsonl build/v2/eval_only/reference_post1911.jsonl build/v2/works.parquet work/v2/build_run{6,7}/works.parquet
python3 -I $TMPDIR/la2/hash_scan.py $TMPDIR/la7/h_calib.json build/v2/calib1890/text_train.jsonl
.venv/bin/python -I $TMPDIR/la2/score_audit.py $TMPDIR/la7/score_audit.json
.venv/bin/python -I $TMPDIR/la2/kern_titles.py
.venv/bin/python -I $TMPDIR/la7/pdmx_meta.py
inline (single process): found_arrangements / abbreviation / found-date presence; run-6 vs run-7 admitted diff and base-row diff; instrument/voicing title regex vs rescoring_review.csv -> $TMPDIR/la7/scan.txt
```

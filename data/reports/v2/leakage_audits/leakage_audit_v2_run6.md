NOT CLEAN (narrow: about 17 re-scorings remain that the "for <instrument>" review could not see; everything else passes)

# Leakage re-audit: build/v2 run 6 (manifest sha256 29fcc699…, code 73d3dfc + ef0bd86, reports 4fb33a5), 2026-11-24

Auditor: leakage-auditor agent. I only read data/build and data/src; this file is my only write in the repo.
Scratch files are in $TMPDIR/la6.

## Snapshot

- sha256 of build/v2/manifest.json = 29fcc699252236577e0ac12f61bf77e1f019614f5383a2eaea6853ac56c33d5b, as stated.
- My hashes of 10 build files match the manifest: train/val/test, the calib1890 train/val/test, eval_only,
  works.parquet, text_val and calib1890/text_val.
- work/v2/build_run6/works.parquet equals build/v2/works.parquet.
- work/v2/build_run4/works.parquet equals the works.parquet entry of the frozen run-4 manifest (c3f19c5f…).
- Changed against run 4: the 6 score files, works.parquet, scores_stats and finalize_report. Every text entry and
  eval_only is identical.
- calib1890/text_train.jsonl was rewritten (mtime 19:47). I hashed it line by line: all 730,822 lines and their
  `experiments` values are identical to run 1/4.

## Results

| # | Check | Result |
|---|---|---|
| a | Split integrity and base records | PASS |
| b | Fixes applied | PASS |
| c | Works admitted in run 6 but not run 4 | PASS |
| d | Eval's findings 1-4 | Findings 1-4 hold as stated; FAIL on the re-scoring class (R1) |
| e | Regression | PASS |

**(a) Split integrity and base records**
- Span links across splits are 0 (new-new, new-v1.4.2, v1.4.2-v1.4.2), with and without the >25 cap.
- Title-key links are 0 (new-new, new-v1.4.2), with kern `!!!OTL*` titles filled (238).
- v1.4.2: 16,736/16,736 present with the same split. In the jsonl files the only changed field on any base record
  is `tags` on `craigsapp__beethoven-string-quartets:kern/quartet13-4` (danza removed).
- In works.parquet (run 4 vs run 6, comparing NaN as equal), the only base change is `tags` on exactly 14 ids:
  Beethoven op.130 (danza) and the 13 Parratt "Choral Songs … Queen Victoria" (chorale). The Parratt records are
  not in any score file.
- 553 split-integrity exclusions, 0 present.

**(b) Fixes applied**
- found_arrangements.csv: 40 unique ids, 0 present in any file. Reasons: re-scoring 34, basso continuo 4,
  written-out part 2.
- The 3 abbreviation hits are excluded: `pdmx:QmcxDHBR3ySA7KBekky1THeWZD4V64kb9f8WAJZn7kyxhU` Abel "Adap.:
  A. Adanero"; `pdmx:QmchGFawvNgnNRMGfTQwkcMX4GmV4Brp5tjEhPhMEmgx96` "sov. J.Matikainen";
  `pdmx:QmTd9ST5ayFKZ6REFhVQrWRvzsdrwHpw1LoXjkDXpS1tyA` "sov. Guido Alici". Three "trascrizione" credits are also
  newly excluded (Tartini, Rossini, Marenzio).
- 43 found-date records:
  - 14 excluded and absent;
  - 27 main only, including the Eggers Guitar-Skole and Scriabin op.5;
  - 2 still main + calib1890, both year-moved and ≤1890.
  - 0 violations.

**(c) Works admitted in run 6 but not run 4**
- From the per-run works lists: run 4 → run 5 is −38/+4; run 5 → run 6 is −2/+0. The 2 removed are the
  re-scorings `pdmx:QmbfnNnK…` (Bach Arioso) and `pdmx:QmeTWhNm…` (BWV 147).
- Net new is 2, both in train and calib1890. Neither has an arranger creator, a credit wording, a copyright notice
  or a late date:
  - `pdmx:QmRdRW1po9x6sVjBXsveD95s7mN39u4JS2h3jEih4AQFPh`, Lhéritier "Ave verum corpus": vocal parts only.
  - `pdmx:QmZEKRkEZPNsKWgh8RsCvXqHS84jUVzSEoKESxthfX8zXZ`, BWV 812 "(A = 415 Hz) - Harpsichord sound": one
    harpsichord part, Bach's own scoring.
- Also, 3 kept works changed split between runs 4 and 6:
  - Danza Alta moved test → train after losing the danza tag;
  - Purcell Minuet `pdmx:QmUU8bnb…` and Schubert D.969/5 moved train → test (the top-up).
  - Run 4 was frozen at 5844329, so this split change after the freeze needs disclosing.

**(d) Eval's findings 1-4**
- 0 admitted PDMX with Adap./sov./arr./transcr./orch./harm./bearb./bew./arreg/trascr. No Chopin op.9/2 flute
  record remains.
- New chorale tags: 20, all from titles that name the genre or from the allowed repos (Schiørring 11, Kittel 1).
  mendelssohn-choral-works keeps 0 chorale.
- Schubert-dances keeps waltz on 8 records. All 8 are D.969 "12 Valses nobles" or D.779 "Valses sentimentales",
  so the opus title names the genre (`!!!OPR`) as the rule allows. The D.128/365/790 files carry only the
  collection AGN "Walzer" and have no waltz tag.
- Danza: only the v1.4.2 "Los tres golpes (Danzas cubanas)", the genre name.
- But the Chopin op.9/2 finding has a horn twin (see R1).

**(e) Regression**
- Score files match the manifest; text identical.
- reference_post1911: 578 = 176 + 402, 0 overlap.
- calib1890 drops: 0 of 128.
- OMR: 9 admitted.
- proto_blues: 0 (the 11 blues titles are all in reference_post1911).
- Dates: 0 main1909 records after 1909 and 0 calib1890 records after 1890.
- calib1890 equals the main records tagged calib1890.
- Cross-split duplicates are 0 by dedup_hash, exact abc, body, whitespace-free body and near-duplicate.
- New per split: 5,327 / 249 / 290.

## R1: re-scorings outside the review's "for <instrument>" net (medium; the director's "re-scorings are versions" ruling)

The review (reports/v2/rescoring_review.csv, 98 rows) only covers titles and credits phrased
"for/pour/für/per/para <instrument>". All 20 admits with that phrasing are reviewed as MATCH, so the review itself
is consistent. But titles that name the new instrument without "for", or with an adjective in between, never
entered it.

Among the 41 admitted new PDMX whose title has an instrument word and no review row, these 17 are re-scorings of
works originally for another medium (15 of them also in calib1890):

| id | split | title | original | file |
|---|---|---|---|---|
| pdmx:QmRjuxyzdTkc9tYrHhqDMc86gLvSeoRjtXHJHftn2iZA79 | train | Chopin - Nocturne Op.9 Nº.2 - F Horn | piano | horn (twin of eval's op.9/2 flute) |
| pdmx:QmZyVKVseBDMKna1dPRMrb7gnSHtyFNJtoTMmr4R7fqnLd | train | Wagner - Pilgerchor aus Tannhäuser (Horn Quartet) | chorus and orchestra | 4 horns |
| pdmx:QmRgh7exDHLQeJJidLdReLsLirUh7TRNVeYYgLWEHUZt6P | train | Suite No.1 (full) - Bach (Recorder) | cello | tenor recorder |
| pdmx:QmVgaU6HYvc5xnReszKr7v9EHviV5foEihFKfsg6RyqXTp | train | Giga from Sonate da Camera a Tre - Recorder Quartet | 2 violins and continuo | 4 recorders |
| pdmx:QmeAEFTmKkETELxmMSP95yoSBTERAsBPNQA3FjqZqFfssX | train | Clair De Lune (in Bb) for Unaccompanied flute | piano | flute ("for Unaccompanied" slipped the regex) |
| pdmx:QmXiDFHm5wBNwHzBCMKHbeyfamQyBjreWgxMFsRND3SFFA | train | Bb Salut d'amour clarinet Elgar | violin/piano | clarinet, violin, piano |
| pdmx:QmYvVPNBNECagw5y9VvjmvTiFr39p1WfbJ7wLAGseBUnQZ | train | Bizet Carmen La fleur que tu m'avais jetée clarinet | tenor and orchestra | clarinet, flute, piano |
| pdmx:QmcFBzALeyKNzMb3vkhT4WmUAyHRZeA7Ke8eTn1WPSdStZ | val | Gymnopédie No. 1 Guitar | piano | guitar |
| pdmx:QmXEXKcc6UJx1m2v7U4stEPdYs4epXzU4oV8iUx57bbj8G | train | Scarlatti - Sonate K. 077 - Guitare | keyboard | guitar |
| pdmx:QmXg6vcoTrR5gCtsedaRccaZxcwpjubHuRasrDhim3MN6a | train | Berceuse- Flute and Guitar Duet (Fauré op.16) | violin/piano | flute, guitar |
| pdmx:QmWpSwxE3d1hwDt4YE1LPp856mCCpC7UQWNhuNzKj3Y1Ds | train | Gavotte Francois Gossec Flute and guitar | opera orchestra | flute, guitar |
| pdmx:QmeQ8t4hZKYNWmwqymvVjEPMTfR9t9Qq9KsZSBuE9C3CM5 | train | Carnival of Venice - Eb Alto and Bari Sax (Arban) | cornet | alto sax, piano |
| pdmx:QmPfyeTroSq2AXw4CPHYycynReQP6iwCHC8Xxdp2oHVk1v | train | Albinoni Oboe Concerto in d minor part. 2 | oboe and strings | oboe and piano reduction |
| pdmx:Qmd51pq7EC67MiSUmwmvh1FzpN2wmHNZekGNjMx9aQ1LYb | train | Trumpet Voluntary (Clarke) | keyboard | trombone |
| pdmx:QmdoigYJ24dSVAibRvRFVcE4VXA7E3Kmb3LiWhgWkXszNr | train | Trumpet voluntary - Prince of Denmark's March | keyboard | trumpet |
| pdmx:QmdbdPiQXor5qNdCUARJZxj6zM4pg8WXibpvzE3JditE4M | train | John Stanley Trumpet Voluntary (Ab) | organ | trumpet |
| pdmx:QmQjypxZg1odJdTjRgedNjrtM9PGTbi4kQMFq17Qb3zAVB | train | Purcell's Trumpet Tune | keyboard | trumpet |

**Not counted.** Instrument parts or excerpts of the original scoring: Strauss horn concerto, Mahler trombone and
tuba parts, Tchaikovsky 5 horn solo, Haydn trumpet concerti, Mozart K.622. Original voice and guitar: Sor and
Giuliani. Files whose part is labelled with another instrument's sound only ("(Harp sound)", "Flute sound"):
BWV 1052 harp, BWV 1030 harp, BWV 1039. Bach flute sonata continuo on bassoon. Two of these are judgment calls to
check against the catalogue: the BWV 1052/1030 sound labels, and whether the Clarke/Stanley/Purcell trumpet
versions are the editor's or the period's practice.

**Fix.** Extend the review to admitted PDMX whose title or credit names an instrument word in any position (41 not
reviewed, list above). Check the part-name set against the catalogue scoring, as the 98 rows already do.

## Other notes (low)

- **Inherited v1.4.2 record with an arranger credit, held out only.** `pdmx:QmP459Gg8em3qE6QpfaoCogABdTCaPp16WSM2ZP41nUu4o`
  "Frog Legs Rag" (James Scott 1906, v1.4.2 curated whitelist) has `<creator type="arranger">Jake Schembri</creator>`
  and a single Piano part. It is in test.jsonl and is a rag-category comparator, not training. The v2 credit screen
  never ran on v1.4.2 records. The eval lane may want to check it against the 1906 Stark edition.
- **Split moves after the freeze:** the 3 kept works that changed split since frozen run 4 (see (c)) need
  disclosing.
- **Still disclosed:** 24/22 inherited duplicate text ids; 346 plain edition credits kept by ruling.

## Commands

```
sha256sum build/v2/manifest.json build/v2/{train,val,test}.jsonl build/v2/calib1890/{train,val,test,text_val}.jsonl build/v2/text_val.jsonl build/v2/eval_only/reference_post1911.jsonl build/v2/works.parquet work/v2/build_run{4,6}/works.parquet work/v2/build_run4/manifest.json
python3 -I $TMPDIR/la2/hash_scan.py $TMPDIR/la6/h_calib.json build/v2/calib1890/text_train.jsonl
.venv/bin/python -I $TMPDIR/la2/score_audit.py $TMPDIR/la6/score_audit.json
.venv/bin/python -I $TMPDIR/la2/kern_titles.py
.venv/bin/python -I $TMPDIR/la6/pdmx_meta.py     # 3,653 PDMX in main files
inline: works.parquet diffs run4/5/6 (admitted sets, base-row NaN-safe column diff); found_arrangements/found_dates/abbreviation reasons vs file presence; tag checks (danza, chorale, AGN waltz with kern !!!OPR); instrument-word titles vs rescoring_review.csv
```

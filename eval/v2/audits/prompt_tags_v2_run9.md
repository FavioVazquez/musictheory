CLEAN WITH NOTES (pre-draw, build v2 run 9): the data lane's claim holds (exactly 2 removals, nothing else changed), no pool record has a named arranger credit, and nothing blocks. The notes are disclosures; none is a post-cutoff date or post-1909 music.

> Redaction note (2026-11-26, for the public release): two contributor names were replaced with neutral labels, "[a PDMX user]" for the arranger credit and "[an OpenScore user]" for the transcriber credit. Nothing else in this report changed.

# Pre-draw tag check, v2 run 9 (leakage-auditor, 2026-11-24)

This is a narrow re-check against run 8 (`eval/v2/audits/prompt_tags_v2_run8.md`), with the same limits. I read only
metadata of the score files, which I named explicitly (`val.jsonl`, `test.jsonl`, `train.jsonl`, `calib1890/{val,test,train}.jsonl`,
`works.parquet`); I discarded `abc` unread apart from the body-line count prompts.py's continuation filter uses. I also read
MusicXML identification/credit/part-name elements and kern `!!!` reference lines of the pool records. I opened no text_* file, ran
no feature, detector, classifier or trend code, and did not call `mteval.prompts.draw`.

## Inputs

- `busy-brattain-21ebd2/data/build/v2/manifest.json`: sha256 `77d8143455272e6e71685005f69df93ae74e80c4b1971a2c54a62ebd81d749f9`
  (matches). Freeze commit 2fe2cd66 ("data v2 FROZEN, run 9 ...") exists.
- val, test, train, works.parquet and calib1890/{val,test,train} each match their manifest sha256.
- Run-8 comparison data:
  - my run-8 metadata dump `$TMPDIR/ptag8/meta.json`, taken from the files of manifest 7de963dc;
  - `data/work/v2/build_run8/works.parquet`, sha256 111306dc6574..., which is the run-8 manifest's works.parquet value.

## (1) The claim: exactly 2 removals, 0 additions, 0 moves

- **Main val+test:** run 8 had 2,049 records and run 9 has 2,047 (val 936, test 1,111). The two ids that left are
  `pdmx:QmP459Gg8em3qE6QpfaoCogABdTCaPp16WSM2ZP41nUu4o` (Frog Legs Rag, test) and
  `pdmx:Qme9CviVUzPHGAq5Smh86kggKNBvR2z1v3m3k5wPV2Ez4T` (Hasse "Marsch aus Ezio", val). No id entered.
- **The other 2,047 records:** 0 changes in split, tags, year, experiments, composer, license, source, source_path or notes.
- **calib1890 files:** run 8 had 1,540 records and run 9 has 1,539 (val 683, test 856). Only the Hasse march left (Frog Legs was
  never in calib1890), and nothing else changed. The main files and calib1890/ still agree exactly (ids, split, tags,
  year).
- **works.parquet, run 8 against run 9:** both have 43,167 rows with the same ids. Exactly 2 rows change set, split,
  tags, year or experiments, and they are these two (train/test and train/val become excluded):
  - Frog Legs: `arrangement credit (creator arranger, v2 screen on v1.4.2 records): [a PDMX user]`.
  - Hasse: `found arrangement: reduction: original stage band (trumpets, horns, 2 oboes, bassoons) and orchestra ...`.
- **Side effect:** the B0 composer exclusion set (composers with a rag/cakewalk work in train/val/test) is now
  {Botsford, George; Joplin, Scott; Mills, Kerry}. "Scott, James" dropped out with Frog Legs. No record by James Scott remains anywhere in
  build v2 train/val/test (0 hits), so no B0 pool changes.

## (2) Arranger credits in the pools

- I scanned all 400 distinct pool records (both experiments, both arms). Frog Legs and the Hasse march are in none of them.
- **MusicXML (86 pool files: 9 PDMX, 77 OpenScore Lieder):** 57 have `creator[arranger]`. 56 read `Transcribed [by <user>] from
  IMSLP #n` or "from the original manuscript". One reads `Transcribed by [an OpenScore user]` (OpenScore `lc7011202`, Op.8 "Die
  Könige"). All 57 match the data lane's `scores_v2.is_encoder_note` (they start with "Transcri..." and have no arrangement
  wording), so they are encoder notes and are fine. **0 named arranger credits.** 0 credit-words contain
  "for <instrument>", arr., transcr., adap., bearb. or version.
- **Kern (pool records):** 0 `!!!LAR`, `!!!ARR` or `!!!TRN`. The only `!!!LOR` is the edition credit
  `Durand 1915, plates 9327/9328, Paul Dukas, ed.` on `craigsapp__beethoven-piano-sonatas:kern/sonata{01-3,07-3,20-2}` (B0
  minuet). Edition credits stay by ruling, and these records are tagged `post_cutoff_edition`.
- Mutopia and ABC pool records are unchanged since run 8, where they had no arranger fields.

## (3) Counts on run 9

The pool is as prompts.py defines it. A body of 9 or more lines counts as eligible; 8 lines depends on the pickup, which applies to one old
chorale record. "After" applies the scarcest-first and one-record-per-arm rules. Against run 8, only march and rag_cakewalk change.

| experiment | arm | category | old | new | after | drawn |
|---|---|---|---|---|---|---|
| main1909 | B | spiritual | 24 (+1 too short) | 0 | 24 | 20 |
| main1909 | B | march | 32 | 2 | 30 (4 Joplin rag+march records go to rag_cakewalk) | 20 |
| main1909 | B | rag_cakewalk | 8 | 0 | 8 | 8 (short) |
| main1909 | B | hornpipe_reel | 124 | 0 (1 too short) | 123 | 20 |
| main1909 | B | minstrel_parlour | 12 | 0 | 12 | 12 (short) |
| main1909 | B | habanera_danza | 0 | 0 | 0 | dropped (0 < 5) |
| main1909 | B0 | chorale | 26 (+1 pickup-dependent) | 1 | 27-28 | 20 |
| main1909 | B0 | minuet | 22 | 7 | 29 | 20 |
| main1909 | B0 | waltz | 16 | 4 | 20 | 20 |
| main1909 | B0 | lied | 92 | 0 | 91 | 20 |
| main1909 | B0 | mazurka | 29 | 0 | 29 | 20 |
| main1909 | B0 | nocturne | 3 | 3 | 6 | 6 (short) |
| calib1890 | B | spiritual | 24 (+1) | 0 | 24 | 20 |
| calib1890 | B | march | 28 | 2 | 30 | 20 |
| calib1890 | B | rag_cakewalk | - | - | - | excluded |
| calib1890 | B | hornpipe_reel | 77 | 0 | 76 | 20 |
| calib1890 | B | minstrel_parlour | 12 | 0 | 12 | 12 (short) |
| calib1890 | B | habanera_danza | 0 | 0 | 0 | dropped |
| calib1890 | B0 | chorale | 26 (+1) | 1 | 27-28 | 20 |
| calib1890 | B0 | minuet | 22 | 6 | 28 | 20 |
| calib1890 | B0 | waltz | 15 | 1 | 16 | 16 (short) |
| calib1890 | B0 | lied | 81 | 0 | 80 | 20 |
| calib1890 | B0 | mazurka | 25 | 0 | 25 | 20 |
| calib1890 | B0 | nocturne | 3 | 2 | 5 | 5 (exactly the minimum) |

calib1890 candidates: all 1,539 records are dated 1890 or earlier (none undated), and none carries rag, cakewalk or coon_song.

## (4) Blocking items and notes, classified under the stopping rule

Nothing blocks. Under the director's stopping rule, none of the notes below is a post-cutoff date or post-1909 music, so each is **disclosed, not rebuilt**.

1. **Same piece twice in pools that are drawn whole.** rag_cakewalk (8 records, all drawn) contains The Entertainer twice:
   `craigsapp__joplin:kern/entertainer` and `pdmx:QmRbzKhmjYeoxdEVnMKNZhWUYntbdvKNR1jnx8ctmTUtj8`, so it gives 8 prompts from 7 pieces.
   minstrel_parlour (12) contains Camptown Races (`pdmx:QmRhthvB...` val and `foster-songs:kern/fostr04` test) and
   Gentle Annie (`pdmx:Qma4kDdp...` and `fostr07`), so it gives 12 prompts from 10 pieces. This is carried over from v1.4.2. The prereg rule is per
   record. *Disclose.*
2. **calib1890 nocturne sits at exactly 5**, the minimum. It is unchanged from run 8 and no further removal is pending. *Disclose.*
3. **Uncredited parts-only cases still in the pools** (kept by the parts-only rule, unchanged from run 8): Telemann Menuet for soprano recorder,
   Purcell Minuet with 3 unnamed parts, Haydn Minuet with 2 unnamed parts, Schubert D.795/5 with the voice labelled `Hautbois`, and Liszt S.270b
   labelled Violoncello. *Disclose.*
4. **"Old Zip Coon -- Reel"** (Ryan 1883) has no `coon_song` tag, because the v1.4.2 rule that checks a title's genre tag against the dance rhythm removed it. It is a calib1890
   minstrel_parlour prompt (drawn whole). It is an 1834 minstrel tune, not a ragtime-era coon song. *Disclose.*
5. **The B0 composer set lost "Scott, James"** with Frog Legs (see (1)). There is no pool effect. *Disclose.*

## Commands (read-only; scratch in $TMPDIR/ptag9/, scripts copied from $TMPDIR/ptag8/)

```
cd busy-brattain-21ebd2/data/build/v2 && sha256sum manifest.json      # + python -I: sha256 of each file read vs manifest["files"]
python3 -I $TMPDIR/ptag9/dump.py $TMPDIR/ptag9/meta.json            # reads val/test.jsonl and calib1890/{val,test}.jsonl by name
python3 -I $TMPDIR/ptag9/a1.py $TMPDIR/ptag9/meta.json              # main vs calib1890/ consistency
python3 -I - (inline)                                               # run-8 vs run-9 meta diff: ids, split, tags, year, experiments, ...
uv run --offline --project busy-brattain-21ebd2/data python -I $TMPDIR/ptag9/wdiff.py work/v2/build_run8/works.parquet build/v2/works.parquet
uv run ... $TMPDIR/ptag9/st.py build/v2/works.parquet <2 ids>       # exclusion reasons
python3 -I $TMPDIR/ptag9/pool.py / poolall.py $TMPDIR/ptag9/meta.json   # counts; 400 pool ids
python3 -I $TMPDIR/ptag9/mxlmeta.py <86 pool .mxl>                  # creators, credits, parts
grep -a -E '^!!!(LAR|ARR|LOR|TRN)' <pool .krn files>
python3 -I $TMPDIR/ptag9/a5.py $TMPDIR/ptag9/meta.json              # calib1890 years and tags
grep -c '"Scott, James"' build/v2/{train,val,test}.jsonl
```

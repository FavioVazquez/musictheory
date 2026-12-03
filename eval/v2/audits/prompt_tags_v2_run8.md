NOT CLEAN (pre-draw, build v2 run 8): one blocking item, the inherited "Frog Legs Rag" with an arranger credit. It sits in the main1909 rag_cakewalk pool, which is drawn whole, so it is certain to become a prompt. Findings 1-7 of the run-4 check are resolved as ruled, and nothing else blocks.

> Redaction note (2026-11-26, for the public release): two contributor names were replaced with neutral labels, "[a PDMX user]" for the arranger credit and "[an OpenScore user]" for the transcriber credit. Nothing else in this report changed.

# Pre-draw tag check, v2 run 8 (leakage-auditor, 2026-11-24)

This re-runs `eval/v2/audits/prompt_tags_v2.md` (run 4) with the same brief and limits. I read metadata only: id, split, experiments, year, tags and composer from the
build's val/test jsonl (I discarded `abc` unread except for the line count prompts.py's continuation filter uses), plus works.parquet,
reference lines (`!!!`) from raw kern, Mutopia .ly header fields, ABC tune header fields (`T/Z/N/C/R/B`, not the
music) and MusicXML identification/credit/part-name elements. I ran no feature, detector (H1-H6), classifier, trend
code or `mteval.prompts.draw`; the pool filter is reimplemented.

**Scope breach (disclosed):** while looking for the "13 Parratt chorale" records, one command
(`grep -i -h parratt build/v1.4.2/*.jsonl | head -20`) also matched v1.4.2's `text_train.jsonl`/`text_val.jsonl`. It
printed the id, tags and experiments of 20 text documents (no text) before the pipe closed. I read nothing else from text_*
files, and nothing from them is used below. The Parratt records were then found in works.parquet. Every other command named
the score files explicitly.

## Inputs verified

- `busy-brattain-21ebd2/data/build/v2/manifest.json`: sha256 `7de963dc958011b4c669e9cd03138d5f3e29504295d02c516acd6e350a3ed9f0` (matches).
  The freeze commit 93022486 exists ("data v2 FROZEN, run 8 ... bytes unchanged"). The manifest's own `git_head` is the
  build-code commit cc4a94db.
- Each of these matches its manifest entry: val.jsonl (0a8881a0f415...), test.jsonl (f60d9a93abbc...), train.jsonl (6a3061e8decb...),
  works.parquet (111306dc6574...), calib1890/val.jsonl (495315549563...), calib1890/test.jsonl (ba9f809da7bd...) and
  calib1890/train.jsonl (b819e72038ff...). The v1.4.2 comparison files are unchanged since the run-4 check (val 79c0c6f1..., test 7d673bc6...).
- The main files and calib1890/ agree. 1,540 main val/test records list `calib1890`; the same 1,540 ids are in
  calib1890/{val,test}.jsonl, with the same split, tags and year (0 mismatches).
- Population: 2,049 val+test (val 937, test 1,112). 1,516 are in v1.4.2 and 533 are new (val 246, test 287).
  works.parquet `v2_new` agrees (533).

## (a) Run-4 findings 1-7: resolved as ruled

| run-4 # | record(s) | run-8 state | ok |
|---|---|---|---|
| 1 | `pdmx:QmcxDHBR3ySA7KBekky1THeWZD4V64kb9f8WAJZn7kyxhU` Abel minuet, `Adap.: A. Adanero` | set excluded, reason `arrangement credit (credit text): Adap.: A. Adanero` | yes |
| 2 | `pdmx:QmdLc2evqhNAmuyUBAVJMLDiaCgJ3SoyXv6yvkd1wC7JPd` Chopin op.9/2 for flute and piano, and `pdmx:QmWmntnB5uPWizDYdQVhCuxwrPV1AWcD3LCtF6HVgmJN3N` Schumann "Merry Peasant" for cello | both excluded: `found arrangement: re-scoring: original piano; file flute, piano` / `... file cello, piano` | yes |
| 3 | mendelssohn-choral-works (collection-level `!!!AGN: Choral`) | 0 of 28 carry `chorale`. The 3 val records now have tags `[first_pub_unknown]`. schubert-dances: 14 of 62 keep `waltz` (D.969 "12 Valses nobles" 10, D.779 4, both named by `!!!OPR`), so **48 lose it**, including the 4 val/test D.365/D.790 records | yes |
| 4 | Danza Alta `pdmx:QmdB4jmG...`, Durante `pdmx:QmYUdo6n...`, Beethoven op.130/4 `craigsapp__beethoven-string-quartets:kern/quartet13-4` | none carries `danza`. The only `danza` record left in the build is Cervantes "Los tres golpes (Danzas cubanas)" (train), which is the genre | yes |
| 5 | Radetzky March for winds `pdmx:QmWCvH2n...`, BWV 812 menuets for harp `pdmx:QmVFhp6P...` | both excluded as found re-scorings (original orchestra / keyboard) | yes |
| 6 | Scriabin op.5/2 `craigsapp__scriabin:op05/scriabin-op05_no02` | year 1893 (Jurgenson plate 18915), experiments `[main1909]`. It is in the main1909 nocturne pool only. Composer birth/death are still null (cosmetic) | yes |
| 7 | Eggers Guitar-Skole (Carulli no.1, no.6, no.20; Coste no.10) | year 1900 (Det Nordiske Forlag, plate N.F. 3876), all 4 `[main1909]` only | yes |
| 8 | plain edition credits | **confirmed: 346 = train 315, val 13, test 18** (same regex as run 4, re-run on the 3,576 admitted new PDMX). Kept by ruling | yes |

## (b) Arranger, adapter and "for <instrument>" credits in the B/B0 pools (old and new)

I checked all 402 distinct val/test records in any pool of either experiment and arm, by format:

- **PDMX (11; 7 new, 4 old):** creator, credit and part-name elements. One arranger credit, the Frog Legs Rag (below).
  0 records with a "for <instrument>" credit. None is in `found_arrangements.csv`. None has a `rescoring_review.csv` row,
  because their titles name no scoring. Among all 3,576 admitted new PDMX, 12 "for <instrument>" credits remain (train
  11, test 1), and all 12 have review verdict MATCH. None is in a pool.
- **Frog Legs Rag (the data lane's question):** `pdmx:QmP459Gg8em3qE6QpfaoCogABdTCaPp16WSM2ZP41nUu4o`, a v1.4.2 record in test,
  experiments main1909, tags rag. Its MusicXML has `<creator type="arranger">[a PDMX user]</creator>`, composer James
  Scott, one `Piano` part, 89 measures.
  - **Is it an arrangement under FRAME (a1)?** By the letter, yes. "Any arrangement ... credit" is read completely, and
    the v2 screen's first test is "any non-empty `<creator type="arranger">`" (sources_pdmx_v2.py, B1 comment).
    A new v2 admit with this credit would be excluded. It stays only because v1.4.2 records are not re-screened
    (BUILD_REPORT section 8).
  - **Is it in the pool?** Yes, the main1909 B rag_cakewalk pool; it is not in calib1890, where the category is excluded.
    That pool has 9 eligible records against n = 20, so **all 9 are drawn and Frog Legs is certain to be a prompt**.
  - **Can this audit settle it?** No. The data lane suggests checking it against the 1906 Stark edition, but that needs a
    note-level comparison, which the section 2 gate and this brief forbid. The scoring matches the original (piano solo),
    so it is not a re-scoring. Whether the arranger changed the notes is unknown.
  - **Blocking**, because rag_cakewalk is the ingredient category closest to jazz. Options: (i) exclude it, consistent
    with FRAME (a1) for new PDMX. The pool goes 9 -> 8, still >= 5, and the build and manifest change. (ii) A director-authorised
    human comparison with the Stark 1906 print before the draw.
- **OpenScore Lieder (77, old):** 57 carry `creator[arranger]`, but every one reads `Transcribed [by <user>] from IMSLP #<n>`
  (or "from the original manuscript"), except one bare `Transcribed by [an OpenScore user]`. These are encodings of a named
  period scan, not arrangements. Part names (disclose; neither is a credit, and both are kept by the parts-only rule):
  - `openscore-lieder:Schubert,_Franz/Die_sch#U00f6ne_M#U00fcllerin,_D.795/5_Am_Feierabend/lc4985924` has parts
    `Hautbois`, `Piano` (voice part labelled oboe; B0 lied, p = 20/91).
  - `openscore-lieder:Liszt,_Franz/3_sonetti_di_Petrarca,_S.270b/2_Pace_non_trovo/lc30065840` has parts `Violoncello`,
    `Piano`, `Ossia più facile` (main1909 B0 lied).
  - Voice and guitar: Zumsteeg `.../1_Des_Kaufmanns_Liebeswerbung/lc6158642` and Farrenc `.../Le_berger_fid#U00e8le/lc6598368`.
    Period guitar accompaniments, no credit.
- **Kern (133, old and new):** 0 `!!!LAR`/`!!!ARR`/`!!!TRN`. Edition credits only:
  - `!!!LOR: Durand 1915, plates 9327/9328, Paul Dukas, ed.` plus `!!!PED: Dukas, Paul` on the three
    `craigsapp__beethoven-piano-sonatas:kern/sonata{01-3,07-3,20-2}` (B0 minuet in both experiments; tagged
    `post_cutoff_edition`).
  - `!!!EED` encoder names. Two humdrum schubert-songs (schub30, schub35) are partly taken "from an edition for medium
    voice", which is a transposition.
  - Edition credits stay by ruling. In all, 54 pool records carry `post_cutoff_edition`: DDMAL and bach-370 (B&H/Dörffel,
    edition_year 1940) 27, Slave Songs (Brinkmann digital edition 2007) 24, and the Dukas 1915 Beethoven 3.
- **Mutopia (8, new):** `arranger = ""` or absent in each. `mutopiainstrument` matches the original: Handel Deidamia
  Marche for trumpets, horns, kettledrum, strings and continuo, from the HG Bd. 94 (1885); Mozart KV453a piano
  (autograph); Beethoven WoO82 piano (B&H 1862-65); Haydn XVI:28 harpsichord/piano (Peters 1880s); Sor op.2/4 guitar
  (Simrock). The Eggers items are guitar settings as published in 1900.
- **music21 ABC (149: Ryan 71, O'Neill 47, Aird 31):** `Z:` lines are digitiser credits only (Jack Campin 2009, Trish
  O'Neil, Ray Davies, Bob Safranek, John Chambers, John B. Walsh ...). `N:` lines are source notes. There are no
  arranger or adapter fields. Prompt headers keep only X/M/L/K/V, so none of this reaches the model.
- **Uncredited, scoring visible only in part names (new PDMX; disclose, kept by the parts-only rule unless found):**
  - `pdmx:Qme9CviVUzPHGAq5Smh86kggKNBvR2z1v3m3k5wPV2Ez4T` Hasse "Marsch aus Ezio", one `Klavier` part, from an opera
    (B march in both experiments, p = 20/31). If it is a keyboard reduction of the orchestral march, the reduction
    ruling excludes it. The data lane should look it up.
  - `pdmx:QmTDuoKdJmJPJfhyphSRgetGrK7s56ePUsKKu986D2VV63` Telemann Menuet, `Soprano Recorder`.
  - `pdmx:QmUU8bnbG2i4TTxvpzBvZ8M27QtLWkjoSPVJxbRtG3v9Zs` Purcell Minuet, 3 unnamed parts.
  - `pdmx:QmYXJmR4hmdQnkMgMbm78CeQRhzKTAwwNfySsWcBaZGNqf` Haydn Minuet, 2 unnamed parts.

## (c) Tag changes on v1.4.2 records

- **v1.4.2 val+test (1,516 records):** 0 changes to tags, year, experiments, composer or split. 0 records are missing from v2.
- **All 16,560 v1.4.2 records:** exactly 1 change, `craigsapp__beethoven-string-quartets:kern/quartet13-4` (op.130/4
  "Alla danza tedesca", train), whose tags go from `[danza]` to `[]`. It is in train, so no pool changes membership.
- **The "13 Parratt chorale" removals:** these are `openscore-lieder:Parratt,_Walter/Choral_Songs_in_Honour_of_Her_Majesty_Queen_Victoria/...`.
  works.parquet has them with set `excluded` (no split), and none is in any v1.4.2 or v2 train/val/test file (0 hits
  by id in the six score files). So the removal changes no pool.

## (d) Counts on run 8 (pool as prompts.py defines it)

The pool rule is the same as in run 4. A body of >= 9 lines counts as eligible; 8 lines depends on the pickup and applies to
1 old chorale only. "After" applies the scarcest-first and one-record-per-arm rules.

| experiment | arm | category | old | new | after | drawn |
|---|---|---|---|---|---|---|
| main1909 | B | spiritual | 24 (+1 too short) | 0 | 24 | 20 |
| main1909 | B | march | 32 | 3 | 31 (4 Joplin rag+march go to rag_cakewalk) | 20 |
| main1909 | B | rag_cakewalk | 9 | 0 | 9 | 9 (short; incl. Frog Legs) |
| main1909 | B | hornpipe_reel | 124 | 0 (Whinham Wet Day: 5 lines) | 123 (Old Zip Coon goes to minstrel_parlour) | 20 |
| main1909 | B | minstrel_parlour | 12 | 0 | 12 | 12 (short) |
| main1909 | B | habanera_danza | 0 | 0 | 0 | dropped (0 < 5) |
| main1909 | B0 | chorale | 26 (+1 pickup-dependent) | 1 | 27-28 | 20 |
| main1909 | B0 | minuet | 22 | 7 | 29 | 20 |
| main1909 | B0 | waltz | 16 | 4 | 20 | 20 |
| main1909 | B0 | lied | 92 | 0 | 91 (Reichardt Notturno goes to nocturne) | 20 |
| main1909 | B0 | mazurka | 29 | 0 | 29 | 20 |
| main1909 | B0 | nocturne | 3 | 3 | 6 | 6 (short) |
| calib1890 | B | spiritual | 24 (+1) | 0 | 24 | 20 |
| calib1890 | B | march | 28 | 3 | 31 | 20 |
| calib1890 | B | rag_cakewalk | - | - | - | excluded |
| calib1890 | B | hornpipe_reel | 77 | 0 | 76 | 20 |
| calib1890 | B | minstrel_parlour | 12 | 0 | 12 | 12 (short) |
| calib1890 | B | habanera_danza | 0 | 0 | 0 | dropped |
| calib1890 | B0 | chorale | 26 (+1) | 1 | 27-28 | 20 |
| calib1890 | B0 | minuet | 22 | 6 | 28 | 20 |
| calib1890 | B0 | waltz | 15 | 1 | 16 | 16 (short) |
| calib1890 | B0 | lied | 81 | 0 | 80 | 20 |
| calib1890 | B0 | mazurka | 25 | 0 | 25 | 20 |
| calib1890 | B0 | nocturne | 3 | 2 | 5 | 5 (exactly at min 5) |

The new records in the pools are:
- march: Hasse Ezio, Handel Deidamia, Mozart KV453a.
- chorale: Schiørring 091.
- minuet: Beethoven WoO82, Haydn XVI:28, Sor op.2/4, Haydn (PDMX), Telemann (PDMX), Purcell (PDMX), plus Coste/Eggers
  (main1909 only).
- waltz: Schubert D.969/5, plus Carulli/Eggers no.1 and no.6 and Granados (main1909 only).
- nocturne: Field 10 and 11, plus Scriabin op.5/2 (main1909 only).

Every pool with fewer than 20 records is drawn whole: rag_cakewalk, minstrel_parlour, nocturne and calib1890 waltz. Per the
prereg, these short pools and the dropped habanera_danza follow the unchanged rule. calib1890 nocturne sits exactly at
min_prompts_per_category. One more record lost there before the draw would drop the category for calib1890.

## (e) Changes to the pools since run 4

- **Left val/test (13):**
  - To train: Danza Alta (test), Chopin Nocturne posth. C♯ minor `pdmx:QmYpFcJ2...` (test), Gastoldi "La sirena"
    `pdmx:QmQi7bsP...` (val).
  - Excluded as re-scorings or credits: Abel, Chopin op.9/2 flute, Radetzky, BWV 812 harp, Merry Peasant cello,
    Gymnopédie 1 guitar, K.622 for B♭ clarinet, Bach flute sonata on 2 flutes, "It Is Well" TTBB+organ, and "La
    Sirena (for 3-part recorder)".
  - BWV 1068 Air (voice and piano, `pdmx:QmQsXfKCGmLtvSEDye3fVirUZnAwNBHZqyFc7dTvs8QypQ`): moved train -> val in run 7,
    now excluded, and absent from train/val/test.
- **Entered val/test (2), both in pools:** Purcell Minuet `pdmx:QmUU8bnb...` (test; B0 minuet in both experiments,
  p = 20/29 or 20/28) and Schubert D.969/5 `WolfgangDrescher__schubert-dances:kern/969-05` (test; tag waltz from
  `!!!OPR: 12 Valses nobles`; B0 waltz, drawn with certainty in calib1890 (16 <= 20) and in main1909 (20 = 20)).
- **Changed in place (12):** 3 Mendelssohn lose chorale; 4 Schubert D.365/D.790 lose waltz; Scriabin 1890 -> 1893 and
  leaves calib1890; 4 Eggers Guitar-Skole 1841/1883 -> 1900 and leave calib1890. The `first_pub_unknown` tag is
  dropped where a date was found.
- **Pool effects:** habanera_danza 1 -> 0. Nocturne 8 -> 6 (main1909) and 8 -> 5 (calib1890). Minuet 30 -> 29 / 28.
  Waltz 23 -> 20 / 21 -> 16. Chorale 30-31 -> 27-28. March 36 -> 35 (main1909) and 32 -> 31 (calib1890).

## Notes (non-blocking)

1. **Same piece twice in a drawn-whole pool** (carried over from v1.4.2; the prereg rule is per record). In rag_cakewalk,
   The Entertainer appears as `craigsapp__joplin:kern/entertainer` (test) and as `pdmx:QmRbzKhmjYeoxdEVnMKNZhWUYntbdvKNR1jnx8ctmTUtj8` (test).
   In minstrel_parlour, Camptown Races appears as `pdmx:QmRhthvB...` (val) and `humdrum-tools__foster-songs:kern/fostr04` (test), and Gentle Annie as
   `pdmx:Qma4kDdp...` (test) and `fostr07` (test). Both pools are drawn whole, so rag_cakewalk yields 9 prompts from 8
   pieces and minstrel_parlour 12 prompts from 10, in each experiment where the category runs.
2. `music21-corpus:ryansMammoth/OldZipCoonReel_A#0` ("OLD ZIP COON -- REEL", Ryan 1883) carries `minstrel_song`, `reel` and
   `title_genre_tag_rejected`, with no `coon_song`. The v1.4.2 rule (build_scores.py, the title genre tag must agree
   with the dance rhythm `R:reel`) removed it. So it is eligible for calib1890 minstrel_parlour, which is drawn whole. It
   is an 1834 minstrel tune, not an 1890s ragtime-styled coon song, so the exclusion's rationale does not apply. Disclose it.
3. BUILD_REPORT section 8 still lists "Gymnopedie No.1 for guitar" among the uncredited arrangements that stay, but
   `pdmx:QmcFBzALeyKNzMb3vkhT4WmUAyHRZeA7Ke8eTn1WPSdStZ` is excluded in run 8 (found re-scoring). The text is stale.
4. Kept and outside the pools: `pdmx:Qmd2vMK1FxjZ2B6hZmtnqQZgMLLCg6XsXvHhW3u46tcWWm` Adoramus te (TTBB) (test; review UNSURE) and "O Sole
   Mio 2016" (test). Both are disclosed in BUILD_REPORT.
5. B0 composer rule: the rag composer set is unchanged (Botsford; Joplin, Scott; Mills, Kerry; Scott, James). 0 new pool
   records are by them. calib1890: all 1,540 candidates are dated <= 1890, with 0 rag, cakewalk or coon_song tags.

## What clears the draw

- Frog Legs Rag: a director ruling, either exclude `pdmx:QmP459Gg8em3qE6QpfaoCogABdTCaPp16WSM2ZP41nUu4o` (FRAME (a1) arranger credit) or authorise a
  human note-level check against the Stark 1906 print. If it is excluded, re-confirm the main1909 rag_cakewalk count
  (8) on the new manifest.
- Optional, before the pin: look up the Hasse "Marsch aus Ezio" Klavier part (reduction ruling).

## Commands (read-only; scratch in $TMPDIR/ptag8/, scripts copied from the run-4 set in $TMPDIR/ptag/)

```
cd busy-brattain-21ebd2/data/build/v2 && sha256sum manifest.json   # + python -I hashing each file read against manifest["files"]
python3 -I $TMPDIR/ptag8/dump.py $TMPDIR/ptag8/meta.json          # metadata of v2 val/test and calib1890/, v1.4.2 id lookup
python3 -I $TMPDIR/ptag8/a1.py $TMPDIR/ptag8/meta.json            # population, main vs calib1890/ consistency
python3 -I $TMPDIR/ptag8/a4.py $TMPDIR/ptag8/meta.json            # v1.4.2 val/test field diff; inline script for all 16,560 v1.4.2 records
uv run --offline --project busy-brattain-21ebd2/data python -I $TMPDIR/ptag8/wp2.py build/v2/works.parquet ...   # works join
python3 -I $TMPDIR/ptag8/pool.py / poolall.py $TMPDIR/ptag8/meta.json   # counts table; all 402 pool ids with sources
python3 -I $TMPDIR/ptag8/mxlmeta.py <88 pool .mxl>; <4 old PDMX val/test .mxl>   # creators, credits, part names
grep -a '^!!!' <133 pool .krn>                                    # LAR/ARR/TRN/LOR/PED/EED/ONB
grep -E '(arranger|source|mutopiainstrument|date)' MutopiaProject ftp/<8 pool pieces>/*.ly
python3 -I $TMPDIR/ptag8/abchdr.py poolids.json <music21 corpus>  # ABC header fields of 149 pool tunes
python3 -I $TMPDIR/ptag8/credscan.py $TMPDIR/ptag8/pdmx_all.txt   # 3,576 new PDMX admits: edition 346 (315/13/18), for-<instrument> 12
uv run ... $TMPDIR/ptag8/{st,left,cnt,parratt,b1068}.py           # status of run-4 ids, run-4 -> run-8 moves, tag counts
```

NOT CLEAN (pre-draw): 2 PDMX records in the B0 pools have arrangement or version credits that FRAME (a1) excludes, and 3 secular Mendelssohn part-songs carry `chorale` because the whole collection was tagged. No post-1909 genre, tag or title was found in any arm's pool. The calib1890 and B0 rules hold. Four small data-lane fixes clear the draw.

# Pre-draw tag check, v2 arm B / B0 prompt lists (leakage-auditor, 2026-11-24)

Scope: prereg.json `prompts_v2.tag_check`. I read metadata only: id, split, experiments, year, tags and composer from
the build's val/test jsonl (the `abc` field was popped unread, apart from the line count that prompts.py's
continuation filter uses); title, edition and source from works.parquet; reference lines (`!!!`) from the raw kern headers;
header fields from the Mutopia .ly files; and identification/credit/part-name elements of the PDMX .mxl files. I did
not open any text_* file. I did not import or run any feature, detector (H1-H6), classifier, trend code or
`mteval.prompts.draw` (draw calls `parse_abc`/`first_bars` on the ABC), so the pool filter was reimplemented.

## Inputs verified

- `busy-brattain-21ebd2/data/build/v2/manifest.json`: sha256 c3f19c5ff707d3efbda942c400a536034379d0c18a960dae874aaa12f793f9f4 (matches).
- The sha256 of each of val.jsonl (6e7f59da...), test.jsonl (ef990921...), works.parquet (049b5c66...), calib1890/val.jsonl
  (8b17f6d5...) and calib1890/test.jsonl (4dd817c3...) equals its manifest entry.
- v1.4.2: val.jsonl 79c0c6f1..., test.jsonl 7d673bc6... (manifest.json e7d4f99b...).
- Prompt rule: `eval/v2/prereg.json` `prompts` and `prompts_v2`; draw code `eval/src/mteval/prompts.py`.

## Population

- v2 val+test: 2,060 records (val 942, test 1,118). 1,516 ids are in v1.4.2: val stays val, test stays test, and
  tags, year, experiments and composer are identical for all 1,516 (0 differences). **544 are new** (val 251, test 293),
  and works.parquet's `v2_new` agrees (544). None of the new ids is in v1.4.2 train either.
- New works by source: PDMX 346, Mutopia 123, lassus-tricinium 56, schubert-dances 4, OMR 4, mendelssohn-choral 3,
  lassus-bicinia 2, tchaikovsky-seasons 2, chaminade 1, schiorring 1, schumann-kinderszenen 1, scriabin 1.
- Only 30 new val/test records carry a category tag: minuet 8, waltz 7, nocturne 5, chorale 4, march 4, danza 1,
  hornpipe 1. None carries spiritual, rag, cakewalk, reel, minstrel_song, parlour_song, habanera, lied, mazurka or
  coon_song.
- The main files and calib1890/ agree. 1,556 main val/test records list `calib1890`, and the same 1,556 ids are in
  calib1890/{val,test}.jsonl, with the same split, tags and year (0 mismatches). prompts.py reads the main files, so
  this agreement matters.

## Eligible counts (pool as prompts.py defines it)

The pool is: the experiment's val+test records with abc, a category tag, year <= max_year, and none of the excluded
tags. B0 also drops ingredient tags and the composers {Botsford, George; Joplin, Scott; Mills, Kerry; Scott, James}.
On top of that, the record needs >= 4 (+1 pickup) + 4 body lines. A body of 9 or more lines is counted eligible, 8 lines
depends on the pickup, and 7 or fewer is too short. "After order" applies the scarcest-first rule and the
one-record-per-arm rule.

| experiment | arm | category | old | new | after order | drawn n | new records in pool |
|---|---|---|---|---|---|---|---|
| main1909 | B | spiritual | 24 (+1 too short) | 0 | 24 | 20 | - |
| main1909 | B | march | 32 | 4 | 32 (4 Joplin rag+march go to rag_cakewalk first) | 20 | Radetzky (PDMX), Hasse Ezio (PDMX), Handel Deidamia, Mozart KV453a |
| main1909 | B | rag_cakewalk | 9 | 0 | 9 | 9 (short) | - |
| main1909 | B | hornpipe_reel | 124 | 0 (Whinham Wet Day: 5 lines, too short) | 123 | 20 | - |
| main1909 | B | minstrel_parlour | 12 | 0 | 12 | 12 (short) | - |
| main1909 | B | habanera_danza | 0 | 1 | 1 | **dropped** (1 < 5) | de la Torre Danza Alta |
| main1909 | B0 | chorale | 26 (+1 pickup-dependent) | 4 | 30-31 | 20 | 3 Mendelssohn part-songs, Schiørring 091 |
| main1909 | B0 | minuet | 22 | 8 | 30 | 20 | Beethoven WoO82, Coste/Eggers, Haydn XVI:28, Sor op.2/4, Haydn (PDMX), **Abel (PDMX)**, Telemann (PDMX), Bach BWV812 harp (PDMX) |
| main1909 | B0 | waltz | 16 | 7 | 23 | 20 | 4 Schubert D365/D790, 2 Carulli/Eggers, Granados 1900 |
| main1909 | B0 | lied | 92 | 0 | 91 (1 lied+nocturne record goes to nocturne) | 20 | - |
| main1909 | B0 | mazurka | 29 | 0 | 29 | 20 | - |
| main1909 | B0 | nocturne | 3 | 5 | 8 | 8 (short: every one drawn) | Scriabin op.5/2, Field 10, Field 11, Chopin n.20, **Chopin op.9/2 flute+piano** |
| calib1890 | B | spiritual | 24 (+1) | 0 | 24 | 20 | - |
| calib1890 | B | march | 28 | 4 | 32 | 20 | same 4 as main1909 |
| calib1890 | B | rag_cakewalk | - | - | - | excluded | - |
| calib1890 | B | hornpipe_reel | 77 | 0 | 76-77 | 20 | - |
| calib1890 | B | minstrel_parlour | 12 | 0 | 12 | 12 (short) | - |
| calib1890 | B | habanera_danza | 0 | 1 | 1 | **dropped** | de la Torre Danza Alta |
| calib1890 | B0 | chorale | 26 (+1) | 4 | 30-31 | 20 | as main1909 |
| calib1890 | B0 | minuet | 22 | 8 | 30 | 20 | as main1909 |
| calib1890 | B0 | waltz | 15 | 6 | 21 | 20 | as main1909 minus Granados (1900) |
| calib1890 | B0 | lied | 81 | 0 | 80 | 20 | - |
| calib1890 | B0 | mazurka | 25 | 0 | 25 | 20 | - |
| calib1890 | B0 | nocturne | 3 | 5 | 8 | 8 (every one drawn) | as main1909 |

Expected new prompts per experiment are about 2.5 march, 2.6 chorale, 5.3 minuet, 6.1 (main) / 5.7 (calib) waltz, and
exactly 5 nocturne. Category concentration in main1909 (old and new together): spiritual 24/24 Slave Songs 1867;
minstrel_parlour 9/12 Foster; rag_cakewalk 7/9 craigsapp Joplin; hornpipe_reel 118/124 Ryan and O'Neill; chorale 26/31
DDMAL Bach; nocturne 4/8 PDMX. The first four are unchanged from v1.4.2 and were reported in the phase-one audit.

## Findings

| # | sev | what | where / ids | evidence | fix |
|---|---|---|---|---|---|
| 1 | medium, **blocking** | A credited adaptation was admitted, against FRAME (a1) "any arrangement, transcription, adaptation or version credit" | `pdmx:QmcxDHBR3ySA7KBekky1THeWZD4V64kb9f8WAJZn7kyxhU` (Abel, Minuet; val; both experiments; B0 minuet pool, drawn with p = 20/30) | MusicXML credit-words `Adap.: A. Adanero`; parts `Violonchelo 1`, `Violonchelo 2`. `_ARR` (data/src/mtdata/sources_pdmx.py:76) matches `adapt` but not `Adap.` | exclude the record; add `\badap\.` (and `adapt`/`adap.` in Spanish/Italian credits) to the credit screen; re-run that screen over all PDMX admits (1 hit among the 3,670 new admits) |
| 2 | medium, **blocking** | A version credit on a piano-solo work was admitted | `pdmx:QmdLc2evqhNAmuyUBAVJMLDiaCgJ3SoyXv6yvkd1wC7JPd` (Chopin, Nocturne op.9 no.2; test; both experiments; B0 nocturne pool, which is drawn in full, so it **will** be a prompt) | credit-words `for Flute and Piano`; parts `Flute`, `Piano`. `_ARR_MORE`'s `for (...)` list (sources_pdmx_v2.py:55-57) has organ/brass/band/sax/guitar/ukulele/wind/clarinet quartet/quartet, not flute, cello or violin | exclude the record. Hand-review the other `for <instrument>` credits among new PDMX admits: 22 regex hits (train 18, test 4), several of them original scorings (Nielsen op.2 for oboe, Mozart K.622), but also Schumann "The Merry Peasant" `For Cello & Piano` (`pdmx:QmWmntnB5uPWizDYdQVhCuxwrPV1AWcD3LCtF6HVgmJN3N`, test), a piano piece |
| 3 | medium, **blocking** | Whole-collection `chorale` tag: secular four-part Lieder tagged as chorales (the same pattern as phase one's Slave Songs `spiritual`) | val: `WolfgangDrescher__mendelssohn-choral-works:kern/100-3-fruehlingslied`, `.../48-2-die-primel`, `.../59-2-fruehzeitiger-fruehling` (B0 chorale pool, each p = 20/30-31). All 28 new records from this repo carry `chorale` (train 19, val 3, excluded 6) | raw headers: `!!!OPR: Vier vierstimmige Lieder` / `Sechs vierstimmige Lieder`, `!!!AGN: Choral` (German for choral/choir music, not chorale). The `\bchoral\b` pattern (data/src/mtdata/tags.py:30) and `_AGN["choral"] = "chorale"` (tags.py:47) map it to chorale | drop `chorale` from WolfgangDrescher/mendelssohn-choral-works (no other control tag fits; part-songs are not `lied` in the solo-song sense). Keep Schiørring 091 (`!!!AGN: chorale`, `!!!OPR@@DA: Choral-Bog`, a hymn-tune book: correct). `88-5-deutschland` (train) also has `march` |
| 4 | low | Title-regex genre error: Renaissance alta dance tagged `danza` (the ingredient category means the Caribbean danza) | `pdmx:QmdB4jmGuf9j5Ni8bvA2Pp8ri8imzAcqJkqPhuMAvviBQs` (Francisco de la Torre, Danza Alta, year 1504 by death bound; test; both experiments) | title `Francisco de la Torre - Danza Alta`; parts `Dulcian`, `Horn in C`, `Horn in C` (a modern scoring, uncredited, kept by the Q4 ruling). habanera_danza has 1 eligible record < 5 in both experiments, so **the category is dropped and the draw is unaffected** | remove `danza`. Same error in train: `pdmx:QmYUdo6nVJHwnyfn1NTJazvud55Uw8pyy7P1z6agQMi4GY` Durante "Danza danza fanciulla gentile" (an aria; "danza" is the verb). Metadata only, but it moves tag shares |
| 5 | low | Uncredited arrangements in ingredient/control pools (kept by the director's Q4 ruling; disclose in per_source_report) | `pdmx:QmWCvH2nnDn4axGgPm8GKeXw8H2zrSaCUZsoKKTJXZX5aY` Radetzky March (val; B march, p = 20/32), parts `Flute`, `B♭ Clarinet` x2, for an orchestral original; `pdmx:QmVFhp6PziYY2Lkf1SpS4h7toiLM1TzrtRoyYDJXy6Yof5` BWV 812 Menuets, part `Harp` (test; B0 minuet) | MusicXML part-list | none required; list them in the prompt summary |
| 6 | low | Weak date at the calib1890 boundary, drawn with certainty | `craigsapp__scriabin:op05/scriabin-op05_no02` (Nocturne op.5 no.2; test; B0 nocturne in both experiments, pool drawn in full) | `!!!ODT: 1890` (composition), `!!!PED: P. Jurgenson`, no publication year; composer_birth/death null (Scriabin 1872-1915). It meets the prereg rule (`year` <= 1890) | fact-checker: Jurgenson first-edition year. Fill birth/death |
| 7 | low | Anthology date unknown | `mutopia:CarulliF/guitar-skole-no-01/...:mvt1`, `...-no-06/...:mvt1` (waltz), `mutopia:CosteN/guitar-skole-no-10/...:mvt1` (minuet, title `Menuett, fra det 17de Aarhundrede`, i.e. Coste's or the compiler's setting of a 17th-century minuet) | .ly `source = "Guitar-Skole af A. Eggers, The Royal Library ... Copenhagen"`; year is the composer's death (1841 / 1883); `mutopiadate`/date empty | fact-check the Eggers Guitar-Skole publication year (must be <= 1890 for calib1890) |
| 8 | medium (build, not prompts) | Modern editor credits pass the PDMX screen, though BUILD_REPORT.md:122-124 says the director's B1 ruling includes "modern early-music editors" | 346 new admitted PDMX records match `edited by / editor: / this edition / edition by` (train 314, val 14, test 18), mostly `Editor : André Vierendeels (dd/mm/yy)` (2008-2015, one `October 1959`), `This edition by Edmund Gooch released into the public domain, <2010-2012>`, `Edited by L. Jones May 2010`. 102 have a 1910-2029 year in a credit (some are life dates such as Fauré 1845-1924). None is in a prompt pool | `_COPY` (sources_pdmx_v2.py:58) catches an editor only when the notice says copyright/©. The regex count includes a few false positives (e.g. "in this edition" in notes) | director ruling: either exclude credited modern editions (a build change and a new manifest) or reword BUILD_REPORT section 4 to say only editor notices with a copyright are excluded |
| 9 | low | Held-out records whose titles point to modern versions (not in any pool) | `pdmx:QmW3NzBK5GDNyZWd76vhwvoC3psCERnZPNXek16ADM3pDw` "O Sole Mio 2016" (test, main1909, parts `Stemme`, `Vokal`, `Part_1`); `pdmx:Qmd2vMK1FxjZ2B6hZmtnqQZgMLLCg6XsXvHhW3u46tcWWm` "Adoramus te Christe (TTBB)"; `pdmx:QmcFBzALeyKNzMb3vkhT4WmUAyHRZeA7Ke8eTn1WPSdStZ` "Gymnopédie No. 1 Guitar" (part `Violão`) | works.parquet titles and MusicXML parts | kept by Q4; disclose |

## Checks that passed

- **Post-1909 material in tags or titles of the new works:** 0 titles match jazz, blues, swing, rag(time), cakewalk,
  tango, fox-trot, one-step or two-step. No new record carries `post_cutoff_edition` and none has `proto_blues`. The new
  main1909 maximum year is 1909 (Bartók 1908/1909 imprint and "Abschied" 1909 are outside every pool). No new record
  has a null year or composer.
- **Tags of the other new pool records are plausible from their own metadata.** Schubert D365/D790 have `!!!AGN:
  Walzer` (titles are empty in works.parquet, 4 records). Then: Beethoven WoO 82 (Mutopia date 1785), Haydn Hob.XVI:28 Menuetto, Sor op.2/4
  Menuetto, Handel Deidamia Marche (1740), Mozart KV 453a Marche funèbre (1784), Hasse Ezio Marsch, Field Nocturnes 10
  and 11, Chopin Nocturne C♯ minor op. posth., Telemann Menuet, Haydn Minuet, Granados Valses poéticos no.5 (A4 imprint
  1900, main1909 only), Schiørring Choral-Bog 91.
- **calib1890 (item 3):** all 1,556 candidate records (main files filtered on `experiments`, and calib1890/ files) have
  year <= 1890 (max 1890; 0 null) and 0 carry rag, cakewalk or coon_song. Of these, 517 are new, max year 1890. The
  new ones dated 1881-1890 are: QmUiRCnF (1881), Coste/Eggers (1883), Çiuri çiuri (1883), Wagner WWV 84 (1883), Johnnie
  Gibb (1888), Skinner Cameron Highlanders (1888), Gymnopédie 1 (1888), Scriabin op.5/2 (1890) and Debussy Mandoline
  (1890).
- **B0 control rule (item 4):** the code matches prereg `control_rule`. It drops records carrying any ingredient tag, and
  works by any composer with a rag/cakewalk-tagged work in build train/val/test. That composer set is Botsford,
  George; Joplin, Scott; Mills, Kerry; Scott, James. 0 new records are by them or by a surname variant, and the 2 Joplin
  waltzes in the old pool are excluded by the rule. 0 new control-tagged records carry an ingredient tag. The 6 B0
  candidates with a null composer are all old folk-collection records (Aird, Essen), unchanged since v1.4.2. The
  rag/cakewalk composers in eval_only/reference_post1911 (Blake, Bowman, Handy, ODJB, Joplin) have no record in any val/test
  pool. Note that "anywhere in the build" is implemented as train/val/test only, and that changes nothing here.
- **Within-arm duplicates:** no new pool title repeats an old pool title in the same category (the old Chopin nocturne
  is "Nocturne 1.", the new ones are op.9/2 and C♯ minor posth.). Cross-split span and title-key links were checked by
  the data lane (BUILD_REPORT section 9); I did not recompute them, since that would need note content.

## Tag fixes for the data lane (before the draw)

1. Exclude `pdmx:QmcxDHBR3ySA7KBekky1THeWZD4V64kb9f8WAJZn7kyxhU` (credit `Adap.: A. Adanero`) and add `\badap\.` to the PDMX credit screen.
2. Exclude `pdmx:QmdLc2evqhNAmuyUBAVJMLDiaCgJ3SoyXv6yvkd1wC7JPd` (`for Flute and Piano`) and hand-review the 22 `for <instrument>` credit
   hits, including `pdmx:QmWmntnB5uPWizDYdQVhCuxwrPV1AWcD3LCtF6HVgmJN3N` (`For Cello & Piano`, Schumann op.68).
3. Remove `chorale` from all WolfgangDrescher/mendelssohn-choral-works records (`!!!AGN: Choral` means choir music). Narrow
   `_AGN["choral"]` and the `\bchoral\b` title pattern so they apply only where `OPR`/`OTL` names a chorale or hymn book.
4. Remove `danza` from `pdmx:QmdB4jmGuf9j5Ni8bvA2Pp8ri8imzAcqJkqPhuMAvviBQs` (Danza Alta) and
   `pdmx:QmYUdo6nVJHwnyfn1NTJazvud55Uw8pyy7P1z6agQMi4GY` (Durante aria). This has no draw effect today, but it would
   matter if habanera_danza ever reached 5.
5. Non-blocking, for fact-check: Scriabin op.5/2 first-edition year, plus composer dates; the Eggers Guitar-Skole publication year.
6. Director ruling needed (build-wide, not prompts): the 346 PDMX admits with modern editor credits (finding 8).

Any of fixes 1-4 changes val/test, and with it the manifest. Re-run this check on the new manifest before the draw,
because the seeded sample depends on the exact pool.

## Commands (read-only; scratch in $TMPDIR/ptag/)

```
cd .../busy-brattain-21ebd2/data/build/v2 && sha256sum manifest.json val.jsonl test.jsonl works.parquet calib1890/val.jsonl calib1890/test.jsonl
cd ../v1.4.2 && sha256sum manifest.json val.jsonl test.jsonl
python3 -I $TMPDIR/ptag/dump.py $TMPDIR/ptag/meta.json        # v2 val/test (+calib1890/) metadata, abc popped, body-line count, v1.4.2 id lookup
python3 -I $TMPDIR/ptag/a1.py   $TMPDIR/ptag/meta.json        # old/new split, main vs calib1890/ consistency, new tags and sources
uv run --offline --project .../data python -I $TMPDIR/ptag/wp2.py build/v2/works.parquet $TMPDIR/ptag/meta.json $TMPDIR/ptag/works_vt.json
python3 -I $TMPDIR/ptag/a2.py   $TMPDIR/ptag/meta.json $TMPDIR/ptag/works_vt.json   # every new category-tagged record
python3 -I $TMPDIR/ptag/pool.py $TMPDIR/ptag/meta.json        # pools per experiment x arm x category (old/new)
python3 -I $TMPDIR/ptag/a3.py / a4.py / a5.py / a6.py ...     # title scan, old-record diff, calib1890 years/tags, B0 composers
grep -a '^!!!' raw/github/WolfgangDrescher__mendelssohn-choral-works/kern/{100-3,48-2,59-2}*.krn   # AGN: Choral
grep -n -E '^\s*(source|composer|title|date)' raw/github/MutopiaProject__MutopiaProject/ftp/*/guitar-skole-no-{01,06,10}/*/*.ly
python3 -I $TMPDIR/ptag/mxlmeta.py <pdmx .mxl paths>          # work-title, creators, credit-words, rights, part names
python3 -I $TMPDIR/ptag/credscan.py $TMPDIR/ptag/pdmx_all.txt # all 3,670 new PDMX admits: Adap., editor, for-<instrument>, 1910+ year
```

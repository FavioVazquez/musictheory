CLEAN WITH NOTES (pre-draw, build v2 build 10): no B or B0 pool changes membership, and nothing blocks. Every note is either a disclosure or covered by a recorded director ruling, and none is an open defect. The two records the post-draw audit flagged (the train copy of The Entertainer, and the Camptown copy) are now held out.

# Pre-draw tag check, v2 build 10 (leakage-auditor, 2026-11-24)

This is a narrow re-check against run 9 (`prompt_tags_v2_run9.md`) and the post-draw audit (`prompt_lists_v2.md`), under the
same limits as before:
- I read only metadata of the score files, which I named explicitly (`val.jsonl`, `test.jsonl`, `train.jsonl`,
  `calib1890/{val,test,train}.jsonl`, `works.parquet`).
- From the `abc` field I used only the body-line count that prompts.py's continuation filter uses.
- I also read the MusicXML identification, credit and part-name elements and the Mutopia `.ly` header of the entering
  records.
- I opened no text_* file, ran no feature, detector, classifier or trend code, and did not call `mteval.prompts.draw`.

## Inputs

- `busy-brattain-21ebd2/data/build/v2/manifest.json` has sha256 `9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b`,
  which matches. Freeze commit 45a0dd3e ("data v2 FROZEN, build 10") exists.
- val, test, train, works.parquet and calib1890/{val,test,train} each match their manifest sha256.
- For comparison I used my run-9 metadata dump (`$TMPDIR/ptag9/meta.json`, from manifest 77d81434) and
  `data/reports/v2/build10_diff.csv` (23 rows).
- Main and calib1890/ files agree exactly: 1,532 calib1890 records, with the same ids, split, tags and year.
- Note: the data worktree has an **uncommitted** edit to `data/src/mtdata/scores_v2.py` (after the freeze; its `_wkey`
  no longer exists under that name). Build 10 was made with code a3fff01. For the surname spot-check I used the
  a3fff01 version of `_surname` and `_wkey` (`git show a3fff01:data/src/mtdata/scores_v2.py`), not the working tree.

## (1) Records that entered val/test

Main val+test changed from 2,047 records to 2,041. Exactly 3 entered and 9 left. The remaining 2,038 have 0 changes in
split, tags, year, experiments, composer, license, source, source_path or notes. calib1890 changed from 1,539 to 1,532:
2 entered and 9 left. This matches `build10_diff.csv`; its other 11 rows are train records that are now excluded.

| record | split, experiments | tags | year (source) | credits, arranger, parts | pool? |
|---|---|---|---|---|---|
| `pdmx:Qmaa6zgW92mEVQXRgeDnZEJVkdWMJzJDKx31rgGfC1nMdK` The Entertainer | test, main1909 | `[]` (**no `rag`**) | 1902 (A4 first-publication imprint, IMSLP) | composer `Scot Joplin`; credits "The Entertainer", "Scott Joplin"; no arranger creator; **parts `Capo VII Guitar`, `Classical Guitar` ×2** | none (no category tag) |
| `pdmx:QmevZAwsUJAV5hHisfTJqQFr2gc1nfLsNMcsWQTc8Xjh8b` "Stephen Foster - Camptown Races" | val, main1909 + calib1890 | `[first_pub_unknown]` (**no `minstrel_song`**) | 1864 (composer death bound) | composer Stephen Foster; no arranger; 1 unnamed part, 16 measures (melody line) | none |
| `mutopia:BachJS/BWV606/bwv606:mvt1` "Vom Himmel hoch da komm' ich her" | test, main1909 + calib1890 | `[first_pub_unknown]` | 1750 (death bound) | `.ly`: mutopiainstrument Organ, source "Bach-Album, Ernst H. Wolfram (editor), C. F. Peters", no arranger | none |

None of the three carries a post-1909 date, a post-1909 copyright, or an arrangement or adaptation credit. None of them
carries an ingredient or control tag, so none enters a pool.

## (2) Pools: unchanged

- The 400 distinct pool records (both experiments, both arms) are the same ids as in run 9. 0 entered, 0 left, and
  0 changed category membership.
- None of the 9 records that left val/test (BWV 610, 614, 632, 655, 720, 938; Geminiani; Susato "La mourisque";
  "Christ lag in Todesbanden") carried a category tag.
- The B0 composer exclusion set is unchanged: Botsford, Joplin and Mills. Under the deterministic draw rule, the redraw
  should therefore give the same 359 prompt rows as at ae55c15; only the summaries' `inputs_sha256` change. The
  post-draw audit will confirm this.

| experiment | arm | category | old | new | after | drawn |
|---|---|---|---|---|---|---|
| main1909 | B | spiritual | 24 (+1 too short) | 0 | 24 | 20 |
| main1909 | B | march | 32 | 2 | 30 | 20 |
| main1909 | B | rag_cakewalk | 8 | 0 | 8 | 8 (short) |
| main1909 | B | hornpipe_reel | 124 | 0 (1 too short) | 123 | 20 |
| main1909 | B | minstrel_parlour | 12 | 0 | 12 | 12 (short) |
| main1909 | B | habanera_danza | 0 | 0 | 0 | dropped |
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
| calib1890 | B0 | lied | 81 (80 after order) | 0 | 80 | 20 |
| calib1890 | B0 | mazurka | 25 | 0 | 25 | 20 |
| calib1890 | B0 | nocturne | 3 | 2 | 5 | 5 (exactly the minimum) |

calib1890 candidates: all 1,532 records are dated 1890 or earlier, none is undated, and none carries rag, cakewalk or coon_song.

**What build 10 resolves from the post-draw audit:**
- The Entertainer is no longer in train. Its 3 copies are all in test, and the other 4 PDMX copies are excluded.
  So the overlap between train and B-main1909-rag_cakewalk-01/-07 is gone.
- Camptown Races has 0 copies in train: 2 are in val and 1 in test.
- BWV 669 and 671 are excluded. They were train copies of the Kyrie melody, matched by B0-main1909-chorale-05.
- The inherited train copies are unchanged: Beethoven op.10/3 (asap 7-3), the Aird reprint and Stefani. They are
  disclosed as before.

## (3) Camptown Races across val and test

- Held-out copies:
  - val: `pdmx:QmRhthvBJxY2b9zAXWP7wZ1PvTbMVFKg71s2QAHRiU4rc4` (v1.4.2, tag `minstrel_song`) and the new
    `pdmx:QmevZAws…` (no tag);
  - test: `humdrum-tools__foster-songs:kern/fostr04` "Gwine to Run All Night (or 'De Camptown Race')".
- **Effect on minstrel_parlour:** none. The pool is still 12 records and is drawn whole. QmRhthvB and fostr04 were
  already both in it (the within-list duplicate disclosed in run 8, run 9 and post-draw). The new val copy carries no
  `minstrel_song` tag, because tags.py applies the Foster minstrel/parlour rule only to the humdrum foster-songs source,
  so it is not a pool member.
- **Effect on the prompts:** none beyond that existing duplicate. B-main1909 and B-calib1890 minstrel_parlour still give
  12 prompts from 10 pieces (Camptown and Gentle Annie each appear twice).
- All copies are held out, so no prompt has a train copy of this song. Having the same song in val and test is a
  val/test-independence matter for the data lane's evaluation, not a prompt leak.

## (4) Compound surnames among pool records

- **Probe of `_surname` (a3fff01).** "Saint-Saëns, Camille" gives `saint` but "Camille Saint-Saëns" gives `saens`.
  Mendelssohn-Bartholdy, Rimsky-Korsakov and Coleridge-Taylor split the same way. Particles and initials agree in both
  orders: Paradis, Dittersdorf, Bach, Joplin ("Scot Joplin" included), Foster. This confirms the data lane's note.
- **Pool records.** 64 of the 400 have multi-token composer strings (15 distinct composers in 17 spellings: Bach, Dittersdorf,
  Dobrzyński, Sor, Foster, Haydn, Telemann, Holland, Krogulski, Kurpiński, Paradis, Morawski, Mozart, Schubert,
  Wysocki). None has a hyphenated or compound surname, so the remaining `_surname` weakness cannot affect a pool record.
- **Cross-split search.** For every pool record I looked for any val/test/train record in another split with the same
  registered title key and an overlapping set of name tokens (whole name and its parts, particles dropped):
  - In 106 of the 107 pairs, `_surname` agrees on both sides. These are generic-title collisions under the registered
    key (e.g. "sonata no in major", "string quartet in minor", "mazurek") between different works of the same composer.
    They follow the registered rule for v1.4.2 records and are not name-order misses.
  - The 1 pair where `_surname` disagrees is Damse "Mazurek" (test) and Stefani "Naszych pól biednych chat - Mazurek"
    (train). They share only the given name "Józef" and are different composers, so it is not a link.
- Result: **0 cross-split links from compound surnames among the pool records.**

## (5) Notes and their status

| # | note | status |
|---|---|---|
| 1 | Pools, counts and calib1890/B0 rules unchanged from run 9; the prompt lists are expected to redraw identically | disclosure |
| 2 | Tag gaps on the entering copies: the test Entertainer `Qmaa6zgW…` has no `rag` (the other two test copies do); the val Camptown `QmevZAws…` has no `minstrel_song`. Both come from title-only tagging of PDMX. Neither enters a pool. If `rag` were added, rag_cakewalk would become 9 with a third Entertainer (drawn whole) | disclosure (pre-1909 music, no post-cutoff date) |
| 3 | The test Entertainer `Qmaa6zgW…` is scored for capo VII guitar and two classical guitars, a re-scoring of a piano rag visible only in its part names | ruled: BUILD_REPORT section 8 ("disclosed, by ruling") names "The Entertainer for capo guitar" among the uncredited arrangements kept. Not in any pool. For the director's consistency check only: section 4 excludes the BWV 1068 Air, "found" from its part names, and this case is equally visible from its parts |
| 4 | Camptown Races: same song in val (2 copies) and test (1); minstrel_parlour unchanged | disclosure (data lane) |
| 5 | `_surname` still splits compound surnames by name order | disclosure (data lane); 0 effect on pool records |
| 6 | Same piece twice in a whole-drawn list (The Entertainer ×2 in rag_cakewalk, Camptown and Gentle Annie in minstrel_parlour, op.68/1, chorale 135, Aird); inherited train copies (Beethoven op.10/3, Aird, Stefani) and shared chorale melodies | disclosure (post-draw audit, stopping rule) |
| 7 | An uncommitted post-freeze edit to `data/src/mtdata/scores_v2.py` in the data worktree | disclosure: the build bytes match the manifest, and build 10 is code a3fff01 |

There are no OPEN DEFECTs and nothing blocks the redraw.

## Commands (read-only; scratch in $TMPDIR/ptag10/, scripts copied from $TMPDIR/ptag9/)

```
cd busy-brattain-21ebd2/data/build/v2 && sha256sum manifest.json   # + python -I sha256 of each file read vs manifest["files"]
python3 -I $TMPDIR/ptag10/dump.py $TMPDIR/ptag10/meta.json        # val/test.jsonl and calib1890/{val,test}.jsonl by name
python3 -I $TMPDIR/ptag10/a1.py $TMPDIR/ptag10/meta.json          # main vs calib1890/ consistency
python3 -I - (inline)                                             # run-9 vs build-10 meta diff (ids, split, tags, year, experiments, ...)
python3 -I $TMPDIR/ptag10/pool.py / poolall.py $TMPDIR/ptag10/meta.json   # counts; pool ids vs run 9
python3 -I $TMPDIR/ptag10/mxlmeta.py <2 entering PDMX .mxl>; grep header fields of MutopiaProject ftp/BachJS/BWV606/*.ly
git show a3fff01:data/src/mtdata/scores_v2.py > $TMPDIR/ptag10/scores_v2_a3fff01.py   # frozen _surname/_wkey
uv run --offline --project busy-brattain-21ebd2/data python -I $TMPDIR/ptag10/surn.py poolids.json $TMPDIR/ptag10   # compound-surname spot-check
python3 -I $TMPDIR/ptag10/a5.py $TMPDIR/ptag10/meta.json          # calib1890 years and tags
grep -c '<Entertainer/Camptown ids>' build/v2/train.jsonl build/v2/calib1890/train.jsonl
```

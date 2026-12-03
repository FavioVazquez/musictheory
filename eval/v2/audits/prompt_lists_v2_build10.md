CLEAN WITH NOTES (post-draw, v2 prompt lists at 769aa4a, build v2 build 10): the draw rule holds (byte-identical redraw), and so do every source rule and the prompt text check. The Entertainer and Camptown Races have no train copies. Every note is a disclosure or covered by a recorded ruling, and there are no OPEN DEFECTs.

# Post-draw audit of the v2 prompt lists on build 10 (leakage-auditor, 2026-11-24)

This re-runs `prompt_lists_v2.md` (ae55c15, run 9) with the same limits:
- No feature, H1-H6, trend or classifier code, and no text_* files. I named each score file explicitly.
- The redraw imported only `mteval.prompts`, `mteval.baselines`, `mteval.io` and `mteval.piece`.
- The copy check used only the score reader `mteval.piece.parse_abc` (detector-free, section 4.1).

## Inputs

- `busy-brattain-21ebd2/data/build/v2/manifest.json` sha256 `9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b`.
  I re-hashed val, test, train, works.parquet and calib1890/{val,test,train}; all match the manifest.
- Commit 769aa4a ("v2 prompt lists redrawn on build 10"):
  - The four jsonl files are byte-identical to ae55c15 (`git diff --stat ae55c15 769aa4a -- eval/prompts/v2` lists only
    the four summaries).
  - The sha256 of the jsonl files: B_main1909 `135b6950…`, B0_main1909 `84c88542…`, B_calib1890 `6485663a…`,
    B0_calib1890 `d826b8f5…`. Each equals its summary's `sha256`.
  - Every summary's `inputs_sha256` (val and test; train for B0) equals the build-10 manifest entries.

## (1) Draw rule

| list | committed | `draw()` on build 10 | byte-identical | summary sha256 | independent reimplementation |
|---|---|---|---|---|---|
| B main1909 | 80 | 80 | yes | matches | identical (id, order, split, year, prompt_bars, abc) |
| B calib1890 | 72 | 72 | yes | matches | identical |
| B0 main1909 | 106 | 106 | yes | matches | identical |
| B0 calib1890 | 101 | 101 | yes | matches | identical |

The reimplementation repeats independently:
- the pool filter;
- scarcest-first order, with ties broken in prereg order;
- one use per record per arm;
- `random.Random(f"{seed}|{experiment}|{arm}|{category}").sample(pool sorted by id, n)`.

It reuses eval's `_pickup`, `_body_lines` and `first_bars`, so those rules are confirmed by the byte-identical redraw. The pre-draw check (`prompt_tags_v2_build10.md`) predicted this result, because no pool changed membership.

## (2) Sources: 0 violations in 359 prompts

- **Splits.** Every `source_id` is a build-10 record in its stated val/test split and lists the experiment. None is in
  `train.jsonl`. Every calib1890 source is in `calib1890/{val,test}.jsonl` and none is in `calib1890/train.jsonl`.
- **Years and tags.** `source_year` equals the record year, which is ≤ 1909 (main1909) or ≤ 1890 (calib1890). No
  calib1890 source has rag, cakewalk or coon_song. Every source carries its category tag.
- **B0 rule.** B0 sources have no ingredient tag and no Botsford, Joplin or Mills composer. No record is in both B and
  B0, and no source repeats within a list.

## (3) Prompt text

The bytes are unchanged from ae55c15, and the hashes above confirm it. I re-ran the scan anyway:
- All 359 headers are exactly `X:1`, `M:`, `L:1/8`, `K:`, plus `V:<n> clef=…` lines.
- Bodies have 0 quoted strings, comments, decorations, URLs or years. The only inline fields are 23 `[K:…]` key changes
  in march prompts.
- Body lines equal `prompt_bars` everywhere (4 bars: 204, 5 bars: 155).

## (4) Train overlap on build 10

**Method** (unchanged): voice 1's attack sequence (top note of a chord), rhythm-free. Windows are 16 diatonic or chromatic
intervals with at least 4 distinct values; 12-interval windows are a sensitivity check. They are looked up in every voice
of each record in the experiment's own train file: `train.jsonl` (20,314 records) or `calib1890/train.jsonl` (15,778). The
scan took 6 workers about 2 minutes.

**Raw rates** (prompts whose source has any matching window; ae55c15 in brackets). Only B main1909 changed:

| list | dia16 | chr16 | dia12 | chr12 |
|---|---|---|---|---|
| B main1909 (80) | 10 (12) | 9 (11) | 57 (59) | 44 (46) |
| B calib1890 (72) | 8 (8) | 8 (8) | 47 (49) | 38 (40) |
| B0 main1909 (106) | 26 (26) | 25 (25) | 87 (87) | 67 (67) |
| B0 calib1890 (101) | 22 (22) | 16 (16) | 86 (86) | 59 (59) |

**Pairs sharing at least 3 windows.** There were 124 at ae55c15 and 118 now; 6 are gone and 0 are new:
- The Entertainer: train copy `pdmx:Qmaa6zgW…` (now in test). Its pairs with `craigsapp__joplin:kern/entertainer` (77
  windows) and `pdmx:QmRbzKhmjYeoxdEVnMKNZhWUYntbdvKNR1jnx8ctmTUtj8` (92 windows) are gone.
- BWV 669 and BWV 671 (now excluded): their pairs with the DDMAL "Kyrie! Gott Vater" source (12 windows each), in both
  train files, are gone.

**The Entertainer and Camptown Races** (title search in works.parquet):
- The Entertainer: 3 copies, all in test; 4 excluded.
- Camptown Races: 1 copy in test (fostr04 "De Camptown Race") and 2 in val; 2 excluded.
- Neither appears in train or calib1890 train (0 hits by id in either file). Neither piece's prompts
  (B-main1909-rag_cakewalk-01/-07; the minstrel_parlour Camptown prompts) share a 16-window with a train record of the same piece.
  The two remaining rag-pool dia16 hits are 1-2 windows against unrelated works (Country Club, Pleasant Moments).

**Final disclosed overlaps (prompt tunes that also occur in train; bias toward the null).** All remain from ae55c15:

| prompt(s) | source (split) | train record(s) | windows | kind |
|---|---|---|---|---|
| B0-main1909-minuet-00, B0-calib1890-minuet-10 | `craigsapp__beethoven-piano-sonatas:kern/sonata07-3` (val) | `asap:Beethoven/Piano_Sonatas/7-3` (both train files) | 84 | same movement, inherited from v1.4.2 |
| B-main1909-march-03 | `music21-corpus:airdsAirs/book6#159` (test) | `music21-corpus:airdsAirs/book2#24` | 20 | Aird reprint, inherited |
| B-main1909-march-12 | `pl-wnifc__humdrum-polish-scores:pl-wtm/kern/pl-wtm--r-1347_stefani-jozef…` (test) | `pl-wtm--r-1582--001-002` (Stefani) | 27 | probable, same composer, inherited |
| B0-main1909-chorale-05 | DDMAL "Kyrie! Gott Vater in Ewigkeit" (val) | `mutopia:BachJS/BWV670/bwv670:mvt1` | 16 | shared chorale melody (669 and 671 now excluded) |
| B0-main1909-chorale-00, B0-calib1890-chorale-18 | DDMAL "Ach Gott, vom Himmel sieh darein" (val) | DDMAL "Ach Gott, vom Himmel seih darein" (other harmonisation) | 5 | shared chorale melody |
| B0-main1909-chorale-08 and -18, B0-calib1890-chorale-03 | "Gott der Vater wohn uns bei" (`craigsapp__bach-370-chorales:kern/chor135`, DDMAL 135) | `pdmx:QmXfmp2B2zQQSifoHcngJV9LL6cwqeoqAunshtjYRedy3m` (Calvisius) | 3 | shared chorale melody |
| B-calib1890-march-01 (possible) | `music21-corpus:airdsAirs/book2#6` "2d. Turks March." (val) | `craigsapp__erk-liederschatz:kern/erk049` "Vetter Michel" | 5 | possible shared folk tune |

Per list: B main1909 2 (march-03, march-12), B calib1890 1 possible (march-01), B0 main1909 5 (minuet-00, chorale-00,
-05, -08, -18), and B0 calib1890 3 (minuet-10, chorale-03, -18).

## (5) Notes and their status

| # | note | status |
|---|---|---|
| 1 | The draw, sources and prompt text pass; the lists are byte-identical to ae55c15 | no finding |
| 2 | The 7 train overlaps above (inherited copies and shared chorale melodies) | disclosure (stopping rule; pre-1909 music, no post-cutoff date) |
| 3 | The Entertainer train-copy overlap from ae55c15 | resolved by build 10 (A5 surname fix, director 2026-11-24, commit a3fff01) |
| 4 | Same piece twice in one list. The Entertainer ×2 (B main1909 rag_cakewalk-01/-07). Camptown Races ×2 and Gentle Annie ×2 (B minstrel_parlour, both experiments). Mazurka op.68/1 ×2 (B0 mazurka, both). Chorale 135 ×2 (B0-main1909-chorale-08/-18). Aird "French Marine's March" / "March 3d. Regt. of Guards" (B main1909 march). The Innsbruck melody ×3 in B0 main1909 chorale and ×6 in B0 calib1890 chorale, and "Warum betrübst du dich" ×2 | disclosure (the prereg rule is per record) |
| 5 | Camptown Races in both val and test | disclosure (data lane, build 10) |
| 6 | Concentration: spiritual 20/20 Slave Songs; minstrel_parlour 11/12 Foster; rag_cakewalk 7/8 Joplin; hornpipe_reel 19/20 Ryan in calib1890; chorale 18-19/20 DDMAL | disclosure (per-source report) |
| 7 | Tag gaps on the PDMX copies moved into held-out (test Entertainer without `rag`, val Camptown without `minstrel_song`); not in any pool | disclosure |
| 8 | Inherited parts-only cases in pools (Telemann recorder, Purcell and Haydn minuets with unnamed parts, Schubert D.795/5 labelled `Hautbois`, Liszt S.270b labelled Violoncello), Old Zip Coon without `coon_song`, and calib1890 nocturne at exactly 5 | disclosure (run-8/9 checks) |

**OPEN DEFECTs: none.**

### Consistency question for the director (not a defect in the prompt lists)

- **The case.** `pdmx:Qmaa6zgW92mEVQXRgeDnZEJVkdWMJzJDKx31rgGfC1nMdK` is "The Entertainer" (test, main1909, in no pool).
  Its parts are `Capo VII Guitar` and `Classical Guitar` ×2, so it is a re-scoring of a piano rag that only the part
  names reveal.
- **Kept, by ruling.** BUILD_REPORT section 8 ("disclosed, by ruling") keeps "The Entertainer for capo guitar" as an
  uncredited arrangement.
- **Excluded, by ruling.** Section 4's ruling ("a re-scoring visible only in the part names ... stays unless found")
  excluded the BWV 1068 Air once its parts (voice and piano) were found.
- **Question.** The two cases are equally visible. The director may confirm the section 8 listing or treat the
  Entertainer as found and exclude it.
- **Effect on the prompts.** None, because it carries no category tag. It does affect the test set's held-out
  composition.

## Commands (read-only; scratch in $TMPDIR/pl10/, scripts copied from $TMPDIR/pl/)

```
git diff --stat ae55c15 769aa4a -- eval/prompts/v2; sha256sum eval/prompts/v2/*.jsonl      # bytes unchanged
python3 -I (inline)                                   # summary inputs_sha256 vs build-10 manifest; build files re-hashed
python3 -I $TMPDIR/pl10/redraw.py $TMPDIR/pl10        # draw() on build 10 vs committed bytes + reimplementation
python3 -I $TMPDIR/pl10/check23.py $TMPDIR/pl10       # source rules (val/test/train, calib1890/{val,test,train}); header/body scan
nice -n 10 python3 -I $TMPDIR/pl10/overlap.py $TMPDIR/pl10/overlap.json   # interval windows vs train.jsonl, calib1890/train.jsonl
python3 -I $TMPDIR/pl10/analyze.py; python3 -I (inline)   # rates; ae55c15 vs build-10 pairs (>= 3 windows)
uv run --offline --project busy-brattain-21ebd2/data python -I (inline)   # Entertainer/Camptown copies by set/split in works.parquet
```

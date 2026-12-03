CLEAN WITH NOTES (post-draw, v2 prompt lists at ae55c15, build v2 run 9): the draw follows the rule exactly (byte-identical in-memory redraw), every source passes its experiment's rules, and no prompt text carries a title, composer, date or post-1909 marker. Nothing blocks. The notes are prompt-train overlaps and within-list duplicates, all disclosed under the stopping rule. The most important is a v2 split-rule miss: a new train copy of The Entertainer sits beside two test Entertainer rag prompts.

# Post-draw audit of the v2 arm B/B0 prompt lists (leakage-auditor, 2026-11-24)

**Files:**
- Prompt lists: `eval/prompts/v2/{B,B0}_{main1909,calib1890}.jsonl` and `.summary.json`, at commit ae55c15.
- Build: v2 run 9, manifest sha256 `77d8143455272e6e71685005f69df93ae74e80c4b1971a2c54a62ebd81d749f9`; the four lists' `inputs_sha256` equal the manifest's val/test/train entries.
- Phase-one lists for comparison: `eval/prompts/*.jsonl`.

**Limits kept:**
- No feature, H1-H6, trend or classifier code was run, and no text_* file was opened.
- Score files were named explicitly: `val.jsonl`, `test.jsonl`, `train.jsonl`, `calib1890/{val,test,train}.jsonl`, `works.parquet`.
- The redraw imported only `mteval.prompts`, `mteval.baselines`, `mteval.io` and `mteval.piece`, as `sys.modules` confirmed.
- The copy check used the score reader `mteval.piece.parse_abc` (stdlib-only) on voice pitches. That is detector-free, as in section 4.1.

## (1) The draw follows the rule exactly

| list | committed | `draw()` in memory | byte-identical | summary sha256 | independent reimplementation |
|---|---|---|---|---|---|
| B main1909 | 80 | 80 | yes | matches | identical (id, order, split, year, prompt_bars, abc) |
| B calib1890 | 72 | 72 | yes | matches | identical |
| B0 main1909 | 106 | 106 | yes | matches | identical |
| B0 calib1890 | 101 | 101 | yes | matches | identical |

- **What the reimplementation repeats independently.** It rebuilds the pool filter, the scarcest-first order with prereg-order ties, one use per record per arm, and the `random.Random(f"{seed}|{experiment}|{arm}|{category}").sample(pool sorted by id, n)` draw. It reuses eval's `_pickup`, `_body_lines` and `first_bars`, so the pickup and continuation rules and the prompt text are checked by the byte-identical redraw, not independently.
- **Prompt block.** `eval/v2/prereg.json` `prompts` equals phase one's `eval/prereg.json` `prompts`.
- **Per-category eligible/drawn counts in the summaries.** They equal the run-9 pre-draw table (`prompt_tags_v2_run9.md`). chorale counts 28: the pickup-dependent record is eligible. habanera_danza is dropped (0 eligible), and rag_cakewalk is excluded in calib1890. The B0 excluded composers are Botsford, Joplin and Mills.

## (2) Sources: 0 violations in 359 prompts

- **Split and experiment.** Every `source_id` is a run-9 record in the stated `source_split` (val or test) and lists the experiment. None is in main train. Every calib1890 source is in `calib1890/{val,test}.jsonl` and none is in `calib1890/train.jsonl`.
- **Year and tags.** `source_year` equals the record's year, and every year is ≤ 1909 (main) or ≤ 1890 (calib). No calib1890 source carries rag, cakewalk or coon_song. Every source carries its category's tag.
- **B0 rule.** No B0 source carries an ingredient tag or is by Botsford, Joplin or Mills. Composer-less B0 sources are folk records only (Aird 2 and Essen 1 in main1909; Aird 5 in calib1890).
- **Duplicates.** No source repeats within a list, and no record is in both B and B0.
- **Overlap with phase one.** Shared sources: B main1909 78/80, B calib1890 68/72, B0 main1909 74/106, B0 calib1890 80/101.

## (3) Prompt text

**Headers.**
- All 359 prompts have exactly `X:1`, `M:`, `L:1/8` and `K:` in that order: one M and one K each, and no T:, C:, Z:, N:, O:, A:, H:, S:, R:, B:, D:, W: or w: line.
- V lines carry only `V:<n> clef=<treble|bass|alto|soprano|tenor|treble-8>`.
- Phase one's 344 prompts had the same shape, so nothing new is carried in.

**Body.**
- Notes, bar lines, ties, slurs, accidentals and repeats only.
- 0 quoted strings (no chord symbols or annotations), 0 `%` comments, 0 `!…!` decorations, 0 URLs, and 0 years.
- The only inline fields besides `[V:n]` are 23 `[K:…]` key changes inside the prompt bars, all in march prompts (phase one: 21). These are musical content, not metadata.

**Bars.** Body lines equal `prompt_bars` for every prompt: 204 prompts have 4 bars and 155 have 5 (pickup). The redraw confirms the pickup decision.

## (4) Overlap with training (detector-free copy check)

**Method.** This is the phase-one method from the auditor notes.
- **Streams.** For each of the 248 distinct prompt sources, take voice 1's attack sequence, using the top note of a chord. It is rhythm-free, so other note values do not hide a match.
- **Intervals.** Compute intervals both diatonically (staff steps, so modal transpositions also match) and chromatically (semitones).
- **Windows.** Use windows of 16 intervals with at least 4 distinct values; 12-interval windows are a sensitivity check. Every source has at least 16 intervals.
- **Search.** Look the windows up in every voice of every record in the experiment's own train file: `train.jsonl` (20,319 records) for main1909 and `calib1890/train.jsonl` (15,781) for calib1890. That covers both transposition and other note values.

**Raw rates.** Prompts whose source has at least one matching window:

| list | dia16 | chr16 | dia12 | chr12 |
|---|---|---|---|---|
| B main1909 (80) | 12 | 11 | 59 | 46 |
| B calib1890 (72) | 8 | 8 | 49 | 40 |
| B0 main1909 (106) | 26 | 25 | 87 | 67 |
| B0 calib1890 (101) | 22 | 16 | 86 | 59 |

- **Why the raw rates overstate copying.** 12-interval windows mostly hit shared formulas (scales, arpeggios, cadences). Even at 16, most source-train pairs share one to three windows: main train 114 of 159 pairs, calib train 107 of 145.
- **Noisy source.** The Beethoven op.10/3 Menuetto source also matches about 20 unrelated works through its running figuration.
- **How hits were classified.** I counted a hit as a real tune occurrence only where the window count and the titles or composers agree. That gives the table below.

**Prompt tunes that also occur in the experiment's train (disclosed bias toward the null):**

| prompt(s) | source (split) | in train | evidence | origin |
|---|---|---|---|---|
| B-main1909-rag_cakewalk-01, -07 | `pdmx:QmRbzKhmjYeoxdEVnMKNZhWUYntbdvKNR1jnx8ctmTUtj8`, `craigsapp__joplin:kern/entertainer` (both test) | `pdmx:Qmaa6zgW92mEVQXRgeDnZEJVkdWMJzJDKx31rgGfC1nMdK` "The Entertainer", Scott Joplin, 1902 (**v2-new**, main1909 train) | 92 and 77 dia16 windows; same title and composer | **v2 split-rule miss** (below) |
| B0-main1909-minuet-00, B0-calib1890-minuet-10 | `craigsapp__beethoven-piano-sonatas:kern/sonata07-3` (val) | `asap:Beethoven/Piano_Sonatas/7-3` (train in both experiments) | 84 windows; same movement | inherited from v1.4.2 (in v1.4.2 train; this source was also a phase-one B0 prompt) |
| B-main1909-march-03 | `music21-corpus:airdsAirs/book6#159` "March," (test) | `music21-corpus:airdsAirs/book2#24` "Quick Step 25th Regt." | 20 windows; Aird reprints the tune | inherited (the same Aird reprint pattern was seen in phase one) |
| B-main1909-march-12 | Stefani "Marsz żałobny" `pl-wtm--r-1347` (test) | Stefani "Adagio maestoso" `pl-wtm--r-1582--001-002` | 27 windows; same composer | inherited, probable |
| B0-main1909-chorale-05 | DDMAL "Kyrie! Gott Vater in Ewigkeit" (val) | Mutopia BWV 669, 670, 671 (chorale preludes on the same melody) | 12-16 windows | shared chorale melody |
| B0-main1909-chorale-00, B0-calib1890-chorale-18 | DDMAL "Ach Gott, vom Himmel sieh darein" (val) | DDMAL "Ach Gott, vom Himmel seih darein" (another harmonisation) | 5 windows | shared chorale melody |
| B0-main1909-chorale-08 and -18, B0-calib1890-chorale-03 | "Gott der Vater wohn uns bei" (craigsapp chor135 and DDMAL 135) | PDMX Calvisius "Gott der Vater" | 3 windows | shared chorale melody |
| B-calib1890-march-01 (possible) | Aird "2d. Turks March." (val) | Erk "Vetter Michel" (erk049); Essen (main1909) | 5 windows | possible shared folk tune |

**Counts.** By list: B main1909 4 confirmed or probable; B calib1890 1 possible; B0 main1909 5; B0 calib1890 3.

**The Entertainer: split-rule miss (disclosed).**
- **Where it sits.** The train copy `pdmx:Qmaa6zgW…` is a new v2 work. Amendment 5 should have linked it to the two v1.4.2 test Entertainers ("held-out if linked only to v1.4.2 val/test").
- **Title key.** The link failed because `scores_v2._wkey` takes the composer surname as the text before the first comma: "Joplin, Scott" gives `joplin`, but "Scott Joplin" gives `scott joplin`, so the surname-plus-title keys differ.
- **Span link.** The 4-bar span link (`build_scores.bar_spans`, intervals plus durations) misses re-notated copies, the same pattern as phase one's Entertainer duplicate.
- **Consequence.** The main1909 model trains on The Entertainer, and 2 of the 8 rag_cakewalk prompts are The Entertainer. Their continuations can be recalled rather than invented, which biases the rag category toward the null. The copy check on generations will show recalled spans.
- **Classification.** This is pre-1909 music with no post-cutoff date, and the error is in the data lane's split rule, not eval's draw code. Under the stopping rule it is **disclosed, not rebuilt**. The director may still choose to treat an Amendment 5 split violation differently.
- **Wider risk.** The same `_wkey` comma rule may hide other new-to-v1.4.2 links wherever a "First Last" composer string meets a "Last, First" one. This audit checked only the 248 prompt sources.

## (5) Phase-one patterns re-checked

- **Weak dates.** Sources dated only by the composer's death: B main1909 11, B calib1890 11, B0 main1909 78, B0 calib1890 78. None of them is within 10 years of the cutoff.
  - **main1909, years 1900-1909 (B).** All dated by a specific source: Joplin `!!!ODT` 1902-1909 (Country Club, Wall Street Rag and Pleasant Moments are 1909), the PDMX Entertainer 1902 (curated first edition), and O'Neill 1903 (collection) for 9 hornpipe_reel prompts.
  - **main1909, years 1900-1909 (B0).** Eggers Guitar-Skole 1900 (3 prompts) and Granados 1900 (A4 imprint).
  - **calib1890, years 1881-1890.** Ryan's Mammoth 1883 for 20 prompts and one `!!!PDT` 1890 Polish lied.
- **Ragtime composers in the controls.** The composer exclusion holds (2 above). No B0 source is by a rag composer under any spelling, and composer-less B0 sources are folk records only.
- **Mis-tagging from title regexes.** The rag_cakewalk sources are 7 craigsapp Joplin rags plus the PDMX Entertainer: no title-regex rags, and the earlier "Stack the Rags" error is absent. habanera_danza is empty after the run-5 danza rule.
- **Same piece twice in one list (the prereg rule is per record):**
  - **The Entertainer**: B main1909 rag_cakewalk-01 and -07 (141 shared windows).
  - **Mazurka op.68 no.1**: craigsapp and first edition, B0 mazurka in both experiments (108 windows; byte-identical prompt text).
  - **Bach "Gott der Vater wohn uns bei"**: chor135 and DDMAL 135, B0-main1909-chorale-08 and -18 (byte-identical prompt text).
  - **Camptown Races**: fostr04 and PDMX, B minstrel_parlour in both experiments (13 windows).
  - **Aird**: "French Marine's March" and "March 3d. Regt. of Guards" (B main1909 march, 25 windows).
- **Same chorale melody several times in one list.** The Isaac "Innsbruck" melody appears as "Nun ruhen alle Wälder" / "O Welt, sieh hier dein Leben" / "In allen meinen Taten": 3 B0 main1909 chorale prompts and 6 B0 calib1890 ones. "Warum betrübst du dich" appears twice. This is in the nature of the Bach chorale corpus; disclose it.
- **Source concentration.**
  - spiritual: 20/20 Slave Songs 1867, in both experiments.
  - minstrel_parlour: Foster 11/12.
  - rag_cakewalk: craigsapp Joplin 7/8.
  - hornpipe_reel: Ryan 19/20 in calib1890.
  - chorale: DDMAL 18-19/20.
  - waltz and mazurka: about 60-75% humdrum-polish-scores.
  - Report these per source as `prompts_v2.per_source_report` requires.
- **Stale per-experiment build files.** Not present: the lists' input shas match the manifest, and main and calib1890 files agree (run-9 check).

## Classification under the stopping rule

| finding | post-cutoff date or post-1909 music? | action |
|---|---|---|
| Draw rule, sources, prompt text | no violation | none |
| The Entertainer v2-new train copy (split-rule miss), 2 rag prompts | no | disclose; director's call on the Amendment 5 miss |
| Inherited train copies (Beethoven op.10/3, Aird, Stefani) and shared chorale melodies | no | disclose (bias toward the null) |
| Same piece twice in one list (Entertainer, op.68/1, chorale 135, Camptown, Aird) | no | disclose |
| Concentration and weak dates | no | disclose in the per-source report |

## Commands (read-only; scratch in $TMPDIR/pl/)

```
python3 -I $TMPDIR/pl/redraw.py $TMPDIR/pl        # mteval.prompts.draw() vs committed bytes + independent reimplementation
python3 -I $TMPDIR/pl/check23.py $TMPDIR/pl       # source rules on val/test/train and calib1890/{val,test,train}; header/body scan
python3 -I (inline)                               # X/M/L/K values, V lines, body symbols vs phase-one eval/prompts/*.jsonl
nice -n 10 python3 -I $TMPDIR/pl/overlap.py $TMPDIR/pl/overlap.json   # voice-1 dia/chr 16- and 12-interval windows vs train.jsonl and calib1890/train.jsonl (6 workers, 1m53s)
python3 -I $TMPDIR/pl/analyze.py                  # per-list hit counts
uv run --offline --project busy-brattain-21ebd2/data python -I $TMPDIR/pl/wt.py / wt2.py build/v2/works.parquet ...   # titles of hit pairs
grep -c '<id>' build/v1.4.2/train.jsonl build/v2/train.jsonl            # origin of the train copies
```

# Build report: v2 corpus (2026-11-24 UTC, build 10)

Build `build/v2`, manifest sha256 `9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b` (build 10, code
a3fff01). The leakage audit of build 10: see section 9. Runs 1-9 are superseded (section 7). The build follows `reports/v2/FRAME.md` and
the v2 protocol (`eval/v2/PREREGISTRATION.md` with Amendment 5). All v2 rules are exclusion-only. v1.4.2 is the base,
and its records keep their content and split (0 of 16,736 changed split, checked by read-back and by the auditor). Since run 9, one v1.4.2 record (Frog Legs Rag, test) is excluded by the arranger screen (section 8).

Build chain:

```
PATCH_BASE=v1.4.2 PATCH_RULES=v2 SCORES_V2=1 MIXED_POLICY=amendment5 bash scripts/release.sh v2
```

The steps run in order: patch, calib_carry, scores_v2, finalize, manifest, verify, scan, canary. Runs 2 to 10 rebuilt
scores_v2 onward with `SCORES_V2_BASE=build/v1.4.2`. The text files are those of run 1.

## 1. What is in the build

| file set | main1909 | calib1890 |
|---|---|---|
| scores train / val / test | 20,314 / 932 / 1,109 | 15,778 / 679 / 853 |
| text train / val (records) | 862,477 / 4,217 | 730,822 / 3,583 |
| eval-only references 1912-1935 | 578 (v1.4.2 176 + new 402: Creighton 151, Densmore 244, Scriabin 7) | (loader refuses) |

New works admitted to the training set (main1909, all splits):

| source | works | notes |
|---|---|---|
| PDMX v9 (frame part a1: composer died <= 1909, 3,401; A4 first-publication admits, 170) | 3,571 | 3,021,279 |
| Mutopia (a2, LilyPond A7 path) | 1,150 | 726,116 |
| new Humdrum/kern repositories (a3) | 1,066 | 78,361 |
| OMR sample (part b) | 9 | 7,213 |

## 2. Splits (v2 Amendment 5)

The split rule:

- New works form components among themselves, linked by non-formulaic bar spans and by the title key.
- A component linked only to v1.4.2 val/test goes to test if any link is to test, otherwise to val.
- A component linked only to v1.4.2 train goes to train.
- A component with no link is seeded on its smallest dedup_hash.
- A component linked to v1.4.2 train AND to val or test is excluded (split integrity).

Primary result:

- 5,275 train / 241 val / 280 test.
- 564 excluded: 9 components, all linked to train and to held-out. None was val+test only.
- The test top-up (new works only, at most half of a category) then moved 5 works, giving 5,270 / 241 / 285.

The sensitivity rows (`reports/v2/split_policies.json`; before the top-up) are:

| policy | train | val | test | excluded | new-new cross links | new-v1.4.2 cross links | new train linked to v1.4.2 held-out |
|---|---|---|---|---|---|---|---|
| primary (Amendment 5) | 5,275 | 241 | 280 | 564 | 0 | 0 | 0 |
| (c) as held-out | 5,275 | 254 | 831 | 0 | 0 | 816 | 0 |
| A component-heldout | 4,520 | 246 | 1,594 | 0 | 0 | 19,453 | 0 |
| B direct-heldout | 5,821 | 247 | 292 | 0 | 103 | 9 | 0 |
| C seeded | 5,841 | 241 | 278 | 0 | 0 | 39 | 31 |

## 3. Composer, period and tag shift

The figures below are the main1909 training set, all splits, by notes, from `reports/v2/composer_shares.json`.
Composer names are grouped by surname plus initials, because sources spell names differently.

| composer-death period | v1.4.2 | v2 |
|---|---|---|
| <= 1749 | 10.2% | 19.2% |
| 1750-1799 | 13.8% | 16.0% |
| 1800-1849 | 33.9% | 28.7% |
| 1850-1889 | 22.4% | 19.1% |
| 1890-1909 | 2.4% | 2.4% |
| after 1909 (dated by first publication) | 2.1% | 2.7% |
| unknown | 15.3% | 11.9% |

Top composers:

- **v1.4.2:** Beethoven 3.8%, Moniuszko 3.7%, Stefani 3.4%, Volckmer 3.2%, Haydn 3.2%.
- **v2:** J.S. Bach 4.8%, Beethoven 3.3%, Moniuszko 2.8%, Mozart 2.7%, Stefani 2.5%.
- **J.S. Bach in the new works:** 11.9% of their notes. Within the Mutopia admits he is 18.5% of works (213 of 1,150)
  and 22.5% of notes. That is lower than the ~31% estimated from the Mutopia yield run before dedup and the other
  gates.

Tag shares (main1909 train split, share of notes) change little. Selected rows, v1.4.2 then v2:

| tag | v1.4.2 | v2 |
|---|---|---|
| lied | 5.21% | 4.02% |
| mazurka | 1.18% | 0.97% |
| march | 0.87% | 0.74% |
| reel | 0.67% | 0.52% |
| chorale | 0.60% | 0.55% |
| waltz | 0.48% | 0.60% |
| minuet | 0.29% | 0.33% |
| rag | 0.27% | 0.21% |
| nocturne | 0.10% | 0.10% |
| danza | 0.02% | 0.00% |

calib1890 has no rag or cakewalk. Per-source shares for the new works are in `reports/v2/tag_shares_new_by_source.csv`.

Frame part (b), the OMR sample, adds 0.18% of the new notes, and 0.04% of all main1909 notes. An earlier estimate put
it at about 1%. Either way, the genre-blind frame rests on part (a).

## 4. Part (a) sources: disclosures

### Mutopia (A7)

- **Yield:** 1,640 eligible pieces were run. 221 compiled with a LilyPond exit code other than 0 and are excluded
  (strict reading, director 2026-11-24).
- **Sensitivity:** 200 of those 221 would otherwise pass every gate.
- **Compiled pieces:** 1,294 compiled (exit 0, event log) and 1,249 were admitted, giving 1,565 movements at gate 3.
  After the v2 rules, dedup and the split rule, 1,150 are in the training set.
- **Gate 1** (pitch-duration totals, LilyPond event log against the MusicXML) replaces v1.4.2's independent note count
  for Mutopia. That count cannot be taken from LilyPond source; 83 movements are split at barlines.
- **Widening rule:** a Mutopia date of a century or decade form is read as its decade's last year. This excludes 11
  movements of Sor op.6 (`mutopia:SorF/O6/sorf-op6n01` to `n11`): read as 1899, each is a composition-only date in
  1895-1909 with no cited first publication. A composer's death bounds composition, not publication (director
  2026-11-24), so no death cap applies.

### PDMX

- **Instrument screen:** FRAME (a1), exactly as listed there.
- **Arrangement screen.** The rule is FRAME (a1) "any arrangement, transcription, adaptation or version credit",
  read completely (director 2026-11-24). It covers:
  - `<creator type="arranger">`;
  - every creator and credit text, checked against v1.4.2's `_ARR` plus the wordings and abbreviations found in the
    audits: transcr, arranjo, simplified, realised/realization, orchestrated, reduced, as performed by, for organ/sax/
    guitar/ukulele/band/string orchestra, pour orchestre, and adap./arr./transcr./orch./harm./sov. (Finnish
    "sovitus") ...;
  - a modern copyright notice (copyright or (c) with a year after 1909) in rights, credit-words or words;
  - the PDMX catalogue title against `_ARR`.
- **Counts.** 178 new PDMX records carry an arrangement-credit reason, including records excluded for other reasons
  as well. By credit type: creator arranger 81, modern copyright notice 33, credit text 30, catalogue title 25, other
  creator fields (composer, lyricist, translator) 9. The abbreviation pass (run 5) added 3: "Adap.: A. Adanero" (Abel,
  minuet) and two "sov." credits.
- **Plain edition credits are kept** (director 2026-11-24). An edition credit such as "This edition by X, 2010" or
  "Editor: ..." is not an arrangement, transcription, adaptation or version, so FRAME (a1) does not cover it. What
  leaks is added music, and that is screened separately: arrangement wordings, realisations, re-scorings, modern
  copyright notices (24 records, mostly CPDL editor notices, stay excluded) and the found-arrangement list (section
  7). 346 admitted new PDMX records carry such an edition credit: train 315, val 13, test 18 (run 8). Limitation: an edition
  may carry editorial dynamics, slurs or ornaments.
- **Re-scorings are versions** (director 2026-11-24). A title or credit naming a scoring other than the work's
  original one makes the record a version under FRAME (a1).
  - **First pass:** every new PDMX admit with a "for / pour / für / per / para <instrument>" title or credit, 94
    records, was reviewed against a catalogue source (IMSLP work page or equivalent). Eval's two Q4 cases (the
    Radetzky March for winds; the BWV 812 menuets for harp) were checked the same way. Three fact-checker passes found
    32 mismatches, and 2 more turned up among the run-5 dedup replacements.
  - **Second pass (after the run-6 audit):** the review was extended to every admitted new PDMX whose title names an
    instrument or voicing in any position: 152 records, 4 fact-checker passes. It found 72 mismatches, 60 matches and
    20 unsure. A pre-emptive check of the dedup alternates of those 72 found 12 more re-scorings, which were excluded
    before run 7.
  - **Examples excluded:** the Chopin nocturne op.9/2 for flute and for horn; Clair de lune for solo flute; Casta diva
    for string quartet; the Pilgrims' Chorus for horn quartet; Nimrod for trombone choir; Danse macabre for tuba
    quartet; the Radetzky March for winds; Camptown Races and I Wish I Had a Girl as male-voice part-songs; the Clarke,
    Stanley and Purcell trumpet tunes on trumpet or trombone; Bach cello suites on recorder or harp; orchestral and
    choral works reduced to piano.
  - **Completeness rule (director 2026-11-24):** `scripts/v2/rescoring_scan.py` (fixed pattern of instruments,
    voicings, voice parts and ensembles) lists every admitted new PDMX title it matches that has no review row. The
    review is complete when the list is empty, and on run 8 it is (0). A third pass (96 titles from the scan) found 14
    more exclusions plus 2 among their dedup alternates. After the pin, further re-scorings found are disclosed, not
    rebuilt, except a post-cutoff date or post-1909 music, which always excludes under the registered rule.
  - **Rulings on what counts (director 2026-11-24):**
    - A single-part extract of the composer's own notes is not a re-scoring and stays. Examples: a concerto solo part,
      one orchestral or choral part, Gibbons' "Bass Part to Hosanna", a Johannes-Passion soprano part, the Fauré
      Requiem voices alone. 22 records the data lane had first excluded on that ground were restored.
    - A vocal score or any piano reduction of an ensemble work is an arrangement and is excluded.
    - A change of voicing or instruments (Regnart on recorders, SAB/SSA/SSAA versions of works for other voices,
      brass versions) is excluded when the catalogue's original differs, and kept when the original is that scoring.
    - An unsure case with no settling source is kept and disclosed: 41 rows, mostly unidentified works (Kreutzer
      "Studentersang", Wetterling, Reissiger, Boismortier, Baccusi, Tallis' Mass for four voices), plus the Piccinni
      violin line and a strings-only Wedding March.
    - A re-scoring visible only in the part names, with a title that names no scoring, stays unless found. The run-7
      audit found one, the BWV 1068 Air for voice and piano, which is excluded.
  - **Data-lane calls (disclosed):** the Alkan op.39/7 file titled "with a twist" is excluded as a found version;
    Mertz (guitar music under a part labelled "Piano") and a Hofmann viola etude (the same mislabel) are kept.
  - **Files:** the full table (363 rows: 217 match, 105 mismatch, 41 unsure) is `reports/v2/rescoring_review.csv`. The
    exclusions, with original scoring and source, are in `reports/v2/found_arrangements.csv`: 120 rows, made up of
    114 re-scorings or reductions and 6 continuo realisations.
- **Missing files:** all 6,085 frame files were extracted. The 6,089 expected earlier counted duplicate rows and one
  frame row without a file path.

### Kern (a3)

- **Format skips:** chorale-project and chorale-project-v1 (27,797 Bach phrase fragments) are skipped for format
  (director 2026-11-24; `reports/v2/frame/a3_kern/decisions.csv`).
- **Arranger screen:** files with a `!!!LAR` arranger credit are excluded. That removes 32 records, all
  humdrum-tools/barbershop, and the A4 admits go from 286 to 284. This applies FRAME section 0's v1.4.2 arrangement
  screen to the kern arranger field. Implementation choice, conservative, exclusion-only.
- **Title fallback:** kern files titled only in another language (`!!!OTL@@LA`, `@@DA`) take that title for the
  title-key clustering input (audit B3; director 2026-11-24). 17 new kern works remain untitled, with no OTL line.
- **Collection-level genre values:** a Humdrum `!!!AGN` value shared by every file of a repository is collection
  metadata, not evidence about the work (director 2026-11-24, eval pre-draw tag check). For such repositories, tags
  are recomputed from the work and collection titles (all language variants) without AGN, so the AGN keeps its tag
  only where a title names the genre.
  - WolfgangDrescher/mendelssohn-choral-works: 28 part-songs ("AGN: Choral", "Vier/Sechs vierstimmige Lieder") lose
    chorale.
  - WolfgangDrescher/schubert-dances: 48 records lose waltz (36 Originaltaenze D365, 12 Deutsche Taenze, 12 Wiener
    Taenze), because only the collection-wide "Walzer" said so. The 14 Valses nobles and Valses sentimentales keep it.
  - Schiorring Choral-Bog and Kittel's 24 chorales keep chorale.

### Date rules

- **Decade-uncertain years** count as the decade's last year. This is FRAME section 6 "Build rules bound by the v2
  protocol" (protocol section 2). It fired once: `mutopia:LassusOd/samia`, "Mid-to-late 1550's", read as 1559.
- **Composition-only years in 1895-1909** with no cited first publication are excluded (same section). 80 works:
  Scriabin 69, Mutopia 11 (the Sor op.6 movements).
- **Works dated only by a composer death in 1895-1909** are excluded under the v1.4.2 rule. 340 works.
- **Implementation choices, conservative, exclusion-only:** an estimate marker adds 10 years before the decade rule;
  a range counts by its latest year; A4 years such as "[1892-94]" read as 1894.
- **Imprint rule:** a later printed imprint beats the catalogue year (registered imprint rule).
- **Found later dates:** see section 7.

### Tag rules (eval pre-draw tag check, director 2026-11-24)

- **chorale:** "choral" as an English adjective (choral songs, works, score, altos, music ...) means choir music and no
  longer tags; German "Choral" (a chorale) still does; French "messe chorale" does not.
- **danza:** counts only as the genre name (a title "Danza", "Danza No. 3", "Danzas cubanas", "Danza
  puertorriquena"), not the noun or verb in a phrase. The Danza Alta (de la Torre) and the Durante aria lose it.
- **v1.4.2 records** keep their content and split, but their chorale and danza tags were re-checked with the
  corrected rules, removal only (works.parquet and the jsonl tags; log `v142_tags_removed`): Beethoven op.130 loses
  danza ("Alla danza tedesca"), and 13 Parratt "Choral Songs in Honour of Her Majesty" records lose chorale (none is
  in train, val or test).

## 5. Part (b): OMR

OMR contributes 9 movements, all IMSLP (ids 354b7a904ddb2a06:mvt4, 9726acc2621a84d4:mvt3, 5fd97369182737e6:mvt1,
d7264e64acf0932d:mvt1, 7707f8fbaedaae14:mvt1, 30ba17ba353e64d1:mvt3, 91956cad828014ae:mvt2, 91956cad828014ae:mvt4,
0f6bbef6bbed2c0b:mvt2); LoC contributes 0. Together they are 7,213 notes.

The hand check passed 12 movements (8,368 notes). The other 3 (efcea604 mvt1, mvt7, mvt11) are excluded by split
integrity.

- **Yield:** 1,000 items sampled, 631 exported MusicXML, 1,556 movements. 20 passed the automatic gates (16 items,
  10,191 notes); `reports/v2/omr/yield.json`.
  - The bar-length gate rejected 1,307 movements. 615 of them have no bar matching a time signature, and 64 score
    80-89%, so they would pass at an 80% threshold (sensitivity).
  - The OMR tuning test (A5) adopted no variant, so the S0 settings stand.
- **Download failure:** LoC 2023793218 counts as a download failure. A retry produced no MusicXML; disclosed.
- **Hand check:** all 20 movements were checked (`reports/v2/omr/HANDCHECK.md`, committed protocol). 8 fail and are
  excluded: all 4 LoC movements and 4 IMSLP.
  - Pooled pitch error 16.7% [4.8, 31.5]; rhythm 7.3% [3.5, 13.0]. Passing movements only: 3.1% / 2.4%.
  - Bar under-fill (some voice) in 19.7% of bars of passing movements (281 of 1,424).
  - Sensitivity: if a missing note also counted as a rhythm error, n=14 would fail as well. The protocol counts it as
    a pitch error only.
- **Imprint check:** imprints contradict the catalogue on 2 of 20 movements, which exceeds the 5% trigger. Packet 1 is
  BGA vol. XL, 1893, against the catalogue's 1830 (director ruling: 1893, so it leaves calib1890). The other is 1896
  against 1897. Every admitted OMR item is among these 20.
- **Implementation note:** the hand-check fails are read from `reports/v2/omr/handcheck.csv` (fail, imprint year
  printed) by `mtdata.scores_v2`.

## 6. Text

The text is v1.4.2's, re-filtered with the v2 rules. 35 documents were dropped from main text_train. calib1890 has 64
fewer records: 27 drops plus 37 tag removals.

calib_carry fix (disclosed): v1.4.1 and v1.4.2 removed 128 records from the calib1890 files only, and finalize
rebuilds calib1890 from main. The carry step therefore removes "calib1890" from those records' experiments. The v2
patch rules had already removed 125 of the 128, and the carry removed the other 3. 0 of the 128 are in the calib1890
files.

The scan and canary report 0 hits on all four text files.

## 7. Audit history and fixes

Run 1 (manifest fd05347a) was NOT CLEAN (`work/v2/leakage_audit_v2.md`):

- **B1:** PDMX arranger credits were missed.
- **B2:** Satie's Enfantillages pittoresques (composed 1913) was dated 1890 by the Mutopia date field.
- **B3:** 577 new kern works had no title, so they missed title-key clustering.

The director's rulings on these (2026-11-24) are in section 4 and below. The Q4 ruling was the date rule only, with no
title-word rule.

Run 2 (9101cfeb) was NOT CLEAN narrowly. Dedup kept other copies of two works dated after 1909, and 5 credit wordings
were missed. Both were fixed, and found dates now apply per work.

Run 3 (d3ad8c49) was CLEAN WITH NOTES (`work/v2/leakage_audit_v2_run3.md`). Its Note 1 found 6 admitted records with
a modern continuo realisation and no "realised" credit. The director ruled on 2026-11-24 to exclude them: a found
arrangement is treated like a found later date. Run 3 is superseded and must not be pinned.

Run 4 (c3f19c5f) excluded those 6 records and was audited CLEAN. Eval's pre-draw prompt tag check of it was NOT
CLEAN: an "Adap." credit, re-scorings (Chopin op.9/2 for flute), collection-level chorale and danza tag errors, and
two weak dates. The director ruled on 2026-11-24; see section 4 (abbreviations, re-scorings, edition credits, tag
rules) and below (dates). Run 5 (95fbe2ae) applied the rulings, but its dedup replacements admitted 2 more
re-scorings (a Bach Arioso for flute, cello and piano; the BWV 147 chorale with an organ reduction), which are now
excluded too.

Run 6 (29fcc699): against run 5 it removed exactly those 2 and admitted nothing new. Its audit was NOT CLEAN
narrowly: about 17 re-scorings were still admitted whose titles name an instrument without the word "for" (e.g.
Chopin op.9/2 for horn). Three works from frozen run 4 had changed split: the Danza Alta moved test to train after
losing its tag, and a Purcell minuet and Schubert D.969/5 moved train to test through the top-up.

Run 7 (55ca876d): its audit was NOT CLEAN narrowly. A broader title scan found unreviewed titles with voicings,
voice parts and ensembles. The director accepted the completeness rule and ruled on single-part extracts, reductions
and re-voicings (section 4). Run 7 also moved 3 kept works between splits: the Chopin nocturne posth. test to train,
Gastoldi "La sirena" val to train, and the BWV 1068 Air train to val (now excluded). With run 6's 3 moves, these
are the 6 held-out membership changes since frozen run 4. All come from registered rules (top-up, dedup,
exclusions), and the director ruled them fine; eval gets the list with the manifest.

Run 8 (7de963dc) was audited CLEAN. Eval's pre-draw tag check of run 8 found the Frog Legs Rag (a v1.4.2 test record
with a named arranger) and asked about the Hasse "Marsch aus Ezio". The director ruled to apply the arranger screen to
v1.4.2 records, keeping transcription notes, and to exclude the Hasse march as a reduction (section 8).

Run 9 (77d8143) was audited CLEAN. Eval's post-draw audit then found a bug in the registered Amendment 5 split rule:
the title key took the composer's surname as the text before the first comma, so "Scott Joplin" never met
"Joplin, Scott". New works whose composer is written "First Last" missed their links to v1.4.2 copies, and The
Entertainer was new in train with v1.4.2 copies in test. The director ruled it a bug in a registered rule, fixed as
build 10; the stopping rule does not apply to bugs. The fix (`mtdata.scores_v2._surname`, with tests) extracts the
same surname from "Last, First", "First Last", "F. Last" and particle forms, with accents stripped. A5 linking was
then re-run exactly as registered, with no melody exception.

Build 10 (9d5b5100) is the build handed over. Against run 9 it changes 23 records, all listed with their title key and
both splits in `reports/v2/build10_diff.csv`:

- 11 newly excluded for split integrity: their components now link to v1.4.2 train and held-out. These are Bach
  BWV 661, 669, 671, 672 and 674; the Grandi Litania (2 movements); Crecquillon "Mort m'a prive"; Handel Te Deum;
  Pierpont "Jingle Bells"; de Castro.
- 3 moved into held-out: The Entertainer train to test, Camptown Races train to val, BWV 606 train to test.
- 9 moved from held-out to train, because their components now link only to v1.4.2 train: BWV 610, 614, 632, 655, 720
  and 938; Geminiani; Susato "La mourisque"; a "Christ lag in Todesbanden".

The split-integrity exclusions go from 553 (8 components) to 564 (9 components). No v1.4.2 record changed split. Runs
1-9 are superseded and must not be pinned.

Run 9 (77d8143), against run 8, removed exactly those 2 records, admitted nothing new, and moved no record between
splits.

Run 8 (7de963dc), against run 7, removed 15 (the batch-5 exclusions and the BWV 1068
voice-and-piano Air) and admitted 22, all with review rows: the 21 restored single-part records and one Hume copy in
the original lyra-viol tuning.

Run 7 (55ca876d), against run 6, removed the 72 re-scorings and admitted 7 dedup replacements, all checked beforehand as original scorings (Bach cello-suite copies on cello, BWV 1032 with
harpsichord, the BWV 1068 Air for strings, the Saint-Saens Benedictus with harp and organ).

Found arrangements (`reports/v2/found_arrangements.csv`, with edition, editor and what was found) exclude 120 records:
114 re-scorings or reductions (section 4) and 6 continuo realisations. The continuo realisations, all formerly in calib1890, are:

- Sances "Fuggi fuggi mio cor", "Gia che non son Adone" and "Chiesi un bacio" (Venice 1636 print, ed. Andre
  Vierendeels 2015; chordal upper voice in the BC part);
- Moulinie "O salutaris hostia" (ed. Jeffrey Quick; realised B.c.);
- Purcell "What power art thou?" (King Arthur; written-out Cembalo part);
- Vivaldi Magnificat RV 610 (written-out Organ part; was in val).

No further search for uncredited realisations was made (director). Unfound ones may remain; 6 is the observed count.

Found later dates (`reports/v2/found_dates.csv`, evidence in `reports/v2/factcheck_dates.md`, from two fact-checker
passes, plus one for the run-5 items) moved 43 records:

- **Excluded from both experiments (11):**
  - Satie, Enfantillages pittoresques (1914);
  - the "Sicilienne" attributed to Paradis, probably by Dushkin (1924);
  - Charpentier, Te Deum H.146, including the Prelude copy (first printed in the 1950s);
  - Paganini, Centone di sonate (1955).
- **Moved out of calib1890:** Satie's Gnossiennes 1-3 (1893) and Gymnopedie No.2 (1895).
- **Year moved only:** Hark! The Herald Angels Sing (1856) and the spurious "Palestrina" Adoramus te (1843).
- **Run 5 dates (out of calib1890; main1909 kept):**
  - Scriabin Nocturnes op.5: first printed by P. Jurgenson [1893], plate 18915, dated by plate; 2 records, one
    already excluded.
  - Guitar-Skole by A. J. Eggers, the source Mutopia names: Copenhagen: Det Nordiske Forlag, 1900, plate N. F. 3876.
    24 records (Carulli, Carcassi, Coste, Mertz, Sor settings) move to 1900, since no earlier print of these settings
    was found.
- **Not dated, so these stay:** Kreutzer "Studentersang", Wetterling "Dryckesvisa", Reissiger "Norsk Sjomandssang"
  and Telemann "Taenzchen".

## 8. Limitations (disclosed, by ruling)

- **Uncredited arrangements of pre-1910 works stay in** (director 2026-11-24, Q4: no title-word rule, which keeps the
  frame genre-blind). Examples are TTBB and SATB versions of songs and hymns, Clair de lune with a tenor sax part,
  Apres un reve for alto sax, Up on the Housetop for ukulele duo (val), and "O Sole Mio 2016"
  (test). (Gymnopedie No.1 for guitar was found by the review and is excluded.) Many admitted records have guitar parts, among them transcriptions
  of keyboard or orchestral works. Eval's two Q4 cases (the Radetzky March for winds and the BWV 812 menuets for harp)
  were found to be re-scorings under the item-2 review and are excluded.
- **The Entertainer for capo guitar** (`pdmx:Qmaa6zgW92mEVQXRgeDnZEJVkdWMJzJDKx31rgGfC1nMdK`, test): a re-scoring found
  after the pin (2026-11-24, eval post-draw audit), visible only in its part names (a capo guitar plus two classical
  guitars). It is kept and disclosed under the stopping rule, and is held-out only. Contrast the BWV 1068 Air for
  voice and piano, which was found before the pin and excluded.
- **Found arrangements only.** Q4 as narrowed by the director on 2026-11-24: uncredited arrangements stay only where
  nothing has been found. A found one is excluded (section 7: 114 re-scorings or reductions, 6 continuo realisations). The
  re-scoring review covered every title that names an instrument or voicing, and credits phrased "for <instrument>". Uncredited realisations or re-scorings that name
  none may remain.
- **Edition credits:** 346 admitted new PDMX records carry a plain modern edition credit (train 315, val 13, test 18)
  and are kept by ruling. Editions may carry editorial dynamics, slurs or ornaments.
- **Undated works stay.** The fact-checks could not date Kreutzer "Studentersang", Wetterling "Dryckesvisa", Reissiger
  "Norsk Sjomandssang" or Telemann "Taenzchen". No later date was found, so they stay.
- **Composer death as an upper bound.** PDMX works dated by the composer's death (FRAME a1) may have first appeared in
  print later. The fact-checks found this for the Charpentier Te Deum and the Paganini Centone, both excluded.
  Others like them may remain.
- **v1.4.2 records and the arranger screen** (director 2026-11-24, after eval's run-8 tag check):
  - v2's PDMX arranger-creator screen is applied to every v1.4.2-origin record in train, val and test, as one
    registered rule applied uniformly. No other v2 screen is extended to v1.4.2 records.
  - A field that is only a transcription or encoding note is an edition credit (ruling 6) and is kept. Such a note says
    the encoder transcribed, encoded or edited a cited source, and has no arrangement, realisation or version wording
    (committed pattern `mtdata.scores_v2.is_encoder_note`). A bare name or any arrangement wording excludes.
  - Excluded (1): `pdmx:QmP459Gg8em3qE6QpfaoCogABdTCaPp16WSM2ZP41nUu4o` "Frog Legs Rag" (test; arranger "Jake
    Schembri").
  - Kept (572, all OpenScore: Lieder 455, String Quartets 117), train 512 / val 28 / test 32. By the note's form:

    | note | n | train | val | test |
    |---|---|---|---|---|
    | Transcribed by X from IMSLP / the IMSLP file(s) ... | 446 | 398 | 23 | 25 |
    | Transcribed from IMSLP #N ... | 70 | 62 | 5 | 3 |
    | Transcribed from the IMSLP file(s) at URL | 50 | 46 | 0 | 4 |
    | other spellings ("Transcribed markpearse from ...", "Transcribel by ...") | 4 | 4 | 0 | 0 |
    | Originally transcribed by X ..., then edited by Y | 1 | 1 | 0 | 0 |
    | This score is a part of the OpenScore ... Corpus | 1 | 1 | 0 | 0 |

  - Consistency with B1 on new records: the only new PDMX record B1 excluded for an encoder-style arranger note
    (Vierendeels, "Transcriptor ... Basso Continuo ...") also credits a continuo realisation, so it stays excluded.
- **Hasse "Marsch aus Ezio"** (`pdmx:Qme9CviV...`, val) is excluded under the reduction ruling. The only Marcia in Ezio
  (Dresden 1755, D-Dl Mus.2477-F-7, score pp.36-37) is for stage band and orchestra in D major. The file is one keyboard
  part transposed to F.
- **Eval's pre-draw tag check of run 8 (non-blocking notes, disclosed):**
  - **Minuet pool part names:** the Telemann Menuet (`pdmx:QmTDuoKd...`) is on a soprano recorder, and the Purcell
    Minuet (`pdmx:QmUU8bnb...`, 3 unnamed parts) and Haydn Minuet (`pdmx:QmYXJmR4...`, 2 unnamed parts) have generic
    part names. Their scoring shows only in the parts, so they stay under the parts-only rule.
  - **Duplicate pieces inherited from v1.4.2 in pools drawn whole:** The Entertainer twice in rag_cakewalk
    (`craigsapp__joplin:kern/entertainer` and `pdmx:QmRbzKhm...`, both test). In minstrel_parlour, Camptown Races twice
    (`pdmx:QmRhthvB...` val, `fostr04` test) and Gentle Annie twice (`pdmx:Qma4kDdp...`, `fostr07`, both test). So
    rag_cakewalk yields 9 prompts from 8 pieces and minstrel_parlour 12 from 10. The prereg rule is per record.
  - **Old Zip Coon:** `music21-corpus:ryansMammoth/OldZipCoonReel_A#0` ("Old Zip Coon -- Reel", Ryan 1883) carries
    minstrel_song and reel but no coon_song. The v1.4.2 title-genre rule (the title tag must agree with the dance
    rhythm R:reel) removed coon_song, so it is eligible for calib1890 minstrel_parlour. It is an 1834 minstrel tune,
    not an 1890s ragtime-styled coon song.
  - **calib1890 nocturne pool:** 5 records, exactly the minimum; main1909 has 6.
- **The split rule's span link reads only the first and last voice** (director 2026-11-24, after the model lane's
  tokenizer audit). `build_scores.bar_spans`, as Amendment 5 registers it, hashes 4-bar spans of the first and last
  voice in score order only. So copies of material in inner voices are invisible to the split rule.
  - Under the registered link there are 0 cross-split pairs in build 10, so nothing was missed by a bug and there is no
    build 11.
  - With the same encoding on every voice (rare = in 25 works or fewer): 982 train/held-out pairs share at least 1
    rare span, 39 at least 3, 9 at least 8. By origin (train to held-out): v1.4.2 to v1.4.2 628, v1.4.2 to new 160,
    new to v1.4.2 97, new to new 97 (`span_pairs_build10.md` / `.csv`).
  - Pairs involving new records: the Faure Tantum Ergo op.65/2 copies (87 spans; different part counts and order),
    Mozart K.622/ii (72; a single clarinet part against the full score), and Gounod's Ave Maria against Bach's BWV 846
    (30; Gounod's piece is built on the prelude).
  - Both records v1.4.2, kept by the frozen rule that v1.4.2 split assignments stand: Beethoven sonata 7/iii (asap /
    craigsapp), Stefani r-1579 / r-1431, the Lilius Credo / Missa Patrem, and Moniuszko "Ruiny" (r-692 / r-1740).
  - The copy-free held-out set for Amendment 6 item 10 uses the stricter all-voice encoding
    (`heldout_train_spans_<experiment>.json`, `scripts/v2/heldout_train_spans.py`). Formulaic means a span in more
    than 25 works of the split rule's own population: the 22,919 works A5 clustered in build 10, rebuilt with
    `scores_v2`'s steps. main1909: 966 of 1,109 test records are copy-free. calib1890: 722 of 853. The registered link
    connects 0 test records to train in either experiment.
- **Ablation caveat:** 46 v1.4.2 test records (66 pairs) share 1-3 all-voice spans with a train record new in v2
  (`span_pairs_build10_v142test_newtrain.csv`). None is linked by the registered rule. Eval may report the ablation
  with those records dropped, descriptively (director 2026-11-24).
- **Metadata strings are not fed to the model.** 43 new records have composer strings with post-1909 life dates, but
  the loader reads only the ABC body, which holds X/M/L/K/V lines only.

## 9. Leakage audit

Build 10: CLEAN (`work/v2/leakage_audit_v2_run10.md`):

- **Split integrity, recomputed with the auditor's own surname normaliser** (independent of `scores_v2`; both name
  orders, initials, particles, compound surnames): 0 cross-split title-key or span links, new-new and new-v1.4.2,
  across all 22,354 records plus the 564 split-integrity exclusions. All 3 copies of The Entertainer are in test. The
  Bach chorale titles are each in one split.
- **The 23 changes follow Amendment 5.** The auditor's recomputation reproduces 14 exactly. In the other 9 the build is
  more conservative, never less: over the whole build, 435 works that the build excludes would be allowed by the
  independent key, and none goes the other way.
- 16,735 v1.4.2 records with no split change; the 120 found arrangements and 43 found dates are applied;
  `rescoring_scan.py` returns 0; regression clean; no post-cutoff date and no post-1909 music.

Low notes (disclosed):

- **Compound surnames (fixed in code after the pin, data unchanged):** `_surname` had given different surnames for the two
  orders of a compound name ("Saint-Saens, Camille" gave "saint", "Camille Saint-Saens" gave "saens"). Fixed by the
  director's ruling with `_surnames`, which gives both orders a shared key (compound joined plus its parts, with tests).
  A `scores_v2` rerun with the fix produced train, val, test, references and works.parquet byte-identical to build 10,
  so build 10 (9d5b5100) stays the pin. A full rebuild would differ only in the manifest's git_head and
  scores_stats.json run time.
- **Over-exclusion:** about 435 works are excluded more conservatively than the rule needs (for example all 52 Arban
  cornet-method movements). This costs training data and is not a leakage issue.
- **Camptown Races in val and test:** it is in val (2 copies), and in test as `humdrum-tools__foster-songs:kern/fostr04`
  "Gwine to Run All Night (or 'De Camptown Race')". The registered title rule keys that record differently, and the
  two share no span. This follows the rule but is a same-song pair across val and test; eval is told.
- **Held-out changes since the run-9 freeze:** 3 records moved into held-out and 9 moved out (section 7).


Run 9 (superseded): CLEAN under the director's 2026-11-24 rulings (`work/v2/leakage_audit_v2_run9.md`):

- split integrity 0; 16,735 of 16,736 v1.4.2 records present, none changed split; the missing one is the Frog Legs Rag,
  absent from every file;
- `is_encoder_note` re-run independently over all 932 v1.4.2 MusicXML records: 573 non-empty arranger fields, exactly 1
  not an encoding note (Frog Legs); the 572 kept are all OpenScore transcription notes, with 0 arrangement wordings;
- the 120 found arrangements and 43 found dates are applied; `rescoring_scan.py` returns 0;
- references 578, calib1890 drops 0 of 128, OMR 9, proto_blues 0, no record past its cutoff, 0 cross-split
  duplicates; no post-cutoff date and no post-1909 music.

Held-out note for eval: test has one rag comparator fewer (the Frog Legs Rag), in addition to the 6 membership changes
since the run-4 freeze.


Run 8 (superseded): CLEAN under the director's 2026-11-24 rulings (`work/v2/leakage_audit_v2_run8.md`):

- split integrity 0 (span and title-key links); v1.4.2 unchanged apart from the 14 tag removals; no kept work changed
  split in run 8;
- the 119 found arrangements, the abbreviation hits and the 43 found dates are applied;
- the 22 additions have review rows and no credit, reduction or date problem;
- `rescoring_scan.py` returns 0;
- references 578, calib1890 drops 0 of 128, OMR 9, proto_blues 0, no record past its cutoff, 0 cross-split
  duplicates;
- no post-cutoff date and no post-1909 music in any admitted record.

The audit ran capped at 4 workers inside a systemd scope.
 Run 7: NOT CLEAN narrowly (`work/v2/leakage_audit_v2_run7.md`). Run 6: NOT CLEAN narrowly (`work/v2/leakage_audit_v2_run6.md`; section 7).

Run 4 (superseded): CLEAN (`work/v2/leakage_audit_v2_run4.md`):

- the 6 found arrangements are absent everywhere, and the diff against run 3 is exactly -6/+0;
- span and title-key links across splits are 0, and no v1.4.2 record changed;
- the score files match the manifest, and the text is identical to run 3;
- references 578, calib1890 drops 0 of 128, OMR 9, proto_blues 0, and no record past its experiment's cutoff.

Still disclosed and low, as before: 24 + 22 duplicate text ids inherited from v1.4.2; uncredited arrangements of
pre-1910 works, kept by ruling; 3 Mutopia credits to period arrangers (Broadwood, Fuller Maitland, J.T.R. 1882).

The run-3 audit (CLEAN WITH NOTES, `work/v2/leakage_audit_v2_run3.md`) found:

- **Split integrity:** span and title-key links across splits are 0 (new-new, new-v1.4.2 and v1.4.2-v1.4.2),
  recomputed independently with the kern OTL titles filled.
- **Removed ids:** every removed id is absent, including all B1/B2/B3/R1/R2 and copyright-notice ids. 0 admitted PDMX
  files have an arranger creator or a post-1909 copyright notice.
- **Dedup replacements:** the 2 works admitted in place of removed near-duplicates have no credit or date problem.
- **Regression:** 0 cross-split duplicates by five measures; 578 references with 0 overlap; 0 of the 128 calib1890
  drops; 9 OMR movements; proto_blues 0. No main1909 record is after 1909 and no calib1890 record after 1890. The score
  files match the manifest.
- **Notes:** the continuo realisations, excluded in run 4. Also, the newly admitted Mutopia work can be identified only
  by count; per-run works lists are kept from run 3 on (`work/v2/build_run3/`, `work/v2/build_run4/`).

The `proto_blues` ids are none: no admitted record has a title matching `(?i)\bblues\b`.

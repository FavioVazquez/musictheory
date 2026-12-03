NOT CLEAN

# Leakage audit: build/v2 (manifest sha256 fd05347a…, git_head a533ed5), 2026-11-24

Auditor: leakage-auditor agent. I only read data/build/ and data/src/; this file is my only write in the repo.
Scratch scripts and outputs are in $TMPDIR/la2 (= $TMPDIR/la2).

**Snapshot.** sha256 of the score, calib1890, eval_only, works.parquet and text_docs.parquet files equals
build/v2/manifest.json (9/9). The two text_train files have the manifest sizes and mtimes 14:26 and 14:41,
before the audit started. HEAD later moved to 53251ac, but that commit only adds reports/scripts (3 files, no
src/ change).

## Verdict

**NOT CLEAN for the freeze, because of the score side.** The text side is clean: it is byte-identical to the
audited v1.4.2 text, except for the `experiments` edits and the 35 + 64 listed drops. The split mechanics are
correct as computed. The blockers are content admitted by the new-work adapters:

- **B1 (high).** 73 new PDMX records carry arrangement, transcription, performance or realisation credits that
  FRAME (a1) says must be rejected: 67 train, 1 val, 5 test, and 61 of them are also in calib1890.
  - Cause: `sources_pdmx.screen()` (src/mtdata/sources_pdmx.py:80-91) only reads credit-words, words,
    work-title, movement-title and rights. It never reads `<creator type="arranger">`, and `_ARR` (line 76) misses
    "transcr:", "Simplified", "Arranjo", "as performed by", "Realization", "for String Orchestra" and
    "pour orchestre".
  - Worst case: `pdmx:QmRuHYuoMBdRXfD8JHkzE9eCv22XV2RFGhhmrAjmbYPGdk`, "The Star-Spangled Banner (as performed by
    James Charles)". It is a 21st-century performance transcription with "Swing"/"Straight" text marks
    (encoding 2025-01-14). It is at build/v2/train.jsonl:13276 and build/v2/calib1890/train.jsonl:9163.
  - Telemann sonata realisation (© 1986): build/v2/train.jsonl:14176 and calib1890/train.jsonl:10001.
- **B2 (high).** Satie, "Enfantillages pittoresques" (composed 1913) is dated 1890 from the Mutopia `date` field.
  - Records: `mutopia:SatieE/enfantillages_pittoresques/enfantillages_pittoresques-lys:mvt1..3`, 3 records, at
    build/v2/train.jsonl:11786-11788 and build/v2/calib1890/train.jsonl:7795-7797.
  - The .ly header itself says `source = "Paris: E. Demets, 1914. Plate E. 1819 D."` (line 30) against
    `date = "1890"` (line 29).

## Results per check

| # | Check | Result | Numbers |
|---|---|---|---|
| 1 | Split integrity (A5) | **PASS on the build's own data; FAIL on the title-key arm once kern titles are filled** | span links new-new 0, new-v1.4.2 0 (also 0 with no >25 cap); title-key 0 with the builder's titles, 31 groups / 49 held-out works with `!!!OTL` titles; v1.4.2 16,736/16,736 same split and content; 564 exclusions absent |
| 2 | Duplicates train vs val/test | PASS | dedup_hash 0, exact abc 0, abc body 0, whitespace-free body 0, ≥50% 24-note window near-dups 0 |
| 3 | Dates | **FAIL (data error, B2)**; rules applied | 0 main1909 >1909, 0 calib1890 >1890 (by record years); 0 death-bound/Mutopia/ODT admits in 1895-1909; all 143 admits in 1895-1909 carry A4 (137) or scan-imprint (6) publication evidence |
| 4 | OMR | PASS | 9 admitted, all `fail=no`; 0 of 8 fails; the other 3 passes were dropped by split integrity |
| 5 | Reference placement | PASS | 578 = 176 + 402 (Creighton 151, Densmore 244, Scriabin 7); 0 ids, 0 dedup_hash, 0 abc bodies, 0 near-dups in train/val/test/calib; loader refuses the file |
| 6 | calib1890 drops | PASS | 0 of 128 in calib1890/text_*; all 128 remain in main files without the calib1890 tag |
| 7 | Text streams | PASS | v2 text = ordered line subsequence of v1.4.2 (bodies identical); see section 7 for term counts |
| 8 | Metadata / PDMX screen | **FAIL (B1)** | 73 credited arrangements etc.; uncredited instrumental arrangements in addition |
| 9 | proto_blues | PASS | 0 admitted titles match `(?i)\bblues\b`; all 11 matching titles in works.parquet are in eval_only or excluded |

## 1. Split integrity (v2 Amendment 5), recomputed independently

**Method.** Script $TMPDIR/la2/score_audit.py works only from build/v2/{train,val,test}.jsonl, works.parquet
(for titles and dedup_hash) and build/v1.4.2.
- 4-bar spans: same algorithm as `build_scores.bar_spans`, reimplemented with exact blake2b keys instead of
  `hash()`. A spot check of 300 records gives the same span counts as the builder in 291/300.
- Pool: all 22,590 main records.

**Results.**
- **Bar spans.**
  - Non-formulaic spans (shared by ≤25 works) linking records of different splits: new-new 0, new-v1.4.2 0,
    v1.4.2-v1.4.2 0.
  - With no formulaic cap at all, the counts are still 0/0/0.
- **Title key** (my reimplementation of `_wkey`, scores_v2.py:387-396), using works.parquet titles: new-new 0,
  new-v1.4.2 0.
- **But 821 admitted new works have no title** in works.parquet. 577 of these are kern (lassus-tricinium 537,
  schubert-dances 17, lassus-bicinia 12, schiorring 11), so `_wkey` returns None and the title arm never ran for
  them.
  - I filled the titles from each kern file's `!!!OTL` (798 filled). That gives 31 title-key groups that span
    splits, all Lassus, e.g. ('lassus', 'in te domine speravi'): 11 train + 1 val. In total 49 held-out new works
    are title-linked to train works.
  - The tricinium repo is organised as analytic excerpts of the same pieces (cadences/, melisma/, cambiata/,
    diminished-fifths/, non-consecutive-parallels/).
  - Material overlap over 487 cross-split pairs (LCS of voice-1 interval+duration sequences): 465 share <4 events,
    21 share 4-7 and 1 shares 8. That pair is
    `…lassus-tricinium-project:kern/cadences/7a86ae0e-…` (train) vs `…/melisma/c3da5d9d-…` (val): identical
    8-event voice-1 lines.
- **v1.4.2 records:** 16,736 of 16,736 are present with the same split. Every field is equal except the two added
  ones (`omr`, `proto_blues`).
- **The 564 "split integrity" exclusions** (pdmx 376, Mutopia 116, schubert-dances 39, vivaldi-op6 15,
  schiorring 12, kittel 3, omr 3) appear in none of train/val/test/reference/calib1890. 0 of the 6,196 excluded
  new works appear in any file.
- **Note on counts.** New per split is 5,483 train / 261 val / 286 test. The log's amendment5 counters are
  5,488/261/281, because the top-up moved 5 works to test afterwards: 3 PDMX nocturnes, 1 danza and
  craigsapp scriabin op05 no02. My recomputation includes the moved works and finds no links for them.

## 2. Duplicates

Between train and val/test the groups spanning splits are 0 for each of:
- dedup_hash (none missing among the 22,590);
- exact abc;
- abc with header lines removed;
- the same with whitespace removed;
- near-duplicates (≥50% of the smaller work's 24-note windows, windows in >50 works ignored), both involving a new
  work and v1.4.2-only.

## 3. Dates

- **Year limits.** No main record lacks a year, has year/first_pub > 1909, or lacks main1909. No calib1890 record
  has year/first_pub > 1890. calib1890/*.jsonl equals the set of main records tagged calib1890 (0 differences);
  splits are the same, and there are no rag/cakewalk/coon_song tags.
- **New admits by year_source:**
  - composer_death_upper_bound 5,234;
  - Mutopia date field 446, plus 97 marked uncertain and widened by +10;
  - !!!ODT 21, !!!PDT 14;
  - A4 first publication (various), scan imprint 9.
- **1895-1909.** 143 new admits fall in this range. All have first_pub_year set: A4 137, scan imprint 6. 0 are
  dated by death bound, Mutopia date or !!!ODT, so N-13 was applied.
- **Decade-end rule.**
  - The decade rule ran on 1 record: `mutopia:LassusOd/samia/samia-lys:mvt1` ("Mid-to-late 1550's" → 1559).
  - Ranges by latest year: I recomputed `v2_rules.decade_end` and the latest year over all 1,159 Mutopia date
    strings. 1 record falls below the latest year: `mutopia:Yaniewicz/leslanciers:mvt1` ("c1860" vs year 1848).
    It changes no experiment.
- **Data errors that the rules let through:**
  - **B2:** Satie Enfantillages pittoresques ×3 (see the verdict).
  - **M3 (calib1890, medium):** the composition year is used where first printing came after 1890. Mutopia sources
    name only later editions:
    - Gnossiennes 1-3, `mutopia:SatieE/Gnossienne/no_{1,2,3}:mvt1`, date 1890, sources Salabert/Rouart-Lerolle
      1913;
    - Gymnopédie No. 2, `mutopia:SatieE/gymnopedie_2:mvt1`, date 1888.
    - From memory, not checked: Gnossiennes first printed 1893, Gymnopédie 2 in 1895 (needs fact-checker).
    - All are tagged calib1890.

## 4. OMR

- **Admitted:** 9, all with `omr: true` and engine audiveris-5.11.0. All 9 have `fail=no` in
  reports/v2/omr/handcheck.csv: 0f6bbef6…:mvt2, 30ba17ba…:mvt3, 354b7a90…:mvt4, 5fd97369…:mvt1, 7707f8fb…:mvt1,
  91956cad…:mvt2, 91956cad…:mvt4, 9726acc2…:mvt3, d7264e64…:mvt1.
- **The 8 fails** (fb488c72…:mvt8, 1c95834b…:mvt3, 7ef040dd…:mvt6, e97a285e…:mvt1, 20853b1d…:mvt1,
  51472855…:mvt1, 6fbd7411…:mvt5, efcea604…:mvt16) are all `excluded` with reason "failed the OMR hand check".
- **The remaining 3 passes** (efcea604…:mvt1/mvt7/mvt11) were excluded by split integrity.
- **Other OMR output:** no OMR record outside the 20 hand-checked items is admitted.

## 5. Reference placement

- **Counts:** eval_only/reference_post1911.jsonl has 578 records, 176 of them from v1.4.2. The 402 new ones are
  craigsapp/densmore-teton-sioux 244, creighton-nova-scotia 151 and scriabin 7.
- **Overlap with training files:** 0 reference ids in calib1890. 0 reference dedup_hashes in train/val/test or
  calib1890. 0 identical abc bodies. 0 near-duplicates against main.
- **Loader:** `work/loader/corpus.py` check_path refuses it ("lives under an eval_only/ directory"), and
  check_training_path refuses test.jsonl and calib1890/test.jsonl. check_experiment_source refuses calib1890
  from the shared files. finalize_report.json says `reference_post1911_refused_by_loader: true`.
- **Information only:** 5 main-train/reference pairs share 1-3 non-formulaic 4-bar spans, e.g.
  `craigsapp__joplin:kern/combination` (train, 1896) and the essen deut0881/deut4521 tunes vs reference deut3229.
  These are tune families or quotation, and nothing post-cutoff enters training.

## 6. calib1890 drops (CALIB_DROPS v1.4.1: 92, v1.4.2: 36)

- **calib1890 files:** I streamed all 8 text files of v1.4.2 and v2 and hashed each line with `experiments`
  removed. 0 of the 128 ids are in calib1890/text_train.jsonl or calib1890/text_val.jsonl.
- **Main files:** all 128 are still in the main files (91 + 35 in text_train, 1 + 1 in text_val), and none of
  them is still tagged calib1890 there.
- **The v1.4.2 main1909 24** are in no file.

## 7. Text streams

- **Proof of no new text.** v2 text = v1.4.2 text: every v2 line equals a v1.4.2 line in order, with
  `experiments` removed before hashing.
  - main text_train: 862,512 → 862,477 lines (−35, exactly the 35 doc_actions drops). 163 docs lost the calib1890
    tag. 0 bodies changed.
  - main text_val: 4,217 → 4,217. 2 docs lost the tag, 0 bodies changed.
  - calib1890/text_train: 730,886 → 730,822. −64 = 27 doc_actions drops + 37 docs whose calib1890 tag was
    removed by the v2 date checks, so all are explained.
  - calib1890/text_val: unchanged.
  - **So any term hit in v2 text is inherited from the audited v1.4.2 text.**
- **Release scans.**
  - work/logs/release-v2/canary.log: 0 hits on all four files (862,477 / 4,217 / 730,822 / 3,583 records).
  - scan.log (audit_scan s9739cbe1) violations {} and val_dup 0 for all four.
  - Its post_cutoff_terms hits are false positives in the samples I read: "great war"/"charleston" (city);
    "u-boats" = OCR "gnu-boats"/"guu-boats"; "twelve tone" in the period sense ("combinations as those of four,
    five, eight and twelve tones", ia:choirsmusi00mees 1901); "movie(s)" = OCR "motion"/"move".
- **My own term scan** (regex list in $TMPDIR/la2/text_scan.py and pat2.txt).
  - main text_val, full pass: ragtime 2, rag-time 1, coon songs 1 and two-step 2 docs are allowed pre-1910 uses
    (ia:02776114.1434.emory.edu 1908, loc:02007311 1902). "Joplin" is the Missouri town, "Ellington" a place or
    person, "Schoenberg" is Lord Schomberg Kerr (OCR), "boogies" are 1801 medicated bougies, "MIDI" is OCR, the
    chord-symbol-like tokens are OCR, "funk" is a surname. No jazz/jass/bebop/twelve-tone/atonal/synth/URL/email
    hits.
  - calib1890/text_val: 0 hits.
  - Ripgrep pass over the main and calib1890 text_train files (pattern file pat2.txt, PCRE, case-insensitive,
    also matching after a literal "\n"). There are 0 matches for jazz/jass, dixieland, tin pan alley, atonal,
    dodecaphon, synthesizer, Gershwin, swing band/music/era, rhythm and blues, blues singer/song, e-mail, http(s)://
    or www.
    - main text_train: 1,252 matches in 832 lines.
      - Allowed pre-1910 words: ragtime 260, two-step 240, rag-time 106, cake-walk 77, coon song 72, cakewalk 18,
        coon-song 16.
      - The rest, 378 contexts all read, are false positives:
        - "Schoenberg/Schönberg" 240: surnames, the Pittsburgh Schoenberger works, a Potsdam street;
        - "twelve tone(s)" 68: the chromatic scale in the period sense;
        - "world war…" 55: "Wide, Wide World Warner", "old-world wars", "world warn't"; loc:04017696 (1904) "Wars,
          world wars about me gleam" is a Cuchulain poem;
        - "Hitler…" 23: OCR of "hitherto"/"histories";
        - "fox-trot/foxtrot" 33: a horse gait (loc:02030259 1903 "the running-walk and the fox-trot") or OCR;
        - "rock and roll…" 14: "rock and rolled/roller";
        - "turkey trot" 6: gait or dialect;
        - "Strawinski" 5: Polish surnames;
        - "be-bop…" 11: OCR ("Beboptopot");
        - "television" 1: OCR, 1822;
        - "film star" 2: "film started".
    - calib1890/text_train: 316 matches, 0 ragtime/rag-time/cake-walk/coon song. The single "two-steps" is an
      1858 walk ("a four steps or two-steps constitutional walk", blbooks:001354849). All other matches are the
      same false-positive classes as main.
- **Inherited, low:** 24 ids occur twice in main text_train and 22 in calib1890/text_train, with different
  bodies (e.g. blbooks:002212985, blbooks:001454460). v1.4.2 has the same duplicates.

## 8. Metadata leakage and PDMX screen

**What the model sees.** The loader feeds only the `abc` body (`record_mode_and_body`, corpus.py:134). New abc
contains only X/M/L/K/V lines (6,030 records), with no comments, quotes or decorations. So the metadata strings
themselves do not reach the model, but the arrangements they reveal do.

**B1: 73 admitted new PDMX records with arrangement-type credits** (`<creator type="arranger">`, or credit text
with arr/transcr/simplified/realization/"as performed by"/"for organ"...). Full list in
$TMPDIR/la2/pdmx_flagged.csv.
- About 7 are period, self or mis-tagged credits and are fine: Marot as "arranger", Encina, Sistino, BWV 974 by
  Bach, Horsley c.1824, Kjerulf.
- About 36 are modern editors of early music credited as "Arr." or "ed.": André Vierendeels ×~20, Ross Jallo ×7,
  Jeffrey Quick ×3. These are breaches of the rule as written, but low musical risk.
- About 30 are modern re-scorings, simplifications, performance transcriptions or realisations. These are the ones
  that matter:

| id | split | calib | what |
|---|---|---|---|
| pdmx:QmRuHYuoMBdRXfD8JHkzE9eCv22XV2RFGhhmrAjmbYPGdk | train | yes | Star-Spangled Banner "(as performed by James Charles)", Swing/Straight marks |
| pdmx:QmW9PZHGMbLfcYqeUt7FFTw3duC1brNoEnwSiFxLrJfWiu | train | yes | Telemann sonata for trombone, "Realization of the Figured Bass by Robert Veyron-Lacroix", "© Copyright 1986 by International Music Company" |
| pdmx:QmNUgqh6xeExZUDA8aebW3BTGSS1GbzYjPhnboj5xhvQQX | train | no | Ravel Pavane "for String Orchestra", arr. Emily Pynn |
| pdmx:QmTR9N2K6JUED4hrti7ZwErFEMqaoRGrYVyCZAEJj2R8zP | train | yes | "Virgil Fox BWV 478 Come Sweet Death" (20th-c. organ arrangement) |
| pdmx:QmTSjUYDn7QhX7zNhpgBkAYjmqDJXyNcCTPpuYTcHz6NqF | train | no | Elgar Nimrod "Simplified" |
| pdmx:QmUmyJufsW25moTgmLwAfcWikX64ckfHQE4bLFmFTevK8R | train | no | Rachmaninoff Piano Concerto No. 2, "Arranjo de Gabriel C. Lanzi" |
| pdmx:QmasebjK6w22ET2p8DU5orvybuYrp61n8JcCwg244KHALy | train | no | Monti "Czardas for Organ", arr. Jonas Turner |
| pdmx:QmeijYCNKEK6JUWi5XBgTdmVyWGXARSnsQNCRGhNsiVJYv | train | no | Dukas Sorcerer's Apprentice "arranged by Michael Urbanski" |
| pdmx:QmSs39BMgee1AD4TYD4kJNZuAcved3jt316TsRXJbdmVsi | train | no | Elgar Pomp and Circumstance No. 1 Trio "For Organ Solo" |
| pdmx:QmePMZG99vKwzeFiQY5vD1JSohQk3ypPqNY8jSkU2cHTa1 | train | yes | Bizet Carmen overture for piano, "Transcr. Armando Tinajero" |
| pdmx:Qmcnpdd7bXsXWkbWLHgDsFrd8zjJxD44u6xQM4EdStyhBu | train | no | Gounod Ave Maria "Arranged by Shigeo Ida" |
| pdmx:QmY8ATzvUKwYC2M4QfMkeAzdgLkxHEJsgoq4Ry3FCyaR8U | train | yes | Rossini Barber, "Arranjo: Igor Santander" |
| pdmx:Qme73gBJSMZFaW1FXzHs89Jx6FZYqRemEuhiWVAXcj9NuK | train | no | Saint-Saëns Panis angelicus, arr. Andrew Crookall |
| pdmx:QmbyrhsLd2ybnMU8KwRPAomcbxEAFQZjTkRwf1ucBL7msx | train | yes | Haydn op.76/5 IV, arranger "Ian F Bennett 2019" |
| pdmx:Qmcexiq5o1g97hhboHiPG3rpJqZf1Q2pPj55MWNCAp2TvT | train | yes | Bach BWV 244/68 "transcr: Guus Laeven" |
| pdmx:QmTF3yNte8bwispUkt3aCj9C9WrdbkJCPDYwjQ6W1FAF2S | **test** | no | O Canada for sax quartet, arr. Christopher Cayen |
| pdmx:QmegE3sREqcWQLxETiZxoZBk1Wz58xt4CEPzvfUUMwSG1m | **test** | no | Ravel Sonatine menuet "pour orchestre", arr. Guillaume Robert |

**M2 (medium, outside the registered rule).** These are uncredited instrumental arrangements. The FRAME (a1)
instrument screen only rejects anachronisms, so they pass. Examples:
- pdmx:QmTr6ji33VS2PXbewp421UBfWo5finZ6DHvinjuDtHbcji: Debussy Clair de Lune, tenor sax part;
- pdmx:QmbYBXXQACowd9eNEwbFAK11A11KZNS65MDYBECeeGL1rJ: Fauré Après un rêve, alto sax;
- pdmx:QmfWr4f577NHqJ5XFYZ6kLDn75VWHANs2Snd8UAwkVDEJe: Heller etude, sax ensemble;
- pdmx:QmYeuvcGisinXGLrodh6xHnU7cMoMV6HJBygdcXBBw6fje: O Holy Night, alto sax;
- pdmx:QmW8Qiep32adsbqF7WBeq8nXqZUc46ssG6XsyZRa8xcVp4 (val): Up on the Housetop, ukulele duo;
- pdmx:Qmaa6zgW92mEVQXRgeDnZEJVkdWMJzJDKx31rgGfC1nMdK: The Entertainer for capo guitar;
- 84 records with guitar parts, many of them transcriptions of keyboard or orchestral works.

The instrument screen itself has no drum kit, e-guitar, bass guitar, synth or theremin `part-name` in the admitted
records. "SmartMusic SoftSynth" (1,197 records) and "Synth Brass 1" occur only as `<instrument-name>`, which is the
MuseScore playback sound, not a part.

**Low.** 43 new records have a composer string with a post-1909 life date, e.g. "Erik Satie (1866-1925)" or
"S. Rachmaninoff (1873–1943)". These are metadata only and not fed to the model. Mutopia composer fields
"trad., arr. L.E. Broadwood" (mutopia:Traditional/oatsandbeans:mvt1) and "trad., arr. J.A. Fuller Maitland"
(mutopia:Traditional/wateroftyne:mvt1) are pre-1910 arrangers, so they are fine.

## 9. proto_blues

`proto_blues_ids` is empty and no record has `proto_blues: true`. No admitted train/val/test/calib record has a
works.parquet title matching `(?i)\bblues\b`. All 11 titles that match in works.parquet are in
reference_post1911 (Memphis Blues 1912, St. Louis Blues 1914 ×2, Yellow Dog, Hesitating, Aunt Hagar's, Jelly Roll,
wjazzd Kid Ory/Bix solos), or excluded (Gershwin gersh09, other wjazzd solos).

## Findings table

| Sev | What | Where | Evidence | Fix |
|---|---|---|---|---|
| high | Credited modern arrangements, transcriptions, performances and realisations admitted (B1) | 73 new PDMX: 67 train, 1 val, 5 test; 61 in calib1890 | src/mtdata/sources_pdmx.py:76-91 ignores `<creator>`; examples above | Make screen() read `<creator type="arranger"/"transcriber">` and every `<credit-words>`, and add simplif, transcr\b, arranjo, "performed by", realiz/realis, "for (string orchestra\|organ\|…)", "pour orchestre" to `_ARR`; rebuild scores_v2 |
| high | Post-cutoff Satie work misdated 1890 (B2) | mutopia:SatieE/enfantillages_pittoresques/…:mvt1-3, train + calib1890 | raw .ly line 29 `date = "1890"`, line 30 `source = "Paris: E. Demets, 1914…"` | Exclude; add a rule: a Mutopia `source` year that postdates the composition date and names a first edition (or whose composer died after the cutoff) needs a check before admission |
| medium | Title-key split arm void for 577 untitled kern works; 31 Lassus groups / 49 held-out works linked by title to train | WolfgangDrescher/lassus-tricinium-project (+1 bicinia) | `_wkey` returns None (scores_v2.py:387-396); titles exist as `!!!OTL`; 1 cross-split pair with identical 8-event voice-1 line | Have kern_v2 emit `title` from `!!!OTL`, rerun clusters, or put the whole tricinium repo in one split |
| medium | Uncredited instrumental arrangements in PDMX (M2) | ~10 sax/ukulele/organ examples, 84 guitar-part records | part-names listed in section 8 | Decide whether a rule is needed: part instrumentation that differs from the catalogued scoring (fact-check sample) |
| medium | calib1890 dated by composition year although first printed after 1890 (M3) | Satie Gnossiennes 1-3, Gymnopédie 2 | Mutopia date 1890/1888; sources only 1913/Dover | Fact-check first editions; exclude from calib1890 if printed after 1890 |
| low | "c1860" date string under a death-bound year 1848 | mutopia:Yaniewicz/leslanciers:mvt1 | mutopia_date_field "c1860", year 1848 | Take max(); no experiment changes |
| low | Composer strings with post-1909 dates in new records | 43 records | e.g. "Érik Satie (1866-1925)" | None needed (not fed to the model) |
| low | Duplicate text ids (inherited) | 24 main text_train, 22 calib1890/text_train | blbooks:002212985 … | Disambiguate ids in v3 |
| info | Train/reference share 1-3 4-bar spans (tune families) | 5 pairs | joplin combination vs pdmx-ref QmTwei… | None |

## Uncertain / not verified

- First-publication years for the Gnossiennes (1893?) and Gymnopédie No. 2 (1895?) are from memory and need the
  fact-checker. The Enfantillages date is backed by the file's own source line and the work's known 1913 date.
- I did not render the 73 + M2 scores to judge how much modern harmony each arrangement adds. The severity is
  set by the rule breach, not by measured musical change.
- PDMX coverage: I read `<creator>`, `<credit-words>`, `<words>`, `<rights>`, part and instrument names of all
  3,796 admitted new PDMX files. Arrangements with no credit and an original scoring are invisible to this check.
- The title-key result depends on `!!!OTL` being the work title. In the tricinium excerpts it is the psalm/motet
  title, which is the intended link.
- I did not hash the two 16-24 GB text files with sha256. I hashed every line instead (blake2b, experiments cut
  out), so the manifest/verify.log checks stand in for the whole-file hash.

## Commands (reproduce)

All read-only. Scripts are in $TMPDIR/la2.

```
sha256sum build/v2/{train,val,test}.jsonl build/v2/calib1890/{train,val,test}.jsonl build/v2/eval_only/*.jsonl build/v2/works.parquet build/v2/text_docs.parquet   # vs manifest.json
.venv/bin/python -I $TMPDIR/la2/score_audit.py $TMPDIR/la2/score_audit.json      # items 1,2,3,4,5,9 (Pool 14)
.venv/bin/python -I $TMPDIR/la2/kern_titles.py                                    # title-key with !!!OTL titles + LCS overlap
python3 -I $TMPDIR/la2/hash_scan.py OUT.json build/<v>/<file>.jsonl               # 8 files, Pool 14
python3 -I $TMPDIR/la2/cmp.py ; python3 -I $TMPDIR/la2/cmp2.py                    # text diff, calib drops, experiments
python3 -I $TMPDIR/la2/text_scan.py $TMPDIR/la2 v2_text_val build/v2/text_val.jsonl
rg --no-config -j1 -P -i -n -o -f $TMPDIR/la2/pat2.txt build/v2/{text_train,calib1890/text_train,text_val,calib1890/text_val}.jsonl
.venv/bin/python -I $TMPDIR/la2/pdmx_meta.py $TMPDIR/la2/pdmx_meta.json           # <creator>/credits/parts of admitted PDMX
.venv/bin/python -I $TMPDIR/la2/pdmx_inst.py ; .venv/bin/python -I $TMPDIR/la2/pdmx_class.py
grep -n 'date\|source' raw/github/MutopiaProject__MutopiaProject/ftp/SatieE/enfantillages_pittoresques/enfantillages_pittoresques-lys/enfantillages_pittoresques.ly
.venv/bin/python -I -c "import sys; sys.path.insert(0,'work/loader'); import corpus; corpus.check_path('build/v2/eval_only/reference_post1911.jsonl')"   # raises LeakageError
```

# leakage-auditor report on f29edae (v2 tokenizers, build v2 run 10), 2026-11-24

> Committed copy of runs/v2-tok/audit-f29edae.md (sha256 18562be72fabe7ba46c648dadf327b50bde2ee522932819bf1469e591d0a3d28). Only changes: the session scratch path is written as $TMPDIR/scratchpad/, and the data checkout name is dropped from one grep pattern (2026-11-25, repo-relative paths).

## Verdict: both tokenizers are CLEAN

- **main1909 645c3738: CLEAN.** The vocabulary and the inputs are clean.
- **calib1890 d1c0d8bf: CLEAN.** The vocabulary and the inputs are clean.

There is one finding, and it belongs to the data lane, not to the tokenizers. Copies of the same work still sit on both sides of train and val/test in build 10. The Entertainer is fixed. Other cases of the same kind remain, and they contradict the "0 span links" line in the data lane's LEAKAGE_AUDIT.md. Nothing from after the cutoff gets into either vocabulary through this.

It blocks pinning only if the data lane fixes it by changing train.jsonl. If they fix it by removing the held-out copies instead, the train sha256 values stay the same and these tokenizers remain valid. Decide which way the fix goes before pinning.

## Findings

| Sev | What | Where / evidence | Fix |
|---|---|---|---|
| medium (data lane) | Same work in train and test or val; the build's title+surname link rule misses these | **Exact 4-bar spans (all voices, span found in at most 25 records):** see table below. Probe pairs are listed train ↔ held-out. | Exclude the held-out copies so train.jsonl stays the same. Re-run both probes. Tell the eval lane which pairs were found. |
| | | **Melodic probe (top voice, transposition-invariant, 10-grams, pairs sharing at least 10 grams and at least 20% of one side):** main1909 has 114 pairs (53 of them with test, 19 involving a record new in v2); calib1890 has 51. See examples below. | Same as above |
| low | Most melodic pairs are tune families from before v2 (O'Neill ↔ Ryan's Mammoth ↔ Aird reels; Essen variants) | Same output | Policy question for data and eval: the registered rule treats these as allowed |
| none | Possible tokens that are clearly not modern | See "Vocabulary" below | None |

**Exact-span pairs:**

| Pair | Splits | Shared spans | Notes |
|---|---|---|---|
| Fauré Tantum Ergo op.65 no.2, `pdmx:QmQQ6uJ8…` ↔ `pdmx:QmcXFptr…` | train ↔ **test** | 57 | main1909 only; both records new in v2. Same bars in the same positions, e.g. bar 21 in voice 1 and voice 7: `[EG] [EG]2 [EG] [EB] [EB]2 [EB] \| e2 d c [AB]…`. The composer spellings "Gabriel Fauré(1845-1924)" and "Gabriel Faure" do not match. |
| Mozart K622 mvt 2, mutopia ↔ `pdmx:QmbUn1kS…` | train ↔ val | 73 of the train record's 78 | Both new in v2 |
| Gounod Ave Maria (mutopia, new in v2) ↔ `asap:Bach/Prelude/bwv_846` | train ↔ val | 42 | The Gounod contains BWV 846 note for note |
| Beethoven sonata 7/iii, `asap:…/7-3` ↔ `craigsapp…/sonata07-3` | train ↔ val | 37 | Both already in v1.4.2 |
| Stefani "Hymn do św. Cecylii" ↔ Stefani "Benedictus" r-1431 | train ↔ val | 414 | Already in v1.4.2 |
| Lilius Missa a 4 voci Credo ↔ Lilius Missa Patrem | train ↔ val | 405 | Already in v1.4.2 |
| Moniuszko "Ruiny" r-692 ↔ "Ruiny" r-1740 | train ↔ val | 20 shared distinct non-rest bars | Already in v1.4.2 |

**Melodic-probe examples:**
- O'Carolan's Concerto (O'Neill) ↔ "Turlough Carolan – Mrs. Power" (pdmx, test): 114 grams, 63% of each side.
- Planxty Davis (O'Neill, train) ↔ Planxty Davis (pdmx, test): 62 grams.
- Arne's Rule Britannia (train) ↔ Horetzky no.45 Rule Britannia (test) and ↔ pdmx Rule Britannia (val).
- Aguado's A-minor study: pdmx (train) ↔ mutopia (test), both new in v2. This one is also in calib1890.
- Bonny Lass of Fisherrow: Dow (train) ↔ Aird (test).
- The Marseillaise: two train copies ↔ Essen france01 in val.

## Checks run

**1. Inputs**
- **Meta inputs:** each tokenizer's inputs are exactly its own experiment's train files. main1909 uses `train.jsonl` and `text_train.jsonl` at the build root. calib1890 uses `calib1890/train.jsonl` and `calib1890/text_train.jsonl`. No val, test, text_val, eval_only or other-experiment file appears.
- **Manifest:** manifest.json hashes to 9d5b5100…, and all four inputs' sha256 and byte counts equal its entries. I re-hashed the two ABC train files myself.
- **Recipe:** vocab 16384, mix abc=0.5,text=0.5, exclude_val_frac 0.0, max_record_chars 200000. The ABC keep_prob is 1.0, so every train ABC record went into the tokenizer sample, the Fauré and Mozart train copies included.
- **build_data.sh:** lines 36 and 66-80 take the inputs from `$SRC/train.jsonl` and `$SRC/text_train.jsonl` only.
- **Build log:** the manifest check passes before and after the builds. There are 0 "already scanned" lines. The canary scanned all four inputs fresh, with record counts 20314, 862477, 15778 and 730822.
- **Canary markers:** the four sha-keyed markers in runs/.canary hold the manifest sha256 values (a9cedb76, 5e8c2ac1, 13b83044, cfc1dc1f), with times from 23:15:39 to 23:30:22 UTC, inside the build. The older markers have no sha and cannot match, because the key includes the sha (modern_canary.py:263-272).
- **Code versions:** the newest change to the canary, tokenizer and corpus code is b7eda32 (22:46). f29edae touches only the tokenizer artifacts.
- **Files on disk:** the committed tokenizer files match SHA256SUMS and the copies in runs/data/v2-*/tok.

**2. Split links**
- The Entertainer is in main1909 test only (3 copies: `craigsapp__joplin:kern/entertainer`, `pdmx:QmRbzKhm…`, `pdmx:Qmaa6zgW…`). There are 0 copies in train or val. No train record shares any exact span, or more than 3 melodic 10-grams, with those copies. calib1890 has no Joplin at all.
- No id, `dedup_hash` or `cluster` value is shared between train and held-out in either experiment. All split assignments in the files agree with works.parquet.
- A title+surname scan gives 9 non-generic pairs per experiment. They are different movements or works sharing a title, apart from the Moniuszko Ruiny pair.
- The exact-span probe has no recall across different sources: the 3 Entertainer copies share 0 exact spans with each other. That is why I added the melodic probe; the Entertainer copies share 80-144 of its grams with each other. Real cross-split overlap is therefore at least what the table above shows.

**3. Vocabulary** (all 16384 tokens decoded as bytes; tokenizer.json line = id + 80)

| Category | main1909 | calib1890 |
|---|---|---|
| Four-digit years (1910-2029; calib1890 also 1891-1909) | 0 | 0 |
| Any 18xx/19xx/20xx token | 0 | 0 |
| Roman numerals MCM… | 0 | 0 |
| Year prefixes | ` 200` only (main id 11471, calib id 11147): used in 0 merges, so it is the number 200 | same; no ` 189` or ` 190` |
| ABC tool tokens (%%, MIDI, MuseScore, OpenScore, transcriber) | 0 | 0 |

Other hits, all harmless:
- **Inside other words:** `ocr` (main 10297, calib 11940; 0 merges, e.g. "democracy"), `riff` (0 merges, word-internal), `rag` (merges into ` frag`), `alt` (into salt/Balt/halt), ` alt` ("in alt").
- **Whole words or names:** ` org` (main 16050, organ/organize, no `.org` token), ` record(s)`, ` telegraph` (main 14802, period word), ` Victor` (main 15602), ` Sax`, ` Davis` (main 14650, calib 15189), ` Cook` (calib 13125), ` spiritual`, ` rock`, ` soul`, ` twelve`.
- **Short tokens:** `s:` (main 14436, e.g. "words:") and ` G:|` (an ABC repeat).
- **Not found at all:** jazz, swing, blues, bebop, boogie, syncop, ragtime, cakewalk, coon, phonograph, gramophone, radio, wireless, cinema, email, http, www, .com, digitiz, copyright, scann, Google, internet, computer, and every post-1900 composer or performer name on my list.

The ABC train files use only the header letters X, M, L, K, V. Their only letter runs besides clef words and note names are "baritone" ×2. There are no % signs, double quotes, ! decorations, digit years or URLs in the ABC.

**4. Special tokens:** only `<pad>`=0, `<eos>`=1, `<text>`=2 and `<abc>`=3. There is no `<unk>`, no other `<…>` token and no normalizer. The model is BPE with a ByteLevel decoder.

**5. Diffs against earlier tokenizers**
- **Against run 9 (7828960):** main1909 has 5 new tokens (`witnessed`, `secretary` and 3 ABC rest tokens). calib1890 has 121, all ABC fragments or ordinary words (Doctor, sing, Certain…).
- **Against phase one (runs/data/v1.4.2-*/tok):** about 1000 tokens changed per tokenizer, all ordinary 19th-century prose fragments or ABC. Nothing modern.
- text_train is byte-identical to run 9 (05606ca7…, f8a9ae00…). Only the ABC train sets changed, by 5 records (main1909) and 3 (calib1890).

## Not verified
- I did not re-hash the two large text_train files myself; I relied on the build log and the sha-keyed canary markers.
- I did not re-run the text head/tail residue probes, because the text is unchanged since the run-9 audit.
- I have not run the melodic probe at other n-gram lengths or thresholds.

## Commands to reproduce
All Python ran with `python3 -I`. The scripts are in `$TMPDIR/scratchpad/`.
- **Hashes:** `sha256sum` on manifest.json, the 6 small train/val/test files and both tokenizers.
- **Canary markers:** `/usr/bin/grep -l data/build/v2/ runs/.canary/*.json` and print each marker.
- **Vocabulary:** `vocab_scan.py <tok.json> 1909|1890`, `vocab_more.py <tok.json>`, `vocab_diff.py <new> <old> diff|merges …`. The old tokenizers come from `git show 7828960:model/tokenizers/v2/<exp>/tokenizer.json` and `runs/data/v1.4.2-<exp>/tok/tokenizer.json`.
- **ABC hygiene:** `abc_check.py <build>/train.jsonl <build>/calib1890/train.jsonl`, plus the inline letter-run count.
- **Split links:** `split_check3.py <build>`, `spans.py` and `spans2.py <build> ""|calib1890/`, `show.py <build>`, `mel2.py <build> ""|calib1890/ 10`.

The memory notes are updated: `split-link-audit-patterns.md` is new, and the run-10 notes were added to `tokenizer-audit-patterns.md` and to the MEMORY.md index.

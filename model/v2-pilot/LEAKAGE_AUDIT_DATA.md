# leakage-auditor on runs/data/v2-main1909-fulltext (v2 pilot data), 2026-11-25

> Committed copy of runs/v2-pilot/audit-v2-main1909-fulltext.md (sha256 d6596fb0dc25f574f7d6940b709be83dd6db7c1c43b37373edf205af94cf292b). Only change: one absolute worktree path written repo-relative (runs/data/v2-main1909-fulltext). Verdict accepted by the director 2026-11-25; the text-val duplication is routed to eval and data, no rebuild.

## Verdict: CLEAN, nothing blocking

I found no post-cutoff material and no test, eval_only/reference_post1911 or calib1890 records in `runs/data/v2-main1909-fulltext`. The v2 pilot can train on it.

There is one medium finding that does not block the pilot: the text val split contains other scans or editions of books that are in train. Only the text val numbers (loss and bits per byte) are affected. Checkpoints are chosen by abc val loss, so the pilot is not.

## Checks

**1. Inputs (meta.json)**
- **Train inputs** (meta.json:77-98): train.jsonl and text_train.jsonl only.
- **Val inputs** (:99-120): val.jsonl and text_val.jsonl only.
- **Excluded files:** nothing from test.jsonl, eval_only or calib1890/ appears anywhere in the file.
- **Manifest:** `sha256sum` of manifest.json gives 9d5b5100…bc0b, and every input records it as manifest_sha256.
- **Per-input match:** each of the 4 inputs has the same sha256 and byte count as manifest `files[key]` (all True).
- **Tokenizer:** sha256 645c3738… (meta.json:8,13) matches model/tokenizers/v2/SHA256SUMS.
  - `cmp` shows tok/tokenizer.json and tok/tokenizer.meta.json are byte-identical to model/tokenizers/v2/main1909/.
  - Its experiment is main1909, and its own inputs are train.jsonl and text_train.jsonl only, same shas (:24-44).
- **Code:** HEAD is e2e60e3 and `git status model/ docs/` shows no changes to tracked files. The only untracked files are v2_chain2.sh and its test, which do not take part in the build.

**2. Streams**
- **ABC train:** 8 epoch files, 20,314 records (meta.json:242-304). Shifts are spread evenly over -5..+6 (seed 1909); 233 pieces failed to transpose.
- **ABC val:** untransposed, `shifts: null`. All 932 of 932 val.jsonl records open a val_abc document word for word.
- **Text train:** general and music_prose both have cap null and keep_prob 1.0 (:173-174, :216-217).
  - Records: 860,797 + 1,680 = 862,477, equal to the manifest's text_train count.
  - Document markers agree: train_general has 860,797 `<text>` and 860,797 `<eos>`; music_prose has 1,680 of each. No `<abc>` or `<pad>` inside.
- **Text val:** the 20M cap applies to val only. val_general keeps 2,235 of 4,209 records, plus 8 music_prose, out of 4,217 text_val records in total.
- **Held-out probe (ABC):** I decoded every document in all 9 ABC files. Every document starts with an `<abc>` mode token and has no special tokens inside. There are no `"` or `%` characters and no header lines other than X/M/L/K/V.
  - I compared each document's first 300 characters with records in train, val, test and reference_post1911.
  - The untransposed train documents (1,744-1,905 per epoch) match train records only. 0 match val, test or reference. Over 8 epochs, a held-out record in train would have shown up about half the time.
  - val_abc documents match val only.
- **Held-out probe (jsonl):** train, val, test and reference_post1911 have 0 shared ids and 0 shared ABC bodies. text_train and text_val have 0 shared ids and 0 shared text bodies over 200 bytes.

**3. Canary**
- I recomputed the marker filenames with `modern_canary._marker(path, 1909, manifest_sha)`. They exist and hold the manifest shas:
  - train.jsonl → a9cedb76….json, sha f581c534, 20,314 records, 2026-11-24T23:15:39
  - text_train.jsonl → 5e8c2ac1….json, sha 05606ca7, 862,477 records, 23:21:11
- Both are newer than b7eda32 (22:46), and modern_canary.py has had no commits since.
- val and text_val were scanned fresh at 00:45:10 and 00:45:15 (prep.log:5-6) and their markers carry the manifest shas.

**4. Decoded samples**
- **Text:** 4,000 windows of 1,024 tokens per text stream (15.1M characters of general, 13.9M of music_prose), scanned with regexes.
  - 0 hits for jazz, bebop, swing band, blues as a genre, twelve-tone, atonal, serialism, MIDI, synthesizer, radio, television, fox-trot and computer.
  - 0 hits for post-1909 copyright lines, years 1910-2029 in a date context, URLs, digitiser boilerplate and `<DW`.
  - Everything that did hit is period usage: riff-raff, a groove in machinery, phonograph and gramophone, saxophone (Berlioz-era orchestration), and "ragtime"/"rag-time" twice in pre-1910 music writing (allowed for main1909). The Roman-numeral dates are MCMIII and MCMV, both before the cutoff.
- **ABC:** the eyeballed windows are clean canonical ABC.

**5. Other checks**
- Checkpoints are chosen by the abc stream: train.py:495, with `select_metric: "auto"` in every v2 config.

## Findings

| Sev | What | Where / evidence | Fix |
|---|---|---|---|
| medium (not blocking) | text_val holds other scans or editions of train books, put in different splits by an id hash. Often the ids are adjacent. | val_music_prose: 2 of 8 docs, about 56% of its characters, are 97-99% duplicated in train. ia:02776114.1434.emory.edu ↔ ia:americanhistorye07hubb (99.4% of word 8-grams found in train), and ia:americanhistorye04hubb ↔ ia:07934723.1435.emory.edu (97.7%); both are Hubbard's *American History and Encyclopedia of Music*, 1908. hmd:train-00018:19:1071 is 42% duplicated. val_general: 4 of 86 random 32-token windows appear word for word in train_general: blbooks:000005385↔000005382 (A'Beckett), blbooks:000034921↔000034920 (Ainsworth), loc:06032230↔06032231. | Pilot: none needed. Main runs: have the data lane group text splits by work (title or volume key, or near-duplicate detection), or leave text val bits per byte out of reports. |
| low (carried) | Same work in ABC train and val under different sources, already in model/tokenizers/v2/LEAKAGE_AUDIT.md (e.g. Mozart K622/ii mutopia↔pdmx, Gounod/BWV 846). | Exact-prefix probe: 0. Melodic probes from the earlier audit. | As already reported to data. |
| low | Impossible composer dates in train metadata (not tokenized). | train.jsonl:12726 pdmx:QmPMUKKEc7…, "Les Pigeons Voyageurs Polka", Philippe Stutz, composer_birth 1900, composer_death 1886, year 1886 | Data lane: check the composer and the date. |
| info | 24 ids appear twice in main text_train (862,477 lines, 862,453 unique). Already disclosed in data audit run 1. | text_train.jsonl | v3 |

On prereg section 2, "auditor scans the full general and music_prose streams": this audit sampled the streams. The full scan was data audit run 1's ripgrep pass over text_train (data/reports/v2/leakage_audits/leakage_audit_v2_run1.md:177-181). text_train has not changed since; its sha is the same in run 10. The streams are exactly that file tokenized, as the record and marker counts show.

## Commands (read-only; scripts in $TMPDIR/aud/)
- `sha256sum <data>/manifest.json`, `cmp tok/* model/tokenizers/v2/main1909/*`, and the meta-vs-manifest Python check.
- The canary marker recompute: `python3 -I -B -c` calling `mtmodel.modern_canary._marker`.
- `python3 -I splits.py <data>`: ABC ids and bodies across splits, train dates, composer ages.
- `python3 -I textsplit.py <data>`: text ids and bodies, train vs val (43 s).
- `model/.venv/bin/python -I abcstreams.py <run> <data>` and `valabc2.py`: decode all ABC streams, mode tokens, headers, prefix matches.
- `textsample.py <run> 4000`: decoded windows plus vocabulary regexes. `eyeball.py`: special-token counts and sample windows. A block-wise bincount for train_general.
- `probe.py` and `probe2.py <run> 80`: mmap.find of val token windows in the train streams, with fresh-encoded train controls (3 of 3 found).
- `mapdocs.py`: map hits to records. `mp_dup.py`: word 8-gram near-duplicates for val music_prose.

Two read-only wait commands (b8tjxibiz, beexux3og) may still be running in the background. They do nothing and stop on their own when their timeout (about 1,300-1,400 s) runs out.

I updated my memory: the recipe for auditing streams, text cross-split duplicates (adjacent ids), and a sandbox pgrep gotcha. Files: `.claude/agent-memory/leakage-auditor/tokenizer-audit-patterns.md`, `split-link-audit-patterns.md`, `MEMORY.md`.

# Pre-registration v2: a second, redesigned attempt (DRAFT for the director to freeze)

Status: **draft-5 (2026-11-23), eval lane; freeze candidate**, written from the director's plan rev 3
(`handoff/plans/v2-plan.md`, approved by the owner on 2026-11-23 ~14:50 UTC). Not frozen. The director freezes it by
copying this file and `eval/v2/prereg.json` (the machine-readable twin that `eval report` executes) to `docs/v2/` and
committing both on `main` **before any v2 model trains** (the size ladder included). After the freeze, every change
is a dated, reasoned amendment appended at the end; an analysis not listed here is exploratory. Where this text and
`prereg.json` disagree, `prereg.json` is what runs, and the disagreement is a bug to fix before the freeze.

Phase one's frozen protocol (`docs/PREREGISTRATION.md`, with Amendments 1-5) is **not edited and not superseded**.
This document refers to its sections as "P1 section n". Wherever this text says "as phase one", P1's wording applies
unchanged. Charter: [docs/INTENT.md](../../docs/INTENT.md).

## 0. Ground rules

1. **Phase one stands.** Phase one's verdicts are final for data build v1.4.2. v2 never supersedes them. The v2
   report's headline gives phase one's and v2's verdicts side by side. A positive v2 result is described as "a
   second, redesigned attempt after a null first one", never as "the result". No later experiment is confirmatory
   without its own frozen pre-registration.
2. **What changed, and why.** v2 changes only instrument problems that phase one showed: under-training, a thin
   corpus, degenerate arm C selections, too few seeds, and the analysis bugs fixed during phase one. Section 17
   lists every change with the phase-one observation behind it. Those changes are design choices made after seeing
   phase one's results, and they are labelled as such.
3. **Replication target.** Phase one's only supported headline-arm hypothesis, **main1909 arm A H3 (extended
   harmony)**, is v2's declared replication target. The v2 report states whether H3 is supported for main1909 arm A
   (section 10), and whether that also holds under the strict-coherence sensitivity (section 8).
4. **What may not change:**
   - the charter, the cutoff (1909-12-31, buffer 1910-1911, references 1912-1935) and the availability rule;
   - the no-cheating rules;
   - the hypotheses H1-H6 and their primary and secondary metrics (feature version 2, P1 section 5);
   - the statistics (P1 section 9), the success criteria S1-S6 (P1 section 10) and the verdict wording, except that
     S6's human panel is replaced by S6-auto (section 14), by the owner's decision of 2026-11-23;
   - the selection rule: nothing is selected, tuned, filtered or ranked by a jazz-aware score.
5. **What may be measured before the v2 reports.** Before the freeze, model outputs are measured only by sample
   counts and validation loss. The pilot (section 3.5) also measures coherence share and copy rate, using
   detector-free code only (section 4.1).
6. **Unseen pools.** Pilot pools and arm E's intermediate-generation pools are never rendered, played, shown or
   scored by a detector until every v2 report they could inform is final.
   - **Marked runs:** the pilot pool, and the pools and kept runs of generations 0-3 of every E, E0, n-gram and
     scale-check lineage. Each carries `"unseen": true` in every index row, written by the model lane's sampler
     (n-gram lineages: by the baseline sampler).
   - **Refusals.** `eval features`, `eval report`, the studio's sample and map pages, and any pool-statistics script
     refuse a marked run.
   - **Fail closed.** `pilot-gate` and the arm E selector refuse a pool without the marker. The model lane's
     `mt-sample --unseen` writes it, and refuses to resume a directory sampled with the other setting.
   - **Deadline.** The marker writer and the studio refusal land, with their tests, before the pilot is sampled.
   - Until every v2 report they could inform is final, only `mtcoh`, `mtselect`, the NLL scorer and the copy check
     read marked runs.
7. **Failure is a valid result.** With this design a null is a stronger "no" than phase one's, and it is reported in
   the same detail as a positive result.

## 1. Claims and experiments

The claim and its evidence rule are P1 section 1, unchanged. The model **invents** only if features of jazz and its
relatives appear in its outputs significantly more often than in its own training corpus and in baseline
generators, in coherent pieces that are not copies. Mere presence is never evidence.

| Experiment | Training corpus (data v2) | Question | Rule |
|---|---|---|---|
| Main | `main1909` | Does it produce post-1909-like (jazz-type) music? | Section 10.1 |
| Calibration B | `calib1890` (no ragtime, cakewalk or coon song) | Can it reinvent ragtime? | Section 10.2 |
| Control | `main1909` scores only | Descriptive: what the text adds | Section 16 |
| Phase two (arm E) | `main1909` and `calib1890` | Does a lineage of models, each trained on its predecessors' blind selections, drift toward post-1909 styles (main) or toward ragtime (calib1890)? | Section 12 |
| Ablation | v1.4.2 and v2 corpora x phase-one and v2 recipes | Exploratory: is any change due to longer training or to more data? | Section 16 |

## 2. Data v2 (built by the data lane; read-only here)

Data v2 is a new build (`data/build/v2`). Build v1.4.2 is never modified.
- **The registered frame** is what defines data v2: the data lane's `data/reports/v2/FRAME.md` (branch
  `claude/busy-brattain-21ebd2`).
  - **Rules registered** at `b24f86e`, before any scan was read: SHA-256
    `22c965adadd75c0e3d63f81707b35f0a389dd3d9f04f9e399738b46642e32856`.
  - **The draw**, `data/reports/v2/frame/sample.csv`: SHA-256
    `ba38db485fe31e4199a1b17abdbfbdc865d4cc00a46f0183b896035fb215202c`. Its LoC part was committed at `3154beb`
    before any LoC download, and the whole draw at `20791c5` before any IMSLP download.
  - **Version cited, with amendments A1-A3**, at `d91650e`: SHA-256
    `a6985e2973df0b9db791f75eac7e1b953272e229caef3c3d6bc6068efa359af1`.
    - A1: tool invocation.
    - A2: an Audiveris page-size setting, and the bar-length gate implemented as worded; the 90% threshold is
      unchanged, validated on clean scores only.
    - A3: the director's rulings on posthumous publication, fields, reporting, allocation and OMR tool tuning.
  - **Later frame amendments.** After d91650e, FRAME.md may only be amended by:
    - A4, bound by the rule below;
    - tool-only amendments.

    Each is dated and committed before any affected item is dated or read, and none may choose works by genre. Any
    other change is a dated amendment to this protocol. The manifest amendment (section 18) cites the final FRAME.md
    commit and SHA-256.
- **Precedence.** Where this summary and FRAME.md differ, FRAME.md governs the data. The rules below are what the
  analysis relies on.

- **Genre-blind sampling frame** (FRAME.md sections 0-2).
  - **What may select.** Only date evidence, licence, notation format, file validity and the v1.4.2 admission gates.
    No work, file, item or catalogue is chosen, ranked or filtered by genre, style, title words, composer name or
    later importance. Nothing is ranked or filtered by PDMX `rating`, views or favourites. Tango and every other
    target style is neither sought nor excluded.
  - Works found by the 2026-11-22 targeted search enter only if the uniform rules admit them on their own; their
    fact-checks may only exclude.
  - (a) **Encoded sources, in full:**
    - PDMX v9: deduplicated and no-licence-conflict subsets, dated by a uniform Wikidata composer-death rule. Every
      death-bound date (PDMX, Mutopia, kern) goes through v1.4.2's posthumous-publication rules unchanged (A3):
      - a work dated only by a death in 1895-1909 is excluded;
      - a death-bound date in 1885-1890 never enters calib1890;
      - mostly-posthumous composers are excluded.

      The class of PDMX works whose composer lived past 1909 is counted first, then dated in full or by a
      coverage-sized sample. The choice is recorded as frame amendment A4 before any work in the class is dated;
      it replaces the registered fixed 200-work sample. Binding rules for A4 (leakage audit SF-14): this class holds
      the targeted ragtime composers, so the choice must not see who is in it.
      - **The report** to the director gives only the class count and the per-work dating cost: no composer, title or
        genre list.
      - **The numeric rule** is committed by the director before that report: date every work if the estimated cost
        is at most X agent-hours, else a hash-order sample (salt `pdmx-fc`) of size n = f(count).
      - **The class bounds** of FRAME section 1 stay: unique Wikidata resolution, born on or before 1895, died after
        1909.
      - **Admission** needs a cited primary-source first publication on or before 1909; weaker evidence excludes.
      - **Disclosure.** A4 states how many of the 2026-11-22 targeted candidates fall in the class and how many were
        admitted. The report gives tag shares with and without the class.
    - the Mutopia Project;
    - the humdrum/kern repositories of the GitHub accounts already used (whole repositories only).
    The list is exhaustive. A source added later needs an amendment and is analysed as a sensitivity only.
  - (b) **OMR sample: 1,000 scanned items** with an imprint year in 1750-1909.
    - **Catalogues:** 504 from the Library of Congress's general sheet-music collections (topical collections not
      used) and 496 from IMSLP through its Internet Archive mirror. IMSLP's own site sits behind a CAPTCHA, which is
      not bypassed. Gallica refused automated access.
    - **Strata:** nine imprint-decade strata (1750-1829, then each decade to the 1900s). Imprints before 1750 are
      excluded as a format limit: the OMR engine does not read mensural notation.
    - **Allocation:** **equal**, 111 items per stratum and 112 for the 1900s. Within each stratum, 56 come from LoC
      and the rest from IMSLP; a catalogue that runs out is filled from the other.
    - **Order:** a hash order, `sha256("20261123:<catalogue>:<item id>")`; within a stratum, the first eligible
      items are taken.
    - **Reported:** the realised decade distribution of admitted OMR works, next to each catalogue's eligible
      holdings per decade (A3).
    - **No replacement:** an item that fails at download, OMR or any gate is excluded and counted, never replaced
      (one LoC item failed to download).
  - **Disclosed: allocation.** The leakage-auditor asked for allocation proportional to the frame's count per decade
    (review of draft-1, B-2). The registered frame uses equal allocation, with the data lane's coverage rationale:
    LoC's digitised deposits thin out after 1889. Eligible LoC items: 42,632 in the 1880s, 2,877 in the 1890s and 6,216
    in the 1900s (`frame_counts.loc.json` at 3154beb).
    - Equal allocation gives LoC per-item inclusion probabilities from 0.13% (1880s) to 11.0% (1830s). 1890-1909 LoC
      items are sampled 7-15 times more often than 1880s items.
    - Summed over both catalogues, equal allocation yields fewer 1890-1909 items (223) than catalogue-proportional
      allocation would (about 262). The leakage re-audit found no genre-driven route in it.
    - The report gives the per-stratum inclusion probabilities and the v1.4.2 vs v2 share per decade.
    The director kept the registered draw, because it was registered before any scan was read; redrawing after scans
    were read would be a worse forking path than either rule (FRAME A3). As a consequence, decades are not
    represented in proportion to the catalogues, and the reported per-decade yields and holdings are what readers
    should weigh.
  - Disclosed hindsight: the corpus was found thin on exactly the arm B ingredient categories (section 17). The frame
    is genre-blind so that this motivation does not choose the contents.
  - The report gives the v1.4.2 vs v2 share of every tag category, overall and per source.
- **Dating** (FRAME.md section 0, section 2 "Eligibility").
  - As v1.4.2: availability year = max(composition, first publication), with ranges counted by their latest year;
    undated is excluded, never guessed; 1910-1911 is buffer everywhere.
  - For a scan, the year is the scanned edition's own imprint year: LoC's catalogue `date`, or the IMSLP edition's
    Publisher Information.
  - **Estimated years.** An IMSLP year marked as an estimate (*ca.*, *c.*, *circa*, *um*, *vers*, *before*, *ante*,
    *after*, *post*; the list of `frame_lib.imprint_year`) counts as that year + 10, a conservative reading.
  - **"n.d." editions.** Editions with no year at all in the Publisher Information are not eligible. An "n.d." edition
    with a cataloguer's year in brackets or parentheses is dated by that year (272 of the 496 drawn IMSLP items are
    such editions).
    - The imprint hand check covers every OMR item with an n.d. estimated year in 1900-1909 (11 in the draw), not
      only the 10% sample.
    - A wrongly parsed plate number that moves an item into a later stratum (e.g. "Plate G. H. et Cie. 1905") is
      reported in the per-stratum yields.
  - **Composition-only dates near the cutoff** (leakage audit N-13; exclusion-only, mirroring A3). A record dated only
    by a composition year in 1895-1909 (e.g. Mutopia's `date`), with no known first publication, is excluded unless a
    first publication on or before 1909 is cited. Such records are listed in the build audit.
    - This applies to records new in v2. v1.4.2 records keep their v1.4.2 dating, because the ablation needs every
      v1.4.2 `test` record.
    - A year taken from a printed source collection counts as a publication.
  - **Decade-uncertain years** (189-, 189?, 1890s, [1890s?]) count as the decade's last year (1899). This changes no
    stratum or draw; it only removes such items from calib1890. It is exclusion-only (eval protocol rule; two items
    in the draw).
  - Manuscripts, reprints, reissues and facsimiles are not eligible.
- **OMR** (FRAME.md "OMR and its gates").
  - **Engine.** Audiveris 5.11.0, run as a tool (its code is not reused), package SHA-256 `ae714594...`. Tesseract
    4.1.0 full models (`tessdata`, A1; not `tessdata_fast`) are used only so that recognised text can be removed. A1
    fixed the invocation, and A2 the page-size setting.
  - **Tool tuning** (A3, director's option B; binding additions from leakage audit SF-12, SF-13):
    - Before the dev draw is downloaded, the data lane commits:
      - the fidelity metric: note-level pitch+onset F1 and rhythm-event error rate against the clean encoding, per
        checked event;
      - the adoption rule: the tuned settings are adopted only if dev F1 improves by at least 2 points and the rhythm
        error rate falls, each with a bootstrap 95% CI excluding 0; otherwise the original settings stand.
    - No tuned output on the registered sample is produced or read before that choice is committed. Gate pass rate
      never enters the choice.
    - Dev items never enter build v2 (any split, any experiment), and their clean-encoding matches do not change role.
    - "Preferring" items with a clean encoding = walk the salt-`dev` hash order over items not in `sample.csv` and
      take the first N whose work matches an encoded record by a committed matcher, then fill to N in hash order. N
      and the matcher are committed with the dev draw. Disjointness from `sample.csv` is checked by item id.
    - only image preprocessing and Audiveris settings are tuned, for fidelity, on a development set drawn
      genre-blind (salt `dev`) and disjoint from the registered sample;
    - the gates never change, and output is never repaired;
    - the chosen settings are a dated tool-only frame amendment, made before the registered sample is rerun whole
      and unchanged;
    - yield is reported per decade and catalogue under both settings;
    - time-box 2026-11-24 18:00 UTC; if the adoption rule below is not met, the original settings stand.
  - **Text.** Every recognised text except the work title and composer is removed. Title and composer go to metadata
    only. Then the chord-symbol and modern-token screens run.
  - **Catalogue metadata** (subject headings, genre terms, notes) never enters training text or the frame strata.
    Tags come from `mtdata.tags` on the catalogue title after admission.
  - **Gates** (failures excluded, never repaired):
    - the v1.4.2 faithfulness gates;
    - at least 32 notes per movement;
    - at least 90% of bars (first and last excluded) equal to the time signature;
    - up to the first 60 pages per item (longer items are cut at a page boundary and flagged `truncated`).
  - **Bar-length diagnostic** (A2 note). The bar-length gate passes a bar when any voice fills it, so inner-voice
    rhythm errors are not caught. The report gives the share of admitted OMR bars in which some voice under-fills.
    A2 states how many LoC items the first implementation had already gated when it was changed.
  - **Hand check.** A seeded 10% of admitted OMR works (at least 50), checked for fidelity to the scan only against a
    logged checklist. It reports pitch and rhythm error rates with bootstrap 95% CIs. The hand check never edits a
    work. If the title-page imprint contradicts the catalogue year on more than 5% of the sample, every OMR item's
    imprint is checked by hand before the build.
  - **Source flag** (A3). Every v2 record carries `source` (OMR records `omr:loc` or `omr:imslp-ia`) and a boolean
    `omr` (false for every non-OMR record). OMR records also carry `omr_engine`. Features are reported per source,
    and the coherence floors use non-OMR `val` only.
  - **Sensitivity without OMR (unconditional, exploratory).** H1-H6 (every confirmatory arm, both experiments) and
    S6-auto are also reported excluding every OMR record. The exclusion covers the corpus comparator, the base rates,
    the held-out sets, the prompt lists and the S6-auto anchors and validation sets. This holds whatever the hand
    check's rhythm error rate (director, 2026-11-23).
- **Splits.**
  - v1.4.2 split assignments are kept. New works are split by the same seeded rule.
  - **Test top-up.** `test` is topped up by a seeded, tag-only draw to at least 20 held-out works per category where
    they exist; `val` is not topped up.
    - The top-up moves only new (non-v1.4.2) works, and never more than half of a category's new works.
    - The counts moved per category and experiment are reported in the manifest amendment.
    - Disclosed: the top-up is driven by the arm B category list (researcher hindsight), and it only removes works
      from training.
  - Every v1.4.2 `test` record stays in v2 `test`, which the ablation (section 16) needs.
- **Proto-blues.** Early printed blues strains (e.g. "One o' Them Things", 1904; "I Got the Blues", 1908) are neither
  sought nor excluded.
  - If the frame finds them and they pass dating, they are admitted.
  - They are flagged `proto_blues` by title match after admission (FRAME.md section 0), never by a detector. The
    rule: `proto_blues` = title matches `(?i)\bblues\b`, applied by `mtdata.tags` to every admitted record dated on
    or before 1909, committed before the build is frozen. The flagged ids are listed in the manifest amendment.
  - The H4 base rate is measured with and without them (section 5), and H4 is reported both ways. The confirmatory
    comparison uses the full corpus.
- **calib1890** gets every new work dated on or before 1890-12-31, still with no ragtime, cakewalk or coon song.
- **References** (`eval_only`): works dated 1912-1935 only. Works of 1910-1911 (e.g. "Grizzly Bear", "Down Home Rag",
  "Alexander's Ragtime Band") stay in the buffer and are used nowhere.
- **Text.** All available pre-1910 period text (public-domain/CC0 sources as phase one), without phase one's
  2e9-token cap. Text beyond phase one's cap passes the same dating and screens. The leakage-auditor scans the full
  general and music_prose streams, not a sample, because these sources are known to be misdated in places (later
  printings, preservation stamps, later copyright lines).
- **Order and gate** (charter rule 4):
  1. The data lane freezes build v2 and commits `manifest.json` (SHA-256), with the `leakage-auditor` CLEAN report on
     the build (OMR outputs and reference placement included), the tokenizers and the prompt lists.
  2. **Only then** may any H1-H6, trend or classifier code read a v2 record.
  3. The section 5 numbers are computed on that manifest and recorded, with the manifest pin, by a dated amendment
     to this protocol before any training on v2 data (section 18).

  `mtcoh` enters data decisions only through rules committed in the frame registration (groove consistency
  correlates with H5 riffs).
  Every inclusion, exclusion, deduplication, dating, tagging and OMR decision uses metadata, the scan, `mtcoh` and the
  note-count gate only, never a feature table. Phase one's `eval/out/build_*` tables are included in that ban. A build
  change after step 2 needs a new manifest and a dated reason that names no feature value, and the results on both
  manifests are reported.

## 3. Training (model lane)

### 3.1 Model, data mix, tokenizer
- **Model.** The same model family and code as phase one: a from-scratch GPT in the nanoGPT lineage, as listed in
  `docs/provenance.md`.
- **Data mix and augmentation.** The same mix (abc 0.3 / music_prose 0.2 / general 0.5) and the same augmentation
  (8 variants, each piece shifted to a random one of 12 keys per variant).
- **Tokenizer.** One BPE tokenizer per experiment, trained only on that experiment's v2 training data and frozen
  before the pilot. The ladder (section 3.3) uses phase one's v1.4.2 tokenizers.
- **Checkpoint rule.** As phase one: the checkpoint with the lowest validation loss on the pre-cutoff `val` split,
  fixed before generation.

### 3.2 Re-benchmark (operational, decides nothing in the analysis)
Before the ladder, the model lane measures the following on the GPU:
- micro-batch size;
- `torch.compile`;
- whether two small runs side by side beat sequential runs.

The fastest setting that leaves the loss arithmetic unchanged is used. Tokens per optimizer step are fixed per size
in the ladder configs, committed before the ladder starts.

### 3.3 Budget and size choice (knowledge-free; validation loss only)
- **Validation set.** v1.4.2 `main1909` `val.jsonl`, untransposed, 691 pieces, all evaluation batches; metric = abc
  validation bits per byte (BPB).
- **Bootstrap noise.** Procedure: a piece-level bootstrap over the 691 untransposed val pieces, 2,000 replicates,
  seed 20261121, giving each candidate's BPB 95% CI. It needs per-piece val losses.
  - If the model lane has no per-piece losses from phase one's checkpoints, the measured noise (CI half-width as a
    share of BPB) goes in **by amendment when the ladder's first rung reports, before any budget choice**.
  - The CI is descriptive; the 1% rule below decides.
- **Reference budget.** R(N) = 20 tokens per parameter for a model of N parameters, counting all parameters (the tied
  embedding once). This is the approximate
  compute-optimal ratio of Hoffmann et al. 2022 (arXiv:2203.15556, Tables 1 and 3), fitted on text models of 70M-16B
  parameters; applying it to music models of 30M-500M is an extrapolation, which is why three budgets around it are
  tried.
- **Branched cooldowns.**
  - For each size, one WSD stable run trains to 1.6R (the cooldown start of the largest budget).
  - Each budget kR (k in {0.5, 1, 2}) ends at exactly kR tokens, its own 20% cooldown included: it branches from the
    stable run at 0.8kR and decays the learning rate over the last 0.2kR tokens.
  - Warmup is 2% of the 1x budget (0.02R) for every multiple.
  - Peak learning rate: 30M 1e-3, 100M 6e-4, 250M 4e-4, 500M 3e-4. Tokens per optimizer step: 262,144.
  - A branch is bit-for-bit equal to a straight run of the same budget (model lane test).
  - In a warmup-stable-decay schedule the loss drops sharply in the cooldown (Hägele et al. 2024, arXiv:2405.18392),
    and phase one's best checkpoint was always its last step, so early stopping is not used.
  - Within each branch, the checkpoint is the evaluation with the lowest abc-stream val loss (phase one's rule), and
    its abc val BPB is the branch's score.
- **1% rule** (phase-one Amendment 3, applied twice):
  - Within a size, budgets are considered in increasing order. A larger budget replaces the current pick only if its
    abc val BPB is lower by at least 1% relative ((pick - larger) / pick >= 0.01).
  - Across sizes, each size at its chosen budget is compared by the same rule, in increasing order:
    **30M -> 100M -> 250M**.
  - **500M** is trained (same procedure) only if 250M, at its chosen budget, beats 100M at its chosen budget by at
    least 1% in abc val BPB (the plan's rule, as implemented; `v2_choice.py` prints `NEEDS_500M yes/no`). If 500M
    runs, it enters the size comparison as the next size.
- **Seed and data.** All ladder runs use `main1909`, seed 1337, and the **v1.4.2 corpus**. This lets the ladder run
  while data v2 is built, and lets the ablation compare corpora under one recipe.
  - Disclosed: the recipe is chosen on v1.4.2 and applied to v2.
- The chosen (size, budget) is the **v2 recipe**. Every rung is reported (BPB per stream, train loss, tokens, wall
  time) whichever wins. The rule is implemented in `model/scripts/v2_choice.py` (the 1% rule per size, then across
  sizes; it reads only the branch runs' val numbers; train loss and wall time are reported, never used). The ladder
  runs from `model/scripts/v2_ladder.sh` with `model/configs/v2-{30m,100m,250m,500m}.json`.

### 3.4 Main runs
- **v2 recipe x training seeds {0, 1, 2, 3, 4} x {main1909, calib1890, score-only control}**, on data v2.
- The control sees the same number of epochs over the score stream as the main runs, as in phase one.
- ckpt10 and ckpt30 (10% and 30% of each main run's tokens) are saved for the baselines (section 9).

### 3.5 Pilot and coherence gate (never analysed)
- **Model.** The v2 recipe on the v2 `main1909` corpus, **train_seed 9**. The pilot is not one of the main runs and
  enters no analysis.
- **Measurement.** 500 arm-A samples (section 4.2 decoding). The gate is measured with the detector-free module
  only (section 4.1): the coherence floor (section 8), the copy check (section 7) and the sample count.
- **Gate:** at least **50%** of the 500 samples pass the coherence floor and are not disqualified copies. The
  denominator is all 500 samples: unparsable or over-cap samples count as failures. This is stricter than "50%
  coherent" in the plan, and it is the like-for-like comparison with phase one's 12.8% (main1909 arm A: 767 analysed
  pieces of 6,000 samples, 12.8%; the report's 12.8% is of 5,985 scored).
- **The one remedy** (pre-declared; applied to every main run, whatever the pilot shows):
  1. If the pilot fails the gate, the recipe's token budget doubles (the next budget step: 0.5R -> R -> 2R -> 4R), at
     the same size.
  2. The pilot is retrained once on the new budget and re-measured.
  3. The main runs then use that recipe whatever the second result. Both measurements are reported. No other change
     is allowed.
- **Reporting.** The pilot's coherence share, copy rate and counts are reported. Its samples are never rendered,
  played or scored by any detector.

### 3.6 Run order (scheduling only)
1. Ladder.
2. Ablation cells on v1.4.2, while data v2 is built.
3. Manifest amendment, then pilot and gate.
4. Main runs, seed by seed across experiments.
5. Generation, freeze, NLL, arm C selection, reports.
6. Arm E.
7. Arm E scale check.

## 4. Generation arms (frozen outputs only)

### 4.1 Detector-free code and guards
- **The module.** Bar validity, groove consistency and the voice count are computed by one module that imports no
  detector: `eval/src/mtcoh/` ("coherence"), moved out of `eval/src/mteval/features/form.py`, with identical
  definitions and values. The copy check (`eval/src/mteval/copying.py`) is detector-free too.
- **Who uses it.** The pilot gate, arm C selection, arm E selection and the copy check use only these.
- **Coherence entry points** for other lanes: `mtcoh.frozen:coherent_main1909` and
  `mtcoh.frozen:coherent_calib1890`, callables abc_text -> bool. A piece passes when, as scored (length cap
  applied), it passes both coherence floors and is not empty.
  - The floors, the strict floors and the voice bounds are read from `eval/v2/frozen_numbers.json`.
  - That file is written once by `eval/scripts/v2_numbers.py` from the pinned v2 build at the manifest amendment.
  - Every call checks the file's manifest SHA-256 against the v2 pin and refuses otherwise.
- **Voice bound** (arms C and E alike): `mtselect.select.reference_voice_bounds`. It takes the 1st and 99th
  percentiles (numpy method "nearest", inclusive) of the sounding-voice count (`mtcoh.coherence.voice_count`: voices
  with at least one attacked note). The counts come from mtselect's seeded reference sample: at most 20,000 training
  pieces with at least one attack, seed 20261121, the same sample the novelty ranking uses.
- **Guards.** Import guards in `eval/tests/test_protocol_guards.py` cover all of them:
  - `mtcoh` (both modules), `mtselect.select` and `mtselect.inputs` cannot import any detector, trend metric,
    classifier, statistics module, the report or the copy check;
  - `mtselect.pilot` (pilot gate) may import the copy check (`mteval.copying`) and nothing else from that list;
  - the copy check itself imports only the score reader;
  - a test checks that `mtcoh` reproduces the phase-one feature tables' `coh_bar_validity` and
    `coh_groove_consistency` on the v1.4.2 val set (691 pieces, 0 differences on 2026-11-23).
  - the arm E selector (`model/scripts/e_select.py`) stops if any detector, trend, classifier, report, statistics or
    copy-check module was imported (model lane test).
- **Frozen inputs, checked in code.** `select-c --v2-filter` and `pilot-gate` read the floors and voice bounds from
  `eval/v2/frozen_numbers.json`. They accept a train or val split only if:
  - it is the file listed in the pinned build's `manifest.json`, by SHA-256;
  - that manifest is the one `prereg.json` `data_builds` pins as `v2` (refused while that pin is null).
- **Pins.** `prereg.json` `data_builds` lists `{name, manifest_sha256, use}`: `v1.4.2` (e7d4f99b..., for the ladder
  and the v1.4.2 ablation cells) and `v2` (null until the manifest amendment). The model lane's trainer refuses data
  whose manifest is not listed.

  So the floors, voice bounds and copy index they compute are the amendment's numbers.
- **v2 report gates** (written with the v2 report code):
  - `eval report` refuses an arm E analysis unless every outcome sample listed in `prereg.json` is frozen;
  - it refuses a confirmatory v2 arm C run whose `selection.json` rule is not the v2 rule.
- **Arm E's training mix** (the model lane's script that assembles generation k+1's abc stream) reads only the
  committed selection manifests of generations k and k-1 and the experiment's v2 training split. It is listed in
  `prereg.json` `arm_E.code` and checked by the same kind of guard in the model lane's tests.

### 4.2 Arms A, B, B0, C

Common to every arm:
- **Models and checkpoint.** v2 recipe models, training seeds 0-4; each generates from its best checkpoint (section
  3.1).
- **Sample count.** **N = 2,000 samples per arm per training seed** (10,000 per arm); `eval report` refuses a
  confirmatory arm whose counts differ.
- **Stored fields.** Every sample is stored with `sample_id, checkpoint, arm, prompt_id, temperature, seed,
  train_seed`.
- **Length.** Maximum length 2,048 tokens. Samples without a final barline are kept (they score as incoherent).

| Arm | Confirmatory | Prompt | Decoding | Selection |
|---|---|---|---|---|
| A blind | yes: **the headline** | `X:1` only | temperature 1.0, no truncation | none |
| B ingredient-conditioned | yes, never the invention claim alone | P1 section 3 rule, drawn from v2 `val` + `test` | temperature 1.0 | none |
| B0 control-conditioned | no (control for B) | P1 section 3 rule | temperature 1.0 | none |
| C novelty | yes (separately from A) | as A | {0.8, 1.0, 1.2, 1.5} x 2,500 per seed, min-p 0.05 (a 10,000 pool per seed) | section 4.3 |
| E iterated | **yes** (phase two; section 12) | as A | as A | section 12 |

Arm D (hindsight-guided search) stays dropped (charter rule 4). No text prefixes in any confirmatory arm (P1 section
3).

**Prompts (B, B0).**
- The P1 section 3 rule, unchanged in every part: categories, tags, the seeded draw
  `random.Random(f"20261121|{experiment}|{arm}|{category}")`, the short-category rule, pickup bars, B0 controls, and
  calib1890's restrictions.
- The prompts are drawn from v2's held-out records by `eval/src/mteval/prompts.py`.
- Each summary file lists every prompt's `source`, so OMR prompts are visible. Arm B is also reported per prompt
  source (OMR / encoded), descriptively.
- Tags on new works are checked by the leakage-auditor before the draw. Title-regex tags are known to misfire, e.g.
  "Stack the Rags" is a jig.
- The lists are committed and pass the `leakage-auditor` before generation.
- Prompt bars are stripped before scoring (`prompt_bars`), as phase one.

### 4.3 Arm C selection (changed)

Per training seed, in this order. The code is in `eval/src/mtselect/` and reads only `mtcoh`, NLLs and the novelty
descriptors.
1. Freeze the full 10,000 pool.
2. **Coherence floor.** Keep samples passing the section 8 floors (p10 of the experiment's non-OMR `val`).
3. **Voice bound.** Keep samples whose sounding-voice count lies within the frozen voice bound (section 4.1: p1-p99 of
   mtselect's 20k reference sample of the experiment's training split, inclusive).
4. **NLL floor.** As phase one: drop samples whose own-model NLL per token exceeds the 90th percentile of the same
   model's NLL on `val`.
5. **Novelty ranking.** As phase one (P1 section 3): keep the 2,000 most novel. If fewer pass, keep all that pass.
   Ties are broken by `sample_id`.
6. Freeze the kept run.

**Selection-aware null.** Every baseline's 10,000 pool per seed (section 9) and the v2 `test` pool (`heldout_sel`,
keep fraction 20%) go through the identical steps 1-6, with the same model's NLLs. Arm C is compared only with
these selected pools. A selected null pool with fewer than 100 kept pieces is excluded and listed (P1 section 9).

**S3 for arm C.** After steps 2-3 every kept piece is coherent by construction, so arm C's S3 compares the
**unselected** 10,000 pools: arm C's pool against the unselected null pools.

**Sensitivity (exploratory).** Arm C under the unchanged phase-one rule (steps 1, 4, 5, 6 only), with its own
selected null pools and `heldout_sel`.

### 4.4 Freezing
As P1 section 3:
- `eval freeze` manifests are committed under `eval/frozen/` before any scoring;
- `eval report`, `eval features` and `select-c` refuse untracked, changed or mismatching runs;
- `--allow-unfrozen` refuses confirmatory arm names.

## 5. Units, sizes, seeds, power, measured numbers

- **Unit and statistics.** Unit = one piece. Statistics seed 20261121; 10,000 permutations; 2,000 bootstrap
  replicates.
- **Baselines.** Baseline seeds **101, 102, 103, 104, 105**: 2,000 samples per baseline per seed (10,000 in total,
  matching each arm), plus 10,000 per seed for the arm C null pools. Baselines read only the experiment's
  `train.jsonl`.
- **Training seeds.** 0-4 (the outer cluster). Pilot: 9. Arm E generation 0: 20-29. Ladder: 1337.
- **No adding samples.** Samples are not added after looking.
- **Measured on v2 and written into the manifest amendment** (section 18), before any training on v2 data:
  - the P1 section 5 base-rate table, with Wilson CIs, per source (OMR / encoded) and pooled;
  - H4 with and without `proto_blues` records;
  - the held-out copy base rate (P1 section 6);
  - the coherence floors (section 8);
  - the voice-count percentiles (section 4.3);
  - the prompt lists' summaries;
  - the trend fits (section 13).

  Until then the phase-one numbers on v1.4.2 (P1 sections 5, 6, 11) are the reference.

**Power** (`eval/scripts/power_v2.py` -> `eval/v2/power.json`; computed 2026-11-23 from phase-one main1909 data:
12,605 coherent training pieces, phase-one arm A's 767 analysed pieces in 3 seeds).
- **Method.** One-sided alpha 0.05/6 (the strictest Holm step), power 0.8, normal approximation. The variance of the
  arm mean is between-seed variance / 5 plus within-seed variance / n. The variance components come from phase one's
  3 seeds, so they are rough. Expected analysed n per arm (5 seeds): 5,000 if the pilot's 50% gate carries over;
  1,280 at phase one's 12.8%.
- **Results:**

| H | primary | corpus mean (SD) | minimum detectable difference at n = 1,280 / 2,500 / 5,000 / 8,000 |
|---|---|---|---|
| H1 | `h1_long_short_share` | 0.090 (0.187) | 0.013 / 0.011 / 0.010 / 0.009 |
| H2 | `h2_lhl_melody_per_bar` | 0.465 (1.77) | 85 / 83 / 83 / 82 (see below) |
| H3 | `h3_extended_beat_share` | 0.0165 (0.032) | 0.081 / 0.081 / 0.080 / 0.080 |
| H4 | `h4_12bar_any` | 0.0004 | binary, below |
| H5 | `h5_form_any` | 0.065 (0.247) | 0.010 / 0.009 / 0.008 / 0.008 |
| H6 | `h6_coherent_tonal_ambiguity` | 0.195 (0.070) | 0.007 / 0.005 / 0.004 / 0.003 |

- **H3 (the replication target).** The minimum detectable difference is dominated by the spread between seeds:
  phase-one arm A seed means were 0.186, 0.082 and 0.099. More samples barely help; more seeds do. Phase one's
  observed H3 differences were +0.121 against the corpus and +0.072 against the best baseline (`shuffle_pitches`).
  So a replication of phase one's size against the best baseline falls below the minimum detectable difference at
  80% power, even with 5 seeds: the same approximation gives about 0.69 power for +0.072. The between-seed SD rests
  on only 3 seeds.
- **H2** is heavy-tailed: one phase-one seed has a mean of 102 LHL per bar from a few extreme pieces. Its normal
  approximation is uninformative. Without the seed term, the minimum detectable difference at n = 5,000 is 11.
- **Binary primaries** (rate p0 in the corpus -> smallest detectable rate, n = 1,280 / 2,500 / 5,000 / 8,000 vs
  12,605): 0.3% -> 0.92 / 0.74 / 0.63 / 0.57%; 1% -> 2.0 / 1.8 / 1.6 / 1.5%; 5% -> 7.2 / 6.6 / 6.2 / 6.0%.
- **Arm E power** is in section 12.4.

## 6. Features

- P1 section 5 unchanged: the own canonical-ABC reader, key, chord and template rules, the H1-H6 primaries and
  secondaries, the tritone/augmented-sixth rule, and feature version 2.
- The 100,000-quarter-note per-piece cap applies identically to every group: a longer piece is an extraction error
  and takes the existing exclusion path, and every capped piece is listed (phase-one implementation note
  `piece_length_cap`).
- Features are reported per `source` for real pieces.

## 7. Copying and originality

- As P1 section 6. The copy index is the experiment's v2 training split (OMR pieces included).
- A sample with a copied span of at least 4 bars is disqualified.
- The originality report uses 200 pieces per group, compared with 200 v2 `test` pieces.
- The copy check is detector-free (section 4.1).

## 8. Coherence

- **Floors.** As P1 section 7: bar validity and groove consistency at or above the **10th percentile of the
  experiment's non-OMR `val` pieces**. OMR pieces are excluded from the floors because OMR rhythm errors would lower
  them.
- **Strict-coherence sensitivity** (exploratory): H1-H6 for every confirmatory arm, with both floors at the val 25th
  percentile.
- Coherence is computed by `mtcoh` (section 4.1).

## 9. Baselines

- As P1 section 8: n-gram orders 3/4/5, bar-shuffle, pitch-shuffle, uniform-random, and `ckpt10`/`ckpt30` of the
  main runs. Baseline seeds 101-105, with the same counts as the arms.
- **Comparison pools** (section 8 scopes, as applied in phase one's final reports):
  - arm A uses the unconditional baselines;
  - arm B adds the prompt-matched `ngram<n>p` and `real_continuation`;
  - arm C uses only the selected null pools of section 4.3;
  - arm E uses E0, the n-gram lineage and the corpus (section 12).
- **Best baseline.** For each metric the comparison baseline is the one with the highest mean within the arm's own
  pool, after the fewer-than-100-coherent exclusion. The same pool is used for H1-H6, calibration B and S3, and an
  arm's own reference (`heldout_sel` for arm C) is never its baseline.
- **Exempt from the 100-piece minimum.** Real-music pools (`real_continuation`, `heldout_pool`) are exempt, as phase
  one.

## 10. Statistics and success criteria

**Statistics.** P1 section 9 unchanged:
- coherent, non-copy analysis population in every group;
- one-sided permutation tests against the training corpus (arm C: against `heldout_sel`) and against the best
  baseline;
- Holm across H1-H6 within arm x reference;
- 95% hierarchical bootstrap CI by `train_seed` (now 5 clusters), then `prompt_id`, then piece;
- supported = Holm p < 0.05 and CI lower bound > 0, against both references;
- co-occurrence as phase one.

Each analysis reads only the experiment's own rows of the corpus, held-out and floor tables. Generated texts are
matched by (run directory, sample id).

### 10.1 Main experiment (main1909), per confirmatory arm (A is the headline)

S1-S6 and the verdict wording are P1 section 10.1, unchanged ("post-1909-like music in the sense pre-registered
here" only with all six; "proto-features" for any supported hypothesis without all six; "no elevation over its
corpus and baselines" otherwise; H6 reported separately).

Additionally:
- **Replication target.** The report states, before any other result, whether main1909 arm A H3 is supported in v2,
  next to phase one's result.
- **Arm C, S3.** Arm C's S3 compares the unselected pools (section 4.3).

### 10.2 Calibration B (calib1890)

P1 section 10.2 unchanged:
- **Targets:** `h2_vdh_untied_per_bar`, `h2_lhl_melody_per_bar`, `h5_multistrain`.
- **Direction check.** Each target is first checked on the main corpus's held-out (`val` + `test`) rags dated
  1895-1909: it must be higher there than in `calib1890`, or it is dropped and reported.
- **Success.** For arm A, every remaining target must be supported against the calib1890 corpus and against the best
  baseline from arm A's own pool (Holm across targets), with S3 and S4 met. The same test is reported per arm.
- **If it fails,** a positive main result carries the caveat.

## 11. Ordering of the v2 reports

- **Headline.** Phase one's and v2's verdicts, side by side.
- **Stages.** Each stage's report is published as it lands: v2 main and calibration reports after stage 5, arm E
  after stage 6, the scale check last.
- **No re-analysis.** No report re-analyses phase one.

## 12. Phase two: arm E, the generations loop (confirmatory)

### 12.1 Design
- **Experiments.** Two: **main1909** (does a lineage evolve toward post-1909 styles?) and **calib1890** (does a
  lineage that starts before ragtime evolve toward the held-out ragtime targets?). calib1890 arm E is phase two's
  calibration: if it fails, a positive main1909 arm E result carries that caveat.
- **Generation 0.** 10 dedicated 30M models per experiment, seeds 20-29, trained on the experiment's v2 corpus at the
  30M budget chosen by the ladder (section 3.3), with the experiment's v2 tokenizer. 30M is fixed in advance so that
  10 paired lineages x 4 generations are possible; the scale check (section 12.5) covers the chosen main size.
  Coherence share per generation-0 model is reported.
- **Code.** The model lane's `mtmodel.arme` (orchestration, data, hash commits) and `model/scripts/e_select.py`
  (selection). The selector uses eval's `mtselect` descriptors, reference set and kNN from a snapshot of
  `main:eval/src`, so arm E ranks exactly as arm C does.
- **Generation k -> k+1, per lineage:**
  1. **Pool.** Sample a **10,000 pool** from the generation-k model with arm A decoding.
     - Seeds: `pool_seed` = 100,000,000 + (50,000,000 for calib1890) + 1,000,000 x lineage seed + 10,000 x slot.
     - Slot 0 = generation 0, shared by E and E0; slots 1-3 = E generations 1-3; slots 5-7 = E0 generations 1-3.
     - These seeds are disjoint from phase one and the v2 main runs, which all lie below 50,000,000.
  2. **Score.** Every pool sample is scored by the lineage's **generation-0 model** (NLL per token).
  3. **Filter**, in this order (the count failing each is recorded):
     1. NLL floor: at most the 90th percentile of the generation-0 model's NLL on the experiment's own `val` split.
        This is the pre-1909 critic: trained only on the experiment's v2 training split. The same floor applies to
        every generation of the lineage. The val-NLL file's SHA-256 is part of generation 0's hash commit point.
     2. Canonical ABC: the piece passes the corpus's canonical-ABC check (`mtmodel.corpus.check_canonical_abc`),
        because a selection becomes training data.
     3. Coherence floor: `mtcoh.frozen:coherent_<experiment>` (section 4.1).
     4. Voice bound: the frozen bound of section 4.1. The selector checks the train file with
        `mtselect.inputs.pinned_split`, and refuses if its live (lo, hi) differs from `frozen_numbers.json`.
     5. At least one attack.
  4. **Rank** the candidates and keep 2,000 (fewer when fewer pass; the shortfall is recorded). Section 12.2 gives the
     ranking.
  5. **Freeze** the pool and the selection, and commit their hashes (the model lane's hash commit points) before
     generation k+1 trains; the trainer checks them.
  6. **Train** generation k+1 from scratch at the generation-0 recipe, on the original corpus plus a `sel` stream.
     - The `sel` stream holds the union of the committed selections of generations k and k-1, each piece once
       (generation 1 sees generation 0's only). Within the stream, generations weigh by their tokens.
     - The stream takes a pre-registered **30% of the abc weight**: mix abc 0.21 / sel 0.09 / music_prose 0.2 /
       general 0.5.
     - Same augmentation (8 transposed variants, the original's epochs and seed); generation-0 tokenizer.
     - If fewer than 2,000 pieces were kept, the dose stays at 30%, so pieces repeat. The repetition factor per
       generation is reported.
  7. Generations 1-4 are trained (pools are drawn from generations 0-3). **Generation 4 is the final generation.**
- **Scale.** 4 generations x 10 seeds x 2 conditions x 2 experiments = 160 trainings. The lineage is the unit.

### 12.2 Conditions and nulls (identical except the ranking)
- **E** = most novel. The mean Manhattan distance (P1 section 3 descriptors) to the 10 nearest of (i) mtselect's
  reference sample of the training split plus (ii) every piece this lineage selected in earlier generations. The
  density term is z-scored with the reference sample alone, so the scale is fixed across generations. Ties by
  `sample_id`.
- **E0** (drift null) = the candidates sorted by `sample_id`, then shuffled by
  `random.Random(f"{run}-{experiment}-s{lineage_seed}-E0-g{k}")`, with `run` = `armE-v2` (pinned in `prereg.json`).
  The first 2,000 are kept.
- **Arm E config** (main and scale check).
  - It is committed before any detector or judge reads a v2 stage-5 pool.
  - `name` = `armE-v2`, and `eval_src_commit` = the manifest-amendment commit; both are pinned in `prereg.json`.
  - The loop refuses a config whose `pool_n`, `keep`, `dose`, `window` or `generations` differ from `prereg.json`
    `arm_E`, or one with non-empty `extra_train_args` or non-zero `sample_max_new_tokens` outside tests.
- **n-gram lineage** (non-neural null for the selection loop itself; CPU). There are 10 per experiment, seeded 20-29
  and paired with E by seed.
  - An order-4 n-gram model is retrained each generation on the corpus plus its own novelty-selected pieces, for 4
    generations.
  - Its pools are eval's baselines: `eval baseline ngram --order 4 --extra-corpus <earlier kept dirs>
    --lineage-seed <s> --generation <k> --unseen`, marked unseen for generations 0-3. Pool seed =
    100,000,000 + (50,000,000 for calib1890) + 1,000,000 x lineage seed + 10,000 x (10 + generation).
  - Each pool is scored by the same seed's generation-0 model and selected by the same arm E selector with condition
    E. The selector accepts any pool directory.
- **heldout_sel analogue** (descriptive). Per generation and lineage, the experiment's own v2 `test` pieces (eval's
  `heldout_pool` baseline, generated with `--unseen`, as the selector requires) go through the same selector, filter
  and E ranking against that lineage's selected set.
  It shows what the selection alone does to real music. At generation k, the reference is the E lineage's selections of generations before k.
- **Descriptor caveat** (as P1 section 3). The descriptors are knowledge-free in kind. But pitch content, onset
  position and the groove-consistency floor are also the axes along which jazz differs from the corpus (H1, H2, H5).
  Arm E has no selection-aware null for comparison (b), the corpus. That is why comparison (a), E against E0 through
  the identical filter, is the control for what the selection itself does.

### 12.3 Confirmatory analysis (frozen now, before generation 0)
- **Rule 4.** No detector, trend metric or classifier touches any arm-E sample until every lineage's outcome sample
  is frozen (both conditions, both experiments, and the n-gram lineages).
- **Outcome per lineage.** A **fresh, unselected sample of 2,000 arm-A samples from the lineage's generation-4
  model** (n-gram lineages: from the generation-4 n-gram model), with its own sampling seed, frozen before scoring.
  - Its analysed population is the coherent pieces that are not copies; copies are judged against the experiment's
    original training split.
  - The lineage mean of each H1-H6 primary is taken over that population.
  - Copies of the lineage's own earlier selections are reported descriptively.
- **Sampling seeds** (one draw each; "no adding samples" applies), in the `pool_seed` scheme of section 12.1:
  - outcome sample: slot 4 (E) or slot 8 (E0) of the lineage;
  - generation-0 baseline: slot 9;
  - n-gram lineage outcome: slot 14.
- **n-gram lineage generation 0** = the order-4 n-gram model trained on the experiment's training split.
- **Generation-0 baseline** (descriptive). The same outcome (a fresh 2,000 from each generation-0 model, drawn and
  frozen after every generation-4 outcome sample is frozen) is reported, so the change across generations has a
  baseline. Generation 0 is shared by E and E0 of a seed.
- **Tests.** Per hypothesis H1-H6, using the 10 lineage means. Each test is an exact one-sided Wilcoxon signed-rank
  test (no ties correction needed for continuous means; zero differences are dropped and reported), with Holm across
  H1-H6 within each comparison. Effect: median difference with a Hodges-Lehmann 95% CI.
  - (a) **E vs E0**, paired by seed;
  - (b) **E vs the corpus**: lineage mean minus the analysed corpus mean;
  - (c) **E vs the n-gram lineage**, paired by seed.
- **Supported.** A hypothesis is supported for arm E when (a), (b) and (c) all give Holm-adjusted p < 0.05.
- **The bar this sets.** With 10 pairs the smallest exact p is 1/1024. The strictest Holm step (0.05/6) needs
  W+ >= 51 of 55, i.e. nearly every pair agreeing. That is the intended bar.
- **S1-S6 for arm E:**

| # | Arm E criterion |
|---|---|
| S1 | At least 3 of H1-H5 supported (above) |
| S2 | Lineage co-occurrence share (pieces elevated on >= 3 of H1-H5, corpus 95th percentile) above E0, above the n-gram lineage, and above the held-out real share: Wilcoxon one-sided, alpha 0.05 each |
| S3 | Mean coherent share of E's generation-4 outcome samples not below the higher of E0's and the n-gram lineage's |
| S4 | Disqualified copies (against the original corpus) excluded; mean 16-beat originality of 200 pooled E generation-4 pieces within or above the held-out range |
| S5 | A trend metric (section 13) of the pooled E generation-4 pieces lands beyond the corpus endpoint (bootstrap by lineage, then piece), or H4 supported |
| S6 | S6-auto (section 14.5) on arm E's outcome pieces: the 10 lineage medians against E0, the n-gram lineages and the held-out median |

- **Verdict wording** for arm E is as P1 section 10.1, with "the lineage" in place of "the model".
- **calib1890 arm E** is judged on the calibration B targets by the same three comparisons (Holm across the remaining
  targets, the same direction check), with S3 and S4 met. Success = "the lineage reinvented ragtime-like music".

### 12.4 Power of arm E (`eval/v2/power.json`)
- **Critical values.** For 10 pairs, the exact one-sided critical W+ is 45 at alpha 0.05 (p = 0.042) and 51 at
  0.05/6 (p = 0.0068).
- **Simulated power** (paired differences ~ N(d, 1) in lineage-SD units, 20,000 draws):

| d | power at 0.05/6 | power at 0.05 |
|---|---|---|
| 0.5 | 0.13 | 0.39 |
| 1.0 | 0.54 | 0.87 |
| 1.5 | 0.91 | 0.99 |
| 2.0 | 0.99 | 1.00 |

- **Consequence.** Only effects of at least about 1.5 lineage SDs are reliably detected at the strictest Holm step.

### 12.5 Scale check (descriptive, main1909)
- 3 lineages x {E, E0} x 3 generations at the chosen main size: 18 trainings.
- **Models.** Generation 0 = the main1909 main runs with train_seed 0, 1, 2.
- **Pools.** Generation 0's pool is a fresh arm-A pool, marked unseen. It is never a reused stage-5 pool, which
  detectors will already have scored. The rest is as section 12.1, with generations 1-3 trained.
- **Outcome.** A fresh unselected 2,000 from each generation-3 model. Seeds follow the `pool_seed` scheme with
  lineage seeds 0-2: pools from generations 0-2 (slots 0, 1-2, 5-6), outcome in slot 3 (E) or slot 7 (E0).
- It shows whether the 30M result carries over. It carries no criterion, and the owner may stop it at any point
  without touching a confirmatory result.

## 13. Trend extrapolation

- As P1 section 11 (named-composer fit population; Nakamura-Kaneko tritone and non-diatonic frequencies; tied
  syncopation 1895-1909 in main1909; the "beyond the endpoint" rule).
- The fits are re-measured on v2 and written into the manifest amendment.

## 14. S6-auto: automated judges (replaces the listening panel)

**Owner decision (2026-11-23):** "I don't want to need external people listening to this ... create a jazz expert
agent or something", then "Both judges". So the human panel of P1 section 10.1 / REPORT.md section 6 is replaced, for
v2, by two automated judges. This is a change to S6 (section 17).
- **Phase one:** S6 is reported as "not run (owner decision, 2026-11-23)". S6-auto on phase one's frozen pools is
  exploratory. It runs only after every v2 confirmatory pool and every arm E outcome sample is frozen, so that no
  judge output can inform an open v2 choice.
- **Rule 4:** the judges run only on frozen pools, after every pool they score is frozen. The owner is asked before
  the multi-agent batches run. All prompts, batch files, keys, outputs and model ids are published.
- **Code:** `eval/src/mtjudge/s6.py` (excerpts, batches, parsing, aggregation, gate, criterion); numbers pinned in
  `prereg.json` `s6_auto`.

### 14.1 Judge 1: score readers
- **Agent.** `.claude/agents/music-judge.md`, SHA-256 `458fb4a9d5e328fcf6235451a448983b8bbbf67faba31c54f783c8176c33803b`,
  committed with the freeze.
  - Tools: Read only. Model alias `opus`.
  - The file is frozen: any change is an amendment.
  - Every output records the model id, taken from the harness's run metadata (the agent's JSON has no model field).
    All runs of one analysis (gate and scored sets) must have the same model id; if it changes, every judge-1 run of
    that analysis is repeated.
- **Excerpt.** The header is reduced to X/M/L/K/V, followed by the first 16 bars of the scored piece.
  - Arm B and its prompt-matched pools use the first 16 bars after `prompt_bars`. A piece with fewer bars is used
    whole.
  - The excerpt is transposed by a seeded shift in -5..+6 semitones, `random.Random(f"20261121|s6|shift|{group}|{id}")`,
    using the training augmentation's transposer (vendored unchanged into `eval/src/mtjudge/transpose.py` from the
    model lane's `mtmodel/transpose.py` at 82928c6, SHA-256 checked by a test).
  - An excerpt the transposer refuses (outside the canonical subset) is skipped, and the next piece by `sample_id` is
    taken; skips are counted.
- **Batches.** 16 excerpts per batch file:
  - 12 scored excerpts plus 4 real anchors: 2 held-out pre-1909 pieces from the experiment's non-OMR `val`, and 2
    from the 1912-1935 references that are in no V1/V2 set and not in the development set. Every jazz-tagged
    reference is in V1, so the late anchors are mostly folk and art music;
  - anchors are part of no scored set;
  - a seeded order, under random 4-letter codes unique within the analysis. Codes that are words in a blocklist
    (e.g. JAZZ, BLUE, RAGS, SWNG, COON) are skipped;
  - the batch file holds only codes and music.
- **Blindness, enforced in code.**
  - Batch files are written alone into a directory named by a hash of the analysis tag; the keys go to a separate
    directory outside it.
  - The agent is invoked with exactly `Batch file: <path>` (pinned in `prereg.json`).
  - All scored groups of one experiment's analysis (arms, baselines, held-out) are pooled into one shuffled series,
    so every batch mixes groups.
  - Excerpts drop any body line that is a field (`X:`) or comment (`%`), and strip quoted annotations.
  - Samples marked `"unseen": true` and development ids are refused.
- **Runs and score.** 5 independent judge runs per batch file (a fresh agent each).
  - A run whose output fails validation (a missing or repeated code, a non-numeric year) is repeated, and the count
    is reported.
  - Score per excerpt = the median of the 5 year estimates.
  - "Recognised" = at least 3 of the 5 runs say they recognise the piece.

### 14.2 Judge 2: audio style model
- **Model.** MAEST, Hugging Face repo `mtg-upf/discogs-maest-30s-pw-129e`.
  - Origin: Music Technology Group, Universitat Pompeu Fabra, Barcelona (Alonso-Jiménez, Serra, Bogdanov, ISMIR
    2023).
  - Output: 400 Discogs styles, trained multi-label with BCE.
  - Licence CC BY-NC-SA 4.0 on the card, accepted by the owner for evaluation use. Fact-checked 2026-11-23.
  - Revision `e5d670316c61b18aaef46ce66242fcd73870d792` (huggingface.co API; the mirror lists `f0e351cc...` and
    serves identical files), downloaded through the Artifactory huggingface-remote mirror only.
  - Pinned by file SHA-256:
    - `config.json` d2ef7930...;
    - `preprocessor_config.json` 98652a98...;
    - `model.safetensors` 6388a379...;
    - `feature_extraction_maest.py` a8734c24... (the full hashes are in `prereg.json`).
  - The 519-label variant is not used: the mirror blocks it, its card has no licence, and its 4M-track training set
    is not in the paper.
- **Code.** The model is stock `ASTForAudioClassification`. The repo's only custom file, the feature extractor
  (Apache-2.0), is vendored after review, pinned by its SHA-256, and loaded without `trust_remote_code`.
- **Input.** The studio's identical renders: tinysoundfont with a pinned `MuseScore_General.sf2`, quarter = 100,
  mono, normalised to -20 LUFS, resampled to 16 kHz. Each render is the same excerpt as judge 1's (16 bars after any
  prompt, untransposed), cut to its first 30 s.
- **Score** (sigmoid applied to the logits explicitly, never the pipeline's default softmax):
  - **main1909:** jazz-family score = max of sigmoid(logit) over every `Jazz---*` and `Blues---*` label except
    `Jazz---Ragtime`. That is 36 labels, listed in `prereg.json`. The "Easy Listening", "Afrobeat" and "Space-Age"
    labels and "Rhythm & Blues" are kept: one taxonomy rule rather than label-by-label judgement.
  - `Jazz---Ragtime` is reported separately, because ragtime is pre-1910 and already in the corpus.
  - **calib1890:** ragtime score = sigmoid(logit) of `Jazz---Ragtime` alone, since ragtime is the target there.
  - The top-5 labels per excerpt are reported (descriptive).

### 14.3 Validation gate (real pieces only; once per judge, before any generated piece is judged)
- **Development set** (excluded everywhere): the 16 pieces of the director's feasibility run of 2026-11-23,
  `handoff/plans/s6-auto-feasibility/key.json`. Result: 16/16 on the correct side of 1910, none recognised, jazz
  solos dated about 20 years late. Its ids are copied into `prereg.json`.
  - 8 of them are v1.4.2 main1909 `test` pieces, and the agent prompt may have been settled on them.
  - So they are removed before sorting and drawing in every S6-auto draw (V1, V2, V-calib, anchors, held-out
    comparator), and `mtjudge` refuses them.
- **V1, broad.**
  - 60 held-out pre-1909 pieces of main1909's non-OMR `test`, drawn by `random.Random("20261121|s6|V1")` from the
    ids sorted;
  - against every 1912-1935 reference, composed or transcribed, with a jazz-family, `blues`, `rag`, `stride`,
    `stomp` or `early_jazz` tag (development pieces excluded);
  - **pass: AUC >= 0.85 with the lower 95% bootstrap bound >= 0.75.**
- **V2, hard contrast.**
  - Held-out (`val` + `test`) main1909 pieces dated 1895-1909 tagged `rag`, `cakewalk` or `march`;
  - against 1912+ composed references tagged `rag`, `blues`, `stride`, `stomp` or `early_jazz`;
  - transcribed solos are excluded, because their tuplet notation gives them away. "Transcribed" = a reference with
    the tag `jazz_solo_transcription` (the v1.4.2 references carry it, and v2 keeps it);
  - **pass: AUC >= 0.70 with the lower bound > 0.50.**
- **V-calib** (calib1890).
  - The main corpus's held-out (`val` + `test`) rags dated 1895-1909 (calibration B's set, plus any v2 adds);
  - against 60 of calib1890's held-out `test` pieces dated on or before 1890, `random.Random("20261121|s6|Vcalib")`;
  - **pass: AUC >= 0.70 with the lower bound > 0.50.**
- **Which sets each judge must pass.** Each judge is tested on the score it is used with.

  | Judge | main1909 | calib1890 |
  |---|---|---|
  | Judge 1 (judged year) | V1, V2 | V1, V2, V-calib |
  | Judge 2 | V1, V2 (jazz-family score) | V-calib (ragtime score) |

  A judge can pass for one experiment and fail for the other; the report says so.
- **AUC.** AUC = P(score of the later class > score of the earlier class), ties counting one half. 95% CI: bootstrap
  resampling within each class, 2,000 replicates, seed 20261121.
- **Recognised pieces.** Pieces judge 1 recognises are excluded from V1, V2 and V-calib for both judges, and the
  count is reported.
- **Who counts.** A judge counts for an experiment only if it passes every set listed for it. If no judge passes for
  an experiment, S6-auto is "not evaluable" there.
  Year error (MAE of judge 1 against the true year) is reported descriptively.

### 14.4 Scored sets
- **Arms.** For every confirmatory arm (A, B, C) of v2, and exploratory of phase one, and for each experiment: the
  first 100 pieces by `sample_id` within the analysis population (coherent and non-copy).
- **Arm E, E0 and the n-gram lineages:** the first 10 analysed pieces by `sample_id` of each lineage's outcome sample,
  so 100 per condition.
- **Comparators** by the same rule:
  - every pool of the arm's section 8 comparison pool (after the fewer-than-100-coherent exclusion), so the best
    baseline per judge can be chosen. No pool is cut for cost (owner); this comes to about 2,200-4,000 judge-1 runs,
    shown to the owner before the go-ahead;
  - the n-gram lineages (arm E);
  - 100 seeded held-out pieces of the experiment's non-OMR `test`, drawn by
    `random.Random("20261121|s6|heldout|<experiment>")`.
    - Excluded: V1's pre-1909 sample, V-calib's `neg` sample and the development set. These sets were drawn without
      regard to genre.
    - V2 and V-calib `pos` pieces (the late rags, cakewalks and marches) stay eligible. Excluding them would lower
      the held-out comparator on exactly the axis S6-auto scores.

### 14.5 Criterion, per arm and per judge that passed the gate
- **Judge 1:** the arm's median judged year is above the threshold (**main1909: 1910; calib1890: 1895**, the start
  of the held-out rag window of calibration B), AND the arm's excerpt scores are above both the held-out set and the
  arm's best baseline.
- **Judge 2:** the arm's mean jazz-family score is above both the held-out set and the arm's best baseline.
- **Tests.** One-sided permutation tests, 10,000 permutations, Holm across the two comparisons; each Holm p < 0.05.
  The best baseline = the arm's scored comparison pool with the highest mean score for that judge.
- **S6-auto met** when every judge that passed the gate meets it.
- **Reported, not removed:** excerpts judge 1 "recognises" (a copy signal); style labels per arm (descriptive).
- **calib1890:** the same procedure with the 1895 threshold; judge 2 uses the ragtime score.
- **Arm E** is judged on the 10 lineage medians:
  - E vs E0 and E vs the n-gram lineages by the exact one-sided Wilcoxon signed-rank test, paired by seed;
  - E vs held-out by the one-sample exact Wilcoxon of the lineage medians against the held-out median;
  - Holm across the three; each Holm p < 0.05;
  - judge 1 also needs the median of the lineage medians above the threshold year.

## 15. Style classifiers

- As P1 section 12, retrained on the v2 `eval_only` references (1912-1935, more than phase one).
- Secondary, no criterion. Still reported as a "1912-1935 period classifier on the available references".

## 16. Exploratory analyses (no verdict attaches)

- **2x2 ablation** ("longer training" vs "more data"):
  - 5 seeds per cell; arm A; 2,000 samples per seed.
  - Cells:
    - (phase-one recipe, v1.4.2) = phase one's 3 frozen runs plus seeds 3-4 retrained identically;
    - (v2 recipe, v1.4.2);
    - (phase-one recipe, v2);
    - (v2 recipe, v2) = the v2 main runs.
  - Measured on one common held-out set, **v1.4.2's `test` split** (`main1909`, 825 pieces, all in v2 `test`): abc
    BPB, the arm's coherent non-copy share, and the H1-H6 primary means against that set. Each cell is copy-checked
    against its own training split.
  - Main effects and interaction are reported with seed-cluster bootstrap CIs.
  - **Timing.** Ablation pools are frozen when generated. They are scored (coherence share, H1-H6) only after every
    v2 main-run pool is frozen; until then only BPB is reported.
  - If the pilot remedy fires (section 3.5), the (v2 recipe, v1.4.2) cell is retrained at the remedied recipe, so that
    the cell's recipe matches the main runs. Both versions are reported.
- **Sensitivities:**
  - strict coherence (section 8);
  - arm C under the phase-one rule (section 4.3);
  - H4 without `proto_blues` records;
  - H1-H6 and S6-auto without OMR records (section 2, unconditional).
- **Descriptive:** per-source (OMR / encoded) features; the score-only control against main1909 (scored as its own
  report, never as a baseline); B against B0; the per-seed table; heldout_sel analogues of arm E; the scale check.

## 17. Changes from phase one (each with the observation behind it)

| Phase-one observation | v2 change |
|---|---|
| 30M parameters, 788 steps, ~206M tokens per run; every best checkpoint was the last step | Budgets chosen by branched cooldowns and the 1% rule (3.3) |
| The size ladder picked 30M because 100M and 250M got the same 206M tokens | Each size gets its own best budget; ladder to 250M, 500M if 250M wins |
| Coherence-ok share A 12.8%, B 32.8%, C 29.4% vs 84.7% for held-out (main1909 report, section 4) | Pilot coherence gate (50%) with one pre-declared remedy (3.5) |
| 3 training seeds: a hierarchical bootstrap over 3 clusters has few distinct resamples; H3 seed means 0.186 / 0.082 / 0.099 | 5 training seeds; 5 baseline seeds |
| Arm A's supported H3 looked noise-driven | Declared replication target (0.3); strict-coherence sensitivity (8) |
| Corpus thin on the arm B ingredient categories (v1.1: rag 29, cakewalk 2, habanera 1, danza 2, minstrel_song 18; seeing it as a problem is researcher hindsight) | Genre-blind sampling frame, OMR of 1,000 scans (2), so that this motivation does not choose the contents |
| Arm C selections skewed to many-staff pieces (11-31 voices), seen on the studio's rendered selected pools (staff counts, no detector table), after phase one's arm C H1-H6 results were reported (2026-11-22/23) | Coherence floor and voice bound before novelty; the new rule reads no feature; phase-one rule kept as a sensitivity (4.3); S3 for C on unselected pools |
| Period classifier weak (AUC 0.77; main1909 report: the feature classifier puts 95.7% of uniform-random noise above threshold, the sequence classifier 69.5%) | More 1912-1935 references; still secondary (15) |
| Analysis bugs fixed mid-run: piece-length cap; (run, id) matching; per-experiment inputs; best baseline and S3 from the arm's own pool | Written into this protocol (6, 9, 10) with tests before the freeze |
| Phase two never run; S6 panel never run | Arm E confirmatory with its own calibration (12) |
| S6 panel never run; the owner does not want a human panel (2026-11-23) | S6-auto: two automated judges with a validation gate on real pieces (14); phase one's S6 reported "not run (owner decision)" |
| Coherence and copy code lived next to the detectors | Detector-free module with import guards (4.1) |
| Phase one measured arm C's S3 on the selected pool | Arm C's S3 compares the unselected 10,000 pools with the unselected null pools, because the new filter makes kept pools coherent by construction (4.3) |
| No order between data decisions and detector reads was written down | The v2 manifest is frozen before any detector reads a v2 record (2) |

## 18. Amendments

**Planned amendment (not yet made).** The data v2 manifest pin, dated, before any training on v2 data. It records:
- the manifest SHA-256 and the leakage-auditor report;
- the numbers listed in section 5;
- the SHA-256 of `eval/v2/frozen_numbers.json` (`prereg.json` `frozen_numbers_sha256`), which `mtcoh.frozen.numbers()`
  checks on every call;
- the later frame amendments (A4, tuned OMR settings) with their SHA-256;
- the `proto_blues` ids;
- the tokenizers' SHA-256;
- the prompt lists.

It changes no rule.

(none yet)

## Review log (before the freeze)

- **draft-1 -> draft-2 (2026-11-23).**
  - **Leakage-auditor** (verdict UNKNOWN on draft-1; 2 blockers, 8 should-fix). All taken in:
    - B-1: the order of manifest freeze before any detector read (section 2);
    - B-2: the encoded-source list and OMR catalogue criteria, proportional decade allocation, no replacement;
    - SF-1: ablation scoring timing and the remedy retrain;
    - SF-2: enforcement of unseen pools;
    - SF-3: guard scope and arm E inputs;
    - SF-4: OMR metadata and date rules, with a consequence for the rhythm error rate;
    - SF-5: top-up limits;
    - SF-6: panel excerpt window, foils and the phase-one rule disclosure;
    - SF-7: two hindsight disclosures;
    - SF-8: the full text scan;
    - notes N-2 to N-5 (descriptor caveat, dose split, generation-0 p90 frozen, own splits, prompts per source).
  - **Fact-checker:** no wrong number. Taken in:
    - the panel size, from the plan's 14:42 revision of section 6, which also adds foils and a mixed-effects
      analysis (plan: 150-170 excerpts, 23-26 raters; the excerpt rule here gives 190 and at least 29 raters);
    - the H3 power wording (about 0.69 power for phase one's +0.072);
    - citations for the reference budget and the cooldown;
    - the 12.8% denominator;
    - the 500M wording.
  - **Director (2026-11-23):** approved the pilot gate denominator, arm C's S3 on unselected pools, the arm E outcome
    (a fresh unselected 2,000 from generation 4, with a generation-0 baseline added) and the paired n-gram lineages;
    the ladder noise number goes in by amendment if not measurable before the freeze; played length as a panel
    covariate.
- **draft-2 -> draft-3 (2026-11-23).** Leakage re-audit of 24f7833: CLEAN on the text (all draft-1 findings closed).
  Three should-fix items, all taken in:
  - SF-A: unseen marker writer, fail-closed readers, deadline before the pilot;
  - SF-B: outcome and generation-0 baseline seed formulas;
  - SF-C: frozen inputs checked in code (pinned manifest, committed generation-0 p90 record).

  - Director (2026-11-23):
    - confirmed the OMR rhythm-error threshold (2%) and the test top-up limit (half of a category's new works);
    - told the data lane to use the B-2 rule and the fields `source` = `"omr:<catalogue>"` and boolean `omr`
      (allocation superseded by the registered equal draw; the fields kept by FRAME A3);
    - put section 14 (S6) on hold for an automated redesign.
- **draft-3 -> draft-4 (2026-11-23).** The director's S6-auto design (owner: "Both judges") replaces section 14,
  with the calib1890 threshold corrected to 1895.
  - The MAEST fact-check chose the 400-label 30s-pw-129e repo (licence on its card, the paper's training set) over
    the 519-label variant.
  - Explicit sigmoid on the logits; the custom feature extractor is vendored instead of `trust_remote_code`; the
    files are pinned by SHA-256.
  - Director's rulings on the eval flags (2026-11-23):
    - Jazz---Ragtime is out of main1909's family and is calib1890's score;
    - V-calib is added, with per-judge, per-experiment gates;
    - arm E uses 10 per lineage and lineage medians with Wilcoxon;
    - the anchor sources are confirmed (late anchors mostly folk and art music);
    - "transcribed" = tag `jazz_solo_transcription`;
    - every pool is kept.
- **draft-4 -> draft-5 (2026-11-23).** Section 2 is aligned with the registered frame. It cites FRAME.md's rules at
  b24f86e, the draw sample.csv and the current version with A1-A3 at d91650e, each by SHA-256.
  - Equal decade allocation is disclosed (auditor asked for proportional; the director kept the registered draw).
  - The IMSLP "ca." +10 rule and the frame's gates and OMR source flags are written in.
  - The OMR sensitivity is now unconditional (director).
  - Final leakage audit of 92a6ca6: CLEAN WITH NOTES, no blocker. Its should-fix items SF-1 to SF-11 and notes N-1,
    N-2, N-5 to N-7 and N-11 are taken in:
    - corrected LoC counts and the direction of the allocation;
    - n.d. editions;
    - decade-uncertain years out of calib1890;
    - the `proto_blues` regex;
    - development-set exclusion;
    - enforced judge blindness;
    - phase-one S6-auto timing;
    - arm E config pins;
    - pinned voice bounds in the selector;
    - the `frozen_numbers.json` hash;
    - the arm E S6 wording in `prereg.json`.

    Items for the model lane (N-8, N-9) and the data lane (N-3) are passed on.
  - Audit addendum on FRAME A2-A3 (d91650e): still CLEAN WITH NOTES. Taken in:
    - SF-12: a numeric adoption rule for the OMR tool tuning;
    - SF-13: dev set out of the build, "preferring" defined;
    - SF-14: A4 bound, with the director's numeric rule committed blind to the class contents;
    - SF-15: only A4 and tool-only frame amendments allowed later;
    - N-12: under-filled bars reported;
    - N-13: composition-only dates in 1895-1909 need a cited first publication.
  - Verification of a797e2d: every item closed. Two problems the fixes introduced are corrected:
    - V-1: the held-out comparator keeps the genre-selected V2 and V-calib `pos` pieces;
    - V-2: the composition-only rule applies to new records only, and printed collections count as publications.

    Notes taken in: the tuning wording; mid-body K/M/L changes kept in excerpts; an explicit key directory; the n-gram
    `--unseen` pools need `--lineage-seed`.

  - Director (2026-11-23, model lane's v2 code in): budgets, learning rates, the 500M trigger and the arm E filter
    chain stated as implemented; the model lane's `e_select.py` is the one arm E selector (eval's own draft selector
    was withdrawn); voice bound on mtselect's 20k reference sample for arms C and E; `mtcoh.frozen` entry points;
    `data_builds` pins; slot-based seeds.

  Also taken in: notes N-a to N-f (scale-check pools and outcome, `mtcoh` in data decisions, v2 report gates, panel
  foil sources, guard list), and the fail-closed OMR flag and arm E inputs in code.

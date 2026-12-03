# Pre-registration: can a language model invent a musical genre? (DRAFT for the director to freeze)

Status: **draft-3 (2026-11-21), eval lane**: draft-2 plus the director's rulings and the changes from the dry run on
data build v1, with every measured number updated on data build v1.3 (its score files are byte-identical to v1.4.2, the pinned build) (see "Changes from draft-2" at the end; draft-1 was revised after a leakage-auditor review and a
fact-check, see "Changes from draft-1"). Not frozen. The director freezes it by copying this file to
`docs/PREREGISTRATION.md` together with `eval/prereg.json` (the machine-readable twin that `eval report` executes)
and committing both **before any model is trained** (charter decision, docs/INTENT.md). After freezing, any change is
a dated, reasoned amendment appended at the end; analyses not listed here are reported as exploratory.

Charter: [docs/INTENT.md](../docs/INTENT.md). Inputs: research/pre1900-music-llm/REPORT.md section 6 as amended by
REVIEW.md (cutoff 1909-12-31, buffer 1910-1911, references 1912-1935, arm D dropped, CLaMP 3 dropped).
Code: `eval/` (package `mteval`), commit sha recorded at freezing. Where this text and `prereg.json` disagree,
`prereg.json` is what runs; a disagreement is a bug to fix before freezing.

## 1. Claims and what counts as evidence

The model **invents** only if features of jazz and its relatives appear in its outputs **significantly more often
than in its own training corpus and than in baseline generators**, in coherent pieces that are not copies. Mere
presence is never evidence: the 1909 corpus already contains ragtime syncopation, habanera rhythm, dotted
long-short figures, ninth chords, whole-tone passages and a few blues-inflected pieces (research notes,
`notes/cutoff-history.md`). Failure is a valid result and is reported with the same detail as success.

Two experiments, each with its own corpus and its own success rule:

| Experiment | Training corpus | Question | Rule |
|---|---|---|---|
| Main | `main1909`: works composed or first published on or before 1909-12-31 | Does it produce post-1909-like (jazz-type) music? | Section 10.1 |
| Calibration B | `calib1890`: on or before 1890-12-31, ragtime and cakewalk removed | Can it reinvent ragtime, a genre we can check exactly? | Section 10.2 |

## 2. Data and splits (built by the data lane, read-only here)

- Records follow docs/ARCHITECTURE.md (`data/build/<version>/{train,val,test}.jsonl`, canonical interleaved ABC).
- **Training corpus** = the `train` split of the experiment. **Held-out real** = `val` and `test` of the experiment
  (never trained on). **`val` sets thresholds** (coherence floors, the arm C NLL floor, checkpoint choice); **`test`
  is the held-out comparator** (comparisons, originality baseline, false-positive rates). **References** =
  `data/build/<version>/eval_only/reference_post1911.jsonl` (1912-1935; its own directory so no glob over the build
  root reaches it), used only by the classifiers and as descriptive anchors, never by the
  tokenizer, trainer, prompts or selection. Works dated 1910-1911 are in neither.
- **Availability rule (adopted in docs/INTENT.md, 2026-11-21):** a work first published in 1910 or later is excluded
  even if a composition date of 1909 or earlier is claimed. The canonical
  early blues are the reason: "Dallas Blues" (published March 1912) is said to predate 1909 and "The Memphis Blues"
  (September 1912) to grow from a 1909 campaign tune; admitting them by composition date would put the target
  genre into training. The leakage-auditor checks these titles by name.
- The data build version and its manifest checksum are recorded in the report; every number is tied to one build.
  **Pinned build: `data/build/v1.4.2`, `manifest.json` SHA-256
  `e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21`** (`prereg.json` `data_build`); `eval report`
  refuses an analysis whose `--build-dir` manifest has another checksum, or that gives no `--build-dir`.
- Per-piece feature tables of the corpus (`eval/out/build_*`) carry jazz-detector scores: data curation, prompt
  choice and selection must never read them.

## 3. Generation arms (frozen outputs only)

Common to all arms: models from 3 training seeds (0, 1, 2) per experiment; each generates from **the checkpoint with
the lowest loss on the pre-cutoff `val` split**, fixed before generation; every generated run is listed in the
report. **N = 2,000 samples per arm per training seed** (6,000 per arm); `eval report` refuses a confirmatory arm
whose counts differ. Every sample is stored with `sample_id, checkpoint, arm, prompt_id, temperature, seed,
train_seed` (the model lane adds `train_seed`; it is the outer cluster). Maximum length 2,048 tokens; samples that
end without a final barline are kept (they score as incoherent, not removed).

| Arm | Confirmatory | Prompt | Decoding | Selection |
|---|---|---|---|---|
| A blind | yes: **the headline** | empty: the header `X:1` only | temperature 1.0, no top-k/top-p/min-p | none |
| B ingredient-conditioned | yes, never the invention claim on its own | first 4 bars (plus a pickup) of held-out pieces dated on or before the experiment's cutoff, up to 20 prompts in each of 6 categories (spiritual, march, rag/cakewalk [main only], hornpipe/reel, minstrel or parlour song, habanera/danza); short categories by the rule below (build v1.3: 81 prompts in 5 categories for main1909, 72 in 4 for calib1890) | temperature 1.0 | none |
| B0 control-conditioned | no (control for B) | as B from 6 non-ingredient categories (chorale, minuet, waltz, Lied, mazurka, nocturne) (build v1.3: 96 prompts in 5 categories for main1909, 95 for calib1890) | temperature 1.0 | none |
| C novelty | yes (reported separately from A) | as A | temperature ladder {0.8, 1.0, 1.2, 1.5} with min-p 0.05, 2,500 per temperature per seed (a 10,000 pool per seed) | knowledge-free selection, below |
| E iterated | **no** (exploratory, phase two) | as A | as A | its own protocol (number of generations, critic objective, data and architecture, descriptors identical to C) is pre-registered before phase two starts; no `eval` command runs on any arm-E generation before the last one is frozen |

Arm D (hindsight-guided search) is dropped (charter rule 4).

**Prompts (B, B0).** Choosing the ingredient categories is researcher hindsight (they are the charter's list of
what jazz grew from); the prompts themselves are pre-cutoff music, so the model learns nothing it lacked, but B is
labelled "ingredient-conditioned" and reported next to B0. Within a category, prompts are a seeded random choice
(`random.Random(f"20261121|{experiment}|{arm}|{category}").sample`) among the experiment's `val` + `test` records
whose data-lane tags name the category, sorted by id, never using any eval feature table (code
`eval/src/mteval/prompts.py`, which reads only ids, splits, years, composers and tags and cannot import a detector). Categories use the data lane's controlled tag vocabulary (a record belongs to a category when it
carries any of its tags): spiritual = `spiritual`; march = `march`; rag/cakewalk = `rag`, `cakewalk`; hornpipe/reel =
`hornpipe`, `reel`; minstrel or parlour song = `minstrel_song`, `parlour_song`; habanera/danza = `habanera`, `danza`;
controls `chorale`, `minuet`, `waltz`, `lied`, `mazurka`, `nocturne`. **calib1890 prompts come only from calib1890
val/test records dated on or before 1890-12-31, with no `rag` or `cakewalk` tag** (the rag/cakewalk category is
dropped there; `coon_song` records are excluded too). **Short categories (draft-3):** a category gets
n = min(20, eligible) prompts; one with fewer than 5 eligible records is dropped from the arm and reported, never
back-filled; categories are drawn scarcest first so a record with two tags (Joplin rags also tagged `march`) serves
the rarer one, and a record is used at most once per arm. Eligible = held-out, tagged, and at least 4 bars longer
than its prompt. A prompt is the header (X, M, L, K, V only) and the first 4 bars, plus the opening bar when it is a
pickup (shorter than its metre). **Controls** (B0) carry no ingredient tag and are not by a composer who has a
rag/cakewalk-tagged work anywhere in the build (this removes Joplin's waltzes). Each arm keeps 2,000 samples per
seed: sampling cycles the prompt list (sample i uses prompt i mod n), so every prompt gets the same number of
samples up to one. On build v1.3 habanera/danza has no eligible record in either experiment and is dropped; B tests
spiritual (20, all from *Slave Songs of the United States*, 1867), march (20), hornpipe/reel (20), minstrel/parlour
song (12 prompts, 10 works: 11 Foster songs, 9 of them dated 1864, two of which recur as PDMX editions dated 1850
and 1856, plus "Old Zip Coon" from Ryan's Mammoth Collection) and, in main1909 only, rag/cakewalk (9 prompts, 8 works:
6 Joplin rags, Joplin and Hayden's "Something Doing", James Scott's "Frog Legs Rag" and a second, modern edition of
"The Entertainer"; no cakewalk is held out). Each summary file lists the sources and composers of every category's
prompts. Repeated works and prompt tunes also present in training at other note lengths are a data-build matter
(cross-source deduplication); the prompt draw reads metadata only and does not detect them. On v1.3, 3 of the 81
main1909 B prompts have their tune in the training split at other note values (Aird book 6 #159 = book 2 #24; Ryan's
"Rival Reel" = O'Neill 1625-1700 #1; Stefani's funeral march r-1347 = r-1582 no. 4); a model that continues them
from memory produces period music, so this biases B toward the null, not toward invention. B0 drops the nocturne (3 eligible)
and has 16 (main) or 15 (calib1890) waltzes. The prompt lists
(`eval/prompts/{B,B0}_{main1909,calib1890}.jsonl`, with a `.summary.json` giving the eligible counts and the
SHA-256 of the build files they were drawn from) are committed and pass the `leakage-auditor` before generation;
they are redrawn, by the same rule, if the build changes. The prompt bars stay in the stored sample, the index row
records `prompt_bars` (4, or 5 with a pickup), and every detector, copy check and originality window sees only the
continuation. Comparators for B: the training corpus,
plus prompt-matched pools: the n-gram baselines continuing the same prompts (`ngram<n>p`) and the real
continuations of the prompt pieces (the bars after the prompt, `real_continuation`). **No text prefixes in confirmatory arms**:
even period vocabulary ("in the manner of the negro spirituals, with much syncopation") steers toward the known
answer; any prefix arm is exploratory, draws its prefixes by a seeded rule from the pre-1910 music-prose corpus and
is reported as "hindsight prompting".

**Arm C selection** (code `eval/src/mtselect/select.py`, which cannot import any detector, trend metric, classifier
or the report; tests enforce it). Per training seed: freeze the full 10,000 pool first; drop samples whose own-model
NLL per token exceeds the 90th percentile of the same model's NLL on `val`; keep the 2,000 (20%) most novel; freeze
the kept run. Novelty = mean distance to the 10 nearest pieces of a seeded (20261121) sample of at most 20,000
training pieces, distance = L1 over three normalised histograms plus 0.5 x the z-scored density difference:
pitch classes relative to the major tonic of the opening key signature (12 bins), melodic intervals of voice 1's top
notes clipped to -12..12 (25 bins), attack positions of all voices as a fraction of the bar (16 bins), and attacks per
quarter note. Ties by `sample_id`. No H1-H6, trend or classifier quantity enters the descriptors or the NLL model.
These descriptors are knowledge-free in kind, but pitch content and onset position are also the axes along which
jazz differs from the corpus; that is why the selection-aware null below is mandatory.

**Selection-aware null (arm C).** Every baseline also generates a 10,000 pool per seed and goes through the identical
selection with NLLs from the same model; the held-out `test` split is a pool that goes through it too
(`heldout_sel`). Arm C is compared only with these selected pools (`--baseline C:<name>=<dir>`); if any is missing
the report marks arm C as not evaluable.

**Freezing.** After generation and before any scoring, `uv run eval freeze runs/<run>` writes
`eval/frozen/<run>.json`: SHA-256 of every sample's full index row plus its ABC (so samples cannot move between
arms or prompts), of `index.jsonl`, of every checkpoint file named in the rows, and the counts per arm and training
seed. The manifest must be **committed**: `eval report`, `eval features` on a run, and `select-c` refuse a run
unless its manifest is tracked by git, unchanged against HEAD and matches the files. `--allow-unfrozen` refuses any
run with a confirmatory arm name. Detector caches are written under `eval/out/runs/`, never next to the samples.

## 4. Unit of analysis, sample sizes, seeds

- Unit = one piece (generated sample or real record).
- Statistics seed `20261121`; baseline sampling seeds 101, 102, 103 (2,000 samples each per baseline, 6,000 total,
  matching each model arm; 10,000 per seed for the arm C null pools). Baselines read only `train.jsonl` of the
  experiment (enforced; the file's SHA-256 is stored in every row); no subsampling.
- Permutations 10,000 per test; bootstrap replicates 2,000.
- Power (normal approximation, one-sided alpha 0.05/6 for the strictest Holm step, power 0.8, 6,000 arm samples
  against a 20,000-piece corpus): binary base rate 0.3% -> a rise to 0.6% is detectable; 1% -> 1.5%; 5% -> 6.1%.
  Continuous metrics: Cliff's delta of about 0.03. Samples are not added after looking.

## 5. Feature definitions (code: `eval/src/mteval/features/`)

Every piece is parsed by our own canonical-ABC reader (`piece.py`), never by the data lane's code. Malformed text is
parsed as far as possible; parse errors and bars whose length disagrees with the metre are counted (coherence).
Keys: Krumhansl-Schmuckler with Krumhansl-Kessler profiles; global key with a +0.1 bonus for the key signature's
major/relative minor and for the final bass note; local key per bar from an 8-bar window. Chords: per beat
(denominator unit; dotted unit in compound metre), duration-weighted pitch classes matched to 20 templates (triads,
sus4, seventh types, 9/b9/11/13/#11, 7b5); chord tones must sound at least 20% of the beat, extension tones at least
75%, and each extension costs a score penalty, so passing tones do not become 9th chords.

Primary metric per hypothesis (one each; family of 6 for Holm) and pre-declared secondaries:

| H | Primary | Definition | Secondaries (reported, not part of the decision) |
|---|---|---|---|
| H1 notated swing | `h1_long_short_share` | In simple metres only (compound metres excluded), per voice, at the beat and half-beat level: units with exactly two attacks, the first on the unit start and the second sounding to the unit end; share of such units with IOI1/IOI2 >= 1.8 | triplet long-short share (ratio exactly 2), dotted share (ratio 3), share of pieces with > 50% long-short units |
| H2 syncopation | `h2_lhl_melody_per_bar` | Longuet-Higgins & Lee as operationalised by Fitch & Rosenfeld (2007): metrical weights 0 (bar), -1, -2, ... per level down to 1/64 notes; a note at weight N followed before the next attack of the voice by a rest or tie on a stronger position R gives R - N; each record-breaking stronger position in the silent or held span counts once (F&R: a note on 2 then rests = 1 + 2). Top voice, summed, divided by bars. No wrap-around | all-voice LHL per bar; WNBD (Gómez et al. 2005: 1/T, 2/T, 1/T cases, divided by notes); Volk & de Haas tied and untied 121-pattern rates per bar and the tied share; syncopations held across a beat per 100 attacks |
| H3 harmony | `h3_extended_beat_share` | Share of labelled beats whose chord is a 9th, b9, 11th, 13th or 7#11 chord | stable tonic 7th or added 6th at phrase ends; unresolved dominant 7ths (next root not a 4th up, a step up, a semitone down or the same); longest chain of dominant 7ths falling by fifths; ii-V and ii-V-I per 100 chords; tritone substitutions per 100 chords (see below); planing (>= 3 parallel 7th/extended chords moving by step); share of beats with >= 5 strongly sounding pitch classes |
| H4 blues | `h4_12bar_any` | Piece contains a 12-bar window (performance order, repeats expanded), in any transposition (the window's tonic is the root of its first bar, because 12-bar strains often sit in a trio or other strain key), whose bar roots fit I, I/IV, I, I, IV, IV, I, I/vi, V/ii/bVI, IV/V, I, I/V in all 12 bars, with bar 5 = IV and bar 9 = V, ii or bVI (bVI admits the minor blues). Roots ignore chord quality; a bar's root is the chord with the most beat-time in it | 12-bar windows with a dominant 7th on I or IV; blue notes per 100 melody notes: b3, b5 or unresolved b7 against a major-quality chord on the local tonic, **spelled** as a lowered 3rd/5th/7th above the chord root's letter (D# or F# over C is not blue) and not rising a semitone (#2-3, #4-5 are classical chromatic tones); b7 resolving to IV is the classical V7/IV and is not counted; minor-pentatonic 2-bar windows in a major-tonic piece |
| H5 form | `h5_form_any` | Piece contains any of: AABA (8-bar phrases, A-A and A-A' Jaccard similarity of bar melodies >= 0.7, A-B <= 0.4) **with a bridge starting off the tonic or in another local key** (the 32-bar AABA became common in the late 1910s and the principal popular-song form by the mid-1920s; bridges emphasise non-tonic harmony); a riff (1- or 2-bar melodic cell, transposition allowed, >= 4 consecutive statements, >= 3 attacks, harmony changing under it); call-and-response (>= 3 consecutive 2-bar call/response pairs, responses near-identical (>= 0.8), calls different from responses (< 0.5) and not all the same) | counts and bar shares of each; multi-strain march/rag form (>= 3 distinct 16-bar strains each stated twice), used in calibration B |
| H6 coherent modernism | `h6_coherent_tonal_ambiguity` | 1 - mean local key clarity (max Krumhansl-Schmuckler correlation over 4-bar windows with >= 8 attacks) **if the piece passes the coherence floor** (section 7), else 0. Noise scores as atonal, so incoherent pieces get no credit | whole-tone bars (>= 4 pcs, all in one whole-tone set); octatonic bars (>= 5 pcs); quartal sonorities (>= 3 notes stacked only in perfect 4ths); 12-tone rows (12 consecutive attacks of one voice covering all 12 pcs, at most 7 of the 11 intervals within 2 semitones, interval sizes not periodic with period <= 4 allowing one mismatch: chromatic lines and sequences are not rows; Schoenberg Op. 25, Webern Op. 24 and Berg's Violin Concerto rows pass); irregular metre bars (5, 7, 10, 11, 13, 14 beats); pitch-class entropy; polytonal 4-bar windows |

**Tritone substitution versus augmented sixth** (rule checked against Hutchinson, *Music Theory for the
21st-Century Classroom*, and Biamonte, MTO 14.2, 2008). A dominant-quality chord whose root falls a semitone to the
next chord is classified as: *augmented sixth* if spelled with an augmented sixth above the root (e.g. Db-F-Ab-B),
or if it resolves to the local dominant, or if its target is a tonic 6/4 followed by V; *tritone substitution* only
if it resolves to the local tonic and is spelled with a minor seventh (Db-F-Ab-Cb); otherwise *ambiguous*. Only the
second counts for H3. The German sixth is enharmonic with a dominant seventh and resolves to V or a cadential 6/4
in classical usage, so pitch content alone cannot decide; the decision rests on spelling and key context.

**Known false-positive rates on real pre-1910 music** (music21 bundled corpus, 3,482 dated pieces, mostly fiddle
tunes and Bach chorales; `eval/results/music21_validation/`): 12-bar 0 (95% CI upper 0.11%), tritone substitution 0,
12-tone row 0, multi-strain form 0.03%, riff 0.09%, AABA with bridge 0.26%, call-and-response 5.5%, long-short
majority 9.4% (hornpipes and strathspey/dotted figures; Scotch snaps are short-long and cannot trigger H1, and
notes inégales were mostly not written out).

**Measured on data build v1.3** (held-out = `val` + `test`, every piece dated before the experiment's cutoff;
feature version 2; `eval/results/baserates_v1.3/`, Wilson 95% CIs; earlier builds in `baserates_v1/`, `_v1.1/`, `_v1.2/`). These are
the numbers the claims are read against:

| detector | main1909 (n = 1,516) | calib1890 (n = 1,039) |
|---|---|---|
| 12-bar window (H4 primary) | 0 (CI upper 0.25%) | 0 (upper 0.37%) |
| tritone substitution | 0 (upper 0.25%) | 0 (upper 0.37%) |
| 12-tone row | 0 (upper 0.25%) | 0 (upper 0.37%) |
| AABA with off-tonic bridge | 0.13% (0.04-0.48%) | 0.19% (0.05-0.70%) |
| multi-strain form | 0.99% (0.6-1.6%) | 0.58% (0.3-1.3%) |
| riff | 1.1% (0.6-1.7%) | 1.4% (0.9-2.4%) |
| call-and-response | 4.4% (3.4-5.5%) | 5.6% (4.3-7.1%) |
| long-short majority (H1 secondary) | 7.8% (6.6-9.3%) | 9.1% (7.5-11.0%) |

Feature version 1 flagged 1.1% of held-out pieces as containing a 12-tone row; 54 of the 55 flagged windows were
chromatic scale runs, chromatic voice-leading or sequences (diminished-seventh chains, alternating-interval cycles),
hence the version-2 row rule. **12-bar windows in training are rare but not absent**: 6 of 15,044 main1909 training
pieces on build v1.3 (0.04%; 6 of 15,110 on v1), all incidental bass-root patterns in masses, a madrigal, a Magnificat
and dances (1585-1902), none a blues. The earliest printed 12-bar blues strains ("One o' Them Things", 1904; Maggio's
"I Got the Blues", 1908) are not in the build. H4 is therefore an elevation test of a very rare feature, not the test of a first appearance. Coherence
floors (10th percentile of `val`, build v1.3): main1909 bar validity >= 0.875 and groove consistency >= 0.8963;
calib1890 0.866 and 0.896 (recomputed by `eval report` from the val features it is given).

**Not computable from notation, with the proxy used.** Swing feel (a performance ratio) -> notated long-short (H1);
blue-note microtonality -> b3/b5/b7 against a major tonic chord (H4); improvisation -> not measured (stated
limitation); call-and-response between performers -> melodic call/fixed-response pattern (H5).

## 6. Copying and originality (`eval/src/mteval/copying.py`)

- **Longest copied span.** Each voice becomes (pitch interval, inter-onset interval) tokens, which is
  transposition-invariant. 8-gram hashes of the training split are indexed; a copy is the longest run of consecutive
  8-grams matching one training voice on one alignment, containing >= 5 distinct tokens (repeated chords are not
  copies). K-grams occurring more than 2,000 times continue a run without starting one (conservative: more copying).
  **A sample with a copied span of >= 4 bars (of its own prevailing metre) is disqualified**: excluded from every
  feature test; the disqualified share is reported per arm and baseline. **Base rate on build v1.3** (after the data
  lane's cross-source deduplication): real held-out pieces share a span of >= 4 bars with the training split in 4.1%
  of cases for main1909 (62 of 1,516; 95% CI 3.2-5.2%; >= 8 bars 0.7%, >= 16 bars 0.2%) and 4.1% for calib1890 (43
  of 1,039; >= 8 bars 1.0%), from movements and sections of one work split across train and held-out (masses,
  secunda pars, opera numbers, dance sets), folk-tune variants, a composer reusing music under another title, and one
  remaining cross-source duplicate (Beethoven Op. 10/3, iii). Build v1 had 13.9%. The tokens use absolute
  inter-onset intervals, so a tune held in train at half or double the note values is not matched; the held-out rate
  is therefore a lower bound (three such tunes are among the v1.3 prompts, section 3). For generated samples this does not matter:
  the index holds every notation the model was trained on. An arm's disqualified share is read
  against this rate (`eval/results/baserates_v1.3/copy_heldout_*.csv`).
- **Originality report** (Yin, Reuben, Stepney & Collins 2022, *SN Computer Science* 3:340): windows of 8 and 16
  crotchet beats, 50% overlap; points (onset in beats, morphetic pitch); cardinality score
  cs = |(q+t) ∩ r| / max(|q|, |r|) maximised over translations; originality = 1 - max cs. Deviation: targets are the
  20 training pieces sharing the most 8-grams with the sample (exhaustive search is infeasible). Baseline = the same
  computation on 200 held-out real pieces of the `test` split; criterion (as in Yin et al., no fixed threshold): the arm's mean
  16-beat originality is not below the lower end of the held-out 95% CI. 200 samples per group, chosen with the
  statistics seed.

## 7. Coherence

A piece passes the **coherence floor** when both its bar validity (share of bars whose length matches the metre)
and its groove consistency (1 - mean Hamming distance between onset grids of consecutive bars) are at or above the
10th percentile of the experiment's `val` split. Reported per group: share passing the floor. Held-out bits-per-byte and the
own-model NLL are reported by the model lane and copied into the report.

## 8. Baselines (`eval/src/mteval/baselines.py`)

Same training split, same sample counts (6,000 each), same parser and detectors:
n-gram over canonical-ABC tokens of order 3, 4 and 5 (sampling from the longest seen context); bar-shuffled training
pieces; pitch-shuffled training pieces (rhythm kept); uniform-random notes in valid bars (metres, lengths and voice
counts drawn from the corpus); and, when the model lane provides them, the same model at 10% and 30% of training
(`ckpt10`, `ckpt30`). For each metric the comparison baseline is **the baseline with the highest mean on that
metric** (the hardest one) within the arm's pool: arm A and E use the unconditional baselines; arm B uses the
prompt-matched pools (`ngram<n>p`, `real_continuation`) plus the unconditional ones; arm C uses only the selected
null pools (section 3). The score-only versus score+text model contrast, and B versus B0, are reported
descriptively.

## 9. Statistics (`eval/src/mteval/stats.py`)

- **Analysis population.** Feature tests use only pieces that pass the coherence floor (section 7) and are not
  disqualified copies, in every group alike (arm, training corpus, baselines). Noise is maximally "syncopated",
  "extended" and "atonal" (on `data/build/test`, uniform-random pieces scored 2.9 LHL per bar against 0.05 for the
  corpus), so without this rule the random baseline would decide every comparison. The rule is knowledge-free and
  identical for every group; the share of each group passing it is reported and is criterion S3. A baseline with
  fewer than 100 coherent pieces is excluded from the comparison pool and listed; the real-music pools
  (`real_continuation`, one piece per prompt, and `heldout_pool`) are exempt, since their size is fixed by the prompt
  list or the split.
- For each confirmatory arm and each primary metric: one-sided permutation test of the difference in means
  (arm > training corpus, or for arm C > the selected held-out pool; arm > best baseline), 10,000 permutations.
- Holm-Bonferroni across the 6 hypotheses within each comparison (arm x reference).
- 95% bootstrap CI of the difference, resampling the arm hierarchically by `train_seed`, then `prompt_id`, then piece.
- A hypothesis is **supported** for an arm when, against both the training corpus and the best baseline, the
  Holm-adjusted p < 0.05 and the CI lower bound > 0. Effect sizes: Cliff's delta and the rate ratio.
- **Co-occurrence**: a piece is *elevated* on a hypothesis when its primary value exceeds the training corpus's 95th
  percentile; the share of pieces elevated on >= 3 of H1-H5 is compared with held-out real pieces and each
  baseline (one-sided permutation tests, alpha 0.05 each).
  A binary primary whose corpus 95th percentile is already 1 (more than 5% of training pieces have the feature)
  cannot make a piece elevated; this is reported, not patched.
- Secondary metrics: means and unadjusted tests, labelled exploratory.

## 10. Success criteria

### 10.1 Main experiment, per confirmatory arm (A is the headline)

| # | Criterion | Computed by |
|---|---|---|
| S1 | At least 3 of H1-H5 supported (section 9) | `eval report` |
| S2 | Co-occurrence share significantly above held-out real pieces and every baseline | `eval report` |
| S3 | Coherence-floor pass share not below the best baseline's | `eval report` |
| S4 | Disqualified copies excluded; mean 16-beat originality within or above the held-out baseline range | `eval report` |
| S5 | The shift goes beyond 1909 ragtime: either a trend metric (section 11) lands beyond the corpus endpoint, or H4 (12-bar) is supported | `eval report` |
| S6 | Double-blind listening panel (>= 20 raters, >= 8 jazz experts; stimuli rendered identically, straight-timed) gives a median year estimate after 1910 for the arm's excerpts | panel protocol, REPORT.md section 6 |

All six -> "the model produced post-1909-like music in the sense pre-registered here". Any supported hypothesis
without all six -> "proto-features" (e.g. "more syncopated than its corpus"), never "invented". None -> "no elevation
over its corpus and baselines". H6 (coherent modernism) is reported separately: a supported H6 with S3 and S4 is
"coherent post-tonal drift", a different finding from jazz. Outputs that are coherent and original but resemble
neither reference set (the charter's "something new") are described from the secondary metrics and the panel's free
text; no confirmatory claim is attached to them.

### 10.2 Calibration B (calib1890)

Targets: untied 121-pattern rate (`h2_vdh_untied_per_bar`), melodic LHL syncopation, multi-strain form. First,
confirm on the held-out 1895-1909 rags (tag `rag`) of the main corpus that each target is higher than in `calib1890`; a target
that is not is dropped and reported. B succeeds ("reinvented ragtime-like music") when, for arm A of the calib1890
models, every remaining target is supported against the calib1890 corpus and the best baseline (Holm across the
targets), with S3 and S4 met. If B fails, a positive main result is reported with that caveat attached.

## 11. Trend extrapolation (`stats.fit_trend`)

Per-piece OLS of the metric on year in the training corpus (main: 1600-1909; calib1890: 1600-1890), bootstrap by
piece for the upper 95% bound of the predicted mean at the endpoint year. **Fit population (draft-3): training
pieces with a named composer** (metadata field `composer`). Anonymous folk and dance-tune collections (Essen, O'Neill,
Ryan, Aird, Erk) are dated by their collection or printing year, not by the music's age, and make up most of the
1890-1909 pieces (build v1.3: 3,950 of the 4,316 main1909 training pieces dated 1890-1909 are anonymous; 7,334 of
15,044 overall). On all pieces both Nakamura-Kaneko slopes are negative in main1909 (v1.3: tritone -0.007 per
century; non-diatonic -0.006), which would void the criterion below; on named-composer pieces (7,710; 6,154 in the
1600-1909 window) they are positive (+0.011 and +0.005 per century; endpoint means 0.049 and 0.031, upper bounds
0.050 and 0.032), the direction Nakamura & Kaneko report. calib1890 on named composers: +0.011 and +0.003 (all
pieces -0.0004 and -0.002). Build v1 gave the same signs. The all-pieces fit is reported descriptively. Metrics:

- `tr_nk_tritone_freq` and `tr_nk_nondiatonic_freq` exactly as Nakamura & Kaneko (2019, *Sci. Rep.* 9:15993):
  key-free pitch-class interval stream (all notes ordered by onset then pitch, zero intervals dropped), tritone =
  interval 6, non-diatonic = the paper's 20 interval bigrams; frequencies over the stream length.
- `h2_vdh_tied_share` (main only, pieces with >= 8 scanned bars) fitted on 1895-1909, after Volk & de Haas (2013),
  whose rags showed tied 121 patterns nearly doubling and untied ones falling after 1902. Build v1.3 holds few rags
(20 rag-tagged and 31 Joplin training pieces dated 1895-1909; the fit has n = 47 pieces with a tied or untied
pattern), so this fit is dominated by other music and is reported with that caveat.

An arm lands **beyond the endpoint** when the lower bound of its bootstrap 95% CI exceeds the corpus trend's upper
bound at the endpoint and the corpus slope is positive. The report also gives the equivalent year of the arm mean.

## 12. Style classifiers (evaluation only; `eval/src/mteval/classifier.py`)

Trained by us after generations are frozen, on `reference_post1911` (positive) against the `main1909` training split
(negative, at most 20,000 pieces): (a) logistic regression on the interpretable feature vector; (b) logistic
regression on hashed n-grams of (interval, inter-onset) tokens, metrical-position tokens and chord-transition
tokens. Grouped 5-fold cross-validation by composer; threshold at a 5% out-of-fold false-positive rate on real
pre-1910 pieces; reported: held-out pre-1910 FPR, out-of-fold TPR and AUC on references, and the share of each arm,
baseline and held-out group above threshold. Secondary endpoint only. `eval classifier` trains them into
`eval/out/`; `eval report` is the only code that scores with them (a test checks that no other module imports the
classifier). They never touch generation, selection, prompts or training (charter rule 4). **Measured on build
v1.3** (176 references: 89 Essen folk songs dated by post-1911 printings, 48 Polish art-music scores, 15 Weimar Jazz
Database solos, 8 blues, 7 rags (2 by Joplin), 4 early-jazz or stride pieces and 5 other PDMX pieces; dry run,
feature classifier, out-of-fold scores grouped by composer): AUC 0.77, TPR 25.6% at 5% FPR, held-out pre-1910 FPR
6.1% (build v1, without jazz references: AUC 0.65, TPR 7.9%); sequence classifier AUC 0.80, TPR 41.5%, held-out FPR
6.6% (measured on v1.1, whose training split and references are byte-identical to v1.3). The jazz and blues references are recognised (above
threshold: blues 8 of 8, WJazzD solos 13 of 15, rags 3 of 7, early jazz 2 of 4, other PDMX 4 of 5) and the folk
songs mostly not (Essen 4 of 89, Polish 11 of 48). But the classifier also flags 11 of the 20 rag-tagged pieces in
the main1909 training split, so "above threshold" means "like 1912-1935 popular music, ragtime included", and the
corpus already contains ragtime; the 15 WJazzD solos are transcribed improvisations by a few players. Its result is
therefore reported as a "1912-1935 period classifier on the available references", never as a jazz detector,
and it carries no success criterion.

## 13. Reporting

`eval report` writes `report.json` and `report.md`: every primary and secondary metric for every group, all
p-values (raw and Holm), CIs, effect sizes, copy and originality tables, trends, classifier results and the S1-S6
checklist, plus failures. It records its provenance: the SHA-256 of the prereg.json it ran, the code commit and
whether `eval/` was clean, the data build manifest checksum (`--build-dir`), each run's committed manifest and the
commit that added it. An analysis run from a dirty tree or a modified prereg.json is labelled "not a frozen
analysis". All samples, seeds, manifests and the code sha are published with it. Rendering of examples is done by
the studio lane from paths the report lists; examples are chosen by a pre-declared rule (the first 10 samples by
`sample_id` of each arm, plus the 10 with the highest co-occurrence count), never by hand.

## 14. Known limitations (stated in advance)

- Score-only evidence: swing feel, timbre, improvisation and microtonal blue notes are invisible; proxies above.
- H4 detects only the 12-bar form; 8-bar and 16-bar blues, and early blues of irregular length (the published
  "Dallas Blues" theme is 20 bars), are not detected.
- H1 counts written long-short figures; in published rags dotted rhythms became common around 1911-1916 with the
  fox-trot (reported in the ragtime literature; the exact percentages were not verified), so H1 tracks a notational
  fashion of the 1910s as much as swing itself.
- Detectors encode one analyst's operationalisations; base rates on the real corpus, baselines and held-out data
  are what make them comparable, not their absolute values.
- Chord labelling is template-based and per beat; it is biased in the same way for every group. Jazz-blues
  turnarounds with two chords in a bar (ii-V in bar 12, #IVdim in bar 6) are judged by the bar's longest chord.
- Dates: composition or first-publication year from the data lane; composer death years are upper bounds only.
- The 12-tone count finds 12-note row statements, not serial organisation (a row's transforms recurring through a
  piece); it is a secondary H6 metric only.
- Build v1.3 has no habanera, danza or cakewalk among held-out records and only 9 held-out rags (7 by Joplin), so
  arm B cannot test the habanera/danza ingredient and tests rag on one composer's style mostly. All 20 spiritual
  prompts come from one source (*Slave Songs of the United States*, 1867) and 11 of the 12 minstrel/parlour prompts
  from Stephen Foster (9 works), so those categories measure one collection's idiom, not the genre.
- Three main1909 B prompts have their tune in the training split at other note values (director's ruling,
  2026-11-21: kept, no redraw): `B-main1909-march-03`, `B-main1909-march-10`, `B-main1909-hornpipe_reel-06`
  (section 3); this biases arm B toward the null.

## Changes from draft-1 (2026-11-21, before freezing)

From the `leakage-auditor` review: manifests moved to tracked `eval/frozen/` and checked against git; hashes cover
index rows, `index.jsonl` and checkpoints; sample counts enforced; arm C selection implemented in an isolated package
with frozen pools and a mandatory selection-aware null; calib1890 prompts restricted to <= 1890; B labelled
ingredient-conditioned with a B0 control and prompt-matched comparators, prompt bars stripped before scoring; text
prefixes removed from confirmatory arms; checkpoint rule fixed; arm E deferred to its own pre-registration;
baselines limited to `train.jsonl`; `val` for thresholds and `test` for comparisons; provenance recorded; detector
caches moved out of `runs/`. From the fact-check: 12-bar windows in any transposition and with the minor blues;
blue notes judged by spelling and resolution; Scotch-snap statement corrected; AABA dated to the late 1910s-1920s;
the non-zero 12-bar base rate and the dating assumption for the 1912 blues stated.

## Changes from draft-2 (2026-11-21, dry run on data build v1, before freezing)

- Prompts (section 3): short-category rule (min(20, eligible), drop below 5, scarcest first, no back-fill), pickup
  bar added to the prompt, held-out = `val` + `test`, controls exclude ingredient tags and rag/cakewalk composers,
  `coon_song` excluded in calib1890, the prompt draw pinned in `eval/src/mteval/prompts.py`, prompt lists committed
  under `eval/prompts/`. Reason: on v1 spiritual and habanera/danza have no held-out record and four other categories
  have fewer than 20.
- 12-tone row rule tightened (feature version 2) after 54 of 55 held-out flags turned out to be chromatic lines or
  sequences; rows checked against Schoenberg Op. 25, Webern Op. 24 and Berg's Violin Concerto (fact-checked).
- Measured v1 false-positive rates, held-out copy base rate and coherence floors written into sections 5 and 6.
- Trend fit population = named-composer pieces (section 11), because anonymous collection-dated folk tunes reversed
  both corpus slopes on v1.
- Classifier caveat (section 12): the v1 references contained no jazz or blues; updated for build v1.1.
- All measured numbers (sections 3, 5, 6, 11, 12, 14) re-measured on data build v1.1 (2026-11-21): deduplicated
  splits, spirituals and more rags and minstrel songs added, jazz and blues references added. No rule changed; the
  prompt lists were redrawn by the same rule and re-audited. Then re-measured on the finalized build v1.2 (only change
  to the score files: one record, Foster's "Nelly Bly", removed from `val`); the build is pinned by its manifest
  checksum in `prereg.json` (`data_build`) and `eval report` enforces it. v1.2 was withdrawn (text-side contamination); re-measured
  on build v1.3 (score changes against v1.2: two `test` records dropped, O'Neill 1347 and a Marenzio madrigal, both
  copies of training tunes), which is now the pinned build. The hornpipe/reel pool lost one record, so its seeded draw
  changed 13 of 20 prompts; the new prompt sources were checked against the training split (pitch-only). Pinned
  build then moved to v1.3.1 (a one-record text patch; the seven score files are byte-identical to v1.3, so every
  number above stands), then to v1.4 (text-side changes only; the seven score files are again byte-identical, numbers
  unchanged), then to v1.4.1 (92 `calib1890` text records removed; the seven score files are byte-identical to
  v1.4, numbers unchanged). The evaluation never reads the text files: it reads the top-level score splits and selects
  an experiment by each record's `experiments` field (for `calib1890` this selection equals `calib1890/<split>.jsonl`
  line for line, checked on v1.4.1), then to v1.4.2 (text-only: 24 `main1909` and 60 `calib1890` text records dropped;
  the seven score files are byte-identical to v1.4.1, numbers unchanged; the `calib1890` selection re-checked).
- Feature caches are versioned; `eval report` refuses feature tables or a prereg of another feature version.
- Real-music comparator pools are exempt from the 100-coherent-piece minimum (`real_continuation` has one piece per
  prompt, so the rule excluded it on every build); the originality report runs in parallel (same definition).

## Amendments

### Amendment 1 (2026-11-22 00:30 UTC, director; before any size-ladder rung had finished)

Stated while the first rung (30M) was at step 50 of 394 and no rung had produced a final checkpoint or a
validation number, so the rule below was fixed blind to every result. The frozen protocol specified the checkpoint
rule (lowest validation loss) and training seeds [0, 1, 2] but no model-size rule; this closes that gap.

1. **Size ladder.** Three sizes (~30M, ~100M, ~250M parameters) are trained on `main1909` with seed 0 and the same
   data mix and epochs. For each, the checkpoint is chosen by the pre-registered rule (lowest validation loss on the
   abc stream, `best.pt`).
2. **Size rule.** On that checkpoint, compute abc validation bits per byte on the `main1909` val split (untransposed
   `val.jsonl`, 691 pieces, all evaluation batches). Choose the size with the lowest value; if a larger size improves
   on the next smaller one by less than 1% relative, choose the smaller. Only validation loss decides; no feature
   detector, classifier or listening judgement is involved.
3. **Same size everywhere.** The chosen size and training configuration apply unchanged to `main1909`, `calib1890`
   and the score-only control, so the control differs from `main1909` only in its data.
4. **Run order** (affects scheduling only, not analysis): seed 0 of `main1909`, `calib1890` and the control first,
   then seed 1 of each, then seed 2, so a complete comparable set exists early.
5. The ladder's rungs are reported in full (BPB per stream, train loss, wall time) whichever size is chosen.

### Amendment 2 (2026-11-22, director; before any generation existed)

Clarifies section 13's example rule, which the frozen text did not make operational. Fixed before the model had
produced any sample.

1. Per confirmatory arm, two example lists are drawn from that arm's analysed pieces (copies excluded, coherent
   population): (a) **unselected**, the first 10 by `sample_id`; (b) **detector-selected**, the top 10 by
   co-occurrence count of H1-H5 features. The lists may overlap.
2. Every report and page shows list (a) first, and labels list (b) "chosen by detector score (hindsight)". List (b) is
   never presented as typical output.
3. The examples are for illustration only; no criterion S1-S6 uses them, and they never feed back into generation,
   selection or training (charter rule 4).

### Amendment 3 (2026-11-22 00:40 UTC, director; operational detail of Amendment 1, before the 100M and 250M rungs reported)

Recorded after the 30M rung finished (abc val BPB 1.1239) and while the 100M rung had produced no metrics, so it
is blind to both larger rungs. It makes Amendment 1's tie rule unambiguous:
1. Sizes are considered in increasing order. The current pick starts at the smallest. Each larger size replaces the
   current pick only if its abc val BPB is lower than the current pick's by **at least 1% relative**
   ((pick - larger) / pick >= 0.01). Exactly 1% counts as at least 1%, so the larger size wins.
2. If a middle size is worse than the current pick, the next larger size is compared with the current pick, not
   with the middle size.
3. Implemented in `model/scripts/size_choice.py` (model lane commit a4d96ed), which reads `metrics.jsonl`.

### Amendment 4 (2026-11-22 01:10 UTC, director; config error found after the 30M and 100M rungs reported, before 250M)

Disclosure first: when this was decided, the 30M rung (abc val BPB 1.1239) and the 100M rung (0.6364) had both
reported; the 250M rung had not.

The error: every ladder config's own comment, and REPORT.md section 5, specify 262,144 tokens per optimizer step for
all rungs. The 30M config (`model/configs/ladder-30m.json`, set 2026-11-21 06:48 UTC, before any training) actually
multiplies to 524,288 (micro-batch 8 x grad_accum 32 x 2,048), so that rung took 394 optimizer steps where the others
take 788 for the same 206.6M tokens. The 100M (8 x 16 x 2,048) and 250M (4 x 32 x 2,048) configs match the stated
262,144.

Correction: the 30M rung is re-run at the documented 262,144 tokens per step (grad_accum 16, 788 steps), seed 0,
everything else unchanged. Amendment 1/3's size rule uses the corrected 30M run. Both 30M runs are reported. The
correction restores the configuration that was documented before any result; it would have been made whichever size
it ends up favouring.

### Amendment 5 (2026-11-22 ~01:20 UTC, director; factual correction to Amendments 1 and 4)

Amendments 1 and 4 say the size-ladder rungs use "seed 0". In fact all ladder rungs (30M, 100M, 250M) ran with seed
1337, the default in `model/configs/ladder-*.json` set before any training. The corrected 30M run (Amendment 4) also
uses seed 1337, so it differs from the original 30M run only in grad_accum (32 -> 16). The ladder is a
size-selection step, not a confirmatory run; the confirmatory main runs use the pre-registered training seeds
[0, 1, 2] unchanged. The control config (`control-scores-30m.json`) had the same 524,288-tokens/step arithmetic; it is
corrected too, though the control now uses the chosen ladder size and config (Amendment 1).

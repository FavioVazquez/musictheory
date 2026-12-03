# Experiment C: a positive-control calibration with cutoff 1750 (design note)

Lane `expc` (session `local_...` started by the director `local_19a03ce2-4956-48a7-83f5-49fceaddf3db`), 2026-11-24.
Status: **design note, written before any target piece was scored.** Sections 3 and 5 fix the data split and the
target validation rule before validation runs; the draft pre-registration (`PREREGISTRATION.md`) follows from this
note plus the validation result. Charter: [docs/INTENT.md](../docs/INTENT.md). Phase one: `docs/PREREGISTRATION.md`
("P1 section n"). v2: `docs/v2/PREREGISTRATION.md` ("v2 section n"). Neither is edited or superseded.

## 1. Why this experiment

Phase one found only proto-features, and v2 may end in a null too. A null on jazz can mean two different things:

- (a) the setup can reach later styles in principle, and jazz in particular was not reached; or
- (b) the setup cannot move beyond its corpus at all, so a jazz null says nothing about jazz.

Calibration B (cutoff 1890, can it reinvent ragtime?) cannot separate these well. Its held-out target is 9 rags,
mostly by one composer, and ragtime grew out of material that is itself thin in the corpus.

**Experiment C asks the same question on a transition that is abundantly notated:** Baroque to galant/Classical.
A model is trained from scratch only on music available by 1750-12-31. We ask whether its generations move toward
the style of 1760-1800, measured on held-out real pieces composed then (Mozart, Haydn, early Beethoven and their
contemporaries). The style's markers are well documented and can be counted in notation, as listed in section 4.
The model never sees any of them.

The two cases are parallel. Jazz grew from ingredients in the 1909 corpus (ragtime, marches, spirituals). The galant
style grew from ingredients in the 1750 corpus: Heartz (2003) dates it from 1720s Neapolitan opera and names Vinci,
Pergolesi and Hasse as progenitors; Pergolesi is in `c_train`, and Scarlatti is in the buffer. So "move toward 1760-1800" means extrapolating from ingredients, the same ability the jazz
question needs.

## 2. How the result is read (fixed now)

| Experiment C | Jazz result (v2) | Reading |
|---|---|---|
| positive (full or proto) | null | The setup can move toward a later style when the target is measurable; the jazz null is informative about jazz (or about how far jazz is from its ingredients) |
| null | null | The setup does not extrapolate even toward a well-measured later style; the jazz null is uninformative about jazz |
| positive | positive | Consistent; C adds that the setup can do this more than once |
| null | positive | The jazz positive needs extra scrutiny (detector artefacts, leakage), since the easier transition failed |

C is a **calibration**, not a second test of the charter's question. It is reported next to the jazz results and never
changes their verdict wording. Failure is a valid result here too.

## 3. Data split (registered before validation; code `src/expc/split.py`)

**Source.** Data build v1.4.2, read-only (manifest SHA-256 `e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21`,
checked by the script with every input file). These are the 16,560 records of the main1909 `train`/`val`/`test`
splits. Data v2 is not used: it is not frozen until ~11-29, after C's GPU window. That choice is disclosed in section
10.

**Rules.**
- **Availability year** A = max(`year`, `first_pub_year`) (the availability rule). `year` is the build's date: a
  composition date (`!!!ODT`), a publication date (`!!!PDT`), a collection's printing year, or the composer's death as
  an upper bound. `first_pub_year` is used whenever it is recorded. The build already excluded undated items.
- **C pool:** A <= 1750. Each record keeps its v1.4.2 split, so `c_train` / `c_val` / `c_test` inherit the build's
  dedup grouping.
- **Buffer:** 1751 <= A <= 1759, in neither set. That puts Scarlatti's sonatas (dated by his death, 1757), Graun and
  Handel (1759) in the buffer.
- **Targets** (held-out, never trained on): pieces by a **named composer** with a **composition interval inside
  1760-1800**:
  - `year` in [1760, 1800];
  - lower bound L >= 1760, where L = `year` for a recorded composition date (`!!!ODT`), else `composer_birth` + 15;
  - a birth year counts only from a real lifespan: death known, at least 25 years later, not a half-century
    placeholder (1700-1799, 1750-1799, which occur in the Polish archive records), and birth + 15 <= `year`;
  - anonymous, folk and collection-dated records are never targets.
- **Duplicate guard.** A target with the same `dedup_hash` as a C-pool record is dropped. In validation (section 5),
  a target sharing a copied span of >= 4 bars with `c_train` (P1 section 6 copy check) is also dropped. The build's
  `cluster` field is not used: it is a chained near-duplicate component, and one component of 2,180 records links,
  for example, Beethoven's Op. 18 and Corelli's Op. 6.

**Result** (`results/split/SPLIT.md`, `split_summary.json`; id lists `results/split/ids_*.txt` with SHA-256):

| set | records | notes |
|---|---:|---:|
| `c_train` | 3,147 | 2,399,994 |
| `c_val` | 83 | 79,981 |
| `c_test` | 141 | 97,072 |
| target (1760-1800) | 212 | 535,242 |
| buffer (1751-1759) | 101 | 150,527 |

Numbers after the leakage audit's fixes B1 and B2 (2026-11-24): Erk's *Liederschatz* is excluded from every set,
and a pool record dated only by composer death needs a usable lifespan. Before the fixes, at 8592757, the counts were
3,203 / 84 / 145 / 233 / 101.

- **`c_train`** is 21% of phase one's main1909 score notes (11.67M) and about 2.9M ABC tokens per key variant.
  - By era: 1,624 records from before 1600, 678 from 1600-1699, 845 from 1700-1750 (404 of those dated 1750 by
    Bach's death).
  - Largest by notes: J. S. Bach (203k), Corelli (144k), Förster (122k), anonymous/folk (121k), Marenzio (107k),
    Willaert (102k), then Renaissance polyphony, Polish church music, Vivaldi (37k) and Pergolesi.
- **Targets:**
  - by composer: Mozart 107, Haydn 38, J. D. Holland 37, Beethoven 18 (Op. 2-18, up to 1800), Saint-Georges 6, and
    6 pieces by 5 others;
  - by decade: 1760s 4, 1770s 72, 1780s 40, 1790s 91, 1800 5.
- **Exclusions** among the 16,560 records (`results/split/SPLIT.md`):
  - 11,982 are dated outside both sets;
  - 216 are Erk's *Liederschatz* (B1);
  - 54 are pool records dated by an unusable "death" year (B2);
  - 396 are in the target window but could predate 1760 (e.g. Haydn's works dated only by his death in 1809);
  - 199 have no usable lifespan;
  - 22 are anonymous or folk;
  - 7 have an unknown birth year.

**The availability rule at 1750: a decision for the director.** At 1750 the rule bites much harder than at 1909.
- 1,164 of the 3,147 `c_train` records are dated only by the composer's death, with no first-publication date. Bach is the main case: his chorales were first printed in 1765-1787 (Birnstiel 1765, 1769; Breitkopf 1784-1787,
  edited by C. P. E. Bach) and the complete Well-Tempered Clavier in 1801; both circulated in manuscript before 1750
  (fact-check 2026-11-24, `audits/fact-check-draft1.md`).
- Phase one admitted such records (8,928 in main1909), reading "dated" as "the build has a year". This design does
  the same, so C applies the phase-one dating practice at a new cutoff (**option P, recommended**).
- Why P is safe here. The leakage the charter guards against is later style entering training. A work composed by
  1750 and printed later carries no post-1750 style, provided its encoding has no later editorial additions. The
  canonical ABC strips chord symbols, dynamics and annotations (P1 section 2). These works also circulated in
  manuscript before 1750.
- **Option S (strict)** keeps only records dated by more than a composer's death: 1,983 `c_train` records, mostly
  pre-1650 polyphony. That would remove almost all late-Baroque music, and with it the corpus's endpoint.
- Option S is reported as a count. It is not a second training run.

## 4. Candidate targets (defined before validation; code `src/expc/targets.py`, tests `tests/`)

Each target is computed per piece from notes only, with the eval lane's canonical-ABC reader and chord labeller
(`mteval.piece`, `mteval.theory`), imported read-only at main `67f0a71`. Each is signed so that **higher = the
expected 1760-1800 direction**.

| target | definition (short; full in targets.py) | expected direction and why |
|---|---|---|
| `c_alberti` | share of bars where an accompaniment voice starts an Alberti group (4 equal sub-beat single notes, low-high-middle-high, span <= octave) | higher: the Alberti bass is the textbook galant accompaniment |
| `c_broken_chord` | share of bars with a 4-note broken-chord group in an accompaniment voice (equal sub-beat notes, leaps of 3-12 semitones, >= 3 pcs of one triad/seventh) | higher: broken-chord accompaniment replaces the walking or contrapuntal bass |
| `c_drum_bass` | share of bars with 4 equal sub-beat repeated notes or chords in an accompaniment voice | higher: the galant "drum bass" (Trommelbass); also found before 1750, so it may not separate |
| `c_harm_stasis` | share of adjacent labelled beats with an unchanged chord (1 - harmonic rhythm per beat) | higher: slower harmonic rhythm |
| `c_mel_acc_contrast` | rhythmic regularity (identical onset positions in consecutive bars) of the most regular accompaniment voice minus the melody's | higher: a regular accompaniment under a varied melody, against independent voices |
| `c_period4` | share of melodic caesura bars that fall on bar numbers divisible by 4 | higher: periodic 4+4 phrasing, against Fortspinnung |
| `c_parallel_period` | share of aligned 8-bar windows whose bars 5-6 restate bars 1-2 (Jaccard >= 0.5) | higher: the parallel period (antecedent and consequent) |
| `c_half_cadence` | share of caesura bars ending on V of the local key | higher: half cadences close antecedent phrases |
| `c_cadential64` | cadential 6/4 to V progressions per 100 labelled beats | higher: the formulaic galant cadence |

Accompaniment voices are all voices except the top staff, if they have at least 8 attacks. A one-voice piece scores
0 on the four accompaniment targets, as H6 scores an incoherent piece 0 in phase one.

The targets are knowledge-free in the charter's sense:
- the model never sees them;
- they are computed only on frozen outputs and real pieces;
- they never rank, filter, prompt or steer anything.

Arm C's novelty selection uses only the v2 descriptors (section 7), which contain none of them.

## 5. Target validation on real pieces only (rule fixed before it runs; code `src/expc/validate.py`)

**Population.**
- Real pieces only: `c_train` (the corpus) against the targets.
- Both sides must pass the coherence floors: P1 section 7, 10th percentile of `c_val` on bar validity and groove
  consistency.
- Targets with a copied span of >= 4 bars against `c_train` are removed and listed.

**Tests per candidate** (statistics seed 20261121):
- **V1:** one-sided permutation test, mean(target) > mean(`c_train`), 10,000 permutations; p < 0.05 / 9 (Bonferroni
  over the nine candidates).
- **V2:** Cliff's delta(target, `c_train`) >= 0.147 (the conventional "small" threshold), so a significant but
  negligible difference does not count.
- **V3 (composer robustness):** Cliff's delta > 0 again after removing the largest composer by record count on each
  side (Mozart from the targets; the largest named composer from `c_train`).

**Outcomes.**
- **Retained:** V1, V2 and V3 all hold. A target that fails is **dropped and reported** with its numbers; it is never
  redefined.
- **Late-layer eligible:** retained, and V1 and V2 also hold against `c_train`'s **late layer** (named-composer pieces
  with A in 1700-1750). Only these targets count for criterion S5c (section 9).
- If fewer than 2 targets are retained, Experiment C is reported as **not evaluable with these instruments**, and no
  model is trained for it.

Descriptive output, no decision attached:
- means per side and per largest composers;
- per-decade means of `c_train` (the corpus trend);
- the four sides' distributions (`c_train`, `c_val`, `c_test`, targets);
- the buffer.

## 6. Model and training (during GPU windows the director assigns; v2 has priority)

- **From scratch, score-only.**
  - The model lane's nanoGPT-lineage trainer and v2 recipe code, used read-only (`docs/provenance.md`).
  - One BPE tokenizer trained only on `c_train` (vocab 16,384, 8 transposed variants: phase one's settings).
  - No text stream: there is no pre-1751 prose corpus in our builds, and building one is out of scope.
  - C is therefore comparable to phase one's score-only control, not to the main text+score models (a limitation).
- **Size and budget** (knowledge-free; `c_val` loss only):
  - v2 section 3.3's branched-cooldown ladder at 30M and 100M, budgets {0.5, 1, 2} x R with R = 20 tokens per
    parameter;
  - score tokens scaled by 0.3, the v2 configs' `budget_ref_abc_weight`, so the score-only run sees the main mix's
    score tokens;
  - seed 1337; the 1% rule within and then across sizes; abc val BPB on untransposed `c_val`.
  - Measured throughput (model lane, 2026-11-23): 30M ~336k tok/s, 100M ~141k tok/s. The whole ladder is about 2.5
    GPU hours; three main seeds at the largest choice (100M, 2R) are about 7 hours.
- **Main runs:** the chosen recipe x training seeds {0, 1, 2}. ckpt10 and ckpt30 are kept for baselines.
- **Code** (director ruling, 2026-11-24): the model lane's code is vendored at 5e95ac4 into `experiment_c/vendor/`,
  with only the c1750 cutoff and a max(year, first_pub_year) gate added (`vendor/PROVENANCE.md`). The model lane's
  `mtmodel` is never changed, because the v2 chain imports it. The derived build is `data/build/c1750-v1/`, and its
  `manifest.json` is the data pin.
- **Never** generate from or look at any v2 model. C reads no v2 file. Its runs go to `experiment_c/runs/`
  (git-ignored).

## 7. Arms

- **A (blind, headline):** `X:1` only, temperature 1.0, no truncation, 2,000 samples per seed (6,000).
- **C (novelty selection, the v2 rule, v2 section 4.3):** per seed a 10,000 pool at temperatures {0.8, 1.0, 1.2,
  1.5} x 2,500 with min-p 0.05. The pool goes through:
  - the coherence floors (p10 of `c_val`);
  - the voice bound (p1-p99 of mtselect's seeded 20k reference sample of `c_train`);
  - the NLL floor (p90 of own-model `c_val` NLL);
  - novelty ranking (P1 section 3 descriptors against `c_train`); keep 2,000.

  These numbers are written once, from `c_train` / `c_val`, before generation. Every baseline and `c_test`
  (`heldout_sel`) goes through the identical selection. S3 for arm C uses the unselected pools.
- No B, B0 or E arms: their prompt categories and loop are jazz-specific and not needed for a calibration.

## 8. Baselines

As P1 section 8 and v2 section 9:
- n-gram orders 3/4/5 on `c_train` tokens;
- bar-shuffled and pitch-shuffled `c_train` pieces;
- uniform-random notes in valid bars;
- `ckpt10` and `ckpt30` of each main run.

Seeds 101-103, with the same counts as the arms (2,000 per seed; 10,000 per seed for arm C's null pools). The best
baseline per target is the one with the highest mean within the arm's pool, after the fewer-than-100-coherent
exclusion.

## 9. Statistics and success rule

**Statistics.** As P1 section 9:
- the analysis population is coherent (`c_val` floors), non-copy pieces (>= 4-bar span against `c_train`);
- one-sided permutation tests against `c_train` (arm C: against `heldout_sel`) and against the best baseline;
- Holm across the retained targets within arm x reference;
- 95% hierarchical bootstrap CI by `train_seed`, then piece;
- **supported** = Holm p < 0.05 and CI lower bound > 0 against both references.

**Criteria per arm (A is the headline):**
- **S1c:** every retained target supported.
- **S2c:** co-occurrence. The share of pieces elevated (above `c_train`'s 95th percentile) on >= 2 retained targets
  is above `c_train`'s share and every baseline's (one-sided permutation, alpha 0.05 each). For scale, the share
  among the real 1760-1800 targets is reported.
- **S3c:** coherence pass share not below the best baseline's (arm C: on unselected pools).
- **S4c:** disqualified copies excluded; mean 16-beat originality within or above the `c_test` range (P1 section 6).
- **S5c (beyond the corpus endpoint):** at least one late-layer-eligible target is also supported against
  `c_train`'s late layer (1700-1750 named composers), Holm across the eligible targets.

**Verdicts per arm:**
- **"moved toward the 1760-1800 style in the sense registered here":** S1c-S5c all hold;
- **"proto-Classical features":** at least one retained target supported, without all five;
- **"no movement over its corpus and baselines":** no retained target supported.

The share of the corpus-to-target gap closed, (arm - `c_train`) / (target - `c_train`) per target, is reported
descriptively with bootstrap CIs.

**Exploratory, no verdict attached:**
- S6c-auto: the frozen `music-judge` agent estimates years for arm-A excerpts against real anchors, v2 section 14,
  only if the director assigns judge budget;
- a voice-count-stratified version of every target;
- the corpus trend per target;
- the strict-dating option S sensitivity: the counts only.

## 10. Limitations (stated in advance)

- **Composer and genre confounding.**
  - The targets are dominated by Mozart (107 of 212), keyboard sonatas and string quartets.
  - `c_train` is dominated by vocal polyphony, Bach and Corelli.
  - Genre differences (keyboard versus choral) move texture targets as much as style does. V3 removes the largest
    composers. Arm-versus-corpus comparisons are within one model's genre mix, and baselines share it, but a model
    that favours small keyboard-like textures could look more "Classical" on accompaniment targets for that reason
    alone. The voice-count stratification (exploratory) shows how much.
- **Era mix of the corpus.** Half of `c_train` predates 1600. "Toward 1760-1800 relative to the corpus" can mean
  "toward the corpus's own late layer". S5c and the late-layer comparison are there for that reason.
- **Smaller corpus and no text.** The corpus is about a fifth of phase one's and score-only. A null in C could
  reflect data size rather than the method's reach; that caveat goes with any C null.
- **Dating.** The phase-one practice (option P) admits works dated only by composer death (section 3). The Polish
  archive's dates are partly floruit or placeholders. The lifespan rule removes the obvious ones from the targets but
  cannot verify the rest.
- **Detectors.** These are one analyst's operationalisations. They are validated on real pieces (section 5) but not
  checked by a music theorist. The chord labeller is the eval lane's template labeller.
- **Data v2 not used.** v2's Mutopia additions (Bach ~31% of admitted pieces) would enlarge the corpus. C stays on
  v1.4.2 for its GPU window.
- **Single build, three seeds.** Seed spread was wide in phase one; with 3 clusters the bootstrap CI is coarse.

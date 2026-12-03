# Pre-registration: Experiment C, a positive-control calibration with cutoff 1750 (DRAFT for the director to freeze)

Status: **draft-3 (2026-11-24), lane expc; freeze candidate** (draft-1 e4892df; draft-2 55fc228 fixed the leakage audit's blockers; draft-3 adds the director's rulings: option P, vendored trainer, GPU window rule, print-dated sensitivity).
- Written from `experiment_c/DESIGN.md` (committed 8592757 before any target piece was scored) and the target
  validation on real pieces (`results/validation/`).
- Not frozen. The director freezes it by copying this file and `experiment_c/prereg.json` to `docs/expc/` on `main`
  **before any Experiment C model trains** (the tokenizer and the size ladder included).
- After the freeze, every change is a dated, reasoned amendment appended at the end. An analysis not listed here is
  exploratory. Where this text and `prereg.json` disagree, `prereg.json` is what runs, and the disagreement is a bug
  to fix before the freeze.

Phase one (`docs/PREREGISTRATION.md`, "P1 section n") and v2 (`docs/v2/PREREGISTRATION.md`, "v2 section n") are not
edited, superseded or re-analysed. Experiment C reads no v2 file, data or model. Charter:
[docs/INTENT.md](../docs/INTENT.md); every no-cheating rule applies unchanged.

## 0. Ground rules

1. **Calibration only.** C tells us whether this setup can move toward *any* later, well-measured style. It is
   reported next to the jazz results (reading table: DESIGN.md section 2) and never changes their verdict wording.
2. **Failure is a valid result.** A C null is reported in the same detail as a positive result.
3. **Knowledge-free loop.** The targets of section 4 are computed only on frozen outputs and real pieces. They never
   rank, filter, prompt, steer or train anything. Arm C's selection reads only coherence, voice count, NLL and the
   novelty descriptors (section 5.2). An import guard enforces this (section 5.2).
4. **Before the freeze,** model outputs are measured by nothing. No C model exists yet.

## 1. Claim and evidence

**Claim.** The setup **reaches toward a later style** only if markers of the 1760-1800 style appear in the arm's
coherent, non-copied generations **significantly more than** in:
- its own training corpus;
- the best baseline generator.

For the strongest wording, they must also appear more than in the corpus's own latest layer (1700-1750). Mere
presence is not evidence: Alberti figures, drum basses and cadential 6/4s already occur before 1750 (section 4.2
table, column "c_train").

| Experiment | Training corpus | Question | Rule |
|---|---|---|---|
| C (calibration) | `c1750`: music available on or before 1750-12-31 | Do generations move toward the held-out 1760-1800 style? | Section 8 |

## 2. Data and split (code `experiment_c/src/expc/split.py`; output `results/split/`)

**Source.** Data build v1.4.2, read-only (manifest SHA-256 `e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21`;
the script checks it and every input file against it). These are the main1909 `train`/`val`/`test` records (16,560).

**Availability.** A = max(`year`, `first_pub_year`); `year` is the build's date (composition, publication, collection
or the composer-death upper bound). Undated items are not in the build.

**Sets:**
- **`c_train` / `c_val` / `c_test`:** A <= 1750, keeping each record's v1.4.2 split.
- **Buffer:** 1751 <= A <= 1759, in neither set.
- **Targets (`target_1760_1800`):** named composer; `year` in [1760, 1800]; composition lower bound >= 1760. The
  lower bound is the `!!!ODT` composition date, else birth + 15 from a real lifespan (death known, >= 25 years
  later, not a half-century placeholder, birth + 15 <= `year`).
  - Excluded: anonymous, folk and collection-dated records; exact duplicates of a C-pool record (`dedup_hash`); and,
    in validation, targets sharing a >= 4-bar copied span with `c_train`.

| set | records | notes | id list SHA-256 (`results/split/ids_*.txt`) |
|---|---:|---:|---|
| `c_train` | 3,147 | 2,399,994 | `fef63ba3ef559de80f9c40d58657cfb4907336a1111aad583bad819d23ac727c` |
| `c_val` | 83 | 79,981 | `cd12c37c30d7408bda66a6218819bc3547395a9db5c71151f9a06bf7c72453c8` |
| `c_test` | 141 | 97,072 | `005ef0d20eb94ea432c8f846dbcbbe5902b821682f229c14edc39a9a8a647bc3` |
| targets | 212 | 535,242 | `df8f4ee8d32139c7fa9f9420dca0dd1f126dbecf88152e73af6036ad627be16b` |
| buffer | 101 | 150,527 | `f04d9ff91bc6ab0cf62cbf52162f1463b2267336094dff5fc6e846039dea2591` |

- Counts per decade, composer and source are in `results/split/SPLIT.md`.
- **The derived build** `experiment_c/data/build/c1750-v1/` is rebuilt deterministically by `split.py --write-build`
  (byte-identical to the files validation ran on):
  - `c1750/{train,val,test}.jsonl`, the experiment's own subset directory, which the trainer requires;
  - `eval_only/target_1760_1800.jsonl`, which the trainer's corpus guard refuses as training input;
  - `manifest.json`: SHA-256 and bytes per file. **Data pin: manifest SHA-256 `5276c16acfcacf791f841675ac24bbc50ee4ab7ec26632d5bf82c0f420bf201f`** (`prereg.json` `data_build`).
    The vendored trainer refuses data whose inputs were not verified against this manifest.
- The `.jsonl` files are git-ignored; `manifest.json` is committed.

**Dating: option P (director ruling, 2026-11-24).** Records dated only by composer death are admitted when the
recorded lifespan is usable (`lifespan_ok`, as for targets; 54 pool records with floruit or impossible "death"
years are excluded, leakage audit B2). 1,164 `c_train` records are dated this way; Bach is the main case.
- **This departs from the main experiment's availability rule.** Much Baroque music was first printed after 1750:
  most of J. S. Bach, including the chorales (1765-1787) and the complete Well-Tempered Clavier (1801). Under the
  main experiment's rule (composed **and** first published by the cutoff), most of it would be out.
- **Why it is acceptable for C:**
  - C asks about style, not about what was in print;
  - a real death year <= 1750 bounds composition, so no music composed after 1750 can enter by that route. Two
    limits are stated in section 10 (leakage audit draft-3 N3): Fierszewicz's 2 records are dated by a floruit end
    that passes the span check, and posthumous editions may carry editorial changes to the notes.
  - What it gives up is the main rule's "what musicians could know" reading. Much of this music circulated in
    manuscript, but not all of it was known.
- **Option S** (only records dated by more than a composer's death: 1,983 `c_train` records, mostly before 1650) was
  not chosen: it would leave almost no Baroque music. It becomes the reference-corpus sensitivity of section 9.
- The reasons are in DESIGN.md section 3.

## 3. Training (vendored model lane code; GPU windows by the director's rule below; v2 has priority)

- **Model.** From scratch, the nanoGPT-lineage GPT of phase one and v2 (`docs/provenance.md`), score-only (`mix
  abc=1`).
- **Tokenizer.** One BPE tokenizer (vocab 16,384) trained only on `c_train`, with 8 transposed variants per piece
  (phase one's settings). It is frozen and audited by the `leakage-auditor` before the ladder.
- **Size and budget** (knowledge-free, abc val BPB on untransposed `c_val` only):
  - the v2 section 3.3 procedure at 30M and 100M;
  - one WSD stable run to 1.6R per size, with branched 20% cooldowns ending at {0.5, 1, 2} x R;
  - R = 20 tokens per parameter, times 0.3 (`budget_ref_abc_weight`), so the score-only run sees a main mix's score
    tokens;
  - seed 1337; peak LR 1e-3 (30M) / 6e-4 (100M); 262,144 tokens per step;
  - the 1% rule within each size and then 30M -> 100M;
  - within a branch, the checkpoint with the lowest abc val loss.
- **Main runs.** The chosen recipe x training seeds {0, 1, 2}; ckpt10 and ckpt30 are saved.
- **Code: the vendored trainer** (director ruling, 2026-11-24). `experiment_c/vendor/model/` is a copy of the model
  lane's `model/` at commit `5e95ac4f76add22887f99af7eed779259cb7d27d` (`vendor/PROVENANCE.md`). Trainer, sampler,
  scorer, tokenizer and `build_data.sh` are all used from there.
  - The model lane's `mtmodel` is never changed, imported or run by C. The v2 chain launches new processes that
    import it.
  - The only changes, each marked `expc vendor patch` and listed in PROVENANCE.md:
    - `CUTOFFS` + `"c1750": 1750`;
    - for c1750 the record date gate uses **max(year, first_pub_year)**, the availability rule (leakage audit M2);
      main1909 and calib1890 keep their original gate;
    - `OWN_SUBSET` + c1750 and `STRICT_SOURCE`: every c1750 input must come from `data/build/<version>/c1750/`. A
      copy anywhere else is refused by the tokenizer, prepare and training alike, instead of skipping the gates
      (leakage audit draft-3 N1);
    - the freeze gate for `prereg_dir docs/expc` refuses when no input lies under `data/build/`, and accepts only
      `main:docs/expc/`, never a lane-local copy (N2);
    - `c1750` in the tokenizer, prepare and `build_data.sh` experiment lists.
  - Tests: `experiment_c/tests/test_vendor_gate.py`. It covers the gate, the max rule, the refusal of the targets'
    `eval_only/` file and of shared build files, and every derived record passing the gate and the manifest.
  - Configs: `experiment_c/configs/c1750-{30m,100m}.json`. These are the vendored v2-30m/100m configs with `mix abc=1`
    and `prereg_dir docs/expc`.
  - **Freeze gate.** The vendored trainer refuses to train until `docs/expc/prereg.json` and
    `docs/expc/PREREGISTRATION.md` are committed on `main`. It also refuses data whose manifest that `prereg.json`
    does not pin.
  - The tokenizer and prepare steps do not run the freeze check themselves (leakage audit draft-3 N4). The rule is
    therefore procedural: no C tokenizer, prepare or training step runs before the director's freeze commit on main,
    and the lane records that commit's sha in its state file before the first step.
- **GPU windows** (director ruling, 2026-11-24).
  - **Start:** only after the v2 chain logs `CHAIN DONE` in the model worktree's `runs/v2-chain.log` (watched
    read-only; its tmux sessions are never touched), expected ~11-27.
  - **Running:** while no other job of ours uses the GPU, until the v2 data manifest pin, when the v2 pilot takes
    priority (expected ~11-29).
  - One job at a time, within the `gpu-job` budget, with resumable runs. If the v2 pilot needs the GPU first, the
    current C run stops at a checkpoint and resumes later. A resumed run reaches the same weights as an uninterrupted
    one within 1e-6 (model lane test `test_resume_matches_uninterrupted`, on toy data). Checkpoints are written every
    10 minutes, so a pause loses at most that much work.
- **Isolation.** No C run reads, loads, samples or compares any v2 file or model. Outputs go to `experiment_c/runs/`
  (git-ignored).

## 4. Targets (code `experiment_c/src/expc/targets.py`, feature version 1)

### 4.1 Definitions

Defined in DESIGN.md section 4, with tests in `experiment_c/tests/`. Each target is signed so that higher = the
expected 1760-1800 direction. Pieces are parsed by the eval lane's canonical-ABC reader (`mteval.piece.parse_abc`)
and chord labeller (`mteval.theory.Analysis`) at main 67f0a71, imported read-only.

### 4.2 Validation on real pieces (done before this draft; `results/validation/VALIDATION.md`)

**Rule** (DESIGN.md section 5, committed in 8592757 before it ran):
- `c_train` against the targets, both restricted to pieces passing the P1 coherence floors of `c_val`; 3 targets
  removed as >= 4-bar copies of `c_train`;
- run on the split corrected after the leakage audit (B1, B2). The first run, on the uncorrected split, gave the same
  retained and late-eligible sets (commit e4892df);
- V1: one-sided permutation, p < 0.05/9;
- V2: Cliff's delta >= 0.147;
- V3: delta > 0 without the largest composer on each side (Mozart; Bach);
- late-layer eligible: V1 and V2 also against `c_train`'s 1700-1750 named composers (n = 674).

| target | 1760-1800 mean | `c_train` mean | late-layer mean | delta | delta w/o Mozart & Bach | delta vs late layer | result |
|---|---:|---:|---:|---:|---:|---:|---|
| `c_alberti` | 0.081 | 0.011 | 0.029 | 0.514 | 0.420 | 0.370 | retained, late-eligible |
| `c_broken_chord` | 0.139 | 0.030 | 0.091 | 0.648 | 0.572 | 0.350 | retained, late-eligible |
| `c_drum_bass` | 0.097 | 0.015 | 0.024 | 0.461 | 0.496 | 0.486 | retained, late-eligible |
| `c_harm_stasis` | 0.210 | 0.143 | 0.149 | 0.419 | 0.473 | 0.388 | retained, late-eligible |
| `c_mel_acc_contrast` | 0.257 | 0.070 | 0.085 | 0.588 | 0.575 | 0.460 | retained, late-eligible |
| `c_period4` | 0.226 | 0.215 | 0.186 | 0.048 | 0.068 | 0.163 | **dropped** (V1 p = 0.21, V2) |
| `c_parallel_period` | 0.145 | 0.074 | 0.083 | 0.402 | 0.416 | 0.414 | retained, late-eligible |
| `c_half_cadence` | 0.167 | 0.087 | 0.130 | 0.401 | 0.383 | 0.245 | retained, not late-eligible (p late = 0.014) |
| `c_cadential64` | 1.623 | 0.206 | 0.506 | 0.739 | 0.729 | 0.574 | retained, late-eligible |

All retained targets have V1 p = 1e-4, the permutation minimum.
- **Retained family (8):** `c_alberti`, `c_broken_chord`, `c_drum_bass`, `c_harm_stasis`, `c_mel_acc_contrast`,
  `c_parallel_period`, `c_half_cadence`, `c_cadential64`.
- **Late-layer eligible (7):** all retained targets except `c_half_cadence`.
- `c_period4` is dropped. Its caesura detector does not separate the styles; it is not redefined.

### 4.3 Coherence floor: a change made after validation on real pieces (disclosed)

**What validation showed.** P1 section 7's floor has two parts, bar validity and groove consistency, each at p10 of
`c_val`. Of the real 1760-1800 targets:
- the groove-consistency floor (0.9264) removes **33.5%** (71 of 212; 41% of the Mozart sonatas, 57% of the Polish
  archive pieces);
- the bar-validity floor (0.6088) removes **0%**.

For comparison, the groove floor removes 6.5% of `c_train` and 5.7% of `c_test`. Groove consistency rewards
rhythmic sameness from bar to bar, so it is style-dependent here: it would exclude a coherent Classical-like
generation more often than a Baroque-like one, biasing this positive control toward a null.

**Rule for the analysis: two populations, both reported, and the verdict needs both.**
- **Population N (new):** pieces passing the **bar-validity floor** (p10 of `c_val`) **and the degeneracy guard**
  (section 4.4), not disqualified as copies.
- **Population R (registered before validation, DESIGN.md at 8592757):** P1's two-part floor (bar validity and groove
  consistency, p10 of `c_val`), not disqualified as copies.
- Every arm, target and criterion is computed under both.
- **Verdict rule (leakage audit M1).** A verdict wording holds only if it holds under **both** populations. Where
  they differ, the report gives each and the headline uses the weaker. So the floor change, which favours a positive
  result, can never by itself raise the verdict above what the registered population gives; it can only show how
  much the groove floor costs.

**Disclosure.** Two choices were made after seeing their effect on the real targets, both in the direction that
favours a positive result:
- dropping the groove floor from population N;
- setting the degeneracy guard at the corpus extremes instead of p99/p1 (section 4.4).

The section 4.5 re-check was also done after seeing them. All of this was done before any model existed, and the
report labels it.

### 4.4 Degeneracy guard (new; computed from `c_train` only, but its form was chosen after seeing its effect on the targets; code `src/expc/coherence.py`, numbers `src/expc/guard_numbers.py`)

Five of the eight targets reward regularity or repetition (`c_drum_bass`, `c_harm_stasis`, `c_parallel_period`, and
in part `c_broken_chord` and `c_alberti`). A degenerate model that loops identical bars could therefore score
"Classical" on them. Without the groove floor, a guard is needed.

**Rule.** A piece is **degenerate** when it is more looped than **any** real `c_train` piece:
- its longest run of identical consecutive bars (all voices; attacks with exact offsets, durations and pitches)
  exceeds **3**, the `c_train` maximum; or
- its share of distinct bars is below **0.3712**, the `c_train` minimum.

**Why the corpus extremes.**
- A first version used `c_train`'s 99th and 1st percentiles (run > 2, distinct < 0.647). On real pieces (draft-1 split) that removed
  **9.4% of the targets against 6.0% of `c_train`**: 13 targets for the run test, 2 `c_train` pieces. Classical
  pieces repeat bars legitimately, so that version was style-dependent like the groove floor.
- At the extremes, the guard removes 0 `c_train` pieces beyond bar validity, 0 of `c_test` and **4 of 212 targets
  (1.9%)**: pieces with 4 identical consecutive bars.
- The numbers are computed from `c_train` only (`results/guard/guard_numbers.json`) and frozen in `prereg.json`.

**Population N totals** (bar-validity floor 0.6088 plus guard) remove 4.9% of `c_train`, 4.3% of `c_test` and 1.9% of
the targets. The guard applies identically to every group. Repetition is also covered by the best-baseline rule:
`ckpt10` and the n-gram baselines repeat more than a trained model.

### 4.5 Validation re-checked under the analysis population (descriptive)

`src/expc/validate_population.py`, `results/validation/population_check.json`. The population here is the 4.3/4.4
population instead of P1's floor: 2,994 `c_train` pieces, 205 targets, late layer 826.
- The same 8 targets pass V1 and V2. Cliff's delta: `c_alberti` 0.476, `c_broken_chord` 0.651, `c_drum_bass` 0.446,
  `c_harm_stasis` 0.344, `c_mel_acc_contrast` 0.602, `c_parallel_period` 0.317, `c_half_cadence` 0.358,
  `c_cadential64` 0.697.
- `c_period4` fails again (0.023).
- The registered validation (4.2) decides; this re-check only shows that the floor change does not alter which
  targets separate.

**Rates, not presence.** Every pre-1750 marker targeted here already occurs before 1750:
- Alberti figures (Alberti himself died 1740 or 1746);
- cadential 6/4s, whose use rose notably with Domenico Scarlatti (Meyer, via Fankhauser 2024);
- galant traits from 1720s Neapolitan opera (Heartz 2003).

So every test is an elevation of a rate over the corpus and the best baseline, and S5c additionally over the
corpus's 1700-1750 layer.

## 5. Generation arms (frozen outputs only)

Common to both arms:
- 3 training seeds (0, 1, 2);
- the best checkpoint by `c_val` loss;
- **2,000 samples per arm per seed (6,000)**, maximum 2,048 tokens, every row with `sample_id, checkpoint, arm,
  prompt_id, temperature, seed, train_seed`;
- sampling seeds offset by train_seed x 1e6, as phase one;
- samples without a final barline are kept and score as incoherent if they fail the floor;
- `eval freeze` manifests are committed under `experiment_c/frozen/` before any scoring. Analysis refuses untracked
  or changed runs (P1 section 3).

### 5.1 Arm A (blind; the headline)
- Prompt: the header `X:1` only.
- Temperature 1.0, no top-k/top-p/min-p, no selection.

### 5.2 Arm C (novelty selection; the v2 section 4.3 rule with the registered floor)

The selection must be blind to post-cutoff knowledge (charter rule 5). Population N's thresholds were chosen after
seeing their effect on the 1760-1800 targets (leakage audit B3), so arm C's **primary** selection uses only the
registered rule: P1's two-part floor of `c_val`, as fixed in DESIGN.md at 8592757.

Per seed:
1. Generate a 10,000 pool: temperatures {0.8, 1.0, 1.2, 1.5} x 2,500, min-p 0.05.
2. Freeze the pool.
3. Keep samples passing P1's two-part coherence floor (bar validity >= p10 and groove consistency >= p10 of
   `c_val`).
4. Keep samples whose sounding-voice count lies within p1-p99 of mtselect's seeded (20261121) reference sample of
   `c_train` (at most 20,000 pieces).
5. NLL floor: drop samples whose own-model NLL per token exceeds p90 of the same model's NLL on `c_val`.
6. Keep the 2,000 most novel (P1 section 3 descriptors and distance against the reference sample; ties by
   `sample_id`). If fewer pass, keep all.
7. Freeze the kept run.

**Arm C-N (exploratory).** A second selection of the same frozen pools, with step 3 replaced by population N
(section 4.3/4.4). It goes through its own selection-aware null and is reported next to arm C. No verdict attaches to
it.

**Selection code** (`experiment_c/src/expc/select_c.py`, written and audited before generation).
- It may import only `expc.coherence` (floors and guard), `mtselect.select` (descriptors, novelty, reference set),
  numpy/pandas and the NLL files.
- A test checks the **full transitive import set** (leakage audit M4). It refuses `expc.targets`, `expc.validate*`,
  `expc.guard_numbers`, `mteval.features`, `mteval.theory`, `mteval.stats`, `mteval.report`, `mteval.classifier` and
  `mteval.copying`.
- It never reads any path under `experiment_c/results/` (leakage audit M5). `results/validation/features_real.csv.gz`
  holds per-piece target scores of every training record; only validation code and the final report may read it.
  The `select_c` test refuses any `results/` path.

**Selection-aware null.** Every baseline's 10,000 pool per seed and `c_test` (`heldout_sel`, keep fraction 20%) go
through steps 1-7 with the same model's NLLs. Arm C is compared only with these selected pools. Arm C's S3 compares
the unselected pools.

## 6. Baselines (P1 section 8, on `c_train`)

- n-gram orders 3, 4 and 5 over canonical-ABC tokens;
- bar-shuffled and pitch-shuffled `c_train` pieces;
- uniform-random notes in valid bars;
- `ckpt10` and `ckpt30` of each main run.

Seeds 101, 102 and 103 (one per training seed); 2,000 per seed, plus 10,000-pools for arm C's null. The code is the
eval lane's `mteval.baselines`, read-only, pointed at `data/build/c1750-v1/c1750/train.jsonl`.
- **Best baseline:** per target, the baseline with the highest mean within the arm's pool, after excluding pools with
  fewer than 100 analysed pieces. The pool is the unconditional baselines for arm A and the selected null pools for
  arm C. The arm's own reference is never its baseline.

## 7. Copying and originality (P1 section 6)

- Copy index: `c_train`. A sample with a copied span of >= 4 bars is disqualified.
- Held-out base rates: `c_test` 3.5% and targets 1.4% share a >= 4-bar span with `c_train` (validation).
- Originality: 16-beat windows, 200 pieces per group against 200 `c_test` pieces, as P1. `c_test` has only 141
  records, so all of its analysed pieces are used; the arm and baseline groups use 200, chosen with the statistics
  seed.

## 8. Statistics and success rule

**Statistics** (P1 section 9, on the population of section 4.3):
- statistics seed 20261121;
- one-sided permutation tests (10,000 permutations) of the difference in means, arm > `c_train` (arm C: > `heldout_sel`)
  and arm > best baseline;
- **Holm across the 8 retained targets** within each arm x reference;
- 95% bootstrap CI of the difference, resampled hierarchically by `train_seed` (3 clusters), then piece, 2,000
  replicates;
- **supported** = Holm-adjusted p < 0.05 and CI lower bound > 0, against both references;
- effect sizes: Cliff's delta and the share of the gap closed, (arm - `c_train`) / (target mean - `c_train`).

**Criteria per arm** (arm A is the headline; arm C is reported separately):

| # | Criterion |
|---|---|
| S1c | Every retained target supported |
| S2c | Co-occurrence: a piece is elevated on a target when it exceeds `c_train`'s 95th percentile (a target whose 95th percentile is 0 counts any non-zero value). The share elevated on >= 2 of the 8 targets is above `c_train`'s and every baseline's (one-sided permutation, alpha 0.05 each). The real targets' share is reported for scale |
| S3c | Population pass share (section 4.3/4.4) not below the best baseline's (arm C: unselected pools) |
| S4c | Copies excluded; mean 16-beat originality not below the lower end of the `c_test` 95% CI |
| S5c | Beyond the corpus endpoint: at least one late-layer-eligible target is supported against `c_train`'s late layer (1700-1750 named composers), Holm across the 7 eligible targets |

**Verdicts per arm** (the wording is fixed):
- **all five** -> "moved toward the 1760-1800 style in the sense pre-registered here";
- **at least one retained target supported, without all five** -> "proto-Classical features" (naming the supported
  targets);
- **none supported** -> "no movement over its corpus and baselines".

## 9. Exploratory (no verdict attaches)

- Every target under P1's two-part floor (section 4.3).
- Targets stratified by sounding-voice count (1, 2, 3-4, 5+), to separate texture choice from style.
- Corpus trend per target (per-piece OLS on availability year, named composers, 1550-1750) and the arm mean's
  equivalent year.
- `c_period4` reported descriptively.
- S6c-auto: the frozen `music-judge` agent (v2 section 14) on 150 arm-A excerpts plus real anchors from `c_test` and
  the targets, only if the director assigns budget. It is evaluation only and runs after freezing.
- **Print-dated reference corpus** (director ruling (2); exploratory). Every arm-versus-corpus test of section 8 is
  repeated with the reference corpus restricted to `c_train` records dated by more than a composer's death: a
  recorded first-publication year, a `!!!PDT` source date, a printed collection, or an `!!!ODT`. That is option S's
  1,983 records. The model is the same; only the reference changes. The late-layer test is repeated on its print-dated
  part.

## 10. Known limitations (stated in advance)

- **Composer and genre mix.**
  - Targets: Mozart 107 of 212; mostly keyboard sonatas and string quartets.
  - `c_train`: mostly vocal polyphony, Bach and Corelli.
  - Texture targets reflect genre as well as era. V3 and the late-layer comparison address part of this; the
    voice-count stratification shows the rest.
- **The corpus is half pre-1600.** S5c (late layer) separates "toward Classical" from "toward the corpus's own late
  Baroque".
- **Small, score-only corpus.** About 21% of phase one's score notes and no text. A C null may reflect data size; the
  report says so.
- **Dating (option P).** Works dated only by composer death are admitted when the lifespan is usable. The Polish
  archive's dates are partly floruit or placeholders. The lifespan rule removes the obvious cases from both sides.
  Pool records dated by a Polish `!!!PDT` (a manuscript or publication year <= 1750) stay even when the composer's
  recorded dates look like a floruit. A PDT dates the source itself, so it bounds composition (leakage audit
  draft-2).
  - Those records number 58 dated 1700 or later; 43 are in `c_train` (67,032 notes, 2.8% of `c_train` notes),
    Lechleitner the largest (24 records).
  - Their PDTs were not checked against RISM. The leftover risk is a wrong PDT.
  - The lifespan check sees only span length: a floruit of >= 25 years passes. One such composer remains:
    Fierszewicz, `<1702->1734`, 2 `c_train` records, 306 notes. They are kept and disclosed, not chosen by target
    scores (audit draft-2 N1).
- **Erk's *Deutscher Liederschatz* is excluded from every set.** Its notes are 1859-1872 piano settings dated by
  their melodies (leakage audit B1). The 1760-1800 Lieder therefore leave the target set.
- **One analyst's detectors, validated only on real data.** The chord labeller is the eval lane's template labeller.
  `c_period4` failed, and its caesura detector is the basis of `c_half_cadence`, so `c_half_cadence` is the least
  reliable of the retained targets.
- **The floor was changed after validation** (section 4.3), before any model existed.
- **Three seeds**, so the bootstrap's outer level has 3 clusters.
- **Data v2 is not used.**
- **Posthumous editions.** Many admitted works (option P) reach us through editions made after 1750, often in the
  19th century. These may carry later editorial marks. Canonical ABC drops most of them: chord symbols, dynamics,
  articulation, annotations, lyrics and titles, and the build strips editorial accidentals. Editorial choices in the
  notes themselves (realised ornaments, corrected or added accidentals, filled-in parts) cannot be removed or detected
  from notation. The print-dated sensitivity (section 9) shows how much the comparison depends on such records.

## Changes from DESIGN.md (before freezing)

- **Leakage audit draft-1** (`audits/leakage-audit-draft1.md`; verdict BLOCKERS, all three fixed here):
  - B1: Erk's *Liederschatz* is excluded from every set (7 pool records, 21 targets, 216 records in all).
  - B2: pool records dated only by composer death need a usable lifespan (54 excluded). The rule is mechanical and
    the same as for targets; no record was picked by its target scores.
  - B3: arm C's primary selection uses the registered two-part floor; population N's selection becomes arm C-N
    (exploratory).
  - M1: the verdict needs both populations (section 4.3).
  - M2: the trainer gate must use max(year, first_pub_year).
  - M4: the import guard is transitive and the list is complete.
  - M5: per-piece target-score files are isolated.
- Section 4.3: population N (bar validity plus degeneracy guard) is added next to the registered population R.
  Reason: the groove floor removes 33.5% of real targets.
- Section 4.4: the degeneracy guard is new. Its thresholds are the `c_train` extremes, chosen after p99/p1 was seen to
  remove 9.4% of the targets.
- Validation was rerun on the corrected split with the unchanged rule and code; the retained and late-eligible sets
  are the same.

## Amendments after the freeze

The text above is the protocol frozen on main `a208dc79b9cd` (2026-11-24 06:52 UTC), kept byte for byte. Amendments
are appended below, dated and reasoned. None changes a rule unless it says so.

### Amendment 1 (2026-11-24, lane expc at the director's request; after the freeze, before any Experiment C model trained)

**What was wrong.** Section 3, "Tokenizer", says: "One BPE tokenizer (vocab 16,384) trained only on `c_train`, with 8
transposed variants per piece (phase one's settings)". The phrase "with 8 transposed variants per piece" was wrong
about the tokenizer.

**What is true.**
- The tokenizer is trained on the **untransposed** `c_train`: all 3,147 records, 14,352,250 characters, and nothing
  else (tokenizer sha256 `0e4c0a4445b92468e641b476c46ff8d3981ab96d2ca8db15b8a38a7c3e33f00a`).
- The 8 transposed variants exist **only in the training token streams** (`train_abc_e0..e7.bin`, one random key
  shift per piece per variant).
- This is how phase one's and v2's tokenizers were trained: the same tokenizer code, which has no transposition step
  (`vendor/model/src/mtmodel/tokenizer.py`; variants are written by `prepare.py --augment-epochs`). So the
  tokenizer procedure stays identical to the main experiments, which is what "phase one's settings" meant.

**How it was found.** The leakage audit of the tokenizer (`audits/leakage-audit-tokenizer.md`, note N2), after the
freeze and before any Experiment C model trained.

**Machine-readable twin.** `prereg.json` needs no change and no overlay.
- It has no tokenizer-transposition field.
- Its `training.aug_variants: 8` describes the token streams, which is what was built. It already agrees with the
  implementation.

**Effect.** It changes no rule, number, dataset or analysis. Only the description of an existing step is corrected.

### Amendment 2 (2026-11-24, lane expc; after the freeze, before any Experiment C model trained or any C output existed)

**Context.** It was written after a conformance review of the analysis code (`src/expc/analysis.py`;
`audits/review-analysis.md`), before any C model or C generation existed. It fixes how the analysis reads sections
4.3, 7, 8 and 9 where the text was ambiguous or the first implementation deviated. Each item is either a
clarification or a stricter choice. None makes a positive verdict easier, and none changes a target, threshold or
criterion.

1. **Headline naming (section 4.3).** A wording holds only if it holds under both populations.
   - "moved toward the 1760-1800 style ..." needs S1c-S5c under both R and N.
   - "proto-Classical features" names only the targets supported under **both** R and N.
   - If each population supports at least one target but no target is supported under both, the headline is "no
     movement over its corpus and baselines", with each population's verdict reported next to it.
2. **Copy check on real comparators (sections 7, 8).**
   - `c_test`, `heldout_sel` and the 1760-1800 targets are copy-checked against `c_train` like every generated group,
     and pieces with a >= 4-bar span are excluded. (Validation already excluded 3 targets; c_test's held-out rate is
     3.5%.)
   - `c_train` itself is the index and gets no copy check.
3. **S4c per population.** The 16-beat originality of the arm (200 analysed pieces, pooled over seeds, chosen with
   the statistics seed) and of `c_test` (all its analysed pieces) is computed separately under R and N, each on that
   population's non-copy pieces.
4. **S3c.**
   - The pass share counts a piece as passing only if it passes the population rule **and** is not a copy (the
     section 4.3 population).
   - "The best baseline's" share is the highest pass share among the arm's baselines, phase one's implementation. For
     arm C both sides are the unselected pools.
5. **Bootstrap (section 8).** Seeded groups (arms, the seeded baselines, the per-seed `heldout_sel` copies) are
   resampled by `train_seed`, then piece. `c_train` and its subsets are resampled by piece.
6. **Baseline pool.**
   - The fewer-than-100 rule applies per baseline kind, pooled over its seeds, and is recomputed per population.
   - The same pool serves the best baseline, S2c ("every baseline" = every baseline in that pool) and S3c, as in v2
     section 9.
7. **Holm against the best baseline** runs across the 8 targets, each target with its own best baseline.
8. **S5c** is read literally: a late-layer-eligible target supported (Holm across the 7, CI lower bound > 0) against
   `c_train`'s 1700-1750 named-composer layer. The full wording also needs S1c, which already requires every target
   supported against the corpus and the best baseline.
9. **Per-piece length cap.** The eval lane's 100,000-quarter cap (`piece_length_cap`) applies identically to every
   group. A longer piece is an extraction error, excluded and counted. No real piece comes near it.
10. **Exploratory, now specified.**
    - Corpus trend per target: OLS on availability year over named-composer `c_train` pieces dated 1550-1750, with the
      arm mean's equivalent year.
    - The print-dated sensitivity also repeats S2c.
11. **Isolation and order.**
    - Every selection (arm C, arm C-N, the null pools, `heldout_sel`) is done and frozen before any non-dev analysis
      runs.
    - Selection refuses any path under `experiment_c/results/` or `experiment_c/runs/analysis/`, which hold per-piece
      target scores.
    - Analysis caches are keyed by the run's frozen manifest and the sha256 of the analysis code. `--dev` code tests
      cache only under `$TMPDIR` and are labelled "DEV: not a result".
    - The dev cache written before this amendment under `runs/analysis/cache/` was deleted.
12. **S3c is judged on population R in both verdicts. Decided by the director on 2026-11-24**, before any Experiment
    C model output, after a dev test on baseline pools only (`$TMPDIR`, labelled DEV).
    - **The dev test.** Under population N there is no groove floor, so the uniform-random baseline passes by
      construction: its notes sit in valid bars and never loop. In the dev pools it passed N in 120 of 120 pieces
      (arm-A comparator pools, 40 per seed) and 180 of 180 (unselected arm-C pools, 60 per seed), and R in 0 of 120
      and 0 of 180. The n-gram-5 baseline passed 15.8% and 13.3% under both.
    - **Why R.** A criterion that uniform-random noise passes 100% does not discriminate. Judged on N, S3c could
      never hold, and the "moved toward ..." wording, which needs both populations, would be unreachable by design
      rather than by evidence. S3c is phase one's coherence criterion (P1 section 10, S3), and population R is phase
      one's coherence floor. N was added to measure the targets without the groove floor's style bias (section 4.3),
      not to judge coherence.
    - **Reporting.** S3c is judged on R's pass share in both verdicts. N's pass shares are reported next to R's,
      with the sentence that uniform-random notes pass N's coherence 100% because N has no groove floor, so
      N-only results are read with that in mind.
    - **Machine-readable.** `experiment_c/amendments.json` is an overlay read by `src/expc/analysis.py`, as v2 does;
      `prereg.json` is not edited: `{"A2": {"S3c.population": "R"}}`.

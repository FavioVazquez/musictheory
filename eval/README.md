# eval: detectors, baselines, statistics and the pre-registration (eval lane, milestone M4)

Charter rule 4 applies to everything here: detectors and style classifiers **only score frozen generations**. Nothing
this package computes may feed training data, the tokenizer, prompts, sampling settings or sample selection.

- Protocol: [PREREGISTRATION.md](PREREGISTRATION.md) (human) and [prereg.json](prereg.json) (what `eval report` runs).
- Validation tables: [results/music21_validation/](results/music21_validation/README.md); base rates on the real
  corpus go to `results/baserates_<build>/`.

## Setup and tests

```bash
cd eval && uv sync && uv run pytest -q
```

Packages come from PyPI. Python 3.12.

## Commands (run from `eval/`)

**Heavy jobs** (`features` on a build, `baserates`, `index`, `classifier`, `report`; CLAUDE.md "Heavy jobs",
2026-11-21): eval's budget is 4 cores / 32 GB per job, inside a kernel-enforced scope. Pools default to 4 processes
(`$MT_WORKERS` or `--workers` override). Launch from the repo root with the Bash sandbox off (the scope needs the user
bus): `cd eval && bash ../model/scripts/scoped.sh 32G 4 uv run eval baserates ...`.

| Step | Command |
|---|---|
| Feature table for anything | `uv run eval features <train.jsonl or run dir or file> [--experiment main1909] --out out/x.parquet` |
| Validate on music21's dated pieces | `uv run eval music21` |
| Base rates + detector FPRs + held-out copy spans for a build | `uv run eval baserates --build /abs/path/data/build/v1 --copy-index main1909=out/index_main1909.npz --copy-index calib1890=out/index_calib1890.npz` (build the indexes first) |
| Arm B/B0 prompt lists (metadata only; committed, audited before generation) | `uv run eval prompts --build /abs/path/data/build/v1 --experiment main1909` (writes `prompts/{B,B0}_<exp>.jsonl` + `.summary.json`) |
| Copy-detection index | `uv run eval index --corpus <build>/train.jsonl --experiment main1909 --out out/index_main1909.npz` |
| Baselines (x3 seeds 101-103, 2,000 each) | `uv run eval baseline ngram --order 5 --corpus <build>/train.jsonl --experiment main1909 --seed 101 --out ../runs/baseline_ngram5_s101` (also `shuffle_bars`, `shuffle_pitches`, `random`) |
| Style classifiers (eval only; references are read from `<build>/eval_only/reference_post1911.jsonl`) | `uv run eval classifier features --ref-features out/build_v1/features_reference_post1911.parquet --neg-features out/build_v1/features_train.parquet --heldout-features out/build_v1/features_val.parquet --out out/clf_features.joblib` (and `sequence` with `--ref-jsonl/--neg-jsonl/--heldout-jsonl`) |
| Freeze a run (commit the manifest) | `uv run eval freeze ../runs/<run>` |
| Report (frozen protocol; heavy: 4-core scope, sandbox off) | `bash ../model/scripts/scoped.sh 32G 4 uv run eval report ../runs/<run> --build-dir <build> --corpus-features out/build_<v>/features_train.parquet --heldout-features out/build_<v>/features_test.parquet --floor-features out/build_<v>/features_val.parquet --corpus-jsonl <build>/train.jsonl --heldout-jsonl <build>/test.jsonl --index out/<v>/index_main1909.npz --baseline ngram5=../runs/baseline_ngram5_s101 ... --classifier out/clf_features.joblib --training-facts training_facts.json --out ../runs/<run>/eval_report` (writes report.json, report.md, tables/*.csv). `training_facts.json` holds disclosed deviations (the pre-freeze syntax proxy on seed-0 pools) and the model lane's training facts (size choice after Amendment 4, the control's 3.6x fewer updates, under-training, seed spread); section 11 states them as descriptive limitations and the summary points to it; section 3 adds a descriptive per-seed table. Baseline scopes follow section 8: arms A/E get only the unconditional baselines (`ABE:` default; never pass a real-music pool such as `heldout_pool` to A), arm B adds `B:ngram<n>p` and `B:real_continuation`, arm C only `C:`-scoped selected pools incl. `C:heldout_sel` |
| Arm C null pools (section 3; agreed with director and model lane 2026-11-22) | per experiment, kind (ngram3/4/5, shuffle_bars, shuffle_pitches, random) and train seed s: `uv run eval baseline <kind> [--order n] --corpus <build>/train.jsonl --experiment <exp> --n 10000 --seed 10<1+s> --out ../runs/null-v1.4.2-<exp>-<kind>-s<s>`; held-out: `eval baseline heldout_pool --corpus <build>/test.jsonl --seed 10<1+s> --out ../runs/null-v1.4.2-<exp>-heldout_pool-s<s>`. Freeze + commit, then the model lane scores each with seed s's best.pt (keyed by sample_id), then `select-c` per dir with seed s's val NLL; freeze the kept dirs. In the report a repeated `--baseline C:<kind>_sel=DIR` concatenates the three seed dirs (any repeated NAME does; one scope per name) |
| v2 pilot gate (eval/v2 section 3.5; detector-free) | `uv run pilot-gate --run <frozen pilot dir> --val <v2 build>/val.jsonl --train <v2 build>/train.jsonl --experiment main1909 --out ../runs/pilot-gate.json` (floors from non-OMR val via `mtcoh`; gate = coherent and not a >= 4-bar copy, over all 500 samples, >= 0.50) |
| v2 arm C selection (eval/v2 section 4.3) | `select-c ... --v2-filter`: coherence floor + voice bound from `eval/v2/frozen_numbers.json` (p1-p99 of mtselect's 20k reference sample) before the NLL floor and novelty; without `--v2-filter` the phase-one rule (v2's sensitivity) |
| v2 arm E (eval/v2 section 12) | selection is the model lane's `model/scripts/e_select.py` (eval's `mtselect` from a `main:eval/src` snapshot) with `--coherence mtcoh.frozen:coherent_<experiment>`; floors and voice bounds come from `eval/v2/frozen_numbers.json` (`uv run python scripts/v2_numbers.py <v2 build>` once, at the manifest amendment; refused until data v2 is pinned in `v2/prereg.json` `data_builds`). Eval supplies the n-gram lineage and heldout pools (`eval baseline`, marked unseen for generations 0-3) and the analysis (`mteval.arm_e.arm_e_section`, after every outcome sample is frozen). Runs marked `"unseen": true` are refused by every feature extraction |
| Build v1.4.2 analysis, in order (heavy: each in the 4-core scope, sandbox off, from the repo root) | `bash eval/scripts/select_pools.sh v1.4.2 <build> <model runs>` (arm C selection on the 60 frozen pools -> `runs/sel-*`; freeze + commit them); `bash eval/scripts/report_inputs.sh v1.4.2 <build>` (copy indexes, feature tables + `results/baserates_v1.4.2/`, classifiers, section 8 baselines `runs/base-*`; `STEPS=baselines` runs one step; freeze + commit `runs/base-*`); `bash eval/scripts/run_reports.sh v1.4.2 <build> <model runs>` (`runs/report-v1.4.2-{main1909,calib1890,control}/`). A selected arm C pool that was not given makes arm C not evaluable; one given with fewer than 100 coherent pieces is excluded and listed (report section 6 for arm C, and section 11) |
| Re-render a report | `uv run eval render ../runs/<run>/eval_report/report.json` (report.md + tables/*.csv from report.json only; no recomputation, so wording can be revised without touching numbers); `--training-facts training_facts.json` attaches or replaces the section 11 limitations and rewrites report.json with them; `--prose results/report_text_<V>/<exp>.json` fills the `<!-- WRITE -->` slots (summary, exploratory, panel) and refuses any number in the prose that is not already in the rendered report |

`report` refuses a run without a matching `frozen_hashes.json` unless `--allow-unfrozen` (development only; the
report then says it is not a pre-registered analysis). For calibration B add `--experiment calib1890
--rag-features out/build_v1/features_train.parquet`.

## Layout

| Path | What |
|---|---|
| `src/mteval/piece.py` | `Piece`/`Event`/`Bar`; canonical-ABC reader (own code, tolerant of malformed output); music21 reader |
| `src/mteval/theory.py` | metrical grid (LHL weights), Krumhansl-Schmuckler keys, beat-level chord templates |
| `src/mteval/features/` | `rhythm` (H1, H2), `harmony` (H3, H4), `form` (H5, coherence), `modern` (H6, trend metrics) |
| `src/mteval/copying.py` | longest copied span (8-gram index, all transpositions) and Yin et al. originality report |
| `src/mteval/baselines.py` | n-gram, bar shuffle, pitch shuffle, random; ABC writer |
| `src/mteval/stats.py` | permutation tests, clustered bootstrap, Holm, Cliff's delta, trend fit |
| `src/mteval/classifier.py` | evaluation-only style classifiers (features, hashed sequence n-grams) |
| `src/mteval/report.py` | the pre-registered analysis, report.json/report.md (freeze checks in `freezing.py`) |
| `src/mteval/render.py` | report.md (status line, summary skeleton with `<!-- WRITE -->` slots, S1-S6 table, per-arm tables, examples list for the studio lane) and tidy `tables/*.csv` for figures; formatting only, imports nothing from mteval (test-enforced) |
| `src/mteval/prompts.py` | arm B/B0 prompt draw from tags, splits and years only (cannot import a detector: test-enforced) |
| `prompts/` | the committed prompt lists the model lane samples from (`mt-sample --prompts eval/prompts/B_main1909.jsonl`) |
| `tests/fixtures.py` | hand-made ABC fixtures (12-bar blues, AABA, riff, tritone sub vs German sixth, ...): test data only |

Outputs: `out/` and `cache/` are git-ignored; small result tables under `results/` are committed.

## Gotchas found the hard way

- music21's corpus has chord symbols in lead sheets: `from_music21` drops `Harmony` objects so editorial harmony
  never reaches a detector.
- Volk & de Haas' skyline keeps notes at or above middle C: accompaniment chords reaching C4 add onsets (fixtures
  keep accompaniment below C4).
- Uniform-random pieces are maximally syncopated and atonal; tests therefore run on coherence-passing pieces only.
- Measured 2026-11-21 on builds v1.1-v1.3, before the 4-core budget: `classifier sequence` took ~1 h with ~11 cores busy
  (expect ~3 h capped at 4); `classifier features` 30 s.
- Measured 2026-11-21: features ~30-50 ms per piece; 3,486 music21 pieces in 15 s on 30 workers; build v1 (17,007
  pieces, 13 M notes) in about 4 min on 28 workers; copy index per experiment ~6 min (single process, ~170 MB);
  copy lookups ~300 pieces/s on 28 workers. At the 4-core budget expect about 7x longer for the parallel steps (base rates ~25 min).
- Scratch: `$TMPDIR` is under `/tmp`, which is RAM (tmpfs) on this box; keep big outputs in `eval/out/`.
- Feature caches are versioned: `baserates` recomputes a cached table whose `feature_version` differs from the code,
  and `report` refuses feature tables or a prereg with another version.
- Chromatic scale runs and sequences (diminished-seventh chains, alternating-interval cycles) cover all 12 pitch
  classes in 12 notes; on build v1 they were 54 of the 55 flagged held-out windows under feature version 1.
- Measured 2026-11-22 on the v1.4.2 pools: generated ABC can carry absurd durations (one bar of 2.9e9 quarter notes in
  main1909 A-s0; up to ~6e116 elsewhere). Grid-stepping features cost time and memory per notated quarter, so
  `mteval.extract.MAX_PIECE_QUARTERS` (100,000; longest real piece 6,165) turns such a piece into an extraction error
  (training_facts.json `piece_length_cap`; the report lists every capped piece in section 11). `scripts/length_scan.py`
  is the parse-only scan used to set it.

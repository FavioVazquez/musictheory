# model/: tokenizer, GPT trainer, sampler (model lane)

Everything is written for this project, from scratch: random-init weights only, our own BPE trained only on the
corpus we pass in. Architecture and training loop follow nanoGPT (karpathy/nanoGPT, US, MIT; read as a reference at
`third_party/nanoGPT@3adf61e154c3`, no code copied) with Llama-style updates (RMSNorm, RoPE, QK-norm, tied
embeddings). Dependencies: PyTorch 2.9.1 (Meta, US; `torch.optim.Muon` with Keller Jordan's "original" LR rule) and
Hugging Face `tokenizers` 0.22.2 (US, Apache-2.0) as a BPE engine. Measured throughput/memory: [BENCHMARK.md](BENCHMARK.md).

## Setup and tests (CPU, sandboxed)

```bash
cd model && uv sync          # torch 2.9.1+cu128 etc. from PyPI
uv run pytest -q             # ~30 s on CPU: model, guards, tokenizer, transposer vs music21, train/resume/sample
```

## Pipeline

All GPU commands need the Bash sandbox off (it hides `/dev/nvidia*`); everything else runs sandboxed.
Every GPU entry point caps itself at `--mem-budget-gib` (default 20) via `set_per_process_memory_fraction`.

```bash
# 1. data for one experiment (CPU, sandboxed): own tokenizer (train split only, 50/50 music/prose by characters),
#    named streams, 8 transposed variants of the training scores. Output: runs/data/<version>-<experiment>[-scores]/
bash scripts/build_data.sh ../data/build/v1 main1909
bash scripts/build_data.sh ../data/build/v1 calib1890
bash scripts/build_data.sh ../data/build/v1 main1909 scores     # score-only control: no text in tokenizer or data
# A build that ships BUILD/<experiment>/train.jsonl (v1.1: calib1890/) is read from that subset.
# All three in parallel under a 48 GiB RSS watchdog (v1.1: ~33 min, ~10 GiB each): 
#   BUILD=$PWD/../data/build/v1.1 bash scripts/build_all.sh   -> logs in runs/data/logs/<version>-<set>.log
# then: leakage-auditor on each tok/tokenizer.json and meta.json
# Heavy jobs run in kernel-enforced systemd scopes (CLAUDE.md "Heavy jobs"; sandbox off): build_data.sh/build_all.sh
# scope themselves (48G, 8 cores), ladder.sh scopes each run (32G), and ad-hoc GPU commands go through scripts/scoped.sh.
# 2. size ladder (GPU, hours): in tmux from the owner's Terminal panel
tmux new -d -s ladder-main1909 'bash model/scripts/ladder.sh main1909 v1'            # 30m 100m 250m
tmux new -d -s ctrl 'bash model/scripts/ladder.sh main1909 v1 control'
#    re-run with the same PREFIX=<date> to resume; EXTRA_ARGS="--optimizer muon" PREFIX=... for an A/B rung
# 2b. main runs after the size choice (Prereg Amendment 1, main 26e3a0c): seeds 0-2 interleaved, control at the same size:
#    tmux new -d -s main-runs 'bash model/scripts/main_runs.sh <SIZE> v1.4.2 2>&1 | tee -a runs/main-runs.log'
# 3. sample (GPU) into <run>/samples/<sample_id>.abc + index.jsonl (docs/ARCHITECTURE.md format)
bash scripts/scoped.sh 32G 4 uv run mt-sample --run ../runs/<run> --checkpoint latest --prompts prompts.jsonl --n 16 --temperature 1.0 \
    --arm main1909
```

### Evaluation runs (eval/PREREGISTRATION.md; GPU, sandbox off)

Training seeds 0, 1, 2 per experiment (`--seed`). Every evaluation run samples from `--checkpoint best` (lowest
val loss on the abc stream, the pre-registered rule) and `--n-total` gives the exact per-arm counts.

```bash
R=../runs/<run>                                         # one trained model (one experiment, one training seed)
bash scripts/scoped.sh 32G 4 uv run mt-sample --run $R-armA --checkpoint $R/ckpt/best.pt --arm A --n-total 2000 --temperature 1.0
bash scripts/scoped.sh 32G 4 uv run mt-sample --run $R-armB --checkpoint $R/ckpt/best.pt --arm B --prompts <eval prompt list> --n-total 2000
bash scripts/scoped.sh 32G 4 uv run mt-sample --run $R-armC --checkpoint $R/ckpt/best.pt --arm C --n-total 2500 --min-p 0.05 \
    --temperature 0.8 --temperature 1.0 --temperature 1.2 --temperature 1.5
# per-token NLL under the same model: pools, baseline pools, val and test splits
bash scripts/scoped.sh 32G 4 uv run mt-score --checkpoint $R/ckpt/best.pt --input $R-armC --out $R-nll/armC.jsonl
bash scripts/scoped.sh 32G 4 uv run mt-score --checkpoint $R/ckpt/best.pt --input <baseline run dir> --out $R-nll/<baseline>.jsonl
bash scripts/scoped.sh 32G 4 uv run mt-score --checkpoint $R/ckpt/best.pt --input ../data/build/v1/val.jsonl --out $R-nll/val.jsonl
bash scripts/scoped.sh 32G 4 uv run mt-score --checkpoint $R/ckpt/best.pt --input ../data/build/v1/test.jsonl --out $R-nll/test.jsonl
# ckpt10 / ckpt30 baselines: the same commands with --checkpoint $R/ckpt/frac_0.10.pt or frac_0.30.pt
```

- Index rows: ARCHITECTURE.md fields plus `train_seed`, `prompt_bars`, `prompt_category`, `prompt_source_id` (null
  when unconditional), checkpoint name/step/sha256/select metric/best val, decoding settings, token counts, `<eos>` flag.
- Unconditional prompt = the header `X:1` (arm A, C); maximum length 2,048 tokens including the prompt; samples that
  hit the cap are kept and flagged. Re-running a sampling command resumes (skips existing sample_ids).
- `mt-score` rows: `{sample_id | id, nll, nll_sum, n_tokens, n_bytes, mode, checkpoint..., train_seed}`; nll = mean
  nats per token over the piece's tokens after `<abc>`, `<eos>` excluded, sliding window past 2,048 tokens;
  `--strip-prompt` scores only continuations of prompted samples.
- Training on a `data/build/` corpus is refused until `docs/prereg.json` and `docs/PREREGISTRATION.md` are committed
  (the director's freeze: in the build's worktree, unchanged against HEAD, or on `main` when that worktree has neither
  file). Tokenizer training and `mt-prepare` are allowed before.
- The data must be the build the frozen `prereg.json` pins (`data_build.manifest_sha256`): every input of meta.json
  (streams and tokenizer) verified against that manifest, or a `manifest_<v>_equivalence.json` in the data dir naming
  the pinned manifest, which the trainer re-checks (manifest re-hashes to the pin; each input's sha256 and size equal
  its entry there). config.json records how the pin was met (`data_pin`).

Single steps: `mt-tokenizer`, `mt-prepare`, `mt-train --config configs/ladder-100m.json --run R --data D [overrides]`,
`mt-sample`, `mt-bench throughput|optim` (each has `--help`). End-to-end smoke on the toy fixture (~3 min):
`bash scripts/smoke.sh prep` (sandboxed), then `bash scripts/smoke.sh gpu` (sandbox off).

## Configs (`configs/`, JSON of TrainConfig fields; flags override)

| File | Model | Micro × accum (tokens/step) | LR | Length | Mix |
|---|---|---|---|---|---|
| `ladder-30m.json` | 33.6M | 8 × 32 (262k) | 1e-3 | 4 epochs of `abc` | abc 0.3, music_prose 0.2, general 0.5 |
| `ladder-100m.json` | 97.6M | 8 × 16 (262k) | 6e-4 | 4 epochs of `abc` | same |
| `ladder-250m.json` | 243.3M | 4 × 32 (262k) | 4e-4 | 4 epochs of `abc` | same |
| `control-scores-30m.json` | 33.6M | 8 × 32 | 1e-3 | 4 epochs | abc only (needs the `-scores` data dir) |

All: AdamW (0.9, 0.95), wd 0.1, dropout 0.1, warmup 2%, WSD decay over the last 20%, ctx 2048, causal attention,
eval every 250 steps, checkpoint every 10 min plus every 1000 steps kept. The same files serve main1909 and
calib1890 (the experiment comes from `--data`). Streams missing from the data are dropped from the mix and the rest
renormalized; the effective mix, step count and epochs per stream are written to the run's `config.json`.

## Data format (`runs/data/<name>/`, format 2)

- One stream per kind: `abc` (scores), `music_prose`, `general` (text `kind`), files `<split>_<stream>.bin` (uint16).
  With augmentation the training scores are `train_abc_e0..e7.bin`: every piece transposed by its own deterministic
  random shift in -5..+6 semitones per variant (`transpose.py`, key-aware, checked against music21 on 45 pieces × 12
  shifts). The trainer uses variant `epoch % 8` for the score stream, so each epoch sees fresh keys. Val keeps the
  original keys; text is never transposed.
- Text streams can be capped (`--cap general=2e9`; `build_data.sh` default `CAP=general=2e9`, director 2026-11-21):
  a first pass measures characters and characters per token, records are kept by a stable hash of their id (unbiased,
  deterministic), and the cap is an exact hard stop. Val text streams are capped at 20M tokens (`--val-cap`). Scores
  are never capped. Text is tokenized in chunks of 20,000 records or 64M characters (whichever comes first; encoding
  costs about 65 bytes of RAM per character), so tens of GB never sit in memory.
- Modern-token canary (`modern_canary.py`, `mt-canary FILE...`; director 2026-11-21): every text record must be free of
  modern tokens. Tokens, never-list and context whitelist are copied from the data lane's gate
  (data/src/mtdata/modern_gate.py at a211c38) minus its bare-year rule, plus Roman-numeral copyright/imprint years:
  email, @-addresses, http(s), "www." URLs, file extensions, internet, online, website, digitized, OCR, microfilm,
  ebook, ASCII, Unicode, ISBN, PG-19 `<DW`, library-slip RECORDINGS, US addresses and phone numbers, page-missing and
  transcriber notes, copyright or month-day-year stamps 1910-2029. scanned / Gutenberg / computer / transcriber are
  period senses unless production wording is within 200 chars or modern vocabulary within 150 chars. `build_data.sh` scans all inputs
  first (parallel, ~85 MB/s with 8 workers) and stops with the first 20 hits (record id, token, context); clean files
  get a marker in `runs/.canary/` (key: path, size, mtime, pattern) so later passes skip the scan. `iter_records` runs
  the same check inline for unmarked files and never yields a record with a hit.
- Per-experiment year canary (same module, director 2026-11-21): a text record must not mention a year after its
  experiment's cutoff (up to 2029) in a date context: in/since/until/during/before/after/from + year, "year/summer/end
  of" + year or "of" + year before punctuation, a capitalized month next to the year, copyright/edition/published/
  printed/renewed within the clause, or a canonical Roman year after the cutoff up to MCMXXIX. Bare numbers ("1913
  wounded"), quantities ("of 1913 men"), figures glued to more digits ("2011,000"), amounts after £/$ and years in words
  pass. Clean markers are per experiment. On v1.3.1 (non-PG text): main1909 1 hit (a 1910 Ditson edition), calib1890
  2,097 hits in 1,762 records (newspapers 1,609; LoC 336; BL 140; IA 12).
- Inputs are checked against the data build's `manifest.json` (nearest one above the file that lists it) before any
  work: sha256 and size must match, else `LeakageError`. `tokenizer.meta.json` and `meta.json` record each input's
  path, sha256, bytes, manifest path/sha256/version/git head and key, and `mt-prepare` refuses a tokenizer trained on
  another build. Augmentation transposes in a process pool (`--workers`, default min(16, cpus); same output as serial).
- `meta.json`: inputs and sha256, tokenizer sha256/vocab/eos id, per stream and split: files, tokens, body bytes,
  records, chunks, shift counts. Its sha256 is the data manifest hash recorded in every run and checked on resume.
- Training rows pick a stream by mix weight, then a random 2048-token window (documents packed with `<eos>`).
  `--attn-mask doc` keeps attention inside each document (FlexAttention); default `causal` (flash SDPA).

## Leakage guards (corpus.py; defense in depth, the data lane owns filtering)

- Anything under an `eval_only/` directory or named `reference_post*` is refused everywhere (tokenizer, prepare,
  trainer data, sampler prompt files, scorer inputs); `test` splits are refused as tokenizer/training input.
- An experiment is always required. Every record (score or text) must list it in `experiments` and carry an integer
  `year` and/or `first_pub_year` (first_pub_year never before year); the earliest must be on or before the cutoff
  (1909 / 1890). Violations stop the build with an error rather than being skipped.
- Score text must be canonical ABC: header fields X M L Q K V only; the body holds voices, inline M/K/L/Q fields,
  bars, notes, rests, durations, ties, tuplets and chords. Quoted strings (chord symbols), decorations, comments,
  lyrics and titles are refused, by the corpus guard and again by the transposer.
- `mt-prepare` refuses a tokenizer whose `tokenizer.meta.json` names another experiment or another sha256, so a
  main1909 vocabulary can never build calib1890 data. Without val files, `build_data.sh` holds the same hash split out
  of the tokenizer (`--exclude-val-frac`) that `mt-prepare --val-frac` uses for validation.
- Data files are opened only through the path guard (no `reference_post*`).
- Corpus text is encoded with special-token matching off: a literal `<abc>` in a document is plain text.
- Special tokens: `<pad>`, `<eos>`, `<text>`, `<abc>`. No other vocabulary is added by hand (no `<kern>`: training
  text is ABC only; kern is the analysis master copy).
- Each experiment has its own tokenizer trained only on its training split; the control's tokenizer sees scores only.

## Run directory (`runs/<run>/`, git-ignored)

| File | Content |
|---|---|
| `config.json` | full config, model shape, parameter count, git sha, data `meta.json` and its sha256 |
| `sessions.jsonl` | one line per start/resume/end, with overrides, git sha and an nvidia-smi snapshot of the GPU's processes |
| `train.log`, `metrics.jsonl` | train loss, tok/s, MFU, peak memory; val loss and bits per byte at each eval, other processes on the GPU |
| `ckpt/latest.pt` | written atomically (tmp + fsync + rename) every `--ckpt-interval-min` (10), on SIGTERM/SIGINT, at `--max-minutes`, at the end |
| `ckpt/frac_0.10.pt`, `frac_0.30.pt` | at 10% and 30% of max_steps (eval baselines ckpt10/ckpt30; `--keep-fracs`) |
| `ckpt/best.pt`, `ckpt/step_N.pt` | best by `--select-metric` (default: abc stream val loss); every `--keep-every` steps |
| `samples/` | `<sample_id>.abc` and `index.jsonl` |

Resume locks architecture, data, optimizer and seed; schedule length (`--max-steps`, `--decay-frac`), logging,
time limit and memory budget may change. Batches are a pure function of (seed, step, micro-step), so a resumed run
trains on exactly the data an uninterrupted one would (unit-tested to match weights to 1e-6 on CPU).

## Conventions and gotchas

- Sizes: `--preset tiny|30m|100m|250m` (8L/512, 12L/768, 18L/1024 at vocab 16384: 33.6M, 97.6M, 243.3M params).
- WSD schedule: decay starts at `max_steps * (1 - decay_frac)`. Extending `--max-steps` after decay began raises
  the LR again; extend before the decay phase.
- Bits per byte = val loss / ln 2 / (val UTF-8 bytes per token), per stream, bytes counted over document bodies.
- The sampler defaults to `--checkpoint latest`: on small data `best.pt` can be an early step (the toy smoke run's
  best was step 100). Name the checkpoint explicitly for anything that gets evaluated.
- `/tmp` is mounted `noexec` here, so torch.compile's default cache (`/tmp/torchinductor_<user>`) can fail with
  "failed to map segment from shared object". `gpu.py` points `TORCHINDUCTOR_CACHE_DIR`/`TRITON_CACHE_DIR` at
  `runs/.torch-cache` (override with `MTMODEL_CACHE`).
- Augmentation leaves about 92% of training scores out of their original key (uniform over 12 shifts), so the training
  key distribution is flat; compare generations with the augmented distribution, not the raw corpus.
- music21 10.5.2 ignores inline `[K:]` fields and does not carry naturals within a bar when it parses ABC; the
  transposer tests work around it (K: lines, canonical explicit accidentals). Keep that in mind when rendering.
- `index.jsonl` rows carry the ARCHITECTURE.md fields plus provenance extras (checkpoint_step, checkpoint_sha256,
  mode, top_k, top_p, max_new_tokens, n_new_tokens, stopped_at_eos).

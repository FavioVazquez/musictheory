# M0 benchmark: throughput and memory on the L40S (measured 2026-11-21)

Replaces the unverified estimates in research/pre1900-music-llm/REPORT.md section 5. Raw data:
`runs/2026-11-21-m0-bench/{throughput.jsonl,optim_ab_30m.json,optim_ab_100m.json}` (git-ignored); reproduce with
the commands at the end.

## Setup

- GPU: NVIDIA L40S (46,068 MiB), driver 580, CUDA 12.8; torch 2.9.1+cu128 from the `model/` uv venv.
- Hard cap: `torch.cuda.set_per_process_memory_fraction(20 GiB / total)` set before any allocation, plus
  `PYTORCH_ALLOC_CONF=expandable_segments:True`. Going over the cap raises OOM in our process only.
- Model (`model/src/mtmodel/model.py`): decoder-only GPT, pre-norm RMSNorm, RoPE, QK-norm, no biases, tied
  embeddings, GELU MLP 4x, vocab 16,384, context 2048. Attention is `F.scaled_dot_product_attention`. The flash
  kernel was checked with the forced `SDPBackend.FLASH_ATTENTION` backend for every size (`flash_attention_ok: true`).
- Step = forward + backward + grad clip + fused AdamW, bf16 autocast, `torch.compile`, uniform random tokens.
  5 warmup steps (compile), then 20 timed steps, one subprocess per row so the memory numbers are isolated.
- **Other processes on the GPU.** One other process (pid 1186450) held **16,500 MiB for the whole session**, before and after
  every row. It also used compute: GPU utilization read **35-77%** just before our rows started (36-40% before
  most 30M rows, 56-77% before several 100M/250M rows). All throughput below was measured **under that contention**
  and will move with it.

## Throughput and memory (ctx 2048, AdamW, bf16, compile)

| Size (params) | Micro-batch | Tokens/s | ms/step | MFU vs 362 TFLOPS | Peak alloc GiB | Peak reserved GiB | nvidia-smi (ours) GiB | GPU util before |
|---|---|---|---|---|---|---|---|---|
| 30M (33.6M) | 4 | 193,626 | 42 | 16.2% | 3.07 | 3.18 | 3.69 | 37% |
| 30M | 8 | **227,898** | 72 | 19.0% | 5.65 | 5.93 | 6.44 | 36% |
| 30M | 16 | 222,426 | 147 | 18.6% | 10.81 | 11.68 | 12.19 | 40% |
| 30M | 32 | OOM at the 20 GiB cap | | | | | | |
| 100M (97.5M) | 4 | 91,609 | 89 | 20.5% | 5.58 | 5.75 | 6.26 | 77% |
| 100M | 8 | **96,693** | 169 | 21.7% | 9.80 | 10.16 | 10.67 | 35% |
| 100M | 16 | 97,890 | 335 | 22.0% | 18.30 | 18.71 | 19.22 | 56% |
| 100M | 32 | OOM at the 20 GiB cap | | | | | | |
| 250M (243.3M) | 4 | **44,413** | 184 | 23.5% | 10.44 | 10.58 | 11.09 | 74% |
| 250M | 8 | 43,874 | 373 | 23.2% | 17.65 | 17.93 | 18.43 | 70% |
| 250M | 16 | OOM at the 20 GiB cap | | | | | | |

MFU uses training FLOPs/token = 6N + 12·L·T·d (0.302 / 0.812 / 1.913 GFLOP per token for 30M / 100M / 250M)
against the 362 TFLOPS dense-bf16 spec. Compile warmup took 26-70 s per size. The first 30M row reused an existing
inductor cache, so its 2 s warmup is not representative.

### What this means for the plan

| Size | Recommended micro-batch × accum | Memory (ours, nvidia-smi) | Tokens/s | 1B tokens | 3B tokens |
|---|---|---|---|---|---|
| 30M | 8 × 32 (262k tokens/step) | ~6.4 GiB | ~228k | **~1.2 h** | ~3.7 h |
| 100M | 8 × 16 (262k tokens/step) | ~10.7 GiB | ~97k | ~2.9 h | **~8.6 h** |
| 250M | 4 × 32 (262k tokens/step) | ~11.1 GiB | ~44k | ~6.3 h | ~19 h |

- The REPORT.md estimate for 100M (50-150k tokens/s, 6-17 h for 3B tokens, about 9-10 GB) holds: we measured
  97k tokens/s, about 8.6 h and 10.7 GiB at micro-batch 8.
- Micro-batch 8 gets 97-99% of the best throughput at about half the memory of 16. Micro-batch 16 at 100M (19.2 GiB)
  and 8 at 250M (18.4 GiB) sit too close to the cap for long runs. Use more gradient accumulation instead.
- The size ladder (4 epochs each on ~100M score tokens, about 0.4-0.8B tokens per rung) costs about 0.5 h + 1.1-2.3 h
  + 2.5-5 h of GPU time at these rates.
- Throughput depends on the load of the other process on the GPU. Expect ±30% swings, and use `metrics.jsonl` tok/s, not this table,
  for ETAs.

## Document masking cost (FlexAttention), measured 2026-11-21 06:38-06:40

`--attn-mask doc` keeps attention inside each `<eos>`-delimited document of a packed window
(`torch.nn.attention.flex_attention` with a per-batch block mask; documents of random length, mean 400 tokens, as in
packed ABC). Same setup as above, back-to-back rows, another process on the GPU at 16,500 MiB. Raw:
`runs/2026-11-21-m0-bench/throughput_docmask.jsonl`.

| Size | Micro-batch | Attention | Tokens/s | Peak alloc GiB | Compile warmup |
|---|---|---|---|---|---|
| 100M | 8 | causal (SDPA flash) | 85,038 | 9.80 | 32 s |
| 100M | 8 | doc (FlexAttention) | **91,872** | 9.80 | 47 s |
| 30M | 8 | doc (FlexAttention) | 213,445 | 5.65 | 32 s |

- Document masking costs nothing here: it is slightly faster because the block mask skips cross-document tiles,
  and it uses the same memory. Either setting is affordable for the ablation.
- The same 100M causal configuration measured 96,693 (M0), 89,182 (06:31) and 85,038 tok/s (06:38) on the same day.
  That is ±10% from the load of the other process on the GPU, so compare settings only within back-to-back rows.

## Sampling throughput (measured 2026-11-21 07:15, `mt-bench sample`)

Random-init 100M model, context 2048, 1,024 new tokens per sample, temperature 1.0 with min-p 0.05 (arm C settings),
preallocated KV cache, hash-seeded Gumbel-max sampling, bf16, eager (no CUDA graphs). Another process on the GPU at 18,460 MiB.
Raw: `runs/2026-11-21-m0-bench/sample_speed.jsonl`.

| Batch | Tokens/s | Samples/hour (1,024 tokens) | Peak alloc GiB |
|---|---|---|---|
| 32 | 2,119 | 7,450 | 2.8 |
| 64 | 4,289 | 15,079 | 5.1 |
| 128 (default) | **7,983** | **28,064** | 9.6 |
| 256 | 11,773 | 41,391 | 18.6 (too close to the cap) |

- Each decode step takes about 15 ms up to batch 128, because it is bound by kernel launches; larger batches are
  nearly free until memory runs out. The first sampler (a torch.Generator per row, a CPU sync every token, a KV cache
  grown by concatenation) reached 2,987 tokens/s at batch 128, so the rewrite is 2.7x faster.
- Pre-registered generation per training seed and experiment: about 16,400 samples (A 2,000, B 2,000, B0 2,400,
  C 10,000). At batch 128 that is about 0.6 h if samples average 1,024 tokens, and up to about 1.5 h if all run to the
  2,048-token cap (attention cost grows with length; not measured beyond 1,024). The ckpt10/ckpt30 baseline pools add
  the same again per checkpoint.

## Concurrent vs sequential runs on the empty card (measured 2026-11-21 15:41-15:52, after the reboot)

The other process on the GPU was gone (146 MiB used before). Same step as above (synthetic tokens, AdamW, bf16, compile, ctx 2048,
micro-batch 8), each process in a `systemd-run` scope, 400 timed steps (100M) or 800 (30M) so the concurrent windows
overlap (each concurrent run saw the other two on the card at its end). Raw: `runs/2026-11-21-concurrency/`.

| Size | Setup | Tokens/s per run | Aggregate tokens/s | GPU memory (all ours) |
|---|---|---|---|---|
| 100M | 1 run alone | 144,978 | **144,978** | 10.9 GiB |
| 100M | 3 concurrent | 40,738-41,283 | 122,815 (-15%) | 32.9 GiB |
| 30M | 1 run alone | 337,813 | **337,813** | ~6.4 GiB |
| 30M | 3 concurrent | 94,920-95,074 | 285,021 (-16%) | ~19 GiB |

- One run at a time finishes a set of runs sooner: concurrent runs share the compute and lose 15-16% to contention.
  The weekend 36 GiB allowance therefore buys nothing for training throughput; run the ladder and the experiments one
  after another (ladder.sh does). Concurrency is still useful for overlapping a GPU-light job (sampling, scoring) with
  training, untested.
- Without the other process on the GPU, 100M runs 1.5x faster than in M0 (145k vs 97k tokens/s) and 30M 1.5x (338k vs 228k).
- ETA per run at the v1.1 mix (about 206M tokens for 4 score epochs): 30M ~10 min, 100M ~24 min, 250M ~50 min
  (250M scaled from M0 by the same 1.5x; not measured on the empty card).

## AdamW vs Muon smoke test

Same init, same data, equal steps: 300 steps × 8 × 2048 tokens (4.9M tokens), warmup 30, linear decay over the last
20%, no dropout. The data is a learnable synthetic stream: an order-1 Markov chain over 16,384 tokens with 16 Zipf
successors per token. Its loss floor is 2.359 nats (uniform guessing: 9.704). AdamW: lr 6e-4, betas (0.9, 0.95),
wd 0.1. Muon: `torch.optim.Muon` on the 2-D block matrices (lr 0.02, momentum 0.95, Nesterov, wd 0,
`adjust_lr_fn="original"`, Keller Jordan's rule), with AdamW lr 6e-4 on the embedding and norm gains. Held-out loss
is on 8 unseen sequences.

| Size | Optimizer | Loss @50 | @100 | @200 | @300 | Held-out loss | ms/step | Peak alloc GiB |
|---|---|---|---|---|---|---|---|---|
| 30M | AdamW | 8.16 | 6.20 | 4.74 | 4.01 | 3.974 | 75 | 5.68 |
| 30M | Muon | 7.67 | 5.94 | 4.62 | 3.91 | **3.866** | 81 | 5.59 |
| 100M | AdamW | 8.44 | 5.83 | 4.27 | 3.51 | 3.482 | 182 | 9.83 |
| 100M | Muon | 7.01 | 5.28 | 4.14 | 3.45 | **3.409** | 196 | 9.52 |

- Both optimizers train stably at both sizes. Muon is ahead at every checkpoint: 0.07-0.11 nats lower held-out loss
  at step 300, for 7-8% more time per step, and it uses slightly less memory (one momentum buffer instead of two).
- This is a smoke test, not a tuned comparison: one seed, untuned LRs, synthetic data, 5M tokens. The real A/B runs
  on the corpus at matched wall-clock, judged by held-out bits per byte.
- Provenance: Muon's "match_rms_adamw" LR option comes from Moonshot AI (China), so we do not use it, per the owner's
  provenance rule. We use the "original" rule.

## Reproduce

```bash
cd model && uv sync
# GPU steps need the Bash sandbox off
.venv/bin/python -m mtmodel.bench throughput --out ../runs/2026-11-21-m0-bench --presets 30m,100m,250m --micro-batches 4,8,16,32
.venv/bin/python -m mtmodel.bench optim --out ../runs/2026-11-21-m0-bench --preset 30m --steps 300
.venv/bin/python -m mtmodel.bench optim --out ../runs/2026-11-21-m0-bench --preset 100m --steps 300
```

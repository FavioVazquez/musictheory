# denoise v2: fine-tune the U-Net on our own material (plan only, 2026-11-28)

Status: **plan**. Nothing here runs until the director gives a GPU go, after the v2 main runs (they end around
16:00 UTC on 2026-11-29). Nothing it produces ships unless the owner picks it in a blind comparison.

## Why

v1 is Moliner and Välimäki's v0.0 checkpoint as published. It was trained on about 40 h of classical music (piano,
strings, orchestra, opera) mixed with real gramophone noise, and its README warns of artefacts on "something
completely different". This project's records are mostly what it never saw: brass and military band, blues and
concert singers, banjo, cornet. The 2026-11-28 measurements found one concrete gap on all seven complaint items. The
model's suppression fades out above ~13 kHz and is ~0 dB from 14.5 to 16.7 kHz, so a narrow band of hiss is left alone
at the top ("a high-pitched noise replacing the static"). v1 answers this with a low-pass. v2 tries to fix it in the
model and to match the instruments. Sony/ETH/Aalto's 2026 results (arXiv 2610.00607) found that domain adaptation
helps this model, and that matching the degradation matters more than matching the sub-genre.

## The target

Remove the 14–18 kHz band **inside the model**, so that no separate low-pass is needed (director, 2026-11-28). The
reference v2 has to meet is the owner's page-3 pick: v1 at 1.0, then the low-pass at 1.15 × the cutoff, on 7 of 7
records ("they sound almost perfect"). A v2 that only matches it is no gain. It has to be preferred to it blind, or
match it while keeping more of the music above the cutoff.

## Questions v2 must answer (each by the owner's ear, not by a number)

1. Does a model fine-tuned with noise spanning the full band (to 22 kHz) remove the 13–16.7 kHz residue without a
   low-pass, and does the owner prefer it, blind, to v1 + low-pass (the page-3 pick)?
2. On brass, singers and banjo, does the fine-tuned model keep attacks and timbre better than v0.0 at the same
   strength?

## Data

### Clean music (targets)

Modern, clean, isolated or ensemble recordings, licensed for training *and* for publishing the derived weights:
CC0, public domain, CC BY, or an explicit "any use" grant. NC, ND, SA-with-NC, "research only" or unstated terms are
out, because the weights would carry them.

Licence rows, checked on the sources' own pages on 2026-11-28 (a research pass, web only; "unverified" means seen
only in a search snippet). Re-check each row on the day of download and keep the licence text with the files.

| Source | Licence as stated | Covers | Format | Origin | Use? |
|---|---|---|---|---|---|
| VocalSet (Zenodo 1193957) | CC BY 4.0 | solo voice, 20 trained singers, all voice types; 10.1 h | studio, close-miked, dry; scales, long tones, short songs | Northwestern Univ., US | **yes**: the singers set |
| University of Iowa MIS (theremin.music.uiowa.edu/MIS.html) | "may be downloaded and used for any projects, without restrictions" | trumpet, trombones, horn, tuba, flutes, clarinets, saxes, strings, piano, percussion | single notes, anechoic; 16/44.1 mono (pre-2011), 24/96 (post-2011) | Univ. of Iowa, US | **yes** |
| VSCO 2 Community Edition (versilian-studios.com) | CC0 | chamber-orchestra brass (incl. tuba), woodwinds, strings, percussion; ~3 GB | single notes, 44.1 kHz | Versilian Studios, US | **yes** |
| VCSL (github.com/sgossner/VCSL) | CC0-1.0 | aerophones, chordophones, idiophones, membranophones (drums) | single notes, 44.1/48 kHz | Versilian Studios, US | **yes** (banjo/voice not confirmed) |
| MusicNet (Zenodo 5120004) | CC BY 4.0 | classical chamber music, piano, strings, some winds; 330 recordings | full performances, mixed rooms | Univ. of Washington, US | **yes**: keeps the domain the model was trained on (no forgetting) |
| NSynth, acoustic subset (Magenta) | CC BY 4.0 | brass, flute, reed, string, keyboard, vocal families | 4-s notes, **16 kHz only** | Google, US | licence yes; **no** technically (16 kHz cannot teach the top band) |
| Freesound, per file (freesound.org/help/faq) | CC0, CC BY or CC BY-NC per file, plus an uploader's "Generative AI" preference | banjo (61 CC0 hits), tuba (337), cornet (10) | mixed quality | per uploader | **CC0 / CC BY files only**, with the AI preference not set to exclude; keep the per-file licence list |
| Musopen on archive.org | per item: some Public Domain Mark or CC0, some with no licence listed | orchestral, chamber, piano, violin | full performances | Musopen, US | **PDM/CC0 items only** |
| Philharmonia Orchestra samples | "free to use ... as you wish, including ... a commercial work"; not to be sold or made available "as is" | orchestral instruments, banjo, mandolin | single notes | Philharmonia, UK | **owner to decide** (custom terms; training looks allowed, never redistribute the clips) |
| Good-sounds (Zenodo 4588740) | contradictory: rights box CC BY 4.0, description CC BY-NC 4.0 | flute, piccolo, clarinet, trumpet, saxes, strings | single notes, 48 kHz | UPF MTG, Spain | **no** unless MTG confirms CC BY in writing |
| URMP (Rochester) | none stated (registration and citation only) | brass and wind parts as isolated tracks | 48 kHz | Univ. of Rochester, US | **no** (no licence) |
| MedleyDB 1.0/2.0 | CC BY-NC(-SA), research only | multitrack stems incl. vocals, brass | 44.1 kHz | NYU, US | **no** |
| Medley-solos-DB | stated CC BY 4.0, but drawn from MedleyDB (NC) | clarinet, flute, trumpet, sax, piano, violin, female voice | 3-s clips | NYU / Télécom Paris | **no** (upstream NC) |
| TRIOS; Bach10; PHENICX-Anechoic | NC-SA; NC only (unverified); audio rights "contact Aalto" | small chamber sets | isolated | FR; US; FI/ES | **no** |

Gaps: no acceptable clean source was found for cornet (beyond ~10 Freesound files), euphonium/baritone, alto horn
or popular-style singing. v2 therefore leans on trumpet/trombone/tuba (Iowa, VSCO) as the nearest brass and on
VocalSet for voice. The owner's evaluation must include a cornet, a euphonium and a popular singer, so a gap shows
up as a loss in the listening and not as a silent assumption. Recording new CC0 material (a cornet, a euphonium, a
banjo, a singer, dry, 48 kHz) would close the gap, and is the owner's call.

Preparation: mono, 44.1 kHz, loudness-normalised per clip. Leading and trailing silence cut. Split by
recording session or performer (never by clip), 90/5/5 train/val/test.

### Noise (the degradation)

- **Our own records' run-in and run-out grooves and quasi-silences.** Use the Li et al. rule (a rolling 100 ms
  standard deviation under the 0.5 % quantile, segments ≥ 100 ms), on the transfers this project already holds from
  the Library of Congress National Jukebox and archive.org (pre-1926 US publications). Expect a few hundred segments.
  They are cut into `denoise/work/noise/` with a manifest (record id, sha256 of the source, start/end, licence row),
  never into the LM's `data/` tree.
- **Full-band coverage.** Only transfers whose own band reaches ≥ 16 kHz go in as-is. Noise from MP3 transfers stops
  at their encoder's band edge (~16.7 kHz on the LoC files), so a model trained only on that would never learn the top
  band. Lossless transfers (archive.org FLAC/WAV) are preferred, and every noise segment's band edge is recorded in
  the manifest. The LoC Jukebox serves MP3 only, so its noise cannot teach the top band. The full-band noise has to
  come from lossless archive.org transfers (Great 78 Project FLACs). Their rights need checking per item: a US
  recording published 1923–1925 should be public domain 100 years after publication under the Music Modernization
  Act. That is unverified here, and the fact-checker agent must confirm it before any download.
- **Aalto Gramophone Record Noise Dataset** (2,430 segments from 1,386 Great 78 records): its page states no licence
  (checked 2026-11-28). Use it only if the authors confirm terms in writing. Otherwise leave it out.

### Hold-out (no leakage into the owner's listening)

Every record that appears in a blind page for the owner (static A/B pages 1–3, and any v2 page) is excluded from the
noise set and from validation. The manifest records the exclusion list, and a check fails the build if a held-out
record id appears in it. The v2 evaluation items are fixed before training starts and written to
`denoise/work/v2-eval-items.tsv` with their sha256.

## Training recipe

- **Start** from v0.0 (same architecture, `unet.py` unchanged), TensorFlow 2.18 with the CUDA wheels in a separate
  uv dependency group (`gpu`), resolved from the package index. Porting to PyTorch is not needed for v2. It would only be
  worth it later, and only with an output-equivalence test against v1.
- **Mixtures** built on the fly: clean 5-s segment + noise segment at a random SNR (−5 to 15 dB re the music's
  RMS). Random gain (±6 dB), random polarity, and noise looped or stitched with 50 ms crossfades to 5 s.
- **Two variants**, trained the same way, so the owner can choose:
  - **v2a** keeps the targets full-band (the model learns only to remove noise);
  - **v2b** applies a random acoustic-era band limit (low-pass at 2.5–6 kHz, the measured range of our records) to the
    clean target *and* to the music inside the mixture, so the model learns that above the record's band everything is
    noise. v2b behaves like a learned low-pass. It answers question 1, and it may also take out more than the owner
    wants, so it is never the default without the owner's pick.
- **Loss and optimiser** as the authors' config: MAE on both stages' spectrograms, Adam with β = (0.5, 0.9). The
  learning rate is 2e-5 (a fifth of the original 1e-4, for fine-tuning), with cosine decay after a 500-step warm-up.
- **Length**: up to 20,000 steps at an effective batch of 8 (gradient accumulation; see the memory table), validated every 1,000 steps on the val split (MAE, SI-SDR on synthetic
  pairs), checkpointed every 1,000 steps. The run is resumable from the last checkpoint and stops early when val MAE
  rises three checks in a row.
- **Runs** under the `gpu-job` skill and inside a systemd scope (CPU data workers ≤ 4 cores).

## GPU memory and time

Measured on CPU on 2026-11-28 (TensorFlow 2.18, one fine-tuning step on 5-s segments, input 431 x 1025 x 2, Adam,
in a 2-core scope): the model has 71.4 M trainable parameters (the checkpoint is 286 MB float32). Peak RSS was
**12.6 GiB at batch 1** and **21.2 GiB at batch 2**, so about 8.6 GiB per 5-s sample plus ~4 GiB fixed (weights,
gradients, Adam moments, runtime). These are CPU figures. On the GPU, cuDNN workspaces add memory and XLA/fusion can
remove some, so the first GPU step is a probe at batch 1, 2 and 4 under the `gpu-job` budget before any run.

Expected from those figures (to be confirmed by the probe):

| Budget (gpu-job rule) | Fits, float32, 5-s segments | With mixed precision (float16 activations) or 2.5-s segments |
|---|---|---|
| min(20 GiB, free - 4) while another process is on the GPU | batch 1-2 | batch 4 |
| up to 42 GiB when no other process is on the GPU | batch 4 | batch 8 |

The authors' config used batch 16. A batch of 8 comes from gradient accumulation (2 x 4 or 4 x 2), which keeps the
recipe without the memory. Step time on the CPU (about 90 s per step at batch 1 on 2 cores) says nothing about the
GPU. If the GPU probe gives 0.5-1 s per step at batch 4, 20,000 steps at an effective batch of 8 take about 6-11
hours per variant. That figure is a planning guess until the probe runs.

## Evaluation

1. **Sanity (numbers, never a verdict).** On the synthetic test split: SI-SDR and the v1 report's metrics, for v0.0,
   v2a and v2b, against "no processing". A variant that does not beat "no processing" here is dropped before the owner
   hears it (listening-gate-research.md §5 B5). On the real evaluation items: the `--report` measurements, especially
   `hf_kept_db` (does the 14.5–17 kHz band go?), the in-band musical-noise index, and the onset change.
2. **The decision: a blind A/B page for the owner**, built by the course lane on the same format as static A/B pages
   1–3. There are 8–12 items: the seven complaint items, the banjo and cornet items, and two to three new records
   (one cylinder) that no model has seen. Each item offers, in random order with hidden labels: the original; v1 at
   the owner's strength; v1 + low-pass; v2a; v2b (all at the same strength, level-matched by plain gain). There are
   two questions per item, "Which has the least noise?" and "Which keeps the music best?", plus a free note. The page's
   key stays with the director until the answers are in.
3. **What ships**: only the versions the owner picks, item by item, as in v1. If v2 wins, its checkpoint ships as a
   release asset of our repository with its sha256, never inside the package, and only after the licence question
   below is settled.

## Licence of fine-tuned weights

They are a derivative of the v0.0 weights, which carry no separate terms. Before any v2 checkpoint is published,
ask Eloi Moliner (Aalto) for written permission to release fine-tuned weights under MIT (or under the terms they
name). Contacting the author is the owner's call. Until there is an answer, v2 stays private and the public repo ships
the recipe and v1.

## Order of work, once there is a GPU go

1. Cut and manifest the noise set (CPU, scoped, resumable per record), with the hold-out check.
2. Fetch the clean sets (sandbox off for data hosts, `data/raw/`-style checksums but under `denoise/work/`).
3. Measure memory and step time at batch 1/2/4/8 on the L40S under the budget rule. Fix the batch and the steps.
4. Train v2a, then v2b (or both at once if memory allows under the budget).
5. Sanity metrics; then hand the items to the course lane for the blind page.

# denoise

Surface-noise removal for acoustic-era records: 78 rpm discs and cylinders, mono, about 1900–1925. It is a thin,
documented wrapper around Eloi Moliner and Vesa Välimäki's two-stage U-Net for historical recordings (Aalto
University, 2022). Around the model it adds two plain filters, for the noise the model leaves, and a measurement
report.

## What it does, and what it does not

- **It removes surface noise:** hiss, crackle, clicks and thumps (the model), steady narrowband tones (notch), and noise
  above the record's own band (low-pass).
- **It does not restore or invent music.** No bandwidth extension, no generative model, no re-synthesis. What is not
  on the record does not appear. It does not EQ the recording toward a "modern" sound, and it has no limiter and no
  compressor: the level changes only by plain gain.
- **Its output is an access copy, never a replacement for the transfer.** Keep the flat original (IASA-TC 03; the
  British Library's practice), and record the settings the tool prints.
- **It is no judge of quality.** `--report` measures; it never says one version sounds better. In this project no
  processed file is published unless a person picked it in a blind comparison with the original.

## Install

```bash
cd denoise
uv sync
```

Python 3.12, TensorFlow 2.18 (CPU). The weights (264 MB) are downloaded on first use from the authors' GitHub release
and checked by sha256 (`src/denoise/weights.py`). They go to `$DENOISE_CACHE`, else `$XDG_CACHE_HOME/denoise`, else
`~/.cache/denoise`. To fetch through a mirror of the same file, set `DENOISE_WEIGHTS_URL`; the sha256 is checked
either way. An unpacked checkpoint you already have can be passed with `--weights-dir` (also checked).

## Use

```bash
denoise IN.flac OUT.flac                                   # the default preset: the model at 1.0, then low-pass auto
denoise IN.flac OUT.flac --lowpass 3279 --report           # the same, at a cutoff you choose, with measurements
denoise IN.flac OUT.flac --lowpass off                     # the model alone
denoise IN.flac OUT.flac --strength 0.9 --lowpass off      # O + 0.9 x (denoised - O)
denoise IN.flac OUT.wav --strength 0 --lowpass 3279        # the low-pass alone
```

| Option | Meaning |
|---|---|
| `--strength S` | 0..1, default 1.0. The output is O + S·(D − O), where D is the model's output. 0 skips the model |
| `--lowpass auto\|off\|HZ` | default auto. A zero-phase Butterworth (order 2, run forward and back). `auto` = 1.15 × the record's measured musical cutoff |
| `--cutoff HZ` | use this cutoff instead of measuring it (for example when the input is already denoised) |
| `--notch auto\|off\|HZ,...` | default off. Narrow zero-phase notches. `auto` = steady tones found above the record's cutoff (below) |
| `--notch-width HZ` | notch −3 dB width (default: 1.5 × the tone's measured width, 8–60 Hz) |
| `--peak F0:GAIN:Q` | an RBJ peaking EQ after the low-pass (repeatable; kept for one shipped course file) |
| `--gain DB` | plain gain |
| `--report [PATH]` | write measurements as JSON (default `OUT.report.json`) |
| `--modern` | do not cap the measured cutoff at 6 kHz (for electrical-era records) |

**The default preset** (`--strength 1.0 --lowpass auto`) is the owner's blind pick on 7 of 7 records (this project's
static A/B page 3, 2026-11-28, "they sound almost perfect"). They chose it over the model alone, over a gentler
low-pass at 0.8 × the edge of the band the model leaves, and over a notch. Other records may want other settings, so
listen.

The steps always run in this order: model → notch → low-pass → peak → gain. Input is decoded to mono 44.1 kHz with
ffmpeg if it is on PATH (`-ac 1 -ar 44100`), else with soundfile. A `.flac` output is 24-bit; if it would clip, it is
scaled down by plain gain to a 0.999 peak and the tool says so. A `.wav` output is 32-bit float and is never scaled.

```python
from denoise import load, process, save
x = load("record.flac")
res = process(x, strength=1.0, lowpass="auto", notch="auto", report=True)
save("record-denoised.flac", res.audio)
print(res.describe(), res.report["hf_kept_db"])
```

### The record's cutoff

Acoustic recording horns and cutterheads reach about 2.5–4 kHz; above that a transfer holds only noise. The cutoff is
the top edge of the highest 1/6-octave band (centres 1–12 kHz) where loud passages stay at least 6 dB above quiet
ones. It is clipped to 1.5–12 kHz and capped at 6 kHz on acoustic records. It is measured on the input, so the model's
output cannot move it.

The measurement covers the whole file, so it gives one cutoff per file. On records that change instrument partway
through (demonstration records: "the instruments of the band" and the like) or change recording balance, the
whole-file value can differ a lot from the value for the passage you care about. On this project's 19 shipped
model + low-pass files, the whole-file `auto` matched the fc chosen from the listening excerpt on 11. It was one
1/6-octave band lower on 5, and 2.1–2.4× higher or 0.42× lower on the three demonstration and band records. For
anything you publish, pass the cutoff you listened to: `--lowpass HZ`, or `--cutoff HZ` to give the cutoff itself.

### Steady tones (`--notch auto`)

A steady tone is a long-term spectrum peak at one fixed frequency. It must stand at least 6 dB above its
surroundings (the median of the ~170 Hz around it) in at least 60 % of the quiet frames *and* of all frames, and lie
within 60 dB of the music's loudest bin. `auto` looks only above the record's cutoff, because below it the same test
also picks up held notes (on this project's brass and vocal records, sustained pitches at 589–977 Hz passed it).

## The report

`--report` writes, for the original and the output over the music span (lead-in and run-out left out):

- the noise floor (quiet frames, overall / in band / above the cutoff);
- the energy above the cutoff against the energy below it, in quiet and in loud frames;
- quiet-frame levels per octave and per high band (2–4, 4–8, 8–12, 12–14.5, 14.5–17, 17+ kHz), and how much of each
  band the processing kept (`hf_kept_db`);
- the steady tones found;
- a musical-noise index: the log-kurtosis ratio ln(κ_out/κ_in) of the normalised quiet-frame power (Uemura et al.).
  Near 0 means the noise kept its texture; well above 0 means short tones that come and go ("birdies");
- the onset change: attack energy (30 ms after each onset) against the whole span, out against in;
- the level of what was removed.

These numbers describe a change. They are not a verdict, and they were never calibrated against listeners.

## What we found on our own records (2026-11-28)

On seven recordings where the owner picked the model at full strength but heard "a high-pitched noise replacing the
static", the report showed the following. The originals (Library of Congress transfers) carry flat hiss up to a band
edge at ~16.7 kHz. The model takes that hiss down by 30–45 dB below ~13 kHz, but its suppression fades out between 13
and 14.5 kHz. From 14.5 to 16.7 kHz the noise is within 0.1–1.6 dB of the original. With the masking hiss below it
gone, that band is the only noise left. It was not a steady tone (`notch auto` found none above the cutoff on any of
the seven) and not musical noise (the in-band index was −1.06 to −0.02). `--lowpass auto` takes the band down by
73–77 dB on the five records with a 2.5–2.9 kHz cutoff, and by 44–47 dB on the two with a 6 kHz cutoff. The owner then
compared these blind (page 3) and picked the model + low-pass on all seven. The course lane's own analysis found one
steady tone below the cutoff on the euphonium record (2429.9 Hz). The owner did not pick the notch variant offered
for it, so `notch` stays off by default and `auto` looks only above the cutoff.

## Tests

```bash
uv run pytest -q
```

They run in seconds and need neither the weights nor a GPU. They use synthetic records: a melody under 3 kHz plus
hiss to 16.7 kHz, a steady tone under the hiss, a moving melody that must not be notched, a comb 100 dB down that
must not be notched, and birdies that must raise the musical-noise index. `scripts/regress_course.py` re-renders this
project's shipped course files from their originals and compares them sample by sample (results below).

## Regression against the course's shipped files

`scripts/regress_course.py COURSE_DIR` decodes each shipped file's original (checked against its sha256), renders the
row's settings with the tool, and compares the result with the shipped 24-bit FLAC sample by sample. The tolerance is
a max |difference| ≤ 1e-4 (−80 dBFS) at every sample, and a difference RMS ≤ −80 dB re the shipped file. Both files
must have the same length. A faithful re-render differs only by the FLAC's 24-bit rounding (step 1.2e-7).

Run on 2026-11-28 (CPU; the course rendered with 4 TensorFlow threads, the tool with 2 to 6). 27 of 27 files pass:

| Rows | Settings | Result |
|---|---|---|
| 4 low-pass / EQ only (fisk, ossman, clarke, downhearted + 2 kHz peak) | `--strength 0 --lowpass HZ [--peak]` | 4/4 pass; max \|diff\| 5.96e-8, diff −124 to −132 dB |
| 4 model only (amarilli 0.9, ossman-folks 1.0, sousa-stars 0.9, surprise 1.0; 4–24 min each at 4 threads on a loaded box) | `--strength S --lowpass off` | 4/4 pass; max \|diff\| 7.45e-8 to 8.11e-8, diff −126 to −130 dB |
| 19 model at 1.0 then low-pass (the owner's page-3 pick and the course's default; 6 threads, then 2, against the course's 4) | `--strength 1.0 --lowpass HZ` | 19/19 pass; max \|diff\| 8.1e-8 to 2.29e-7, diff −117 to −133 dB |

So on this project's shipped files the tool's output equals the course's own renderer, up to 24-bit rounding.

## Credits and licences

- **This package**: MIT (`LICENSE`).
- **The model code**: `src/denoise/_vendor/moliner/unet.py`, copied unchanged from
  github.com/eloimoliner/denoising-historical-recordings at commit `114fce7` (Eloi Moliner, Aalto University,
  Finland). MIT, `Copyright (c) 2021 Eloi Moliner Juanpere` (`src/denoise/_vendor/moliner/LICENSE`). Details in
  `src/denoise/_vendor/moliner/VENDORED.md`.
- **The weights**: the v0.0 release asset `checkpoint.zip` ("Pretrained model", uploaded 2021-08-30), which the
  authors' README tells users to download. The release notes say only "Uploading pretrained model". The repository's
  MIT licence (added 2021-09-15) covers "this software and associated documentation files". Neither the release, the
  README nor the Aalto project page states separate terms for the weights (checked 2026-11-28). We therefore do not
  redistribute them: the tool downloads them from the authors' release. If you redistribute them yourself, ask the
  authors first.
- **The method**: E. Moliner and V. Välimäki, "A two-stage U-Net for high-fidelity denoising of historical
  recordings", Proc. IEEE ICASSP 2022, Singapore. Please cite it if you use this tool.
- **Python dependencies**: numpy, scipy (BSD-3), soundfile (BSD-3), TensorFlow and tf-keras (Apache-2.0).

# Experiment C: final report (positive control, cutoff 1750)

Date: 2026-12-01. Status: final. Protocol: `PREREGISTRATION.md`, frozen on main a208dc7, with Amendments 1-2 (`amendments.json`, sha256 `f658cce461bb4bde9e9ab03b175b30201d7cd425a4cfd0bd092ac43a34d0d903`; prereg sha256 `76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162`).
Numbers: `results/analysis/report.json` (sha256 `705de2e5a47a576e46e61d0335230f2178c5e03c98cc5096c89b294b79a5eaeb`), written by `src/expc/analysis.py --plan runs/analysis/PLAN-final.json`; this file is rendered from it by `scripts/write_report.py`. The published copy has this machine's `experiment_c/` path prefix removed from the run paths in its plan, so they read relative to `experiment_c/`; nothing else differs (sha256 of the analysis output itself `feb79ceef94da87985063344ff360ec1ccc37b86ccf2755eed614f3e91521296`).

C is a calibration: it asks whether this setup, trained only on music available by 1750, moves toward the held-out 1760-1800 style. It is reported next to the jazz results and never changes their wording (PREREGISTRATION.md section 0). A null is a valid result and is reported in the same detail.

## Verdicts

Each wording holds only if it holds under both populations (R and N, section 4.3); the per-population verdicts are given next to it.

| arm | verdict | population R | population N | criteria met (R; N) |
|---|---|---|---|---|
| A | proto-Classical features (c_drum_bass) | proto-Classical features (c_drum_bass) | proto-Classical features (c_drum_bass) | S4c; S4c |
| C | proto-Classical features (c_parallel_period) | proto-Classical features (c_parallel_period) | proto-Classical features (c_parallel_period) | S2c, S4c, S5c; S2c, S4c, S5c |
| CN (exploratory) | descriptive only, no verdict attaches: no movement over its corpus and baselines | no movement over its corpus and baselines | no movement over its corpus and baselines | S2c, S4c, S5c; S4c, S5c |

S3c is judged on population R. Uniform-random notes pass population N's coherence 100% (N has no groove floor), so S3c is judged on population R in both verdicts (Amendment 2 item 12); N's pass shares are shown for reference only, and N-only results should be read with that in mind.

## What was run

- Model: the 30M recipe at 1x budget, picked automatically by the v2_choice rule on the C ladder (section 3; RUNLOG 2026-12-01 03:53 UTC). Three training seeds (0, 1, 2), each trained to step 768.
- Arm A: 2,000 unconditional samples per seed (6,000). Arm C: a 10,000-sample pool per seed, of which the selection (section 5.2) keeps the 2,000 most novel (6,000). Baselines per section 6; selection-aware nulls per section 5.2.
- Every analysed run is frozen; analysis.py runs check_frozen on each before reading it.

## Arm A (blind generation; the headline)

### A, population R: proto-Classical features (c_drum_bass)

- Pieces analysed (passing population R, copies excluded): 4,875 of 6,000 in the arm; copies 58; extraction errors 0; reference (c_train) 2,791.
- Supported targets (both references): c_drum_bass.

| criterion | result |
|---|---|
| S1c | not met |
| S2c | not met |
| S3c | not met |
| S4c | met |
| S5c | not met |

Targets against the reference (c_train) and the best baseline per target (Holm across the 8 retained targets; supported = Holm p < 0.05 and CI lower bound > 0).

| target | arm mean | c_train mean | real 1760-1800 mean | vs reference: arm minus reference mean, diff [95% CI], Holm p | supported | best baseline: name, diff [95% CI], Holm p | supported | gap closed |
|---|---|---|---|---|---|---|---|---|
| c_alberti | 0.0134 | 0.0109 | 0.0807 | 0.0025 [0.0008, 0.0042], 0.011 | yes | shuffle_pitches, -0.0018 [-0.0034, -0.0004], 1.000 | no | 0.036 |
| c_broken_chord | 0.0288 | 0.0295 | 0.1391 | -0.0007 [-0.0052, 0.0037], 1.000 | no | shuffle_pitches, -0.0787 [-0.0836, -0.0740], 1.000 | no | -0.006 |
| c_drum_bass | 0.0218 | 0.0150 | 0.0966 | 0.0068 [0.0022, 0.0111], 8.00e-04 | yes | shuffle_bars, 0.0099 [0.0058, 0.0142], 8.00e-04 | yes | 0.083 |
| c_harm_stasis | 0.1168 | 0.1432 | 0.2097 | -0.0263 [-0.0409, -0.0104], 1.000 | no | ngram4, -0.1666 [-0.2279, -0.1070], 1.000 | no | -0.396 |
| c_mel_acc_contrast | 0.0603 | 0.0697 | 0.2570 | -0.0094 [-0.0204, 0.0021], 1.000 | no | ngram5, -0.0194 [-0.0359, -0.0020], 1.000 | no | -0.050 |
| c_parallel_period | 0.0468 | 0.0737 | 0.1454 | -0.0269 [-0.0346, -0.0193], 1.000 | no | shuffle_bars, -0.0352 [-0.0455, -0.0255], 1.000 | no | -0.375 |
| c_half_cadence | 0.0378 | 0.0870 | 0.1674 | -0.0491 [-0.0548, -0.0433], 1.000 | no | shuffle_bars, -0.0395 [-0.0442, -0.0344], 1.000 | no | -0.611 |
| c_cadential64 | 0.0461 | 0.2060 | 1.6225 | -0.1600 [-0.1830, -0.1373], 1.000 | no | shuffle_bars, -0.0958 [-0.1183, -0.0752], 1.000 | no | -0.113 |

- S2c (share elevated on >= 2 targets): arm 0.052, c_train 0.080, real targets 0.623 (for scale); p vs c_train 1.000; p vs baselines ngram3 0.060, ngram4 0.093, ngram5 1.00e-04, shuffle_bars 0.977, shuffle_pitches 1.000, ckpt10 0.001, ckpt30 5.00e-04.
- S3c (pass share, judged on population R): arm 0.812; baselines ngram3 0.032, ngram4 0.042, ngram5 0.101, shuffle_bars 0.766, shuffle_pitches 0.867, random 3.33e-04, ckpt10 0.064, ckpt30 0.093. On population R (descriptive): arm 0.812.
- S4c (16-beat originality, copies excluded): arm mean 0.750 (n 200); c_test 95% CI [0.647, 0.707] (mean 0.676, n 123).
- S5c (late layer, 1700-1750 named composers; Holm across the 7 eligible targets): supported none. Per target diff [CI], Holm p: c_alberti -0.0154 [-0.0207, -0.0103], 1.000; c_broken_chord -0.0621 [-0.0742, -0.0502], 1.000; c_drum_bass -0.0018 [-0.0103, 0.0059], 1.000; c_harm_stasis -0.0325 [-0.0498, -0.0144], 1.000; c_mel_acc_contrast -0.0244 [-0.0432, -0.0057], 1.000; c_parallel_period -0.0359 [-0.0517, -0.0209], 1.000; c_cadential64 -0.4598 [-0.5395, -0.3865], 1.000.
- Baselines analysed (population R): ngram3 192, ngram4 251, ngram5 606, shuffle_bars 4,595, shuffle_pitches 5,203, random 2, ckpt10 386, ckpt30 561; excluded for fewer than 100 analysed pieces: random. The best baseline and S2c are therefore judged against ngram3, ngram4, ngram5, shuffle_bars, shuffle_pitches, ckpt10, ckpt30 (the frozen 100-piece rule).

### A, population N: proto-Classical features (c_drum_bass)

- Pieces analysed (passing population N, copies excluded): 5,179 of 6,000 in the arm; copies 58; extraction errors 0; reference (c_train) 2,994.
- Supported targets (both references): c_drum_bass.

| criterion | result |
|---|---|
| S1c | not met |
| S2c | not met |
| S3c | not met |
| S4c | met |
| S5c | not met |

Targets against the reference (c_train) and the best baseline per target (Holm across the 8 retained targets; supported = Holm p < 0.05 and CI lower bound > 0).

| target | arm mean | c_train mean | real 1760-1800 mean | vs reference: arm minus reference mean, diff [95% CI], Holm p | supported | best baseline: name, diff [95% CI], Holm p | supported | gap closed |
|---|---|---|---|---|---|---|---|---|
| c_alberti | 0.0141 | 0.0109 | 0.0777 | 0.0032 [0.0015, 0.0049], 0.002 | yes | shuffle_pitches, -0.0018 [-0.0034, -0.0001], 1.000 | no | 0.048 |
| c_broken_chord | 0.0301 | 0.0302 | 0.1524 | -9.660e-05 [-0.0047, 0.0041], 1.000 | no | shuffle_pitches, -0.0806 [-0.0864, -0.0753], 1.000 | no | -7.90e-04 |
| c_drum_bass | 0.0217 | 0.0156 | 0.0929 | 0.0061 [0.0013, 0.0109], 8.00e-04 | yes | ckpt30, 0.0075 [0.0004, 0.0154], 0.042 | yes | 0.079 |
| c_harm_stasis | 0.1156 | 0.1443 | 0.1964 | -0.0287 [-0.0417, -0.0129], 1.000 | no | ngram4, -0.1631 [-0.2232, -0.1102], 1.000 | no | -0.552 |
| c_mel_acc_contrast | 0.0583 | 0.0696 | 0.2711 | -0.0113 [-0.0229, 0.0013], 1.000 | no | ngram5, -0.0189 [-0.0364, -0.0013], 1.000 | no | -0.056 |
| c_parallel_period | 0.0445 | 0.0714 | 0.1313 | -0.0269 [-0.0343, -0.0194], 1.000 | no | shuffle_bars, -0.0366 [-0.0469, -0.0266], 1.000 | no | -0.449 |
| c_half_cadence | 0.0372 | 0.0897 | 0.1697 | -0.0525 [-0.0588, -0.0462], 1.000 | no | shuffle_bars, -0.0452 [-0.0501, -0.0401], 1.000 | no | -0.657 |
| c_cadential64 | 0.0467 | 0.2138 | 1.6729 | -0.1671 [-0.1910, -0.1447], 1.000 | no | shuffle_bars, -0.1169 [-0.1384, -0.0971], 1.000 | no | -0.115 |

- S2c (share elevated on >= 2 targets): arm 0.051, c_train 0.081, real targets 0.600 (for scale); p vs c_train 1.000; p vs baselines ngram3 0.100, ngram4 0.091, ngram5 3.00e-04, shuffle_bars 1.000, shuffle_pitches 1.000, random 1.00e-04, ckpt10 0.002, ckpt30 0.566.
- S3c (pass share, judged on population R): arm 0.812; baselines ngram3 0.032, ngram4 0.042, ngram5 0.101, shuffle_bars 0.766, shuffle_pitches 0.867, random 3.33e-04, ckpt10 0.064, ckpt30 0.093. On population N (descriptive): arm 0.863.
- S4c (16-beat originality, copies excluded): arm mean 0.740 (n 200); c_test 95% CI [0.647, 0.704] (mean 0.675, n 131).
- S5c (late layer, 1700-1750 named composers; Holm across the 7 eligible targets): supported none. Per target diff [CI], Holm p: c_alberti -0.0117 [-0.0162, -0.0075], 1.000; c_broken_chord -0.0527 [-0.0643, -0.0423], 1.000; c_drum_bass -0.0030 [-0.0114, 0.0048], 1.000; c_harm_stasis -0.0334 [-0.0488, -0.0155], 1.000; c_mel_acc_contrast -0.0161 [-0.0340, 0.0011], 1.000; c_parallel_period -0.0303 [-0.0432, -0.0169], 1.000; c_cadential64 -0.4386 [-0.5070, -0.3738], 1.000.
- Baselines analysed (population N): ngram3 203, ngram4 257, ngram5 626, shuffle_bars 5,144, shuffle_pitches 5,598, random 5,997, ckpt10 360, ckpt30 465; excluded for fewer than 100 analysed pieces: none. The best baseline and S2c are therefore judged against ngram3, ngram4, ngram5, shuffle_bars, shuffle_pitches, random, ckpt10, ckpt30 (the frozen 100-piece rule).

Exploratory for arm A (section 9; no verdict attaches), population R:

- Print-dated reference corpus: S2c share arm 0.092 vs print-dated c_train 0.068 (p 0.001); targets supported against it: c_alberti, c_broken_chord; against its late layer: none.
- Corpus trend (named composers, 1550-1750), arm mean's equivalent year (a year after 1750 is the linear trend extrapolated beyond the corpus, not a date): c_alberti 1645 (slope/century 0.0123); c_broken_chord 1622 (slope/century 0.0442); c_drum_bass 1719 (slope/century 0.0068); c_harm_stasis 1381 (slope/century 0.0114); c_mel_acc_contrast 1569 (slope/century 0.0148); c_parallel_period 1454 (slope/century 0.0124); c_half_cadence 1479 (slope/century 0.0363); c_cadential64 1557 (slope/century 0.2413).
- Sounding-voice strata, n: 1 voices 155, 2 voices 68, 3-4 voices 2,475, 5+ voices 2,174.
- c_period4 (failed validation; descriptive only): arm mean 0.1897.

## Arm C (novelty selection, population R; reported separately)

### C, population R: proto-Classical features (c_parallel_period)

- Pieces analysed (passing population R, copies excluded): 5,915 of 6,000 in the arm; copies 85; extraction errors 0; reference (heldout_sel) 81.
- Supported targets (both references): c_parallel_period.

| criterion | result |
|---|---|
| S1c | not met |
| S2c | met |
| S3c | not met |
| S4c | met |
| S5c | met |

Targets against the reference (heldout_sel (selection-aware held-out reference)) and the best baseline per target (Holm across the 8 retained targets; supported = Holm p < 0.05 and CI lower bound > 0). The reference's own mean is not in report.json: the diff is arm minus heldout_sel, not arm minus c_train. Gap closed uses c_train (section 8).

| target | arm mean | c_train mean | real 1760-1800 mean | vs reference: arm minus reference mean, diff [95% CI], Holm p | supported | best baseline: name, diff [95% CI], Holm p | supported | gap closed |
|---|---|---|---|---|---|---|---|---|
| c_alberti | 0.0211 | 0.0109 | 0.0807 | -0.0065 [-0.0179, 0.0035], 1.000 | no | ckpt10C, -0.0543 [-0.1221, 0.0221], 1.000 | no | 0.146 |
| c_broken_chord | 0.0479 | 0.0295 | 0.1391 | -0.0513 [-0.0950, -0.0127], 1.000 | no | ckpt30C, -0.0330 [-0.0690, -0.0009], 1.000 | no | 0.168 |
| c_drum_bass | 0.1439 | 0.0150 | 0.0966 | 0.1129 [0.0706, 0.1703], 8.00e-04 | yes | ckpt30C, -0.0945 [-0.1809, 0.0314], 1.000 | no | 1.581 |
| c_harm_stasis | 0.2160 | 0.1432 | 0.2097 | 0.0198 [-0.0276, 0.0633], 1.000 | no | ckpt30C, -0.2477 [-0.4846, -0.0068], 1.000 | no | 1.095 |
| c_mel_acc_contrast | 0.0853 | 0.0697 | 0.2570 | -0.0294 [-0.0678, 0.0101], 1.000 | no | shuffle_bars, 0.0489 [0.0388, 0.0592], 8.00e-04 | yes | 0.083 |
| c_parallel_period | 0.2016 | 0.0737 | 0.1454 | 0.0980 [0.0381, 0.1516], 0.001 | yes | shuffle_bars, 0.1242 [0.0866, 0.1513], 8.00e-04 | yes | 1.782 |
| c_half_cadence | 0.0368 | 0.0870 | 0.1674 | -0.1148 [-0.1557, -0.0774], 1.000 | no | shuffle_bars, -0.0594 [-0.0671, -0.0523], 1.000 | no | -0.623 |
| c_cadential64 | 0.0574 | 0.2060 | 1.6225 | -0.6457 [-0.9542, -0.3610], 1.000 | no | shuffle_bars, -0.1894 [-0.2187, -0.1622], 1.000 | no | -0.105 |

- S2c (share elevated on >= 2 targets): arm 0.319, c_train 0.080, real targets 0.623 (for scale); p vs c_train 1.00e-04; p vs baselines shuffle_bars 1.00e-04, ckpt10C 1.00e-04, ckpt30C 1.00e-04.
- S3c (pass share, judged on population R; arm C judged on the unselected pools): arm 0.852; baselines ngram3 0.031, ngram4 0.047, ngram5 0.102, shuffle_bars 0.765, shuffle_pitches 0.871, random 4.33e-04, ckpt10C 0.138, ckpt30C 0.205. On population R (descriptive): arm 0.852.
- S4c (16-beat originality, copies excluded): arm mean 0.709 (n 200); c_test 95% CI [0.647, 0.707] (mean 0.676, n 123).
- S5c (late layer, 1700-1750 named composers; Holm across the 7 eligible targets): supported c_drum_bass, c_harm_stasis, c_parallel_period. Per target diff [CI], Holm p: c_alberti -0.0077 [-0.0135, -0.0025], 1.000; c_broken_chord -0.0429 [-0.0557, -0.0293], 1.000; c_drum_bass 0.1204 [0.0837, 0.1790], 7.00e-04; c_harm_stasis 0.0667 [0.0464, 0.0905], 7.00e-04; c_mel_acc_contrast 0.0007 [-0.0146, 0.0171], 1.000; c_parallel_period 0.1188 [0.0810, 0.1502], 7.00e-04; c_cadential64 -0.4484 [-0.5282, -0.3717], 1.000.
- Baselines analysed (population R): ngram3 27, ngram4 38, ngram5 6, shuffle_bars 5,445, shuffle_pitches 5, ckpt10C 305, ckpt30C 875; excluded for fewer than 100 analysed pieces: ngram3, ngram4, ngram5, shuffle_pitches. The best baseline and S2c are therefore judged against shuffle_bars, ckpt10C, ckpt30C (the frozen 100-piece rule).
- Left out of the plan as empty in all three seeds (n = 0; director's operational ruling 2026-12-01, RUNLOG): random. The frozen rule excludes a baseline with fewer than 100 analysed pieces from the best baseline and S2c, and S3c for this arm uses the unselected pools, so no criterion changes.

### C, population N: proto-Classical features (c_parallel_period)

- Pieces analysed (passing population N, copies excluded): 5,330 of 6,000 in the arm; copies 85; extraction errors 0; reference (heldout_sel) 81.
- Supported targets (both references): c_parallel_period.

| criterion | result |
|---|---|
| S1c | not met |
| S2c | met |
| S3c | not met |
| S4c | met |
| S5c | met |

Targets against the reference (heldout_sel (selection-aware held-out reference)) and the best baseline per target (Holm across the 8 retained targets; supported = Holm p < 0.05 and CI lower bound > 0). The reference's own mean is not in report.json: the diff is arm minus heldout_sel, not arm minus c_train. Gap closed uses c_train (section 8).

| target | arm mean | c_train mean | real 1760-1800 mean | vs reference: arm minus reference mean, diff [95% CI], Holm p | supported | best baseline: name, diff [95% CI], Holm p | supported | gap closed |
|---|---|---|---|---|---|---|---|---|
| c_alberti | 0.0217 | 0.0109 | 0.0777 | -0.0060 [-0.0181, 0.0042], 1.000 | no | ckpt10C, -0.0537 [-0.1223, 0.0228], 1.000 | no | 0.161 |
| c_broken_chord | 0.0501 | 0.0302 | 0.1524 | -0.0490 [-0.0947, -0.0106], 1.000 | no | ckpt30C, -0.0317 [-0.0695, 0.0014], 1.000 | no | 0.163 |
| c_drum_bass | 0.1338 | 0.0156 | 0.0929 | 0.1027 [0.0601, 0.1562], 8.00e-04 | yes | ckpt30C, -0.1075 [-0.1904, 0.0382], 1.000 | no | 1.528 |
| c_harm_stasis | 0.1970 | 0.1443 | 0.1964 | 0.0007 [-0.0395, 0.0423], 1.000 | no | ckpt30C, -0.2671 [-0.5089, -0.0124], 1.000 | no | 1.011 |
| c_mel_acc_contrast | 0.0894 | 0.0696 | 0.2711 | -0.0254 [-0.0658, 0.0143], 1.000 | no | shuffle_bars, 0.0531 [0.0427, 0.0647], 8.00e-04 | yes | 0.098 |
| c_parallel_period | 0.1671 | 0.0714 | 0.1313 | 0.0635 [0.0023, 0.1186], 0.048 | yes | shuffle_bars, 0.0897 [0.0612, 0.1205], 8.00e-04 | yes | 1.599 |
| c_half_cadence | 0.0381 | 0.0897 | 0.1697 | -0.1136 [-0.1543, -0.0736], 1.000 | no | shuffle_bars, -0.0580 [-0.0654, -0.0507], 1.000 | no | -0.646 |
| c_cadential64 | 0.0613 | 0.2138 | 1.6729 | -0.6418 [-0.9527, -0.3577], 1.000 | no | shuffle_bars, -0.1863 [-0.2179, -0.1562], 1.000 | no | -0.104 |

- S2c (share elevated on >= 2 targets): arm 0.281, c_train 0.081, real targets 0.600 (for scale); p vs c_train 1.00e-04; p vs baselines shuffle_bars 1.00e-04, ckpt10C 1.00e-04, ckpt30C 2.00e-04.
- S3c (pass share, judged on population R; arm C judged on the unselected pools): arm 0.852; baselines ngram3 0.031, ngram4 0.047, ngram5 0.102, shuffle_bars 0.765, shuffle_pitches 0.871, random 4.33e-04, ckpt10C 0.138, ckpt30C 0.205. On population N (descriptive): arm 0.866.
- S4c (16-beat originality, copies excluded): arm mean 0.721 (n 200); c_test 95% CI [0.647, 0.704] (mean 0.675, n 131).
- S5c (late layer, 1700-1750 named composers; Holm across the 7 eligible targets): supported c_drum_bass, c_harm_stasis, c_mel_acc_contrast, c_parallel_period. Per target diff [CI], Holm p: c_alberti -0.0041 [-0.0089, 0.0006], 1.000; c_broken_chord -0.0326 [-0.0438, -0.0209], 1.000; c_drum_bass 0.1090 [0.0717, 0.1642], 7.00e-04; c_harm_stasis 0.0479 [0.0341, 0.0645], 7.00e-04; c_mel_acc_contrast 0.0149 [3.498e-05, 0.0304], 0.036; c_parallel_period 0.0923 [0.0623, 0.1251], 7.00e-04; c_cadential64 -0.4240 [-0.4949, -0.3530], 1.000.
- Baselines analysed (population N): ngram3 27, ngram4 38, ngram5 6, shuffle_bars 5,451, shuffle_pitches 5, ckpt10C 305, ckpt30C 865; excluded for fewer than 100 analysed pieces: ngram3, ngram4, ngram5, shuffle_pitches. The best baseline and S2c are therefore judged against shuffle_bars, ckpt10C, ckpt30C (the frozen 100-piece rule).
- Left out of the plan as empty in all three seeds (n = 0; director's operational ruling 2026-12-01, RUNLOG): random. The frozen rule excludes a baseline with fewer than 100 analysed pieces from the best baseline and S2c, and S3c for this arm uses the unselected pools, so no criterion changes.

Exploratory for arm C (section 9; no verdict attaches), population R:

- Print-dated reference corpus: S2c share arm 0.389 vs print-dated c_train 0.068 (p 1.00e-04); targets supported against it: c_alberti, c_broken_chord, c_drum_bass, c_harm_stasis, c_mel_acc_contrast, c_parallel_period; against its late layer: c_harm_stasis, c_parallel_period.
- Corpus trend (named composers, 1550-1750), arm mean's equivalent year (a year after 1750 is the linear trend extrapolated beyond the corpus, not a date): c_alberti 1707 (slope/century 0.0123); c_broken_chord 1665 (slope/century 0.0442); c_drum_bass 3510 (slope/century 0.0068); c_harm_stasis 2252 (slope/century 0.0114); c_mel_acc_contrast 1738 (slope/century 0.0148); c_parallel_period 2699 (slope/century 0.0124); c_half_cadence 1476 (slope/century 0.0363); c_cadential64 1562 (slope/century 0.2413).
- Sounding-voice strata, n: 1 voices 551, 2 voices 223, 3-4 voices 2,918, 5+ voices 2,223.
- c_period4 (failed validation; descriptive only): arm mean 0.1498.

## Arm C-N (novelty selection, population N; exploratory, no verdict attaches)

### CN, population R: descriptive only, no verdict attaches: no movement over its corpus and baselines

- Pieces analysed (passing population R, copies excluded): 5,676 of 6,000 in the arm; copies 64; extraction errors 0; reference (heldout_selN) 78.
- Supported targets (both references): none.

| criterion | result |
|---|---|
| S1c | not met |
| S2c | met |
| S3c | not met |
| S4c | met |
| S5c | met |

Targets against the reference (heldout_selN (selection-aware held-out reference, population N)) and the best baseline per target (Holm across the 8 retained targets; supported = Holm p < 0.05 and CI lower bound > 0). The reference's own mean is not in report.json: the diff is arm minus heldout_selN, not arm minus c_train. Gap closed uses c_train (section 8).

| target | arm mean | c_train mean | real 1760-1800 mean | vs reference: arm minus reference mean, diff [95% CI], Holm p | supported | best baseline: name, diff [95% CI], Holm p | supported | gap closed |
|---|---|---|---|---|---|---|---|---|
| c_alberti | 0.0215 | 0.0109 | 0.0807 | -0.0072 [-0.0189, 0.0037], 1.000 | no | ckpt10C, -0.0539 [-0.1241, 0.0226], 1.000 | no | 0.152 |
| c_broken_chord | 0.0496 | 0.0295 | 0.1391 | -0.0534 [-0.1001, -0.0136], 1.000 | no | ckpt30C, -0.0323 [-0.0697, 0.0018], 1.000 | no | 0.183 |
| c_drum_bass | 0.1292 | 0.0150 | 0.0966 | 0.0969 [0.0535, 0.1545], 8.00e-04 | yes | ckpt30C, -0.1120 [-0.1923, 0.0237], 1.000 | no | 1.400 |
| c_harm_stasis | 0.1961 | 0.1432 | 0.2097 | -0.0077 [-0.0500, 0.0328], 1.000 | no | ckpt30C, -0.2680 [-0.5066, -0.0184], 1.000 | no | 0.795 |
| c_mel_acc_contrast | 0.0906 | 0.0697 | 0.2570 | -0.0171 [-0.0578, 0.0211], 1.000 | no | shuffle_bars, 0.0445 [0.0322, 0.0569], 8.00e-04 | yes | 0.112 |
| c_parallel_period | 0.1642 | 0.0737 | 0.1454 | 0.0567 [-0.0038, 0.1143], 0.094 | no | shuffle_bars, 0.0778 [0.0509, 0.1099], 8.00e-04 | yes | 1.262 |
| c_half_cadence | 0.0387 | 0.0870 | 0.1674 | -0.1188 [-0.1606, -0.0799], 1.000 | no | shuffle_bars, -0.0593 [-0.0675, -0.0513], 1.000 | no | -0.600 |
| c_cadential64 | 0.0614 | 0.2060 | 1.6225 | -0.6688 [-0.9771, -0.3859], 1.000 | no | shuffle_bars, -0.1906 [-0.2203, -0.1609], 1.000 | no | -0.102 |

- S2c (share elevated on >= 2 targets): arm 0.277, c_train 0.080, real targets 0.623 (for scale); p vs c_train 1.00e-04; p vs baselines shuffle_bars 1.00e-04, ckpt10C 1.00e-04, ckpt30C 1.00e-04.
- S3c (pass share, judged on population R; arm C judged on the unselected pools): arm 0.852; baselines ngram3 0.031, ngram4 0.047, ngram5 0.102, shuffle_bars 0.765, shuffle_pitches 0.871, random 4.33e-04, ckpt10C 0.138, ckpt30C 0.205. On population R (descriptive): arm 0.852.
- S4c (16-beat originality, copies excluded): arm mean 0.723 (n 200); c_test 95% CI [0.647, 0.707] (mean 0.676, n 123).
- S5c (late layer, 1700-1750 named composers; Holm across the 7 eligible targets): supported c_drum_bass, c_harm_stasis, c_parallel_period. Per target diff [CI], Holm p: c_alberti -0.0073 [-0.0129, -0.0021], 1.000; c_broken_chord -0.0413 [-0.0544, -0.0284], 1.000; c_drum_bass 0.1057 [0.0684, 0.1611], 7.00e-04; c_harm_stasis 0.0467 [0.0312, 0.0623], 7.00e-04; c_mel_acc_contrast 0.0059 [-0.0111, 0.0226], 0.796; c_parallel_period 0.0815 [0.0510, 0.1148], 7.00e-04; c_cadential64 -0.4445 [-0.5220, -0.3647], 1.000.
- Baselines analysed (population R): ngram3 27, ngram4 38, ngram5 6, shuffle_bars 4,392, shuffle_pitches 5, ckpt10C 305, ckpt30C 865; excluded for fewer than 100 analysed pieces: ngram3, ngram4, ngram5, shuffle_pitches. The best baseline and S2c are therefore judged against shuffle_bars, ckpt10C, ckpt30C (the frozen 100-piece rule).
- Left out of the plan as empty in all three seeds (n = 0; director's operational ruling 2026-12-01, RUNLOG): random. The frozen rule excludes a baseline with fewer than 100 analysed pieces from the best baseline and S2c, and S3c for this arm uses the unselected pools, so no criterion changes.

### CN, population N: descriptive only, no verdict attaches: no movement over its corpus and baselines

- Pieces analysed (passing population N, copies excluded): 5,936 of 6,000 in the arm; copies 64; extraction errors 0; reference (heldout_selN) 81.
- Supported targets (both references): none.

| criterion | result |
|---|---|
| S1c | not met |
| S2c | not met |
| S3c | not met |
| S4c | met |
| S5c | met |

Targets against the reference (heldout_selN (selection-aware held-out reference, population N)) and the best baseline per target (Holm across the 8 retained targets; supported = Holm p < 0.05 and CI lower bound > 0). The reference's own mean is not in report.json: the diff is arm minus heldout_selN, not arm minus c_train. Gap closed uses c_train (section 8).

| target | arm mean | c_train mean | real 1760-1800 mean | vs reference: arm minus reference mean, diff [95% CI], Holm p | supported | best baseline: name, diff [95% CI], Holm p | supported | gap closed |
|---|---|---|---|---|---|---|---|---|
| c_alberti | 0.0219 | 0.0109 | 0.0777 | -0.0062 [-0.0181, 0.0046], 1.000 | no | ckpt10C, -0.0553 [-0.1108, 0.0232], 1.000 | no | 0.166 |
| c_broken_chord | 0.0507 | 0.0302 | 0.1524 | -0.0509 [-0.0967, -0.0123], 1.000 | no | ckpt30C, -0.0383 [-0.0820, -0.0003], 1.000 | no | 0.167 |
| c_drum_bass | 0.1254 | 0.0156 | 0.0929 | 0.0901 [0.0487, 0.1417], 8.00e-04 | yes | ckpt30C, -0.1469 [-0.2344, 0.0141], 1.000 | no | 1.420 |
| c_harm_stasis | 0.1928 | 0.1443 | 0.1964 | -0.0065 [-0.0477, 0.0329], 1.000 | no | ckpt30C, -0.2894 [-0.5197, -0.0260], 1.000 | no | 0.930 |
| c_mel_acc_contrast | 0.0893 | 0.0696 | 0.2711 | -0.0268 [-0.0670, 0.0137], 1.000 | no | shuffle_bars, 0.0353 [0.0237, 0.0480], 8.00e-04 | yes | 0.098 |
| c_parallel_period | 0.1575 | 0.0714 | 0.1313 | 0.0517 [-0.0054, 0.1034], 0.135 | no | shuffle_bars, 0.0771 [0.0526, 0.1043], 8.00e-04 | yes | 1.438 |
| c_half_cadence | 0.0384 | 0.0897 | 0.1697 | -0.1262 [-0.1675, -0.0892], 1.000 | no | shuffle_bars, -0.0713 [-0.0792, -0.0628], 1.000 | no | -0.642 |
| c_cadential64 | 0.0635 | 0.2138 | 1.6729 | -0.6673 [-0.9541, -0.3910], 1.000 | no | shuffle_bars, -0.2368 [-0.2669, -0.2054], 1.000 | no | -0.103 |

- S2c (share elevated on >= 2 targets): arm 0.267, c_train 0.081, real targets 0.600 (for scale); p vs c_train 1.00e-04; p vs baselines shuffle_bars 1.00e-04, ckpt10C 1.00e-04, ckpt30C 0.725.
- S3c (pass share, judged on population R; arm C judged on the unselected pools): arm 0.852; baselines ngram3 0.031, ngram4 0.047, ngram5 0.102, shuffle_bars 0.765, shuffle_pitches 0.871, random 4.33e-04, ckpt10C 0.138, ckpt30C 0.205. On population N (descriptive): arm 0.866.
- S4c (16-beat originality, copies excluded): arm mean 0.736 (n 200); c_test 95% CI [0.647, 0.704] (mean 0.675, n 131).
- S5c (late layer, 1700-1750 named composers; Holm across the 7 eligible targets): supported c_drum_bass, c_harm_stasis, c_parallel_period. Per target diff [CI], Holm p: c_alberti -0.0038 [-0.0088, 0.0006], 1.000; c_broken_chord -0.0321 [-0.0444, -0.0210], 1.000; c_drum_bass 0.1006 [0.0655, 0.1529], 7.00e-04; c_harm_stasis 0.0438 [0.0308, 0.0588], 7.00e-04; c_mel_acc_contrast 0.0148 [-0.0003, 0.0311], 0.033; c_parallel_period 0.0827 [0.0552, 0.1111], 7.00e-04; c_cadential64 -0.4219 [-0.4927, -0.3562], 1.000.
- Baselines analysed (population N): ngram3 27, ngram4 38, ngram5 6, shuffle_bars 5,908, shuffle_pitches 5, ckpt10C 370, ckpt30C 1,039; excluded for fewer than 100 analysed pieces: ngram3, ngram4, ngram5, shuffle_pitches. The best baseline and S2c are therefore judged against shuffle_bars, ckpt10C, ckpt30C (the frozen 100-piece rule).
- Left out of the plan as empty in all three seeds (n = 0; director's operational ruling 2026-12-01, RUNLOG): random. The frozen rule excludes a baseline with fewer than 100 analysed pieces from the best baseline and S2c, and S3c for this arm uses the unselected pools, so no criterion changes.

Exploratory for arm CN (section 9; no verdict attaches), population R:

- Print-dated reference corpus: S2c share arm 0.353 vs print-dated c_train 0.068 (p 1.00e-04); targets supported against it: c_alberti, c_broken_chord, c_drum_bass, c_harm_stasis, c_mel_acc_contrast, c_parallel_period; against its late layer: c_harm_stasis, c_parallel_period.
- Corpus trend (named composers, 1550-1750), arm mean's equivalent year (a year after 1750 is the linear trend extrapolated beyond the corpus, not a date): c_alberti 1710 (slope/century 0.0123); c_broken_chord 1669 (slope/century 0.0442); c_drum_bass 3294 (slope/century 0.0068); c_harm_stasis 2077 (slope/century 0.0114); c_mel_acc_contrast 1774 (slope/century 0.0148); c_parallel_period 2398 (slope/century 0.0124); c_half_cadence 1481 (slope/century 0.0363); c_cadential64 1564 (slope/century 0.2413).
- Sounding-voice strata, n: 1 voices 558, 2 voices 205, 3-4 voices 2,694, 5+ voices 2,219.
- c_period4 (failed validation; descriptive only): arm mean 0.1527.

## Disclosures

Operational facts from the run (details and times in `RUNLOG.md`). None changes the frozen selections or the analysis code; item 6 removes from the analysis plan a baseline kind with zero selected pieces, which the frozen rules already exclude from every criterion.

1. Scoring used `--batch-tokens 8192` for every seed (the default 32,768 ran out of memory under the 4 GiB cap). NLLs differ at most by float rounding, by construction (rows are scored independently, padding masked); this was not measured against a 32,768-token run. The first seed-0 scoring attempt ran out of memory and kept no output.
2. The selected arm-C run directories are named `c1750-Csel-s<s>` (not `c1750-C-s<s>`), because freeze manifests are named by the run directory and the generation pool already held that name. Naming only.
3. Selection kept counts seen before any analysis (2026-12-01 06:52:37 UTC, a driver log line; fixed in 6543764): `c1750-Csel-s0` kept 2,000; `c1750-null-ngram3-sel-s0` kept 10. At 07:41Z the seed-0 freeze table showed the empty-file sha256 for `c1750-null-random-sel-s0` (kept 0); `c1750-null-shuffle_pitches-sel-s0` (kept 0). A kept count enters the frozen rules only through the fewer-than-100 exclusion (RUNLOG 06:52); no decision depended on these counts: selection and analysis ran as frozen, and the plan changed only as item 6 states. The seed-0 driver already running kept writing kept counts to runs/logs/select.log after 6543764; that log was then read for job names and exit codes only. From 09:01Z selected-run hashes went to eval in tables this lane never opened. Selected-run sizes were also within the lane's reach through three channels it did not use for any step (leakage audit SF1): eval's freeze commit subjects name empty sets (604a068, 07:45Z, "two empty", the 07:41Z fact; 8daad25, cherry-picked 11:30:55Z, seven minutes before the ruling, with the cherry-pick output discarded); runs/logs/precompute.log keeps seconds per run; and that old driver's select.log keeps the seed-0 R kept counts.
4. Generation and scoring launchers were restarted while waiting for CPU room (owner's core split and a temporary loan); both resume, and no sample or NLL was lost.
5. Features were precomputed into analysis.py's own cache (`scripts/precompute_features.py`, same code, keyed by the frozen manifest) so the final run read them.
6. Baseline kinds empty in all three seeds were left out of the plan under the director's operational ruling (RUNLOG 2026-12-01): arm C: random; arm CN: random. Each has n = 0; the frozen rules exclude it from every criterion. The ruling (11:38Z) was made after the 07:41Z sighting that `c1750-null-random-sel-s0` and `c1750-null-shuffle_pitches-sel-s0` were empty; whether any kind was empty in all three seeds was known to neither the lane nor the director when it was decided.
7. A partial `c1750-CN-s0` selection started at 07:39:29 UTC under the first seed-0 driver did not finish; it had no selection.json and was redone from scratch at 10:00:50 UTC, as the driver does for any partial run (selection is seeded and tie-broken by sample_id, section 5.2).
8. Code changes after the 06:52:37 UTC sighting are driver, helper or plan scripts only: 6543764, d643c43, f665260, e2e5ec5, 4b2efb1 (make_plan.py), and this renderer (92fd673 and later). `src/`, `configs/`, `prereg.json`, `amendments.json`, `PREREGISTRATION.md`, `vendor/` and the eval lane's `eval/src` are unchanged. Renderer edits after the final numbers existed (12:42:47 UTC) change presentation and disclosures only; every result number comes from report.json (the disclosed kept counts come from selection.json).
9. Arm C-N is exploratory and carries no verdict (section 5.2).
10. Arm A's S3c in analysis.py (src/ last changed in e53980a, 2026-11-25 02:03 UTC, before any C model was trained) compares the arm's pass share with the maximum over every baseline, including those with fewer than 100 analysed pieces, whereas Amendment 2 item 6 names the >= 100 pool for S3c as well (found by the fact-check). Arms C and C-N judge S3c on the unselected pools. For arm A: population R: maximum over all baselines shuffle_pitches 0.867, over the >= 100 pool shuffle_pitches 0.867 (same result); population N: maximum over all baselines shuffle_pitches 0.867, over the >= 100 pool shuffle_pitches 0.867 (same result). analysis.py was not changed.

## Limitations

As stated in advance in PREREGISTRATION.md section 10: the target set is mostly Mozart keyboard sonatas and string quartets while `c_train` is mostly vocal polyphony, Bach and Corelli, so texture targets reflect genre as well as era; the corpus is half pre-1600; the corpus is small and score-only, so a null may reflect data size; dating relies partly on composer lifespans; `c_half_cadence` is the least reliable retained target; three seeds give the bootstrap three clusters; data v2 is not used.

Labelled as section 4.3 requires: population N's bar-validity-only floor and the degeneracy guard's thresholds were chosen after seeing their effect on the real 1760-1800 targets, in the direction favouring a positive result, before any model existed; the verdict rule (both populations) prevents this from raising a verdict above population R's. Many option-P works reach us through post-1750 editions whose note-level editorial changes cannot be detected (section 10); the print-dated sensitivity in the exploratory bullets shows how much the comparison depends on such records. Option P's residual dating risks (Polish `!!!PDT` dates not checked against RISM; one floruit-like lifespan kept) are listed in section 10. Erk's *Deutscher Liederschatz* is excluded from every set, which removes the 1760-1800 Lieder from the target set.

## Provenance

- Frozen manifests: `frozen/` (checked by `check_frozen` before every read); path-redacted copies in `results/frozen/` with an original-to-published sha256 table.
- Plan: 9 arm run dirs; full plan inside report.json.
- Run log: `RUNLOG.md`. Fact-check: `results/analysis/FACTCHECK.md`. Leakage audit: `results/analysis/LEAKAGE-AUDIT.md`.


# Director's review of REPORT.md against the charter (2026-11-21)

REPORT.md was produced by the research workflow (11 agents, each lane fact-checked) under a "1900" brief, before the
owner fixed the charter in [docs/INTENT.md](../../docs/INTENT.md). Where the two disagree, **the charter wins**. This
file lists every change; REPORT.md is kept as written for the record.

## Changes forced by the charter

| # | REPORT.md says | Charter / owner decision | Change |
|---|---|---|---|
| 1 | Experiment A: cutoff 1899-12-31, ragtime included; 1900-1901 buffer | Cutoff = "everything before jazz": works composed or first published on or before **1909-12-31** | **Main experiment = cutoff 1909.** Includes all classic ragtime (1895-1909) and the few blues-inflected pieces published 1904 and 1908. Buffer becomes 1910-1911; post-cutoff evaluation references are 1912-1935 |
| 2 | Volk & de Haas: tied syncopation rises after 1902 (used as a datable marker) | 1902-1909 rags are now training data | The marker moves inside the corpus. Use it as a **trend** instead: fit tied-syncopation share by year 1895-1909 and test whether samples land beyond the 1909 endpoint (same logic as the Nakamura-Kaneko trend test) |
| 3 | H4: the 12-bar AAB form has zero base rate before 1904 | The 1909 corpus contains a handful of early published blues-inflected pieces | Base rate is small but not zero. Measure it in M4 and test elevation above it; if the corpus has 12-bar sections, report how many and where they came from |
| 4 | Generation arm D: "hindsight-guided search" steers sampling with post-1900 detectors (reported separately) | Rule 4: detectors never rank, filter or steer what the model produces or trains on | **Arm D is dropped.** Detectors only score frozen outputs |
| 5 | Detector: CLaMP 3 linear probe | Owner rule: model and code from US/European projects (CLaMP 3 is from a Chinese group) | **Drop CLaMP 3.** Use our interpretable-feature classifier plus a small classifier we train ourselves at evaluation time on the 1912-1935 references. Fréchet Music Distance only with an embedding model that passes the provenance rule |
| 6 | Experiment B: cutoff 1890, no ragtime; target = held-out 1897-99 rags | Charter asks the broader "can it invent?" question | **Keep B as the calibration experiment.** It asks whether the model can reinvent a genre we can check exactly (ragtime) from what preceded it. If B fails, a jazz "success" in the main run is suspect; if B works, the main run gains credibility. Recommended, not required |
| 7 | Arm E "iterated generations" is exploratory | Charter phase two: blind generational evolution | Phase two follows the charter: selection by novelty plus coherence judged by a critic model trained only on pre-1910 data; at least 50% real data per generation; detectors measure only at the end |
| 8 | Many sources marked "owner download" (IMSLP/Wikidata dates, archive.org treatises, Village Music Project, BMdataset, ragtime scores, Weimar Jazz Database, iRB) | Owner wants autonomous work | **No owner download needed.** Verified 2026-11-21: archive.org, IMSLP, Zenodo, Wikidata, jazzomat (Weimar), village-music-project and huggingface.co answer 200 from this machine outside the sandbox; GitHub repos come through `scripts/fetch-github.sh` or a direct clone. Packages still only via the package index. Gutenberg answered 503 (likely rate limiting) |

## Owner decisions (accepted 2026-11-21: "start with defaults")

All four recommendations below were accepted as the defaults.

1. **Calibration experiment B (cutoff 1890, no ragtime, can it reinvent ragtime?)**: run it alongside the main 1909
   run? Recommended: yes, at the 30M size, because it costs little and makes any main result more believable.
2. **Text or score-only.** Recommended: the main model reads pre-1910 prose (music theory plus general English)
   *and* scores, matching the "same knowledge humans had" framing; plus a score-only control model.
3. **License posture.** `mhla/pre1900-corpus` derives from Institutional Books, whose terms restrict AI training
   and commercial use. Recommended: do not use it; the CC0/public-domain text sources (HMD newspapers, BL Books,
   LoC-PD-Books, PG19) are enough. Non-commercial corpora (DCML, Essen, BMdataset): recommended as acceptable for a
   private research experiment, but this is the owner's call.
4. **Sign-off on the pre-registered success criteria** (REPORT.md §6 as amended here) before any training.

## Accepted as written

Model plan (about 100M parameters, nanoGPT-style trainer, our own 16k BPE, bf16, 20 GiB cap, 30M fallback and size
ladder), the works-registry and filtering pipeline, leakage gates, canary list (with "jazz" etc. as canaries and
pre-1910 words like "rag", "cakewalk", "blues" in the melancholy sense allowed), copy detection, baselines,
statistics, and milestones M0-M7.

# v2 data frame, A4 numeric rule (director, 2026-11-23 ~17:00 UTC, before the data lane's class report)

Committed with the v2 freeze, before the data lane reports the size of the class, so the rule cannot depend on it.
The data lane records it as FRAME amendment A4, quoting this file.

**Class.** Works in the encoded part of the v2 frame (PDMX in full, Mutopia, further humdrum/kern sets) that pass every
other admission rule but whose composer (resolved on Wikidata) died after 1909, so the death year does not bound the
date. Each needs a per-work dating look-up: first publication on or before 1909-12-31, by the fact-checker, under the
v1.4.2 dating and availability rules. Undated works are excluded and never guessed.

**Rule.** Let C be the class count, reported by the data lane together with the measured cost per work.
- **C <= 5,000: date every work in the class.**
- **C > 5,000: date a seeded sample of exactly 5,000.** Seed 20261123, salt `a4`. The sample is stratified by the
  composer's birth decade in proportion to the class, with largest-remainder rounding, and within each stratum drawn in
  hash order of the work id. Works outside the sample are excluded and counted. The frame reports C, the sample, and
  the per-decade counts.
- The cost per work is reported but decides nothing. The owner said not to cut for cost (2026-11-23). The cap of 5,000
  bounds duration: at the measured ~1-2 minutes per work, about 10 works per agent call, 5,000 works is 1-2 days, which
  keeps the v2 build near its 2026-11-28 date.
- Composer names, genres, titles and PDMX ratings never enter the sample or its order.

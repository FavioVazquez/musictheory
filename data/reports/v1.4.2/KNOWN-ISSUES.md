# Known issues: v1.4.2 corpus

v1.4.2 is frozen (2026-11-22, manifest SHA-256 `e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21`) and
keeps these issues. Nothing here changes the build. Issues are listed newest last, each dated.

## KI-1 (2026-11-27 UTC): checked: `*ITr` is a written transposition and correctly not applied; 18 parts in 12 source files are encoded at written pitch (source slips)

Same finding and method as `reports/v2/KNOWN-ISSUES.md` KI-1, which has the full write-up and the cross-check with the
studio. v2 build 10 reuses v1.4.2's kern ABC, so the rows are the same, in the same splits. Director ruling
(2026-11-27): no converter change, disclosure only.

- **Ignoring `*ITr` is correct.** `**kern` is encoded at sounding pitch, and `*ITr` records the written
  transposition. 1,063 of the 1,093 train rows with a sounding `*ITr` part test right.
- **Source slips.** 11 train rows and 1 val row hold a part that the source encodes at written pitch by mistake, so
  in the ABC it is off by a transposing interval. That is 18 parts in all: Bach BWV 1046 Trio II (horns) and 11
  pl-wnifc files.
- **The studio's extra 3.** The studio's scan adds 3 more train rows, off by other intervals: Elsner op. 47 Gloria,
  Engel Symfonia in d, Rygall Dum natus esset.
- **Why the ABC shows encoded pitch.** music21 10.5.2 does not read `*ITr`, so each part reaches the ABC at its
  encoded pitch.

Columns as in the v2 note: declared = non-zero `*ITr` on a kern spine; with notes = such a part has notes; the last
four split the with-notes rows.

| Split | Rows | Kern rows | Declared | With notes | Sounding | Written | Untested | Octave only |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 15,044 | 10,705 | 1,234 | 1,093 | 1,063 | 11 | 19 | 76 |
| val | 691 | 440 | 45 | 39 | 38 | 1 | 0 | 7 |
| test | 825 | 537 | 45 | 42 | 40 | 0 | 2 | 7 |
| calib1890 train | 10,764 | 8,157 | 1,214 | 1,073 | 1,044 | 11 | 18 | 72 |
| calib1890 val | 454 | 302 | 45 | 39 | 38 | 1 | 0 | 7 |
| calib1890 test | 585 | 398 | 45 | 42 | 40 | 0 | 2 | 7 |
| eval_only reference_post1911 | 176 | 139 | 0 | 0 | 0 | 0 | 0 | 0 |

- **Studio reconciliation.** The studio's QA counted 1,234 train rows with a non-zero `*ITr`. That is the "declared"
  column, and it matches. Of those, 141 rows have the part tacet in that movement.
- **Per-row and per-part lists.** In `reports/v2/itr/` (rows labelled `v1.4.2:`).
- **Experiment C.** Its c1750-v1 build is derived from v1.4.2. Its 20 `*ITr` rows with notes all test at sounding
  pitch (see the v2 note).

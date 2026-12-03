# Independent jury gate: inner-section mocks, v1 stills (2026-11-24)

**What was judged.** Four 1440 × 900 first screens of the mocks in `design/out/inner/` (commit 0a61dab), built to
`INNER-SECTIONS.md` spec 1:
- the Listen chapter index;
- the Listen chapter 11 page;
- the Explore atlas with the piece drawer open;
- the new Experiment landing.

They were captured over `file://` with the symmetric mask injected (`gate-mask.css`).

**References.** Four screens of each reference site: frames 01, 04, 07 and 10 of their matched scroll captures, with
the same filled grey masks. The critics were told that some sites show four pages and others four points in one
scroll.

**Caveat.** These are inner-page stills of ours against home-page scroll frames of theirs, as the spec's reference
set of inner pages has not been captured yet. Home pages are each site's showpiece, so this probably errs strict.

**Method.**
- 3 fresh critics, each in its own scratch folder.
- Seed 20261124+30.
- Key, local only: `$TMPDIR/gate-inner1-key.json`. A Why Zero, B Oryzo, C Tracing Art, D Lando, E ours.
- Scores: `$TMPDIR/gate-inner1-scores.json`.

## Scores (mean of 3)

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| **Ours (inner mocks)** | **7.60** | 7.43 | **8.10** | 8.50 | **7.74** (first) |
| Oryzo | 8.00 | 7.50 | 7.50 | 6.33 | 7.58 |
| Lando Norris | 7.93 | 6.67 | 7.67 | 6.17 | 7.32 |
| Tracing Art | 6.67 | 6.50 | 6.33 | 7.67 | 6.65 |
| Why Zero | 6.33 | 5.33 | 7.50 | 3.17 | 5.95 |

Reference medians: design 7.30, creativity 7.50. Critics' design scores for ours: 7.8, 7.5 and 7.5.

## Verdict: PASS (v1, stills)

| | Ours | Median | Gap |
|---|---|---|---|
| Design | 7.60 | 7.30 | **+0.30** |
| Creativity | 8.10 | 7.50 | **+0.60** |
| Weighted | 7.74 | | **first** |

Blinding: two critics did not recognise ours. One suspected it from the subject matching the workspace.

The director asked for the teaching-study ideas to go in before the gate (spec 2). So this pass is a baseline, and **v2 is
re-gated before anything goes to the builders.**

## What the critics credited (two or three each)

- One device across every page: the 31 December 1909 line in vermilion, which:
  - splits "TO JAZZ" on the index;
  - cuts the piano roll on the chapter;
  - leaves the right half of the Experiment landing empty to stand for the question.
- Each era drawn in its own print technique on the index.
- The star map placed by what the notes do.
- Real substance: dated milestones, sourced score cards with licence and edition credits, and corpus counts.

## Faults (two or three critics each), passed to the v2 builders

1. **The playhead cuts through the chapter cover's type on the index** ("FROM RAGTIME", "TWENTY-TWO").
2. **Five of six index spans are dead ends** ("chapter in preparation"). Each span now gets the home line's real
   piece for that world, with a "Hear the opening".
3. **Small grey Plex Mono text is too faint:** the index meta lines, and the atlas legend, which also reads as
   jargon ("the outer line 85 in 100", "the axes have no units").
4. **The chapter's long condensed composer line** (Bigelow) is hard to read.
5. Some index covers are nearly blank beige (world V's band).

# PROPOSAL (not adopted): deterministic root spelling in the H4 blue-note detector, for stage 6

Status: draft for the owner's decision (director's request, 2026-12-01). Nothing here is applied. The v2 stage-5
reports were computed with the detector as frozen; their limitation is disclosed in eval/v2/report_facts.json
(`h4_blue_hash_seed`).

## Finding (2026-12-01, stage-5 cache integrity pass)

`mteval.features.harmony.blues_features` decides whether a b3/b5/b7 melody note is spelled as a lowered degree by
comparing its letter with the chord root's letter. It takes that letter from `root_sp[0]`, where
`root_sp = [sp for sp in c.spells if _spc(sp) == c.root]` and `Chord.spells` is a `frozenset` of `(letter, alter)`
pairs. When a chord segment spells its root two ways (for example F# and Gb), the first element depends on the
order of the frozenset, which follows Python's per-process string hash seed. The same piece can then get different
`h4_blue{3,5,7,any}_per100` in different processes. No other detector column is affected (H3's spelling test loops
over every pair of spellings and is order-free).

## Proposed change

Choose the root spelling deterministically. Two options for the owner:

1. `root_sp = sorted(sp for sp in c.spells if _spc(sp) == c.root)`: the first spelling in (letter, alter) order. One
   line; reproducible; the choice between two spellings stays arbitrary but fixed.
2. Count the note as blue if its letter distance matches **any** spelling of the root (the H3 test's rule). Order-free
   and symmetric, but it can count slightly more blue notes than either single choice.

Either option bumps `FEATURE_VERSION`, so every feature cache is recomputed and the change is visible in every report.

## Scope and timing

- Stage 6 (arm E) must use the same detector code as stage 5 unless this amendment is adopted before any stage-6
  detector run. If adopted, stage 6 reports state that its blue-note secondaries are not bit-comparable with stage
  5's, and the stage-5 numbers stay as published (with their disclosed bounds).
- Decision-bearing quantities do not read these columns (H4's primary is `h4_12bar_any`; S1-S6 read primaries, trend,
  coherence, copies and S6), so the amendment changes no verdict rule.
- Test to add with it: the same piece analysed under two `PYTHONHASHSEED` values gives identical features.

# Eval note: what the frozen protocol assumes about material shared between train and held-out (2026-11-24)

Asked by the director after the model lane's tokenizer audit (`bold-archimedes-016952/runs/v2-tok/audit-f29edae.md`:
tokenizers CLEAN; exact per-voice 4-bar spans shared between train and val/test in build 10). It covers Fauré Tantum Ergo
op.65/2 (train/test, both new), Mozart K622/ii (train/val, both new), Gounod Ave Maria vs BWV 846 (train/val), plus
v1.4.2 pairs (Beethoven 7/iii, Stefani, Lilius, Moniuszko) and melodic tune-family pairs. This note reads only the
frozen texts. Line numbers are in eval/PREREGISTRATION.md (P1) and eval/v2/PREREGISTRATION.md (v2), equal to docs/.

## 1. The frozen design expects such pairs and measures them; it does not exclude them

- P1 section 6 (lines 209-224), which v2 section 7 keeps ("As P1 section 6"; line 519), states the held-out copy base
  rate. That is the share of real held-out pieces sharing a span of >= 4 bars with the training split: 4.1% for
  main1909 on v1.3. It names the causes as expected, not as defects: "movements and sections of one work split across
  train and held-out (masses, secunda pars, opera numbers, dance sets), folk-tune variants, a composer reusing music
  under another title, and one remaining cross-source duplicate (Beethoven Op. 10/3, iii)". It calls the rate a lower
  bound (re-notated copies are not matched). The audit's v1.4.2 pairs (Beethoven 7/iii, Stefani, Lilius, Moniuszko)
  and Gounod/BWV 846 (a composer reusing music) are exactly these kinds.
- v2 section 4.2 (line 471) lists "the held-out copy base rate (P1 section 6)" among the numbers measured on v2 and
  written into the manifest amendment. That number is the registered measurement of this overlap on build 10.
- v2 section 2 keeps the v1.4.2 split assignments. Amendment 5 (line 1228 on) links new works only, by a shared
  non-formulaic 4-bar span (`build_scores.bar_spans`) or the surname+title key. So pairs where both records were
  already in v1.4.2 are allowed by the rule as written.

## 2. Where held-out pieces enter the analysis, and the direction of any bias

- **H1-H6 primary tests** are against the training corpus and the best baseline, not against held-out pieces (v2
  section 10), so they are not affected. Arm C's reference `heldout_sel` is real held-out music, which the copy check
  screens like every pool.
- **S2** (co-occurrence above held-out real pieces): a held-out piece that copies training material carries
  training-like features. If anything this narrows the gap between the corpus and held-out. Small, no clear
  direction.
- **S4** (originality within or above the held-out range; 200 `test` pieces, targets = the 20 training pieces sharing
  most 8-grams): a held-out piece with a train copy scores LOW originality. That lowers the held-out range and makes
  S4 easier to meet. This is the one place where the pairs are **anti-conservative**. The size is about the share of
  sampled test pieces with copies (P1: about 4%).
- **Copy disqualification** (>= 4 bars): the held-out rate is the reference an arm's disqualified share is read
  against (descriptive). A higher held-out rate makes generated copying look more ordinary.
- **Coherence floors** (val quantiles) and the **calibration B direction check** (held-out rags vs calib1890): not
  materially affected by duplication.
- **val BPB / val NLL** (section 3.3 size choice, arm C's p90 NLL floor): val pieces with train copies get lower NLL.
  This shifts the floor slightly toward accepting more. It is the same for every arm C pool and its null.
- **Arm B `real_continuation`**: continuations of held-out prompts. Prompt-level overlaps are already disclosed (7
  pairs).
- **S6-auto**: the judges are external (Claude, MAEST), not trained on our split, so overlap is irrelevant. Known
  pieces are handled by the recognised-piece exclusion.
- **Ablation** (section 16, exploratory; common held-out = v1.4.2 `test`): a v1.4.2 test piece with a NEW train copy in
  v2 lowers BPB only for the v2-data cells. That overstates "more data". Amendment 5 exists to prevent exactly this.
  The data lane should say whether any pair has a v1.4.2 test piece on the held-out side and a new train record.

## 3. Is a sensitivity excluding linked pairs registered?

No. v2 section 16's sensitivities (line 909) are strict coherence, arm C under the phase-one rule, H4 without
`proto_blues`, and H1-H6 and S6-auto without OMR records. Nothing excludes linked train/held-out pairs. Any such
analysis (for example S4 and S2 recomputed on held-out pieces with no >= 4-bar span in train, or the ablation on v1.4.2
test pieces with no new train copy) would be **exploratory/descriptive**, reported under section 16. It could not
change a verdict unless added by a dated amendment before the analysis reads v2.

## 4. What decides "fix" versus "disclose"

The test is the director's _wkey precedent: a bug in a registered rule is fixed.
- Pairs where **both records are new** (Fauré, Mozart K622/ii; the melodic probe's 19 pairs with a new record) or a
  new record links to a v1.4.2 held-out work (Gounod -> BWV 846 in val) fall under Amendment 5 (a)/(b). If
  `build_scores.bar_spans` as registered (non-formulaic, transposition-invariant, span in <= 25 works) does link them,
  the build broke its own rule: fix. If the registered span definition does not see them (different voice handling,
  formulaic threshold, re-notation), they are outside the rule: disclose them, and they are counted by the held-out
  copy base rate.
- Pairs of two **v1.4.2** records (Beethoven 7/iii, Stefani, Lilius, Moniuszko) are kept by section 2 ("v1.4.2 split
  assignments are kept") and were disclosed in phase one: disclose.
- **Tune families** (O'Neill / Ryan / Aird reels, Essen variants) are "folk-tune variants" in P1 section 6: disclose.

Per the tokenizer audit, removing held-out copies rather than train copies keeps train.jsonl's sha256, and so the
tokenizers, valid.

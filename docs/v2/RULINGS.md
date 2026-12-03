# v2 rulings: readings of the frozen protocol (not amendments)

A ruling records how an ambiguous line of the frozen pre-registration is read before the step it governs runs. It changes no frozen text.
If a ruling ever needs a change of text, that change is made as a dated amendment instead.
Each ruling is committed before the runs it governs.

## R1, 2026-11-27: the score-only control's tokenizer

**Question.** Section 3.1 says "one BPE tokenizer per experiment, trained only on that experiment's v2 training data
and frozen before the pilot". Amendment 6 section 8 froze two tokenizers: main1909 (`645c3738…`) and calib1890
(`d1c0d8bf…`). Phase one's score-only control had its own scores-only tokenizer.

**Reading.** The protocol's experiment table (section 1) defines the control as "`main1909` scores only". So the
control belongs to the main1909 experiment, and it uses that experiment's frozen tokenizer, `645c3738…`. It trains
on main1909's v2 training scores without the text.

**Consequences:**
- No tokenizer is trained after the pilot.
- The control differs from main1909 only in the absence of text.
- With the abc-only mix, the budget rule gives the control the same number of score epochs as the main runs, as
  section 3.4 requires (2,232 steps against 7,442 × 0.3; the control has 0.027 % fewer score tokens, less than one step).
- Phase one's control used its own scores-only tokenizer. This difference is disclosed in the v2 report's
  comparison with phase one.

Recorded by the director on 2026-11-27, before any v2 main run was launched.

Correction, 2026-11-27, still before any main run: the first version of this ruling (b55bd31) said 2,233 steps and
"within 0.02 %". The budget rule gives round(0.3 × 7,441.58) = 2,232 steps: 585,105,408 score tokens against
585,262,694, 0.027 % fewer. The reading itself is unchanged.

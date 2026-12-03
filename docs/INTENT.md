# Intent: can a language model invent a musical genre?

Owner's question, 2026-11-21. This file is the charter: every lane, workflow and session reads it before designing
data, training or evaluation, and nothing below changes without the owner saying so.

## The question

Jazz was not invented from nothing. Musicians around 1900-1917 combined what already existed: ragtime, marches and
brass bands, spirituals, minstrel and cakewalk dance music, Creole and Caribbean rhythms, early blues, hymns, and
European harmony. If a language model is given the same musical knowledge people had *before* jazz, and nothing
after, can it produce something jazz-like on its own? More broadly: can it keep building, the way musicians did, into
other styles that historically grew from the same ingredients?

The real question is whether a language model can invent, not merely recombine what it has seen. Jazz is the first
test case because it is a well-documented invention whose ingredients we can name and whose outcome we know.

## The answer must be honest

- **Failure is a valid result.** If the model produces only pre-1909 music, that is the finding, and we report it.
  We do not tune, prompt, filter or select our way toward the answer we know.
- **We know the answer; the model must not.** Every step that could carry our knowledge of jazz into the model is a
  leak and is treated as one (see "No-cheating rules").
- **The result must convince a skeptic.** Anyone should be able to re-run the pipeline, inspect the data manifest
  and see that no post-cutoff knowledge entered.

## The cutoff

**Main experiment: works composed or first published on or before 31 Dec 1909.** That date includes the whole
classic ragtime era (Joplin's Maple Leaf Rag 1899, The Entertainer 1902), Sousa marches, spirituals, cakewalks,
Creole/Caribbean dance music, the few blues-inflected pieces published before 1910, and European music through early
Debussy, Ravel and Schoenberg. The word "jazz" was not yet in print (first printed 1912; first musical use 1915; first
jazz record 1917, per the research notes, which are still being fact-checked).

**Availability rule (director decision 2026-11-21, owner may override):** what counts is music that musicians could
know before 1910. A work first published on or after 1910 is excluded even if a later source claims an earlier
composition date (e.g. Memphis Blues and Dallas Blues, both published 1912), and so is a work composed earlier but
first published after 1909 (e.g. Liszt's Bagatelle sans tonalité, 1885, published 1955). Folk material counts only
in a collection printed by 1909.

Optional variant later: cutoff end of 1914 (adds the first published blues; needs heavier filtering).

Known limit, stated up front: early jazz and blues lived mostly by ear (Buddy Bolden's band, c. 1895-1906, was never
recorded or notated), so the model gets only the *written* ingredients. That makes the test harder, not easier.

## No-cheating rules

1. **From scratch.** Random-initialized weights; tokenizer trained only on the filtered corpus. No pretrained model,
   embedding or tokenizer of any kind. Architecture and training code from US/European projects (see CLAUDE.md).
2. **Data dated before the cutoff.** By composition or first-publication date; undated items are excluded, not
   guessed. Modern editions are stripped of editorial additions (chord symbols, swing marks, modern prefaces and
   notes, digitizer boilerplate). Folk material first written down after the cutoff is excluded.
3. **No post-cutoff words or concepts in anything the model sees**: corpus, tokenizer vocabulary, prompts, sampling
   settings or fine-tuning. Prompts are music only (seed bars from pre-cutoff pieces) or pre-cutoff language.
4. **Evaluation knowledge stays outside the loop.** Jazz detectors and post-1909 style classifiers run only *after*
   generations are frozen. Before scoring, commit the generations' hashes and the evaluation protocol to git
   (pre-registration). Detectors never rank, filter or steer what the model produces or trains on.
5. **No human-in-the-loop selection by people who know jazz.** If outputs are selected to grow the model further,
   the selection is automatic and blind to post-cutoff knowledge (see below), or done by listeners who don't know
   the goal.
6. **Every audit is reproducible.** The `leakage-auditor` agent runs on every corpus build, tokenizer and prompt set,
   and its report is committed next to the data manifest.

## Beyond jazz: can it keep growing?

Phase two, once phase one is honest and measured: let the model evolve like a musical culture.

- **Generations.** Generation 0 is trained on pre-1909 music. It composes many pieces. A blind selection step picks
  the ones that are both novel (far from the training set) and coherent (well-formed and internally consistent,
  judged by pre-1909 criteria, e.g. a critic model trained only on pre-1909 data). Generation 1 trains on the
  original corpus plus those pieces, and so on.
- **What we then ask.** Across generations, do styles appear that resemble what actually followed 1909 (jazz, blues
  forms, stride piano, tango, samba, son, later swing harmony), or something coherent and new that never existed?
  Both are interesting; "nothing new" is also an answer.
- **Rule 4 still holds.** Selection may never use jazz-aware scores; those only measure, at the end.

## What counts as a result

To be fixed in the pre-registered evaluation protocol before any generation is scored. In outline:

- Measurable features of jazz and its relatives (e.g. syncopation beyond ragtime norms, blue-note inflections,
  extended and altered chords, 12-bar and 32-bar AABA forms, call-and-response) appear in generations significantly
  more often than in the training data and in baselines (shuffled-data model, n-gram model).
- Blind listeners, who are not told the goal, judge excerpts against real pre-1909 and post-1909 pieces.
- We report everything: rates, effect sizes, confidence intervals, failures and examples, chosen in advance.

## Decisions accepted by the owner (2026-11-21)

- Main experiment: cutoff 1909-12-31, model reads pre-1910 prose (music theory + general English) and scores; a
  score-only control model runs alongside.
- Calibration experiment B: cutoff 1890, all ragtime removed; can it reinvent ragtime (held-out 1895-1909 rags)?
- Text sources: public-domain/CC0 only (HMD newspapers, BL Books, LoC-PD-Books, PG19); `mhla/pre1900-corpus`
  (Institutional Books terms) is not used. Non-commercial music corpora are acceptable for this private experiment.
- Success criteria: REPORT.md section 6 as amended by REVIEW.md, frozen in git at milestone M4 before any training.
- The project must be visual and audible: every corpus, run and generation is browsable as rendered scores with
  playback (the "studio"), not only numbers.

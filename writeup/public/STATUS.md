# Project status: can a language model invent a musical genre?

Status as of 2 December 2026. Phase one is finished and its results are final. v2, the larger second attempt, has
the verdicts of its main runs. Experiment C, a calibration on an earlier change of style, has its final verdict. v2 wrote far more coherent music than phase one (77.3% against 12.8%). Phase one, v2 and Experiment C are final; a third attempt is in preparation. Every table is on the results page ([RESULTS-v2.md](RESULTS-v2.md)). Every number on this
page comes from a file in this repository, named after it.

## The question

Jazz was not invented from nothing. Around 1900-1917, musicians combined what already existed: ragtime, marches and
brass bands, spirituals, minstrel and cakewalk dance music, Creole and Caribbean rhythms, early blues, hymns, and
European harmony. Suppose a language model is given only the music people could know *before* jazz. Can it produce
something jazz-like on its own? Put more broadly: can a model invent, rather than recombine what it has seen? Jazz is
the first test case because it is a well-documented invention whose ingredients we can name and whose outcome we
know. (Charter: `docs/INTENT.md`.)

The models are trained from scratch, with randomly initialised weights and their own tokenizer. They see only scores
and English prose dated on or before 31 December 1909. A work counts only if it was composed by that date and, if it
was published, first published by then. Undated works are left out. A second "calibration" experiment uses the same
pipeline with a cutoff at 1890 and all ragtime removed. It asks whether the pipeline can reinvent a style we can check: ragtime.

## Phase one: final results

Phase one trained three seeds of a 33.6M-parameter model for 788 steps (206.6M tokens) on data build v1.4.2. For the
main experiment, `main1909`, the training split was 15,044 works and 11,667,069 notes. Each arm produced 6,000
samples (2,000 per seed). The generated samples were hash-frozen and committed before any detector or scoring ran.
The verdicts below are quoted from the three reports approved on 23 November 2026
(`eval/results/report_text_v1.4.2/`).

- **Main experiment, arm A (unprompted, the headline arm): "proto-features only".** Of the five jazz-related
  hypotheses (H1-H5), only H3, extended and jazz-type harmony, is supported. The share of beats carrying an extended
  chord is 0.137, against 0.0165 in the training corpus and 0.0652 in the strongest baseline (pitch-shuffled training
  pieces). But only 767 of the 6,000 samples were coherent enough to analyse: 12.8% of non-copy samples pass both
  coherence floors, against 84.7% for held-out real pieces. The excess harmony also comes with far more five-pitch-class
  sonorities (0.179 against 0.0482) and polytonal windows (0.133 against 0.00983) than the corpus has (descriptive
  metrics, not tested). This looks like
  dense, noisy texture, not jazz harmony.
- **Main experiment, arm B (prompted with the opening bars of pre-1910 marches, spirituals, hornpipes and reels, minstrel
  and parlour songs, and rags and cakewalks): "no elevation over its corpus and baselines".** It is the most coherent confirmatory arm (n = 1,968; 32.8%
  coherent), and none of its hypotheses is supported.
- **Main experiment, arm C (novelty-selected): "proto-features only".** None of H1-H5 is supported. H6 (coherent
  modernism) is supported, but the coherence criterion fails, so this does not count as coherent post-tonal drift.
- **Calibration (1890, no ragtime): the pipeline did not reinvent ragtime.** Arm A again shows "proto-features only"
  (H3 supported: 0.114 against 0.0224 in its corpus and 0.0931 in its best baseline; 887 of 6,000 samples analysed).
  Calibration B is "no" for every arm.
- **Score-only control (no prose):** descriptive only. 203 of 6,000 samples pass the coherence floors (3.4% of non-copy samples). It
  trained with 3.6 times fewer optimizer updates than `main1909`, so the comparison says nothing about what the prose
  adds.

**What this means.** Phase one is a null result from an instrument that was too weak. The models were under-trained:
every best checkpoint was the final step, with validation loss still falling. They wrote mostly incoherent
music. The one supported effect behaves like noise, and the pipeline failed the calibration task it would need to pass
before any positive main result could be believed. That does not show that a model "won't invent jazz". It shows
that this first setup could not answer the question. The verdicts are final for build v1.4.2, and v2 does not revise
them.

The listening panel in the original protocol (criterion S6) was not run, by the owner's decision of 23 November 2026.
Every phase-one verdict is the verdict without S6.

**Known issue.** One of arm B's 81 `main1909` prompts (the first 5 bars of James Scott's *Frog Legs Rag*, 1906) came
from a digital edition whose file names an arranger for the piano part. Phase one's screens did not read that field,
and whether the edition's notes differ from the 1906 print is unknown. That prompt started 75 of arm B's 6,000
samples (25 per seed), and the piece is 1 of the 825 `main1909` test pieces used in the held-out comparisons. Results,
verdicts and frozen files are unchanged. v2 extends its arranger-credit screen to phase one's records and excludes this one.

The original research plan and its review are in `research/pre1900-music-llm/REPORT.md` and `REVIEW.md`. Phase one's
pre-registration is `docs/PREREGISTRATION.md`, frozen at commit `8add256` on 22 November 2026, before any model
trained on the real corpus.

## v2: a redesigned second attempt

v2 was frozen at commit `4f61394` on 23 November 2026, before any v2 model trained (the model-size ladder included)
and before any v2 generation existed (`docs/v2/PREREGISTRATION.md`, `docs/v2/FREEZE.md`). It keeps phase one's
charter, cutoff, hypotheses, statistics and verdict wording. It changes the parts that made phase one's instrument
weak:

| Phase-one observation | v2 change |
|---|---|
| 30M parameters, 788 steps, every best checkpoint the last step | each model size gets its own token budget, chosen by branched cooldowns and a frozen 1% rule |
| the ladder picked 30M because every size got the same 206M tokens | a ladder of 30M, 100M and 250M parameters (500M only if 250M wins) |
| 3 training seeds | 5 training seeds and 5 baseline seeds |
| low coherence (12.8% in arm A against 84.7% for real pieces) | a pilot coherence gate: at least 50% of 500 pilot samples must be coherent and not copies, with one pre-declared remedy (double the budget and retrain once) |
| a 15,044-work training corpus | a larger corpus (20,314 training works) from a genre-blind sampling frame that targets no style |
| arm C's selection favoured pieces with 11-31 voices | coherence floor and voice bound applied before novelty ranking |
| no listening panel | S6-auto: automated judges, validated on real pieces first |

v2 also makes arm E confirmatory. Arm E is an iterated "generations" loop: 10 lineages over 4 generations, each
compared with a matched control loop and an n-gram lineage. Phase one's only supported headline hypothesis (arm A,
H3) is the named replication target. A positive v2 result would be reported as a second, redesigned attempt after a
null first one, side by side with phase one's verdicts, never in place of them.

**Amendments.** Six dated amendments are appended to the frozen text (`docs/v2/PREREGISTRATION.md`, section 18;
machine-readable overlay in `docs/v2/amendments.json`):

- A1 (23 Nov): a narrower, exclusion-only data rule, a dating-sample rule, and one arm E setting.
- A2 (23 Nov): a disclosure of the ladder's single-seed noise, with no rule change.
- A3 (24 Nov): judge 2's audio renderer changed to FluidSynth because of a measured defect.
- A4 (24 Nov): judge 1 is identified by its resolved model id, with a full re-run if the id changes.
- A5 (24 Nov): a split rule for newly added works.
- A6 (25 Nov): pins the data build, tokenizers and prompt lists. Its one rule change makes two criteria harder to
  pass.

All six predate any v2 generation. A2 was written while the first ladder run was training, before any of its
branches had reported.

**Public timestamps.** Two public GitHub gists record the SHA-256 of a manifest file that lists the SHA-256 of every
frozen pre-registration file. How to check both is explained in `docs/TIMESTAMPS.md`:

- On 24 November 2026 at 07:59:58 UTC, the first gist recorded `docs/FROZEN-HASHES-2026-11-24.txt`
  (`9f795c5a9336eaf6e4033eae6d81534bbf8ed05c1d803e709aa83d8f2ed80ff1`):
  https://gist.github.com/FavioVazquez/76f4537b0f565d0d60ce8fa1c71aa69c. That manifest covers the frozen files of
  phase one, v2 and Experiment C as they stood at their freeze commits. Those frozen bytes ship in
  `docs/frozen-2026-11-24/`.
- On 26 November 2026, the second gist recorded `docs/FROZEN-HASHES-2026-11-26.txt`, which covers the current files
  with their amendments.

The first gist predates the scoring of any v2 or Experiment C output. For phase one, whose results came earlier, it
shows only that the protocol has not changed since that date. v2's and Experiment C's frozen texts are exact byte
prefixes of their current files. Phase one's differs in one line: its first amendment replaced the placeholder
"(none yet)" under the Amendments heading. Every amendment is dated and published with its protocol.

**Build 10, the v2 data.** The v2 corpus is data build 10, frozen on 24 November 2026 and pinned by Amendment 6
(manifest SHA-256 `9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b`;
`data/reports/v2/BUILD_REPORT.md`, `data/build/v2/DATA_REPORT.md`). It starts from phase one's build and adds works,
excludes records, and corrects some tags and dates. No phase-one record changed split.

| Experiment | Phase one (v1.4.2) train / val / test works | v2 (build 10) train / val / test works |
|---|---|---|
| `main1909` | 15,044 / 691 / 825 | 20,314 / 932 / 1,109 |
| `calib1890` | 10,764 / 454 / 585 | 15,778 / 679 / 853 |

The new works come from PDMX, Mutopia, further Humdrum/kern collections and optical music recognition. New screens:

- arranger and credit wording, modern copyright notices, and re-scorings, all counted as later versions;
- stricter date rules: a composition year in 1895-1909 with no cited first publication now excludes the work, and a
  decade-uncertain date counts as the decade's last year;
- a split rule that keeps versions of the same work from landing on both sides of the train/held-out divide.

**Data audits.** The build went through ten runs and nine independent leakage audits, all on 24 November 2026
(`data/reports/v2/leakage_audits/`, `data/build/v2/LEAKAGE_AUDIT.md`). The audits and the evaluation lane's prompt
checks found:

- missed arranger credits;
- a work misdated to 1890;
- re-scorings;
- the *Frog Legs Rag* edition;
- a bug in the split rule's surname key, which kept "Scott Joplin" from matching "Joplin, Scott".

Each was fixed and the build re-run. Under the stopping rule, a later find is disclosed rather than rebuilt unless it
concerns post-cutoff dates or music, and a bug in a registered rule is always fixed. The final audit of build 10 reads "CLEAN" (all five checks pass, with minor notes). A later tokenizer audit found
inner-voice four-bar spans shared between training and held-out pieces. They were ruled not to be links under the
registered split rule, and are disclosed. As a stricter check, v2's criteria S2 and S4
must also pass on the held-out pieces with no such shared spans: 966 of 1,109 for `main1909` and 722 of 853 for
`calib1890`. The v2 tokenizers (one per experiment, 16,384 tokens, trained only on their own training split) and the
prompt lists (359 prompts) passed their audits (the prompt audits with notes, none an open defect).

**Judge validation.** The listening panel is replaced by automated judges that read or hear a piece and estimate when
it was written. They were tested on real, human-composed pieces before any generated piece was judged
(`eval/results/s6_gate_v2/`, `eval/v2/PUBLICATION.md`):

- **Judge 1** (a score-reading agent with frozen instructions, `.claude/agents/music-judge.md`, model
  `claude-opus-5-5`) passed in both experiments. It separated pre-1909 pieces from 1912-1935 jazz-family pieces with
  AUC 0.989 (`main1909`) and 0.988 (`calib1890`), against a bar of 0.85 (with a lower 95% bound of at least 0.75). It separated 1895-1909 rags and marches from
  later rags, blues and stride with AUC 0.915 and 0.912, against a bar of 0.70 (with a lower bound above 0.50). In the calibration set it separated
  rags from 1890-and-earlier pieces with AUC 0.974.
- **Judge 2** (the MAEST audio model) failed in both experiments, so S6-auto rests on judge 1 alone.

The rag sets are small (8 or 7 against 17 pieces, and 7 rags in the calibration set), so those tests have little
power.

**The ladder.** Before the main runs, a ladder of model sizes trains on phase one's data to choose v2's model size and
token budget by a frozen rule: a larger size or budget wins only if it lowers validation bits per byte by at least 1%.
Its result is in the v2 report: 100M parameters at the 1x budget.

## Experiment C: a calibration on an earlier change of style

A null result on jazz could mean that jazz was out of reach, or that this setup cannot move beyond its corpus at all.
Experiment C asks the same question on a transition that is thoroughly notated. A model trained only on music
dated to 31 December 1750 or earlier is tested for whether its music moves toward the style of 1760-1800, measured on
held-out real pieces by Mozart, Haydn, early Beethoven and their contemporaries.

- **Data.** The training set is 3,147 records from build v1.4.2. Works dated only by a composer's death in 1750 or
  earlier are admitted (1,164 records, Bach the main case), which departs from the main experiment's availability
  rule; a print-dated check is in its report (exploratory, no verdict attaches). There are 212 target pieces composed 1760-1800 (107 of them by Mozart), and
  the years 1751-1759 are a buffer that belongs to no set.
- **Markers.** Eight Classical-style markers were kept after a validation on real pieces showed that each separates
  the targets from the training corpus: Alberti bass, broken chords, drum bass, harmonic stasis, melodic accent
  contrast, parallel periods, half cadences, and cadential six-four chords. A ninth candidate failed and was dropped.
- **Freeze.** The protocol was frozen at commit `a208dc7` on 24 November 2026, before any Experiment C tokenizer,
  data preparation or model (`docs/expc/`). Two dated amendments followed: a wording correction, and analysis
  clarifications with one stricter choice.
- **Status.** Its main runs and analysis are final; the verdict is above and on [the results page](RESULTS-v2.md).

Experiment C is a calibration. Its result changes how the jazz result should be read, never the jazz verdict's
wording.

## v2 and Experiment C: results

The verdicts, in the wording frozen before any model trained. The full tables, the criteria and every disclosure are
on [the results page](RESULTS-v2.md).

- **v2 main experiment, arm A (unprompted, the headline arm):** "no elevation over its corpus and baselines". Phase
  one's was "proto-features only".
- **v2 main experiment, arm B:** "no elevation over its corpus and baselines"; **arm C:**
  "no elevation over its corpus and baselines".
- **v2 calibration (1890, no ragtime), arm A:** "no elevation over its corpus and baselines". Calibration B's success rule is not met (every remaining ragtime target supported, with S3 and S4), so the pipeline did not reinvent ragtime-like music in the pre-registered sense.
- **Replication target** (H3, extended harmony, main experiment arm A): not supported.
- **Experiment C, arm A:** "proto-Classical features (c_drum_bass)". Experiment C changes how the jazz result is
  read, never its wording.

As far as we know, this is the first experiment that trains a music model only on music written before a cutoff and
tests whether it moves toward a later style. The closest work, in text, is credited on the results page.

## Where it stands now

> **As of 2 December 2026:** We are trying to build a language model that invents jazz, trained only on music and writing from before 1910. Phase one, the first attempt, showed "proto-features only": one jazz-related trait (richer chords) rose, not enough to count, and most of its pieces did not hold together (12.8% coherent, against 84.7% of real pieces). v2, a larger second attempt, writes music that holds together far more often (77.3% coherent in the headline arm; real pieces 85.6%). Its verdict, in the wording frozen before it was run: "no elevation over its corpus and baselines". No jazz trait rose enough to count, so it is not there yet, and its 1890 ragtime check did not pass either. Experiment C, a calibration with a 1750 cutoff aimed at the Classical style, found "proto-Classical features (c_drum_bass)": one Classical marker rose in its headline arm. A third attempt is in preparation; before it runs, we will pre-register what would count as inventing jazz. Every table is on
> [the results page](/writeup/public/RESULTS-v2.md).

v2 ran in this order:

1. The model-size ladder.
2. A frozen rule picked the model size and token budget.
3. The pilot was trained and sampled, and the pilot coherence gate was run. Its result was published as one line: pass or
   fail, the share, and the bar of 0.50.
4. The main v2 runs: 5 seeds each for `main1909`, `calib1890` and the score-only control.
5. Experiment C, trained in the gaps between v2's runs.

The pilot coherence gate (stage 3) passed: "Pilot coherence gate: PASS. 0.764 of the 500 pilot samples are coherent
and not copies (bar 0.50)." (`eval/v2/PILOT-GATE.md`)

## What comes later

- **v2 reports.** Arm E's report and the scale check, each when it is final. The pilot's samples and arm E's
  early-generation pools stay unseen until every report they could inform is final. v2's generated samples follow
  after launch, once the samples the copy check disqualified have been removed and their text lines have been checked for overlap with the text corpus.
- **The paper,** after review.

## How we keep it honest

- **Frozen pre-registration.** Hypotheses, detectors, baselines, statistics and verdict wording are fixed and
  committed before the models they judge are trained. Changes are appended as dated amendments and never edited in
  place, and a public fingerprint records the frozen files.
- **No peeking.** Detectors and judges run only on generations that have been frozen and hash-committed, and they
  never rank, filter or steer what the model produces or trains on. v2's pilot samples are
  never rendered or listened to before the reports are final.
- **We know the answer; the model must not.** No pretrained weights or tokenizers are used. Every corpus build,
  tokenizer and prompt set is audited for anything dated after the cutoff.
- **Failure is a valid result.** If the models produce only pre-1910 music, that is the finding, and it is reported
  the same way. Phase one's null is published as it came out.

<p align="center"><b>English</b> · <a href="README.es.md">Español</a></p>
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/readme/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/readme/hero-light.svg">
    <img alt="musictheory: one printed line of real music from 1591 to 1909, its paper changing with each era of printing, ends at a red double bar on 31 December 1909; after it, the sky of the 15,044 scores the model learned from. Could a language model trained only on music and writing from before 1910 invent jazz? We built one from scratch to find out." src="assets/readme/hero-light.svg" width="100%">
  </picture>
</p>

We are trying to build a language model that invents jazz, trained only on music and writing from before 1910. Phase one showed "proto-features only": one jazz-related trait (richer chords), not enough to count, and most of its pieces did not hold together (12.8% coherent; real pieces 84.7%). v2, a larger second attempt, writes music that holds together far more often (77.3%; real pieces 85.6%). Its verdict, in the wording frozen before it ran: "no elevation over its corpus and baselines". No jazz trait rose enough to count, so it is not there yet. Experiment C, a calibration with a 1750 cutoff, found "proto-Classical features (c_drum_bass)": one Classical marker rose. A third attempt is in preparation.


<!-- showreel -->
https://github.com/user-attachments/assets/cccd772c-b172-451b-ab10-bc258c9133af

<p align="center"><sub>The short film (128 seconds, with sound): records from 1906 to 1925 (the United States Marine Band, Sousa's Band, the Original Dixieland Jass Band, Mamie Smith, King Oliver's Creole Jazz Band, Bessie Smith with Louis Armstrong); scores by Schubert, Chopin, Cervantes and Bach and <i>Roll, Jordan, Roll</i> (Slave Songs of the United States, 1867; Marcus Brinkmann's 2007 digital edition, CC BY-SA 2.0 or later), played by the project's studio; archival film from the Library of Congress and the National Archives; and two pieces by the project's model, research output: a phase-one sample (not picked for quality) and v2's piece (gen-v2-main1909-A-s0 sample s100000, chosen in advance by its protocol for illustration). Narration: a synthetic voice (Supertonic, OpenRAIL-M), made with showtime (github.com/FavioVazquez/showtime). Every recording, score, picture and film clip in the film, with its licence: <a href="assets/films/musictheory-short-v39-credits.txt">the film's credits</a>. Full quality: <a href="https://github.com/FavioVazquez/musictheory/releases/download/films/musictheory-short-v39.mp4">musictheory-short-v39.mp4</a> (GitHub Release). The film is released under CC BY-SA 4.0.</sub></p>
<!-- /showreel -->
<p align="center"><sub>More films: <a href="https://github.com/FavioVazquez/musictheory/releases/download/films/course-short.mp4">The course, short film (2:03)</a> (MP4, 69 MB, CC BY-SA 4.0, <a href="assets/films/course-short-credits.txt">credits</a>. Narration: a synthetic voice (Supertonic, OpenRAIL-M), made with showtime (github.com/FavioVazquez/showtime)); <a href="https://github.com/FavioVazquez/musictheory/releases/download/films/course-long.mp4">The course, long film (10:28)</a> (MP4, 336 MB, CC BY-SA 4.0, <a href="assets/films/course-long-credits.txt">credits</a>. Narration: a synthetic voice (Supertonic, OpenRAIL-M), made with showtime (github.com/FavioVazquez/showtime)); <a href="https://github.com/FavioVazquez/musictheory/releases/download/films/musictheory-long.mp4">The long film (narrated)</a> (MP4, 571 MB, CC BY-SA 4.0, <a href="assets/films/musictheory-long-credits.txt">credits</a>. Narration: a synthetic voice (Supertonic, OpenRAIL-M), made with showtime (github.com/FavioVazquez/showtime)).</sub></p>
<!-- youtube -->
<!-- /youtube -->

<p align="center">
  <a href="LICENSE"><img alt="licence: MIT" src="assets/readme/badges/license.svg" height="24"></a>
  <a href="#how-it-works"><img alt="trained from scratch" src="assets/readme/badges/scratch.svg" height="24"></a>
  <a href="#frozen-protocols-and-how-to-check-them"><img alt="protocol: pre-registered" src="assets/readme/badges/prereg.svg" height="24"></a>
  <a href="docs/INTENT.md"><img alt="cutoff: 31 December 1909" src="assets/readme/badges/cutoff.svg" height="24"></a>
  <a href="eval/frozen/"><img alt="outputs: frozen before scoring" src="assets/readme/badges/frozen.svg" height="24"></a>
</p>

<h3 align="center">Small language models, trained from scratch on music written before 1910,<br>and a frozen test of whether anything like jazz comes out.</h3>

<p align="center">
Every score and every word the model learns from is dated before 31 December 1909. No pretrained weights, no
pretrained tokenizer, no later music, not even the word for what came next. The hypotheses, tests and verdict rules
were frozen in git before any model wrote a note. Then we listen. Failure is a valid result.
</p>

<p align="center"><b>Built in public.</b> The site, the code, the frozen protocols and the results of phase one, v2 and
Experiment C are live; a third attempt is in preparation.</p>

<p align="center">
  <a href="#where-it-stands"><b>Where it stands</b></a> ·
  <a href="#the-question-and-the-result"><b>The question</b></a> ·
  <a href="#three-ways-in"><b>Three ways in</b></a> ·
  <a href="#how-it-works"><b>How it works</b></a> ·
  <a href="#frozen-protocols-and-how-to-check-them"><b>Frozen protocols</b></a> ·
  <a href="#reproduce"><b>Reproduce</b></a> ·
  <a href="#credits"><b>Credits</b></a> ·
  <a href="#the-paper"><b>Paper</b></a> ·
  <a href="https://faviovazquez.github.io/musictheory/"><b>Site</b></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

## Where it stands

> > **As of 2 December 2026:** We are trying to build a language model that invents jazz, trained only on music and writing from before 1910. Phase one, the first attempt, showed "proto-features only": one jazz-related trait (richer chords) rose, not enough to count, and most of its pieces did not hold together (12.8% coherent, against 84.7% of real pieces). v2, a larger second attempt, writes music that holds together far more often (77.3% coherent in the headline arm; real pieces 85.6%). Its verdict, in the wording frozen before it was run: "no elevation over its corpus and baselines". No jazz trait rose enough to count, so it is not there yet, and its 1890 ragtime check did not pass either. Experiment C, a calibration with a 1750 cutoff aimed at the Classical style, found "proto-Classical features (c_drum_bass)": one Classical marker rose in its headline arm. A third attempt is in preparation; before it runs, we will pre-register what would count as inventing jazz. Every table is on
> > [the results page](/writeup/public/RESULTS-v2.md).
>
> v2 ran in this order:
>
> 1. The model-size ladder.
> 2. A frozen rule picked the model size and token budget.
> 3. The pilot was trained and sampled, and the pilot coherence gate was run. Its result was published as one line: pass or
>    fail, the share, and the bar of 0.50.
> 4. The main v2 runs: 5 seeds each for `main1909`, `calib1890` and the score-only control.
> 5. Experiment C, trained in the gaps between v2's runs.
>
> The pilot coherence gate (stage 3) passed: "Pilot coherence gate: PASS. 0.764 of the 500 pilot samples are coherent
> and not copies (bar 0.50)." (`eval/v2/PILOT-GATE.md`)

The full status page, with phase one's results and what v2 and Experiment C changed:
[writeup/public/STATUS.md](writeup/public/STATUS.md).

**Live now**

- **The site** ([https://faviovazquez.github.io/musictheory/](https://faviovazquez.github.io/musictheory/)), in English and Spanish: the listening course (14 chapters, from the
  first operas around 1600 to the first jazz records of the 1920s, with a glossary and the 9-lesson Reading music track), the atlas of
  phase one's 15,044 training scores, and the experiment pages.
- **Phase one, complete.** Its protocol, its frozen outputs, the code that scored them, and the ten samples the
  pre-registration fixes (research output, not picked for quality).
- **All the code.** Data pipeline, models, evaluation, studio, course and site, with the Claude Code harness that ran
  the project.
- **The frozen protocols** for phase one, v2 and Experiment C, with the hashes to check them against.

**Also final**

- **v2:** larger models on data v2, automated listening judges and the phase-two loop (arm E). Final: music far more
  coherent than phase one's (77.3% against 12.8%); verdict "no elevation over its corpus and baselines"; not there yet.
- **Experiment C:** the same method with a 1750 cutoff, as a positive control. Final: "proto-Classical features
  (c_drum_bass)"; one Classical marker rose in its headline arm.

Both protocols were frozen before any of their models existed, and their outputs were frozen before they were scored.
Their results: [writeup/public/RESULTS-v2.md](writeup/public/RESULTS-v2.md) (v2) and the status page (Experiment C).

**Coming later**

- The third attempt, now in preparation. Before it runs, what would count as inventing jazz is pre-registered.
- The paper and the final write-up.
- The open-only build profile (below).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

## The question and the result

Jazz did not come from nowhere. Around 1900 musicians mixed what was already in the air: ragtime, marches and
brass bands, spirituals, Creole and Caribbean dance rhythms, hymns and European harmony. If a model learns only from
that air, can it mix it the same way, or does it only make more of what it learned from? The charter is
[docs/INTENT.md](docs/INTENT.md).

| Experiment | Question | Protocol | Result |
|---|---|---|---|
| Phase one: `main1909` and the `calib1890` calibration | Does a model cut off at 1909 write anything post-1909-like? Can one cut off at 1890 reinvent ragtime? | [docs/PREREGISTRATION.md](docs/PREREGISTRATION.md) | Final: "proto-features only"; most pieces incoherent (12.8% against 84.7% for real pieces): an instrument too weak to answer ([status](writeup/public/STATUS.md#phase-one-final-results)) |
| v2: larger models, data v2, automated listening judges, the phase-two loop (arm E) | The same question, redesigned after phase one | [docs/v2/PREREGISTRATION.md](docs/v2/PREREGISTRATION.md) | Final: music far more coherent than phase one's (77.3% against 12.8%); verdict "no elevation over its corpus and baselines"; not there yet |
| Experiment C: cutoff 1750 | Can it reach the Classical style? (a positive control) | [docs/expc/PREREGISTRATION.md](docs/expc/PREREGISTRATION.md) | Final: "proto-Classical features (c_drum_bass)"; one Classical marker rose in its headline arm |

**Phase one, in one paragraph.** Three seeds of a 33.6M-parameter model trained for 788 steps (206.6M tokens) on
the `main1909` split of data build v1.4.2: 15,044 works and 11,667,069 notes. Each arm wrote 6,000 samples, which
were hash-frozen before any detector ran. The unprompted arm A reached the verdict "proto-features only". Of the
five jazz-related hypotheses, only H3 (extended, jazz-type harmony) was supported: 0.137 of beats carried an
extended chord, against 0.0165 in the training corpus and 0.0652 in the strongest baseline. But only 12.8% of its
non-copy samples passed both coherence floors, against 84.7% of held-out real pieces, and the extra harmony came
with far more dense, clashing sonorities, which looks like noisy texture rather than jazz harmony. Arm B, prompted
with the opening bars of pre-1910 marches, spirituals, hornpipes and reels, minstrel and parlour songs, and rags
and cakewalks, showed "no elevation over its corpus and baselines". Arm C, novelty-selected,
was again "proto-features only". The 1890 calibration did not reinvent ragtime. So phase one is a null result from
an instrument that was too weak: every best checkpoint was the final step, with validation loss still falling. It
does not show that a model "won't invent jazz"; it shows that this first setup could not answer the question. The
verdicts are final for build v1.4.2, without the listening panel (S6), which the owner decided on 23 November 2026
not to run; v2 does not revise them. v2, the larger second attempt, then wrote far more coherent music (77.3%), but
still without a jazz trait rising enough to count. Full reading:
[writeup/public/STATUS.md](writeup/public/STATUS.md). Reports:
[eval/results/report_text_v1.4.2/](eval/results/report_text_v1.4.2/).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

## Three ways in

The site is the home page's line, which plays the opening bars of sixteen open pieces from 1591 to the double bar of
31 December 1909 and then what the model wrote, and three doors.

<table>
<tr>
<td width="33%" valign="top"><a href="https://faviovazquez.github.io/musictheory/listen/"><img src="assets/readme/shots/listen.jpg" width="100%" alt="Listen: the cover of chapter 11, From ragtime to jazz, 1895 to 1917, with a 1907 portrait of Scott Joplin, a button to play the Maple Leaf Rag, and the chapter's timeline over a paper strip of the rag's notes that stops at the red line of 31 December 1909."></a><br><b><a href="https://faviovazquez.github.io/musictheory/listen/">Listen</a></b><br><sub>A listening course in 14 chapters, from the first operas, around 1600, to the first jazz records of the 1920s, one stretch of the line at a time. A companion track, <a href="https://faviovazquez.github.io/musictheory/listen/reading/">Reading music</a>: 9 short lessons in reading a score, with Bach, Mozart, Beethoven and Chopin. Its practice panel, <a href="https://faviovazquez.github.io/musictheory/listen/reading/basics/">Practice reading</a>, drills reading in the browser: notes on the treble, bass and grand staff, key signatures, and the rhythm of a bar tapped against the click, answered on screen, from the computer keyboard or a MIDI keyboard. Progress is kept in that browser only.</sub></td>
<td width="33%" valign="top"><a href="https://faviovazquez.github.io/musictheory/explore/"><img src="assets/readme/shots/explore.jpg" width="100%" alt="Explore: The world of 1909, a star map of the 15,044 pieces the model learned from, 5,118 of which can be played, with labelled clusters by century, Joplin's rags and the tunes of Ryan's Mammoth, a line asking whether our language model could invent jazz, and a search and filter bar along the bottom."></a><br><b><a href="https://faviovazquez.github.io/musictheory/explore/">Explore</a></b><br><sub>All 15,044 scores, placed by what their notes do. Search, hear any open one, follow a composer.</sub></td>
<td width="33%" valign="top"><a href="https://faviovazquez.github.io/musictheory/experiment/"><img src="assets/readme/shots/experiment.jpg" width="100%" alt="Experiment: the question Could a language model trained only on music and writing from before 1910 invent jazz?, above a chart of every score in the corpus by year, from 1500 to 1909, and, past a red line, the first notes the model wrote, in vermilion."></a><br><b><a href="https://faviovazquez.github.io/musictheory/experiment/">Experiment</a></b><br><sub>The model, the cutoff, the rules frozen before looking, and what it wrote.</sub></td>
</tr>
</table>

Notation and audio on the site come only from openly licensed encodings. The others appear as a title, a date and a
link to their source.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

## How it works

<p align="center"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/diagrams/pipeline-dark.svg">
  <img alt="How musictheory works: a corpus of 15,044 dated scores and period writing; the cutoff at 31 December 1909; a model trained from scratch; a protocol frozen in git before any output; pre-registered statistics and blind score-reading judges assess the outputs. A null result is reported the same way as a positive one." src="assets/readme/diagrams/pipeline-light.svg" width="100%">
</picture></p>

1. **Corpus** ([data/](data/)). Scores and period writing about music, each with a date and a reason for the date.
   [DATA_LICENSES.md](DATA_LICENSES.md) lists every source and its licence.
2. **Cutoff.** Nothing dated after 31 December 1909 goes in, and a leakage audit looks for later knowledge hiding in
   text, metadata and prompts.
3. **Model** ([model/](model/)). Small GPT-style language models written for this project (nanoGPT's design with
   Llama-style updates), trained from random weights, with a BPE tokenizer trained only on the corpus. No pretrained
   weights or tokenizers of any kind ([docs/provenance.md](docs/provenance.md)).
4. **Frozen protocol** ([docs/](docs/)). Hypotheses, metrics, statistics and verdict wording were frozen in git
   before the data, models or generations they govern existed.
5. **Judges** ([eval/](eval/)). Pre-registered detectors and statistics compare the outputs with the model's own
   corpus and with baselines, and blind score-reading judges date and describe excerpts without knowing where they
   came from.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

## Frozen protocols and how to check them

The files below are published byte-identical to the frozen versions. Amendments were appended after the frozen
text, never inserted, so the first *N* bytes of a file still hash to the recorded value:

```bash
head -c N docs/PREREGISTRATION.md | sha256sum
```

| File | sha256 at freeze | Command that reproduces it |
|---|---|---|
| `docs/PREREGISTRATION.md` | `4ce8c02de8969331a2cec77435ce46444a78fff7434c359d04fae21b3f9782e7` | `{ head -c 41681 docs/PREREGISTRATION.md; printf '(none yet)\n'; } \| sha256sum` |
| `docs/prereg.json` | `27bc230e2595156018f7efde608165aec3caa000c9f387c828b6cbe857c686d6` | `sha256sum docs/prereg.json` |
| `data/build/v1.4.2/manifest.json` | `e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21` | `sha256sum data/build/v1.4.2/manifest.json` |
| `docs/v2/PREREGISTRATION.md` | `a8ab4d211fc63b1323a2a571b33c5dd199d585a397dc6ded9275a4b777204bae` | `head -c 76655 docs/v2/PREREGISTRATION.md \| sha256sum` |
| `docs/v2/prereg.json` | `dbae70004caad11dc94416ab882fc0a7fc3a6d9bdcff253cf651133451f465ba` | `sha256sum docs/v2/prereg.json` |
| `docs/v2/power.json` | `c48bc55a8477d4d56009df3facb42ce43a317b1bcbcc46344dd7102e9ffab1a7` | `sha256sum docs/v2/power.json` |
| `.claude/agents/music-judge.md` | `458fb4a9d5e328fcf6235451a448983b8bbbf67faba31c54f783c8176c33803b` | `sha256sum .claude/agents/music-judge.md` |
| `docs/v2/A4-RULE.md` | `e631adcbacb08fc33d4b5122234e4e57d2ce4ed90cb3265b3264550e2c9e793a` | `sha256sum docs/v2/A4-RULE.md` |
| `docs/expc/PREREGISTRATION.md` | `53cd52bd502d56866e60315fb14aae2308aeb175bdb449f5e5ada1cea1cb0776` | `head -c 29593 docs/expc/PREREGISTRATION.md \| sha256sum` |
| `docs/expc/prereg.json` | `76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162` | `sha256sum docs/expc/prereg.json` |
| `experiment_c/data/build/c1750-v1/manifest.json` | `5276c16acfcacf791f841675ac24bbc50ee4ab7ec26632d5bf82c0f420bf201f` | `sha256sum experiment_c/data/build/c1750-v1/manifest.json` |
| `docs/FREEZE.md` | `0f92edc1e465d07ddb9ce67503441c87632053511e54befd6e40bd988f027286` | `sha256sum docs/FREEZE.md` |
| `docs/v2/FREEZE.md` | `698c95405081238803e61e670c5fa7025f2ed5dd9e71b5e2496b722579fe277a` | `sha256sum docs/v2/FREEZE.md` |
| `docs/expc/FREEZE.md` | `e6247520e26af07f2c6cb121d4e613df17300111c190d46862c06ea03b2c4d52` | `sha256sum docs/expc/FREEZE.md` |
| `docs/PREREGISTRATION.md` | `e26be1fdd15744bd49d3bdc3046e7add8ad3c5ca4fcd371c5c916cfd90c27531` | `sha256sum docs/PREREGISTRATION.md` |
| `docs/v2/PREREGISTRATION.md` | `d7aaa920f08e272f4c9b34284ef6a1c299f848dcde674432b3f5441067e418d3` | `sha256sum docs/v2/PREREGISTRATION.md` |
| `docs/v2/amendments.json` | `7c3fd1c98a0d23165810eda89fef97bf86db38ba5e5d743e1487b0b80d45afe9` | `sha256sum docs/v2/amendments.json` |
| `eval/v2/frozen_numbers.json` | `1e0dc169e8626852c3ab8ffa83bd2a71653ce54a2f5cc4782944ccaaa1e97274` | `sha256sum eval/v2/frozen_numbers.json` |
| `docs/expc/PREREGISTRATION.md` | `ab73c4f9eed3767ab906b47634d58864329564c15fd5f2c07c4036eaaef3073d` | `sha256sum docs/expc/PREREGISTRATION.md` |
| `data/build/v2/LEAKAGE_AUDIT.md` | `b7501c17eebaf1d28443903a13b37273e3a404108c631c0cfd97ba3256a2d9e8` | `sha256sum data/build/v2/LEAKAGE_AUDIT.md` |
| `data/build/v2/manifest.json` | `9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b` | `sha256sum data/build/v2/manifest.json` |
| `data/reports/v2/BUILD_REPORT.md` | `c02ca2344f49c6801ea6c507cfffc77a090bb5106947d0a0a0350a80e8ab0113` | `sha256sum data/reports/v2/BUILD_REPORT.md` |
| `data/reports/v2/FRAME.md` | `bad31d2733d0051dec53a677f3d3c37fab13ff46d5f1c171c654c8b1fab0fa10` | `sha256sum data/reports/v2/FRAME.md` |
| `data/reports/v2/frame/sample.csv` | `ba38db485fe31e4199a1b17abdbfbdc865d4cc00a46f0183b896035fb215202c` | `sha256sum data/reports/v2/frame/sample.csv` |
| `data/reports/v2/heldout_train_spans_calib1890.json` | `edcb0f84f6f86db839b470a7eb0edb61de06b4a26f89c9ebfd82c3efe7376ec2` | `sha256sum data/reports/v2/heldout_train_spans_calib1890.json` |
| `data/reports/v2/heldout_train_spans_main1909.json` | `c33ca8f589172ff1da12143f133064e0aff0aefab9ea2e0e052fe659626f60a7` | `sha256sum data/reports/v2/heldout_train_spans_main1909.json` |
| `data/reports/v2/split_policies.json` | `43c088f64a04990713424fca84b65e49b70e28982b198ace1096051560287527` | `sha256sum data/reports/v2/split_policies.json` |
| `eval/prereg.json` | `27bc230e2595156018f7efde608165aec3caa000c9f387c828b6cbe857c686d6` | `sha256sum eval/prereg.json` |
| `eval/prompts/v2/B0_calib1890.jsonl` | `d826b8f5c5dfa18822c387631641add0cd91f068f7e8df66949e2251cf12f340` | `sha256sum eval/prompts/v2/B0_calib1890.jsonl` |
| `eval/prompts/v2/B0_main1909.jsonl` | `84c885420934b35562682941382eebad726ebd7a5e1362025a70c73b18bd15aa` | `sha256sum eval/prompts/v2/B0_main1909.jsonl` |
| `eval/prompts/v2/B_calib1890.jsonl` | `6485663a0ab697c8f726722c7d217a1b01531904ccbf246e431c084b995ca8a4` | `sha256sum eval/prompts/v2/B_calib1890.jsonl` |
| `eval/prompts/v2/B_main1909.jsonl` | `135b69502993068201cb9639d1a8630fd0be2855dcd0db212d9d32c0d0f8f55f` | `sha256sum eval/prompts/v2/B_main1909.jsonl` |
| `eval/results/baserates_v2/section5_v2.json` | `5483d22ac5058b7dd8bf8b5d49959d66077114fe47725c51af5dfd487ec7c8af` | `sha256sum eval/results/baserates_v2/section5_v2.json` |
| `eval/results/baserates_v2/section5_v2.md` | `a3e6408663d0733744e3ccb2a831e874f006716399449caa18e5ad69f7e5e053` | `sha256sum eval/results/baserates_v2/section5_v2.md` |
| `eval/src/mtjudge/vendor/feature_extraction_maest.py` | `a8734c24b8df09410aad3d33897ad5ee2484ab0909b2050e9e857289022d0162` | `sha256sum eval/src/mtjudge/vendor/feature_extraction_maest.py` |
| `eval/v2/PREREGISTRATION.md` | `a8ab4d211fc63b1323a2a571b33c5dd199d585a397dc6ded9275a4b777204bae` | `head -c 76655 eval/v2/PREREGISTRATION.md \| sha256sum` |
| `eval/v2/audits/prompt_lists_v2_build10.md` | `364e86f041c12fed529f217dc949f79831840a9c0db0d459a1abed606507f36e` | `sha256sum eval/v2/audits/prompt_lists_v2_build10.md` |
| `eval/v2/audits/prompt_tags_v2_build10.md` | `0a23d21e269ff58dc6d6d7fd58c1c1c83105d407d9b52d838abfac0f0820bef9` | `sha256sum eval/v2/audits/prompt_tags_v2_build10.md` |
| `eval/v2/power.json` | `c48bc55a8477d4d56009df3facb42ce43a317b1bcbcc46344dd7102e9ffab1a7` | `sha256sum eval/v2/power.json` |
| `eval/v2/prereg.json` | `dbae70004caad11dc94416ab882fc0a7fc3a6d9bdcff253cf651133451f465ba` | `sha256sum eval/v2/prereg.json` |
| `experiment_c/PREREGISTRATION.md` | `53cd52bd502d56866e60315fb14aae2308aeb175bdb449f5e5ada1cea1cb0776` | `head -c 29593 experiment_c/PREREGISTRATION.md \| sha256sum` |
| `experiment_c/prereg.json` | `76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162` | `sha256sum experiment_c/prereg.json` |
| `experiment_c/results/split/ids_buffer.txt` | `f04d9ff91bc6ab0cf62cbf52162f1463b2267336094dff5fc6e846039dea2591` | `sha256sum experiment_c/results/split/ids_buffer.txt` |
| `experiment_c/results/split/ids_c_test.txt` | `005ef0d20eb94ea432c8f846dbcbbe5902b821682f229c14edc39a9a8a647bc3` | `sha256sum experiment_c/results/split/ids_c_test.txt` |
| `experiment_c/results/split/ids_c_train.txt` | `fef63ba3ef559de80f9c40d58657cfb4907336a1111aad583bad819d23ac727c` | `sha256sum experiment_c/results/split/ids_c_train.txt` |
| `experiment_c/results/split/ids_c_val.txt` | `cd12c37c30d7408bda66a6218819bc3547395a9db5c71151f9a06bf7c72453c8` | `sha256sum experiment_c/results/split/ids_c_val.txt` |
| `experiment_c/results/split/ids_target.txt` | `df8f4ee8d32139c7fa9f9420dca0dd1f126dbecf88152e73af6036ad627be16b` | `sha256sum experiment_c/results/split/ids_target.txt` |
| `model/tokenizers/v2/LEAKAGE_AUDIT.md` | `b696c2be7e2683319f394bb74de3d100d7f66ebbf3c060bbc0a9aa362540e0f3` | `sha256sum model/tokenizers/v2/LEAKAGE_AUDIT.md` |
| `model/tokenizers/v2/SHA256SUMS` | `5700cce0e2230a5d7b9a10e839ed25205793b4b8ce9bac4f2daf6640ec0e9a55` | `sha256sum model/tokenizers/v2/SHA256SUMS` |
| `model/tokenizers/v2/calib1890/tokenizer.json` | `d1c0d8bf085bf5ec7ac822d7737c9c91a3b6354f7dfe442bf5343c432533482f` | `sha256sum model/tokenizers/v2/calib1890/tokenizer.json` |
| `model/tokenizers/v2/calib1890/tokenizer.meta.json` | `f64aed63094340335d0b9dc187712d2af0ec073671e9dd846de6549eb998ed9c` | `sha256sum model/tokenizers/v2/calib1890/tokenizer.meta.json` |
| `model/tokenizers/v2/main1909/tokenizer.json` | `645c3738bcbb955df39462e76f04c512764fd7f57cb3873129c4f74b0963fc8c` | `sha256sum model/tokenizers/v2/main1909/tokenizer.json` |
| `model/tokenizers/v2/main1909/tokenizer.meta.json` | `2a96fded027bb6fad65cc4a79a5198ee00960884d08d67d34d7741bdc6d42f2a` | `sha256sum model/tokenizers/v2/main1909/tokenizer.meta.json` |
| `studio/tests/fixtures/results-demo/prereg.json` | `27bc230e2595156018f7efde608165aec3caa000c9f387c828b6cbe857c686d6` | `sha256sum studio/tests/fixtures/results-demo/prereg.json` |

The protocols were fingerprinted in public three times, from the owner's GitHub account: on
[24 November 2026](https://gist.github.com/FavioVazquez/76f4537b0f565d0d60ce8fa1c71aa69c), on
[26 November 2026](https://gist.github.com/FavioVazquez/1dae6766edbe1ae7d4ff4ba26e2bc967) and on
[30 November 2026](https://gist.github.com/FavioVazquez/e4b6ce3d0e0f3910c2268fd4ef0f035c), after v2's Amendment 7.
Each gist holds the sha256 of a manifest in `docs/` that lists the sha256 of every frozen file.
[docs/TIMESTAMPS.md](docs/TIMESTAMPS.md) says how to check all three, including the frozen bytes in
`docs/frozen-2026-11-24/`:

```bash
sha256sum docs/FROZEN-HASHES-2026-11-24.txt docs/FROZEN-HASHES-2026-11-26.txt docs/FROZEN-HASHES-2026-11-30.txt
```

The literature review the protocol cites as an input is published with it, together with the review that amends it
(the protocol reads "REPORT.md section 6 as amended by REVIEW.md"):
[research/pre1900-music-llm/REPORT.md](research/pre1900-music-llm/REPORT.md) and
[research/pre1900-music-llm/REVIEW.md](research/pre1900-music-llm/REVIEW.md). The project's other working notes are
held until the final results.

The phase-one freeze manifests in `eval/frozen/` are published with repository-relative checkpoint paths. For each
rewritten manifest, [eval/frozen/README.md](eval/frozen/README.md) lists both sha256s, the original and the
published one.

`eval/` keeps byte-identical working copies of the protocols (its code reads them); the export checks that they
equal the files in `docs/`, which are canonical. Files that a protocol cites by sha256 (the data build manifests,
the v2 data frame and its draw) are published byte-identical too, and the table above includes them.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

## Reproduce

Each of `data/`, `model/`, `eval/`, `studio/`, `course/`, `denoise/` and `experiment_c/vendor/model/` is its own
Python 3.12 [uv](https://docs.astral.sh/uv/) project:

```bash
cd eval && uv sync && uv run pytest -q
```

The studio renders audio with FluidSynth (a system package) and a SoundFont fetched by
`studio/scripts/fetch-soundfont.sh`.

[denoise](denoise/README.md): the 78 rpm surface-noise remover used for the course's restored records.

**The data is not included, and it is rebuildable.** The corpora are not in this repository and no trained weights
are published, because about half of the training works are under research-only or non-commercial licences.
[DATA_LICENSES.md](DATA_LICENSES.md) says, for every source, whether it may be redistributed and how to obtain it at
the pinned revision, and the build manifests under `data/build/` give the sha256 of every built file, so a rebuild
can be checked byte for byte.

**An open-only build profile is planned.** It will build the corpus from CC0, CC BY and public-domain sources only,
so that the corpus and any weights trained on it can be shared by anyone. It is not built yet; see "Coming later".
[DATA_LICENSES.md](DATA_LICENSES.md) marks which sources would qualify.

<details>
<summary><b>Repository layout</b></summary>

- `.claude/`: the generic Claude Code harness: agents, hooks, rules, skills
- `course/`: the course: sources of the pages under site/course/, asset list with licences
- `data/`: corpus build: source adapters, date and leakage filters, manifests, build reports
- `denoise/`: the 78 rpm surface-noise remover used for the course's restored records (fetches its weights by sha256)
- `design/`: the site's design: generators, board and concept page code, screenshots, fonts (OFL)
- `docs/`: charter (INTENT.md), frozen protocols, provenance
- `eval/`: detectors, baselines, statistics, report rendering; `eval/frozen/` holds the frozen pool manifests
- `experiment_c/`: Experiment C (cutoff 1750 calibration): its data derivation, vendored trainer and runs
- `model/`: tokenizer, from-scratch GPT, trainer, sampling, scoring
- `reels/`: the films' pre-fixed rule for which v2 piece they play (V2-SAMPLE-DRAW.md); the film build itself is not published
- `research/`: background research notes and the original research report
- `scripts/`: repository-wide helper scripts
- `site/`: the public website: page sources (site/hero/) and, at release, the built pages (GitHub Pages)
- `studio/`: rendered scores and audio for corpora, runs and results (the browsable side of the project)
- `writeup/`: the technical report

</details>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/readme/divider-dark.svg">
  <img alt="" src="assets/readme/divider-light.svg" width="100%">
</picture>

## How it was built

The project was run with [Claude Code](https://docs.anthropic.com/en/docs/claude-code): a director session and
parallel "lanes" (data, model, evaluation, Experiment C, studio, course, Reading music, design, the home page, the
denoiser, the Spanish translation, the films, the write-up and the release), with the owner deciding. The
harness is in [.claude/](.claude/): the agents (a leakage auditor, a fact-checker and the frozen listening judge),
the hooks, the lane rules and two skills. [CLAUDE.md](CLAUDE.md) is the project's instructions for Claude, with
placeholders for your own machine. The research and paper-writing skills used along the way are private and are not
published.

## Credits

- **Data.** Every training source, its licence and how to get it: [DATA_LICENSES.md](DATA_LICENSES.md). Recordings
  and images on the site: [CREDITS.md](CREDITS.md). Third-party code: [NOTICE](NOTICE).
- **The line in the header** draws the opening melodies of the sixteen open pieces on the home page's line, and the
  positions of the atlas's 15,044 scores. Its clef and key signature are glyphs of the Leipzig music font (Etienne
  Darbellay, Jean-Francois Marti, Laurent Pugin and Klaus Rettinghaus; SIL OFL 1.1, licence in
  [assets/readme/OFL-Leipzig.txt](assets/readme/OFL-Leipzig.txt)). The music it draws:

  - [pl-wnifc/humdrum-polish-scores](https://github.com/pl-wnifc/humdrum-polish-scores), CC BY 4.0: Gallus, Iacobus, *Regnum mundi* (1591); Zieleński, Mikołaj, *Ascendit Deus in iubilatione* (1611); Jarzębski, Adam, *19. Spandesa* (1627); Buchner, Philipp Friedrich, *O Dulcissime* (1656); Förster, Kaspar, *Sonata La Sidon* (1668); Szarzyński, Stanisław Sylwester, *Veni Sancte Spiritus* (1697); Moszkowski, Moritz, *Marche* (1896)
  - [musictheory/own: Breitkopf 371 Choralgesänge, No. 1](https://archive.org/details/bach-john-sebastian-371-vierstimmige-choral), CC BY 4.0: Bach, Johann Sebastian, *Aus meines Herzens Grunde* (1750)
  - [OpenScore/Lieder](https://github.com/OpenScore/Lieder), CC0 1.0: Thomas Arne, *A Favorite Glee* (1778); Ludwig van Beethoven, *Die Liebe des Nächsten (6 Lieder, Op.48, no. 2)* (1827); Frédéric Chopin, *Życzenie (Op.74, no. 1)* (1849); Georges Bizet, *Chanson d’avril (20 Mélodies, Op.21, no. 01)* (1875)
  - [OpenScore/StringQuartets](https://github.com/OpenScore/StringQuartets), CC0 1.0: Wolfgang Amadeus Mozart, *String Quartet in G major, K. 387* (1791)
  - brinkmann/slave-songs-1867, CC BY-SA 2.0+: Anonymous / traditional, *Roll, Jordan, roll.* (1867)
  - [pdmx-v9](https://zenodo.org/records/15571083), CC BY 4.0: Joplin, Scott, *Maple Leaf Rag* (1899)
  - [Mutopia Project](https://www.mutopiaproject.org/), Public domain: Joplin, Scott, *Solace* (1909)
  - The star positions: the atlas's map of the corpus, computed from the notes of each score.
  - `assets/readme/hero-dark.svg` is licensed CC BY-SA 4.0 (share-alike), because it draws notes from *Roll, Jordan, roll.* from brinkmann/slave-songs-1867 (CC BY-SA 2.0+ (Marcus Brinkmann 2007 digital edition)).
  - `assets/readme/hero-light.svg` is licensed CC BY-SA 4.0 (share-alike), because it draws notes from *Roll, Jordan, roll.* from brinkmann/slave-songs-1867 (CC BY-SA 2.0+ (Marcus Brinkmann 2007 digital edition)).

- **Screenshots and the showreel preview** show only openly licensed pieces and the model's research output
  (`assets/readme/shots/shots.json` lists them): Scott Joplin, *Maple Leaf Rag* (PDMX, CC BY 4.0; Mutopia, public
  domain) and *Solace* (Mutopia, public domain); Moritz Moszkowski, *Marche* (Polish music scores, CC BY 4.0); the
  Maple Leaf Rag cover is the Library of Congress's copy of the 1899 first edition (public domain). The showreel
  preview was captured silent from the site. The short film credits every record, score, picture and film clip it
  uses, with its licence, in [assets/films/musictheory-short-v39-credits.txt](assets/films/musictheory-short-v39-credits.txt);
  each other film's credits are beside it in `assets/films/`.
- **Type.** Newsreader and IBM Plex Mono on the site and in these images, with period faces in the home page's line
  (EB Garamond, IM Fell English, Bodoni Moda, Abril Fatface, Federant, Bigelow Rules), all under the SIL Open Font
  License; each font's licence ships beside it.
- **[showtime](https://github.com/FavioVazquez/showtime)** (MIT), the companion project: the studio's design
  tokens, single-file page export and synthesis loop are adapted from it. The short film was made with showtime,
  and some of its sound effects were synthesised with it; its full credits are in
  [assets/films/musictheory-short-v39-credits.txt](assets/films/musictheory-short-v39-credits.txt). The course's two films were made with showtime too ([short](assets/films/course-short-credits.txt), [long](assets/films/course-long-credits.txt)).

## The paper

Coming with the final write-up.

## Known issues

- `docs/expc/PREREGISTRATION.md` links to `../docs/INTENT.md`, which does not exist; the charter is
  [docs/INTENT.md](docs/INTENT.md). The file is frozen, so the link stays as it was.
- The frozen copies in `docs/frozen-2026-11-24/` keep their bytes, so their relative links still resolve from the
  files' original places (`docs/`, `docs/v2/`, `docs/expc/`). Follow those links from the current files instead.
- The three protocols still open with their drafting header: "(DRAFT for the director to freeze)" in the title and
  "Not frozen" in the status block. Each protocol keeps the text it had at its freeze commit, header included;
  amendments are appended (phase one's first also replaced its "(none yet)" placeholder). The exact frozen bytes are
  in `docs/frozen-2026-11-24/`. A protocol is fixed by its freeze commit, not by its header text. The public record
  is the SHA-256 manifest in the 24 November 2026 gist (the 26 and 30 November gists cover the amended files), explained in
  [docs/TIMESTAMPS.md](docs/TIMESTAMPS.md).
- Known issue (found 2026-11-24, after phase one): one main1909 arm B prompt came from a score with an arranger credit. Prompt B-main1909-rag_cakewalk-02 is the first 5 bars (4 plus a pickup) of James Scott's 'Frog Legs Rag' (1906), PDMX record pdmx:QmP459Gg8em3qE6QpfaoCogABdTCaPp16WSM2ZP41nUu4o, a v1.4.2 test record. Its MusicXML names an arranger (Jake Schembri) for the single piano part. Phase one's screens did not read that field. Whether this encoding's notes differ from the 1906 Stark print is unknown, since no comparison was made. The prompt started 75 of arm B's 6,000 main1909 samples (25 per seed, 1 of 81 prompts), and the record is one of the 825 main1909 test pieces in the held-out comparisons. Phase one's results, verdicts and frozen files are unchanged. v2 applies its arranger-creator screen to every record and excludes this one.
- Some cited sources did not answer the link check of 3 December 2026. The citations stay as written: they say
  where a fact came from. `brahms.ircam.fr` (Steve Reich, cited in the site's chapter "What came after") was down
  that day. The dated data report `data/reports/v2/frame/a3_kern/accounts_2026-11-23.txt` names two Humdrum hosts,
  `data.musicxml.humdrum.org` and `wiki.humdrum.org`, that did not answer.

## Licence

Code: MIT ([LICENSE](LICENSE)); prose, course text and generated art: CC BY 4.0 ([LICENSE-docs](LICENSE-docs)),
except media derived from CC BY-SA sources, which are CC BY-SA in the source's version (marked in
[CREDITS.md](CREDITS.md) and [DATA_LICENSES.md](DATA_LICENSES.md)). Third-party code:
[NOTICE](NOTICE). Data: [DATA_LICENSES.md](DATA_LICENSES.md). Recordings and images on the site:
[CREDITS.md](CREDITS.md).

## How to cite

If you use this work, please cite the repository (GitHub's "Cite this repository" button reads
[CITATION.cff](CITATION.cff)):

```bibtex
@misc{vazquez2026musictheory,
  author       = {V{\'a}zquez, Favio},
  title        = {musictheory: can a language model invent a musical genre?},
  year         = {2026},
  howpublished = {\url{https://github.com/FavioVazquez/musictheory}},
  note         = {Phase one, v2 and Experiment C final; a third attempt in preparation}
}
```

The paper, when it comes, will have its own citation.

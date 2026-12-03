# Calibrating the jury gate (2026-11-24)

The director asked whether the critic is calibrated. Each run below used a fresh critic with the same rubric, blind
to the makers, on shuffled 1440x900 screens. The key stays with the design lane
(`$TMPDIR/calib*-key.json`).

## Run 1: three screens

| Screen | Weighted |
|---|---|
| Oryzo, scroll frame (SOTM Apr 2026) | 7.10 |
| Ours, 1909 round 4 | 6.95 |
| Lando Norris, first frame (SOTY 2025) | 5.50 |

The Lando Norris frame was its loading screen, so that sample is flawed.

## Run 2: five screens, all mid-scroll content

| Screen | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Messenger (Developer SOTY 2025) | 8 | 6.5 | 9 | 6 | 7.55 |
| Oryzo (SOTM Apr 2026) | 8 | 6 | 8.5 | 8 | 7.50 |
| **Ours, cutoff round 4** | **7.5** | 7 | **8** | 7.5 | **7.45** |
| Ours, 1909 round 4 | 7 | 7 | 7.5 | 7 | 7.10 |
| Son Daven (SOTM Jun 2026) | 7.5 | 6.5 | 6.5 | 7 | 6.95 |

## Reading

- **The absolute gate is miscalibrated.** Award winners do not score 8 as stills under this critic. They average
  7.33 weighted, 7.83 on design and 8.0 on creativity.
- **Re-anchored per criterion,** so that the references average 8.5 (design +0.67, creativity +0.5):

  | | Design | Creativity | Result |
  |---|---|---|---|
  | Cutoff frame | 8.2 | 8.5 | **pass** |
  | 1909 frame | 7.7 | 8.0 | **fails on design** |

- **Caveats:**
  - only three references and one critic;
  - stills only;
  - a mid-transition frame lowered Oryzo's usability.

The re-anchored gate is the one used from here: a frame passes when its re-anchored design and creativity are 8 or
more. Motion is to be scored the same way, against reference frame sequences.

## The 1909 frame's misses (run 2 critic)

- dead space in the right half;
- the call to action reads as part of the cover print;
- an empty stretch of roll between the leader and the holes;
- a placeholder "Tempo" line.

The cutoff frame's misses:

- the bar touches the headline's full stop and the "after" label;
- two century colours are too alike.

## Run 3: round 5 frames with the same three references, reshuffled, fresh critic

| Screen | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.5 | 7 | 8.5 | 8 | 8.00 |
| Messenger | 8 | 6.5 | 8.5 | 5.5 | 7.40 |
| **Ours, 1909 round 5** | 7.25 | 7 | 7.5 | 7.5 | **7.25** |
| Ours, cutoff round 5 | 6.75 | 7 | 7.5 | 7 | 7.00 |
| Son Daven | 7 | 6.5 | 6.5 | 7 | 6.75 |

Re-anchored per criterion (the references average 8.5; design +0.67, creativity +0.67):

| | Design | Creativity |
|---|---|---|
| 1909 frame | 7.9 | 8.2 |
| Cutoff frame | 7.4 | 8.2 |

**Neither passes.** The 1909 frame misses design by 0.1.

## What the three runs show

- **One critic's noise is about ±0.75 a criterion.** The cutoff frame scored design 7.5 in run 2 and 6.75 in run 3,
  with only small changes between them. The references also moved: Oryzo went from 7.50 to 8.00.
- **Our frames now sit inside the reference range on every run.** They place above Son Daven (SOTM Jun 2026), and
  below Oryzo and Messenger, by 0.15 to 0.75.
- **A single-critic verdict this close to the line cannot decide a pass.** From here every gate uses three blind
  critics on the same shuffled set, averaged.

## Decision (director's rule of 2026-11-24)

- **Still under 8 after calibration, so polishing stills stops here.** The best frames (round 5) stand as the art
  direction.
- **The moment moves into motion with the home-hero lane.** The structural notes were sent to it.
- **The moving version will be scored blind,** as frame sequences beside the references' scroll sequences, by
  three critics averaged.
- **Then back to worlds I to IV,** with what the 1909 rounds taught.

# QA gate: course 28c0bef, one delta on 3ab79d7 (2026-11-27)

Design lane. The course's fixes for my 3ab79d7 sheet (9b123e1) in four commits:
- **16bde43:** CR8 and CR9.
- **7b67eff:** CR11, CR12, CR14 and CR15.
- **28c0bef:** CR13.
- **a699cfd:** a TEACHING record only.

The build also carries the studio's modules **80c1965** (its CR10 fix), copied from the course's git-ignored
work/modules.

## How it was gated

- **Build:** `git archive 28c0bef` with the course's public inputs (`out/_b_course_28c0bef.build.sh`). It is served on
  serve_range 8995, with 3ab79d7 on 8993 as the baseline. A 7b67eff build (modules caa90e5) sat in between, and was
  probed and captured to tell the course's changes from the module's.
- **Captures:** every chapter's open plan at 1440 and 390, plus ch 6 and ch 7 dark: 14 plans, about 3,000 captures.
- **Diff:** shift-proof diff against 3ab79d7. 1,223 captures have a new band of 12 rows or more.
  - Most come from ch 2, ch 6, ch 7 and ragtime-to-jazz, whose rewritten sentences (CR9, CR14) shift every later stop.
  - The rest are the Meanwhile rows in every chapter (CR13).
- **Hunt:** all 1,223 went to 42 blind hunts (L01–L27, D01–D15; the QA.md prompt verbatim, its dark paragraph for the
  dark batches). Every major a hunter called was checked against 3ab79d7.
- **Records:** `out/_audit/qa-course-28c0bef/` (`findings.md`, `hunt/reports.md`, `hunt/WAVES.txt`) and
  `out/_audit/qa-course-7b67eff/` (the probes).

## The claimed fixes, each by my own check

| Item | Verdict | Evidence |
|---|---|---|
| **CR8** dark-cover footnote marks | **Fixed** | Computed ink of `.cv-look sup` in dark mode, ch 5/6/7: oklch 0.17–0.20 on the light paper (3ab79d7: 0.93) (`qa-course-7b67eff/shot-cvlook.mjs`) |
| **CR9** demo counts | **Fixed** | Ch 6 and ch 7 now say "Two short pieces" and draw two (3ab79d7: "Three") |
| **CR11** guide form-bar letters | **Fixed** | `probe-strains.mjs`, 12 chapters × 1440/390/320: 0 cut, 0 touching (3ab79d7: 6 / 14) |
| **CR12** rail over the dates link | **Fixed** | `probe-railcover.mjs`, 12 chapters at 390, 0–900 px in 100 px steps: the link is on top at every step (3ab79d7: covered from 300 px in all 12) |
| **CR13** first Meanwhile card's border | **Fixed** | The BRIDGE cards at 1440 now draw dark border columns at x 288 and 515 (3ab79d7: only 516). The hunts of every chapter's Meanwhile report no border fault |
| **CR14** demo pointers | **Fixed** | The three sentences are rewritten ("The panel at the top of this scene…", twice in ch 6 and once in ch 7). No hunt found a pointer to nothing |
| **CR15** waveform label | **Fixed** | `probe-wvlabel.mjs`: every `.wv-l` starts or ends within 12 px of its own mark, at 1440 and 390 (3ab79d7 fails ch 6 "tune returns" and ch 7 "the orchestra flows") |
| **CR10** grand staff (studio modules 80c1965) | **Fixed as to the staff gap** | Ch 7 Mountain King tab at 1440: the treble and bass now stand apart (`pair-mk-score.png`) |

## New with this delta: one fault, from the studio's module

- **CR10 GL (studio's name):** every synced score strip now starts at the playhead at rest. At 1440 the clef, the
  brace and bar 1 sit about 280 px in, the strip's left part is blank, and the playhead's white glow washes the clefs.
  - Clef ink goes from 25 to 55–155 grey; the bass clef's dots read 71–126.
  - 3ab79d7 and 7b67eff (modules caa90e5) are pixel-identical in that box; 28c0bef (modules 80c1965) differs by up to 205
    levels (`pair-lb-043-strip.png`).
  - The hunts saw it on late-baroque at 1440 and 390, and ch 6 and ch 7 show the same start. The studio's kit catches it on
    Maple Leaf only, so its check is narrower than the fault.
  - Sent to the studio and the course. **The studio's fix is 705de39** (modules only, on top of 80c1965): it puts the clef back
    at the left edge, makes the lead-in a faded stub, and adds a CR10 GL check (no clef under the light at any step). By the
    studio's kit, 80c1965 fails all 14 grand-staff guides and 705de39 passes. Not verified by me until the course installs it.
  - Severity: minor-to-major. The strips still play and read, but every listening guide opens with a third of its strip
    empty and the clefs under the glow.

## Hunters: no blocker, no new major from the course's code

- **Hunter majors, all checked and all not new:**
  - **ch 6 "notes 23 and 28 missing from the rail":** each is cited once, in a picture caption; the rail gives caption
    citations no sidenote, with the same markup on 3ab79d7. That is a rule for the course to rule on, not a fault of this delta.
  - **Earlier "border" and "order" calls:** the dark-outlined BRIDGE cards are by design, and the phone Meanwhile order
    around 1925 is the same on 3ab79d7.
- **New minors (the course rules on them in its revision pass):**
  - **Panels and headings:** the open Bridge panels also repeat their toggle title; the DEEPER heading sits close over its
    intro, like "Hear the ideas".
  - **ch 7:**
    - "The explorer below…" points past "Listening, out loud";
    - the form-bar caption sits 7 px inside the box's left border;
    - the Tristan roll's legend says "on the beat" for a held chord;
    - the Timpani card's "More" sits 12 CSS px under its Demo button;
    - "…or three?The band" has the italic "?" tight on "The".
  - **Underlines and rules:**
    - in the chapter bands (late-baroque, ch 7), "the listening guide" and "See what it wrote →" have blue underlines (the Experiment-link kind);
    - in ragtime, the "See what it wrote →" underline sits 3 CSS px above the band's rule.
  - **Margin notes:** new-music-1600's are cut to one line with an ellipsis.
  - **The sky world (what-came-after, 390):** cream specks on the dark hero band; the clave grid ". . X ." / "X . . ." split across lines.
  - **Figures:** the first Strains letter sits flush at the bar's start under the 0:00 tick (no padding on the first segment, as
    on 3ab79d7). In the beat-2 roll, bar 8's loud note touches the accompaniment bar.
- **Minors on the 3ab79d7 sheet, still open:** they are in that sheet's minors and are not repeated here.
- **Content, for the course:** notes out of order (41, 35, 36; 16 between two 54s); the Piano card's More repeats its range
  sentence; "a run, and a landing" pill 1:48–1:58 against 1:52.5 in the text.

## Checks

- **qa-regress on ch 6 and ch 7, studio kit from my 3c40c4e archive** (its CZ2 reads each staff of a grand staff from its
  own lines): ch 6 63 pass and ch 7 59 pass, 0 FAIL.
- **Old kit 30d19f2, same pages:** 4 CZ2 FAIL on each chapter (16 of 19 Nocturne heads "off"), and the 730d122 strip
  probe counts 1,752 and 1,139 "spelling faults". Both predate 80c1965's five-space grand staff and read the new gap against
  the old staff positions; the current kit settles it. Their logs are kept (`regress-*.log`, `strip-*.log`), and both
  probes need the new geometry before the next gate.
- **Strip probe, both play states:** 98 and 94 snaps with the guide playing, 0 clamped, 0 clef faults.
- **My own probes:** strains, railcover, wvlabel, the cover marks' computed ink, the CR13 border columns. See the table
  above.
- **The 3ab79d7 checks and sweep** (listen, phone, sound ×2, seeks ×2, layout, chapter-check, sweep 4,547 of 4,547) stand
  for this delta. Its changes are text, CSS for the bars, rail and cards, and modules, and the hunt and probes cover each.

## Verdict

- **28c0bef: no blocker, no new major from the course's code.** All seven claimed fixes are verified by my own checks:
  CR8, CR9, CR11, CR12, CR13, CR14 and CR15. CR10's staff gap is fixed by the studio's modules.
- **One fault rides in with modules 80c1965:** CR10 GL, the clef under the playhead's glow with the strip's left part
  blank. It is the studio's, and its fix 705de39 is with the course to install. I'll check that sha's strips and CZ2 when the
  course sends it.
- **Minors:** listed above for the course's revision pass.

# QA gate: course 63bbb6b + 45c699e + d9e6aaf, one delta on 6d4a1e4 (2026-11-27)

Design lane.

- **What it is:**
  - **63bbb6b:** the fixes for my f4a176e majors CH7-A (stale Tristan times) and CH7-B (process notes printed), with
    Q-TIMES, Q-PROCESS and Q-SHIPPED, and the quiet-note wording.
  - **45c699e:** ch 3's explorer passing the recording gate (five 1912 Victor clips swapped), Q-PROCESS scoped to captions
    and labels, and ch 2's Purcell caption.
  - **d9e6aaf (sha B):**
    - the orchestral explorer clips swapped in ch 0, 2 and 4, including a new viola, Musopen's Figaro stem, CC0;
    - the owner's gate-ear answers in ch 0, 1, 8, 11 and 12;
    - every chapter now passes the recording gate.
- **Not in this delta:** the CH10-A–D fixes, which come as their own sha, and the CH9-F module, which is with the studio.

## How it was gated

- **Build:** `git archive d9e6aaf` (`out/_b_course_d9e6aaf.build.sh`), 14 chapters. Served on serve_range 8990, with plain
  http.servers on 8991 and 8992.
- **What changed:** the built tree was diffed against my 6d4a1e4 build.
  - 11 chapters changed; new-music-1600, beethoven-schubert and what-came-after are byte-identical.
  - romantic-piano-and-song and blues-and-jazz-age changed only in data and media (the Nocturne quiet note, the tuba
    window).
- **Changed blocks:** every page was compared leaf by leaf on both builds, at 1440 and 390, closed and open
  (`probe-leaves.mjs`): 166 changed leaves in 9 chapters.
- **Shots and hunt:** every changed leaf was shot open, at 1440 and 390, light and dark (`shot-leaves.mjs`), 174 shots in
  all. They went to 6 blind hunts (L01–L03 light, D01–D03 dark with QA.md's dark paragraph). Every call was checked by me
  (`hunt/reports.md`).
- **The course's checks, run on the tree:** `check-times.py` (Q-TIMES), `check-process.py` (Q-PROCESS) and
  `check-shipped.py` (Q-SHIPPED).
- **Also:** d9e6aaf's `check-qa.mjs` on all 14 chapters, Range on and off, and the studio kit 0b6ce39 on the 11 changed
  chapters, both servers.

## The f4a176e majors: fixed

- **CH7-A:** ch 7's "How many silences did you hear?" answer now reads "Three clear ones … from 0:22, 0:50 and 1:19 …
  then … from 1:34 to about 1:38, and briefly at 1:43 and 1:50. From 1:51 it never stops." That matches the scene 3
  answer and the think-aloud (both "from 1:51"). Q-TIMES passes in every chapter.
- **CH7-B:** "owner's blind pick" is gone from every built page, and so are the Faune and Op. 11 titles' "owner's
  browser download" and ch 9's Claves file-page caption. Q-PROCESS passes in every chapter.

## Checked in place

- **Quiet notes:** ch 10's Gymnopédie, Pavane and Voiles notes and ch 6's Nocturne note now read "This record plays a
  little quieter than the others: its own loudest moments limit how far it can be turned up without changing the
  sound." ch 8's Old Folks keeps the disc's click, as intended.
- **The swapped explorer cards:** checked with their credits, range strips, keyboards and buttons, at 1440 and 390, light
  and dark, in ch 0 (how-to-listen), 2 (dance-and-the-violin), 3 (late-baroque), 4 (classical-style), 8 (american-roots),
  9 and 11. They draw and read correctly, including:
  - ch 2's new Viola card, with no photo (the known no-photo class);
  - ch 11's piano card, which plays its samples only.
  - Contrast in dark measured 5.5–16:1.
- **Q-SHIPPED:** every shipped media file has its SOURCES row.

## Still in the build: process notes for the next sha

These were found by the ch 10 hunt and are already with the course, which has said its next sha covers the first three:
- the Gymnopédie and Solace titles' "\repeat volta 2 … render or align unfolded";
- the Water Lilies licence's "prefer the AIC file if fetched";
- **not yet on the course's list:** ch 10's La mer licence "the BnF exhibition page named as its credit line is dead,
  so only the Commons page is cited".

## New with this delta

No blocker, no major. Minors, and points for the course:
- **ch 8 Alto horn card (content):** its "Hear it on record" credit reads "the French horn's turn on a Victor
  demonstration record, 1912 (the alto horn's …". Check that this is the clip you mean for the alto horn.
- **The 390 credits table, ch 4:** where the value already starts "Photograph by", the line reads "By Photograph by …"
  (the Violin and Fortepiano rows). 1440 has no label there, so it reads fine.
- **ch 0's "a tune over chords" pill:** the serif label sits 4–5 px (2×) above the mono time's baseline at 390, and 2 px
  at 1440.

## Checked and not new

- The Leaves of Grass thumbnail's black scan edge (ch 8 Meanwhile, unchanged).
- The Güiro card's empty block beside the Claves credit (the equal-height cards class).
- The Korean title in a fallback sans (ch 3, readable).
- Every other hunt call is on the known list.

## Checks

- **Q-TIMES, Q-PROCESS, Q-SHIPPED:** pass in all 14 chapters.
- **check-qa.mjs (d9e6aaf), all 14 chapters:** 2,396 PASS and 1 FAIL, Range on and off. The fail is spanish-tinge
  Q-FORMROW, CH9-F, which this build still carries with modules 0b6ce39. 022400b installs e0bf586.
- **Kit 0b6ce39, 11 changed chapters:** 0 FAIL on both servers. Each chapter ran 27–65 checks; dance-and-the-violin ran
  65 with Range on and 63 with it off.

## Verdict

- **The delta: no blocker, no major.**
- **Fixed:** CH7-A and CH7-B. The quiet-note wording reads in place, and the swapped explorer cards and credits read in
  every chapter they touch.
- **Still for the course:** three process notes are left for the next sha (one, La mer's BnF note, newly found). There
  are also two content points: the alto horn credit naming the French horn's turn, and "By Photograph by".

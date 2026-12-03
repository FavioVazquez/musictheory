# QA delta: course ceb3dd1, the owner's processed recordings, on 038c2c6 (2026-11-27)

Design lane. This is a quick delta, as the director asked, not a full gate. Sound is judged by ear: what follows is
measured fact, with no judgement of how the processing sounds.

- **What it is:**
  - six processed recordings, from the owner's blind A/B picks;
  - each new public title says what was done, e.g. "surface noise above 3.3 kHz filtered out".

## What I compared

- **Build:** `git archive ceb3dd1`, built with the lane's work/, assets/raw and assets/processed
  (`out/_b_course_ceb3dd1.build.sh`).
- **Old:** my snapshot of the 038c2c6 out-public.
- **Files:** 22 differ, all in ch 1, 8, 11 and 12: data.js, index.html, the specs, and eight mp3s.
  - ch 1: real-voice (Stückgold);
  - ch 8: real-cornet (Clarke) and swing-low (Fisk);
  - ch 11: real-banjo (Ossman) and real-cornet;
  - ch 12: down-hearted, real-banjo and real-voice (Down Hearted).
  - Ch 10 and ch 13 change in no file. They play ch 8's swing-low.mp3 and ch 12's down-hearted.mp3 by URL, so they now
    play the processed files.
- **On the page** (`dump-render.mjs`, `compare.py`): 14 chapters at 1440, 390 and 320, light and dark, on both builds (84
  page pairs). I compared the rendered text line by line and every text and media box.
- **Shots** (`shot-credits.mjs`): every changed credits-table row with the "Recordings and images" drawer opened, and
  every changed explorer record line, at the three widths and in both themes (`credits/`).
- **Playback** (`play-changed.mjs`, 1440, Range on and off): every control that plays a changed file was pressed:
  - the guide pills in ch 8, 12, 10 and 13;
  - every explorer "Hear it on record".
- **Levels:** ffmpeg ebur128 on every changed file, old and new, and on every track in the four chapters.

## Result

- **Text:** only the changed credit lines differ, in ch 1, 8, 11 and 12. The other 10 chapters, ch 10 and ch 13
  included, are identical in text and boxes. No page height changes.
- **Where they show:**
  - **At rest:** only the explorer cards' two-line record lines change. They clamp as before, so the cards show
    "…matrix B-6985-2; surface noise…", and the processing note reads in full under "Full credit".
  - **In the credits drawer:** the rows wrap cleanly at 1440, 390 and 320, light and dark (48 shots, no word past its
    cell). The table's columns rebalance, and the rows after a longer title move down.
  - **Nothing outside the drawer moves:** every box that moves is a credits-table cell, link or no-wrap span inside the
    closed drawer, below the first changed row.
- **Playback,** Range on and off:
  - every changed file loads (200/206, or 304 when cached);
  - every control starts;
  - the explorer clips advance;
  - the guide pills decode the whole file (180.3 s, 207.4 s), matching the new files' lengths;
  - no page error.
- **Levels:**
  - every changed file has the same length and sits at −23.0 LUFS (±0.1), the chapters' level;
  - every track in the four chapters sits at −23.0 ±0.1. The one exception is ch 8's Old Folks at −25.4, the declared
    disc-click exception, which this sha does not touch;
  - **two files are louder than before:** down-hearted.mp3 −24.0 → −23.0 and ch 12's real-voice.mp3 −23.8 → −23.1,
    so 1.0 and 0.7 LU louder. Both are now at the level of their neighbours; there is no jump against them;
  - the other six are within 0.1 LU of before. True peaks are −1.7 to −8.1 dBTP.

## Points for the course and the director

- **Borrowed clips:** ch 10 ("the refrain of 'Swing Low'") and ch 13 (Swing Low ×2, Down Hearted ×1) play the processed
  files. Their captions say "from chapter 8 · Swing Low, Sweet Chariot, Fisk University Jubilee Quartet, 1909", with no
  processing note. The note is in chapter 8's and chapter 12's credits, as borrowed records have always been credited.
  Your call whether a borrowed processed clip should say so where it plays.
- **Explorer cards:** the two-line clamp cuts the processing note ("…; surface noise…"), or leaves it out entirely
  (Ossman: "…matrix B-6848-1…"). It is whole under "Full credit" and in the drawer. If the note should show at rest, it
  would have to lead the line, as the stand-in clauses do (534ec2b).

## Verdict

**Clear from my side:**
- the changed credit lines read and fit at 1440, 390 and 320, light and dark;
- nothing else visible moves;
- every changed file loads and plays at the chapters' level. Two files are up to 1 LU louder than before, now level with
  their neighbours.

There are two content points above.

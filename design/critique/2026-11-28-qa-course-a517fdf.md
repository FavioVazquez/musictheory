# QA gate: course 4ad05aa + 0eaa809 + a517fdf, the 320 fit and the processing tags, on ceb3dd1, with studio modules 4fdd47a (2026-11-28)

Design lane.

- **What it is:**
  - **The fix for my early major:** every course page was 371 px wide at 320.
    - **4ad05aa:** the header under 381 px, and body fixes: the ch 11 plate staff, host names, legends, and 12 licence
      URLs in guide credits.
    - **0eaa809:** installs studio modules 4fdd47a: the compact 44 px sound control, the chord row in minmax tracks, and
      credits that break.
  - **a517fdf:** my two ceb3dd1 points:
    - a processed clip's explorer line starts with its tag ("Surface noise filtered:", "Noise-reduced:");
    - a borrowed clip's source line ends "· surface noise filtered".
- **The tree:** the course lane's out-public at a517fdf, which is release's input. Manifest 9640de88…, git_clean true,
  modules 4fdd47a, 6,180 files. I snapshot it to `out/_b_course_a517fdf_public/`, and all 6,180 sha256s match. It
  replaced a 0eaa809 tree at the same path; that one is kept as `out/_b_course_0eaa809_public/`. Against it, a517fdf
  changes only the explorer data of ch 1, 8, 11 and 12 and the ch 10 and 13 pages.

## How it was gated

- **Width, my own measure** (`width320.mjs`), on every chapter and the hub, at 320 and 390 (mobile), each page in 4–10
  states:
  - loaded;
  - scrolled to the end;
  - each record tab chosen in turn;
  - every `<details>` opened;
  - every explorer "Full credit" opened.
  - In each state I measured:
    - the page's scrollWidth;
    - every element past the screen's edge;
    - every element running past a box that clips it;
    - every line of text, by its own glyph boxes, running past the screen or more than 2 px past its block.
  - The text measure was added after a control run: on ceb3dd1, the Erlkönig credit's text ran to x 387 in a box ending
    at 300 while `body`'s `overflow-x: clip` kept scrollWidth at the screen's width, and only the glyph boxes showed it.
- **Render diff against ceb3dd1** (`dump-render.mjs`, `compare.py`): all 14 chapters at 1440, 390 and 320, light and
  dark, 84 page pairs.
- **Shots and hunt** (`shot-targets.mjs`, 174 shots), at 320, 390 and 1440, light and dark:
  - every page's header bar at 320 and 390;
  - ch 10's struck legend and chord row;
  - the tagged explorer cards (ch 1, 8, 11, 12);
  - the borrowed clip lines (ch 10, 13);
  - ch 7's credit.
  - They went to 6 blind hunts, then were re-shot and re-hunted (3 more), see "The harness" below. Every call was checked
    against ceb3dd1 (`hunt/reports.md`).
- **The compact sound control** (`sound-narrow.mjs`) at 320, 380 and 390.
- **The course's own check-qa** (a517fdf, with Q-WIDTH320 and Q-PROCTAG) on all 14 chapters, Range on and off.
- **The studio kit at d95c9f2**, which adds the kit's own Q-WIDTH320, on all 14 chapters, both servers.

## The 320 fit: fixed

- **No page is wider than the screen, at 320 or 390, in any state.** Every chapter and the hub has 0 px of overflow,
  nothing past the screen's edge, and nothing cut by a clipping box, with every record tab chosen and every drawer and
  credit open.
- **The ceb3dd1 control** reads 51 px over in every state on the same probe, so the probe sees the fault.
- **The text measure** finds only lines inside the screen:
  - the guide's section-strip letters (Intro, A, B, ·) inside their tight segments, which by design are not drawn when
    they do not fit, the same at 390;
  - four record-tab performer lines and two source host names that overhang their own box by 5–12 px but end at x
    297–309, inside the screen and drawn whole (ch 0, 3, 5, 9).
- **The header at 320** reads cleanly on all 14 chapters and the hub: the brand, the three doors and a 44 px speaker
  button inside the bar, light and dark. The hub has no sound control, as before.
- **The compact sound control:**
  - **At 320 and 380:** one 44 px button with no chevron. A tap opens the sound sheet without muting (`aria-expanded`
    true, focus on the volume slider). The sheet's switch mutes ("Sound off: volume and mute"). Escape closes it and
    returns focus to the button. M toggles mute.
  - **At 390:** the full 70 px control with its chevron, where a tap mutes, as before.

## The processing tags: fixed

- The tagged explorer lines start with the tag before the clamp at 320, 390 and 1440, light and dark:
  - "Surface noise filtered: Herbert L. Clarke, 1909 …" (ch 8, 11);
  - "Surface noise filtered: Vess L. Ossman, 1909 …" (ch 11, 12);
  - "Noise-reduced: Grete Stückgold, 1923 …" (ch 1);
  - "Noise-reduced: Bessie Smith, …" (ch 12 voice).
- The borrowed lines read whole at every width: "from chapter 8 · Swing Low, Sweet Chariot, Fisk University Jubilee
  Quartet, 1909 · surface noise filtered" (ch 10, ch 13), and Down Hearted's "· surface noise filtered, voice lifted"
  (ch 13).

## The render diff (ceb3dd1 → a517fdf)

- **At 1440 and 390:** the text changes are the tags, the borrowed lines, and ch 7's guide credit (a licence URL
  replaced by its short name).
  - Page heights are unchanged except ch 7 (−19 px) and ch 13 (+19 px), from those lines.
  - At 1440 ch 9 also loses the Cubanita "A again" block's small "First section" label. At one scale the block is
    62 px, too narrow for it, so the module's own rule leaves it out, and the legend still names every block.
- **At 320:** the same text changes; every page is shorter, from the tighter header and the breaking credits.

## Checked and not new (the same on ceb3dd1)

- the ch 13 header's 2 px pale dot in "· 8" (a sky-world star);
- the sepia paper's dark fold band behind or near the hero date line (ch 6, 7, 8, 9 at 320);
- the chord names wrapping at 390 ("Whole- / tone"), the same with e0bf586's modules;
- ch 10's struck-demo paragraph breaking before "and";
- comma lists of footnotes in the mono face ("19,20");
- the Banjo and Cornet cards' taller gaps above their buttons and strips (equal-height card rows);
- on the green covers of ch 10 and 12 in light mode, the menu icon's red bars at about 2.4:1. The grey staff lines read,
  and the icon is unchanged by this delta. Worth a pass: 3:1 for a graphic.

## The harness: two faults of mine, found by the hunters, fixed

- **The sticky lesson rail** was caught over tall element shots. They were re-shot with sticky bars hidden.
- **Dark shots taken in light:** the shot script switched dark mode by clicking the toggle once per page in one browser,
  and the stored theme (`localStorage['mt-theme']`) flipped it back on every other page. A hunter found it from
  byte-identical light and dark pairs.
  - The scripts now set the theme before each load and stop if the page is not in it.
  - All 174 shots were re-taken; 82 changed, and those 82 were re-hunted. The light re-hunt found only the card gaps
    above. The two dark re-hunts were clean, with text 4.0–16:1 on its ground.
  - The same fault touched my ceb3dd1 and 534ec2b dark checks. Those were repeated in true dark and pass (bf0c842).

## Checks

- **check-qa (a517fdf), all 14 chapters:** 2,524 PASS and 0 FAIL, Range on and off. This includes Q-WIDTH320 and
  Q-PROCTAG.
- **Kit d95c9f2, all 14 chapters, both servers:**
  - 0 FAIL in 13 chapters, 3–66 checks each, Q-WIDTH320 passing on every chapter with record tabs.
  - ch 7 now passes CZ2 with the 8va (64/64); the kit reads the octave (studio point 3).
  - **ch 10:** "390 CZ4 dark, lit in playback: stems 3:1" fails on both servers (1.18 and 1.19:1), now with the score
    still (`samples: 1`).
    - I reproduced the state, dark scheme, playing at 1.8 s: the 12 stems the kit samples read 3.46 to 11.4:1 in score
      ink, with no glow over them.
    - So the low sample comes from a moment I cannot reproduce, not from the page as I can see it.
    - For the studio: log the failing sample's rect and pixel, so it can be told apart from a real wash-out.

## Verdict

- **4ad05aa + 0eaa809 + a517fdf: no blocker, no major.**
  - My 320 major is fixed: every page and every state fits 320 and 390.
  - Both ceb3dd1 points are fixed: the tags lead the card lines, and the borrowed lines say so.
  - The compact sound control works as specified.
- **Open, not a page fault:** the kit's CZ4 dark playback sample on ch 10. It is the studio's to instrument.
- **Pre-existing, worth a pass:** the menu icon's red bars on the green covers at about 2.4:1 in light mode.

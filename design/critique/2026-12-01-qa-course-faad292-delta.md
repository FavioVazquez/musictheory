# Course final pair pub-faad292 (+ no-reading twin): design delta gate, 2026-12-01 19:40 UTC

**Builds** (course's worktree, main faad292; copied unchanged to my snapshot)

| Build | Manifest sha256 (first 16) | Files |
|---|---|---|
| flag-on en | 3569e7ca2adb961e | 6,577 |
| flag-on es | 8bbb454abdf6d469 | 163 |
| twin en / es | (static checks only) | 6,332 / 120 |

**How it was checked**
- Served from my copies, with the course at /listen and /es/listen and home hero 54399f9 at the root.
- Every server was checked to be serving the build under test.
- Chromium 1234, in 2- and 1-core scopes (the second raised to 3 live) behind the room check (the owner's 22/150 loan).
- The theme was preset once per fresh context, with the OS set to the opposite scheme.
- The pixel compare is against pub-0534771, the last gate.
- The fixes course made after this pair, on claude/course-focus-ring 4c8ab5d, were read as CSS only; they are re-checked in the final pair.

## Verdict: one blocker (fixed in 4c8ab5d); the 0534771 items are fixed

### Blocker

**B1. A focused plate box shows no focus ring (keyboard focus invisible; WCAG 2.4.7).**
- `.rp-box[data-fade]:focus-visible { outline-offset: -2px }` came before `.rp-box[tabindex]:focus-visible { … outline-offset: 2px }`. Both have the same specificity, so the later rule won: the ring was drawn outside the box, and the fade mask clipped it.
- Computed styles, after Tab + focus() on EN and ES basics boxes at 390 and 1440: `:focus-visible` true, outline-offset 2px, mask on.
- Pixels: on 68 focused boxes (6 Reading pages, EN and ES, at 390, 768 and 1440 light, plus 390 dark), 0 show a ring. The 6 boxes with any change are antialiasing specks (1 to 3 px) or a page shift on p-full-score at 768.
- Course's own Q-RING found the same on 236 of 236 boxes.
- **Fix, 4c8ab5d (read, not yet built):**
  - `.rp-box[tabindex]:focus-visible` now carries the outline (2 px, offset 2 px) and `mask-image: none`, so a focused box drops its fade.
  - At (0,3,0) it beats every `[data-fade]` rule (0,2,0), whatever the source order.
  - The -2px rule is gone.
  - Course's Q-RING on the fix: the ring shows on all four sides, 0 findings on 226 boxes.

### The scroll cue at 9-12 px (course's question): take the 2% tolerance now (done in 4c8ab5d)

- At 1440 these plates scrolled for only a few pixels, so each was a tab stop with nothing behind it and its last 24 px sat under the fade at rest:

  | Plate | Scroll | Where |
  |---|---|---|
  | p-dc-ds | 9 px | EN and ES, 1440 |
  | EN p-stems | 12 px | 1440 |
  | EN p-double | 2 px | 1280 |
  | ES p-rests | 7 px | 768 |
  | ES p-tie-slur | 6 px | 390 |
  | p-ornaments | 6 px | 375 |
  | p-accent-hairpin | 7 px | 375 |

- 4c8ab5d lets a plate give up 2% to fit: `min-width: 0.98 × --pw` above 760 px, and `clamp(0.98 × --pw, 100%, --pw)` below. The smallest label goes from 9 px to about 8.8 px.
- To re-check in the final pair: none of these scroll; ES p-stems (715) and the wider plates still do.

### Fixed from the 0534771 gate

- **M1 (bar overflow at 761 to 782):** fixed. From 761 to 800 the bar keeps the phone's sizes: the mark without its name, 18 px gaps, 1rem doors.
  - Sweep: every width from 755 to 830 on all 52 pages (EN and ES), plus every width from 1020 to 1030 in ES, and 755 to 1030 on 4 ES pages: no page and no `.bar-r` past the edge anywhere.
  - Course's Q-HSCROLL agrees (2,132 views).
- **M2 (wide plates shrink at 761 to 1024):** fixed.
  - Every plate on the Reading track now sits in an `.rp-box`, lessons included: 0 without one in 3,212 measurements.
  - No `.rp-wide` plate draws below its own `--pw` at any of the 11 widths (1920, 1440, 1280, 1024, 800, 768, 761, 390, 375, 360, 320).
  - A box is a tab stop exactly when it scrolls, with an aria-label (0 mismatches).
  - Every scrolling box carries the fade, and no still box does (0 strays).
  - No box scrolls vertically.
  - The smallest label box anywhere is 8 px (p-fingering at 390, at its full size).
- **The scroll cue:** as specified: a 24 px mask fade on the edge with more to see, gone at the scroll's end, in both themes. The ring was the one problem (B1).
- **m1:** the Reading hub and basics titles now end " · Listen · musictheory" / " · Escuchar · musictheory".
- **Reading 7b14842:** all four read right at 390 and 1440, light, and dark at 1440:
  - ES p-stems "línea central: cambian las plicas" is clear of A5;
  - each ES p-beams label sits under its own bar on two lines;
  - p-tempo's label sits below the first stem (EN and ES; in Lesson 6 too);
  - "head" / "cabeza" in p-note-parts is italic, at its notehead.

### Still open (carried over)

- **m2:** Forced colours: the theme switch has no focus ring, because Chromium drops box-shadow there. This is the kit's minor, mine (week 1).

### Observations (no action for launch)

- **Narrow plates (no `.rp-wide`) still shrink at 375 px and below.**
  - Most cases are at 320, where 11 plates draw 5 to 58 px under their size: p-staff 330 in 280, p-8va (ES 338), p-pickup, p-triplet, p-artic, the treble and bass spaces, p-dots, p-scale-c. Also p-staff at 360 (-10) and ES p-8va at 375 and 360 (-3, -18).
  - Their labels stay at 8 px or more, which is no smaller than the smallest full-size label. M2's rule was for `.rp-wide` plates, so this is outside it.
  - Week 1, if wanted: mark plates over 280 px as wide too, so they scroll at 320 instead.
- **Pixel compare against 0534771:** 69 of 104 pairs are identical, and every other difference is accounted for:
  - the Reading pages, by the plate changes;
  - beethoven-schubert, opera-orchestra-nations and romantic-piano-and-song are 21 to 22 px shorter, from the double-bass note;
  - spanish-tinge is +25 / +42 px, from the cavaquinho tuning line and the ES bandoneón wording;
  - five chapters with unchanged files (EN classical-style, late-baroque and ragtime-to-jazz; ES late-baroque) differ only in the Meanwhile strip, because lazy thumbnails had not loaded in the old capture (checked by eye on ES late-baroque at 390).

## What passed

- **Layout:** the Reading hub, basics, lessons 1 to 8 and the glossary, at 11 widths, both themes, EN and ES: 484 runs. Each run had:
  - the theme applied;
  - no overflow;
  - no page errors and no broken images;
  - no failed requests other than the home root's /favicon.ico;
  - Play and See-it at 44 px.
- **Plate sound at the AudioContext destination:** 80 plates (basics 31 × EN/ES, and lessons 1, 2, 4 and 6):
  - Play is heard in 505 to 760 ms, at least 8 of 10 samples, with aria-pressed true;
  - a second press is silent, with aria-pressed false;
  - tapping a note sounds and marks it;
  - one sound plays at a time;
  - Escape is silent in about 210 ms.
- **Links:**
  - all 108 See-it links land on their #id, in view, with Deeper boxes open;
  - static check of every href/src/#id: 52 pages, 0 failures;
  - the twin: 32 pages, 0 failures, 0 links into Reading;
  - lang, favicon, one color-scheme meta, img alts and the site-suffixed titles on all 84 pages.

## Not covered

- Safari and Firefox (only Chromium is installed here).
- Real touch devices and screen-reader output.
- The theme flow and the 320 theme runs: this pair's CSS changes are plate and bar rules only, and the 0534771 gate passed them.
- 4c8ab5d in a build, and main 94036be's new content (Listen ch0 scene 7, Reading Lesson 0): both go to the final pair.

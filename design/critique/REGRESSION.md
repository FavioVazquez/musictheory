# Gate checks beyond the jury (design lane; director's ruling, 2026-11-24)

The owner found three things the frame-scoring gate missed: the home page opens with no context, the stars no longer
play, and the closing doors are cramped and cut off. Scoring frames against award sites cannot catch any of these. So
**every gate round from now on runs these four checks besides the jury,** and a round passes only if they all pass
(or the failure is named in the sheet as accepted by the director).

## 0. The QA gate, before everything else (added 2026-11-25)

`design/critique/QA.md`, run before the jury on every page. It has four parts:
- full state coverage, every reachable state at 1440 and 390 (`scripts/qa-states.mjs`);
- a blind bug hunt by fresh agents over every capture;
- the interaction sweep, every control clicked, with sound measured at a real level (`scripts/qa-interact.mjs`);
- the automated checks: text against text and against lines (layout-audit LINE), note pixels on every strip, and no
  sample empty.

A page is ready for the owner only when it is clean.

## 1. The 5-second test

- A fresh critic is shown **only the first screen** at 1440 × 900, unmasked.
- They look at it **once**: one view of the image, no crops, no zoom, no tools, and no other frames.
- Then they answer three questions:
  1. What is this site?
  2. What does it ask, or promise?
  3. What would you do next?
- It **passes only if all three answers are right** against the key written before the run. A section gets the same
  three questions with its own key: for a section's landing area, the key names what the section is and what it lets
  you do.
- Three critics run it. The check passes when at least two of the three get all three answers right.
- The prompt and keys: `design/critique/five-second.md`.

## 2. Layout audit

- **Automated:** `design/scripts/layout-audit.mjs` on every state, at:
  - 1280 × 720, 1440 × 900, 1920 × 1080 and 2560 × 1440;
  - 390 × 844 at 3×, touch.
- It flags:
  - **OVERLAP:** two text boxes cross by more than 4 px both ways.
  - **CLIP:** text cut by the viewport side, by an overflow-hidden ancestor or by an ellipsis, or the page
    scrolling sideways.
  - **EDGE:** text cut by, or within 12 px of, the top or bottom of the frame.
  - **TINY:** text under 11 px on desktop or 12 px on the phone.
  - **LINE** (added 2026-11-25, after the owner found piece captions struck through by the score frame's border and
    rule lines on the home page's era states): a stroke under a text box. The state is rendered a second time with
    every glyph transparent, and with the borders of the elements that hold the text hidden too, so a pill's own border
    or a link's own underline does not count. A row or column of pixels that crosses the text's glyph rectangles plus
    3 px, and differs from that box's ground, is a stroke. A busy ground (over 45% of rows or columns, i.e. a picture)
    is counted and skipped. Each flag says **through** (the stroke crosses the glyphs) or **within 3 px**.
- Every flag is listed in the sheet. An OVERLAP, CLIP, EDGE or LINE-through on a designed state fails the round unless
  the sheet explains it. A LINE within 3 px fails on a caption or a title, and is listed for labels set on purpose
  against a rule (a timeline's year ticks).
- **Human-style read:** one critic reads every state's screenshot at all five sizes for one thing only, "cramped, cut
  off, empty, unexplained", and lists each instance with its frame.

## 3. Feature regression list (`design/scripts/regress.mjs`)

Run each round on the assembled site. A feature that once worked must not silently disappear.

| Id | Must work | How it is checked |
|---|---|---|
| R1 | The stars play: hovering or clicking a star in the sky plays that piece (the sky prototype had it; the owner loved it) | Hover then click bright stars in the `#at=sky` state; a sound source must start |
| R2 | The doors morph into their sections | Home's doors carry `view-transition-name: door-*` and `@view-transition { navigation: auto }`; each section declares the rule and the matching name |
| R3 | Sound starts on invitation, never before | No source after load and three scroll steps; sources within 6 s of the sound control |
| R4 | Scroll and keyboard move the line | ArrowRight changes the year; PageDown and the wheel scroll |
| R5 | Deep links land, desktop and phone | `#at=1909` shows 1909; `#at=after` shows the model's piece; `#at=sky` shows the doors |
| R6 | Step through the model's samples | A visible control steps to another sample in the after-1909 world |
| R7 | Explore's "can be heard" facet, and playable rows marked | A facet control exists, and list rows show ● or ○ |
| R8 | A door click navigates within 2 s (hardware GL); the software-GL fallback serves the static tier | Timed click on a nav door |

Statuses are PASS, FAIL (it existed or was promised and does not work) and NOT BUILT (specified, not yet
implemented).

## 4. The usability tasks (`design/scripts/tasks.mjs`), permanently

These run through the real doors, on desktop and the mid-phone profile:
1. Why ragtime mattered.
2. Find and hear an 1880s piece.
3. See what the model made and how it compares.

The sheet records clicks, time and friction for each.

## 5. Listen chapter checks (the owner, 2026-11-24 19:25 UTC: "the timeline in the first one is almost empty … some of them end way after the text has ended, feels kinda empty there")

`design/scripts/chapter-check.mjs` runs on every chapter, at 1440 × 900, against the pilot (chapter 11).

| Check | Rule |
|---|---|
| (a) Sidenote overhang | Per scene, the margin (sidenotes, margin figures) may not run more than max(160 px, 25% of the scene's text) below the scene's last line. Per section, more than 240 px fails |
| (a) Empty stretches | A main-column stretch of more than 480 px with no content fails. Empty margins are reported only |
| (b) Timeline density | The cover's year strip and the turning points need max(5, 60% of the pilot's) events, and a largest gap of no more than max(50%, the pilot's gap + 15 points) of the span |
| (c) Parity | Each chapter's sections, scenes, recordings, figures, sidenotes, key works and sources are listed against the pilot's. A missing section or a count under half the pilot's is flagged. The course lane's own element table is the authority; this is the automatic cross-check |
| (d) Full-scroll jury | Besides the opening screens, the jury sees 12 frames evenly down a long chapter (the script writes them), because all three of the owner's findings were below the fold |
| (e) Aids and interactives (spec 3.4) | Every scene has at least one aid (an `sm-*` module, a guided player, an inline play button or a hotspot figure). At least one scene in three has an interactive (ABToggle, SpotIt, Hotspots or a quiz), and the chapter has at least 3, whichever is more (players don't count). The longest stretch with no aid or playable clip is at most 1,800 px (two screens at 1440 × 900) |
| (f) Engagement (the jury) | The full-scroll Listen jury adds one score, **Engagement 0–10**: how fun the chapter is to follow along, and how often there is something to watch, hear or do. It needs 7 or more from at least two of the three critics. It is reported beside the four criteria, and it does not change their weights |
| (g) showtime pieces (spec 3.5, `INNER-SECTIONS.md` §12) | At most one X-ray or live figure per chapter. Each counts as an aid; a live figure, and an X-ray with its pads on, also count as interactives. Its sheet records showtime's own checks (the `xray verify` receipt; `showtime check` clean) and the §12.6 gate: audit in every state, sound conformance (the bar's level and mute, 0.5 s in and 0.15 s out, one sound at a time, nothing before a press), the reduced-motion still, no request before the press, and the honesty list seen on screen |
| (h) Phone, spec 3.6 (`scripts/listen-phone-check.mjs`) | P1 the bar's line names the experiment and links to it; P2 at most 5 cover events, then a 44 px "All N turning points", with the title and a play control on the first screen; P3 44 px whole scene chips, the bar steps away on scroll down and returns on scroll up, `scroll-padding-top` covers it; P4 no loose note lists, closed 44 px "N notes" disclosures; P5 every staff rule labelled, none a control |
| (i) Sound, section 11 (`scripts/sound-check.mjs`, every page) | S1 the control 24 px after the doors, a slider on desktop, a 44 px button on the phone with the level reachable; S2 first level 0.7, nothing before a press; S3 0.5 s in, 0.15 s out, read from the gain automation; S4 one sound at a time; S5 M mutes, and the level and mute survive a reload |
| (j) Spec 3.7 | A staff plate opens each scene; Sources, the glossary and credits folded; no stretch over 1,800 px without an aid before Sources (chapter-check (e) now ends there); packed horizontal timelines (every lane's first card in the first view); text at least 13 px on desktop inside cards and aids |

The first trial, on the course's build before its fixes, confirmed the owner's finding: chapter 11's sidenotes 17–20 run
down into "Turning points", with an overhang of 888 px in scene 6.

## Baseline on the assembled site (2026-11-24, before the next hero round)

| Check | Result |
|---|---|
| R1 stars play | **FAIL**: 8 bright stars hovered and clicked, 0 sources started. The hero's `sky.js` has no pointer handler; the prototype `concepts/sky/sky.js` had hover-to-play after 140 ms and click-to-select |
| R2 doors morph | PASS: names on home; rule and names on listen/, explore/ and experiment/ |
| R3 sound on invitation | PASS: 0 sources before, 4 sources 6 s after |
| R4 scroll and keyboard | PASS: ArrowRight 1627 to 1656; PageDown and the wheel scroll |
| R5 deep links | PASS on desktop and phone |
| R6 step through samples | **NOT BUILT** |
| R7 Explore playable facet | **NOT BUILT** (and the usability task fails because of it) |
| R8 door speed | PASS: 168 ms with the GPU. The software-GL fallback took 30 to 40 s (usability sheet); there is no static-tier switch yet |
| Layout audit, home | See `design/out/_audit/home/` and the sheet of the next hero round. Real flags: ribbon year labels overlap (1867/1875 and 1896/1899 at 1280; ten pairs on the phone); 18 phone labels under 12 px; the phone's part-book caption is cut by the right edge. The cramped doors are a human-read item: on the phone the door rows run to the bottom edge, and at 1440 the door titles sit tight under their rule |

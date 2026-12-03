# QA gate: studio chain 4ab387e → 0fab14e → bf606af, on 96213f9 (2026-11-27)

Design lane. One sheet for the chain the director merges in one go: 0b6ce39 → 4ab387e (ST6-A) → 0fab14e (ST6-B) →
2602f36 → 4deda6d → bf606af.

- **4ab387e:** ST6-A, the fix for my 96213f9 sheet's major. A phone's score frame ends where its music ends.
- **0fab14e:** ST6-B, the fix for the major I sent early on 4ab387e. A phone's score frame is never capped in height.
- **2602f36:** ch 10 R1/R2 engravings, `.ly` files and READINGS for the course. Course material, not a site page.
- **4deda6d and bf606af:** text only.
  - stages.json is re-pinned to STATUS.md.
  - The cutoff sentence on the Experiment page's rule 2 and on the showcase's "Nothing after the line" card now reads
    "Every piece is dated by the later of two years: when it was composed and when it was first published."
- **Baseline:** my 96213f9 captures and probes, then each step on the one before.

## How it was gated

- **Builds:** `git archive` of each sha (`out/_b_studio_{4ab387e,0fab14e,bf606af}.build.sh`), 15,060 pieces each.
  - Served on serve_range (Range on) and a plain http.server (Range off). 96213f9 was re-served as the baseline.
  - The story inputs come from main. Main moved b40b421 → bf4bfde between builds, and none of the story inputs changed.
- **My probes,** measured from the screen and not from the studio's `frame.mjs` (`out/_audit/qa-studio-{4ab387e,0fab14e}/`):
  - `probe-shortframe.mjs`, every story piece view at 390 and 320, measures:
    - where the music ends and the blank tail after it;
    - the cue;
    - text cut at the frame's edge, at rest and scrolled to the end.
  - `probe-frame.mjs` (follow on), at 390 and 320 on both servers, and at 1440. It measures:
    - staff gap, vertical scroll, page width and the cue;
    - follow 3 s after Play, and on a second Play;
    - whether a paused frame stays where the reader scrolled it.
  - `probe-vscroll.mjs`, `probe-vfollow.mjs` (4ab387e) and `probe-tall.mjs` (0fab14e), on the tall phone frames and their
    compare page. They measure:
    - ink below the frame's edge;
    - sounding notes outside the frame or off the screen during 20 s of play;
    - whether a reader's page scroll pauses the follow.
- **Kit:** the studio's `qa-regress` at each sha, including `frame.mjs`, on both servers.
- **Captures and hunts:**
  - the four story plans (story, story-320, story-dark, story-open; 2,001 captures) re-shot at 4ab387e and at 0fab14e;
  - each diffed shift-proof against the step before;
  - the changed captures blind-hunted (4ab387e L01, 0fab14e L01; QA.md's prompt), with every call checked by me.
- **bf606af:** the built trees of 0fab14e and bf606af were diffed file by file, with the gz/base64 piece data decoded. The
  Experiment and showcase plans (1440 and 390, plus 320; 235 captures each) were shot on both builds and diffed.

## ST6-A (4ab387e): fixed

At 390 and 320, Range on and off:
- **Fitting frames:** 8 of the 106 framed views now fit, with sw equal to cw, no cue and no scroll: s100005 (both views),
  s100042, s100430, s411317, s1421926, s1422311 and s10410883. On 96213f9 they scrolled 166 px of blank paper.
- **s200374** keeps a 22–24 px scroll with its cue, the studio's stated exception.
- **Scrolling frames:** the other 98 scroll, and every one shows its cue (cueMissing 0, cueNoScroll 0).
- **Blank tails:** the four over 40 px (42–64) are the same on 96213f9.
- **Staff gap:** at least 4.16 px at 390 and 4.11 px at 320.
- **Captions:** none cut at the frame's edge at rest or at the end, in either width; on 96213f9, 10 were.
- **The "more" word** sits 13 px clear of the frame's bottom edge.

## ST6-B (found on 4ab387e, fixed in 0fab14e)

- **On 4ab387e (sent early):** the two tall fitting views, s1422311 and s10410883, took the desktop's `max-height` (607.68 px)
  with `overflow-y: auto`.
  - The scores were 816 and 736 px tall (822 and 742 at 320), so 128–208 px of staves lay below the frame's edge. The edge
    cut through a staff, with no cue.
  - 1.5 s after Play, 4 of 18 (s1422311) and 2 of 16 (s10410883) sounding notes were out of sight, and the frame never
    scrolled down.
  - The kit passed, because its frame check did not test height.
- **On 0fab14e,** at 390 and 320, Range on and off:
  - **No cap:** the three tall frames (s1422311, s10410883, s100430) are drawn whole: client height equals scroll height
    (816, 736 and 609; 822, 742 and 600 at 320), with `max-height: none` and `overflow-y: hidden`. The last ink is 45–52 px
    above the frame's edge.
  - **Follow:** Play scrolls the page so that, in 20 samples over 20 s, no sounding note is ever outside the frame or off the
    screen.
  - **The reader leads:** a 250 px page scroll by hand during play stays where the reader left it.
  - **Compare page (s1422311 against s10410883):** both panes are drawn whole, with no inner scroll and nothing below their
    edges. This is the studio's fix for the older `.pane .score{max-height:52vh}`: on 96213f9 those panes were 439 px tall,
    with 330 and 250 px of score unreachable.
  - **No vertical scroll** in any phone frame (probe-frame vScroll 0; it was 2 on 4ab387e). Everything ST6-A fixed holds: 98
    framed, 8 fitting, minimum gap 4.16 and 4.11, every cue present.
  - **Follow at 3 s:** a sounding note was in the frame in 76–78 views, and in 82–85 on the second play; paused frames stay
    where they were scrolled in 106 of 106. These are the same numbers as on 96213f9.
  - **1440:** none of the 120 views differ from 96213f9 in staff gap, frame width or frame height. The same 76 tall scores
    keep the desktop's own vertical scroll.
  - **Captures:** 2,001 re-shot against 4ab387e, and only 4 changed: the four fitting short frames at 390 (s411317, s1421926,
    s100005, s100042), whose bottom fade is now hidden. The story-320, dark and open plans are unchanged pixel for pixel. The
    empty-strip counts match in all four plans (17, 0, 10, 10). Hunt L01's one call, a beige block over bar 1 only, is the
    current-bar highlight, the same box on 4ab387e.

## bf606af: the cutoff sentence

- **Built trees, 0fab14e against bf606af:** 428 files differ, the same count as between 4ab387e and 0fab14e. Decoded, they
  are:
  - per-build random SVG ids in the piece data;
  - re-encoded audio (not judged; sound is judged by ear);
  - "built" timestamps (story, atlas, public-build).
  - The one change a reader sees is the sentence, on `showcase/index.html` and `experiment/index.html`.
  - So the 0fab14e story gate above stands for bf606af.
- **On the page** (235 captures on each build, diffed):
  - **Showcase at 1440:** card 02 "Nothing after the line" is six lines, the longest in its row, and the row is top-aligned;
    the content below moves down 16 px.
  - **Showcase at 390 and 320:** the card gains one line, wrapped cleanly, and nothing runs past the screen's edge in the
    captures (`pair-1`, `pair-2`).
  - **Experiment:** rule 2's text gains one line at 390 and 320; at 1440 it still fits in three lines.
  - **Everything after** is the same page moved down; the capture stops land 16–26 px later.
  - **One new empty strip** in the showcase capture at 1440 stop-019: the bottom 32 px of the Lift Every Voice strip, behind
    the sticky header at the top edge. The 16 px shift moved the stop onto it; the strip is drawn whole at stop-018
    (`check-stop-018-019.png`). So it is a shift artefact, not a fault.
  - **Minor:** at 320, the Experiment rule 2 paragraph ends on "are removed." alone on its last line, a two-word end line.
    It is a look question.

## Minors (carried and new)

- **Bottom padding with no cue (4ab387e on):** the fitting short frames keep 40–46 CSS px of paper under the last staff,
  where the "more" cue sat on 96213f9. Hunt L01 on 4ab387e flagged it as an empty band. The frame could shed it when there
  is no cue.
- **Compare, pre-existing (the same on 96213f9):** on the s1422311 / s10410883 compare page, the pane that is not playing
  keeps 16 notes lit for the whole 20 s, off screen below the playing pane.
- **Probe note, not a fault:** `probe-shortframe` read s10410050's cue as not yet shown, on every build. `probe-frame` sees
  it, so this is the probe's timing.

## The studio's question: a fixed line-height on `.sel`

- **The question:** on the 1440 compare page, the pickers are 30 or 33 px tall from run to run, on 567d333's own tree too.
- **My ruling:** pin it. A layout that changes from load to load makes every compare diff noisy and hides real shifts.
  - Set the line-height so the pickers take the height they have once the web font is in, most likely 33 px.
  - That keeps their look.
- It is a minor; batch it with the next studio change, with no gate of its own.

## Checks

- **Kit:**
  - 4ab387e: 284 of 284 on 8998 (its 8999 run was stopped when 0fab14e replaced it).
  - 0fab14e: **286 pass, 0 FAIL, on both servers**, Range on and off.
  - The 0fab14e kit's frame check now covers height. On the studio's own spliced run it fails 4ab387e's tree at 273 of 277.

## Verdict

- **The chain up to bf606af is clear from my side.** No blocker, and no open major.
  - **ST6-A** (short scores ending where their music ends) is fixed in 4ab387e.
  - **ST6-B** (tall scores capped and sounding out of sight) is fixed in 0fab14e. Its fix also removes the compare panes'
    older cap.
  - **bf606af** changes one sentence on two pages, and it reads and fits at every width.
- The minors above are for the studio's next pass.

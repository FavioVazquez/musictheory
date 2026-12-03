# 5-second test: home page, desktop and phone (2026-11-24)

**What was tested.** The assembled site's home page (the hero dist in the director's assembly). The method and keys
are in `five-second.md`.

**Screens.** The first screen after load, unmasked, from the usability run on hardware GL:
- desktop: `run4/desktop-t1-ragtime-01.png`, 1440 × 900;
- phone: `run4/mobile-t1-ragtime-01.png`, 390 × 844 at 3×.

Three fresh critics saw each screen, one look each.

## Result

| Screen | 1. What it is | 2. What it asks | 3. What to do next | Critics with all three right | Verdict |
|---|---|---|---|---|---|
| Desktop | 3 of 3 ("an experiment … training an AI from scratch on only pre-1910 music") | 3 of 3 (the jazz question) | 3 of 3 (turn the sound on, scroll) | 3 of 3 | **PASS** |
| Phone | **0 of 3** ("a music site … old printed sheet music dated 1591") | **0 of 3** ("can't tell what it offers"; "nothing says what the site is for") | 3 of 3 (turn the sound on, try the timeline) | **0 of 3** | **FAIL** |

**Why the phone fails.**
- Its first screen has no question, no intro line and no site name: only the mark, the doors, "1591", a caption cut
  by the right edge ("Printed from movable type in part-books, or…") and the score.
- The top 40% of the screen is empty paper.
- The desktop shows the headline "Could a machine that has heard only music written before 1910 invent jazz?" and
  the intro beside the score. The phone does not.
- The owner's "the home page opens with no context" is true on the phone, as measured.

**Also seen by all three desktop critics:** the running title "REGNUM MUNDI" overlaps its own caption line
("1591 · Iacobus Gallus · Regnum mundi") above the score. The title is drawn on the canvas, so the DOM layout audit
cannot see it. This one was caught by the 5-second test.

## For the hero lane

1. On the phone, open with the question and the intro line in the empty top of the screen, before the score, as the
   desktop does. Keep "musictheory" by the mark.
2. Keep the phone's part-book caption inside the frame: wrap it, or shorten it.
3. Clear the running title from its caption line on desktop.

Re-run this test, and `layout-audit.mjs`, on the next build.

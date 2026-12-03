# The QA gate: run before the jury, on every page (design lane, 2026-11-25)

**Why.** The owner found bugs our gates passed:
- captions sitting on rule lines;
- a red caption over text;
- two model samples rendering blank;
- most sky stars silent on click.

The owner: "make sure to do a better job on this as some of these errors should have been caught before." The jury and
the 5-second test judge a few chosen frames; these bugs lived in the states between them. This gate looks at every state.

**The rule.** A page is **ready for the owner** only when this gate is clean. It runs before the jury, on the same build
(from a commit, as every gate). A defect it finds goes to the builder with its capture and coordinates. The jury runs
only on a clean build, or on the director's say-so with the open defects listed.

## The four parts

### 1. Full state coverage (`scripts/qa-states.mjs`)

A capture of **every state a reader can reach**, at **1440 × 900 and 390 × 844**:
- **Scroll stops:** one capture every half viewport from the top of the page to the end.
- **Planned states:** each in a fresh page, reached by its hash and steps (clicks, scrolls), from a plan file in
  `design/qa/plans/<page>.json`. The plan lists every state a reader can reach that a scroll alone does not show:
  - every year stop of the home line, all ten samples, the sky, the doors and the piece list;
  - every chapter scene, every open card, every fold opened;
  - every drawer, the list and the filters on Explore;
  - every sample in the side-by-side on Experiment.
- **A state in no plan fails the gate.** The builder's list of reachable states is checked against the plan, and so is
  every control the interaction sweep finds that opens something.

### 2. A blind bug hunt (fresh agents, not the builders)

Fresh agents read the captures, about 20 per agent, looking **only for defects**. They give no design opinion. The
defect classes:
- unreadable text;
- text overlapping text;
- **text on lines, bars or bands**;
- blank or empty areas where content should be (a strip with no notes, an empty card, an image that did not load);
- cut-off text;
- a wrong or missing image;
- low contrast;
- anything visibly broken.

Each defect is reported as the capture file, the box `x, y, w, h` in CSS pixels, the class, one line on what is wrong,
and a severity:
- **blocker:** it breaks reading or use;
- **major:** a visible fault a visitor would notice;
- **minor.**

A capture with any automated flag (part 4) is read by a second hunter as well. I check every reported defect in its
capture before it goes on the list, and false reports are dropped and counted.

The hunter's prompt is in this file, below.

### 3. The interaction sweep (`scripts/qa-interact.mjs`)

In every planned state, at both widths, **every interactive element on screen** is clicked (tapped on the phone), each in
a freshly loaded page. Its response within 2.5 s must be visible or audible:
- a DOM change, a scroll, or a URL change;
- or **sound at a real level**. Every WebAudio node connected to a destination is tapped by an analyser, and so is
  every media element through `captureStream`. The peak must pass −60 dBFS. A source started in silence is no sound.

Links to another page are fetched instead of clicked, and must answer 200. Off-site links are fetched with curl,
because a page's own fetch fails on CORS. A site that refuses automated clients (401, 403, 429, a redirect queue) is
UNVERIFIED and listed for a person to open. Inside a closed fold only links are checked (as links); other folded
controls are skipped (2026-11-25). Canvas targets (the sky's stars) are swept
by clicking the brightest separate points, 30 per state, and each must sound. **A dead click fails the gate**, and so
does a control covered by another element.

### 4. The automated checks

- **`scripts/layout-audit.mjs`** on every planned state, at five sizes: text against text (OVERLAP), CLIP, EDGE, TINY,
  and **LINE**. LINE is text against lines, bars and bands. The state is rendered with every glyph transparent, and a
  stroke under a text box (plus 3 px) is flagged, as **through** the text or **within 3 px** of it (REGRESSION §2).
- **Note pixels on every music strip** (`qa-states.mjs`, per capture). Every visible canvas, svg, roll, strip, staff,
  score or plate is cut from its capture. Under 0.2% ink (pixels away from its own ground) is **EMPTY**.
- **No sample strip empty.** All ten samples are planned states, so each is checked as above.
- The page's own feature checks: `regress.mjs`, `listen-check.mjs`, `explore-check.mjs`, `experiment-check.mjs`,
  `sound-check.mjs`, `listen-phone-check.mjs` and `chapter-check.mjs`, as each applies.

## Pass

| Part | Clean means |
|---|---|
| 1 | Every reachable state is captured at both widths; the plan covers every state the builder lists and every control that opens something |
| 2 | No blocker or major defect open; each minor one listed with a decision |
| 3 | No DEAD or covered control; every sound-making control passes −60 dBFS; at least 90% of swept stars sound |
| 4 | No LINE-through, OVERLAP, CLIP or EDGE on a designed state; no LINE within 3 px on a caption or title; no EMPTY strip that should hold notes; every feature check passes |

## Running it

```bash
CHROME_PATH=<chromium> node design/scripts/qa-states.mjs design/qa/plans/home.json design/out/_audit/qa-home/states
CHROME_PATH=<chromium> node design/scripts/qa-interact.mjs design/qa/plans/home.json design/out/_audit/qa-home/interact
CHROME_PATH=<chromium> node design/scripts/layout-audit.mjs <out> state1=<url#hash> state2=<url#hash> ...
```

- **Build from the sha, into this lane's own folder, and serve it on its own port.** Never serve a builder's live
  output (`dist/`, `out/`): it changes when the builder rebuilds, and the captures then mix builds. For the hero:
  - `git archive <sha> site/hero` into `design/out/_b_hero_<sha>/`;
  - copy its git-ignored generated inputs (`public/data`, `audio`, `fonts`, `materials`) at that moment, with their
    checksums in `INPUTS.sha256`;
  - use a local copy of `node_modules` (vite writes inside it), then `npm run build`;
  - record all this in `BUILT_FROM.txt`.
- **For the studio:**
  - `git archive <sha> studio` into `design/out/_b_studio_<sha>/repo`;
  - copy the studio's git-ignored inputs: `out/` (about 7.6 GB, its working data), `sources/raw/` and
    `tools/node_modules/`;
  - link `soundfonts/` and `.browsers/`;
  - in `repo/studio`, inside a scope, run
    `GIT_CEILING_DIRECTORIES=<B>/repo PYTHONPATH=src <studio>/.venv/bin/python -m studio.cli site --public --out <B>/out-public`.
  - Without the ceiling, git climbs from the archive into this lane's worktree (the same repository) and stamps
    this lane's sha as the build's "git" (2026-11-25).
  - Compare the result with the studio's own `out-public` of the same sha.
- **Serve two ways** (director, 2026-11-25).
  - The gate itself runs on `serve_range.py`, which answers byte ranges (206) as real hosts do: GitHub Pages, and the
    owner's tunnel. Check it with `curl -r 0-99`.
  - Add **one no-Range pass for audio seeks**: serve the same build with `python3 -I -m http.server` on a second
    port, then run `sound-check`, `listen-check` and the guide-note states (`play-sm-lg-li-*`) there.
  - Without Range, `audio.seekable` stays [0, 0] and a seek can snap back to 0:00. That was C30's cause, which a
    Range-only gate misses.
- **A settling wait is its own plan step,** after the scroll or click it waits for. A wait in the same step as an
  action would run before it, and the frame would show the previous state. The scripts refuse a mixed step.
- Run the browsers with the sandbox off and hardware GL, from a served copy of the build (`serve_range.py`).
- In this shell (zsh), pass each `name=url` as its own argument: an unquoted variable is not split.
- Check the report's record count against the inputs.

## The bug hunter's prompt (verbatim, per batch)

> You are a QA tester looking for visual defects only, not judging design. Open each of these captures of one website
> (their paths below) at full size. For each, list every defect you can see: unreadable text; text overlapping text;
> text sitting on or crossed by a line, bar, border or band; blank or empty areas where content should be (for
> example a music strip or staff with no notes, an empty card, an image that did not load); text cut off by an edge or
> a box; a wrong or missing image; low contrast; anything visibly broken. For each defect give the file, the box as x,
> y, width, height in the image's pixels (the captures are 1440 px wide, or 780 px for phone captures at 2×), the
> class, one line saying what is wrong, and a severity: blocker (breaks reading or use), major (a visible fault a
> visitor would notice), minor. If a capture has no defect, say "clean". Do not report design preferences. Be exact:
> every defect you report will be checked.

**Added to the prompt for dark-mode batches** (2026-11-25):

> These pages are in dark mode. Check the contrast of every text and figure against its own ground, and measure where
> unsure. By design (rule C11), the course's era paper stays light in dark mode, with light inks: plates, drawing boxes,
> the record and listening cards, the band panel and the instrument cards. Do not report those surfaces as light-mode
> colours. Do check the ink on them. Chapter 13's sky world follows the theme.

**Harness rules for shooters** (2026-11-25):
- Load each page in a fresh browser context. The theme toggle persists in `localStorage`, so a shared context carries
  dark into later pages.
- Measure a clip's box after the page settles.
- Make the phone's sticky `.rail` static before taking tall clips.

## State plans

- **Home:** `design/qa/plans/home.json`. It has 34 planned states:
  - the top;
  - the 16 piece years (`#at=YEAR`), with 1827 also with modern notation;
  - samples 1 to 10, through "What the model wrote" and Next;
  - the sky, with 30 star clicks;
  - the doors, the piece list and its end.
  - The scroll stops come on top of these.
- **Listen, Explore, Experiment:** written at each page's next gate, on the same pattern:
  - **Listen:** every scene's plate and its aid before and after Play, every fold opened, every card's "Look closer",
    the scene bar on the phone.
  - **Explore:** the map, a drawer from a star and from a row, a restricted drawer, the list, More filters, and each
    filter in use.
  - **Experiment:** all ten samples in the side-by-side, Showcase, Compare, Research notes.

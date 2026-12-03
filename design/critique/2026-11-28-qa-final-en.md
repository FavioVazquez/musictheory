# Full-site sweep: the English final (release report cdf88e8f), 2026-11-28

Design lane. The director's final sweep on release's **assembled English export**, as the baseline for Sunday's
two-language re-export. Blocker and major first; minors are listed for their lanes. The rehearsal on dry run 3 is in
`critique/2026-11-28-qa-final-dry3.md` (42b6815 on main).

## The export

- **Release's English final:**
  - report.json sha256 cdf88e8f…1bcd; source main@42b6815, release code 4f4d196;
  - exported 08:35–08:54Z, 9,167 files, 1.1 GB;
  - inputs: studio fc63582, course f10e905 (9fb7e68), home 7f43c41, the films.
- **My copy:** `out/_b_release_final/preview` (26,103 files with the repo view), served on serve_range 8941 (Range) and
  http.server 8940 (no Range).
- **Not in it:** Spanish (/es/), which comes in Sunday's re-export, and the fixes that ride that re-export (below).

## Coverage, stated plainly

| Part | Covered | Not covered |
|---|---|---|
| Files | The course input (f10e905) against site/listen/: all 6,181 files present and byte-identical, the 17 dry-run drops included; no credits.html. The final against dry run 3, file by file: experiment 394 files changed (the studio's fc63582 tree), model-samples 31, explore 3, home 1 thumbnail, listen = the 9fb7e68 delta plus the 17 restored files. | The repo view, beyond CREDITS.md and the link check. |
| Links | Static: 4,610 local references on 21 pages, against the disk. In the sweep: every link on screen fetched (in-site) or curled (off-site). | Off-site hosts that refuse automated clients (134 UNVERIFIED, for a person to open). |
| Captures | 21 pages × 1440/390/320 × light/dark: 126 runs, 5,076 captures at one per viewport height, theme preset and asserted, every failed request and console error logged. | Home, Explore and Experiment have no theme code, so their dark runs equal light. |
| Width | `scrollWidth` at every stop of every run; the clipped-text probe at 320 and 390 on all 21 pages, with folds and credits open. | — |
| Blind hunt | 13 hunters on 374 images: every page outside the chapters at every width and theme (the studio's tree was re-rendered). | Chapter bodies: byte-identical to course f10e905, gated in the rehearsal hunt (26 batches) and the 9fb7e68 delta. |
| Interaction | All 42 plans, deduplicated (QA_SEEN): one view per viewport height at 1440 plus the planned states of home, Explore, Experiment and Showcase, and the top three views at 390. 9,047 clicks, with 9,626 repeats skipped. | Controls inside closed folds (only their links are fetched, as QA.md says). |
| Feature checks | check-qa (f10e905's suite) on `/site/listen`, Range on and off; the studio kit (f3757c5) per chapter on both. | — |

## Blockers

None.

## Majors

1. **Two in-site links 404 (release; found by the interaction sweep).** The showcase moved under `experiment/` in the
   assembled layout, and two of the studio's links were not mapped:
   - the showcase's "All ten on one page →" goes to /site/experiment/model-samples/phase-one/ (the page is at
     /site/model-samples/phase-one/);
   - phase-one's "Back to the Experiment" goes to /site/showcase/index.html#made (the showcase is at
     /site/experiment/showcase/).
   - The hrefs are built in JS, so the static check did not see them. Sent to release and the studio. **To fix in the
     re-export; verify there.**
2. **Home at 320: the caption block does not fit (hero).** Found in the rehearsal and still in this export, which
   carries hero 7f43c41.
   - At every piece stop the title is squeezed to about 90 px.
   - 1899's title is drawn over its caption, "Moszkowski" runs into "Turn the sound on", and the After 1909 title sits
     under the sample panel.
   - **Fixed in hero b86f81c** (year on its own row, title about 200 px, the 44 px dial alone), with the 320 backlog
     items that block reading or tapping. **In the re-export; verify there** at 320, 360, 375 and 390 in both
     languages.
3. **The course hub's empty main column at 1440 (course).** About 880 px; this export carries course f10e905.
   - **Fixed in course d2f5a93:** the captions start 28 px below the era line at 1280, 1440 and 1920, in both
     languages, measured in my gate of that build (d7b0fbb). **In the re-export; verify there.**

## Fixed since the rehearsal, verified in this export

- **The story's "Calib. B" on phones (studio fc63582).** The width probe no longer finds it at 320 or 390, and three
  hunters read the row correctly in both themes.
- **The 17 dropped course media are present,** byte-identical to f10e905. The kit's C30b passes in chapters 2, 3, 5
  and 10, where it failed on the missing records.
- **credits.html is gone.** CREDITS.md and CREDITS.es.md render in the repo view with no page overflow; at 390 the
  table scrolls in its own box, as GitHub shows tables.
- **Release's scrub:** 0 leak hits by release's strict run; the v2 pilot pool is held.

## Minors (for the owning lanes; none blocks)

- **Course, every chapter in light mode:** the aid boxes' paper texture still 404s here (f10e905). Fixed in addf69f
  and verified in d2f5a93 (0 failed requests). The texture's seam lines now cross card text; listed in the d2f5a93
  sheet.
- **Studio:**
  - at 1440 the "Calib. B" row's value sits 16 px right of the Arm A/B/C values (the fix's flex:none label);
  - phase-one reads "1 composers";
  - the showcase's next timeline card peeks at the right edge;
  - Experiment's sample-start rules run into the model's dots, and the Solace plate has an empty tail;
  - the calib1890 loss chart labels only "100.0 M";
  - a wrapped "…showcase →" link's underline runs the full column;
  - the Arm B continuation cards' hatched key sits over a strip with only a dashed rule;
  - a story list card ends mid-tuplet;
  - the phase-one research banner stays light paper in dark mode (readable).
- **Home (hero, 7f43c41 here):**
  - the playhead light line runs behind the intro's label, pill and "Turn" on phones (under the glyphs, readable;
    graded down from a hunter's major);
  - the 1791 quartet plate shows two staves of rests;
  - the 1875 stop caught without its title;
  - the cutoff bar runs into the ruler at stop-014;
  - a hard-edged cloud at stop-016;
  - the dim red model points;
  - the footer rule from x 0;
  - star dots near text on the hub's After 1909 panel.
- **Explore:**
  - the timeline's 1909 double rule is drawn over the 1900s bars, and the 1900 axis label is missing;
  - tag-row labels sit close under the pre-1600 dashes at 390.
- **Course chapters (rehearsal minors, unchanged here):**
  - centred two-line disclosure labels;
  - the band panel's tight two-line heading;
  - the Lithographed Cover note in its blue band;
  - hero caption clamps with no Full credit;
  - the empty band under RECORDINGS AND IMAGES;
  - "/favicon.ico" 404 on course pages.
- **Not defects:**
  - the GitHub links 404 only because the repository is not public yet (all targets exist in the export's repo tree);
  - home's "the model" sky label measures 4.77:1 losslessly (a hunter's 3.4:1 came from JPEG blur);
  - Explore's star clicks sound 27 of 30 times, which meets the 90% rule.

## For the owner (Sunday review)

- **The hero hides the era note at 380 px and under** (the "Sold as sheet music…" line beside the plate): a measured
  collision at 360 and 375 in both languages, so it's hidden there, and screen readers lose it at those widths too. A
  content trade-off, ruled by design for launch; yours to reverse.
- **The Menu under 520 px in both languages:** the director's decision from the picker spec, yours to confirm.
- **The frozen pre-registration files and FRAME.md ship byte for byte,** with their "" mentions: the
  director's ruling, yours to confirm.

## Checks

- **check-qa** on /site/listen: 2,584 PASS, 0 FAIL with Range on and off.
- **Kit (f3757c5)** per chapter: 14 of 14 chapters, 0 FAIL, both servers.
- **Width:** no page scrolls sideways at any stop, at 320, 390 or 1440. The clipped-text probe lists only known clamps,
  plus the hero's old sound chevron at 320 (fixed in b86f81c).
- **Failed requests:** only the paper textures (above) and /favicon.ico. No console errors besides these.
- **Interaction:**
  - 8,833 OK and 134 UNVERIFIED (off-site refusers);
  - 77 DEAD: the 2 broken links (5 + 1 hits); GitHub links (repo not yet public); 4 off-site timeouts (error 28);
    controls under the sticky header at a view's edge; selects and search inputs, which respond only to typing; the
    hub's current-page door; one timeline stop already selected; a card peeking at the edge;
  - 3 SILENT: Explore stars, within the 90% rule.

## Verdict

- **The English final is the baseline, with three majors fixed in builds that ride Sunday's re-export:**
  - home's 320 caption block (hero b86f81c);
  - the hub's empty column (course d2f5a93, verified there);
  - the two showcase/phase-one links (release).
  - No blocker.
- **The director's ruling:** we don't publish with any of them open. Each is to be verified in the re-export, alongside
  the Spanish delta. The course's Spanish majors are in the d2f5a93 sheet.

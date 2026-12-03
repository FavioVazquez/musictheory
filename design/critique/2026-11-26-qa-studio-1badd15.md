# QA gate: studio 1badd15, with the deltas 6995e72, 3cfb5e2 and 011cbe7 (2026-11-26)

**What was gated.**
- **1badd15 in full under QA.md.** This is 87b2297 plus the 320 px header CSS, on 5d708e7. The gate covered:
  - every plan (story, story-open, story-dark, showcase, showcase-dark, Experiment, Explore, Explore-dark, studio home)
    at 1440 and 390, plus 320 for every page;
  - 63 blind hunt reports;
  - wording against STATUS.md;
  - the sweep, cut short when the fix sha came in.
- **The deltas on top, as delta gates:**
  - 6995e72 (W6/W7, "Where it stands");
  - 3cfb5e2 (SD1, the story's dark incipits);
  - 011cbe7, one fix sha for SM1–SM15, card 6 and the minors.
- **Builds.** Each sha was built from `git archive` (`out/_b_studio_<sha>.build.sh`). From 011cbe7 on, the build also
  archives docs/, eval/frozen, eval/results, eval/training_facts.json and writeup/public/STATUS.md from main (edd50e2),
  because the story reads them.
- **Served** with serve_range: 1badd15 on 8981, 11f63bc (baseline) on 8982, 011cbe7 on 8987.
- **The 011cbe7 delta in numbers:**
  - all 15 plans re-captured (`out/_audit/qa-studio-011cbe7/`);
  - a shift-proof diff against the 1badd15 captures: 1,397 changed, nearly every capture, because the verdict section
    and many figures were rebuilt;
  - 48 blind hunts of the changed captures, 1,397 captures in all (`hunt/report-*.md`);
  - my probes on both builds;
  - the studio's own qa-regress (011cbe7 tools) run on my build.

## 1badd15: what the gate found, and a correction

The majors went to the studio in the course of the gate: SD1 and SM1–SM12. SM13–SM15 and the minors are in
`out/_audit/qa-studio-1badd15/known.txt`.
- **Correction, SM1 ("the story's data is empty: charter, ingredients, calibration, freeze manifests"):** this was my
  artefact, not the site's.
  - The studio's story reads docs/ and eval/frozen through git, and my archive build had no git.
  - My "their build too" check was wrong: it grepped a fallback string that ships in every build.
  - The studio made the build read its own tree when git is absent, and made the build refuse a story that lacks
    those inputs. So the artefact cannot reach a release built from an archive.
- **W6/W7 (6995e72): fixed (V).** Two gists, both ids and manifest hashes checked on main; the now line matches
  STATUS.md; a drift guard hashes STATUS.md. The build diff shows only the block changed
  (`out/_audit/qa-studio-1badd15/wording-check.md`).
- **SD1 (3cfb5e2 and 011cbe7): fixed (V).** The story's dark incipits draw in the paper ink, rgb(237,226,208)
  (`qa-studio-011cbe7/dark-incipit.txt`). A gap remains in its check: see the minors.

## 011cbe7: the SM items

| Item | On 011cbe7 | How checked |
|---|---|---|
| SM1 data from the tree | Charter, ingredients, calibration and freeze manifests show on my archive build; "No freeze manifests" is gone. **The freeze commits do not survive: ST2** | captures, hunts |
| SM2 red on dark cards | Fixed: red labels 7.0:1 on dark | hunters' measurements |
| SM3 gold links on cream | No hunter flagged it, and the studio's contrast sweep passes on my build. I did not measure it myself | regress |
| SM4 prompt captions | No hunter flagged a caption on notation | hunts |
| SM5 player length | No player time past its total. Card 6's player now reads "0:00" (minor below) | hunts |
| SM6 histogram labels | No hunter flagged them; my size probe failed to measure (read 0), so this is unverified | — |
| SM7 compare at 390 | **Fixed (V):** page 601 px wide on 1badd15, 390 on 011cbe7 | `probe-sm.txt` |
| SM8 piece views at 390 | **Fixed (V):** 35 of 119 wider than 390 (max 579) on 1badd15, 0 of 119 here | `piece390-*.txt` |
| SM9 dark SUPPORTED pill | Fixed: 9.1:1 | hunters' measurements |
| SM10 Arm C reference | Fixed: Arm C rows read "vs selected held-out pool" | captures |
| SM11 chapter bar | The active chip is in view at 390 and 320; inactive chips at the ends scroll | hunts |
| SM12 fixed scales | The scales are now fixed (±1 shares; H2 symmetric log to ±100), but the rebuild brought **ST1** | captures, hunts |
| SM13 Experiment century label | Takes a second row at 390, as designed | hunts |
| SM14 score box height | **Fixed (V):** the small score boxes shrink to their scores (210 to 166 px at 1440, and 120 px around a 102 px score at 390) | `probe-sm.txt` |
| SM15 panel label | Not checked separately; no hunter flagged it | — |
| Card 6 (s10411825) | Built as ruled (text card, reason computed from the score, audio kept), but **ST3** | captures, hunts |
| 320/360/390 headers | Every page's header fits (scrollWidth = width) | `header320*.txt` |

## Major

| # | Where | What | Fix (and a check that fails on 011cbe7) |
|---|---|---|---|
| **ST1** (new, from the SM12 rebuild) | The verdict (story section 06) and Calibration B forest plots: every card in every arm (A, B, C, B0, A_scores_only, T1–T3), at 1440, 390 and 320, light and dark | The value and series labels sit inside the plot column, so the zero line runs through them: "+21.356 [+0.249, +96.2\|99]", "vs selected held-out po\|ol", "beyond this s\|cale", "-0.03\|1]". On H2's log scale the CI bar and dot sit on their own label ("vs ckpt30": bar 5 px over "-69.477 [-113, +4.955]"), and the axis ticks start at that label's baseline, so they read as extra commas. Reported in every verdict and calibration capture the hunters read (`crops/h2-320.png`, `crops/verdict-arm-c-1440-dark.png`) | Put the label rows outside the plot band: above each bar row, or in a column left of the axis. Give the ticks their own row under the last bar. Keep 4 px or more between any rule and any glyph. Check: no text box intersects the zero line, a bar or a tick (the layout-audit LINE test). Their qa-regress passes on this build, so it does not test this |
| **ST2** (new on the release path) | Story, the pools caption | "Freeze commits: — (eval/frozen)." `story.py:233` reads the commits from `git log --diff-filter=A` in eval/frozen. A build from an archive has no such history: mine, and the release, which ships as one fresh commit (it would print "—", or the release commit) | Bring the commit ids with the data (from a manifest written on main, or from docs/FROZEN-HASHES-*.txt). Make build_story refuse a story without them, as it now does for the SM1 inputs |
| **ST3** (new, card 6) | Story Arm C list (b) card 6, at 1440, 390 and 320 | The text card cuts the line after "X:1" ("M:7/4…") in half at the panel's bottom edge (glyph rows 420–423, panel ends at 424). Card 9 ends its long line with "…" | End the text on whole lines, or with "…", as the other text cards do. The player reads "0:00" on the same card (minor) |
| **ST4** (predates this sha, missed on 1badd15) | Story list cards with two or three staves | A few strips are crushed past reading at desktop and phone width: Arm C list (a) card 1 (s410004, 230 × 19 px at 1440, the same on 1badd15), Arm B list (b) card 8 (march-03), list (b) card 8 (s10421509), and the showcase "What the model made" Sample 1 at 1440. Many other dense strips at 320 are a few px per staff | Give a multi-staff strip a floor of about 6 CSS px of staff line spacing, and show fewer bars rather than shrink the staves |
| **ST5** (1badd15 known item 18, not fixed) | Story Arm B cards | The caption's hatched swatch, "Bars 6–9: the model's continuation", has no hatching anywhere in the strip (pixel scan: the swatch colours never appear in a strip) | Draw the continuation bars' hatch in the strip, or drop the swatch. "Bars 5–5" captions (item 19) remain too |

## Minor

**Story**
- **Dark thumbnails, three staves (an SD1 check gap):** the staff lines measure 1.5 to 3.0:1 on the card. My own
  measurement on stop-139 gives 1.47 to 3.01 by row; a hunter measured a peak of (95,86,78) on (30,23,19). The noteheads
  are about 14:1. The SD1 check passes, so it seems to measure the brightest ink; measure the lines themselves.
- **Mono lists break mid-word and mid-number** ("All 87 / All 21 listed": "quarte|rs", "(1.0|67e+05", "ckpt3|0",
  "s1271034|4"). 1badd15 known item 24. The studio says ids now break at hyphens, but these break anywhere.
- **The two section-11 cards touch** ("Also in section 11", "Notes the reports raised"): 0 px gap, their gold and red
  bars run together; elsewhere cards sit 19–38 px apart.
- **"cutoff · 31 Dec 1909":** the 1800 and 1900 gridlines run up to the label's baseline (390, 320).
- **The 30M validation-loss chart** has one point per seed: three dots at the left edge, labels about 300–400 px away,
  and the caption says "one line per training seed".
- **Small breaks:**
  - "Calib. B" wraps to a lone "B";
  - "12 of 12" wraps;
  - "→" wraps alone ("…on the showcase →");
  - "by design Every" is missing a period;
  - "shuffle_pitches_se|l" breaks at an underscore;
  - "eval code" labels are set in mono among bold sans siblings.
- **Share bars under about 12 px (4–6%)** are clipped flat on the right.
- **The W-WIDTH check fails at 320** (the studio's own check on my build): the B vs B0 table is 288 px in a 284 px box.
- **Notation:**
  - in some model samples a whole rest fills its measure exactly and fuses with both barlines into an "H";
  - high bass notes on ledger lines touch the treble staff (cards 2, 5, 6 in places).
- **Content notes, not visual:**
  - the length-cap list shows "6.085e+116 quarters" and "1.206e+25 quarters";
  - h2_lhl_melody_per_bar is drawn on a log scale in the Arm B0 H2 card and on a linear scale in Calibration B T2.

**Showcase, Experiment, home**
- **The home page's READY badge** covers the thumbnail heading ("Phase one") at 390 and 320, and slightly at 1440. It
  is the same on 1badd15: known item 30, not fixed.
- **The Experiment piece selector at 390** cuts "Lift Every Voice and Sing · J. Rosamond Joh" with no ellipsis.
- **Dark showcase contrast:**
  - the search placeholder is (117,117,117) on (28,21,18), 3.91:1, and the only cold grey;
  - the RUNNING dot is 2.3:1 (it may be a frame of its pulse).
- **Collection:**
  - at 1440 the SEARCH and PERIOD labels sit 6 px out of line, and at 390 the KIND and SORT labels 12 px out of line;
  - Corelli's "1:16" wraps alone;
  - at 320, "Oldest first" touches the first card, and SEARCH sits 21 px under the intro;
  - Monteverdi and Corelli thumbnails sit right of centre;
  - Aloha 'Oe shows a lone "(" brace with its second piano staff missing;
  - Monteverdi's and Aloha 'Oe's six-staff thumbnails are unreadable at 390.
- **Experiment:**
  - the right-hand credit line wraps to a leading "·";
  - "The sound" breaks one word per line at 320;
  - at 390, "1900s / 1,729" sits alone, out of line, on the second row.

## Coverage notes

- The dark showcase uses an eval to set `data-theme`, because the page has no theme button (known). Explore has no
  dark mode.
- **The story with folds closed** (plan `story`) was re-captured after a crash under load (`new/story-b`). Its scroll stops cover the same content as story-open (folds open) and story-dark. Its play and route states (`play-*`, `#/p/`, `#/compare/`) were diffed (440 changed) and hunted in 15 batches: see the appended section.
- **The sweep** on 1badd15 was stopped when 011cbe7 arrived; the 011cbe7 sweep (qa-interact on every plan, then the sound check on Range and plain servers) started at 15:30Z and is appended here when it ends.

## Verdict

- **011cbe7: no blocker.**
  - Fixed and verified by my own probes: SM7, SM8, SM14 and SD1.
  - Fixed as far as the hunt and the checks reach: SM1, SM2, SM3, SM9, SM10, SM11 and SM13.
  - Unverified: SM6 and SM15.
- **Five majors:**
  - new in this sha: **ST1** (the forest-plot labels) and **ST3** (card 6's cut line);
  - on the release path: **ST2** (freeze commits);
  - older: **ST4** (crushed strips) and **ST5** (the Arm B hatch).
- **Before the story goes public:** fix ST1–ST3, each with a check that fails on 011cbe7. ST4 and ST5 belong in the
  same sha if they fit; otherwise each needs a dated reason.
- **The studio's qa-regress passes 195 of 199 on my build** (one real W-WIDTH 320 failure, three from my setup). It does
  not see ST1, ST3, ST4 or ST5. Add a text-on-line test like layout-audit's LINE to it.

## Ruling on ST4 (studio's question, 2026-11-26, after the sheet)

The studio asked: grow the panels, or show fewer staves? Three staves in an 80 px panel give at most about 3.4 px
between lines. My answer: show fewer staves. Card heights do not change. This replaces my earlier "about 6 px" with:
1. **Floor:** the staff-line spacing is at least 4 CSS px as drawn, in every panel and at every width. The hunters read
   3 CSS px (6 device px at 2x) as barely legible, and 4 or more as readable.
2. **To reach the floor, in order:**
   - (i) drop bars, never below one;
   - (ii) then show fewer staves, three to two and two to one, chosen by the staves rule (keep the top staves when no
     bar shown is silent on all of them; otherwise the busiest, ties to the lower staff, in score order).
   - The caption says what is shown: "Staves 1–2 of N" or "Staves 3 and 7 of N", plus "bars 1–2" when bars were
     dropped.
3. **Strips held by their height** (wide ledger ranges): step (ii) applies to them too. A single staff that still misses
   the floor is drawn at the floor, and its extreme ledger notes clip at the panel edge, with a small up or down mark on
   that side.
4. **Check ST4:** at 1440, 390 and 320, every thumbnail's line spacing is 4 CSS px or more, and its caption matches the
   staves and bars drawn. It must fail on 011cbe7 (s410004 at 1440: two staves in 230 × 19 px).

## Appended: the story's play, piece and compare states (`new/story-b`, 15 hunts, 440 changed captures)

**Major**
- **ST4 is wider than the table says.** At 1440 most list-card thumbnails fall under the 4 px floor:
  - three-staff strips draw their lines 2.0–2.5 px apart, two-staff strips about 3.3 px, single staves 2.3–2.8 px;
  - this covers Arm A card 9, Arm B lists (a) and (b), and Arm C lists (a) and (b) (hunts P04–P06);
  - at 390 single-staff strips fall under it too: Arm B list (b) cards 3, 8, 9, 10 and 7 (calibration), and Arm C (b)
    card 6, at 2.5–3 CSS px (P13, P14);
  - the ST4 ruling above covers them. Check ST4 runs at 1440 as well.
- **ST6 (new, the other side of SM8): the piece views at 390 scale the whole score down to fit.**
  - Every engraved score on the 390 piece pages draws its staff lines about 2.8 CSS px apart, single staves included
    (P10: 27 piece pages, among them s100015, s1200994, s12200023).
  - On 1badd15 the same score was larger and ran off the screen; SM8 fixed the run-off by scaling
    (`crops/piece390-s100015.png` against `-old.png`).
  - The piece view is where a reader reads the score. Re-lay the systems at the panel width (Verovio pageWidth and
    scale) so the staves keep the 4 CSS px floor and break into more systems, instead of scaling the drawn score.
  - Check: on every piece view at 390 and 320, line spacing is 4 CSS px or more, and the page is no wider than the screen.
- **ST7 (new on these pages): "drawn quieter" prompt bars keep full-black beams.** Their heads and stems are grey
  (200–235 on the band), but the beams, flags and dots are drawn at full ink. The worst case is calib1890 march-03
  s12200023: black beams float over notes you can hardly see. Milder on march-02, 04, 15 and 16, and calib1890
  march-09 and 12. Give every glyph of a prompt bar the same quiet ink.

**Minor**
- **The bars labelled as the model's are off by one.** Every Arm B and calibration B card numbers its first strip bar
  "5" while the caption says "Bars 6–9: the model's continuation" (and "6–7", "6–8"). The engraver counts from 1, so
  the strip shows bars 5–8 and bar 5 is the prompt's last bar. Either the strip or the caption is wrong. One card,
  march-15 s200197, says "Bars 6–9" over a two-bar strip.
- **The hatched swatch with no hatching** also sits beside the repair notes on Arm A and C piece pages, not only on
  Arm B (ST5's wider face).
- **The ligature is not fixed on the piece pages.** The studio listed "no ligatures in ABC text" as fixed, but in the
  piece pages' ABC panel at 390, "-|" still draws as one joined glyph (s10100054, s10100133).
- **Durations:** the card's duration and the bottom player's total differ, usually by 5 s and on some cards by 10–18 s
  (card 6 2:39 / 2:51, card 9 2:17 / 2:33, Arm B card 10 1:00 / 1:18, Arm C (a) card 9 8:20 / 8:34). On short pieces
  most of the player's roll is empty.
- **Card 6's player and piece-view rolls** are blank but for a tick, though the note says "a few loud notes".
- **Piece pages:**
  - keyboard roll bars sit behind the "KEYBOARD" label, or are cut in half by the panel's top border;
  - "…HandOrganHornpipe#0" wraps to a lone ")";
  - prompt_source_id breaks mid-token ("book1" / "#75");
  - "What was done" runs one word per line in a 70 px column;
  - the "Generated" pill sits flush on the card border;
  - "Prompt · bars 1–N" captions are about 6 CSS px tall at 390;
  - ledger stacks reach the next staff's line in places (s100011, s100012, s100642, s100752, s101391, s1422411,
    s10410098);
  - an inner triplet "3" sits on a staff line (s11410909).
- **Chapter pages:**
  - ch-question at 390 has a 10 px near-black band between the header and the chapter bar;
  - tall playing cards scroll their badge and first staff under the sticky chapter bar.
- **The Arm B bar number** above the clef is about 3 px tall at 1440: a speck.

**Clean:** the anchors, chapter states and compare views apart from the above. The prev/next sample chain is
consistent on every piece page read.

## Ruling on ST6 (studio's question, 2026-11-26): a horizontally scrolling score frame on phones meets ST6

1. **Size:** staff lines 4 CSS px or more apart at 390 and 320 (the desktop staff size), and the page no wider than the
   screen (SM8 and W-WIDTH hold).
2. **Scrolling:**
   - the frame scrolls sideways only;
   - a vertical swipe on the score scrolls the page (touch-action: pan-x pan-y, no scroll trap);
   - the frame never needs a vertical scroll of its own; all staves show at full height.
3. **Cue:** a fade plus "→ more" wherever more score lies past an edge, on both sides once scrolled. The frame is
   focusable, and arrow keys scroll it.
4. **Follow:**
   - while playing, the playing note stays in the frame with at least a bar of lead room;
   - while paused, a reader's scroll is never snapped back;
   - pressing play again resumes the follow.
5. **Orientation:** a sticky first column with the clef and staff label, so the staves of a big score stay named once
   scrolled. If it does not fit this sha, it is an open minor.
6. **Check ST6,** on every piece view at 390 and 320:
   - line spacing 4 px or more;
   - page scrollWidth = screen width;
   - the frame scrolls where the score is wider, with the cue present;
   - after a mid seek, the playing note's box is inside the frame.
   It must fail on 011cbe7.

## Appended: the 011cbe7 sweep (ran 15:30Z to 19:22Z)

The sweep ran qa-interact on every plan at 1440 and 390, on serve_range 8987. It made 3,673 interactions and 59 came
back not OK. Each of the 59 has a cause, and none is a fault of the build:

| Page | Interactions | Not OK | What they are |
|---|---|---|---|
| story (two halves) | 1,824 + 1,246 | 25 + 0 | 19 self-links: the brand, "The story", "Compare" on Compare, and the current chapter's tab (`a.on`). 4 the compare `select.sel`. 1 a GitHub link. 1 "Score →" and 1 `summary` "Descriptive control · scores-only model", once each; their twins pass. These two are re-checked on 76155a5 |
| showcase | 150 | 14 | 8 the search box and the sort menu. 4 GitHub links. 2 the "Collection" self-link |
| Experiment | 66 | 9 | 2 the "The real piece beside the sample" select. 4 /listen/ and /explore/. 3 GitHub links |
| Explore | 376 | 9 | 8 /listen/. 1 an empty point on the map canvas |
| home | 11 | 2 | the brand, a self-link |

- **Off-site links:**
  - The GitHub links (PREREGISTRATION.md, DATA_LICENSES.md) return 404 because the repo is not public yet (known before launch).
  - /listen/ and /explore/ are other lanes' doors, which a studio-only server does not have.
- **The selects and the search box:** a click on a select or an empty input changes nothing, so the sweep cannot use
  them. I drove them by hand (`qa-studio-76155a5/probe-controls.mjs` and `probe-sort.mjs` on 8987):
  - each sort order re-orders the collection;
  - searching "Engraved" narrows 38 cards to 19;
  - Experiment's selector changes the page.
- **Sound check** on Range (8987) and a plain http.server (8988), the same on both:
  - S2, S5, S1p and S1q pass on all four pages.
  - S3 ("fades") finds no `button.hear`, a course control, so it does not apply here.
  - Minor: on the story, S1 fails because the sound control is not last in the bar.

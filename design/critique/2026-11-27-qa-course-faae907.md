# QA gate: course faae907 + c5d6043, the new chapter 9 "The Spanish tinge" (2026-11-27)

Design lane.

- **faae907** adds chapter 9, spanish-tinge (1840–1920), with studio modules 705de39.
- **c5d6043** adds no page input: TEACHING, `content/SCHEMA.md` (3 to 6 tracks), `check-qa.mjs` (Q-TABROW on phones) and
  the new `check-tracks.py`. The faae907 build therefore stands for the pages; c5d6043's checks were run on it.

## How it was gated

- **Build:** `git archive faae907` with the course's public inputs (`out/_b_course_faae907.build.sh`). It was served on
  serve_range 8993, with a plain http.server on 8994 and 8992 for the no-Range runs.
- **Plans for ch 9:**
  - 101 play states plus 48 views (`course-spanish-tinge.json`): 359 captures at 1440 and 390;
  - the open plan: 238 captures;
  - the dark plan: 238 captures.
  - Two plans failed a browser screenshot on their first run and were re-shot: ch 9 dark, and ragtime-to-jazz, whose
    1440 pass was complete and whose 390 pass was re-shot alone.
- **The other 12 chapters:** their 8361d7a plans were re-captured on faae907 and diffed against 8361d7a.
- **Hunt:** every ch 9 capture, 835 in all, in 28 blind hunts (L01–L20 light, D01–D08 dark with QA.md's dark paragraph),
  plus the other chapters' changed captures (X1).
  - Every major a hunter called was checked by me: crops, a pill probe (`shot-pill.mjs`), a dark-hero probe
    (`shot-darkhero.mjs`) and the sources.
- **Checks:**
  - listen, phone, sound ×2, guide seeks ×2;
  - the layout audit;
  - qa-regress with the studio kit 705de39, Range on and off;
  - chapter-check with the neighbours (american-roots, ragtime-to-jazz);
  - the rendered text of all 13 chapters;
  - c5d6043's `check-tracks.py`, and its `check-qa.mjs` on all 13 chapters, Range on and off.
- **Interaction sweep:** qa-interact, two halves. It is still running and will be appended.
- **Records:** `out/_audit/qa-course-faae907/` (`findings.md`, `hunt/reports.md`, `hunt/WAVES.txt`, crops, pill and
  dark-hero shots, logs).

## Majors (all sent early to the course; A, B and C also to the studio)

| # | What | Where | Owner |
|---|---|---|---|
| **CH9-A** | In the Amapá strains bar, the italic "again" is drawn over the big "A" in the two narrow blocks (3rd, x 454–497; 8th, x 802–845) | 1440, light and dark (stop-029, the form-b states) | Studio modules (course check Q-FORMAGAIN, 52adac0) |
| **CH9-B** | The güiro's "Play a sound" pads read "Key 73" / "Key 74": modules.js DRUM_NAMES has no 73/74 (GM Short and Long Guiro), so the fallback `Key ${m}` shows | 1440 and 390 | Studio modules (Q-PADNAME). The studio has named every GM key 27–87, not yet committed |
| **CH9-C** | The Guitar (Choro group) and Claves (Percussion) cards show an empty, photo-height slot, 289 px, with no credit, beside cards that have photos. At 390 the slot is 0 px and the card simply has no photo | 1440 | Studio modules for the whole class (Q-PHOTOSLOT: 6 cards in 3 chapters, the older ones included); the photos are asked of the owner |
| **CH9-D** | Scene 6 says "The score lights up as it plays: watch the lower staff, the left hand." right over the inline pill "Solace: the first strain, with its score". Pressed, the pill plays, but no score is drawn anywhere on the page: 0 engraved notes after 7 s. Only the listening guide's Solace track has its score | 1440 and 390 (probe; L17 found it blind) | Course, text or pill (the CR14 class) |
| **CH9-E** | In dark mode, the hero's cutoff note ("31 December 1909 · This site's experiment… See what it wrote →") is `.roll-note.mono.left`, colour oklch(0.93 0.01 250) on the band paper oklch(0.9 0.035 80): about 1.1:1, so it is unreadable and its link is lost. Ragtime-to-jazz's `.roll-note.mono` keeps dark ink (oklch 0.24) in dark mode | Dark, 1440 | Course CSS (C11: light paper keeps its dark ink) |

## Minors (for the course's revision pass)

- **Form bars and grids:**
  - **Corta-jaca bar at 1440:** the letters lose 1–2 px at the top (a "B" without its top stroke), and "First secti…" is cut.
  - **Return arcs at 390:** the two arcs cross and merge, and the second-row repeats get none.
  - **Form grid at 390:** the 5th block "A again" wraps alone and stretches to 700 px.
  - **Danzón bar, dark 390:** the E block shows only "last".
- **Rolls:**
  - the habanera and cinquillo rolls keep the Joplin roll's legend ("on the beat" / "the part under the tune"), which does
    not match their marks;
  - in Joplin's habanera-bass roll, six tune bars sit flush on the part under them.
- **Waveform:** in scene 5 the "stop" label is centred under the "new section" mark.
- **Credits and sources:**
  - the La paloma and Solace credits end "piano ·" with nothing after;
  - the Flute and Violin record credits repeat the title;
  - raw field names in the text: "licenseurl" (Percheros), "isPublicDomain true in the Met API" (Güiro, Cavaco), and an
    internal sha, "studio b4a2dd2" (La paloma);
  - source 39's link is in capitals, "WWW.TRADITIONALMUSIC.CO.UK";
  - footnote 11 breaks "S." / "e C.a 747";
  - note numbers are out of order inside one superscript ("33,32", "16,3", "24,20", "21,20,22", "30,31,28", "29,28").
- **Text and spacing:**
  - three paragraphs have no gap above them ('Hear "La paloma"', "The think-aloud below", "The tango bands");
  - at 390, an empty ~46 CSS px band sits between "Play the band" and PRESETS;
  - after the cinquillo roll there is about 50 px more empty space than at other section ends (uncertain).
- **Hero and Meanwhile:**
  - a pale blurred strip sits behind the "CHAPTER 9" row (a scrim?);
  - in dark mode, the scene 5 record card's Play pill outline is about 1.1:1 on the paper (its icon and label read);
  - Meanwhile cards are cut with "…" and have no way to expand;
  - after "Later", each lane holds one card with about 860 px empty beside it;
  - a lane gap label is clipped to "ars ·".
- **Content, for the course:**
  - two pills give the same 0:41–0:54;
  - the footer's NEXT reads "Chapter 11 · From ragtime to jazz": chapter 10 is not built yet. Is that intended?
- **Leads to confirm** (they may be the design):
  - the hero and cover strips start with bare staff (375 px at 1440, 200 px at 390) before the first note;
  - chapter-check flags american-roots for sidenotes, 1 against the pilot's 6 (3ab79d7: 1 against 3, pre-existing);
  - chapter-check flags ragtime-to-jazz with 0 against the pilot's 6, though ragtime is the pilot.

## The other 12 chapters

- Three captures carry a new band and a few more have small raw changes. All are what a new chapter brings: "chapter 9" is
  now an underlined link in american-roots, ch 7 and what-came-after.
- The hunt of the changed captures (X1) is clean.

## Checks

- **Ch 9:**
  - listen L1/L2, desktop and phone: PASS;
  - phone P1–P5: PASS (P4: 23 closed 44 px disclosures);
  - sound S1–S5, Range on and off: PASS;
  - guide seeks: 8/8 notes land on both servers;
  - **qa-regress (studio kit 705de39): 65 pass, 0 FAIL, on both servers.** The new engravings carry their spellings, so CZ2
    compares them directly;
  - text probe: 0 errors on all 13 chapters.
- **Layout audit:** only the title's two spans (as on every chapter), the viewport edges, and the course's known paper
  streak through "Gottschalk in Paris".
- **c5d6043:**
  - `check-tracks.py`: every chapter within 3 to 6 (spanish-tinge 6, what-came-after 0 by design);
  - `check-qa.mjs` on all 13 chapters: 2,044 PASS, 0 FAIL, Range on and off, including Q-TABROW and its phone half.
- **Contrast (dark hunts):** every text measured 5.0–16:1, except the CH9-E note.

## Verdict

- **Five majors** (CH9-A to CH9-E) and no blocker.
  - Three are drawn by the studio's modules: the form-bar "again", the pad names and the photo slot. The course's checks for
    them are at 52adac0; the photos are with the owner.
  - Two are the course's own: the Solace pill's missing score and the dark hero note.
- Everything else in the chapter reads and plays at 1440 and 390, in light and dark, with Range on and off.
- I'll re-gate the shas that carry the fixes as a delta, and append the sweep here when it ends.

## Sweep (appended)

- **Run:** qa-interact on ch 9, every view at 1440 and 390, in two halves.
  - Half 1 hit a navigation timeout after its 1440 views and two 390 views; its other 390 views were re-run alone (half 1b).
- **Controls:** **1,701 of 1,701 visible controls answer**, 414 of them with sound above −60 dBFS. 38 were covered at their
  stop and none are folded.
- **Links:**
  - in-site: 8 answer 200;
  - 2 others are `/explore/` and `/experiment/`, the other doors, which this build does not serve;
  - off-site: 45 OK and 4 unverified (403/429 to bots, e.g. metmuseum.org).
  - Two ecured.cu pages (Gottschalk, Miguel Faílde) time out (curl error 28) and could not be reached from here. This is not
    proof that they are dead; the course should check them by hand.
- **Records:** `out/_audit/qa-course-faae907/interact-spanish-tinge-p0/`, `-p1/` and `-p1b/`, with their logs.

# QA gate: course 0fbce50 (Reading music on) in full, its successor f2ca951 as a delta, and the flag-off twin f2ca951nr, EN and ES (2026-11-29)

Design lane. Three course builds, one sheet:

| Build | What it is | How I gated it |
|---|---|---|
| pub-0fbce50 | the final flag-on pair: the reading-head fix (073b7a6) on top of 083ad74 | in full |
| pub-f2ca951 | the Monday pair: 0fbce50 plus studio a2062ad (the waltz's note names fixed; the score frame without its fill). The diff against 0fbce50 is 22 `modules.js` and 21 `modules.css` files, nothing else | delta over 0fbce50 |
| pub-f2ca951-noreading | f2ca951 with the Reading music flag off: Monday's fallback | delta over f2ca951 |

## How it was gated

- **Snapshots:** `out/_b_course_{0fbce50, f2ca951, f2ca951nr}`, copied from the course's `pub-*` folders and re-hashed against their build manifests: 6,401 + 152 files (6,227 + 115 for the twin), 0 bad. Each job checked that its port served the snapshot under test (the manifest's sha256; the twin's `"reading": false` too). Check-qa ran from `git archive` of the same sha.
- **0fbce50, in full:**
  - check-qa EN and ES, Range on and off;
  - scores in every chapter and lesson;
  - every control type on 32 pages at 1440 and 390 (the errors-during-interaction rule);
  - labels (bare labels and the facing gap);
  - the head against the bar (`headbar.mjs`): 48 pages × 11 sizes;
  - the reading probes: note names on/off (`rnames`), the score window's clip (`rclip`), every "Show it on the score" press with its highlight (`rshow`), lit notes during play (`rlit`);
  - captures of every page at the full size set (11 sizes light, 1440 and 390 dark), then a blind hunt: 19 hunters on 622 captures, QA.md's prompt and the known list. I checked every call myself;
  - Q-GAP at all 11 sizes.
- **f2ca951, delta:** the reading probes again (note names at 4 sizes, clip, Show-it presses, lit notes), the blank-window probe (`blank.mjs`, the score window at 1.5, 4 and 8 s with names on), scores, control types, check-qa EN/ES Range on and off, captures at 1440 and 390. Plus my own check of the tap-along lane (`tapalong.mjs`).
- **f2ca951nr, delta:** `noread.mjs` (no Reading door, link or label on any page at 1440 and 390, after scrolling through and opening every `<details>`), the head against the bar, scores, control types, check-qa EN/ES, captures at 1440, 1024, 768, 390 and 320. I looked at the hub without its door by eye.

## Results

### 0fbce50

- **check-qa:** EN 2838 / 0, ES 2810 / 0, with Range on and off.
- **Scores:** 0 failed, EN and ES.
- **Controls:** exactly the set 083ad74 had, ruled in that gate (the skip link, links that leave the snapshot, and the rest), plus K. 525's slow key signature below.
- **The head fix (the 083ad74 blocker):** 0 hard findings in 528 views (no title under the bar, no left edge under 12 px). **Fixed.**
- **Labels:** 0 bare; the smallest facing gap is 13 px.
- **Reading probes:**
  - note names on and off at every size, with no overlaps and no errors;
  - 180 presses of "Show it on the score", 0 dead;
  - K. 525's key signature on lesson 4 lands after more than 1.5 s, but it is on screen at 4 s (12 of 12 presses). Minor.
- **Q-GAP, 11 sizes:**

  | Size | Pages with a hit |
  |---|---|
  | 1920 × 900 | 6 |
  | 1536 × 864 | 22 |
  | 1440 × 900 | 10 |
  | 1280 × 800 | 21 |
  | 1280 × 720 | 19 |
  | 1024 × 768 | 9 |
  | 768 × 1024 | 25 |
  | 390 × 844 | 0 |
  | 375 × 667 | 0 |
  | 360 × 640 | 0 |
  | 320 × 640 | 0 |

  - **Phones (390, 375, 360, 320):** 0 hits on all 48 pages.
  - **1024, 1440 and 768:** the same hits as 083ad74's (`qa-course-mon083/gap`), apart from one fewer at 768 (ES lesson 2). The chapters' hits at 1024 and 768 are the 5964a9e set.
  - **1280–1920:** no earlier run at these sizes, so I cropped one hit of each kind (`out/_audit/qa-course-final/gapcrops/`, contact sheets `view-gap-0..2.jpg`). All are kinds already ruled not defects:
    - a grid's short last row (the Meanwhile cards, the turning points, the band's instrument cards, the listening guide's cards);
    - a section head beside its empty column (ES "Momentos que cambiaron la música", "De dónde viene esto");
    - side notes set beside the lines they belong to (ch 7, note 4).
  - **The reading lessons at 1024 and 768:** one "section start" each, a 169 px pause between the lesson's section strip and "The story". It is the same in 083ad74, reads as a deliberate break, and there is none at 1280 and up or on phones. Not a defect.

### f2ca951 (delta)

- **The waltz:** note names on draw in EN and ES at 1440, 768, 390 and 320 (1,880 labels, 0 overlaps). **The blank window is fixed:** 126–179 glyphs are in the score window at 1.5, 4 and 8 s at every size (e533f63 had 0).
- **Score window:** it scrolls in both directions with names on (1239 × 9439 at 1440 ES) and fits the panel with names off.
- **Show it on the score:** 90 presses per size, 1 slow: the same K. 525 key signature (lit on screen at 4 s, 12 of 12 in a re-check).
- **Scores:** 0 failed. **check-qa:** EN 2838 / 0, ES 2810 / 0, Range on and off.
- **Controls:** exactly the 0fbce50 set (96 runs).
- **The tap-along lane (L3, L5, L7):** the hunt's "empty before play" call is by design.
  - The lane stays empty while you hear the bars and while you tap.
  - When the pass ends (its length plus 0.9 s), it draws the bar lines, a tick for each note, your taps as rings and the legend, with "Your taps are the rings…".
  - Checked EN and ES at 1440 and 390 (`d-f2ca951/ta/`); the only 404 was the favicon.
  - **Struck.**
- **The three reading majors below are still in f2ca951:** the pages and `course.css` are 0fbce50's.

### f2ca951nr (the flag-off twin, delta)

- **No reading door:** no Reading link or label on any of the 32 pages at 1440 and 390. noread flagged 2 lines of text: the ES hub's "No necesitas leer música" and ES ch 0's prose. Both are ordinary sentences ("you don't need to read music"), not the door. Not a defect.
- **The hub without its door:** at 1440 and 390 ES, no hole where the door was. The bar has four doors.
- **Head against the bar:** 352 views, 0 hard.
- **Scores:** 0 failed. **check-qa:** EN 2838 / 0. ES 2809 / 1 the first time: Q-PLAYSTATE on spanish-tinge ("no progress while playing"). It passed 212 / 0 on two re-runs of that chapter, and the flag-on pair passes it twice. A one-off.
- **Controls:** the 0fbce50 set without the reading pages.

## Majors (0fbce50 and f2ca951; not in the twin)

1. **An empty "Sections" bar on lessons 1 and 4,** EN and ES, every size. The bar has one section at 100% width (K. 265's theme; Für Elise's "first section"). It draws as a 7 px hairline with one tick, followed by about 90 px of empty paper. Hide the row when there is one section, or give the piece real sections.
2. **Dark mode on the lessons.**
   - The odd scene bands keep the light ground (#e9eef2). Their "Show it on the score" button is a grey fill (#6b6b6b) with near-black text, about 3.3–3.9:1.
   - L3's light tap panel: dots about 1.2:1, numerals about 2.0:1.
   - L5's block-chords panel: about 1.9:1.
   - Evidence: `shots/1440x900-dark/listen_reading-1-the-staff/stop-006.jpg`.
3. **ES lesson 3, "re sostenido" (D-sharp) for "held D"** in the play pill and the record card: a wrong note name in a reading lesson. Use "un re largo" or "un re tenido".

The course is fixing these three tonight. I gate the fixed pair as a delta over this sheet.

## Minors (week 1 unless the course fixes them in the next pair)

1. The Reading landing has no sound control in the bar, EN and ES, at every size.
2. "The lessons" / "Las lecciones" sits about 20 px under the paragraph above, against about 40 px below.
3. The rail says "Now you can hear" ("Ahora puedes oír") where the section is "Now you can read" ("Ya puedes leer"): L1, L3, ES L7.
4. ES L5 note 9: "el Schwencke measure" (English left in).
5. The ES eyebrow "ESCUCHAR · / COMPLEMENTO OPCIONAL" breaks after the dot at 360–390.
6. ES L6 title: the italic "el" is left at the end of line 1.
7. ES L3: "(escena / 4)" splits at the space.
8. The toggle and its text disagree: the L5 credit says "Degrees numbers each note…" under a score with no Degrees control (EN 768). ES L6/L7 label the toggle "Grados" where the text says "Nombres de notas".
9. L3 "(1st movement)": "movement" is styled as a defined word inside a quoted title.
10. The speed glyphs ¾× ½× are about 7 px tall (contrast 4.8:1).
11. Hero timeline labels squeezed one word per line at 768/1024 ES ("Dido / and / Aeneas…", "El / bulevar / de / Daguerre", "primer / disco / de / jazz", "Catete, / St. / Louis / Blues"). None overprints.
12. The hub cards on phones: the paper's fold line runs behind the ch 7–9 titles. Faint; the text stays readable.
13. K. 525's key signature highlight on L4 takes 2–4 s to come into view (083ad74: under 1.5 s).
14. No `<link rel="icon">` on the course pages, so each page asks for `/favicon.ico` and gets a 404 (also in the 0bcd376 preview sheet).

Struck as by design or known: the clamped side notes on L6/L7 (dense-scene mode), "Guia" (it reads "Guía"), "Azul...", the rail fades, the tap-along lane before the pass ends.

## Not covered

- The GPU tier and real audio output: the probes read the page's state, not the sound.
- The f2ca951 delta's captures (1440 and 390) had no blind hunt of their own: only the modules changed, and their effect on the waltz was probed directly.
- The 0fbce50 reading probes (`r/`) ran without an empty `XDG_CACHE_HOME`, so a stale font cache could in principle have hidden a missing font there. The hunt's captures (from run B, with an empty cache) showed the right fonts.

## Verdict

- **0fbce50 and f2ca951 (Reading music on): not clear.** Three majors on the reading track. Everything outside the reading lessons is clean, and the 083ad74 head blocker and the waltz's blank window are fixed.
- **f2ca951nr (Reading music off): clear in English and Spanish.** No blocker, no major. It is Monday's fallback until the fixed flag-on pair clears.

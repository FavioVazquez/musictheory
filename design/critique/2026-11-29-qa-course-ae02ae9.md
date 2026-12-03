# QA gate: course ae02ae9, the final Monday pair (Reading music on) and its flag-off twin, with the Reading card, EN and ES (2026-11-29)

Design lane. The course's last pairs for Monday, built on 17d5a11 (cleared in 2902c93):

| Build | What it adds | Manifests (EN / ES) | Files |
|---|---|---|---|
| pub-c389ce2 | the Reading music card under Start here (my ruling); L7's cold-reading rounds 9–10; the L5/L7 blurbs; ES "Lee mientras suena" | 300bf806… / 4c1efe19… | 6,406 + 157 |
| pub-ae02ae9 | c389ce2 + the card's kicker fix: it wraps only after the "·" (no-break spaces); only course.css and the two hub pages differ | 5ea3b9d7… / e8b6d90b… | 6,406 + 157 |
| pub-ae02ae9-noreading | 17d5a11nr + the card rules in course.css (unused with the flag off) | 7cbc1b9b… / ab75d737… | 6,232 + 120 |

Every snapshot was re-hashed against its manifest (0 bad, 0 missing, 0 extra), and each job checked that its port served that snapshot. The reading pages and chapters of ae02ae9 are byte-identical to c389ce2's, so c389ce2's page checks stand for ae02ae9.

## How it was gated

- **The card** (`out/_audit/qa-course-c389ce2/card.mjs`), against 17d5a11 as the build without it: EN and ES, light and dark, 13 sizes (the 11 plus 1366 and 1101), on c389ce2 and ae02ae9. It checks:
  - Start here's box against 17d5a11, and the card's gap and column;
  - at ≥1101, the card's bottom against the film's last credit, and the About rule against 17d5a11;
  - the kicker: overflow, padding intrusion, line count, where it breaks;
  - text contrast on the card's ground;
  - a single link to reading/, and the About sentence with its link.
- **Films and the muted Play** (`film.mjs`): EN and ES, light and dark, 11 sizes, on both builds.
- **Reading pages (c389ce2):**
  - darkread at 1440 and 390, dark and light;
  - note names, Show-it presses and the waltz's window at 1440 and 390;
  - scores, controls on the hub and reading pages, check-qa EN/ES with Range on;
  - the head against the bar;
  - captures at 11 sizes light and at 1440/390 dark;
  - Q-GAP at 11 sizes.
- **Hub (ae02ae9):** captures at 11 sizes light and 1440/390 dark, and Q-GAP at 11 sizes.
- **Blind hunt:** 18 hunters on 582 captures (the ae02ae9 hub and the c389ce2 reading pages, every size and both themes), with QA.md's prompt and `hunt/known.txt`. I checked every call myself, with crops and DOM measurements in `out/_audit/qa-course-ae02ae9/verify/`.
- **Twin:** full-page pixel compare against 17d5a11nr (`pxcmp.mjs`) on both hubs, how-to-listen (EN) and ragtime-to-jazz (ES), at 1440, 1280, 1024 and 390.

## Results

### The card (ae02ae9): clear

- 0 failures in 52 runs.
- Start here ±0 px at every size.
- The card sits in the same column at the same width, 16 px under Start here (12–13 on phones).
- At ≥1101 it ends above the film's last credit, and the About rule doesn't move. The promise line hides at 1101–1439 to keep that.
- **Kicker:** one line where it fits, otherwise "Optional ·" / "7 lessons" and "Opcional ·" / "7 lecciones". It never overflows and never splits "7 lessons".
- Contrast is 6.2:1 or better in both themes.
- The About sentence links Reading music in both languages.
- It reads as second to Start here: a 1 px rule, no fill, no lift (`card/before-*.png`, `view-card.jpg`).
- c389ce2 failed only on the kicker (padding at ≥1366, overflow at 1366 ES, "7 / lessons" at 1101–1365). The course fixed that in ae02ae9 to my rule.

### Films, reading pages, controls

- **Films and muted Play:** 0 failures in 88 runs (both builds). Hub Q-GAP 0 at 11 sizes.
- **Reading pages:**
  - darkread: only the two known false hits (the hidden narrow-segment letters, L7's paper halo);
  - Show-it 96/96 per size;
  - the waltz's window draws;
  - scores 0 failed;
  - head against the bar 0 hard in 198 views;
  - controls on the 36 hub and reading runs are the same as 17d5a11's, page for page, including the new L7 rounds.
- **check-qa:** ES 2810/0. EN had the same Q-MWEDGE flake on how-to-listen once (the third time in this gate, always under load; it passed every re-run).
- **Q-GAP (the 18 hub and reading pages):** identical to 17d5a11's at all 11 sizes (0 on phones). The ae02ae9 hubs have 0 at 11 sizes.

### Twin: clear

- 0 differing pixels in the 16 full-page pairs.
- No card and no About pointer with the flag off.
- 17d5a11nr's checks (2902c93) carry over.

### The hunt, checked

No blocker and no major survived my checks.
- **Struck:**
  - "the top of the EN hub blank at 320 and 375" (blocker): capture timing. At load the bar is at y 0 and "Listen" at y 84 (`verify/hubtop-*`).
  - "the About block wider than the page" (major): real, but the same on f2ca951 before the films, so it isn't new (minor 8).
  - The long-film card's ")" alone (called major): a minor (1).
  - The ES film poster and thumbnail in English: by design for Monday (the film is English with Spanish subtitles).
  - The bar underlining Listen on reading pages: by design (the track is under Listen).
  - The L6/L7 clamped side notes: dense-scene mode.
  - "Polish music in Humdrum": a collection's name.
  - The rail's first numeral under the left fade: known.
  - The ES landing's ragged lines: balanced wrapping.

## Majors

None.

## Minors (to the course 23:2xZ; week 1 unless trivial)

1. **L4, EN and ES, every size:** the guide's Now line (`.sm-lg-now`) is empty before play, so 96 px of blank paper sits between "Speed" and the score window. It's the rest of 0fbce50's major 1, now with nothing broken in it. L1 shows its before-play line there. Fix: L4's own before-play line, or collapse an empty Now line. Worth doing before Monday if quick.
2. **The film credits:** "made with showtime (" leaves the "(" at the line end and the ")" alone on the last line (the long-film card at 768–1024 and on phones; the short film's credit on phones). At 360–375 "· 10:28" starts a line.
3. **ES reading pages at 1280 × 720:** the bar's "Leer música · Lección N" sits 16 px from "Escuchar" (other gaps are ~30 px).
4. **Scene heads:** when a heading wraps (ES L1/L2 scene 4 at 1440), its right staff ornament is left as a stub at the column edge; on L7 at 360, scene 5 shows a second ornament cut by the edge.
5. **L5 at 320:** the "small climb" roll draws dots and dotted lines under a legend that says "higher bars are higher notes".
6. **L6 waveform:** bar numerals sit ~12 px right of their markers.
7. **L7 cold rounds at 320–375:** four-line answer pills crowd their rounded corners and leave one word alone ("83", "uno", "each").
8. **The About block** spans 64–1856 px at 1920 against the 240–1680 head and bar column (likewise at 1536). Not new.
9. **ES L4 at 1440 in dark:** the prev/next lesson links stagger onto two rows.
10. **Scene bands with only a heading and Show-it** carry ~150–170 px of empty tint above and below. Confirm it's intended.

The week-1 list in 405ddd4 stands, less what 17d5a11 fixed.

## Not covered

- The GPU tier and real audio output.
- check-qa with Range off on c389ce2/ae02ae9: only course.css and the hubs changed against 17d5a11, which passed both ways.
- Controls on the 14 chapters: their pages are 17d5a11's apart from course.css card rules they don't use.

## Verdict

- **pub-ae02ae9 (Reading music on): clear in English and Spanish.** No blocker, no major. The Reading card follows the ruling at every size, and the films, reading pages and controls are clean. Minor 1 is worth a quick fix before the export.
- **pub-ae02ae9-noreading: clear in English and Spanish.** It is pixel-identical to the cleared 17d5a11 twin.

## Addendum: release's owner preview with the Monday builds (23:4xZ)

Release re-exported the owner preview (served at 8917 and 8919) from course pub-ae02ae9, hero a703304 and studio cd90df5. The report records the same shas. Checked with `out/_audit/release-0bcd376/files-check.py` against my gated snapshots:
- **Course:** every file identical to the ae02ae9 snapshot (EN 6,406, ES 157).
- **Hero:** every file identical to a703304's build (234).
- **Studio:** identical to cd90df5 (1,167), plus 11 files scrubbed or replaced by release's named rules. The story page differs only in its Spanish alternate link, rewritten to the assembled layout.
- **Build manifests** are dropped, and `.nojekyll` is the one extra file, as in the 0bcd376 sweep.

So the preview is exactly the builds cleared in this sheet, 2902c93's twin lineage and f9958f6. The 0bcd376 blocker (the 083ad74 reading heads) is gone, and **from design's side the preview is owner-ready.** The favicon minor and the three-against-five doors question from the 0bcd376 sheet still stand.

## Addendum: pub-db26f4b, the L4 fix (00:2xZ on 30 Nov)

pub-db26f4b is main db26f4b: ae02ae9 plus reading 5ea9a9e. Manifests 833325aa… / b06efa07…, 6,406 + 157 files, re-hashed with 0 bad.
- **Diff against ae02ae9:** exactly `reading-4-keys/data.js` and `reading-4-keys/specs/guide-elise.json`, in EN and ES. The one change is Für Elise's cue 0 ("Before you play") moving from 215 ms to 0. Nothing was added or removed.
- **L4's Now line** (`out/_audit/qa-course-db26f4b/l4now.mjs`), at 11 sizes light plus 1440/390 dark, EN and ES (26 runs, 0 failures): it now reads "Press Play, or drag the staff…" with "0:00 Before you play: Which note carries the sign? Show", or "Pulsa Escuchar… / Antes de reproducir: ¿Qué nota lleva el signo? Mostrar". No overflow and no errors. The space above the score is the same as lesson 1's (`v-l4.jpg`).
- **Controls on L4** at 1440 and 390, EN and ES: the c389ce2 set, plus the new Show button in the Now line, which works. Show-it: 16 presses per size, 0 dead.
- **Minor 1 above is fixed.**

**pub-db26f4b: clear in English and Spanish.** Everything else is byte-identical to ae02ae9, so the verdict above carries over to it.

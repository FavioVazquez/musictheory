# Q-GAP sweep: the English final and the lane builds (2026-11-28)

Design lane. The director's site-wide check after the owner's "big space between things" on the course index.

## What was measured

- **Probe:** `out/_audit/qa-gap/gap.mjs`. The page is scrolled in half-viewport stops and records what a visitor sees:
  text, media, tinted boxes (any CSS colour, through a canvas), shadows, outlines and rules. Bars and visually hidden text
  are left out; pinned scenes count where they are drawn. It flags two kinds:
  - **band:** a run over 160 px with nothing drawn, bounded by content above and below, across at least 240 px (60% of
    the width under 600) and 60% of the column between them;
  - **start:** a block at least 40% of the page wide (60% on phones) whose content starts over 160 px below the
    content above it.
- **Sizes:** 1440 × 900, 1280 × 720, 1024 × 768, 768 × 1024, 390 × 844, 320 × 640, light.
- **Builds:**
  - the English final (release cdf88e8f): 21 pages;
  - course ff5f2e6: hub, 14 chapters and the glossary, EN and ES;
  - studio 6315f84: 12 pages;
  - hero dbb8117: EN and ES.
  - (A first pass on course ca5efe4 at four sizes is in `all/ca5efe4-*`.)
- **Judged by eye:** a band and a cardless grid row are built the same way (a short cell beside a tall one), so every distinct hit was cropped (`crop.mjs`, outlined in magenta) and judged. Crops are in `out/_audit/qa-gap/crops/`.

## Real gaps (to route)

| Lane | Page | Sizes | Blank, px | Where |
|---|---|---|---|---|
| course (final f10e905) | hub | 1280 × 720, 1440 × 900 | 937, 890 | The known hub gap of the English final. **Fixed since d2f5a93:** ff5f2e6's hub has no band at any size |
| course ff5f2e6 | hub, EN and ES | 1024 × 768 / 768 × 1024 | 205 / 313 (EN), 227 / 343 (ES) | Above the "Listen" / "Escuchar" title: the head's left column is empty above the title, which sits low beside the lede |
| course ff5f2e6 | ch 9 spanish-tinge, EN and ES | 768 × 1024 | 196–264 (EN), 213–272 (ES) | The reading column under "Then he does something new…", before "Listen for: the blocks lettered A", beside the margin notes |
| studio (6315f84, also the final) | Experiment, EN and ES | 1024, 1280, 1440 | 226–303 (EN), 231–267 (ES) | Under the licence note "9,919 of the 15,044 scores…", before "Side by side · One time axis, one pitch axis". The left column ends while the sample panel runs on. In ES the right column has 292–312 px before "Lo que escribió el modelo" |
| hero (dbb8117, also the final) | home, EN and ES | every size | 165–347 | Before "The pieces on the line": 195 at 1280 × 720, 223 at 1024, 347 at 768, 214 at 390, 165 at 320 |
| hero (dbb8117, also the final) | home, EN and ES | 768, 1024, 1440 | 163–274 | After the three doors, before "Where the line stops": 274 (EN) / 259 (ES) at 768 |

The hero's answer to its two rows is 095c6fd, gating now at the full size set.

## Not gaps (judged, with counts)

- **Margin notes** (the side-note column, sparse by design; notes sit by their references): 72 hits.
- **Grid rows with fewer cards than columns:** the "Turning points" 3 + 1, the works lists, the Meanwhile rows, the band explorer's last row, the story's arm grid. About 60 hits.
- **Cards of a row held to one height** (the Oboe card shorter than the Flute card): 6 hits.
- **Table rows set by their tallest cell** (the story's frozen-runs table): 4 hits.
- **Content the probe can't see:** the story's sticky chapter rail and its outlined "01" numeral at 320/390/768. 3 hits.

## Notes

- There are no hits at 390 or 320 on the course in either language.
- The check is in QA.md for every gate from now on, with `data-qa-gap="<reason>"` to declare deliberate space.

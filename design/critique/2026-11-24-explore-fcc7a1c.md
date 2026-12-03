# Gate: Explore re-skin, studio fcc7a1c (2026-11-24)

**What was judged.** The studio's Explore build, commit **fcc7a1c** on `claude/eloquent-bassi-59ce24`, built to
`INNER-SECTIONS.md` spec 3.1 §5 and §9.
- **Provenance.** `studio/out-public` is git-ignored, and its atlas was exported at 18:56:49, 16 s after the commit, with
  no tracked changes in the tree. I froze a copy at `design/out/_b_explore_fcc7a1c/site` before the studio's next
  export, and served it with the studio's own `serve_range.py` (HTTP Range for the audio).
- **Not built yet,** by the studio's own account: the decade rings, the paper textures and "Open in the showcase".

## Checks

| Check | Result |
|---|---|
| **Jury** (3 fresh critics; four states: landing, open piece, list of the 1880s, restricted piece; seed 20261124+35) | **FAIL.** Design 7.00 vs median 7.67 (**−0.67**); creativity 7.50 vs 7.75 (**−0.25**). Weighted third |
| **5-second test** (landing, 3 critics) | **PASS**, 3 of 3. All three asked what "the model" is, as on Listen |
| **Layout audit**, automated, five sizes | **Clean**, no flags at all, including 1280 × 720 |
| **Human-style read** | 12 items (below) |
| **E1** stars play | PASS: on desktop, hover plays after a first click; a click opens the drawer and plays. On the phone, a tap opens and plays |
| **E2** "Can be heard" on by default; ● or ○ per row; playable first | PASS on desktop and phone. **But on the phone, a tap on List does nothing;** a DOM click opens it (below) |
| **E3** drawer contents | PASS: plate, Play, form fingerprint, credit line, "Show on the map" (desktop and phone) |
| **E3r** restricted drawer | PASS on desktop ("Score kept off the public site", no Play). Not reached on the phone: taps on the survey-line controls don't register |
| **E4** filters and count | PASS on desktop (the year fields and "1880s" search both give "254 of 15,044 in this filter"). **On the phone the "To" field doesn't take input,** so the count reads 1880 to 1909 |
| **Usability task 2** (find and hear an 1880s piece) | **PASS on desktop:** 1880 "Traumbild" plays within 0.5 s, in 4 clicks. On the phone the list path fails (List won't open on tap); searching "1880s" and tapping a star works |

Key, local only: `$TMPDIR/gate-explore1-key.json`. Scores: `gate-explore1-scores.json`. Reports and
screenshots: `design/out/_audit/explore-fcc7a1c/`. The check script is `scripts/explore-check.mjs`.

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.33 | 7.33 | 8.33 | 6.50 | 7.85 |
| Lando Norris | 8.17 | 6.67 | 8.00 | 6.50 | 7.52 |
| **Ours (Explore fcc7a1c)** | **7.00** | 7.33 | **7.50** | 8.50 | **7.35** |
| Tracing Art | 7.17 | 6.83 | 6.83 | 7.83 | 7.07 |
| Why Zero | 6.50 | 5.50 | 7.50 | 3.33 | 6.08 |

The v2 mock had scored design 7.57 and creativity 8.13 against the same references. The build lost about half a
point on design and on creativity. The jury's faults explain most of it.

## Faults

**The jury's faults** (all three critics):
1. **The list view is see-through.** "The world of 1909", the intro paragraph and the legend show through the table
   rows, so it reads as two pages printed on top of each other. The list must be an opaque surface with its own
   layout.
2. **The drawer and list collide.** The drawer cuts the Source column ("OpenSc", "ccarh/essen-folksong-collec") with no
   ellipsis, stars show in the gap between them, and the header wraps ("○ no / Play").
3. **The drawer shows raw slugs** ("ccarh/essen-folksong-collection", "year: essen ballade comment").
4. **"7,970 more without Play" is jargon.** Write it as "7,970 more that can't be played here (licence)".
5. **The left column has a dead band** between the count and the legend: 1440 at y 305–625, growing with the screen.

**The human read**, beyond those:
6. **The map is cut by a hard horizontal line at every size.** The southern island ends flat: at 1440, y≈652.
7. **On the phone, the "310 chorales" note covers the two top islands,** and its leader points at the wrong knot. The
   phone has no century legend.
8. **The year-range label "1503 – 1909" sits inside the histogram,** where the tall 1890s bars run through "1909".
9. **A lone pink-outlined fragment at the far right edge** is unlabelled. Label it (the 9/8 tunes) or keep it clear of
   the edge.
10. **On the phone, the drawer's player is cut by the bottom edge on first open.**
11. **On the phone, taps on List and on the facet do nothing.** A DOM click works, and the List button is the element
    under the tap, so nothing covers it. A touch handler on the sky probably swallows them. The button is also only
    31 × 20 px, under the 44 px tap minimum. **The "To" year field doesn't take input** either.
12. **The open restricted piece is not among the visible rows,** so the visitor can't tell which row they opened.
    Highlight the open row and scroll it into view.

## Spec 3.3 decisions (`INNER-SECTIONS.md` §9, Explore and every section)

1. **Every inner landing carries one line naming the experiment,** in the intro block, linked to Experiment. All six
   5-second critics on Listen and Explore asked what "the model" is. Explore's line: "The model is a machine trained
   only on these pieces; could it invent jazz? → Experiment".
2. **Panels over the sky are opaque sheets.** The list is a full panel on the night ground, not a translucent overlay.
3. **The open piece is always marked**, both on the map and in the list.
4. **Controls on the sky are tap targets of 44 px or more,** and touch on the sky never swallows taps on controls.

## For the studio lane

Items 1–12, with priority on 1, 2, 6 and 11. Then the parts not yet built: paper textures on the drawer plate (the
mock's world IV paper), the decade rings and "Open in the showcase". Re-gate with all four checks and the jury.

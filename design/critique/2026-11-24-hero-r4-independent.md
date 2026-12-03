# Independent jury gate: home hero round 4 (hero lane 9eae2e9, 2026-11-24)

The director asked for an independent gate on 9eae2e9. The hero lane's own gate 4 judged its own work, and two of its three critics recognised the hero. The set-up below follows the director's terms.

## Set-up

| Item | What was done |
|---|---|
| Build | Exactly 9eae2e9: `git archive 9eae2e9 site/hero`, built with `vite build` into `design/out/_h4build/` (git-ignored). The hero lane's working tree has uncommitted edits, and its `dist/` was rebuilt after the commit, so its captures could not be used as-is. Data in `public/data` is the build-line output from 10:59; the 9eae2e9 commit was made at 11:01. |
| Capture | Headless Chromium with hardware GL (`--use-angle=gl-egl --enable-gpu`), in a 4-core, 8 GB scope. The hero lane's `tools/shoot.mjs` ran with 9eae2e9's `clips.json` plus one added clip: `clip1627` (#at=1627, wait 7 s, then 120 frames at 33 ms and 7 px a frame). The bar clip uses the fixed plan, scrolling back 420 px before recording. |
| Masking (ours) | CSS injected before load. Text set transparent with a grey box (rgba 128,128,128,0.45) on the wordmark and mark (`.brand`), the nav (`.doors-nav`), the "1591 to 1909" line (`.orient`), the era caption (`.what`) and the floating piece labels (`.sys-label`). |
| Masking (references) | The same grey over each site's logo and nav, filled first with the local background colour so the text is fully hidden, as ours is. Boxes are in the key. Why Zero shows no wordmark in these frames and got no mask. |
| References | The 4 valid live references in `live-gpu/`, frames 01 to 12, 5 evenly spaced: Lando Norris (SOTY 2025), Getty Tracing Art (SOTM Jul 2025), Why Zero (SOTM 2026), Oryzo (SOTM Apr 2026). Santioni is not used. Son Daven is not used, per the director's "4 valid references". |
| Critics | 3 fresh critics, rubric as before (motion judged as meaning and composition; sound and interaction not scored). They were told to ignore the grey boxes. |
| Shuffle | Seed 20261124+9. Key, frames and masks are in `$TMPDIR/gate-hero4m-key.json` (local). A = Tracing Art, B = ours bar, C = Oryzo, D = ours start (1591), E = Why Zero, F = Lando, G = ours 1909, H = ours 1627. |

## Scores (mean of 3 critics)

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.67 | 7.67 | 8.33 | 7.83 | 8.22 |
| Lando Norris | 8.17 | 7.33 | 8.00 | 7.67 | 7.83 |
| **Ours, 1909** | **7.60** | 6.83 | **7.93** | 7.50 | **7.43** |
| Getty Tracing Art | 7.33 | 7.33 | 7.00 | 8.33 | 7.36 |
| **Ours, start (1591)** | **6.83** | 6.67 | **7.67** | 7.83 | **7.05** |
| **Ours, the bar** | **6.83** | 6.50 | **8.17** | 7.33 | **7.05** |
| **Ours, 1627** | **7.00** | 6.83 | **7.17** | 7.17 | **7.00** |
| Why Zero | 6.67 | 5.67 | 7.33 | 4.67 | 6.30 |

Each critic's design and creativity scores:

| Site | Critic 1 | Critic 2 | Critic 3 |
|---|---|---|---|
| Ours, 1909 | 7.5 / 7.5 | 7.8 / 8.3 | 7.5 / 8 |
| Ours, bar | 6.5 / 8 | 7 / 8.5 | 7 / 8 |
| Ours, start | 6.5 / 7.5 | 7 / 8 | 7 / 7.5 |
| Ours, 1627 | 7 / 7 | 7 / 7.5 | 7 / 7 |
| Oryzo | 8.5 / 8 | 9 / 9 | 8.5 / 8 |
| Lando | 8 / 7.5 | 8.5 / 8.5 | 8 / 8 |
| Tracing Art | 7 / 7 | 7.5 / 7 | 7.5 / 7 |
| Why Zero | 6.5 / 7 | 6.5 / 7.5 | 7 / 7.5 |

Medians of the four references: **design 7.75, creativity 7.67.**

## Verdict: FAIL

No clip clears design.

| Clip | Design vs 7.75 | Creativity vs 7.67 | Gate |
|---|---|---|---|
| 1909 | 7.60 (−0.15) | 7.93 (+0.26) | **FAIL** on design (within noise) |
| the bar | 6.83 (−0.92) | 8.17 (+0.50) | **FAIL** on design |
| start (1591) | 6.83 (−0.92) | 7.67 (=) | **FAIL** on design |
| 1627 | 7.00 (−0.75) | 7.17 (−0.50) | **FAIL** on both |

- **1909 is close.** Its design gap of 0.15 is inside the 3-critic noise of about ±0.4. It outscores Getty Tracing Art (SOTM) on all but content, and Why Zero on everything.
- **Creativity is our strength.** The bar is the most creative of our entries (8.17), behind only Oryzo among the eight.
- **Design is the gap, by 0.75 to 0.9 on the bar, start and 1627.** It comes from named collisions and legibility faults, listed below, not from the concept.

### Why this differs from the hero lane's gate 4 (D 7.87 vs a median of 7.37: PASS)

- **References:** that gate's set included Son Daven (about 7.0 to 7.3 on design in my earlier runs). Without it, and with Lando rendered in full under hardware GL, the median is 7.75, not 7.37.
- **Masking:** ours were masked here; there they were not.
- **Clips:** the bar clip is now gated, and it scores low on design.
- **Who judged:** that gate was the lane's own. Two of its critics recognised the hero.

## Blinding: how far it held

- **The references were recognised.** All three critics named Oryzo, Lando Norris and the Getty Provenance Index from text left in their content (Oryzo's hero wordmark and its Lusion credit, Lando's name in the copy, Getty's headline). Masking their headers did not hide them. Hiding content text would change their design, so I left it, which errs against us, not for us.
- **Ours were recognised by one critic.** Critic 1 recognised ours: the 1591 headline matches this repository's project, which every critic spawned here can read in the project instructions. That critic's scores for ours were the lowest. Critics 2 and 3 saw that B, D, G and H were one site but did not recognise it.
- **A fully blind gate needs critics without this repository's context.** That means a session started outside the project folder. I can set one up if the director wants it.

## Faults that two or three critics named

**The bar** (the weakest design among our clips):
- "After 1909" straddles the red rule and the green seam; in B5 the rule cuts between "f" and "t" (all three critics).
- The roll jumps about 60 px vertically between B3 and B4 (two critics).
- SOLACE is cropped to "SOL" or "SOU" during the wipe, and the disc is cut in half (two).
- The red notes are low-contrast on red staves and on paper (two).
- The 1591 to 1627 timeline labels vanish on the green (two).

**Start (1591):**
- The staves slide under the headline and body while the text is still on screen. In D2 the clefs cross "written" and "jazz?" (all three).
- The bending staves make dense early notation harder to read (two).
- The lowest staff touches the "1591" numeral (one).

**1627:**
- A dead gap of about 250 px sits between the end of the previous system and the new one, and the playhead sits in it (two).
- The ledger-line stacks on the bottom staff are broken and off the curve (two).
- Nothing in the frames shows progress or says what the piece is, because the caption is masked and the year stays put (two).

**1909** (closest to passing):
- The italic subline under "Turn the sound on" is near-invisible dark on green (all three).
- The halftone disc reads as an unexplained blob and never changes (two).
- The "after" label is unreadable (one).
- The perforation density does not visibly match the notes (one).

**What the critics rewarded:**
- The cutoff as a physical curtain, with "its own" music in red ink (bar creativity 8 to 8.5).
- Notation becoming a roll at the brass reader, with chads falling.
- The question as a hook.
- Embossed future notes inking at the reading line (1627).

## For the next round

1. **Bar:**
   - Lock the roll's y through the wipe.
   - Set "After 1909" wholly on the paper side, after the rule has passed.
   - Keep SOLACE and the disc whole until the rule reaches them; either let the cover leave as one sheet, or wipe at the title's edge.
   - Raise the red notes to `--color-after` on paper with full-ink staves.
2. **Start:** fade the headline out completely before the first clef crosses x of about 650.
3. **1627:** close the gap between systems, fix the ledger lines on curved staves, and keep a visible progress cue (bar count or the year ticking along the ribbon).
4. **1909:** give the sound subline paper-coloured text at 70% on the green, and make the disc move with the music (its own halftone breathing is already in the spec), or drop it.
5. **Re-gate under the same set-up.** If the director wants recognition removed, add critics run outside the project.

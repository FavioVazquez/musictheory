# Independent jury gate: full scroll and matched coverage, hero 04316bf (2026-11-24)

## Method

Same set-up as `2026-11-24-hero-118d835-fullscroll-matched.md`, with **one stated change**.

- Built via `git archive 04316bf`. Head 7238820 adds only the sequence record.
- Line data from the hero worktree. `tools/line.json` was last edited at 15:08:28 and the data written at 15:08:52, before the 15:13 commit 62a0feb that holds that edit. The tools are unchanged from there to 04316bf.
- Materials from the design packs (5a59d1a). Hardware GL capture to PNG. The same 4 references and reference masks.
- 3 fresh critics per set, each with its own scratch folder.
- During capture another process on the GPU held 20.6 GB at 100% use. The frames show no capture faults.

**The change (director ruling, 2026-11-24): the mask on our frames now matches the references' masks.**
- It covers the brand, the three nav door links and the top-line question. That question is our identifying line, as a logo is theirs.
- Piece titles, composers, dates, plate labels, the orient line, the intro headline and the in-page door cards stay legible.
- The reason: the old asymmetric masking put grey bars into our composition and missed the one line that identified us.
- The mask is in `design/critique/gate-mask.css`.

**A control for the change.** The matched frames of the previous build, 118d835, were re-captured under the new mask and scored by 3 more fresh critics against the same references (set M5c). This separates the mask's effect from the build's.

| Set | Seed | Key (local) | Letters |
|---|---|---|---|
| F5, full scroll | 20261124+25 | `$TMPDIR/gate-seqF5-key.json` | A Lando, B Why Zero, C ours, D Oryzo, E Tracing Art |
| M5, matched coverage | 20261124+26 | `$TMPDIR/gate-seqM5-key.json` | A Tracing Art, B Why Zero, C Oryzo, D ours, E Lando |
| M5c, control: 118d835 matched, new mask | 20261124+27 | `$TMPDIR/gate-seqM5c-key.json` | A ours (118d835), B Why Zero, C Oryzo, D Tracing Art, E Lando |

Raw scores: `$TMPDIR/gate5-scores.json`.

## Scores (mean of 3 critics per set)

**F5, full scroll:**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| **Ours** | **7.50** | 7.40 | **8.10** | 8.30 | **7.67** (first) |
| Lando Norris | 8.03 | 7.17 | 7.70 | 7.07 | 7.61 |
| Oryzo | 8.07 | 6.77 | 7.70 | 6.17 | 7.41 |
| Tracing Art | 6.83 | 6.73 | 6.93 | 8.17 | 6.96 |
| Why Zero | 6.57 | 4.50 | 7.17 | 3.50 | 5.76 |

Reference medians: design 7.43, creativity 7.43.

**M5, matched coverage (this set decides the gate):**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.20 | 7.33 | 8.00 | 7.17 | 7.80 |
| Lando Norris | 8.00 | 6.83 | 7.83 | 7.00 | 7.52 |
| **Ours** | **7.00** | 7.00 | **7.83** | 7.83 | **7.25** (third) |
| Tracing Art | 6.93 | 7.00 | 6.83 | 8.17 | 7.06 |
| Why Zero | 6.50 | 4.00 | 7.33 | 3.83 | 5.65 |

Reference medians: design 7.47, creativity 7.58. The three critics gave ours design scores of 7.0, 6.8 and 7.2.

**M5c, control (118d835's matched frames under the new mask):**

| Site | Design | Usability | Creativity | Content | Weighted |
|---|---|---|---|---|---|
| Oryzo | 8.37 | 7.33 | 7.87 | 7.00 | 7.82 |
| Lando Norris | 7.93 | 7.13 | 7.77 | 6.77 | 7.54 |
| **Ours (118d835)** | **7.17** | 7.17 | **7.83** | 8.00 | **7.38** (third) |
| Tracing Art | 6.70 | 6.60 | 6.93 | 8.10 | 6.86 |
| Why Zero | 6.60 | 4.33 | 7.17 | 4.17 | 5.79 |

Reference medians: design 7.32, creativity 7.47.

## Verdict: FAIL

| Set | Design vs median | Creativity vs median | Rank |
|---|---|---|---|
| F5, full | 7.50 (**+0.07**) | 8.10 (+0.67) | **first** |
| **M5, matched** | **7.00 (−0.47)** | 7.83 (+0.25) | third |
| M5c, control (118d835) | 7.17 (−0.15) | 7.83 (+0.37) | third |

- **The full scroll clears both medians for the first time.** It is not a pass: only the matched set counts, and there design is 0.47 under.
- **The mask did not move the result.** The control scores 118d835 at −0.15 under the new mask; it scored −0.18 under the old one. So the drop from −0.18 to −0.47 comes from the build, not from the change of method.
- **The new mask did blind the critics:**

  | Set | Critics who recognised ours |
  |---|---|
  | M5 | none of 3 |
  | M5c | none of 3 |
  | F5 | 2 of 3 (from the subject, not from any name) |
  | Old mask (previous round) | at least 4 of 6 |

  With blind critics, our scores moved by no more than the noise. Recognition was not inflating them.
- **The usability tasks were not run.** They wait on a matched pass, and on the director's assembled site through the real doors.

## Why the matched set fell: the swap traded one fault for another

The control's critics still name 118d835's fault: three plates on screen at piece changes (M5c A09, two of three critics). 04316bf fixed that, and no M5 critic named it. All three M5 critics instead named a new fault. They called it the worst frames in our run:

- **Mid-pan frames leave half the stage empty** (D05 and D08, all three critics).
  - In `matched-05` the outgoing 1611 piece slides off to the left and the right half of the screen is bare paper. The next piece stays hidden until the midpoint.
  - In `matched-08` the incoming 1627 piece arrives with its clefs faded at the left edge and the first bar clipped.
  - The critics asked for "the score centred and full-width during pans" (M5-1) and "settle or crossfade, never a half-empty stave" (M5-3).

**Recommendation:** stop panning the stage between pieces. Hold each piece centred while the playhead walks it. At the change, swap outgoing for incoming at the same settled position, in place, over a frame or two. Never translate a lone plate off a bare stage. This keeps the one-plate rule and removes the empty half.

## Other faults in the opening (matched)

- **Title styles and positions change from piece to piece** (two critics):
  - spaced capitals, centred: REGNUM MUNDI;
  - mixed case, off-centre from its plate: O Dulcissime;
  - flush left: Sonata La Sidon.

  The hero lane says the title case by era is deliberate. The critics read the varying position and alignment as inconsistency. Fix one grid position for the title, even if the face changes by era.
- **The plate frame does not line up with its staves** (D09; one critic), and the frames read as faint ghost rectangles (D09 to D12; one critic).
- **A ghost "1656" sits on the timeline under "1668"** (D11; one critic).
- **A title shows for only one frame** (SPANDESA is gone in D07; one critic).
- **The scores fill only 30 to 45% of the width in D01 to D04** (one critic).
- Fixed in this build: no M5 critic named the year out of step or a label on the staff. In M5-1's words, the year, title and composer "update in step with each piece".

## Faults in the full scroll (two or three critics each)

- **The map's grey caption on navy has too little contrast** (C11; all three critics).
- **The timeline tick labels change between frames** at the same positions (1656 and 1668, 1778 and 1791, 1867 and 1875; two critics, one critic last round).
- **The title position jumps between pieces** (C01 to C05; two critics).
- **1867 is a one-line strip under a large empty field** (C06; one critic).
- **1668's staves run past the plate border, with half the notes faded** (C03; one critic).
- One critic each:
  - the bar state still labels "1909 Solace, Scott Joplin" over the model's red music (C08);
  - the right end of the model's strip is vignetted (C10);
  - a pale paper seam runs down the left of 1827 (C05).
- **Fixed:** no critic named the empty left of 1591 (the deep link now lands centred), the clipped 1778 title, or the empty map.

## Next

1. **The in-place swap** described above. This is the binding fault.
2. One title position for every piece.
3. Ribbon tick labels fixed in place across frames.
4. The map caption at readable contrast.

Re-gate with both sets under the symmetric mask. Only a pass on the matched set counts. The control column is not needed again unless the method changes.

# QA gate: home hero 9ccc7dc (on 53f34ec), the Spanish fixes, English and Spanish (2026-11-28)

Design lane. The hero's answer to the Spanish half of its own two-language gate on 53f34ec, which I cleared on phones
(9d69124). Three fixes, each failing first on 53f34ec in Spanish:
1. the night block's last line under the strip at 390;
2. the intro's eyebrow under the brand at 1280 × 720;
3. the samples card's six-line note over the timeline at 1280.

It also has two check fixes (NIGHT-BLOCK and EDGE-READ now read the Spanish strings). The hero's note:
`handoff/lanes/home-hero-delta-9ccc7dc.md` in its worktree.

## How it was gated

- **Build:** `bash site/hero/tools/build-public.sh 9ccc7dc out/_b_hero_9ccc7dc` (the hero's script, archive into an empty
  folder). dist/build-manifest.json: git 9ccc7dc, git_clean true. Served on serve_range 8975; 53f34ec on 8976 as the baseline.
- **My probe** (`out/_audit/qa-home-9ccc7dc/probe.mjs`, the 53f34ec phone probe with a height and captures), EN and ES:
  - phones: 320 × 640, 360, 375 and 390 × 844;
  - desktop: 1280 × 720, 1280 × 800, 1440 × 900, 1920 × 1080;
  - every #at=YEAR state and every half-viewport scroll stop: 1,050 states on 9ccc7dc.
  - It checks text on text (glyph boxes clipped to their clipping boxes, transparent ink and fixed-bar layers skipped), the dial's tap target, the samples card against the dial, and sideways scroll. A capture of every state.
  - 53f34ec ran the same at 1280 × 720, 1280 × 800 and 390 in both languages.
- **The three fixes** were read in the captures, against 53f34ec.

## The three Spanish fixes: verified

1. **Night block at 390 (ES):** on 53f34ec "· NO ELEGIDO POR SU CALIDAD" is hidden under the strip's torn edge at
   stops 25–27. On 9ccc7dc the whole block sits above the strip at every one (`verify/es390-night.png`, old above, new below).
2. **Eyebrow at 1280 × 720 (ES start):** on 53f34ec "MUSICTHEORY · UN EXPERIMENTO…" is drawn under the brand. On 9ccc7dc it
   sits about 22 px below it, clear (`verify/es-1280x720-s0-{old,new}.png`).
3. **Card on the timeline at 1280 (ES):** on 53f34ec at 1280 × 800 my probe finds the card's note over "1778" (stop-028).
   On 9ccc7dc it's 0 at 1280 × 800, 1440 × 900 and 1920 × 1080.

## Results

- **Phones, EN and ES (320/360/375/390):** text on text 0, the dial reached, the card clear of the dial, no sideways scroll,
  in all 538 states.
- **Desktop:** 0 at 1280 × 800, 1440 × 900 and 1920 × 1080 in both languages. 1280 × 720 has one state per language, below.
- **English moved at 1280 × 720:** the hero's note says English is unchanged there, but the intro now starts about 7 px lower
  (the eyebrow under the brand at y 82 for 75). There's no fault in it: the gap under the brand grows and nothing collides.

## Major (pre-existing; on 53f34ec too; sent to the hero)

**1280 × 720, the samples card over the sound prompt, EN and ES** (stop-028, scroll y 10080, the sample state over the
night):
- the card's box is drawn over "Turn the sound on" / "wind the roll and hear it punched": English reads "…ound on", 30 px
  under the card;
- in Spanish "Activa el sonido" is hidden whole (79 px) and the card's last line reaches the timeline rule.
- Captures: `verify/en-1280x720-s28.png` and `verify/es-1280x720-s28.png`; the same on 53f34ec.

The desktop fit keeps the card left of the sound control but not of its label. 1280 × 720 is a common laptop viewport.
It is in the English final too (hero 7f43c41; the same probe at 1280 × 720 on my copy of the export: stop-028, the card over "Turn the sound on", its subline and "1849"). My final sweep ran at 1440, 390 and 320, so it didn't see this.

## Minor

- **The night block's last mono line at 390 (ES)** now starts with a lone "·" ("· NO ELEGIDO POR SU CALIDAD"). The hero
  asked: keep a separator with the word before it, as the course now does for its meta lines.

## The two hits the hero asked me to judge

- **'tras 1909' band edge at 1920 (edge-after, edge-sound):** not a defect. The label reads clean on its paper backing, the
  same as "after 1909" in English: the green's torn edge runs behind the backing in both (`verify/{es,en}-1920-after.png`).
- **'1896' 1.56:1 at 390 edge-sound (EN):** a timing flake. The hero's capture shows 1899 drawn light on the green; my own
  #at=1896 capture at 390 has dark ink on the light paper (`verify/en390-1896.png`).

## Not covered

- The hero's own full gate on 9ccc7dc (started 17:04:13Z) is still running; I didn't repeat its CARD, BLOCKED, STEPPER and
  SHAPE suite.
- 2560 and the 2D tier: not re-run (the hero's suite covers them).

## Verdict

- **9ccc7dc fixes the three Spanish faults** and keeps phones clean in both languages.
- **One major, not from this sha:** the samples card covers the sound prompt at 1280 × 720, in English and Spanish. It is on
  53f34ec and in the English final (measured). By the director's rule it blocks publishing until fixed.

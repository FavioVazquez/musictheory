# Design ruling: the head strip when the hero's record has no score (option C), 2026-11-30

The ruling is on course's review shots, in `course/work/headstrip-review/` on course's worktree: new-music-1600 and blues-and-jazz-age, EN, at 1440 and 390, at rest, at 20 s of play and after Stop, with the old build's new-music-1600 for comparison. It is judged against ART-DIRECTION section 2 (one staff, one playhead, light not colour) and section 5 rule 1 (no drawing without data).

## Verdict: OK with three changes (all in course.js and CSS)

Option C is right: no notes that aren't sounding, and a light that runs on the record's own clock. But as built, the light alone doesn't answer the owner's question.
- At 1440 it moves 3.5 px/s. On phones it moves about 1.4 px/s.
- So for the first seconds after Play, the strip still reads as standing still. On a phone it reads that way throughout.
- Over an empty staff, nothing on the strip says what the light measures.

**On blues-and-jazz-age**, the empty torn-paper roll is a blank band about 130 px tall (1440) with no data. It's the largest empty object in the head, and it breaks section 5 rule 1.

## Course's three questions

1. **The light at rest on the left end: OK.** On a time-only strip, the left end is 0:00, so resting at 42% would claim a position the record doesn't have. The shots show it at x ≈ 72 at 1440 and x ≈ 28 at 390. Keep that.
2. **The slow crossing over the whole record: keep it, with change A.** The light's position is then a true fraction of the record, and Stop freezes it at a true point. A fast 52 px/s crossing that stops would leave a still light under a playing record after about 26 s at 1440: the owner's complaint again.
3. **The empty roll on blues-and-jazz-age: change C.**

## The changes

**A. The time readout (every time-only strip).** These are two labels in the site's figure face: IBM Plex Mono, 12 px, tabular figures, the strip's muted ink (the colour of the era-band year labels), 4.5:1 or better on the strip's paper.
- **Elapsed:** it rides the light, 6 px to its right, at the top inside the strip. It reads `0:00` at rest and updates once a second from the record's `currentTime` (`m:ss`).
  - Inside 56 px of the strip's right end it flips to the light's left side, so it is never clipped.
  - On Stop it freezes with the light. On `ended`, the light and the label return to rest at `0:00`.
- **Total:** the record's duration (`m:ss`), right-aligned at the strip's right end, on the same line, from `loadedmetadata`. It is omitted until the duration is known, never shown as `0:00` or `NaN`.

The labels make the crossing readable as the record's own time, and the change every second shows it moving from the first second. They are data, not a caption. There's no "no score" wording: the hero credit already names the record, and the time is the honest thing the strip can show.
- The strip stays `aria-hidden`, so the labels are visual only. The Play button already carries the record's name.
- Under reduced motion the light keeps the scored strips' reduced-motion behaviour, and the elapsed label updates as above.

**B. Nothing else on an empty staff.** No ticks or minute marks. The era band's year ticks are already on both edges of the strip, and minute ticks would set a second scale against them.

**C. blues-and-jazz-age: the staff on the torn paper.** Keep the world-V torn-paper band, the era's treatment, but draw on it the same five staff hairlines as the other empty strips. Use the same line weight and gap as new-music-1600's empty staff, centred vertically, in the strip's ink at the scored strips' staff opacity. The light and the readout from A go on top. The site's one ornament is then present on every chapter's head, and the band reads as a staff without notes, not as an empty banner.
- Make the band only as tall as the other strips' staff band at each width. Measured from the shots at 1440, it is about 130 px tall (torn edge to torn edge) against about 103 px for new-music-1600's band (rule to rule). Match the other strips, and keep the year labels' current distance from the band.

## How the pair will be gated

My one-page delta on the built pair:
- the 7 time-only chapters and the 6 scored ones (unchanged, pixel-compared against 602f848 at rest), at 11 sizes, EN and ES;
- at rest, 3 s, 20 s and after Stop: the light's x against `currentTime / duration` (±2 px), the elapsed label against `currentTime` (±1 s), never clipped at any width, the total label once metadata loads, and contrast;
- `ended` returns the light to rest;
- the sound probe from 602f848, run again on the hero.

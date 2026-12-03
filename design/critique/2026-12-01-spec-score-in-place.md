# Spec: the score in place, at every "Show it on the score" (design lane, 2026-12-01; amended 19:49 and 20:09 UTC)

**Why (the owner, on the Reading track):** "each one of the chapters in lesson one is asking you to go to the score
that's in the bottom of the page. You have to go back and forth all the time".
- Today `{{visual highlight ID TYPE}}` renders `button.hl-btn[data-sm-highlight]`, and its press scrolls the page
  down to the guide's score in `.guide-slot`.
- That is 71 buttons: Reading lessons 0 to 8, and Listen ch 0 scene 7 (6).

**Decision (amended with the director, 19:49Z):** each highlight figure shows an excerpt of the same engraving in place,
**visible by default** and unlit.
- The button **lights** the target signs on that excerpt and reveals the answer. It does not scroll the page.
- The reader never has to press anything to see the music for a scene.
- One mechanism at every width. **No sticky panel:**
  - in-place has to work at 390 anyway, so a sticky panel would be a second mechanism;
  - at 1440 × 900 a sticky score of 250 to 500 px would cover a third to half of the window.
- The full score stays in the guide below, for following the whole piece, unchanged.
- *Superseded:* the first version (d0c26f6), where the press opened the excerpt.

## 1. The figure

Order inside `figure.vis-highlight`:
1. `.vis-target` (the question: "Listen for … then look for …").
2. **The excerpt:** `aside.rd-plate.hl-ex[role="group"][aria-label] > .rp-box.rp-wide > svg.rp-svg[style="--pw:880"]`, plus
   its caption line.
   - It is an `aside`, not a nested figure, because course's page.py ends a scene panel at the first `</figure>`.
   - `role="group"` keeps it out of the landmark list: a bare `aside` is a complementary landmark, so 71 of them would
     flood a screen reader's landmarks.
   - The caption line holds "Play these bars" and, when needed, the "more below" link (§2).
3. `button.hl-btn`, with its label unchanged ("Show it on the score" / "Muéstralo en la partitura").
4. `.vis-answer`.

**The button**
- It is a toggle with `aria-pressed`. Pressed, it:
  - lights the target signs on this figure's excerpt, with the guide's `highlight()` code run on the excerpt's svg (the
    `sm-lg-hlbox` rects and the keysig empty-place box included);
  - keeps them lit, with no 4 s timeout;
  - un-hides the answer.
- Pressed again, it clears the light. The answer stays shown.
- The page never scrolls. If the lit sign is outside the box's visible rect, the **box** scrolls (instantly) so the
  sign's left edge sits 24 px inside the box's left edge.
- The guide below is not lit by this button. The "more below" link is what lights it (§2).

**No shared excerpts (amended 20:09Z, course's build test)**
- Every figure gets its own excerpt.
- I had specified that consecutive figures with the same systems share one excerpt. In Listen ch 0 scene 7 at 390, the
  shared excerpt sat several paragraphs above the later buttons and was off-screen when they were pressed. That broke
  the "lit in the window, no page scroll" rule.
- Each clone holds only its own systems, so repeats cost little.

## 2. Which part of the score

The excerpt shows whole systems of the guide's own SVG (`window.__score[...]`, Verovio, outer viewBox 880 wide; checked
on every guide score in faad292).

| TYPE | Systems shown |
|---|---|
| `bars:A-B` (28 uses) | The system(s) holding bars A to B |
| `staff:N` | The first system |
| A sign (timesig, keysig, clef, fermata, repeat, tie, slur, rest, pedal, hairpin, dynamic, artic, accidental, tempo) | The first system holding a lit sign |

- **At most 2 systems, and at most 560 px tall at natural size.**
  - A system of the k525 four-staff score is about 350 px, so k525 shows one system.
  - A piano score like k265 or bwv846 shows two.
- **"More below":** when the target reaches past the excerpt (later systems, more bars), the figcaption says so and
  links down:
  - EN: "Bars 5–8 · more in the full score below ↓"
  - ES: "Compases 5–8 · más en la partitura completa, abajo ↓"
  - The link does today's reveal (lights the guide, scrolls to it). It is the only path that still goes down.
- **Crop:**
  - viewBox `0 y0 880 h`, the union of the chosen systems' boxes in outer-SVG units, plus 24 above and 24 below;
  - whole width, so the system's clef, key and time stay in view.
- **The clone keeps only the chosen systems:** remove every other `g.system` from it. A whole k525 clone is 15,625 units
  tall, and a lesson has up to 9 excerpts.
- **Ids:** Verovio gives every id and `href="#…"` in one SVG the same page suffix (`…-p1xyde7e`). Replace it in each
  clone with a unique one (`-p1xyde7e-x3`). That way no `<use>` points into another copy's defs, and glyphs still draw
  when the guide is not mounted (another record tab).

## 3. Lazy, but never a layout jump

- **Build lazily:** an IntersectionObserver with `rootMargin: 800px 0px` builds each excerpt's svg as it nears the
  viewport.
- **The box's final height is set before it can be seen**, so building never moves the text the reader is on (an
  excerpt above, built while scrolling back up, would push the page down):
  - **Preferred:** the build writes each excerpt's crop as `data-vb="0 y0 880 h"` on the figure, and the box is drawn at
    `aspect-ratio: 880 / h` from first paint;
  - **Or at runtime:** measure every score used on the page once, right after load. Render it off-screen
    (`position: absolute; left: -10000px; width: 880px; visibility: hidden`), read each `g.system`'s
    `getBoundingClientRect()` relative to the outer svg (1 px = 1 unit), remove the copy, then set every placeholder's
    aspect-ratio before the first excerpt is built.
- **Until built:** the box shows the page's paper (no spinner) at its final size.
- **Unlit opening position:** for `bars:A-B`, the box starts scrolled so bar A sits 24 px inside its left edge, so the
  bars the question asks about are in view. For the other types it starts at 0.

## 4. Size: the plate rules, unchanged

- **Size:** `--pw: 880`. The 2% tolerance applies (4c8ab5d).
- **Scrolling:**
  - the excerpt scrolls in its `.rp-box` wherever the column is narrower: 640 at 1440, 451 at 768, 350 at 390;
  - the box is a tab stop only while it scrolls;
  - the fade sits on the edge with more to see;
  - the ring shows on all four sides while focused;
  - aria-label: "Score excerpt, bars 5–8, scrolls sideways" / "Fragmento de la partitura, compases 5–8, se desplaza a
    los lados".
- plates.js must take boxes built after load: observe them as they are added.
- **Colours:** `--score-ink` / `--score-hl` / `--color-accent`, as on the guide and the plates, in both themes. No paper
  shadow: it sits on the page like a plate.
- **Print:** prints as a plate does.

## 5. Sound, and the light follows the sound

No press is needed before any of this.
- **Play:**
  - "Play these bars" / "Escuchar estos compases" (`button.rp-play` in the excerpt's caption);
  - it plays the guide's own recording over the excerpt's span: for `bars:A-B`, from measure A's on_ms to measure
    B+1's on_ms (the clip's end if B is the last); for the other types, over the shown systems' bars;
  - through course.js `clip()` (it decodes the record, so seeks are exact on any host; `playClip` seeks an `<audio>`, and
    without byte ranges the seek was dropped), on the one bus: one sound at a time with plates and hears, aria-pressed,
    a second press stops, Escape stops.
- **Tap a note:** plays its [on, off] from `score.notes`, at least 0.35 s as on the plates, and marks it.
- **Following:**
  - while any clip of the guide's audio plays, every built excerpt in the same scene lights the notes sounding at t
    (`score.notes`: on ≤ t < off) with the guide's `.on` class;
  - this covers its own Play and any `{{hear}}` in the scene whose `data-src` is the guide's audio file;
  - notes outside an excerpt's systems just do not light there;
  - the sound's `.on` and the button's light can show together: `.on` (accent) wins on a note that is both.
- **The lit notes stay in view:**
  - while following, the box scrolls so the newest lit note sits in its left third, once it would pass 24 px from the
    box's right edge;
  - not if the reader scrolled or touched the box in the last 4 s (the guide's `userUntil` rule);
  - the page itself never scrolls for the sound.
- **The guide below** keeps following every clip as today.

## 6. Not changed

- The guide score in `.guide-slot`, its reveal (now only from the "more below" link), the `.vis-answer` text and every
  plate.
- If the score fails to load: no excerpt, and the button falls back to today's behaviour (lights the guide and scrolls
  to it).

## 7. Done means (my gate)

- **Coverage:** all 71 figures, EN and ES, at 1440, 768 and 390 in light, plus 1440 and 390 in dark.
- **Visible in place:**
  - each figure shows its own excerpt with no press;
  - the systems and crop are right (the bars or sign the question names are inside the box's visible rect, unlit);
  - the cap and the "more below" link are right.
- **No layout jump:**
  - scrolling down and back up through every lesson, at each width, moves no text: the reading position (the top
    element's offset) is unchanged as excerpts build;
  - each box's height before and after building differs by 1 px or less.
- **Press:**
  - the target lights, the answer shows, scrollY does not change, and the lit sign is in the box's visible rect;
  - a second press clears the light;
- **The plate checks:** own size within 2%, tab stop = scrolls, fade, four-sided ring, 44 px Play and buttons.
- **Ids and errors:** no page errors, and the guide's glyphs and every excerpt's glyphs draw after excerpts build and
  after a record-tab switch.
- **Sound at the AudioContext destination:**
  - Play is heard, and `.on` notes light and stay in the box's visible rect while playing;
  - a scene `{{hear}}` lights its scene's built excerpts;
  - a second press and Escape are silent;
  - one sound plays at a time with plates and hears.
- **"More below"** lands the guide's lit sign in view, as today.
- **DOM size:** each excerpt holds only its own systems.
- **Landmarks:** the excerpts add no landmark (`role="group"` with an aria-label naming the bars).

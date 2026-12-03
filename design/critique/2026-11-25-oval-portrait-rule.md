# Brand rule: oval portraits and engravings (design lane, 2026-11-25)

**Why.** Course 59c5994's QA: ch 2's oval portraits of Lully, Purcell and Molière sit on white rectangles, because the
files have white corners. They glare in dark mode and show as boxes on the era paper.

**The rule.** An engraved or painted picture whose shape is not its rectangle, such as an oval portrait or a roundel,
is shipped with transparent corners.
- The file is a PNG or WebP. Its alpha is the picture's own shape: for an oval, the ellipse of the box of pixels away
  from the surround, inset about 0.5%, with a 1 px feather.
- It is made at build from the source JPG, and SOURCES records the derivation.
- The slot behind it has no mat, so the card's or the page's own ground shows around the shape, in both themes.

**Not these:**
- **A CSS mask on the `img`:** picture slots use `object-fit: contain`, and a `clip-path` ellipse is sized to the
  element's box, not the drawn picture. When the slot letterboxes (228×76 at 1440; 96×128 and 96×204 at 390), the
  mask misses the oval.
- **A multiply blend:** on the dark ground it darkens the painting, so it fails in dark mode.
- **A re-crop to a rectangle inside the oval:** it cuts the painting.

**Verified** on `purcell-closterman.jpg` over the dark ground rgb(9,12,18): 202 of 489,800 pixels stay near-white,
all inside the painting (`out/_audit/qa-course-59c5994/oval/purcell-alpha-on-dark.png`).
